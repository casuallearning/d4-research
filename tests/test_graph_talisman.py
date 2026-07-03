"""Talisman set + condition passes against real d4data (self-skips without it)."""

from __future__ import annotations

import collections

import pytest

from kb.graph.conditions import (
    CONDITION_DIR,
    load_condition,
    parse_condition_file,
    set_item_thresholds,
)
from kb.graph.d4data import have_d4data
from kb.graph.talisman import collect_seal_affixes, collect_set_tiers

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def tiers():
    return collect_set_tiers()


@pytest.fixture(scope="module")
def seals():
    return collect_seal_affixes()


def test_set_condition_decodes():
    cond = load_condition("X2_Talisman_Set_Barbarian_01_Equipped")
    assert cond is not None and cond.sno_id == 2568276
    [(set_sno, threshold)] = set_item_thresholds(cond)
    assert set_sno == 2292501  # == the Talisman_Barb_01 SetItemBonus sno
    assert threshold == 2  # gates the 2-charm seal stats → op 5 reads >=
    [leaf] = list(cond.leaves())
    assert leaf.comparison_op == 5 and leaf.attr_name == "Set_Item_Count"


def test_opaque_leaves_are_kept_not_dropped():
    """Quest/world subconditions must surface as undecoded leaves, not vanish."""
    sample = sorted(CONDITION_DIR.glob("*.cnd.json"))[:200]
    leaves = [
        leaf for path in sample for leaf in parse_condition_file(path).leaves()
    ]
    assert sum(not leaf.decoded for leaf in leaves) > 0  # quest machinery kept
    assert sum(leaf.decoded for leaf in leaves) > 0


def test_notlogic_and_wrapper_subtrees_survive():
    """PR #16 review: NotLogic.ptCondition children must not vanish.
    (Always_False is literally not([]) — empty by design — so the corpus's one
    NotLogic-with-child is the fixture.)"""
    cond = load_condition("S08_QST_Main_05_PostQuestVendor")
    assert cond is not None

    def find_not(node):
        if getattr(node, "op", None) == "not":
            return node
        for child in getattr(node, "children", ()):
            hit = find_not(child)
            if hit:
                return hit
        return None

    not_node = next(filter(None, (find_not(r) for r in cond.roots)), None)
    assert not_node is not None
    assert not_node.children, "NotLogic child subtree was dropped"


def test_sescheron_tiers_primary_sourced(tiers):
    """The Maxroll-only Layer 3 claims, now [data]: Talisman_Barb_01 has 3
    tiers; tier 3 statics carry the Colossal 600."""
    barb01 = sorted(
        (t for t in tiers if t.set_name == "Talisman_Barb_01"),
        key=lambda t: t.tier_index or 0,
    )
    assert [t.tier_index for t in barb01] == [1, 2, 3]
    assert all(t.set_sno == 2292501 for t in barb01)
    assert barb01[0].static_values == (100, 50, 20, 120)  # Fury gate + Colossal 120
    assert barb01[2].static_values == (50, 50, 600)  # the Colossal 600
    # Pipeline loop #1 (2026-07-02): thresholds are now [data] from SetItemBonus
    # group 109 — Sescheron gates 2/3/5pc by tier. Was honestly None + issue
    # `threshold_not_in_dump` while the group was sparse-excluded from the dump.
    assert [t.required_count for t in barb01] == [2.0, 3.0, 5.0]
    assert not any(i.startswith("threshold") for t in barb01 for i in t.issues)


def test_tier_identity_coverage(tiers):
    assert len(tiers) > 100
    resolved = [t for t in tiers if t.set_name]
    assert len(resolved) / len(tiers) > 0.85
    # unresolved ones are counted, not dropped
    unresolved = [t for t in tiers if not t.set_name]
    assert all("no_setitembonus_owner" in t.issues for t in unresolved)


def test_seal_affixes_all_thresholded(seals):
    """The seal-stat path is fully primary-sourced: every seal set affix
    resolves a Set_Item_Count threshold through its condition."""
    assert len(seals) > 200
    assert all(s.required_count is not None for s in seals)
    barb = [s for s in seals if s.set_name == "Talisman_Barb_01"]
    assert barb and all(s.required_count == 2 for s in barb)
    # every gate carries a set sno; 13 affixes across 5 generic-set snos lack
    # a group-109 TOC name (same dump gap as tier thresholds) — counted
    assert all(s.set_sno is not None for s in seals)
    unnamed = [s for s in seals if not s.set_name]
    assert len(unnamed) < 20
    assert len({s.set_sno for s in unnamed}) <= 6


def test_no_silent_caps_issue_accounting(tiers):
    census = collections.Counter(i.split(":")[0] for t in tiers for i in t.issues)
    # Pipeline loop #1 (2026-07-02): SetItemBonus group 109 now supplies the
    # 2/3/5pc gates, so `threshold_not_in_dump` is retired. The only tiers still
    # ungated are the Small_* powers with no group-109 ref → they carry
    # `threshold_absent_from_setbonus`; everything gated has a required_count.
    assert "threshold_not_in_dump" not in census
    gated = sum(1 for t in tiers if t.required_count is not None)
    assert gated == len(tiers) - census["threshold_absent_from_setbonus"]
    assert set(census) <= {"threshold_absent_from_setbonus", "no_setitembonus_owner",
                           "tier_without_affix_file"}
