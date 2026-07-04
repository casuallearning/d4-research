"""Tests for Maxroll formula DSL evaluator (Phase 7a).

Covers all 13 functions + 1 bare identifier + arithmetic + ternary +
comparison, against synthetic formulas AND a sample of real Maxroll formulas.
"""

from __future__ import annotations

import pytest

from kb.sim.formula_eval import (
    EvalContext,
    FormulaEvalError,
    evaluate,
    evaluate_tiered,
)


# --- Constants and arithmetic ---


def test_constant():
    assert evaluate("1") == 1
    assert evaluate("0.04") == 0.04
    assert evaluate("0") == 0


def test_arithmetic():
    assert evaluate("1+2") == 3
    assert evaluate("10-3") == 7
    assert evaluate("4*5") == 20
    assert evaluate("100/4") == 25
    assert evaluate("(1+2)*3") == 9
    assert evaluate("-5+3") == -2


def test_div_by_zero_safe():
    assert evaluate("5/0") == 0.0  # safe fallback, not exception


# --- Bare identifiers ---


def test_item_refinement_total():
    ctx = EvalContext(masterwork_rank=12)
    assert evaluate("Item_Refinement_Total", ctx) == 12
    assert evaluate("1+0.375*Item_Refinement_Total", ctx) == 1 + 0.375 * 12


def test_unknown_bare_identifier_raises():
    with pytest.raises(FormulaEvalError, match="unknown bare identifier"):
        evaluate("RandomVar")


# --- Function calls ---


def test_round():
    assert evaluate("Round(2.7)") == 3
    assert evaluate("Round(2.4)") == 2


def test_floor():
    assert evaluate("Floor(2.9)") == 2


def test_min_max():
    assert evaluate("Min(1, 2, 3)") == 1
    assert evaluate("Max(1, 2, 3)") == 3


def test_pin():
    assert evaluate("Pin(5, 0, 10)") == 5
    assert evaluate("Pin(15, 0, 10)") == 10
    assert evaluate("Pin(-3, 0, 10)") == 0


def test_ipower():
    ctx = EvalContext(item_power=750)
    assert evaluate("IPower()", ctx) == 750
    assert evaluate("IPower()-10", ctx) == 740


def test_current_world_tier():
    ctx = EvalContext(world_tier=4)
    assert evaluate("CurrentWorldTier()", ctx) == 4


def test_current_legendary_rank():
    ctx = EvalContext(legendary_rank=12)
    assert evaluate("CurrentLegendaryRank()", ctx) == 12


def test_random_int_max_default():
    # Default roll_quality = max
    assert evaluate("RandomInt(45,65)") == 65


def test_random_int_min_quality():
    ctx = EvalContext(roll_quality="min")
    assert evaluate("RandomInt(45,65)", ctx) == 45


def test_random_int_median_quality():
    ctx = EvalContext(roll_quality="median")
    assert evaluate("RandomInt(45,65)", ctx) == 55.0


def test_float_random_range_with_interval():
    # FloatRandomRangeWithInterval(steps, min, max)
    assert evaluate("FloatRandomRangeWithInterval(5, 10, 20)") == 20  # default max
    ctx_min = EvalContext(roll_quality="min")
    assert evaluate("FloatRandomRangeWithInterval(5, 10, 20)", ctx_min) == 10


def test_random_float():
    # RandomFloat(lo, hi) — 2-arg float sibling of RandomInt, appeared in
    # 3.1.0.72592 (S14) tempering recipes. Same roll_quality semantics, no
    # int-cast so fractional bounds survive.
    assert evaluate("RandomFloat(0.7,1.5)/100") == pytest.approx(0.015)  # default max
    ctx_min = EvalContext(roll_quality="min")
    assert evaluate("RandomFloat(0.7,1.5)/100", ctx_min) == pytest.approx(0.007)
    ctx_med = EvalContext(roll_quality="median")
    assert evaluate("RandomFloat(0.7,1.5)", ctx_med) == pytest.approx(1.1)


