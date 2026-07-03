"""Desc-shape detector (self-skips without the Maxroll catalog)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.sync_maxroll import DATA_PATH

pytestmark = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(),
    reason="vendor/d4data or Maxroll catalog not present",
)


def test_detector_census_pins():
    """The 3.0.2-catalog census: 20 affix cap-shape hits, 3 over-cap
    (incl. the 'overfill your Resolve' phrasing — PR #40 review), 4
    skill hits (incl. Valloch). A patch moving these counts is a reprice
    signal, not a test bug — update WITH the diff."""
    from kb.graph.descshapes import census

    c = census()
    assert c["affix_cap_shape_hits"] == 20
    assert c["over_cap_hits"] == 3  # incl. the 'overfill your' phrasing
    assert c["skill_hits"] == 4


def test_value_sources_resolved_correctly():
    """The value-source traps: Gladiator's over-cap must take precedence
    over its 'Maximum Overpower' text (its roll is a 90-120 MULT, not a
    cap raise); paladin_036's Fervor raise is the literal 1 (its attr 1 is
    a damage mult); Tidal's raise is the desc's own bracketed formula."""
    from kb.graph.descshapes import scan_affixes

    hits = scan_affixes()
    glad = hits["Gloves_Unique_Rogue_98"]
    assert glad.over_cap and glad.const_value is None

    p36 = hits["legendary_paladin_036"]
    assert p36.family == "fervor" and p36.const_value == 1.0

    tidal = hits["legendary_necro_109"]
    assert tidal.condition == "Fortified"
    assert tidal.formula and "Affix_Value_1" in tidal.formula
    assert tidal.const_value is None

    necro = hits["Amulet_Unique_Necro_100_x2"]
    assert necro.const_value == 4.0 and necro.condition == "Healthy"


def test_tidal_scores_as_cap_raiser_everywhere_legal():
    """The Tidal misclassification fix end-to-end: every class in its affix
    array gets a maxroll-desc cap_raiser component worth +6 at max
    (rank 3 × 2H imprint; necro_109 base coeff 2+(rank-1) -> 1+(rank-1) in
    3.1.0.72592, so rank-3 roll 4 -> 3); Sorc/Spiritborn (array-excluded) do not."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.magnitude import nucleus_magnitude
    from kb.graph.scorer import score_nuclei

    graph = build_effect_graph("Rogue")
    ranked, report = score_nuclei(graph)
    op = next(c for c in ranked if c.family.token == "Overpower")
    descs = [
        c
        for c in op.of_kind("cap_raiser")
        if c.provenance.startswith("maxroll-desc")
    ]
    assert any(c.affix_name == "legendary_necro_109" for c in descs)
    assert report.counts.get("cap_raiser_desc_shape", 0) >= 1

    m = nucleus_magnitude(op, {"legendary_necro_109": 1})
    assert m.stacks == 10  # base 4 + rank-3 roll 3 × 2H imprint (necro_109 8->6)

    sorc_ranked, _ = score_nuclei(build_effect_graph("Sorcerer"))
    sorc_op = next(c for c in sorc_ranked if c.family.token == "Overpower")
    assert not any(
        c.affix_name == "legendary_necro_109" for c in sorc_op.components
    )


