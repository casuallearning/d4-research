"""Roadmap #1: class-agnostic damage-clause grammar (descshapes phrase widening).

Corpus-DERIVED regression suite. The fixture (tests/data/descshapes_phrase_corpus.json)
was harvested from all 8 classes' real desc shapes (the shapes the old 3-literal
_DMG_PHRASE allow-list dropped). These tests drive the PURE matcher
`_match_damage_clause` directly on the raw desc strings, so they need no Maxroll
catalog — they lock the grammar against the corpus, not against whatever classes
happen to be tested.

SCOPE of #1: matching the damage CLAUSE around a pipe-x bracket and capturing its
SCOPE. Cases whose mult is an escaped `N%[x]` or bare-`%` mark (the bracket-detection
layer) are roadmap #3; multi-bracket chains are #2; per-unit/ramp VALUES are #4.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from kb.graph.descshapes import _XMARK_BRACKET, _match_damage_clause

_FX = json.loads((Path(__file__).parent / "data" / "descshapes_phrase_corpus.json").read_text())


def _detect(desc: str, name: str = "X"):
    """First pipe-x bracket whose surrounding clause is a damage mult, or None."""
    for m in _XMARK_BRACKET.finditer(desc):
        dm = _match_damage_clause(name, desc, m)
        if dm is not None:
            return dm
    return None


def _has_xbracket(desc: str) -> bool:
    return _XMARK_BRACKET.search(desc) is not None


# Mult is an escaped `N%[x]` (not a pipe bracket); the only pipe-x bracket present
# is a ramp ceiling, so #1 correctly does not fire. Bracket-detection = roadmap #3.
_DEFERRED_TO_BRACKET_LAYER = ("Your Bone Skills deal 0.5%[x] increased damage",)

# Two corpus 'negatives' actually contain a legitimate pipe-x damage mult; the
# negative INTENT was a different bracket (a |%+| Attack-Speed bracket / cost
# lines), which is not x-marked, so the matcher never considers it. Excluded from
# the reject set — they are positives-with-decoy.
_NEG_WITH_REAL_MULT = (
    "Increase its Attack Speed by",
    "This Lightning's damage is increased by",
)

_POSITIVES = [
    c
    for c in _FX["regression_corpus"]
    if _has_xbracket(c["desc"]) and not any(s in c["desc"] for s in _DEFERRED_TO_BRACKET_LAYER)
]
_NEGATIVES = [c for c in _FX["negative_cases"] if not any(s in c["desc"] for s in _NEG_WITH_REAL_MULT)]
_ANCHORS = [c for c in _FX["no_regress_anchors"] if _has_xbracket(c["desc"])]


@pytest.mark.parametrize("case", _POSITIVES, ids=lambda c: (c.get("source_id") or c["desc"])[:32])
def test_phrase_grammar_detects(case):
    """Every in-scope phrase shape (interposed element/skill/crit, bonus/additional
    synonym, active/passive/possessive/elided-verb order) is detected as a mult."""
    dm = _detect(case["desc"], case.get("source_id", "X"))
    assert dm is not None, f"missed mult: {case['desc'][:100]}"
    # #1 contract: detection must fire, and ANY scope captured must be correct
    # (no garbage). An interposed qualifier (Fire/Pyromancy/Critical Strike) is
    # in-clause and must be captured; a skill subject referenced far from the
    # bracket may come back None here — its precise resolution is roadmap #2.
    exp = (case.get("expected_scope") or "").strip()
    if dm.scope and exp and exp.lower() != "global":
        got = dm.scope.lower()
        toks = [t for t in re.split(r"\W+", exp) if len(t) > 3 and t.lower() not in ("skill", "skills", "damage", "your", "this")]
        if toks:
            assert any(t.lower() in got for t in toks), f"scope {dm.scope!r} captured none of {toks} (expected {exp!r})"


@pytest.mark.parametrize("case", _NEGATIVES, ids=lambda c: c["desc"][:28])
def test_phrase_grammar_rejects(case):
    """Defensive / echo / additive-gear / non-x brackets must not be collected."""
    assert _detect(case["desc"]) is None, f"over-matched: {case['desc'][:100]}"


@pytest.mark.parametrize("case", _ANCHORS, ids=lambda c: c["desc"][:28])
def test_phrase_grammar_no_regress(case):
    """Canonical shapes the old grammar already handled must keep firing."""
    assert _detect(case["desc"]) is not None, f"anchor broke: {case['desc'][:100]}"
