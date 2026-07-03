"""Phase 1: hybrid retrieval finds entries even when FTS misses."""

from __future__ import annotations

import pytest

from kb.concepts import load_seed
from kb.db import connect
from kb.query import hybrid_search
from kb.writer import add_artifact, add_fact


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_kb.db")
    load_seed(conn)
    # Seed: deliberately phrase fact body so the literal user query won't match by FTS keyword,
    # but vector + concept expansion should land it.
    add_fact(
        conn,
        topic="Royal Emerald socketed in weapon",
        body="Royal Emerald socketed into a weapon raises critical-strike damage by the largest margin for Whirlwind builds.",
    )
    add_artifact(
        conn,
        name="WW Barb endgame",
        kind="build",
        body="Whirlwind Barbarian endgame setup using polearm with Royal Emerald in the weapon socket.",
    )
    add_fact(
        conn,
        topic="Vulnerable damage cap",
        body="Vulnerable enemies take additional damage; the bucket is multiplicative against base.",
    )
    add_fact(
        conn,
        topic="Iron Maiden Schadenfreude hotfix",
        body="LoH Hotfix 2 corrected the Schadenfreude variant of Iron Maiden which was over-scaling.",
    )
    yield conn
    conn.close()


def test_hybrid_finds_paraphrase(db):
    # User query uses 'ww' alias and 'best gem' phrasing the seeded body never uses.
    results = hybrid_search(db, "best gem for ww barb weapon", limit=5)
    titles = [r["topic"] for r in results]
    assert any("Royal Emerald" in t or "WW Barb" in t for t in titles), titles


def test_search_payload_has_no_provenance(db):
    results = hybrid_search(db, "vulnerable", limit=3)
    assert results
    for r in results:
        assert set(r.keys()) == {"type", "id", "topic", "body"}, r


def test_search_respects_table_filter(db):
    results = hybrid_search(db, "Whirlwind", tables=["artifacts"], limit=5)
    assert results
    for r in results:
        assert r["type"] == "artifact"
