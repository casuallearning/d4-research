"""Tests for the build-dict modify primitive."""

from __future__ import annotations

import copy

import pytest

from kb.builder.modify import ModifyError, modify_build, supported_actions


@pytest.fixture
def base_build() -> dict:
    return {
        "class": "Barbarian",
        "items": [
            {
                "slot": "Helm",
                "item_id": "Helm_Unique_Generic_004",
                "affixes": [],
                "tempers": [{"affix_id": "Tempered_Generic_Armor_Tier3", "values": [3160]}],
                "gems": [],
                "aspect_id": None,
                "item_power": 925,
                "masterwork_rank": 25,
            },
            {
                "slot": "Weapon_Main",
                "item_id": "2HMace_Legendary_Generic_006",
                "affixes": [],
                "tempers": [{"affix_id": "Tempered_Generic_Overpower_DamagePerStack_Tier3", "values": [0.30]}],
                "gems": [],
                "aspect_id": "legendary_necro_109",  # Tidal Echo
                "item_power": 925,
                "masterwork_rank": 25,
            },
        ],
        "skills": ["Barbarian_Whirlwind", "Barbarian_WarCry"],
        "paragon_boards": [],
        "glyphs": {},
        "talisman_charms": ["Talisman_Charm_Unique_Amulet_Unique_Generic_101"],
        "technique": "Barbarian_WeaponExpertise_2HSword",
        "profile_skill_tree_data": {},
        "profile_paragon_data": [
            {"id": "Paragon_Barb_00", "nodes": {"1": 1}, "glyph": "Rare_024_Strength_Main", "glyphLevel": 100},
        ],
    }


def test_modify_does_not_mutate_input(base_build):
    snapshot = copy.deepcopy(base_build)
    modify_build(base_build, [{"action": "swap_aspect", "slot": "Helm", "to": "legendary_x"}])
    assert base_build == snapshot, "modify_build mutated its input"


def test_swap_aspect(base_build):
    out = modify_build(base_build, [{"action": "swap_aspect", "slot": "Helm", "to": "legendary_barb_001"}])
    helm = next(it for it in out["items"] if it["slot"] == "Helm")
    assert helm["aspect_id"] == "legendary_barb_001"


def test_remove_aspect(base_build):
    out = modify_build(base_build, [{"action": "remove_aspect", "slot": "Weapon_Main"}])
    w = next(it for it in out["items"] if it["slot"] == "Weapon_Main")
    assert w["aspect_id"] is None


def test_swap_item(base_build):
    out = modify_build(base_build, [{"action": "swap_item", "slot": "Helm", "to_item_id": "Helm_Unique_Barb_500"}])
    helm = next(it for it in out["items"] if it["slot"] == "Helm")
    assert helm["item_id"] == "Helm_Unique_Barb_500"


def test_set_temper_replaces_first(base_build):
    out = modify_build(base_build, [{
        "action": "set_temper", "slot": "Weapon_Main",
        "temper": {"affix_id": "Tempered_CritDamage_Greater_Tier3", "values": [0.45]},
    }])
    w = next(it for it in out["items"] if it["slot"] == "Weapon_Main")
    assert w["tempers"][0]["affix_id"] == "Tempered_CritDamage_Greater_Tier3"
    assert w["tempers"][0]["values"] == [0.45]


def test_add_temper_appends(base_build):
    out = modify_build(base_build, [{
        "action": "add_temper", "slot": "Helm",
        "temper": {"affix_id": "Tempered_Bonus_Tier3", "values": [0.20]},
    }])
    h = next(it for it in out["items"] if it["slot"] == "Helm")
    assert len(h["tempers"]) == 2


def test_remove_tempers(base_build):
    out = modify_build(base_build, [{"action": "remove_tempers", "slot": "Helm"}])
    h = next(it for it in out["items"] if it["slot"] == "Helm")
    assert h["tempers"] == []


def test_add_remove_charm(base_build):
    out = modify_build(base_build, [
        {"action": "add_charm", "charm_id": "Talisman_Charm_Set_Barb_01_05"},
        {"action": "remove_charm", "charm_id": "Talisman_Charm_Unique_Amulet_Unique_Generic_101"},
    ])
    assert "Talisman_Charm_Set_Barb_01_05" in out["talisman_charms"]
    assert "Talisman_Charm_Unique_Amulet_Unique_Generic_101" not in out["talisman_charms"]


def test_set_glyph_and_level(base_build):
    out = modify_build(base_build, [
        {"action": "set_glyph", "board": "Paragon_Barb_00", "glyph": "Rare_999_X"},
        {"action": "set_glyph_level", "board": "Paragon_Barb_00", "level": 130},
    ])
    b = out["profile_paragon_data"][0]
    assert b["glyph"] == "Rare_999_X"
    assert b["glyphLevel"] == 130


def test_set_technique(base_build):
    out = modify_build(base_build, [{"action": "set_technique", "to": "Barbarian_WeaponExpertise_2HMace"}])
    assert out["technique"] == "Barbarian_WeaponExpertise_2HMace"


def test_set_skills(base_build):
    out = modify_build(base_build, [{"action": "set_skills", "skills": ["Barbarian_HotA", "Barbarian_WarCry"]}])
    assert out["skills"] == ["Barbarian_HotA", "Barbarian_WarCry"]


def test_set_class(base_build):
    out = modify_build(base_build, [{"action": "set_class", "to": "Sorcerer"}])
    assert out["class"] == "Sorcerer"


def test_chain_of_modifications(base_build):
    out = modify_build(base_build, [
        {"action": "swap_aspect", "slot": "Helm", "to": "legendary_barb_005"},
        {"action": "set_temper", "slot": "Helm", "temper": {"affix_id": "Tempered_Damage_Tier3", "values": [0.10]}},
        {"action": "set_glyph_level", "board": "Paragon_Barb_00", "level": 150},
    ])
    h = next(it for it in out["items"] if it["slot"] == "Helm")
    assert h["aspect_id"] == "legendary_barb_005"
    assert h["tempers"][0]["affix_id"] == "Tempered_Damage_Tier3"
    assert out["profile_paragon_data"][0]["glyphLevel"] == 150


def test_unknown_action_raises(base_build):
    with pytest.raises(ModifyError, match="unknown action"):
        modify_build(base_build, [{"action": "abracadabra", "slot": "Helm"}])


def test_missing_slot_raises(base_build):
    with pytest.raises(ModifyError, match="slot 'Pants' not found"):
        modify_build(base_build, [{"action": "swap_aspect", "slot": "Pants", "to": "x"}])


def test_remove_charm_not_present_raises(base_build):
    with pytest.raises(ModifyError, match="not equipped"):
        modify_build(base_build, [{"action": "remove_charm", "charm_id": "Talisman_Charm_NotIn_Build"}])


def test_supported_actions_is_complete():
    expected = {
        "swap_aspect", "remove_aspect", "swap_item",
        "set_temper", "add_temper", "remove_tempers",
        "add_charm", "remove_charm",
        "set_glyph", "set_glyph_level",
        "set_technique", "set_skills", "set_class",
    }
    assert set(supported_actions()) == expected
