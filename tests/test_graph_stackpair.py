"""Per-stack × max-stack pairing (pipeline loop #2).

The gap (KB lesson id 1, patch 3.1.0): pricing a per-stack coefficient and its
max-stack count as two INDEPENDENT scalars makes inverse paired moves look like
huge buffs/nerfs. Two real cases are drift-pinned here:

- Paladin_Oath_Judgement: SF_5 0.08 -> 0.8 (+900%!) paired with SF_6 10 -> 1;
  product PRESERVED (0.08x10 = 0.8x1 = 0.8) -- a WASH, not a buff.
- Duelist legendary_barb_005_x2: per-stack 0.045+ramp x arStaticValues cap 10;
  correct price is the PRODUCT (~0.45-0.65 of weapon damage), not per-stack.

The pure-unit tests (product delta, negative control, symbolic skip) need no
d4data; the detection + affix pricing tests read primary data and self-skip
without the vendor clone, matching test_graph_reprice.py's SHA-pinned style.
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.graph.model import PowerNode
from kb.graph.stackpair import StackPair, product_delta_detail


def _power(name: str, sfs: dict[int, str]) -> PowerNode:
    """A minimal PowerNode carrying just script_formulas -- enough for the
    reprice delta path, which diffs SF strings."""
    return PowerNode(
        sno_id=0,
        name=name,
        primary_tag=None,
        tags=(),
        damage_type=None,
        uses_weapon_expertise=False,
        overkill_stacked=False,
        class_scalar_raw=None,
        payloads=[],
        script_formulas=dict(sfs),
        buffs=[],
        resource_costs=[],
        linked_passives=(),
    )


# --------------------------------------------------------------------------
# pure unit: the product-delta reporting rule (no d4data)
# --------------------------------------------------------------------------

_OATH_PAIR = StackPair(
    source_power="P",
    per_stack_sf=5,
    max_stack_sf=6,
    consumer_power="C",
    provenance="test",
)


def test_both_members_changed_reports_product_wash():
    """The Oath shape: SF_5 0.08->0.8 with SF_6 10->1 is a WASH (net x1.0),
    reported as ONE product line -- NOT +900% + -90%."""
    old = _power("P", {5: "0.08", 6: "10"})
    new = _power("P", {5: "0.8", 6: "1"})
    detail = product_delta_detail(_OATH_PAIR, old, new)
    assert detail is not None
    assert "0.08x10 -> 0.8x1" in detail
    assert "product 0.8 -> 0.8" in detail
    assert "net x1.00 (wash)" in detail
    assert "900" not in detail  # the masquerading number never appears


def test_genuine_rescale_reports_ratio():
    """A real net change (not a wash) is still one product line with the ratio
    -- product-reporting collapses the pair, it doesn't hide movement."""
    old = _power("P", {5: "0.1", 6: "10"})  # product 1.0
    new = _power("P", {5: "0.4", 6: "5"})  # product 2.0
    detail = product_delta_detail(_OATH_PAIR, old, new)
    assert detail is not None
    assert "product 1 -> 2" in detail
    assert "net x2.00 (rescale)" in detail


def test_negative_control_single_member_change_not_paired():
    """Only the per-stack SF moved (cap unchanged): NOT a paired move -> no
    product line, the raw scalar delta must survive downstream."""
    old = _power("P", {5: "0.08", 6: "1"})
    new = _power("P", {5: "0.8", 6: "1"})
    assert product_delta_detail(_OATH_PAIR, old, new) is None


def test_symbolic_member_not_multiplied():
    """A non-numeric SF value can't be multiplied -> fall back to raw scalar
    deltas (no invented arithmetic on formula strings)."""
    old = _power("P", {5: "0.08", 6: "SF_3 + 1"})
    new = _power("P", {5: "0.8", 6: "SF_3 + 2"})
    assert product_delta_detail(_OATH_PAIR, old, new) is None


def test_missing_member_no_pair():
    old = _power("P", {5: "0.08"})  # cap SF absent
    new = _power("P", {5: "0.8"})
    assert product_delta_detail(_OATH_PAIR, old, new) is None


# --------------------------------------------------------------------------
# reprice delta path: pairing folds the two SF entries into one (no d4data)
# --------------------------------------------------------------------------


