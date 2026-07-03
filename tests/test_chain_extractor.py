"""Roadmap #2a: chain emitter (scan_damage_mult_chains) + role classification.

Emits EVERY damage-mult bracket per affix (not just the first), collapses 'up to
[F]' ramp ceilings into the base mult, excludes crit-CHANCE brackets, and tags
each mult's combine-role (base/stack/alternate/supersede). The compat shim
scan_damage_mults() returns the chain HEAD per affix, identical to the pre-chain
behavior — so 2a moves NO scores (consumers still read the head). The
scope→power resolution + decompose integration are 2b/2c. Self-skips w/o d4data.
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


def test_shim_equals_chain_head():
    """The no-score-move guarantee: scan_damage_mults (what consumers read) is
    exactly the head of each emitted chain. If this drifts, 2a leaked into scoring."""
    from kb.graph.descshapes import scan_damage_mults, scan_damage_mult_chains

    single = scan_damage_mults()
    chains = scan_damage_mult_chains()
    assert set(single) == set(chains)
    assert all(single[n] is chains[n][0] for n in single)


def test_ramp_ceiling_not_emitted_as_second_mult():
    """'base [x] … up to [ceiling]' is ONE mult — the ceiling bracket must NOT
    become a second chain entry; it lands on the base mult's ramp_ceiling."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    for name in ("legendary_generic_126", "Ring_Unique_Generic_101"):
        if name in chains:
            chain = chains[name]
            assert len(chain) == 1, f"{name}: ramp ceiling emitted as a 2nd mult"
            assert chain[0].ramp_ceiling, f"{name}: ramp_ceiling not captured"


def test_crit_chance_bracket_excluded():
    """A |%x| bracket whose clause is Critical Strike CHANCE is not a damage
    mult — the chain keeps only the crit-DAMAGE bracket (no phantom chance mult)."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    for name in ("Ring_Unique_Sorc_103_x2", "legendary_paladin_040"):
        if name in chains:
            assert len(chains[name]) == 1, f"{name}: crit-chance bracket leaked into the chain"


def test_genuine_stack_and_alternate_roles():
    """Distinct co-applying mults are tagged 'stack' (product); a mutually-
    exclusive 'instead' branch is tagged 'alternate' (max, not product)."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    # genuine stack: two distinct mults that both apply
    for name in ("legendary_necro_104", "Gloves_Unique_Barb_100_x2"):
        if name in chains and len(chains[name]) >= 2:
            assert chains[name][0].chain_role == "base"
            assert all(m.chain_role == "stack" for m in chains[name][1:]), f"{name}: expected stack roles"
    # mutually-exclusive alternate
    alt = chains.get("S05_BSK_Malignant_Generic_002")
    if alt and len(alt) >= 2:
        assert any(m.chain_role == "alternate" for m in alt), "expected an 'alternate' role on the 'instead' branch"


def test_mutually_exclusive_condition_is_alternate_not_stack():
    """PR #67 review defect #2 (the OVER-count risk): complementary conditions
    ('active Minions' vs 'no active Minions') must be 'alternate' (max), not
    'stack' (product) — else 2c would multiply a mult that only ever applies once."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chain = scan_damage_mult_chains().get("S05_BSK_Malignant_Necro_001")
    if chain and len(chain) >= 2:
        assert any(m.chain_role == "alternate" for m in chain), "exclusive minion-state pair mislabeled stack"


def test_supersede_pair_is_reachable_with_higher_value():
    """PR #67 review defect #1: the 'this bonus increases to [F] against X' second
    bracket (no trailing 'damage' noun, missed by the clause grammar) must be
    emitted as a 'supersede' mult carrying the HIGHER conditional value — else 2c
    drops it and under-counts."""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    supersede = [n for n, v in chains.items() if any(m.chain_role == "supersede" for m in v)]
    assert len(supersede) >= 3, f"supersede role unreachable/under-detected: {supersede}"
    for name in ("legendary_rogue_011", "legendary_spiritborn_018_x1"):
        chain = chains.get(name)
        if chain:
            sup = [m for m in chain if m.chain_role == "supersede"]
            assert sup and sup[0].formula != chain[0].formula, f"{name}: supersede value not the higher bracket"


def test_multi_mult_chains_present_but_bounded():
    """Sanity census: a handful of affixes carry 2+ damage mults; the vast
    majority are single. (Most 'multi-bracket' affixes collapse via ramp /
    crit-chance exclusion — genuine chains are rare, per the 8-class harvest.)"""
    from kb.graph.descshapes import scan_damage_mult_chains

    chains = scan_damage_mult_chains()
    multi = [n for n, v in chains.items() if len(v) > 1]
    assert 3 <= len(multi) < 30, f"multi-mult chain count drifted: {len(multi)}"
