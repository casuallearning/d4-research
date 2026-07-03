"""Top-level simulator entry point.

Single entry: `simulate_from_stats(stats, scenario)`.

Caller supplies pre-aggregated bucket totals (the way Maxroll's planner stats
panel shows them: Crit Damage 428%, Vulnerable Damage 368%, etc.) plus the
scenario flags (target vulnerable / overpower / crit, skill coefficient,
overpower baseline). Returns total + per-bucket factor breakdown so the user
sees which bucket is doing the work.

Why no `simulate_from_build`: in adversarial review, that path was found to
use placeholder magnitudes and produce shape-correct value-meaningless output.
Deriving real bucket totals from a Build object requires a Maxroll formula DSL
evaluator AND a per-skill coefficient database AND OP-stack mechanic modeling.
None of those are in v1 scope. Until they are, the honest API is "give me
your stats from Maxroll's planner panel and I'll do the math."
"""

from __future__ import annotations

from dataclasses import dataclass

from .formula import Buckets, Scenario, compute_damage, per_bucket_contribution


def _normalize_mult_entries(entries) -> list:
    """Phase 7 retrofit compat: multiplicative_globals_pct accepts both bare
    floats and (pct, source_label) tuples. Preserve source labels when present
    so downstream diffs can attribute contributions."""
    out = []
    for e in entries or []:
        if isinstance(e, (int, float)):
            out.append(float(e))
        elif isinstance(e, (tuple, list)) and len(e) >= 1:
            try:
                pct = float(e[0])
            except (TypeError, ValueError):
                continue
            label = e[1] if len(e) > 1 else None
            out.append((pct, label) if label is not None else pct)
    return out


@dataclass
class DamageBreakdown:
    total: float
    factors: dict[str, float]
    bucket_breakdown: list[dict]
    scenario: dict
    notes: list[str]

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "factors": self.factors,
            "bucket_breakdown": self.bucket_breakdown,
            "scenario": self.scenario,
            "notes": self.notes,
        }


def simulate_dps_from_build(
    build_dict: dict,
    scenario: Scenario | None = None,
    primary_skill_id: str | None = None,
    fight_duration_s: float = 60.0,
    buff_uptimes: dict[str, float] | None = None,
) -> DamageBreakdown:
    """DPS-over-time simulation. Combines per-tick hit damage × ticks/sec
    + DoT contribution + buff uptime weighting.

    `primary_skill_id` selects which skill's payload + DoT we evaluate.
    `buff_uptimes` lets the caller specify time-windowed buff uptimes; the
    sustained-buff override (kb/sim/uptimes.py) snaps known-100% buffs.
    """
    from ..build import Build
    from .aggregate import aggregate
    from .dot import dot_dps, get_dot_profile
    from .tick_rate import evaluate_skill_payload, get_tick_info
    from .uptimes import weighted_multiplier
    from .formula_eval import EvalContext

    build = Build.from_dict(build_dict)
    s = scenario or Scenario()

    # Single-hit damage from the existing build aggregator
    agg = aggregate(build, target_overpower=s.target_overpower,
                    fists_of_fate_mode=s.fists_of_fate_mode,
                    limitless_rage_stacks=s.limitless_rage_stacks,
                    limitless_rage_per_stack_pct=s.limitless_rage_per_stack_pct)
    hit_out = compute_damage(agg.buckets, s)
    per_hit_damage = hit_out["total"]

    # Tick rate / per-second hit contribution
    base_attack_speed = 1.0 + (agg.buckets.attack_speed_bonus_pct / 100.0)
    hit_dps = per_hit_damage  # default: assume per-second math is in the per_hit
    tick_info = None
    if primary_skill_id:
        tick_info = get_tick_info(primary_skill_id, base_attack_speed)
        if tick_info and tick_info.is_channeled and tick_info.ticks_per_second:
            hit_dps = per_hit_damage * tick_info.ticks_per_second

        # DoT contribution
        dot_profile = get_dot_profile(primary_skill_id)
        if dot_profile:
            dot_ctx = EvalContext(
                item_power=925,
                attacks_per_second_total=base_attack_speed,
                s_level=60,
            )
            dot_per_sec = dot_dps(dot_profile, dot_ctx)
            hit_dps += dot_per_sec

    # Buff uptime weighting
    if buff_uptimes:
        buff_mult = weighted_multiplier(buff_uptimes, build)
        hit_dps *= buff_mult

    notes = list(agg.notes)
    if tick_info:
        notes.append(
            f"primary skill {primary_skill_id}: ticks/sec={tick_info.ticks_per_second}, channeled={tick_info.is_channeled}"
        )
    if buff_uptimes:
        notes.append(f"buff uptime weighting applied: {list(buff_uptimes.keys())}")

    return DamageBreakdown(
        total=hit_dps,
        factors=hit_out["factors"],
        bucket_breakdown=per_bucket_contribution(agg.buckets, s),
        scenario={
            "target_vulnerable": s.target_vulnerable,
            "target_overpower": s.target_overpower,
            "target_crit": s.target_crit,
            "skill_coefficient": s.skill_coefficient,
            "overpower_baseline": s.overpower_baseline,
            "primary_skill_id": primary_skill_id,
            "fight_duration_s": fight_duration_s,
        },
        notes=notes,
    )


