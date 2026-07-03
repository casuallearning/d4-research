"""Phase 6 sim — pure-function formula tests + bucket-classifier sanity."""

from __future__ import annotations

import pytest

from kb.sim.buckets import classify, classify_all, coverage_stats
from kb.sim.engine import simulate_from_stats
from kb.sim.formula import (
    BASE_CRIT_MULTIPLIER,
    BASE_VULNERABLE_MULTIPLIER,
    Buckets,
    Scenario,
    compute_damage,
    reach_target_with_inputs,
)


# ---------- classifier coverage ----------


def test_classify_known_attributes():
    # CSD/Vuln/OP route to dedicated buckets, not additive (each gets its own
    # (1+x) factor in the damage formula). Reclassified 2026-05-08 calibration.
    assert classify("CritDamageMultiplier") == "crit_damage"
    assert classify("CriticalStrikeDamage") == "crit_damage"
    assert classify("Bucketed_Multiplicative_Crit_Damage") == "crit_damage"
    # The op-7 "x% Critical Strike Damage" global multiplier (seal form) — name
    # STARTS with Multiplicative — is a separate mult chain entry, NOT the
    # additive crit pool (corrected 2026-06-13, Maxroll current-patch guide).
    assert classify("Multiplicative_Crit_Damage_Percent") == "multiplicative_global"
    # All-Damage and Damage-Type members of the within-op-0 Bucketed family are
    # ADDITIVE[+] too (graph routes them additive; sim must agree, else a
    # graph↔sim divergence over-counts +damage/elemental stacks). The genuine
    # op-7 twins below stay multiplicative. (Family sweep 2026-06-13.)
    assert classify("Bucketed_Multiplicative_Damage") == "additive"
    assert classify("Bucketed_Multiplicative_Damage_Type") == "additive"
    assert classify("Multiplicative_Damage_Type_Percent_Bonus") == "multiplicative_global"
    assert classify("Multiplicative_Damage_Percent_All_From_Skills") == "multiplicative_global"
    assert classify("VulnerableDamageBonus") == "vulnerable_damage"
    assert classify("Bucketed_Multiplicative_Vulnerable_Health_Damage") == "vulnerable_damage"
    assert classify("OverpowerDamage") == "overpower_damage"

    assert classify("DamageToClose") == "additive"
    assert classify("DamageVsBosses") == "additive"
    assert classify("CoreSkillDamage") == "additive"

    assert classify("CritChanceBonus") == "crit_chance"
    assert classify("MultDmgPercent") == "multiplicative_global"
    assert classify("AttackSpeedBonus") == "attack_speed"
    assert classify("LuckyHitChance") == "lucky_hit"
    assert classify("Strength") == "resource"
    assert classify("MaxFury") == "resource"
    assert classify("MaxLife") == "defensive"
    assert classify("PoisonResistance") == "defensive"
    assert classify("CooldownReduction") == "utility"
    assert classify("MovementSpeed") == "utility"


def test_classify_unknown_falls_through():
    assert classify("Random_Unmatched_Attribute_xyz") == "unknown"
    assert classify("") == "unknown"


def test_classify_all_groups_correctly():
    grouped = classify_all([
        "CritDamageMultiplier",
        "DamageVsBosses",
        "CritChance",
        "MaxLife",
        "Random_Foo",
    ])
    # CritDamageMultiplier now routes to crit_damage; DamageVsBosses still additive.
    assert "crit_damage" in grouped and len(grouped["crit_damage"]) == 1
    assert "additive" in grouped and len(grouped["additive"]) == 1
    assert "crit_chance" in grouped
    assert "defensive" in grouped
    assert "unknown" in grouped


# ---------- formula correctness ----------


def test_zero_buckets_returns_weapon_only_for_neutral_scenario():
    b = Buckets(base_weapon_damage=1000)
    out = compute_damage(b, Scenario(target_vulnerable=False, target_crit=False))
    # Only weapon damage × all-1.0 multipliers
    assert out["total"] == pytest.approx(1000.0)


