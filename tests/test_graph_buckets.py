"""Bucket derivation against the real attributes.json (self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.graph.buckets import (
    DAMAGE_ADDITIVE,
    DAMAGE_MULTIPLICATIVE,
    NON_DAMAGE,
    TEMPLATE_SLOT,
    UNKNOWN,
    assign_bucket,
    classify_affixes,
)

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def test_damage_bucket_anchors():
    assert assign_bucket("Damage_Percent_All_From_Skills").bucket == DAMAGE_ADDITIVE
    assert assign_bucket("Crit_Damage_Percent").bucket == DAMAGE_ADDITIVE
    assert assign_bucket("Overpower_Crit_Damage_Bonus_Percent").bucket == DAMAGE_ADDITIVE
    mult = assign_bucket("Multiplicative_Damage_Type_Percent_Bonus")
    assert mult.bucket == DAMAGE_MULTIPLICATIVE and mult.combine_op == 7
    assert assign_bucket("Gem_Attributes_Multiplier").bucket == DAMAGE_MULTIPLICATIVE


def test_loh_reframe_twins():
    """The additive→multiplicative reframe is visible as op-0/op-7 twins."""
    base = assign_bucket("Vulnerable_Health_Damage_Bonus")
    twin = assign_bucket("Multiplicative_Vulnerable_Health_Damage_Bonus")
    assert base.bucket == DAMAGE_ADDITIVE and base.combine_op == 0
    assert twin.bucket == DAMAGE_MULTIPLICATIVE and twin.combine_op == 7


def test_combine_rule_is_not_membership():
    """PR #15 review D1: op 7 ≠ damage chain. Duration/regen/stat attrs must
    never enter a damage bucket regardless of operator."""
    dur = assign_bucket("Per_Damage_Type_Buff_Duration_Bonus_Percent")
    assert dur.combine_op == 7 and dur.bucket == NON_DAMAGE  # poison DURATION
    regen = assign_bucket("Hitpoints_Regen_Bonus_Percent")
    assert regen.combine_op == 7 and regen.bucket == NON_DAMAGE
    stats = assign_bucket("Plus_All_Stats")
    assert stats.combine_op == 0 and stats.bucket == NON_DAMAGE


def test_calibrated_override_for_op_per_stack_temper():
    """The OP DamagePerStack temper attr is absent from attributes.json; the
    project ground-truthed it additive (KNOWN_GAPS 7.8, Phil's 1.4T anchor)."""
    a = assign_bucket("Overpower_Damage_Bonus_Per_Stack")
    assert a.bucket == DAMAGE_ADDITIVE
    assert a.provenance == "calibrated:KG-7.8"


def test_bucketed_mult_family_is_additive():
    """Corrected 2026-06-13 (Maxroll in-depth damage guide, current patch): the
    within-op-0 Bucketed_Multiplicative_* family is the engine's SUMMED gear-stat
    pool — Additive Damage[+] in pipeline position, NOT a separate multiplier,
    despite the legacy "Multiplicative" name. Standard gear/temper crit / vuln /
    damage-type / all-damage / DoT stats sum into the additive bucket (the
    patch-1.2.0 additive change was never reverted). All five verified additive
    via affix-writer audit (every writer is a standard "+X%" gear/gem/temper
    affix) + adversarial review. The crit member was the pilot fix (PR #57)."""
    for attr in (
        "Bucketed_Multiplicative_Crit_Damage",
        "Bucketed_Multiplicative_Vulnerable_Health_Damage",
        "Bucketed_Multiplicative_Damage_Type",
        "Bucketed_Multiplicative_Damage",
        "Bucketed_Multiplicative_DoT_Damage",
    ):
        a = assign_bucket(attr)
        assert a.bucket == DAMAGE_ADDITIVE, attr
        assert a.provenance == "web:maxroll-loh-3.0.3:bucketed-family-additive", attr

    # The GENUINE separate global multipliers are the op-7 Multiplicative_* twins
    # in attributes.json (from "x%" seals/aspects) — these STAY multiplicative.
    for twin in (
        "Multiplicative_Crit_Damage_Percent",
        "Multiplicative_Vulnerable_Health_Damage_Bonus",
        "Multiplicative_Damage_Type_Percent_Bonus",
        "Multiplicative_Damage_Percent_All_From_Skills",
    ):
        t = assign_bucket(twin)
        assert t.bucket == DAMAGE_MULTIPLICATIVE and t.combine_op == 7, twin


def test_template_slots_fenced_including_flat_variant():
    """PR #15 review D2+D3: template slots are op 1 (not 0 — read, not
    fabricated) and the Affix_Flat_Value_ family is fenced too."""
    a = assign_bucket("Affix_Value_1")
    assert a.bucket == TEMPLATE_SLOT and a.combine_op == 1
    flat = assign_bucket("Affix_Flat_Value_1")
    assert flat.bucket == TEMPLATE_SLOT


def test_unknown_is_unknown_not_guessed():
    # Berserking_AttackSpeed resolves via DataAttributes now (non-damage);
    # a truly absent name stays unknown
    a = assign_bucket("Barb_Berserking_AttackSpeed")
    assert a.bucket == NON_DAMAGE
    assert a.provenance.startswith("data-attributes:")
    assert assign_bucket("Totally_Fabricated_Attr_Name").bucket == UNKNOWN
    assert assign_bucket(None).bucket == UNKNOWN


def test_damage_relevance_vs_cc_and_dot_dps_not_dropped():
    """2026-06-13 under-count fix: op-7 "x%" damage multipliers must not be
    dropped to non_damage by an over-broad deny token. `Vs_CC` damage (the `CC_`
    deny token used to swallow it) and `DOT_DPS` bonuses (no bare `Damage` token)
    are damage-chain members. Defensive/utility CC + DoT variants stay non_damage."""
    # genuine multipliers — must be DAMAGE_MULTIPLICATIVE (op-7)
    for attr in (
        "Multiplicative_DOT_DPS_Bonus_Percent",
        "Multiplicative_Damage_Percent_Bonus_Vs_CC_All",
        "Multiplicative_Damage_Percent_Bonus_Vs_CC_Target",
    ):
        assert assign_bucket(attr).bucket == DAMAGE_MULTIPLICATIVE, attr
    # op-0 Vs_CC / DoT damage — additive
    for attr in ("Damage_Percent_Bonus_Vs_CC_All", "DOT_DPS_Bonus_Percent"):
        assert assign_bucket(attr).bucket == DAMAGE_ADDITIVE, attr
    # guards: these must STAY non_damage
    for attr in (
        "CC_Duration_Bonus_Percent",      # CC duration (denied by Duration)
        "On_Hit_CC_Proc_Chance",          # proc chance, no Damage token
        "DOT_DPS_Reduction_Percent",      # defensive (denied by Reduction)
        "Multiplicative_Experience_Bonus_Percent",
        "Crit_Percent_Bonus_Vs_CC_Target",  # crit CHANCE, not damage magnitude
    ):
        assert assign_bucket(attr).bucket == NON_DAMAGE, attr


def test_barb_pass_census_no_silent_caps():
    from kb.graph.affixes import build_affix_nodes

    nodes, _ = build_affix_nodes(class_filter="Barbarian")
    assignments, census = classify_affixes(nodes)
    assert census.total_attributes == sum(census.by_bucket.values())
    assert len(assignments) == len(nodes)
    # 2026-06-13 corpus: 372 dmg-additive / 28 dmg-mult. Two corrections landed:
    # (a) the within-op-0 Bucketed_Multiplicative_* family routed to additive
    #     (mult 41→28 — they are Additive Damage[+], not separate multipliers);
    # (b) the _damage_relevant under-count fix recognized the Vs_CC damage and
    #     DOT_DPS attrs (additive ~346→372). Large drift = investigate, don't relax.
    assert 300 < census.by_bucket[DAMAGE_ADDITIVE] < 460
    assert 15 <= census.by_bucket[DAMAGE_MULTIPLICATIVE] < 60
    assert census.by_bucket[TEMPLATE_SLOT] > 500
    assert census.by_bucket.get(UNKNOWN, 0) == len(census.unknown_names)
    assert census.by_bucket.get(UNKNOWN, 0) / census.total_attributes < 0.05


def test_banished_lord_charm_is_template_slot():
    """Unique/charm mechanics route via power text, never operators."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    node = parse_affix_file(
        AFFIX_DIR / "Talisman_Charm_Affix_Amulet_Unique_Generic_101.aff.json",
        attribute_formula_entries(),
    )
    assignments, _ = classify_affixes([node])
    [a] = assignments[node.sno_id]
    assert a.bucket == TEMPLATE_SLOT
