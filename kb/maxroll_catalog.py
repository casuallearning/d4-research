"""Typed loader over Maxroll's data.min.json (the calculator data dump).

Lazy-loaded singleton. The 11 MB file is parsed once on first access; all
lookups thereafter are dict reads. Use `kb.sync_maxroll.sync()` to refresh.

Top-level keys (per current LoH 3.0.1.71747 dump):
  affixes, items, classes, skills, skillTrees, uiStrings, heroDetails,
  stones, vampiricPowers, mercenaries, warPlans, paragonBoards,
  paragonGlyphAffixes, paragonGlyphs, paragonNodes, paragonThresholds,
  skillTags, skillCategories, powerTables, itemRequirements,
  attributeDescriptions, attributeFormulas, itemTypes, levelScaling,
  rareNames, attributes, worldTiers, oldAffixes, temperingRecipes,
  temperingGroups, buffItems, itemSets, paragonBudget, vampiricPowerMap,
  icons, version
"""

from __future__ import annotations

import functools
import json
import re
from typing import Any

from .sync_maxroll import DATA_PATH, status


@functools.lru_cache(maxsize=1)
def _data() -> dict[str, Any]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Maxroll data not synced — run `python -m kb.sync_maxroll` first. "
            f"Expected at {DATA_PATH}"
        )
    return json.loads(DATA_PATH.read_text())


def reload() -> None:
    """Drop the cached parse — call after sync()."""
    _data.cache_clear()


def version() -> str | None:
    return status().get("version")


# ---------- Top-level table accessors (each returns the raw container) ----------


def affixes() -> dict[str, dict]:
    return _data()["affixes"]


def items() -> dict[str, dict]:
    return _data()["items"]


def classes() -> dict[str, dict]:
    return _data()["classes"]


def skills() -> dict[str, dict]:
    return _data()["skills"]


def skill_trees() -> dict[str, dict]:
    return _data()["skillTrees"]


def paragon_boards() -> dict[str, dict]:
    return _data()["paragonBoards"]


def paragon_nodes() -> dict[str, dict]:
    return _data()["paragonNodes"]


def paragon_glyphs() -> dict[str, dict]:
    return _data()["paragonGlyphs"]


def paragon_glyph_affixes() -> dict[str, dict]:
    return _data()["paragonGlyphAffixes"]


def attribute_formulas() -> dict[str, list]:
    return _data()["attributeFormulas"]


def attribute_descriptions() -> dict[str, str]:
    return _data()["attributeDescriptions"]


def attributes_table() -> dict[str, dict]:
    """Raw `attributes` table — keys are stringified integer IDs ('0', '1', ...);
    values have `name` + `defaultValue` + optional `formula` / `operator` / `int`."""
    return _data()["attributes"]


def iter_attributes():
    """Yield each attribute value-dict (dropping the string-int keys)."""
    for v in _data()["attributes"].values():
        if isinstance(v, dict):
            yield v


def attribute_names() -> list[str]:
    """Just the names — convenience for the bucket classifier coverage check."""
    return [a.get("name", "") for a in iter_attributes()]


def item_types() -> dict[str, dict]:
    return _data()["itemTypes"]


def item_sets() -> dict[str, dict]:
    return _data()["itemSets"]


def tempering_recipes() -> dict[str, dict]:
    return _data()["temperingRecipes"]


def tempering_groups() -> dict[str, dict]:
    return _data()["temperingGroups"]


def power_tables() -> list[list[float]]:
    return _data()["powerTables"]


def ui_strings() -> dict[str, str]:
    return _data()["uiStrings"]


# ---------- Single-entry getters ----------


def get_affix(name: str) -> dict | None:
    return affixes().get(name)


def get_item(name: str) -> dict | None:
    return items().get(name)


# Display-name → catalog-id index. Built once on first lookup, cached in
# module global. Maxroll items have a `name` field (e.g. "Heir of Perdition")
# in addition to the catalog key (e.g. "Helm_Unique_Generic_004"). The
# planner extractor returns display names; downstream consumers (validator,
# aggregator) need the catalog ID to look up affixes/aspects/stats.
_DISPLAY_NAME_INDEX: dict[str, list[str]] | None = None


def _build_display_name_index() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for cat_id, item in items().items():
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if not isinstance(name, str) or not name.strip():
            continue
        key = name.strip().lower()
        out.setdefault(key, []).append(cat_id)
    return out