def test_get_total_affix_bonus_via_ctx():
    ctx = EvalContext(get_total_affix_bonus=lambda: 30.0)
    assert evaluate("Round(GetTotalAffixBonus())", ctx) == 30


def test_paragon_glyph_level():
    ctx = EvalContext(get_glyph_level=lambda sno: 21 if sno == 1720059 else 0)
    assert evaluate("ParagonGetGlyphLevel(1720059)", ctx) == 21
    assert evaluate("ParagonGetGlyphLevel(99)", ctx) == 0


def test_unknown_function_raises():
    with pytest.raises(FormulaEvalError, match="unknown function"):
        evaluate("FrobnicateMagic(1, 2)")


# --- Comparisons + ternary ---


def test_compare_basic():
    assert evaluate("5>3") is True
    assert evaluate("3>5") is False
    assert evaluate("4>=4") is True


def test_c_ternary_preprocessed():
    # The one real ternary in Maxroll corpus: CurrentWorldTier()>3?1:0
    ctx_t4 = EvalContext(world_tier=4)
    ctx_t2 = EvalContext(world_tier=2)
    assert evaluate("CurrentWorldTier()>3?1:0", ctx_t4) == 1
    assert evaluate("CurrentWorldTier()>3?1:0", ctx_t2) == 0


# --- Real ternary parser: precedence, nesting, Mod-flags (d4data power SFs) ---


def test_ternary_binds_tighter_than_addition():
    """The engine binds `?:` TIGHTER than `+`: `1 + flag ? 0.05 : 0` is a +5%
    multiplier (1.05 when set), NOT `(1+flag) ? 0.05 : 0` (always 0.05). This is
    the Druid_Boulder / Cataclysm / CycloneArmor shape — get it wrong and the
    flag becomes dead code."""
    on = EvalContext(mod_flags={"Shapeshift_Default": True})
    off = EvalContext(mod_flags={"Shapeshift_Default": False})
    assert evaluate("1 + Mod.Shapeshift_Default ? 0.05 : 0", on) == 1.05
    assert evaluate("1 + Mod.Shapeshift_Default ? 0.05 : 0", off) == 1.0


def test_ternary_binds_tighter_than_subtraction_and_mult():
    """Bash `5 - flag ? SF_30 : 0` and DoubleSwing `60 * flag ? a : b`: the
    condition is the immediately-preceding primary, never the whole arithmetic
    span."""
    on = EvalContext(mod_flags={"Upgrade2": True, "UpgradeC": True})
    off = EvalContext(mod_flags={"Upgrade2": False, "UpgradeC": False})
    assert evaluate("5 - Mod.Upgrade2 ? 3 : 0", on) == 2  # 5 - 3
    assert evaluate("5 - Mod.Upgrade2 ? 3 : 0", off) == 5  # 5 - 0
    # DoubleSwing shape: `60 * (UpgradeC ? 7 : 1) * 2` — the false branch is JUST
    # `1`; the trailing `* 2` ESCAPES the ternary (per the engine's compiled RPN,
    # branches scope to a single tight operand). on = 60*7*2 = 840; off = 60*1*2.
    assert evaluate("60 * Mod.UpgradeC ? 7 : 1 * 2", on) == 840
    assert evaluate("60 * Mod.UpgradeC ? 7 : 1 * 2", off) == 120


