"""Roadmap #2b: scope -> damage-path resolver (standalone module, no score move).

`resolve_scope(scope, class_name) -> ScopeTarget` classifies a descshapes mult's
raw `scope` string into one of five categories and resolves it to a concrete
damage path FOR A GIVEN BUILD CLASS:

  specific_skill -> power SNO stem(s)      (data-built per-class name index)
  skill_tag      -> Skill_*/Keyword_*/Subpower_* token(s)  (curated, anchored to
                    the d4data GBID group-56 skill-tag registry — the seal universe)
  damage_type    -> eDamageType element name(s)  (0=Physical..6=Holy + DoT folds)
  bucket         -> a buckets.py damage bucket key (crit_damage/vulnerable/
                    overpower/global)
  unresolvable   -> carried, NEVER folded into any product (cross-class leak /
                    enemy-state / bespoke transient pool / no damage path)

THE CLASS GATE is the load-bearing safety rule, and the reason `class_name` is an
input: a specific_skill scope is trusted ONLY when it resolves to a power in the
BUILD'S OWN class power set. A scope that matches only another class's power
(a Druid build's 'Fireball' -> Sorcerer_Fireball, leaking via a broad classFilter)
is gated to unresolvable. This is build-context-FREE (a power's owning class is a
fact of the data), so it lives here. The complementary GLADIATOR-SCOPE SAFETY
rule — does the build actually RUN that element/skill/path — needs the full build
loadout and lives in decompose (2c); this module resolves the path the scope
NAMES and lets 2c decide whether it applies.

Nothing reads ScopeTarget yet. decompose integration (applying a resolved mult to
its path / bucket accumulator) is 2c, the score-moving step. This module is pure
and validated against tests/data/chain_extractor_corpus.json (the 8-class,
219-resolution harvest). Self-skips downstream when vendor/d4data is absent.
"""

from __future__ import annotations

import functools
import re
from dataclasses import dataclass, field

from .d4data import iter_power_files

# Build classes, in CLASS_INDEX order. The per-class power index keys off the
# class name appearing as an underscore-delimited segment in a power filename
# stem (Sorcerer_Fireball, X1_Barbarian_WeaponThrow, S12_Wanderer_Spiritborn_*).
_CLASSES = (
    "Sorcerer",
    "Druid",
    "Barbarian",
    "Rogue",
    "Necromancer",
    "Spiritborn",
    "Paladin",
    "Warlock",
)

# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------
SPECIFIC_SKILL = "specific_skill"
SKILL_TAG = "skill_tag"
DAMAGE_TYPE = "damage_type"
BUCKET = "bucket"
UNRESOLVABLE = "unresolvable"


@dataclass(frozen=True)
class ScopeTarget:
    """The resolution of one scope string for one build class.

    `target` is a tuple so compounds (skill SETs, element unions, tag unions)
    have one shape. `intersect` carries the SECOND axis of a two-axis compound
    ('Pyromancy Critical Strike' = skill_tag Skill_Fire INTERSECT crit bucket).
    `reason` is a short diagnostic, load-bearing for unresolvable rows (it names
    WHY — cross_class_leak / enemy_state / bespoke_pool / no_path / soft).
    """

    category: str
    target: tuple[str, ...] = ()
    resolvable: bool = False
    intersect: str | None = None  # second axis for compound scopes
    reason: str = ""
    leak_class: tuple[str, ...] = field(default_factory=tuple)  # for cross-class diagnostics


