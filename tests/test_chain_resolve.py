"""Per-factor stack-owner resolution (chain extractor slice 1; roadmap #2 clear-time arm).

Three layers, mirroring test_cleartime_producer.py:

1. PURE tests drive `classify_factor_stack` + `resolve_owner` on SYNTHETIC
   StackSystem / EngineProfile / AffixStackPair instances (constructed directly — no
   d4data), so the whole four-way classification runs everywhere in CI, plus the
   FactorStackResolution invariants and the slice-2 projection seam onto
   chain.BuildChainFactor.
2. FIXTURE tests pin the resolver end-to-end against real affixes in the CI subset
   (Duelist cap-data-no-buff; Overpower resolved via the family-owner seam; a static
   stat → none; the non-granting-owner seam via an explicit owner) — these EXECUTE in
   CI against tests/fixtures/d4data_subset.
3. LOCAL-ONLY tests need the full corpus: the Banished-Lord named-engine pin (the
   charm's passive power is omitted from the subset, per conftest) and the two
   censuses (the catalog-wide resolution table + the deferred non-granting-owner
   population). Registered in tests/conftest.py / gated on have_full_d4data().

The honesty boundary (design §e slice 1): the owner is resolved from the family
owner / the affix's own passive power and NEVER guessed; a factor whose stack window
can't be derived is `not-resolvable` with a named reason, never a fabricated owner.
"""

from __future__ import annotations

import pytest

from kb.graph.chain import BuildChainFactor
from kb.graph.chain_resolve import (
    CLASSIFICATIONS,
    FactorStackResolution,
    classify_factor_stack,
    resolve_factor_stack,
    resolve_owner,
)
from kb.graph.cleartime import movement_resilience_of
from kb.graph.d4data import have_d4data, have_full_d4data
from kb.graph.engine import EngineProfile, StackSystem
from kb.graph.stackpair import AffixStackPair

_needs_d4data = pytest.mark.skipif(
    not have_d4data(), reason="vendor/d4data (or the CI fixture subset) not present"
)
_needs_full = pytest.mark.skipif(
    not have_full_d4data(),
    reason="requires full d4data corpus (census / named-engine pin; local-only)",
)


# ==========================================================================
# Synthetic building blocks (the same shapes test_cleartime_producer pins)
# ==========================================================================

# Banished-Lord spend engine [data]: 275 resource -> 4 stacks.
_BANISHED = EngineProfile("Amulet_Unique_Generic_101", 275.0, 4.0, "test")
# Overpower stack owner: 4s decaying window, hard-capped at 14 [data].
_OVERPOWER = StackSystem("Overpower_Power", base_cap=4.0, stack_duration=4.0, enforced_max=14)
# Resolve: a bInfinite stack buff — no time decay [data].
_RESOLVE = StackSystem("Resolve", base_cap=8.0, stack_duration=None, infinite_duration=True)
# Duelist: the cap lives in a static value read as tMaxStackCount (PR #88); stack_system
# finds NO evaluable stacking buff.
_DUELIST_PAIR = AffixStackPair(
    affix_name="legendary_barb_005_x2",
    per_stack_attr_id=1173,
    per_stack_formula="0.045",
    cap_static_index=0,
    cap_value=10.0,
    passive_power="legendary_barb_005_x2",
    provenance="test",
)
_DUELIST_SYSTEM = StackSystem(
    owner_power="legendary_barb_005_x2",
    base_cap=None,
    stack_duration=None,
    issues=["base cap not derivable", "no stacking buff (tMaxStackCount > 1) found"],
)
# a stacking buff whose window we couldn't read (enforced_max set, no tDuration, not bInfinite).
_BUFF_NO_WINDOW = StackSystem(
    owner_power="Mystery", base_cap=4.0, stack_duration=None, enforced_max=6.0,
    issues=["stack buff duration not locally evaluable"],
)
# an owner named but its power file is absent.
_MISSING_OWNER = StackSystem(
    owner_power="Absent_Power", base_cap=None, stack_duration=None,
    issues=["owner power file missing"],
)


# ==========================================================================
# PURE: owner resolution (§e slice 1 string half)
# ==========================================================================


