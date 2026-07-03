"""Evaluator for Maxroll's attribute-formula DSL.

Supports the 13 functions + 1 bare identifier observed in `data.min.json`'s
`attributeFormulas` table:

  Functions (count in corpus):
    FloatRandomRangeWithInterval (1142)
    RandomInt                    (596)
    RandomFloat                  (S14/3.1.0 — 2-arg float sibling of RandomInt)
    IPower                       (557)
    Round                        (520)
    GetTotalAffixBonus           (57)
    CurrentLegendaryRank         (48)
    FloatRangeWithInterval       (21)
    Min                          (6)
    Max                          (3)
    Pin                          (2)
    CurrentWorldTier             (1)
    Floor                        (1)
    ParagonGetGlyphLevel         (1)

  Bare identifier:
    Item_Refinement_Total  (in crafting/salvage formulas — usually allowlist-skipped
                            outside damage scope)

Plus standard arithmetic + comparisons + a single C-style ternary (preprocessed
to Python `if/else` syntax before parsing).

Design choices baked in per adversarial review:
- `EvalContext` carries item_power / world_tier / legendary_rank / masterwork_rank
  + roll_quality + skill/glyph resolvers. NOT flat scalars.
- `roll_quality` defaults to "max" — matches Phil's Pit-100 perfect-roll
  calibration anchor. Overridable to "median" or "min" per scenario.
- Unknown identifier → raises `FormulaEvalError`. Aggregator catches and
  surfaces a structured warning. Never silent 0.
"""

from __future__ import annotations

import ast
import math
import re
from dataclasses import dataclass, field
from typing import Callable, Literal


class FormulaEvalError(Exception):
    """Raised when a formula references an unknown identifier or has a parse error."""


@dataclass
class EvalContext:
    item_power: int = 925
    world_tier: int = 4
    legendary_rank: int = 16
    masterwork_rank: int = 12
    roll_quality: Literal["min", "median", "max"] = "max"
    # Skill-specific context (used by skill-payload + DoT formulas in Phase 8).
    s_level: int = 60                        # skill effective level (rank + bonuses)
    attacks_per_second_total: float = 1.0    # base AS × (1 + AS bonuses)
    # Resolvers. Aggregator wraps these per-affix so e.g. GetTotalAffixBonus
    # returns the correct skill base resource cost for the skill this affix
    # modifies. Default values keep formulas evaluable in unit tests.
    get_total_affix_bonus: Callable[[], float] = field(default=lambda: 0.0)
    get_glyph_level: Callable[[int], int] = field(default=lambda sno: 0)
    get_affix_value: Callable[[int], float] = field(default=lambda sno: 0.0)
    get_power_table: Callable[[int, int], float] = field(default=lambda idx, lvl: 1.0)


# --- Preprocess: C-ternary `cond ? a : b` → Python `(a if cond else b)` ---
# Maxroll's corpus has exactly 1 C-ternary (`CurrentWorldTier()>3?1:0`). The
# greedy regex handles that one case. If a future formula uses nested
# ternaries we'd need a real parser pass.
_C_TERNARY = re.compile(r"^(.+?)\s*\?\s*(.+?)\s*:\s*(.+)$")


def _preprocess(formula: str) -> str:
    m = _C_TERNARY.match(formula)
    if m:
        cond, a, b = m.groups()
        return f"({a} if ({cond}) else {b})"
    return formula


# --- Bare identifiers ---
_BARE_NAMES = {
    "Item_Refinement_Total": lambda ctx: ctx.masterwork_rank,
    # Skill-payload + DoT formulas reference these as bare names:
    "sLevel": lambda ctx: ctx.s_level,
    "Attacks_Per_Second_Total": lambda ctx: ctx.attacks_per_second_total,
}


# --- Function dispatch ---


def _fn_round(args, ctx):
    return round(args[0])


def _fn_floor(args, ctx):
    return math.floor(args[0])


def _fn_min(args, ctx):
    return min(*args)


def _fn_max(args, ctx):
    return max(*args)


