"""Pipeline loop #6b: clause-scoped polarity veto in descshapes.

The _DMG_NEGATIVE guard used to scan a flat pre-bracket window (head[-40:]), so a
PRECEDING downside clause could silently veto a LATER clause's genuine damage
grant. legendary_necro_053 — 'your Minions take [%] reduced damage AND you deal
[x] increased Summon Damage' — had its real Summon-Damage mult dropped because
'reduced damage' (the Minions'-defense tradeoff) sat inside head[-40:] though it
belongs to the earlier clause. The veto is now scoped to the bracket's OWN clause
(back to the nearest sentence/conjunction boundary), so one clause's defensive
polarity can't poison a different clause's mult.

This is a CORRECTNESS fix, not a coverage widening: catalog-wide the veto decision
flips for exactly one bracket (legendary_necro_053), 613 -> 614, zero removed.

Like the sibling phrase-grammar suites these drive the PURE matcher
`_match_damage_clause` directly on raw stripped desc strings — no catalog needed
(one live-catalog anchor test self-skips when the catalog is absent).
"""

from __future__ import annotations

import pytest

from kb.graph.descshapes import _XMARK_BRACKET, _match_damage_clause


def _detect(desc: str, name: str = "X"):
    """First pipe-x bracket whose clause is a damage mult, or None."""
    for m in _XMARK_BRACKET.finditer(desc):
        dm = _match_damage_clause(name, desc, m)
        if dm is not None:
            return dm
    return None


def _all(desc: str, name: str = "X"):
    """Per-bracket verdict list: DescMult or None for each pipe-x bracket."""
    return [_match_damage_clause(name, desc, m) for m in _XMARK_BRACKET.finditer(desc)]


# ---- The driving case: a real mult the flat-window veto silently dropped -------
# The 'reduced damage' is the Minions'-defense downside in the FIRST clause; the
# x-marked 'increased Summon Damage' is a genuine offensive mult in the SECOND.
_DRIVING_DESC = (
    "While Army of the Dead is active, your Minions take [Affix_Value_2|%|] "
    "reduced damage and you deal [Affix_Value_1|%x|] increased Summon Damage."
)


def test_necro_053_summon_mult_now_emits():
    dm = _detect(_DRIVING_DESC, "legendary_necro_053")
    assert dm is not None, "clause-scoped veto must let the Summon-Damage mult through"
    assert dm.formula == "Affix_Value_1"
    assert dm.scope and dm.scope.lower() == "summon"
    assert dm.condition == "Army of the Dead is active"


# ---- PR #65 tradeoff cases: the veto must NOT reject these (they still emit) ---
# All are VERBATIM catalog descs pairing a positive x-marked mult with a defensive
# downside ('you take reduced damage' / 'Burns you'). The downside lives in a
# DIFFERENT clause (after 'and' / after a '.'), so clause-scoping leaves the mult
# intact — exactly the population PR #65's head-only narrowing recovered.
_TRADEOFF_STILL_EMIT = [
    ("Amulet_Unique_Warlock_001", "Demonology",
     "Your Demonology Skills deal [Affix_Value_1*100|2%x|] increased damage per "
     "Wrath you have and you take [Affix_Value_1*0.33*100|2%+|] reduced damage "
     "per Dominance you have."),
    ("Talisman_Charm_Affix_Amulet_Unique_Warlock_001", "Demonology",
     "Your Demonology Skills deal [Affix_Value_1*100|1%x|] increased damage per "
     "Dominance you have and you take [Affix_Value_1*0.1*100|2%+|] reduced damage "
     "per Wrath you have. \r\nIn Demonform you lose 10% Wrath each second but gain "
     "3% Dominance per kill, otherwise you lose 10% Dominance each second but gain "
     "1% Wrath per kill."),
    ("Ring_Unique_Sorc_104_x2", "Burning",  # 'Burns you' sits before the '.', so a
     # flat window would have re-vetoed it; clause-scoping cuts at the sentence.
     "Casting Pyromancy Skills Burns you for 5% of your Maximum Life over 10 "
     "seconds. You inflict [Affix_Value_1|%x|] increased Burning damage based on "
     "how much of your Life is Burning."),
    ("Talisman_SetPower_Small_Generic06_02", None,
     "You deal [Affix_Value_1*100|%x|] increased damage to enemies afflicted with "
     "any damage over time effects, and take [Affix_Value_2*100|%|] reduced damage "
     "from them."),
    ("Talisman_SetPower_Small_Generic08_01", None,
     "While standing still, you deal [Affix_Value_1*100|%x|] increased damage.\r\n"
     "While moving you take [Affix_Value_2*100|%|] reduced damage."),
]


