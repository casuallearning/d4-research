"""Overpower-against-target model.

Per the D4 community-canonical formula:

  OP additional damage = (your_max_life × X% + target_max_life × Y%)

Where X and Y depend on Fortified state. Against bosses with billions of HP,
target_max_life dominates → effective baseline can be 100-1000× single hit.

The Scenario already takes an `overpower_baseline` float — this module provides
helpers to compute that baseline from a target/build description rather than
the user supplying it raw.
"""

from __future__ import annotations

from dataclasses import dataclass

# Community-canonical OP coefficients (per Maxroll Damage Guide):
#   Without Fortify: your_max_life × 0.50 + target_max_life × 0.40%
#   With Fortify:    your_max_life × 1.00 + target_max_life × 0.40%
# (Numbers approximate; actual game values within a factor of ~1.5 of these.)

YOUR_LIFE_COEF_BASE = 0.50
YOUR_LIFE_COEF_FORTIFIED = 1.00
TARGET_LIFE_COEF = 0.004  # 0.4%


@dataclass
class OverpowerTarget:
    target_max_life: float       # e.g. 50_000_000_000 for Pit boss
    your_max_life: float = 8000  # default mid-game
    fortified: bool = True       # most builds keep fortify up


def overpower_baseline(target: OverpowerTarget) -> float:
    """Baseline OP multiplier against the supplied target.

    Returns the multiplier that goes into Scenario.overpower_baseline. With a
    Pit-boss target_max_life ~50B and 8K player life, fortified, this returns
    ~200,000,000 — the OP hit's 'free additional damage' on top of the regular
    weapon-times-buckets calculation.

    For boss-level math you'd typically express this as a multiplier above the
    normal hit baseline, so divide-and-floor by the expected base hit:
      baseline = max(1.5, op_total / base_hit)
    """
    you_coef = YOUR_LIFE_COEF_FORTIFIED if target.fortified else YOUR_LIFE_COEF_BASE
    return target.your_max_life * you_coef + target.target_max_life * TARGET_LIFE_COEF


# Common boss reference HP for Pit tiers — community-derived, approximate.
PIT_BOSS_HP = {
    50: 5_000_000_000,
    75: 25_000_000_000,
    100: 90_000_000_000,
    120: 250_000_000_000,
    150: 800_000_000_000,
}


def pit_boss_target(tier: int, your_max_life: float = 8000, fortified: bool = True) -> OverpowerTarget:
    """Convenience: build an OverpowerTarget for a Pit tier."""
    # Linear-ish interpolate between known anchors; clamp to nearest above for unknown tiers
    sorted_tiers = sorted(PIT_BOSS_HP.keys())
    if tier <= sorted_tiers[0]:
        hp = PIT_BOSS_HP[sorted_tiers[0]]
    elif tier >= sorted_tiers[-1]:
        hp = PIT_BOSS_HP[sorted_tiers[-1]] * (1.5 ** ((tier - sorted_tiers[-1]) / 10))
    else:
        # Find bracketing tiers
        lo = max(t for t in sorted_tiers if t <= tier)
        hi = min(t for t in sorted_tiers if t >= tier)
        if lo == hi:
            hp = PIT_BOSS_HP[lo]
        else:
            frac = (tier - lo) / (hi - lo)
            hp = PIT_BOSS_HP[lo] + frac * (PIT_BOSS_HP[hi] - PIT_BOSS_HP[lo])
    return OverpowerTarget(target_max_life=hp, your_max_life=your_max_life, fortified=fortified)
