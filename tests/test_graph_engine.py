"""Engine model v0 against primary data (self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def banished_engine():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import banished_shape_profile, stack_system

    g = build_effect_graph("Barbarian")
    charm = g.affixes_by_name["Talisman_Charm_Affix_Amulet_Unique_Generic_101"]
    return banished_shape_profile(charm), stack_system("Overpower_Power")


def test_banished_profile_is_primary_sourced(banished_engine):
    profile, _ = banished_engine
    assert profile is not None
    assert profile.threshold == 275.0  # arStaticValues[0] [data]
    assert profile.stacks_per_trigger == 4.0  # arStaticValues[1] [data]
    assert profile.provenance == "data:arStaticValues+power-SF-consumption"


def test_overpower_system_from_owner_power(banished_engine):
    """Base cap 4 (formula content [data]; ROLE inferred from naming —
    consumption untraced, PR #29 review), the 4-second stack window, and the
    stack buff's enforced tMaxStackCount=14 hard ceiling (Overpower_Power SF_6
    20 -> 14 in 3.1.0.72592 — one of the season's three OP nerfs)."""
    _, system = banished_engine
    assert system.base_cap == 4.0
    assert system.stack_duration == 4.0
    assert system.enforced_max == 14
    assert not system.infinite_duration
    assert not system.issues


def test_resolve_stacks_do_not_time_decay():
    """PR #29 review finding: the Resolve stack buff is bInfinite — no time
    decay. Any positive generation eventually caps; the engine question for
    cross-class Resolve is generation EXISTENCE, not rate."""
    from kb.graph.engine import stack_system

    system = stack_system("Spiritborn_Gorilla_Passive")
    assert system.infinite_duration
    assert system.stack_duration is None
    assert system.base_cap == 8.0


def test_cross_affix_statics_rejected():
    """PR #29 review: powers sometimes read a SIBLING affix's statics —
    profiling those would carry false provenance."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import banished_shape_profile

    g = build_effect_graph("Barbarian")
    affix = g.affixes_by_name.get("Talisman_SealAffix_Legendary_Protection_02")
    if affix is None:
        pytest.skip("fixture affix not in slice")
    assert banished_shape_profile(affix) is None


def test_sustain_curve_shows_the_cliff(banished_engine):
    """The Blood-Mad Idol lesson as math: below the spend breakeven the
    engine sustains only one trigger's worth; above it, the cap."""
    from kb.graph.engine import sustained_stacks

    profile, system = banished_engine
    low, _ = sustained_stacks(profile, system, spend_rate=100, cap=12)
    assert low == 4.0  # one 4-stack grant per window
    high, assumptions = sustained_stacks(profile, system, spend_rate=210, cap=12)
    assert high == 12.0
    assert any("rotation unmodeled" in a for a in assumptions)
    assert any("refresh" in a for a in assumptions)
    zero, _ = sustained_stacks(profile, system, spend_rate=0, cap=12)
    assert zero == 0.0
    # the stack buff's hard ceiling clamps absurd cap claims [data]
    # (Overpower_Power SF_6 tMaxStackCount 20 -> 14 in 3.1.0.72592)
    clamped, clamp_assumptions = sustained_stacks(
        profile, system, spend_rate=1000, cap=50
    )
    assert clamped == 14
    assert any("enforced ceiling" in a for a in clamp_assumptions)


def test_shape_mismatch_returns_none_not_guess():
    """Affixes without the calibrated two-static-value shape get no profile."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import banished_shape_profile

    g = build_effect_graph("Barbarian")
    tier3 = g.affixes_by_name["Talisman_SetPower_Barb01_03"]  # statics (50,50,600)
    assert banished_shape_profile(tier3) is None


def test_duration_fallback_is_assumption_tagged():
    from kb.graph.engine import EngineProfile, StackSystem, sustained_stacks

    profile = EngineProfile("x", 100.0, 2.0, "test", [])
    system = StackSystem("y", base_cap=4.0, stack_duration=None, issues=["?"])
    stacks, assumptions = sustained_stacks(profile, system, spend_rate=50, cap=9)
    assert stacks == 9  # assume-cap fallback
    assert any("assume-cap fallback" in a for a in assumptions)