def find_items_by_display_name(name: str) -> list[str]:
    """Return catalog IDs whose `name` field matches the given display name
    (case-insensitive). Returns empty list if no match."""
    global _DISPLAY_NAME_INDEX
    if _DISPLAY_NAME_INDEX is None:
        _DISPLAY_NAME_INDEX = _build_display_name_index()
    return _DISPLAY_NAME_INDEX.get(name.strip().lower(), [])


def find_first_item_by_display_name(name: str) -> str | None:
    """Convenience: return the first catalog ID matching the display name, or
    None. When multiple match (rare — usually rarity variants), returns the
    first; v1 doesn't disambiguate further."""
    matches = find_items_by_display_name(name)
    return matches[0] if matches else None


_AFFIX_NAME_INDEX: dict[str, list[str]] | None = None


def _build_affix_name_index() -> dict[str, list[str]]:
    """Index affixes by their displayable prefix/suffix text.
    Maxroll's planner displays the aspect prefix (e.g. 'Walloping') or suffix
    (e.g. 'of Anger Management') as the slot title for legendary gear."""
    out: dict[str, list[str]] = {}
    for aff_id, affix in affixes().items():
        if not isinstance(affix, dict):
            continue
        for field_name in ("prefix", "suffix", "name"):
            v = affix.get(field_name)
            if not isinstance(v, str) or not v.strip():
                continue
            # Normalize: strip "of " prefix from suffix forms
            cleaned = v.strip()
            if field_name == "suffix" and cleaned.lower().startswith("of "):
                cleaned = cleaned[3:].strip()
            key = cleaned.lower()
            out.setdefault(key, []).append(aff_id)
    return out


def find_affixes_by_display_name(name: str) -> list[str]:
    """Return affix catalog IDs whose prefix/suffix/name field matches the
    given display text (case-insensitive). Used to resolve aspects shown in
    Maxroll planner slot titles for legendary gear."""
    global _AFFIX_NAME_INDEX
    if _AFFIX_NAME_INDEX is None:
        _AFFIX_NAME_INDEX = _build_affix_name_index()
    return _AFFIX_NAME_INDEX.get(name.strip().lower(), [])


def find_first_affix_by_display_name(name: str) -> str | None:
    matches = find_affixes_by_display_name(name)
    return matches[0] if matches else None


# ---------- Class-aware display-name disambiguation ----------
#
# Why this exists: display names (aspect prefixes like "Duelist's", item names
# like "Heir of Perdition") are NOT unique. Two different affixes/items can share
# the same displayed prefix/name — e.g. `legendary_spiritborn_013_x1` and
# `legendary_barb_005_x2` both show as "Duelist's". The planner extractor only
# has the display string, so a naive matches[0] pick resolved a Paladin's shield
# aspect to the Spiritborn Ferocity aspect the character literally cannot equip
# (production incident 2026-07-02). These resolvers disambiguate by CLASS
# LEGALITY (the build's class must pass the candidate's classFilter) then SLOT
# compatibility, and — critically — NEVER silently pick when still ambiguous:
# they flag `ambiguous=True` with the surviving candidate list so the caller can
# surface a warning instead of shipping a wrong ID.

# classFilter is an 8-element bool list indexed by the game's class enum. This
# order was verified against the catalog `classes` table (nameMale) on the LoH
# 3.0.1 dump — see the class_index survey in PR #79. It is the season-stable
# class enum, so hard-coding it keeps this resolver catalog-free (CI-runnable
# without the 11 MB data file) rather than re-deriving it from classes() on
# every call.
_CLASS_NAME_TO_INDEX: dict[str, int] = {
    "sorcerer": 0,
    "druid": 1,
    "barbarian": 2,
    "rogue": 3,
    "necromancer": 4,
    "spiritborn": 5,
    "paladin": 6,
    "warlock": 7,
}


def class_index(class_name) -> int | None:
    """Resolve a class identifier to its 0-7 classFilter index, or None.

    Accepts a display name ("Barbarian", case-insensitive — the shape the
    planner JSON `class` field and the guide-title parser both produce), an
    already-numeric index (int or digit string), or None/garbage (→ None).
    """
    if class_name is None or isinstance(class_name, bool):
        return None
    if isinstance(class_name, int):
        return class_name if 0 <= class_name < 8 else None
    s = str(class_name).strip()
    if not s:
        return None
    if s.isdigit():
        i = int(s)
        return i if 0 <= i < 8 else None
    return _CLASS_NAME_TO_INDEX.get(s.lower())


