"""Lazy d4data catalog — parses game JSON on demand, caches in-process.

The d4data dump has ~28k JSON files. Eager-load is slow (~30-60s) and most calls
only need a handful of items. We build a filename → path index on first access,
then load individual files lazily and cache them.

Public API:
  - items()                         iterate item ids (file basenames sans .itm.json)
  - get_item(name) -> dict | None
  - get_affix(name) -> dict | None
  - get_item_type(name) -> dict | None
  - get_player_class(name) -> dict | None
  - all_player_classes() -> list[dict]
  - resolve_class_index(idx) -> str  # fUsableByClass index → class display name
  - item_slot(item) -> str           # convenience: snoItemType.name
  - affix_allowed_classes(affix) -> set[str]
"""

from __future__ import annotations

import functools
import json
from pathlib import Path
from typing import Iterator

from .db import REPO_ROOT

D4DATA_ROOT = REPO_ROOT / "vendor" / "d4data" / "json" / "base" / "meta"

_GROUP_DIRS = {
    "Item": ".itm.json",
    "Affix": ".aff.json",
    "ItemType": ".itt.json",
    "Power": ".pow.json",
    "Aspect": ".asp.json",
    "ParagonBoard": ".pbd.json",
    "ParagonNode": ".pgn.json",
    "ParagonGlyph": ".gph.json",
    "ParagonGlyphAffix": ".gaf.json",
    "PlayerClass": ".pcl.json",
    "SkillKit": ".skk.json",
}


@functools.lru_cache(maxsize=None)
def _index(group: str) -> dict[str, Path]:
    """Build {basename_without_suffix: full_path} for every file in a group dir."""
    suffix = _GROUP_DIRS[group]
    out: dict[str, Path] = {}
    group_dir = D4DATA_ROOT / group
    if not group_dir.is_dir():
        return out
    for p in group_dir.iterdir():
        name = p.name
        if name.endswith(suffix):
            out[name[: -len(suffix)]] = p
    return out


@functools.lru_cache(maxsize=4096)
def _load(group: str, name: str) -> dict | None:
    idx = _index(group)
    path = idx.get(name)
    if path is None:
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def items() -> Iterator[str]:
    return iter(_index("Item").keys())


def affixes() -> Iterator[str]:
    return iter(_index("Affix").keys())


def get_item(name: str) -> dict | None:
    return _load("Item", name)


def get_affix(name: str) -> dict | None:
    return _load("Affix", name)


def get_item_type(name: str) -> dict | None:
    return _load("ItemType", name)


def get_player_class(name: str) -> dict | None:
    return _load("PlayerClass", name)


def all_player_classes() -> list[dict]:
    return [get_player_class(n) for n in sorted(_index("PlayerClass").keys()) if get_player_class(n)]


# fUsableByClass / fAllowedForPlayerClass class-index ordering.
# Confirmed by sorting PlayerClass files (alphabetical). This is the canonical
# mapping the d4data dump uses; we'll cross-check at first import.
_CLASS_BY_INDEX: list[str] | None = None


_CANONICAL_CLASSES = {
    "Barbarian", "Sorcerer", "Necromancer", "Druid", "Rogue",
    "Spiritborn", "Paladin", "Warlock",
}


def _build_class_index() -> list[str]:
    """Scan PlayerClass/ to derive the canonical class index ordering used by
    fUsableByClass arrays. Returns the list of class display names in order.

    Filters out non-class noise files (e.g., 'Axe Bad Data.pcl.json' present in
    some d4data dumps). The current vendored dump pre-dates Lord of Hatred and
    does not include Warlock; that class will be missing from the index until
    the dump is refreshed.
    """
    pc_files = sorted(
        n for n in _index("PlayerClass").keys() if n in _CANONICAL_CLASSES
    )
    return pc_files


def class_index_order() -> list[str]:
    global _CLASS_BY_INDEX
    if _CLASS_BY_INDEX is None:
        _CLASS_BY_INDEX = _build_class_index()
    return _CLASS_BY_INDEX


def resolve_class_index(idx: int) -> str | None:
    order = class_index_order()
    if 0 <= idx < len(order):
        return order[idx]
    return None


def usable_by_classes(class_bool_array: list[int]) -> set[str]:
    """Convert an fUsableByClass / fAllowedForPlayerClass [0/1, ...] array
    to the set of class display names that flag is true for."""
    out: set[str] = set()
    for i, flag in enumerate(class_bool_array or []):
        if flag:
            cls = resolve_class_index(i)
            if cls:
                out.add(cls)
    return out


def item_slot(item: dict) -> str | None:
    """Get the canonical slot/item-type name for an item (e.g. 'Helm', 'Axe')."""
    sno = item.get("snoItemType")
    if sno and isinstance(sno, dict):
        return sno.get("name")
    return None


def affix_allowed_slots(affix: dict) -> set[str]:
    """Resolve arAllowedItemLabels SNO refs to slot/item-type names.

    A 0-length list means 'unrestricted by slot' per d4data convention.
    """
    labels = affix.get("arAllowedItemLabels") or []
    out: set[str] = set()
    for ref in labels:
        if isinstance(ref, dict):
            n = ref.get("name")
            if n:
                out.add(n)
    return out


def affix_allowed_classes(affix: dict) -> set[str]:
    return usable_by_classes(affix.get("fAllowedForPlayerClass") or [])


def item_allowed_classes(item: dict) -> set[str]:
    return usable_by_classes(item.get("fUsableByClass") or [])


def affix_inherent_names(item: dict) -> list[str]:
    """Return the affix names from arInherentAffixes."""
    return [ref.get("name") for ref in (item.get("arInherentAffixes") or []) if isinstance(ref, dict) and ref.get("name")]


def affix_forced_names(item: dict) -> list[str]:
    return [ref.get("name") for ref in (item.get("arForcedAffixes") or []) if isinstance(ref, dict) and ref.get("name")]


def class_weapon_types(class_name: str) -> set[str]:
    """Return the set of weapon ItemType names this class is allowed to equip,
    derived from `arWeaponExpertiseData` in the PlayerClass JSON.

    Supersedes the hand-coded `WEAPON_CONFIGS_BY_CLASS` set membership — the
    data dump knows which weapons each class has expertise in, so we don't
    maintain that ourselves. Hand-coded configs still drive the 1H/2H/offhand
    *structural* validation; this function tells us "is X weapon legal for
    class Y at all."

    Note: PlayerClass files contain a `t<ClassName>Data` slot per class but
    the names are abbreviated inconsistently (Barbarian→tBarbData,
    Necromancer→tNecroData, but Sorcerer→tSorcererData etc.). We scan all
    `t.*Data` keys and use whichever has `arWeaponExpertiseData` populated.
    """
    pc = get_player_class(class_name)
    if pc is None:
        return set()
    out: set[str] = set()
    for k, v in pc.items():
        if not (isinstance(k, str) and k.startswith("t") and k.endswith("Data")):
            continue
        if not isinstance(v, dict):
            continue
        we_list = v.get("arWeaponExpertiseData")
        if not we_list:
            continue
        for entry in we_list:
            if not isinstance(entry, dict):
                continue
            sno = entry.get("snoItemType")
            if isinstance(sno, dict) and sno.get("name"):
                out.add(sno["name"])
            sno2 = entry.get("snoAdditionalItemType")
            if isinstance(sno2, dict) and sno2.get("name"):
                out.add(sno2["name"])
    return out
