"""Graph→sim skill-coefficient bridge (epic #1, the calibration backbone).

The sim's `scenario.skill_coefficient` is the per-skill base-damage scalar.
It has been caller-supplied (default 0.5 for WW — a ~7-8x undercount vs the
catalog truth). This module derives it from d4data DIRECTLY: each skill
power's payloads carry `tDamage.tHitpointScalar` formulas (e.g. WW's
`SF_4 = 1.65*Table(34,sLevel) / (AS-tick term)`), evaluated through the
existing DSL (evaluate.py handles Table(N), sLevel, Attacks_Per_Second).

WHAT IS SOLID HERE (data-grounded, tested):
- Per-payload scalar evaluation at a given rank + attack speed (the DSL
  resolves each tHitpointScalar; this part is unit-clean per payload).

WHAT IS AN EMPIRICAL OPERATING-POINT CONSTANT, NOT A CLEAN SCALAR (PR #53
review): the WW coefficient — payloads [0,1,3,5,6] — sums to 7.11 AT
rank 15 / AS 1.225, matching the independent Maxroll-panel-derived 7.08
AT THAT SAME AS (inputs are independent: d4data formulas vs Maxroll panel;
the agreement is single-point, not curve-validated). The sum is
AS-DEPENDENT (7.66 @AS1.0, 7.11 @AS1.225, 6.17 @AS2.0) because it MIXES
AS-normalized per-tick payloads [0,3] with AS-flat payloads [1,5,6] — so
it is NOT a clean per-tick scalar that uniformly scales as 1/AS. Treat
7.11 as a validated constant at Phil's operating point, no more.

WHAT IS NOT YET SOLVED (the open sub-problem — now TWO-part):
1. WHICH payloads stack is NOT derivable from any clean metadata rule —
   eClassBaseDamageScalar, dwPayloadId, scalar text all FAIL to separate
   [0,1,3,5,6] from variants [2,4,7,8] (verified 2026-06-12).
2. UNIT NORMALIZATION: why the stacking set mixes AS-normalized and
   AS-flat payloads is unresolved — a correct per-tick base scalar should
   be AS-uniform. Until both are decoded, this serves skills with a
   recorded set AT a stated AS, the caller default stays explicit, and no
   general auto-lookup is claimed. Curve-fitting a selection to reproduce
   7.11 was deliberately NOT done (PR #52 Castle-regex lesson); the
   [0,1,3,5,6] set is INHERITED from the prior panel cross-check, not
   chosen here to hit the target.
"""

from __future__ import annotations

from dataclasses import dataclass

from .d4data import POWER_DIR
from .evaluate import evaluate_roll
from .powers import expand_sf, parse_power_file

# Payload sets validated against an independent cross-check. Keyed by power
# name. NOT a general rule — each entry is an empirically-matched constant
# with its cross-check recorded (see module docstring).
_VALIDATED_PAYLOAD_SETS: dict[str, tuple[tuple[int, ...], str]] = {
    "Barbarian_Whirlwind": (
        (0, 1, 3, 5, 6),
        "OPERATING-POINT constant: sum 7.11 @rank15/AS1.225 == panel 7.08 "
        "at that AS; AS-dependent (mixes AS-normalized+AS-flat payloads), "
        "not a clean per-tick scalar — PR #53 review",
    ),
}


@dataclass(frozen=True)
class PayloadScalar:
    index: int
    payload_id: int
    formula: str
    value: float | None
    error: str | None


def evaluate_payload_scalars(
    power_name: str, *, skill_level: int, attacks_per_second: float
) -> list[PayloadScalar]:
    """Every payload's tHitpointScalar for a skill power, evaluated at the
    given rank + AS via the DSL. value=None (with error) when a payload's
    scalar references something the offline evaluator can't resolve (e.g.
    upgrade-gated EMPTY_SF placeholders) — never guessed."""
    import json

    path = POWER_DIR / f"{power_name}.pow.json"
    if not path.exists():
        raise FileNotFoundError(power_name)
    power = parse_power_file(path)
    raw = json.loads(path.read_text())
    out: list[PayloadScalar] = []
    for i, pl in enumerate(raw.get("arPayloads") or []):
        sc = ((pl.get("tDamage") or {}).get("tHitpointScalar") or {}).get("value")
        if not sc:
            out.append(PayloadScalar(i, pl.get("dwPayloadId", -1), "", None, "no scalar"))
            continue
        expanded, _ = expand_sf(sc, power.script_formulas)
        res = evaluate_roll(
            expanded, skill_level=skill_level, attacks_per_second=attacks_per_second
        )
        out.append(
            PayloadScalar(
                i, pl.get("dwPayloadId", -1), expanded, res.value, res.error
            )
        )
    return out


def skill_coefficient(
    power_name: str, *, skill_level: int, attacks_per_second: float
) -> tuple[float | None, list[str]]:
    """Data-derived skill coefficient for a power WITH a validated payload
    set. Returns (coefficient, notes); (None, reasons) when the power has no
    recorded set — the bridge does NOT guess a selection (the gating rule is
    unresolved, see module docstring)."""
    entry = _VALIDATED_PAYLOAD_SETS.get(power_name)
    scalars = evaluate_payload_scalars(
        power_name, skill_level=skill_level, attacks_per_second=attacks_per_second
    )
    if entry is None:
        return None, [
            f"{power_name}: no validated payload set — coefficient not "
            f"auto-derivable until payload activation gating is decoded "
            f"[KNOWN_GAPS]. {len(scalars)} payloads evaluated for inspection."
        ]
    indices, cross_check = entry
    total = 0.0
    notes = [f"payload set {indices} [{cross_check}]"]
    for idx in indices:
        ps = next((s for s in scalars if s.index == idx), None)
        if ps is None or ps.value is None:
            return None, notes + [
                f"payload[{idx}] unevaluable ({ps.error if ps else 'missing'})"
            ]
        total += ps.value
        notes.append(f"  payload[{idx}] = {ps.value:.3f}")
    notes.append(f"coefficient = {total:.3f} [data: summed payload scalars]")
    return total, notes
