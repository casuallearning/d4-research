"""Phase 3: discoveries CRUD + state lifecycle + history trigger + search isolation."""

from __future__ import annotations

import pytest

from kb.db import connect
from kb.discoveries import (
    add_discovery,
    get_discovery,
    list_discoveries,
    update_discovery,
)
from kb.query import hybrid_search
from kb.writer import add_fact


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_kb.db")
    yield conn
    conn.close()


def test_add_get_round_trip(db):
    did = add_discovery(
        db,
        title="Bone Breaker / Decimator paragon node confusion",
        hypothesis="Decimator IS Bone Breaker, possibly renamed in LoH 3.0.0",
        body="Phil's testimony names a paragon legendary node 'Decimator' that grants OP every 12s. "
        "Pre-LoH KB attributed this mechanic to Bone Breaker. Need wiki tooltip lookup.",
        class_="Barbarian",
    )
    row = get_discovery(db, did)
    assert row["title"].startswith("Bone Breaker")
    assert row["state"] == "hypothesis"
    assert row["related_facts"] == []


def test_state_transition_legal(db):
    did = add_discovery(db, title="t", hypothesis="h", body="b")
    update_discovery(db, did, state="tested")
    update_discovery(db, did, state="established")
    assert get_discovery(db, did)["state"] == "established"


def test_state_transition_illegal_raises(db):
    did = add_discovery(db, title="t2", hypothesis="h", body="b")
    with pytest.raises(ValueError, match="illegal transition"):
        update_discovery(db, did, state="established")  # hypothesis → established not allowed


def test_terminal_state_locks(db):
    did = add_discovery(db, title="t3", hypothesis="h", body="b")
    update_discovery(db, did, state="debunked")
    with pytest.raises(ValueError, match="illegal transition"):
        update_discovery(db, did, state="hypothesis")


def test_history_row_written_on_body_update(db):
    did = add_discovery(db, title="t4", hypothesis="h", body="initial body")
    update_discovery(db, did, body="revised body")
    rows = db.execute(
        "SELECT body_before, state_before FROM discoveries_history WHERE discovery_id = ?",
        (did,),
    ).fetchall()
    assert len(rows) == 1
    assert rows[0]["body_before"] == "initial body"
    assert rows[0]["state_before"] == "hypothesis"


def test_list_filters(db):
    add_discovery(db, title="WW Barb finding", hypothesis="h", body="b", class_="Barbarian")
    add_discovery(db, title="Sorc finding", hypothesis="h", body="b", class_="Sorcerer")
    barbs = list_discoveries(db, class_="Barbarian")
    assert len(barbs) == 1
    assert "WW Barb" in barbs[0]["title"]


def test_default_search_excludes_discoveries(db):
    """A discovery whose body matches a query MUST NOT surface in default d4_search."""
    add_fact(db, topic="Cromulent test", body="A regular fact about Whirlwind for sanity.")
    add_discovery(
        db,
        title="My Whirlwind theorycraft",
        hypothesis="hypothesis text",
        body="Whirlwind interaction nobody else has noticed",
    )
    results = hybrid_search(db, "Whirlwind", limit=10)
    types = {r["type"] for r in results}
    assert "discovery" not in types
    # Sanity: the regular fact still surfaces.
    assert "fact" in types