def test_resolve_owner_explicit_wins():
    """An explicit stack_owner (nucleus family owner / caller-resolved non-granting
    owner) beats the affix's own passive power."""
    assert resolve_owner("its_own_power", stack_owner="Overpower_Power") == (
        "Overpower_Power", "explicit"
    )


def test_resolve_owner_falls_back_to_granted():
    assert resolve_owner("its_own_power") == ("its_own_power", "granted")


def test_resolve_owner_none_when_no_owner():
    assert resolve_owner(None) == (None, "none")
    assert resolve_owner("") == (None, "none")


# ==========================================================================
# PURE: the four-way classification (synthetic inputs, no d4data)
# ==========================================================================


def test_classify_resolved_generic_spend():
    """A finite decaying stack with no named engine → resolved / generic_spend, the
    stack window + cap carried, a spend-fed stacker (requires_refresh)."""
    res = classify_factor_stack(
        system=_OVERPOWER, engine=None, pair=None,
        owner_power="Overpower_Power", owner_source="explicit",
    )
    assert res.classification == "resolved"
    assert res.engine_binding == "generic_spend"
    assert res.engine_affix is None
    assert res.stack_duration == 4.0
    assert res.cap == 14 and res.enforced_max == 14
    assert res.requires_refresh is True and res.per_stack is True


def test_classify_resolved_named_engine():
    """The same finite stack driven by a calibrated spend EngineProfile → named, the
    engine's affix recorded (the Banished-Lord shape)."""
    res = classify_factor_stack(
        system=_OVERPOWER, engine=_BANISHED, pair=None,
        owner_power="Overpower_Power", owner_source="explicit",
        engine_affix="Amulet_Unique_Generic_101",
    )
    assert res.classification == "resolved"
    assert res.engine_binding == "named"
    assert res.engine_affix == "Amulet_Unique_Generic_101"
    assert res.stack_duration == 4.0


def test_classify_resolved_binfinite_holds_without_fill():
    """A bInfinite stack (Resolve) → resolved / engine none, no decay window, does not
    need a refresh (it holds)."""
    res = classify_factor_stack(
        system=_RESOLVE, engine=None, pair=None,
        owner_power="Resolve", owner_source="granted",
    )
    assert res.classification == "resolved"
    assert res.engine_binding == "none"
    assert res.infinite_duration is True
    assert res.stack_duration is None
    assert res.requires_refresh is False


def test_classify_cap_data_no_buff_is_the_duelist_shape():
    """A pair (cap in a static value) with no evaluable stacking buff → cap-data-no-buff:
    the ceiling is known, the decay window is not (never fabricated)."""
    res = classify_factor_stack(
        system=_DUELIST_SYSTEM, engine=None, pair=_DUELIST_PAIR,
        owner_power="legendary_barb_005_x2", owner_source="granted",
    )
    assert res.classification == "cap-data-no-buff"
    assert res.cap == 10.0
    assert res.stack_duration is None
    assert res.engine_binding == "generic_spend"
    assert res.per_stack is True


def test_classify_real_buff_beats_a_pair():
    """Precedence: when the owner ALSO owns a genuine stacking buff, `resolved` wins
    over the static-value cap (a real window beats an inferred ceiling)."""
    res = classify_factor_stack(
        system=_OVERPOWER, engine=None, pair=_DUELIST_PAIR,
        owner_power="Overpower_Power", owner_source="explicit",
    )
    assert res.classification == "resolved"
    assert res.stack_duration == 4.0


def test_classify_none_when_no_owner():
    """No engine, no pair, no owner → the factor owns no stack: static, engine none."""
    res = classify_factor_stack(
        system=None, engine=None, pair=None, owner_power=None, owner_source="none",
    )
    assert res.classification == "none"
    assert res.engine_binding == "none"
    assert res.requires_refresh is False and res.per_stack is False
    assert res.stack_duration is None and res.cap is None


