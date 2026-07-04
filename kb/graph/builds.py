"""Best-build reports: the build-finder ladder's synthesis artifact.

Per class: chassis-built loadouts for every complete nucleus, with magnitude
breakdowns, stack scenarios (derived cap / engine-fed / engine-starved where
a profile exists), per-choice provenance, full assumptions and exclusions,
and the in-game checklist. Claims discipline enforced at render time
(kb/graph/candidates.py guard); sim-says is the ceiling everywhere.

The report LEADS with the structural-vs-magnitude asymmetry where it exists:
a family can top the structural rankings while building an empty chassis
because its payoffs are unknown-bucket custom attrs the magnitude layer
correctly refuses to score. Hiding that would be the exact failure the
claims rules exist to prevent.
"""

from __future__ import annotations

from .assemble import build_effect_graph
from .candidates import _enforce_claims_discipline, scoped_surface_lines
from .chassis import ChassisBuild, build_chassis
from .scorer import score_nuclei

# Phil's calibrated OP package (KG-7.8/7.6), the standing sim-says anchor
_CALIBRATED_BARB_OP = (1 + 20.04) * 2.44
_ENGINE_RATES = (210.0, 100.0)  # fed / starved scenario inputs [given]


def _build_section(graph, cand, build: ChassisBuild, scenario: str) -> list[str]:
    m = build.magnitude
    lines = [
        f"### Scenario: {scenario}",
        "",
        f"Package multiplier: **×{m.package_multiplier:.1f}** "
        f"(additive {m.additive_sum:.2f}, mult ×{m.mult_product:.2f}) at "
        f"{m.stacks:g} stacks ({build.stacks_source})",
        "",
    ]
    if build.selection:
        has_scoring = any(
            "payoff" in c.role or c.role == "per_stack_mult"
            for c in m.components
        )
        if not has_scoring:
            lines.append(
                "**No scoreable payoffs — package from caps only (×1.0).**"
            )
            lines.append("")
        lines.append("| component | n | role | value | provenance |")
        lines.append("|---|---|---|---|---|")
        by_name = {c.affix_name: c for c in m.components}
        for name, n in sorted(build.selection.items()):
            comp = by_name.get(name)
            if comp:
                lines.append(
                    f"| `{name}` | {n} | {comp.role} | {comp.value:.3f} | "
                    f"`[{comp.provenance}]` |"
                )
            else:
                lines.append(f"| `{name}` | {n} | (inert in this scenario) | — | — |")
        lines.append("")
    else:
        lines.append("**EMPTY LOADOUT** — no component survived validation.")
        lines.append("")
    if build.excluded:
        lines.append(f"Excluded ({len(build.excluded)}; listed, never scored):")
        for r in build.excluded:
            lines.append(f"- {r}")
        lines.append("")
    assumptions = list(dict.fromkeys(list(m.assumptions) + list(build.assumptions)))
    assumptions.append(
        "conditional payoffs (on-spend / on-proc) assume 100% condition "
        "uptime [assumed; symmetric across nuclei]"
    )
    lines.append("Assumptions:")
    lines += [f"- {a}" for a in assumptions]
    lines.append("")
    return lines


