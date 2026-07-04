"""Reproduce-known-builds validation — the off-season program's progress gauge.

For each class, the known meta build's carry mechanisms are resolved to concrete
d4data SNOs (grounded in the leaderboard + cross-class analysis, adversarially
verified — NOT guides; see tests/data/meta_build_validation.json) and this suite
LOCKS whether the CURRENT model prices each carry. As roadmap #3-7 land, carries
move remainder/absent -> scored and a lock here FAILS — that failure IS the
signal to re-baseline (tracked progress), turning "the model is blind on 6/8
classes" from an assertion into a number.

Baseline progression (each re-baseline = a fix landing, the gauge working):
- 2026-06-16 post roadmap #2: 6/8 BLIND, 2 PARTIAL, 0 agree; 3 scored / 23
  remainder. The named-[x] chains were all unpriced.
- 2026-06-16 post named-[x] SCORER pricing (work-list #1): 1 BLIND (Rogue, its
  carries script-formula/absent), 6 PARTIAL, 1 AGREE (Sorcerer); 16 scored / 10
  remainder. The 13 scope-matched desc-xmult carries now surface as priced
  scope-nuclei (ranked below the OP/Resolve count-artifact — magnitude ranking is
  roadmap #5). The 10 remaining remainder = 3 set-tier (#1b) + 6 scope-recovery
  (#1c) + the Banished charm (bucket-scoped, decompose-priced).
Self-skips without vendor/d4data.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

# The carry-status locks (below) recompute nuclei from the real graph -> need
# vendor/d4data. The clear-time layer (bottom of the file) is pure fixture data
# (hand-fed profiles + peak scores), so it is CI-runnable WITHOUT d4data -- hence
# a per-test gate here rather than the old module-level pytestmark.
_needs_d4data = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

_FX = json.loads(
    (Path(__file__).parent / "data" / "meta_build_validation.json").read_text()
)
_CLASSES = _FX["classes"]


@_needs_d4data
@pytest.mark.parametrize("rec", _CLASSES, ids=lambda r: r["class_name"])
def test_carry_status_baseline_locked(rec):
    """Each carry's CURRENT pipeline status (scored/remainder/absent) is locked.
    A drift means a roadmap fix moved a carry — re-baseline the fixture WITH the
    diff (it's progress), don't patch the test."""
    from kb.graph.meta_validation import carry_status

    cls = rec["class_name"]
    for cs in rec["carry_signature"]:
        if cs["status"] == "unresolved":
            assert cs["sno"] is None, f"{cls}: 'unresolved' carry should have no SNO"
            continue
        live = carry_status(cls, cs["sno"])
        assert live == cs["status"], (
            f"{cls} carry {cs['sno']!r} ({cs['mechanism'][:40]}): "
            f"status {live} != baseline {cs['status']} — a roadmap fix likely "
            f"moved it; re-baseline tests/data/meta_build_validation.json"
        )


@_needs_d4data
@pytest.mark.parametrize("rec", _CLASSES, ids=lambda r: r["class_name"])
def test_verdict_matches_recomputed(rec):
    """The per-class reproduction verdict (blind/partial/agree) is the live
    classification of its carry statuses — the headline number per class."""
    from kb.graph.meta_validation import carry_status, classify_verdict

    cls = rec["class_name"]
    statuses = [
        carry_status(cls, cs["sno"])
        for cs in rec["carry_signature"]
        if cs["status"] != "unresolved"
    ]
    assert classify_verdict(statuses) == rec["verdict"]


@_needs_d4data
def test_resolved_carry_snos_are_real_not_hallucinated():
    """Grounding lock: every carry with a non-null SNO and a non-absent status
    must ACTUALLY exist in a catalog the model reads (damage mults / set tiers /
    powers / affixes). Catches a hallucinated or patch-rotted SNO sneaking into
    the fixture — the project's #1 risk."""
    from kb.graph.descshapes import scan_affixes, scan_damage_mults, scan_set_tier_mults
    from kb.graph.d4data import CLASS_INDEX
    from kb.graph.powers import build_power_nodes
    from kb.graph.tempers import is_temper

    known = set(scan_damage_mults()) | set(scan_set_tier_mults()) | set(scan_affixes())
    for cls in CLASS_INDEX:
        for pref in (f"{cls}_", f"X1_{cls}_", f"X2_{cls}_"):
            known |= {n.name for n in build_power_nodes(pref)[0]}

    # 'absent' carries are by definition NOT in the model's parsed catalogs (the
    # whole point — the model is blind to them), so they're grounded against the
    # raw maxroll ingestion catalog instead: a real game SNO appears in its text,
    # a hallucination does not (verified: TOTALLY_FAKE_SNO_12345 is absent).
    from kb.sync_maxroll import DATA_PATH

    catalog_text = DATA_PATH.read_text() if DATA_PATH.exists() else ""

    missing = []
    for rec in _CLASSES:
        for cs in rec["carry_signature"]:
            sno = cs["sno"]
            if not sno:
                continue
            if cs["status"] in ("scored", "remainder"):
                # tempers are real model inputs (Tempered_ prefix) but aren't in a
                # standalone catalog — accept them by prefix
                if sno not in known and not is_temper(sno):
                    missing.append((rec["class_name"], sno, cs["status"]))
            elif cs["status"] == "absent" and catalog_text:
                # ground the blind-to carries against the raw ingestion catalog
                if sno not in known and not is_temper(sno) and sno not in catalog_text:
                    missing.append((rec["class_name"], sno, "absent"))
    assert not missing, f"carry SNOs not found in any model/ingestion catalog: {missing}"


@_needs_d4data
def test_aggregate_blindness_baseline():
    """The headline gauge: the model prices the carry on FEW classes today. Lock
    the aggregate so progress (or regression) is visible at a glance. 'remainder'
    = the named-[x]-chain gap (graph-known, unpriced) — the dominant work-list."""
    from kb.graph.meta_validation import carry_status

    tally = {"scored": 0, "remainder": 0, "absent": 0, "unresolved": 0}
    for rec in _CLASSES:
        for cs in rec["carry_signature"]:
            if cs["status"] == "unresolved":
                tally["unresolved"] += 1
            else:
                tally[carry_status(rec["class_name"], cs["sno"])] += 1

    # baseline post loop-2 #17 (scorer set-tier gate consumption): 17 scored / 9
    # remainder. #17 moved the one in-graph scoped set-tier carry (Barb05_01,
    # Ancient-skill capstone) remainder -> scored; the other tracked set-tier
    # carries stay remainder (scope=None or unresolvable). A further rise in
    # scored / fall in remainder = #1c/#3 landed.
    assert tally["scored"] <= 17, f"scored count rose to {tally['scored']} — progress, re-baseline"
    assert tally["remainder"] >= 9, f"remainder fell to {tally['remainder']} — progress, re-baseline"
    verdicts = [r["verdict"] for r in _CLASSES]
    assert verdicts.count("blind") >= 1, "Rogue no longer blind — progress, re-baseline"
    # exactly 1 'agree' today (Sorcerer) — and note 'agree' means all CHECKABLE
    # carries scored; Sorcerer's other 3 carries are 'unresolved' (excluded from
    # the verdict), so 'agree' here is "reproduces its checkable carry", NOT full
    # meta reproduction. A further agree = #1b/#1c/#3 progress -> re-baseline.
    assert verdicts.count("agree") <= 1, "another class fully reproduces — progress, re-baseline"


# ==========================================================================
# CLEAR-TIME LAYER (loop 2 #16 slices 4-6, design cleartime-design.md §e).
# Pure fixture data (hand-fed profiles + peak scores from the committed ladder
# ground truth) -> CI-runnable WITHOUT vendor/d4data. Locks that the effective_dps
# re-ranker reproduces the KNOWN ladder ORDER (ordinal, never seconds).
# ==========================================================================

_CT = _FX["clear_time_cases"]


def _profile_from_fixture(case: dict):
    """Build a UptimeProfile from a fixture case's `profile` dict. Only the params a
    kind carries are passed (the Profile schema rejects extraneous ones)."""
    from kb.graph.cleartime import Profile, UptimeProfile

    p = case["profile"]
    kind = p["kind"]
    if kind == "sustained":
        prof = Profile(kind="sustained")
    elif kind == "ramp":
        prof = Profile(kind="ramp", t_ramp=p["t_ramp"])
    elif kind == "burst":
        prof = Profile(kind="burst", window=p["window"], cooldown=p["cooldown"])
    elif kind == "conditional":
        prof = Profile(kind="conditional", trigger=p["trigger"], uptime=p["uptime"])
    else:  # pragma: no cover
        raise ValueError(f"unknown fixture profile kind {kind!r}")
    return UptimeProfile(
        profile=prof,
        aoe_shape=p["aoe_shape"],
        movement_resilience=p["movement_resilience"],
        engine_requirement=p["engine_requirement"],
        engine_affix=p["engine_affix"],
        provenance=(f"fixture: {case['name']}",),
    )


def _rerank_fixture():
    from kb.graph.cleartime_proxy import ScoredChain, rerank

    chains = [
        ScoredChain(
            name=c["name"],
            chain_product=c["peak_model_score"],
            profile=_profile_from_fixture(c),
            notes=c["ladder_ground_truth"],
        )
        for c in _CT["cases"]
    ]
    return rerank(chains)


def test_clear_time_proxy_config_matches_calibration():
    """Guard against silent factor drift: the module's calibrated ProxyConfig must
    still match the values the fixture's ordinal assertions were fit against. If a
    coefficient changes, re-run the fit and re-baseline both together."""
    from kb.graph.cleartime_proxy import DEFAULT_CONFIG

    exp = _CT["expected_config"]
    assert DEFAULT_CONFIG.t_clear == exp["t_clear"]
    assert DEFAULT_CONFIG.ramp_floor == exp["ramp_floor"]
    assert DEFAULT_CONFIG.k_cleave == exp["k_cleave"]
    assert DEFAULT_CONFIG.k_screen == exp["k_screen"]
    assert DEFAULT_CONFIG.movement_cliff_floor == exp["movement_cliff_floor"]


@pytest.mark.parametrize("assertion", _CT["assertions"], ids=lambda a: f"case{a['design_case']}_{a['kind']}")
def test_clear_time_ordinal_assertions(assertion):
    """Each §d ordinal assertion: the re-ranked effective_dps order reproduces the
    ladder. is_top = the negative control (Sorc stays #1); ranks_below/ranks_above =
    the peak-vs-clear inversions. A drift means the calibration or a build's profile
    moved -- re-baseline the fixture WITH the reason, don't loosen the assertion."""
    from kb.graph.cleartime_proxy import rank_of

    ranked = _rerank_fixture()
    kind = assertion["kind"]
    build = assertion["build"]
    r = rank_of(ranked, build)
    if kind == "is_top":
        assert r == 1, f"{build}: expected clear-time #1 (negative control), got #{r}"
    elif kind == "ranks_below":
        for other in assertion["others"]:
            assert r > rank_of(ranked, other), (
                f"case {assertion['design_case']}: {build} (#{r}) must rank BELOW "
                f"{other} (#{rank_of(ranked, other)}) — {assertion['desc']}"
            )
    elif kind == "ranks_above":
        for other in assertion["others"]:
            assert r < rank_of(ranked, other), (
                f"case {assertion['design_case']}: {build} (#{r}) must rank ABOVE "
                f"{other} (#{rank_of(ranked, other)}) — {assertion['desc']}"
            )
    else:  # pragma: no cover
        raise ValueError(f"unknown assertion kind {kind!r}")


def test_clear_time_barb_op_is_the_headline_inversion():
    """The load-bearing result: the OP-burst Barb has the HIGHEST peak on the board
    (peak rank #1) yet its effective_dps ranks it well down — the peak-damage crown
    build that the clear-time axis correctly buries (design §d case 2)."""
    ranked = _rerank_fixture()
    barb = next(r for r in ranked if r.name.startswith("Barb OP"))
    assert barb.scored.chain_product == max(r.scored.chain_product for r in ranked)
    assert barb.peak_rank == 1  # highest peak
    assert barb.rank >= 5  # buried by the clear-time proxy
    assert barb.inverted


def test_clear_time_ground_truth_citations_are_pinned():
    """[[derive-from-first-principles-not-sentiment]]: a [ladder] number is
    tier-1 ground truth ONLY when its provenance is pinned. Every case must name a
    (file, line, commit) so the cite is reproducible and never a floating number."""
    for c in _CT["cases"]:
        src = c["ladder_source"]
        assert src["file"] and src["line"] and src["commit"], c["name"]
        assert src["commit"] == "f14f054", (
            f"{c['name']}: ground truth pinned to a commit other than the "
            f"season14 board (f14f054) — verify before re-pinning"
        )
