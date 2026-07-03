"""Two-stage build optimizer per slot.

Phase 9 critic amendments addressed:
- Brute force is 8 min/slot at 50 items × 115 aspects × 80ms eval. MCP timeout.
  Two-stage: rank aspects-only first (top-K), then sweep items for the
  winning aspects. ~165 evals total ≈ 13 sec.
- Each candidate's score uses the Objective-driven scorer, which sets the
  right `target_overpower` flag so OP-stack-enabling swaps rank correctly.
  (Dual-scenario branching lives inside Objective.score_build.)

v1 limitations recorded in KNOWN_GAPS:
- Aspect/item enumeration uses simple class+slot filtering. More precise
  filtering (e.g. unique-only, set-membership) is deferred.
- Hard caps (50 aspects, 30 items per stage) prevent runaway eval cost.
"""

from __future__ import annotations

from dataclasses import dataclass

from .. import maxroll_catalog as mc
from ..build import Build, ItemSpec
from ..sim.formula import Scenario
from .objective import Objective, score_build


@dataclass
class SwapResult:
    aspect_id: str | None
    item_id: str | None
    score: float
    delta_vs_baseline: float
    notes: list[str]

    def to_dict(self) -> dict:
        return {
            "aspect_id": self.aspect_id,
            "item_id": self.item_id,
            "score": self.score,
            "delta_vs_baseline": self.delta_vs_baseline,
            "notes": self.notes,
        }


def optimize_swap(
    build: Build,
    slot: str,
    objective: Objective = Objective.SINGLE_HIT_NUKE,
    top_k_aspects: int = 5,
    top_k_items: int = 3,
    scenario: Scenario | None = None,
    max_aspect_candidates: int = 50,
    max_item_candidates: int = 30,
) -> list[SwapResult]:
    """Return up to top_k_aspects × top_k_items candidates, ranked by
    delta-DPS vs the baseline build."""
    baseline_score = score_build(build.to_dict(), objective, scenario).value

    aspect_candidates = _candidate_aspects_for_slot(slot, build.class_)[:max_aspect_candidates]
    aspect_scores: list[tuple[str, float]] = []
    for aspect_id in aspect_candidates:
        candidate = _replace_aspect(build, slot, aspect_id)
        if candidate is None:
            continue
        score = score_build(candidate.to_dict(), objective, scenario).value
        aspect_scores.append((aspect_id, score))
    aspect_scores.sort(key=lambda x: x[1], reverse=True)

    item_candidates = _candidate_items_for_slot(slot, build.class_)[:max_item_candidates]

    results: list[SwapResult] = []
    for aspect_id, _ in aspect_scores[:top_k_aspects]:
        item_scores: list[tuple[str, float]] = []
        for item_id in item_candidates:
            modified = _replace_item(_replace_aspect(build, slot, aspect_id), slot, item_id)
            if modified is None:
                continue
            score = score_build(modified.to_dict(), objective, scenario).value
            item_scores.append((item_id, score))
        item_scores.sort(key=lambda x: x[1], reverse=True)
        for item_id, score in item_scores[:top_k_items]:
            results.append(SwapResult(
                aspect_id=aspect_id,
                item_id=item_id,
                score=score,
                delta_vs_baseline=score - baseline_score,
                notes=[],
            ))

    results.sort(key=lambda r: r.delta_vs_baseline, reverse=True)
    return results


# Build slot → catalog item.type values mapping. Some Build slots (weapon
# slots) match multiple catalog types since "Weapon_Main" can be any 1H or 2H
# weapon. Used for filtering candidate items in the optimizer.
_SLOT_TO_ITEM_TYPES = {
    "Helm": ["Helm"],
    "Chest": ["ChestArmor"],
    "Gloves": ["Gloves"],
    "Pants": ["Legs"],
    "Boots": ["Boots"],
    "Amulet": ["Amulet"],
    "Ring1": ["Ring"],
    "Ring2": ["Ring"],
    "Weapon_Main": [
        "Sword", "Sword2H", "Mace", "Mace2H", "Axe", "Axe2H",
        "Polearm", "Flail", "Flail2H", "Dagger", "Bow", "Crossbow",
        "Wand", "Staff", "Scythe", "Scythe2H",
    ],
    "Weapon_Off": [
        "Sword", "Mace", "Axe", "Flail", "Dagger", "Wand", "Focus", "Shield",
    ],
    "Weapon_Alt_Main": [
        "Sword", "Sword2H", "Mace", "Mace2H", "Axe", "Axe2H",
        "Polearm", "Flail", "Flail2H", "Dagger",
    ],
    "Weapon_Alt_Off": ["Sword", "Mace", "Axe", "Flail", "Dagger", "Focus", "Shield"],
}


