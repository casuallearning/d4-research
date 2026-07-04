"""Build-wide multiplier chain — schema stub (roadmap #2 clear-time arm; loop 3 #19).

The typed shape of a build-wide multiplier chain whose factors each carry the
per-factor TEMPORAL metadata (stack window, uptime class, engine binding) the
clear-time axis needs. Full design, the exists-vs-missing map of the three partial
joins, the unify decision, consumer seams, and validation plan:
docs/effect-graph/chain-extractor-design.md.

THE GAP (documented across both loop rounds): the pipeline extracts per-affix
SHARDS — DescMult chains, EscapedXMult, AffixStackPair, engine StackSystems,
UptimeProfile tags — but has NO build-wide chain that threads per-factor data
through a whole build. Three partial joins exist at three granularities and each
drops the fields the next needs:

  engine.py     per-POWER  : carries stack_duration / infinite_duration / binding /
                             t_ramp; DROPS the mult VALUE, scope, condition.
  magnitude.py  per-LOADOUT: carries value / role / provenance; DROPS ORDER (collapsed
                             to additive_sum x mult_product), stack window, uptime.
  decompose.py  per-SPEC   : carries value / condition / scope / provenance per WornMult;
                             DROPS per-factor stack binding + uptime class, and the
                             nucleus's internal factors are pre-collapsed into
                             package_multiplier before it ever sees them.

THE UNIFY DECISION (design "unify, don't quadruplicate"): this object is a thin JOIN
over those three — it adds NO new mult math. Its factor type PROJECTS TO
cleartime.ChainFactor (the type movement_resilience_of already consumes) via the
`to_movement_factor()` method (a projection, not a subclass), so the movement rule is fed with zero adapter, and
BuildChain is PRODUCED by decompose (the existing per-spec join) reusing magnitude's
evaluated values, engine's stack systems, and cleartime.profile_of. A separate object
(not a WornMult extension) is warranted because the nucleus factors are a DIFFERENT
per-factor type (magnitude.EvaluatedComponent) buried in package_multiplier — the
chain factor is precisely the record that unifies EvaluatedComponent + WornMult.

THIS SLICE IS THE SCHEMA STUB ONLY (the #86 design-first pattern): the dataclasses +
invariants + the movement/proxy projection seams, with NO producer wired into
decompose and NO consumer wired into the proxy. Invariants are enforced from day one
(the Copilot-lesson: enforce what the docstring promises). Nothing here imports
d4data — the only import is `cleartime`, which is d4data-free at import — so the shape
+ pure-logic tests run in CI without vendor/d4data.

HONESTY BOUNDARY (design §a): each field records whether it is derivable today. The
#91 tier-1 ticket (T1) LANDED in pipeline loop 3 #21: descshapes now bounds a
chain[1+] bracket's backward condition window at the previous bracket's clause
(`_chain_condition_floor`), so a later bracket reads its OWN clause's gate instead of
inheriting bracket 0's. A producer (design §e slice 2) may therefore set
`condition_reliable=True` for a chain[1+] gate the same as chain[0]. Two residuals the
flag still guards: (a) a genuinely-conditional bracket whose gate is an UNMODELED
target state (necro_104 bracket-1 'to Elites') resolves to condition=None — honest
omission, not a claimed gate; (b) the `supersede` branch inherits `base.condition`
when it carries no extra `against X` qualifier — CORRECT (a value-replacement of the
base applies under the base's gate), so it is reliable, not a caveat. INPUTS
(spend_rate, cast_gap, pack_density, trigger uptime) are never derived, surfaced via
each factor's uptime_profile.inputs_used.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import get_args

from .cleartime import ChainFactor, EngineRequirement, UptimeProfile

# What kind of thing contributes a factor. Mirrors the sources the three joins
# already distinguish (an affix roll, a power's stack buff, a set-tier bonus, a
# talisman seal) — carried so a chain can be grouped/audited by origin.
FactorSource = str  # one of _FACTOR_SOURCES, validated in __post_init__
_FACTOR_SOURCES: frozenset[str] = frozenset(("affix", "power", "set", "seal"))
# reuse the single source of truth for the binding vocabulary (cleartime's Literal)
# via the public typing API — no private-name or __args__ coupling.
_ENGINE_BINDINGS: frozenset[str] = frozenset(get_args(EngineRequirement))


@dataclass(frozen=True)
class BuildChainFactor:
    """One multiplier in a build's chain, tagged with everything the clear-time axis
    needs. Carries every field of `cleartime.ChainFactor` (the movement rule's input; a separate frozen dataclass, not a subclass) — it adds
    the mult VALUE, source, scope, condition (+ its reliability), stack data, engine
    binding, and the per-factor `UptimeProfile`, and projects back to a `ChainFactor`
    via `to_movement_factor()`.

    `value` is the mult FRACTION (0.8 => x1.8); `1 + value > 0` is required so the
    factor is a valid multiplier and `log1p(value)` (the movement-share weight) is
    defined. The stack fields (`stack_duration`/`infinite_duration`/`requires_refresh`)
    mirror `engine.StackSystem` and feed `ChainFactor.survives`; `engine_binding`
    reuses `cleartime.EngineRequirement` and `engine_affix` names the engine iff the
    binding is 'named'. `condition_reliable` may be set False for a best-effort
    chain[1+] gate and may only be False when a `condition` is present. Since the #91
    tier-1 fix (loop 3 #21) bounds the chain[1+] backward window to the bracket's own
    clause, a producer may set it True for chain[1+] the same as chain[0].
    """

    value: float
    source: FactorSource
    label: str = "?"
    scope: str | None = None
    # condition + reliability. chain[0] always reliable; chain[1+] made reliable by
    # the #91 T1 fix (loop 3 #21) — its backward window is bounded to its own clause.
    condition: str | None = None
    condition_reliable: bool = True
    # stack data (the join to engine.StackSystem / EngineProfile — new work per design §e)
    per_stack: bool = False
    cap: float | None = None
    stack_duration: float | None = None  # buff window seconds [data]; None = no decay clock
    infinite_duration: bool = False  # bInfinite stack [data]; excludes a finite stack_duration
    requires_refresh: bool = True  # needs spend/recast to hold (a spend-fed stacker)
    engine_binding: EngineRequirement = "none"
    engine_affix: str | None = None
    # uptime class (from cleartime.profile_of over this factor); None until the join runs
    uptime_profile: UptimeProfile | None = None
    # per-field [data]/[derived]/[assumed]/[input] tags — the project's provenance discipline
    provenance: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.source not in _FACTOR_SOURCES:
            raise ValueError(
                f"unknown factor source {self.source!r}; expected one of {sorted(_FACTOR_SOURCES)}"
            )
        if not math.isfinite(self.value):
            raise ValueError(f"factor value {self.value} must be finite")
        if 1.0 + self.value <= 0.0:
            raise ValueError(
                f"factor value {self.value} gives a non-positive multiplier "
                f"(1+value={1.0 + self.value}); not a valid multiplier / log1p undefined"
            )
        # a bInfinite stack does not time-decay, so it cannot ALSO carry a finite decay
        # window — that is the engine.py model (bInfinite sets infinite_duration and NOT
        # stack_duration). A factor claiming both is a producer bug.
        if self.infinite_duration and self.stack_duration is not None:
            raise ValueError(
                f"factor {self.label!r} is infinite_duration AND has a finite "
                f"stack_duration={self.stack_duration} — a buff either decays or does not"
            )
        if self.cap is not None and self.cap < 0:
            raise ValueError(f"factor cap {self.cap} must be >= 0")
        if self.stack_duration is not None and self.stack_duration < 0:
            raise ValueError(f"factor stack_duration {self.stack_duration} must be >= 0")
        if self.engine_binding not in _ENGINE_BINDINGS:
            raise ValueError(
                f"unknown engine_binding {self.engine_binding!r}; "
                f"expected one of {sorted(_ENGINE_BINDINGS)}"
            )
        # engine_affix names a SPECIFIC engine, meaningful only for 'named' (mirrors
        # UptimeProfile's invariant — the two must not contradict).
        if self.engine_binding == "named" and not self.engine_affix:
            raise ValueError("engine_binding 'named' requires engine_affix")
        if self.engine_binding != "named" and self.engine_affix is not None:
            raise ValueError(
                f"engine_affix {self.engine_affix!r} set while engine_binding is "
                f"{self.engine_binding!r}; an affix is only meaningful for 'named'"
            )
        # a reliability flag on NO condition is a producer bug (the #91 T1 caveat only
        # applies to a factor that actually carries a gate).
        if not self.condition_reliable and self.condition is None:
            raise ValueError(
                f"factor {self.label!r}: condition_reliable=False with no condition "
                "— a reliability flag on nothing (the T1 caveat needs a gate to qualify)"
            )

    def to_movement_factor(self) -> ChainFactor:
        """Project to the `cleartime.ChainFactor` the movement rule consumes — THE
        unify seam. `share = log1p(value)`: the principled weight so that
        Σ(surviving factors' log-shares) / Σ(log-shares) approximates the fraction of
        the chain PRODUCT surviving a cast gap (ln of the product decomposes into a sum
        over factors, so a factor's share of the product's log IS its contribution).
        The stack fields pass through unchanged, so `survives()` reads the same
        engine-derived truth on both sides."""
        return ChainFactor(
            share=math.log1p(self.value),
            stack_duration=self.stack_duration,
            infinite_duration=self.infinite_duration,
            requires_refresh=self.requires_refresh,
            label=self.label,
        )


@dataclass(frozen=True)
class BuildChain:
    """One whole build's ordered multiplier chain — the JOIN the clear-time axis
    consumes. `chain_product` is the peak (feeds the proxy's `chain_product`);
    `movement_factors()` feeds `movement_resilience_of` directly. `complete` is an
    HONESTY flag: True only when every factor carries a `uptime_profile` join (a
    partial chain must not claim completeness).

    No producer is wired — `decompose` becomes the producer in design §e slice 2; the
    scorer/proxy does not read this yet. This is the schema + the two consumer seams,
    nothing else."""

    build_name: str
    class_name: str
    nucleus_family: str | None
    factors: tuple[BuildChainFactor, ...] = ()
    complete: bool = False
    provenance: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.complete and not all(f.uptime_profile is not None for f in self.factors):
            raise ValueError(
                "BuildChain.complete=True but some factor has no uptime_profile — the "
                "completeness flag cannot claim a join that did not run"
            )

    @property
    def chain_product(self) -> float:
        """The peak-damage product Π (1+value) — what the proxy re-ranks (design §c).
        An empty chain is x1.0 (no factors, no multiplication)."""
        product = 1.0
        for f in self.factors:
            product *= 1.0 + f.value
        return product

    def movement_factors(self) -> list[ChainFactor]:
        """The `list[ChainFactor]` `cleartime.movement_resilience_of` consumes — the
        seam that lifts the `cleartime.py:630` blockage (the rule's feed can now be
        auto-built from a build instead of hand-assembled)."""
        return [f.to_movement_factor() for f in self.factors]
