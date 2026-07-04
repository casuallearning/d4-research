"""Power cooldown + payload target-shape extraction (loop 2 #16 slice 2).

Two layers (mirroring the other graph suites):
1. PURE — the shape classifier + cooldown evaluator on SYNTHETIC PowerNodes (plain
   constant / SF / Mod-ternary formulas, no d4data), CI-runnable everywhere.
2. FIXTURE — the raw-field extraction + evaluation on the real Barb power corpus,
   self-skipping without vendor/d4data. Pins the honesty boundary end-to-end:
   Whirlwind (self-channel) → cleave FLOOR, Bash (tight melee) → single, Hammer of
   the Ancients (wide melee) → cleave, self-buffs (no damage area) → None(=input).
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import POWER_DIR, have_d4data
from kb.graph.model import PowerNode
from kb.graph.power_shape import (
    AREA_TARGETING_TYPES,
    DEFAULT_SINGLE_RADIUS_MAX,
    power_cooldown,
    power_shape,
    shape_from_targeting,
)

_needs_d4data = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def _power(
    *,
    cooldown_formula=None,
    targeting_type=None,
    attack_radius_formula=None,
    sfs=None,
) -> PowerNode:
    """A minimal PowerNode carrying only the clear-time raw fields the shape/cooldown
    evaluators read (plus the local SF table for reference resolution)."""
    return PowerNode(
        sno_id=1,
        name="Synthetic",
        primary_tag=None,
        tags=(),
        damage_type=0,
        uses_weapon_expertise=False,
        overkill_stacked=False,
        class_scalar_raw=None,
        payloads=[],
        script_formulas=sfs or {},
        buffs=[],
        resource_costs=[],
        linked_passives=(),
        cooldown_formula=cooldown_formula,
        targeting_type=targeting_type,
        attack_radius_formula=attack_radius_formula,
    )


# ==========================================================================
# PURE: shape_from_targeting — the honest single-vs-area classifier
# ==========================================================================


@pytest.mark.parametrize("tt", sorted(AREA_TARGETING_TYPES))
def test_area_targeting_types_are_cleave_floor(tt):
    """A self-centered / ground / cone targeting type declares an AREA effect →
    cleave FLOOR. Never screen: breadth is a pack-density input, not derived."""
    shape, prov = shape_from_targeting(tt, None)
    assert shape == "cleave"
    assert "cleave" in prov and "input" in prov  # names the screen caveat


def test_actor_targeted_small_radius_is_single():
    shape, prov = shape_from_targeting(0, 1.0)
    assert shape == "single"
    assert "single" in prov


def test_actor_targeted_wide_radius_is_cleave():
    shape, _ = shape_from_targeting(0, 1.5)
    assert shape == "cleave"


def test_actor_targeted_unevaluable_radius_stays_input():
    """type 0 with no resolvable radius is ambiguous (single vs cleave) → None, so
    the profile keeps its input default. Never guessed."""
    shape, prov = shape_from_targeting(0, None)
    assert shape is None
    assert "stays input" in prov


def test_actor_targeted_zero_radius_is_not_single():
    """A ZERO attack radius on a type-0 power is absence of a search radius, NOT a
    single-target declaration — spawned-actor AoEs (Earthquake / Dust Devils / Iron
    Maelstrom strikes) read type-0 + radius-0 while their area lives on the spawned
    actor. Reading them as `single` would be positive-evidence-from-absence on the
    ranking axis, so it stays input (None)."""
    shape, prov = shape_from_targeting(0, 0.0)
    assert shape is None
    assert "spawned-actor" in prov and "stays input" in prov


@pytest.mark.parametrize("tt", [1, 3, 7, None])
def test_non_area_non_actor_types_stay_input(tt):
    """Projectile / self-buff / unknown targeting declares no damage-area shape."""
    shape, _ = shape_from_targeting(tt, None)
    assert shape is None


def test_single_radius_threshold_is_a_tunable_input():
    # raising the threshold reclassifies a radius-1.5 hit from cleave to single
    assert shape_from_targeting(0, 1.5)[0] == "cleave"
    assert shape_from_targeting(0, 1.5, single_radius_max=2.0)[0] == "single"


def test_area_types_override():
    # a caller can supply a different area-type set (the enum is game-global but the
    # grouping is an observed [data] grouping, not a proven law)
    assert shape_from_targeting(2, None, area_types=frozenset())[0] is None


def test_screen_is_never_data_derived():
    """The honesty boundary: no targeting/radius input ever yields `screen`."""
    for tt in [0, 1, 2, 4, 5, 6, 7, None]:
        for rad in [None, 0.0, 1.0, 5.0, 50.0]:
            assert shape_from_targeting(tt, rad)[0] in (None, "single", "cleave")


# ==========================================================================
# PURE: power_cooldown — resolve at the all-flags-off baseline, never guess
# ==========================================================================


def test_cooldown_constant():
    cd = power_cooldown(_power(cooldown_formula="25"))
    assert cd.seconds == pytest.approx(25.0)
    assert cd.has_cooldown and not cd.mod_flag_gated


def test_cooldown_missing_field_is_no_cooldown():
    cd = power_cooldown(_power(cooldown_formula=None))
    assert cd.seconds is None and not cd.has_cooldown


def test_cooldown_zero_is_spammable_not_burst():
    cd = power_cooldown(_power(cooldown_formula="0"))
    assert cd.seconds == 0.0 and not cd.has_cooldown
    assert "spammable" in cd.reason


def test_cooldown_resolves_sf_reference():
    cd = power_cooldown(_power(cooldown_formula="SF_1", sfs={1: "30"}))
    assert cd.seconds == pytest.approx(30.0) and cd.has_cooldown


def test_cooldown_mod_ternary_uses_off_baseline_and_flags_it():
    """A Mod-flag ternary resolves at the all-flags-off baseline (the payload_eval
    convention) and is FLAGGED so a caller knows a flag could change it."""
    cd = power_cooldown(_power(cooldown_formula="Mod.UpgradeB ? 0 : 40"))
    assert cd.seconds == pytest.approx(40.0)  # UpgradeB off
    assert cd.has_cooldown and cd.mod_flag_gated
    assert "baseline" in cd.reason


def test_cooldown_external_term_is_not_guessed():
    cd = power_cooldown(_power(cooldown_formula="Some_Runtime_Combat_Stat"))
    assert cd.seconds is None
    assert cd.has_cooldown and "not evaluable" in cd.reason


# ==========================================================================
# FIXTURE: raw extraction + evaluation on the real Barb corpus
# ==========================================================================


@_needs_d4data
def test_extraction_captures_raw_fields():
    """parse_power_file now captures tCooldownTime / ePowerTargetingType /
    tAttackRadius as raw fields (extraction-only, unevaluated)."""
    from kb.graph.powers import parse_power_file

    wotb = parse_power_file(POWER_DIR / "Barbarian_WrathoftheBerserker.pow.json")
    assert wotb.cooldown_formula is not None  # WotB has a real cooldown
    assert wotb.targeting_type == 7  # self-buff targeting
    ww = parse_power_file(POWER_DIR / "Barbarian_Whirlwind.pow.json")
    assert ww.targeting_type == 2  # self-channel


@_needs_d4data
def test_fixture_whirlwind_is_area_cleave_floor():
    """Whirlwind — the canonical screen-wide channel — declares self-channel
    targeting (type 2) → cleave FLOOR. It gets `screen` only via a downstream
    pack-density input, never from the .pow.json (its tAttackRadius reads 0)."""
    from kb.graph.powers import parse_power_file

    sh = power_shape(parse_power_file(POWER_DIR / "Barbarian_Whirlwind.pow.json"))
    assert sh.targeting_type == 2
    assert sh.derived_shape == "cleave"  # area declared; screen stays input


@_needs_d4data
def test_fixture_bash_single_vs_hota_cleave_within_type0():
    """The discrimination the enum alone can't make: both actor-targeted (type 0),
    but Bash (radius ~1) → single while Hammer of the Ancients (radius ~1.5) →
    cleave. tAttackRadius is the tiebreaker inside type 0."""
    from kb.graph.powers import parse_power_file

    bash = power_shape(parse_power_file(POWER_DIR / "Barbarian_Bash.pow.json"))
    hota = power_shape(parse_power_file(POWER_DIR / "Barbarian_HammeroftheAncients.pow.json"))
    assert bash.targeting_type == 0 and hota.targeting_type == 0
    assert bash.derived_shape == "single"
    assert hota.derived_shape == "cleave"
    assert hota.attack_radius > DEFAULT_SINGLE_RADIUS_MAX


@_needs_d4data
def test_fixture_self_buff_declares_no_shape():
    """A self-buff ultimate (Call of the Ancients, type 7) declares no damage-area
    shape → derived_shape None (stays input), and carries a real cooldown [data]."""
    from kb.graph.powers import parse_power_file

    node = parse_power_file(POWER_DIR / "Barbarian_CalloftheAncients.pow.json")
    sh = power_shape(node)
    assert sh.derived_shape is None
    cd = power_cooldown(node)
    assert cd.has_cooldown and cd.seconds and cd.seconds > 0  # a real ultimate CD


@_needs_d4data
def test_fixture_cooldown_corpus_resolves_or_names_externals():
    """Regression corpus: across every Barb power WITH a cooldown field, each either
    resolves to a number at baseline or reports a NAMED reason — never a silent
    guess (the no-silent-caps discipline)."""
    from kb.graph.powers import build_power_nodes

    nodes, _ = build_power_nodes(prefix="Barbarian_")
    with_cd = [n for n in nodes if n.cooldown_formula]
    # >= 10 so this holds on the CI fixture subset (a curated Barb roster of ~12
    # cooldown-bearing powers) AND on full local data (~80). Roster-independent —
    # never knife-edge on the exact fixture count.
    assert len(with_cd) >= 10
    for n in with_cd:
        cd = power_cooldown(n)
        # either a resolved value, or has_cooldown with a stated reason
        assert cd.seconds is not None or cd.reason
