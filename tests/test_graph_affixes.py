"""Affix pass over the real d4data files (self-skips when the clone is absent)."""

from __future__ import annotations

import collections
import json

import pytest

from kb.graph.d4data import (
    AFFIX_DIR,
    CLASS_INDEX,
    attribute_formula_entries,
    have_d4data,
)
from kb.graph.affixes import build_affix_nodes, parse_affix_file

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def barb_pass():
    return build_affix_nodes(class_filter="Barbarian")


def test_class_index_order():
    """Re-derive the fAllowedForPlayerClass index order from class-named
    filenames; CLASS_INDEX must match the majority vote for every class."""
    name_tags = {
        "_Sorc": "Sorcerer",
        "_Druid": "Druid",
        "_Barb": "Barbarian",
        "_Rogue": "Rogue",
        "_Necro": "Necromancer",
        "_Spiritborn": "Spiritborn",
        "_Paladin": "Paladin",
        "_Warlock": "Warlock",
    }
    tally: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for path in AFFIX_DIR.glob("*.aff.json"):
        hits = [cls for tag, cls in name_tags.items() if tag in path.name]
        if len(hits) != 1:
            continue
        arr = json.loads(path.read_text()).get("fAllowedForPlayerClass") or []
        set_idx = [i for i, v in enumerate(arr) if v]
        if len(set_idx) == 1:
            tally[hits[0]][set_idx[0]] += 1

    for cls, counter in tally.items():
        majority_idx, majority_n = counter.most_common(1)[0]
        assert counter.total() > 50, f"{cls}: sample too small to trust"
        assert majority_n / counter.total() > 0.95, f"{cls}: no consensus {counter}"
        assert CLASS_INDEX[majority_idx] == cls, (
            f"{cls}: majority index {majority_idx} maps to "
            f"{CLASS_INDEX[majority_idx]} in CLASS_INDEX"
        )


def test_class_index_order_via_attribute_names():
    """Independent evidence path (breaks the filename circularity): affixes
    whose ATTRIBUTE name is class-prefixed (Necro_*, Paladin_*, ...) must set
    the matching array slot."""
    prefixes = {
        "Sorcerer_": "Sorcerer",
        "Druid_": "Druid",
        "Barbarian_": "Barbarian",
        "Rogue_": "Rogue",
        "Necro_": "Necromancer",
        "Spiritborn_": "Spiritborn",
        "Paladin_": "Paladin",
        "Warlock_": "Warlock",
    }
    tally: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for path in AFFIX_DIR.glob("*.aff.json"):
        raw = json.loads(path.read_text())
        arr = raw.get("fAllowedForPlayerClass") or []
        set_idx = [i for i, v in enumerate(arr) if v]
        if len(set_idx) != 1:
            continue
        for entry in raw.get("ptItemAffixAttributes") or []:
            name = (entry.get("tAttribute") or {}).get("__eAttribute_name__") or ""
            for prefix, cls in prefixes.items():
                if name.startswith(prefix):
                    tally[cls][set_idx[0]] += 1

    assert len(tally) >= 4, f"too few classes evidenced: {dict(tally)}"
    for cls, counter in tally.items():
        majority_idx, _ = counter.most_common(1)[0]
        assert CLASS_INDEX[majority_idx] == cls, f"{cls}: {dict(counter)}"


def test_banished_lord_charm_node():
    """The KNOWN_GAPS 7.6 anchor: charm form parses with the PityBonus roll."""
    path = AFFIX_DIR / "Talisman_Charm_Affix_Amulet_Unique_Generic_101.aff.json"
    node = parse_affix_file(path, attribute_formula_entries())
    assert node.sno_id == 2586416
    assert node.passive_power == "Amulet_Unique_Generic_101"
    [attr] = node.attributes
    # attribute-ID enum renumbered in 3.1.0.72592 (S14 schema shift 1170 -> 1173,
    # pervasive across the affix corpus); attr_name/formula unchanged
    assert attr.attr_id == 1173
    assert attr.value.kind == "inline"
    assert attr.value.inline_formula == (
        "FloatRandomRangeWithIntervalUniqueAffixPityBonus(6, 6, 12)"
    )


def test_overpower_temper_resolves_via_gbid():
    path = AFFIX_DIR / "Tempered_Generic_Overpower_DamagePerStack_Tier1.aff.json"
    node = parse_affix_file(path, attribute_formula_entries())
    assert node.is_tempered
    [attr] = node.attributes
    assert attr.value.kind == "gbid"
    assert attr.value.gbid == "TemperedAffix_AdditiveDamage_OverpowerStack_Magic"
    [rng] = attr.value.ranges
    # 3.1.0.72592 nerfed + retyped this temper roll: RandomInt(2,4)/100 (max 4%)
    # -> RandomFloat(0.7,1.5)/100 (max 1.5%). Primary source: AttributeFormulas
    # TemperedAffix_AdditiveDamage_OverpowerStack_Magic.
    assert rng.formula == "RandomFloat(0.7,1.5)/100"
    assert rng.item_power_start == 0


def test_gbid_wins_over_inline_designer_default():
    """PR #13 review defect 1: CoreStat_StrengthPercent has inline '.02'
    (flat default) AND an IP-scaled gbid roll — the gbid must be authoritative
    and the inline retained for cross-checks."""
    path = AFFIX_DIR / "CoreStat_StrengthPercent.aff.json"
    node = parse_affix_file(path, attribute_formula_entries())
    [attr] = node.attributes
    assert attr.value.kind == "gbid"
    assert attr.value.gbid == "AffixInversePercentage0.5x"
    assert attr.value.ranges, "gbid must resolve to item-power ranges"
    assert attr.value.inline_formula == ".02"  # kept, not authoritative
    assert "inline_and_gbid_both_present" in node.issues


def test_barb_pass_coverage(barb_pass):
    """No-silent-caps: the pass must parse nearly everything it keeps, and the
    Barb+generic universe must be substantial."""
    nodes, report = barb_pass
    assert report.parse_errors == 0
    assert report.parsed == len(nodes)
    assert report.parsed > 2000, report.summary()
    # filtered + parsed accounts for every file
    assert report.parsed + report.filtered_out_by_class + report.parse_errors == (
        report.total_files
    )
    # value-source extraction must succeed for the overwhelming majority
    no_value = report.issue_counts.get("attribute_without_value_source", 0)
    assert no_value / report.parsed < 0.05, report.summary()
    # the all-zero class-array population is surfaced, not hidden
    assert report.issue_counts.get("unrestricted_at_affix_layer", 0) > 100


def test_barb_pass_includes_generic_excludes_other_class(barb_pass):
    nodes, _ = barb_pass
    by_name = {n.name: n for n in nodes}
    assert "Talisman_Charm_Affix_Amulet_Unique_Generic_101" in by_name  # unrestricted
    barb_only = [n for n in nodes if n.classes == ("Barbarian",)]
    assert len(barb_only) > 100
    # concrete exclusion: this file's array sets ONLY the Sorcerer slot
    assert "1HDagger_Unique_Sorc_100_x2" not in by_name
