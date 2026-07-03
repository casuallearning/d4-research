"""Defense scorer v1 (self-skips without d4data / the Maxroll catalog)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.sync_maxroll import DATA_PATH

pytestmark = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(),
    reason="vendor/d4data or Maxroll catalog not present",
)


def test_converter_scan_finds_the_family():
    """PR #43 review refuted 'Glynn's is the only converter' — the broadened
    scan must find the family: Glynn's + Pala01_02 (affixes), Valor_07 +
    Forest_3 (skills), plus parallel stack families."""
    from kb import maxroll_catalog as mc
    from kb.graph.defense import scan_desc_dr

    affix_hits = scan_desc_dr(mc.affixes())
    skill_hits = scan_desc_dr(mc.skills())
    assert "legendary_paladin_031" in affix_hits
    assert affix_hits["legendary_paladin_031"].condition == "per Resolve"
    assert "Talisman_SetPower_Pala01_02" in affix_hits
    assert "Paladin_Talent_Valor_07" in skill_hits
    assert "Spiritborn_Talent_Forest_3" in skill_hits
    assert len(affix_hits) >= 7  # parallel families: Prowess/Soul Shard/...


def test_glynns_rolled_value():
    """Glynn's per-stack DR rolls 2.5% (rank 1) to 4.0% (max rank 16) —
    the [data] formula must land in the web bracket."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries
    from kb.graph.defense import per_stack_dr_value

    affix = parse_affix_file(
        AFFIX_DIR / "legendary_paladin_031.aff.json", attribute_formula_entries()
    )
    assert per_stack_dr_value(affix, roll="max") == pytest.approx(0.04, abs=0.001)
    assert per_stack_dr_value(affix, roll="min") == pytest.approx(0.025, abs=0.001)


def test_paladin_glynns_ehp_ceiling_and_decay():
    """The Glynn's package, honestly framed (PR #43 review): the full-buffer
    EHP is a CEILING that decays as hits strip stacks (converters read
    CURRENT stacks). Glynn's alone at 16 stacks: 1/(1-0.64) ≈ ×2.78;
    at 8: ×1.47. Base Resolve is +25% ARMOR (not DR) — unmodeled."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries
    from kb.graph.defense import (
        DefenseComponent,
        ehp_curve,
        ehp_package,
        per_stack_dr_value,
    )

    affix = parse_affix_file(
        AFFIX_DIR / "legendary_paladin_031.aff.json", attribute_formula_entries()
    )
    glynns = DefenseComponent(
        "legendary_paladin_031", "per_stack_dr",
        per_stack_dr_value(affix, roll="max"), "per Resolve",
        "maxroll-desc:per-stack-dr",
    )
    full = ehp_package([glynns], stacks=16)
    assert full.ehp_multiplier == pytest.approx(1 / (1 - 0.64), rel=0.01)
    assert full.buffer_depth == 16
    assert any("CEILING" in a for a in full.assumptions)

    curve = ehp_curve([glynns], max_stacks=16)
    assert curve[0][0] == 16 and curve[-1][0] == 0
    assert curve[-1][1] == pytest.approx(1.0)  # zero stacks = no converter DR
    mid = dict(curve).get(8.0)
    assert mid == pytest.approx(1 / (1 - 0.32), rel=0.01)


def test_over_100_dr_is_live_behavior_flagged_raw():
    """>=100% DR is the post-3.0.2 Glynn's-immortality regime — reported
    raw with the flag, never clamped, never called a model break."""
    from kb.graph.defense import DefenseComponent, ehp_package

    src = DefenseComponent("hypothetical", "per_stack_dr", 0.05, None, "test")
    r = ehp_package([src], stacks=24)  # 120% DR
    assert r.flags and any("immortality" in f for f in r.flags)
    assert not any("model break" in f for f in r.flags)


def test_generic_flat_dr_off_at_zero_stacks():
    from kb.graph.defense import ehp_package

    r = ehp_package([], stacks=0, base_flat_dr=0.2)
    assert r.ehp_multiplier == 1.0
    assert any("OFF" in a for a in r.assumptions)


def test_resolve_base_is_armor_not_dr():
    """KILL #1 regression pin: the 25% base is ARMOR [data: buff tooltip
    'Armor increased by ... Direct damage consumes a stack'] — the module
    must not export any Resolve flat-DR constant."""
    import kb.graph.defense as defense

    assert hasattr(defense, "RESOLVE_BASE_ARMOR_PCT")
    assert not hasattr(defense, "RESOLVE_BASE_FLAT_DR")


def test_resource_pool_derivation():
    """Per-resource pools [issue #42]: base [game-known] + flat bonuses
    [data] x2 Selig [maxroll-desc]; unknown class bases refuse to guess."""
    from kb.graph.defense import resource_pool

    pool, notes = resource_pool("Barbarian", 70.0, selig=True)
    assert pool == 340.0
    assert any("doubled" in n for n in notes)
    pool2, _ = resource_pool("Barbarian", 70.0, selig=False)
    assert pool2 == 170.0
    none_pool, notes3 = resource_pool("Spiritborn", 10.0)
    assert none_pool is None and "underivable" in notes3[0]


def test_selig_shield_reports_scenarios_not_guesses():
    from kb.graph.defense import selig_shield_ehp

    out = selig_shield_ehp(340.0)
    assert out["life_after_selig"] == 0.25
    assert "UNRESOLVED" in str(out["note"])
    assert out["raw_absorbed_per_pool_point_at_r75"] == 4.0
