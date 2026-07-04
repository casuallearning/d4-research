"""Tests for the Maxroll planner stats extractor.

Pure-function parser tests use a synthetic body sample. The live extractor is
NOT exercised in CI — set RUN_LIVE_PLANNER=1 to run it manually."""

from __future__ import annotations

import os

import pytest

from kb.planners.maxroll import (
    PlannerExtractionError,
    _is_valid_planner_url,
    parse_stats_text,
    stats_from_panel,
)


# Real shape captured from the earlier spike against
# https://maxroll.gg/d4/planner/vp2yy01r — the stats panel section.
SAMPLE_BODY = """\
... lots of header garbage ...
War Plans
Stats
Penitent
Slashing
Attack Power
8,133
CORE STATS
Level
70
Strength
913
Intelligence
99
Willpower
109
Dexterity
320
RESISTANCES
Toughness
33,758
Armor
8,283
Physical Resistance
3,310
Fire Resistance
610
Lightning Resistance
610
Cold Resistance
610
Poison Resistance
610
Shadow Resistance
610
OFFENSIVE
Base Bludgeoning Weapon Damage
2,817
Base Dual Wielded Weapon Damage
2,304
Base Slashing Weapon Damage
2,536
Weapon Speed
1.00
Attack Speed Bonus
15.0%
Critical Strike Chance
38.4%
Critical Strike Damage
428.0%
Vulnerable Damage
368.5%
All Damage
60.0%
Damage with Core
175.5%
Thorns
2,821
DEFENSIVE
Maximum Life
8,560
UTILITY
Maximum Fury
127
Cooldown Reduction
27.1%
PVP
Damage Reduction
92.0%
Terms of Service
"""


def test_url_validation():
    assert _is_valid_planner_url("https://maxroll.gg/d4/planner/vp2yy01r")
    assert _is_valid_planner_url("https://www.maxroll.gg/d4/planner/abc123_DEF")
    assert _is_valid_planner_url("https://maxroll.gg/d4/planner/abc/")
    assert not _is_valid_planner_url("https://maxroll.gg/d4/build-guides/whirlwind")
    assert not _is_valid_planner_url("https://d4builds.gg/builds/x")
    assert not _is_valid_planner_url("not a url")


def test_parse_stats_text_basic():
    panel = parse_stats_text(SAMPLE_BODY)
    # Spot-check several known labels
    assert panel["Critical Strike Damage"] == "428.0%"
    assert panel["Vulnerable Damage"] == "368.5%"
    assert panel["Critical Strike Chance"] == "38.4%"
    assert panel["Strength"] == "913"
    assert panel["Attack Power"] == "8,133"
    assert panel["Base Bludgeoning Weapon Damage"] == "2,817"
    assert panel["All Damage"] == "60.0%"
    assert panel["Damage with Core"] == "175.5%"
    # Section headers shouldn't appear as labels
    assert "OFFENSIVE" not in panel
    assert "RESISTANCES" not in panel


def test_parse_stats_text_missing_panel_raises():
    with pytest.raises(PlannerExtractionError, match="header not found"):
        parse_stats_text("nothing useful here")


def test_stats_from_panel_maps_correctly():
    panel = parse_stats_text(SAMPLE_BODY)
    s = stats_from_panel(panel)
    assert s.crit_damage_pct == 428.0
    assert s.vulnerable_damage_pct == 368.5
    assert s.crit_chance_pct == 38.4
    assert s.attack_speed_bonus_pct == 15.0
    assert s.main_stat_name == "Strength"
    assert s.main_stat_value == 913
    # Highest "Base ... Weapon Damage" wins
    assert s.base_weapon_damage == 2817
    # Additive bucket sums "Damage with Core" + "All Damage" but NOT crit/vuln/overpower (those go to dedicated fields)
    # 60.0 + 175.5 = 235.5
    assert s.additive_pct == pytest.approx(235.5)
    assert s.attack_power == 8133


def test_stats_dict_matches_simulate_from_stats_shape():
    panel = parse_stats_text(SAMPLE_BODY)
    stats = stats_from_panel(panel).to_stats_dict()
    # All keys the sim consumes should be present
    expected_keys = {
        "base_weapon_damage", "main_stat_value", "additive_pct",
        "multiplicative_globals_pct", "crit_chance_pct", "crit_damage_pct",
        "vulnerable_damage_pct", "overpower_damage_pct", "attack_speed_bonus_pct",
    }
    assert expected_keys.issubset(stats.keys())


def test_extracted_stats_run_through_simulator():
    """End-to-end: parse panel → feed simulate_from_stats → get a damage number."""
    from kb.sim.engine import simulate_from_stats

    panel = parse_stats_text(SAMPLE_BODY)
    stats = stats_from_panel(panel).to_stats_dict()
    out = simulate_from_stats(stats)
    assert out.total > 0


def test_class_from_json_best_effort(monkeypatch):
    """#18: the DOM extractor populates class_name from the JSON API's class
    field so to_build_dict resolves class-aware; ANY fetch failure degrades to
    None (the DOM path stays usable), matching pre-#18 behavior."""
    import kb.planners.maxroll as m

    url = "https://maxroll.gg/d4/planner/vp2yy01r"
    monkeypatch.setattr(m, "fetch_planner_json", lambda pid, **k: {"class": "Paladin"})
    assert m._class_from_json(url) == "Paladin"

    # empty/missing class -> None (never an empty-string class)
    monkeypatch.setattr(m, "fetch_planner_json", lambda pid, **k: {"class": ""})
    assert m._class_from_json(url) is None
    monkeypatch.setattr(m, "fetch_planner_json", lambda pid, **k: {})
    assert m._class_from_json(url) is None

    # JSON-API failure -> None (graceful degrade, DOM path still usable)
    def boom(pid, **k):
        raise m.PlannerExtractionError("bot-blocked")

    monkeypatch.setattr(m, "fetch_planner_json", boom)
    assert m._class_from_json(url) is None

    # non-planner URL (no id) -> None, without touching the network
    assert m._class_from_json("https://example.com/not-a-planner") is None


@pytest.mark.skipif(os.environ.get("RUN_LIVE_PLANNER") != "1", reason="live extractor disabled by default")
def test_live_extract_smoke():
    """Live integration: actually fetch a known planner URL via Playwright."""
    from kb.planners.maxroll import extract_planner_stats

    s = extract_planner_stats("https://maxroll.gg/d4/planner/vp2yy01r")
    assert s.crit_damage_pct > 0
    assert s.base_weapon_damage > 0