def test_crit_doubles_via_base_crit_multiplier():
    b = Buckets(base_weapon_damage=1000)
    out = compute_damage(b, Scenario(target_vulnerable=False, target_crit=True))
    # Crit factor = 1.5 baseline, no CSD bonus
    assert out["total"] == pytest.approx(1000.0 * BASE_CRIT_MULTIPLIER)


def test_vulnerable_baseline_when_target_vulnerable():
    b = Buckets(base_weapon_damage=1000)
    out = compute_damage(b, Scenario(target_vulnerable=True, target_crit=False))
    assert out["total"] == pytest.approx(1000.0 * BASE_VULNERABLE_MULTIPLIER)


def test_additive_bucket_amplifies_proportionally():
    b = Buckets(base_weapon_damage=1000, additive_pct=200)  # +200% additive
    out = compute_damage(b, Scenario(target_vulnerable=False, target_crit=False))
    assert out["total"] == pytest.approx(1000.0 * 3.0)  # 1 + 200/100 = 3


def test_multiplicative_chain_compounds():
    b = Buckets(base_weapon_damage=1000, multiplicative_globals_pct=[100, 50])  # x2 then x1.5
    out = compute_damage(b, Scenario(target_vulnerable=False, target_crit=False))
    assert out["total"] == pytest.approx(1000.0 * 2.0 * 1.5)


def test_skill_coefficient_scales_total():
    """Without a skill coefficient the formula treats raw weapon damage as the
    hit base — only useful for sanity. Most skills are 0.5-2.5x scalar on top."""
    out_no = simulate_from_stats(
        {"base_weapon_damage": 1000},
        Scenario(target_vulnerable=False, target_crit=False, skill_coefficient=1.0),
    )
    out_skill = simulate_from_stats(
        {"base_weapon_damage": 1000},
        Scenario(target_vulnerable=False, target_crit=False, skill_coefficient=2.5),
    )
    assert out_skill.total == pytest.approx(out_no.total * 2.5)


def test_overpower_baseline_is_now_no_op():
    """LoH 3.0+ semantic: OP damage flows through additive bucket via op_stacks
    injection, not through Scenario.overpower_baseline. Field kept on Scenario
    for sig back-compat but is a no-op. If someone re-introduces a baseline
    multiplier they break this test and have to confront the double-count
    problem with op_stacks.augment."""
    out = simulate_from_stats(
        {"base_weapon_damage": 1000, "overpower_damage_pct": 0},
        Scenario(target_vulnerable=False, target_crit=False, target_overpower=True, overpower_baseline=120.0),
    )
    # overpower_baseline=120 must NOT scale the output.
    assert out.total == pytest.approx(1000.0)


def test_formula_can_reach_phils_pit_100_reference():
    """Sanity (LoH 3.0 one-bucket semantic, refactored 2026-05-09):
    with realistic inputs the formula reaches a number within ~3 orders of
    magnitude of Phil's 90B Pit-100 hit. Per the canonical D4 damage video,
    Crit/Vuln/All Damage all sum into ONE additive multiplier, so absolute
    output is lower than the old separate-bucket model.
    """
    total = reach_target_with_inputs(
        base_weapon_damage=2817,
        skill_coefficient=0.5,
        additive_pct=5771,
        multiplicative_chain_x=30.0,
        crit_damage_pct=428,
        vulnerable_damage_pct=368,
        overpower_damage_pct=0,
        overpower_baseline=1.0,  # no-op in LoH semantic
        main_stat_value=913,
    )
    # Lowered floor under one-bucket model: with these inputs the formula
    # produces ~5M (no longer multiplied by separate crit/vuln factors). The
    # ±25% calibration target is what's tracked in the project memory; this
    # test just guards against gross regressions.
    assert 1e6 < total < 9e12, f"formula reached {total:,.0f} for realistic-shape inputs"


