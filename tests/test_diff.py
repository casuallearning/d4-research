"""Tests for kb/builder/diff.py — Phase 9 bucket diff with source attribution."""

from __future__ import annotations

from kb.builder.diff import diff_buckets
from kb.sim.formula import Buckets


def test_diff_basic_scalar_buckets():
    a = Buckets(additive_pct=300, crit_damage_pct=200, vulnerable_damage_pct=100)
    b = Buckets(additive_pct=540, crit_damage_pct=428, vulnerable_damage_pct=368)
    d = diff_buckets(a, b)
    assert d.additive_delta_pct == 240
    assert d.crit_damage_delta_pct == 228
    assert d.vulnerable_damage_delta_pct == 268


def test_diff_with_source_labels_attributes_correctly():
    a = Buckets(multiplicative_globals_pct=[(80, "Heir of Perdition"), (60, "Cremator's")])
    b = Buckets(multiplicative_globals_pct=[(80, "Heir of Perdition"), (600, "Sescheron Colossal")])
    d = diff_buckets(a, b)

    sources_with_delta = [e for e in d.multiplicative_per_source if abs(e["delta"]) > 0]
    src_names = [e["source"] for e in sources_with_delta]
    assert "Sescheron Colossal" in src_names
    assert "Cremator's" in src_names

    # Build B's chain should be much bigger because Sescheron is 600%×.
    assert d.multiplicative_chain_b > d.multiplicative_chain_a * 3


def test_diff_handles_bare_floats_backward_compat():
    a = Buckets(multiplicative_globals_pct=[80.0, 60.0])
    b = Buckets(multiplicative_globals_pct=[80.0, 600.0])
    d = diff_buckets(a, b)
    # Bare floats accumulate to "(unattributed)" source bucket.
    assert any(e["source"] == "(unattributed)" for e in d.multiplicative_per_source)
    assert d.multiplicative_chain_b > d.multiplicative_chain_a


def test_diff_per_source_sorted_by_absolute_delta():
    a = Buckets(multiplicative_globals_pct=[(50, "small"), (100, "big")])
    b = Buckets(multiplicative_globals_pct=[(60, "small"), (300, "big")])
    d = diff_buckets(a, b)
    # 'big' has delta 200, 'small' has delta 10 — big should be first
    assert d.multiplicative_per_source[0]["source"] == "big"
    assert d.multiplicative_per_source[1]["source"] == "small"
