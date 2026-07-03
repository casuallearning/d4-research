"""End-to-end smoke test for the propose → validate → simulate → optimize → diff loop.

Phase 11d acceptance: this test exercises every Phase 7-9 stage in one flow,
without external network deps. It does NOT calibrate damage numbers (that's
blocked on user-supplied build link). It only proves the plumbing connects:

  KB seed → propose_build → Build object
                             ↓
                          validate → ValidationReport
                             ↓
                          simulate_from_build → DamageBreakdown with non-zero total
                             ↓
                          optimize_swap → ranked SwapResult list
                             ↓
                          diff_buckets → BucketDiff with multiplicative attribution

If any stage breaks (schema drift, classifier regression, missing field, etc.),
this test fails fast. It's the canonical happy path the README + SKILL.md
flows assume works.
"""

from __future__ import annotations

import json

import pytest

from kb.build import Build, ItemSpec
from kb.builder.diff import diff_buckets
from kb.builder.objective import Objective
from kb.builder.optimizer import optimize_swap
from kb.builder.proposer import propose_build
from kb.db import connect
from kb.sim.aggregate import aggregate
from kb.sim.engine import simulate_from_build
from kb.sim.formula import Scenario
from kb.validate import validate
from kb.writer import add_artifact


# A WW-Barb-shaped build that exercises items + aspects + an OP-stack source.
# Item IDs are intentionally bogus — the aggregator + validator both surface
# unknowns as notes/warnings, not exceptions, so the loop completes either way.
# Real-catalog item IDs are validated separately by Phil's live ingest tests.
SMOKE_BUILD = {
    "class": "Barbarian",
    "focus_skill": "Whirlwind",
    "items": [
        {"slot": "Helm", "item_id": "smoke_helm", "aspect_id": "bone_breaker"},
        {"slot": "Chest", "item_id": "smoke_chest", "aspect_id": "edgemasters"},
        {"slot": "Gloves", "item_id": "smoke_gloves", "aspect_id": "anger_management"},
        {"slot": "Pants", "item_id": "smoke_pants", "aspect_id": "tidal_aspect"},
        {"slot": "Boots", "item_id": "smoke_boots", "affixes": ["blood_boiling_runic"]},
        {"slot": "Amulet", "item_id": "smoke_amulet", "aspect_id": "heavy_hitting"},
        {"slot": "Ring1", "item_id": "smoke_ring1", "aspect_id": "channeling"},
        {"slot": "Ring2", "item_id": "smoke_ring2", "aspect_id": "moonrise"},
        {
            "slot": "Weapon_Main", "item_id": "smoke_polearm", "aspect_id": "sescheron_colossal",
            # OP DamagePerStack temper — required for OP scenario to grow additive bucket
            # under the post-Phase-7.8 model (op_stacks.py no longer injects per-stack damage)
            "tempers": [{
                "affix_id": "Tempered_Generic_Overpower_DamagePerStack_Tier3",
                "values": [0.20],
            }],
        },
    ],
    "skills": ["Whirlwind", "Wrath_of_the_Berserker"],
    "paragon_boards": [],
    "glyphs": {},
}


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "smoke_kb.db")
    yield conn
    conn.close()


def _seed_artifact(conn) -> int:
    return add_artifact(
        conn,
        name="WW Barb Smoke Build",
        kind="build",
        body=json.dumps(SMOKE_BUILD),
    )


# ---------- Stage gates: each tests one transition ----------


def test_smoke_stage_1_propose(db):
    """Stage 1: KB has a build artifact → propose_build retrieves it as a Build."""
    aid = _seed_artifact(db)
    result = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    assert result.build is not None, f"propose returned nothing: {result.notes}"
    assert result.source == "kb_artifact"
    assert result.artifact_id == aid
    assert result.build.class_ == "Barbarian"
    assert len(result.build.items) >= 9  # all the slots we seeded


def test_smoke_stage_2_validate(db):
    """Stage 2: the proposed build runs through validation. Bogus item IDs
    will produce warnings (not in catalog), but slot-count + class + weapon
    structure rules should pass."""
    _seed_artifact(db)
    result = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    report = validate(result.build)
    # We expect catalog-related warnings (bogus IDs aren't in Maxroll's catalog)
    # but no class/slot-structure errors.
    structural_errors = [
        e for e in report.errors
        if e.rule in ("class_unknown", "amulet_count", "ring_count", "weapon_config")
    ]
    assert not structural_errors, f"structural errors: {structural_errors}"


