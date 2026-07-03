"""Chassis builder v0 — the Phil-loadout rediscovery gate
(self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def barb():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    graph = build_effect_graph("Barbarian")
    ranked, _ = score_nuclei(graph)
    return graph, next(c for c in ranked if c.family.token == "Overpower")


def test_gate_optimizer_rediscovers_phils_loadout(barb):
    """THE gate: with Phil's slot budget at 12 stacks, the best Barb OP
    chassis must carry his known-good core — 8× tier-3 DamagePerStack tempers
    + the Banished Lord charm. If the optimizer scores below his loadout,
    that's a bug; here it lands exactly ON his loadout."""
    from kb.graph.chassis import build_chassis
    from kb.graph.magnitude import nucleus_magnitude

    graph, op = barb
    build = build_chassis(graph, op, stacks=12)
    assert build.selection.get("Tempered_Generic_Overpower_DamagePerStack_Tier3") == 8
    assert build.selection.get("Talisman_Charm_Affix_Amulet_Unique_Generic_101") == 1

    phil = nucleus_magnitude(
        op,
        {
            "Tempered_Generic_Overpower_DamagePerStack_Tier3": 8,
            "Talisman_Charm_Affix_Amulet_Unique_Generic_101": 1,
        },
        stacks=12,
    )
    # post desc-shape detector (2026-06-12): the optimizer's only extra over
    # Phil's core is the TIDAL ASPECT — which his real build wears (it IS his
    # +8 cap source, re-attributed from the seal; ledger 2026-06-12). Any
    # other extra means a gate regressed.
    assert build.magnitude.package_multiplier >= phil.package_multiplier
    extras = set(build.selection) - {
        "Tempered_Generic_Overpower_DamagePerStack_Tier3",
        "Talisman_Charm_Affix_Amulet_Unique_Generic_101",
        "Talisman_SealAffix_Set_Generic_05_MaxOverpower",
    }
    assert extras == {"legendary_necro_109"}
    locked = [e for e in build.excluded if "item-locked" in e]
    assert any("Ahavarion" in e and "power-chain" in e for e in locked)
    # the gate also catches the misleadingly-named Necro-locked unique
    assert any("UNIQUE_OverpowerDamage_Generic_All" in e for e in locked)


def test_item_class_gate_resolution():
    """The gate itself: item-level fUsableByClass wins over the affix-level
    array (Ahavarion inherent says all-classes; the staff says Sorc/Druid),
    and unknown linkage stays OPEN (Banished Lord charm binds via
    GameBalance, no item text ref — must not be eaten)."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.items import item_class_gate

    graph = build_effect_graph("Barbarian")
    classes, prov = item_class_gate(
        graph,
        "UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion",
    )
    assert classes == frozenset({"Sorcerer", "Druid"})
    assert prov == "data:item-fUsableByClass:power-chain"
    # the affix-level array would have said all-classes — the trap
    affix = graph.affixes_by_name[
        "UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion"
    ]
    assert affix is not None

    classes, prov = item_class_gate(
        graph, "Talisman_Charm_Affix_Amulet_Unique_Generic_101"
    )
    # charm affixes carry item labels (they roll via GameBalance) — the gate
    # stays OPEN via the rollable guard, never reaching the item walk
    assert classes is None and prov == "rollable-affix:affix-array-governs"

    classes, prov = item_class_gate(graph, "2HStaff_Unique_Generic_100")
    assert classes == frozenset({"Sorcerer", "Druid"})
    assert prov == "data:item-fUsableByClass"

    # rollable affixes (non-empty arAllowedItemLabels) must NOT be item-gated:
    # their forced-list appearances are a biased sample of an open roll path
    # (PR #37 review F2 — OverpowerDamage was getting a fabricated 7-class
    # lock from the 3 items that happen to force it)
    classes, prov = item_class_gate(graph, "OverpowerDamage")
    assert classes is None and prov == "rollable-affix:affix-array-governs"


def test_item_gate_holds_on_every_class():
    """PR #37 review F1: the power chain must resolve from RAW sno refs, not
    the class-filtered graph — Spiritborn's graph drops the staff's forced
    affix (its affix array excludes Spiritborn), which severed the chain and
    let the Sorc/Druid-locked Ahavarion inherent ship in Spiritborn builds."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.items import item_class_gate

    inherent = (
        "UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion"
    )
    for cls in ("Spiritborn", "Necromancer", "Paladin", "Warlock", "Rogue"):
        graph = build_effect_graph(cls)
        if inherent not in graph.affixes_by_name:
            continue  # not a candidate component there at all — moot
        classes, prov = item_class_gate(graph, inherent)
        assert classes == frozenset({"Sorcerer", "Druid"}), (
            f"{cls}: gate returned {classes} ({prov}) — the chain severed"
        )


