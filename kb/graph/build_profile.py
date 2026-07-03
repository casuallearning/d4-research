"""Roadmap #2c: a build's run-profile + the Gladiator-scope gate.

A build's *run-profile* is the set of damage paths it actually runs — the skill
tags, specific power SNO stems, and eDamageType elements derived from its skill
bar. The Gladiator-scope gate (`build_runs_path`) uses it to decide whether a
scoped worn mult applies: a Fire-Skill-scoped mult (Cremator's "Fire Skill
Casts" -> Skill_Fire) folds only if the build runs Fire skills; on a physical
Whirlwind Barb it must stay listed. This is the recurring Gladiator-Marksman
scope lesson — resolve_scope says the path the scope NAMES, the gate decides
whether THIS build is on it.

Elements come from base `PowerNode.damage_type` ONLY. The derivation never
iterates `node.payloads`, so a `PayloadSpec.forced_damage_type` (an
enchant/variant payload element, not the build's element) can't reach the
profile: Barbarian_Whirlwind is a Physical skill (base damage_type=0) that
carries forced-FIRE payloads; iterating those would wrongly admit Skill_Fire
and fold Cremator's onto a physical WW — the exact regression the gate prevents.
"""

from __future__ import annotations

from dataclasses import dataclass

from .scope_resolve import ScopeTarget, element_int

# Skill-bar entries that are explicit placeholders, not real missing powers — a
# build with only these missing is still a complete profile.
_PLACEHOLDER_PREFIXES = ("TODO", "PLACEHOLDER", "TBD")
# Tag prefixes the scope resolver actually emits (Skill_*/Keyword_*/Subpower_*);
# everything else on a PowerNode (Search_*, FILTER_*, engine tags) is noise the
# gate must not match against.
_PROFILE_TAG_PREFIXES = ("Skill", "Keyword", "Subpower")


@dataclass(frozen=True)
class BuildProfile:
    skill_tags: frozenset[str]   # Skill_*/Keyword_*/Subpower_* tokens the build runs
    power_stems: frozenset[str]  # specific power SNO stems the build runs
    elements: frozenset[int]     # eDamageType ints the build deals (base type only)
    missing: tuple[str, ...]     # skill-bar entries with no power file
    primary_missing: bool        # a non-placeholder skill is missing -> low confidence


def _is_placeholder(skill: str) -> bool:
    up = skill.upper()
    return any(up.startswith(p) for p in _PLACEHOLDER_PREFIXES)


def derive_build_profile(graph, build: dict) -> BuildProfile:
    """Derive the run-profile from `build['skills']` (a list of power SNO stems)
    by exact-stem lookup into graph.powers_by_name — NOT via resolve_scope, which
    keys on display names, not SNOs. A skill-bar entry with no power file is
    recorded in `missing`; if any non-placeholder entry is missing the profile is
    incomplete (`primary_missing`), and the caller should prefer list-don't-fold
    over gating on a partial picture."""
    skills = build.get("skills") or []
    pbn = getattr(graph, "powers_by_name", {})
    tags: set[str] = set()
    stems: set[str] = set()
    elements: set[int] = set()
    missing: list[str] = []
    for skill in skills:
        node = pbn.get(skill)
        if node is None:
            missing.append(skill)
            continue
        stems.add(node.name)
        # base eDamageType only — forced payload types are not the build's element
        if node.damage_type is not None and node.damage_type >= 0:
            elements.add(node.damage_type)
        for tag in (node.primary_tag, *node.tags):
            if tag and tag.split("_", 1)[0] in _PROFILE_TAG_PREFIXES:
                tags.add(tag)
    primary_missing = any(not _is_placeholder(m) for m in missing)
    return BuildProfile(
        skill_tags=frozenset(tags),
        power_stems=frozenset(stems),
        elements=frozenset(elements),
        missing=tuple(missing),
        primary_missing=primary_missing,
    )


def build_runs_path(target: ScopeTarget, profile: BuildProfile) -> bool:
    """Does the build actually run the path a resolved scope names? Consulted ONLY
    for specific_skill / skill_tag / damage_type (bucket + unresolvable bypass the
    profile and are handled by the caller — bucket-scoped mults list to avoid the
    nucleus double-count, unresolvable always lists). A damage_type union ('Holy
    and Fire') matches if the build deals ANY of its elements ('bleed' has no clean
    eDamageType int and only matches when the build profile literally carries it,
    which it never does here -> lists)."""
    if target.category == "specific_skill":
        return any(stem in profile.power_stems for stem in target.target)
    if target.category == "skill_tag":
        return any(tok in profile.skill_tags for tok in target.target)
    if target.category == "damage_type":
        ints = {element_int(name) for name in target.target}
        return any(i is not None and i in profile.elements for i in ints)
    return False
