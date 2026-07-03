"""Nucleus scorer v1 — wiring gate + the Resolve discovery gate
(self-skips without d4data)."""

from __future__ import annotations

from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def barb():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Barbarian"))


@pytest.fixture(scope="module")
def spiritborn():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Spiritborn"))


def test_scorer_source_is_unseeded():
    """No nucleus component name OR SNO id may appear in scorer LOGIC (the
    module docstring may discuss the gates; logic may not know any answer)."""
    for module in ("kb/graph/scorer.py", "kb/graph/tempers.py"):
        src = Path(module).read_text()
        logic = src.split('"""', 2)[2]  # strip module docstring only
        for forbidden in ("Tidal", "Banished", "DamagePerStack", "Generic_101",
                          "MaxOverpower", "Overpower", "Sescheron", "2466372",
                          "Gorilla", "Resolve", "1843183", "Juggernaut",
                          "Spiritborn", "Finesse", "Worldly"):
            assert forbidden not in logic, f"{module} logic hardcodes {forbidden!r}"


def test_wiring_gate_op_nucleus_on_barb(barb):
    """The v0 gate, kept as a wiring regression: the known Barb OP nucleus
    components must keep resolving end-to-end."""
    ranked, _ = barb
    op = next(c for c in ranked if c.family.token == "Overpower")
    assert op.complete
    assert op.family.owner_power == "Overpower_Power"

    caps = {c.affix_name for c in op.of_kind("cap_raiser")}
    assert "Talisman_SealAffix_Set_Generic_05_MaxOverpower" in caps

    payoffs = {c.affix_name for c in op.of_kind("damage_payoff")}
    assert {
        "Tempered_Generic_Overpower_DamagePerStack_Tier1",
        "Tempered_Generic_Overpower_DamagePerStack_Tier2",
        "Tempered_Generic_Overpower_DamagePerStack_Tier3",
    } <= payoffs

    engines = {
        c.affix_name for c in op.components if c.engine_candidate
    }
    assert "Talisman_Charm_Affix_Amulet_Unique_Generic_101" in engines


def test_discovery_gate_resolve_emerges_unseeded(spiritborn):
    """THE v1 gate (PR #19 review): the family invisible to every v0 detector
    axis must emerge as a complete nucleus from generalized structure alone —
    non-_Power owner resolved by token vote, payoffs under non-Per_Stack
    vocabulary via name-inferred custom attrs."""
    ranked, _ = spiritborn
    complete = [c for c in ranked if c.complete]
    tokens = [c.family.token for c in complete]
    assert "Resolve" in tokens and "Overpower" in tokens
    assert len(complete) >= 2  # the answer space is no longer a singleton

    resolve = next(c for c in complete if c.family.token == "Resolve")
    assert resolve.family.owner_power == "Spiritborn_Gorilla_Passive"
    assert resolve.family.provenance == "maxstacks-owner+name-vote"
    # it tops its home class (narrowly, post recipe-gating: 28 vs OP 26)
    assert ranked[0] is resolve
    # recipe gates trimmed the caps (special-skill tempers are in no Maxroll
    # recipe — flagged no_recipe, not deleted); 6 scoreable remain
    assert len(resolve.of_kind("cap_raiser")) >= 5
    assert any(
        c.kind == "gated:cap_raiser" for c in resolve.components
    ), "no_recipe caps must stay visible"

    payoffs = resolve.of_kind("damage_payoff")
    assert payoffs
    # custom-attr payoffs now resolve through the DataAttributes registry
    # (2026-06-11): within-attr op [data] + naming-convention position
    assert any("data:bucket" in p.provenance for p in payoffs) or all(
        p.bucket == "damage_additive" for p in payoffs
    )


def test_resolve_visible_cross_class(barb):
    """Generic ResolveStacks tempers + a Barb talisman seal raise the Resolve
    cap inside the BARB slice — cross-class wiring surfaced, flagged for
    validation (whether Barb can generate Resolve stacks is an engine
    question the scorer does not answer). Per PR #20 review: completeness via
    generic tempers holds on ALL classes; the per-class signal is counts."""
    ranked, _ = barb
    resolve = next((c for c in ranked if c.family.token == "Resolve"), None)
    assert resolve is not None and resolve.complete
    caps = {c.affix_name for c in resolve.of_kind("cap_raiser")}
    assert "Talisman_SealAffix_Set_Barbarian_03_MaxResolve" in caps
    # engine axis is structurally blind to this family (no Keyword tag)
    assert not any(c.engine_candidate for c in resolve.components)


def test_deny_list_guards_name_inferred_payoffs(barb):
    """PR #20 review D1: *_DamageReduction custom attrs must never score as
    damage payoffs through the name-inference path."""
    ranked, _ = barb
    for cand in ranked:
        for payoff in cand.of_kind("damage_payoff"):
            assert "DamageReduction" not in payoff.detail, (
                f"{cand.family.token}: defense attr scored as payoff: "
                f"{payoff.detail}"
            )
            assert "DamageTaken" not in payoff.detail


def test_no_silent_caps_reporting(spiritborn):
    ranked, report = spiritborn
    assert report.families_considered > 20
    assert report.affixes_scanned > 1500
    # token votes are recorded for audit
    assert "Spiritborn_Gorilla_Passive" in report.token_votes
    votes = report.token_votes["Spiritborn_Gorilla_Passive"]
    assert max(votes, key=votes.get) == "Resolve"
    # non-payoff token matches are counted, not dropped
    assert report.counts.get("token_attr_not_payoff", 0) > 0


def test_components_carry_rolls_not_aggregates(barb):
    ranked, _ = barb
    op = next(c for c in ranked if c.family.token == "Overpower")
    assert op.score == int(op.score)
    per_stack = [
        p for p in op.of_kind("damage_payoff") if "[per-stack]" in p.detail
    ]
    # roll stays a range formula, not a pre-aggregated number. 3.1.0.72592
    # switched the OverpowerStack tempers RandomInt -> RandomFloat, so accept
    # either range-function spelling.
    assert per_stack and per_stack[0].roll and (
        "RandomInt" in per_stack[0].roll or "RandomFloat" in per_stack[0].roll
    )
    assert per_stack[0].bucket == "damage_additive"
