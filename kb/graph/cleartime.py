"""Clear-time / uptime profile tag schema + producer (pipeline loop #9 schema;
loop 2 #11 producer, design §f slice 1).

The typed *shape* of the uptime-profile tag plus a COMPUTED producer for the
fields derivable from already-extracted data TODAY (sustained / ramp /
conditional + engine_requirement). No consumer is wired — the scorer does not
read these tags yet; consumption is a later slice (design §f slice 4). Full
design, honesty boundary, clear-time proxy, and validation plan:
docs/effect-graph/cleartime-design.md.

WHAT THE PRODUCER DERIVES TODAY (§a "derivable from static data"):
  - profile kind + ramp t_ramp: from the stack machinery — engine.sustained_
    profile (t_ramp/binding), engine.StackSystem (bInfinite → sustained), and
    stackpair.AffixStackPair (per-stack × cap → ramp).
  - engine_requirement: engine.EngineProfile presence (a spend engine from the
    calibrated _SPEND_ENGINE_AFFIXES allowlist) → 'named'; a decaying stacker
    with no named engine → 'generic_spend'; static/bInfinite → 'none'.
  - conditional trigger: the .condition field the desc shapes already carry
    (DescMult / EscapedXMult / SetTierMult); the realized `uptime` is a
    DOCUMENTED INPUT default per trigger class, never derived (§a boundary).

WHAT IT DOES NOT DERIVE (exposed as INPUTS with documented defaults, tagged
`[input]` in provenance — never laundered into a derived number):
  - aoe_shape: payload target-shape extraction is design §f slice 2; default
    'single' (the conservative single-target read).
  - movement_resilience: the per-chain-factor 4s-gap decay rule is blocked on
    the chain extractor (roadmap #2); default 1.0 (assume-resilient) — the TRUE
    value for a decaying-engine ramp is lower but underivable this slice.
  - trigger uptime, spend_rate, trigger cadence: content/player scenario inputs.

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

Nothing here imports d4data at runtime — the schema is pure and the producer
operates on already-extracted dataclass instances handed in by the caller (the
extractor types are TYPE_CHECKING-only imports), so the shape + pure-logic tests
run in CI without vendor/d4data. The producer's fixture tests, which build the
real StackSystem/AffixStackPair/desc shapes, self-skip without d4data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:  # annotations only — no runtime import of the extractor layer
    from .descshapes import DescMult, EscapedXMult, SetTierMult
    from .engine import EngineProfile, StackSystem, SustainResult
    from .stackpair import AffixStackPair

    DescShape = DescMult | EscapedXMult | SetTierMult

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
        # kind-specific invariants: each kind carries EXACTLY the params its
        # docstring promises, and no others. A ramp with no t_ramp, a burst with
        # no window, a sustained that smuggled a cooldown — all are malformed
        # tags, not "mostly-filled" ones (a producer must degrade to a supported
        # kind, never emit a half-populated shape).
        required = {
            "sustained": (),
            "ramp": ("t_ramp",),
            "burst": ("window", "cooldown"),
            "conditional": ("trigger", "uptime"),
        }[self.kind]
        params = ("t_ramp", "window", "cooldown", "trigger", "uptime")
        for name in params:
            value = getattr(self, name)
            if name in required and value is None:
                raise ValueError(f"profile kind {self.kind!r} requires {name}")
            if name not in required and value is not None:
                raise ValueError(
                    f"profile kind {self.kind!r} must not set {name} "
                    f"(got {value!r}); it belongs to another kind"
                )
        # value-range invariants on the params a kind DOES carry.
        if self.kind == "ramp" and self.t_ramp < 0:
            raise ValueError(f"ramp t_ramp {self.t_ramp} must be >= 0")
        if self.kind == "burst":
            if self.window <= 0:
                raise ValueError(f"burst window {self.window} must be > 0")
            if self.cooldown < 0:
                raise ValueError(f"burst cooldown {self.cooldown} must be >= 0")
        if self.kind == "conditional":
            if not self.trigger:
                raise ValueError("conditional trigger must be a non-empty string")
            if not (0.0 <= self.uptime <= 1.0):
                raise ValueError(f"conditional uptime {self.uptime} out of [0,1]")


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
        # the inverse contradiction: an engine_affix names a SPECIFIC engine, so
        # it is meaningless unless the requirement is 'named'. A 'none'/'generic_
        # spend' tag carrying an affix is a producer bug (the affix was derived
        # but the requirement wasn't upgraded, or vice-versa) — reject it.
        if self.engine_requirement != "named" and self.engine_affix is not None:
            raise ValueError(
                f"engine_affix {self.engine_affix!r} set while engine_requirement "
                f"is {self.engine_requirement!r}; an affix is only meaningful for 'named'"
            )


# ==========================================================================
# Producer (design §f slice 1) — populate the tag from already-extracted data
# ==========================================================================
#
# The producer NEVER guesses (the payload_eval discipline): a field it cannot
# derive today is surfaced as a scenario INPUT with a documented default and
# tagged `[input]` in provenance, so a result always names its assumptions.

# Documented INPUT defaults for the fields not derivable this slice. They are
# not derived truths — they are surfaced so a caller can override them and so a
# result records what it assumed.
DEFAULT_AOE_SHAPE: AoeShape = "single"  # conservative single-target read;
# payload target-shape extraction (→ cleave/screen) is design §f slice 2.
DEFAULT_MOVEMENT_RESILIENCE: float = 1.0  # assume-resilient; the per-chain-factor
# 4s-gap decay rule is blocked on the chain extractor (roadmap #2). The TRUE
# value for a decaying-engine ramp is lower — but deriving it is a later slice.

# Documented default realized uptime per trigger CLASS (design §c: the
# conditional factor is the trigger's documented default, an INPUT). UNCALIBRATED
# placeholders — the proxy/factor calibration is design §f slice 5; these exist so
# a conditional profile is constructible today, always tagged `[input]`.
_UPTIME_DEFAULTS: dict[str, float] = {
    "defensive_sustained": 0.9,  # Healthy / Fortified / Barrier: easy to hold in a clear
    "enemy_state": 0.6,  # Vulnerable / CC'd / Chilled: proc-driven, AoE-favoured
    "risk_gated": 0.35,  # Injured / Low-Life / "not Healthy": rarely up by choice
    "unknown": 0.5,  # no keyword match — a neutral documented default
}
_RISK_TOKENS = ("injured", "low life", "low-life", "unhealthy", "below", " not ", "lose")
_DEFENSIVE_TOKENS = ("healthy", "fortified", "barrier", "full life", "above")
_ENEMY_STATE_TOKENS = (
    "vulnerable", "crowd control", "stunned", "frozen", "chilled",
    "immobilized", "feared", "slowed", "burning", "poisoned",
)


def _classify_trigger(trigger: str) -> str:
    """Documented trigger CLASS for a condition string. Risk gates are checked
    FIRST so a negated defensive gate ('not Healthy') classifies as risk, not as
    the high-uptime defensive class it textually contains."""
    t = f" {trigger.strip().lower()} "
    if any(tok in t for tok in _RISK_TOKENS):
        return "risk_gated"
    if any(tok in t for tok in _DEFENSIVE_TOKENS):
        return "defensive_sustained"
    if any(tok in t for tok in _ENEMY_STATE_TOKENS):
        return "enemy_state"
    return "unknown"


def _input_provenance(
    aoe_shape: AoeShape,
    movement_resilience: float,
    *,
    aoe_provenance: str | None = None,
    movement_provenance: str | None = None,
) -> list[str]:
    """The aoe_shape + movement_resilience provenance lines every profile carries.

    By default both are `[input]` (NOT derived by the slice-1 producer). Slice 2
    landed power_shape.py, so a caller that resolved the DECLARED shape passes
    `aoe_provenance` (a `[data]` line from power_shape.power_shape) and this uses it
    verbatim — the tag then correctly reads `[data: ...]`, not `[input]`. Same seam
    for `movement_provenance` (slice 3's rule can supply a `[derived]` line). When
    an override is absent the `[input:...]` source still distinguishes a
    caller-supplied value (`input:caller`) from the module default."""
    if aoe_provenance is not None:
        aoe_line = f"aoe_shape={aoe_shape} {aoe_provenance}"
    else:
        aoe_src = "default" if aoe_shape == DEFAULT_AOE_SHAPE else "caller"
        aoe_line = (
            f"aoe_shape={aoe_shape} [input:{aoe_src} — payload target-shape "
            f"only partially declared in .pow.json (power_shape.py), else input]"
        )
    if movement_provenance is not None:
        mr_line = f"movement_resilience={movement_resilience:g} {movement_provenance}"
    else:
        mr_src = "default" if movement_resilience == DEFAULT_MOVEMENT_RESILIENCE else "caller"
        mr_line = (
            f"movement_resilience={movement_resilience:g} [input:{mr_src} — "
            f"per-factor 4s-gap decay wiring blocked on roadmap #2]"
        )
    return [aoe_line, mr_line]


def profile_from_stack_system(
    system: StackSystem,
    engine: EngineProfile | None,
    sustain: SustainResult | None,
    *,
    aoe_shape: AoeShape = DEFAULT_AOE_SHAPE,
    movement_resilience: float = DEFAULT_MOVEMENT_RESILIENCE,
    spend_rate: float | None = None,
    cap: float | None = None,
    aoe_provenance: str | None = None,
) -> UptimeProfile:
    """UptimeProfile from the stack machinery (engine.StackSystem + optional
    EngineProfile + the engine.sustained_profile result).

    Two derivable-today shapes (design §a / §f slice 1):
      - bInfinite stack buff → `sustained`, engine `none` (Resolve: no time
        decay, so holding needs no fill — design case 3).
      - finite-duration stack buff filled by a spend EngineProfile → `ramp`
        (t_ramp from the SustainResult), engine `named` (the Overpower/Banished
        case). An EngineProfile only ever exists for the calibrated
        _SPEND_ENGINE_AFFIXES set, so its presence IS a named spend engine.

    Anything else (a decaying stacker with no engine to time it) raises — this
    slice does not model generic-spend stack ramps (they need a rate the engine
    machinery can't supply without a profile)."""
    inputs: dict[str, float] = {"movement_resilience": movement_resilience}
    if spend_rate is not None:
        inputs["spend_rate"] = spend_rate
    if cap is not None:
        inputs["cap"] = cap
    prov = _input_provenance(aoe_shape, movement_resilience, aoe_provenance=aoe_provenance)

    if system.infinite_duration:
        prov.insert(0, "profile=sustained [data: bInfinite stack buff — no time decay]")
        prov.append("engine_requirement=none [data: bInfinite holds without a fill]")
        return UptimeProfile(
            profile=Profile(kind="sustained"),
            aoe_shape=aoe_shape,
            movement_resilience=movement_resilience,
            engine_requirement="none",
            provenance=tuple(prov),
            inputs_used=inputs,
        )

    if engine is not None and sustain is not None:
        if sustain.t_ramp is None:
            raise ValueError(
                "engine-filled stack buff has no derivable t_ramp "
                f"(binding={sustain.binding!r}, spend_rate/duration underivable); "
                "cannot emit a ramp profile"
            )
        # the derived t_ramp rests on the spend_rate INPUT and the sustain calc's
        # own assumptions (cap clamp, engine-vs-cap binding). Record spend_rate in
        # inputs_used (from the arg, else the SustainResult that carries it) and
        # FOLD sustain.assumptions into provenance, so the [derived] t_ramp names
        # every input it depends on — PR #88 goatee: t_ramp was tagged [derived]
        # with its spend_rate input unrecorded and sustain.assumptions dropped.
        sr = spend_rate if spend_rate is not None else sustain.spend_rate
        if sr is not None:
            inputs["spend_rate"] = sr
        prov.insert(
            0,
            f"profile=ramp(t_ramp={sustain.t_ramp:g}s to {sustain.stacks:g} "
            f"stacks, {sustain.binding}) [derived: engine.sustained_profile"
            f"{f', spend_rate={sr:g}/s input' if sr is not None else ''}]",
        )
        prov.append(
            f"engine_requirement=named:{engine.affix_name} [data: EngineProfile "
            f"from the calibrated spend-engine allowlist]"
        )
        prov.extend(f"sustain: {a}" for a in sustain.assumptions)
        return UptimeProfile(
            profile=Profile(kind="ramp", t_ramp=sustain.t_ramp),
            aoe_shape=aoe_shape,
            movement_resilience=movement_resilience,
            engine_requirement="named",
            engine_affix=engine.affix_name,
            provenance=tuple(prov),
            inputs_used=inputs,
        )

    raise ValueError(
        "unsupported stack-system shape for slice 1: a decaying stacker with no "
        "EngineProfile can't be timed (generic-spend stack ramps are a later "
        f"slice). system.issues={system.issues!r}"
    )


def profile_from_stack_pair(
    pair: AffixStackPair,
    *,
    trigger_interval: float,
    stacks_per_trigger: float = 1.0,
    aoe_shape: AoeShape = DEFAULT_AOE_SHAPE,
    movement_resilience: float = DEFAULT_MOVEMENT_RESILIENCE,
    aoe_provenance: str | None = None,
) -> UptimeProfile:
    """UptimeProfile from an affix per-stack × cap pair (the Duelist shape).

    A per-stack coefficient capped at `pair.cap_value` is a `ramp`: the value
    climbs from 0 to the ceiling as stacks build. Only the CAP is `[data]`
    (AffixStackPair.cap_value); how fast stacks build is not carried by the pair,
    so `trigger_interval` (seconds per stacking event) and `stacks_per_trigger`
    (default 1 — Duelist gains 1 stack per attack [maxroll-desc]) are INPUTS, and
    t_ramp = (cap / stacks_per_trigger) × trigger_interval is derived from them.

    engine_requirement is `generic_spend`: holding the ceiling needs continuous
    stacking action, but the affix is not in the named spend-engine allowlist —
    the honest 'needs a fill, no named engine' classification (design §a)."""
    if trigger_interval <= 0:
        raise ValueError(f"trigger_interval {trigger_interval} must be > 0")
    if stacks_per_trigger <= 0:
        raise ValueError(f"stacks_per_trigger {stacks_per_trigger} must be > 0")
    cap = pair.cap_value
    t_ramp = (cap / stacks_per_trigger) * trigger_interval
    prov = [
        f"profile=ramp(t_ramp={t_ramp:g}s to cap {cap:g}) [derived: "
        f"cap=[data:AffixStackPair] × trigger cadence input]",
        f"cap={cap:g} [data: AffixStackPair.cap_value on {pair.affix_name}]",
        "engine_requirement=generic_spend [derived: decaying per-trigger stacker, "
        "not in the named spend-engine allowlist]",
        *_input_provenance(aoe_shape, movement_resilience, aoe_provenance=aoe_provenance),
    ]
    return UptimeProfile(
        profile=Profile(kind="ramp", t_ramp=t_ramp),
        aoe_shape=aoe_shape,
        movement_resilience=movement_resilience,
        engine_requirement="generic_spend",
        provenance=tuple(prov),
        inputs_used={
            "cap": cap,
            "trigger_interval": trigger_interval,
            "stacks_per_trigger": stacks_per_trigger,
            "movement_resilience": movement_resilience,
        },
    )


def profile_from_burst(
    *,
    window: float,
    cooldown: float,
    trigger: str = "proc",
    window_source: str = "buff tDuration",
    cooldown_source: str = "power tCooldownTime",
    aoe_shape: AoeShape = DEFAULT_AOE_SHAPE,
    movement_resilience: float = DEFAULT_MOVEMENT_RESILIENCE,
    aoe_provenance: str | None = None,
) -> UptimeProfile:
    """UptimeProfile for a `burst(window, cooldown)` proc — active `window`s every
    `window + cooldown`s (design §b). Slice 2 unblocked this: `window` = the granted
    buff's tDuration `[data]`, `cooldown` = the granting power's tCooldownTime
    `[data]`, resolved by `power_shape.power_cooldown`. Both are handed in already
    resolved — this producer never guesses a cooldown (the pre-slice-2 rule that
    kept a proc as `conditional` rather than invent one). engine_requirement is
    `none`: a cooldown-gated proc self-refreshes on its timer, no spend fill."""
    prov = [
        f"profile=burst(window={window:g}s, cooldown={cooldown:g}s) "
        f"[data: window={window_source}, cooldown={cooldown_source}]",
        f"trigger={trigger!r} [data: the 'When…' proc gate]",
        "engine_requirement=none [derived: cooldown-gated proc, self-refreshing]",
        *_input_provenance(
            aoe_shape, movement_resilience, aoe_provenance=aoe_provenance
        ),
    ]
    return UptimeProfile(
        profile=Profile(kind="burst", window=window, cooldown=cooldown),
        aoe_shape=aoe_shape,
        movement_resilience=movement_resilience,
        engine_requirement="none",
        provenance=tuple(prov),
        inputs_used={
            "burst_window": window,
            "burst_cooldown": cooldown,
            "movement_resilience": movement_resilience,
        },
    )


def profile_from_desc_shape(
    shape: DescShape,
    *,
    condition_uptime: float | None = None,
    burst_window: float | None = None,
    burst_cooldown: float | None = None,
    aoe_shape: AoeShape = DEFAULT_AOE_SHAPE,
    movement_resilience: float = DEFAULT_MOVEMENT_RESILIENCE,
    aoe_provenance: str | None = None,
) -> UptimeProfile:
    """UptimeProfile from a desc-mult shape (DescMult / EscapedXMult /
    SetTierMult) — the static-gear / set / conditional universe.

    Derivable shapes (design §a / §b):
      - a `.proc` gate WITH a resolved `burst_window` (buff tDuration) AND
        `burst_cooldown` (power tCooldownTime, > 0) → `burst(window, cooldown)`.
        Slice 2 landed the cooldown extraction (`power_shape.power_cooldown`), so a
        proc whose duration + granting-power cooldown are BOTH supplied is now a
        proper duty-cycle burst instead of the conditional fallback.
      - a `.condition` gate, or a `.proc` gate with NO resolved window+cooldown →
        `conditional(trigger, uptime)`; the trigger is `[data]`, the realized
        `uptime` is a DOCUMENTED INPUT default per trigger class (never derived),
        overridable via `condition_uptime`.
      - no condition/proc and no per-stack ramp driver → `sustained` (a static gear/
        set/aspect [x] that holds — the Cathan case).

    A per-stack ramp driver (per_unit / per_stack) with no accompanying stack
    system can't be timed from the desc alone → raises (never mislabelled as
    sustained). All desc shapes are engine `none` (no stack engine).

    HONESTY (PR #88 goatee): a proc still NEVER guesses a cooldown — it becomes a
    burst ONLY when both window and cooldown are handed in resolved; otherwise it
    stays `conditional`, never a burst with an invented cooldown."""
    name = getattr(shape, "affix_name", None) or getattr(shape, "power_name", "?")
    condition = getattr(shape, "condition", None)
    proc = bool(getattr(shape, "proc", False))
    per_unit = getattr(shape, "per_unit", None)
    per_stack = bool(getattr(shape, "per_stack", False))
    per_stack_family = getattr(shape, "per_stack_family", None)

    # a proc whose window + granting-power cooldown are BOTH resolved is a burst
    # (slice 2). A cooldown of 0 is spammable → not a burst; fall through to the
    # conditional path (uptime input) rather than emit a degenerate full-duty burst.
    if proc and burst_window is not None and burst_cooldown is not None and burst_cooldown > 0:
        return profile_from_burst(
            window=burst_window,
            cooldown=burst_cooldown,
            trigger=condition or "proc",
            window_source=f"buff tDuration on {name}",
            cooldown_source=f"power tCooldownTime for {name}",
            aoe_shape=aoe_shape,
            movement_resilience=movement_resilience,
            aoe_provenance=aoe_provenance,
        )

    if condition or proc:
        # a captured condition is the trigger; a bare proc (no condition) uses the
        # generic 'proc' marker — honest that the gate exists but its text/cadence
        # is not a structured field. Either way the realized uptime is an INPUT.
        trigger = condition or "proc"
        trigger_class = _classify_trigger(trigger)
        uptime = (
            condition_uptime
            if condition_uptime is not None
            else _UPTIME_DEFAULTS[trigger_class]
        )
        gate = (
            f"shape.condition on {name}" if condition
            else f"shape.proc ('When…' gate) on {name} — no resolved window+cooldown "
                 "supplied, so conditional not burst (never a guessed cooldown)"
        )
        prov = [
            f"profile=conditional(trigger={trigger!r}) [data: {gate}]",
            f"uptime={uptime:g} [input:{'given' if condition_uptime is not None else f'default {trigger_class}'} "
            f"— realized uptime is not derived (design §a boundary)]",
            "engine_requirement=none [derived: conditional gear mult, no stack engine]",
            *_input_provenance(
                aoe_shape, movement_resilience, aoe_provenance=aoe_provenance
            ),
        ]
        return UptimeProfile(
            profile=Profile(kind="conditional", trigger=trigger, uptime=uptime),
            aoe_shape=aoe_shape,
            movement_resilience=movement_resilience,
            engine_requirement="none",
            provenance=tuple(prov),
            inputs_used={"condition_uptime": uptime, "movement_resilience": movement_resilience},
        )

    if per_unit or per_stack or per_stack_family:
        raise ValueError(
            f"desc shape on {name} carries a per-stack ramp driver "
            f"(per_unit={per_unit!r}, per_stack={per_stack}) but no stack system "
            "to time it; can't derive t_ramp from the desc alone (a later slice)"
        )

    prov = [
        f"profile=sustained [data: static [x] on {name}, no condition / no per-stack family]",
        "engine_requirement=none [derived: static gear mult, no fill needed]",
        *_input_provenance(
            aoe_shape, movement_resilience, aoe_provenance=aoe_provenance
        ),
    ]
    return UptimeProfile(
        profile=Profile(kind="sustained"),
        aoe_shape=aoe_shape,
        movement_resilience=movement_resilience,
        engine_requirement="none",
        provenance=tuple(prov),
        inputs_used={"movement_resilience": movement_resilience},
    )


def profile_of(
    *,
    system: StackSystem | None = None,
    engine: EngineProfile | None = None,
    sustain: SustainResult | None = None,
    stack_pair: AffixStackPair | None = None,
    desc_shape: DescShape | None = None,
    aoe_shape: AoeShape = DEFAULT_AOE_SHAPE,
    movement_resilience: float = DEFAULT_MOVEMENT_RESILIENCE,
    spend_rate: float | None = None,
    cap: float | None = None,
    trigger_interval: float | None = None,
    stacks_per_trigger: float = 1.0,
    condition_uptime: float | None = None,
    burst_window: float | None = None,
    burst_cooldown: float | None = None,
    aoe_provenance: str | None = None,
) -> UptimeProfile:
    """Dispatch to the right builder from whichever already-extracted structure a
    caller holds. EXACTLY ONE of `system` / `stack_pair` / `desc_shape` must be
    given (they are the three derivable-today seams). Thin convenience over the
    focused builders — no consumer is wired; the scorer does not call this yet.

    `aoe_provenance` (a `[data]` line from `power_shape.power_shape`) and the
    `burst_window`/`burst_cooldown` pair (from `power_shape.power_cooldown` + the
    granted buff duration) are the slice-2 seams: pass them so a declared shape
    reads `[data]` and a proc with a real cooldown becomes a `burst`."""
    provided = [
        k
        for k, v in (("system", system), ("stack_pair", stack_pair), ("desc_shape", desc_shape))
        if v is not None
    ]
    if len(provided) != 1:
        raise ValueError(
            f"provide exactly one of system / stack_pair / desc_shape (got {provided})"
        )
    if system is not None:
        return profile_from_stack_system(
            system, engine, sustain,
            aoe_shape=aoe_shape, movement_resilience=movement_resilience,
            spend_rate=spend_rate, cap=cap, aoe_provenance=aoe_provenance,
        )
    if stack_pair is not None:
        if trigger_interval is None:
            raise ValueError("stack_pair path requires trigger_interval")
        return profile_from_stack_pair(
            stack_pair, trigger_interval=trigger_interval,
            stacks_per_trigger=stacks_per_trigger,
            aoe_shape=aoe_shape, movement_resilience=movement_resilience,
            aoe_provenance=aoe_provenance,
        )
    assert desc_shape is not None
    return profile_from_desc_shape(
        desc_shape, condition_uptime=condition_uptime,
        burst_window=burst_window, burst_cooldown=burst_cooldown,
        aoe_shape=aoe_shape, movement_resilience=movement_resilience,
        aoe_provenance=aoe_provenance,
    )


# ==========================================================================
# movement_resilience RULE (design §f slice 3) — the RULE lands today; the
# WIRING that auto-assembles its input from a build is BLOCKED (roadmap #2).
# ==========================================================================
#
# BLOCKAGE (verified 2026-07-03, post PR #90/#91/#92): the design's
# movement_resilience is "Σ(surviving factors' shares) / chain_product" over the
# build's ORDERED multiplier chain, each factor tagged with its stack system. That
# structure does not exist:
#   - `descshapes.scan_damage_mult_chains` gives PER-AFFIX ordered mults with
#     chain_role/chain_group, but NOT a build-wide chain, and a DescMult carries no
#     `stack_duration`/`infinite_duration` — those live on `engine.StackSystem`,
#     keyed by power, never joined to the mult.
#   - no `chain_product` magnitude is computed anywhere (the scorer scores
#     component COUNTS, not magnitudes), so a factor's numeric `share` of the chain
#     is unavailable.
# So the per-factor (share, stack_system) list the rule consumes cannot be
# auto-built from a build today; a caller must hand-assemble it (the validation
# fixtures do). This is exactly the design's "Rule today; wiring blocked on the
# chain extractor (roadmap #2)". The rule below is complete and tested; only its
# feed is stubbed.

# The cast-gap the resilience question is posed against (design §a: "the Fervor/Ner
# test: how much of the chain drops when casting stops for Δt"). A documented
# default; a caller can pose a different gap.
DEFAULT_CAST_GAP: float = 4.0


@dataclass(frozen=True)
class ChainFactor:
    """One multiplier in a build's chain, tagged with what the movement rule needs:
    its `share` of the chain product (its weight — any positive units; the rule
    normalizes) and whether its value SURVIVES a cast gap. A factor survives when it
    does not time-decay (`infinite_duration` / a static gear [x], `requires_refresh`
    False) OR its stack window outlasts the gap (`stack_duration >= gap`). A finite,
    refresh-fed stack (Overpower/Fervor) that can't outlast the gap decays."""

    share: float  # weight in the chain product (>0)
    stack_duration: float | None = None  # buff window seconds [data]; None = no decay clock
    infinite_duration: bool = False  # bInfinite stack (Resolve) — never decays [data]
    requires_refresh: bool = True  # needs spend/recast to hold (a spend-fed stacker)
    label: str = "?"

    def survives(self, gap: float) -> bool:
        if self.infinite_duration or not self.requires_refresh:
            return True
        if self.stack_duration is not None and self.stack_duration >= gap:
            return True
        return False


def movement_resilience_of(
    factors: list[ChainFactor], *, cast_gap: float = DEFAULT_CAST_GAP
) -> float:
    """Fraction of the chain product surviving a `cast_gap`-second cast gap (design
    §b): Σ(surviving factors' shares) / Σ(all shares), in [0,1]. An empty chain or
    all-zero shares is fully resilient (1.0) — no decaying factor to lose.

    This is the RULE only; feeding it a real build's factor list is blocked (see the
    module note). A resilient build (all sustained / bInfinite / static) returns
    1.0; an OP-burst whose whole chain is a finite spend-fed stack returns ~0."""
    total = sum(f.share for f in factors)
    if total <= 0:
        return 1.0
    surviving = sum(f.share for f in factors if f.survives(cast_gap))
    return surviving / total
