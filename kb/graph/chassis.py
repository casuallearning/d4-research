"""Chassis builder v0: constraint-build a nucleus loadout that maximizes the
magnitude package.

Scope (v0, recorded): the optimizer works over the component space the
magnitude module has VALIDATED semantics for — temper payoffs, temper/seal
cap raisers, charm-form per-stack mechanics. Components magnitude rejects
(own-factor attrs, unknown buckets, non-charm mechanics) are excluded by
construction and listed. Item-label legality per slot is NOT modeled — the
budget abstracts it (KNOWN_GAPS).

Constraints modeled:
- offensive temper slots (default 8 [calibrated: Phil's WW build carries 8
  OP tempers]) — cap-raiser tempers COMPETE with payoff tempers for these
  slots; the builder searches every split exhaustively (cheap).
- 1 seal cap-raiser, 1 of each charm unique, 1 of each non-temper affix.
- recipe gates already applied upstream (gated components never reach here).

Engine integration: if a selected charm has an engine profile and the caller
provides spend_rate, sustained stacks (kb/graph/engine.py) replace the
derived cap — otherwise assume-cap rides with its flag.

THE GATE (test-enforced), honestly framed (PR #30 review): with Phil's slot
budget at 12 stacks, the best Barb OP chassis equals his known-good core
(8× tier-3 tempers + Banished Lord charm). The validated OP space is
DEGENERATE — 3 monotonic temper tiers, 1 charm, 1 seal — so this certifies
ARITHMETIC PLUMBING and rejection-wall integrity (Tier3/charm not eaten),
not search power. The split search is brute-force-verified on synthetic
data; no current family exercises it non-trivially. Known consequence for
reports: Resolve — the top structural nucleus on 5 classes — currently
builds an EMPTY chassis (its payoffs are unknown-bucket, rejected), which
the build reports must show rather than hide.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .engine import banished_shape_profile, stack_system, sustained_stacks  # noqa: F401
from .items import item_class_gate
from .magnitude import MagnitudeResult, nucleus_magnitude
from .scorer import NucleusCandidate
from .slots import pair_allocation, temper_group, temper_slot_budget


@dataclass
class SlotBudget:
    offensive_temper_slots: int = 8  # [calibrated default: Phil's WW build]
    seal_slots: int = 1
    charm_uniques: int = 1  # per distinct charm


@dataclass
class ChassisBuild:
    family: str
    selection: dict[str, int]
    magnitude: MagnitudeResult
    stacks_source: str  # 'given' | 'derived-cap' | 'engine-sustained'
    excluded: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)


def _temper_components(cand: NucleusCandidate, kinds: tuple[str, ...]) -> list:
    return [
        c
        for c in cand.components
        if c.kind in kinds and c.affix_name.startswith("Tempered_")
    ]


def build_chassis(
    graph,
    cand: NucleusCandidate,
    *,
    budget: SlotBudget | None = None,
    stacks: float | None = None,
    spend_rate: float | None = None,
    roll: str = "max",
    item_power: int = 800,
    total_affix_bonus: float = 1.0,
) -> ChassisBuild:
    budget = budget or SlotBudget()
    # base cap from the stack-owner power when derivable [data] — replaces
    # the assumed base-4 for non-Overpower families
    base_cap = None
    enforced_max = None
    if cand.family.owner_power:
        owner_system = stack_system(cand.family.owner_power)
        base_cap = owner_system.base_cap
        enforced_max = owner_system.enforced_max

    payoff_tempers = sorted(
        {c.affix_name for c in _temper_components(cand, ("damage_payoff",))}
    )
    cap_tempers = sorted(
        {c.affix_name for c in _temper_components(cand, ("cap_raiser",))}
    )
    seals = sorted(
        {
            c.affix_name
            for c in cand.of_kind("cap_raiser")
            if c.affix_name.startswith("Talisman_SealAffix_")
        }
    )
    # desc-shape cap raisers (imprintable aspects / unique passives — the
    # Tidal class). v1 budget: at most ONE in the loadout; offensive-aspect
    # slot competition is unmodeled (KNOWN_GAPS).
    aspects = sorted(
        {
            c.affix_name
            for c in cand.of_kind("cap_raiser")
            if c.provenance.startswith("maxroll-desc")
        }
    )
    charms = sorted(
        {
            c.affix_name
            for c in cand.components
            if c.kind == "tagged_mechanic"
            and c.affix_name.startswith("Talisman_Charm_")
        }
    )
    # non-temper unique payoffs: magnitude will reject the unvalidated ones;
    # try each once and keep only those that survive with positive value
    unique_payoffs = sorted(
        {
            c.affix_name
            for c in cand.of_kind("damage_payoff")
            if not c.affix_name.startswith("Tempered_")
        }
    )

    # item-level class gate on every non-temper component (Phil's Ahavarion
    # report 2026-06-11: the affix array said all-classes, the carrying ITEM
    # says Sorc/Druid — the item is the binding gate). Unknown stays OPEN.
    item_locked: list[str] = []

    def _item_legal(names: list[str]) -> list[str]:
        kept = []
        for name in names:
            classes, prov = item_class_gate(graph, name)
            if classes is not None and graph.class_name not in classes:
                item_locked.append(
                    f"{name}: item-locked to {sorted(classes)} [{prov}]"
                )
                continue
            kept.append(name)
        return kept

    unique_payoffs = _item_legal(unique_payoffs)
    seals = _item_legal(seals)
    charms = _item_legal(charms)
    aspects = _item_legal(aspects)

    base = {unique: 1 for unique in unique_payoffs}

    best: MagnitudeResult | None = None
    best_selection: dict[str, int] = {}
    all_rejects: set[str] = set()

    def _max_instances(temper: str | None) -> int:
        if temper is None:
            return 0
        derived, _prov = temper_slot_budget(temper, graph.class_name)
        if derived is None:
            return budget.offensive_temper_slots  # calibrated fallback
        return min(derived, budget.offensive_temper_slots)

    # group-aware slot model (slot-legality refinement): tempers only compete
    # for slots when they share a label GROUP (ResolveStacks is Defensive,
    # DamageWhenSpending is Offensive — disjoint slots). Same-group pairs
    # keep the exhaustive split; cross-group pairs take both at full budget.
    for cap_temper in cap_tempers or [None]:
        for payoff_temper in payoff_tempers or [None]:
            cap_max = _max_instances(cap_temper)
            payoff_max = _max_instances(payoff_temper)
            if cap_temper is not None and payoff_temper is not None:
                same_group = temper_group(cap_temper) == temper_group(payoff_temper)
                if same_group:
                    # same group = fully shared label set: split within the
                    # GROUP total, not the global clamp (PR #35 review D2)
                    splits = [
                        (c, max(0, payoff_max - c))
                        for c in range(0, cap_max + 1)
                    ]
                else:
                    # overlapping labels across groups (the amulet problem —
                    # PR #35 review D1): joint per-label allocation
                    joint = pair_allocation(payoff_temper, cap_temper, graph.class_name)
                    if joint is not None:
                        p_n, c_n = joint
                        splits = [(min(c_n, budget.offensive_temper_slots),
                                   min(p_n, budget.offensive_temper_slots))]
                    else:
                        splits = [(cap_max, payoff_max)]
            else:
                splits = [(cap_max, payoff_max)]
            for cap_count, payoff_count in splits:
                for seal in (seals + [None]) if seals else [None]:
                  for aspect in (aspects + [None]) if aspects else [None]:
                    for charm in (charms + [None]) if charms else [None]:
                        selection = dict(base)
                        if seal:
                            selection[seal] = 1
                        if aspect:
                            selection[aspect] = 1
                        if charm:
                            selection[charm] = 1
                        if cap_temper and cap_count:
                            selection[cap_temper] = cap_count
                        if payoff_temper and payoff_count:
                            selection[payoff_temper] = payoff_count
                        result = nucleus_magnitude(
                            cand,
                            selection,
                            roll=roll,
                            item_power=item_power,
                            stacks=stacks,
                            base_cap=base_cap,
                            enforced_max=enforced_max,
                            total_affix_bonus=total_affix_bonus,
                        )
                        all_rejects.update(result.rejected)
                        if (
                            best is None
                            or result.package_multiplier > best.package_multiplier
                        ):
                            best, best_selection = result, selection

    assert best is not None
    # prune rejected components out of the recorded selection
    rejected_names = {r.split(":", 1)[0] for r in best.rejected}
    final_selection = {
        k: v for k, v in best_selection.items() if k not in rejected_names
    }
    excluded = sorted(all_rejects) + sorted(item_locked)

    # engine integration: sustained stacks for the selected charm
    stacks_source = "given" if stacks is not None else "derived-cap"
    build_assumptions: list[str] = []
    if stacks is None and spend_rate is not None:
        for charm in charms:
            if charm not in final_selection:
                continue
            affix = graph.affixes_by_name.get(charm)
            profile = banished_shape_profile(affix) if affix else None
            if profile is None:
                continue
            owner = (
                cand.family.owner_power
                if cand.family.owner_power
                else None
            )
            if owner is None:
                continue
            system = stack_system(owner)
            cap = best.stacks
            sustained, engine_assumptions = sustained_stacks(
                profile, system, spend_rate=spend_rate, cap=cap
            )
            if any("GetTotalAffixBonus" in a for a in best.assumptions):
                engine_assumptions.append(
                    "engine cap input inherits the GetTotalAffixBonus "
                    "assumption on selected SEAL cap raisers (seal GTAB is "
                    "underived since the +8 anchor moved to the Tidal "
                    "aspect, 2026-06-12) [assumed]"
                )
            result = nucleus_magnitude(
                cand,
                final_selection,
                roll=roll,
                item_power=item_power,
                stacks=sustained,
                base_cap=base_cap,
                enforced_max=enforced_max,
                total_affix_bonus=total_affix_bonus,
            )
            # the re-run's stale lines are FALSE in this scenario (PR #31
            # review): sustain WAS modeled, and stacks are engine-derived,
            # not caller-given
            result.assumptions = [
                a
                for a in result.assumptions
                if not a.startswith("stack sustain not modeled")
                and not a.startswith(f"stacks={sustained:g} [given]")
            ]
            result.assumptions.insert(
                0, f"stacks={sustained:g} [engine-derived from spend_rate]"
            )
            best = result
            stacks_source = "engine-sustained"
            build_assumptions.extend(engine_assumptions)
            break

    return ChassisBuild(
        family=cand.family.token,
        selection=final_selection,
        magnitude=best,
        stacks_source=stacks_source,
        excluded=excluded,
        assumptions=build_assumptions,
    )
