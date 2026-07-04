"""Class-aware display-name disambiguation in the planner extractor.

Regression suite for the production incident 2026-07-02: a Paladin build's
shield aspect displayed as "Duelist's" resolved to `legendary_spiritborn_013_x1`
(a Spiritborn Ferocity aspect the character cannot equip) instead of the real
`legendary_barb_005_x2`, because two affixes share the "Duelist's" display prefix
and the old join picked matches[0] silently.

The catalog-free tests (class_index / legality / slot matching primitives) run
everywhere. The resolution tests need the Maxroll data dump and self-skip when
it isn't synced (matching tests/test_planner_json_extract.py).
"""

from __future__ import annotations

import pytest

from kb import maxroll_catalog as mc
from kb.planners.maxroll import PlannerStats
from kb.sync_maxroll import DATA_PATH

HAVE_CATALOG = DATA_PATH.exists()
needs_catalog = pytest.mark.skipif(
    not HAVE_CATALOG, reason="Maxroll catalog not synced (data/maxroll/)"
)


def _stats(items, class_name=None):
    return PlannerStats(
        base_weapon_damage=0.0, main_stat_value=0.0, additive_pct=0.0,
        multiplicative_globals_pct=[], crit_chance_pct=0.0, crit_damage_pct=0.0,
        vulnerable_damage_pct=0.0, overpower_damage_pct=0.0,
        attack_speed_bonus_pct=0.0, attack_power=0.0,
        items=items, skills=[], class_name=class_name,
    )


# ---------- catalog-free primitives ----------


def test_class_index_resolves_names_ints_and_garbage():
    # Names (case-insensitive) — the shape the planner JSON `class` field and
    # the guide-title parser both produce.
    assert mc.class_index("Barbarian") == 2
    assert mc.class_index("paladin") == 6
    assert mc.class_index("WARLOCK") == 7
    assert mc.class_index("Sorcerer") == 0
    assert mc.class_index("Spiritborn") == 5
    # Numeric passthrough (int or digit string).
    assert mc.class_index(6) == 6
    assert mc.class_index("6") == 6
    # Out-of-range / garbage / empty / None → None.
    assert mc.class_index(99) is None
    assert mc.class_index("Necroymancer") is None
    assert mc.class_index("") is None
    assert mc.class_index(None) is None
    assert mc.class_index(True) is None  # bool is not a class index


def test_classfilter_legality_treats_all_false_as_unknown():
    # A filter with at least one True is authoritative.
    cf = [True, True, True, True, True, False, True, True]  # barb_005 shape
    assert mc._classfilter_legality(cf, 6) is True   # Paladin allowed
    assert mc._classfilter_legality(cf, 5) is False  # Spiritborn denied
    # All-false is UNKNOWN, not "denied for everyone" (class-locked aspects
    # like the Spiritborn Ferocity aspect carry an all-false filter yet are
    # clearly equippable by their class).
    assert mc._classfilter_legality([False] * 8, 6) is None
    # Malformed shapes → unknown.
    assert mc._classfilter_legality(None, 0) is None
    assert mc._classfilter_legality([True, False], 0) is None


def test_slot_matches_is_loose_token_containment():
    assert mc._slot_matches("Helm", "Helm") is True
    assert mc._slot_matches("Ring1", "Ring") is True
    assert mc._slot_matches("Talisman_Charm_1", "Charm") is True
    # Non-matches: a weapon slot vs a specific weapon type, and seal vs charm.
    assert mc._slot_matches("Weapon_Main", "Flail") is False
    assert mc._slot_matches("Talisman_Seal", "Charm") is False
    assert mc._slot_matches("", "Helm") is False
    assert mc._slot_matches("Helm", "") is False


def test_id_stem_strips_balance_version_markers():
    # Trailing and leading version markers collapse version-siblings to one stem.
    assert mc._id_stem("legendary_barb_014_x2") == "legendary_barb_014"
    assert mc._id_stem("legendary_spiritborn_010_x1") == "legendary_spiritborn_010"
    assert mc._id_stem("legendary_spiritborn_010_x2") == "legendary_spiritborn_010"
    assert mc._id_stem("x1_legendary_rogue_129") == "legendary_rogue_129"
    assert mc._id_stem("legendary_rogue_129_x2") == "legendary_rogue_129"
    # Different aspects keep different stems.
    assert mc._id_stem("legendary_barb_104") != mc._id_stem("legendary_barb_014_x2")


