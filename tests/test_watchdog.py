"""Schema-shape watchdog tests — Phase 10g.

Verifies the watchdog catches the failure modes we've actually seen
(empty stats panel after CSS-modules class changes, blocked Cloudflare
HTML, zero planner URLs because anchors didn't lazy-load) and stays
quiet on healthy extractions.
"""

from __future__ import annotations

from kb.scrape.watchdog import inspect_guide_extraction, inspect_planner_extraction


# --- Healthy shapes (silence expected) ---


def test_planner_clean_shape_no_warnings():
    healthy = {
        "items": [{"slot": "Helm", "item_id": "x"}] * 10,
        "base_weapon_damage": 2817,
        "crit_damage_pct": 428,
        "vulnerable_damage_pct": 368,
        "additive_pct": 175,
        "main_stat_value": 913,
    }
    assert inspect_planner_extraction(healthy) == []


def test_guide_clean_shape_no_warnings():
    links = [object(), object(), object()]  # any non-empty list
    html = "x" * 50000  # plenty of content
    assert inspect_guide_extraction(links, html=html) == []


# --- Failure modes the watchdog must catch ---


def test_planner_null_returns_high_severity():
    out = inspect_planner_extraction(None)
    assert len(out) == 1
    assert out[0]["code"] == "PLANNER_NULL"
    assert out[0]["severity"] == "high"


def test_planner_empty_gear_list_flagged():
    out = inspect_planner_extraction({"items": [], "crit_damage_pct": 200, "vulnerable_damage_pct": 200, "additive_pct": 100})
    codes = [w["code"] for w in out]
    assert "PLANNER_GEAR_COUNT_LOW" in codes


def test_planner_empty_stats_panel_flagged():
    out = inspect_planner_extraction({
        "items": [{"slot": "Helm"}] * 10,
        "crit_damage_pct": 0,
        "vulnerable_damage_pct": 0,
        "additive_pct": 0,
        "base_weapon_damage": 100,
    })
    codes = [w["code"] for w in out]
    assert "PLANNER_STATS_PANEL_EMPTY" in codes


def test_planner_weapon_damage_missing_flagged():
    out = inspect_planner_extraction({
        "items": [{"slot": "Weapon_Main"}] * 10,
        "crit_damage_pct": 200,
        "vulnerable_damage_pct": 200,
        "additive_pct": 100,
        "base_weapon_damage": 0,
    })
    codes = [w["code"] for w in out]
    assert "PLANNER_WEAPON_DAMAGE_MISSING" in codes


def test_planner_implausible_stat_value_flagged():
    out = inspect_planner_extraction({
        "items": [{"slot": "Helm"}] * 10,
        "crit_damage_pct": 50000,  # someone parsed 500.00 as 50000
        "vulnerable_damage_pct": 200,
        "additive_pct": 100,
        "base_weapon_damage": 100,
    })
    codes = [w["code"] for w in out]
    assert "PLANNER_STAT_OUT_OF_RANGE" in codes


def test_guide_no_planner_urls_flagged():
    out = inspect_guide_extraction([], html="x" * 50000)
    codes = [w["code"] for w in out]
    assert "GUIDE_NO_PLANNER_URLS" in codes


def test_guide_truncated_html_flagged():
    out = inspect_guide_extraction([object()], html="hi")
    codes = [w["code"] for w in out]
    assert "GUIDE_HTML_TRUNCATED" in codes


# --- Dataclass support ---


def test_planner_inspection_handles_dataclass():
    """PlannerStats is a dataclass — watchdog must handle that without TypeError."""
    from dataclasses import dataclass

    @dataclass
    class FakeStats:
        items: list
        base_weapon_damage: float
        crit_damage_pct: float
        vulnerable_damage_pct: float
        additive_pct: float

    healthy = FakeStats(
        items=[{"slot": "Helm"}] * 10,
        base_weapon_damage=2817,
        crit_damage_pct=428,
        vulnerable_damage_pct=368,
        additive_pct=175,
    )
    assert inspect_planner_extraction(healthy) == []
