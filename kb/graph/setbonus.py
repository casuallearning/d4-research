"""SetItemBonus loader — talisman-set piece-count gates (2/3/5pc thresholds).

Closes the gap that cost two wrong verdicts in the 2026-07-02 verification
batch: the set-chain scoring priced set bonuses WITHOUT their piece cost, so a
5pc capstone (Kwatli's Grace / Talisman_Spirit_04 bonus _03; Everflame's 5pc
Overheat) read as an independently-equippable charm.

The thresholds live in `base/meta/SetItemBonus/*.set.json` (SNO group 109) —
the type talisman.py's docstring called "not in the dump". It IS in the vendor
d4data clone, but the clone is a SPARSE checkout that doesn't materialize this
directory, so read via `git show HEAD:<path>` (reprice.py's `_git` idiom). If
the files are ever checked out into the working tree, a plain glob is used
instead — no behavior change either way.

Each *.set.json:
  __snoID__: set sno (== the SetItemBonus sno used as a Set_Item_Count nParam)
  ptTiers[]: {nRequired: 2|3|5, snoAffix: {name, __raw__ (affix sno)}}
"""

from __future__ import annotations

import functools
import json
import subprocess
from dataclasses import dataclass
from typing import Iterator

from .d4data import D4DATA_ROOT, _require

SETITEMBONUS_REPO_SUBDIR = "json/base/meta/SetItemBonus"
SETITEMBONUS_DIR = D4DATA_ROOT / "json" / "base" / "meta" / "SetItemBonus"


@dataclass(frozen=True)
class SetBonusGate:
    """One SetBonusTier: the piece count required to activate a set-power tier."""

    set_name: str  # SetItemBonus file stem, e.g. "Talisman_Spirit_04"
    set_sno: int | None  # __snoID__ (== the Set_Item_Count condition nParam)
    affix_name: str | None  # tier affix/power name, e.g. Talisman_SetPower_Spirit04_03
    affix_sno: int | None  # snoAffix.__raw__
    required: int | None  # nRequired: charms to activate this tier (2|3|5)


def _git(args: list[str]) -> str:
    """Run git against the vendor clone. Group 109 lives ONLY here (it's
    sparse-excluded from the working tree), so if this fails the scoring path
    has no gates — fail loud and name both resolution paths (materialized dir
    vs git clone) rather than surfacing a bare CalledProcessError (PR #76
    Copilot)."""
    try:
        return subprocess.run(
            ["git", "-C", str(D4DATA_ROOT)] + args,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise FileNotFoundError(
            f"SetItemBonus group 109 (piece-gates) is unreadable: "
            f"{SETITEMBONUS_DIR} is not materialized in the working tree AND "
            f"`git -C {D4DATA_ROOT} {' '.join(args)}` failed ({exc}). Resolve "
            f"by EITHER checking the SetItemBonus dir out into the working tree, "
            f"OR making vendor/d4data a git clone "
            f"(git clone https://github.com/DiabloTools/d4data vendor/d4data)."
        ) from exc


def _iter_set_files() -> Iterator[tuple[str, str]]:
    """(set_name, raw_json) for every *.set.json — the working tree if the dir
    is materialized, else the vendor git (sparse checkouts exclude group 109).
    No-silent-caps: every tracked *.set.json is yielded, incl. `Axe Bad Data`."""
    if SETITEMBONUS_DIR.is_dir():
        for path in sorted(SETITEMBONUS_DIR.glob("*.set.json")):
            yield path.name.removesuffix(".set.json"), path.read_text()
        return
    listing = _git(["ls-files", "-z", f"{SETITEMBONUS_REPO_SUBDIR}/"])
    for repo_path in sorted(p for p in listing.split("\0") if p):
        if not repo_path.endswith(".set.json"):
            continue
        name = repo_path.rsplit("/", 1)[1].removesuffix(".set.json")
        yield name, _git(["show", f"HEAD:{repo_path}"])


@dataclass(frozen=True)
class SetBonusData:
    gates: tuple[SetBonusGate, ...]
    file_names: tuple[str, ...]  # every *.set.json read, incl. empty/junk sets


@functools.lru_cache(maxsize=1)
def _load() -> SetBonusData:
    """Read every SetItemBonus file ONCE, capturing both the tier gates and the
    full list of files seen. A tier with a null nRequired or snoAffix is KEPT
    (fields None) and an empty/junk set (e.g. `Axe Bad Data`) still lands in
    file_names — so nothing vanishes silently and callers can prove no tracked
    file was skipped (PR #76 Copilot)."""
    _require()
    gates: list[SetBonusGate] = []
    names: list[str] = []
    for set_name, raw in _iter_set_files():
        names.append(set_name)
        data = json.loads(raw)
        set_sno = data.get("__snoID__")
        for tier in data.get("ptTiers") or []:
            aff = tier.get("snoAffix") or {}
            gates.append(
                SetBonusGate(
                    set_name=set_name,
                    set_sno=set_sno,
                    affix_name=aff.get("name"),
                    affix_sno=aff.get("__raw__"),
                    required=tier.get("nRequired"),
                )
            )
    return SetBonusData(tuple(gates), tuple(names))


def load_set_bonus_gates() -> list[SetBonusGate]:
    """Every set-bonus tier gate across all SetItemBonus files [data]."""
    return list(_load().gates)


def set_bonus_file_names() -> tuple[str, ...]:
    """Every *.set.json read (by stem), incl. empty/junk sets — lets callers
    assert no tracked file was silently skipped."""
    return _load().file_names


@functools.lru_cache(maxsize=1)
def required_by_affix_name() -> dict[str, int]:
    """Tier affix/power name -> required piece count (the join key
    collect_set_tiers and scan_set_tier_mults use; both key on the SetPower
    name, which equals snoAffix.name)."""
    return {
        g.affix_name: g.required
        for g in load_set_bonus_gates()
        if g.affix_name is not None and g.required is not None
    }


@functools.lru_cache(maxsize=1)
def required_by_affix_sno() -> dict[int, int]:
    """Tier affix sno -> required piece count (belt-and-suspenders fallback for
    any name-casing drift between the affix file stem and snoAffix.name)."""
    return {
        g.affix_sno: g.required
        for g in load_set_bonus_gates()
        if g.affix_sno is not None and g.required is not None
    }


def required_pieces(affix_name: str, affix_sno: int | None = None) -> int | None:
    """Piece count gating a set-power tier, or None if the tier is ungated in
    group 109 (the 14 Small_* tiers with no SetItemBonus ref)."""
    hit = required_by_affix_name().get(affix_name)
    if hit is None and affix_sno is not None:
        hit = required_by_affix_sno().get(affix_sno)
    return hit
