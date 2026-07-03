"""Clear-time / uptime profile tag schema (pipeline loop #9 — DESIGN SLICE).

DESIGN STUB ONLY. This is the typed *shape* of the uptime-profile tag that a
follow-up loop will COMPUTE and the scorer will consume — there is no producer
and no consumer wired here. Full design, honesty boundary, clear-time proxy, and
validation plan: docs/effect-graph/cleartime-design.md.

THE GAP (documented repeatedly): the scorer measures peak single-hit DAMAGE; the
ladder ranks clear TIME = mobility + sustain + AoE + consistency
(pit-leaderboard-groundtruth-2026-06-13.md). magnitude.nucleus_magnitude prices a
PEAK — "package assumes the cap is reached (engine question open)" (magnitude.py).
This tag records how that peak degrades toward realized clear-speed.

HONESTY BOUNDARY (§a of the design doc): the tag answers a STRUCTURAL question
the static data can derive — "what shape is this chain's uptime, and what does it
require to hold" — never the content+player question "how fast does this clear the
Pit". Pack density, route quality, and APM are content/player facts; they are
exposed as tunable scenario inputs (surfaced in `inputs_used`), never derived.

Each field's source in already-extracted structures, and today-vs-new-extraction:

  profile            engine.StackSystem:
                       sustained    = bInfinite stack buff OR static gear [x]     [today]
                       ramp(t_ramp) = finite duration + EngineProfile fill        [today]
                       burst(w, cd) = buff tDuration + power tCooldown            [NEW extraction]
                       conditional  = conditions.ConditionNode / SetTierMult.proc
                                      / EscapedXMult.condition / DescMult.condition [today: structure;
                                      uptime is a documented INPUT]
  aoe_shape          payload target metadata (radius/arc/max-targets)            [PARTIAL today,
                                      full = NEW payload-target extraction]
  movement_resilience per-chain-factor decay under a 4s cast gap (StackSystem
                     stack_duration + infinite_duration + refresh-requirement)    [rule today;
                                      wiring blocked on the chain extractor, roadmap #2]
  engine_requirement engine.EngineProfile / _SPEND_ENGINE_AFFIXES + the
                     cap-bound-vs-engine-bound binding                            [today]

Nothing here imports d4data — it is a pure schema so the shape test runs in CI
without vendor/d4data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

# The temporal shape of a chain's uptime. A tagged union expressed as one frozen
# record with a `kind` discriminator + the params each kind carries (params for
# other kinds stay None) — cheaper to serialize into a scored-chain report than a
# class hierarchy, and matches how engine.py already returns flat records.
ProfileKind = Literal["sustained", "ramp", "burst", "conditional"]

# Payload target breadth — the crux of the peak-vs-clear inversion (a screen-wide
# clear out-CLEARS a bigger single hit because the ladder is pack-limited).
AoeShape = Literal["single", "cleave", "screen"]

# Whether the profile's ceiling needs an external fill to hold (the Banished-Lord
# cliff): 'none' = cap-bound / static; 'generic_spend' = needs resource spend but
# no named item; 'named' = a specific engine affix (name carried in engine_affix).
EngineRequirement = Literal["none", "generic_spend", "named"]

_PROFILE_KINDS: frozenset[str] = frozenset(("sustained", "ramp", "burst", "conditional"))
_AOE_SHAPES: frozenset[str] = frozenset(("single", "cleave", "screen"))
_ENGINE_REQS: frozenset[str] = frozenset(("none", "generic_spend", "named"))


@dataclass(frozen=True)
class Profile:
    """The temporal shape. `kind` selects which params are meaningful:
      sustained    — holds at value indefinitely (all params None)
      ramp         — climbs to the priced ceiling over `t_ramp` seconds
      burst        — active `window`s every `cooldown`s (duty cycle)
      conditional  — gated on `trigger`; `uptime` is a DOCUMENTED INPUT default,
                     not a derived number (the honesty boundary)
    """

    kind: ProfileKind
    t_ramp: float | None = None  # ramp: seconds to reach the ceiling [derived, given spend_rate]
    window: float | None = None  # burst: active-window seconds [data: buff tDuration]
    cooldown: float | None = None  # burst: seconds between windows [data: power tCooldown]
    trigger: str | None = None  # conditional: the gate (ConditionNode leaf / proc text)
    uptime: float | None = None  # conditional: realized fraction [INPUT default, not derived]

    def __post_init__(self) -> None:
        if self.kind not in _PROFILE_KINDS:
            raise ValueError(f"unknown profile kind {self.kind!r}; expected one of {sorted(_PROFILE_KINDS)}")


@dataclass(frozen=True)
class UptimeProfile:
    """The full clear-time tag for one scored chain. Attached alongside — never
    replacing — the peak `chain_product`, so the peak number is never lost."""

    profile: Profile
    aoe_shape: AoeShape
    movement_resilience: float  # fraction of chain surviving a 4s cast gap, [0,1]
    engine_requirement: EngineRequirement
    engine_affix: str | None = None  # the named engine's affix SNO when requirement == 'named'
    # per-field provenance tags ([data]/[derived]/[assumed]/[input]) — mirrors the
    # project's provenance discipline; a result must be able to name its assumptions.
    provenance: tuple[str, ...] = ()
    # the scenario inputs this profile consumed (spend_rate, cast_gap, pack_density);
    # surfaced so a result names its content/player assumptions, per the honesty boundary.
    inputs_used: dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.aoe_shape not in _AOE_SHAPES:
            raise ValueError(f"unknown aoe_shape {self.aoe_shape!r}; expected one of {sorted(_AOE_SHAPES)}")
        if self.engine_requirement not in _ENGINE_REQS:
            raise ValueError(
                f"unknown engine_requirement {self.engine_requirement!r}; expected one of {sorted(_ENGINE_REQS)}"
            )
        if not (0.0 <= self.movement_resilience <= 1.0):
            raise ValueError(f"movement_resilience {self.movement_resilience} out of [0,1]")
        if self.engine_requirement == "named" and not self.engine_affix:
            raise ValueError("engine_requirement 'named' requires engine_affix")
