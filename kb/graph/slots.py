"""Temper slot legality: replace the abstract budget with derived counts.

Chain (2026-06-11): a temper's GROUP comes from its granting manual's name
token (Tempering_<Class|Generic>_<Group>_... — [data: manual item names]);
TemperedItemLabelGroups.gam.json maps groups to allowed item labels [data];
Maxroll's itemTypes decodes labels to gear types [maxroll] (0=any weapon,
28=Gloves, 26=Amulet, 19=Ring, ...). Per-class slot counts for those types
are GAME-KNOWN constants (not in either dump): weapons — Barb 4 (arsenal),
Rogue 3, others 2; gloves 1; amulet 1; rings 2.

Validation anchor: Offensive group → weapons+gloves+amulet+rings → Barb
4+1+1+2 = 8, reproducing the calibrated budget from Phil's build exactly.
"""

from __future__ import annotations

import functools
import json

from .d4data import META_DIR, _require
from .tempers import _manual_gates

# per-class label-0 (weapon/offhand-focus) equip ceilings [game-known +
# PR #35 review d4data census: Spiritborn weapons are all two-handed -> 1;
# Paladin runs weapon+shield (shield is label 15, not 0) -> 1]
WEAPON_SLOTS = {"Barbarian": 4, "Rogue": 3, "Spiritborn": 1, "Paladin": 1}
WEAPON_SLOTS_DEFAULT = 2  # ceiling (wand+focus / 1H+focus); 2H loadouts have 1
# fixed gear slots by label [maxroll itemTypes decode + game-known counts]
_LABEL_SLOTS = {
    0: None,  # any weapon → class-dependent
    28: 1,  # Gloves
    26: 1,  # Amulet
    19: 2,  # Rings
    16: 1,  # Helm
    17: 1,  # ChestArmor
    30: 1,  # Legs
    29: 1,  # Boots
    15: 0,  # Shield — class-dependent (0 for non-shield classes; Paladin 1)
    # [maxroll itemTypes: label→type membership decoded 2026-06-11]
}
_SHIELD_CLASSES = {"Paladin": 1, "Necromancer": 1}  # [d4data census: Necro
# shields real (93 items) — PR #35 review]

_GROUP_TOKENS = ("Offensive", "Defensive", "Utility", "Mobility", "Resource",
                 "Weapons", "Weapon")  # manuals use SINGULAR _Weapon_ (150
# manuals; the gam group is plural — PR #35 review D3)


@functools.lru_cache(maxsize=1)
def label_groups() -> dict[str, list[int]]:
    _require()
    data = json.loads((META_DIR / "GameBalance" / "TemperedItemLabelGroups.gam.json").read_text())
    out = {}
    for e in data["ptData"][0]["tEntries"]:
        name = (e.get("tHeader") or {}).get("szName") or e.get("szName")
        out[name] = e.get("arAllowedItemLabels") or []
    return out


def temper_group(affix_name: str) -> str | None:
    """Group from the granting manual's name token; None when underivable
    (counted by callers, never guessed)."""
    gates = _manual_gates().get(affix_name) or []
    for gate in gates:
        for token in _GROUP_TOKENS:
            if f"_{token}_" in gate.recipe_name:
                return "Weapons" if token == "Weapon" else token
    return None


def temper_slot_budget(affix_name: str, class_name: str) -> tuple[int | None, str]:
    """(slot count, provenance) for one temper on one class. None = group or
    label coverage underivable — caller falls back to the calibrated budget."""
    group = temper_group(affix_name)
    if group is None:
        return None, "group-underivable"
    labels = label_groups().get(group)
    if not labels:
        return None, f"group {group}: no label list"
    total = 0
    unmapped = []
    for label in labels:
        if label == 0:
            total += WEAPON_SLOTS.get(class_name, WEAPON_SLOTS_DEFAULT)
        elif label == 15:
            total += _SHIELD_CLASSES.get(class_name, 0)
        elif label in _LABEL_SLOTS and _LABEL_SLOTS[label] is not None:
            total += _LABEL_SLOTS[label]
        else:
            unmapped.append(label)
    provenance = (
        f"data:manual-group({group})+labels{labels}"
        + (f"+unmapped{unmapped}" if unmapped else "")
        + f"; weapons={WEAPON_SLOTS.get(class_name, WEAPON_SLOTS_DEFAULT)} [game-known]"
    )
    return total, provenance


def label_capacity(label: int, class_name: str) -> int:
    if label == 0:
        return WEAPON_SLOTS.get(class_name, WEAPON_SLOTS_DEFAULT)
    if label == 15:
        return _SHIELD_CLASSES.get(class_name, 0)
    return _LABEL_SLOTS.get(label) or 0


def temper_label_capacities(affix_name: str, class_name: str) -> dict[int, int] | None:
    """Per-label slot capacities for one temper, or None when underivable."""
    group = temper_group(affix_name)
    if group is None:
        return None
    labels = label_groups().get(group)
    if not labels:
        return None
    return {l: label_capacity(l, class_name) for l in labels}


def pair_allocation(
    payoff: str, cap: str, class_name: str
) -> tuple[int, int] | None:
    """Joint max instances for (payoff, cap) tempers under SHARED label
    capacities (groups overlap — e.g. the amulet is in every non-weapon
    group; PR #35 review D1). Payoff fills its exclusive labels first, then
    shared; cap takes what remains in its labels."""
    p = temper_label_capacities(payoff, class_name)
    c = temper_label_capacities(cap, class_name)
    if p is None or c is None:
        return None
    used: dict[int, int] = {}
    p_n = 0
    for label in sorted(p, key=lambda l: l in c):  # exclusive labels first
        take = p[label]
        used[label] = take
        p_n += take
    c_n = sum(max(0, c[label] - used.get(label, 0)) for label in c)
    return p_n, c_n