def _classfilter_legality(cf, idx: int) -> bool | None:
    """Interpret a classFilter list for one class index.

    Returns True (explicitly allowed), False (explicitly denied), or None
    (unknown). An all-false classFilter is treated as UNKNOWN, not "denied for
    everyone": class-locked aspects such as `legendary_spiritborn_013_x1` carry
    an all-false filter yet are clearly Spiritborn-only, so all-false cannot mean
    "nobody" — legality for those is governed elsewhere and we must not rule the
    candidate out on a false positive. A filter with at least one True is
    authoritative: cf[idx] gives the verdict.
    """
    if not isinstance(cf, (list, tuple)) or len(cf) != 8:
        return None
    if not any(cf):
        return None
    return bool(cf[idx])


def _slot_matches(slot: str, type_str) -> bool:
    """Loose slot ↔ item-type compatibility check.

    Slots come in as canonical names ("Helm", "Ring1", "Talisman_Charm_1",
    "Weapon_Main"); catalog item `type` is a short token ("Helm", "Ring",
    "Charm", "Flail"). Match if either normalized string contains the other's
    token. Deliberately loose + used only to PREFER a subset (never to empty the
    pool — callers keep the unfiltered set when nothing matches), so a miss on an
    unmapped pairing (weapon slot ↔ specific weapon type) is harmless.
    """
    if not slot or not isinstance(type_str, str) or not type_str.strip():
        return False
    s = "".join(ch for ch in slot.lower() if ch.isalnum())
    t = "".join(ch for ch in type_str.lower() if ch.isalnum())
    if not s or not t:
        return False
    return t in s or s in t


# Catalog ids encode the aspect's class + a stable stem. `legendary_barb_104`
# and `legendary_barb_014_x2` are DIFFERENT aspects (stems 104 vs 014);
# `legendary_spiritborn_010_x1` / `_x2` are the SAME aspect, two balance
# versions (stem 010). Distinguishing these matters for the all-false-drop
# ambiguity guard below: dropping a version-sibling is safe, dropping a
# different aspect is a silent flip.
_VER_PREFIX_RE = re.compile(r"^x\d+_")     # leading balance-version marker
_VER_SUFFIX_RE = re.compile(r"_x\d+$")     # trailing balance-version marker
# CONSTRAINT (accepted risk): these indices MUST stay identical to the game's
# classFilter class-enum order — the same 0-7 order _CLASS_NAME_TO_INDEX above
# hard-codes — because _id_class_index's return is compared against classFilter
# slots / class_index() downstream (the all-false-drop ambiguity guard). That is
# a SECOND hand-kept copy of the enum order: if Blizzard ever REORDERS the class
# array (inserts a class mid-enum instead of appending), both maps mis-resolve
# silently and this one has no test that would catch it independently. Accepted
# because the enum is season-stable — verified against the catalog `classes`
# table in PR #79, and re-confirmed by the S14 item-ID convention (legendary_barb_*
# → Barbarian = 2, *_Paladin_* → 6, *_Warlock_* → 7) — and hard-coding keeps this
# resolver catalog-free (CI-runnable without the 11 MB data file). Every class to
# date was APPENDED (Spiritborn 5, Paladin 6, Warlock 7), which never disturbs the
# existing indices; only a mid-enum reorder would break it, and that would need
# BOTH maps updated in lockstep.
_ID_CLASS_TOKENS = {
    "barbarian": 2, "barb": 2, "druid": 1, "necromancer": 4, "necro": 4,
    "rogue": 3, "sorcerer": 0, "sorc": 0, "spiritborn": 5, "paladin": 6,
    "warlock": 7, "generic": None,
}


def _id_stem(catalog_id: str) -> str:
    """Strip balance-version markers so version-siblings share a stem.
    `legendary_barb_014_x2` → `legendary_barb_014`; `x1_legendary_rogue_129`
    and `legendary_rogue_129_x2` both → `legendary_rogue_129`."""
    s = str(catalog_id).lower()
    s = _VER_PREFIX_RE.sub("", s)
    s = _VER_SUFFIX_RE.sub("", s)
    return s