def test_ternary_branch_trailing_operator_escapes():
    """Regression pins from d4data's compiled RPN bytecode (goatee decode): a
    trailing operator after a ternary branch is NOT part of the branch — the
    branch scopes to a single tight operand.

      DoubleSwing `2.3 * flag ? SF_37 : 1 * SF_13` -> `(2.3*(flag?SF_37:1))*SF_13`
      TailWhip    `flag ? a : b - c`              -> `(flag?a:b) - c`
      Upheaval    `flag ? (x*y) : z * w`          -> `(flag?(x*y):z) * w`
    """
    on = EvalContext(mod_flags={"F": True})
    off = EvalContext(mod_flags={"F": False})
    # DoubleSwing: (2.3*(F?7:1))*5
    assert evaluate("2.3 * Mod.F ? 7 : 1 * 5", on) == pytest.approx(2.3 * 7 * 5)
    assert evaluate("2.3 * Mod.F ? 7 : 1 * 5", off) == pytest.approx(2.3 * 1 * 5)
    # TailWhip: (F?5:10) - 3   (the `- 3` escapes the ternary and applies to the
    # whole result, regardless of which branch was taken)
    assert evaluate("Mod.F ? 5 : 10 - 3", on) == 2   # 5 - 3
    assert evaluate("Mod.F ? 5 : 10 - 3", off) == 7  # 10 - 3
    # Upheaval: (F?(2*3):4) * 5   (the `* 5` escapes the false branch)
    assert evaluate("Mod.F ? (2 * 3) : 4 * 5", on) == 30   # 6 * 5
    assert evaluate("Mod.F ? (2 * 3) : 4 * 5", off) == 20  # 4 * 5


def test_ternary_condition_may_be_parenthesized_comparison():
    """WarCry shape: `(sLevel > 0) ? a : b` — a parenthesized comparison is a
    valid primary condition."""
    hi = EvalContext(s_level=15)
    lo = EvalContext(s_level=0)
    assert evaluate("(sLevel > 0) ? 10 : 0", hi) == 10
    assert evaluate("(sLevel > 0) ? 10 : 0", lo) == 0


def test_ternary_nested_right_associative():
    """`a ? x : b ? y : z` nests right-associatively (C semantics). Kick's
    mutually-exclusive upgrade chain."""
    ctx = EvalContext(mod_flags={"UpgradeA": False, "UpgradeB": False, "UpgradeC": True})
    assert evaluate("Mod.UpgradeA ? 0 : (Mod.UpgradeB ? 0 : (Mod.UpgradeC ? 5 : 1))", ctx) == 5


def test_mod_flag_unresolved_raises_never_defaults():
    """A `Mod.X` with no assignment raises (never a silent 0) — the never-guess
    contract at the grammar level."""
    with pytest.raises(FormulaEvalError, match="unresolved skill-modifier flag Mod.UpgradeB"):
        evaluate("Mod.UpgradeB ? 1 : 0", EvalContext())
    # a provided-but-different flag doesn't satisfy an unlisted one
    with pytest.raises(FormulaEvalError, match="Mod.UpgradeC"):
        evaluate("Mod.UpgradeC ? 1 : 0", EvalContext(mod_flags={"UpgradeB": True}))


def test_non_mod_attribute_access_raises():
    """`Owner.Weapon_Damage_Min_Total` (a runtime combat stat, not a payload
    coefficient) is not resolvable here — it raises, it is not guessed."""
    with pytest.raises(FormulaEvalError, match="unsupported attribute access"):
        evaluate("Owner.Weapon_Damage_Min_Total", EvalContext())


def test_non_ternary_formula_is_byte_identical_fast_path():
    """No `?` → the desugarer returns the formula untouched, so the entire
    non-ternary corpus is unaffected by the restructuring parser."""
    from kb.sim.formula_eval import _preprocess

    for f in ("1+2*3", "Round(GetTotalAffixBonus())", "-0.5*(IPower()-241)"):
        assert _preprocess(f) == f


# --- Real Maxroll corpus samples ---


def test_real_sample_constant_tiered():
    """Stash slot count style: just constants per power tier."""
    formula_list = [
        {"power": 0, "formula": "1"},
        {"power": 700, "formula": "2"},
        {"power": 800, "formula": "3"},
    ]
    assert evaluate_tiered(formula_list, EvalContext(item_power=500)) == 1
    assert evaluate_tiered(formula_list, EvalContext(item_power=750)) == 2
    assert evaluate_tiered(formula_list, EvalContext(item_power=900)) == 3


