"""Phase 2: writeback dedup + supersede + URL whitelist."""

from __future__ import annotations

import pytest

from kb.db import connect
from kb.wiki import is_allowed, pick_source
from kb.writeback import write_web_finding


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_kb.db")
    yield conn
    conn.close()


def test_first_writeback_inserts(db):
    res = write_web_finding(
        db,
        query="how does Sescheron's Fury Colossal damage scale",
        url="https://maxroll.gg/d4/items/sescherons-fury",
        extracted_text="Sescheron's Fury full set increases Colossal damage to 600% multiplicatively when at or above 100 Fury.",
        source_type="maxroll_guide",
        patch_id="loh_1.0",
    )
    assert res["action"] == "inserted"
    assert isinstance(res["fact_id"], int)


def test_duplicate_writeback_skips(db):
    res1 = write_web_finding(
        db,
        query="Sescheron Colossal scaling",
        url="https://maxroll.gg/d4/items/sescherons-fury",
        extracted_text="Sescheron's Fury at or above 100 Fury makes you Colossal, granting 600% multiplicative damage.",
        source_type="maxroll_guide",
        patch_id="loh_1.0",
    )
    assert res1["action"] == "inserted"

    # Same body — should hit the duplicate threshold (cosine == 1.0)
    res2 = write_web_finding(
        db,
        query="Sescheron Colossal damage",
        url="https://maxroll.gg/d4/items/sescherons-fury",
        extracted_text="Sescheron's Fury at or above 100 Fury makes you Colossal, granting 600% multiplicative damage.",
        source_type="maxroll_guide",
        patch_id="loh_1.0",
    )
    assert res2["action"] == "skipped_duplicate"
    assert res2["fact_id"] == res1["fact_id"]


def test_pick_source_routes_correctly():
    assert "blizzard" in pick_source("what changed in the latest patch")
    assert "maxroll" in pick_source("best WW Barb endgame build for LoH")
    assert "icy-veins" in pick_source("paragon skill tree allocation")
    assert "fextralife" in pick_source("Bone Breaker tooltip")


def test_whitelist():
    assert is_allowed("https://maxroll.gg/d4/whatever")
    assert is_allowed("https://www.icy-veins.com/d4/foo")
    assert is_allowed("https://d4.wiki.fextralife.com/Bone+Breaker")
    assert is_allowed("https://news.blizzard.com/topic/diablo-iv")
    assert not is_allowed("https://reddit.com/r/Diablo")
    assert not is_allowed("https://random-blog.example.com/d4")
