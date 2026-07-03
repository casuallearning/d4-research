"""Paragon pass against real d4data (self-skips without it)."""

from __future__ import annotations

import pytest

from kb.graph.buckets import DAMAGE_MULTIPLICATIVE, assign_bucket
from kb.graph.d4data import have_d4data
from kb.graph.paragon import build_paragon_layer

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def layer():
    return build_paragon_layer()


def test_pass_coverage_no_silent_caps(layer):
    parsed, report = layer
    assert report.parse_errors == 0
    placeholders = report.issue_counts.get("placeholder_file_skipped", 0)
    assert placeholders == 4  # one 'Axe Bad Data' per type
    assert report.total_files == report.parsed + report.parse_errors + placeholders
    assert len(parsed["glyph_affixes"]) > 300
    assert len(parsed["glyphs"]) > 150
    assert len(parsed["nodes"]) > 500
    assert len(parsed["boards"]) > 70
    # PR #17 review: with snoBonusPassivePower + node-bonus affixes read,
    # NO glyph affix is genuinely effect-less
    assert report.issue_counts.get("glyph_affix_without_effect", 0) == 0


def test_power_style_glyph_affixes_carry_their_power(layer):
    """PR #17 review defect 1: 159 glyph effects live in snoBonusPassivePower."""
    parsed, _ = layer
    with_power = [g for g in parsed["glyph_affixes"] if g.bonus_passive_power]
    assert len(with_power) > 140
    elite = next(
        (g for g in parsed["glyph_affixes"] if g.name == "DamageElite__Strength_Legendary"),
        None,
    )
    assert elite is not None and elite.bonus_passive_power


def test_rare_node_bonus_gating_is_visible(layer):
    """PR #17 review defect 2: rare-node bonus attributes are threshold-gated;
    the gating must be visible so scorers don't credit them unconditionally."""
    parsed, _ = layer
    rare = next(n for n in parsed["nodes"] if n.name == "Barbarian_Rare_001")
    assert rare.bonus_attr_indices, "gated-bonus indices missing"
    assert rare.threshold_selectors, "threshold selector dropped"
    assert max(rare.bonus_attr_indices) < len(rare.attributes)
    # corpus-wide: every rarity-3 node carries the gating structure
    rare_nodes = [n for n in parsed["nodes"] if n.rarity_raw == 3]
    assert len(rare_nodes) > 300
    assert all(n.bonus_attr_indices for n in rare_nodes)


def test_socket_and_gate_nodes_flagged(layer):
    parsed, _ = layer
    socket = next(n for n in parsed["nodes"] if n.has_socket)
    assert socket.name == "Generic_Socket"  # the corpus's single socket node
    gates = [n for n in parsed["nodes"] if n.is_gate]
    assert gates and all("Gate" in n.name for n in gates)


def test_glyph_legendary_mult_matches_phase_7_13(layer):
    """The per-glyph legendary mult bonus: 0.5% + 0.1%/level (KNOWN_GAPS
    Phase 7.13, derived from Maxroll last month) — now read from primary data,
    and its target attribute auto-classifies into the mult damage bucket."""
    parsed, _ = layer
    ga = next(
        g for g in parsed["glyph_affixes"] if g.name == "MultDmgPercentAll_Legendary"
    )
    assert ga.start_scalar == pytest.approx(0.005)
    assert ga.per_level_scalar == pytest.approx(0.001)
    [(attr_id, attr_name)] = ga.bonus_attrs
    assert attr_name == "Multiplicative_Damage_Percent_All_From_Skills"
    assert assign_bucket(attr_name).bucket == DAMAGE_MULTIPLICATIVE


def test_stat_conversion_glyph_affix(layer):
    """Seething/Dominate-style: source stat → destination damage attr."""
    parsed, _ = layer
    conv = next(
        g
        for g in parsed["glyph_affixes"]
        if g.name == "DamageBonus_Intelligence_Generic"
    )
    assert conv.conversions, "stat-conversion entries missing"
    assert conv.budget_formula == "ParagonGlyphAdditive_Rare_StatMain"
    assert conv.radius_candidate == 500  # raw unk_12a5abd — semantics OPEN
    assert conv.start_scalar == pytest.approx(1.5)


def test_glyph_class_gating_uses_class_index(layer):
    parsed, _ = layer
    glyph = next(
        g for g in parsed["glyphs"] if g.name == "Rare_001_Intelligence_Main"
    )
    assert glyph.classes == ("Sorcerer",)  # index 0 per derived CLASS_INDEX
    assert "MultDmgPercentAll_Legendary" in glyph.affix_names


def test_board_positions_are_data_not_inference(layer):
    """Boards: nWidth=21, 441 cells, position = (idx % w, idx // w)."""
    parsed, _ = layer
    board = next(b for b in parsed["boards"] if b.name == "Paragon_Barb_00")
    assert board.width == 21
    assert 50 < len(board.positions) < 200
    for (x, y), name in board.positions.items():
        assert 0 <= x < 21 and 0 <= y < 21
        assert name


def test_legendary_nodes_attach_powers(layer):
    parsed, _ = layer
    leg = next(
        n for n in parsed["nodes"] if n.name == "Barbarian_Legendary_001"
    )
    assert leg.passive_power == "Paragon_Barb_Legendary_001"
    stat = next(n for n in parsed["nodes"] if n.name == "Generic_Normal_Will")
    assert any(name == "Willpower_Core" for _, name, _ in stat.attributes)
    [spec] = [spec for _, name, spec in stat.attributes if name == "Willpower_Core"]
    assert spec.kind == "gbid" and spec.gbid == "ParagonNodeCoreStat_Normal"
