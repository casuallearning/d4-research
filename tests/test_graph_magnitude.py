"""Magnitude scorer v2 — the calibration cross-check gate
(self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

# Calibrated OP package from Phil's WW build, multiplier space:
# (1 + 20.04 additive at 12 stacks [KG-7.8]) × 2.44 Banished Lord [KG-7.6]
CALIBRATED_PACKAGE = (1 + 20.04) * 2.44


@pytest.fixture(scope="module")
def barb_op():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    ranked, _ = score_nuclei(build_effect_graph("Barbarian"))
    return next(c for c in ranked if c.family.token == "Overpower")


def test_hard_gate_graph_package_within_one_oom_of_calibrated(barb_op):
    """THE gate: the Phil-shaped loadout (8× tier-3 DamagePerStack tempers +
    Banished Lord charm, 12 stacks) graph-evaluates within 1 OoM of the
    calibrated package — and LOW (masterwork/greater scaling absent from
    graph rolls), never high."""
    from kb.graph.magnitude import nucleus_magnitude

    m = nucleus_magnitude(
        barb_op,
        {
            "Tempered_Generic_Overpower_DamagePerStack_Tier3": 8,
            "Talisman_Charm_Affix_Amulet_Unique_Generic_101": 1,
        },
        stacks=12,
    )
    ratio = CALIBRATED_PACKAGE / m.package_multiplier
    assert 1 <= ratio < 10, f"gate: ratio {ratio:.2f} outside [1, 10)"
    # graph runs LOW (masterwork scaling absent from graph rolls) — if it ever
    # runs HIGH the residual story is wrong; investigate, don't relax
    # the charm factor is a data identity with the aggregator's max-roll
    # assumption (plumbing check, not independent calibration — PR #28 review)
    assert m.mult_product == pytest.approx(2.44, abs=0.01)
    assert not m.rejected
    assert any("slot legality unchecked" in a for a in m.assumptions)


def test_unknown_bucket_and_own_factor_payoffs_rejected(barb_op):
    """PR #28 review: unknown-bucket payoffs must not silently inherit
    additive semantics, and OverpowerDamage%-family attrs (own gated factor
    in the calibrated sim) are rejected until that path is calibrated."""
    from kb.graph.magnitude import nucleus_magnitude

    m = nucleus_magnitude(
        barb_op,
        {"OverpowerDamage_Jewelry": 1},
        stacks=12,
    )
    assert m.package_multiplier == 1.0
    assert len(m.rejected) == 1
    assert any("own-factor" in r for r in m.rejected)
    # Ahavarion resolved via DataAttributes (2026-06-11) and now scores
    m2 = nucleus_magnitude(
        barb_op,
        {"UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion": 1},
        stacks=12,
    )
    assert m2.package_multiplier > 1.0
    assert not m2.rejected


def test_selection_is_input_not_everything(barb_op):
    """First-draft failure mode (7 OoM blowup): components must not leak in
    unselected."""
    from kb.graph.magnitude import nucleus_magnitude

    empty = nucleus_magnitude(barb_op, {}, stacks=12)
    assert empty.package_multiplier == 1.0
    assert not empty.components

    one = nucleus_magnitude(
        barb_op, {"Tempered_Generic_Overpower_DamagePerStack_Tier1": 1}, stacks=12
    )
    assert len(one.components) == 1
    # Tier1 max per-stack nerfed 4% -> 1.5% in 3.1.0.72592
    # (OverpowerStack_Magic RandomInt(2,4)/100 -> RandomFloat(0.7,1.5)/100)
    assert one.package_multiplier == pytest.approx(1 + 0.015 * 12)


def test_non_charm_mechanics_rejected_with_reason(barb_op):
    """Per-stack semantics are earned: only charm-form is calibrated."""
    from kb.graph.magnitude import nucleus_magnitude

    m = nucleus_magnitude(barb_op, {"legendary_fireUser_001_x2": 1}, stacks=12)
    assert m.package_multiplier == 1.0
    assert m.rejected and "unestablished" in m.rejected[0]


def test_derived_stacks_from_selected_cap_raisers(barb_op):
    from kb.graph.magnitude import nucleus_magnitude

    m = nucleus_magnitude(
        barb_op,
        {
            "Talisman_SealAffix_Set_Generic_05_MaxOverpower": 1,
            "Tempered_Generic_Overpower_DamagePerStack_Tier3": 1,
        },
    )
    assert m.stacks == 8  # base 4 [KG-7.7] + seal roll 4 (GetTotalAffixBonus=1 assumed)
    assert any("GetTotalAffixBonus=1.0 [assumed]" in a for a in m.assumptions)
    assert any("base 4" in a for a in m.assumptions)


def test_source_repair_is_tagged():
    """Truncated SealAffix_Max_* formulas evaluate only via paren repair, and
    the repair is visible in provenance (KNOWN_GAPS decision)."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.magnitude import nucleus_magnitude
    from kb.graph.scorer import score_nuclei

    ranked, _ = score_nuclei(build_effect_graph("Spiritborn"))
    resolve = next(c for c in ranked if c.family.token == "Resolve")
    m = nucleus_magnitude(
        resolve, {"Talisman_SealAffix_Set_Spiritborn_02_MaxResolve": 1}
    )
    caps = [c for c in m.components if c.role == "cap_raiser"]
    assert caps, m.rejected
    assert any("[source-repaired]" in c.provenance for c in caps)


