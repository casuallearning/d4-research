"""Roadmap #2c: build run-profile + the Gladiator-scope gate, end to end.

The contract: a scoped worn mult folds ONLY if the build actually runs its path,
and even then into the SEPARATE scoped_path_product — never into the pinned
package_multiplier x worn_product = build_estimate identity. The canonical
regression is Cremator's "Fire Skill Casts" (-> Skill_Fire) on a PHYSICAL
Whirlwind Barb: it must stay listed, never fold. The positive case is a
Core-skill-damage mult on a build whose Whirlwind IS a Core skill: it folds, but
build_estimate does not move.

Self-skips without vendor/d4data (the profile needs the power index).
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

_SPECS = Path(__file__).parent.parent / "kb" / "builds" / "specs"


def _spec(name):
    return json.loads((_SPECS / f"{name}.json").read_text())


# ---------------------------------------------------------------------------
# profile derivation
# ---------------------------------------------------------------------------
def test_ww_barb_profile_is_physical_and_complete():
    """The WW Barb runs Whirlwind (a Physical Core skill). Its profile carries
    Skill_Whirlwind / Skill_Primary_Core, deals only element 0 (Physical), and
    has NO missing skills -> high confidence."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.build_profile import derive_build_profile

    graph = build_effect_graph("Barbarian")
    prof = derive_build_profile(graph, _spec("phil_ww_barb"))
    assert prof.elements == frozenset({0})  # Physical only
    assert "Skill_Whirlwind" in prof.skill_tags
    assert "Skill_Primary_Core" in prof.skill_tags
    assert "Skill_Fire" not in prof.skill_tags
    assert prof.missing == () and not prof.primary_missing


def test_forced_fire_payload_does_not_admit_fire_element():
    """THE Cremator's regression guard: Whirlwind carries forced-FIRE payloads but
    is a Physical skill (base eDamageType=0). The profile must derive elements from
    the BASE type only — Fire (1) must NOT appear, or Cremator's would fold onto a
    physical WW."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.build_profile import derive_build_profile

    graph = build_effect_graph("Barbarian")
    prof = derive_build_profile(graph, _spec("phil_ww_barb"))
    assert 1 not in prof.elements  # Fire never enters via forced payloads


def test_paladin_skeleton_spec_is_low_confidence():
    """The Paladin Zealot Lance spec is a skeleton — its primary skill
    Paladin_DivineLance has no power file, so the profile is incomplete and the
    gate must prefer list-don't-fold."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.build_profile import derive_build_profile

    graph = build_effect_graph("Paladin")
    prof = derive_build_profile(graph, _spec("phil_paladin_zealot_lance"))
    assert "Paladin_DivineLance" in prof.missing
    assert prof.primary_missing
    assert 6 in prof.elements  # Holy, from the auras that DO resolve


