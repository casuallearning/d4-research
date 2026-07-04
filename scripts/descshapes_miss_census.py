"""descshapes phrase-grammar miss census (roadmap #1 / pipeline loop #6).

Reproduces the off-season coverage audit's "descshapes is the dominant
extraction chokepoint" finding at the CURRENT catalog state, focused on the
phrase-grammar (item #1) population: PIPE x-mark brackets ([..|..x..|]) whose
surrounding clause is a genuine player-damage-output multiplier, yet
`_match_damage_clause` extracts nothing.

Escaped-x (`N%[x]`) and bare-% detection are roadmap #3 and are NOT counted as
phrase-grammar misses here (a separate slice owns them).

Run:  python scripts/descshapes_miss_census.py
Emits a per-family breakdown of correct-rejections vs genuine misses. Slices
B/C re-run this to measure their before/after miss delta.
"""
from __future__ import annotations

import re
from collections import defaultdict

from kb import maxroll_catalog as mc
from kb.graph import descshapes as ds

# A pipe-x bracket's tail names a damage-OUTPUT category (a real player mult),
# not a defensive / non-damage stat.
_TAIL_DAMAGE = re.compile(
    r"^\s*(?:increased\s+|more\s+|bonus\s+|additional\s+)?"
    r"(?:[A-Z][\w'-]*\s+|and\s+|of\s+){0,4}?[Dd]amage\b"
)
# non-output stats that literally begin with "Damage" or sit at the bracket tail
_TAIL_NON_OUTPUT = re.compile(
    r"^\s*(?:[A-Z][\w'-]*\s+){0,3}?"
    r"(?:Damage\s+Reduction|Reduction|Chance|Generation|Resource|Cost|Duration|"
    r"Size|Speed|Potency|Barrier|Armor|Heal|Movement)",
    re.I,
)
_ACTION_VERB = re.compile(
    r"(?:deals?|deal|gains?|gaining|grants?|inflicts?|take)\s*$", re.I
)
_SUBJECT_DEAL = re.compile(r"deals?\s*$", re.I)


def _pipex_damage_brackets(desc: str):
    """Yield each pipe-x bracket whose tail is a damage-output noun clause."""
    for m in ds._XMARK_BRACKET.finditer(desc):
        tail = desc[m.end() : m.end() + 60]
        head = desc[max(0, m.start() - 60) : m.start()]
        if _TAIL_NON_OUTPUT.match(tail):
            continue
        tm = _TAIL_DAMAGE.match(tail)
        if not tm:
            continue
        if "damag" not in tail[: tm.end()].lower():
            continue
        yield m, tail, head


_MULT_CATEGORY = re.compile(
    r"^\s*(?:[A-Z][\w'-]*\s+){0,3}?"
    r"(?:Critical\s+Strike\s+Damage|Vulnerable\s+Damage|Overpower\s+Damage)"
)


def _enemy_amp(desc: str, m, tail: str, head: str) -> bool:
    """'<enemies> take [x] ... damage from you' — offensive amplification, not
    defensive 'you take' (the subject of 'take' is the enemy, not the player)."""
    s0 = max(desc.rfind(".", 0, m.start()), desc.rfind("\r", 0, m.start()), 0)
    sentence = desc[s0 : m.end() + 60]
    if not re.search(r"take\s*$", head, re.I):
        return False
    return bool(
        re.search(r"damage\s+from\s+(?:you|me)", tail, re.I)
        or re.search(r"[Ee]nemies\b|[Ee]nemy\b", sentence[: sentence.find("take") + 4])
    )


def _family(desc: str, m, tail: str, head: str, name: str) -> str:
    """Classify a missed pipe-x damage bracket into a phrase family."""
    if _enemy_amp(desc, m, tail, head):
        return "enemy_takes_amp"
    # crit / vulnerable / overpower damage MULTIPLIER category noun (grant/gain,
    # incl. interposed scope 'grants your Earth Skills [x] Critical Strike
    # Damage' and elided-verb '... Chance and [x] Critical Strike Damage')
    if _MULT_CATEGORY.match(tail) and re.search(
        r"(?:gains?|gaining|grants?|and)\b[\w' ]*$", head, re.I
    ):
        return "grant_crit_vuln_op_damage"
    # set-power generic 'x[..] Damage' bare noun (SetItemBonus tier text; the
    # scan_set_tier_mults escaped-x detector can't see a PIPE bracket)
    if name.startswith("Talisman_SetPower_") and re.match(r"^\s*Damage\b", tail):
        return "set_power_bare_x_damage"
    # bare damage noun after an action verb, no 'increased/bonus' adjective
    if _ACTION_VERB.search(head) or _SUBJECT_DEAL.search(head):
        if not re.match(r"^\s*(?:increased|more|bonus|additional)\b", tail, re.I):
            return "verb_bare_damage_noun"
    # 'this damage is increased to [x]' conditional supersede
    if re.search(r"(?:increased|increases)\s+to\s*$", head, re.I):
        return "increased_to_supersede"
    return "other_or_bug"


