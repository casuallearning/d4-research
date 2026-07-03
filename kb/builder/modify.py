"""Build-dict modification primitives for theorycraft.

Pure functions: take a build dict, apply a list of structured modifications,
return the new build dict. Caller pipes the modified build through the
existing aggregator + sim path to see deltas.

API shape — each modification is a dict with `action` + parameters:

    [
        {"action": "swap_aspect",      "slot": "Amulet",      "to": "legendary_barb_117"},
        {"action": "remove_aspect",    "slot": "Helm"},
        {"action": "swap_item",        "slot": "Pants",       "to_item_id": "Pants_Unique_Barb_500"},
        {"action": "set_temper",       "slot": "Weapon_Main",
            "temper": {"affix_id": "Tempered_Generic_CritDamage_Tier3", "values": [0.45]}},
        {"action": "remove_tempers",   "slot": "Boots"},
        {"action": "add_charm",        "charm_id": "Talisman_Charm_Set_Barb_02_03"},
        {"action": "remove_charm",     "charm_id": "Talisman_Charm_Unique_Amulet_Unique_Generic_101"},
        {"action": "set_glyph",        "board": "Paragon_Barb_06", "glyph": "Rare_035_Willpower_Side"},
        {"action": "set_glyph_level",  "board": "Paragon_Barb_06", "level": 130},
        {"action": "set_technique",    "to": "Barbarian_WeaponExpertise_2HMace"},
        {"action": "set_skills",       "skills": ["Barbarian_HotA", "Barbarian_WarCry", ...]},
        {"action": "set_class",        "to": "Sorcerer"},
    ]

Returns a modified DEEP COPY of the input — original is not mutated.

Validation: each action checks its targets exist before applying. Unknown
actions raise `ModifyError` so the caller knows which mod failed.
"""

from __future__ import annotations

import copy
from typing import Any


class ModifyError(Exception):
    """Raised when a modification can't be applied (slot not found, etc.)."""


def _find_item(build: dict, slot: str) -> dict:
    """Return the item dict at the given slot, or raise ModifyError."""
    for it in build.get("items") or []:
        if it.get("slot") == slot:
            return it
    raise ModifyError(f"slot {slot!r} not found in build")


def _find_board(build: dict, board_id: str) -> dict:
    """Return the paragon board dict by ID, or raise ModifyError."""
    for b in build.get("profile_paragon_data") or []:
        if isinstance(b, dict) and b.get("id") == board_id:
            return b
    raise ModifyError(f"paragon board {board_id!r} not found in build")


def _swap_aspect(build: dict, slot: str, to: str | None) -> None:
    item = _find_item(build, slot)
    item["aspect_id"] = to


def _remove_aspect(build: dict, slot: str) -> None:
    item = _find_item(build, slot)
    item["aspect_id"] = None


def _swap_item(build: dict, slot: str, to_item_id: str) -> None:
    item = _find_item(build, slot)
    item["item_id"] = to_item_id


def _set_temper(build: dict, slot: str, temper: dict) -> None:
    item = _find_item(build, slot)
    if not isinstance(temper, dict) or "affix_id" not in temper:
        raise ModifyError(f"set_temper requires temper={{affix_id, values, ...}}, got {temper!r}")
    # Replace the FIRST temper (most items have 1, possibly 2). Caller can
    # use add_temper / clear_tempers + set_temper combos for finer control.
    item.setdefault("tempers", [])
    if item["tempers"]:
        item["tempers"][0] = temper
    else:
        item["tempers"].append(temper)


def _add_temper(build: dict, slot: str, temper: dict) -> None:
    item = _find_item(build, slot)
    if not isinstance(temper, dict) or "affix_id" not in temper:
        raise ModifyError(f"add_temper requires temper={{affix_id, values, ...}}, got {temper!r}")
    item.setdefault("tempers", []).append(temper)


def _remove_tempers(build: dict, slot: str) -> None:
    item = _find_item(build, slot)
    item["tempers"] = []


def _add_charm(build: dict, charm_id: str) -> None:
    build.setdefault("talisman_charms", []).append(charm_id)


def _remove_charm(build: dict, charm_id: str) -> None:
    charms = build.get("talisman_charms") or []
    if charm_id not in charms:
        raise ModifyError(f"charm {charm_id!r} not equipped — can't remove")
    charms.remove(charm_id)
    build["talisman_charms"] = charms


def _set_glyph(build: dict, board_id: str, glyph: str) -> None:
    board = _find_board(build, board_id)
    board["glyph"] = glyph


def _set_glyph_level(build: dict, board_id: str, level: int) -> None:
    board = _find_board(build, board_id)
    if not isinstance(level, int) or level < 0:
        raise ModifyError(f"glyph level must be a non-negative integer, got {level!r}")
    board["glyphLevel"] = level


def _set_technique(build: dict, to: str | None) -> None:
    build["technique"] = to


def _set_skills(build: dict, skills: list[str]) -> None:
    if not isinstance(skills, list):
        raise ModifyError(f"set_skills requires a list, got {type(skills).__name__}")
    build["skills"] = list(skills)


def _set_class(build: dict, to: str) -> None:
    build["class"] = to


_DISPATCH = {
    "swap_aspect":     lambda b, m: _swap_aspect(b, m["slot"], m.get("to")),
    "remove_aspect":   lambda b, m: _remove_aspect(b, m["slot"]),
    "swap_item":       lambda b, m: _swap_item(b, m["slot"], m["to_item_id"]),
    "set_temper":      lambda b, m: _set_temper(b, m["slot"], m["temper"]),
    "add_temper":      lambda b, m: _add_temper(b, m["slot"], m["temper"]),
    "remove_tempers":  lambda b, m: _remove_tempers(b, m["slot"]),
    "add_charm":       lambda b, m: _add_charm(b, m["charm_id"]),
    "remove_charm":    lambda b, m: _remove_charm(b, m["charm_id"]),
    "set_glyph":       lambda b, m: _set_glyph(b, m["board"], m["glyph"]),
    "set_glyph_level": lambda b, m: _set_glyph_level(b, m["board"], int(m["level"])),
    "set_technique":   lambda b, m: _set_technique(b, m.get("to")),
    "set_skills":      lambda b, m: _set_skills(b, m["skills"]),
    "set_class":       lambda b, m: _set_class(b, m["to"]),
}


def modify_build(build: dict, modifications: list[dict]) -> dict:
    """Apply a list of modifications to a build dict, returning a NEW dict.

    Original input is not mutated. If any modification fails, raises
    `ModifyError` with the failing mod's index + the specific reason.
    """
    if not isinstance(modifications, list):
        raise ModifyError(f"modifications must be a list, got {type(modifications).__name__}")

    out = copy.deepcopy(build)
    for i, mod in enumerate(modifications):
        if not isinstance(mod, dict) or "action" not in mod:
            raise ModifyError(f"mod[{i}] must be {{'action': ..., ...}}, got {mod!r}")
        action = mod["action"]
        handler = _DISPATCH.get(action)
        if handler is None:
            raise ModifyError(f"mod[{i}]: unknown action {action!r}. Valid: {sorted(_DISPATCH.keys())}")
        try:
            handler(out, mod)
        except KeyError as e:
            raise ModifyError(f"mod[{i}] action={action!r} missing required field: {e}") from e
        except ModifyError:
            raise
        except Exception as e:
            raise ModifyError(f"mod[{i}] action={action!r} failed: {type(e).__name__}: {e}") from e
    return out


def supported_actions() -> list[str]:
    """List of action names callers can use in modify_build."""
    return sorted(_DISPATCH.keys())