def test_mechanic_delta_folds_pair_into_stack_pair_entry():
    """_mechanic_delta with the pair emits ONE stack_pair entry and SUPPRESSES
    the two independent script_formula entries; without the pair it emits both
    (backward-compatible default)."""
    from kb.graph.reprice import _mechanic_delta

    old = _power("Paladin_Oath_Judgement", {5: "0.08", 6: "10"})
    new = _power("Paladin_Oath_Judgement", {5: "0.8", 6: "1"})

    paired = _mechanic_delta(old, new, [_OATH_PAIR])
    changes = [e.change for e in paired]
    assert changes == ["stack_pair"]
    assert "net x1.00 (wash)" in paired[0].detail

    unpaired = _mechanic_delta(old, new, ())
    assert sorted(e.change for e in unpaired) == ["script_formula", "script_formula"]


def test_mechanic_delta_negative_control_keeps_raw_scalar():
    """Pair present but only one member moved: the raw script_formula delta is
    kept (nothing suppressed, nothing folded)."""
    from kb.graph.reprice import _mechanic_delta

    old = _power("P", {5: "0.08", 6: "1"})
    new = _power("P", {5: "0.8", 6: "1"})
    entries = _mechanic_delta(old, new, [_OATH_PAIR])
    assert [e.change for e in entries] == ["script_formula"]
    assert "SF_5: '0.08' -> '0.8'" in entries[0].detail


def test_ratio_cap_pair_would_fabricate_a_product_if_detected():
    """WHY the detector must reject ratio-derived caps (PR #77 rev-2). Impale's
    buff caps via a RATIO `SF_2 / SF_1` -> the pre-hardening detector emitted a
    bogus pair (per=SF_18, cap=SF_19). Had it survived, a both-changed
    (SF_18 5->4, SF_19 8->6) would fabricate a `net x0.60` product AND suppress
    the two real deltas. This documents the hazard; detection now prevents the
    pair from ever existing (see test_ratio_caps_rejected_by_detection)."""
    bogus = StackPair(
        source_power="Paladin_Impale",
        per_stack_sf=18,
        max_stack_sf=19,
        consumer_power="Paladin_Impale_Variant_A_Passive",
        provenance="synthetic-hazard",
    )
    old = _power("Paladin_Impale", {18: "5", 19: "8"})
    new = _power("Paladin_Impale", {18: "4", 19: "6"})
    detail = product_delta_detail(bogus, old, new)  # 5x8=40 -> 4x6=24
    assert detail is not None and "net x0.60 (rescale)" in detail  # the bug, shown


def test_import_map_requires_bare_reference_not_scaled():
    """PR #77 rev-2: only a formula that is EXACTLY a cross-power reference is a
    passthrough import. A scaled/derived formula (`... * 0.5`, `SF_14 * ...`)
    must be excluded -- else it fabricates pairs and suppresses real deltas."""
    from kb.graph.stackpair import _import_map

    consumer = _power(
        "C",
        {
            0: 'PowerTag.X."Script Formula 5"',  # bare -> imported
            1: 'PowerTag.X."Script Formula 6" * 0.5',  # scaled -> excluded
            2: 'SF_14 * PowerTag.X."Script Formula 4"',  # derived -> excluded
            3: '  PowerTag.X."Script Formula 7"  ',  # whitespace-padded bare -> imported
        },
    )
    assert _import_map(consumer) == {0: ("X", 5), 3: ("X", 7)}


# --------------------------------------------------------------------------
# primary-data detection + pricing (self-skips without d4data)
# --------------------------------------------------------------------------

pytestmark_d4 = pytest.mark.skipif(
    not have_d4data(), reason="vendor/d4data not present"
)


@pytestmark_d4
def test_oath_pair_detected_from_consumer_wiring():
    """Oath's own buff caps at 1 -- the pair is only visible through the
    consumer Paladin_Sub_Judgement (SF_18=Oath SF_5 per-stack, SF_19=Oath SF_6
    wired as a buff tMaxStackCount)."""
    from kb.graph.d4data import POWER_DIR
    from kb.graph.powers import parse_power_file
    from kb.graph.stackpair import detect_pairs_via_consumer

    sub = parse_power_file(POWER_DIR / "Paladin_Sub_Judgement.pow.json")
    pairs = detect_pairs_via_consumer(sub)
    oath = [p for p in pairs if p.source_power == "Paladin_Oath_Judgement"]
    assert oath, "Oath per-stack x max-stack pair not detected via consumer"
    assert oath[0].per_stack_sf == 5
    assert oath[0].max_stack_sf == 6


@pytestmark_d4
def test_index_keys_pair_by_source_power():
    from kb.graph.stackpair import build_power_pair_index

    index = build_power_pair_index()
    assert "Paladin_Oath_Judgement" in index


