"""Power pass over the real d4data files (self-skips when the clone is absent)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import POWER_DIR, have_d4data, power_formula_tables
from kb.graph.powers import build_power_nodes, expand_sf, parse_power_file

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def whirlwind():
    return parse_power_file(POWER_DIR / "Barbarian_Whirlwind.pow.json")


def test_whirlwind_anchors(whirlwind):
    """Pin the schema-archaeology Layer 1 claims to the live file."""
    assert whirlwind.sno_id == 206435
    assert whirlwind.primary_tag == "Skill_Primary_Core"
    assert "Skill_Channeled" in whirlwind.tags
    assert "Search_ResourceFury" in whirlwind.tags
    assert whirlwind.uses_weapon_expertise
    assert whirlwind.damage_type == 0  # Physical
    assert whirlwind.script_formulas[0] == "1.65 * Table(34,sLevel)"
    payload0 = next(p for p in whirlwind.payloads if p.payload_id == 0)
    assert payload0.damage_formula == "SF_4"
    assert payload0.forced_damage_type == -1
    [cost] = whirlwind.resource_costs
    assert cost.type_raw == 1  # Fury
    assert cost.channel_cost is not None
    assert "Barbarian_Whirlwind_Passive" in whirlwind.linked_passives


def test_expand_sf_resolves_locally_and_names_externals(whirlwind):
    expanded, externals = expand_sf("SF_4", whirlwind.script_formulas)
    assert "1.65 * Table(34,sLevel)" in expanded
    assert "Table(…)" in externals
    assert "sLevel" in externals
    assert "Attacks_Per_Second_Total" in externals  # bare attribute ref


def test_expand_sf_surfaces_missing_and_empty_refs():
    expanded, externals = expand_sf("SF_99 + SF_1", {0: "2", 1: ""})
    assert "UNRESOLVED_SF_99" in expanded
    assert "unresolved:SF_99" in externals
    assert "empty:SF_1" in externals  # designer-blank ≠ missing


def test_expand_sf_externals_cover_nary_calls_and_qualified_refs():
    """PR #14 review D3: the externals contract must name n-ary calls,
    #qualified attributes, Mod flags, and quoted cross-refs."""
    sfs = {
        0: 'RandomInt(1,10) * Resource_Cur#Fury + Mod.Upgrade2 '
           '+ Affix.Amulet_Unique_Barb_100."Static Value 0"'
    }
    _, externals = expand_sf("SF_0", sfs)
    assert "RandomInt(…)" in externals
    assert "Resource_Cur#Fury" in externals
    assert "Mod.Upgrade2" in externals
    assert 'Affix.Amulet_Unique_Barb_100."Static Value 0"' in externals


def test_payload_buff_refs_join_on_dw_id():
    """PR #14 review D1+D2: refs live in tBuffToApply.dwBuffToUseDataID and
    join arBuffs on dwID (not dwBuffId). Every Barb payload buff ref must
    resolve to a buff in its own file."""
    nodes, _ = build_power_nodes(prefix="Barbarian_")
    total_refs = 0
    for node in nodes:
        buff_dw_ids = {b.dw_id for b in node.buffs}
        for payload in node.payloads:
            for ref in payload.buff_ids_applied:
                total_refs += 1
                assert ref != -1, f"{node.name}: unextracted buff ref"
                assert ref in buff_dw_ids, f"{node.name}: dangling buff ref {ref}"
    assert total_refs > 30  # 37 refs in the 2026-06-10 corpus


def test_table_34_is_skill_rank_bonus_matching_phase_7_14():
    """Cross-validation anchor: positional Table indexing reproduces the
    independently-derived rank-15 Whirlwind scalar (~4.21, KNOWN_GAPS 7.14)."""
    tables = power_formula_tables()
    entry = tables[34]
    assert entry["name"] == "SkillRankBonus"
    assert len(entry["values"]) == 151
    assert 1.65 * entry["values"][15] == pytest.approx(4.21, abs=0.01)


def test_rend_dot_extraction():
    rend = parse_power_file(POWER_DIR / "Barbarian_Rend.pow.json")
    dots = [b for b in rend.buffs if b.deals_dot]
    assert dots, "Rend must carry at least one DoT buff"
    assert all(b.dot_formula for b in dots)
    assert all(b.duration_formula for b in dots)


def test_barb_power_pass_coverage():
    nodes, report = build_power_nodes(prefix="Barbarian_")
    assert report.parse_errors == 0
    assert report.parsed == len(nodes) == report.total_files
    assert report.parsed > 100
    # every Barb payload carried a damage formula in the 2026-06-10 probe;
    # regressions here mean extraction broke, not data drift
    assert report.issue_counts.get("payload_without_damage_formula", 0) == 0, (
        report.summary()
    )
    # 45 of 107 Barb power files carry payloads (passives/buff-only don't)
    with_payloads = [n for n in nodes if n.payloads]
    assert len(with_payloads) > 40
