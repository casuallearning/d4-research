"""Build template generator.

`generate_build_template(class_, focus_skill=None, ...)` returns a valid empty
Build dict with all 12 slots scaffolded, ready to fill in. Used for theorycraft
sessions where you're starting fresh OR for the real-build override pattern
(template → section_set everywhere → save).
"""

from __future__ import annotations

import copy

# Standard slot list used across classes. Weapon slots vary by class but the
# generic 12-slot armor + ring + amulet skeleton is universal.
_DEFAULT_SLOTS = [
    "Helm", "Chest", "Gloves", "Pants", "Boots",
    "Amulet", "Ring1", "Ring2",
    "Weapon_Main", "Weapon_Off",
    # Talisman slots (LoH 3.0+) — caller fills via talisman_charms list
    # Weapon_Alt slots (Heavenly Strength swap-set) — caller adds if applicable
]


def _empty_item(slot: str, item_id: str = "", aspect_id: str | None = None) -> dict:
    """An empty item dict at a slot, structurally valid for the aggregator."""
    return {
        "slot": slot,
        "item_id": item_id,
        "affixes": [],
        "tempers": [],
        "gems": [],
        "aspect_id": aspect_id,
        "item_power": 925,
        "legendary_rank": 16,
        "masterwork_rank": 12,
    }


def generate_build_template(
    class_: str,
    focus_skill: str | None = None,
    starting_aspects: dict[str, str] | None = None,
    starting_items: dict[str, str] | None = None,
    skills: list[str] | None = None,
    technique: str | None = None,
) -> dict:
    """Return a valid empty Build dict ready to populate.

    Args:
      class_: D4 class name (Barbarian, Sorcerer, etc.)
      focus_skill: optional primary skill (used for skills list default)
      starting_aspects: {slot: aspect_id} pairs to pre-populate
      starting_items: {slot: item_id} pairs to pre-populate
      skills: list of skill IDs for the bar (overrides focus_skill default)
      technique: optional Weapon Expertise / Technique ID

    Returns a Build dict with all 10 standard gear slots scaffolded, empty
    talisman_charms list, empty paragon, etc. Pipe through Build.from_dict
    or pass directly to d4_simulate_build / d4_validate_build.
    """
    starting_aspects = starting_aspects or {}
    starting_items = starting_items or {}

    items = []
    for slot in _DEFAULT_SLOTS:
        items.append(_empty_item(
            slot,
            item_id=starting_items.get(slot, ""),
            aspect_id=starting_aspects.get(slot),
        ))

    final_skills = list(skills) if skills else ([focus_skill] if focus_skill else [])

    return {
        "class": class_,
        "items": items,
        "skills": final_skills,
        "paragon_boards": [],
        "glyphs": {},
        "talisman_charms": [],
        "technique": technique,
        "profile_skill_tree_data": {},
        "profile_paragon_data": [],
    }


def generate_paragon_board_template(
    board_id: str,
    glyph: str | None = None,
    glyph_level: int = 100,
    rotation: int = 0,
) -> dict:
    """Return an empty paragon board dict (for profile_paragon_data list).

    The `nodes` field starts empty — caller fills in {local_idx: 1} pairs
    for each activated node. Glyph fields default to a Lv100 socket.
    """
    return {
        "id": board_id,
        "nodes": {},
        "glyph": glyph,
        "glyphLevel": glyph_level,
        "rotation": rotation,
        "position": {"x": 0, "y": 0},
    }
