"""Assemble the parsed layers into one queryable effect graph.

Nodes come from the five passes (affixes, powers, talisman, paragon, buckets);
this module adds the EDGES:

  affix --feeds--> attribute (with bucket assignment)
  affix --gated_by--> condition
  affix --grants--> power (snoPassivePower)
  power --consumes_value_of--> affix      (Affix[_Flat]_Value_N#<name> /
                                           Affix.<name>."Static Value|Formula N"
                                           refs inside expanded formulas)
  power --gated_by_equipped--> affix      (AffixIsEquipped(SNO.Affix.X) —
                                           set-tier → class-skill wiring)
  power --references--> power             (PowerTag.<name>."Script Formula N")
  power --applies--> buff (dw_id, within-power)
  glyph --carries--> glyph_affix          (glyph-affix bucket assignments via
                                           bucket_of_glyph_affix(), on demand)

Edge counts are UNIQUE (source, target) pairs. Every dangling reference is
counted in the report, never dropped. Formula name refs resolve
case-insensitively (the vendor's formulas disagree with filename casing).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .affixes import build_affix_nodes
from .buckets import BucketAssignment, classify_affixes
from .model import AffixNode, PowerNode
from .paragon import GlyphAffixNode, GlyphNode, build_paragon_layer
from .powers import build_power_nodes, expand_sf
from .talisman import SealAffix, SetTier, collect_seal_affixes, collect_set_tiers

_AFFIX_VALUE_REF = re.compile(r"Affix(?:_Flat)?_Value_\d+#(\w+)")
_AFFIX_STATIC_REF = re.compile(r"Affix\.(\w+)\.\"Static (?:Value|Formula) \d+\"")
_POWERTAG_REF = re.compile(r"PowerTag\.(\w+)\.\"[^\"]+\"")
# AffixIsEquipped(SNO.Affix.X) — equipment-state gates inside formulas
# (set-tier → class-skill wiring, PR #18 review D3)
_AFFIX_EQUIPPED_REF = re.compile(r"SNO\.Affix\.(\w+)")


@dataclass
class GraphReport:
    edge_counts: dict[str, int] = field(default_factory=dict)
    dangling: dict[str, int] = field(default_factory=dict)

    def count(self, kind: str, dangling: bool = False) -> None:
        target = self.dangling if dangling else self.edge_counts
        target[kind] = target.get(kind, 0) + 1

    def summary(self) -> str:
        lines = ["edges:"]
        for kind, n in sorted(self.edge_counts.items(), key=lambda kv: -kv[1]):
            lines.append(f"  {kind}: {n}")
        if self.dangling:
            lines.append("dangling (counted, by kind):")
            for kind, n in sorted(self.dangling.items(), key=lambda kv: -kv[1]):
                lines.append(f"  {kind}: {n}")
        return "\n".join(lines)


@dataclass
class EffectGraph:
    class_name: str
    affixes_by_name: dict[str, AffixNode]
    powers_by_name: dict[str, PowerNode]
    buckets_by_affix_sno: dict[int, list[BucketAssignment]]
    glyphs: list[GlyphNode]
    glyph_affixes_by_name: dict[str, GlyphAffixNode]
    set_tiers: list[SetTier]
    seal_affixes: list[SealAffix]
    # edges
    affix_to_power: dict[str, str]  # affix name -> power name (grants)
    power_to_affixes: dict[str, set[str]]  # power -> affixes whose values it reads
    power_to_powers: dict[str, set[str]]  # PowerTag cross-refs
    power_gated_by_affix: dict[str, set[str]]  # AffixIsEquipped gates
    report: GraphReport = field(default_factory=GraphReport)

    def bucket_of_glyph_affix(self, name: str):
        """Bucket assignments for a glyph affix's bonus attributes (computed
        on demand — glyph affixes aren't in buckets_by_affix_sno)."""
        from .buckets import assign_bucket

        ga = self.glyph_affixes_by_name[name]
        return [assign_bucket(attr_name) for _, attr_name in ga.bonus_attrs]

    def affixes_feeding(self, attr_name: str) -> list[AffixNode]:
        return [
            a
            for a in self.affixes_by_name.values()
            if any(attr.attr_name == attr_name for attr in a.attributes)
        ]

    def mechanics_touching(self, keyword: str) -> dict[str, list[str]]:
        """Names of graph nodes whose attributes / tags / formulas mention the
        keyword (case-insensitive). The scorer's coarse neighborhood query."""
        kw = keyword.lower()
        hits: dict[str, list[str]] = {"affixes": [], "powers": [], "glyph_affixes": []}
        for name, a in self.affixes_by_name.items():
            if any(kw in (attr.attr_name or "").lower() for attr in a.attributes):
                hits["affixes"].append(name)
        for name, p in self.powers_by_name.items():
            blob = " ".join(
                list(p.script_formulas.values())
                + [pl.damage_formula or "" for pl in p.payloads]
                + list(p.tags)
            ).lower()
            if kw in blob:
                hits["powers"].append(name)
        for name, g in self.glyph_affixes_by_name.items():
            if any(kw in (an or "").lower() for _, an in g.bonus_attrs):
                hits["glyph_affixes"].append(name)
        return hits


