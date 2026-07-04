"""Acceptance: the real Druid_Boulder power evaluates end-to-end (loop2 #15).

Runs against the CI fixture subset (Druid_Boulder.pow.json + Amulet_Unique_
Druid_100.aff.json + the whole GameBalance formula/power tables are shipped by
scripts/make_ci_fixtures.py), so it executes in CI — not just locally. It
exercises all three capabilities the slice added at once:

  * the `Mod.Shapeshift_Default ? SF_15 : 0` ternary parsed with the engine's
    precedence and enumerated as tagged flag variants,
  * the `Affix_Value_1#Amulet_Unique_Druid_100` dual-source cross-ref resolved
    through the affix loader at max roll,
  * the Table(34, sLevel) skill-rank lookup at sLevel 15.

HAND ARITHMETIC (recomputed from the raw Druid_Boulder.pow.json + Amulet_Unique_
Druid_100.aff.json, sLevel=15, max roll):

  ptScriptFormulas:
    SF_1  = 0.6
    SF_15 = 0.05
    SF_0  = SF_1 * Table(34, sLevel) * (1 + Mod.Shapeshift_Default ? SF_15 : 0)
    SF_32 = 2
    SF_43 = Affix_Value_1#Amulet_Unique_Druid_100 * SF_0
  PowerFormulaTables[34] ("SkillRankBonus")[15] = 2.5499999523...   (~2.55)
  Amulet_Unique_Druid_100.Affix_Value_1
        = FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.75, 0.9) / 1.5
        = 0.9 / 1.5 = 0.6   (max roll)

  => SF_0  (flag off) = 0.6 * 2.55 * (1 + 0)    = 1.5300
     SF_0  (flag on)  = 0.6 * 2.55 * (1 + 0.05) = 1.6065
  arPayloads:
     0, 1, 2, 12 -> SF_0        = 1.5300 (off) / 1.6065 (on)
     6           -> SF_0 * SF_32 = 3.0600 (off) / 3.2130 (on)
     10          -> SF_43        = 0.6 * SF_0 = 0.9180 (off) / 0.9639 (on)
     7           -> "0"                        = 0 (both-zero placeholder)
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import POWER_DIR, have_d4data
from kb.graph.payload_eval import evaluate_payload_values
from kb.graph.powers import parse_power_file

pytestmark = pytest.mark.skipif(
    not have_d4data(), reason="needs d4data (fixture subset or full corpus)"
)

_TABLE_34_15 = 2.5499999523162842  # PowerFormulaTables[34][15]


def _boulder():
    return parse_power_file(POWER_DIR / "Druid_Boulder.pow.json")


def test_boulder_payload_values_hand_verified():
    """Every Boulder payload resolves to the hand-computed value at sLevel=15,
    max roll — for BOTH Shapeshift_Default states, tagged (never one guessed)."""
    values = evaluate_payload_values(_boulder(), s_level=15, roll="max")

    sf0_off = 0.6 * _TABLE_34_15 * 1.0
    sf0_on = 0.6 * _TABLE_34_15 * 1.05

    for pid in (0, 1, 2, 12):
        assert values[pid]["Shapeshift_Default=off"] == pytest.approx(sf0_off, rel=1e-6)
        assert values[pid]["Shapeshift_Default=on"] == pytest.approx(sf0_on, rel=1e-6)

    # payload 6 = SF_0 * SF_32 (SF_32 = 2)
    assert values[6]["Shapeshift_Default=off"] == pytest.approx(sf0_off * 2, rel=1e-6)
    assert values[6]["Shapeshift_Default=on"] == pytest.approx(sf0_on * 2, rel=1e-6)

    # payload 10 = Affix_Value_1#Amulet_Unique_Druid_100 (=0.6) * SF_0
    assert values[10]["Shapeshift_Default=off"] == pytest.approx(0.6 * sf0_off, rel=1e-6)
    assert values[10]["Shapeshift_Default=on"] == pytest.approx(0.6 * sf0_on, rel=1e-6)

    # payload 7 = "0" placeholder, no flag -> single 'baseline' entry
    assert values[7] == {"baseline": pytest.approx(0.0)}


def test_boulder_all_payloads_resolve_no_silent_none():
    """No Boulder payload comes back None — the whole power is evaluable, so a
    regression that reintroduced the not-evaluable state (e.g. a broken affix
    loader or ternary parse) would surface here."""
    values = evaluate_payload_values(_boulder(), s_level=15, roll="max")
    for pid, variants in values.items():
        for label, val in variants.items():
            assert val is not None, f"payload {pid} [{label}] failed to resolve"
