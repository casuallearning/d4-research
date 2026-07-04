"""Power cooldown + payload target-shape EVALUATORS (clear-time axis, loop 2 #16
slice 2 — design §f slice 2, cleartime-design.md §b).

The powers pass (powers.py) now CAPTURES three raw fields off each .pow.json —
`cooldown_formula` (tCooldownTime), `targeting_type` (ePowerTargetingType),
`attack_radius_formula` (tAttackRadius). This module EVALUATES them into the two
clear-time inputs the profile producer needs:

  - power_cooldown(node)  -> the granting-power cooldown, which turns a proc's
    buff duration into `burst(window, cooldown)` (design §b: `cooldown` = power
    tCooldown, the field not previously pulled).
  - power_shape(node)     -> the DECLARED aoe_shape floor, moving `aoe_shape` from
    pure-input toward data for powers whose files declare an area effect.

THE HONESTY BOUNDARY (design §a; the item-16 brief: "what's not in the files
stays input — never inferred from skill names"):

  * Cooldown is a clean, directly-declared datum. Many cooldowns are Mod-flag
    ternaries (`Mod.UpgradeB ? 0 : SF_2`) or SF references; we resolve them at the
    ALL-FLAGS-OFF baseline (the payload_eval headline convention) and report
    value=None + reason when a term is a genuine external, never a guess.

  * Target-shape is NOT cleanly declared. The .pow.json carries no single field
    that separates single / cleave / screen: `ePowerTargetingType` is a targeting
    MECHANISM (type 0 actor-targeting hosts BOTH single Bash and cleave Hammer of
    the Ancients), and `tAttackRadius` is an auto-target SEARCH radius that reads 0
    for the canonical screen-wide channel (Whirlwind). So the data honestly
    supports exactly ONE distinction — **single-target actor hit vs declared
    area** — and NOT cleave-vs-screen. `power_shape` therefore derives a shape
    FLOOR of at most `cleave`; `screen` is never data-derived. Promoting cleave ->
    screen is a pack-density INPUT (design §a: "how full the screen is is not"
    derivable), applied in the clear-time proxy, never here. A power the data can't
    classify returns derived_shape=None → the profile keeps its input default.

Nothing here mutates the PowerNode or the powers pass; it reads the raw fields and
the shared evaluator, exactly as payload_eval does. No d4data import at module
load — the evaluator pulls the skill-rank table lazily, so the pure classification
(shape_from_targeting) runs in CI without vendor/d4data.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from .evaluate import evaluate_roll
from .model import PowerNode
from .powers import expand_sf

# Same documented endgame anchor payload_eval uses (evaluate.py's Table(34,sLevel)
# rank-15 calibration). Cooldowns are rank-invariant for constant/SF-const shapes
# but a rank-scaled cooldown resolves at the same anchor the rest of the graph uses.
DEFAULT_SLEVEL = 15
DEFAULT_ROLL = "max"

_MOD_FLAG_RE = re.compile(r"\bMod\.(\w+)")

# ePowerTargetingType values that DECLARE an area / self-centered / ground effect
# rather than a single-actor hit. Observed groupings from the Barbarian power
# corpus [data]: 2 = self-channel (Whirlwind), 4 = ground/movement impact (Leap,
# Charge), 5 = directional cone (Upheaval), 6 = self-centered nova (Ground Stomp,
# shouts). Type 0 = actor-targeted (mixes single + cleave — radius decides); 1 =
# projectile/pull (SteelGrasp); 7 = self-buff, no damage payload. The enum is a
# GAME-GLOBAL field so the grouping generalizes, but it is an observed grouping,
# not a proven cross-class law — exposed as a constant a caller can override, and
# it only ever yields the `cleave` FLOOR (never `screen`), so a miscalibration
# cannot over-claim screen-wide clear value.
AREA_TARGETING_TYPES: frozenset[int] = frozenset({2, 4, 5, 6})

# An actor-targeted (type 0) power with an attack radius at or below this is read
# as single-target (Bash / Maim = 1); above it, cleave. A tunable INPUT (meters),
# NOT a derived truth — documented so a caller names the assumption.
DEFAULT_SINGLE_RADIUS_MAX = 1.0

DeclaredShape = Literal["single", "cleave"]


@dataclass(frozen=True)
class CooldownResult:
    """The granting-power cooldown for the burst duty cycle. `seconds` is the
    baseline (all-mod-flags-off) resolved value; None when a term stays external
    (`reason` names it) or the power declares no cooldown."""

    seconds: float | None
    reason: str | None = None  # why seconds is None, OR a note when it resolved
    has_cooldown: bool = False  # the file declares a non-zero cooldown field
    mod_flag_gated: bool = False  # the cooldown formula selects on a Mod.* upgrade


@dataclass(frozen=True)
class PowerShape:
    """The declared target-shape evidence for one power. `derived_shape` is the
    data-supported FLOOR (single / cleave / None); `None` means the file does not
    cleanly declare a shape → the profile keeps its input default. `screen` is
    never set here — it is a pack-density input applied downstream."""

    targeting_type: int | None  # ePowerTargetingType raw [data]
    attack_radius: float | None  # evaluated tAttackRadius [data] or None (external)
    derived_shape: DeclaredShape | None  # single | cleave | None(=stays input)
    provenance: str


def _baseline_mod_flags(expanded: str) -> dict[str, bool]:
    """All-off assignment over the Mod.* upgrade flags a formula selects on — the
    payload_eval headline convention (which upgrade a build takes is unknown, so
    the baseline drives the number and the caller is told a flag was present)."""
    return {f: False for f in _MOD_FLAG_RE.findall(expanded)}


def _eval_formula(node: PowerNode, formula: str | None, s_level: int, roll: str):
    """(value, error) for one raw power formula: expand local SFs, resolve at the
    all-flags-off baseline, fall through to the evaluator for anything external
    (which returns value=None + a named error, never a guess)."""
    if not formula:
        return None, "no formula"
    expanded, _externals = expand_sf(formula, node.script_formulas)
    flags = _baseline_mod_flags(expanded)
    res = evaluate_roll(expanded, roll=roll, skill_level=s_level, mod_flags=flags)
    if res.value is None:
        return None, res.error
    return res.value, None


def power_cooldown(
    node: PowerNode,
    *,
    s_level: int = DEFAULT_SLEVEL,
    roll: str = DEFAULT_ROLL,
) -> CooldownResult:
    """Resolve the granting-power cooldown from the raw tCooldownTime formula.

    A missing/blank field or a field that evaluates to 0 = NO cooldown (spammable,
    not a burst). A resolvable positive value is the burst duty-cycle denominator.
    A formula that still references an external (a runtime stat, an unassigned
    cross-power ref) resolves to None with the reason named — the burst profile
    then cannot be emitted (honest: no guessed cooldown)."""
    formula = node.cooldown_formula
    if not formula:
        return CooldownResult(None, reason="no cooldown field", has_cooldown=False)
    expanded, _externals = expand_sf(formula, node.script_formulas)
    mod_flag_gated = bool(_MOD_FLAG_RE.search(expanded))
    value, error = _eval_formula(node, formula, s_level, roll)
    if value is None:
        return CooldownResult(
            None,
            reason=f"cooldown not evaluable at baseline: {error}",
            has_cooldown=True,
            mod_flag_gated=mod_flag_gated,
        )
    if value <= 0:
        return CooldownResult(
            0.0,
            reason="cooldown resolves to 0 at the all-flags-off baseline "
            "(spammable — not a burst)",
            has_cooldown=False,
            mod_flag_gated=mod_flag_gated,
        )
    note = (
        "baseline (all Mod.* upgrade flags off) — a flag may zero/alter it"
        if mod_flag_gated
        else None
    )
    return CooldownResult(
        value, reason=note, has_cooldown=True, mod_flag_gated=mod_flag_gated
    )


def shape_from_targeting(
    targeting_type: int | None,
    attack_radius: float | None,
    *,
    single_radius_max: float = DEFAULT_SINGLE_RADIUS_MAX,
    area_types: frozenset[int] = AREA_TARGETING_TYPES,
) -> tuple[DeclaredShape | None, str]:
    """Pure classifier (no d4data): the DECLARED shape floor + a provenance string.

    Returns (single | cleave | None, provenance). The rule, and only the rule the
    data honestly supports:
      - targeting_type in area_types → the power declares an area effect → `cleave`
        floor (the data proves area, NOT breadth — screen is a downstream input).
      - actor-targeted (type 0) with a resolvable POSITIVE radius → `single` if
        radius <= single_radius_max, else `cleave`.
      - actor-targeted (type 0) with radius 0 (or <= 0) → None: a zero attack
        radius is NO search radius, NOT a single-target declaration. A
        spawned-actor AoE (Earthquake / Dust Devils / Iron Maelstrom's spawned
        strikes) reads type-0 + radius-0 while its damage area lives on the spawned
        actor the .pow.json does not surface here — so radius-0 is absence of
        evidence, and reading it as `single` would be positive-evidence-from-
        absence on the ranking axis. Stays input.
      - anything else (unevaluable radius, projectile/self-buff types, no data) →
        None: the file does not cleanly declare a shape, so it STAYS input.
    """
    if targeting_type in area_types:
        return "cleave", (
            f"aoe_shape=cleave [data: ePowerTargetingType={targeting_type} declares "
            f"an area/self-centered effect; cleave-vs-screen breadth is a "
            f"pack-density input, not derived]"
        )
    if targeting_type == 0:
        if attack_radius is None:
            return None, (
                "aoe_shape undetermined [data: actor-targeted (type 0) but "
                "tAttackRadius not evaluable at baseline — stays input]"
            )
        if attack_radius <= 0.0:
            return None, (
                "aoe_shape undetermined [data: actor-targeted (type 0) with a ZERO "
                "attack radius — no search radius declared; a spawned-actor AoE "
                "(Earthquake/Dust Devils) hides its area on the spawned actor, so "
                "radius-0 is absence of evidence, not single-target — stays input]"
            )
        if attack_radius <= single_radius_max:
            return "single", (
                f"aoe_shape=single [data: actor-targeted, tAttackRadius="
                f"{attack_radius:g} <= single_radius_max {single_radius_max:g}]"
            )
        return "cleave", (
            f"aoe_shape=cleave [data: actor-targeted, tAttackRadius="
            f"{attack_radius:g} > single_radius_max {single_radius_max:g}; "
            f"breadth (screen) stays a pack-density input]"
        )
    return None, (
        f"aoe_shape undetermined [data: targeting_type={targeting_type} "
        "(projectile / self-buff / unknown) declares no damage-area shape — "
        "stays input]"
    )


def power_shape(
    node: PowerNode,
    *,
    s_level: int = DEFAULT_SLEVEL,
    roll: str = DEFAULT_ROLL,
    single_radius_max: float = DEFAULT_SINGLE_RADIUS_MAX,
    area_types: frozenset[int] = AREA_TARGETING_TYPES,
) -> PowerShape:
    """The declared target-shape evidence for one power (evaluates tAttackRadius at
    the baseline, then applies shape_from_targeting). derived_shape is at most
    `cleave` — screen is never data-derived (the honesty boundary)."""
    radius, _err = _eval_formula(node, node.attack_radius_formula, s_level, roll)
    shape, prov = shape_from_targeting(
        node.targeting_type,
        radius,
        single_radius_max=single_radius_max,
        area_types=area_types,
    )
    return PowerShape(
        targeting_type=node.targeting_type,
        attack_radius=radius,
        derived_shape=shape,
        provenance=prov,
    )
