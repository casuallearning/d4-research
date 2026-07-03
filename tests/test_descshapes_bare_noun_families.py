"""Pipeline loop #6a: descshapes phrase-grammar widening — bare-noun families.

Corpus-DERIVED regression suite for the three census families landed in slice A
(docs/effect-graph/descshapes-miss-census-2026-07-03.md). Every positive is a
VERBATIM stripped desc from the live Maxroll catalog, tagged with its source id;
these are the exact shapes the old grammar dropped because they carry no
'increased/bonus/additional' adjective before 'damage' — the pipe x-mark alone
carries the multiplicative polarity, and an action verb (deal/gain/grant) or the
offensive 'enemies take ... from you' construction licenses the bare noun.

Like test_descshapes_phrase_grammar, these drive the PURE matcher
`_match_damage_clause` directly on raw desc strings — no Maxroll catalog needed.
"""

from __future__ import annotations

import re

import pytest

from kb.graph.descshapes import _XMARK_BRACKET, _match_damage_clause


def _detect(desc: str, name: str = "X"):
    """First pipe-x bracket whose clause is a damage mult, or None."""
    for m in _XMARK_BRACKET.finditer(desc):
        dm = _match_damage_clause(name, desc, m)
        if dm is not None:
            return dm
    return None


# ---- Family 1: verb + BARE damage noun (no increased/bonus adjective) --------
# 'deal/gain/grant/gaining [x] <scope> damage' — the pipe x-mark licenses it.
_VERB_BARE_NOUN = [
    ("legendary_druid_047_x2", "Earth",
     "Your Earth Skills deal [Affix_Value_1|%x|] damage to Healthy enemies."),
    ("1HFocus_Unique_Warlock_002", None,
     "Soul Shard Skills and their demons deal [Affix_Value_1*100|%x|] damage. "
     "Casting a Soul Shard Skill increases all your damage by 10%\\[x\\] for 15 seconds, up to 50%\\[x\\]."),
    ("legendary_sorc_117_x2", "Shock",
     "Shock Skill Critical Strikes grant [Affix_Value_1|2%x|] Shock damage for 4 seconds. "
     "Stacks do not refresh the duration."),
    ("1HScythe_Unique_Necro_100", None,
     "Corpse Explosion consumes up to 4 additional Corpses around the initial Corpse, "
     "gaining [Affix_Value_1|%x|] damage and [Affix_Value_2*2|1%|] Size per additional Corpse consumed."),
    ("legendary_generic_120", "Basic",
     "Damaging an enemy with a Basic Skill grants you 4% Attack Speed for 10 seconds, stacking up "
     "to 5 times. Upon reaching maximum stacks, you enter a Vampiric Bloodrage, gaining "
     "[Affix_Value_1|x%|] Basic Skill damage and 15% Movement Speed for 10 seconds."),
    ("legendary_druid_075_x2", "Companion",
     "Companion Skills deal [Affix_Value_1*100|x%|] damage. Additionally, you gain "
     "[Affix_Value_1*100|x%|] Critical Strike Damage for each active Companion."),
]

# ---- Family 2: grant a multiplier-CATEGORY noun (Crit Strike / Vulnerable) ---
# 'gain/grant [x] Critical Strike Damage / Vulnerable Damage' — no adjective. The
# codebase already accepts 'increased Critical Strike Damage'; this extends to the
# grant/gain and elided-verb ('... Chance and [x] Critical Strike Damage') forms.
_GRANT_CATEGORY = [
    ("legendary_druid_029", "Critical Strike",
     "Casting a Storm Skill grants your Earth Skills [Affix_Value_1|1%x|] Critical Strike Damage "
     "for 4 seconds.\r\n\r\nCasting a Earth Skill increases the Critical Strike Chance of Storm "
     "Skills by [Affix_Value_2|1%+|] for 4 seconds."),
    ("legendary_sorc_138", "Vulnerable",
     "Ice Blades' chance to apply Vulnerable is increased by 20%\\[+\\] and the Vulnerable duration "
     "is increased by 4 seconds. You gain [Affix_Value_1|%x|] Vulnerable Damage."),
    ("s3_temp_aspect_sorc_007", "Vulnerable",
     "Ice Blades's chance to apply Vulnerable is increased by [20|%+|] and the Vulnerable duration "
     "is increased by 4 seconds. You gain [Affix_Value_1|%x|] Vulnerable Damage."),
    ("legendary_paladin_040", None,  # elided-verb grant: scope is the global crit bucket
     "Spending Health on a Skill grants you [Affix_Value_2*100|1%|] Critical Strike Chance and "
     "[Affix_Value_1*100|%x|] Critical Strike Damage for 4 seconds."),
]