def test_id_class_index_reads_the_class_token():
    assert mc._id_class_index("legendary_barb_104") == 2
    assert mc._id_class_index("legendary_spiritborn_013_x1") == 5
    assert mc._id_class_index("1HFlail_Unique_Paladin_003") == 6
    # generic / no recognizable token → None (multi-class).
    assert mc._id_class_index("legendary_generic_126") is None
    assert mc._id_class_index("SomeRandom_Affix") is None
    # Whole-segment match: 'spiritborn' must NOT be misread as 'sorc'.
    assert mc._id_class_index("legendary_spiritborn_010_x2") == 5


# ---------- the real collision (aspect path) ----------


@needs_catalog
def test_duelists_on_paladin_resolves_to_barb_aspect_not_spiritborn():
    """THE BUG: "Duelist's" on a Paladin must resolve to legendary_barb_005_x2
    (Paladin-legal) and never the Spiritborn Ferocity aspect the character
    cannot equip. classFilter[6]=True for the barb aspect wins cleanly; no
    ambiguity warning because exactly one class-legal candidate survives."""
    r = mc.resolve_affix_by_display_name("Duelist's", class_name="Paladin", slot="Shield")
    assert r["id"] == "legendary_barb_005_x2"
    assert r["ambiguous"] is False
    assert r["warning"] is None
    # The illegal Spiritborn aspect must be excluded from the pick.
    assert "legendary_spiritborn_013_x1" not in r["candidates"]


@needs_catalog
def test_duelists_on_spiritborn_picks_the_spiritborn_aspect():
    """The mirror case: on a Spiritborn, the barb aspect is explicitly illegal
    (classFilter[5]=False) and is dropped, leaving the Spiritborn aspect — even
    though that aspect's own classFilter is uninformative (all-false)."""
    r = mc.resolve_affix_by_display_name("Duelist's", class_name="Spiritborn")
    assert r["id"] == "legendary_spiritborn_013_x1"
    assert r["ambiguous"] is False


@needs_catalog
def test_earthstrikers_all_false_drop_flags_ambiguous_never_silent():
    """Rev-2 blocker: "earthstriker's" maps to legendary_barb_104 (all-false
    classFilter because it is class-LOCKED to Barbarian — the canonical
    swap-8-Overpower aspect) and legendary_barb_014_x2 (explicitly Barb+Rogue-
    legal, a DIFFERENT Overpower aspect). Preferring the explicitly-legal one
    would silently drop barb_104 on a decision (classFilter shape) that is
    orthogonal to correctness. Both are Barb aspects with different id-stems, so
    the resolver must flag ambiguous and surface BOTH — never a silent pick."""
    r = mc.resolve_affix_by_display_name("earthstriker's", class_name="Barbarian")
    assert r["ambiguous"] is True
    assert set(r["candidates"]) == {"legendary_barb_104", "legendary_barb_014_x2"}
    assert r["warning"]


@needs_catalog
def test_version_sibling_pair_resolves_silently():
    """The other side of the guard: "falling feathers" maps to
    legendary_spiritborn_010_x1 (all-false) and _x2 (Spiritborn-legal) — the
    SAME aspect in two balance versions (shared id-stem 010). Dropping the
    all-false version-sibling is safe, so this must stay silent (ambiguous=False),
    not warn on every reworked aspect."""
    r = mc.resolve_affix_by_display_name("falling feathers", class_name="Spiritborn")
    assert r["id"] == "legendary_spiritborn_010_x2"
    assert r["ambiguous"] is False


@needs_catalog
def test_cross_class_all_false_drop_stays_silent():
    """Duelist's on a Paladin drops the all-false spiritborn_013 for the
    Paladin-legal barb_005. Even though the stems differ, the dropped candidate
    is a Spiritborn aspect the Paladin cannot equip (its id encodes a foreign
    class) — so this is NOT genuine ambiguity and must stay silent. This is the
    guard that keeps the Rev-2 stem rule from false-positiving on cross-class
    collisions."""
    r = mc.resolve_affix_by_display_name("Duelist's", class_name="Paladin")
    assert r["id"] == "legendary_barb_005_x2"
    assert r["ambiguous"] is False


@needs_catalog
def test_genuine_ambiguity_emits_warning_and_never_silently_picks():
    """The phrase "high velocity" maps to TWO distinct Rogue-legal aspects
    (legendary_rogue_100 / legendary_rogue_129). Class legality can't separate
    them, so the resolver must flag ambiguous=True, surface both candidates,
    and still return a deterministic pick — never a silent guess."""
    r = mc.resolve_affix_by_display_name("high velocity", class_name="Rogue")
    assert r["ambiguous"] is True
    assert set(r["candidates"]) == {"legendary_rogue_100", "legendary_rogue_129"}
    assert r["warning"] and "ambiguous" in r["warning"]
    # Deterministic: the pick is the sorted-first candidate, stable across runs.
    assert r["id"] == "legendary_rogue_100"
    assert mc.resolve_affix_by_display_name("high velocity", class_name="Rogue")["id"] == r["id"]


