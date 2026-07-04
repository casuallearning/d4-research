"""Build-wide chain schema stub invariants (roadmap #2 clear-time arm; loop 3 #19).

Pure schema + pure-logic tests — no d4data, no producer/consumer wiring (the #86
design-first pattern). Locks that the stub enforces every invariant its docstring
promises FROM DAY ONE (the Copilot-lesson), and that the two consumer seams
(`to_movement_factor` / `movement_factors` → `movement_resilience_of`) compose. Full
design: docs/effect-graph/chain-extractor-design.md.
"""

from __future__ import annotations

import math

import pytest

from kb.graph.chain import BuildChain, BuildChainFactor
from kb.graph.cleartime import (
    ChainFactor,
    Profile,
    UptimeProfile,
    movement_resilience_of,
)


def _sustained_profile() -> UptimeProfile:
    return UptimeProfile(
        profile=Profile(kind="sustained"),
        aoe_shape="single",
        movement_resilience=1.0,
        engine_requirement="none",
    )


# --------------------------------------------------------------------------
# BuildChainFactor construction + invariants
# --------------------------------------------------------------------------


def test_minimal_factor_constructs_with_documented_defaults():
    f = BuildChainFactor(value=0.5, source="affix", label="legendary_x")
    assert f.value == 0.5
    assert f.condition is None and f.condition_reliable is True
    assert f.engine_binding == "none" and f.engine_affix is None
    assert f.uptime_profile is None  # not joined yet (a stub factor)


def test_named_engine_factor_constructs():
    f = BuildChainFactor(
        value=1.44,
        source="affix",
        label="Amulet_Unique_Generic_101",
        per_stack=True,
        cap=12.0,
        stack_duration=4.0,
        requires_refresh=True,
        engine_binding="named",
        engine_affix="Amulet_Unique_Generic_101",
    )
    assert f.engine_binding == "named" and f.engine_affix


def test_value_giving_nonpositive_multiplier_rejected():
    with pytest.raises(ValueError, match="not a valid multiplier"):
        BuildChainFactor(value=-1.0, source="affix")
    with pytest.raises(ValueError, match="not a valid multiplier"):
        BuildChainFactor(value=-2.0, source="affix")


def test_nonfinite_value_rejected():
    with pytest.raises(ValueError, match="must be finite"):
        BuildChainFactor(value=math.inf, source="affix")
    with pytest.raises(ValueError, match="must be finite"):
        BuildChainFactor(value=math.nan, source="affix")


def test_unknown_source_rejected():
    with pytest.raises(ValueError, match="unknown factor source"):
        BuildChainFactor(value=0.1, source="mystery")


def test_unknown_engine_binding_rejected():
    with pytest.raises(ValueError, match="unknown engine_binding"):
        BuildChainFactor(value=0.1, source="affix", engine_binding="spend")


def test_named_binding_requires_affix():
    with pytest.raises(ValueError, match="'named' requires engine_affix"):
        BuildChainFactor(value=0.1, source="affix", engine_binding="named")


@pytest.mark.parametrize("binding", ["none", "generic_spend"])
def test_engine_affix_without_named_binding_is_a_contradiction(binding):
    with pytest.raises(ValueError, match="only meaningful for 'named'"):
        BuildChainFactor(
            value=0.1, source="affix", engine_binding=binding, engine_affix="X"
        )


def test_infinite_and_finite_duration_are_mutually_exclusive():
    # a bInfinite stack (Resolve) never time-decays, so it cannot also carry a finite
    # window — the engine.py model.
    with pytest.raises(ValueError, match="either decays or does not"):
        BuildChainFactor(
            value=0.25, source="power", infinite_duration=True, stack_duration=4.0
        )


def test_infinite_duration_alone_is_fine():
    f = BuildChainFactor(value=0.25, source="power", infinite_duration=True)
    assert f.infinite_duration and f.stack_duration is None


def test_negative_cap_and_duration_rejected():
    with pytest.raises(ValueError, match="cap"):
        BuildChainFactor(value=0.1, source="affix", cap=-1.0)
    with pytest.raises(ValueError, match="stack_duration"):
        BuildChainFactor(value=0.1, source="affix", stack_duration=-0.5)


def test_condition_reliable_false_requires_a_condition():
    # the #91 T1 caveat only applies to a factor that actually carries a gate; a
    # reliability flag on no condition is a producer bug.
    with pytest.raises(ValueError, match="reliability flag on nothing"):
        BuildChainFactor(value=0.1, source="affix", condition_reliable=False)


def test_chain1plus_unreliable_condition_constructs():
    # a non-head (stack/alternate/supersede) chain entry: condition present but flagged
    # unreliable until #91 T1 lands.
    f = BuildChainFactor(
        value=0.3,
        source="affix",
        condition="while Berserking",
        condition_reliable=False,
    )
    assert f.condition and f.condition_reliable is False


# --------------------------------------------------------------------------
# to_movement_factor() — the unify seam
# --------------------------------------------------------------------------