def simulate_from_build(build_dict: dict, scenario: Scenario | None = None) -> DamageBreakdown:
    """Build-driven simulation: aggregate buckets via formula evaluator + catalog,
    then run the damage formula. After Phase 7 this is the canonical entry
    point — callers no longer need to hand-supply pre-aggregated stats.

    `build_dict` matches the shape `kb.build.Build.from_dict` consumes.
    """
    from ..build import Build
    from .aggregate import aggregate

    build = Build.from_dict(build_dict)
    s = scenario or Scenario()
    agg = aggregate(build, target_overpower=s.target_overpower,
                    fists_of_fate_mode=s.fists_of_fate_mode,
                    limitless_rage_stacks=s.limitless_rage_stacks,
                    limitless_rage_per_stack_pct=s.limitless_rage_per_stack_pct)
    # Aggregator doesn't currently extract weapon damage / main stat from
    # catalog items (would need d4data weapon-damage-per-ilvl tables). The
    # contract for build-driven sim is "relative scoring" — totals are
    # multiplicative-chain × additive × crit × vuln × OP, with weapon and
    # main stat normalized to 1.0. Callers wanting absolute damage must use
    # simulate_from_stats and hand-supply weapon_damage + main_stat. The
    # notes below tell the caller this happened.
    if agg.buckets.base_weapon_damage <= 0:
        agg.buckets.base_weapon_damage = 1.0
        agg.notes.append("base_weapon_damage normalized to 1.0 (relative-scoring mode); for absolute damage use simulate_from_stats with hand-supplied weapon_damage")
    if agg.buckets.main_stat_value <= 0:
        agg.buckets.main_stat_value = 1.0
        agg.notes.append("main_stat_value normalized to 1.0 (relative-scoring mode); for absolute damage use simulate_from_stats with hand-supplied main_stat")
    out = compute_damage(agg.buckets, s)
    return DamageBreakdown(
        total=out["total"],
        factors=out["factors"],
        bucket_breakdown=per_bucket_contribution(agg.buckets, s),
        scenario={
            "target_vulnerable": s.target_vulnerable,
            "target_overpower": s.target_overpower,
            "target_crit": s.target_crit,
            "skill_coefficient": s.skill_coefficient,
            "overpower_baseline": s.overpower_baseline,
        },
        notes=agg.notes,
    )


def simulate_from_stats(stats: dict, scenario: Scenario | None = None) -> DamageBreakdown:
    """`stats` shape (all percentage values are 0-100 scale):

      {
        "base_weapon_damage": 2817,
        "main_stat_value": 913,
        "additive_pct": 540,                 # sum of CSD + Vuln + OP + Damage-to-X + ...
        "multiplicative_globals_pct": [200, 80, 60, 50, 30],  # each [x]% aspect/set
        "crit_chance_pct": 38.4,
        "crit_damage_pct": 428,
        "vulnerable_damage_pct": 368,
        "overpower_damage_pct": 0,
        "attack_speed_bonus_pct": 15,
      }

    `scenario` overrides defaults (target_vulnerable=True, target_crit=True,
    target_overpower=False, skill_coefficient=1.0, overpower_baseline=1.5).

    Returns DamageBreakdown with `total` (single hit), per-bucket factors,
    and a `notes` list flagging anything the simulator couldn't account for.
    """
    notes: list[str] = []

    b = Buckets(
        base_weapon_damage=float(stats.get("base_weapon_damage", 0)),
        main_stat_value=float(stats.get("main_stat_value", 0)),
        additive_pct=float(stats.get("additive_pct", 0)),
        multiplicative_globals_pct=_normalize_mult_entries(stats.get("multiplicative_globals_pct", [])),
        crit_chance_pct=float(stats.get("crit_chance_pct", 0)),
        crit_damage_pct=float(stats.get("crit_damage_pct", 0)),
        vulnerable_damage_pct=float(stats.get("vulnerable_damage_pct", 0)),
        overpower_damage_pct=float(stats.get("overpower_damage_pct", 0)),
        attack_speed_bonus_pct=float(stats.get("attack_speed_bonus_pct", 0)),
    )

    # Surface anything that looks like the user forgot to give us
    if b.base_weapon_damage <= 0:
        notes.append("base_weapon_damage is 0 — output will be 0")
    if b.additive_pct == 0 and b.crit_damage_pct == 0 and b.vulnerable_damage_pct == 0:
        notes.append(
            "all additive-bucket inputs are 0 (additive_pct + crit_damage + vulnerable_damage). "
            "Maxroll's planner panel typically shows non-zero values for an endgame build — "
            "double-check you've supplied them."
        )

    s = scenario or Scenario()
    out = compute_damage(b, s)
    return DamageBreakdown(
        total=out["total"],
        factors=out["factors"],
        bucket_breakdown=per_bucket_contribution(b, s),
        scenario={
            "target_vulnerable": s.target_vulnerable,
            "target_overpower": s.target_overpower,
            "target_crit": s.target_crit,
            "skill_coefficient": s.skill_coefficient,
            "overpower_baseline": s.overpower_baseline,
        },
        notes=notes,
    )