@pytestmark_d4
def test_ratio_caps_rejected_by_detection():
    """PR #77 rev-2 hardening: the three ratio-capped powers yield NO pairs
    (rule 1: a `SF_a / SF_b` tMaxStackCount is one computed cap, not two). The
    reprice therefore reports Impale's SF_18/SF_19 as independent scalars, not
    a fabricated product. HolyShock keeps ONLY its genuine single-SF cap
    (SF_4 -> src SF_20), and Oath is untouched."""
    from kb.graph.d4data import POWER_DIR
    from kb.graph.powers import parse_power_file
    from kb.graph.reprice import _mechanic_delta
    from kb.graph.stackpair import detect_power_pairs

    for ratio_power in ("Paladin_Impale", "X1_Sorcerer_Familiar"):
        assert detect_power_pairs(ratio_power) == [], f"{ratio_power} ratio pair leaked"
    # Warlock_Demon_Wall's single cap is fractional (0.02) -> rule 3 rejects it
    assert detect_power_pairs("Warlock_Demon_Wall") == []
    holy = detect_power_pairs("Paladin_HolyShock_Aura")
    assert [(p.per_stack_sf, p.max_stack_sf) for p in holy] == [(19, 20)]
    assert [(p.per_stack_sf, p.max_stack_sf) for p in detect_power_pairs(
        "Paladin_Oath_Judgement"
    )] == [(5, 6)]

    # the reprice consequence: Impale's paired SFs report independently
    impale = parse_power_file(POWER_DIR / "Paladin_Impale.pow.json")
    old = _power("Paladin_Impale", {**impale.script_formulas, 18: "5", 19: "8"})
    new = _power("Paladin_Impale", {**impale.script_formulas, 18: "4", 19: "6"})
    entries = _mechanic_delta(old, new, detect_power_pairs("Paladin_Impale"))
    assert not any(e.change == "stack_pair" for e in entries)
    sf_deltas = {e.detail.split(":")[0] for e in entries if e.change == "script_formula"}
    assert "SF_18" in sf_deltas and "SF_19" in sf_deltas


@pytestmark_d4
def test_hardened_index_count_and_single_cap_invariant():
    """After rev-2 hardening the index holds 17 pairs (6 false pairs removed:
    Impale x2, Familiar x2, HolyShock ratio x1, Demon_Wall 0.02 x1). INVARIANT:
    every survivor's cap SF traces to a SINGLE-SF tMaxStackCount in its
    consumer (no ratio operands masquerading as caps)."""
    import re

    from kb.graph.d4data import POWER_DIR
    from kb.graph.powers import parse_power_file
    from kb.graph.stackpair import (
        _buff_maxstack_formulas,
        _import_map,
        build_power_pair_index,
    )

    index = build_power_pair_index()
    assert sum(len(v) for v in index.values()) == 17

    sf_ref = re.compile(r"\bSF_(\d+)\b")
    for src, pairs in index.items():
        for pair in pairs:
            consumer = parse_power_file(POWER_DIR / f"{pair.consumer_power}.pow.json")
            imports = _import_map(consumer)
            cap_consumer_sfs = {
                c for c, (s, i) in imports.items()
                if s == src and i == pair.max_stack_sf
            }
            single_sf_cap = any(
                len({int(m.group(1)) for m in sf_ref.finditer(f)}) == 1
                and {int(m.group(1)) for m in sf_ref.finditer(f)} & cap_consumer_sfs
                for f in _buff_maxstack_formulas(pair.consumer_power)
            )
            assert single_sf_cap, f"{src} SF_{pair.max_stack_sf}: cap not single-SF"


