"""Pure-function damage formula for D4.

Source: Maxroll "In-Depth Damage Guide" (cached in KB as a fact).

  total = base_weapon_damage
        × skill_coefficient              # per-skill base damage % (user-supplied; v1 doesn't auto-lookup)
        × main_stat_multiplier           # 1 + 0.1% per main-stat point
        × (1 + additive_bucket / 100)    # CSD, Vuln, OP, Damage-to-X all live here
        × Π(1 + multiplicative_i / 100)  # the [x]% aspects + set bonuses
        × crit_factor                    # 1.0 normally; 1.5 baseline + extra CSD when crit
        × vulnerable_factor              # 1.0 normally; 1.2 baseline when vulnerable
        × overpower_factor               # 1.0 normally; baseline OP mult when overpower hit

Notes on the conditional factors:

  CRIT: baseline is 1.5x when the hit crits. CSD% is in the ADDITIVE bucket
  per LoH 1.2.0 changes — but the 1.5 "base crit multiplier" is a separate
  factor that always applies on a crit hit. So a 0% CSD crit = 1.5x; a 200%
  CSD crit on top of e.g. 300% additive = 1.5 × (1 + 5.0) = 9x.

  VULNERABLE: baseline 1.2x when target is vulnerable. Vulnerable Damage %
  is in the additive bucket (same as CSD). 1.2 × (1 + additive_with_vuln).

  OVERPOWER (LoH 3.0+ semantic):
  Overpower is now a STACKING DAMAGE BUFF, not the pre-LoH chance-on-hit
  formula `your_max_life × X + target_max_life × Y`. Stacks come from
  sources like Bone Breaker (paragon legendary), Tidal Aspect, Blood
  Boiling Runic Cleats, and WotB's LoH rework. Each stack adds bonus
  damage (per Phil's in-game testimony: "12 stacks @ ~400% per stack").
  These stacks are injected into the ADDITIVE bucket by op_stacks.augment
  when target_overpower=True (see kb/sim/op_stacks.py).

  We DELIBERATELY no longer carry an `overpower_baseline` multiplier or
  `overpower_damage_pct` field — those were pre-LoH math that contradicted
  the stack-additive injection (double-counting). KNOWN_GAPS entry: cross-
  check the exact LoH per-stack value against current Maxroll docs (Phil's
  vibe is the source today; community math may differ).

  SKILL COEFFICIENT: D4 hits are `weapon_damage × skill_damage_percent`.
  Whirlwind tick is e.g. ~50% of weapon damage per tick. Hammer of the
  Ancients is e.g. ~250% per cast. This number is in-game-tooltip data
  not in Maxroll's planner panel — caller supplies. Defaults to 1.0
  (i.e. raw weapon damage as the hit base).

This is intentionally NOT exact — D4's true math has edge cases (DoT vs hit
buckets, channeled-skill tick aggregation, conditional damage that only
applies under specific status). v1 target accuracy: the formula CAN reach
realistic big-hit numbers when fed realistic inputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Baseline conditional multipliers Blizzard documents (not gear-scaled).
BASE_CRIT_MULTIPLIER = 1.5
BASE_VULNERABLE_MULTIPLIER = 1.2
# DEFAULT_OVERPOWER_BASELINE removed — pre-LoH semantic. LoH OP damage flows
# through additive bucket via op_stacks injection. See OVERPOWER docstring.
# Kept as a no-op constant for any downstream caller that imports it.
DEFAULT_OVERPOWER_BASELINE = 1.0


@dataclass
class Buckets:
    """Per-bucket sums for a single hit. Percentages are stored as 0-100 scale."""

    base_weapon_damage: float = 0.0
    main_stat_value: float = 0.0
    additive_pct: float = 0.0
    # Each entry is (percent_value, source_label). Source label is None when
    # caller doesn't know the source (e.g. simulate_from_stats with raw input).
    # Bare floats are accepted on append for backward compat — normalized in
    # compute_damage. Phase 7 retrofit: source-tracking enables d4_compare_builds
    # to attribute "Build B's chain has 2.3× because of Sescheron Colossal."
    multiplicative_globals_pct: list = field(default_factory=list)
    crit_chance_pct: float = 0.0
    crit_damage_pct: float = 0.0
    vulnerable_damage_pct: float = 0.0
    # overpower_damage_pct kept for back-compat; in LoH semantic the OP
    # contribution comes through additive_pct via op_stacks injection.
    # Default 0 is the right value when LoH-style OP is in effect.
    overpower_damage_pct: float = 0.0
    attack_speed_bonus_pct: float = 0.0
    # Conditional damage that DOES fire in burst-sim scenarios but is excluded
    # from the in-game character panel's "All Damage" stat. Examples: "while
    # wielding a Sword" (Strength glyph radius), "Damage with Fire" (when WW
    # is Fire-converted). compute_damage() folds this into additive when
    # `scenario.conditional_weapon_active=True` (default for burst sims).
    conditional_weapon_pct: float = 0.0
    # DoT-only multiplicative chain entries. Aspects like "All Damage Over Time
    # +X%[x]" (legendary_barb_112) only multiply the DoT portion of damage,
    # not direct hits. Each entry: (pct, source_label). Applied in
    # compute_damage as: total = direct_dmg + dot_dmg × dot_only_chain.
    # See scenario.dot_damage_share for the DoT fraction.
    dot_only_chain_pct: list = field(default_factory=list)
    # DoT Damage bucket — sums "+X% DoT Damage" stats from items/paragon. Per
    # canonical LoH 3.0 damage formula (video reference 2026-05-09): DoT is its
    # OWN multiplicative bucket, not lumped into additive. Becomes (1 + dot_damage_pct/100)
    # factor applied ONLY to DoT portion. Was wrongly routed to additive_pct;
    # corrected when Phil pointed at the canonical damage formula video.
    dot_damage_pct: float = 0.0


@dataclass
class Scenario:
    """Per-fight conditions controlling which conditional factors apply.

    `skill_coefficient`: caller-supplied per-skill base damage multiplier.
        Whirlwind tick = ~0.5; Hammer of the Ancients = ~2.5; Bash = ~1.0.
        Default 1.0 means "raw weapon damage as the hit base" (use for
        sanity checks; not a realistic skill).

    `target_overpower`: when True, op_stacks.augment injects the per-stack
        damage from Bone Breaker / Tidal / Blood Boiling Cleats / WotB into
        the additive bucket. There is no separate `op_x` multiplier in the
        formula anymore — that was pre-LoH math.

    `overpower_baseline`: DEPRECATED no-op (kept for back-compat with old
        callers). Always treated as 1.0 in LoH semantic. The pre-LoH 1.5×
        baseline + boss-HP scaling formula is gone.
    """

    target_vulnerable: bool = True
    target_overpower: bool = False
    target_crit: bool = True
    main_stat_per_point: float = 0.001  # 0.1% per point
    skill_coefficient: float = 1.0
    overpower_baseline: float = 1.0  # no-op in LoH semantic; kept for sig compat
    # Fists of Fate randomization mode. The unique gloves' mechanic is "Your
    # attacks randomly deal X% to 300% of their normal damage" — not a static
    # mult, but a per-attack random scalar. Caller picks which scenario to sim:
    #   None    — don't apply (default; for non-FoF builds or when explicitly modeling baseline)
    #   "max"   — peak roll (3.0× — matches Phil's reported peak crit hits)
    #   "avg"   — average roll (1.5× — matches sustained-DPS averages)
    #   float   — explicit scalar (e.g. 2.0 for "above average")
    # Aggregator detects FoF gloves in build and only contributes when this is set.
    fists_of_fate_mode: str | float | None = None
    # Limitless Rage stack count (the 2H Mace aspect "Each point of Fury you
    # generate increases your damage by X%[x]. This bonus is lost after 4
    # seconds." — caps at 300 stacks per Phil's in-game testimony).
    # When > 0 AND build has the Limitless Rage aspect equipped, contributes
    # `2.80 × stacks` % to the mult chain (or whatever per-stack the rolled
    # value is — defaults to 2.80 for a max-roll). For Phil's typical burst
    # window: 50-100. For peak crit hits during sustained Fury surge: 200-300.
    limitless_rage_stacks: int = 0
    limitless_rage_per_stack_pct: float = 2.80
    # Whether weapon-conditional damage (e.g. "while wielding a Sword") fires
    # in this scenario. True for burst sim (dual-wield is always active);
    # False for panel-state comparison (panel "All Damage" excludes these).
    conditional_weapon_active: bool = True

    # Conditional gating for unique mechanics (charms, aspects, item powers).
    # Detected via desc keywords; values map to whether the condition is met.
    # Defaults reflect a typical WW Barb burst: always Berserking via WW+WotB,
    # Core skill, no Thorns/Basic-skill use, target is Vulnerable+OP+Crit.
    berserking_active: bool = True            # "while Berserking" — true for WW+WotB combo
    fortified_active: bool = False            # "while Fortified" — depends on build
    target_burning: bool = True               # "while Burning" target — true for Fire-converted WW
    self_burning: bool = False                # "while you are Burning" — true ONLY when Blood-Mad Idol-style self-burn equipped
    thorns_build: bool = False                # "Thorns" mechanics — false unless Thorns build
    primary_skill_type: str = "Core"          # "Basic Skill" / "Core Skill" / "Channel" — match for gating
    # Fraction of total damage that comes from DoT (Burning/Bleeding/Poison/etc.).
    # WW Fire-converted has ~7% DoT share by default (per Phil's tooltip 6.13M
    # direct + 14M burn over 5s = ~3M/sec DoT vs ~43M/sec direct). Pure DoT
    # builds (Rend-focused, Necro shadow) would set this much higher.
    # DoT-only [x] aspects multiply only this fraction of damage.
    dot_damage_share: float = 0.07


def compute_damage(b: Buckets, scenario: Scenario | None = None) -> dict:
    """Return {total, factors} for a single hit under `scenario`."""
    s = scenario or Scenario()

    weapon = b.base_weapon_damage
    skill_coef = s.skill_coefficient
    main_stat_x = 1.0 + (b.main_stat_value * s.main_stat_per_point)

    # Per canonical D4 damage formula video (Phil 2026-05-09, authoritative):
    # all stats from the character sheet (Crit Damage, Vulnerable, All Damage,
    # DoT, OP, elemental, etc.) sum into ONE large additive multiplier when
    # their respective conditions trigger. Inherent base values (Crit 50%,
    # Vuln 20%) also fold into this bucket when triggered.
    additive_total = b.additive_pct
    if s.conditional_weapon_active:
        additive_total += b.conditional_weapon_pct
    if s.target_crit:
        additive_total += 50.0  # inherent crit base 50%
        additive_total += b.crit_damage_pct
    if s.target_vulnerable:
        additive_total += 20.0  # inherent vuln base 20%
        additive_total += b.vulnerable_damage_pct
    if s.target_overpower:
        additive_total += b.overpower_damage_pct
    if s.target_burning or s.self_burning:
        additive_total += b.dot_damage_pct
    additive_x = 1.0 + (additive_total / 100.0)

    # Multiplicative chain — [x]-marked stats that are independent multipliers,
    # not part of the additive bucket. These multiply on top of the additive.
    mult_x = 1.0
    for entry in b.multiplicative_globals_pct:
        pct = entry if isinstance(entry, (int, float)) else entry[0]
        mult_x *= 1.0 + (pct / 100.0)
    # DoT-only [x] aspects (legendary_barb_112 etc.) — also independent mults
    # in the chain when DoT damage is being dealt. Per video, they're separate
    # multipliers, not part of the additive bucket.
    if s.target_burning or s.self_burning:
        for entry in (b.dot_only_chain_pct or []):
            pct = entry if isinstance(entry, (int, float)) else entry[0]
            mult_x *= 1.0 + (pct / 100.0)

    # Backward-compat factor names (still reported in `factors` dict).
    crit_x = 1.0  # rolled into additive
    vuln_x = 1.0  # rolled into additive
    op_x = 1.0    # rolled into additive
    dot_x = 1.0   # rolled into additive

    total = weapon * skill_coef * main_stat_x * additive_x * mult_x

    return {
        "total": total,
        "factors": {
            "weapon_damage": weapon,
            "skill_coefficient": skill_coef,
            "main_stat_x": main_stat_x,
            "additive_x": additive_x,
            "multiplicative_x": mult_x,
            "crit_x": crit_x,
            "vulnerable_x": vuln_x,
            "overpower_x": op_x,
        },
    }


def per_bucket_contribution(b: Buckets, scenario: Scenario | None = None) -> list[dict]:
    """Return ordered list of {bucket, factor, x_above_neutral} so the user can
    see which bucket is doing the work — and which is starving."""
    out = compute_damage(b, scenario)
    factors = out["factors"]
    rows = [{
        "bucket": "base_weapon_damage",
        "factor": factors["weapon_damage"],
        "x_above_neutral": factors["weapon_damage"],  # absolute, not a multiplier
    }]
    for label in ["skill_coefficient", "main_stat_x", "additive_x", "multiplicative_x", "crit_x", "vulnerable_x", "overpower_x"]:
        rows.append({
            "bucket": label,
            "factor": factors[label],
            "x_above_neutral": factors[label] - 1.0,
        })
    return rows


def reach_target_with_inputs(
    base_weapon_damage: float,
    skill_coefficient: float,
    additive_pct: float,
    multiplicative_chain_x: float,
    crit_damage_pct: float,
    vulnerable_damage_pct: float,
    overpower_damage_pct: float,
    overpower_baseline: float,
    main_stat_value: float = 0,
) -> float:
    """Convenience for sanity-checking the formula end-to-end against a known
    big-hit number (e.g. Phil's Pit-100 ~90B crit-overpower hit). Computes a
    full crit + vuln + OP hit with the supplied stats."""
    b = Buckets(
        base_weapon_damage=base_weapon_damage,
        main_stat_value=main_stat_value,
        additive_pct=additive_pct,
        multiplicative_globals_pct=[m for m in [(multiplicative_chain_x - 1) * 100] if m > 0],
        crit_damage_pct=crit_damage_pct,
        vulnerable_damage_pct=vulnerable_damage_pct,
        overpower_damage_pct=overpower_damage_pct,
    )
    s = Scenario(
        target_vulnerable=True,
        target_crit=True,
        target_overpower=True,
        skill_coefficient=skill_coefficient,
        overpower_baseline=overpower_baseline,
    )
    return compute_damage(b, s)["total"]
