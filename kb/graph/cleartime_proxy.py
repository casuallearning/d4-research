"""Clear-time proxy + ordinal re-ranker (design §c/§d, loop 2 #16 slices 4-6).

THE PROXY (design §c):

    effective_dps = chain_product
                  × uptime_factor(profile)
                  × aoe_multiplier(aoe_shape)
                  × movement_factor(movement_resilience)

re-ranks the scorer's peak-damage `chain_product` toward realized clear-speed. It
is EXPLICITLY ORDINAL — validated that the re-ranked ORDER reproduces the ladder,
NEVER that the scalar predicts seconds (design §a: pack density / route / APM are
on the wrong side of the honesty boundary, so a cardinal clear-time simulation is
impossible; an ordinal "this peak won't translate" signal is not).

WHY A PROXY, NOT A SIMULATION: the ladder ranks clear TIME = mobility + sustain +
AoE + consistency; the scorer prices peak single-hit DAMAGE. An OP build can hit
the damage ceiling and still lose the ladder on traversal/uptime
(pit-leaderboard-groundtruth-2026-06-13.md). This scalar asks the one falsifiable,
static-data-answerable question: given each build's structural profile, does the
re-ranked order reproduce the KNOWN ladder order?

EVERY FACTOR IS A DOCUMENTED, TUNABLE TABLE — no magic constant buried in code
(`ProxyConfig` below). The point values are CALIBRATED against ladder ground truth
(never feel — [[derive-from-first-principles-not-sentiment]]); the calibration
target IS the validation cases in tests/test_meta_build_validation.py (design §d:
"the deliverable of calibration is a passing set of ordinal inversions, not a tuned
regression"). Calibration source + the fit are documented on `ProxyConfig` and in
docs/effect-graph/cleartime-design.md §d.

`chain_product` (the peak) is ALWAYS reported alongside effective_dps (design §f
slice 4: "keep chain_product reported alongside so the peak number is never lost").
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .cleartime import AoeShape, Profile, UptimeProfile

# ==========================================================================
# The factor tables — documented tunable ranges, calibrated point defaults
# ==========================================================================
#
# Calibration anchor (hard, [ladder]-sourced): OP-burst archetypes clear the same
# tier 3–9× SLOWER than mobile AoE-spam builds (pit-leaderboard-groundtruth-
# 2026-06-13.md; season14-verified-board-2026-07-02.md, commit f14f054). The fit
# is COARSE by design (few clears, several factors) — order-of-magnitude buckets
# anchored on inversions we know, never tuned tighter than the data supports.


@dataclass(frozen=True)
class ProxyConfig:
    """Every tunable factor the proxy uses, with its documented range + the
    calibration source. Defaults are the calibrated point values; a caller sweeps
    the fields to test sensitivity. Ranges (design §c):

      t_clear         — clear length the ramp time-average is taken over. ~120s at
                        push tier [input; design §c default]. Only ramp uses it.
      ramp_floor      — a ramp never scores below this (a build that reaches its
                        ceiling for the back half of a clear still delivers). 0.5.
      k_cleave        — small-arc AoE multiplier. RANGE 2–4 (design §c). Default 3.
      k_screen        — pack-wide AoE multiplier; realized clear DPS ≈ single ×
                        effective pack size. RANGE 6–15 (design §c). Default 10.
                        CAPPED by an assumed pack-density input, never raw
                        max-targets (§a honesty boundary).
      movement_cliff_floor — a chain that fully collapses on a cast gap
                        (movement_resilience 0) still clears, slower: factor floor.
                        RANGE 0.3–0.5 (design §c "cliff → heavy penalty"). Default
                        0.4. movement_factor(r) = floor + (1−floor)·r, so a
                        resilient chain (r=1) is 1.0 and a cliff (r=0) is the floor.

    These magnitudes are calibrated so the re-ranked effective_dps INVERTS the peak
    ranking exactly where the ladder does (mobile AoE-spam above OP-burst at the
    same tier) and the inversion sits in the observed 3–9× band — the §d cases.

    SECOND TUNABLE TABLE (outside this config): the `conditional` uptime_factor
    reads the profile's own `uptime`, which for a produced tag comes from
    `cleartime._UPTIME_DEFAULTS` (the documented realized-uptime default per trigger
    class — defensive_sustained 0.9 / enemy_state 0.6 / risk_gated 0.35 / unknown
    0.5). That is a separate tunable surface this proxy does NOT own; a reviewer
    calibrating the conditional arm tunes it there, not here. Flagged so ProxyConfig
    is not mistaken for the whole tunable set.
    """

    t_clear: float = 120.0
    ramp_floor: float = 0.5
    k_cleave: float = 3.0  # range 2–4
    k_screen: float = 10.0  # range 6–15
    movement_cliff_floor: float = 0.4  # range 0.3–0.5

    def __post_init__(self) -> None:
        if self.t_clear <= 0:
            raise ValueError("t_clear must be > 0")
        if not (0.0 <= self.ramp_floor <= 1.0):
            raise ValueError("ramp_floor out of [0,1]")
        if not (0.0 <= self.movement_cliff_floor <= 1.0):
            raise ValueError("movement_cliff_floor out of [0,1]")
        if self.k_cleave <= 0 or self.k_screen <= 0:
            raise ValueError("aoe multipliers must be > 0")


DEFAULT_CONFIG = ProxyConfig()


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def uptime_factor(profile: Profile, *, config: ProxyConfig = DEFAULT_CONFIG) -> float:
    """The temporal-shape factor (design §c `uptime_factor(profile)`):
      sustained    → 1.0 (holds at the priced value)
      ramp(t_ramp) → 1 − t_ramp/(2·t_clear), clamped to [ramp_floor, 1] (the
                     linear-ramp time-average over a clear of length t_clear)
      burst(w, cd) → w/(w+cd) (duty cycle; cd=0 → 1.0, a spammable proc)
      conditional  → uptime (the trigger's documented default, an INPUT)
    """
    if profile.kind == "sustained":
        return 1.0
    if profile.kind == "ramp":
        assert profile.t_ramp is not None
        return _clamp(1.0 - profile.t_ramp / (2.0 * config.t_clear), config.ramp_floor, 1.0)
    if profile.kind == "burst":
        assert profile.window is not None and profile.cooldown is not None
        denom = profile.window + profile.cooldown
        return 1.0 if denom <= 0 else profile.window / denom
    if profile.kind == "conditional":
        assert profile.uptime is not None
        return profile.uptime
    raise ValueError(f"unknown profile kind {profile.kind!r}")  # pragma: no cover


def aoe_multiplier(aoe_shape: AoeShape, *, config: ProxyConfig = DEFAULT_CONFIG) -> float:
    """The peak-vs-clear inversion crux (design §c `aoe_multiplier(aoe_shape)`):
    single → 1.0, cleave → k_cleave, screen → k_screen. This factor is why a
    screen-wide Storm/Wolf Druid or Sorc Ball Lightning OUT-CLEARS an OP-burst Barb
    whose single hit is larger — the ladder is pack-limited."""
    if aoe_shape == "single":
        return 1.0
    if aoe_shape == "cleave":
        return config.k_cleave
    if aoe_shape == "screen":
        return config.k_screen
    raise ValueError(f"unknown aoe_shape {aoe_shape!r}")  # pragma: no cover


def movement_factor(
    movement_resilience: float, *, config: ProxyConfig = DEFAULT_CONFIG
) -> float:
    """The cast-gap survival factor (design §c `movement_factor`): floor + (1−floor)
    × resilience. A resilient chain (resilience 1.0) → 1.0; a chain that collapses
    on a gap (resilience 0.0, the Banished-Lord cliff) → the movement_cliff_floor
    (a heavy but not total penalty — a cliff build still clears, slower)."""
    r = _clamp(movement_resilience, 0.0, 1.0)
    return config.movement_cliff_floor + (1.0 - config.movement_cliff_floor) * r


@dataclass(frozen=True)
class EffectiveDps:
    """The clear-time-re-ranked scalar for one chain, with every factor exposed so a
    result names how the peak was degraded (the peak `chain_product` is never
    lost)."""

    chain_product: float  # the peak-damage score (unchanged; reported alongside)
    effective_dps: float
    uptime_factor: float
    aoe_multiplier: float
    movement_factor: float


def effective_dps(
    chain_product: float,
    profile: UptimeProfile,
    *,
    config: ProxyConfig = DEFAULT_CONFIG,
) -> EffectiveDps:
    """The clear-time proxy for one scored chain (design §c). ORDINAL — the scalar's
    magnitude is not seconds; only its rank vs other chains is validated."""
    uf = uptime_factor(profile.profile, config=config)
    am = aoe_multiplier(profile.aoe_shape, config=config)
    mf = movement_factor(profile.movement_resilience, config=config)
    return EffectiveDps(
        chain_product=chain_product,
        effective_dps=chain_product * uf * am * mf,
        uptime_factor=uf,
        aoe_multiplier=am,
        movement_factor=mf,
    )


@dataclass(frozen=True)
class ScoredChain:
    """A re-ranker input: a build's peak-damage score + its uptime profile. `notes`
    carries provenance (e.g. the [ladder] clear time, the peak-score source) so a
    ranking names its ground truth."""

    name: str
    chain_product: float  # the scorer's peak-damage score (the ×N package multiplier)
    profile: UptimeProfile
    notes: str = ""


@dataclass(frozen=True)
class RankedChain:
    """One re-ranked build: its ordinal `rank` (1 = fastest realized clear proxy),
    the `effective_dps` breakdown, and its `peak_rank` (the rank it HAD by
    chain_product alone) so an inversion is visible at a glance."""

    rank: int
    peak_rank: int
    name: str
    scored: EffectiveDps
    notes: str = ""

    @property
    def inverted(self) -> bool:
        """True when the re-rank moved this build vs the peak-only ranking — the
        clear-time signal did something."""
        return self.rank != self.peak_rank


def rerank(
    chains: list[ScoredChain], *, config: ProxyConfig = DEFAULT_CONFIG
) -> list[RankedChain]:
    """Re-rank scored chains by effective_dps (descending) — the ordinal output the
    §d validation asserts against the ladder. Ties broken by name for determinism.
    Each result carries BOTH its clear-time rank and its peak-only rank so an
    inversion (a build the peak buried but the clear-time proxy surfaces, or vice
    versa) is explicit."""
    peak_order = sorted(chains, key=lambda c: (-c.chain_product, c.name))
    peak_rank = {c.name: i + 1 for i, c in enumerate(peak_order)}

    scored = [(c, effective_dps(c.chain_product, c.profile, config=config)) for c in chains]
    scored.sort(key=lambda cs: (-cs[1].effective_dps, cs[0].name))
    return [
        RankedChain(
            rank=i + 1,
            peak_rank=peak_rank[c.name],
            name=c.name,
            scored=eff,
            notes=c.notes,
        )
        for i, (c, eff) in enumerate(scored)
    ]


def rank_of(ranked: list[RankedChain], name: str) -> int:
    """The 1-based clear-time rank of a named build (KeyError if absent)."""
    for r in ranked:
        if r.name == name:
            return r.rank
    raise KeyError(name)