def test_classify_none_when_granted_power_owns_no_stack():
    """A granted passive power that carries no stacking buff → still `none` (a static
    gear/aspect [x] that grants a plain damage passive), not not-resolvable."""
    plain = StackSystem(
        owner_power="Plain_Passive", base_cap=None, stack_duration=None,
        issues=["no stacking buff (tMaxStackCount > 1) found"],
    )
    res = classify_factor_stack(
        system=plain, engine=None, pair=None,
        owner_power="Plain_Passive", owner_source="granted",
    )
    assert res.classification == "none"
    assert res.engine_binding == "none"


def test_classify_not_resolvable_owner_file_missing():
    """An owner WAS named but its power file is absent → not-resolvable with a named
    reason; the owner is surfaced, never a guessed window."""
    res = classify_factor_stack(
        system=_MISSING_OWNER, engine=None, pair=None,
        owner_power="Absent_Power", owner_source="granted",
    )
    assert res.classification == "not-resolvable"
    assert res.reason is not None and "file missing" in res.reason
    assert res.owner_power == "Absent_Power"
    # conservative: treat as a decaying spend stacker so movement doesn't over-credit it
    assert res.engine_binding == "generic_spend"
    assert res.requires_refresh is True and res.stack_duration is None


def test_classify_not_resolvable_buff_without_window():
    """A real stacking buff whose tDuration is not evaluable (and not bInfinite) →
    not-resolvable: the ceiling is known but the decay clock escapes us."""
    res = classify_factor_stack(
        system=_BUFF_NO_WINDOW, engine=None, pair=None,
        owner_power="Mystery", owner_source="granted",
    )
    assert res.classification == "not-resolvable"
    assert res.reason is not None and "tDuration" in res.reason
    assert res.enforced_max == 6.0  # the known ceiling is retained
    assert res.stack_duration is None


def test_every_pure_classification_is_one_of_the_four():
    """Sanity: the four synthetic shapes cover exactly the four honest buckets."""
    cases = {
        classify_factor_stack(
            system=_OVERPOWER, engine=None, pair=None, owner_power="P", owner_source="explicit"
        ).classification,
        classify_factor_stack(
            system=_DUELIST_SYSTEM, engine=None, pair=_DUELIST_PAIR,
            owner_power="P", owner_source="granted",
        ).classification,
        classify_factor_stack(
            system=None, engine=None, pair=None, owner_power=None, owner_source="none"
        ).classification,
        classify_factor_stack(
            system=_MISSING_OWNER, engine=None, pair=None, owner_power="P", owner_source="granted"
        ).classification,
    }
    assert cases == set(CLASSIFICATIONS)


# ==========================================================================
# PURE: FactorStackResolution invariants (enforce what the docstring promises)
# ==========================================================================


def _valid(**over):
    base = dict(
        classification="none", owner_power=None, owner_source="none",
        per_stack=False, cap=None, stack_duration=None, infinite_duration=False,
        requires_refresh=False, engine_binding="none", engine_affix=None,
    )
    base.update(over)
    return FactorStackResolution(**base)


def test_invariant_unknown_classification_rejected():
    with pytest.raises(ValueError, match="unknown classification"):
        _valid(classification="maybe")


def test_invariant_unknown_owner_source_rejected():
    with pytest.raises(ValueError, match="unknown owner_source"):
        _valid(owner_source="hunch")


def test_invariant_owner_source_must_agree_with_owner_power():
    """'none' means no owner resolved; 'granted'/'explicit' must name one — an
    impossible pairing is a producer bug (Copilot review)."""
    with pytest.raises(ValueError, match="source of 'none'"):
        _valid(owner_source="none", owner_power="X")
    with pytest.raises(ValueError, match="must name the owner"):
        _valid(owner_source="granted", owner_power=None)


def test_invariant_named_binding_requires_affix():
    with pytest.raises(ValueError, match="requires engine_affix"):
        _valid(classification="resolved", engine_binding="named", engine_affix=None)


def test_invariant_affix_without_named_binding_is_a_contradiction():
    with pytest.raises(ValueError, match="only meaningful for 'named'"):
        _valid(engine_binding="none", engine_affix="Some_Affix")