# ---------------------------------------------------------------------------
# eDamageType elements + DoT keyword folds
# ---------------------------------------------------------------------------
# Raw eDamageType ints (PowerNode.damage_type). The resolver targets element
# NAMES (stable, human-auditable); decompose maps name -> the shared
# Multiplicative_Damage_Type_Percent_Bonus(<int>) pool.
_ELEMENT_INT = {
    "physical": 0,
    "fire": 1,
    "lightning": 2,
    "cold": 3,
    "poison": 4,
    "shadow": 5,
    "holy": 6,
}
# DoT keyword sub-types fold to their element pool. Bleed has no clean eDamageType
# int (it is Physical-over-time) — it resolves to a 'bleed' pseudo-element pool.
_DOT_FOLD = {
    "burning": "fire",
    "poisoning": "poison",
    "bleeding": "bleed",
    "bleed": "bleed",
}
# element-as-skill-tag: 'Fire Skill' / 'Cold Skill' is the Skill_<Element> TAG, a
# DISTINCT axis from the Fire ELEMENT (the spec's load-bearing split, proven by
# the Sorc seal universe carrying Pyromancy(Skill_Fire) and Fire(element)
# separately). Reached only when the scope carries the word 'Skill'.
_ELEMENT_SKILL_TAG = {
    "fire": "Skill_Fire",
    "cold": "Skill_Cold",
    "lightning": "Skill_Lightning",
    "shadow": "Skill_Shadow",
    "poison": "Skill_Poison",
    # no Skill_Holy token exists in GBID group 56 — 'Holy Skill' has no element-tag
    # form (Holy is a damage element + the Paladin skill families); a 'Holy Skill'
    # scope falls through to the Holy element / Justice-family tag instead.
}

# ---------------------------------------------------------------------------
# Bucket keywords
# ---------------------------------------------------------------------------
# Ordered: first keyword found in the cleaned scope wins. crit_damage NEVER means
# crit CHANCE (the chain emitter already excludes chance brackets upstream).
_BUCKET_KEYWORDS = (
    ("critical strike", "crit_damage"),
    ("vulnerable", "vulnerable"),
    ("overpower", "overpower"),
)

# ---------------------------------------------------------------------------
# skill_tag display-name -> token map. Every token is anchored to GBID group 56
# (the canonical skill-tag registry / seal universe) by the validation suite.
# Generic family slots apply to all classes; the rest are class-scoped because a
# display name can map to different tokens by class (Necro 'Summon' ->
# Skill_Primary_Minion vs Sorc/Warlock 'Summon' -> Skill_Primary_Summoning).
# ---------------------------------------------------------------------------
_TAG_GENERIC = {
    "basic": "Skill_Primary_Basic",
    "core": "Skill_Primary_Core",
    "ultimate": "Skill_Primary_Ultimate",
}
_TAG_BY_CLASS: dict[str, dict[str, str]] = {
    "Sorcerer": {
        "pyromancy": "Skill_Fire",
        "shock": "Skill_Lightning",
        "frost": "Skill_Cold",
        "conjuration": "Skill_Primary_Conjuration",
        "mastery": "Skill_Primary_Mastery",
        "enchantment": "Skill_Enchantment",
        "summon": "Skill_Primary_Summoning",
    },
    "Druid": {
        "companion": "Skill_Primary_Companion",
        "storm": "Skill_Nature_Magic_Storm",
        "earth": "Skill_Nature_Magic_Earth",
        "nature magic": "Skill_Nature_Magic",
        "versatile": "Skill_Versatile",
        "werewolf": "Skill_Wolf",
        "werebear": "Skill_Bear",
        "human": "Skill_Human",
    },
    "Barbarian": {
        "ancient": "Skill_Ancient",
        "weapon mastery": "Skill_Primary_Weapon_Mastery",
        "brawling": "Skill_Primary_Brawling",
    },
    "Rogue": {
        "marksman": "Skill_Marksman",
        "cutthroat": "Skill_Cutthroat",
        "trap": "Skill_Trap",
        "grenade": "Skill_Grenade",
        "agility": "Skill_Primary_Agility",
        "imbuement": "Skill_Primary_Imbuements",
        "shade": "Skill_Shade",
        "reload": "Keyword_Reload",
        "stun grenades": "Subpower_StunGrenades",
        "arrow storms": "Subpower_ArrowStorm",
    },
    "Necromancer": {
        "bone": "Skill_Bone",
        "blood": "Skill_Blood",
        "corpse": "Skill_Primary_Corpse",
        "minion": "Skill_Primary_Minion",
        "summon": "Skill_Primary_Minion",
        "summons": "Skill_Primary_Minion",
        "darkness": "Skill_Shadow",
        "desecrated ground": "Subpower_DesecratedGround",
    },
    "Spiritborn": {
        "centipede": "Skill_Spirit_Soil",
        "eagle": "Skill_Spirit_Sky",
        "gorilla": "Skill_Spirit_Forest",
        "jaguar": "Skill_Spirit_Plains",
        "incarnate": "Skill_Incarnate",
        "potency": "Skill_Primary_Potency",
    },
    "Paladin": {
        "zealot": "Skill_Zealot",
        "juggernaut": "Skill_Juggernaut",
        "disciple": "Skill_Disciple",
        # 'Judicator' Skills carry the Skill_Divine tag, NOT a Skill_Judicator
        # (which does not exist in group 56). Data-derived: the seal affix
        # Talisman_SealAffix_Set_Paladin_03_JudicatorSkillDamage scales off
        # Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(Skill_Divine). The
        # earlier 'judicator'->no_tag lexicon miss looked only for Skill_Judicator.
        "judicator": "Skill_Divine",
        # soft: no Skill_Justice family tag; 'Justice Skills' best-maps to the
        # slot family head. Flagged in resolve_scope (reason='soft').
        "justice": "Skill_Primary_Justice",
    },
    "Warlock": {
        "demonology": "Skill_Demonology",
        "abyss": "Skill_Abyss",
        "hellfire": "Skill_Hellfire",
        "occult": "Skill_Occult",
        "sigil": "Skill_Primary_Sigil",
        "lesser demon": "Skill_Lesser_Demon",
        "soul shard": "Skill_Primary_SoulShard",
        "archfiend": "Skill_Primary_Archfiend",
        "summon": "Skill_Primary_Summoning",
        "brimstones": "Keyword_Brimstone",
        "brimstone": "Keyword_Brimstone",
    },
}
# Display names whose token resolution is SOFT (flagged, not blindly trusted).
_SOFT_TAGS = {("Paladin", "justice")}

