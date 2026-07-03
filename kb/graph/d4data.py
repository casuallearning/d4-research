"""Raw access + resolve layer over the local d4data clone (vendor/d4data).

Lazy singletons mirroring kb/maxroll_catalog.py: each index file is parsed once
on first access. CoreTOC (43MB) and the SNO reference files (50MB) are only
loaded by the functions that need them.

vendor/d4data is gitignored (591MB); rehydrate via
`git clone https://github.com/DiabloTools/d4data vendor/d4data`.
"""

from __future__ import annotations

import contextlib
import functools
import json
import os
import sys
from pathlib import Path
from typing import Any, Iterator

from kb.db import REPO_ROOT

# Fixture-subset marker: the CI fixture tree (tests/fixtures/d4data_subset/)
# carries this sentinel file so `have_full_d4data()` can tell the curated subset
# apart from a real clone. Census/git-history tests gate on the FULL corpus.
FIXTURE_MARKER_NAME = ".d4data_fixture_subset"


def _resolve_d4data_root() -> Path:
    """Locate the d4data tree.

    Order: explicit `D4_DATA_ROOT` env var (CI points this at the fixture) →
    the real gitignored clone at vendor/d4data → the committed CI fixture subset
    at tests/fixtures/d4data_subset → fall back to vendor/d4data (absent, so
    `have_d4data()` reports False). Named-file tests run against whichever root
    resolves; census + reprice tests additionally require `have_full_d4data()`.
    """
    env = os.environ.get("D4_DATA_ROOT")
    if env:
        root = Path(env)
        if not (root / "json" / "base" / "meta" / "Affix").is_dir():
            print(
                f"WARNING: D4_DATA_ROOT={env!r} is set but has no "
                f"json/base/meta/Affix — d4data-gated tests will SKIP, not run.",
                file=sys.stderr,
            )
        return root
    real = REPO_ROOT / "vendor" / "d4data"
    if (real / "json" / "base" / "meta" / "Affix").is_dir():
        return real
    fixture = REPO_ROOT / "tests" / "fixtures" / "d4data_subset"
    if (fixture / "json" / "base" / "meta" / "Affix").is_dir():
        return fixture
    return real


# --- Injectable data-root seam --------------------------------------------
# The default root resolves once at import (env → real clone → fixture). An
# OPTIONAL runtime override lets a caller point the WHOLE loader stack at a
# different tree (a per-build fixture, an era-vintage snapshot) without
# re-import — used to (a) run build_effect_graph/decompose_build tests against a
# curated CI fixture and (b) certify the historical calibration against
# era-frozen formulas. When no override is set, `_active_root()` returns the
# default and behaviour is byte-for-byte identical to before this seam.
_DEFAULT_ROOT: Path = _resolve_d4data_root()
_ROOT_OVERRIDE: Path | None = None


def _active_root() -> Path:
    return _ROOT_OVERRIDE if _ROOT_OVERRIDE is not None else _DEFAULT_ROOT


class _RootPath(os.PathLike):
    """A path proxy that resolves lazily against the ACTIVE d4data root.

    The module-level path constants (``D4DATA_ROOT``, ``META_DIR``,
    ``AFFIX_DIR``, ...) are instances of this proxy rather than plain ``Path``s.
    That is the least-invasive form of the injection seam: downstream modules
    that captured a constant at import time — either directly
    (``from .d4data import POWER_DIR``) or as a derived constant
    (``CONDITION_DIR = META_DIR / "Condition"``, ``SETITEMBONUS_DIR``,
    paragon ``GLYPH_*`` dirs, ``items.ITEM_DIR``) — keep a reference to the
    proxy, so a runtime root switch reaches them for free. Every filesystem
    operation materialises ``_active_root().joinpath(*segments)`` at CALL time;
    ``/`` returns another proxy so chains stay dynamic. All ~20 call sites keep
    using ordinary ``Path`` syntax (``/``, ``.glob``, ``.read_text``,
    ``str(...)``); no downstream file changed.
    """

    __slots__ = ("_segments",)

    def __init__(self, *segments: str) -> None:
        self._segments = segments

    def _materialize(self) -> Path:
        return _active_root().joinpath(*self._segments)

    def __truediv__(self, other: object) -> "_RootPath":
        return _RootPath(*self._segments, os.fspath(other))

    def __fspath__(self) -> str:
        return str(self._materialize())

    def __str__(self) -> str:
        return str(self._materialize())

    def __repr__(self) -> str:
        return f"_RootPath({self._materialize()!r})"

    def __getattr__(self, name: str) -> Any:
        # Forward every Path attribute/method (.glob, .is_dir, .exists,
        # .read_text, .name, .parent, ...) to a freshly materialised Path, so
        # the result always reflects the current active root. Only fires for
        # names not on the class (i.e. not _segments / the dunders above).
        return getattr(self._materialize(), name)


