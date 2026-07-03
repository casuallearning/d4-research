"""Optimization objectives.

Phase 9 critic flagged: 'goal=bossing' is mushy. Maps to at least 4 distinct
objectives (single-hit nuke / sustained DPS / OP burst / tank). Each scores
candidate builds differently. The proposer / optimizer must choose ONE
objective and rank against it; ranking on a default `total_damage` is wrong
for half of "bossing" interpretations.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from ..sim.engine import simulate_dps_from_build, simulate_from_build
from ..sim.formula import Scenario


class Objective(Enum):
    SINGLE_HIT_NUKE = "single_hit_nuke"  # max one-shot crit-OP hit
    SUSTAINED_DPS = "sustained_dps"      # DPS-over-time
    OP_BURST = "op_burst"                # OP-stack-fueled burst window
    TANK = "tank"                        # toughness / damage-reduction


# Common goal strings → Objective mapping. Falls back to SINGLE_HIT_NUKE if no match.
_GOAL_ALIASES: dict[str, Objective] = {
    "bossing": Objective.SINGLE_HIT_NUKE,
    "boss": Objective.SINGLE_HIT_NUKE,
    "boss kill": Objective.SINGLE_HIT_NUKE,
    "single hit": Objective.SINGLE_HIT_NUKE,
    "nuke": Objective.SINGLE_HIT_NUKE,
    "burst": Objective.OP_BURST,
    "overpower": Objective.OP_BURST,
    "op": Objective.OP_BURST,
    "speedfarm": Objective.SUSTAINED_DPS,
    "speed farm": Objective.SUSTAINED_DPS,
    "farming": Objective.SUSTAINED_DPS,
    "clear speed": Objective.SUSTAINED_DPS,
    "pit push": Objective.SUSTAINED_DPS,  # endgame Pit clears care about sustained
    "tank": Objective.TANK,
    "survival": Objective.TANK,
    "defense": Objective.TANK,
}


def parse_goal(goal: str) -> Objective:
    """Map a free-text goal to an Objective. Default: SINGLE_HIT_NUKE.

    Tries exact match first, then keyword presence.
    """
    g = (goal or "").strip().lower()
    if g in _GOAL_ALIASES:
        return _GOAL_ALIASES[g]
    for alias, obj in _GOAL_ALIASES.items():
        if alias in g:
            return obj
    return Objective.SINGLE_HIT_NUKE


@dataclass
class Score:
    objective: Objective
    value: float
    breakdown: dict


def score_build(build_dict: dict, objective: Objective, scenario: Scenario | None = None) -> Score:
    """Compute the build's score under the given objective.

    NOTE on dual-scenario evaluation (Phase 9 critic amendment): for
    SINGLE_HIT_NUKE and OP_BURST the scoring scenario sets target_overpower=True
    so OP-stack-enabling candidates rank correctly. For SUSTAINED_DPS we use
    the user-supplied scenario as-is (sustained scenarios usually don't crit-OP
    every hit). Caller can override by passing an explicit scenario.
    """
    if objective == Objective.SINGLE_HIT_NUKE:
        s = scenario or Scenario(target_crit=True, target_vulnerable=True, target_overpower=True)
        out = simulate_from_build(build_dict, s)
        return Score(objective=objective, value=out.total, breakdown={"hit": out.total, "factors": out.factors})
    if objective == Objective.OP_BURST:
        s = scenario or Scenario(target_crit=True, target_vulnerable=True, target_overpower=True)
        out = simulate_from_build(build_dict, s)
        return Score(objective=objective, value=out.total, breakdown={"op_hit": out.total, "factors": out.factors})
    if objective == Objective.SUSTAINED_DPS:
        s = scenario or Scenario(target_crit=True, target_vulnerable=True, target_overpower=False)
        out = simulate_dps_from_build(build_dict, s)
        return Score(objective=objective, value=out.total, breakdown={"dps": out.total, "factors": out.factors})
    if objective == Objective.TANK:
        # Crude: sum defensive contributions. v1 placeholder; refine when Phil
        # asks a tank question and the scoring matters.
        s = scenario or Scenario(target_crit=False, target_vulnerable=False, target_overpower=False)
        out = simulate_from_build(build_dict, s)
        # Higher score = more toughness. v1 uses inverse hit damage as a proxy
        # (tankier builds tend to lose offensive output). NOT a real toughness model.
        return Score(objective=objective, value=-out.total, breakdown={"proxy": -out.total, "note": "v1 placeholder; real toughness model deferred"})
    raise ValueError(f"unknown objective: {objective}")
