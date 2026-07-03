"""Phase 5: build validator — checks against real d4data catalog.

These tests rely on vendor/d4data being present. They auto-skip if the dump
is not available (e.g. on a fresh clone without the submodule).
"""

from __future__ import annotations

import pytest

from kb import catalog
from kb.build import Build, ItemSpec
from kb.validate import validate


def _have_d4data() -> bool:
    return any(True for _ in catalog.items())


pytestmark = pytest.mark.skipif(not _have_d4data(), reason="vendor/d4data not present")


def test_class_index_order_is_deterministic():
    order = catalog.class_index_order()
    assert len(order) >= 6  # at least the original D4 classes
    # Order is alphabetical-by-filename per loader convention.
    assert order == sorted(order)


def test_unknown_class_rejected():
    build = Build(class_="Witcher")
    report = validate(build)
    assert not report.valid
    rules = {e.rule for e in report.errors}
    assert "class_known" in rules


def test_empty_build_fails_slot_counts():
    # Pick a real class so class_known passes; fail on missing slots.
    build = Build(class_=catalog.class_index_order()[0])
    report = validate(build)
    assert not report.valid
    rules = {e.rule for e in report.errors}
    assert "slot_count" in rules
    assert "weapon_config" in rules


def test_two_amulets_fails_slot_count():
    klass = catalog.class_index_order()[0]
    # Find any real amulet item id.
    amulet_id = next(
        (
            iid
            for iid in catalog.items()
            if (catalog.item_slot(catalog.get_item(iid) or {}) == "Amulet")
        ),
        None,
    )
    if amulet_id is None:
        pytest.skip("no amulet found in catalog")

    build = Build(
        class_=klass,
        items=[
            ItemSpec(slot="Amulet", item_id=amulet_id),
            ItemSpec(slot="Amulet", item_id=amulet_id),
        ],
    )
    report = validate(build)
    assert not report.valid
    err = next((e for e in report.errors if e.rule == "slot_count" and e.slot == "Amulet"), None)
    assert err is not None, [e.to_dict() for e in report.errors]
    assert "expected 1, got 2" in err.message


def test_lenient_mode_demotes_errors_to_warnings():
    build = Build(class_="Witcher")
    report = validate(build, strict=False)
    assert report.valid
    assert any(w.rule == "class_known" for w in report.warnings)
    assert report.errors == []


def test_class_weapon_types_loads_from_d4data():
    """arWeaponExpertiseData parser should derive non-empty allowed sets per class."""
    barb_weapons = catalog.class_weapon_types("Barbarian")
    assert barb_weapons, "expected Barb to have weapon expertise data in PlayerClass JSON"
    # Barb has expertise in axes/swords/maces/polearms etc. — at least one of these
    assert any(w in barb_weapons for w in ["Axe", "Sword", "Mace", "Polearm"]), \
        f"Barb weapon types missing common entries: {barb_weapons}"


def test_weapon_class_expertise_rejects_wrong_class_weapon():
    """If we equip a Sorcerer-only weapon on a Barbarian, R3b (weapon_class_expertise) should fire."""
    klass = "Barbarian"
    barb_weapons = catalog.class_weapon_types(klass)
    sorc_weapons = catalog.class_weapon_types("Sorcerer")
    # Find a weapon type Sorc has but Barb doesn't (likely Wand or Staff)
    sorc_only = sorc_weapons - barb_weapons
    if not sorc_only:
        pytest.skip("no class-disjoint weapon types found for this rule test")
    bad_type = next(iter(sorc_only))
    # Find an item of that type
    bad_item_id = next(
        (
            iid
            for iid in catalog.items()
            if catalog.item_slot(catalog.get_item(iid) or {}) == bad_type
        ),
        None,
    )
    if not bad_item_id:
        pytest.skip(f"no item of type {bad_type!r} in catalog")
    build = Build(
        class_=klass,
        items=[ItemSpec(slot="Weapon_Main", item_id=bad_item_id)],
    )
    report = validate(build)
    rules = {e.rule for e in report.errors}
    assert "weapon_class_expertise" in rules, [e.to_dict() for e in report.errors]


def test_override_demotes_matching_error_to_warning(tmp_path):
    """validator override stored in lessons table should demote matching errors."""
    from kb.db import connect
    from kb.validate import load_overrides_from_db, record_override

    klass = "Witcher"  # known-bad class → will fire class_known
    conn = connect(tmp_path / "override_test.db")
    try:
        loader = lambda: load_overrides_from_db(conn)

        # First call without override (no loader passed): error fires
        report = validate(Build(class_=klass))
        assert any(e.rule == "class_known" for e in report.errors)

        # Record an override
        record_override(conn, rule="class_known", justification="testing override path")

        # Re-validate WITH the loader: should be demoted to warning
        report2 = validate(Build(class_=klass), overrides_loader=loader)
        assert not any(e.rule == "class_known" for e in report2.errors), [e.to_dict() for e in report2.errors]
        assert any(w.rule == "class_known" for w in report2.warnings)
        assert any("override:" in w.message for w in report2.warnings)
    finally:
        conn.close()


def test_unknown_item_id_flagged():
    klass = catalog.class_index_order()[0]
    build = Build(
        class_=klass,
        items=[ItemSpec(slot="Helm", item_id="NotARealItemEver_xyz")],
    )
    report = validate(build)
    rules = {e.rule for e in report.errors}
    assert "item_exists" in rules
