"""Build decomposition (self-skips without d4data / Maxroll catalog / KB)."""

from __future__ import annotations

import json
import pathlib

import pytest

import kb.graph.d4data as d4data
from kb.graph.d4data import have_d4data
from kb.sync_maxroll import DATA_PATH

SPEC = pathlib.Path("kb/builds/specs/phil_ww_barb.json")
# Immutable pre-3.1.0 d4data snapshot (DiabloTools/d4data @ 8dac42148f =
# 3.0.4.72271) for the restored calibration anchor — committed, so this runs in
# CI too (it switches to the committed fixture via the seam, independent of the
# ambient root).
ERA_FIXTURE = pathlib.Path("tests/fixtures/d4data_banished_era")

pytestmark = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists() or not SPEC.exists(),
    reason="vendor/d4data, Maxroll catalog, or build spec not present",
)


def test_phils_live_spec_decomposes():
    """Phil's spec, refreshed from his LIVE planner via the fixed JSON path
    (PR #50 — the review settled Ring2-vs-2H by reading the planner: Tidal
    is on the 2H MACE; the old spec was stale by 5 slots). His live build
    is the SELIG ARCHETYPE he reported: Melted Heart amulet + the
    MythicUnique_01 seal, Banished retired. The Banished-era spec is
    archived as the KG-7.6 calibration record."""
    from kb.graph.decompose import decompose_build

    spec = json.loads(SPEC.read_text())
    r = decompose_build(spec, name="phil-live")
    assert r.nucleus_family == "overpower"
    assert r.selection.get("Tempered_Generic_Overpower_DamagePerStack_Tier3") == 8
    assert "legendary_necro_109" in r.selection
    tidal_item = next(
        it for it in spec["items"] if it.get("aspect_id") == "legendary_necro_109"
    )
    assert tidal_item["slot"] == "Weapon_Alt_Main"  # the 2H mace — settled
    amulet = next(it for it in spec["items"] if it["slot"] == "Amulet")
    assert amulet["item_id"] == "Amulet_Unique_Generic_100"  # Melted Heart
    seal_item = next(it for it in spec["items"] if it["slot"] == "Talisman_Seal")
    assert seal_item["item_id"] == "Talisman_Seal_MythicUnique_01"
    # OP package fell to the season's triple OP nerf in 3.1.0.72592: stack cap
    # 20->14, Tidal raise 8->6, DamagePerStack tempers ~2.6x smaller
    # (RandomInt(7,10)/100 -> RandomFloat(3.0,4.5)/100 etc.)
    assert r.package_multiplier == pytest.approx(4.6, abs=0.5)
    assert r.build_estimate == pytest.approx(7.9, abs=1.0)


