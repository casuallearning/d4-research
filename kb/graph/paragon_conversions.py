"""Paragon legendary-node stat→damage conversions ("defense IS offense" et al).

Issue #42 / census gap #5. Legendary paragon nodes carry a snoPassivePower
whose script formula converts a stat into a (capped) damage multiplier.
Castle is the famous one; it is NOT alone (PR #52 review — the first draft
claimed it was, off a regex shaped to Castle).

THE FAMILY (8 nodes, 3.0.3): each is a `MIN(...)` (or clamp×factor) feeding
a damage bonus, with a hard CAP that is a bare numeric literal. Shapes vary
— cap as first or last arg, additive interiors, Compute()-with-math,
attribute sources — so this module:
  1. DETECTS the family broadly (legendary node power SF with a MIN bound +
     a damage/stat source) and extracts the CAP ceiling.
  2. Fully MODELS only the clean `MIN(cap, Compute<X>() * factor)` shape
     (Castle), where a supplied source value gives the realized bonus.
  3. Lists the rest with cap + raw source expression, value UNMODELED.

CASTLE [data + Phil-confirmed history]: MIN(1.5, ComputeArmorDamageReduction
()*1.25). At ~85% armor DR: 0.85*1.25 = +106% → ×2.06 (the +150% cap is
barely reachable). It is a SEPARATE multiplicative bucket [game-knowledge,
not data-derived here — the [x%] desc mark is the only signal]. The ~100×
Phil remembers was the UNCAPPED version seasons ago; the cap landed since —
live data catching the nerf stale recall missed.

Compute*() and attribute sources are runtime — never guessed; the cap is
reported as the ceiling when no source value is supplied.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .d4data import POWER_DIR
from .powers import expand_sf, parse_power_file

# A conversion's CAP is a bare numeric literal argument of a MIN(...) in a
# legendary node power whose formula mentions a damage/stat source.
_MIN_CALL = re.compile(r"MIN\(", re.I)
_NUM_ARG = re.compile(r"^\(*\s*(\d*\.?\d+)\s*\)*$")
_SOURCE_HINT = re.compile(
    r"Compute\w+\(\)|Damage|Crit|Block|Vulnerable|ComboPoints|Resolve|Resource",
    re.I,
)
# the cleanly-modelable shape: MIN(cap, Compute<X>() * factor)
_CASTLE_SHAPE = re.compile(
    r"MIN\(\s*\(*\s*(\d*\.?\d+)\s*\)*\s*,\s*\(*\s*\(*\s*Compute(\w+?)\(\)\s*\)*"
    r"\s*\*\s*\(*\s*(\d*\.?\d+)\s*\)*\s*\)*\s*\)",
    re.I,
)
_COMPUTE_SOURCE = {
    "ArmorDamageReduction": "armor damage reduction (assume cap ~0.85 [assumed])",
}


def _split_min_args(expr: str, start: int) -> tuple[str, str] | None:
    """Top-level two args of the MIN( ) starting at index `start`."""
    i = expr.index("(", start) + 1
    depth, arg, args = 1, "", []
    while i < len(expr) and depth > 0:
        c = expr[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                break
        if depth == 1 and c == ",":
            args.append(arg)
            arg = ""
        else:
            arg += c
        i += 1
    args.append(arg)
    return (args[0], args[1]) if len(args) == 2 else None


@dataclass(frozen=True)
class ParagonConversion:
    node_name: str
    power_name: str
    cap: float  # hard ceiling on the bonus fraction [data]
    source_expr: str  # the non-cap MIN arg (raw) — the converted quantity
    # fully-modeled Compute shape fields (None when only cap is known):
    compute_source: str | None = None
    factor: float | None = None
    provenance: str = "data:node-power-SF"

    @property
    def modeled(self) -> bool:
        return self.compute_source is not None and self.factor is not None

    def bonus_at(self, source_value: float | None) -> tuple[float, str]:
        """Damage-bonus fraction. For modeled (Compute) shapes, computed
        from a supplied source value, capped. For cap-only shapes, the cap
        is the only number we have. No source value → the cap ceiling."""
        if not self.modeled or source_value is None:
            return self.cap, (
                f"cap ceiling +{self.cap*100:g}%"
                + ("" if self.modeled else " [value shape unmodeled — cap only]")
            )
        raw = source_value * self.factor
        bonus = min(self.cap, raw)
        note = (
            f"{source_value:g} x {self.factor:g} = {raw:.3f}"
            + (f" -> capped {self.cap:g}" if raw > self.cap else "")
            + f" => x{1+bonus:.2f}"
        )
        return bonus, note


def detect_conversion(node_name: str, passive_power: str | None) -> ParagonConversion | None:
    if not passive_power:
        return None
    path = POWER_DIR / f"{passive_power}.pow.json"
    if not path.exists():
        return None
    power = parse_power_file(path)
    for sf in power.script_formulas.values():
        expanded, _ = expand_sf(sf, power.script_formulas)
        if not (_MIN_CALL.search(expanded) and _SOURCE_HINT.search(expanded)):
            continue
        # clean Castle shape → fully modeled
        m = _CASTLE_SHAPE.search(expanded)
        if m:
            cap, compute, factor = float(m.group(1)), m.group(2), float(m.group(3))
            return ParagonConversion(
                node_name=node_name,
                power_name=passive_power,
                cap=cap,
                source_expr=f"Compute{compute}()",
                compute_source=_COMPUTE_SOURCE.get(compute, f"Compute{compute}() [runtime]"),
                factor=factor,
            )
        # otherwise: extract the cap (the numeric-literal MIN arg) + raw source
        mm = _MIN_CALL.search(expanded)
        args = _split_min_args(expanded, mm.start())
        if args is None:
            continue
        caps = [(_NUM_ARG.match(a.strip()), a) for a in args]
        cap_arg = next((float(g.group(1)) for g, _ in caps if g), None)
        if cap_arg is None:
            continue
        source = next((a.strip() for g, a in caps if not g), "?")
        return ParagonConversion(
            node_name=node_name,
            power_name=passive_power,
            cap=cap_arg,
            source_expr=source[:80],
        )
    return None


def scan_legendary_conversions() -> dict[str, ParagonConversion]:
    """Every legendary paragon node with a capped stat→damage conversion
    shape. ~73 legendary powers swept; the family is ~8."""
    out: dict[str, ParagonConversion] = {}
    for path in sorted(POWER_DIR.glob("Paragon_*_Legendary_*.pow.json")):
        power_name = path.name.removesuffix(".pow.json")
        conv = detect_conversion(power_name, power_name)
        if conv is not None:
            out[power_name] = conv
    return out