def _id_class_index(catalog_id: str) -> int | None:
    """The class an id encodes via its `legendary_<class>_NNN` convention.

    Returns the 0-7 index, or None for generic/multi-class or no recognizable
    token. Used to decide whether an all-false (class-locked, uninformative
    classFilter) candidate is plausibly equippable by the build class: a
    Barb-stemmed aspect on a Barbarian is a real competitor; a Spiritborn-stemmed
    aspect on a Paladin is not. Whole-segment match (never substring), so
    'spiritborn' can't false-hit 'sorc'.
    """
    for tok in re.split(r"[^a-z0-9]+", str(catalog_id).lower()):
        if tok in _ID_CLASS_TOKENS:
            return _ID_CLASS_TOKENS[tok]
    return None


def _finalize(pool: list[str], all_matches: list[str], name: str,
              class_name, kind: str) -> dict:
    """Assemble the resolver result dict from a disambiguated candidate pool."""
    pool = sorted(pool)  # deterministic ordering for the pick
    if not pool:
        return {"id": None, "candidates": [], "ambiguous": False, "warning": None,
                "all_matches": all_matches}
    chosen = pool[0]
    ambiguous = len(pool) > 1
    warning = None
    if ambiguous:
        warning = (
            f"display name {name!r} is ambiguous: {len(pool)} {kind} candidates "
            f"survived class/slot disambiguation (class={class_name!r}) — picked "
            f"{chosen!r} deterministically. Candidates: {pool}"
        )
    return {"id": chosen, "candidates": pool, "ambiguous": ambiguous,
            "warning": warning, "all_matches": all_matches}


def _disambiguate(candidates: list[str], class_name, slot: str | None,
                  get_cf, get_slot_type) -> list[str]:
    """Narrow a candidate id list by class legality then slot compatibility.

    Filtering only ever PREFERS a subset — if a filter would empty the pool it is
    skipped, so we never lose an otherwise-valid resolution. Returns the REPORTED
    candidate set (caller decides pick / ambiguity): normally the surviving pool,
    but with any flag-worthy all-false candidate re-attached (see below).

    The all-false-drop guard: preferring an explicitly-legal candidate over an
    all-false (uninformative-classFilter) one is safe ONLY when the all-false
    candidate isn't a distinct aspect the class could actually equip. classFilter
    shape (all-false vs has-a-True) is orthogonal to which aspect the planner
    meant, so if the dropped all-false candidate is plausibly same-class (its id
    encodes this class or is generic) AND is a different aspect (different id
    stem) than the winner, we must NOT silently pick — we re-attach it so the
    result reads ambiguous. (earthstriker's: barb_104 all-false is dropped for
    barb_014_x2 — both Barb, different aspects → flag. Duelist's: spiritborn_013
    dropped for barb_005 on a Paladin — foreign class, can't equip → stay silent.
    falling_feathers: 010_x1 dropped for 010_x2 — same aspect, a version pair →
    stay silent.)"""
    pool = list(candidates)
    reattach: list[str] = []
    idx = class_index(class_name)
    if idx is not None and len(pool) > 1:
        leg = {c: _classfilter_legality(get_cf(c), idx) for c in pool}
        # Drop candidates the class explicitly CANNOT equip.
        not_illegal = [c for c in pool if leg[c] is not False]
        if not_illegal:
            pool = not_illegal
        # If any candidate is explicitly legal for the class, prefer those over
        # unknowns (the real "Duelist's" fix: barb_005 is explicitly Paladin-legal,
        # spiritborn_013 is unknown → barb_005 wins cleanly).
        legals = [c for c in pool if leg[c] is True]
        if legals:
            dropped_unknown = [c for c in pool if leg[c] is None]
            pool = legals
            winner_stems = {_id_stem(w) for w in pool}
            for d in dropped_unknown:
                dcls = _id_class_index(d)
                plausibly_same_class = dcls is None or dcls == idx
                if plausibly_same_class and _id_stem(d) not in winner_stems:
                    reattach.append(d)
    if slot and len(pool) > 1:
        matched = [c for c in pool if _slot_matches(slot, get_slot_type(c))]
        if matched:
            pool = matched
    # Re-attach flag-worthy all-false drops for reporting — they make the result
    # ambiguous without displacing the deterministic winner.
    return pool + [r for r in reattach if r not in pool]


