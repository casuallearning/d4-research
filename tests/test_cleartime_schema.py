"""Shape test for the clear-time / uptime profile tag schema (pipeline loop #9).

DESIGN-SLICE stub: asserts the typed shape EXISTS and validates its own
invariants. No producer/consumer is wired yet (see docs/effect-graph/
cleartime-design.md §f for the follow-up implementation slices), so there is
nothing to compute here — only the schema contract to lock. Pure schema, no
d4data: runs in CI.
"""

from __future__ import annotations

import dataclasses

import pytest

from kb.graph.cleartime import Profile, UptimeProfile


def test_profile_kinds_construct():
    """Each of the four profile shapes constructs with its meaningful params."""
    assert Profile(kind="sustained").kind == "sustained"
    assert Profile(kind="ramp", t_ramp=3.5).t_ramp == 3.5
    assert Profile(kind="burst", window=4.0, cooldown=20.0).cooldown == 20.0
    cond = Profile(kind="conditional", trigger="Barrier active", uptime=0.6)
    assert cond.trigger == "Barrier active" and cond.uptime == 0.6


def test_profile_rejects_unknown_kind():
    with pytest.raises(ValueError, match="unknown profile kind"):
        Profile(kind="forever")  # type: ignore[arg-type]


def test_uptime_profile_full_shape():
    """The full tag carries every axis of the design: temporal profile, AoE
    breadth, movement resilience, engine requirement, provenance, inputs."""
    tag = UptimeProfile(
        profile=Profile(kind="sustained"),
        aoe_shape="screen",
        movement_resilience=1.0,
        engine_requirement="named",
        engine_affix="Pants_Unique_Druid_001",
        provenance=("profile=sustained [data:bInfinite]", "aoe=screen [assumed:keyword]"),
        inputs_used={"spend_rate": 100.0},
    )
    assert tag.profile.kind == "sustained"
    assert tag.aoe_shape == "screen"
    assert tag.engine_affix == "Pants_Unique_Druid_001"
    assert tag.inputs_used["spend_rate"] == 100.0
    # frozen — the tag is an immutable record, like the extractor dataclasses
    assert all(f is not None for f in dataclasses.fields(tag))
    with pytest.raises(dataclasses.FrozenInstanceError):
        tag.aoe_shape = "single"  # type: ignore[misc]


def test_uptime_profile_defaults_are_non_invasive():
    """Minimal construction (no engine, no provenance) works — the tag must be
    cheap to attach to a chain that has no engine dependency."""
    tag = UptimeProfile(
        profile=Profile(kind="ramp", t_ramp=2.0),
        aoe_shape="single",
        movement_resilience=0.5,
        engine_requirement="none",
    )
    assert tag.engine_affix is None
    assert tag.provenance == ()
    assert tag.inputs_used == {}


@pytest.mark.parametrize(
    "kwargs, match",
    [
        (dict(aoe_shape="cone"), "unknown aoe_shape"),
        (dict(engine_requirement="magic"), "unknown engine_requirement"),
        (dict(movement_resilience=1.5), "out of \\[0,1\\]"),
        (dict(engine_requirement="named", engine_affix=None), "requires engine_affix"),
    ],
)
def test_uptime_profile_invariants(kwargs, match):
    base = dict(
        profile=Profile(kind="sustained"),
        aoe_shape="single",
        movement_resilience=1.0,
        engine_requirement="none",
    )
    base.update(kwargs)
    with pytest.raises(ValueError, match=match):
        UptimeProfile(**base)  # type: ignore[arg-type]
