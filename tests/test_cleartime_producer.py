"""Clear-time / uptime profile PRODUCER (pipeline loop 2 #11, design §f slice 1).

Two layers, mirroring the descshapes suites:

1. PURE tests drive the producer + the engine ramp math on SYNTHETIC dataclass
   instances (constructed directly — no d4data, no catalog), so the derivation
   logic runs everywhere in CI.
2. FIXTURE tests pin the producer against the week's verified ground-truth
   shapes on the real data (Duelist / Banished-Overpower need vendor/d4data;
   Cathan / Sorc-Healthy read the Maxroll catalog), self-skipping when the data
   isn't present (#83 lesson: gate the live-data cases, leave the logic ungated).

The producer's honesty boundary (design §a): profile KIND + ramp t_ramp +
engine_requirement + conditional TRIGGER are derived from already-extracted data;
aoe_shape, movement_resilience, and realized condition uptime are INPUTS with
documented defaults, never guessed. Every fixture's derived value is asserted
against a hand-computed expectation documented inline.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from kb.graph.cleartime import (
    ChainFactor,
    Profile,
    UptimeProfile,
    _classify_trigger,
    movement_resilience_of,
    profile_from_burst,
    profile_from_desc_shape,
    profile_from_stack_pair,
    profile_from_stack_system,
    profile_of,
)
from kb.graph.d4data import have_d4data
from kb.graph.engine import (
    EngineProfile,
    StackSystem,
    sustained_profile,
    sustained_stacks,
)
from kb.graph.stackpair import AffixStackPair
from kb.sync_maxroll import DATA_PATH

_needs_catalog = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(),
    reason="vendor/d4data or Maxroll catalog not present",
)
_needs_d4data = pytest.mark.skipif(
    not have_d4data(), reason="vendor/d4data not present"
)


# ==========================================================================
# PURE: engine.sustained_profile surfaces t_ramp + binding (no d4data)
# ==========================================================================

# The Banished-Lord spend engine [data]: 275 resource -> 4 stacks; the Overpower
# stack buff decays over a 4s window, hard-capped at 14.
_BANISHED = EngineProfile("Amulet_Unique_Generic_101", 275.0, 4.0, "test")
_OVERPOWER = StackSystem("Overpower_Power", base_cap=4.0, stack_duration=4.0, enforced_max=14)


def test_sustained_profile_cap_bound_t_ramp():
    """At spend_rate=210, cap=12: interval=275/210=1.30952s, windows=floor(4/
    interval)=3, raw=4x3=12 >= cap -> cap-bound; t_ramp=(12/4)x interval=3.9286s."""
    res = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=210, cap=12)
    assert res.stacks == 12.0
    assert res.binding == "cap-bound"
    assert res.t_ramp == pytest.approx(3.928571, abs=1e-5)


def test_sustained_profile_engine_bound_t_ramp():
    """At spend_rate=100 (below breakeven): interval=2.75s, windows=1, raw=4 <
    cap 12 -> engine-bound (the cliff); t_ramp=(4/4)x2.75=2.75s to the plateau."""
    res = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=100, cap=12)
    assert res.stacks == 4.0
    assert res.binding == "engine-bound"
    assert res.t_ramp == pytest.approx(2.75)


def test_sustained_profile_infinite_has_no_ramp():
    """A bInfinite buff (Resolve) holds without decay -> sustained shape, no ramp
    time to surface (t_ramp None), reaches the cap."""
    resolve = StackSystem("Resolve", base_cap=8.0, stack_duration=None, infinite_duration=True)
    res = sustained_profile(_BANISHED, resolve, spend_rate=100, cap=8)
    assert res.stacks == 8.0
    assert res.t_ramp is None
    assert res.binding == "cap-bound"


def test_sustained_profile_zero_spend_no_ramp():
    res = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=0, cap=12)
    assert res.stacks == 0.0 and res.t_ramp is None and res.binding is None


def test_sustained_stacks_backcompat_unchanged():
    """The 2-tuple projection its callers unpack is untouched (chassis renders it
    into the committed build reports). t_ramp is surfaced on the SustainResult
    FIELD, deliberately NOT in `assumptions` — a new assumption line here would
    drift barbarian.md (test_graph_builds). Lock both facts."""
    stacks, assumptions = sustained_stacks(_BANISHED, _OVERPOWER, spend_rate=210, cap=12)
    assert stacks == 12.0
    assert any("rotation unmodeled" in a for a in assumptions)  # pre-existing lines survive
    assert not any("t_ramp" in a for a in assumptions)  # never leaks into consumed text


# ==========================================================================
# PURE: the producer classification (synthetic inputs, no d4data / catalog)
# ==========================================================================


def test_classify_trigger_classes():
    assert _classify_trigger("Healthy") == "defensive_sustained"
    assert _classify_trigger("Fortified") == "defensive_sustained"
    # a NEGATED defensive gate is a risk gate, not the class it textually contains
    assert _classify_trigger("not Healthy") == "risk_gated"
    assert _classify_trigger("Injured") == "risk_gated"
    assert _classify_trigger("Vulnerable") == "enemy_state"
    assert _classify_trigger("Berserking") == "unknown"


_DUELIST_PAIR = AffixStackPair(
    affix_name="legendary_barb_005_x2",
    per_stack_attr_id=1173,
    per_stack_formula="0.045",
    cap_static_index=0,
    cap_value=10.0,
    passive_power="legendary_barb_005_x2",
    provenance="test",
)


def test_stack_pair_is_a_ramp_with_generic_engine():
    """cap 10 [data] x trigger_interval 0.5s [input] / 1 stack per trigger [input]
    -> t_ramp = (10/1)x0.5 = 5.0s; a decaying per-trigger stacker with no named
    engine is generic_spend, never a static 'none'."""
    tag = profile_from_stack_pair(_DUELIST_PAIR, trigger_interval=0.5, stacks_per_trigger=1.0)
    assert tag.profile == Profile(kind="ramp", t_ramp=5.0)
    assert tag.engine_requirement == "generic_spend"
    assert tag.engine_affix is None
    assert tag.inputs_used["cap"] == 10.0
    assert tag.inputs_used["trigger_interval"] == 0.5


def test_stack_pair_rejects_nonpositive_cadence():
    with pytest.raises(ValueError, match="trigger_interval"):
        profile_from_stack_pair(_DUELIST_PAIR, trigger_interval=0.0)
    with pytest.raises(ValueError, match="stacks_per_trigger"):
        profile_from_stack_pair(_DUELIST_PAIR, trigger_interval=0.5, stacks_per_trigger=0.0)


def test_stack_system_ramp_named_engine():
    """A finite-decay buff filled by a spend EngineProfile -> ramp(t_ramp from the
    SustainResult) + engine named:<affix> (an EngineProfile only exists for the
    calibrated spend-engine allowlist)."""
    res = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=210, cap=12)
    tag = profile_from_stack_system(_OVERPOWER, _BANISHED, res, spend_rate=210, cap=12)
    assert tag.profile.kind == "ramp"
    assert tag.profile.t_ramp == pytest.approx(3.9286, abs=1e-3)
    assert tag.engine_requirement == "named"
    assert tag.engine_affix == "Amulet_Unique_Generic_101"
    assert tag.inputs_used["spend_rate"] == 210


def test_stack_system_ramp_folds_sustain_provenance():
    """Fix 5 (PR #88 goatee): the [derived] t_ramp must NAME its spend_rate input
    and fold sustain.assumptions into provenance. spend_rate lands in inputs_used
    even when NOT re-passed to the producer — read from the SustainResult that
    carries it (engine.py) — so the derived tag never rests on an unrecorded input."""
    res = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=210, cap=12)
    assert res.spend_rate == 210  # the input rides on the SustainResult field
    # deliberately do NOT re-pass spend_rate to the producer
    tag = profile_from_stack_system(_OVERPOWER, _BANISHED, res)
    assert tag.inputs_used["spend_rate"] == 210
    assert any("spend_rate" in p and "ramp" in p for p in tag.provenance)
    assert any(p.startswith("sustain:") and "rotation unmodeled" in p for p in tag.provenance)


def test_stack_system_infinite_is_sustained_no_engine():
    resolve = StackSystem("Resolve", base_cap=8.0, stack_duration=None, infinite_duration=True)
    tag = profile_from_stack_system(resolve, None, None)
    assert tag.profile == Profile(kind="sustained")
    assert tag.engine_requirement == "none"
    assert tag.engine_affix is None


def test_stack_system_decaying_without_engine_raises():
    """A decaying stacker we can't time (no EngineProfile) is not guessed at."""
    decaying = StackSystem("X", base_cap=4.0, stack_duration=4.0)
    with pytest.raises(ValueError, match="unsupported stack-system shape"):
        profile_from_stack_system(decaying, None, None)


def test_stack_system_no_derivable_t_ramp_raises():
    """spend_rate<=0 yields no ramp time -> can't emit a valid ramp profile."""
    res0 = sustained_profile(_BANISHED, _OVERPOWER, spend_rate=0, cap=12)
    with pytest.raises(ValueError, match="no derivable t_ramp"):
        profile_from_stack_system(_OVERPOWER, _BANISHED, res0)


def test_desc_shape_sustained_when_static():
    cathan = SimpleNamespace(affix_name="Talisman_SetPower_Pala02_03", condition=None, per_unit=None)
    tag = profile_from_desc_shape(cathan)
    assert tag.profile == Profile(kind="sustained")
    assert tag.engine_requirement == "none"


def test_desc_shape_conditional_uses_documented_uptime():
    sorc = SimpleNamespace(affix_name="legendary_sorc_008_x2", condition="Healthy", per_unit=None)
    tag = profile_from_desc_shape(sorc)
    # 'Healthy' -> defensive_sustained class -> documented default 0.9 [input]
    assert tag.profile == Profile(kind="conditional", trigger="Healthy", uptime=0.9)
    assert tag.engine_requirement == "none"
    assert tag.inputs_used["condition_uptime"] == 0.9


def test_desc_shape_condition_uptime_override_is_an_input():
    sorc = SimpleNamespace(affix_name="A", condition="Healthy", per_unit=None)
    tag = profile_from_desc_shape(sorc, condition_uptime=0.7)
    assert tag.profile.uptime == 0.7
    assert any("input:given" in p for p in tag.provenance)


def test_desc_shape_negated_condition_is_risk_gated():
    risk = SimpleNamespace(affix_name="A", condition="not Healthy", per_unit=None)
    assert profile_from_desc_shape(risk).profile.uptime == 0.35  # risk_gated default


def test_desc_shape_per_stack_ramp_without_system_raises():
    """A per-stack desc ramp can't be timed from the desc alone -> raise, never
    mislabel it sustained."""
    ps = SimpleNamespace(affix_name="A", condition=None, per_unit="Overpower")
    with pytest.raises(ValueError, match="per-stack ramp driver"):
        profile_from_desc_shape(ps)


def test_desc_shape_proc_is_conditional_not_sustained():
    """Fix 4 (PR #88 goatee): a proc-gated shape (SetTierMult.proc / EscapedXMult.
    proc) must NOT read as sustained — a proc payload is gated. burst(window,
    cooldown) needs a power cooldown we don't extract yet (design §f slice 2), so a
    proc is represented as conditional, never a burst with a guessed cooldown."""
    proc = SimpleNamespace(
        affix_name="Talisman_SetPower_Pala01_03", condition=None, per_unit=None, proc=True
    )
    tag = profile_from_desc_shape(proc)
    assert tag.profile.kind == "conditional"
    assert tag.profile.trigger == "proc"
    assert tag.engine_requirement == "none"
    assert any("shape.proc" in p for p in tag.provenance)
    # the provenance must NOT claim a static/sustained mult (the pre-fix bug)
    assert not any("static [x]" in p for p in tag.provenance)


def test_desc_shape_proc_with_condition_uses_condition_trigger():
    """When a proc shape ALSO carries a captured condition, the condition is the
    (more specific) trigger; a bare proc uses the generic 'proc' marker."""
    proc = SimpleNamespace(affix_name="A", condition="already Berserk", per_unit=None, proc=True)
    tag = profile_from_desc_shape(proc)
    assert tag.profile == Profile(kind="conditional", trigger="already Berserk", uptime=0.5)


def test_desc_shape_no_proc_still_sustained():
    """Regression: a static shape (proc=False, no condition) is still sustained."""
    static = SimpleNamespace(affix_name="A", condition=None, per_unit=None, proc=False)
    assert profile_from_desc_shape(static).profile.kind == "sustained"


def test_input_fields_are_tagged_input_not_derived():
    """aoe_shape + movement_resilience are surfaced as inputs, tagged [input] in
    provenance (the honesty boundary — they are not derived this slice)."""
    cathan = SimpleNamespace(affix_name="A", condition=None, per_unit=None)
    tag = profile_from_desc_shape(cathan, aoe_shape="screen", movement_resilience=0.4)
    assert tag.aoe_shape == "screen"
    assert tag.movement_resilience == 0.4
    assert any("aoe_shape=screen [input" in p for p in tag.provenance)
    assert any("movement_resilience=0.4 [input" in p for p in tag.provenance)


def test_profile_of_dispatch_and_exactly_one_guard():
    with pytest.raises(ValueError, match="exactly one"):
        profile_of()
    with pytest.raises(ValueError, match="exactly one"):
        profile_of(system=_OVERPOWER, stack_pair=_DUELIST_PAIR)
    resolve = StackSystem("Resolve", base_cap=8.0, stack_duration=None, infinite_duration=True)
    assert profile_of(system=resolve).profile.kind == "sustained"
    with pytest.raises(ValueError, match="requires trigger_interval"):
        profile_of(stack_pair=_DUELIST_PAIR)
    assert profile_of(stack_pair=_DUELIST_PAIR, trigger_interval=0.5).profile.kind == "ramp"
    sorc = SimpleNamespace(affix_name="A", condition="Healthy", per_unit=None)
    assert profile_of(desc_shape=sorc).profile.kind == "conditional"


# ==========================================================================
# FIXTURE: the four ground-truth cases on real data (self-skip without it)
# ==========================================================================


@_needs_d4data
def test_fixture_duelist_ramp():
    """Duelist (legendary_barb_005_x2): the AffixStackPair carries cap=10 [data].
    Hand-computed: cap 10 x trigger_interval 0.5s [input] / 1 stack/attack [input]
    -> t_ramp = (10/1)x0.5 = 5.0s; ramp + generic_spend (not a named engine)."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries
    from kb.graph.stackpair import detect_affix_pair

    duelist = parse_affix_file(
        AFFIX_DIR / "legendary_barb_005_x2.aff.json", attribute_formula_entries()
    )
    pair = detect_affix_pair(duelist)
    assert pair is not None
    assert pair.cap_value == 10.0  # [data] the derived datum

    tag = profile_of(stack_pair=pair, trigger_interval=0.5, stacks_per_trigger=1.0)
    assert tag.profile == Profile(kind="ramp", t_ramp=5.0)  # derived vs 5.0 expected
    assert tag.engine_requirement == "generic_spend"
    assert tag.engine_affix is None


@_needs_d4data
def test_fixture_banished_overpower_named_engine():
    """Banished Lord + Overpower_Power: EngineProfile(275,4) [data], 4s stack
    window [data]. Hand-computed at spend_rate=210, cap=12: interval=275/210=
    1.30952s, windows=floor(4/interval)=3, raw=4x3=12 -> cap-bound; t_ramp=
    (12/4)x1.30952 = 3.9286s; ramp + engine named:<charm affix>."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import banished_shape_profile, stack_system

    g = build_effect_graph("Barbarian")
    charm = g.affixes_by_name["Talisman_Charm_Affix_Amulet_Unique_Generic_101"]
    engine = banished_shape_profile(charm)
    system = stack_system("Overpower_Power")
    assert engine is not None
    assert (engine.threshold, engine.stacks_per_trigger) == (275.0, 4.0)  # [data]
    assert system.stack_duration == 4.0  # [data] the 4s Overpower window

    sustain = sustained_profile(engine, system, spend_rate=210, cap=12)
    assert sustain.binding == "cap-bound"
    tag = profile_of(system=system, engine=engine, sustain=sustain, spend_rate=210, cap=12)
    assert tag.profile.kind == "ramp"
    assert tag.profile.t_ramp == pytest.approx(3.9286, abs=1e-3)  # derived vs 3.9286 expected
    assert tag.engine_requirement == "named"
    assert tag.engine_affix == "Talisman_Charm_Affix_Amulet_Unique_Generic_101"


@_needs_catalog
def test_fixture_cathan_sustained_no_engine():
    """Cathan's Dauntless Faith 5pc (Talisman_SetPower_Pala02_03): "Zealot Skills
    deal 200%[x] increased damage" — a static [x], no condition / no per-stack
    driver -> sustained, engine none. (Phil's verified Paladin build carries it.)"""
    from kb.graph.descshapes import scan_escaped_x_mults

    shapes = scan_escaped_x_mults()
    if "Talisman_SetPower_Pala02_03" not in shapes:
        pytest.skip("Cathan Pala02_03 not in the catalog subset")  # #83 live gate
    ex = shapes["Talisman_SetPower_Pala02_03"]
    assert ex.value == 2.0  # [data] 200%[x]
    assert ex.condition is None and ex.per_unit is None  # [data] static, no gate

    tag = profile_of(desc_shape=ex)
    assert tag.profile == Profile(kind="sustained")
    assert tag.engine_requirement == "none"
    assert tag.engine_affix is None


@_needs_catalog
def test_fixture_sorc_healthy_conditional():
    """legendary_sorc_008_x2: "While Healthy, your Pyromancy Skills deal [x]
    increased damage" — DescMult.condition='Healthy' [data] -> conditional; the
    'Healthy' (defensive_sustained) trigger's documented default uptime is 0.9
    [input], NOT derived."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    if "legendary_sorc_008_x2" not in chains:
        # not in the CI maxroll subset (Barb/Paladin-focused); runs against the
        # full local catalog. The conditional derivation itself is covered CI-
        # runnably by the synthetic pure tests above (#83 live-catalog gate).
        pytest.skip("legendary_sorc_008_x2 not in the catalog subset")
    dm = chains["legendary_sorc_008_x2"][0]
    assert dm.condition == "Healthy"  # [data] the extracted gate

    tag = profile_of(desc_shape=dm)
    assert tag.profile == Profile(kind="conditional", trigger="Healthy", uptime=0.9)
    assert tag.engine_requirement == "none"
    # the uptime is an INPUT, provenance must say so (never laundered as derived)
    assert any("uptime=0.9 [input" in p for p in tag.provenance)


@_needs_catalog
def test_fixture_pala01_03_proc_conditional():
    """Fix 4 end-to-end (PR #88 goatee): Pala01_03 — 'When you try to Crowd Control
    an unCCable enemy… 500%[x] increased damage for 10 seconds' — is a proc gate.
    Both scanners now carry proc=True (fix 3); the producer emits conditional (NOT
    the pre-fix sustained), never a burst with a guessed cooldown."""
    from kb.graph.descshapes import scan_escaped_x_mults, scan_set_tier_mults

    esc = scan_escaped_x_mults()
    if "Talisman_SetPower_Pala01_03" not in esc:
        pytest.skip("Pala01_03 not in the catalog subset")  # #83 live gate
    ex = esc["Talisman_SetPower_Pala01_03"]
    assert ex.proc is True  # [data] the 'When…' proc gate (fix 3)
    # cross-scanner agreement (fix 3): SetTierMult carried proc=True all along
    assert scan_set_tier_mults()["Talisman_SetPower_Pala01_03"].proc == ex.proc

    tag = profile_of(desc_shape=ex)
    assert tag.profile.kind == "conditional"  # NOT sustained (the fix)
    assert tag.engine_requirement == "none"
    assert any("shape.proc" in p for p in tag.provenance)


def test_uptimeprofile_is_the_documented_shape():
    """A produced tag is a well-formed UptimeProfile (sanity that the producer
    output matches the frozen schema the consumer will read)."""
    cathan = SimpleNamespace(affix_name="A", condition=None, per_unit=None)
    tag = profile_from_desc_shape(cathan)
    assert isinstance(tag, UptimeProfile)
    assert isinstance(tag.profile, Profile)
    assert tag.provenance  # non-empty: a result names its sources


# ==========================================================================
# SLICE 2: burst(window, cooldown) — unblocked by the cooldown extraction
# ==========================================================================


def test_burst_profile_carries_window_and_cooldown():
    """profile_from_burst emits the duty-cycle shape from a resolved window +
    cooldown (buff tDuration [data] + power tCooldownTime [data])."""
    tag = profile_from_burst(window=3.0, cooldown=9.0)
    assert tag.profile == Profile(kind="burst", window=3.0, cooldown=9.0)
    assert tag.engine_requirement == "none"  # cooldown-gated proc self-refreshes
    assert any("profile=burst" in p and "data" in p for p in tag.provenance)


def test_proc_becomes_burst_when_window_and_cooldown_supplied():
    """A proc shape upgrades from `conditional` to `burst` ONCE the granting-power
    cooldown is supplied (slice 2). Before slice 2 this had to stay conditional —
    now the real cooldown makes it a proper duty cycle."""
    proc = SimpleNamespace(
        affix_name="Talisman_SetPower_Pala01_03", condition=None, per_unit=None, proc=True
    )
    tag = profile_from_desc_shape(proc, burst_window=10.0, burst_cooldown=20.0)
    assert tag.profile == Profile(kind="burst", window=10.0, cooldown=20.0)


def test_proc_without_cooldown_stays_conditional_never_guessed():
    """The honesty invariant is preserved: no cooldown supplied → still conditional,
    never a burst with an invented cooldown."""
    proc = SimpleNamespace(affix_name="A", condition=None, per_unit=None, proc=True)
    assert profile_from_desc_shape(proc).profile.kind == "conditional"
    # a zero cooldown is spammable, not a burst → also stays conditional
    assert profile_from_desc_shape(proc, burst_window=5.0, burst_cooldown=0.0).profile.kind == "conditional"


# ==========================================================================
# SLICE 2: aoe_shape moves input -> data when a declared shape is wired in
# ==========================================================================


def test_aoe_provenance_makes_the_tag_read_data_not_input():
    """When a caller resolved the DECLARED shape (power_shape.py) and passes the
    [data] provenance line, the tag records aoe_shape as [data], not [input]."""
    cathan = SimpleNamespace(affix_name="A", condition=None, per_unit=None)
    data_prov = "[data: ePowerTargetingType=2 declares an area effect]"
    tag = profile_from_desc_shape(cathan, aoe_shape="cleave", aoe_provenance=data_prov)
    assert tag.aoe_shape == "cleave"
    assert any("aoe_shape=cleave [data:" in p for p in tag.provenance)
    # and NOT the input caveat line for aoe
    assert not any("aoe_shape=cleave [input" in p for p in tag.provenance)


def test_aoe_stays_input_when_no_provenance_supplied():
    """Regression: without a data-provenance override, aoe_shape stays [input]."""
    cathan = SimpleNamespace(affix_name="A", condition=None, per_unit=None)
    tag = profile_from_desc_shape(cathan, aoe_shape="screen")
    assert any("aoe_shape=screen [input" in p for p in tag.provenance)


# ==========================================================================
# SLICE 3: movement_resilience RULE (wiring blocked; the rule is complete)
# ==========================================================================


def test_movement_rule_all_sustained_is_fully_resilient():
    """A chain of static / bInfinite factors survives a cast gap entirely."""
    factors = [
        ChainFactor(share=2.0, infinite_duration=True, label="Resolve"),
        ChainFactor(share=1.0, requires_refresh=False, label="static gear [x]"),
    ]
    assert movement_resilience_of(factors) == 1.0


def test_movement_rule_finite_refresh_stack_decays():
    """A finite-window spend-fed stacker (Overpower 4s) whose window does not outlast
    the 4s gap decays; the surviving fraction is the share-weighted rest."""
    factors = [
        ChainFactor(share=3.0, stack_duration=4.0, requires_refresh=True, label="OP"),
        ChainFactor(share=1.0, infinite_duration=True, label="static"),
    ]
    # OP's 4s window is NOT >= the 4s gap strictly? survives() uses >=, so tune the
    # gap to expose decay: at a 5s gap the 4s window dies.
    assert movement_resilience_of(factors, cast_gap=5.0) == pytest.approx(1.0 / 4.0)


def test_movement_rule_long_window_survives_the_gap():
    """A stack whose window outlasts the gap does not decay."""
    factors = [ChainFactor(share=1.0, stack_duration=10.0, requires_refresh=True)]
    assert movement_resilience_of(factors, cast_gap=4.0) == 1.0


def test_movement_rule_full_cliff_is_zero():
    """An OP-burst whose entire chain is a finite spend-fed stack collapses on the
    gap → resilience 0 (the Banished-Lord cliff, the Barb validation profile)."""
    factors = [ChainFactor(share=5.0, stack_duration=4.0, requires_refresh=True)]
    assert movement_resilience_of(factors, cast_gap=5.0) == 0.0


def test_movement_rule_empty_or_zero_share_is_resilient():
    assert movement_resilience_of([]) == 1.0
    assert movement_resilience_of([ChainFactor(share=0.0, stack_duration=1.0)]) == 1.0
