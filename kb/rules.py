"""Hand-coded D4 game rules not present in the d4data dump.

Slot counts, weapon-slot validity, gem socket counts per slot. These are the
constants that the validator enforces alongside the d4data-driven checks.
"""

from __future__ import annotations

# Standard slot counts in a player loadout.
SLOT_COUNTS: dict[str, int] = {
    "Helm": 1,
    "Chest": 1,
    "Gloves": 1,
    "Pants": 1,
    "Boots": 1,
    "Amulet": 1,
    "Ring": 2,
    # weapons handled separately via WEAPON_RULES
}

# Item types that count as "armor" (defense slots).
ARMOR_TYPES: set[str] = {"Helm", "Chest", "Gloves", "Pants", "Boots"}

# Item types that count as "jewelry".
JEWELRY_TYPES: set[str] = {"Amulet", "Ring"}

# 1H weapon types.
ONE_HANDED_WEAPONS: set[str] = {"Sword", "Axe", "Mace", "Dagger", "Wand", "Flail"}

# 2H weapon types.
TWO_HANDED_WEAPONS: set[str] = {
    "TwoHandedSword",
    "TwoHandedAxe",
    "TwoHandedMace",
    "Polearm",
    "Staff",
    "Scythe",
    "Bow",
    "Crossbow",
}

# Off-hand types (paired with a 1H main hand).
OFFHAND_TYPES: set[str] = {"Shield", "Quiver", "Focus"}

# Class → eligible weapon configs.
# Each tuple is (config_name, allowed_main_types, allowed_off_types_or_None).
# None for off means "no off-hand" (used by pure 2H).
WEAPON_CONFIGS_BY_CLASS: dict[str, list[tuple[str, set[str], set[str] | None]]] = {
    "Barbarian": [
        ("dual_wield_1h", ONE_HANDED_WEAPONS, ONE_HANDED_WEAPONS),  # Barb has Arsenal
        ("two_handed", TWO_HANDED_WEAPONS, None),
    ],
    "Sorcerer": [
        ("wand_focus", {"Wand"}, {"Focus"}),
        ("two_handed", {"Staff"}, None),
    ],
    "Necromancer": [
        ("wand_focus", {"Wand", "Sword", "Dagger"}, {"Focus", "Shield"}),
        ("two_handed", {"Scythe", "TwoHandedSword", "TwoHandedAxe", "TwoHandedMace"}, None),
    ],
    "Druid": [
        ("one_offhand", {"Mace", "Sword", "Dagger"}, {"Focus", "Shield"}),
        ("two_handed", {"Staff", "TwoHandedAxe", "TwoHandedMace", "Polearm"}, None),
    ],
    "Rogue": [
        ("dual_1h", {"Sword", "Dagger"}, {"Sword", "Dagger"}),
        ("ranged", {"Bow", "Crossbow"}, None),
    ],
    "Spiritborn": [
        ("polearm", {"Polearm"}, None),
        ("staff", {"Staff"}, None),
        ("dual_glaive", {"Glaive"}, {"Glaive"}),  # placeholder; SB weapon types TBD per d4data
    ],
    "Paladin": [
        ("sword_shield", {"Sword", "Mace"}, {"Shield"}),
        ("two_handed", {"TwoHandedSword", "TwoHandedMace", "Polearm"}, None),
    ],
    "Warlock": [
        ("wand_focus", {"Wand", "Dagger"}, {"Focus"}),
        ("two_handed", {"Staff", "Scythe"}, None),
    ],
}

# Gem socket counts per item slot at endgame (community-known).
GEMS_PER_SLOT: dict[str, int] = {
    "Helm": 1,
    "Chest": 2,
    "Pants": 2,
    "Amulet": 0,  # amulets carry 1 aspect, no gem socket in current patch
    "Ring": 1,
    # Weapon socket counts depend on item type — handled at validation time
    # against the item's d4data ptSocketedEffects when needed.
}

# Maximum tempers per item type (LoH baseline; expand if patch changes).
TEMPERS_PER_ITEM_TYPE: dict[str, int] = {
    # Armor: 2 tempers each
    "Helm": 2,
    "Chest": 2,
    "Gloves": 2,
    "Pants": 2,
    "Boots": 2,
    "Amulet": 2,
    "Ring": 2,
    # Weapons: 2 tempers (1H) or 2 tempers (2H) — unified baseline
    "Sword": 2,
    "Axe": 2,
    "Mace": 2,
    "Dagger": 2,
    "Wand": 2,
    "TwoHandedSword": 2,
    "TwoHandedAxe": 2,
    "TwoHandedMace": 2,
    "Polearm": 2,
    "Staff": 2,
    "Scythe": 2,
    "Bow": 2,
    "Crossbow": 2,
    "Shield": 2,
    "Focus": 2,
    "Quiver": 2,
}

# Total expected unique-item slots: 6 armor + 1 amulet + 2 rings + weapons.
# Weapons are validated dynamically against WEAPON_CONFIGS_BY_CLASS.

# Number of paragon boards a player can equip at endgame.
MAX_PARAGON_BOARDS = 5

# Number of glyph slots per board (community-known: 1 per board).
GLYPH_SOCKETS_PER_BOARD = 1
