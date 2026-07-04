"""Escaped-x multiplier census (roadmap #3 / pipeline loop #6c).

Sibling to descshapes_miss_census.py (which owns the PIPE x-mark phrase-grammar,
roadmap #1). This one measures the ESCAPED-X population — multiplicative damage
bonuses the catalog marks as `N%\\[x\\]` (a baked designer constant) rather than
via a pipe bracket `[..|..x..|]`. Slice A deliberately excluded these; this is
their accounting.

Before/after framing:
  BEFORE this slice, the ONLY escaped-x coverage was scan_set_tier_mults, which
  is Talisman_SetPower_-only. Every escaped-x mult on a set SEAL, aspect, unique,
  or generic affix yielded nothing from descshapes.
  AFTER, scan_escaped_x_mults() is the general surface across all source classes.

Run:  python scripts/descshapes_escaped_x_census.py
"""
from __future__ import annotations

import re
from collections import defaultdict

from kb import maxroll_catalog as mc
from kb.graph import descshapes as ds

_DMG_CTX = re.compile(r"damag", re.I)


def _escaped_damage_affixes() -> list[str]:
    """Affixes whose stripped desc carries an escaped-x bracket with a damage word
    within 45 chars of it (the movement/size/resource escaped-percents excluded)."""
    names = []
    for name, entry in mc.affixes().items():
        desc = ds.strip_markup(entry.get("desc"))
        if not desc:
            continue
        for m in ds._ESCAPED_X.finditer(desc):
            if _DMG_CTX.search(desc[max(0, m.start() - 45) : m.end() + 55]):
                names.append(name)
                break
    return names


def _reject_reason(name: str, desc: str) -> str:
    """Why a damage-context escaped-x affix yields NO escaped_x shape — so the
    residual is auditable, never a silent drop."""
    for m in ds._ESCAPED_X.finditer(desc):
        head = desc[max(0, m.start() - 60) : m.start()]
        tail = desc[m.end() : m.end() + 55]
        if ds._ESCAPED_RAMP_HEAD.search(desc[max(0, m.start() - 40) : m.start()]):
            continue  # a lone ramp with no base is handled below
        if re.search(r"take\s*$", head, re.I) and not ds._escaped_enemy_amp(
            desc, m, head, tail
        ):
            return "self_damage_or_defensive"
        if re.search(r"(?:increases?|increased)\s+to\s*$", head, re.I):
            return "increased_to_supersede (set_tier owns)"
        if re.search(r"random amount between", desc, re.I):
            return "randomfloat_range (set_tier owns)"
        if re.search(r"cost\s*$", head, re.I) or re.match(
            r"^\s*(?:more|less)?\s*(?:Fury|Mana|Spirit|Essence|Energy|Resource)\b",
            tail,
            re.I,
        ):
            return "resource_cost"
        if re.match(r"^\s*(?:Movement\s+Speed|Attack\s+Speed|Life|Armor)\b", tail, re.I):
            return "non_damage_stat"
    return "no_clean_damage_clause"


def scanner_disagreements() -> list[dict]:
    """Set-power affixes where scan_escaped_x_mults and scan_set_tier_mults DISAGREE
    on proc / condition (PR #88 tag-honesty reconciliation). Both scanners run over
    the same set-power descs; a disagreement means one of them tags a gate the other
    misses. proc was reconciled (EscapedXMult grew a proc field mirroring SetTierMult
    .proc); the residual condition disagreements stem from divergent sentence bounds
    (set_tier strips the trailing period, so _CONDITION's terminal [,.] fails at an
    end-of-sentence gate; escaped uses an m.end()+80 window that can over-reach) —
    enumerated here, auditable, not silently reconciled (a shared sentence-bound is a
    separate, census-moving change)."""
    esc = ds.scan_escaped_x_mults()
    st = ds.scan_set_tier_mults()
    rows = []
    for name in sorted(set(esc) & set(st)):
        e, s = esc[name], st[name]
        proc_disagree = bool(e.proc) != bool(s.proc)
        cond_disagree = (e.condition or None) != (s.condition or None)
        if proc_disagree or cond_disagree:
            rows.append({
                "name": name,
                "kind": "+".join(
                    ([] if not proc_disagree else ["proc"])
                    + ([] if not cond_disagree else ["condition"])
                ),
                "escaped": {"proc": e.proc, "condition": e.condition},
                "set_tier": {"proc": s.proc, "condition": s.condition},
            })
    return rows


