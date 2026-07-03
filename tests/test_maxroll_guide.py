"""Phase 10a tests: Maxroll guide → planner-URL extraction + artifact body shape."""

from __future__ import annotations

import json

from kb.scrape.maxroll_guide import (
    GuidePlannerLink,
    artifact_name_for,
    build_artifact_body,
    discover_h1_title,
    extract_planner_urls,
)


# Synthetic Maxroll guide HTML — modeled after the live spike.
SAMPLE_GUIDE_HTML = """
<html>
  <body>
    <h1>Whirlwind Barbarian Endgame Build Guide</h1>
    <nav>
      <a href="/d4/planner/builds">Community Builds</a>
    </nav>
    <section>
      <h2>Skills</h2>
      <a href="https://maxroll.gg/d4/planner/w62gqj0v#1">Starter Variant</a>
      <a href="https://maxroll.gg/d4/planner/w62gqj0v#2">Ancestral Variant</a>
      <a href="https://maxroll.gg/d4/planner/w62gqj0v#3">Mythic Variant</a>
    </section>
    <section>
      <h2>Speedfarm</h2>
      <a href="/d4/planner/abc12345">Speedfarm Variant</a>
    </section>
    <footer>
      <a href="https://maxroll.gg/d4/planner/w62gqj0v#1">Starter Variant (footer)</a>
    </footer>
  </body>
</html>
"""


def test_extract_planner_urls_finds_all_unique_variants():
    links = extract_planner_urls(SAMPLE_GUIDE_HTML)
    # 3 variants of w62gqj0v (#1, #2, #3) + 1 abc12345 (no variant) = 4 unique
    assert len(links) == 4
    ids = sorted({l.planner_id for l in links})
    assert ids == ["abc12345", "w62gqj0v"]


def test_extract_planner_urls_dedupes_repeated_links():
    # The footer link is a repeat of the #1 link — should dedup
    links = extract_planner_urls(SAMPLE_GUIDE_HTML)
    starter_count = sum(1 for l in links if l.planner_id == "w62gqj0v" and l.variant_index == 1)
    assert starter_count == 1


def test_extract_planner_urls_skips_index_link():
    # `/d4/planner/builds` is the community-builds index, not a build URL
    links = extract_planner_urls(SAMPLE_GUIDE_HTML)
    assert not any(l.planner_id == "builds" for l in links)


def test_extract_planner_urls_makes_absolute_urls():
    links = extract_planner_urls(SAMPLE_GUIDE_HTML)
    for l in links:
        assert l.full_url.startswith("https://maxroll.gg/d4/planner/")


def test_extract_planner_urls_preserves_variant_index():
    links = extract_planner_urls(SAMPLE_GUIDE_HTML)
    by_id = {(l.planner_id, l.variant_index) for l in links}
    assert ("w62gqj0v", 1) in by_id
    assert ("w62gqj0v", 2) in by_id
    assert ("w62gqj0v", 3) in by_id
    assert ("abc12345", None) in by_id


def test_extract_planner_urls_handles_no_planner_links():
    html = "<html><body><h1>A guide with no planner</h1><p>Just text.</p></body></html>"
    assert extract_planner_urls(html) == []


def test_discover_h1_title():
    assert discover_h1_title(SAMPLE_GUIDE_HTML) == "Whirlwind Barbarian Endgame Build Guide"


def test_discover_h1_title_returns_none_when_missing():
    assert discover_h1_title("<html><body><p>no headline</p></body></html>") is None


def test_artifact_name_appends_variant():
    link = GuidePlannerLink(planner_id="w62gqj0v", variant_index=2, full_url="x")
    name = artifact_name_for(guide_title="WW Barbarian Endgame", planner_link=link, fallback="x")
    assert name == "WW Barbarian Endgame (Variant 2)"


def test_artifact_name_no_variant():
    link = GuidePlannerLink(planner_id="abc12345", variant_index=None, full_url="x")
    name = artifact_name_for(guide_title="Speedfarm WW", planner_link=link, fallback="x")
    assert name == "Speedfarm WW"


def test_artifact_name_falls_back_when_no_title():
    link = GuidePlannerLink(planner_id="x", variant_index=1, full_url="x")
    name = artifact_name_for(guide_title=None, planner_link=link, fallback="auto-fallback")
    assert name == "auto-fallback (Variant 1)"


def test_build_artifact_body_is_valid_json():
    link = GuidePlannerLink(
        planner_id="w62gqj0v",
        variant_index=3,
        full_url="https://maxroll.gg/d4/planner/w62gqj0v#3",
    )
    extracted = {
        "main_stat_name": "Strength",
        "stats": {
            "additive_pct": 235.5,
            "crit_damage_pct": 428.0,
        },
        "items": ["Heir of Perdition", "Aspect of Disobedience"],
    }
    body = build_artifact_body(
        guide_url="https://maxroll.gg/d4/build-guides/whirlwind-barbarian-guide",
        guide_title="WW Barbarian Endgame",
        planner_link=link,
        extracted_build=extracted,
    )
    parsed = json.loads(body)
    assert parsed["planner_url"] == "https://maxroll.gg/d4/planner/w62gqj0v#3"
    assert parsed["variant_index"] == 3
    # Dict input takes the flat-spread branch — extracted_build keys merge with
    # provenance fields. Phase-9-proposer-shape only kicks in for PlannerStats.
    assert parsed["stats"]["crit_damage_pct"] == 428.0
    assert parsed["items"][0] == "Heir of Perdition"
