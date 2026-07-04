"""Desc-shape detector: cap raises that exist ONLY in description text.

Census finding (docs/effect-graph/coverage-census.md): powers carry no
attribute payloads in the dump, so for 1,358 power-backed affixes (the
aspect/unique universe) the mechanic's semantics live exclusively in the
Maxroll catalog's desc strings. The Tidal lesson: `legendary_necro_109`
(+2-4 Maximum Overpower while Fortified — Phil's +8 at 2H imprint) was
misfiled as an engine because the Keyword tag was all the scorer could see.

This module detects the CAP-RAISE desc shapes mechanically:
- "Maximum <family>" raisers  → scoreable cap raisers [maxroll-desc]
- "over your Maximum" grants  → over-cap shapes (charm registry territory;
  detected and counted here, scored via magnitude._CHARM_DESC_SHAPES)

Markup MUST be stripped before matching ({c_number}...{/c} tokens sit
between words — naive regex over raw descs returns 0 and lies).

Skills are scanned for the census report only (Valloch's +4 Max OP lives
in the skill tree, which has no chassis slot yet — recorded gap).

Aspect legendary ranks come from the catalog's maximumRank[2] per affix
(validated 4/4 against live web ranges, PR #40 review — Tidal 3 → 2-4
matching Phil's +8 anchor at 2H; Deeper Shadows 5 → 2-6). The 2H doubling
applies only to offensive codex aspects with ROLLED values — constants
never double, and defensive/utility aspects can't sit on weapons [web].
"""

from __future__ import annotations

import functools
import re
from dataclasses import dataclass, replace

from kb import maxroll_catalog as mc

from .setbonus import required_pieces as _set_required_pieces

_MARKUP = re.compile(r"\{[^}]*\}")
_FAMILIES = ("Overpower", "Resolve", "Ferocity", "Shadowform", "Fervor")
_MAX_RAISER = re.compile(
    r"Maximum\s+(" + "|".join(_FAMILIES) + r")(?:\s+stacks)?(?:\s+is|\s+are)?\s+(?:increased|stacks increased)?",
    re.I,
)
_MAX_RAISER_LOOSE = re.compile(r"Maximum\s+(" + "|".join(_FAMILIES) + r")", re.I)
_OVER_CAP = re.compile(r"over\s+your\s+Maximum|overfill\s+your", re.I)
_CONDITION = re.compile(r"[Ww]hile(?:\s+you\s+(?:are|have))?\s+([A-Za-z0-9 ]{3,48}?)[,.]")

# Equip gates ('While <Name> Charm(s) [is/are] equipped') are STRUCTURAL, never a
# gameplay condition: the charm being socketed is always true whenever the seal is
# live, so tagging it as the mult's condition is strictly worse than no condition
# — it LOSES the real gameplay gate a seal desc carries after it. Every seal opens
# with one ('While Tenacity Charm equipped, you gain 10%[x] increased Damage while
# you have Barrier active'); first-While-wins captured the equip gate and dropped
# the Barrier gate (PR #83 review). Skip it as a condition CANDIDATE.
_EQUIP_GATE = re.compile(
    r"^[Ww]hile\s+(?:at\s+least\s+\d+\s+)?[A-Za-z0-9 ]+?\s+Charms?\s+(?:is\s+|are\s+)?equipped\b",
    re.I,
)


def _gameplay_condition(text: str) -> re.Match | None:
    """First `_CONDITION` match in `text` that is a real GAMEPLAY gate — skipping
    the always-true equip gate a seal desc opens with. Returns the match (group(1)
    is the condition token) or None when the only gate is the equip gate / there is
    no gate at all. The equip-gate skip is what lets Tenacity_01 surface its real
    'Barrier active' gate instead of the structural 'Tenacity Charm equipped'."""
    for cm in _CONDITION.finditer(text):
        if _EQUIP_GATE.match(cm.group(0)):
            continue
        return cm
    return None


# --- shared clause-bound condition capture (pipeline loop 2 #13) --------------
# A damage mult's gate lives in the bracket's OWN clause. Three families the
# While-only _CONDITION regex never saw fold UNCONDITIONALLY today and would
# inflate the scorer arm: (1) enemy-STATE postfix qualifiers ('increased damage
# to Chilled enemies' / 'to enemies affected by your DoT') — a postfix on the
# damage clause, not a While-clause; (2) kill-window ('Every N kills ...') and
# (3) crowd-size ('if there are at least N enemies nearby') triggers. All scoped
# to the bracket's clause so a gate in a DIFFERENT clause/sentence can't attach
# to this bracket — the Warlock04_03 sub-clause trap: '...deal 200%[x] increased
# damage to enemies in Base Sigil Skills, doubled while the Power Within is
# unleashed' — the 'while' gate governs the sub-clause 'doubled', NOT the base
# 200%[x], so it must not become the base mult's condition.
#
# Backward we stop only at a SENTENCE boundary (period-not-decimal / newline /
# semicolon) so a leading 'While X, ...' gate in the same sentence stays in
# clause; forward we ALSO stop at a comma and a downside 'but' conjunction, which
# is what scopes the sub-clause gate out. A '.' inside a decimal ('1.5 seconds')
# is not a boundary (the Spirit04_03 truncation the flat _CONDITION [,.] hit).
_SENT_BOUND = re.compile(r"\.(?!\d)|[;\r\n]")
_FWD_CLAUSE_BOUND = re.compile(r"\.(?!\d)|[,;\r\n]|\s+but\b")

# --- shared clause segmenter (pipeline loop 3 #24) ----------------------------
# Every "sentence/clause bound near a bracket" scan in this module reduces to one
# of two primitives: _scan_back (low bound of a span ENDING at a position) and
# _scan_fwd (high bound of a span STARTING at a position). Before #24 six call
# sites open-coded this with bespoke re.finditer / str.rfind loops that had drifted
# apart in edge behavior (#91/#89/#100); the primitives share the MECHANICS while
# each site keeps its OWN bound pattern and delimiter-keep policy, so the divergence
# is preserved explicitly (parameterized), never unified — unifying the semantics is
# a separate slice that would move the census (byte-identical dump = #24's gate).
#
# Preserved divergences (why there are several *_BACK patterns, not one):
#   pattern             decimal-safe  delim chars         keep_delim  used by
#   _SENT_BOUND         yes           . ; \r \n           no (end)    _clause_window back,
#                                                                     _chain floor guard
#   _AMP_SENT_BACK      no            . ; \r \n           no (end)    _escaped_enemy_amp
#   _SET_SENT_BACK      no            . \r                yes (start) set_tier s0
#   _PERIOD             no            .                   yes (start) escaped_x sent_start;
#                                                         (fwd)       set_tier s1
#   _CLAUSE_DELIM       no            . ; , \r \n and/but/or  no (end) _polarity_clause_head
#   _INTRA_CHAIN_SPLIT  no            , ; and/but         no (end)    _chain floor split
# (decimal-safety, char set and keep_delim are each a site's CURRENT behavior.)
#
# KNOWN CHARACTERIZED RESIDUALS (from #100's audit — NOT fixed here; both are
# zero-instance in the current catalog and fixing either is a semantics change that
# needs census justification): (1) a comma-set-off same-sentence LEADING 'While X,
# ...' gate resolves to None instead of attaching (the forward clause bound stops at
# the comma before the bracket); (2) a no-coordinator juxtaposed postfix can leak
# into a following bracket's clause when no split token separates them.
_AMP_SENT_BACK = re.compile(r"[.;\r\n]")
_SET_SENT_BACK = re.compile(r"[.\r]")
_PERIOD = re.compile(r"\.")


def _scan_back(
    desc: str,
    start: int,
    bound: re.Pattern[str],
    *,
    keep_delim: bool = False,
    frm: int = 0,
) -> int:
    """Low bound of the span ending at `start`: just past the LAST `bound` match in
    [frm, start) (keep_delim=False → match.end(), delimiter dropped from the span)
    or at the match's own start (keep_delim=True → match.start(), delimiter kept in
    the span); `frm` (default 0) when there is no match."""
    pos = frm
    for mm in bound.finditer(desc, frm, start):
        pos = mm.start() if keep_delim else mm.end()
    return pos


def _scan_fwd(desc: str, frm: int, bound: re.Pattern[str]) -> int:
    """High bound of the span starting at `frm`: the start of the NEXT `bound` match
    at/after `frm`, else len(desc). The delimiter is always excluded (every forward
    call site wants the delimiter position as the exclusive upper bound)."""
    mm = bound.search(desc, frm)
    return mm.start() if mm else len(desc)