def resolve_item_by_display_name(name: str, class_name=None,
                                 slot: str | None = None) -> dict:
    """Class/slot-aware resolution of an ITEM display name to a catalog id.

    Returns {id, candidates, ambiguous, warning, all_matches}. `id` is None when
    nothing matches. When >1 candidate survives disambiguation, `ambiguous` is
    True, `id` is a deterministic pick, and `warning` describes the collision —
    the caller must surface it rather than trust the pick blindly.
    """
    all_matches = find_items_by_display_name(name)
    if not all_matches:
        return {"id": None, "candidates": [], "ambiguous": False,
                "warning": None, "all_matches": []}

    def get_cf(iid):
        return (get_item(iid) or {}).get("classFilter")

    def get_slot_type(iid):
        return (get_item(iid) or {}).get("type")

    pool = _disambiguate(all_matches, class_name, slot, get_cf, get_slot_type)
    return _finalize(pool, all_matches, name, class_name, "item")


def resolve_affix_by_display_name(name: str, class_name=None,
                                  slot: str | None = None,
                                  aspect_only: bool = True) -> dict:
    """Class/slot-aware resolution of an AFFIX/aspect display prefix to an id.

    Same contract as resolve_item_by_display_name. With `aspect_only` (default),
    candidates are first narrowed to true aspects/legendary powers (non-empty
    `power` field) — this drops noise like passive-rank-bonus affixes that happen
    to share the prefix text (e.g. the "Duelist's" passive). If that narrowing
    would empty the set, the full match list is kept (backward-compatible with
    the old find_first_affix behavior for names that only hit regular affixes).
    """
    all_matches = find_affixes_by_display_name(name)
    if not all_matches:
        return {"id": None, "candidates": [], "ambiguous": False,
                "warning": None, "all_matches": []}

    candidates = all_matches
    if aspect_only:
        aspects = [a for a in all_matches if _affix_is_aspect(a)]
        if aspects:
            candidates = aspects

    def get_cf(aid):
        return (get_affix(aid) or {}).get("classFilter")

    def get_slot_type(aid):
        # Affix slot signal (itemLabels) isn't a clean name token, so slot
        # filtering is a no-op for affixes — class legality carries the decision.
        return None

    pool = _disambiguate(candidates, class_name, slot, get_cf, get_slot_type)
    return _finalize(pool, all_matches, name, class_name, "aspect")


def _affix_is_aspect(affix_id: str) -> bool:
    """An affix is an aspect / legendary-or-unique power iff it carries a
    non-empty `power` field (regular magic affixes have none)."""
    p = (get_affix(affix_id) or {}).get("power")
    return isinstance(p, str) and bool(p.strip())


def get_skill(name: str) -> dict | None:
    return skills().get(name)


def get_paragon_node(name: str) -> dict | None:
    return paragon_nodes().get(name)


def get_paragon_glyph(name: str) -> dict | None:
    return paragon_glyphs().get(name)


def get_attribute(idx_or_name: int | str) -> dict | None:
    """Look up an attribute by integer ID (matched against string-int keys) or
    by `name` field (linear scan)."""
    table = attributes_table()
    if isinstance(idx_or_name, int):
        return table.get(str(idx_or_name))
    # Could be a string ID like "12" or a name like "Strength"
    if idx_or_name in table:
        return table[idx_or_name]
    for v in table.values():
        if isinstance(v, dict) and v.get("name") == idx_or_name:
            return v
    return None


def attribute_name(idx: int) -> str | None:
    a = get_attribute(idx)
    return a.get("name") if a else None


def get_tempering_recipe(name: str) -> dict | None:
    return tempering_recipes().get(name)


# ---------- Convenience helpers ----------


def class_names() -> list[str]:
    """Return the ordered list of class display names from Maxroll's `classes` map."""
    cls = classes()
    return sorted(cls.keys())


def affix_attribute_ids(affix: dict) -> list[int]:
    """Pull attribute integer IDs from an affix's `attributes` list."""
    out: list[int] = []
    for entry in affix.get("attributes") or []:
        if isinstance(entry, dict) and "id" in entry:
            out.append(int(entry["id"]))
    return out


def item_inherent_affix_names(item: dict) -> list[str]:
    out: list[str] = []
    for ref in item.get("inherentAffixes") or item.get("arInherentAffixes") or []:
        if isinstance(ref, str):
            out.append(ref)
        elif isinstance(ref, dict) and ref.get("name"):
            out.append(ref["name"])
    return out


def item_forced_affix_names(item: dict) -> list[str]:
    out: list[str] = []
    for ref in item.get("forcedAffixes") or item.get("arForcedAffixes") or []:
        if isinstance(ref, str):
            out.append(ref)
        elif isinstance(ref, dict) and ref.get("name"):
            out.append(ref["name"])
    return out
