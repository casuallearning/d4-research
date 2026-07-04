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

from .d4data import AFFIX_DIR, attribute_formula_entries, power_formula_tables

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

# The dual-source Affix_Value cross-ref: `Affix_Value_N#AffixName` — a power
# formula pulling in the rolled value of attribute `Affix_Value_N` on ANOTHER
# affix file (e.g. Boulder's SF_43 = `Affix_Value_1#Amulet_Unique_Druid_100 *
# SF_0`). Distinct from the `Affix_Value_N(sno)` FUNCTION form and from the many
# other `Name#Power` runtime stats (`Percent_Bonus_*_Per_Power#…`), which stay
# unresolved (not-evaluable) by design — only this exact pattern resolves.
_AFFIX_VALUE_REF = re.compile(r"\bAffix_Value_(\d+)#([A-Za-z_]\w*)")
_AFFIX_XREF_MAX_DEPTH = 2  # an affix value that itself pulls another affix value


def _resolve_affix_value_ref(
    n: int, affix_name: str, *, item_power: int, roll: str, _depth: int
) -> tuple[float | None, str | None]:
    """Resolve `Affix_Value_{n}#{affix_name}` to its rolled numeric value at the
    pinned roll. Returns (value, error). NEVER guesses: a missing file, missing
    `Affix_Value_n` attribute, or a value formula that itself fails to evaluate
    all return (None, <named reason>) so the whole payload is marked
    not-evaluable with the offending ref named."""
    from .affixes import parse_affix_file

    ref = f"Affix_Value_{n}#{affix_name}"
    path = AFFIX_DIR / f"{affix_name}.aff.json"
    if not path.exists():
        return None, f"affix cross-ref {ref}: affix file not found"
    try:
        node = parse_affix_file(path, attribute_formula_entries())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, f"affix cross-ref {ref}: cannot parse affix ({exc})"

    attr_name = f"Affix_Value_{n}"
    attr = next((a for a in node.attributes if a.attr_name == attr_name), None)
    if attr is None:
        return None, f"affix cross-ref {ref}: no {attr_name} attribute on affix"

    spec = attr.value
    if spec.kind == "inline" and spec.inline_formula:
        value_formula = spec.inline_formula
    elif spec.kind == "gbid" and spec.ranges:
        # item-power-segmented live roll: pick the highest tier at/below IP.
        eligible = [r for r in spec.ranges if r.item_power_start <= item_power]
        chosen = max(
            eligible or spec.ranges, key=lambda r: r.item_power_start
        )
        value_formula = chosen.formula
    else:
        return None, f"affix cross-ref {ref}: {attr_name} has no evaluable value source"

    inner = evaluate_roll(
        value_formula, item_power=item_power, roll=roll, _affix_depth=_depth + 1
    )
    if inner.value is None:
        return None, f"affix cross-ref {ref}: value formula not evaluable ({inner.error})"
    return inner.value, None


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
    mod_flags: dict[str, bool] | None = None,
    _affix_depth: int = 0,
) -> EvalResult:
    """Evaluate one graph formula string. roll: 'min' | 'expected' | 'max'.

    mod_flags supplies the skill-modifier upgrade assignment (`Mod.UpgradeB`,
    `Mod.Shapeshift_Default`, …) for this evaluation — the caller enumerates the
    combinations. `Affix_Value_N#AffixName` cross-refs are resolved through the
    affix loaders at the pinned roll; an unresolvable one returns value=None with
    the ref named (never a guess)."""
    if roll not in _ROLL_MODES:
        return EvalResult(None, (), error=f"unknown roll mode {roll!r}")
    if _affix_depth > _AFFIX_XREF_MAX_DEPTH:
        return EvalResult(
            None, (), error="affix cross-ref nesting exceeded depth limit"
        )

    assumptions: list[str] = []
    text = formula
    for pat, repl in _CASE_ALIASES:
        text = pat.sub(repl, text)

    # Resolve dual-source Affix_Value cross-refs to numeric literals BEFORE the
    # sim parses (the `#` would otherwise be read as a Python comment). Each
    # resolved ref rides an assumption; the first unresolvable one fails the
    # whole expression with its name in the error.
    affix_error: list[str] = []

    def _sub_affix(m: re.Match) -> str:
        if affix_error:
            return m.group(0)
        n, affix_name = int(m.group(1)), m.group(2)
        value, err = _resolve_affix_value_ref(
            n, affix_name, item_power=item_power, roll=roll, _depth=_affix_depth
        )
        if value is None:
            affix_error.append(err or "affix cross-ref unresolved")
            return m.group(0)
        assumptions.append(f"Affix_Value_{n}#{affix_name}={value:.4g} [{roll} roll]")
        return f"({value!r})"

    text = _AFFIX_VALUE_REF.sub(_sub_affix, text)
    if affix_error:
        return EvalResult(None, tuple(assumptions), error=affix_error[0])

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

    if mod_flags:
        assumptions.append(
            "Mod flags: "
            + ", ".join(f"{k}={'on' if v else 'off'}" for k, v in sorted(mod_flags.items()))
            + " [assigned]"
        )

    ctx = EvalContext(
        item_power=item_power,
        legendary_rank=legendary_rank,
        roll_quality=_ROLL_MODES[roll],
        mod_flags=mod_flags,
        get_total_affix_bonus=lambda: total_affix_bonus,
        get_power_table=_graph_table,
    )
    try:
        value = evaluate(text, ctx)
    except FormulaEvalError as exc:
        return EvalResult(None, tuple(assumptions), error=str(exc))
    return EvalResult(value=value, assumptions=tuple(assumptions))
