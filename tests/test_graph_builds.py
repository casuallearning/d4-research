"""Build reports — synthesis artifact discipline (self-skips without d4data)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

CLASSES = ("Barbarian", "Sorcerer", "Necromancer", "Druid", "Rogue",
           "Paladin", "Warlock", "Spiritborn")


@pytest.fixture(scope="module")
def barb_doc():
    from kb.graph.builds import render_builds

    return render_builds("Barbarian")


def test_all_committed_reports_match_renderer():
    from kb.graph.builds import render_builds

    for cls in CLASSES:
        committed = Path(__file__).parent.parent / f"docs/effect-graph/builds/{cls.lower()}.md"
        assert committed.exists(), f"missing build report for {cls}"
        assert committed.read_text() == render_builds(cls), f"{cls} drifted"


def test_asymmetry_resolved_no_empty_chassis(barb_doc):
    """The structural-vs-magnitude asymmetry RESOLVED via DataAttributes
    (2026-06-11): no family builds an empty chassis, so the headline and the
    tooltip checklist item are gone — and Resolve sections now carry scored
    payoffs."""
    assert "Structural-vs-magnitude asymmetry" not in barb_doc
    assert "HIGHEST LEVERAGE" not in barb_doc
    assert "Resolve nucleus" in barb_doc
    assert "DamageWhenSpendingResolve" in barb_doc


def test_barb_anchor_comparison_present(barb_doc):
    assert "Phil's WW Barb (calibrated)" in barb_doc
    assert "×51.3" in barb_doc
    assert re.search(r"ratio \d+\.\d\d", barb_doc)  # live-computed, not pinned


def test_engine_scenarios_for_charm_builds(barb_doc):
    assert "engine-sustained at 210" in barb_doc
    assert "engine-sustained at 100" in barb_doc
    # the cliff is visible in the doc itself
    fed = re.search(r"engine-sustained at 210.*?\*\*×([\d.]+)\*\*", barb_doc, re.S)
    starved = re.search(r"engine-sustained at 100.*?\*\*×([\d.]+)\*\*", barb_doc, re.S)
    assert fed and starved
    assert float(fed.group(1)) > float(starved.group(1))


def test_claims_discipline_and_exclusions(barb_doc):
    for word in ("verified", "confirmed", "proven", "guaranteed"):
        assert not re.search(rf"\b{word}\b", barb_doc, re.IGNORECASE)
    assert "listed, never scored" in barb_doc
    assert "Assumptions:" in barb_doc