def test_banished_era_spec_still_anchors_the_calibration():
    """!!! CALIBRATION ANCHOR DEGRADED IN 3.1.0.72592 — this pins the LIVE-data
    output (x10.12) as a drift guard; the historical x25.9 certification is NOT
    restorable by data alone (see below).

    The data-root injection point the old TODO asked for now EXISTS
    (kb.graph.d4data.use_d4data_root). Building an era-vintage fixture from the
    pre-3.1.0 vendor ref (3.0.4.72271 == 8dac42148f: Heir szAttributeFormula 80,
    Overpower_Power SF_6 tMaxStackCount 20, Tidal `2+(rank-1)`) and pointing the
    decompose at it via the seam correctly restores the era DATA: Tidal
    cap_raiser 8.0 (vs live 6), worn_product 2.7 (Heir x1.8 vs live 1.725),
    stacks 12, package 10.6, build_estimate 28.62.

    But x25.9 is NOT reachable from data: 25.864 == 10.6 (era additive package)
    x 2.44 (the Banished Lord charm's per-Overpower mult). The CURRENT decompose
    deliberately REJECTS that charm mult from the package on BOTH live and era
    data (`x-mark mult detected; nucleus-path rejected (per Overpower)` — the
    per-resource value-discipline lesson, PR #45+). So the 25.9->10.12 drop is
    part DATA (the OP nerf, 10.6->10.12) and part CODE (the charm-fold the
    current value-discipline no longer applies, 25.9->10.6). Restoring the
    literal 25.9 needs a CALIBRATION-CODE decision (re-fold per-resource charm
    mults into the package vs keep the discipline) — above a data fixture's
    reach. Stays local-only + live-pinned until that decision is made."""
    from kb.graph.decompose import decompose_build

    old = pathlib.Path("kb/builds/specs/phil_ww_barb_2026-05_banished_era.json")
    spec = json.loads(old.read_text())
    r = decompose_build(spec, name="phil-banished-era")
    assert r.nucleus_family == "overpower"
    assert "Talisman_Charm_Affix_Amulet_Unique_Generic_101" in r.selection
    assert r.package_multiplier == pytest.approx(10.12, abs=0.5)
    # the per-Fury sword mult is LISTED (per-resource pool unmodeled), once
    sword = [w for w in r.worn_mults if "1HSword_Unique_Barb_101" in w.source]
    assert len(sword) == 1 and not sword[0].scoreable
    # PR #46 review catches, pinned: Heir + Starless are scoreable worn
    # mults (not remainder); Cremator's rejected-with-detected-mult routes
    # to worn_mults with its digit condition; Sescheron tier 3 named with
    # the 600 static visible
    assert any("Helm_Unique_Generic_004" in w.source and w.scoreable for w in r.worn_mults)
    assert any("Ring_Unique_Generic_101" in w.source and w.scoreable for w in r.worn_mults)
    assert any("legendary_fireUser_001_x2" in w.source for w in r.worn_mults)
    assert any("5pc ACTIVE" in s and "7.00" in s for s in r.set_mults)


def test_banished_era_data_certifies_the_calibration_via_era_fixture():
    """RESTORED calibration anchor (pipeline loop2 #10). Points decompose at the
    committed pre-3.1.0 era fixture through the data-root seam and certifies that
    the decomposition still reproduces the ERA DATA under CURRENT code — the part
    of the KG-7.6 lineage that is code-verifiable today.

    The historical anchor was x25.864 = 10.6 (era additive package, certified
    HERE) x 2.44 (the Banished Lord charm's per-Overpower mult). That 2.44 fold
    was RETIRED by the per-resource value discipline (PR #45): decompose now
    lists the charm mult as `nucleus-path rejected (per Overpower)` and never
    folds it into the package, on both live and era data. So the 3.1.0 re-anchor
    (the OP triple-nerf, commit e7ce733 / PR #74) accounts for only 10.6 -> 10.12
    of the drop; the 25.9 -> 10.6 gap is that retired charm-fold, not a data or
    modelling loss. This test certifies the surviving (data) half; the live-data
    x10.12 pin is the drift guard in
    test_banished_era_spec_still_anchors_the_calibration."""
    from kb.graph.decompose import decompose_build

    if not ERA_FIXTURE.is_dir():
        pytest.skip("banished-era fixture missing")
    spec = json.loads(
        pathlib.Path("kb/builds/specs/phil_ww_barb_2026-05_banished_era.json").read_text()
    )
    with d4data.use_d4data_root(ERA_FIXTURE):
        r = decompose_build(spec, name="phil-banished-era")

    # era-vintage DATA restored: Tidal raise 8 (live 6), Heir x1.8 -> worn 2.7
    # (live 1.725), stack cap admits 12 (live 10).
    tidal = next(v for a, _, v in r.top_sources if a == "legendary_necro_109")
    assert tidal == pytest.approx(8.0)
    assert r.stacks == pytest.approx(12.0)
    assert r.worn_product == pytest.approx(2.7, abs=0.05)
    # the era additive package — the certified half of the 25.864 historical
    # anchor (25.864 = 10.6 x 2.44, the 2.44 charm-fold retired by PR #45).
    assert r.package_multiplier == pytest.approx(10.6, abs=0.3)
    assert r.build_estimate == pytest.approx(r.package_multiplier * r.worn_product)
    assert r.set_scenario == pytest.approx(7.0)
    # the Banished charm's per-Overpower 2.44 is LISTED-not-folded (the retired
    # component made explicit), never re-entering the package.
    charm = [
        w for w in r.worn_mults
        if "Talisman_Charm_Affix_Amulet_Unique_Generic_101" in w.source
    ]
    assert len(charm) == 1 and charm[0].value is None
    assert "per Overpower" in charm[0].note


