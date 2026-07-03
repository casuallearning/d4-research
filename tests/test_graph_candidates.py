"""Candidates renderer — claims discipline enforcement (self-skips without d4data)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def spiritborn_doc():
    from kb.graph.candidates import render_candidates

    return render_candidates("Spiritborn")


def test_doc_structure_and_provenance(spiritborn_doc):
    assert spiritborn_doc.startswith("# Spiritborn — nucleus candidates")
    assert "structure-says" in spiritborn_doc
    # every component line carries a provenance tag
    component_lines = [
        line for line in spiritborn_doc.splitlines() if line.startswith("- `")
    ]
    assert component_lines
    assert all("`[" in line for line in component_lines)
    # assumptions ride along verbatim
    assert "scores structure (component counts), not magnitudes" in spiritborn_doc


def test_claims_discipline_no_verification_language(spiritborn_doc):
    for word in ("verified", "confirmed", "proven"):
        assert not re.search(rf"\b{word}\b", spiritborn_doc, re.IGNORECASE)
    # 'provenance' must survive the word-boundary check
    assert "provenance" in spiritborn_doc


def test_checklist_present_with_engine_question(spiritborn_doc):
    assert "## In-game verification checklist" in spiritborn_doc
    assert "- [ ] Resolve: does Spiritborn GENERATE Resolve stacks" in spiritborn_doc
    assert "rolled value vs the formula ceiling" in spiritborn_doc


def test_committed_doc_matches_renderer(spiritborn_doc):
    """The committed artifact must be regenerable — drift means someone edited
    the output instead of the renderer."""
    committed = Path("docs/effect-graph/candidates/spiritborn.md").read_text()
    assert committed == spiritborn_doc


def test_all_eight_committed_docs_match_renderer():
    from kb.graph.candidates import render_candidates

    for cls in ("Barbarian", "Sorcerer", "Necromancer", "Druid", "Rogue",
                "Paladin", "Warlock", "Spiritborn"):
        committed = Path(f"docs/effect-graph/candidates/{cls.lower()}.md")
        assert committed.exists(), f"missing candidates doc for {cls}"
        assert committed.read_text() == render_candidates(cls), f"{cls} drifted"


def test_engine_lists_are_complete_not_capped():
    """PR #21 review: an alphabetical [:8] cap silently dropped the only
    class-native engine candidate. Stated counts must equal listed entries."""
    from kb.graph.candidates import render_candidates

    doc = render_candidates("Barbarian")  # 15 OP engines — would catch any cap
    for section in doc.split("**Engine candidates**")[1:]:
        head, _, rest = section.partition("\n")
        stated = int(head.split(":")[1].strip().split()[0].rstrip("—"))
        listed = 0
        for line in rest.splitlines():
            if line.startswith("- `"):
                listed += 1
            elif listed or line.strip():
                break  # first non-entry content ends the engine list
        assert listed == stated, f"engine list capped: stated {stated}, listed {listed}"


def test_claims_discipline_raises_not_asserts():
    """Must survive python -O — a real raise, exercised against violating input."""
    from kb.graph.candidates import _enforce_claims_discipline

    with pytest.raises(ValueError, match="claims discipline"):
        _enforce_claims_discipline("this build is verified in-game")
    _enforce_claims_discipline("provenance is fine")  # no false positive


def test_source_truncated_formulas_labeled(spiritborn_doc):
    """The vendor dump ships truncated formula strings; readers must see the
    label, not blame the pipeline."""
    assert "[source-truncated]" in spiritborn_doc