def test_invariant_infinite_and_finite_duration_mutually_exclusive():
    with pytest.raises(ValueError, match="either decays or does not"):
        _valid(classification="resolved", infinite_duration=True, stack_duration=4.0)


def test_invariant_negative_cap_and_duration_rejected():
    with pytest.raises(ValueError, match="cap .* must be >= 0"):
        _valid(cap=-1.0)
    with pytest.raises(ValueError, match="stack_duration .* must be >= 0"):
        _valid(stack_duration=-1.0)


def test_invariant_not_resolvable_requires_reason():
    with pytest.raises(ValueError, match="named reason"):
        _valid(classification="not-resolvable", engine_binding="generic_spend", reason=None)


def test_invariant_reason_only_on_not_resolvable():
    with pytest.raises(ValueError, match="not-resolvable marker"):
        _valid(classification="none", reason="why is this here")


def test_frozen_resolution():
    res = _valid()
    with pytest.raises(Exception):
        res.classification = "resolved"  # type: ignore[misc]


# ==========================================================================
# PURE: the slice-2 projection seam onto chain.BuildChainFactor
# ==========================================================================


def test_stack_fields_projects_onto_a_build_chain_factor():
    """`stack_fields()` supplies exactly the seven chain.BuildChainFactor stack
    fields, so slice 2's producer does `BuildChainFactor(value=..., source=...,
    **res.stack_fields())`. The finite spend-fed stack decays under a cast gap
    (movement survival reads the same engine truth) — the whole point of threading
    the stack window per factor."""
    res = classify_factor_stack(
        system=_OVERPOWER, engine=None, pair=None,
        owner_power="Overpower_Power", owner_source="explicit",
    )
    factor = BuildChainFactor(value=0.5, source="power", label="OP", **res.stack_fields())
    assert factor.stack_duration == 4.0
    assert factor.engine_binding == "generic_spend"
    # a 4s window does NOT outlast a 5s gap → the whole one-factor chain decays to 0.
    assert movement_resilience_of([factor.to_movement_factor()], cast_gap=5.0) == 0.0


def test_binfinite_resolution_projects_to_a_resilient_factor():
    res = classify_factor_stack(
        system=_RESOLVE, engine=None, pair=None, owner_power="Resolve", owner_source="granted",
    )
    factor = BuildChainFactor(value=1.0, source="power", label="Resolve", **res.stack_fields())
    # bInfinite survives any gap → fully resilient.
    assert movement_resilience_of([factor.to_movement_factor()], cast_gap=100.0) == 1.0


# ==========================================================================
# FIXTURE: end-to-end on real affixes in the CI subset (execute in CI)
# ==========================================================================


@_needs_d4data
def test_fixture_duelist_is_cap_data_no_buff():
    """Duelist (legendary_barb_005_x2): its stack lives in a static value read as
    tMaxStackCount, NOT an evaluable stack buff (PR #88), so the resolver lands on
    cap-data-no-buff with cap=10 [data] and no fabricated window."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    duelist = parse_affix_file(
        AFFIX_DIR / "legendary_barb_005_x2.aff.json", attribute_formula_entries()
    )
    res = resolve_factor_stack(duelist)
    assert res.classification == "cap-data-no-buff"
    assert res.cap == 10.0  # [data]
    assert res.stack_duration is None
    assert res.engine_binding == "generic_spend"


@_needs_d4data
def test_fixture_overpower_resolved_via_family_owner():
    """The Overpower per-stack temper resolves through the nucleus family owner
    (Overpower_Power) — the design's "for nucleus factors reuse cand.family.owner_power":
    resolved, 4s window [data], cap 14 [data]. engine_binding is generic_spend WITHOUT
    the Banished charm (the named engine is proven separately, local-only)."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    temper = parse_affix_file(
        AFFIX_DIR / "Tempered_Generic_Overpower_DamagePerStack_Tier1.aff.json",
        attribute_formula_entries(),
    )
    res = resolve_factor_stack(temper, stack_owner="Overpower_Power")
    assert res.classification == "resolved"
    assert res.owner_power == "Overpower_Power"
    assert res.owner_source == "explicit"
    assert res.stack_duration == 4.0  # [data] the Overpower window
    assert res.cap == 14  # [data] enforced_max
    assert res.engine_binding == "generic_spend"