D4DATA_ROOT = _RootPath()
META_DIR = D4DATA_ROOT / "json" / "base" / "meta"
AFFIX_DIR = META_DIR / "Affix"
POWER_DIR = META_DIR / "Power"
ATTRIBUTE_FORMULAS_PATH = META_DIR / "GameBalance" / "AttributeFormulas.gam.json"
POWER_FORMULA_TABLES_PATH = META_DIR / "GameBalance" / "PowerFormulaTables.gam.json"
GBID_PATH = D4DATA_ROOT / "json" / "GBID.json"
CORETOC_PATH = D4DATA_ROOT / "json" / "base" / "CoreTOC.dat.json"
SNO_FILE_INFO_PATH = D4DATA_ROOT / "json" / "snoFileInfo.json"
ATTRIBUTES_PATH = D4DATA_ROOT / "attributes.json"


def reset_data_caches() -> None:
    """Clear every lru_cache in the kb.graph package that memoises parsed
    d4data, so the next access re-reads from the (possibly switched) root.

    Auto-discovered by walking the already-imported ``kb.graph.*`` modules for
    ``cache_clear``-able callables — no hand-maintained registry to drift as new
    cached loaders are added. Clearing a root-independent cache here is harmless
    (it just recomputes); the correctness win is that no stale parse survives a
    root switch.
    """
    for module in list(sys.modules.values()):
        name = getattr(module, "__name__", "")
        if not name.startswith("kb.graph"):
            continue
        for attr in vars(module).values():
            clear = getattr(attr, "cache_clear", None)
            if callable(clear):
                clear()


def set_d4data_root(root: str | os.PathLike | None) -> None:
    """Override (or, with ``None``, restore) the active d4data root and drop the
    parse caches. Prefer the ``use_d4data_root`` context manager for scoped
    switches so the restore + cache-clear can't be forgotten."""
    global _ROOT_OVERRIDE
    _ROOT_OVERRIDE = Path(root) if root is not None else None
    reset_data_caches()


def reset_d4data_root() -> None:
    """Restore the default (import-time) root and clear the parse caches."""
    set_d4data_root(None)


@contextlib.contextmanager
def use_d4data_root(root: str | os.PathLike):
    """Point the whole loader stack at ``root`` for the duration of the block,
    restoring the previous root (and clearing caches on both transitions) on
    exit. Nesting-safe: restores to the enclosing override, not unconditionally
    to the default."""
    global _ROOT_OVERRIDE
    previous = _ROOT_OVERRIDE
    set_d4data_root(root)
    try:
        yield _active_root()
    finally:
        set_d4data_root(previous)

# Index order of fAllowedForPlayerClass (and, by consistency, other per-class
# arrays). Derived empirically 2026-06-10: tallied the set index across all
# affix files with exactly one class name in the filename and exactly one
# array slot set — 551 Barb, 543 Druid, 553 Necro, 546 Rogue, 485 Sorc,
# 470 Spiritborn, 353 Paladin, 163 Warlock agree; 2 outliers total.
# test_graph_affixes.py::test_class_index_order re-derives this as a guard.
CLASS_INDEX: tuple[str, ...] = (
    "Sorcerer",
    "Druid",
    "Barbarian",
    "Rogue",
    "Necromancer",
    "Spiritborn",
    "Paladin",
    "Warlock",
)


def have_d4data() -> bool:
    """Any d4data root resolvable — real clone OR the CI fixture subset.

    Named-file tests (which pin specific powers/affixes/conditions) gate on this
    and run against whichever root resolved.
    """
    return (
        AFFIX_DIR.is_dir()
        and POWER_DIR.is_dir()
        and ATTRIBUTE_FORMULAS_PATH.exists()
        and POWER_FORMULA_TABLES_PATH.exists()
    )


def is_fixture_subset() -> bool:
    """True when the resolved root is the curated CI fixture, not a real clone."""
    return (D4DATA_ROOT / FIXTURE_MARKER_NAME).exists()


def have_full_d4data() -> bool:
    """The real, complete d4data corpus is present (not the CI fixture subset).

    Census tests (asserting corpus-wide counts, e.g. `parsed > 2000`) and the
    git-history reprice/structural-diff tests gate on this — a curated subset
    cannot satisfy full-corpus counts and has no git history, so they stay
    local-only and self-skip in CI.
    """
    return have_d4data() and not is_fixture_subset()


def _require() -> None:
    if not have_d4data():
        raise FileNotFoundError(
            f"d4data not present — clone DiabloTools/d4data to {D4DATA_ROOT}"
        )


def load_json(path: Path) -> Any:
    return json.loads(path.read_text())


