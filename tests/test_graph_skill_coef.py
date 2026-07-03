"""Graph->sim skill-coefficient bridge (self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def test_ww_coefficient_reproduces_the_cross_checked_anchor():
    """The 7-8x undercount fix: WW's data-derived coefficient (payloads
    [0,1,3,5,6] summed at rank 15 / AS 1.225) reproduces 7.11 — matching
    the INDEPENDENT Maxroll-panel-derived 7.08 to <0.5%. The old caller
    default was 0.5."""
    from kb.graph.skill_coef import skill_coefficient

    coef, notes = skill_coefficient(
        "Barbarian_Whirlwind", skill_level=15, attacks_per_second=1.225
    )
    assert coef == pytest.approx(7.11, abs=0.05)
    assert any("data: summed payload scalars" in n for n in notes)
    # the magnitude of the fix: ~14x the old 0.5 default
    assert coef / 0.5 > 10


def test_payload_evaluator_resolves_and_flags():
    """Per-payload DSL evaluation: the stacking payloads resolve to positive
    values; upgrade-gated placeholders (EMPTY_SF) resolve to None with an
    error, never a guess."""
    from kb.graph.skill_coef import evaluate_payload_scalars

    scalars = evaluate_payload_scalars(
        "Barbarian_Whirlwind", skill_level=15, attacks_per_second=1.225
    )
    assert len(scalars) == 9
    by_idx = {s.index: s for s in scalars}
    for idx in (0, 1, 3, 5, 6):
        assert by_idx[idx].value is not None and by_idx[idx].value > 0
    # payload[2] is an upgrade-gated EMPTY_SF -> None with an error
    assert by_idx[2].value is None and by_idx[2].error


def test_no_validated_set_refuses_to_guess():
    """The bridge does NOT fabricate a payload selection for skills whose
    activation gating isn't decoded — it returns None with the reason
    (the curve-fit guardrail, PR #52 Castle-regex lesson)."""
    from kb.graph.skill_coef import skill_coefficient

    coef, notes = skill_coefficient(
        "Barbarian_HammeroftheAncients", skill_level=15, attacks_per_second=1.0
    )
    assert coef is None
    assert any("no validated payload set" in n for n in notes)


def test_coefficient_is_as_dependent_operating_point_constant():
    """PR #53 review: the WW sum mixes AS-normalized payloads [0,3] with
    AS-flat [1,5,6], so it DRIFTS with attack speed instead of being a
    clean per-tick scalar. Documented, not hidden — the 7.11 is the
    constant at Phil's AS=1.225 only; the unit-normalization is part of
    the open sub-problem."""
    from kb.graph.skill_coef import skill_coefficient

    at_1225, _ = skill_coefficient(
        "Barbarian_Whirlwind", skill_level=15, attacks_per_second=1.225
    )
    at_1, _ = skill_coefficient(
        "Barbarian_Whirlwind", skill_level=15, attacks_per_second=1.0
    )
    at_2, _ = skill_coefficient(
        "Barbarian_Whirlwind", skill_level=15, attacks_per_second=2.0
    )
    # NOT AS-uniform — drifts (a clean per-tick scalar would not)
    assert at_1 > at_1225 > at_2
    assert at_1 == pytest.approx(7.66, abs=0.1)
    assert at_2 == pytest.approx(6.17, abs=0.1)