@pytest.mark.parametrize(
    "source_id,scope,desc", _TRADEOFF_STILL_EMIT, ids=[c[0] for c in _TRADEOFF_STILL_EMIT]
)
def test_pr65_tradeoff_mults_still_emit(source_id, scope, desc):
    dm = _detect(desc, source_id)
    assert dm is not None, f"clause-scoping wrongly re-vetoed PR #65 tradeoff: {source_id}"
    if scope is not None:
        assert dm.scope and scope.lower() in dm.scope.lower(), (
            f"{source_id}: scope {dm.scope!r} lacks {scope!r}"
        )


# ---- The veto's real job: genuine defensive framings must STILL reject ---------
# No x-marked player 'you take [x] increased damage' exists in the live catalog
# (Damage Reduction is bucket-additive '%', never '%x'), so these are CONSTRUCTED
# adversarial defenses — the point is that clause-scoping did not disarm the veto.
# Each negative word governs the bracket's OWN clause, so it must still fire.
_DEFENSIVE_STILL_REJECT = [
    ("_you_take_increased", "player 'you take [x] increased damage' downside",
     "While Blocking, you take [Affix_Value_1|%x|] increased damage."),
    ("_burns_you_same_clause", "self-damage 'Burns you for [x] ... damage'",
     "Casting a skill Burns you for [Affix_Value_1|%x|] increased Fire damage."),
    ("_you_take_from_all", "'you take [x] increased damage from all sources'",
     "While cursed you take [Affix_Value_1|%x|] increased damage from all sources."),
]


@pytest.mark.parametrize(
    "source_id,why,desc", _DEFENSIVE_STILL_REJECT, ids=[c[0] for c in _DEFENSIVE_STILL_REJECT]
)
def test_defensive_framings_still_rejected(source_id, why, desc):
    assert _detect(desc, source_id) is None, f"veto disarmed for {source_id}: {why}"


def test_clause_scoping_is_per_bracket_both_directions():
    """The mechanism, in one desc: a positive first clause and a defensive second
    clause, each with its own x-mark. Clause-scoping must EMIT the first and VETO
    the second — a flat window would either veto both (poisoned by 'you take') or
    emit both (missing it)."""
    desc = (
        "You deal [Affix_Value_1|%x|] increased damage, "
        "but you take [Affix_Value_2|%x|] increased damage."
    )
    verdicts = _all(desc, "_two_clause")
    assert len(verdicts) == 2
    assert verdicts[0] is not None, "positive first clause must emit"
    assert verdicts[1] is None, "defensive second clause must be vetoed"


def test_driving_case_present_in_live_catalog():
    """Catalog anchor: legendary_necro_053 emits its Summon mult end-to-end
    through scan_damage_mult_chains (self-skips when the catalog is absent)."""
    from kb.sync_maxroll import DATA_PATH

    if not DATA_PATH.exists():
        pytest.skip("Maxroll catalog not present")
    from kb.graph.descshapes import scan_damage_mult_chains

    chain = scan_damage_mult_chains().get("legendary_necro_053")
    assert chain, "legendary_necro_053 must now be extracted"
    assert any(m.scope and m.scope.lower() == "summon" for m in chain)
