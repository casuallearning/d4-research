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

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

_FX = json.loads(
    (Path(__file__).parent / "data" / "meta_build_validation.json").read_text()
)
_CLASSES = _FX["classes"]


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

    # baseline post work-list #1 (named-[x] scorer pricing): 16 scored / 10
    # remainder. A further rise in scored / fall in remainder = #1b/#1c/#3 landed.
    assert tally["scored"] <= 16, f"scored count rose to {tally['scored']} — progress, re-baseline"
    assert tally["remainder"] >= 10, f"remainder fell to {tally['remainder']} — progress, re-baseline"
    verdicts = [r["verdict"] for r in _CLASSES]
    assert verdicts.count("blind") >= 1, "Rogue no longer blind — progress, re-baseline"
    # exactly 1 'agree' today (Sorcerer) — and note 'agree' means all CHECKABLE
    # carries scored; Sorcerer's other 3 carries are 'unresolved' (excluded from
    # the verdict), so 'agree' here is "reproduces its checkable carry", NOT full
    # meta reproduction. A further agree = #1b/#1c/#3 progress -> re-baseline.
    assert verdicts.count("agree") <= 1, "another class fully reproduces — progress, re-baseline"
