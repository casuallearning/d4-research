"""Slot legality derivation (self-skips without data sources)."""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.sync_maxroll import DATA_PATH

pytestmark = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(), reason="data sources missing"
)


def test_op_temper_budget_reproduces_phils_eight():
    """Offensive group → weapons+gloves+amulet+rings; Barb arsenal (4) makes
    the calibrated budget of 8 a DERIVED number."""
    from kb.graph.slots import temper_slot_budget

    n, prov = temper_slot_budget(
        "Tempered_Generic_Overpower_DamagePerStack_Tier3", "Barbarian"
    )
    assert n == 8
    assert "manual-group(Offensive)" in prov
    assert "[game-known]" in prov  # weapon counts honestly tagged


def test_per_class_budgets_differ():
    from kb.graph.slots import temper_slot_budget

    op = "Tempered_Generic_Overpower_DamagePerStack_Tier3"
    assert temper_slot_budget(op, "Sorcerer")[0] == 6
    assert temper_slot_budget(op, "Rogue")[0] == 7
    assert temper_slot_budget(op, "Spiritborn")[0] == 5  # all-2H class
    assert temper_slot_budget(op, "Paladin")[0] == 6  # 1 weapon + shield


def test_pair_allocation_respects_shared_labels():
    """The amulet lives in every non-weapon group — joint allocation must not
    double-book it (PR #35 review D1)."""
    from kb.graph.slots import pair_allocation

    p_n, c_n = pair_allocation(
        "Tempered_Generic_DamageWhenSpendingResolve_Tier3",
        "Tempered_Generic_ResolveStacks_Tier3",
        "Spiritborn",
    )
    assert (p_n, c_n) == (5, 3)  # payoff takes amulet; cap gets helm/chest/legs


def test_weapon_singular_manuals_derive():
    """150 manuals use _Weapon_ (singular) vs the gam group's plural —
    must map, not fall back (PR #35 review D3)."""
    from kb.graph.slots import temper_group

    from kb.graph.tempers import _manual_gates
    weapon_affixes = [
        a for a, gates in _manual_gates().items()
        if any("_Weapon_" in g.recipe_name for g in gates)
    ]
    assert weapon_affixes
    assert temper_group(weapon_affixes[0]) == "Weapons"


def test_defensive_group_disjoint_from_offensive():
    from kb.graph.slots import temper_group

    assert temper_group("Tempered_Generic_ResolveStacks_Tier3") == "Defensive"
    assert temper_group("Tempered_Generic_DamageWhenSpendingResolve_Tier3") == "Offensive"


def test_underivable_returns_none_not_guess():
    from kb.graph.slots import temper_slot_budget

    n, prov = temper_slot_budget("Not_A_Real_Temper", "Barbarian")
    assert n is None and prov == "group-underivable"