def _clause_window(desc: str, start: int, end: int, floor: int = 0) -> tuple[int, int]:
    """The bracket's own clause span [lo, hi) in `desc`. Backward to the nearest
    sentence boundary; forward to the nearest clause boundary (comma / 'but' /
    sentence end). Decimal-safe. Both escaped-x and set_tier condition extraction
    run through this so their sentence bounds agree (scanner_disagreements → 0).

    `floor` is a hard lower bound on the backward span (default 0 = no bound, so
    single-bracket / chain[0] extraction is byte-identical). A chain[1+] bracket
    passes the end of the PREVIOUS bracket's clause (via _chain_condition_floor) so
    its condition can't reach back into that clause and inherit its gate — the #91
    T1 fix (pipeline loop 3 #21). Segments via the shared _scan_back/_scan_fwd
    primitives (pipeline loop 3 #24)."""
    lo = max(_scan_back(desc, start, _SENT_BOUND), floor)
    hi = _scan_fwd(desc, end, _FWD_CLAUSE_BOUND)
    return lo, hi


# While-gate matcher for a clause WINDOW: like _CONDITION but the capture also
# terminates at end-of-window and at a coordinating 'and'/'but' (so 'while moving
# and for 1.5 seconds after' → 'moving', 'while you have Shadowform but each cast
# consumes 1 stack' → 'Shadowform'). Apostrophe allowed for named states.
_WHILE_GATE = re.compile(
    r"[Ww]hile(?:\s+you\s+(?:are|have))?\s+([A-Za-z0-9' ]{3,55}?)(?:\s+(?:and|but)\b|[,.]|\s*$)"
)
# compound equip gate: 'While <X> Charm(s) equipped and <gameplay gate>' — the
# equip half is structural (always true when the seal is live), but the gate
# joined by 'and' is real and must survive (PR #89 latent risk).
_EQUIP_AND_GATE = re.compile(
    r"\s+and\s+(?:you\s+(?:are|have)\s+)?([A-Za-z0-9' ]{3,48}?)(?:[,.]|\s*$)", re.I
)


def _clause_gameplay_condition(window: str) -> str | None:
    """First real gameplay 'While' gate in a clause window, skipping the always-
    true equip gate a seal opens with — but recovering a gate compounded onto it
    ('While Wisdom Charm equipped and you have Barrier active' → 'Barrier
    active')."""
    for cm in _WHILE_GATE.finditer(window):
        if _EQUIP_GATE.match(cm.group(0)):
            am = _EQUIP_AND_GATE.match(window, cm.end(1))
            if am:
                return am.group(1).strip()
            continue
        return cm.group(1).strip()
    return None


# enemy-STATE postfix families (part a). 'to <State> enemies' and 'to enemies
# affected by <X>' — the damage clause deals MORE to an enemy in a state, so the
# state is a target-side gate (uptime = how much of the fight the target sits in
# it), not a global mult.
_ENEMY_STATE_WORDS = (
    r"Chilled|Frozen|Injured|Vulnerable|Stunned|Slowed|Immobilized|Feared|Tainted"
    r"|Poisoned|Burning|Bleeding|Dazed|Shocked|Knocked\s+Down|Crowd[\s-]?Controlled"
    r"|Dominated|Marked|Berserking|Hindered|Weakened|Restrained"
)
_TARGET_STATE = re.compile(
    r"\bto\s+(" + _ENEMY_STATE_WORDS + r")\s+[Ee]nemies\b", re.I
)
_TARGET_AFFECTED = re.compile(
    r"\bto\s+[Ee]nemies\s+(?:affected|marked)\s+by\s+([A-Za-z0-9' ]{3,44}?)(?:[,.]|\s*$)",
    re.I,
)
# 'to enemies that are <State>[ or <State>]' — the relative-clause phrasing of the
# same target-state gate (Legendary_Druid_116_x2 'to enemies that are Hindered or
# Weakened').
_TARGET_THAT_ARE = re.compile(
    r"\bto\s+[Ee]nemies\s+that\s+are\s+((?:" + _ENEMY_STATE_WORDS
    + r")(?:\s+or\s+(?:" + _ENEMY_STATE_WORDS + r"))?)\b", re.I
)