def build_effect_graph(class_name: str = "Barbarian") -> EffectGraph:
    """One class's slice of the effect graph (class affixes + generics, class
    powers, all talisman/paragon content usable by the class)."""
    affix_nodes, _ = build_affix_nodes(class_filter=class_name)
    buckets, _ = classify_affixes(affix_nodes)
    power_nodes, _ = build_power_nodes(prefix=f"{class_name}_")
    paragon, _ = build_paragon_layer()
    tiers = collect_set_tiers()
    seals = collect_seal_affixes()

    affixes_by_name = {a.name: a for a in affix_nodes}
    powers_by_name = {p.name: p for p in power_nodes}
    glyph_affixes_by_name = {g.name: g for g in paragon["glyph_affixes"]}
    glyphs = [
        g
        for g in paragon["glyphs"]
        if not g.classes or class_name in g.classes
    ]

    report = GraphReport()
    graph = EffectGraph(
        class_name=class_name,
        affixes_by_name=affixes_by_name,
        powers_by_name=powers_by_name,
        buckets_by_affix_sno=buckets,
        glyphs=glyphs,
        glyph_affixes_by_name=glyph_affixes_by_name,
        set_tiers=[t for t in tiers if _tier_for_class(t, class_name)],
        seal_affixes=seals,
        affix_to_power={},
        power_to_affixes={},
        power_to_powers={},
        power_gated_by_affix={},
        report=report,
    )

    # Formula refs are case-insensitive in the vendor's name domain; filename
    # stems are not (x1_legendary_barb_114.aff vs x1_Legendary_Barb_114 in a
    # formula). Resolve through lowercase maps so the graph is identical on
    # case-sensitive and case-insensitive filesystems (PR #18 review D2).
    from .d4data import POWER_DIR
    from .powers import parse_power_file

    affix_ci = {name.lower(): name for name in affixes_by_name}
    power_files_ci = {
        p.name.removesuffix(".pow.json").lower(): p
        for p in POWER_DIR.glob("*.pow.json")
    }

    def canon_affix(ref: str) -> str | None:
        return affix_ci.get(ref.lower())

    # affix --grants--> power. Powers granted by uniques/charms live OUTSIDE
    # the class filename prefix (Amulet_Unique_Generic_101), so pull them in.
    for affix in affix_nodes:
        if not affix.passive_power:
            continue
        graph.affix_to_power[affix.name] = affix.passive_power
        report.count("affix_grants_power")
        if affix.passive_power not in powers_by_name:
            path = power_files_ci.get(affix.passive_power.lower())
            if path is not None:
                powers_by_name[affix.passive_power] = parse_power_file(path)
                report.count("unique_power_pulled_in")
            else:
                report.count("affix_grants_power", dangling=True)

    # power formula refs: consumes-affix-value, equipped-gates, cross-power.
    # Edges are unique (power, target) pairs (PR #18 review D4 — occurrence
    # counting double-counted payload formulas re-expanding shared SFs).
    powers_ci = {name.lower(): name for name in powers_by_name}
    for pname, power in list(powers_by_name.items()):
        formulas = list(power.script_formulas.values()) + [
            pl.damage_formula for pl in power.payloads if pl.damage_formula
        ]
        consumed: set[str] = set()
        gates: set[str] = set()
        cross: set[str] = set()
        for formula in formulas:
            expanded, _ = expand_sf(formula, power.script_formulas)
            consumed |= set(_AFFIX_VALUE_REF.findall(expanded))
            consumed |= set(_AFFIX_STATIC_REF.findall(expanded))
            gates |= set(_AFFIX_EQUIPPED_REF.findall(expanded))
            cross |= set(_POWERTAG_REF.findall(expanded))
        for ref in consumed:
            canon = canon_affix(ref)
            graph.power_to_affixes.setdefault(pname, set()).add(canon or ref)
            report.count("power_consumes_affix_value", dangling=canon is None)
        for ref in gates:
            canon = canon_affix(ref)
            graph.power_gated_by_affix.setdefault(pname, set()).add(canon or ref)
            report.count("power_checks_affix_equipped", dangling=canon is None)
        for ref in cross:
            canon = powers_ci.get(ref.lower())
            graph.power_to_powers.setdefault(pname, set()).add(canon or ref)
            report.count("power_references_power", dangling=canon is None)

    # within-power buff edges (already extracted; count integrity here)
    for power in powers_by_name.values():
        buff_ids = {b.dw_id for b in power.buffs}
        for payload in power.payloads:
            for ref in payload.buff_ids_applied:
                report.count("power_applies_buff", dangling=ref not in buff_ids)

    # glyph -> glyph-affix edges
    for glyph in glyphs:
        for affix_name in glyph.affix_names:
            report.count(
                "glyph_carries_affix",
                dangling=affix_name not in glyph_affixes_by_name,
            )

    return graph


def _tier_for_class(tier: SetTier, class_name: str) -> bool:
    if tier.affix is None:
        return False
    return not tier.affix.classes or class_name in tier.affix.classes
