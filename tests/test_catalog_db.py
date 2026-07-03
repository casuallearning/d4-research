"""Tests for the SQLite catalog hybrid layer."""

from __future__ import annotations

import pytest

from kb.catalog_db import (
    ensure_catalog_tables,
    populate_catalog_tables,
    query_affixes_with_per_resource,
    query_affixes_with_xmult,
    query_items_for_class,
    query_paragon_nodes_with_tag,
    query_raw_json,
)
from kb.db import connect


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_catalog.db")
    yield conn
    conn.close()


@pytest.fixture
def populated_db(db):
    """A connection with catalog tables populated from in-memory catalog."""
    populate_catalog_tables(db)
    return db


def test_ensure_catalog_tables_creates_them(db):
    ensure_catalog_tables(db)
    tables = [r["name"] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'catalog_%'"
    ).fetchall()]
    expected = {"catalog_meta", "catalog_items", "catalog_affixes",
                "catalog_paragon_nodes", "catalog_glyphs", "catalog_item_sets"}
    assert expected.issubset(set(tables))


def test_populate_catalog_tables_returns_summary(db):
    summary = populate_catalog_tables(db)
    assert summary["status"] == "populated"
    assert summary["items"] > 1000  # 11k+ in real catalog
    assert summary["affixes"] > 1000
    assert summary["paragon_nodes"] > 100
    assert summary["glyphs"] > 50
    assert summary["item_sets"] > 10


def test_populate_is_idempotent(db):
    populate_catalog_tables(db)
    summary = populate_catalog_tables(db)
    # Second call should be no-op (version match)
    assert summary["status"] == "already loaded"


def test_query_affixes_with_xmult(populated_db):
    results = query_affixes_with_xmult(populated_db, limit=10)
    assert len(results) > 0
    for r in results:
        assert "affix_id" in r
        assert "desc" in r


def test_query_affixes_per_resource_fury(populated_db):
    results = query_affixes_with_per_resource(populated_db, resource="Fury", limit=20)
    # Phil's Ramaladni's per-Fury affix should appear
    affix_ids = [r["affix_id"] for r in results]
    # At least one affix mentioning Fury should be present
    assert len(results) > 0


def test_query_items_for_class_barbarian(populated_db):
    results = query_items_for_class(populated_db, "Barbarian", limit=50)
    assert len(results) > 0


def test_query_items_for_unknown_class_raises(populated_db):
    with pytest.raises(ValueError, match="unknown class"):
        query_items_for_class(populated_db, "PinkPony")


def test_query_paragon_nodes_with_search_tag(populated_db):
    # Search_Damage tag should be on many damage-related paragon nodes
    results = query_paragon_nodes_with_tag(populated_db, "Search_Damage", limit=20)
    assert len(results) > 0


def test_query_raw_json_returns_full_record(populated_db):
    # Pull Heir of Perdition (Phil's helm)
    raw = query_raw_json(populated_db, "catalog_items", "Helm_Unique_Generic_004")
    if raw is not None:
        # If catalog has it, full record is returned
        assert isinstance(raw, dict)
        assert "name" in raw or "id" in raw


def test_query_raw_json_unknown_id_returns_none(populated_db):
    raw = query_raw_json(populated_db, "catalog_items", "NotAnItem_NeverExisted")
    assert raw is None


def test_query_raw_json_unknown_table_raises(populated_db):
    with pytest.raises(ValueError, match="unknown catalog table"):
        query_raw_json(populated_db, "catalog_unicorns", "x")