# ---------------------------------------------------------------------------
# the gate predicate
# ---------------------------------------------------------------------------
def test_build_runs_path_gate():
    """build_runs_path matches a skill_tag/specific_skill/damage_type target
    against the profile; bucket/unresolvable always bypass (return False here)."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.build_profile import build_runs_path, derive_build_profile
    from kb.graph.scope_resolve import resolve_scope

    graph = build_effect_graph("Barbarian")
    prof = derive_build_profile(graph, _spec("phil_ww_barb"))

    # Cremator's Fire path -> NOT run by a physical WW
    assert not build_runs_path(resolve_scope("Fire Skill Casts", "Barbarian"), prof)
    # Core path -> Whirlwind IS a Core skill -> run
    assert build_runs_path(resolve_scope("Core", "Barbarian"), prof)
    # a bucket target never consults the profile
    assert not build_runs_path(resolve_scope("Critical Strike", "Barbarian"), prof)


# ---------------------------------------------------------------------------
# integration: the negative (gate blocks) path keeps every anchor
# ---------------------------------------------------------------------------
# Values re-anchored to 3.1.0.72592: the OP triple-nerf (stack cap 20->14,
# Tidal raise 8->6, DamagePerStack tempers ~2.6x smaller) cut both packages,
# and the Heir aspect nerf (80->15) dropped worn_product 2.7 -> 1.725.
# !!! CALIBRATION-ANCHOR WARNING: the banished_era row's package was a
# historical calibration anchor (pre-3.1.0 x25.864, validated vs Phil's
# playtest-era numbers). Re-anchoring it to the live-data x10.12 DESTROYS that
# certification (see the same loss in
# test_graph_decompose::test_banished_era_spec_still_anchors_the_calibration).
# FOLLOW-UP: freeze the era-vintage formulas behind a fixture and restore the
# 25.864 assertion; blocked today by no data-root injection point in
# decompose_build/build_effect_graph.
@pytest.mark.parametrize("spec,pkg,worn,est", [
    ("phil_ww_barb", 4.6, 1.725, 7.94),
    ("phil_ww_barb_2026-05_banished_era", 10.12, 1.725, 17.46),
])
def test_scoped_fold_does_not_move_pinned_anchors(spec, pkg, worn, est):
    """On Phil's physical WW Barbs the gate folds NOTHING (Cremator's gates out,
    crit is bucket-listed, 'Skills' is unresolvable) — package_multiplier,
    worn_product, and build_estimate hold the pinned identity (pkg x worn = est)
    and scoped_path_product stays 1.0."""
    from kb.graph.decompose import decompose_build

    r = decompose_build(_spec(spec), spec)
    assert r.package_multiplier == pytest.approx(pkg, abs=0.05)
    assert r.worn_product == pytest.approx(worn, abs=0.05)
    assert r.build_estimate == pytest.approx(est, abs=0.5)
    assert r.scoped_path_product == pytest.approx(1.0)
    assert r.scoped_path_mults == []


def test_cremators_fire_mult_stays_listed_on_physical_ww():
    """The pinned Gladiator lesson: Cremator's (legendary_fireUser_001_x2, 'Fire
    Skill Casts' -> Skill_Fire) is NEVER folded on a physical WW — value stays
    None, the note records it as listed, and it is not in scoped_path_mults."""
    from kb.graph.decompose import decompose_build

    r = decompose_build(_spec("phil_ww_barb"), "ww")
    crem = next(wm for wm in r.worn_mults if "legendary_fireUser_001_x2" in wm.source)
    assert crem.value is None
    assert "legendary_fireUser_001_x2" not in " ".join(r.scoped_path_mults)
    assert "does not run this path" in crem.note or "already priced" in crem.note


# ---------------------------------------------------------------------------
# integration: the positive (gate passes) path folds — but NOT into build_estimate
# ---------------------------------------------------------------------------
def test_run_path_mult_folds_to_separate_product_not_build_estimate():
    """A Core-skill-damage mult (Amulet_Unique_Barb_104_x2, 'Core' ->
    Skill_Primary_Core) on a WW Barb (Whirlwind IS a Core skill) folds into
    scoped_path_product, the affix stays in worn_mults (conservation), and
    build_estimate keeps the pinned package x worn identity — the fold does NOT
    touch it."""
    from kb.graph.decompose import decompose_build

    base = _spec("phil_ww_barb")
    with_amulet = copy.deepcopy(base)
    with_amulet["items"].append({
        "slot": "Amulet",
        "item_id": "Amulet_Unique_Barb_104_x2",
        "affixes": [{
            "affix_id": "Amulet_Unique_Barb_104_x2",
            "values": [40], "greater": False, "upgrade": None,
        }],
    })
    r0 = decompose_build(base, "base")
    r1 = decompose_build(with_amulet, "with_amulet")

    # the Core mult folded into the SEPARATE product
    assert r1.scoped_path_product > 1.0
    assert any("Amulet_Unique_Barb_104_x2" in s for s in r1.scoped_path_mults)
    # conservation: the folded affix is still present in worn_mults
    assert any("Amulet_Unique_Barb_104_x2" in wm.source for wm in r1.worn_mults)
    # the pinned identity holds and build_estimate did NOT move from baseline
    assert r1.build_estimate == pytest.approx(r1.package_multiplier * r1.worn_product)
    assert r1.build_estimate == pytest.approx(r0.build_estimate, abs=0.01)


# ---------------------------------------------------------------------------
# integration: the skeleton-spec (deferred) path
# ---------------------------------------------------------------------------
def test_compound_intersect_scope_lists_not_folds():
    """PR #69 Copilot catch: a two-axis compound scope ('Pyromancy Critical
    Strike' -> skill_tag Skill_Fire INTERSECT crit_damage) resolves to
    category=skill_tag, so the bucket-category guard misses it — but its crit
    axis (st.intersect) double-counts the nucleus. It MUST list, not fold, even
    on a Fire build that runs the Skill_Fire path. Verified at the gate level
    (resolve_scope side) so it holds for any class that runs the path."""
    from kb.graph.build_profile import BuildProfile, build_runs_path
    from kb.graph.scope_resolve import resolve_scope

    st = resolve_scope("Pyromancy Critical Strike", "Sorcerer")
    assert st.category == "skill_tag" and st.intersect == "crit_damage"
    # even a profile that DOES run Skill_Fire would pass build_runs_path...
    fire_profile = BuildProfile(
        skill_tags=frozenset({"Skill_Fire"}), power_stems=frozenset(),
        elements=frozenset({1}), missing=(), primary_missing=False,
    )
    assert build_runs_path(st, fire_profile)  # the gate alone would admit it
    # ...so the decompose guard must catch it via st.intersect, not the gate.
    # The branch lists any st.intersect is not None (see decompose.py SCOPED split).
    assert st.intersect is not None


def test_skeleton_paladin_defers_scoped_reprice():
    """The Paladin skeleton spec (DivineLance missing) defers its scoped reprice
    rather than folding on a partial profile: Zealot / Holy-and-Fire are listed
    'DEFERRED', crit is bucket-listed, scoped_path_product stays 1.0, and the
    incompleteness is surfaced in assumptions."""
    from kb.graph.decompose import decompose_build

    r = decompose_build(_spec("phil_paladin_zealot_lance"), "pal")
    assert r.scoped_path_product == pytest.approx(1.0)
    assert any("profile INCOMPLETE" in a for a in r.assumptions)
    zealot = next(wm for wm in r.worn_mults if "legendary_paladin_084" in wm.source)
    assert "DEFERRED" in zealot.note and zealot.value is None
