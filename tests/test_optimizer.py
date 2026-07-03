"""Tests for kb/builder/optimizer.py — Phase 9 two-stage swap search.

Heavy catalog walks (full optimize_swap) take seconds because of real Maxroll
data — we test the helpers directly to keep the unit suite fast. End-to-end
coverage comes from integration tests.
"""

from __future__ import annotations

from kb.build import Build, ItemSpec
from kb.builder.objective import Objective, parse_goal
from kb.builder.optimizer import _replace_aspect, _replace_item


def test_parse_goal_known_aliases():
    assert parse_goal("bossing") == Objective.SINGLE_HIT_NUKE
    assert parse_goal("speedfarm") == Objective.SUSTAINED_DPS
    assert parse_goal("OP burst") == Objective.OP_BURST
    assert parse_goal("tank") == Objective.TANK


def test_parse_goal_substring_match():
    assert parse_goal("I want pit push for season 13") == Objective.SUSTAINED_DPS
    assert parse_goal("max nuke please") == Objective.SINGLE_HIT_NUKE


def test_parse_goal_unknown_falls_back_to_nuke():
    assert parse_goal("vibes") == Objective.SINGLE_HIT_NUKE
    assert parse_goal("") == Objective.SINGLE_HIT_NUKE


def test_replace_aspect_swaps_only_target_slot():
    build = Build(class_="Barbarian", items=[
        ItemSpec(slot="Helm", item_id="h", aspect_id="old_helm_aspect"),
        ItemSpec(slot="Chest", item_id="c", aspect_id="old_chest_aspect"),
    ])
    new_build = _replace_aspect(build, "Helm", "new_helm_aspect")
    helm = next(it for it in new_build.items if it.slot == "Helm")
    chest = next(it for it in new_build.items if it.slot == "Chest")
    assert helm.aspect_id == "new_helm_aspect"
    assert chest.aspect_id == "old_chest_aspect"


def test_replace_aspect_preserves_item_id_and_affixes():
    build = Build(class_="Barbarian", items=[
        ItemSpec(slot="Helm", item_id="my_helm", aspect_id="old", affixes=["a1", "a2"]),
    ])
    new_build = _replace_aspect(build, "Helm", "new")
    helm = next(it for it in new_build.items if it.slot == "Helm")
    assert helm.item_id == "my_helm"
    assert helm.affixes == ["a1", "a2"]


def test_replace_item_preserves_aspect():
    build = Build(class_="Barbarian", items=[
        ItemSpec(slot="Helm", item_id="old_id", aspect_id="my_aspect"),
    ])
    new_build = _replace_item(build, "Helm", "new_id")
    helm = next(it for it in new_build.items if it.slot == "Helm")
    assert helm.item_id == "new_id"
    assert helm.aspect_id == "my_aspect"


def test_replace_aspect_returns_none_when_slot_absent():
    build = Build(class_="Barbarian", items=[
        ItemSpec(slot="Helm", item_id="h"),
    ])
    assert _replace_aspect(build, "Pants", "new_aspect") is None


def test_replace_item_returns_none_when_slot_absent():
    build = Build(class_="Barbarian", items=[
        ItemSpec(slot="Helm", item_id="h"),
    ])
    assert _replace_item(build, "Pants", "new_item") is None