@pytestmark_d4
def test_oath_reprice_is_a_wash_against_real_history():
    """Drift-pin: parse Oath at the 3.0.1 SHA (real old values SF_5=0.08,
    SF_6=10), diff against HEAD (0.8, 1) WITH the detected pair -> exactly one
    stack_pair wash entry, and NO independent SF_5/SF_6 script_formula lines.
    Self-skips if the vendor clone can't reach the SHA (reflog GC)."""
    from kb.graph.d4data import POWER_DIR
    from kb.graph.powers import parse_power_file
    from kb.graph.reprice import _mechanic_delta, _parse_at_ref, resolve_ref
    from kb.graph.stackpair import detect_power_pairs

    old_sha = "57c2a30353"
    if resolve_ref(old_sha) is None:
        pytest.skip(f"vendor clone can't reach {old_sha}")
    path = "json/base/meta/Power/Paladin_Oath_Judgement.pow.json"
    old = _parse_at_ref(path, old_sha)
    assert old is not None
    # the drift-pin: these are the REAL 3.0.1 values the wash rests on
    assert old.script_formulas[5] == "0.08"
    assert old.script_formulas[6] == "10"
    new = parse_power_file(POWER_DIR / "Paladin_Oath_Judgement.pow.json")
    assert new.script_formulas[5] == "0.8"
    assert new.script_formulas[6] == "1"

    pairs = detect_power_pairs("Paladin_Oath_Judgement")
    entries = _mechanic_delta(old, new, pairs)
    stack_pairs = [e for e in entries if e.change == "stack_pair"]
    assert len(stack_pairs) == 1
    assert "net x1.00 (wash)" in stack_pairs[0].detail
    # the masquerading independent scalars must be gone
    assert not any(
        e.change == "script_formula" and ("SF_5:" in e.detail or "SF_6:" in e.detail)
        for e in entries
    )


@pytestmark_d4
def test_duelist_affix_priced_as_per_stack_times_cap():
    """Duelist rework: correct price is per-stack x static cap, NOT per-stack
    alone. 0.045+ramp per stack x 10 cap = 0.45-0.65 of weapon damage across
    the legendary-rank range; per-stack alone (0.045) is ~10x too small."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries
    from kb.graph.stackpair import detect_affix_pair, price_affix_pair

    formulas = attribute_formula_entries()
    duelist = parse_affix_file(
        AFFIX_DIR / "legendary_barb_005_x2.aff.json", formulas
    )
    pair = detect_affix_pair(duelist)
    assert pair is not None
    assert pair.cap_value == 10.0
    assert pair.cap_static_index == 0
    assert pair.per_stack_attr_id == 1173

    # per_stack x cap at each rank -- exact expected products (0.045+ramp) x 10.
    # pytest.approx, not a hand-rolled epsilon: rank-1 is 0.4499...96 in platform
    # float math and a bare `>= 0.45` is flaky (PR #77 rev-2).
    expected = {1: 0.45, 10: 0.54, 20: 0.64}
    for rank in (1, 10, 20):
        priced = price_affix_pair(duelist, legendary_rank=rank)
        assert priced is not None
        product, per_stack, cap = priced
        assert cap == 10.0
        assert product == pytest.approx(expected[rank], abs=1e-6)  # in [0.45, 0.65]
        # the pairing is load-bearing: per-stack alone drastically under-prices
        assert per_stack < 0.1 < product


@pytestmark_d4
def test_gbid_driven_coefficient_resolves_from_ranges():
    """A gbid-driven affix's coefficient formula lives in ValueSpec.ranges, NOT
    the `gbid` entry NAME (PR #77 rev-2). No REAL affix has both the stack-pair
    shape and a gbid coefficient (all 78 are inline), so this reuses Duelist's
    real passive-power cap wiring with a synthetic gbid attribute: detection
    must price from the range formula (0.05), never the entry name."""
    from kb.graph.model import AffixAttribute, AffixNode, ValueRange, ValueSpec
    from kb.graph.stackpair import detect_affix_pair, price_affix_pair

    gbid_attr = AffixAttribute(
        attr_id=1173,
        attr_name="Affix_Value_1",
        n_param=-1,
        value=ValueSpec(
            kind="gbid",
            inline_formula="0",  # gbid attrs carry a placeholder inline '0'
            gbid="FakeGbidEntryName",  # a NAME, never evaluable
            ranges=(ValueRange(item_power_start=1, formula="0.05", lo=0.05, hi=0.05),),
        ),
    )
    syn = AffixNode(
        sno_id=0,
        name="legendary_barb_005_x2",  # so it finds the real single-SF static cap
        attributes=[gbid_attr],
        classes=(),
        item_labels=(),
        is_tempered=False,
        affix_type_raw=None,
        magic_type_raw=None,
        conditions=(),
        passive_power="legendary_barb_005_x2",
        family=None,
        item_power_min=None,
        item_power_max=None,
        static_values=(10,),
    )
    pair = detect_affix_pair(syn)
    assert pair is not None
    assert pair.per_stack_formula == "0.05"  # the range, NOT "FakeGbidEntryName"
    priced = price_affix_pair(syn)
    assert priced is not None
    product, per_stack, cap = priced
    assert (per_stack, cap) == (0.05, 10.0)
    assert product == pytest.approx(0.5)