def census() -> dict:
    escaped = ds.scan_escaped_x_mults()
    set_tier = ds.scan_set_tier_mults()
    pipex = ds.scan_damage_mult_chains()
    dmg_affixes = _escaped_damage_affixes()

    by_class = defaultdict(list)
    for name, e in escaped.items():
        by_class[e.source_class].append(name)

    # residual: damage-context escaped-x affix with NO escaped_x shape
    residual = defaultdict(list)
    for name in dmg_affixes:
        if name in escaped:
            continue
        desc = ds.strip_markup(mc.affixes()[name].get("desc"))
        residual[_reject_reason(name, desc)].append(name)

    # NEW coverage = escaped_x shapes whose affix had NO prior descshapes shape
    prior = set(set_tier) | set(pipex)
    newly = [n for n in escaped if n not in prior]
    return {
        "escaped_damage_affix_population": len(dmg_affixes),
        "emitted_total": len(escaped),
        "by_source_class": {k: sorted(v) for k, v in by_class.items()},
        "prior_coverage_set_tier": len(set_tier),
        "newly_covered_vs_prior": sorted(newly),
        "residual_no_shape": {k: sorted(v) for k, v in residual.items()},
        "shapes": escaped,
    }


def _print(c: dict) -> None:
    print(f"escaped-x affixes with a damage bracket : {c['escaped_damage_affix_population']}")
    print(f"scan_escaped_x_mults emits (total)      : {c['emitted_total']}")
    print(f"  (prior escaped-x coverage = set_tier)  : {c['prior_coverage_set_tier']} set-powers\n")
    print("=== EMITTED BY SOURCE CLASS ===")
    for k in sorted(c["by_source_class"], key=lambda k: -len(c["by_source_class"][k])):
        v = c["by_source_class"][k]
        print(f"  {len(v):>3}  {k}")
    newly = c["newly_covered_vs_prior"]
    non_set = [n for n in newly if not n.startswith("Talisman_SetPower_")]
    print(f"\n=== NEWLY COVERED vs prior descshapes: {len(newly)} "
          f"({len(non_set)} non-setpower — the actual gap) ===")
    shapes = c["shapes"]
    for name in non_set:
        e = shapes[name]
        print(f"  [{e.source_class:12s}] {name}  v={e.value} src={e.value_source} "
              f"scope={e.scope!r} ramp={e.ramp_ceiling} amp={e.enemy_amp}")
    print("\n=== RESIDUAL (damage escaped-x, NO shape) — auditable, not silent ===")
    for k in sorted(c["residual_no_shape"], key=lambda k: -len(c["residual_no_shape"][k])):
        v = c["residual_no_shape"][k]
        print(f"  {len(v):>3}  {k}")
        for n in v:
            print(f"         {n}")


def _print_disagreements(rows: list[dict]) -> None:
    print("\n=== SCANNER DISAGREEMENTS (escaped-x vs set_tier on proc/condition) ===")
    if not rows:
        print("  none — the two set-power scanners agree on every shared affix")
        return
    for r in rows:
        print(f"  [{r['kind']:14s}] {r['name']}")
        print(f"       escaped : proc={r['escaped']['proc']} cond={r['escaped']['condition']!r}")
        print(f"       set_tier: proc={r['set_tier']['proc']} cond={r['set_tier']['condition']!r}")


if __name__ == "__main__":
    _print(census())
    _print_disagreements(scanner_disagreements())
