"""Per-skill ticks-per-second derivation from Maxroll's skill payload scalars.

Per the Phase 8 critic: there are NO breakpoint tables in Maxroll's data.
The scalar formula already encodes tick rate (e.g. WW's `.../(1/(0.4333.../AS))`
simplifies to `... × AS/0.4333` — per-tick × ticks/sec = DPS-shape).

We don't need to "compute ticks/sec" as a separate quantity. We just evaluate
the scalar formula at the build's `Attacks_Per_Second_Total` and use the
result directly.

This module exists as a thin convenience for callers asking "what's my
effective ticks/sec on Whirlwind" — reads the scalar formula, looks for the
WW-style tick-rate-encoding pattern, returns a derived ticks/sec.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .. import maxroll_catalog as mc
from .formula_eval import EvalContext, evaluate


@dataclass
class TickInfo:
    skill_id: str
    is_channeled: bool
    ticks_per_second: float | None
    base_period_seconds: float | None
    raw_scalar: str | None


# Pattern for the WW-style "1/(BASE_PERIOD/Attacks_Per_Second_Total)" denominator.
_AS_DENOM_PAT = re.compile(r"1/\((\d+\.?\d*)/Attacks_Per_Second_Total\)")


def get_tick_info(skill_id: str, attack_speed: float = 1.0) -> TickInfo | None:
    skill = mc.get_skill(skill_id)
    if not skill:
        return None
    is_channeled = bool(skill.get("channeled", False))
    payloads = skill.get("payloads") or []
    if not payloads or not isinstance(payloads[0], dict):
        return TickInfo(skill_id, is_channeled, None, None, None)
    damage = payloads[0].get("damage") or {}
    scalar = damage.get("scalar")
    if not isinstance(scalar, str):
        return TickInfo(skill_id, is_channeled, None, None, scalar if isinstance(scalar, (int, float)) else None)

    # Detect WW-style tick rate pattern
    m = _AS_DENOM_PAT.search(scalar)
    if m:
        base_period = float(m.group(1))
        ticks_per_sec = attack_speed / base_period
        return TickInfo(skill_id, True, ticks_per_sec, base_period, scalar)

    return TickInfo(skill_id, is_channeled, None, None, scalar)


def evaluate_skill_payload(skill_id: str, payload_index: int, ctx: EvalContext) -> float:
    """Evaluate a skill's payload scalar at the supplied context. For channeled
    skills like WW the result IS DPS-shape; for instant skills it's per-cast."""
    skill = mc.get_skill(skill_id)
    if not skill:
        return 0.0
    payloads = skill.get("payloads") or []
    if payload_index >= len(payloads):
        return 0.0
    payload = payloads[payload_index]
    if not isinstance(payload, dict):
        return 0.0
    damage = payload.get("damage") or {}
    scalar = damage.get("scalar")
    if isinstance(scalar, (int, float)):
        return float(scalar)
    if not isinstance(scalar, str):
        return 0.0
    try:
        return evaluate(scalar, ctx)
    except Exception:
        return 0.0
