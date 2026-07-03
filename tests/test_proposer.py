"""Tests for kb/builder/proposer.py — Phase 9 retrieve-build-from-KB."""

from __future__ import annotations

import json

import pytest

from kb.builder.proposer import propose_build
from kb.db import connect
from kb.writer import add_artifact


@pytest.fixture
def db(tmp_path):
    conn = connect(tmp_path / "test_kb.db")
    yield conn
    conn.close()


def _build_body(class_name: str, focus_skill: str, items: list[dict]) -> str:
    return json.dumps({
        "class": class_name,
        "focus_skill": focus_skill,
        "items": items,
        "skills": [focus_skill],
        "paragon_boards": [],
        "glyphs": {},
    })


def test_propose_no_artifact_returns_no_match(db):
    res = propose_build(db, "Barbarian", "Whirlwind", "bossing")
    assert res.build is None
    assert res.source == "no_match"
    assert any("no build artifact found" in n for n in res.notes)


def test_propose_returns_meta_artifact_when_present(db):
    body = _build_body("Barbarian", "Whirlwind", [{"slot": "Helm", "item_id": "test_helm"}])
    aid = add_artifact(db, name="WW Barb Endgame", kind="build", body=body)
    res = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    assert res.build is not None
    assert res.source == "kb_artifact"
    assert res.artifact_id == aid
    assert res.build.class_ == "Barbarian"


def test_propose_picks_higher_scoring_match(db):
    body_low = _build_body("Barbarian", "HotA", [{"slot": "Helm", "item_id": "h1"}])
    body_high = _build_body("Barbarian", "Whirlwind", [{"slot": "Helm", "item_id": "h2"}])
    add_artifact(db, name="HotA Barbarian Endgame", kind="build", body=body_low)
    high_id = add_artifact(db, name="Whirlwind Barbarian Endgame", kind="build", body=body_high)
    res = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    assert res.artifact_id == high_id


def test_propose_skips_artifact_with_invalid_json(db):
    add_artifact(db, name="Whirlwind Barbarian", kind="build", body="not valid json {")
    res = propose_build(db, "Barbarian", "Whirlwind", "bossing", prefer_user_baseline=False)
    assert res.build is None
    assert any("not JSON" in n for n in res.notes)