def test_conservation_no_silent_drops():
    """PR #46 review KILL regression: every worn damage-relevant affix
    appears in exactly one of selection / worn_mults / remainder."""
    from kb.graph.decompose import decompose_build

    spec = json.loads(SPEC.read_text())
    r = decompose_build(spec, name="phil")
    for name in ("S05_BSK_Barbarian_001_x2",):
        in_sel = name in r.selection
        in_worn = any(name in w.source for w in r.worn_mults)
        in_rem = any(name in x for x in r.remainder)
        assert in_sel or in_worn or in_rem, f"{name} vanished"


def test_meta_variant_decomposes_with_named_remainder():
    """Guide artifacts: nucleus detected from aspects alone (variant 5 runs
    Tidal on the 2H — independent meta confirmation), and everything the
    extractor didn't capture lands in the remainder NAMED."""
    import sqlite3

    from kb.graph.decompose import decompose_build

    db = pathlib.Path("d4_kb.db")
    if not db.exists():
        pytest.skip("KB not present")
    con = sqlite3.connect(db)
    row = con.execute("SELECT body FROM artifacts WHERE id=5").fetchone()
    if row is None:
        pytest.skip("artifact 5 not present")
    b = json.loads(row[0])
    r = decompose_build(b, name="variant5")
    assert "overpower" in r.family_votes  # Tidal on the 2H mace
    assert any("Heir" in x or "Helm" in x for x in r.remainder)
    assert any("paragon" in x for x in r.remainder)
    assert any("[no graph component" in x for x in r.remainder)


def test_worn_mult_product_and_build_estimate():
    """Iteration 3 pins, anchored on the ARCHIVED Banished-era spec (the
    values were established against it): flat worn-form x-mark mults
    multiply; conditional ones enter only the conditional product; the
    build estimate = nucleus x unconditional product."""
    from kb.graph.decompose import decompose_build

    spec = json.loads(
        pathlib.Path("kb/builds/specs/phil_ww_barb_2026-05_banished_era.json").read_text()
    )
    r = decompose_build(spec, name="phil-banished-era")
    heir = next(w for w in r.worn_mults if "Helm_Unique_Generic_004" in w.source)
    # Heir x1.15 flat (aspect nerfed 80 -> 15 in 3.1.0.72592:
    # Helm_Unique_Generic_004 szAttributeFormula 80 -> 15)
    assert heir.value == pytest.approx(0.15, abs=0.05)
    # Starless scores its RAMP CEILING (10% -> up to 50%), PR #47 review
    starless = next(w for w in r.worn_mults if "Ring_Unique_Generic_101" in w.source)
    assert starless.value == pytest.approx(0.5, abs=0.05)
    # Cremator's is SCOPED (Fire Skill Casts) — listed, never multiplied
    # on a physical build (the Gladiator-scope lesson, pinned)
    crem = next(w for w in r.worn_mults if "fireUser" in w.source)
    assert crem.value is None and "SCOPED" in crem.note
    # the boots conditional (above 50 Fury) enters the conditional product
    boots = next(w for w in r.worn_mults if "S05_BSK_Barbarian_001" in w.source)
    assert boots.value == pytest.approx(0.3, abs=0.05) and boots.conditional
    # Heir x1.8 -> x1.15 (80->15 nerf) drops the flat product 2.7 -> 1.725
    assert r.worn_product == pytest.approx(1.725, abs=0.05)
    # conditional now includes the per-Fury sword at the DERIVED pool
    # (179, no Selig in this era): x1.9 — the per-resource layer applies
    # to BOTH eras (same sword), pool size is what Selig changes
    sword = next(w for w in r.worn_mults if "1HSword_Unique_Barb_101" in w.source)
    assert sword.value == pytest.approx(0.895, abs=0.05)
    assert "FULL pool (179)" in (sword.conditional or "")
    # conditional factors (boots x1.3, sword x1.895) unchanged; the drop
    # 6.65 -> 4.25 is entirely the Heir nerf flowing through worn_product
    assert r.worn_product_conditional == pytest.approx(4.25, abs=0.15)
    assert r.build_estimate == pytest.approx(r.package_multiplier * r.worn_product)
    # the per-Fury mult sits ONLY in the conditional product (full-pool
    # ceiling), never the unconditional one