def _norm_state(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    if re.fullmatch(r"crowd[\s-]?controlled", s, re.I):
        return "Crowd-Controlled"
    return " ".join(w.capitalize() for w in s.split())


def _target_condition(window: str) -> str | None:
    m = _TARGET_STATE.search(window)
    if m:
        return "target: " + _norm_state(m.group(1))
    m = _TARGET_THAT_ARE.search(window)
    if m:
        parts = re.split(r"\s+or\s+", m.group(1).strip(), flags=re.I)
        return "target: " + " or ".join(_norm_state(p) for p in parts)
    m = _TARGET_AFFECTED.search(window)
    if m:
        x = re.sub(r"\s+effects?$", "", m.group(1).strip(), flags=re.I).strip()
        return "target: affected by " + x
    return None


# kill-window / crowd-size triggers (part b). Both are proc-like population gates:
# the mult only holds inside a kill streak / when enough enemies are packed, so
# its realized uptime is a build-dependent INPUT — conditional, never global.
_KILL_WINDOW = re.compile(r"\b[Ee]very\s+(\d+)\s+kills?\b", re.I)
_CROWD_ATLEAST = re.compile(
    r"\bif\s+there\s+are\s+(?:at\s+least|(\d+)\s+or\s+more)\s*(\d+)?\s*enemies\s+nearby",
    re.I,
)
# Lucky_03-class inversion: the bonus rides the 'otherwise' branch of 'less than N
# … or <bonus> otherwise', i.e. it applies at N+ nearby.
_CROWD_LESSTHAN_OTHERWISE = re.compile(
    r"\bless\s+than\s+(\d+)\s+enemies\s+nearby\b.*\botherwise\b", re.I | re.S
)


def _trigger_condition(window: str) -> str | None:
    m = _KILL_WINDOW.search(window)
    if m:
        return f"trigger: every {m.group(1)} kills"
    m = _CROWD_ATLEAST.search(window)
    if m:
        n = m.group(1) or m.group(2)
        return f"trigger: {n}+ enemies nearby"
    m = _CROWD_LESSTHAN_OTHERWISE.search(window)
    if m:
        return f"trigger: {m.group(1)}+ enemies nearby"
    return None


def _clause_condition(desc: str, start: int, end: int, floor: int = 0) -> str | None:
    """The normalized gate governing the damage bracket at [start, end): a
    gameplay While-gate, else an enemy-STATE / affected-by target gate, else a
    kill-window / crowd-size trigger — all scoped to the bracket's own clause.
    Shared by escaped-x, pipe-x and set_tier so their condition capture agrees.
    `floor` bounds the backward window for a chain[1+] bracket (the #91 T1 fix);
    default 0 leaves chain[0] / single-bracket capture unchanged."""
    lo, hi = _clause_window(desc, start, end, floor)
    window = desc[lo:hi]
    return (
        _clause_gameplay_condition(window)
        or _target_condition(window)
        or _trigger_condition(window)
    )


# chain[1+] backward-window floor (pipeline loop 3 #21 — the #91 T1 fix). A multi-
# bracket affix's LATER damage brackets must not inherit the FIRST bracket's gate:
# 'deal [a] increased damage to Crowd Controlled enemies and [b] increased damage to
# Elites' (necro_104) tagged [b] 'target: Crowd-Controlled'; '...to Vulnerable
# enemies, and [b] ...to Knocked Down enemies' (rogue_150_x2) tagged [b] 'target:
# Vulnerable' — both because the backward window ran to sentence start and first-match
# won bracket 0's clause. The floor bounds bracket N's backward window so only its OWN
# preceding clause gates it. 'and' splits here (unlike _FWD_CLAUSE_BOUND, which keeps
# 'while moving and for 1.5s' together) precisely because it coordinates two damage
# clauses.
_INTRA_CHAIN_SPLIT = re.compile(r",|;|\s+(?:and|but)\b")


def _chain_condition_floor(desc: str, prev_end: int, start: int) -> int:
    """Backward-window floor for a chain[1+] bracket at `start`, given the previous
    MATCHED bracket ended at `prev_end`. When a SENTENCE boundary separates the two,
    _clause_window's own backward-to-sentence scan already isolates this bracket's
    clause — including its OWN leading 'While X,' (S05_BSK_Malignant_Necro_001's
    second sentence 'While you have no active Minions, you deal [b] ...') — so the
    floor is just prev_end (a no-op past the sentence bound). In the SAME sentence the
    two brackets are coordinated clauses ('… to Vulnerable enemies, and … to Knocked
    Down enemies'); clip at the LAST coordinator/comma between them so this bracket's
    gate comes from its own clause, not the previous bracket's trailing target postfix
    or leading While."""
    if _SENT_BOUND.search(desc, prev_end, start):
        return prev_end
    return _scan_back(desc, start, _INTRA_CHAIN_SPLIT, frm=prev_end)


# imprinting on a two-handed weapon doubles a ROLLED legendary value
# [game-known]; constants ({c_number} text) do not double, and only
# OFFENSIVE codex aspects are weapon-imprintable [web: PR #40 review —
# Glynn's Anvil is defensive/armor-slot; its +2 is a constant]
IMPRINT_2H_FACTOR = 2.0


# value sources, anchored to the Maximum-phrase itself (PR-pending lesson:
# attributes[0] is NOT the raise value — paladin_036's attr 1 is a damage
# mult while its Fervor raise is the literal 1)
_CONST_BEFORE = re.compile(
    r"\b(\d+)\s+Maximum\s+(?:" + "|".join(_FAMILIES) + r")", re.I
)
_CONST_AFTER = re.compile(
    r"Maximum\s+(?:" + "|".join(_FAMILIES) + r")(?:\s+stacks)?\s+"
    r"(?:is|are)?\s*increased\s+by\s+(\d+)\b",
    re.I,
)
_FORMULA_RAISE = re.compile(
    r"Maximum\s+(?:" + "|".join(_FAMILIES) + r")(?:\s+stacks)?\s+"
    r"(?:is|are)?\s*increased\s+by\s+\[([^\]|]+)",
    re.I,
)
_AFFIX_VALUE_REF = re.compile(r"\bAffix_Value_(\d+)\b")


@dataclass(frozen=True)
class DescCapRaise:
    affix_name: str
    family: str  # lowercase family token
    condition: str | None  # e.g. 'Fortified' / 'Healthy'; None = unconditional
    over_cap: bool
    const_value: float | None  # literal raise ("gain 4 Maximum Overpower")
    formula: str | None  # the desc's OWN bracketed raise formula (e.g.
    # 'Floor(Affix_Value_1)') — references resolved against the affix's
    # attribute rolls by name. const/formula both None = value source
    # unresolved; never scored, always counted.
    desc: str  # stripped text, audit trail

    @property
    def value_resolved(self) -> bool:
        return self.const_value is not None or self.formula is not None


def strip_markup(desc: str | None) -> str:
    return _MARKUP.sub("", desc or "")


@functools.lru_cache(maxsize=1)
def scan_affixes() -> dict[str, DescCapRaise]:
    """Every Maxroll affix whose stripped desc carries a cap-raise shape.

    over_cap takes PRECEDENCE over the max-raiser match: Gladiator's "...up
    to 4 over your Maximum Overpower" contains the literal text "Maximum
    Overpower" — classifying it as a max raiser would score its 90-120 mult
    roll as a +120 cap raise."""
    out: dict[str, DescCapRaise] = {}
    for name, entry in mc.affixes().items():
        desc = strip_markup(entry.get("desc"))
        if not desc:
            continue
        over = bool(_OVER_CAP.search(desc))
        m = _MAX_RAISER_LOOSE.search(desc)
        if not (m or over):
            continue
        cond = _CONDITION.search(desc)
        const = None if over else (_CONST_BEFORE.search(desc) or _CONST_AFTER.search(desc))
        fm = None if (over or const) else _FORMULA_RAISE.search(desc)
        out[name] = DescCapRaise(
            affix_name=name,
            family=m.group(1).lower() if m else "overpower",
            condition=cond.group(1).strip() if cond else None,
            over_cap=over,
            const_value=float(const.group(1)) if const else None,
            formula=fm.group(1).strip() if fm else None,
            desc=desc[:200],
        )
    return out


def resolve_affix_value_refs(formula: str | None, affix) -> str | None:
    """Substitute self-affix `Affix_Value_N` references in `formula` with the
    affix's matching attribute roll formulas (each wrapped in parens). Returns
    None — never a guess — when:

      * `formula` is None,
      * a referenced `Affix_Value_N` has no matching attribute on THIS affix, or
      * the formula carries a `#` DUAL-SOURCE cross-ref (`Affix_Value_N#Other`),
        which names ANOTHER affix's value and resolves through the numeric
        evaluator (evaluate.py), not this self-affix string substitution.

    Shared by the desc cap-raiser path (PASS 2.5) and the scoped-mult payoff roll
    (scorer PASS 2.7): both render the desc's OWN bracket formula, so both want
    the same Affix_Value expansion against the same affix attributes."""
    if formula is None:
        return None
    if "#" in formula:
        return None  # dual-source cross-ref — not self-affix substitutable
    rolls: dict[str, str] = {}
    for attr in affix.attributes:
        if attr.attr_name and _AFFIX_VALUE_REF.fullmatch(attr.attr_name):
            spec = attr.value
            roll = (
                spec.inline_formula
                if spec.kind == "inline"
                else (spec.ranges[-1].formula if spec.kind == "gbid" and spec.ranges else None)
            )
            if roll:
                rolls[attr.attr_name] = roll
    out = formula
    for ref in set(_AFFIX_VALUE_REF.findall(out)):
        key = f"Affix_Value_{ref}"
        if key not in rolls:
            return None
        out = re.sub(rf"\b{key}\b", f"({rolls[key]})", out)
    return out


def resolve_formula(hit: DescCapRaise, affix) -> str | None:
    """Substitute Affix_Value_N references in the desc's raise formula with
    the affix's matching attribute roll formulas. None when any reference
    can't be resolved — never a guess."""
    return resolve_affix_value_refs(hit.formula, affix)


@functools.lru_cache(maxsize=1)
def _aspect_affix_names() -> frozenset[str]:
    """Affixes wrapped by an Asp_* codex file, resolved via each wrapper's
    snoAffix TARGET (PR #40 review: filename-existence probes only worked
    because APFS is case-insensitive, and missed _x2 retargets)."""
    import json as _json

    from .d4data import D4DATA_ROOT

    names: set[str] = set()
    for path in (D4DATA_ROOT / "json" / "base" / "meta" / "Aspect").glob(
        "*.asp.json"
    ):
        try:
            target = _json.loads(path.read_text()).get("snoAffix")
        except Exception:
            continue
        if isinstance(target, dict) and target.get("name"):
            names.add(target["name"])
    return frozenset(names)


def imprint_doubling_applies(affix_name: str, hit: DescCapRaise) -> bool:
    """The 2H ×2 applies ONLY to (a) codex aspects (Asp_* wrapper), (b) of
    the OFFENSIVE category (weapon-imprintable [web]), (c) whose raise value
    is ROLLED (desc formula), never a text constant (PR #40 review: Glynn's
    Anvil +2 is a defensive armor-slot constant; Zealot's Covenant's +1 is a
    constant beside its rolled damage bracket)."""
    if hit.const_value is not None:
        return False
    if affix_name not in _aspect_affix_names():
        return False
    return (mc.affixes().get(affix_name) or {}).get("category") == 0


def rank_for_roll(affix_name: str, roll: str) -> int:
    """Max legendary rank per affix from the catalog's maximumRank[2] —
    validated 4/4 against live web value ranges (PR #40 review; e.g.
    Tidal 3 → 2-4, Deeper Shadows 5 → 2-6). min=1; expected=midpoint."""
    mr = (mc.affixes().get(affix_name) or {}).get("maximumRank") or []
    mx = int(mr[2]) if len(mr) > 2 and mr[2] else 1
    return {"min": 1, "expected": max(1, round((1 + mx) / 2)), "max": mx}[roll]


@functools.lru_cache(maxsize=1)
def scan_skills() -> dict[str, str]:
    """Skill-tree entries with cap-raise desc shapes — census/report only;
    the chassis has no skill slot (coverage-census gap #2)."""
    out: dict[str, str] = {}
    for name, entry in mc.skills().items():
        desc = strip_markup(entry.get("desc"))
        if desc and _MAX_RAISER_LOOSE.search(desc):
            out[name] = desc[:160]
    return out


_XMARK_BRACKET = re.compile(r"\[([^\]|]+)\|([^|\]]*x[^|\]]*)\|?\]", re.I)

# --- damage-clause grammar (roadmap #1: class-agnostic phrase widening) ----
# A damage MULTIPLIER clause is a positive 'increased/more/bonus/additional ...
# damage' on the PLAYER's own output. The old _DMG_PHRASE was a 3-literal
# allow-list that only matched contiguous 'increased damage' — it dropped every
# class whose damage text interposes an element/skill qualifier ('increased Fire
# damage', 'increased Pyromancy Skill damage', 'increased Critical Strike
# Damage') or uses a synonym ('bonus/additional damage') or a passive/possessive
# order. The widened grammar tolerates the interposed qualifier and CAPTURES it
# as the mult's scope. `qual` is case-sensitive Title-case capped at <=4 tokens
# so it cannot run into the rest of the sentence; verbs carry explicit [Ii].
_QUAL = r"(?P<qual>(?:(?:[A-Z][\w'-]*|and|or|of|the)\s+){0,5}?)"
# bracket TAIL (clause follows the bracket): '[x] increased <qual>damage',
# 'bonus <qual>damage', 'more damage'. Anchored at tail start = adjacency guard.
_DMG_PHRASE_TAIL = re.compile(
    r"^\s*(?:[Ii]ncreased|[Mm]ore|[Bb]onus|[Aa]dditional)\s+" + _QUAL + r"[Dd]amage\b"
)
_DMG_PHRASE_TAIL_REV = re.compile(r"^\s*[Dd]amage\s+increased\b")
# bracket HEAD (clause precedes, ending at 'by [x]'): active / possessive /
# genitive. 'increases your <qual>damage by', 'increases the damage of <scope2>
# by', 'grants/gains/builds up ... damage by', elided-verb 'and damage by'.
# 'by another / by an additional' adverb tail (pipeline loop 2 #13, part d): a
# damage-increase clause can interpose the adverb between 'by' and the bracket
# ('their damage is increased by another 25%[x]', 'increases the damage by an
# additional 10%[x]') — the old `by\s*$` anchor dropped them (descshapes-escaped-x
# census leftover). Optional so the plain 'by [x]' form is untouched; shared with
# the passive head so the pipe-x AND escaped-x scope grammar both recover it.
_BY_ADVERB = r"\s*by\s*(?:(?:an?\s+additional|another)\s+)?$"
_DMG_PHRASE_HEAD = re.compile(
    r"(?:[Ii]ncreas\w+|[Gg]ains?|[Gg]rants?|[Bb]uilds?\s+up|[Ii]nflicts?|\band)\s+"
    r"(?:the\s+|all\s+|your\s+|its\s+|his\s+|their\s+)*"
    + _QUAL +
    r"[Dd]amage(?:\s+dealt)?"
    r"(?:\s+(?:of|to|they\s+take|you\s+(?:deal|do))\s+"
    r"(?P<scope2>(?:[A-Za-z][\w'-]*\s+){0,6}?))?"
    + _BY_ADVERB
)
# synonym-before-bracket: 'deal an additional/bonus [x] damage' — the synonym
# sits in the head and the bare 'damage' noun in the tail.
_DMG_SYN_HEAD = re.compile(r"(?:increased|more|bonus|additional)\s*$", re.I)
_DMG_TAIL_NOUN = re.compile(r"^\s*" + _QUAL + r"[Dd]amage\b")
# passive: '<qual>damage is/are increased by [x]'
_DMG_PHRASE_HEAD_PASSIVE = re.compile(
    _QUAL + r"[Dd]amage(?:\s+bonus)?\s+(?:is|are)\s+increased" + _BY_ADVERB
)
# seal/list bare-noun: '+[Multiplicative_*|%x|] <qual>Damage'. Only fires for the
# set-seal universe (name) or a Multiplicative_ formula, which are unambiguously
# x-chain by construction — there the bare 'Damage' noun is the mult, no verb.
_DMG_BARE_NOUN = re.compile(
    r"^\s*" + _QUAL + r"[Dd]amage(?:\s+(?:to|[Oo]ver\s+[Tt]ime)\b|\b)"
)
# bare damage-noun after an ACTION verb, NO 'increased/bonus' adjective (roadmap
# #1 census families verb_bare_damage_noun + grant_crit_vuln_op_damage — pipeline
# loop #6a). The pipe x-mark itself carries the multiplicative polarity (the same
# licensing the set-seal bare-noun path already uses); here ANY deal/gain/grant/
# gaining verb governing the bracket promotes the bare 'damage' noun to a mult.
# Without this, 'grants your Earth Skills [x] Critical Strike Damage', 'You gain
# [x] Vulnerable Damage', 'Your Earth Skills deal [x] damage to Healthy enemies',
# and 'grant [x] Shock damage' were all dropped — the old grammar only fired when
# an 'increased/more/bonus/additional' adjective preceded 'damage'.
_DMG_VERB_HEAD = re.compile(
    r"(?:[Dd]eals?|[Gg]ains?|[Gg]aining|[Gg]rants?|[Ii]nflicts?)\s+"
    r"(?:you\s+|your\s+|its\s+|his\s+|their\s+|a\s+|an\s+|[A-Z][\w'-]*\s+){0,4}?$"
)
# elided-verb conjunct: '<granted stat> and [x] <Category> Damage' — the grant
# verb attaches to the prior stat, so the bracket has no adjacent verb. Accepted
# ONLY for a mult-CATEGORY noun tail (paladin_040: '...Critical Strike Chance and
# [x] Critical Strike Damage'), never a bare 'damage' (too loose).
_DMG_ELIDED_AND = re.compile(r"\band\s*$", re.I)
_DMG_MULT_CATEGORY = re.compile(
    r"^\s*" + _QUAL + r"(?:Critical\s+Strike|Vulnerable|Overpower)\s+Damage\b"
)
# non-output tail guard for the bare-noun branch: '<qual> Damage Reduction' opens
# with the word 'Damage' (so _DMG_BARE_NOUN would match it) but is DEFENSIVE and
# must never be collected (sorc_128 'grants you [x] Damage Reduction').
_DMG_BARE_NONOUTPUT = re.compile(
    r"^\s*(?:[A-Z][\w'-]*\s+){0,4}?[Dd]amage\s+[Rr]eduction", re.I
)
# offensive amplification: '<enemies> take [x] ... damage from you'. The subject
# of 'take' is the ENEMY, so this is our output, NOT the defensive 'you take'
# framing the polarity guard rejects. Only DEFINITIVE offensive markers qualify —
# 'damage from you' in the tail (spiritborn_014) or 'by you take' in the head
# (Druid_119) — so a genuine defensive 'you take [x] damage' is never mistaken.
_DMG_ENEMY_TAKE_HEAD = re.compile(r"\btake\s*$", re.I)
_DMG_FROM_YOU_TAIL = re.compile(r"[Dd]amage\s+from\s+(?:you|me)\b")
_DMG_BY_YOU_TAKE = re.compile(r"by\s+(?:you|me)\s+take\s*$", re.I)

# polarity guard: defensive / echo / cost framings that must never be collected
# even when x-marked (the word 'damage' appears but it isn't our output mult).
_DMG_NEGATIVE = re.compile(
    r"less\s+damage|reduced\s+damage|[Dd]amage\s+[Rr]eduction"
    r"|[Yy]ou\s+take\b|Burns?\s+you", re.I
)
# clause boundaries for scoping the polarity guard: sentence punctuation plus the
# coordinating conjunctions that join a downside clause to a benefit clause
# ('... take [%] reduced damage AND you deal [x] increased Summon Damage' —
# legendary_necro_053). One clause's defensive polarity must not poison a DIFFERENT
# clause's genuine damage grant, so the veto only sees the bracket's own clause.
_CLAUSE_DELIM = re.compile(r"[.;,\r\n]|\b(?:and|but|or)\b", re.I)


def _polarity_clause_head(desc: str, start: int) -> str:
    """The pre-bracket text back to the nearest clause boundary — the clause that
    grammatically governs the bracket at `start`. Replaces the flat head[-40:]
    window so a preceding tradeoff/downside clause ('your Minions take [%] reduced
    damage and ...') can't false-veto a later clause's real mult (slice 6b).
    Segments via the shared _scan_back primitive (pipeline loop 3 #24)."""
    return desc[_scan_back(desc, start, _CLAUSE_DELIM) : start]
# per-unit must be ADJACENT to the damage phrase — a trailing drain clause
# ('but 3 Fury Drains per second') must not tag the mult per-second
_PER_UNIT = re.compile(r"damage\s+(?:per|for each|for every)\s+(?:stack of\s+)?([A-Za-z][\w ]{2,28}?)(?:[,.\r\n]| you| they| when| while|$)", re.I)
# the mult's SUBJECT: '<subject> deal(s) [x] increased damage'. Anchored at a
# clause boundary (incl. ';') so it cannot swallow a preceding verb clause.
_SUBJECT = re.compile(r"(?:^|[,.;]\s*)([A-Za-z][\w' ]{1,44}?)\s+deals?\s*$", re.I)
_RAMP = re.compile(r"up to \[([^\]|]+)", re.I)


def _clean_scope(qual: str | None) -> str | None:
    """Normalize a captured qualifier into a scope token, or None if generic."""
    if not qual:
        return None
    s = qual.strip().rstrip(",")
    # drop leading determiners/connectors the qual may have absorbed
    s = re.sub(r"^(?:all|your|the|its|his|their|of|from|and|this|stored|with|to|next)\s+", "", s, flags=re.I).strip()
    # 'Pyromancy Skill' / 'Brawling Skills' -> keep the family, drop trailing Skill(s)
    s = re.sub(r"\s+Skills?$", "", s).strip()
    # generic objects/pronouns are NOT a damage path — treat as global (None) so
    # an interposed qualifier (the real scope) wins over a genitive object like
    # 'from you' / 'them' (S10_Ring_Sorc_102: 'increasing all Lightning damage
    # they take from you' — scope is Lightning, not 'from you').
    if not s or s.lower() in (
        "all", "your", "you", "the", "its", "his", "their", "of", "and", "or",
        "from you", "enemies", "them", "it", "they", "him", "her",
    ):
        return None
    return s


def _generic_subject(subject: str | None) -> bool:
    if subject is None:
        return True
    s = subject.strip().lower()
    s = s.removeprefix("your ").removeprefix("you ").strip()
    return s in ("", "you", "damage", "damage dealt", "deal", "skills")


@dataclass(frozen=True)
class DescMult:
    affix_name: str
    formula: str  # the bracket's own formula (Affix_Value_N refs resolvable)
    per_unit: str | None  # 'Overpower' for per-stack; 'point of Fury' etc.
    condition: str | None
    desc: str
    scope: str | None = None  # the SUBJECT when not generic ('Fire Skill
    # Casts', 'Dust Devils') — scoped mults apply only to that damage path
    # (PR #47 review: Cremator's fire-only mult multiplied globally = the
    # Gladiator-Marksman lesson recurring)
    ramp_ceiling: str | None = None  # 'up to [F]' ramp shapes: the ceiling
    # formula (Starless 10% -> up to 50%); sustained play sits at the ceiling
    # Roadmap #2a: when an affix carries 2+ damage mults, chain_role tells the
    # consumer how to combine them — 'stack' multiplies, 'alternate'/'supersede'
    # take max() (mutually-exclusive / "increases to" replacement), 'base' is a
    # lone mult. chain_group ties related mults in one affix together.
    chain_role: str | None = None  # 'base' | 'stack' | 'alternate' | 'supersede'
    chain_group: int | None = None

    @property
    def per_stack_family(self) -> str | None:
        """The stack family token when per_unit IS a stack family."""
        if self.per_unit and self.per_unit.lower() in (
            f.lower() for f in _FAMILIES
        ):
            return self.per_unit.lower()
        return None


# sentinel: no damage clause governs the bracket (distinct from a matched clause
# whose scope is generic/None). Callers translate this to a dropped bracket.
_NO_CLAUSE: object = object()


def _damage_clause_scope(
    name: str, desc: str, m: re.Match, tail: str, head: str, enemy_amp: bool
):
    """Shared x-mark damage-clause classifier for BOTH the pipe bracket
    (_XMARK_BRACKET) and the escaped-x bracket (_ESCAPED_X). Returns the captured
    scope (str | None — None = matched-but-generic) for a genuine positive
    player-damage clause governing the bracket at `m`, or `_NO_CLAUSE` when no
    such clause is present. PURE regex matching; the polarity veto stays with the
    callers (they scope it differently). Extracted from _match_damage_clause so
    escaped-x reuses the exact same grammar (roadmap #3) — the seal-set /
    Multiplicative bare-noun branch is inert for escaped-x by construction (its
    names aren't `Talisman_SealAffix_Set_` and its m.group(1) is a bare number, so
    it falls through to the verb-bare-noun branch, which is what escaped-x wants)."""
    tm = _DMG_PHRASE_TAIL.match(tail) or _DMG_PHRASE_TAIL_REV.match(tail)
    if tm:
        return _clean_scope(tm.groupdict().get("qual"))
    hm = _DMG_PHRASE_HEAD.search(head)
    hpm = _DMG_PHRASE_HEAD_PASSIVE.search(head) if not hm else None
    if hm:
        return _clean_scope(hm.group("scope2")) or _clean_scope(hm.group("qual"))
    if hpm:
        return _clean_scope(hpm.group("qual"))
    if _DMG_SYN_HEAD.search(head) and (tn := _DMG_TAIL_NOUN.match(tail)):
        # 'deal an additional [x] damage' — synonym in head, noun in tail
        return _clean_scope(tn.group("qual"))
    if name.startswith("Talisman_SealAffix_Set_") or "Multiplicative_" in m.group(1):
        bm = _DMG_BARE_NOUN.match(tail)
        return _clean_scope(bm.group("qual")) if bm else _NO_CLAUSE
    if (
        (_DMG_VERB_HEAD.search(head) or (enemy_amp and _DMG_ENEMY_TAKE_HEAD.search(head)))
        and _DMG_BARE_NOUN.match(tail)
        and not _DMG_BARE_NONOUTPUT.match(tail)
    ):
        # verb + bare 'damage' noun, NO adjective (the x-mark licenses the mult):
        # 'deal [x] damage', 'gain [x] Vulnerable Damage', 'grants your Earth Skills
        # [x] Critical Strike Damage', 'enemies take [x] damage from you'.
        return _clean_scope(_DMG_BARE_NOUN.match(tail).group("qual"))
    if _DMG_ELIDED_AND.search(head) and _DMG_MULT_CATEGORY.match(tail):
        # '<granted stat> and [x] Critical Strike Damage' — elided grant verb
        # (paladin_040). Accepted only for a mult-CATEGORY noun tail.
        return _clean_scope(_DMG_MULT_CATEGORY.match(tail).group("qual"))
    return _NO_CLAUSE


def _match_damage_clause(
    name: str, desc: str, m: re.Match, prev_end: int | None = None
) -> DescMult | None:
    """Match a damage-MULTIPLIER clause around the x-mark bracket `m` in `desc`.
    Returns a DescMult or None. PURE (no catalog access) so the phrase-grammar
    corpus can unit-test it directly on raw desc strings. `prev_end` is the end of
    the previous MATCHED damage bracket (None for the chain HEAD / a lone bracket);
    it bounds this bracket's condition window so a chain[1+] gate is its OWN clause's,
    not the previous bracket's (the #91 T1 fix). Roadmap #1: recognizes
    the interposed element/skill ('increased Fire damage', 'Pyromancy Skill
    damage'), bonus/additional synonyms, and active/passive/possessive orders
    that the old 3-literal _DMG_PHRASE dropped, and captures the qualifier as
    `scope`. Polarity invariant: only a positive 'increased/more/bonus/additional
    ... damage' on the PLAYER's own output is collected — never defensive
    ('You take', 'reduced/less damage') or self-damage ('Burns you')."""
    tail = desc[m.end() : m.end() + 80]
    head = desc[max(0, m.start() - 80) : m.start()]
    # offensive amplification ('enemies take [x] damage from you') is our output
    # even though it contains the 'take' the polarity guard would reject — flag it
    # up front so the guard honors it (roadmap #1 census family enemy_takes_amp).
    enemy_amp = bool(
        (_DMG_ENEMY_TAKE_HEAD.search(head) and _DMG_FROM_YOU_TAIL.search(tail))
        or _DMG_BY_YOU_TAKE.search(head)
    )
    scope = _damage_clause_scope(name, desc, m, tail, head, enemy_amp)
    if scope is _NO_CLAUSE:
        return None
    # polarity guard: reject defensive / self-damage framings. Scan only the
    # bracket's OWN CLAUSE (back to the nearest sentence/conjunction boundary),
    # NOT a flat head window — for two reasons. (1) A positive 'deal [x] increased
    # damage' bracket is often FOLLOWED by an unrelated downside clause ('... but
    # you take reduced damage'); the head-only scan already handled that tail
    # (adversarial review PR #65: cost the Warlock per-Wrath uniques). (2) A
    # PRECEDING downside clause can equally poison the head — legendary_necro_053's
    # 'your Minions take [%] reduced damage AND you deal [x] increased Summon
    # Damage' had its real mult silently dropped because 'reduced damage' sat
    # within head[-40:] though it belongs to the earlier clause. Clause-scoping the
    # head fixes that without re-scanning the tail (slice 6b; catalog-wide the veto
    # decision flips for exactly this one bracket, zero regressions).
    # Defensive 'less/reduced damage' tails never reach here anyway — _DMG_PHRASE
    # _TAIL only matches the positive 'increased/more/bonus/additional' synonyms.
    # enemy_amp exempts the 'enemies take ... from you' output from the 'you take'
    # veto (Druid_119's 'by you take'), keeping the defensive veto otherwise.
    if not enemy_amp and _DMG_NEGATIVE.search(_polarity_clause_head(desc, m.start())):
        return None
    # condition scoped to the bracket's own CLAUSE via the shared helper (pipeline
    # loop 2 #13): a gameplay While-gate, else an enemy-STATE / affected-by target
    # gate ('to Chilled enemies'), else a kill-window / crowd-size trigger — the
    # families the flat While-only _CONDITION missed, folding them global. per-unit
    # / ramp stay tail-scoped (Red Blessing's Healthy gates its CAP raise — PR #45).
    # For a chain[1+] bracket (prev_end set) the backward window is floored at the end
    # of the previous bracket's clause so it can't inherit that clause's gate (T1).
    floor = _chain_condition_floor(desc, prev_end, m.start()) if prev_end is not None else 0
    cond = _clause_condition(desc, m.start(), m.end(), floor)
    pm = _PER_UNIT.search(tail)
    ramp = _RAMP.search(tail)
    # legacy noun-then-verb subject ('<X> deals$') still feeds scope when the
    # qualifier capture was generic — but ONLY accept a clean skill-like subject
    # (Title-case words + simple connectors). A messy capture spanning a verb
    # clause ('costs 100 Spirit to cast and') is rejected to None: better an
    # unscoped mult than a garbage scope. Precise oblique-subject resolution
    # (skill referenced far from the bracket) is roadmap #2's scope->power job.
    if scope is None:
        subj_m = _SUBJECT.search(head)
        subj = _clean_scope(subj_m.group(1).strip()) if subj_m else None
        if subj and re.fullmatch(
            r"(?:[A-Z][\w'-]*|of|the|and|or)(?:\s+(?:[A-Z][\w'-]*|of|the|and|or))*", subj
        ):
            scope = subj
    return DescMult(
        affix_name=name,
        formula=m.group(1).strip(),
        per_unit=pm.group(1).strip() if pm else None,
        condition=cond,
        desc=desc[:200],
        scope=scope,
        ramp_ceiling=ramp.group(1).strip() if ramp else None,
    )


# Role classification (roadmap #2a, hardened per PR #67 review). An affix with
# 2+ damage mults combines them per their CONDITIONS — not a desc-global keyword:
#   ALTERNATE (mutually exclusive -> take max, never product): the mults carry
#     complementary conditions ('active Minions' vs 'no active Minions',
#     'Healthy' vs 'not Healthy'), OR 'instead' governs a damage clause. Erring
#     toward alternate is SAFE (max under-counts; stacking two exclusive mults
#     would OVER-count — the dangerous direction).
#   SUPERSEDE (conditional replacement -> max): the 'this bonus increases to [F]
#     against X' second bracket, emitted by the supersede-pair scan below (its
#     clause has no trailing 'damage' noun so the grammar misses it).
#   STACK (product): distinct co-applying mults with neither signal.
_NEG_COND = re.compile(r"\b(?:no|not|without|non|lack(?:ing)?|aren'?t|isn'?t)\b", re.I)
# 'instead' counts only when it governs a DAMAGE clause, not 'instead of <stat>'
_ALTERNATE_INSTEAD = re.compile(
    r"\binstead\b(?!\s+of\s+(?:Armor|Resource|Mana|Spirit|Fury|Essence|Energy|Cooldown|Block|Barrier|the\s+\w+\s+Cost))",
    re.I,
)
# supersede 2nd bracket: 'this bonus (is) increases to [F] against X' / 'further increased to [F]'
_SUPERSEDE_BRACKET = re.compile(
    r"(?:this\s+bonus|it|the\s+bonus)?\s*(?:is\s+)?(?:increases?|further\s+increased)\s+to\s*"
    r"\[([^\]|]+)\|[^|\]]*x[^|\]]*\|?\]([^.]{0,60})",
    re.I,
)


def _exclusive(mults: list[DescMult]) -> bool:
    """Two mults are mutually exclusive if their conditions are complementary —
    same stem, opposite negation ('active Minions' vs 'no active Minions')."""
    conds = [(m.condition or "").strip().lower() for m in mults if m.condition]
    for a in conds:
        a_stem = _NEG_COND.sub("", a).strip()
        a_neg = bool(_NEG_COND.search(a))
        for b in conds:
            if a is b:
                continue
            if a_stem and a_stem == _NEG_COND.sub("", b).strip() and a_neg != bool(_NEG_COND.search(b)):
                return True
    return False


def _classify_chain_roles(desc: str, mults: list[DescMult]) -> list[DescMult]:
    """Assign chain_role/chain_group to an affix's ordered damage mults. A lone
    mult is 'base'. With 2+, the mults' CONDITIONS decide how they combine."""
    if len(mults) <= 1:
        return [replace(m, chain_role="base") for m in mults]
    role = "alternate" if (_exclusive(mults) or _ALTERNATE_INSTEAD.search(desc)) else "stack"
    out = [replace(mults[0], chain_role="base", chain_group=0)]
    out += [replace(m, chain_role=role, chain_group=0) for m in mults[1:]]
    return out


def _append_supersede(desc: str, chain: list[DescMult]) -> list[DescMult]:
    """The 'this bonus increases to [F] against X' second bracket is a SUPERSEDE
    of the base mult (its clause has no 'damage' noun so _match_damage_clause
    misses it). Emit it inheriting the base scope, role='supersede', so 2c can
    take max(base, super) instead of dropping the higher conditional value."""
    if not chain:
        return chain
    sm = _SUPERSEDE_BRACKET.search(desc)
    if not sm:
        return chain
    f = sm.group(1).strip()
    if any(m.formula == f for m in chain):  # already captured as a real mult
        return chain
    base = chain[0]
    cond_m = _CONDITION.search(sm.group(2)) or re.search(
        r"against\s+([A-Za-z][\w ]{2,30}?)(?:\s+enemies|\s+monsters|[,.]|$)", sm.group(2), re.I
    )
    chain = chain + [replace(
        base, formula=f, ramp_ceiling=None,
        condition=cond_m.group(1).strip() if cond_m else base.condition,
        chain_role="supersede", chain_group=0,
    )]
    return [replace(chain[0], chain_group=0)] + chain[1:]


@functools.lru_cache(maxsize=1)
def scan_damage_mult_chains() -> dict[str, list[DescMult]]:
    """X-MARKED damage-mult CHAINS per affix (roadmap #2a). Unlike
    scan_damage_mults (which keeps only the first clause), this emits EVERY
    damage-mult bracket in order, then collapses 'up to [F]' ramp ceilings into
    the base mult's ramp_ceiling (never a second mult) and tags each with a
    chain_role (base/stack/alternate/supersede) so the consumer combines them
    correctly. Crit-CHANCE / cooldown / resource brackets are excluded upstream
    by _match_damage_clause (no 'damage' clause)."""
    out: dict[str, list[DescMult]] = {}
    for name, entry in mc.affixes().items():
        desc = strip_markup(entry.get("desc"))
        if not desc:
            continue
        mults: list[DescMult] = []
        # prev_end tracks the end of the previous MATCHED damage bracket so each
        # chain[1+] bracket gets a backward-window floor (T1). It stays None until the
        # first match, keeping the chain HEAD (chain[0]) byte-identical; a non-matching
        # bracket in between does not advance it.
        prev_end: int | None = None
        for m in _XMARK_BRACKET.finditer(desc):
            dm = _match_damage_clause(name, desc, m, prev_end)
            if dm is not None:
                mults.append(dm)
                prev_end = m.end()
        if not mults:
            continue
        # ramp collapse: a later bracket that IS a prior mult's 'up to [F]'
        # ceiling is not an independent mult — drop it (it's the sustained value
        # already carried on the base mult's ramp_ceiling).
        ceilings = {m.ramp_ceiling for m in mults if m.ramp_ceiling}
        mults = [m for i, m in enumerate(mults) if i == 0 or m.formula not in ceilings]
        out[name] = _append_supersede(desc, _classify_chain_roles(desc, mults))
    return out


@functools.lru_cache(maxsize=1)
def scan_damage_mults() -> dict[str, DescMult]:
    """Compat shim (roadmap #2a): the HEAD mult per affix — the first damage
    clause, identical to the pre-chain behavior. Consumers migrate to
    scan_damage_mult_chains incrementally; until then this preserves scoring."""
    return {name: chain[0] for name, chain in scan_damage_mult_chains().items()}


_ESCAPED_X = re.compile(r"(\d+(?:\.\d+)?)%\\?\[x\\?\]", re.I)
_SET_SKILL_SCOPE = re.compile(
    r"([A-Z][\w ]{2,28}?)\s+Skills\b|([A-Z][\w ]{2,24}?)\s+Skill\s+damage\b"
)
_SET_ELEMENT_SCOPE = re.compile(r"increased\s+([A-Z][\w ]{2,24}?)\s+damage")
_SET_PER_STACK = re.compile(
    r"per\s+(?:stack|each)|stacks?\s+up\s+to|for each", re.I
)
_SET_PROC = re.compile(r"\bWhen(?:ever)?\b")


@dataclass(frozen=True)
class SetTierMult:
    power_name: str  # Talisman_SetPower_X_NN
    value: float  # mult fraction (6.0 = x7.0 total when replaces)
    replaces: bool  # 'damage TO 600%' replaces the lower tier's value
    scope: str | None  # 'Marksman Skills' / 'Shadow and Cold' etc.
    condition: str | None
    desc: str
    per_stack: bool = False  # per-stack language — pool unmodeled, listed
    proc: bool = False  # 'When...' proc payloads — uptime unmodeled, listed
    # Piece count gating this tier, from SetItemBonus group 109 [data]
    # (Pipeline loop #1, 2026-07-02). A capstone with required_pieces > 2 is NOT
    # a free-standing charm — the miss that scored Kwatli's Grace / Everflame's
    # 5pc Overheat as independently equippable. None = ungated in group 109.
    required_pieces: int | None = None


@functools.lru_cache(maxsize=1)
def scan_set_tier_mults() -> dict[str, SetTierMult]:
    """Damage mults inside Talisman set-tier descs (ESCAPED x-mark
    constants the bracket detector can't see — the Sescheron lesson).

    CONSERVATIVE DEFAULTS (PR #48 review inverted the first draft's scope
    discipline on ~16/51 entries): a tier mult is eligible for scenario
    multiplication ONLY when positively generic — no skill-family scope,
    no element scope, no non-generic subject, no per-stack language, no
    'When...' proc gating. Everything else carries its attributes and is
    LISTED by the consumer, never multiplied."""
    out: dict[str, SetTierMult] = {}
    for name, entry in mc.affixes().items():
        if not name.startswith("Talisman_SetPower_"):
            continue
        desc = strip_markup(entry.get("desc"))
        if not desc:
            continue
        best = None
        for m in _ESCAPED_X.finditer(desc):
            window = desc[max(0, m.start() - 40) : m.end() + 40]
            if not re.search(r"damag", window, re.I):
                continue  # movement/size/non-damage escaped percents
            value = float(m.group(1))
            # sentence span via the shared primitives (#24): backward keeps the
            # leading '.'/'\r' delimiter (keep_delim), forward stops at the next
            # bare period — NOT decimal-safe, preserving this site's behavior.
            s0 = _scan_back(desc, m.start(), _SET_SENT_BACK, keep_delim=True)
            s1 = _scan_fwd(desc, m.end(), _PERIOD)
            sentence = desc[s0:s1]
            replaces = bool(
                re.search(r"damage\s+to\s+" + re.escape(m.group(1)) + r"%", desc, re.I)
            )
            scope = None
            sk = _SET_SKILL_SCOPE.search(sentence)
            if sk:
                cap = (sk.group(1) or sk.group(2) or "").strip()
                if cap.lower() not in ("your", "you", "increased", "and", "cast a"):
                    scope = cap
            el = _SET_ELEMENT_SCOPE.search(sentence)
            if scope is None and el:
                scope = el.group(1).strip()
            head = desc[max(0, m.start() - 60) : m.start()].rstrip()
            subj = _SUBJECT.search(head)
            if scope is None and subj and not _generic_subject(subj.group(1)):
                scope = subj.group(1).strip()
            # condition via the SHARED clause helper (pipeline loop 2 #13) so
            # set_tier and scan_escaped_x_mults agree on the same set-power descs
            # (scanner_disagreements → 0): it fixes the end-of-sentence gate
            # set_tier's period-stripping sentence missed (Necro03_01) and adds the
            # enemy-STATE target gate (Druid04_01 'to marked enemies'). scope /
            # per_stack / proc stay on the local sentence, unchanged.
            cand = (
                value,
                replaces,
                scope,
                _clause_condition(desc, m.start(), m.end()),
                bool(_SET_PER_STACK.search(sentence)),
                bool(_SET_PROC.search(sentence)),
            )
            if best is None or value > best[0]:
                best = cand
        if best:
            out[name] = SetTierMult(
                power_name=name,
                value=best[0] / 100.0,
                replaces=best[1],
                scope=best[2],
                condition=best[3],
                desc=desc[:200],
                per_stack=best[4],
                proc=best[5],
                # sno fallback symmetric with talisman.collect_set_tiers: the
                # catalog's affix id == the loader's snoAffix.__raw__ (group 109)
                required_pieces=_set_required_pieces(name, entry.get("id")),
            )
    return out


# ---- escaped-x multiplier extraction (roadmap #3, pipeline loop #6c) --------
# The pipe-x bracket detector (_XMARK_BRACKET) is blind to the OTHER way the
# catalog marks a multiplicative damage bonus: ESCAPED-X notation `N%\[x\]` (a
# baked designer constant rendered from `{c_number}N%{c_lightgray}\[x\]{/c}`,
# e.g. Cathan's `200%\[x\]` Zealot Skills). These are the named-[x] chains metas
# are made of (set capstones, charm seals, aspects, unique powers) and — outside
# the SetPower-specific scan_set_tier_mults — descshapes emitted nothing for them.
#
# DISCIPLINE ([[verify-bucket-position-primary-source]]): the `[x]` text mark
# denotes the game's own "x%" multiplicative rendering (op-7 Multiplicative_*
# position per the LoH damage-formula model), so on a genuine PLAYER-OUTPUT clause
# it IS multiplicative — but the mark alone doesn't prove the clause is player
# output. We therefore reuse the SAME clause grammar + slice-B polarity veto the
# pipe-x path uses, add an escaped-x self-damage guard (elided-subject 'but take
# N%[x] ... as Burning'), tag every shape with its SOURCE CLASS so downstream
# scoring can weigh a seal vs a set capstone, and carry the value SOURCE (the
# d4data static index the desc constant came from) rather than just the number.
_ESCAPED_RAMP_HEAD = re.compile(r"\bup\s+to\s*$", re.I)


@dataclass(frozen=True)
class EscapedXMult:
    affix_name: str
    source_class: str  # set_power|set_seal|aspect|legendary|unique|charm_mirror|generic
    value: float  # mult FRACTION: 10%[x] -> 0.10
    value_source: str  # 'static_index:N' (d4data arStaticValues provenance) or
    # 'desc_literal' (the baked constant matched no static — carried honestly)
    scope: str | None  # damage path the mult is confined to (None = global)
    condition: str | None  # 'Barrier active' / 'Injured' etc.
    per_unit: str | None  # per-stack / per-point ramp driver ('Skill Rank')
    ramp_ceiling: float | None  # 'up to N%[x]' sustained ceiling FRACTION
    enemy_amp: bool  # offensive amplification ('enemies take N%[x] ... from you')
    required_pieces: int | None  # SetItemBonus gate for set_power (PR #76), else None
    proc: bool  # a 'When…' proc gate governs the mult (its realized uptime is an
    # unmodeled INPUT, like SetTierMult.proc) — carried so the cleartime producer
    # emits a conditional (not sustained) profile for it, and so the two set-power
    # scanners agree on proc gating (PR #88: Pala01_03 SetTier proc=True vs escaped)
    desc: str


def _escaped_source_class(name: str) -> str:
    """Provenance bucket for an escaped-x affix (order matters: the charm-mirror
    and seal prefixes must win before the generic 'Unique in name' fallback)."""
    if name.startswith("Talisman_SetPower_"):
        return "set_power"
    if name.startswith("Talisman_SealAffix_"):
        return "set_seal"
    if name.startswith("Talisman_Charm_Affix_"):
        return "charm_mirror"  # a unique power mirrored onto a charm affix
    if name in _aspect_affix_names():
        return "aspect"  # codex-wrapped legendary (weapon-imprintable universe)
    if name.startswith("legendary_"):
        return "legendary"
    if "Unique" in name:
        return "unique"
    return "generic"


@functools.lru_cache(maxsize=None)
def _affix_static_values(name: str) -> tuple[float, ...]:
    """The d4data affix file's arStaticValues (the baked designer constants an
    escaped-x desc number is drawn from). Single-file read, memoized — only the
    ~40 escaped-x affixes ever hit this, never the full 6k-file parse. () when
    the file is absent (maxroll-only affix) or unreadable — never a guess."""
    import json as _json

    from .d4data import D4DATA_ROOT

    path = D4DATA_ROOT / "json" / "base" / "meta" / "Affix" / f"{name}.aff.json"
    try:
        arr = _json.loads(path.read_text()).get("arStaticValues") or ()
        return tuple(float(v) for v in arr if v is not None)
    except Exception:
        return ()


def _escaped_value_source(name: str, desc_number: float) -> str:
    """Trace the escaped-x desc constant to its d4data static index. The array
    stores the value as EITHER a percent-int (Cathan 200) or a fraction (Malice
    0.10), so we accept either reading; fraction-first so a value that appears in
    both forms resolves to its mult-fraction slot. 'desc_literal' when no static
    matches — the number is still carried, just without an index provenance."""
    statics = _affix_static_values(name)
    for i, v in enumerate(statics):
        if abs(v - desc_number / 100.0) < 1e-4 or abs(v - desc_number) < 1e-3:
            return f"static_index:{i}"
    return "desc_literal"


_ENEMY_WORD = re.compile(r"[Ee]nem(?:y|ies)\b")
# a first/second-person pronoun as the SUBJECT of 'take' is the DEFENSIVE framing
# ('…you take N%[x] increased damage') — the enemy elsewhere in the sentence is not
# the amp subject. PR #83 review bypass: 'When an enemy hits you, you take 25%[x]
# increased damage' (enemy is the subject of 'hits', 'you' of 'take').
_YOU_TAKE_SUBJECT = re.compile(r"\b(?:you|i|we|us|me)\s+take\s*$", re.I)


def _escaped_enemy_amp(desc: str, m: re.Match, head: str, tail: str) -> bool:
    """Offensive amplification for escaped-x: '<enemies> take N%[x] ... damage
    from you / from all of your other sources'. Broader than the pipe-x 'from
    you' check because this population also phrases it 'take 25%[x] increased
    damage from all of your other sources' (legendary_barb_019) — an enemy
    SUBJECT of 'take' licenses it as our output.

    The enemy must be the SUBJECT of 'take', not merely present somewhere earlier
    (PR #83 review): reject a first/second-person 'you take' subject outright, then
    scope the enemy search to the take-SENTENCE. Sentence-scoped, NOT comma-scoped:
    the defensive 'you/we take' framing the comma boundary guarded against is
    already rejected above by _YOU_TAKE_SUBJECT, and a comma boundary over-tightens
    on an appositive parenthetical between the enemy subject and 'take' ('Enemies,
    already Vulnerable, take N%[x] ... from you' — PR #89 latent risk 2), dropping a
    real amp. The sentence boundary keeps the enemy subject in view while a genuine
    prior-clause defensive 'take' stays excluded by the pronoun-subject reject."""
    if not _DMG_ENEMY_TAKE_HEAD.search(head):
        return False
    if _DMG_FROM_YOU_TAIL.search(tail) or _DMG_BY_YOU_TAKE.search(head):
        return True
    if _YOU_TAKE_SUBJECT.search(head):
        return False
    # sentence-back via the shared primitive (#24). _AMP_SENT_BACK is NOT decimal-
    # safe (unlike _SENT_BOUND) — preserving this site's current behavior.
    b = _scan_back(desc, m.start(), _AMP_SENT_BACK)
    clause = desc[b : m.start()]
    return bool(_ENEMY_WORD.search(clause))


@dataclass(frozen=True)
class _EscapedClause:
    scope: str | None
    condition: str | None
    per_unit: str | None
    enemy_amp: bool
    proc: bool  # a 'When…' proc gate governs the bracket — mirrors SetTierMult.proc
    # so the two set-power scanners agree on proc gating (PR #88 reconciliation)


def _match_escaped_x_clause(name: str, desc: str, m: re.Match) -> _EscapedClause | None:
    """Match a positive player-damage escaped-x clause around bracket `m`, or None.
    Reuses the pipe-x scope grammar (_damage_clause_scope) and the slice-B
    clause-scoped polarity veto; adds an escaped-x-only self-damage guard the
    pipe-x path doesn't need."""
    tail = desc[m.end() : m.end() + 80]
    head = desc[max(0, m.start() - 80) : m.start()]
    enemy_amp = _escaped_enemy_amp(desc, m, head, tail)
    # self-damage guard: a bare 'take' verb governs the bracket without an
    # offensive redirection ('You are always Berserking but take 200%[x] increased
    # damage as Burning') — the PLAYER takes the damage, a downside. The pipe-x
    # path leans on _DMG_NEGATIVE's 'You take', but the elided-subject 'but take'
    # sits past the clause boundary the veto scopes to, so guard it explicitly.
    if _DMG_ENEMY_TAKE_HEAD.search(head) and not enemy_amp:
        return None
    scope = _damage_clause_scope(name, desc, m, tail, head, enemy_amp)
    if scope is _NO_CLAUSE:
        return None
    if not enemy_amp and _DMG_NEGATIVE.search(_polarity_clause_head(desc, m.start())):
        return None
    # sentence-back via the shared primitive (#24): last bare period (delimiter
    # kept, NOT decimal-safe); forward stays a fixed +80 window, not a boundary.
    sent_start = _scan_back(desc, m.start(), _PERIOD, keep_delim=True)
    sentence = desc[sent_start : m.end() + 80]
    # condition via the SHARED clause helper (pipeline loop 2 #13). It (1) skips the
    # seal equip gate so the real gameplay gate surfaces (Tenacity_01 -> 'Barrier
    # active'); (2) captures the enemy-STATE / affected-by target gate the old
    # While-only path missed, folding it global (Malice_01 -> 'target: affected by
    # your Damage Over Time', sorc_110 -> 'target: Chilled'); (3) captures kill-
    # window / crowd-size triggers (Ring_103 -> 'trigger: every 15 kills', Lucky_03);
    # and (4) clause-scopes the gate so the m.end()+80 window can't over-reach into
    # the NEXT sentence (Necro05_03, which disagreed with set_tier). proc stays
    # sentence-scoped so the PR #88 proc reconciliation is untouched.
    cond = _clause_condition(desc, m.start(), m.end())
    proc = bool(_SET_PROC.search(sentence))
    pm = _PER_UNIT.search(tail)
    if scope is None:
        # lstrip: set-power / seal descs often START with the subject (" Zealot
        # Skills deal 200%[x] ...") and _SUBJECT anchors at ^, which a leading
        # space defeats — the pipe-x path never hits this (its brackets sit mid-
        # sentence), so strip here rather than widen the shared regex.
        subj_m = _SUBJECT.search(head.lstrip())
        subj = _clean_scope(subj_m.group(1).strip()) if subj_m else None
        if subj and re.fullmatch(
            r"(?:[A-Z][\w'-]*|of|the|and|or)(?:\s+(?:[A-Z][\w'-]*|of|the|and|or))*", subj
        ):
            scope = subj
    return _EscapedClause(
        scope=scope,
        condition=cond,
        per_unit=pm.group(1).strip() if pm else None,
        enemy_amp=enemy_amp,
        proc=proc,
    )


@functools.lru_cache(maxsize=1)
def scan_escaped_x_mults() -> dict[str, EscapedXMult]:
    """Escaped-x (`N%\\[x\\]`) damage MULTIPLIERS per affix — the general
    escaped-x surface across ALL source classes (set_power, set_seal, aspect,
    legendary, unique, charm_mirror, generic), the population scan_damage_mult_
    chains is blind to (roadmap #3, pipeline loop #6c). One shape per affix: the
    PRIMARY base mult, with any trailing 'up to N%[x]' collapsed into ramp_ceiling
    (the sustained value) rather than emitted as a second mult. Set powers are
    ALSO covered by scan_set_tier_mults (different consumer); here they carry the
    SetItemBonus piece gate so a future unified consumer sees it ride along."""
    out: dict[str, EscapedXMult] = {}
    for name, entry in mc.affixes().items():
        desc = strip_markup(entry.get("desc"))
        if not desc:
            continue
        base: tuple[float, _EscapedClause] | None = None
        ramp: float | None = None
        for m in _ESCAPED_X.finditer(desc):
            if _ESCAPED_RAMP_HEAD.search(desc[max(0, m.start() - 40) : m.start()]):
                # 'up to N%[x]' is the current base's sustained ceiling, not a
                # second mult — collapse it (first ceiling after the base wins).
                if base is not None and ramp is None:
                    ramp = float(m.group(1)) / 100.0
                continue
            clause = _match_escaped_x_clause(name, desc, m)
            if clause is None:
                continue
            if base is None:
                base = (float(m.group(1)), clause)
            # a second DISTINCT base escaped-x mult on one affix is rare; the
            # census flags any so nothing is silently dropped (none in the current
            # catalog — verified in scripts/descshapes_escaped_x_census.py).
        if base is None:
            continue
        value, clause = base
        out[name] = EscapedXMult(
            affix_name=name,
            source_class=_escaped_source_class(name),
            value=value / 100.0,
            value_source=_escaped_value_source(name, value),
            scope=clause.scope,
            condition=clause.condition,
            per_unit=clause.per_unit,
            ramp_ceiling=ramp,
            enemy_amp=clause.enemy_amp,
            required_pieces=(
                _set_required_pieces(name, entry.get("id"))
                if name.startswith("Talisman_SetPower_")
                else None
            ),
            proc=clause.proc,
            desc=desc[:200],
        )
    return out


def census() -> dict[str, int]:
    affix_hits = scan_affixes()
    mults = scan_damage_mults()
    escaped = scan_escaped_x_mults()
    return {
        "affixes_scanned": len(mc.affixes()),
        "affix_cap_shape_hits": len(affix_hits),
        "over_cap_hits": sum(1 for h in affix_hits.values() if h.over_cap),
        "skill_hits": len(scan_skills()),
        "xmark_damage_mults": len(mults),
        "per_stack_family_mults": sum(
            1 for m in mults.values() if m.per_stack_family
        ),
        "set_tier_mults": len(scan_set_tier_mults()),
        "escaped_x_mults": len(escaped),
        "escaped_x_mults_non_setpower": sum(
            1 for e in escaped.values() if e.source_class != "set_power"
        ),
    }