def test_to_movement_factor_uses_log_share_and_passes_stack_fields():
    f = BuildChainFactor(
        value=0.5,
        source="power",
        label="Overpower_Power",
        stack_duration=4.0,
        requires_refresh=True,
    )
    mf = f.to_movement_factor()
    assert isinstance(mf, ChainFactor)
    assert mf.share == pytest.approx(math.log1p(0.5))
    assert mf.stack_duration == 4.0
    assert mf.requires_refresh is True
    assert mf.label == "Overpower_Power"


def test_movement_factor_survival_matches_stack_fields():
    # a finite refresh-fed 4s stack does NOT survive a 4.0s... it DOES (>= gap); a 2s
    # one does not. Confirm the projection preserves survives() semantics.
    long_stack = BuildChainFactor(
        value=0.5, source="power", stack_duration=4.0
    ).to_movement_factor()
    short_stack = BuildChainFactor(
        value=0.5, source="power", stack_duration=2.0
    ).to_movement_factor()
    static = BuildChainFactor(
        value=0.5, source="affix", requires_refresh=False
    ).to_movement_factor()
    assert long_stack.survives(4.0) is True
    assert short_stack.survives(4.0) is False
    assert static.survives(4.0) is True


# --------------------------------------------------------------------------
# BuildChain — product, movement seam, completeness honesty flag
# --------------------------------------------------------------------------


def test_empty_chain_product_is_unity():
    ch = BuildChain(build_name="empty", class_name="Barbarian", nucleus_family=None)
    assert ch.chain_product == 1.0
    assert ch.movement_factors() == []
    assert movement_resilience_of(ch.movement_factors()) == 1.0


def test_chain_product_multiplies_factors():
    ch = BuildChain(
        build_name="b",
        class_name="Sorcerer",
        nucleus_family=None,
        factors=(
            BuildChainFactor(value=0.5, source="affix"),
            BuildChainFactor(value=1.0, source="set"),
        ),
    )
    assert ch.chain_product == pytest.approx(1.5 * 2.0)


def test_all_sustained_chain_is_fully_movement_resilient():
    # a build whose whole chain is static / bInfinite survives a cast gap intact.
    ch = BuildChain(
        build_name="resilient",
        class_name="Sorcerer",
        nucleus_family=None,
        factors=(
            BuildChainFactor(value=0.8, source="affix", requires_refresh=False),
            BuildChainFactor(value=0.25, source="power", infinite_duration=True),
        ),
    )
    assert movement_resilience_of(ch.movement_factors()) == pytest.approx(1.0)


def test_op_burst_chain_collapses_on_cast_gap():
    # the Banished-Lord cliff: a chain that is entirely a finite spend-fed stack drops
    # to ~0 resilience under a 4s gap. movement_resilience_of over the projection is the
    # design's central claim (the rule finally has a feed).
    ch = BuildChain(
        build_name="op-burst",
        class_name="Barbarian",
        nucleus_family="overpower",
        factors=(
            BuildChainFactor(
                value=2.0, source="power", stack_duration=2.0, requires_refresh=True
            ),
        ),
    )
    assert movement_resilience_of(ch.movement_factors()) == pytest.approx(0.0)


def test_mixed_chain_resilience_is_the_log_share_fraction():
    # one surviving static factor + one decaying finite stack: resilience is the
    # surviving log-share fraction, NOT the raw count — the design's principled weight.
    static = BuildChainFactor(value=3.0, source="affix", requires_refresh=False)  # big, survives
    decays = BuildChainFactor(value=0.1, source="power", stack_duration=1.0)  # small, dies
    ch = BuildChain(
        build_name="mixed",
        class_name="Druid",
        nucleus_family=None,
        factors=(static, decays),
    )
    expected = math.log1p(3.0) / (math.log1p(3.0) + math.log1p(0.1))
    assert movement_resilience_of(ch.movement_factors()) == pytest.approx(expected)


def test_complete_flag_requires_every_factor_joined():
    joined = BuildChainFactor(value=0.5, source="affix", uptime_profile=_sustained_profile())
    unjoined = BuildChainFactor(value=0.5, source="affix")
    # complete=True with a fully-joined chain is fine
    BuildChain(
        build_name="ok",
        class_name="Sorcerer",
        nucleus_family=None,
        factors=(joined,),
        complete=True,
    )
    # complete=True while a factor is unjoined is a lie — rejected
    with pytest.raises(ValueError, match="cannot claim a join that did not run"):
        BuildChain(
            build_name="lie",
            class_name="Sorcerer",
            nucleus_family=None,
            factors=(joined, unjoined),
            complete=True,
        )


def test_incomplete_chain_with_unjoined_factors_is_allowed():
    # the default: a chain may be partial (no uptime_profile joins yet) as long as it
    # does not CLAIM completeness.
    ch = BuildChain(
        build_name="partial",
        class_name="Sorcerer",
        nucleus_family=None,
        factors=(BuildChainFactor(value=0.5, source="affix"),),
    )
    assert ch.complete is False


def test_frozen_shapes():
    f = BuildChainFactor(value=0.5, source="affix")
    ch = BuildChain(build_name="b", class_name="c", nucleus_family=None, factors=(f,))
    with pytest.raises(Exception):
        f.value = 0.9  # type: ignore[misc]
    with pytest.raises(Exception):
        ch.build_name = "x"  # type: ignore[misc]