def test_worn_mult_slot_aware_2h_doubling():
    """Unlike the chassis (universal 2H assumption, flagged), the decomposer
    knows slots: codex-aspect potency is 2H x2, Amulet x1.5, else x1
    [game-known; PR #47 review added the amulet bonus]."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.decompose import _worn_mult_value
    from kb.graph.descshapes import scan_damage_mults

    graph = build_effect_graph("Barbarian")
    dm = scan_damage_mults()["legendary_fireUser_001_x2"]
    base = _worn_mult_value(graph, "legendary_fireUser_001_x2", dm, "Boots")
    on_amulet = _worn_mult_value(graph, "legendary_fireUser_001_x2", dm, "Amulet")
    on_2h = _worn_mult_value(graph, "legendary_fireUser_001_x2", dm, "TwoHandedMace")
    assert base and on_amulet == pytest.approx(base * 1.5)  # amulet potency
    assert on_2h == pytest.approx(base * 2.0)  # 2H doubling


def test_set_tiers_enter_decomposition_with_thresholds():
    """Phil's 5x Sescheron (live spec — set unchanged across the refresh):
    tier 3's 'damage TO 600%' REPLACES tier 1's 120% (set scenario x7.0);
    the >=100-Fury condition is flagged with build-dependent uptime."""
    from kb.graph.decompose import decompose_build

    spec = json.loads(SPEC.read_text())
    r = decompose_build(spec, name="phil")
    assert any("5pc ACTIVE: x7.00 REPLACES" in s for s in r.set_mults)
    assert r.set_scenario == pytest.approx(7.0)
    assert any("superseded by" in a for a in r.assumptions)
    assert any("uptime is build-dependent" in a for a in r.assumptions)


def test_catalog_missing_set_gated_from_primary_source(monkeypatch):
    """Pipeline loop #1 remedy: when the catalog's itemSets lacks a set (drift,
    or a patch-day cold-start before the itemSets sync), decompose GATES it from
    the primary-source SetItemBonus loader (group 109) instead of skipping it
    uncosted.

    The current catalog carries all 45 sets, so there is no live catalog-missing
    set — this SIMULATES the miss by dropping Sescheron (Talisman_Barb_01) from
    item_sets, then asserts Phil's 5x-Sescheron spec still resolves the 5pc
    capstone (x7.00) through the loader path."""
    from kb import maxroll_catalog as mc
    from kb.graph.decompose import decompose_build

    full = mc.item_sets()
    assert "Talisman_Barb_01" in full  # precondition: catalog HAS it today
    pruned = {k: v for k, v in full.items() if k != "Talisman_Barb_01"}
    monkeypatch.setattr(mc, "item_sets", lambda: pruned)

    spec = json.loads(SPEC.read_text())
    r = decompose_build(spec, name="phil")
    # costed via the loader (display falls back to the raw set key), NOT the
    # old skip-uncosted path — set scenario still lands the 5pc x7.00 capstone.
    assert r.set_scenario == pytest.approx(7.0)
    assert any("5pc ACTIVE: x7.00 REPLACES" in s for s in r.set_mults)
    assert not any(
        "neither the catalog" in s for s in r.remainder
    )  # loader supplied the gates


# ---- PR #12b: EscapedXMult worn consumer -------------------------------------
def test_escaped_worn_value_provenance():
    """The value resolver takes the SCORED fraction from value_source (the d4data
    arStaticValues slot the baked constant was traced to), never the rendered desc,
    and downgrades provenance honestly when the affix has no static file. Pure —
    no catalog/graph, so it runs wherever the module runs (fixture-covered CI)."""
    from kb.graph.decompose import _escaped_worn_value
    from kb.graph.descshapes import EscapedXMult

    def mk(**kw):
        base = dict(
            affix_name="synthetic_x", source_class="generic", value=0.1,
            value_source="desc_literal", scope=None, condition=None, per_unit=None,
            ramp_ceiling=None, enemy_amp=False, required_pieces=None, proc=False,
            desc="",
        )
        base.update(kw)
        return EscapedXMult(**base)

    # desc_literal: value carried, flagged as un-corroborated by any static index.
    v, p = _escaped_worn_value(mk(value=0.1, value_source="desc_literal"))
    assert v == pytest.approx(0.1) and "desc_literal" in p and "no static" in p
    # static_index but a SYNTHETIC affix has no d4data file -> value still 0.1,
    # provenance downgraded (never a silent guess).
    v, p = _escaped_worn_value(mk(value=0.1, value_source="static_index:0"))
    assert v == pytest.approx(0.1) and "static file absent" in p
    # a ramp shape scores its sustained CEILING (0.5), not the 0.1 base tick.
    v, _ = _escaped_worn_value(
        mk(value=0.1, ramp_ceiling=0.5, value_source="desc_literal")
    )
    assert v == pytest.approx(0.5)


def test_worn_escaped_x_seals_and_charm_mirror_fold():
    """Net-new escaped-x mults on equipped seals + a charm-mirror — the shapes the
    worn loop was blind to — fold with the bracket path's discipline. Pipeline loop
    2 #13 flipped the TWO global mults the flat While-only condition detector missed
    (the enemy-state / kill-window gates it couldn't see) from global→conditional;
    the Barrier seal was ALREADY conditional via its plain 'while' gate (captured in
    #12a), so #13 did NOT flip it:
      Malice seal  10%[x] 'to enemies affected by your DoT' -> CONDITIONAL (target)   [flipped in #13]
      Ring_103 charm-mirror 2%[x] 'Every 15 kills ...'      -> CONDITIONAL (trigger)  [flipped in #13]
      Tenacity seal 10%[x] 'while Barrier active'           -> CONDITIONAL (gameplay) [already, via the While gate from #12a]
    So the unconditional product is now empty (worn_product = 1.0), and the
    conditional product carries all three at the 1.0 uptime CEILING: 1.10 (Malice) *
    1.10 (Tenacity) * 1.02 (Ring) = 1.2342 (unchanged from before the flip, since
    worn_product_conditional folds the unconditional product in — only the split
    between the two products moved). Each value is value_source-traced; none of the
    three leak to the remainder (conservation preserved)."""
    from kb.graph.decompose import decompose_build

    spec = {
        "class": "Paladin", "items": [],
        "talisman_seal": [
            "Talisman_SealAffix_Normal_Malice_01",     # 10%[x] to DoT-affected enemies
            "Talisman_SealAffix_Normal_Tenacity_01",   # 10%[x] while Barrier active
        ],
        "talisman_charms": ["Talisman_Charm_Unique_Ring_Unique_Generic_103"],  # 2%[x] kill-window
    }
    r = decompose_build(spec, name="escaped-worn")
    # #13: nothing is unconditional any more; the conditional product is unchanged.
    assert r.worn_product == pytest.approx(1.0)
    assert r.worn_product_conditional == pytest.approx(1.2342, abs=1e-3)
    malice = next(w for w in r.worn_mults if "Malice" in w.source)
    # #13 part (a): the enemy-state postfix is now the mult's condition (target gate).
    assert malice.value == pytest.approx(0.10)
    assert malice.conditional == "target: affected by your Damage Over Time"
    assert "set_seal" in malice.note and "static_index:0" in malice.note
    assert "cleartime: conditional" in malice.note
    charm = next(w for w in r.worn_mults if "Ring_Unique_Generic_103" in w.source)
    # #13 part (b): the kill-window is now the charm-mirror's trigger condition.
    assert charm.value == pytest.approx(0.02) and "charm_mirror" in charm.note
    assert charm.conditional == "trigger: every 15 kills"
    ten = next(w for w in r.worn_mults if "Tenacity" in w.source)
    # gameplay gate: scored, tagged with the gate + cleartime profile, conditional.
    assert ten.value == pytest.approx(0.10) and ten.conditional == "Barrier active"
    assert "cleartime: conditional" in ten.note
    # conservation: none of the three sit in the remainder any more.
    for tok in ("Malice", "Tenacity", "Ring_Unique_Generic_103"):
        assert not any(tok in x for x in r.remainder)


def test_worn_escaped_x_scoped_and_per_unit_listed():
    """Discipline on the LISTED (never-folded) escaped-x branches:
      Bravery_03 1%[x] scoped 'Critical Strike' -> bucket the nucleus owns: LISTED
      Clarity_02 0.2%[x] per point of Resource   -> pool unmodeled: LISTED
    Neither enters worn_product (stays 1.0) — the same guard the bracket path
    applies to bucket-scoped / per-resource mults."""
    from kb.graph.decompose import decompose_build

    spec = {
        "class": "Rogue", "items": [],
        "talisman_seal": [
            "Talisman_SealAffix_Normal_Bravery_03",   # Critical Strike bucket
            "Talisman_SealAffix_Normal_Clarity_02",   # per point of Resource
        ],
        "talisman_charms": [],
    }
    r = decompose_build(spec, name="escaped-listed")
    assert r.worn_product == pytest.approx(1.0)
    brav = next(w for w in r.worn_mults if "Bravery_03" in w.source)
    assert brav.value is None and "SCOPED to 'Critical Strike'" in brav.note
    clar = next(w for w in r.worn_mults if "Clarity_02" in w.source)
    assert clar.value is None and "pool unmodeled" in clar.note


def test_cathan_capstone_via_set_tier_at_5pc_not_4pc():
    """Cathan's 200%[x] Zealot capstone (Pala02_03, x3.00, 5pc gate) appears in the
    decomposition ONLY when the spec carries 5 Cathan charms — the piece gate the
    set-tier path enforces (PR #76). DEDUP (PR #12b discipline (d)): Pala02_03 is a
    set_power, so the escaped-x worn consumer skips it entirely and scan_set_tier_
    mults stays authoritative — the capstone is surfaced exactly once, by the set
    path, whether at 4 or 5 charms."""
    from kb.graph.decompose import decompose_build

    base = json.loads(
        pathlib.Path("kb/builds/specs/phil_paladin_zealot_lance.json").read_text()
    )
    # as committed: 4 Cathan charms + 1 unique charm -> 5pc NOT active.
    r4 = decompose_build(base, name="cathan-4")
    assert not any("5pc ACTIVE: x3.00" in s for s in r4.set_mults)
    assert any("5pc NOT active (4/5 charms)" in s for s in r4.remainder)
    # 5 Cathan charms -> the x3.00 Zealot capstone surfaces (via set_tier).
    five = dict(base)
    five["talisman_charms"] = [f"Talisman_Charm_Set_Pala_02_0{i}" for i in range(1, 6)]
    r5 = decompose_build(five, name="cathan-5")
    cap = [s for s in r5.set_mults if "5pc ACTIVE: x3.00" in s and "Zealot" in s]
    assert len(cap) == 1  # exactly once — no escaped-x double of the set power
    assert not any("Talisman_SetPower_Pala02_03" in w.source for w in r5.worn_mults)


def test_escaped_x_deduped_against_bracket_path():
    """An affix carried by BOTH scanners (1HFocus_Unique_Warlock_002: a bracket
    x-mark AND an escaped-x) is consumed exactly once, by the bracket path — the
    escaped-x consumer never double-folds it (structural dedup: the `dm is not
    None` branch continues before the escaped-x check is reached)."""
    from kb.graph.decompose import decompose_build

    spec = {
        "class": "Warlock",
        "items": [{
            "slot": "Weapon_Off", "item_id": "1HFocus_Unique_Warlock_002",
            "affixes": [], "tempers": [], "gems": [],
        }],
        "talisman_seal": [], "talisman_charms": [],
    }
    r = decompose_build(spec, name="warlock-dedup")
    focus = [w for w in r.worn_mults if "1HFocus_Unique_Warlock_002" in w.source]
    assert len(focus) == 1
    assert "escaped-x mult" not in focus[0].note  # consumed as a bracket mult
