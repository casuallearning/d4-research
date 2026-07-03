"""DoT (damage-over-time) bucket — reads `buffs[].dot.damage.scalar` from
Maxroll's skill data. Per Phase 8 critic: do NOT invent a DoT coefficient.
The DoT is a separately-budgeted payload sized to roughly equal the hit; the
scalar is in the data.
"""

from __future__ import annotations

from dataclasses import dataclass

from .. import maxroll_catalog as mc
from .formula_eval import EvalContext, FormulaEvalError, evaluate


@dataclass
class DotProfile:
    skill_id: str
    scalar_formula: str | None
    duration: float
    damage_type: int            # 0=physical, 1=fire, 2=cold, etc. per Maxroll convention
    raw: dict | None = None


def get_dot_profile(skill_id: str) -> DotProfile | None:
    """Fetch the first DoT-bearing buff on a skill, if any."""
    skill = mc.get_skill(skill_id)
    if not skill:
        return None
    for buff in skill.get("buffs") or []:
        if not isinstance(buff, dict):
            continue
        dot = buff.get("dot")
        if not isinstance(dot, dict):
            continue
        damage = dot.get("damage") or {}
        scalar = damage.get("scalar")
        # Duration may be a number or a formula
        duration = buff.get("duration", 5)
        return DotProfile(
            skill_id=skill_id,
            scalar_formula=scalar if isinstance(scalar, str) else None,
            duration=float(duration) if isinstance(duration, (int, float)) else 5.0,
            damage_type=damage.get("type", 0),
            raw=buff,
        )
    return None


def evaluate_dot_damage(profile: DotProfile, ctx: EvalContext) -> float:
    """Return the total DoT damage (scalar units) over its duration.

    The scalar in Maxroll's data IS the total damage budget for the DoT; per
    the critic, this is "separately budgeted from the hit, sized to roughly
    equal the hit." Don't divide by duration unless you want per-tick — for
    DPS-over-time we want total / fight_duration which is different math.
    """
    if profile.scalar_formula is None:
        return 0.0
    try:
        return evaluate(profile.scalar_formula, ctx)
    except FormulaEvalError:
        return 0.0


def dot_dps(profile: DotProfile, ctx: EvalContext) -> float:
    """Damage-per-second contribution of a DoT, assuming sustained uptime.

    For Bleed/Burn/Poison the DoT runs for `duration` seconds dealing total =
    `evaluate_dot_damage`. DPS contribution = total / duration. Sustained
    refresh is the assumption — most channeled or fast-cast skills refresh
    DoTs faster than they decay so the user is always under one stack.
    """
    if profile.duration <= 0:
        return 0.0
    return evaluate_dot_damage(profile, ctx) / profile.duration