@_needs_d4data
def test_fixture_static_stat_owns_no_stack():
    """A plain stat affix (CoreStat_StrengthPercent: no passive power, no static cap)
    owns no stack → none, engine none, static hold."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    stat = parse_affix_file(
        AFFIX_DIR / "CoreStat_StrengthPercent.aff.json", attribute_formula_entries()
    )
    res = resolve_factor_stack(stat)
    assert res.classification == "none"
    assert res.engine_binding == "none"
    assert res.owner_power is None and res.owner_source == "none"


@_needs_d4data
def test_fixture_explicit_override_ignores_the_affixs_own_pair():
    """Copilot regression: Duelist HAS its own AffixStackPair (cap 10), but when a
    caller overrides the owner to a DIFFERENT power (Overpower_Power), the affix's own
    pair must NOT attach its cap to that owner — the override is resolving a different
    stack. It resolves against Overpower's real buff (cap 14 [data]), not
    cap-data-no-buff with the Duelist cap 10."""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    duelist = parse_affix_file(
        AFFIX_DIR / "legendary_barb_005_x2.aff.json", attribute_formula_entries()
    )
    res = resolve_factor_stack(duelist, stack_owner="Overpower_Power")
    assert res.classification == "resolved"  # NOT cap-data-no-buff
    assert res.owner_power == "Overpower_Power"
    assert res.cap == 14  # Overpower's enforced_max, never the Duelist pair's 10
    assert res.stack_duration == 4.0

    # The DISCRIMINATING case (goatee audit): override to an owner with NO stacking
    # buff. Pre-guard, the Duelist's own pair leaked through and produced
    # cap-data-no-buff cap=10 attached to the WRONG owner; the guard must yield
    # 'none' because the override resolves a different stack and the affix's own
    # pair says nothing about it. The Overpower case above resolves at branch 1
    # with or without the guard and cannot pin it alone.
    res_nobuff = resolve_factor_stack(duelist, stack_owner="1HAxe_Unique_Druid_100")
    # Real data: the owner exists with no stacking buff -> 'none'. CI fixture
    # subset: the owner's .pow.json is absent -> 'not-resolvable' (the honest
    # never-guess answer for a missing file). BOTH discriminate the guard: the
    # pre-guard leak produced cap-data-no-buff with the Duelist pair's cap=10.
    assert res_nobuff.classification in ("none", "not-resolvable")
    assert res_nobuff.classification != "cap-data-no-buff"
    assert res_nobuff.cap is None  # the Duelist pair's 10 must not leak here


@_needs_d4data
def test_fixture_non_granting_owner_via_explicit_seam():
    """The deferred non-granting-owner case, proven through the explicit-owner seam:
    an affix that does NOT grant Overpower_Power still resolves against it when a
    caller hands the owner in — the resolver classifies the STACK, not the grant.
    (Automatic reverse-resolution of the non-granting owner is deferred — see the
    census below + KNOWN_GAPS.)"""
    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import AFFIX_DIR, attribute_formula_entries

    stat = parse_affix_file(
        AFFIX_DIR / "CoreStat_StrengthPercent.aff.json", attribute_formula_entries()
    )
    assert stat.passive_power is None  # it grants nothing itself
    res = resolve_factor_stack(stat, stack_owner="Overpower_Power")
    assert res.classification == "resolved"
    assert res.owner_power == "Overpower_Power"
    assert res.owner_source == "explicit"
    assert res.stack_duration == 4.0


# ==========================================================================
# LOCAL-ONLY: full-corpus pins + the resolution censuses
# ==========================================================================


@_needs_full
def test_banished_lord_per_factor_matches_the_live_chassis_owner():
    """Ground-truth pin (design §e slice 1): the Banished charm resolves — per factor,
    through the family owner Overpower_Power — to the SAME owner + named engine the
    live chassis path derives (chassis.py stack_system(owner) + banished_shape_profile
    (affix)). Local-only: the subset omits the charm's passive power, so
    banished_shape_profile returns None there (same gate as the cleartime banished pin)."""
    from kb.graph.assemble import build_effect_graph

    g = build_effect_graph("Barbarian")
    charm = g.affixes_by_name["Talisman_Charm_Affix_Amulet_Unique_Generic_101"]
    res = resolve_factor_stack(charm, stack_owner="Overpower_Power")
    assert res.classification == "resolved"
    assert res.owner_power == "Overpower_Power"  # the family owner, per factor
    assert res.engine_binding == "named"
    assert res.engine_affix == "Talisman_Charm_Affix_Amulet_Unique_Generic_101"
    assert res.stack_duration == 4.0  # [data] the Overpower window


@_needs_full
def test_resolution_census():
    """The catalog-wide resolution table (worn-mult frame: owner = the affix's own
    granted passive power). Local-only (needs the full Affix corpus). Snapshot pinned
    as a drift guard — RE-BASELINE on a d4data pull, don't patch around it.

    The four buckets are all populated: the honest classification is exercised across
    the real catalog, not just synthetic inputs."""
    import collections

    from kb.graph.affixes import parse_affix_file
    from kb.graph.d4data import attribute_formula_entries, iter_affix_files

    formulas = attribute_formula_entries()
    tally: collections.Counter[str] = collections.Counter()
    total = 0
    for path in iter_affix_files():
        total += 1
        affix = parse_affix_file(path, formulas)
        tally[resolve_factor_stack(affix).classification] += 1

    print(f"\nRESOLUTION TABLE (catalog-wide, {total} affixes): {dict(tally)}")
    # every honest bucket is reached on real data
    assert set(tally) == set(CLASSIFICATIONS)
    assert sum(tally.values()) == total
    # snapshot @ vendor/d4data 3.1.x — re-baseline on drift (repo census discipline).
    # not-resolvable (24) outranks cap-data-no-buff (71): 4 affixes (Gloves_Unique_
    # Barb_100 + the S05_BSK_Generic_002 charm family) carry BOTH a static-value cap
    # AND a real stacking buff whose tDuration is underivable — honestly not-resolvable
    # (a buff exists, its window escapes us), not "no buff" (Copilot review).
    assert tally["none"] == 5988
    assert tally["cap-data-no-buff"] == 71
    assert tally["resolved"] == 62
    assert tally["not-resolvable"] == 24


@_needs_full
def test_non_granting_owner_population_is_deferred_with_evidence():
    """The balloon evidence (design §e slice 1 timebox): automatic reverse-resolution
    of a NON-granting owner is deferred. This proves the population is NON-empty (so
    the deferral is real, not vacuous) AND conflated with the broad "a power reads
    this affix's value" signal (so a correct reverse-resolver is its own slice, not a
    one-liner). Local-only: needs the whole-class effect graphs.

    Counts (affix, stack-owning power) pairs where the power READS the affix's value
    but the affix does NOT grant that power — the raw signal power_to_affixes gives,
    which over-counts true stack-SCALING relationships."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.engine import stack_system

    owns_cache: dict[str, bool] = {}

    def owns_stack(power: str) -> bool:
        if power not in owns_cache:
            s = stack_system(power)
            owns_cache[power] = (
                s.infinite_duration or s.stack_duration is not None or s.enforced_max is not None
            )
        return owns_cache[power]

    pairs: set[tuple[str, str]] = set()
    for cls in (
        "Barbarian", "Paladin", "Sorcerer", "Rogue",
        "Necromancer", "Druid", "Spiritborn", "Warlock",
    ):
        g = build_effect_graph(cls)
        for power, affixes in g.power_to_affixes.items():
            if not owns_stack(power):
                continue
            for affix_name in affixes:
                affix = g.affixes_by_name.get(affix_name)
                if affix is not None and affix.passive_power != power:
                    pairs.add((affix_name, power))

    print(f"\nNON-GRANTING-OWNER (affix, stack-owning power) pairs: {len(pairs)}")
    # non-empty → the deferred case is real; the explicit-owner seam
    # (test_fixture_non_granting_owner_via_explicit_seam) is how a caller feeds it today.
    assert len(pairs) > 0