# specific_skill display-name -> power stem aliases, where the filename differs
# from the display name (renames / variant-only powers). class-scoped.
_SKILL_ALIAS: dict[tuple[str, str], str] = {
    ("Barbarian", "mighty throw"): "X1_Barbarian_WeaponThrow",
    ("Rogue", "smoke grenade"): "Rogue_SmokeBomb",
    # display 'Shadow Imbuement' -> power stem 'Rogue_ShadowImbue' (the display
    # 'Imbuement' suffix, file 'Imbue' — the plural/suffix collider in _keys can't
    # bridge 'imbuement'!='imbue'). Cold/Poison Imbuement share the pattern but no
    # affix scopes to them today, so only the referenced one is aliased.
    ("Rogue", "shadow imbuement"): "Rogue_ShadowImbue",
    ("Druid", "shred"): "Druid_Shred_NEW",
    # 'Earth Spike' -> Druid_Earthspike_Instant (the only Earthspike power stem;
    # the '_Instant' suffix keeps 'earthspike' out of the stem index).
    ("Druid", "earth spike"): "Druid_Earthspike_Instant",
    ("Spiritborn", "soar"): "Spiritborn_Soar_Override",
    ("Paladin", "advance"): "Paladin_Advance_lunge",
    ("Paladin", "judgement"): "Keyword_Judgement",  # Oath keyword, no single power file
    # 'Falling Star' -> S12_Wanderer_Paladin_FallingStar (the Paladin dev-codename
    # 'Wanderer' seasonal stem, the analogue of X1_Barbarian_WeaponThrow). The
    # stale 'falling star'->no_power lexicon miss predated crediting that stem.
    ("Paladin", "falling star"): "S12_Wanderer_Paladin_FallingStar",
    ("Sorcerer", "meteorites"): "Sorcerer_Meteor",  # Meteor's falling projectiles
}