def _fn_pin(args, ctx):
    # Pin(x, lo, hi) — clamp x to [lo, hi]. Inferred from name.
    if len(args) != 3:
        raise FormulaEvalError(f"Pin expected 3 args, got {len(args)}")
    return max(args[1], min(args[0], args[2]))


def _fn_ipower(args, ctx):
    return ctx.item_power


def _fn_world_tier(args, ctx):
    return ctx.world_tier


def _fn_legendary_rank(args, ctx):
    return ctx.legendary_rank


def _fn_random_int(args, ctx):
    lo, hi = int(args[0]), int(args[1])
    if ctx.roll_quality == "min":
        return lo
    if ctx.roll_quality == "max":
        return hi
    return (lo + hi) / 2  # median


def _fn_random_float(args, ctx):
    # 2-arg float range RandomFloat(lo, hi) — the float sibling of RandomInt.
    # Appeared in 3.1.0.72592 (S14) tempering recipes where per-stack rolls
    # switched from RandomInt to RandomFloat. Same roll_quality semantics.
    lo, hi = args[0], args[1]
    if ctx.roll_quality == "min":
        return lo
    if ctx.roll_quality == "max":
        return hi
    return (lo + hi) / 2  # median


def _fn_float_range(args, ctx):
    # FloatRandomRangeWithInterval(steps, min, max) and FloatRangeWithInterval
    # both follow this signature in observed corpus.
    if len(args) != 3:
        raise FormulaEvalError(f"FloatRandomRangeWithInterval expected 3 args, got {len(args)}")
    _steps, lo, hi = args[0], args[1], args[2]
    if ctx.roll_quality == "min":
        return lo
    if ctx.roll_quality == "max":
        return hi
    return (lo + hi) / 2


def _fn_total_affix_bonus(args, ctx):
    return ctx.get_total_affix_bonus()


def _fn_glyph_level(args, ctx):
    if len(args) != 1:
        raise FormulaEvalError(f"ParagonGetGlyphLevel expected 1 arg, got {len(args)}")
    return ctx.get_glyph_level(int(args[0]))


def _fn_table(args, ctx):
    """Table(idx, x) → look up powerTables[idx][x] from Maxroll's data."""
    if len(args) != 2:
        raise FormulaEvalError(f"Table expected 2 args, got {len(args)}")
    return ctx.get_power_table(int(args[0]), int(args[1]))


def _fn_affix_value_1(args, ctx):
    """Affix_Value_1(sno) → look up the rolled value of the given affix on this build."""
    if len(args) != 1:
        raise FormulaEvalError(f"Affix_Value_1 expected 1 arg, got {len(args)}")
    return ctx.get_affix_value(int(args[0]))


def _fn_pow(args, ctx):
    """Pow(base, exp) → base ** exp. Seen in DoT decay formulas."""
    if len(args) != 2:
        raise FormulaEvalError(f"Pow expected 2 args, got {len(args)}")
    return args[0] ** args[1]


_FUNCTIONS = {
    "Round": _fn_round,
    "Floor": _fn_floor,
    "Min": _fn_min,
    "Max": _fn_max,
    "Pin": _fn_pin,
    "IPower": _fn_ipower,
    "CurrentWorldTier": _fn_world_tier,
    "CurrentLegendaryRank": _fn_legendary_rank,
    "RandomInt": _fn_random_int,
    "RandomFloat": _fn_random_float,
    "FloatRandomRangeWithInterval": _fn_float_range,
    "FloatRangeWithInterval": _fn_float_range,
    "GetTotalAffixBonus": _fn_total_affix_bonus,
    "ParagonGetGlyphLevel": _fn_glyph_level,
    # Phase 8 additions (skill-payload + DoT formulas):
    "Table": _fn_table,
    "Affix_Value_1": _fn_affix_value_1,
    "Pow": _fn_pow,
}


# --- AST walker ---


