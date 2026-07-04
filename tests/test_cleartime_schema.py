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
    # every field carries the value it was constructed with (the old
    # `all(f is not None for f in dataclasses.fields(tag))` was a no-op: fields()
    # yields Field descriptors, which are always truthy — it asserted nothing).
    assert tag.profile == Profile(kind="sustained")
    assert tag.aoe_shape == "screen"
    assert tag.movement_resilience == 1.0
    assert tag.engine_requirement == "named"
    assert tag.engine_affix == "Pants_Unique_Druid_001"
    assert tag.provenance == (
        "profile=sustained [data:bInfinite]",
        "aoe=screen [assumed:keyword]",
    )
    assert tag.inputs_used == {"spend_rate": 100.0}
    # the record exposes exactly the seven documented fields, no more
    assert {f.name for f in dataclasses.fields(tag)} == {
        "profile", "aoe_shape", "movement_resilience", "engine_requirement",
        "engine_affix", "provenance", "inputs_used",
    }
    # frozen — the tag is an immutable record, like the extractor dataclasses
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


def test_engine_affix_without_named_is_a_contradiction():
    """An engine_affix names a SPECIFIC engine, so it is meaningless unless the
    requirement is 'named'. Both non-named requirements carrying an affix must
    raise (the inverse of the 'named requires affix' rule)."""
    for req in ("none", "generic_spend"):
        with pytest.raises(ValueError, match="only meaningful for 'named'"):
            UptimeProfile(
                profile=Profile(kind="sustained"),
                aoe_shape="single",
                movement_resilience=1.0,
                engine_requirement=req,  # type: ignore[arg-type]
                engine_affix="Amulet_Unique_Generic_101",
            )


# --- Profile kind × param invariant matrix (each kind carries EXACTLY its
# params). Valid constructions first, then every malformed one. -------------

_VALID_PROFILES = [
    dict(kind="sustained"),
    dict(kind="ramp", t_ramp=3.9),
    dict(kind="ramp", t_ramp=0.0),  # a zero-length ramp is degenerate-but-valid
    dict(kind="burst", window=4.0, cooldown=20.0),
    dict(kind="burst", window=4.0, cooldown=0.0),  # off-cooldown burst
    dict(kind="conditional", trigger="Healthy", uptime=0.9),
    dict(kind="conditional", trigger="Injured", uptime=0.0),
]


@pytest.mark.parametrize("kwargs", _VALID_PROFILES)
def test_profile_valid_matrix(kwargs):
    assert Profile(**kwargs).kind == kwargs["kind"]


@pytest.mark.parametrize(
    "kwargs, match",
    [
        # ramp: t_ramp required, no foreign params, range-checked
        (dict(kind="ramp"), "requires t_ramp"),
        (dict(kind="ramp", t_ramp=-1.0), "must be >= 0"),
        (dict(kind="ramp", t_ramp=3.0, window=4.0), "must not set window"),
        # burst: window + cooldown required, no foreign params, range-checked
        (dict(kind="burst", cooldown=20.0), "requires window"),
        (dict(kind="burst", window=4.0), "requires cooldown"),
        (dict(kind="burst", window=0.0, cooldown=20.0), "window .* must be > 0"),
        (dict(kind="burst", window=4.0, cooldown=-1.0), "cooldown .* must be >= 0"),
        (dict(kind="burst", window=4.0, cooldown=20.0, t_ramp=1.0), "must not set t_ramp"),
        # conditional: trigger + uptime required, no foreign params, range-checked
        (dict(kind="conditional", uptime=0.5), "requires trigger"),
        (dict(kind="conditional", trigger="Healthy"), "requires uptime"),
        (dict(kind="conditional", trigger="", uptime=0.5), "non-empty string"),
        (dict(kind="conditional", trigger="Healthy", uptime=1.5), "out of \\[0,1\\]"),
        (dict(kind="conditional", trigger="Healthy", uptime=0.5, window=4.0), "must not set window"),
        # sustained: every param must stay None
        (dict(kind="sustained", t_ramp=1.0), "must not set t_ramp"),
        (dict(kind="sustained", uptime=0.5), "must not set uptime"),
    ],
)
def test_profile_invalid_matrix(kwargs, match):
    with pytest.raises(ValueError, match=match):
        Profile(**kwargs)  # type: ignore[arg-type]