# Scopes that are capture artifacts / bespoke transient pools / enemy-state with
# NO player damage path. Carried-listed, never folded (the conservative
# discipline). Keyed by the cleaned lowercase scope.
_UNRESOLVABLE_LEXICON = {
    "stored": "bespoke_pool",  # absorb-and-erupt per-second ramp
    "this": "capture_artifact",  # pronoun capture (Willpower-scaled payload)
    "skills": "capture_artifact",  # bare generic capture — not a trustworthy global
    "knocked down": "enemy_state",
    "inner sight": "enemy_state",
    "wing strike": "no_power",  # Arbiter-form attack, no Paladin_WingStrike power SNO
    "berserking": "buff_self_mult",  # mult-on-the-buff's-own-bonus, not a damage path
    "command fallen": "summon_sno",
    "abodian": "summon_sno",
    "laalish": "summon_sno",
    # 'You deal [x] increased damage to enemies in Base Sigil [areas]' — a
    # POSITIONAL enemy-state gate (Warlock04_03 set capstone), not a skill named
    # 'Base Sigil'. The 'Sigil' skill_tag (Skill_Primary_Sigil) still resolves.
    "base sigil": "positional_area",
    # 'Profane and Macabre Skills' — LoH Necro set-flavor families with NO
    # data-layer tag (no Skill_Profane / Skill_Macabre in group 56).
    "profane and macabre": "no_tag",
    # 'Crackling Energy deals [x] increased damage' — a Sorc RESOURCE-proc pool
    # (Sorcerer_CracklingEnergy_{Passive,Pickup,Spawn} variants, no single
    # cast-skill damage path); folding to any one variant is a wrong-scope guess.
    "crackling energy": "bespoke_mechanic",
    # 'Your Lightning Bolts deal [x] increased damage' — the aspect's own proc
    # payload (legendary_druid_130), no player Lightning Bolt skill SNO.
    "lightning bolts": "no_power",
}

# leading filler words stripped from a specific_skill scope before name lookup
_LEADING_FILLER = {
    "next", "your", "the", "all", "a", "an", "its", "his", "their", "this",
    "returning", "pestilent", "lupine",  # known buff/adjective prefixes
    "or", "and",
}
# trailing noise stripped from a scope ('Ground Stomp's Casts' -> 'Ground Stomp')
_TRAILING_NOISE = ("casts", "cast", "skills", "skill", "enemies", "enemy")