def test_real_sample_ipower_scaled():
    """One of Phil's actual data: a percent-bonus that scales with item power."""
    formula = "(6+0.02608695652173913*(IPower()-10)+FloatRandomRangeWithInterval(4,1,4))/100*0.33"
    # At ipower=10, max-roll: (6 + 0 + 4)/100 * 0.33 = 0.033
    out = evaluate(formula, EvalContext(item_power=10))
    assert out == pytest.approx((6 + 4) / 100 * 0.33)


def test_real_sample_nested_round_random():
    """Nested function calls — RandomInt's hi arg contains Round(IPower-scaled)."""
    formula = "4+Round(0.03725490196078431*(IPower()-10))+RandomInt(1,3+Round(0.00980392156862745*(IPower()-10)))"
    ctx = EvalContext(item_power=750)
    out = evaluate(formula, ctx)
    # At ipower=750, max-roll. Just assert it parses and returns a positive int-ish.
    assert out > 0


def test_real_sample_total_affix_bonus_with_round():
    """`Round(GetTotalAffixBonus())` style — needs ctx-supplied affix bonus."""
    ctx = EvalContext(get_total_affix_bonus=lambda: 47.6)
    assert evaluate("Round(GetTotalAffixBonus())", ctx) == 48


def test_real_sample_unary_minus():
    """Negative coefficient seen in real corpus: `-0.016722408026755852*(IPower()-241)`."""
    formula = "(11+-0.016722408026755852*(IPower()-241))/100*0.33"
    ctx = EvalContext(item_power=400)
    out = evaluate(formula, ctx)
    # Should be a small float, sign depends on whether the subtraction goes positive
    assert isinstance(out, float)


# --- Tiered selection ---


def test_evaluate_tiered_picks_highest_eligible():
    formula_list = [
        {"power": 0, "formula": "10"},
        {"power": 590, "formula": "20"},
        {"power": 750, "formula": "30"},
        {"power": 800, "formula": "40"},
    ]
    assert evaluate_tiered(formula_list, EvalContext(item_power=900)) == 40
    assert evaluate_tiered(formula_list, EvalContext(item_power=775)) == 30
    assert evaluate_tiered(formula_list, EvalContext(item_power=600)) == 20
    assert evaluate_tiered(formula_list, EvalContext(item_power=100)) == 10


def test_evaluate_tiered_below_all_thresholds_uses_lowest():
    formula_list = [
        {"power": 100, "formula": "5"},
        {"power": 200, "formula": "15"},
    ]
    # Below the lowest threshold — fall back to the lowest tier.
    assert evaluate_tiered(formula_list, EvalContext(item_power=50)) == 5


# --- Coverage probe against real Maxroll corpus ---


def test_evaluator_handles_random_corpus_sample():
    """Sample 50 random formulas from Maxroll's real attributeFormulas table.
    Assert at least 95% evaluate without raising. Failures get logged so the
    classifier patterns can be expanded over time."""
    from kb import maxroll_catalog as mc
    import random

    try:
        formulas = mc.attribute_formulas()
    except FileNotFoundError:
        pytest.skip("Maxroll data not synced")
    random.seed(42)
    keys = random.sample(list(formulas.keys()), 50)

    failures = []
    successes = 0
    for k in keys:
        entries = formulas[k]
        try:
            evaluate_tiered(entries, EvalContext(item_power=925))
            successes += 1
        except (FormulaEvalError, TypeError, ZeroDivisionError) as e:
            failures.append((k, str(e)[:100]))

    if failures:
        msg = "Failures:\n" + "\n".join(f"  {k}: {e}" for k, e in failures[:10])
        print(msg)
    coverage = successes / len(keys)
    assert coverage >= 0.95, f"corpus coverage too low: {coverage:.1%} ({len(failures)} failures)"
