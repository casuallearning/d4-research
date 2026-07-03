"""SetItemBonus piece-gate loader + its wiring into set-chain scoring.

Pipeline loop #1 (2026-07-02): the talisman set-chain scorer priced set bonuses
WITHOUT their piece cost, so a 5pc capstone read as an independently-equippable
charm — two wrong verdicts (Kwatli's Grace + Everflame's 5pc Overheat) in that
day's verification batch. The 2/3/5pc gates live in SetItemBonus group 109
(sparse-excluded from the working tree → read via git). These tests pin the four
ground-truth gates and assert the capstone flows required=5 through BOTH scoring
exposure points (SetTier.required_count and SetTierMult.required_pieces).
"""

from __future__ import annotations

import subprocess

import pytest

from kb.graph.d4data import D4DATA_ROOT, have_d4data
from kb.graph.descshapes import scan_set_tier_mults
from kb.graph.setbonus import (
    SETITEMBONUS_DIR,
    SETITEMBONUS_REPO_SUBDIR,
    load_set_bonus_gates,
    required_by_affix_name,
    required_pieces,
    set_bonus_file_names,
)
from kb.graph.talisman import collect_set_tiers

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

# (display name, tier power name) -> required pieces. Ground truth from the
# 2026-07-02 verification batch (Pala02 capstone confirmed in-game by Phil).
GROUND_TRUTH = {
    # Kwatli's Grace (Talisman_Spirit_04, snoID 2299107)
    "Talisman_SetPower_Spirit04_01": 2,
    "Talisman_SetPower_Spirit04_03": 5,
    # Cain's Wild Lightning (Talisman_Sorc_03)
    "Talisman_SetPower_Sorc03_01": 2,
    "Talisman_SetPower_Sorc03_02": 3,
    "Talisman_SetPower_Sorc03_03": 5,
    # Cathan's Dauntless Faith (Talisman_Pala_02) — capstone 5pc
    "Talisman_SetPower_Pala02_03": 5,
    # Everflame (Talisman_Sorc_01) — 5pc Overheat capstone
    "Talisman_SetPower_Sorc01_03": 5,
}


def test_ground_truth_gates():
    """The four pinned sets resolve their exact piece gates [data]."""
    for power, expected in GROUND_TRUTH.items():
        assert required_pieces(power) == expected, power


def test_loader_shape_and_no_silent_caps():
    """Every tracked *.set.json is read; gate values are exactly {2,3,5}; the
    empty `Axe Bad Data` set contributes nothing but is not skipped silently."""
    gates = load_set_bonus_gates()
    assert len(gates) > 100
    assert {g.required for g in gates} == {2, 3, 5}
    # every named gate carries a set identity and sno (join integrity)
    named = [g for g in gates if g.affix_name]
    assert named and all(g.set_sno is not None for g in named)
    # the known bad-data set (empty ptTiers) is seen but yields no gate
    assert "Axe Bad Data" not in {g.set_name for g in gates}
    assert required_by_affix_name() == {
        g.affix_name: g.required for g in gates if g.affix_name
    }


def test_every_tracked_set_file_is_read():
    """No-silent-skip, verifiable (PR #76 Copilot): file_names must equal the
    tracked *.set.json set exactly — a file present in the source but dropped by
    the loader (json error, filter, or an empty set yielding zero gates) shows up
    as a missing name. The empty `Axe Bad Data` set is the acid test."""
    names = set_bonus_file_names()
    assert "Axe Bad Data" in names  # empty ptTiers, still SEEN not skipped
    if SETITEMBONUS_DIR.is_dir():
        expected = sorted(
            p.name.removesuffix(".set.json")
            for p in SETITEMBONUS_DIR.glob("*.set.json")
        )
    else:  # sparse checkout — the files live only in git (group 109)
        out = subprocess.run(
            ["git", "-C", str(D4DATA_ROOT), "ls-files", "-z",
             f"{SETITEMBONUS_REPO_SUBDIR}/"],
            capture_output=True, text=True, check=True,
        ).stdout
        expected = sorted(
            p.rsplit("/", 1)[1].removesuffix(".set.json")
            for p in out.split("\0")
            if p.endswith(".set.json")
        )
    assert sorted(names) == expected
    assert len(names) == len(expected) > 40


def test_capstone_never_scores_as_free_standing_charm():
    """The exact miss: a >2pc set bonus must never be priced without its gate.

    Spirit04_03 (Kwatli's 5pc capstone) reports required=5 through BOTH scoring
    exposure points, and no set-tier mult the emitter scores is missing a gate."""
    # 1) SetTier scoring path (collect_set_tiers)
    tiers = {t.set_power_name: t for t in collect_set_tiers()}
    assert tiers["Talisman_SetPower_Spirit04_03"].required_count == 5.0

    # 2) SetTierMult chain emitter (scan_set_tier_mults)
    mults = scan_set_tier_mults()
    assert mults["Talisman_SetPower_Spirit04_03"].required_pieces == 5

    # invariant: EVERY set-tier mult the emitter scores carries a piece gate —
    # nothing slips through looking independently equippable.
    for name, tm in mults.items():
        assert tm.required_pieces is not None, f"{name} scored with no gate"
    # and the pinned capstones match the HARDCODED ground truth (not
    # required_pieces(name) — that's the same source the emitter reads, so
    # comparing to it would be tautological; PR #76 review).
    for name, expected in GROUND_TRUTH.items():
        if name in mults:
            assert mults[name].required_pieces == expected, name
