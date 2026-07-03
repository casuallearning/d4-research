"""Temper recipe gates: the item-layer class gate for tempered affixes.

Tempers only enter the game through tempering manuals (recipes). d4data's
Recipe SNO files are not in the dump, so the recipe layer comes from
Maxroll's `temperingRecipes` table (187 entries) — provenance [maxroll]
throughout, with one structural verification: Maxroll's `classFilter` index
order matches kb.graph.d4data.CLASS_INDEX, anchored by partial-filter
recipes whose names imply their class (Berserking Finesse→2 Barbarian,
Druid Finesse→1, Shadow Finesse→4 Necromancer, Scoundrel Finesse→3 Rogue).

Gate semantics per recipe:
- full classFilter (all true)  → all classes [maxroll]
- partial classFilter          → exactly those classes [maxroll]
- empty classFilter            → gate derived from an explicit class name in
  the recipe name when present ('Paladin Resolve'), else UNKNOWN (flavor
  names like 'Profane ...' are not guessed)

527 of 2,144 d4data tempers appear in NO Maxroll recipe. That does NOT mean
unobtainable — so `no_recipe` is its own verdict: excluded from scored
standings, never deleted, always counted. PR #23 review evidence narrows the
risk: d4data ships 550 live `Tempering_*.itm.json` manual ITEMS (186 distinct
manuals) reconciling ≈1:1 with Maxroll's 185 recipe names — this table is
NOT stale, and the no-recipe tempers sit on no live manual (legacy/cut).
The manual item names also encode class — the cheap primary-source path to
resolve the ~108 name-underived gates (open item).
"""

from __future__ import annotations

import functools
import json
from dataclasses import dataclass

from kb.sync_maxroll import DATA_PATH
from .d4data import CLASS_INDEX, META_DIR, outgoing_refs, sno_name

ALLOWED = "allowed"
EXCLUDED = "excluded"
UNKNOWN_GATE = "unknown_gate"
NO_RECIPE = "no_recipe"

_AFFIX_GROUP = 104
_CLASS_NAME_TOKENS = {name: name for name in CLASS_INDEX}


@dataclass(frozen=True)
class RecipeGate:
    recipe_name: str | None
    classes: frozenset[str] | None  # None = unknown gate
    provenance: str


@functools.lru_cache(maxsize=1)
def _temper_gates() -> dict[str, list[RecipeGate]]:
    """temper affix name -> recipe gates (a temper can sit in >1 recipe)."""
    data = json.loads(DATA_PATH.read_text())
    out: dict[str, list[RecipeGate]] = {}
    for recipe in data.get("temperingRecipes") or []:
        flt = recipe.get("classFilter") or []
        name = recipe.get("name") or "?"
        if any(flt):
            classes = frozenset(
                CLASS_INDEX[i] for i, v in enumerate(flt) if v and i < len(CLASS_INDEX)
            )
            provenance = "maxroll:classFilter"
        else:
            named = [c for c in _CLASS_NAME_TOKENS if c in name]
            if len(named) == 1:
                classes = frozenset(named)
                provenance = "maxroll:recipe-name"
            else:
                classes = None
                provenance = "maxroll:gate-unknown"
        gate = RecipeGate(recipe_name=name, classes=classes, provenance=provenance)
        for tier in recipe.get("tiers") or []:
            for affix_name in tier:
                out.setdefault(affix_name, []).append(gate)
    return out


@functools.lru_cache(maxsize=1)
def _manual_gates() -> dict[str, list[RecipeGate]]:
    """PRIMARY-SOURCE gates: Tempering_*.itm manual items carry
    fUsableByClass (hard [data] field) and snoRecipe; the recipe's outgoing
    SNO refs name the granted affixes — the .rcp files are absent from the
    dump but the reference index isn't. Chain:

      manual item (.itm, fUsableByClass) -> snoRecipe -> outgoing refs
      -> affix snos (CoreTOC group 104)
    """
    out: dict[str, list[RecipeGate]] = {}
    for path in sorted((META_DIR / "Item").glob("Tempering_*.itm.json")):
        raw = json.loads(path.read_text())
        flt = raw.get("fUsableByClass") or []
        classes = (
            frozenset(
                CLASS_INDEX[i] for i, v in enumerate(flt) if v and i < len(CLASS_INDEX)
            )
            if any(flt)
            else None
        )
        recipe_sno = (raw.get("snoRecipe") or {}).get("__raw__")
        if recipe_sno is None:
            continue
        gate = RecipeGate(
            recipe_name=path.name.removesuffix(".itm.json"),
            classes=classes,
            provenance="data:manual-fUsableByClass" if classes else "data:manual-ungated",
        )
        for ref in outgoing_refs(recipe_sno):
            affix_name = sno_name(_AFFIX_GROUP, ref)
            if affix_name is not None:
                out.setdefault(affix_name, []).append(gate)
    return out


def temper_gate(affix_name: str, class_name: str) -> tuple[str, RecipeGate | None]:
    """Verdict for one temper affix and class.

    Primary source first (manual items, [data]); Maxroll as fallback for
    affixes no live manual covers. Verdicts:
    ALLOWED      — some manual/recipe grants it to this class
    UNKNOWN_GATE — granted only by sources whose gate we can't derive
    EXCLUDED     — every gated source excludes this class
    NO_RECIPE    — no live manual AND no Maxroll recipe grants it
    """
    pending_unknown: RecipeGate | None = None
    for gates in (_manual_gates().get(affix_name), _temper_gates().get(affix_name)):
        if not gates:
            continue
        unknown = None
        for gate in gates:
            if gate.classes is None:
                unknown = gate
                continue
            if class_name in gate.classes:
                return ALLOWED, gate
        if unknown is not None:
            # a layer with ONLY unknown gates (deprecated all-zeros manuals)
            # must not mask a harder gate in the next layer (PR #26 review):
            # remember the unknown, keep looking
            if pending_unknown is None:
                pending_unknown = unknown
            continue
        # a layer with hard gates that exclude this class is decisive
        return EXCLUDED, gates[0]
    if pending_unknown is not None:
        return UNKNOWN_GATE, pending_unknown
    return NO_RECIPE, None


def gate_source_comparison() -> dict[str, int]:
    """Cross-check census: primary (manual) vs Maxroll gate agreement for
    every temper either source covers. Disagreements are counted by kind —
    audit material, not silently reconciled."""
    manual = _manual_gates()
    maxroll = _temper_gates()
    census = {
        "manual_only": 0,
        "maxroll_only": 0,
        "both_agree": 0,
        "both_disagree": 0,
        "manual_ungated": 0,  # granted only by all-zeros-fUsableByClass manuals
    }
    for name in set(manual) | set(maxroll):
        m, x = manual.get(name), maxroll.get(name)
        if m and not x:
            census["manual_only"] += 1
            continue
        if x and not m:
            census["maxroll_only"] += 1
            continue
        m_gated = [g.classes for g in m if g.classes is not None]
        x_gated = [g.classes for g in x if g.classes is not None]
        if not m_gated:
            census["manual_ungated"] += 1
            continue
        m_classes = frozenset().union(*m_gated)
        x_classes = frozenset().union(*x_gated) if x_gated else frozenset()
        if m_classes == x_classes or not x_classes:
            census["both_agree"] += 1
        else:
            census["both_disagree"] += 1
    return census


def is_temper(affix_name: str) -> bool:
    return affix_name.startswith("Tempered_")