@functools.lru_cache(maxsize=1)
def _gbid() -> dict[str, dict[str, list[str]]]:
    _require()
    return load_json(GBID_PATH)


def gbid_name(group: int, raw_id: int) -> str | None:
    """Resolve a raw GBID number within a group to its first name."""
    names = _gbid().get(str(group), {}).get(str(raw_id))
    return names[0] if names else None


@functools.lru_cache(maxsize=1)
def _sno_file_info() -> dict[str, list[str]]:
    _require()
    return load_json(SNO_FILE_INFO_PATH)


@functools.lru_cache(maxsize=1)
def _coretoc() -> dict[str, dict[str, str]]:
    _require()
    return load_json(CORETOC_PATH)


def sno_name(group: int, sno_id: int) -> str | None:
    return _coretoc().get(str(group), {}).get(str(sno_id))


@functools.lru_cache(maxsize=1)
def _incoming_refs() -> dict[str, list[int]]:
    """incomingSnoReferences.json (50MB) — load only when edge resolution
    needs it."""
    _require()
    return load_json(D4DATA_ROOT / "json" / "incomingSnoReferences.json")


def incoming_refs(sno_id: int) -> list[int]:
    return _incoming_refs().get(str(sno_id), [])


@functools.lru_cache(maxsize=1)
def _outgoing_refs() -> dict[str, list[int]]:
    """outgoingSnoReferences.json (46MB) — lazy, cached once."""
    _require()
    return load_json(D4DATA_ROOT / "json" / "outgoingSnoReferences.json")


def outgoing_refs(sno_id: int) -> list[int]:
    return _outgoing_refs().get(str(sno_id), [])


@functools.lru_cache(maxsize=1)
def attribute_formula_entries() -> dict[str, list[dict[str, Any]]]:
    """AttributeFormulas.gam.json indexed by entry name.

    Each value is the entry's arRanges list: dicts with nItemPowerRangeStart,
    tValueRange{rangeValue1, rangeValue2}, tFormula{value}.
    """
    _require()
    data = load_json(ATTRIBUTE_FORMULAS_PATH)
    out: dict[str, list[dict[str, Any]]] = {}
    for entry in data["ptData"][0]["tEntries"]:
        name = entry["tHeader"]["szName"]
        out[name] = entry.get("arRanges", [])
    return out


def iter_affix_files() -> Iterator[Path]:
    _require()
    yield from sorted(AFFIX_DIR.glob("*.aff.json"))


@functools.lru_cache(maxsize=1)
def power_formula_tables() -> list[dict[str, Any]]:
    """PowerFormulaTables entries IN FILE ORDER — `Table(N, sLevel)` indexes
    positionally into this list. Verified: entry 34 is SkillRankBonus and
    1.65 * flValue[15] = 4.207, matching the independently-derived rank-15
    Whirlwind scalar (~4.21, KNOWN_GAPS Phase 7.14).

    Each entry: {"name": szName, "values": flValue list (length 151)}.
    """
    _require()
    data = load_json(POWER_FORMULA_TABLES_PATH)
    # unlike AttributeFormulas (tHeader.szName), these entries carry a flat
    # szName alongside an explicit-null tHeader
    return [
        {
            "name": (e.get("tHeader") or {}).get("szName") or e.get("szName"),
            "values": e.get("flValue", []),
        }
        for e in data["ptData"][0]["tEntries"]
    ]


def iter_power_files(prefix: str | None = None) -> Iterator[Path]:
    """Power files, optionally filtered by filename prefix (e.g. 'Barbarian_')."""
    _require()
    pattern = f"{prefix}*.pow.json" if prefix else "*.pow.json"
    yield from sorted(POWER_DIR.glob(pattern))


@functools.lru_cache(maxsize=1)
def data_attributes() -> dict[str, int]:
    """GameBalance/DataAttributes.gam.json — the registry for CUSTOM expansion
    attributes absent from attributes.json (negative eAttribute ids). Maps
    name → eAttribOperator. Caveat established 2026-06-11: this operator is
    the WITHIN-attribute combine rule, NOT pipeline position. Correction
    2026-06-13: the Bucketed_Multiplicative_* family carries op 0 here AND is
    ADDITIVE in pipeline position — Maxroll's current-patch guide confirms
    standard gear crit/vuln/damage-type stats are "Additive Damage[+]" that sum
    into the additive pool. The engine-internal "Multiplicative" in the name is
    legacy; only the op-7 "x%" forms in attributes.json are separate global
    multipliers. (Phil's in-game "x50%" line was the op-7 seal form, not these.)"""
    _require()
    data = load_json(META_DIR / "GameBalance" / "DataAttributes.gam.json")
    return {
        e["szName"]: e.get("eAttribOperator")
        for e in data["ptData"][0]["tEntries"]
        if e.get("szName")
    }
