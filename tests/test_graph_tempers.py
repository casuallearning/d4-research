"""Temper gates: primary-source manual layer + Maxroll cross-check
(self-skips without d4data / the Maxroll catalog)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.sync_maxroll import DATA_PATH

pytestmark = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(),
    reason="vendor/d4data or Maxroll catalog not present",
)


def test_primary_gates_cover_the_manual_universe():
    from kb.graph.tempers import _manual_gates

    gates = _manual_gates()
    assert len(gates) > 1500  # 1,610 on the 3.0.3 dump
    # every gate cites its manual item and the hard [data] provenance
    sample = next(iter(gates.values()))[0]
    assert sample.recipe_name.startswith("Tempering_")
    assert sample.provenance.startswith("data:manual")


def test_primary_source_wins_over_maxroll():
    """The verdict chain consults manuals first; provenance shows [data]."""
    from kb.graph.tempers import ALLOWED, temper_gate

    verdict, gate = temper_gate(
        "Tempered_Generic_Overpower_DamagePerStack_Tier1", "Barbarian"
    )
    assert verdict == ALLOWED
    assert gate.provenance == "data:manual-fUsableByClass"


def test_load_bearing_verdicts_under_primary_source():
    """The standings-relevant verdicts hold on hard data: cross-class Resolve
    payoff allowed (incl. Phil's Necro — KB discovery 1), the disputed
    Paladin offensive tempers on no live manual AND no Maxroll recipe, the
    Paladin defensive cap temper properly class-locked."""
    from kb.graph.tempers import ALLOWED, EXCLUDED, NO_RECIPE, temper_gate

    v, g = temper_gate("Tempered_Generic_DamageWhenSpendingResolve_Tier1", "Necromancer")
    assert v == ALLOWED and g.provenance == "data:manual-fUsableByClass"
    v, _ = temper_gate("Tempered_Offensive_Damage_After_Resolve_Paladin_Tier1", "Paladin")
    assert v == NO_RECIPE
    v, g = temper_gate("Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier1", "Necromancer")
    assert v == EXCLUDED and g.provenance == "data:manual-fUsableByClass"
    v, _ = temper_gate("Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier1", "Paladin")
    assert v == ALLOWED


def test_unknown_manual_layer_falls_through_to_maxroll():
    """PR #26 review defect: affixes granted ONLY by deprecated all-zeros
    manuals must not mask Maxroll's hard gate. Rogue Survivalist tempers:
    Rogue-only per Maxroll; the deprecated manual is gate-unknown."""
    from kb.graph.tempers import ALLOWED, EXCLUDED, temper_gate

    v, g = temper_gate("Tempered_Rogue_MaxResistHealthPotion_Tier1", "Sorcerer")
    assert v == EXCLUDED and g.provenance.startswith("maxroll")
    v, _ = temper_gate("Tempered_Rogue_MaxResistHealthPotion_Tier1", "Rogue")
    assert v == ALLOWED


def test_cross_source_census_is_clean():
    """Manual vs Maxroll agreement: disagreements are audit-visible, small,
    and (as of 3.0.3) confined to defensive/utility tempers."""
    from kb.graph.tempers import gate_source_comparison

    census = gate_source_comparison()
    assert census["both_agree"] > 1500
    assert census["both_disagree"] == 0  # mislabeled-ungated fixed; true zero
    assert census["manual_ungated"] < 20
    assert census["maxroll_only"] < 20  # legacy passive-rank stragglers


def test_newly_hard_gates_name_token_cross_check():
    """Refinement (d): the 940 manual-hard gates whose Maxroll gate was
    unknown, cross-checked against class tokens in the AFFIX NAMES — an
    independent signal fUsableByClass doesn't depend on. (PR #36 review
    killed the recipe-name variant: that pool definitionally excludes
    recipe-name tokens, so it asserted nothing. This checks the full pool:
    910/940 carry a token; token must imply the manual gate.)"""
    from kb.graph.tempers import _manual_gates, _temper_gates

    manual, maxroll = _manual_gates(), _temper_gates()
    pool = sorted(
        name
        for name in manual
        if any(g.classes for g in manual[name])
        and maxroll.get(name)
        and not any(g.classes for g in maxroll[name])
    )
    assert len(pool) > 800
    tokens = {
        "Barb": "Barbarian", "Barbarian": "Barbarian",
        "Sorc": "Sorcerer", "Sorcerer": "Sorcerer",
        "Necro": "Necromancer", "Necromancer": "Necromancer",
        "Druid": "Druid", "Rogue": "Rogue", "Paladin": "Paladin",
        "Warlock": "Warlock", "Spiritborn": "Spiritborn",
    }
    checked = 0
    for name in pool:
        named = {tokens[p] for p in name.split("_") if p in tokens}
        if not named:
            continue  # generic temper — no class token to cross-check
        checked += 1
        m_classes = frozenset().union(
            *(g.classes for g in manual[name] if g.classes)
        )
        assert named <= m_classes, (
            f"gate disagreement: {name} names {named} but manual allows "
            f"{sorted(m_classes)}"
        )
    # no-silent-caps: the tokenless remainder is counted, not hidden
    assert checked > 900, f"only {checked} of {len(pool)} carried a class token"