def _alnum(text: str) -> str:
    """Lowercase, drop everything but [a-z0-9]."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _singular(key: str) -> str:
    """Crude English singularization of a normalized (alnum-only) key. Indexed on
    BOTH raw and singular forms on each side, so plural/singular mismatches in the
    game's own naming ('Charged Bolts' -> ChargedBolt, 'Dancing Bolt' ->
    DancingBolts) collide regardless of direction."""
    if key.endswith("ies") and len(key) > 4:
        return key[:-3] + "y"
    if key.endswith("oes") and len(key) > 4:
        return key[:-2]
    if (key.endswith("ches") or key.endswith("shes") or key.endswith("sses")) and len(key) > 4:
        return key[:-2]
    if key.endswith("s") and not key.endswith("ss") and len(key) > 3:
        return key[:-1]
    return key


def _keys(name: str) -> set[str]:
    """Normalized lookup keys for a name fragment. Generates BOTH the
    apostrophe-only-removed form (keeps the s, so display "Tyrant's Grasp"
    matches the CamelCase tag suffix "TyrantsGrasp") AND the possessive-stripped
    form (drops 's, so "Ground Stomp's" / "Boulder's" match the bare power
    suffix), each in raw + singular — covering the game's inconsistent
    plural/possessive naming in every direction."""
    low = name.lower()
    forms = {_alnum(low), _alnum(re.sub(r"'s\b", "", low))}
    keys: set[str] = set()
    for f in forms:
        if f:
            keys.add(f)
            keys.add(_singular(f))
    return keys


@functools.lru_cache(maxsize=1)
def _power_index() -> dict[str, dict[str, str]]:
    """Per-class {normkey -> power stem}, built purely from filename stems +
    Skill_<Class>_ rename tags. No JSON parse for the stem keys (fast over ~10k
    files); the rename-tag layer parses only the 8 classes' own power files.

    Stem keys: for every stem containing a class name as an underscore segment,
    the suffix-after-class is normalized (raw + singular). When several stems
    share a normkey, the shortest suffix wins (the base skill, not _Passive/
    _Enhanced/_VFX variants). The Skill_<Class>_<X> rename tags (Warlock
    Demonform: Dread Claws -> Skill_Warlock_DreadClaws -> Warlock_ShadowShred)
    fill keys the stem layer misses, never overriding a real stem.
    """
    # stem layer ------------------------------------------------------------
    # per class: normkey -> (stem, rank) where rank = (suffix_len, n_segments).
    # Smaller rank wins, so a tie on suffix length prefers the canonical
    # class-first base power (Sorcerer_Fireball, 2 segs) over a seasonal/variant
    # stem that merely contains the class (S02_Bloodseeker_Sorcerer_Fireball,
    # 4 segs) and over _Passive/_Enhanced variants (longer suffix).
    staged: dict[str, dict[str, tuple[str, tuple[int, int]]]] = {c: {} for c in _CLASSES}
    for path in iter_power_files():
        stem = path.name.removesuffix(".pow.json")
        segs = stem.split("_")
        for cls in _CLASSES:
            if cls in segs:
                suffix = "".join(segs[segs.index(cls) + 1:])
                if not suffix:
                    continue
                rank = (len(suffix), len(segs))
                for k in _keys(suffix):
                    # skip pure-numeric keys (item-power suffixes like '100'/'002'
                    # pollute the index; no real scope string is a bare number, so
                    # this is inert today but a latent 2c footgun — PR #68 review)
                    if k.isdigit():
                        continue
                    prev = staged[cls].get(k)
                    if prev is None or rank < prev[1]:
                        staged[cls][k] = (stem, rank)
                break
    index: dict[str, dict[str, str]] = {
        c: {k: v[0] for k, v in staged[c].items()} for c in _CLASSES
    }

    # rename-tag layer ------------------------------------------------------
    # parse each class's own powers; map Skill_<Class>_<X> -> stem under the
    # normkey of <X>, only where the stem layer has no entry.
    from .powers import build_power_nodes

    for cls in _CLASSES:
        nodes, _ = build_power_nodes(cls + "_")
        prefix = f"Skill_{cls}_"
        for node in nodes:
            for tag in (node.primary_tag, *node.tags):
                if tag and tag.startswith(prefix):
                    for k in _keys(tag[len(prefix):]):
                        index[cls].setdefault(k, node.name)
    return index


def _resolve_one_skill(part: str, class_name: str) -> str | None:
    """One skill fragment -> a power stem in this class, or None (gate-respecting:
    only this class's index is searched)."""
    cleaned = re.sub(r"'s\b", "", part.strip().lower())
    if (alias := _SKILL_ALIAS.get((class_name, cleaned))) is not None:
        return alias
    idx = _power_index().get(class_name, {})
    for k in _keys(part):
        if k in idx:
            return idx[k]
    return None


def _resolves_any_class(part: str) -> tuple[str, ...]:
    """Classes (other than the queried one) whose index matches this fragment —
    used to label a miss as a cross-class leak vs a genuine no-path."""
    out = []
    idx = _power_index()
    for cls in _CLASSES:
        if any(k in idx.get(cls, {}) for k in _keys(part)):
            out.append(cls)
    return tuple(out)


_SPLIT = re.compile(r"\s*(?:,?\s+and\s+|\s*,\s*or\s+|\s*,\s*|\s+or\s+|\s*/\s*)\s*")


def _strip_filler(part: str) -> str:
    words = part.strip().split()
    while words and words[0].lower().strip(",") in _LEADING_FILLER:
        words = words[1:]
    while words and words[-1].lower().strip(",") in _TRAILING_NOISE:
        words = words[:-1]
    return " ".join(words)


def _clean(scope: str) -> str:
    """Strip a leading 'next '/'your '/'the ' and a trailing ' Casts'/' Cast'
    tail once, preserving internal structure (incl. a trailing ' Skill' that the
    tag-form regex needs) for downstream split/keyword checks."""
    s = scope.strip()
    s = re.sub(r"^(?:next|your|the)\s+", "", s, flags=re.I)
    s = re.sub(r"\s+casts?$", "", s, flags=re.I)
    return s.strip()


def resolve_scope(scope: str | None, class_name: str) -> ScopeTarget:
    """Resolve a descshapes mult's raw scope for a build of `class_name`.

    Order: global -> two-axis compound (skill/tag INTERSECT bucket) -> bucket ->
    skill_tag -> damage_type -> specific_skill -> unresolvable. The curated
    skill_tag and damage_type lexicons are disjoint by construction (display tag
    names vs element names), so their relative order is safe.
    """
    if scope is None:
        return ScopeTarget(BUCKET, ("global",), True, reason="global_unverified")
    raw = _clean(scope)
    low = raw.lower().strip()

    # global / no-scope ----------------------------------------------------
    # An absent scope is a GLOBAL bucket target at this interface, but resolvable
    # here does NOT license 2c to fold it into the whole-build product. The
    # PR #68 review's 14-affix Warlock census found 0/14 None mults genuinely
    # global — ~31 cross-class None rows are upstream oblique-subject recovery
    # FAILURES (the skill name is a disconnected sentence subject descshapes did
    # not connect), which would over-apply if multiplied globally (the Gladiator
    # over-application the spec warns of). reason='global_unverified' is the 2c
    # signal: confirm the source desc is genuinely unscoped ('all damage' / a
    # clean 'you deal' with no skill subject) before folding; default
    # list-don't-fold until roadmap-#2 oblique-subject recovery lands.
    if low in ("", "none", "global", "none (global)", "none (global/unscoped)"):
        return ScopeTarget(BUCKET, ("global",), True, reason="global_unverified")

    # explicit unresolvable lexicon (bespoke pools, enemy-state, capture noise)
    lex_key = re.sub(r"'s\b", "", low)
    if lex_key in _UNRESOLVABLE_LEXICON:
        return ScopeTarget(UNRESOLVABLE, (), False, reason=_UNRESOLVABLE_LEXICON[lex_key])

    # multi-scope capture artifact: a '/'-delimited list of many subjects is a
    # talisman-socket-style smorgasbord spanning classes (no single affix
    # legitimately scopes to 5+ disjoint skills) — list, never fold.
    if len([p for p in raw.split("/") if p.strip()]) >= 5:
        return ScopeTarget(UNRESOLVABLE, (), False, reason="multi_scope_capture")

    # bucket / two-axis compound ------------------------------------------
    for kw, bucket in _BUCKET_KEYWORDS:
        if kw in low:
            # merged crit-CHANCE + crit-DAMAGE capture ('Strike Chance and
            # Critical Strike') is unresolvable as a string — the chance half is
            # not a damage mult; 2c splits it with the sibling-bracket context.
            if kw == "critical strike" and "chance" in low:
                return ScopeTarget(UNRESOLVABLE, (), False, reason="crit_chance_merge")
            # strip the bucket phrase; whatever remains is a candidate second axis
            rest = re.sub(re.escape(kw) + r"s?", "", low).strip(" ()'")
            rest = re.sub(r"'s\b", "", rest).strip()
            if rest:
                # a known tag prefix -> skill_tag INTERSECT bucket; a known skill
                # -> specific_skill INTERSECT bucket; an unknown buff prefix
                # (Lupine Ferocity's) -> bucket only.
                tag = _lookup_tag(rest, class_name)
                if tag:
                    return ScopeTarget(SKILL_TAG, (tag,), True, intersect=bucket,
                                       reason="compound_tag_bucket")
                skill = _resolve_one_skill(rest, class_name)
                if skill:
                    return ScopeTarget(SPECIFIC_SKILL, (skill,), True, intersect=bucket,
                                       reason="compound_skill_bucket")
            return ScopeTarget(BUCKET, (bucket,), True, reason="bucket")

    # skill_tag ------------------------------------------------------------
    if (tag := _lookup_tag(raw, class_name)) is not None:
        soft = (class_name, low) in _SOFT_TAGS
        return ScopeTarget(SKILL_TAG, (tag,), True, reason="soft" if soft else "skill_tag")
    # 'Trap and Grenade' / 'X and Y' tag UNION
    parts = [p for p in _SPLIT.split(raw) if p.strip()]
    if len(parts) > 1:
        tags = [t for p in parts if (t := _lookup_tag(p, class_name))]
        if len(tags) == len(parts) and tags:
            return ScopeTarget(SKILL_TAG, tuple(tags), True, reason="tag_union")

    # damage_type ----------------------------------------------------------
    dt = _resolve_damage_type(raw)
    if dt is not None:
        return dt

    # specific_skill (class-gated) ----------------------------------------
    skills = []
    leaks: set[str] = set()
    for p in parts if len(parts) > 1 else [raw]:
        frag = _strip_filler(p)
        if not frag:
            continue
        hit = _resolve_one_skill(frag, class_name)
        if hit:
            skills.append(hit)
        else:
            leaks.update(_resolves_any_class(frag))
    if skills:
        return ScopeTarget(SPECIFIC_SKILL, tuple(dict.fromkeys(skills)), True,
                           reason="skill_set" if len(skills) > 1 else "specific_skill")
    if leaks:
        return ScopeTarget(UNRESOLVABLE, (), False, reason="cross_class_leak",
                           leak_class=tuple(sorted(leaks)))

    return ScopeTarget(UNRESOLVABLE, (), False, reason="no_path")


def _lookup_tag(text: str, class_name: str) -> str | None:
    """skill_tag token for a display name, class-aware. Handles the '<Element>
    Skill' tag form (Fire Skill -> Skill_Fire) distinctly from the Fire element."""
    low = re.sub(r"'s\b", "", text.strip().lower())
    # '<element> skill(s)' -> the Skill_<Element> tag (distinct from the element)
    m = re.fullmatch(r"([a-z]+)\s+skills?", low)
    if m and m.group(1) in _ELEMENT_SKILL_TAG:
        return _ELEMENT_SKILL_TAG[m.group(1)]
    # plural/singular collide (the map keys are singular — 'companion', 'minion' —
    # but a scope can be plural: 'Companions deal...', 'Your Minions deal...'). Try
    # the raw form first, then its singular, exactly the bidirectional collapse the
    # specific_skill path already gets from _singular in _keys.
    byclass = _TAG_BY_CLASS.get(class_name, {})
    for key in (low, _singular(low)):
        if key in _TAG_GENERIC:
            return _TAG_GENERIC[key]
        if key in byclass:
            return byclass[key]
    return None


def _resolve_damage_type(scope: str) -> ScopeTarget | None:
    """Element / DoT-keyword scopes. Compound 'X and Y' -> element union;
    'Non-Physical' -> the multi-element complement of Physical; partial compounds
    (one side unresolvable, e.g. 'Corrupting and Frostbite') -> unresolvable."""
    low = re.sub(r"'s\b", "", scope.strip().lower())
    if low in ("non-physical", "nonphysical", "non physical"):
        return ScopeTarget(DAMAGE_TYPE,
                           tuple(e for e in _ELEMENT_INT if e != "physical"),
                           True, reason="element_complement")
    parts = [p.strip() for p in re.split(r"\s+and\s+|\s*,\s*", low) if p.strip()]
    elems, unresolved = [], False
    for p in parts:
        if p in _ELEMENT_INT:
            elems.append(p)
        elif p in _DOT_FOLD:
            elems.append(_DOT_FOLD[p])
        else:
            unresolved = True
    if not elems:
        return None
    if unresolved:
        # partial compound — conservative: list, don't fold a half-known scope
        return ScopeTarget(UNRESOLVABLE, tuple(elems), False, reason="partial_element")
    return ScopeTarget(DAMAGE_TYPE, tuple(dict.fromkeys(elems)), True,
                       reason="element_union" if len(elems) > 1 else "damage_type")


def element_int(name: str) -> int | None:
    """eDamageType int for a resolved element name (None for the 'bleed' pseudo
    pool, which has no clean eDamageType)."""
    return _ELEMENT_INT.get(name)