@needs_catalog
def test_unknown_class_leaves_collision_ambiguous_never_silent():
    """With no class to disambiguate, "Duelist's" keeps both aspect candidates
    and warns — the never-silent principle holds even when we can't decide."""
    r = mc.resolve_affix_by_display_name("Duelist's", class_name=None)
    assert r["ambiguous"] is True
    assert "resolution" not in r  # sanity on shape
    assert set(r["candidates"]) == {"legendary_barb_005_x2", "legendary_spiritborn_013_x1"}
    assert r["warning"]


# ---------- DOM-route parity (pipeline loop 2 #18) ----------


@needs_catalog
def test_dom_scraped_stats_resolve_class_aware_through_to_build_dict():
    """#18 unification: the DOM route now carries class_name (populated from the
    JSON class field in _extract_async), so to_build_dict() with NO explicit
    class arg resolves the 'Duelist's' shield aspect class-AWARE — dropping the
    illegal Spiritborn candidate for the Paladin-legal barb aspect with no
    warning. The pre-#18 class-BLIND DOM path (class_name=None) still returns a
    deterministic pick but must flag it ambiguous (never-silent), surfacing the
    illegal candidate the class gate would have dropped."""
    items = [{"slot": "Shield", "name": "Duelist's"}]

    # class-aware: the resolver confirms legality, so no ambiguity warning.
    aware = _stats(items, class_name="Paladin").to_build_dict()
    shield = aware["items"][0]
    assert shield["aspect_id"] == "legendary_barb_005_x2"
    assert "resolution_warning" not in shield

    # class-blind (old DOM behavior): can't confirm legality -> warns, and the
    # illegal Spiritborn aspect is still on the candidate list.
    blind = _stats(items, class_name=None).to_build_dict()
    blind_shield = blind["items"][0]
    assert blind_shield.get("resolution_warning")
    assert "legendary_spiritborn_013_x1" in blind_shield.get("id_candidates", [])


# ---------- unique/item path (pins that must stay unchanged) ----------


@needs_catalog
def test_pinned_unique_items_resolve_unchanged():
    # Light's Rebuke is a single Paladin unique — no collision.
    lr = mc.resolve_item_by_display_name("Light's Rebuke", class_name="Paladin",
                                         slot="Weapon_Main")
    assert lr["id"] == "1HFlail_Unique_Paladin_003"
    assert lr["ambiguous"] is False


@needs_catalog
def test_heir_of_perdition_helm_slot_beats_charm_collision():
    """Heir of Perdition collides with a Talisman_Charm variant of the same
    name. On a Helm slot, slot compatibility (type "Helm" vs "Charm") picks the
    helm — the pin the team relies on."""
    hp = mc.resolve_item_by_display_name("Heir of Perdition", class_name="Paladin",
                                         slot="Helm")
    assert hp["id"] == "Helm_Unique_Generic_004"
    # Both really are in the catalog under this name — this is a live collision.
    assert len(hp["all_matches"]) > 1


# ---------- end-to-end through to_build_dict ----------


@needs_catalog
def test_to_build_dict_resolves_duelists_via_explicit_class():
    s = _stats([{"slot": "Shield", "name": "Duelist's"}])
    it = s.to_build_dict(class_name="Paladin")["items"][0]
    assert it["aspect_id"] == "legendary_barb_005_x2"
    assert "resolution_warning" not in it


@needs_catalog
def test_to_build_dict_uses_planner_class_when_no_arg():
    """JSON-API path: the planner's own class (self.class_name) drives
    disambiguation when to_build_dict is called with no explicit arg."""
    s = _stats([{"slot": "Shield", "name": "Duelist's"}], class_name="Paladin")
    it = s.to_build_dict()["items"][0]
    assert it["aspect_id"] == "legendary_barb_005_x2"
    assert "resolution_warning" not in it


@needs_catalog
def test_to_build_dict_surfaces_warning_on_ambiguity():
    s = _stats([{"slot": "Weapon_Main", "name": "high velocity"}], class_name="Rogue")
    it = s.to_build_dict()["items"][0]
    assert it.get("resolution_warning")
    assert set(it.get("id_candidates") or []) == {"legendary_rogue_100", "legendary_rogue_129"}


@needs_catalog
def test_to_build_dict_canonical_json_id_clears_stale_warning():
    """A canonical (nid-resolved) id from the JSON API supersedes display-name
    resolution — no stale collision warning should leak through."""
    s = _stats([{"slot": "Shield", "name": "Duelist's", "id": "Some_Canonical_ID"}])
    it = s.to_build_dict()["items"][0]
    assert it["item_id"] == "Some_Canonical_ID"
    assert "resolution_warning" not in it