def _candidate_aspects_for_slot(slot: str, class_name: str) -> list[str]:
    """Return aspect/affix IDs compatible with this slot + class.

    REWRITTEN 2026-05-08: previous implementation filtered by `slot not in
    str(labels)` which compared slot name to a stringified list of integer
    SNO IDs — never matched, returned 0 candidates for most slots.

    New approach: filter by class eligibility only (the labels-int → slot
    mapping isn't in the catalog). The optimizer's scoring stage drops
    bad candidates to the bottom of the ranking.
    """
    from .. import catalog_db
    from ..db import connect, DEFAULT_DB

    # Try SQLite first (fast, indexed). Falls back to in-memory scan if
    # tables don't exist yet (first run before populate_catalog_tables).
    try:
        conn = connect(DEFAULT_DB)
        catalog_db.populate_catalog_tables(conn, force=True)  # force re-populate after class-mapping fix
        try:
            col = catalog_db._class_filter_col(class_name)
        except ValueError:
            return []
        # Filter to: class-eligible AND has [%x|] in desc (real damage mult).
        # Restrict to true-aspect ID prefixes; item-locked unique-power affixes
        # share the affix table but use item-shaped IDs (Ring_*, Helm_*, etc.)
        # and shouldn't be presented as imprintable aspect candidates.
        rows = conn.execute(
            f"SELECT affix_id FROM catalog_affixes "
            f"WHERE {col} = 1 AND desc_has_xmult = 1 "
            f"AND (affix_id LIKE 'legendary_%' "
            f"     OR affix_id LIKE 'S0%' OR affix_id LIKE 's0%' "
            f"     OR affix_id LIKE 'S1%' OR affix_id LIKE 's1%' "
            f"     OR affix_id LIKE 'X1_%' OR affix_id LIKE 'X2_%' "
            f"     OR affix_id LIKE 'UBERUNIQUE_%') "
            f"LIMIT 200"
        ).fetchall()
        conn.close()
        return [r["affix_id"] for r in rows]
    except Exception:
        # Fallback: in-memory scan with class-only filter
        out = []
        for aff_id, affix in mc.affixes().items():
            if not isinstance(affix, dict):
                continue
            cls_filter = affix.get("classFilter") or []
            if cls_filter and not any(cls_filter):
                continue
            out.append(aff_id)
        return sorted(out)


def _candidate_items_for_slot(slot: str, class_name: str) -> list[str]:
    """Return item IDs of the given slot type usable by the class.

    REWRITTEN 2026-05-08: previous implementation used `sno.get("name")`
    but `snoItemType` is a SNO REFERENCE not a resolved object — never
    matched, returned 0 candidates for all slots.

    New approach: map Build slot → catalog item.type via _SLOT_TO_ITEM_TYPES,
    filter by item.type IN (...) AND class-eligibility.
    """
    types = _SLOT_TO_ITEM_TYPES.get(slot, [slot])  # fallback: try slot literally

    from .. import catalog_db
    from ..db import connect, DEFAULT_DB

    try:
        conn = connect(DEFAULT_DB)
        catalog_db.populate_catalog_tables(conn)
        try:
            col = catalog_db._class_filter_col(class_name)
        except ValueError:
            return []
        placeholders = ",".join(["?"] * len(types))
        # magic_type 2 = Legendary, 3 = Unique (per catalog convention)
        # Skip Normal (0) and Magic (1) bases — never replace endgame items.
        # Also filter out dev/QA/test items (catalog has these for internal use).
        rows = conn.execute(
            f"SELECT item_id FROM catalog_items "
            f"WHERE {col} = 1 AND item_type IN ({placeholders}) "
            f"AND magic_type IN (2, 3) "
            f"AND item_id NOT LIKE 'QA_%' "
            f"AND item_id NOT LIKE '%_test_%' "
            f"AND item_id NOT LIKE 'TEST_%' "
            f"AND item_id NOT LIKE 'Test_%' "
            f"AND item_id NOT LIKE '%_Boost_NoPowers' "
            f"AND item_id NOT LIKE '%Test_%' "
            f"AND name IS NOT NULL "
            f"LIMIT 100",
            types,
        ).fetchall()
        conn.close()
        return [r["item_id"] for r in rows]
    except Exception:
        # Fallback: in-memory scan
        out = []
        for item_id, item in mc.items().items():
            if not isinstance(item, dict):
                continue
            if item.get("type") not in types:
                continue
            out.append(item_id)
        return sorted(out)


def _replace_aspect(build: Build | None, slot: str, aspect_id: str) -> Build | None:
    if build is None:
        return None
    new_items = []
    found = False
    for it in build.items:
        if it.slot == slot:
            new_items.append(ItemSpec(
                slot=it.slot, item_id=it.item_id,
                affixes=list(it.affixes), tempers=list(it.tempers), gems=list(it.gems),
                item_power=it.item_power, legendary_rank=it.legendary_rank,
                masterwork_rank=it.masterwork_rank,
                aspect_id=aspect_id,
            ))
            found = True
        else:
            new_items.append(it)
    if not found:
        return None
    return Build(
        class_=build.class_, items=new_items, skills=list(build.skills),
        paragon_boards=list(build.paragon_boards), glyphs=dict(build.glyphs),
    )


def _replace_item(build: Build | None, slot: str, item_id: str) -> Build | None:
    if build is None:
        return None
    new_items = []
    found = False
    for it in build.items:
        if it.slot == slot:
            new_items.append(ItemSpec(
                slot=it.slot, item_id=item_id,
                affixes=list(it.affixes), tempers=list(it.tempers), gems=list(it.gems),
                item_power=it.item_power, legendary_rank=it.legendary_rank,
                masterwork_rank=it.masterwork_rank,
                aspect_id=it.aspect_id,
            ))
            found = True
        else:
            new_items.append(it)
    if not found:
        return None
    return Build(
        class_=build.class_, items=new_items, skills=list(build.skills),
        paragon_boards=list(build.paragon_boards), glyphs=dict(build.glyphs),
    )
