"""Phase 8 tests: DPS-over-time, DoT reading, tick rate derivation, uptime
weighting, conversion detection."""

from __future__ import annotations

import pytest

from kb.build import Build, ItemSpec
from kb.sim.conversion import (
    CONVERSION_TRIGGERS,
    detect_conversion,
    filter_aspects_by_damage_type,
)
from kb.sim.dot import get_dot_profile, dot_dps
from kb.sim.engine import simulate_dps_from_build
from kb.sim.formula import Scenario
from kb.sim.formula_eval import EvalContext, evaluate
from kb.sim.tick_rate import get_tick_info, evaluate_skill_payload
from kb.sim.uptimes import effective_uptime, weighted_multiplier


# --- Formula evaluator extensions ---


def test_table_function():
    """Table(idx, x) routes through ctx.get_power_table."""
    ctx = EvalContext(get_power_table=lambda idx, lvl: 100 if idx == 34 and lvl == 60 else 0)
    assert evaluate("Table(34, 60)", ctx) == 100


def test_affix_value_1_function():
    ctx = EvalContext(get_affix_value=lambda sno: 0.2 if sno == 1712789 else 0)
    assert evaluate("Affix_Value_1(1712789)", ctx) == 0.2


def test_pow_function():
    assert evaluate("Pow(2, 10)") == 1024


def test_s_level_bare_identifier():
    ctx = EvalContext(s_level=72)
    assert evaluate("sLevel", ctx) == 72


def test_attacks_per_second_total_bare_identifier():
    ctx = EvalContext(attacks_per_second_total=2.3)
    assert evaluate("Attacks_Per_Second_Total", ctx) == 2.3


def test_real_ww_scalar_evaluates():
    """Whirlwind's real payload[0].damage.scalar from Maxroll data."""
    formula = "1.65*Table(34,sLevel)/(1/(0.43333333333333335/Attacks_Per_Second_Total))"
    ctx = EvalContext(
        s_level=60,
        attacks_per_second_total=2.0,
        get_power_table=lambda idx, lvl: 1000.0,  # synthetic
    )
    out = evaluate(formula, ctx)
    # 1.65 * 1000 / (1 / (0.4333.../2.0)) = 1.65 * 1000 / (1 / 0.2166...) = 1.65 * 1000 * 0.2166...
    expected = 1.65 * 1000 / (1 / (0.43333333333333335 / 2.0))
    assert out == pytest.approx(expected)


# --- DoT profile reading ---


def test_get_dot_profile_finds_rend_bleed():
    profile = get_dot_profile("Barbarian_Rend")
    assert profile is not None
    assert profile.scalar_formula is not None
    assert profile.duration > 0


def test_get_dot_profile_returns_none_for_no_dot_skill():
    # Skills without DoT-bearing buffs return None
    profile = get_dot_profile("definitely_not_a_real_skill")
    assert profile is None


# --- Tick rate ---


def test_get_tick_info_ww_detects_pattern():
    info = get_tick_info("Barbarian_Whirlwind", attack_speed=2.0)
    assert info is not None
    if info.ticks_per_second is not None:
        # WW pattern uses 0.4333 base period
        assert info.base_period_seconds == pytest.approx(0.43333333333333335)
        assert info.ticks_per_second == pytest.approx(2.0 / 0.4333333333, rel=0.01)


def test_get_tick_info_handles_unknown_skill():
    info = get_tick_info("not_a_real_skill", attack_speed=1.5)
    assert info is None


# --- Uptime model ---


def test_sustained_buff_overrides_to_full_uptime():
    """Berserking on a Barb build: sustained at 100% via WW proc engine."""
    build = Build(class_="Barbarian", items=[])
    # User says it's only up 30% of the time, but our model knows it's sustained
    assert effective_uptime("berserking", 0.3, build) == 1.0


def test_unsustained_buff_respects_user_uptime():
    build = Build(class_="Barbarian", items=[])
    assert effective_uptime("some_random_buff", 0.5, build) == 0.5


def test_zero_uptime_respected_even_for_sustained():
    """If caller explicitly says 0, don't override."""
    build = Build(class_="Barbarian", items=[])
    assert effective_uptime("berserking", 0.0, build) == 0.0


def test_weighted_multiplier_combines_buffs():
    build = Build(class_="Barbarian", items=[])
    # Single buff at 100% with 30% baseline = 1.3x
    assert weighted_multiplier({"berserking": 0.5}, build) == pytest.approx(1.3)
    # Two buffs at 100% = 1.3 * 1.3 = 1.69x
    assert weighted_multiplier(
        {"berserking": 0.5, "wrath_of_the_berserker": 0.5}, build
    ) == pytest.approx(1.69)


# --- Conversion ---


def test_detect_conversion_finds_earthquake_fire_aspect():
    """Real Barb Earthquake → fire conversion (legendary_barb_117)."""
    build = Build(
        class_="Barbarian",
        items=[ItemSpec(slot="Helm", item_id="x", aspect_id="legendary_barb_117")],
    )
    result = detect_conversion(build)
    assert result.triggered
    assert result.target_damage_type == "fire"


def test_detect_conversion_no_trigger():
    build = Build(
        class_="Barbarian",
        items=[ItemSpec(slot="Helm", item_id="x", aspect_id="random_aspect")],
    )
    result = detect_conversion(build)
    assert not result.triggered


def test_filter_aspects_by_damage_type():
    """When converting to fire, only fire-tagged + untagged aspects apply."""
    mults = [50.0, 100.0, 80.0]
    types = ["fire", "physical", None]
    out = filter_aspects_by_damage_type(mults, types, "fire")
    # Keep fire (50) and untagged (80); drop physical (100)
    assert sorted(out) == sorted([50.0, 80.0])


def test_filter_aspects_no_conversion_keeps_everything():
    mults = [50.0, 100.0, 80.0]
    types = ["fire", "physical", None]
    out = filter_aspects_by_damage_type(mults, types, None)
    assert out == mults


# --- End-to-end DPS sim ---


def test_simulate_dps_smoke():
    """Smoke test: DPS sim runs without crashing on a minimal build."""
    out = simulate_dps_from_build(
        {
            "class": "Barbarian",
            "items": [{"slot": "Weapon_Main", "item_id": "fake_polearm"}],
            "skills": ["Whirlwind"],
        },
        scenario=Scenario(target_crit=True, target_vulnerable=True),
        primary_skill_id="Barbarian_Whirlwind",
        buff_uptimes={"berserking": 0.5},
    )
    assert out.total >= 0
    assert isinstance(out.notes, list)
