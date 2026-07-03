"""Phase 0 round-trip: schema bootstraps, writer inserts, embedding lands in vec_*."""

from __future__ import annotations

from pathlib import Path

import pytest

from kb.concepts import expand, load_seed
from kb.db import connect
from kb.sources import add_source
from kb.writer import add_artifact, add_fact, update_fact_body, upsert_build_artifact


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_kb.db")
    yield conn
    conn.close()


def test_schema_bootstrap(db):
    row = db.execute("SELECT version FROM schema_meta").fetchone()
    assert row["version"] == 1


def test_add_fact_round_trip(db):
    fid = add_fact(db, topic="Whirlwind weapon gem priority", body="Royal Emerald in weapon for crit damage.")
    assert fid >= 1

    fact = db.execute("SELECT * FROM facts WHERE id = ?", (fid,)).fetchone()
    assert fact["topic"] == "Whirlwind weapon gem priority"
    assert fact["confidence"] == "reported"
    assert fact["embedding_version"] == "BAAI/bge-small-en-v1.5"

    vec = db.execute("SELECT id FROM vec_facts WHERE id = ?", (fid,)).fetchone()
    assert vec is not None

    fts = db.execute(
        "SELECT topic FROM facts_fts WHERE facts_fts MATCH 'whirlwind'"
    ).fetchone()
    assert fts is not None


def test_add_artifact_round_trip(db):
    aid = add_artifact(
        db,
        name="WW Barb (Icy-Veins)",
        kind="build",
        body="Whirlwind + Iron Skin + WotB + 3 shouts. Polearm Technique.",
    )
    vec = db.execute("SELECT id FROM vec_artifacts WHERE id = ?", (aid,)).fetchone()
    assert vec is not None


def test_update_fact_re_embeds(db):
    fid = add_fact(db, topic="t", body="initial body")
    update_fact_body(db, fid, "completely different body")
    rows = db.execute("SELECT count(*) AS c FROM vec_facts WHERE id = ?", (fid,)).fetchone()
    assert rows["c"] == 1


def test_concepts_seed_loads(db):
    n = load_seed(db)
    assert n > 50
    row = db.execute("SELECT term FROM concepts WHERE term = 'Whirlwind'").fetchone()
    assert row is not None


def test_expand_query_canonicalizes_aliases(db):
    load_seed(db)
    variants = expand(db, "best gem for ww barb weapon")
    assert any("Whirlwind" in v for v in variants)
    assert any("Barbarian" in v for v in variants)


def test_upsert_build_artifact_inserts_then_updates(db):
    """First upsert inserts; second upsert with same (name, source_id) updates
    the existing row instead of creating a duplicate. Re-running ingest_guide
    on the same Maxroll URL must NOT create unbounded duplicates."""
    src_id = add_source(db, url="http://test/guide", raw_text="raw guide html v1", source_type="maxroll_guide")
    aid1, action1 = upsert_build_artifact(db, name="WW Barb v1", body='{"v": 1}', source_id=src_id)
    assert action1 == "inserted"

    aid2, action2 = upsert_build_artifact(db, name="WW Barb v1", body='{"v": 2}', source_id=src_id)
    assert action2 == "updated"
    assert aid2 == aid1  # same row, body replaced

    rows = db.execute(
        "SELECT id, body FROM artifacts WHERE name = 'WW Barb v1' AND source_id = ?",
        (src_id,),
    ).fetchall()
    assert len(rows) == 1
    assert rows[0]["body"] == '{"v": 2}'


def test_upsert_build_artifact_treats_different_source_as_separate(db):
    """Same name + different source_id = different identity = INSERT both."""
    src_a = add_source(db, url="http://test/a", raw_text="raw a", source_type="maxroll_guide")
    src_b = add_source(db, url="http://test/b", raw_text="raw b", source_type="maxroll_guide")
    aid_a, _ = upsert_build_artifact(db, name="WW Barb", body="a", source_id=src_a)
    aid_b, action_b = upsert_build_artifact(db, name="WW Barb", body="b", source_id=src_b)
    assert action_b == "inserted"
    assert aid_a != aid_b


def test_upsert_build_artifact_re_embeds_on_update(db):
    """The vec_artifacts row must be replaced when body changes — otherwise
    semantic search would still hit the stale embedding."""
    src = add_source(db, url="http://test/x", raw_text="raw x", source_type="maxroll_guide")
    aid, _ = upsert_build_artifact(db, name="X", body="body one", source_id=src)
    upsert_build_artifact(db, name="X", body="body two — completely different content", source_id=src)
    rows = db.execute("SELECT count(*) AS c FROM vec_artifacts WHERE id = ?", (aid,)).fetchone()
    assert rows["c"] == 1  # exactly one vec row, the new one
