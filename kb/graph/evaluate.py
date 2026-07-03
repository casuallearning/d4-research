"""Graph formula evaluation: roll formulas → numbers, with an assumptions trail.

Reuses kb/sim/formula_eval (the 53,000×-calibration scar tissue) rather than
re-deriving the DSL. This wrapper owns the graph-specific bridges:

- `FloatRandomRangeWithIntervalUniqueAffixPityBonus` aliased to the plain
  range function (pity distribution ignored — lo/hi bounds are what the args
  state; assumption recorded)
- `Table(N, sLevel)` resolved positionally against
  d4data PowerFormulaTables (the indexing proven by the rank-15 WW anchor)
- `GetTotalAffixBonus()` — runtime function the data can't resolve; the sim
  context DEFAULTS IT TO 0.0 (which would silently zero cap-raiser rolls), so
  this wrapper requires an explicit value and records it as an assumption
- `sLevel` substituted from skill_level when provided (recorded)
- roll='expected' maps to the sim's 'median' midpoint (range distribution
  semantics are an open question — recorded)

NO SILENT GUESSES: anything unresolvable returns value=None with the error
string; assumptions ride along on every successful result.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from kb.sim.formula_eval import EvalContext, FormulaEvalError, evaluate

from .d4data import power_formula_tables

_PITY_ALIAS = re.compile(r"FloatRandomRangeWithIntervalUniqueAffixPityBonus")
_SLEVEL = re.compile(r"\bsLevel\b")
# d4data spells some functions ALL-CAPS where Maxroll's corpus (and the sim
# DSL) use TitleCase — pure spelling aliases, no semantic change
_CASE_ALIASES = (
    (re.compile(r"\bROUND\("), "Round("),
    (re.compile(r"\bFLOOR\("), "Floor("),
)
# Known-unresolvable runtime function families (paragon budget multipliers,
# Sacred/AncestralAffixScalar*, SharedRandomFloat) fall through to the
# evaluator's unknown-function error — value None, never a guess.
# Bare names the SIM resolves silently (masterwork 12 / APS 1.0) — the wrapper
# must intercept them BEFORE the sim does (PR #27 review D1):
_GUARDED_BARE_NAMES = {
    "Item_Refinement_Total": "masterwork_rank",
    "Attacks_Per_Second_Total": "attacks_per_second",
}

_ROLL_MODES = {"min": "min", "expected": "median", "max": "max"}


@dataclass(frozen=True)
class EvalResult:
    value: float | None
    assumptions: tuple[str, ...]
    error: str | None = None


def _graph_table(idx: int, x: int) -> float:
    tables = power_formula_tables()
    if not 0 <= idx < len(tables):
        raise FormulaEvalError(f"Table index {idx} out of range ({len(tables)})")
    values = tables[idx]["values"]
    if not values:
        raise FormulaEvalError(f"Table {idx} ({tables[idx]['name']}) is empty")
    if not 0 <= int(x) < len(values):
        # silent clamping is a silent guess (PR #27 review D2)
        raise FormulaEvalError(
            f"Table {idx} lookup x={x} outside [0, {len(values) - 1}]"
        )
    return values[int(x)]


_RANGE_FN = re.compile(r"RandomInt|RandomFloat|RangeWithInterval")


def evaluate_roll(
    formula: str,
    *,
    item_power: int = 800,
    roll: str = "max",
    legendary_rank: int = 1,
    skill_level: int | None = None,
    total_affix_bonus: float = 1.0,
    masterwork_rank: int | None = None,
    attacks_per_second: float | None = None,
) -> EvalResult:
    """Evaluate one graph formula string. roll: 'min' | 'expected' | 'max'."""
    if roll not in _ROLL_MODES:
        return EvalResult(None, (), error=f"unknown roll mode {roll!r}")

    assumptions: list[str] = []
    text = formula
    for pat, repl in _CASE_ALIASES:
        text = pat.sub(repl, text)

    if _PITY_ALIAS.search(text):
        text = _PITY_ALIAS.sub("FloatRandomRangeWithInterval", text)
        assumptions.append(
            "PityBonus variant evaluated as plain range (pity distribution "
            "ignored; bounds from args) [assumed]"
        )
    if _SLEVEL.search(text):
        if skill_level is None:
            return EvalResult(
                None, tuple(assumptions), error="formula uses sLevel; no skill_level given"
            )
        text = _SLEVEL.sub(str(int(skill_level)), text)
        assumptions.append(f"sLevel={skill_level} [given]")

    # intercept bare names the sim would default silently (PR #27 review D1)
    provided = {"masterwork_rank": masterwork_rank, "attacks_per_second": attacks_per_second}
    for bare, param in _GUARDED_BARE_NAMES.items():
        if re.search(rf"\b{bare}\b", text):
            value = provided[param]
            if value is None:
                return EvalResult(
                    None,
                    tuple(assumptions),
                    error=f"formula uses {bare}; no {param} given",
                )
            text = re.sub(rf"\b{bare}\b", str(float(value)), text)
            assumptions.append(f"{bare}={value} [given]")

    if "GetTotalAffixBonus" in text:
        assumptions.append(f"GetTotalAffixBonus={total_affix_bonus} [assumed]")
    if roll == "expected" and _RANGE_FN.search(text):
        assumptions.append(
            "expected roll = range midpoint (distribution semantics open) [assumed]"
        )

    ctx = EvalContext(
        item_power=item_power,
        legendary_rank=legendary_rank,
        roll_quality=_ROLL_MODES[roll],
        get_total_affix_bonus=lambda: total_affix_bonus,
        get_power_table=_graph_table,
    )
    try:
        value = evaluate(text, ctx)
    except FormulaEvalError as exc:
        return EvalResult(None, tuple(assumptions), error=str(exc))
    return EvalResult(value=value, assumptions=tuple(assumptions))
