"""Graph formula evaluation against real corpus anchors (self-skips without data)."""

from __future__ import annotations

import json

import pytest

from kb.graph.d4data import ATTRIBUTE_FORMULAS_PATH, have_d4data
from kb.graph.evaluate import evaluate_roll

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def test_op_temper_tiers_roll_modes():
    assert evaluate_roll("RandomInt(7,10)/100").value == pytest.approx(0.10)
    assert evaluate_roll("RandomInt(7,10)/100", roll="expected").value == pytest.approx(0.085)
    assert evaluate_roll("RandomInt(7,10)/100", roll="min").value == pytest.approx(0.07)


def test_banished_lord_pity_alias():
    r = evaluate_roll("FloatRandomRangeWithIntervalUniqueAffixPityBonus(6, 6, 12)")
    assert r.value == 12  # ceiling — matches the KG-7.6 resolution
    assert any("PityBonus" in a for a in r.assumptions)
    r = evaluate_roll(
        "FloatRandomRangeWithIntervalUniqueAffixPityBonus(6, 6, 12)", roll="expected"
    )
    assert r.value == pytest.approx(9.0)
    assert any("distribution semantics open" in a for a in r.assumptions)


def test_table_lookup_reproduces_phase_7_14_anchor():
    """1.65 × Table(34, 15) must give the independently-derived rank-15
    Whirlwind scalar (~4.21)."""
    r = evaluate_roll("1.65 * Table(34,sLevel)", skill_level=15)
    assert r.value == pytest.approx(4.21, abs=0.01)
    assert any("sLevel=15" in a for a in r.assumptions)


def test_runtime_functions_are_explicit_assumptions():
    r = evaluate_roll("ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())")
    assert r.value == 4
    assert any("GetTotalAffixBonus=1.0 [assumed]" in a for a in r.assumptions)
    # the hazard the wrapper exists to prevent: the sim context defaults the
    # runtime fn to 0.0, which would silently zero cap-raiser rolls
    r0 = evaluate_roll(
        "ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())",
        total_affix_bonus=0.0,
    )
    assert r0.value == 0 and any("=0.0 [assumed]" in a for a in r0.assumptions)


def test_unresolvables_error_never_guess():
    r = evaluate_roll("SF_0 / 2")
    assert r.value is None and r.error
    r = evaluate_roll("1.65 * Table(34,sLevel)")  # no skill_level provided
    assert r.value is None and "sLevel" in r.error


def test_sim_bare_name_defaults_are_intercepted():
    """PR #27 review D1: the sim silently resolves these bare names
    (masterwork 12 / APS 1.0); the wrapper must error unless given values."""
    r = evaluate_roll("Attacks_Per_Second_Total * 2")
    assert r.value is None and "attacks_per_second" in r.error
    r = evaluate_roll("Attacks_Per_Second_Total * 2", attacks_per_second=1.2)
    assert r.value == pytest.approx(2.4)
    assert any("Attacks_Per_Second_Total=1.2 [given]" in a for a in r.assumptions)
    r = evaluate_roll("Item_Refinement_Total * 0.375")
    assert r.value is None and "masterwork_rank" in r.error


def test_table_out_of_range_errors_not_clamps():
    """PR #27 review D2: silent clamping is a silent guess."""
    r = evaluate_roll("1.65 * Table(34,sLevel)", skill_level=999)
    assert r.value is None and "outside" in r.error


def test_corpus_coverage_with_known_unresolved_families():
    """No-silent-caps at corpus scale: >75% of AttributeFormulas evaluate;
    every failure comes from a known runtime-function family."""
    known_families = (
        "ParagonPowerBudgetMultiplier",
        "SacredAffixScalar",
        "AncestralAffixScalar",
        "SharedRandomFloat",
        "ParagonGlyph",
        "masterwork_rank",  # guarded bare name (Item_Refinement_Total)
        "unbalanced",  # source-truncated formulas (SealAffix_Max_* family)
        "Syntax",
    )
    data = json.loads(ATTRIBUTE_FORMULAS_PATH.read_text())
    ok = unresolved = unexpected = 0
    for entry in data["ptData"][0]["tEntries"]:
        for rng in entry.get("arRanges", []):
            formula = (rng.get("tFormula") or {}).get("value") or ""
            if not formula.strip():
                continue
            result = evaluate_roll(formula)
            if result.value is not None:
                ok += 1
            elif any(f in (result.error or "") for f in known_families):
                unresolved += 1
            else:
                unexpected += 1
    assert ok / (ok + unresolved + unexpected) > 0.75
    assert unexpected < 25  # new failure families must surface, not drown