def test_resolve_chassis_scores_post_data_attributes():
    """The asymmetry RESOLVED (2026-06-11): DataAttributes supplies the
    custom-attr registry, so Resolve payoffs land damage_additive and the
    chassis scores — and the verdict is that Resolve does NOT catch OP
    (its payoffs are on-spend, not per-stack; cap raises nearly inert)."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.chassis import build_chassis
    from kb.graph.scorer import score_nuclei

    graph = build_effect_graph("Spiritborn")
    ranked, _ = score_nuclei(graph)
    resolve = next(c for c in ranked if c.family.token == "Resolve")
    build = build_chassis(graph, resolve)
    # per-label slots (PR #35): Spiritborn (all-2H, 1 weapon) carries 5
    # Offensive payoffs (amulet won by payoff in joint allocation) + 3
    # Defensive cap tempers (helm/chest/legs) — no double-booked slots
    assert build.magnitude.package_multiplier == pytest.approx(4.0, abs=0.1)
    # base 8 + seal 3 + 3 cap tempers + legendary_paladin_031 desc raiser
    # (const 2, NOT doubled — defensive armor-slot aspect with a constant
    # value, PR #40 review) = 16; the package multiplier does NOT move:
    # Resolve cap raises stay nearly inert (on-spend payoffs)
    assert build.magnitude.stacks == 16
    op = next(c for c in ranked if c.family.token == "Overpower")
    op_build = build_chassis(graph, op)
    assert op_build.magnitude.package_multiplier > build.magnitude.package_multiplier


def test_unvalidated_components_excluded_not_scored(barb):
    """Own-factor / unknown-bucket payoffs end up in `excluded`, never in
    the package."""
    from kb.graph.chassis import build_chassis

    graph, op = barb
    build = build_chassis(graph, op, stacks=12)
    assert build.excluded  # the OverpowerDamage% family etc.
    assert all(
        name not in build.selection
        for name in (r.split(":", 1)[0] for r in build.excluded)
    )


def test_engine_integration_shows_the_cliff(barb):
    """spend_rate drives sustained stacks through the selected charm's
    engine profile: fed vs starved is the Banished-Lord cliff end-to-end."""
    from kb.graph.chassis import build_chassis

    graph, op = barb
    fed = build_chassis(graph, op, spend_rate=210)
    starved = build_chassis(graph, op, spend_rate=100)
    assert fed.stacks_source == starved.stacks_source == "engine-sustained"
    assert fed.magnitude.stacks > starved.magnitude.stacks
    assert fed.magnitude.package_multiplier > starved.magnitude.package_multiplier * 2
    assert any("rotation unmodeled" in a for a in fed.assumptions)


def test_temper_slot_competition(barb):
    """Cap-raiser tempers compete with payoff tempers for slots — the split
    search must consider both; for OP at given stacks, all slots go to
    payoffs (cap tempers add nothing when stacks are given)."""
    from kb.graph.chassis import build_chassis, SlotBudget

    graph, op = barb
    build = build_chassis(graph, op, budget=SlotBudget(offensive_temper_slots=3), stacks=12)
    total_temper_instances = sum(
        n for name, n in build.selection.items() if name.startswith("Tempered_")
    )
    assert total_temper_instances <= 3
    assert build.selection.get("Tempered_Generic_Overpower_DamagePerStack_Tier3") == 3


def test_tidal_aspect_reproduces_phils_cap(barb):
    """Phil's cap anchor, re-attributed (ledger 2026-06-12): base 4 [data]
    + Tidal aspect at rank 3 imprinted on a 2H. 3.1.0.72592 nerfed Tidal's
    raise (necro_109 base coeff 2+(rank-1) -> 1+(rank-1)), so rank-3 roll
    4 -> 3 and the 2H raise 8 -> 6: the cap is now base 4 + (3 × 2) = 10.
    No seal, no GTAB — his talisman seal is a STR stat seal [Phil-spec].
    The old GTAB=2 'calibration' was this same raise misattributed to the
    Bone Breaker seal × GetTotalAffixBonus."""
    from kb.graph.magnitude import nucleus_magnitude

    graph, op = barb
    m = nucleus_magnitude(op, {"legendary_necro_109": 1})
    assert m.stacks == 10
    assert any("two-handed" in a for a in m.assumptions)
    assert any("Fortified" in a for a in m.assumptions)
    caps = [c for c in m.components if c.affix_name == "legendary_necro_109"]
    assert len(caps) == 1 and caps[0].value == 6.0
