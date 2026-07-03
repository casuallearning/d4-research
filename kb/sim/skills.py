"""Per-skill profile derived from Maxroll's `skills` table.

Provides `SkillProfile` (base damage coefficient, base resource cost, channeled
flag, base attack speed key) for every skill in Maxroll's catalog. Used by the
formula evaluator (`GetTotalAffixBonus` callback) and the aggregator (skill
coefficient feeds the per-hit base damage).

Maxroll's `skills` entry shape (from the data file inspection):
  {
    "name": "Whirlwind",
    "category": "core",
    "tags": [...],
    "channeled": true,
    "baseAttackSpeed": "SF_9",
    "resource": "Fury",
    "baseCost": 25,
    "damagePercent": [{"power": 0, "formula": "..."}],  # per-tier formula
    ...
  }

Real keys depend on what Maxroll publishes; we tolerate missing fields with
sensible defaults.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from typing import Any

from .. import maxroll_catalog as mc
from .formula_eval import EvalContext, FormulaEvalError, evaluate_tiered


@dataclass
class SkillProfile:
    skill_id: str
    name: str | None = None
    category: str | None = None        # core / basic / defensive / mastery / ultimate
    channeled: bool = False
    base_attack_speed: str | None = None
    resource: str | None = None
    base_cost: float = 0.0
    damage_coefficient: float = 1.0    # per-hit base damage % (e.g. 0.5 = 50% of weapon)
    raw: dict[str, Any] | None = None  # original Maxroll entry for debugging


def _coerce_coefficient(skill_dict: dict, ctx: EvalContext | None = None) -> float:
    """Pull the damage coefficient from whatever field name Maxroll uses.

    Tries common keys in priority order; falls back to 1.0 (raw weapon damage)
    if nothing matches. Caller can override.
    """
    ctx = ctx or EvalContext()
    for key in ("damagePercent", "damageCoef", "skillCoef", "damage", "baseDmgPct"):
        val = skill_dict.get(key)
        if not val:
            continue
        # Could be a number, a list of {power, formula}, or a flat string formula
        if isinstance(val, (int, float)):
            return float(val) / 100 if val > 10 else float(val)
        if isinstance(val, list):
            try:
                raw = evaluate_tiered(val, ctx)
                # Coefficient is a percentage in Maxroll's data (e.g. 50 means 0.5x)
                return raw / 100 if raw > 10 else raw
            except (FormulaEvalError, TypeError, KeyError, ZeroDivisionError):
                continue
        if isinstance(val, str):
            from .formula_eval import evaluate
            try:
                raw = evaluate(val, ctx)
                return raw / 100 if raw > 10 else raw
            except (FormulaEvalError, TypeError, KeyError, ZeroDivisionError):
                continue
    return 1.0


@functools.lru_cache(maxsize=4096)
def get_skill_profile(skill_id: str, item_power: int = 925) -> SkillProfile | None:
    """Fetch a typed SkillProfile for the given skill ID. Cached."""
    raw = mc.get_skill(skill_id)
    if raw is None:
        return None
    ctx = EvalContext(item_power=item_power)
    return SkillProfile(
        skill_id=skill_id,
        name=raw.get("name", skill_id),
        category=raw.get("category"),
        channeled=bool(raw.get("channeled", False)),
        base_attack_speed=raw.get("baseAttackSpeed"),
        resource=raw.get("resource"),
        base_cost=float(raw.get("baseCost", 0) or 0),
        damage_coefficient=_coerce_coefficient(raw, ctx),
        raw=raw,
    )


def derive_skill_payload_scalars(
    skill_id: str,
    s_level: int = 15,
    attacks_per_second_total: float = 1.0,
    item_power: int = 925,
) -> dict:
    """Evaluate every payload's damage scalar for a skill at the supplied
    rank + AS context. Returns a dict suitable for surfacing OPTIONS to a
    caller — DO NOT silently auto-pick one.

    Returns:
      {
        "skill_id": str,
        "rank": s_level,
        "as_total": attacks_per_second_total,
        "payloads": [
          {"index": i, "damage_type": int, "raw_scalar": str|float, "evaluated": float|None, "error": str|None},
          ...
        ],
        "type0_sum": float,           # sum of all type-0 (direct damage) payloads
        "type0_primary": float|None,  # first type-0 payload's value (typically the main damage)
      }

    Why options not auto-pick: WW has 8 type-0 payloads. Some are upgrade
    variants (alternative paths from Enhanced/Furious/etc), some are secondary
    effects (dust devil at 0.25× the primary), some are AS-scaled and some
    aren't. Summing them all = 8.34× for WW, but that's almost certainly
    wrong (mixes alternates with additions). Picking primary = 1.49×, much
    closer to community-cited "WW per tick is ~half weapon damage at low
    ranks." The right pick depends on understanding which payloads fire
    together — caller's call.
    """
    raw = mc.get_skill(skill_id)
    if raw is None:
        return {"skill_id": skill_id, "error": "skill not in catalog", "payloads": []}

    def get_pt(idx, lvl):
        pt = mc._data().get("powerTables")
        if isinstance(pt, list) and 0 <= idx < len(pt):
            tbl = pt[idx]
            if isinstance(tbl, list) and 0 <= lvl < len(tbl):
                return tbl[lvl]
        return 0

    ctx = EvalContext(
        item_power=item_power,
        s_level=s_level,
        attacks_per_second_total=attacks_per_second_total,
        get_power_table=get_pt,
    )
    out_payloads = []
    type0_sum = 0.0
    type0_primary = None
    for i, p in enumerate(raw.get("payloads") or []):
        if not isinstance(p, dict):
            continue
        dmg = p.get("damage") or {}
        dtype = dmg.get("type")
        scalar = dmg.get("scalar")
        evaluated, err = None, None
        if isinstance(scalar, str):
            try:
                from .formula_eval import evaluate as _eval
                evaluated = _eval(scalar, ctx)
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
        elif scalar is not None:
            try:
                evaluated = float(scalar)
            except (TypeError, ValueError):
                err = "non-numeric literal"
        out_payloads.append({
            "index": i,
            "damage_type": dtype,
            "raw_scalar": scalar,
            "evaluated": evaluated,
            "error": err,
        })
        if dtype == 0 and isinstance(evaluated, (int, float)) and evaluated > 0:
            type0_sum += evaluated
            if type0_primary is None:
                type0_primary = evaluated

    return {
        "skill_id": skill_id,
        "rank": s_level,
        "as_total": attacks_per_second_total,
        "payloads": out_payloads,
        "type0_sum": type0_sum,
        "type0_primary": type0_primary,
    }


def lookup_base_cost(skill_id: str) -> float:
    """Convenience: just the resource cost. Used by the formula evaluator's
    `GetTotalAffixBonus` callback when an affix scales by skill cost."""
    profile = get_skill_profile(skill_id)
    return profile.base_cost if profile else 0.0