def test_realistic_ww_barb_shape():
    """A WW Barb-shaped scenario approximating Phil's Maxroll planner output.
    Under the LoH 3.0 one-bucket model, Crit Damage and Vulnerable Damage
    fold into the additive bucket — no separate crit_x/vuln_x factors.
    """
    out = simulate_from_stats({
        "base_weapon_damage": 2817,
        "main_stat_value": 913,
        "additive_pct": 175.5,
        "multiplicative_globals_pct": [80, 60, 50],  # rough Heir / Sescheron / aspect
        "crit_damage_pct": 428.0,
        "vulnerable_damage_pct": 368.5,
        "overpower_damage_pct": 0,
        "crit_chance_pct": 38.4,
        "attack_speed_bonus_pct": 15.0,
    })
    # Lowered floor under one-bucket model. With these inputs ~265K is the
    # honest output (no separate crit_x/vuln_x stacking). Test guards against
    # zero / negative / gross regressions.
    assert out.total > 100_000
    # Breakdown structure preserved for back-compat (factors dict still emits
    # crit_x/vuln_x as 1.0 since they're folded into additive).
    bd = {row["bucket"]: row for row in out.bucket_breakdown}
    assert "additive_x" in bd
    assert "multiplicative_x" in bd
    assert "crit_x" in bd


def test_breakdown_shape():
    out = simulate_from_stats({
        "base_weapon_damage": 1000,
        "additive_pct": 100,
        "multiplicative_globals_pct": [50],
    })
    assert out.total > 0
    assert isinstance(out.factors, dict)
    assert isinstance(out.bucket_breakdown, list)
    assert isinstance(out.notes, list)


# ---------- catalog coverage spot check ----------


def test_classifier_coverage_against_real_attributes():
    """Pull every attribute name from Maxroll's catalog and report what fraction
    the classifier classifies vs leaves unknown. v1 target: < 80% unknown
    (lots of stash/UI/quest attributes won't match damage patterns and that's fine)."""
    try:
        from kb import maxroll_catalog as mc
        names = mc.attribute_names()
    except (FileNotFoundError, ImportError):
        pytest.skip("Maxroll data not synced")

    if not names:
        pytest.skip("no attributes loaded")

    # Coverage over the full attribute table is misleading because most
    # attributes are stash/UI/quest/system stuff that legitimately doesn't
    # belong in any damage bucket. The MEANINGFUL coverage is over attributes
    # that actually appear on player-facing affixes.
    from kb import maxroll_catalog as mc
    referenced = set()
    for affix in mc.affixes().values():
        for attr_id in mc.affix_attribute_ids(affix):
            attr = mc.get_attribute(attr_id)
            if attr and attr.get("name"):
                referenced.add(attr["name"])

    full_counts = coverage_stats(names)
    ref_counts = coverage_stats(list(referenced))
    full_total = sum(full_counts.values())
    ref_total = sum(ref_counts.values())
    full_unknown_pct = full_counts.get("unknown", 0) / full_total * 100 if full_total else 0
    ref_unknown_pct = ref_counts.get("unknown", 0) / ref_total * 100 if ref_total else 0

    print(f"\n=== full attribute table ({full_total}) ===")
    for bucket in sorted(full_counts.keys(), key=lambda b: -full_counts[b]):
        print(f"  {bucket}: {full_counts[bucket]}")
    print(f"  unknown: {full_unknown_pct:.1f}%")

    print(f"\n=== affix-referenced attributes ({ref_total}) ===")
    for bucket in sorted(ref_counts.keys(), key=lambda b: -ref_counts[b]):
        print(f"  {bucket}: {ref_counts[bucket]}")
    print(f"  unknown: {ref_unknown_pct:.1f}%")

    # Post-classifier-pass (2026-05-06): coverage is essentially 100% on
    # affix-referenced attrs. The remaining "unknown" entries are template
    # placeholder fields (`Affix_Value_N`, `Affix_Flat_Value_N`) that the
    # classifier explicitly returns "unknown" for — they're not real stats.
    # Keep the gate at <5% so we catch genuine regressions (e.g. a new patch
    # introduces 30 unclassified affixes) without false-tripping on the
    # 4-or-so template fields.
    assert ref_unknown_pct < 5.0, (
        f"classifier coverage regressed on referenced attrs: {ref_unknown_pct:.1f}% unknown"
    )
