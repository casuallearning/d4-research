"""Effect-graph assembly against real d4data (self-skips without it)."""

from __future__ import annotations

import pytest

from kb.graph.assemble import build_effect_graph
from kb.graph.buckets import DAMAGE_ADDITIVE
from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def graph():
    return build_effect_graph("Barbarian")


def test_graph_scale_and_edge_accounting(graph):
    assert len(graph.affixes_by_name) > 2000
    assert len(graph.powers_by_name) > 500  # Barb skills + pulled-in uniques
    assert graph.report.edge_counts["affix_grants_power"] > 500
    # unique (power, affix) pairs — PR #18 review D4 fixed occurrence inflation
    assert graph.report.edge_counts["power_consumes_affix_value"] > 400
    assert graph.report.edge_counts["power_checks_affix_equipped"] > 20
    assert graph.report.edge_counts["glyph_carries_affix"] > 50
    # dangling refs are visible, not silently dropped
    assert "power_references_power" in graph.report.dangling
    # case-insensitive resolution leaves only genuinely out-of-slice targets
    assert graph.report.dangling.get("power_consumes_affix_value", 0) < 10
    # buff edges resolve cleanly within Barb powers (PR #14 join fix held)
    assert graph.report.dangling.get("power_applies_buff", 0) == 0


def test_case_and_flat_value_refs_resolve(graph):
    """PR #18 review D1+D2: Affix_Flat_Value refs extracted; case-mismatched
    formula refs resolve to canonical in-slice names."""
    steel = graph.power_to_affixes["Barbarian_SteelGrasp"]
    assert "x1_legendary_barb_114" in steel  # formula says x1_Legendary_Barb_114
    berserk = graph.power_to_affixes.get("Barbarian_Proc_Berserk", set())
    assert any(a.lower() == "legendary_barb_023" for a in berserk)  # flat-value ref


def test_equipped_gate_edges(graph):
    """AffixIsEquipped wiring: set tiers gate class-skill formulas."""
    gated = {
        p: refs
        for p, refs in graph.power_gated_by_affix.items()
        if any("Talisman_SetPower" in r for r in refs)
    }
    assert gated, "set-tier -> class-skill gates missing"


def test_glyph_affix_buckets_on_demand(graph):
    [assignment] = graph.bucket_of_glyph_affix("MultDmgPercentAll_Legendary")
    from kb.graph.buckets import DAMAGE_MULTIPLICATIVE

    assert assignment.bucket == DAMAGE_MULTIPLICATIVE


def test_banished_lord_loop_closes(graph):
    """charm affix --grants--> power --consumes_value_of--> value affix.
    This is the cross-layer wiring the nucleus scorer walks."""
    charm = "Talisman_Charm_Affix_Amulet_Unique_Generic_101"
    assert graph.affix_to_power[charm] == "Amulet_Unique_Generic_101"
    consumed = graph.power_to_affixes["Amulet_Unique_Generic_101"]
    assert "Amulet_Unique_Generic_101" in consumed
    # the consumed affix is in the graph with its roll formula. 3.1.0.72592
    # re-encoded the raw roll to the live-display value: PityBonus(3, 10, 12)
    # -> PityBonus(3, 5.333, 6.666) [primary source: Amulet_Unique_Generic_101
    # szAttributeFormula]. The scored per-stack mult is registry-calibrated
    # (KG-7.6) and unaffected; this pin only tracks the raw wiring.
    value_affix = graph.affixes_by_name["Amulet_Unique_Generic_101"]
    [attr] = value_affix.attributes
    assert "PityBonus(3, 5.333, 6.666)" in (attr.value.inline_formula or "")


def test_overpower_neighborhood_is_reachable(graph):
    """The nucleus scorer's raw material: querying 'Overpower' must surface
    the temper family and the cap/chance affixes without seeding."""
    hits = graph.mechanics_touching("Overpower")
    assert len(hits["affixes"]) >= 10
    tempers = [a for a in hits["affixes"] if a.startswith("Tempered_") and "DamagePerStack" in a]
    assert len(tempers) == 3  # the three tiers
    # and the temper's bucket assignment is reachable through the graph
    t1 = graph.affixes_by_name["Tempered_Generic_Overpower_DamagePerStack_Tier1"]
    [assignment] = graph.buckets_by_affix_sno[t1.sno_id]
    assert assignment.bucket == DAMAGE_ADDITIVE


def test_glyph_and_talisman_layers_present(graph):
    assert len(graph.glyphs) > 15  # Barb-usable + generic glyphs
    assert graph.report.dangling.get("glyph_carries_affix", 0) == 0
    assert len(graph.set_tiers) > 10  # Barb sets incl. Sescheron's 3 tiers
    barb01 = [t for t in graph.set_tiers if t.set_name == "Talisman_Barb_01"]
    assert len(barb01) == 3
    assert len(graph.seal_affixes) > 200


def test_power_cross_references(graph):
    """PowerTag refs resolve within the slice when the target is a class
    power; cross-slice refs are counted dangling, not invented."""
    assert graph.power_to_powers  # WW passive → WW etc.
    resolved = {
        target
        for targets in graph.power_to_powers.values()
        for target in targets
        if target in graph.powers_by_name
    }
    assert resolved  # at least some resolve in-slice
