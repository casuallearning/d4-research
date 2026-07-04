"""Pipeline loop 3 #21 — chain[1+] condition inheritance (the #91 T1 fix).

A multi-bracket damage affix's LATER brackets (chain[1+]) used to inherit the FIRST
bracket's condition gate, because the backward condition window ran to sentence start
and first-match won bracket 0's clause. Two real catalog cases were mislabeled:

  legendary_necro_104   'deal [a] increased damage to Crowd Controlled enemies and
                        [b] increased damage to Elites' — [b] tagged the bracket-0
                        gate 'target: Crowd-Controlled' (its true gate 'to Elites' is
                        an unmodeled target state, so the honest result is None).
  legendary_rogue_150_x2 '...to Vulnerable enemies, and [b] ...to Knocked Down
                        enemies' — [b] tagged 'target: Vulnerable' instead of its own
                        'target: Knocked Down'.

The fix (`_chain_condition_floor`) bounds each chain[1+] bracket's backward window at
the previous bracket's clause end, so only its OWN preceding clause gates it. chain[0]
is untouched (the floor is only applied from the second matched bracket on).

Like the sibling descshapes suites these drive the PURE matcher `_match_damage_clause`
directly on raw stripped desc strings — no catalog needed, so they run in CI. One
live-catalog anchor test self-skips when the catalog is absent.
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.graph.descshapes import _XMARK_BRACKET, _match_damage_clause


def _chain(desc: str, name: str = "X"):
    """The MATCHED damage brackets of `desc`, threading `prev_end` exactly as
    scan_damage_mult_chains does — so chain[1+] sees the same backward-window floor
    the real scanner applies (chain[0] keeps prev_end=None)."""
    out = []
    prev_end = None
    for m in _XMARK_BRACKET.finditer(desc):
        dm = _match_damage_clause(name, desc, m, prev_end)
        if dm is not None:
            out.append(dm)
            prev_end = m.end()
    return out


# ---- The two known catalog cases, VERBATIM raw stripped desc --------------------
_NECRO_104 = (
    "Your Darkness Skills deal [Affix_Value_1|1%x|] increased damage to Crowd "
    "Controlled enemies and [Affix_Value_1|1%x|] increased damage to Elites. These "
    "bonuses can stack."
)
_ROGUE_150 = (
    "You deal [Affix_Value_1|%x|] increased damage to Vulnerable enemies, and "
    "[Affix_Value_1*0.3636|x%|] increased damage to Knocked Down enemies."
)


def test_necro_104_bracket1_does_not_inherit_bracket0_gate():
    chain = _chain(_NECRO_104, "legendary_necro_104")
    assert len(chain) == 2, "expected the two Darkness-damage brackets"
    # chain[0] unchanged — its own trailing 'to Crowd Controlled enemies' postfix.
    assert chain[0].condition == "target: Crowd-Controlled"
    # chain[1] no longer inherits bracket 0's gate. Its true gate ('to Elites') is an
    # unmodeled target state, so the honest result is None — NOT the old wrong tag.
    assert chain[1].condition is None
    assert chain[1].condition != "target: Crowd-Controlled"  # regression pin


def test_rogue_150_bracket1_gets_its_own_gate():
    chain = _chain(_ROGUE_150, "legendary_rogue_150_x2")
    assert len(chain) == 2
    assert chain[0].condition == "target: Vulnerable"  # chain[0] unchanged
    # chain[1] now reads its OWN clause's 'to Knocked Down enemies', not bracket 0's.
    assert chain[1].condition == "target: Knocked Down"
    assert chain[1].condition != "target: Vulnerable"  # regression pin


# ---- Synthetic: same-sentence coordinated brackets, distinct target states -------
# The core mechanic. Without the floor, bracket 1 would inherit 'target: Chilled'.
def test_synthetic_same_sentence_coordinated_brackets():
    desc = (
        "You deal [Affix_Value_1|%x|] increased damage to Chilled enemies, and "
        "[Affix_Value_2|%x|] increased damage to Frozen enemies."
    )
    chain = _chain(desc)
    assert len(chain) == 2
    assert chain[0].condition == "target: Chilled"
    assert chain[1].condition == "target: Frozen"


# ---- Synthetic: cross-sentence leading While must SURVIVE on chain[1+] -----------
# The sentence-boundary guard: bracket 1 sits in its OWN sentence whose leading
# 'While ...,' gate is bracket 1's, not bracket 0's — the floor must not clip it
# (mirrors the real S05_BSK_Malignant_Necro_001 shape).
def test_synthetic_cross_sentence_leading_while_survives():
    desc = (
        "While you have active Minions, you deal [Affix_Value_1|%x|] increased "
        "damage. While you have no active Minions, you deal [Affix_Value_2|%x|] "
        "increased damage."
    )
    chain = _chain(desc)
    assert len(chain) == 2
    assert chain[0].condition == "active Minions"
    assert chain[1].condition == "no active Minions"


# ---- chain[0] byte-identity: a lone bracket is unaffected by the floor -----------
def test_single_bracket_unaffected():
    desc = "You deal [Affix_Value_1|%x|] increased damage to Chilled enemies."
    chain = _chain(desc)
    assert len(chain) == 1
    assert chain[0].condition == "target: Chilled"


# ---- Live-catalog anchor (self-skips without d4data / the fixture subset) --------
@pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")
def test_catalog_chain_conditions_pinned():
    """End-to-end through scan_damage_mult_chains on the real catalog (guarded with
    .get() so the fixture subset, which lacks these affixes, no-ops in CI)."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()

    necro = chains.get("legendary_necro_104")
    if necro and len(necro) >= 2:
        assert necro[0].condition == "target: Crowd-Controlled"
        assert necro[1].condition is None  # was the inherited 'target: Crowd-Controlled'

    rogue = chains.get("legendary_rogue_150_x2")
    if rogue and len(rogue) >= 2:
        assert rogue[0].condition == "target: Vulnerable"
        assert rogue[1].condition == "target: Knocked Down"  # was 'target: Vulnerable'