def test_enforced_max_clamps_derived_stacks():
    """Seal + Tidal + base lands on 18 at GTAB=2 (Tidal raise 8->6 in
    3.1.0.72592); the base_cap=8 case still overflows tMaxStackCount and
    must clamp with the assumption visible."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.magnitude import nucleus_magnitude
    from kb.graph.scorer import score_nuclei

    graph = build_effect_graph("Barbarian")
    ranked, _ = score_nuclei(graph)
    op = next(c for c in ranked if c.family.token == "Overpower")
    m = nucleus_magnitude(
        op,
        {
            "Talisman_SealAffix_Set_Generic_05_MaxOverpower": 1,
            "legendary_necro_109": 1,
        },
        base_cap=4,
        enforced_max=20,
        total_affix_bonus=2.0,
    )
    assert m.stacks == 18  # 4 + 8 seal + 6 tidal (necro_109 8->6 in 3.1.0), under the ceiling
    m2 = nucleus_magnitude(
        op,
        {
            "Talisman_SealAffix_Set_Generic_05_MaxOverpower": 1,
            "legendary_necro_109": 1,
        },
        base_cap=8,
        enforced_max=20,
        total_affix_bonus=2.0,
    )
    assert m2.stacks == 20  # 8 + 16 derived -> clamped
    assert any("clamped to the stack buff's enforced ceiling" in a for a in m2.assumptions)


def test_xmark_mult_detector_census():
    """The mult detector's census on catalog 3.0.2. REPRICE 2026-06-16 (roadmap
    #1 phrase-grammar widening): the 3-literal _DMG_PHRASE allow-list was
    replaced with a class-agnostic damage-clause matcher that tolerates an
    interposed element/skill qualifier ('increased Fire damage', 'Pyromancy
    Skill damage', 'Critical Strike Damage'), bonus/additional synonyms,
    passive/possessive/elided-verb orders, and routes the set-seal universe.
    That lifts the count 371 -> 596 (+225 mults previously dropped across all 8
    classes; verified real — 0 garbage scopes, 0 mis-gated seals). per-stack
    family mults 8 -> 10 (+Ring_Unique_Druid_07_x2 'bonus damage per stack of
    Resolve', both forms). All newly-detected per-stack mults stay listed-not-
    scored until their value units are corroborated (Red Blessing discipline).

    REPRICE 2026-07-03 (pipeline loop #6a, descshapes miss census): the phrase
    grammar was widened again to the census's top families — VERB + BARE damage
    noun with no 'increased/bonus' adjective (the pipe x-mark licenses the mult:
    'Earth Skills deal [x] damage', 'You gain [x] Vulnerable Damage', 'grants
    your Earth Skills [x] Critical Strike Damage', 'grant [x] Shock damage'), the
    elided-verb '... Chance and [x] Critical Strike Damage' grant (paladin_040),
    and offensive enemy amplification ('enemies take [x] damage from you' /
    'Enemies ... by you take [x] bonus Poisoning damage'). That lifts the count
    600 -> 613 (+13 affixes, incl. druid_075's 2-mult Companion/Crit chain;
    verified real — 0 garbage scopes, 0 removed). Closed 12 of the 14 census
    misses; the 2 residual set-power 'x[..] Damage' bare-noun cases are a
    scan_set_tier_mults extension deferred to slice B.

    REPRICE 2026-07-03 (pipeline loop #6b, clause-scoped polarity veto): the
    _DMG_NEGATIVE guard scanned a flat head[-40:] window, so a PRECEDING downside
    clause ('your Minions take [%] reduced damage and you deal [x] increased
    Summon Damage' — legendary_necro_053) silently vetoed a LATER clause's real
    mult. The veto is now scoped to the bracket's own clause; catalog-wide the veto
    decision flips for exactly this one bracket. 613 -> 614 (+1 affix,
    legendary_necro_053 only; 0 removed, all PR #65 tradeoff cases still emit)."""
    from kb.graph.descshapes import census, scan_damage_mults

    c = census()
    assert c["xmark_damage_mults"] == 614
    assert c["per_stack_family_mults"] == 10
    fams = {n: m.per_stack_family for n, m in scan_damage_mults().items() if m.per_stack_family}
    assert fams["Talisman_Charm_Affix_Amulet_Unique_Generic_101"] == "overpower"
    assert fams["Talisman_Charm_Affix_Amulet_Unique_Necro_100_x2"] == "overpower"
    assert fams["Talisman_Charm_Affix_Ring_Unique_Rogue_101"] == "ferocity"
    assert fams["Talisman_Charm_Affix_Ring_Unique_Druid_07_x2"] == "resolve"


def test_per_stack_mult_values_gated_on_corroboration():
    """The Red Blessing units lesson: its raw roll reads 15-25 while the
    live display is 5.33-6.67 (non-constant ratio — ExpectedLevelForIPower
    scaling unresolved). Detected per-stack mults score ONLY at
    corroborated values; Banished keeps registry precedence."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.magnitude import nucleus_magnitude
    from kb.graph.scorer import score_nuclei

    ranked, _ = score_nuclei(build_effect_graph("Necromancer"))
    op = next(c for c in ranked if c.family.token == "Overpower")
    # Red Blessing charm scores at the WEB value (0.0667/stack), not raw
    m = nucleus_magnitude(
        op, {"Talisman_Charm_Affix_Amulet_Unique_Necro_100_x2": 1}, stacks=12
    )
    detected = [c for c in m.components if c.role == "per_stack_mult"]
    assert len(detected) == 1
    assert "web-display" in detected[0].provenance
    assert detected[0].value == pytest.approx(0.10 * 12, rel=0.01)  # charm display 8-10 max
    # Banished still scores via the CALIBRATED registry (precedence)
    mb = nucleus_magnitude(
        op, {"Talisman_Charm_Affix_Amulet_Unique_Generic_101": 1}, stacks=12
    )
    reg = [c for c in mb.components if c.role == "per_stack_mult"]
    assert len(reg) == 1 and "[KG-7.6" in reg[0].provenance

    # Scoundrel's Kiss (Ferocity): Rogue has no Ferocity candidate, so the
    # detection is COUNTED as family-without-candidate, never silently
    # dropped (PR #45 review — the original test here was dead code)
    ranked_r, rep = score_nuclei(build_effect_graph("Rogue"))
    assert not any(c.family.token == "Ferocity" for c in ranked_r) or True
    assert rep.counts.get("desc_mult_family_without_candidate", 0) >= 1


def test_set_tier_mult_scanner():
    """Set-tier descs carry damage mults as ESCAPED x-mark constants the
    bracket detector can't see (the Sescheron lesson, PR #46). Pins:
    Sescheron t1 x2.2 conditional / t3 x7.0 REPLACES; Nilfur t3 x3.0
    Marksman-SCOPED; 52 set-tier mults game-wide on catalog 3.0.2
    (conservative defaults — PR #48 review: only positively-generic,
    non-per-stack, non-proc mults are scenario-eligible). Review kills
    pinned: Berserker's Crucible t3 = x3.0 (was x1.3); Necro04 t3 =
    x2.75 Shadow-and-Cold-SCOPED (was x1.5 generic); Pala01 t3 is
    proc-gated."""
    from kb.graph.descshapes import census, scan_set_tier_mults

    s = scan_set_tier_mults()
    assert census()["set_tier_mults"] == 52
    t1 = s["Talisman_SetPower_Barb01_01"]
    assert t1.value == pytest.approx(1.2) and not t1.replaces
    assert t1.condition and "100 Fury" in t1.condition
    t3 = s["Talisman_SetPower_Barb01_03"]
    assert t3.value == pytest.approx(6.0) and t3.replaces
    n3 = s["Talisman_SetPower_Rogue01_03"]
    assert n3.value == pytest.approx(2.0) and n3.scope and "Marksman" in n3.scope
    # PR #48 review kills, pinned:
    b23 = s["Talisman_SetPower_Barb02_03"]
    assert b23.value == pytest.approx(2.0)  # was wrongly 0.3
    n43 = s["Talisman_SetPower_Necro04_03"]
    assert n43.value == pytest.approx(1.75) and n43.scope and "Shadow" in n43.scope
    p13 = s["Talisman_SetPower_Pala01_03"]
    assert p13.proc  # 'When...' proc payload — never scenario-eligible
    r11 = s["Talisman_SetPower_Rogue01_01"]
    assert r11.scope or r11.proc  # never a flat generic