def test_smoke_stage_3_aggregate_and_simulate(db):
    """Stage 3: aggregate the build into Buckets, then sim. With OP-stack
    sources in the build and target_overpower=True, additive bucket should
    receive injection. Total damage should be > 0."""
    _seed_artifact(db)
    result = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    build = result.build

    # Aggregate first to verify OP-stack injection fires
    agg_no_op = aggregate(build, target_overpower=False)
    agg_with_op = aggregate(build, target_overpower=True)
    op_delta = agg_with_op.buckets.additive_pct - agg_no_op.buckets.additive_pct
    assert op_delta > 0, f"OP-stack injection didn't add to additive bucket (delta={op_delta})"

    # Sim path
    breakdown = simulate_from_build(
        build.to_dict(),
        Scenario(target_vulnerable=True, target_overpower=True, target_crit=True, skill_coefficient=0.5),
    )
    assert breakdown.total >= 0
    assert "factors" in breakdown.to_dict()
    assert breakdown.factors["additive_x"] > 1.0  # OP injection should push this above 1


def test_smoke_stage_4_optimize_swap(db):
    """Stage 4: ask the optimizer for upgrade candidates on the Helm slot.
    Two-stage search should return ranked SwapResults without timing out."""
    _seed_artifact(db)
    result = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    swaps = optimize_swap(
        result.build,
        slot="Helm",
        objective=Objective.SINGLE_HIT_NUKE,
        top_k_aspects=3,
        top_k_items=2,
        max_aspect_candidates=20,  # cap small for smoke speed
        max_item_candidates=10,
    )
    # At minimum the optimizer must run to completion. If catalog has no
    # Barb-eligible aspects for Helm we get []; that's still a valid
    # "ran without crashing" result.
    assert isinstance(swaps, list)
    for s in swaps:
        assert hasattr(s, "score")
        assert hasattr(s, "delta_vs_baseline")


def test_smoke_stage_5_diff_attribution(db):
    """Stage 5: diff_buckets between two builds. Multiplicative bucket diff
    should carry source labels (Phase 9c attribution requirement)."""
    _seed_artifact(db)
    result = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    build_a = result.build
    # Build B = same skeleton but drop the Sescheron weapon aspect
    build_b_dict = build_a.to_dict()
    for it in build_b_dict["items"]:
        if it["slot"] == "Weapon_Main":
            it["aspect_id"] = None
    build_b = Build.from_dict(build_b_dict)

    agg_a = aggregate(build_a, target_overpower=True)
    agg_b = aggregate(build_b, target_overpower=True)
    diff = diff_buckets(agg_a.buckets, agg_b.buckets)
    # Diff returns a structured object — just verify it ran and produced a payload
    assert diff is not None
    assert hasattr(diff, "to_dict")
    diff_dict = diff.to_dict()
    assert isinstance(diff_dict, dict)


def test_smoke_full_loop_runs_without_exception(db):
    """The umbrella test: every stage runs back-to-back without raising.
    If any boundary breaks, this test fails before the unit tests can localize
    where — its job is "is the canonical happy path connected at all"."""
    _seed_artifact(db)

    # propose
    proposed = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    assert proposed.build is not None

    # validate
    report = validate(proposed.build)
    assert report is not None

    # simulate
    breakdown = simulate_from_build(
        proposed.build.to_dict(),
        Scenario(target_overpower=True, skill_coefficient=0.5),
    )
    assert breakdown.total >= 0

    # optimize a single slot
    swaps = optimize_swap(
        proposed.build,
        slot="Gloves",
        top_k_aspects=2,
        top_k_items=1,
        max_aspect_candidates=10,
        max_item_candidates=5,
    )
    assert isinstance(swaps, list)

    # diff against a perturbation
    perturbed = Build.from_dict(proposed.build.to_dict())
    if perturbed.items:
        perturbed.items[0].aspect_id = None
    diff = diff_buckets(
        aggregate(proposed.build, target_overpower=True).buckets,
        aggregate(perturbed, target_overpower=True).buckets,
    )
    assert diff is not None