def evaluate(formula: str, ctx: EvalContext | None = None) -> float:
    """Evaluate a Maxroll formula string against the supplied context.

    Raises FormulaEvalError on parse failure or unknown identifier.
    """
    if ctx is None:
        ctx = EvalContext()
    src = _preprocess(formula.strip())
    try:
        tree = ast.parse(src, mode="eval").body
    except SyntaxError as e:
        raise FormulaEvalError(f"cannot parse {formula!r}: {e}") from e
    return _walk(tree, ctx)


def _walk(node: ast.AST, ctx: EvalContext) -> float:
    if isinstance(node, ast.Constant):
        return node.value

    if isinstance(node, ast.Name):
        if node.id in _BARE_NAMES:
            return _BARE_NAMES[node.id](ctx)
        # Functions called with no args sometimes appear as bare names
        # (e.g. IPower without parens — not observed but defensive).
        if node.id in _FUNCTIONS:
            return _FUNCTIONS[node.id]([], ctx)
        raise FormulaEvalError(f"unknown bare identifier {node.id!r}")

    if isinstance(node, ast.UnaryOp):
        v = _walk(node.operand, ctx)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
        raise FormulaEvalError(f"unknown unary op {type(node.op).__name__}")

    if isinstance(node, ast.BinOp):
        l, r = _walk(node.left, ctx), _walk(node.right, ctx)
        op = node.op
        if isinstance(op, ast.Add):
            return l + r
        if isinstance(op, ast.Sub):
            return l - r
        if isinstance(op, ast.Mult):
            return l * r
        if isinstance(op, ast.Div):
            return l / r if r != 0 else 0.0
        if isinstance(op, ast.Pow):
            return l ** r
        if isinstance(op, ast.FloorDiv):
            return l // r if r != 0 else 0.0
        if isinstance(op, ast.Mod):
            return l % r if r != 0 else 0.0
        raise FormulaEvalError(f"unknown binop {type(op).__name__}")

    if isinstance(node, ast.Compare):
        # Handles `CurrentWorldTier()>3` style comparisons.
        l = _walk(node.left, ctx)
        for op, comp in zip(node.ops, node.comparators):
            r = _walk(comp, ctx)
            ok = (
                (isinstance(op, ast.Gt) and l > r)
                or (isinstance(op, ast.Lt) and l < r)
                or (isinstance(op, ast.GtE) and l >= r)
                or (isinstance(op, ast.LtE) and l <= r)
                or (isinstance(op, ast.Eq) and l == r)
                or (isinstance(op, ast.NotEq) and l != r)
            )
            if not ok:
                return False
            l = r
        return True

    if isinstance(node, ast.IfExp):
        # Python ternary `a if cond else b` (post-preprocess).
        return _walk(node.body, ctx) if _walk(node.test, ctx) else _walk(node.orelse, ctx)

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise FormulaEvalError("only named function calls supported")
        fname = node.func.id
        if fname not in _FUNCTIONS:
            raise FormulaEvalError(f"unknown function {fname!r}")
        args = [_walk(a, ctx) for a in node.args]
        return _FUNCTIONS[fname](args, ctx)

    raise FormulaEvalError(f"unsupported AST node {type(node).__name__}")


def evaluate_tiered(formula_list: list[dict], ctx: EvalContext | None = None) -> float:
    """Maxroll formula entries are lists like
       [{"power": 0, "formula": "..."}, {"power": 590, "formula": "..."}, ...]

    Pick the entry whose `power` is the highest threshold ≤ ctx.item_power,
    then evaluate that formula. v1 default if multiple match: highest threshold.
    """
    if ctx is None:
        ctx = EvalContext()
    if not formula_list:
        raise FormulaEvalError("empty formula list")
    eligible = [e for e in formula_list if e.get("power", 0) <= ctx.item_power]
    if not eligible:
        # ctx.item_power is below all thresholds — use the lowest tier.
        eligible = [min(formula_list, key=lambda e: e.get("power", 0))]
    best = max(eligible, key=lambda e: e.get("power", 0))
    return evaluate(best["formula"], ctx)