def test_charm_semantics_earned_per_charm():
    """The Rogue ×144.8 bug (2026-06-11): Gladiator's Triumph inherited
    Banished Lord's per-stack multiplier from the Talisman_Charm_ prefix
    rule, but its desc is a ONE-TIME mult + 4-over-cap raise. Pin the
    corrected shape: mult_payoff ≈ ×2.2 once (roll 120), +4 stacks over,
    and NO per_stack_mult; unknown charms reject with a reason."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.magnitude import nucleus_magnitude
    from kb.graph.scorer import score_nuclei

    ranked, _ = score_nuclei(build_effect_graph("Rogue"))
    op = next(c for c in ranked if c.family.token == "Overpower")
    charm = "Talisman_Charm_Affix_Gloves_Unique_Rogue_98"
    m = nucleus_magnitude(op, {charm: 1})
    assert not [c for c in m.components if c.role == "per_stack_mult"]
    mults = [c for c in m.components if c.affix_name == charm]
    assert len(mults) == 1 and mults[0].role == "mult_payoff"
    assert mults[0].value == pytest.approx(1.2)  # roll max 120 → ×2.2 once
    assert "[maxroll-desc" in mults[0].provenance
    assert m.stacks == 8  # base 4 + 4 over-cap [maxroll-desc]
    assert any("OVER the cap" in a for a in m.assumptions)

    # Banished Lord per-stack stays calibrated and unchanged
    ranked_b, _ = score_nuclei(build_effect_graph("Barbarian"))
    op_b = next(c for c in ranked_b if c.family.token == "Overpower")
    mb = nucleus_magnitude(
        op_b, {"Talisman_Charm_Affix_Amulet_Unique_Generic_101": 1}, stacks=12
    )
    per_stack = [c for c in mb.components if c.role == "per_stack_mult"]
    assert len(per_stack) == 1
    assert per_stack[0].value == pytest.approx(1.44)


def test_gladiator_is_not_a_spend_engine():
    """banished_shape_profile must return None for Gladiator's Triumph —
    same Static Value 0/1 script shape, but statics [1,4] are
    trigger/over-cap, not spend-threshold/stacks. threshold=1 would imply
    absurd sustain (PR #29 name-binding lesson, extended to semantics)."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import banished_shape_profile

    graph = build_effect_graph("Rogue")
    glad = graph.affixes_by_name["Talisman_Charm_Affix_Gloves_Unique_Rogue_98"]
    assert tuple(glad.static_values) == (1, 4)  # the trap: shape-identical statics
    assert banished_shape_profile(glad) is None

    graph_b = build_effect_graph("Barbarian")
    banished = graph_b.affixes_by_name[
        "Talisman_Charm_Affix_Amulet_Unique_Generic_101"
    ]
    profile = banished_shape_profile(banished)
    assert profile is not None and profile.threshold == 275.0
