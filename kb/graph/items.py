"""Item-level class gates for non-temper affixes.

Discovered via Phil's Ahavarion report (2026-06-11): a unique's INHERENT
affix can carry fAllowedForPlayerClass = all-ones while the carrying ITEM
is class-locked (2HStaff_Unique_Generic_100.itm: [1,1,0,...] = Sorc/Druid).
The affix-level array the pipeline trusted is NOT the binding gate for
item-bound affixes — the item's fUsableByClass is [data].

Resolution is lazy (no 11k-file Item scan): an affix's carrying items come
from incomingSnoReferences filtered to the Item group (73), membership
checked against the item's arForcedAffixes/arInherentAffixes by name.

The gate applies ONLY to item-bound affixes (arAllowedItemLabels empty).
A generically rollable affix (non-empty labels, e.g. OverpowerDamage with
12 labels) also appears in a few items' forced lists — a biased sample;
the open roll path is invisible to carrying_items, and gating from those
few items fabricates a [data] class lock that does not exist (PR #37
review F2). For rollables, the affix-level array governs.

Inherent affixes have NO data-side item link at all (empty arInherentAffixes,
registry-only incoming refs) — the binding is runtime. The gate walks the
power chain instead: the affix's attribute (when fed EXCLUSIVELY by this
affix — precision guard, generic attrs are fed by many) → powers whose
script formulas read it → those powers' granting affixes BY RAW SNO REFS
(incoming refs of the power, Affix group) → THEIR carrying items. The raw
walk matters: the class-filtered graph's affix_to_power drops affixes the
affix-level array already excludes, severing the chain exactly where the
item lock disagrees with the affix array (PR #37 review F1: Spiritborn).
For Ahavarion: inherent attr → 2HStaff_Unique_Generic_100.pow →
2HStaff_Unique_Generic_100.aff (forced on the staff) → Sorc/Druid [data].

Unknown falls through OPEN (None, counted by callers) — charm/seal affixes
bind via GameBalance tables with no item text reference; gating them closed
on missing evidence would silently eat validated components. The same
principle governs partial evidence: if ANY carrier's fUsableByClass is
uninformative (missing/all-zeros — 70 such items exist, some live class
uniques), the union is unreliable and the gate stays open (PR #37 review
F3: an all-zeros Rogue glove would otherwise narrow its affix to the
other carriers' classes).
"""

from __future__ import annotations

import functools
import json
import subprocess
from pathlib import Path

from .d4data import (
    AFFIX_DIR,
    CLASS_INDEX,
    D4DATA_ROOT,
    POWER_DIR,
    incoming_refs,
    sno_name,
)

ITEM_GROUP = 73
AFFIX_GROUP = 104
ITEM_DIR = D4DATA_ROOT / "json" / "base" / "meta" / "Item"


@functools.lru_cache(maxsize=512)
def _item_record(item_name: str) -> tuple[frozenset[str] | None, frozenset[str]]:
    """(classes, affix names forced/inherent on the item). classes is None
    when fUsableByClass is missing or all-zeros (uninformative)."""
    path = ITEM_DIR / f"{item_name}.itm.json"
    if not path.exists():
        return None, frozenset()
    data = json.loads(path.read_text())
    flags = data.get("fUsableByClass")
    classes: frozenset[str] | None = None
    if flags and any(flags):
        classes = frozenset(
            cls for cls, flag in zip(CLASS_INDEX, flags) if flag
        )
    affixes = frozenset(
        ref["name"]
        for key in ("arForcedAffixes", "arInherentAffixes")
        for ref in data.get(key) or []
        if isinstance(ref, dict) and ref.get("name")
    )
    return classes, affixes


@functools.lru_cache(maxsize=512)
def _is_rollable(affix_name: str) -> bool:
    """Non-empty arAllowedItemLabels = the affix rolls generically; its
    forced-list appearances are a biased sample and must not gate it."""
    path = AFFIX_DIR / f"{affix_name}.aff.json"
    if not path.exists():
        return False
    data = json.loads(path.read_text())
    return bool(data.get("arAllowedItemLabels"))


@functools.lru_cache(maxsize=64)
def _powers_reading(attr_name: str) -> tuple[str, ...]:
    """Raw fixed-string scan of the Power dir for the attribute name (~0.4s
    cold, cached per attr; chain queries are rare — uber-unique inherents).
    Substring semantics; downstream guards (exclusivity, non-rollable
    granting affix, carrying-item membership) keep it precise."""
    result = subprocess.run(
        ["grep", "-rlF", attr_name, str(POWER_DIR)],
        capture_output=True,
        text=True,
    )
    return tuple(
        sorted(
            Path(line).name.removesuffix(".pow.json")
            for line in result.stdout.splitlines()
            if line.endswith(".pow.json")
        )
    )


def _power_sno(power_name: str) -> int:
    data = json.loads((POWER_DIR / f"{power_name}.pow.json").read_text())
    return data.get("__snoID__", -1)


def carrying_items(affix_name: str, affix_sno: int) -> list[str]:
    """Items whose forced/inherent affix lists contain this affix [data]."""
    out = []
    for ref in incoming_refs(affix_sno):
        item_name = sno_name(ITEM_GROUP, ref)
        if item_name is None:
            continue
        _, affixes = _item_record(item_name)
        if affix_name in affixes:
            out.append(item_name)
    return out


def item_class_gate(graph, affix_name: str) -> tuple[frozenset[str] | None, str]:
    """Class gate for an affix from its carrying item(s). Returns
    (classes, provenance); (None, reason) when no item resolves — callers
    treat unknown as OPEN and count it."""
    affix = graph.affixes_by_name.get(affix_name)
    if affix is None:
        return None, "affix-not-in-graph"
    if _is_rollable(affix_name):
        return None, "rollable-affix:affix-array-governs"

    direct = carrying_items(affix_name, affix.sno_id)
    classes = _union_classes(direct)
    if classes is not None:
        return classes, "data:item-fUsableByClass"
    if direct:
        return None, "carrier-classes-uninformative"

    # power chain for inherent-style affixes with no item link. BOTH hops are
    # raw, never the class-filtered graph: the graph drops powers AND affixes
    # its class's affix array excludes, severing the chain precisely when the
    # item lock is the broader truth (PR #37 review F1 — Spiritborn lost the
    # staff power and its forced affix, letting the inherent through).
    chain_items: list[str] = []
    for attr in affix.attributes:
        attr_name = attr.attr_name
        if not attr_name:
            continue
        feeders = graph.affixes_feeding(attr_name)
        if {a.name for a in feeders} != {affix_name}:
            continue  # attr not exclusive to this affix — chain unsafe
        for power_name in _powers_reading(attr_name):
            for ref in incoming_refs(_power_sno(power_name)):
                granting = sno_name(AFFIX_GROUP, ref)
                if granting is None or _is_rollable(granting):
                    continue
                chain_items.extend(carrying_items(granting, ref))
    classes = _union_classes(chain_items)
    if classes is not None:
        return classes, "data:item-fUsableByClass:power-chain"
    if chain_items:
        return None, "carrier-classes-uninformative"
    return None, "no-carrying-item"


def _union_classes(item_names: list[str]) -> frozenset[str] | None:
    """Union of carrier class gates; None when there are no carriers OR any
    carrier is uninformative (partial evidence must not narrow the gate)."""
    if not item_names:
        return None
    found: set[str] = set()
    for name in item_names:
        classes, _ = _item_record(name)
        if classes is None:
            return None
        found |= classes
    return frozenset(found)
