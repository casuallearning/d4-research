"""Tests for sections.py + template.py."""

from __future__ import annotations

import copy

import pytest

from kb.builder.sections import (
    SectionError,
    find_item,
    get_section,
    remove_item_at_slot,
    replace_item_at_slot,
    set_section,
    supported_sections,
    update_section,
)
from kb.builder.template import (
    generate_build_template,
    generate_paragon_board_template,
)


# ---------- template.py ----------


def test_template_basic_shape():
    b = generate_build_template("Barbarian")
    assert b["class"] == "Barbarian"
    assert len(b["items"]) == 10  # 8 armor + 2 weapons
    assert b["skills"] == []
    assert b["talisman_charms"] == []
    assert b["technique"] is None
    assert b["profile_paragon_data"] == []


def test_template_with_focus_skill_seeds_skills_list():
    b = generate_build_template("Barbarian", focus_skill="Barbarian_Whirlwind")
    assert b["skills"] == ["Barbarian_Whirlwind"]


def test_template_with_starting_aspects():
    b = generate_build_template(
        "Barbarian",
        starting_aspects={"Helm": "legendary_x", "Amulet": "legendary_fireUser_001_x2"},
    )
    helm = next(it for it in b["items"] if it["slot"] == "Helm")
    amulet = next(it for it in b["items"] if it["slot"] == "Amulet")
    assert helm["aspect_id"] == "legendary_x"
    assert amulet["aspect_id"] == "legendary_fireUser_001_x2"


def test_template_with_starting_items():
    b = generate_build_template(
        "Barbarian",
        starting_items={"Helm": "Helm_Unique_Generic_004"},
    )
    helm = next(it for it in b["items"] if it["slot"] == "Helm")
    assert helm["item_id"] == "Helm_Unique_Generic_004"


def test_template_default_item_power_and_ranks():
    b = generate_build_template("Sorcerer")
    helm = next(it for it in b["items"] if it["slot"] == "Helm")
    assert helm["item_power"] == 925
    assert helm["masterwork_rank"] == 12
    assert helm["legendary_rank"] == 16


def test_template_paragon_board():
    pb = generate_paragon_board_template("Paragon_Barb_00", glyph="Rare_024_Strength_Main", glyph_level=130)
    assert pb["id"] == "Paragon_Barb_00"
    assert pb["glyph"] == "Rare_024_Strength_Main"
    assert pb["glyphLevel"] == 130
    assert pb["nodes"] == {}


# ---------- sections.py ----------


@pytest.fixture
def b():
    return generate_build_template(
        "Barbarian",
        starting_items={"Helm": "Helm_Unique_Generic_004"},
        skills=["Barbarian_Whirlwind", "Barbarian_WarCry"],
        technique="Barbarian_WeaponExpertise_2HSword",
    )


def test_get_section_returns_deep_copy(b):
    items = get_section(b, "items")
    assert isinstance(items, list)
    items.append({"slot": "junk"})
    # Mutating the returned list should NOT affect the source build
    assert len(b["items"]) == 10


def test_get_unknown_section_raises(b):
    with pytest.raises(SectionError, match="unknown section"):
        get_section(b, "narnia")


def test_set_section_replaces_value(b):
    out = set_section(b, "skills", ["Barbarian_HotA"])
    assert out["skills"] == ["Barbarian_HotA"]
    assert b["skills"] == ["Barbarian_Whirlwind", "Barbarian_WarCry"]  # original unchanged


def test_set_section_type_check(b):
    with pytest.raises(SectionError, match="expects list"):
        set_section(b, "skills", "not a list")


def test_set_section_with_none_uses_empty_default(b):
    out = set_section(b, "talisman_charms", None)
    assert out["talisman_charms"] == []


def test_update_section_applies_callable(b):
    out = update_section(b, "skills", lambda skills: skills + ["Barbarian_WrathoftheBerserker"])
    assert out["skills"] == ["Barbarian_Whirlwind", "Barbarian_WarCry", "Barbarian_WrathoftheBerserker"]


def test_section_aliases(b):
    # 'skill_bar' is an alias for 'skills'
    s1 = get_section(b, "skills")
    s2 = get_section(b, "skill_bar")
    assert s1 == s2


def test_supported_sections_listed():
    expected = {
        "class", "items", "skills", "skill_bar", "paragon_boards",
        "glyphs", "talisman_charms", "technique",
        "profile_skill_tree", "profile_paragon",
    }
    assert set(supported_sections()) == expected


# Item-level helpers


def test_find_item(b):
    helm = find_item(b, "Helm")
    assert helm is not None
    assert helm["item_id"] == "Helm_Unique_Generic_004"


def test_find_item_not_found(b):
    assert find_item(b, "ImaginarySlot") is None


def test_replace_item_at_slot(b):
    new_helm = {"slot": "Helm", "item_id": "Helm_X", "affixes": [], "tempers": [], "gems": [], "aspect_id": None}
    out = replace_item_at_slot(b, "Helm", new_helm)
    assert next(it for it in out["items"] if it["slot"] == "Helm")["item_id"] == "Helm_X"


def test_replace_item_at_new_slot_appends(b):
    new_item = {"slot": "Talisman_Seal", "item_id": "Talisman_Seal_X", "affixes": [], "tempers": [], "gems": []}
    out = replace_item_at_slot(b, "Talisman_Seal", new_item)
    assert any(it["slot"] == "Talisman_Seal" for it in out["items"])
    assert len(out["items"]) == len(b["items"]) + 1


def test_remove_item_at_slot(b):
    out = remove_item_at_slot(b, "Helm")
    assert not any(it["slot"] == "Helm" for it in out["items"])
    # Original unchanged
    assert any(it["slot"] == "Helm" for it in b["items"])


def test_remove_item_not_found_raises(b):
    with pytest.raises(SectionError, match="not found"):
        remove_item_at_slot(b, "Imaginary")
