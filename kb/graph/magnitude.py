"""Magnitude scorer v2: nucleus multiplier packages through the damage pipeline.

Scores a SELECTED LOADOUT of nucleus components in MULTIPLIER units:

    package = (1 + Σ additive payoffs) × Π (1 + multiplicative payoffs)

per-stack payoffs scaled by the stack count. Two hard lessons from this
module's own gate failure (first draft was off by 7 orders of magnitude —
caught before merge, kept here as a warning):

1. SELECTION IS INPUT, NOT EVERYTHING. A nucleus candidate lists every
   component in the game; a build wears a loadout. Summing all of them
   (Ahavarion + Nesekem + every jewelry variant simultaneously) is a
   physically impossible package. Callers pass the loadout explicitly.
2. PER-STACK SEMANTICS ARE EARNED PER CHARM, NOT ASSUMED. Only Banished
   Lord has calibrated %x-per-stack semantics (KG-7.6, Phil-tested); the
   prefix rule "any Talisman_Charm_*" inflated Rogue ×7 by giving
   Gladiator's Triumph per-stack math its desc contradicts (one-time mult
   + over-cap raise — modeled separately, [maxroll-desc]). Every other
   tagged mechanic is rejected with a reason, never multiplied.

THE HARD GATE (test-enforced): the Phil-shaped Barb OP loadout (8× tier-3
DamagePerStack tempers + the Banished Lord charm, 12 stacks), graph-evaluated,
must land within one order of magnitude of the calibrated package from his
build (KG-7.8: +2004% additive; KG-7.6: ×2.44). Honesty about the two axes
(PR #28 review): the TEMPER axis is genuinely independent (his rolled planner
values vs d4data formula ceilings — residual ~2.09×/temper, coherent with
masterwork scaling absent from graph rolls, so the graph package runs LOW);
the CHARM axis is a data identity (both sides read the same d4data formula at
max roll), validating plumbing rather than calibration — Phil's actual roll
in [6,12] remains the recorded exposure (KG-7.6). The gate passes across all
stack/roll choices (ratio 1.98 at given 12, 8.26 at derived, 3.87 at min).

Source-truncated cap-raiser formulas (SealAffix_Max_*) are repaired by
balancing parens, with [source-repaired] provenance (KNOWN_GAPS decision).
Absolute damage needs the chassis (weapon, skill scalar, stats) — increment 6.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .evaluate import EvalResult, evaluate_roll
from .scorer import NucleusCandidate

BASE_STACK_CAP = 4  # Overpower base cap [calibrated KG-7.7]; assumption when
# applied to other families

# GetTotalAffixBonus — SUPERSEDED CALIBRATION (ledger 2026-06-12). The +8
# data point that anchored GTAB=2.0 was Phil's TIDAL ASPECT (legendary_
# necro_109, rank 3 × the [game-known] 2H imprint doubling) — not a seal
# roll × GTAB. His talisman seal is a STR stat seal [Phil-spec]. Seal GTAB
# is therefore back to UNDERIVED; 2.0 is kept only as a sensitivity
# scenario value, labeled [assumed-unanchored] wherever it surfaces.
GTAB_CALIBRATED_SEAL = 2.0

# Charm semantics are EARNED PER CHARM, never inherited from the prefix
# (the Rogue ×144.8 bug, 2026-06-11): Gladiator's Triumph matched the old
# Talisman_Charm_ prefix rule and inherited Banished Lord's per-stack
# multiplier — but its description reads as a ONE-TIME ×roll on a Marksman
# skill's first crit plus 1 Overpower per trigger stacking to 4 OVER the
# cap. Same script-formula shape, completely different semantics; the
# difference lives only in buff wiring + desc text.
_CHARM_PER_STACK = {
    # Banished Lord: ×(roll/100) per OP stack [KG-7.6, Phil-tested]
    "Talisman_Charm_Affix_Amulet_Unique_Generic_101",
}
# x-mark per-stack mult VALUES, corroborated per affix. The units rule
# (PR #45 review, 2/2 items): WORN-form raw rolls ARE display units (Red
# Blessing amulet rolls (3,5.333,6.667) = its display exactly); CHARM-form
# raw rolls are in UNKNOWN units regardless of levelScaling (Banished charm
# raw 6-12 vs charm display 10-12 with NO level scaling; Red charm raw
# 15-25 vs display 8-10). KG-7.6 does not cascade: it was calibrated from
# Phil's rolled TOOLTIP (12), not raw-roll trust. Charm-form values here
# come from live charm displays; worn-form raws are trustworthy.
_PER_STACK_MULT_VALUES: dict[str, tuple[float, str]] = {
    # Red Blessing charm: live charm display 8-10%/stack, max
    "Talisman_Charm_Affix_Amulet_Unique_Necro_100_x2": (
        0.10,
        "web-display charm 8-10, max",
    ),
    # Red Blessing worn amulet: raw == display (worn-form rule)
    "Amulet_Unique_Necro_100_x2": (0.0667, "worn-form raw==display 5.33-6.67, max"),
}

# desc-derived charm shapes [maxroll-desc] — modeled, surfaced, not laundered
_CHARM_DESC_SHAPES: dict[str, dict[str, float | bool]] = {
    # Gladiator's Triumph (Gloves_Unique_Rogue_98): "...it gains [x%]
    # increased damage, and you gain 1 Overpower. This can stack up to 4
    # over your Maximum Overpower." Statics [1, 4] = 1/trigger, 4 over-cap
    # [data corroboration]. Roll 90-120 is the one-time mult, scoped to the
    # triggering Marksman skill. The alternative reading — the damage bonus
    # itself stacking 4× → (1+roll)^4 — is ruled out data-side: BOTH of the
    # power's buffs carry tMaxStackCount=1; nothing in this power stacks
    # except the OP grant (PR #38 review).
    "Talisman_Charm_Affix_Gloves_Unique_Rogue_98": {
        "mult_once": True,
        "cap_over": 4.0,
    },
}

# Attributes whose calibrated-sim semantics differ from global-additive: the
# kb/sim bucket model gives Overpower damage its OWN (1+x) gated factor
# (kb/sim/buckets.py; pipeline rule 6). Treating them as global additive is
# unvalidated — rejected until that path is calibrated (PR #28 review).
_OWN_FACTOR_ATTRS = {"Overpower_Crit_Damage_Bonus_Percent"}


@dataclass(frozen=True)
class EvaluatedComponent:
    affix_name: str
    role: str  # cap_raiser | additive_payoff | mult_payoff | per_stack_mult
    value: float
    provenance: str


@dataclass
class MagnitudeResult:
    family: str
    stacks: float
    package_multiplier: float
    additive_sum: float
    mult_product: float
    components: list[EvaluatedComponent] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)  # selected but unusable — why
    assumptions: list[str] = field(default_factory=list)


def _desc_mult_for(affix_name: str):
    from .descshapes import scan_damage_mults

    return scan_damage_mults().get(affix_name)


def _repair_truncated(formula: str) -> tuple[str, bool]:
    deficit = formula.count("(") - formula.count(")")
    if deficit > 0:
        return formula + ")" * deficit, True
    return formula, False


def _eval(formula: str | None, roll: str, item_power: int, total_affix_bonus: float = 1.0):
    if not formula:
        return None, False
    text, repaired = _repair_truncated(formula)
    return (
        evaluate_roll(
            text, roll=roll, item_power=item_power, total_affix_bonus=total_affix_bonus
        ),
        repaired,
    )


def nucleus_magnitude(
    cand: NucleusCandidate,
    selection: dict[str, int],
    *,
    roll: str = "max",
    item_power: int = 800,
    stacks: float | None = None,
    base_cap: float | None = None,
    enforced_max: float | None = None,
    total_affix_bonus: float = 1.0,
) -> MagnitudeResult:
    """Multiplier package for an explicit loadout.

    selection: {affix_name: instance_count} — which of the candidate's
    components this loadout carries (slot legality is chassis territory,
    increment 6). Cap raisers in the selection raise stacks; payoffs enter
    their bucket; charm-form tagged mechanics multiply per stack [KG-7.6];
    any other selected component is REJECTED with a reason.
    """
    result = MagnitudeResult(
        family=cand.family.token,
        stacks=0.0,
        package_multiplier=1.0,
        additive_sum=0.0,
        mult_product=1.0,
    )
    result.assumptions.append(
        "stack sustain not modeled: package assumes the cap is reached "
        "(engine question open) [assumed]"
    )

    by_name: dict[str, list] = {}
    for comp in cand.components:
        by_name.setdefault(comp.affix_name, []).append(comp)

    cap_total = 0.0
    pending = []  # payoffs/mechanics evaluated after stacks are known
    desc_raisers_scored: set[str] = set()  # affixes whose desc cap-raise
    # scored — their tagged_mechanic twin is annotation, not an unknown charm
    for affix_name, n in selection.items():
        comps = by_name.get(affix_name)
        if not comps:
            result.rejected.append(f"{affix_name}: not a component of this nucleus")
            continue
        cap_over_applied: set[str] = set()
        for comp in comps:
            # desc-shape cap raisers (the Tidal class): value is either the
            # desc's literal constant or the affix roll at the aspect-rank
            # mapping; imprintable aspects get the [game-known] 2H doubling.
            if comp.kind == "cap_raiser" and comp.provenance.startswith(
                "maxroll-desc"
            ):
                from .descshapes import (
                    IMPRINT_2H_FACTOR,
                    imprint_doubling_applies,
                    rank_for_roll,
                    scan_affixes,
                )

                rank = rank_for_roll(affix_name, roll)
                res = evaluate_roll(
                    comp.roll or "",
                    roll=roll,
                    item_power=item_power,
                    legendary_rank=rank,
                )
                if res.value is None:
                    result.rejected.append(
                        f"{affix_name}: desc raiser roll unevaluable ({res.error})"
                    )
                    continue
                value = res.value
                prov = comp.provenance
                if "CurrentLegendaryRank" in (comp.roll or ""):
                    prov += (
                        f" [rank={rank} for roll={roll}; catalog"
                        f" maximumRank, web-validated 4/4 PR #40]"
                    )
                hit = scan_affixes().get(affix_name)
                if hit is not None and imprint_doubling_applies(affix_name, hit):
                    value *= IMPRINT_2H_FACTOR
                    result.assumptions.append(
                        f"{affix_name}: imprinted on a two-handed weapon "
                        f"(x{IMPRINT_2H_FACTOR:g} [game-known], rolled "
                        f"offensive aspects only) [assumed]"
                    )
                if affix_name.startswith("Talisman_SetPower_"):
                    result.assumptions.append(
                        f"{affix_name}: a SET-tier bonus — active only with "
                        f"its charm set socketed; the set requirement is "
                        f"unmodeled [assumed]"
                    )
                if "while" in comp.detail.lower():
                    result.assumptions.append(
                        f"{affix_name}: conditional raise ({comp.detail}) "
                        f"assumed 100% uptime [assumed]"
                    )
                cap_total += value * n
                desc_raisers_scored.add(affix_name)
                result.components.append(
                    EvaluatedComponent(affix_name, "cap_raiser", value * n, prov)
                )
                continue
            # desc-shape charms with an over-cap raise contribute stacks like
            # cap raisers — BEFORE per-stack payoffs evaluate. Applied once
            # per affix NAME: a future duplicate comp (an _x2 variant) must
            # not silently double the raise (PR #38 review).
            shape = _CHARM_DESC_SHAPES.get(affix_name)
            if (
                comp.kind == "tagged_mechanic"
                and shape
                and shape.get("cap_over")
                and affix_name not in cap_over_applied
            ):
                cap_over_applied.add(affix_name)
                cap_total += float(shape["cap_over"]) * n
                if stacks is None:
                    # only emitted when the raise can actually apply —
                    # given-stacks runs ignore cap_total (PR #31 lesson:
                    # no stale assumption lines)
                    result.assumptions.append(
                        f"{affix_name}: +{shape['cap_over']:g} stacks OVER the "
                        f"cap [data: statics; maxroll-desc 'over your Maximum'] "
                        f"— trigger sustain (1/trigger) assumed saturated"
                    )
            if comp.kind == "cap_raiser":
                res, repaired = _eval(comp.roll, roll, item_power, total_affix_bonus)
                if res is None or res.value is None:
                    result.rejected.append(
                        f"{affix_name}: cap roll unevaluable"
                        + (f" ({res.error})" if res else "")
                    )
                    continue
                cap_total += res.value * n
                result.components.append(
                    EvaluatedComponent(
                        affix_name,
                        "cap_raiser",
                        res.value * n,
                        comp.provenance + (" [source-repaired]" if repaired else ""),
                    )
                )
                result.assumptions.extend(
                    a for a in res.assumptions if a not in result.assumptions
                )
            else:
                pending.append((comp, n))

    if stacks is not None:
        result.stacks = stacks
        result.assumptions.append(f"stacks={stacks} [given]")
        if enforced_max is not None and stacks > enforced_max:
            result.assumptions.append(
                f"WARNING: given stacks {stacks:g} exceed the stack buff's "
                f"enforced ceiling {enforced_max:g} [data:tMaxStackCount] — "
                f"counterfactual only"
            )
    elif base_cap is not None:
        result.stacks = base_cap + cap_total
        result.assumptions.append(
            f"stacks = base {base_cap:g} [data: stack-owner power] + "
            f"selected cap raises {cap_total:g}"
        )
    else:
        result.stacks = BASE_STACK_CAP + cap_total
        result.assumptions.append(
            f"stacks = base {BASE_STACK_CAP} [calibrated KG-7.7 for Overpower; "
            f"assumed for other families] + selected cap raises {cap_total:g}"
        )
    # the stack buff's tMaxStackCount is a hard ceiling [data] — derived raises
    # past it are wasted, not scored (with Tidal + seal + over-cap raises in
    # the same search space, unclamped sums overshoot)
    if (
        stacks is None
        and enforced_max is not None
        and result.stacks > enforced_max
    ):
        result.assumptions.append(
            f"derived stacks {result.stacks:g} clamped to the stack buff's "
            f"enforced ceiling {enforced_max:g} [data:tMaxStackCount]"
        )
        result.stacks = enforced_max

    for comp, n in pending:
        if comp.kind == "damage_payoff":
            if any(attr in comp.detail for attr in _OWN_FACTOR_ATTRS):
                result.rejected.append(
                    f"{comp.affix_name}: attribute has own-factor semantics in "
                    f"the calibrated sim (not global additive) — unvalidated here"
                )
                continue
            if comp.bucket not in ("damage_additive", "damage_multiplicative"):
                # unknown-bucket payoffs must not silently inherit additive
                # semantics (PR #28 review)
                result.rejected.append(
                    f"{comp.affix_name}: bucket {comp.bucket!r} has no validated "
                    f"magnitude semantics"
                )
                continue
            res, repaired = _eval(comp.roll, roll, item_power)
            if res is None or res.value is None:
                result.rejected.append(
                    f"{comp.affix_name}: payoff roll unevaluable"
                    + (f" ({res.error})" if res else "")
                )
                continue
            per_stack = "[per-stack]" in comp.detail
            value = res.value * (result.stacks if per_stack else 1)
            provenance = comp.provenance + (" [source-repaired]" if repaired else "")
            if comp.bucket == "damage_multiplicative":
                # op-7 contributions to the same attribute MULTIPLY (bucket
                # spec rule 1) — n instances compound, not sum
                result.mult_product *= (1 + value) ** n
                value = (1 + value) ** n - 1
                role = "mult_payoff"
            else:
                value = value * n
                result.additive_sum += value
                role = "additive_payoff"
            result.components.append(
                EvaluatedComponent(comp.affix_name, role, value, provenance)
            )
            result.assumptions.extend(
                a for a in res.assumptions if a not in result.assumptions
            )
            if n > 1:
                result.assumptions.append(
                    f"{comp.affix_name}: {n} instances [given; slot legality unchecked]"
                )
        elif comp.kind == "tagged_mechanic":
            shape = _CHARM_DESC_SHAPES.get(comp.affix_name)
            if comp.affix_name in _CHARM_PER_STACK:
                res, repaired = _eval(comp.roll, roll, item_power)
                if res is None or res.value is None:
                    result.rejected.append(f"{comp.affix_name}: charm roll unevaluable")
                    continue
                value = (res.value / 100.0) * result.stacks * n
                result.mult_product *= 1 + value
                result.components.append(
                    EvaluatedComponent(
                        comp.affix_name,
                        "per_stack_mult",
                        value,
                        comp.provenance
                        + " [KG-7.6 charm per-stack semantics]"
                        + (" [source-repaired]" if repaired else ""),
                    )
                )
                if n > 1:
                    result.assumptions.append(
                        f"{comp.affix_name}: {n} charm instances [given; charm "
                        f"slot legality unchecked]"
                    )
                result.assumptions.extend(
                    a for a in res.assumptions if a not in result.assumptions
                )
            elif shape and shape.get("mult_once"):
                res, repaired = _eval(comp.roll, roll, item_power)
                if res is None or res.value is None:
                    result.rejected.append(f"{comp.affix_name}: charm roll unevaluable")
                    continue
                value = (1 + res.value / 100.0) ** n - 1
                result.mult_product *= 1 + value
                result.components.append(
                    EvaluatedComponent(
                        comp.affix_name,
                        "mult_payoff",
                        value,
                        comp.provenance
                        + " [maxroll-desc one-time mult, scoped to the "
                        "triggering skill type; trigger condition assumed "
                        "100% uptime]"
                        + (" [source-repaired]" if repaired else ""),
                    )
                )
                if n > 1:
                    result.assumptions.append(
                        f"{comp.affix_name}: {n} charm instances [given; "
                        f"charm slot legality unchecked]"
                    )
                result.assumptions.extend(
                    a for a in res.assumptions if a not in result.assumptions
                )
            elif comp.affix_name in desc_raisers_scored:
                # the mechanic annotation of an already-scored desc cap raiser
                # (e.g. Tidal's Keyword_Overpower twin) — rejecting it would
                # prune the legitimately-scored raiser from the selection
                pass
            elif (
                (_dm := _desc_mult_for(comp.affix_name)) is not None
                and _dm.per_stack_family == cand.family.token.lower()
            ):
                # x-marked per-stack damage mult detected from the desc — the
                # game's own mult notation [game-notation]. VALUES are scored
                # only when corroborated (_PER_STACK_MULT_VALUES): raw rolls
                # for this shape have an unresolved units/level-scaling story
                # (Red Blessing raw 15-25 vs live 5.33-6.67).
                if comp.affix_name not in _PER_STACK_MULT_VALUES:
                    result.rejected.append(
                        f"{comp.affix_name}: x-mark per-stack mult DETECTED "
                        f"(per {_dm.per_stack_family}) but value units are "
                        f"unresolved — raw roll vs display scaling, see "
                        f"KNOWN_GAPS; listed, not scored"
                    )
                    continue
                per_stack, cite = _PER_STACK_MULT_VALUES[comp.affix_name]
                value = per_stack * result.stacks * n
                cond = f"; condition: while {_dm.condition} [assumed 100%]" if _dm.condition else ""
                result.mult_product *= 1 + value
                result.components.append(
                    EvaluatedComponent(
                        comp.affix_name,
                        "per_stack_mult",
                        value,
                        comp.provenance
                        + f" [x-mark per-stack; value {cite}{cond}]",
                    )
                )
                if _dm.condition:
                    result.assumptions.append(
                        f"{comp.affix_name}: conditional ({_dm.condition}) "
                        f"assumed 100% uptime [assumed]"
                    )
            else:
                result.rejected.append(
                    f"{comp.affix_name}: charm semantics unestablished — "
                    f"per-stack is calibrated for Banished Lord only [KG-7.6], "
                    f"no desc shape is registered, and no x-marked per-stack "
                    f"mult matches this family"
                )
        else:
            result.rejected.append(
                f"{comp.affix_name}: kind {comp.kind!r} has no magnitude semantics"
            )

    result.package_multiplier = (1 + result.additive_sum) * result.mult_product
    return result