def _is_defensive(desc: str, m, tail: str, head: str) -> bool:
    """Defensive / self-damage framing local to this bracket's sentence."""
    if _enemy_amp(desc, m, tail, head):
        return False  # 'enemies take ... from you' is offensive, never defensive
    s0 = max(desc.rfind(".", 0, m.start()), desc.rfind("\r", 0, m.start()), 0)
    window = desc[s0 : m.end() + 60]
    if re.search(r"Damage\s+Reduction|reduced\s+damage|less\s+damage|damage\s+reduced|suppress", window, re.I):
        return True
    # 'you take [x] damage' with no 'from you' redirection = defensive
    if re.search(r"[Yy]ou\s+take\s*$", desc[max(0, m.start() - 40) : m.start()]) \
       and not re.search(r"from\s+you", desc[m.end() : m.end() + 40], re.I):
        return True
    return False


def census() -> dict:
    affixes = mc.affixes()
    extracted = set(ds.scan_damage_mult_chains())
    fam_hits = defaultdict(list)
    correct = defaultdict(list)
    n_with_pipex_damage = 0
    for name, entry in affixes.items():
        desc = ds.strip_markup(entry.get("desc"))
        if not desc:
            continue
        brackets = list(_pipex_damage_brackets(desc))
        if not brackets:
            continue
        n_with_pipex_damage += 1
        if name in extracted:
            continue  # descshapes already emits a mult for this affix
        # this affix yields ZERO shapes but carries a pipe-x damage bracket
        m, tail, head = brackets[0]
        if _is_defensive(desc, m, tail, head):
            correct["defensive_or_self_damage"].append((name, desc))
            continue
        fam = _family(desc, m, tail, head, name)
        if fam == "set_power_bare_x_damage":
            # NOT a phrase-grammar miss — a CORRECT rejection. A Talisman_SetPower_
            # pipe-x bare-'Damage' tier belongs to the GATED set-tier scanner
            # (scan_set_tier_mults), not this worn/generic damage-clause grammar.
            # Emitting it as a phrase-grammar DescMult would score a piece-gated set
            # power (Small_Generic01_01 = required_pieces 2, _02 = 3) as an ungated
            # worn mult — the exact SetItemBonus-gate bypass the piece gate was added
            # to prevent (the Kwatli's Grace / Everflame 5pc miss). So the grammar
            # rightly declines it. The genuine residual is a scan_set_tier_mults
            # PIPE-x extension (it reads escaped-x N%[x] only) plus dual-source
            # Affix_Value formula resolution (the value lives in the catalog
            # attributes, e.g. _01 Affix_Value_1=0.1 -> a global x1.10; _02 is
            # Elite-scoped) — the census's deferred "slice B", tracked in the doc,
            # NOT a gap in this grammar.
            correct["set_power_owned_by_set_tier_scanner"].append((name, desc))
            continue
        fam_hits[fam].append((name, desc))
    return {
        "affixes_with_pipex_damage_bracket": n_with_pipex_damage,
        "extracted": len(extracted),
        "families": {k: v for k, v in fam_hits.items()},
        "correct_rejections": {k: v for k, v in correct.items()},
    }


def _print(c: dict) -> None:
    print(f"affixes with a pipe-x damage bracket : {c['affixes_with_pipex_damage_bracket']}")
    print(f"affixes descshapes extracts a mult   : {c['extracted']}")
    fam = c["families"]
    total_miss = sum(len(v) for v in fam.values())
    print(f"\n=== GENUINE PHRASE-GRAMMAR MISSES: {total_miss} ===")
    for k in sorted(fam, key=lambda k: -len(fam[k])):
        print(f"\n### {k}: {len(fam[k])}")
        for name, desc in fam[k]:
            print(f"    [{name}] {desc[:120]}")
    corr = c["correct_rejections"]
    print(f"\n=== CORRECT REJECTIONS: {sum(len(v) for v in corr.values())} ===")
    for k in sorted(corr, key=lambda k: -len(corr[k])):
        print(f"  {len(corr[k]):>3}  {k}")


if __name__ == "__main__":
    _print(census())
