"""Paragon legendary stat→damage conversions (self-skips without d4data)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def test_castle_decoded_and_capped():
    """Castle = MIN(1.5, ComputeArmorDamageReduction()*1.25) — HARD +150%
    cap (uncapped seasons ago, the ~100x Phil remembers; cap landed since).
    At ~85% armor DR => +106% => x2.06, NOT x100."""
    from kb.graph.paragon_conversions import detect_conversion

    c = detect_conversion(
        "Paragon_Paladin_Legendary_001", "Paragon_Paladin_Legendary_001"
    )
    assert c is not None and c.modeled
    assert c.factor == 1.25 and c.cap == 1.5
    assert "armor" in (c.compute_source or "").lower()
    bonus, _ = c.bonus_at(0.85)
    assert bonus == pytest.approx(1.0625, abs=0.001)  # x2.06, under cap
    assert c.bonus_at(2.0)[0] == 1.5  # cap binds only above ~1.2 DR
    assert c.bonus_at(None)[0] == 1.5  # no value -> cap ceiling, never a guess


def test_conversion_family_is_eight_not_one():
    """PR #52 review KILL regression: Castle is NOT the only conversion.
    The capped stat->damage family is 8 nodes incl. a SECOND Paladin
    defense->offense (Block_Chance) and Compute-with-math (Sorc crit). The
    detector finds all 8; only the clean Compute*factor shape (Castle) is
    fully MODELED, the rest carry cap + raw source, value unmodeled."""
    from kb.graph.paragon_conversions import scan_legendary_conversions

    fam = scan_legendary_conversions()
    assert len(fam) == 8
    modeled = {n for n, c in fam.items() if c.modeled}
    assert modeled == {"Paragon_Paladin_Legendary_001"}  # only Castle, honestly
    # the others are detected with caps, not silently dropped
    assert fam["Paragon_Paladin_Legendary_002"].cap == 1.0  # block-chance Paladin
    assert fam["Paragon_Sorc_Legendary_017"].cap == pytest.approx(0.4)
    assert all(not c.modeled for n, c in fam.items() if n != "Paragon_Paladin_Legendary_001")