# ---- Family 3: offensive enemy amplification 'enemies take [x] damage from you' -
_ENEMY_AMP = [
    ("legendary_spiritborn_014_x1", None,
     "Your Knock Downs cause enemies to take [Affix_Value_1|%x|] damage from you for 6 seconds."),
    ("Legendary_Druid_119_x2", "Poisoning",
     "Enemies Poisoned by you take [Affix_Value_1*100|x%|] bonus Poisoning damage per second up "
     "to a maximum of [Affix_Value_1*5*100|%|]."),
]

# ---- Near-miss NEGATIVES: must NOT collect ----------------------------------
# All are x-marked and carry an action verb next to the word 'Damage', so they
# would over-match without the tail non-output guard / the 'from you' offensive
# gate on enemy-amp. First four are VERBATIM catalog descs; the last is a
# constructed adversarial defensive 'you take [x] damage' (no real x-marked
# defensive-take exists in-catalog — DR is always bucket-additive '%').
_NEAR_MISS_NEGATIVES = [
    ("legendary_sorc_128", "grant [x] Damage Reduction (defensive, tail non-output)",
     "Casting a Conjuration Skill grants you [Affix_Value_1|1%x|] Damage Reduction for 5 seconds."),
    ("legendary_druid_100", "Gain [x] Damage Reduction (defensive)",
     "Gain [Affix_Value_1|x%|] Damage Reduction while Shapeshifted into a Werewolf or Human."),
    ("s01_orb_defensive_sorcerer_001", "gain [x] Damage Reduction (defensive)",
     "After taking Elemental Damage, gain [Affix_Value_1|%x|] Damage Reduction for [Affix_Value_2||] seconds."),
    ("legendary_druid_124", "and you gain [x] Damage Reduction (defensive, elided)",
     "When you hit at least 1 enemy with Maul, increase its Attack Speed by [Affix_Value_1|%+1|] "
     "and you gain [Affix_Value_2|%x1|] Damage Reduction for 5 seconds, stacking up to 5 times."),
    ("_constructed_you_take", "player 'you take [x] increased damage' downside — enemy_amp must NOT exempt the 'you take' veto",
     "While Blocking, you take [Affix_Value_1|%x|] increased damage."),
]


@pytest.mark.parametrize("source_id,scope,desc", _VERB_BARE_NOUN, ids=[c[0] for c in _VERB_BARE_NOUN])
def test_verb_bare_damage_noun(source_id, scope, desc):
    dm = _detect(desc, source_id)
    assert dm is not None, f"missed verb-bare mult: {source_id}"
    if scope is not None:
        assert dm.scope and scope.lower() in dm.scope.lower(), f"{source_id}: scope {dm.scope!r} lacks {scope!r}"


@pytest.mark.parametrize("source_id,scope,desc", _GRANT_CATEGORY, ids=[c[0] for c in _GRANT_CATEGORY])
def test_grant_crit_vuln_op_damage(source_id, scope, desc):
    dm = _detect(desc, source_id)
    assert dm is not None, f"missed grant-category mult: {source_id}"
    if scope is not None:
        assert dm.scope and scope.lower() in dm.scope.lower(), f"{source_id}: scope {dm.scope!r} lacks {scope!r}"


@pytest.mark.parametrize("source_id,scope,desc", _ENEMY_AMP, ids=[c[0] for c in _ENEMY_AMP])
def test_enemy_takes_amplification(source_id, scope, desc):
    dm = _detect(desc, source_id)
    assert dm is not None, f"missed enemy-amp mult: {source_id}"
    if scope is not None:
        assert dm.scope and scope.lower() in dm.scope.lower(), f"{source_id}: scope {dm.scope!r} lacks {scope!r}"


@pytest.mark.parametrize("source_id,why,desc", _NEAR_MISS_NEGATIVES, ids=[c[0] for c in _NEAR_MISS_NEGATIVES])
def test_near_miss_negatives_reject(source_id, why, desc):
    assert _detect(desc, source_id) is None, f"over-matched {source_id}: {why}"


def test_no_family_overlap_no_duplicate_shapes():
    """No affix's damage-mult chain contains two IDENTICAL shapes — a phrase
    matched by two families (or the same clause matched twice) would surface as a
    duplicate (formula, scope, condition, per_unit, ramp_ceiling). Runs over the
    whole live catalog; self-skips when the catalog is absent."""
    from kb.sync_maxroll import DATA_PATH

    if not DATA_PATH.exists():
        pytest.skip("Maxroll catalog not present")
    from kb.graph.descshapes import scan_damage_mult_chains

    dupes = []
    for name, chain in scan_damage_mult_chains().items():
        keys = [(m.formula, m.scope, m.condition, m.per_unit, m.ramp_ceiling) for m in chain]
        if len(keys) != len(set(keys)):
            dupes.append(name)
    assert not dupes, f"affixes with duplicate mult shapes (double-emit): {dupes}"