def render_builds(class_name: str) -> str:
    graph = build_effect_graph(class_name)
    ranked, _ = score_nuclei(graph)
    complete = [c for c in ranked if c.complete]

    out = [
        f"# {class_name} — chassis builds (build-finder v0)",
        "",
        "**Strongest claim available: sim-says, in multiplier space.** Absolute",
        "damage needs weapon/skill/stat layers (unbuilt). Every loadout ships",
        "with its full assumptions and exclusions; promotion to a build claim",
        "is gated on the in-game checklist (docs/PROCESS.md).",
        "",
    ]

    # the asymmetry headline, when present
    empty_chassis = []
    for cand in complete:
        probe = build_chassis(graph, cand, stacks=10)
        if not any(
            "payoff" in c.role or c.role == "per_stack_mult"
            for c in probe.magnitude.components
        ):
            empty_chassis.append(cand.family.token)
    if empty_chassis:
        out += [
            f"**⚠ Structural-vs-magnitude asymmetry:** {', '.join(empty_chassis)}",
            "ranks structurally but builds an EMPTY chassis — its payoffs are",
            "unknown-bucket custom attributes the magnitude layer refuses to",
            "score. Ground-truthing ONE such payoff tooltip in-game is the",
            "highest-leverage datum this report can request.",
            "",
        ]

    for cand in complete:
        out += [
            f"## {cand.family.token} nucleus "
            f"(structural score {cand.score:g}, owner `{cand.family.owner_power}`)",
            "",
        ]
        derived = build_chassis(graph, cand)
        out += _build_section(graph, cand, derived, "derived cap (no engine input)")
        from .magnitude import GTAB_CALIBRATED_SEAL

        gtab = build_chassis(
            graph, cand, total_affix_bonus=GTAB_CALIBRATED_SEAL
        )
        if gtab.magnitude.stacks != derived.magnitude.stacks:
            out += _build_section(
                graph,
                cand,
                gtab,
                f"derived cap, GetTotalAffixBonus={GTAB_CALIBRATED_SEAL:g} "
                f"[assumed-unanchored sensitivity: the +8 that calibrated "
                f"this constant was the Tidal ASPECT, re-attributed "
                f"2026-06-12; seal GTAB is underived — see KNOWN_GAPS]",
            )
        # engine scenarios only when the derived build actually engaged one
        for rate in _ENGINE_RATES:
            engine_build = build_chassis(graph, cand, spend_rate=rate)
            if engine_build.stacks_source == "engine-sustained":
                out += _build_section(
                    graph,
                    cand,
                    engine_build,
                    f"engine-sustained at {rate:g} resource/s [given]",
                )

    if len(complete) > 1:
        out += ["## Cross-nucleus verdict (derived caps, sim-says)", ""]
        rows = []
        for cand in complete:
            b = build_chassis(graph, cand)
            rows.append((cand.family.token, b.magnitude.package_multiplier, b.magnitude.stacks))
        rows.sort(key=lambda r: -r[1])
        out.append("| nucleus | package | stacks |")
        out.append("|---|---|---|")
        for token, pkg, stk in rows:
            out.append(f"| {token} | ×{pkg:.1f} | {stk:g} |")
        out += [
            "",
            f"Sim-says: **{rows[0][0]}** carries the strongest scoreable "
            f"package on {class_name} at derived caps.",
            "",
        ]

    if class_name == "Barbarian":
        op = next((c for c in complete if c.family.token == "Overpower"), None)
        anchor_lines = [
            "## Anchor comparison — Phil's WW Barb (calibrated)",
            "",
            f"Calibrated OP package from his build [KG-7.8/7.6]: "
            f"**×{_CALIBRATED_BARB_OP:.1f}** at 12 stacks.",
        ]
        if op is not None:
            from .magnitude import nucleus_magnitude

            # the PHIL-SHAPED selection, explicitly — the optimizer's chassis
            # adds Ahavarion, which his calibrated build does not wear
            # (PR #32 review D1: anchor must be same-loadout, not best-loadout)
            phil_shaped = nucleus_magnitude(
                op,
                {
                    "Tempered_Generic_Overpower_DamagePerStack_Tier3": 8,
                    "Talisman_Charm_Affix_Amulet_Unique_Generic_101": 1,
                },
                stacks=12,
            )
            ratio = _CALIBRATED_BARB_OP / phil_shaped.package_multiplier
            best12 = build_chassis(graph, op, stacks=12)
            anchor_lines += [
                f"Graph package at HIS loadout shape and 12 stacks: "
                f"**×{phil_shaped.package_multiplier:.1f}** "
                f"(ratio {ratio:.2f}, LOW as predicted — masterwork/greater "
                f"scaling absent from graph rolls; PR #28).",
                "",
                f"The optimizer's best 12-stack Barb loadout IS his real "
                f"build: core + the TIDAL ASPECT (his +8, re-attributed from "
                f"the seal 2026-06-12 — rank 3 × 2H imprint [game-known]): "
                f"**×{best12.magnitude.package_multiplier:.1f}**. An earlier "
                f"report grafted the Ahavarion inherent on top — RETRACTED "
                f"2026-06-11: the staff is item-locked to Sorc/Druid "
                f"[data:item-fUsableByClass; Phil-reported], a gate the "
                f"affix-level class array does not carry.",
                "",
                "His real cap 12 = base 4 + Tidal aspect 8 — no max-OP seal",
                "(his talisman seal is a STR stat seal [Phil-spec]). Derived",
                "scenarios above that ALSO stack the Bone Breaker seal show",
                "the theoretical ceiling, clamped at the enforced 20.",
            ]
        anchor_lines.append("")
        out += anchor_lines

    out += [
        "## In-game checklist (gates promotion)",
        "",
    ]
    if empty_chassis:
        out.append(
            f"- [ ] **HIGHEST LEVERAGE:** read one {empty_chassis[0]} payoff "
            f"tooltip in-game (e.g. a DamageWhenSpending temper) — additive %"
            f" vs ×% decides whether the top structural nucleus has magnitude"
        )
    out += [
        "- [x] Ahavarion inherent: additive [Phil-reported 2026-06-11] — and "
        "item-locked to Sorc/Druid, so it only matters in those classes' "
        "chassis (the Barb graft is retracted; item gate now enforced)",
        "- [ ] One DamageWhenSpendingResolve temper tooltip: validates the "
        "naming-convention bucket for the Resolve family (the game's own "
        "formula group is named AdditiveDamage_DifficultConditional — "
        "strong [data] corroboration already)",
        "- [ ] Seal cap-raise tooltip (any class): seal GTAB is UNDERIVED "
        "since the +8 anchor moved to the Tidal aspect (2026-06-12); one "
        "max-OP/Resolve seal read sets the constant",
        "- [ ] Fortify uptime on the build: Tidal's raise is "
        "Fortify-conditioned [maxroll-desc]; the model assumes 100%",
        "- [ ] Engine sustain: buff-bar stack count under sustained spend "
        "(validates the refresh-window assumption)",
        "",
    ]

    out += scoped_surface_lines(ranked, graph)

    text = "\n".join(out)
    _enforce_claims_discipline(text)
    return text
