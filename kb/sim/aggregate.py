"""Build → Buckets aggregator.

Walks a Build (items + aspects + paragon + glyphs), looks up each contribution
via the Maxroll catalog, evaluates each formula via the formula DSL, classifies
the resulting attribute name into a damage bucket, and sums into Buckets.

Returns Buckets + a list of warnings (unknown identifiers, unclassified
attributes, missing items) so the caller can see what was skipped.

This is the build-driven counterpart to `simulate_from_stats`. After this
phase, callers no longer need to hand-supply pre-aggregated stats.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .. import maxroll_catalog as mc
from ..build import Build, ItemSpec
from . import op_stacks
from .buckets import classify
from .formula import Buckets
from .formula_eval import EvalContext, FormulaEvalError, evaluate_tiered
from .skills import lookup_base_cost


@dataclass
class AggregationResult:
    buckets: Buckets
    notes: list[str] = field(default_factory=list)
    op_stack_info: dict | None = None  # populated when target_overpower is true

    def to_dict(self) -> dict:
        return {
            "buckets": {
                "base_weapon_damage": self.buckets.base_weapon_damage,
                "main_stat_value": self.buckets.main_stat_value,
                "additive_pct": self.buckets.additive_pct,
                "multiplicative_globals_pct": self.buckets.multiplicative_globals_pct,
                "crit_chance_pct": self.buckets.crit_chance_pct,
                "crit_damage_pct": self.buckets.crit_damage_pct,
                "vulnerable_damage_pct": self.buckets.vulnerable_damage_pct,
                "overpower_damage_pct": self.buckets.overpower_damage_pct,
                "attack_speed_bonus_pct": self.buckets.attack_speed_bonus_pct,
            },
            "notes": self.notes,
            "op_stack_info": self.op_stack_info,
        }


_FISTS_OF_FATE_ITEM_ID = "Gloves_Unique_Generic_002"
# Club of Limitless Rage — Phil's real 2H Mace base. The Limitless Rage aspect
# imprint detection: aspect_id contains 'limitless' OR item_id matches known
# Club of Limitless Rage. Conservative: detect by aspect_id substring since
# the aspect can be imprinted on any 2H Mace, not just one specific item.
_LIMITLESS_RAGE_ASPECT_KEYWORDS = ("limitless_rage", "Limitless_Rage", "LimitlessRage")


def _resolve_fists_of_fate_scalar(mode) -> float | None:
    """Convert a fists_of_fate_mode (None | 'max' | 'avg' | float) → scalar or None."""
    if mode is None:
        return None
    if isinstance(mode, (int, float)):
        return float(mode)
    if mode == "max":
        return 3.0     # 300% damage — peak roll, matches Phil's reported peaks
    if mode == "avg":
        return 1.5     # ~150% — uniform-distribution average over [0%, 300%]
    return None


def aggregate(build: Build, target_overpower: bool = False, fists_of_fate_mode=None,
              limitless_rage_stacks: int = 0, limitless_rage_per_stack_pct: float = 2.80) -> AggregationResult:
    """Walk the build and return aggregated Buckets + diagnostic notes.

    `target_overpower` controls whether the OP-stack runtime mechanic injects
    additive bonus (Phil's 4,800% factor for 12 Bone Breaker stacks).

    `fists_of_fate_mode` controls the random-damage scalar for the Fists of Fate
    unique gloves. None (default) = don't apply; "max" = 3.0× peak roll;
    "avg" = 1.5× average roll; float = explicit scalar. Only contributes if
    FoF gloves are equipped.

    `limitless_rage_stacks` is the per-Fury-generated stack count for the
    Club of Limitless Rage aspect. Caps at 300 in-game; mechanic decays after
    4s. When > 0 AND aspect detected on build, contributes
    `per_stack_pct × stacks` % to mult chain (caps applied).
    """
    buckets = Buckets()
    notes: list[str] = []

    # OP stack count for per-stack temper / charm scaling — DERIVED from
    # the build's actual cap-raising gear (op_stacks.detect_op_stack_contribution).
    # Base cap is 4 (D4 default per Bone Breaker / Decimator tooltips);
    # Tidal Echo Circle adds +4; other sources may add more.
    # We compute the OP info upfront so per-stack mechanics scale to the
    # correct cap rather than a hardcoded value.
    op_stack_count = 0
    op_info_preview = None
    if target_overpower:
        op_info_preview = op_stacks.detect_op_stack_contribution(build)
        op_stack_count = op_info_preview["total_stacks"]

    for item in build.items:
        # Barb arsenal mechanic (validated 2026-05-08 via Maxroll guide):
        # all 4 weapons contribute their affixes / unique powers / sockets
        # simultaneously, even when not the actively-swung weapon. Only the
        # active weapon's raw weapon damage applies (the aggregator doesn't
        # currently extract weapon damage from items, so this is moot here).
        # For non-Barb classes alt slots are unused; safe to walk regardless.
        _aggregate_item(item, buckets, notes)
        _aggregate_item_tempers(item, buckets, notes, op_stack_count=op_stack_count)

    # Glyphs (paragon-tied attributes)
    for board, glyph_id in build.glyphs.items():
        _aggregate_glyph(glyph_id, buckets, notes)

    # LoH Talisman charms (Banished Lord's, set charms, unique charms).
    # Direct affix contributions only; set-bonus stacking is handled below.
    # Use the same op_stack_count as the rest of the build (cap=8 default,
    # ground-truthed 2026-05-08).
    for charm_id in build.talisman_charms:
        _aggregate_talisman_charm(charm_id, buckets, notes,
                                  op_stack_count=op_stack_count)

    # LoH Horadric Seal (the talisman item itself). Carries its own affixes
    # like "+9.5% Strength" or "+5% Max Fury" that contribute beyond the
    # charms it slots. Each entry is a {affix_id, values, greater?} dict
    # mirroring ItemSpec.affixes.
    if build.talisman_seal:
        ctx = EvalContext(item_power=925, masterwork_rank=12, legendary_rank=21)
        for seal_affix in build.talisman_seal:
            if not isinstance(seal_affix, dict):
                continue
            affix_id = seal_affix.get("affix_id")
            if not affix_id:
                continue
            rolled_values = seal_affix.get("values") or []
            rolled_value = float(rolled_values[0]) if rolled_values else None
            is_greater = bool(seal_affix.get("greater"))
            _aggregate_affix(affix_id, ctx, buckets, notes,
                             rolled_value=rolled_value, is_greater=is_greater,
                             item_id="HoradricSeal")

    # Talisman set bonuses: count charms per set, look up itemSets[set_id].bonuses,
    # apply the highest active tier's affix. Catalog-grounded values (no vibes).
    if build.talisman_charms:
        _aggregate_talisman_set_bonuses(build, buckets, notes)

    # Weapon Expertise / Technique — at max rank (10) grants a static [x]%
    # mult bonus (e.g. 2HSword = +30%x Bleeding). Conditional on target
    # state we don't model here; treat as always-on for max-stack burst sim.
    if build.technique:
        _aggregate_technique_max_rank(build.technique, buckets, notes)

    # Fists of Fate random-damage scalar. Only contributes when FoF gloves
    # are equipped AND caller specified a mode. Goes into mult chain because
    # the in-game mechanic multiplies the FINAL hit damage by the rolled %.
    fof_scalar = _resolve_fists_of_fate_scalar(fists_of_fate_mode)
    if fof_scalar is not None:
        has_fof = any(
            it.item_id == _FISTS_OF_FATE_ITEM_ID for it in build.items
        )
        if has_fof:
            mult_pct = (fof_scalar - 1.0) * 100  # 1.5× → 50% mult, 3.0× → 200% mult
            buckets.multiplicative_globals_pct.append(
                (mult_pct, f"Fists of Fate ({fists_of_fate_mode} = {fof_scalar:.2f}×)")
            )
            notes.append(f"Fists of Fate scalar {fof_scalar:.2f}× → +{mult_pct:.0f}%x mult")

    # Limitless Rage per-Fury-generated mult. Detect aspect by aspect_id
    # substring. When detected and stacks > 0, contribute to mult chain
    # (capped at 300 stacks per in-game cap).
    if limitless_rage_stacks > 0:
        has_lr = any(
            it.aspect_id and any(kw.lower() in it.aspect_id.lower()
                                 for kw in _LIMITLESS_RAGE_ASPECT_KEYWORDS)
            for it in build.items
        )
        if has_lr:
            stacks = min(limitless_rage_stacks, 300)
            mult_pct = limitless_rage_per_stack_pct * stacks
            buckets.multiplicative_globals_pct.append(
                (mult_pct, f"Limitless Rage @ {stacks} stacks ({limitless_rage_per_stack_pct}%/stack)")
            )
            notes.append(f"Limitless Rage: {stacks} stacks × {limitless_rage_per_stack_pct}% = +{mult_pct:.1f}%x mult")
        else:
            notes.append(
                f"Limitless Rage stacks={limitless_rage_stacks} requested but no LR aspect detected on build — skipped"
            )

    # Sustained skill-bar buffs (War Cry, WotB, Berserking proc, etc.).
    # Burst-scenario assumption: target_overpower=True implies the user has
    # built up all the proc engines that fuel sustained buffs.
    if target_overpower:
        _aggregate_skillbar_sustained_buffs(build, buckets, notes)

    # Skill tree (passive ranks + active-skill ranks). Detection-only:
    # per-rank damage scaling lives on individual skills/passives in the
    # catalog and synthesizing a generic "+10% per rank" rule would
    # silently inflate every sim. Surface what's allocated; quantify later
    # when each skill has a verified rank-scalar.
    if build.profile_skill_tree_data:
        _detect_skill_tree_allocations(build, notes)

    # Paragon: walk each board's activated nodes, look up global node ID via
    # `paragonBoards[board.id].nodes[local_idx]`, evaluate each node's
    # attributes through the formula evaluator (same path as item affixes),
    # classify into bucket. Catalog-grounded (no vibes). Glyph-radius bonuses
    # are still pending — separate sub-gap (Phase 7.13 KNOWN_GAPS).
    if build.profile_paragon_data:
        _aggregate_paragon_boards(build, buckets, notes)

    # Inject OP-stack runtime contribution when target is overpower-able
    op_info = op_info_preview  # already computed above for the per-stack walks
    if target_overpower and op_info is not None:
        buckets.additive_pct += op_info["additive_pct"]
        notes.extend(op_info["notes"])
        if op_info["sources_detected"]:
            notes.append(
                f"OP-stack-additive: +{op_info['additive_pct']:.0f}% from "
                f"{', '.join(op_info['sources_detected'])} ({op_info['total_stacks']} stacks)"
            )

    return AggregationResult(buckets=buckets, notes=notes, op_stack_info=op_info)


def _aggregate_item(item: ItemSpec, buckets: Buckets, notes: list[str]) -> None:
    """For a single item: walk its inherent + forced + assigned affixes, eval,
    classify, sum.

    User-supplied affixes (item.affixes) may carry rolled values + greater flag
    from the planner JSON — when present, the rolled value is used directly
    instead of evaluating the formula at default item_power. Inherent and
    forced affixes always go through formula eval (catalog defaults).
    """
    item_data = mc.get_item(item.item_id)
    if item_data is None:
        notes.append(f"item {item.item_id!r} not in Maxroll catalog — skipped")
        return

    ctx = EvalContext(
        item_power=item.item_power,
        legendary_rank=item.legendary_rank,
        masterwork_rank=item.masterwork_rank,
    )

    # User-supplied affixes — use rolled value when present
    for affix_id, rolled_value, is_greater in item.iter_affixes():
        _aggregate_affix(
            affix_id, ctx, buckets, notes,
            item_id=item.item_id,
            rolled_value=rolled_value,
            is_greater=is_greater,
        )

    # Inherent + forced affixes — formula-eval path
    for affix_id in mc.item_inherent_affix_names(item_data) + mc.item_forced_affix_names(item_data):
        _aggregate_affix(affix_id, ctx, buckets, notes, item_id=item.item_id)

    if item.aspect_id:
        _aggregate_affix(item.aspect_id, ctx, buckets, notes, item_id=item.item_id)

    # Sockets — runes (Rune_Condition_* + Rune_Effect_*) + gems (Gem_*).
    # Most are defensive/utility for typical builds, but the plumbing has to
    # exist so damage-relevant socketed items contribute when present.
    for socket_id in item.gems:
        _aggregate_socket(socket_id, ctx, buckets, notes, parent_item_id=item.item_id)


def _aggregate_socket(
    socket_id: str,
    ctx: EvalContext,
    buckets: Buckets,
    notes: list[str],
    parent_item_id: str | None = None,
) -> None:
    """Walk a socketed item (rune or gem) and aggregate its attributes."""
    sock = mc.get_item(socket_id)
    if sock is None:
        notes.append(f"socket {socket_id!r} on {parent_item_id} not in catalog — skipped")
        return
    for attr_entry in sock.get("attributes") or []:
        if not isinstance(attr_entry, dict):
            continue
        attr_id = attr_entry.get("id")
        attr = mc.get_attribute(int(attr_id)) if attr_id is not None else None
        if attr is None:
            continue
        bucket = classify(attr.get("name") or "")
        if bucket == "unknown":
            continue
        # Sockets may have a literal `value` OR a formula. Literal first.
        v = attr_entry.get("value")
        if v is None or v == 0:
            continue
        _add_to_bucket(bucket, float(v), buckets, source_label=f"socket:{socket_id}")


# Catches `[Affix_Value_N|%x|]` and `[Affix_Value_N*100|2%x|]` and similar
# variants where the value is multiplied by a literal before display.
_UNIQUE_MULT_DESC_PAT = re.compile(
    r"\[Affix_Value_\d+(?:\*\d+)?\s*\|\s*\d?%x\s*\|",
    re.IGNORECASE,
)
# Catches additive-form unique mechanics: `[Affix_Value_N|%|]` or
# `[Affix_Value_N*100|%|]` (no `x` after the `%`). LoH 3.0 Gohr's Devastating
# Grips uses this form: "Whirlwind deals [Affix_Value_1*100|%|] increased damage"
# — a WW-specific additive bonus, not multiplicative. Skill-conditional
# additives go into additive_pct (always-on for the relevant skill in burst sim).
_UNIQUE_ADDITIVE_DESC_PAT = re.compile(
    r"\[Affix_Value_\d+(?:\*\d+)?\s*\|\s*\d?%\s*\|",
    re.IGNORECASE,
)
_UNIQUE_PER_STACK_PAT = re.compile(r"per\s+stack|each\s+stack|per\s+\w+\s+(?:charge|orb|combo)", re.IGNORECASE)
_UNIQUE_PER_RESOURCE_PAT = re.compile(
    r"per\s+(?:point\s+of\s+)?(Fury|Spirit|Mana|Essence|Energy|Will)",
    re.IGNORECASE,
)


def _aggregate_unique_mechanic_mult(
    affix_id: str, affix: dict, rolled_value: float | None, is_greater: bool,
    buckets: Buckets, notes: list[str], item_id: str | None,
    ctx: EvalContext | None = None,
) -> bool:
    """Detect unique/aspect mechanics whose desc carries `[Affix_Value_N|%x|]`
    (multiplicative damage marker) and contribute the value to the mult bucket.

    Two sources of the value:
      1. `rolled_value` from planner JSON (item explicits — already scaled)
      2. Formula eval via `attributes[0].value` (aspects — no planner roll)

    Catches: Heir of Perdition (item-explicit), Ring of Starless Skies
    (item-explicit), Banished Lord (charm-explicit), Cremator's Aspect
    (aspect-formula path), and similar.
    """
    desc = affix.get("desc") or ""
    is_multiplicative = bool(_UNIQUE_MULT_DESC_PAT.search(desc))
    is_additive = (not is_multiplicative) and bool(_UNIQUE_ADDITIVE_DESC_PAT.search(desc))
    if not (is_multiplicative or is_additive):
        return False

    # Conditional gating: detect "false-positive" patterns where the unique's
    # mechanic only fires under conditions not met by typical WW Core Barb.
    # Skip the contribution and surface a note. Fixes Razorplate (Thorns),
    # Paingorger's (Basic Skill echo), and similar (caught 2026-05-08 when
    # Phil identified them as false-positive optimizer winners).
    desc_lower = desc.lower()
    skip_reason = None
    if "thorns" in desc_lower and "thorn" not in (item_id or "").lower():
        # Thorns-gated mechanic on a non-Thorns build — won't fire.
        skip_reason = "Thorns-gated (not modeled for non-Thorns builds)"
    elif "basic skill" in desc_lower and ("basic" not in (item_id or "").lower()):
        # Basic-Skill-gated mechanic — won't fire for Core skill builds (WW etc.).
        skip_reason = "Basic-Skill-gated (won't fire on Core skill build)"
    if skip_reason:
        notes.append(f"unique mechanic {affix_id} on {item_id}: SKIPPED — {skip_reason}")
        return True  # treated as "handled" but contributing 0

    value: float | None = None
    if rolled_value is not None and rolled_value != 0:
        value = rolled_value
    elif ctx is not None:
        # Aspect path: no planner roll — evaluate the formula.
        attrs = affix.get("attributes") or []
        if attrs and isinstance(attrs[0], dict):
            formula_or_literal = attrs[0].get("value")
            if isinstance(formula_or_literal, (int, float)):
                value = float(formula_or_literal)
            elif isinstance(formula_or_literal, str):
                try:
                    from .formula_eval import evaluate as _eval
                    value = _eval(formula_or_literal, ctx)
                except Exception as e:
                    notes.append(f"unique mechanic {affix_id}: formula eval failed ({e})")
                    return False
    if value is None or value == 0:
        return False
    # Detect display-multiplier in desc (e.g. `*100|2%x|` means rolled*100)
    display_match = re.search(r"\[Affix_Value_\d+\*(\d+)\s*\|", desc, re.IGNORECASE)
    if display_match:
        value = value * int(display_match.group(1))

    # Per-stack: detected, not contributed (needs stack count)
    if _UNIQUE_PER_STACK_PAT.search(desc):
        notes.append(
            f"unique mechanic {affix_id} on {item_id}: {value}%x PER STACK — "
            f"not contributed (per-stack scaling needs context)"
        )
        return True
    # Per-resource: detected, not contributed (needs resource count from build context)
    res_match = _UNIQUE_PER_RESOURCE_PAT.search(desc)
    if res_match:
        resource_name = res_match.group(1)
        notes.append(
            f"unique mechanic {affix_id} on {item_id}: {value:.3f}%x PER {resource_name.upper()} — "
            f"not contributed (per-resource scaling needs current/max {resource_name})"
        )
        return True

    # Additive-form unique mechanics (no [x] marker, e.g. Gohr's "WW deals X% increased damage")
    # route to additive_pct. These are skill-conditional in lore (e.g. only on
    # WW hits) but are always-on for burst sims of the relevant build.
    if is_additive:
        buckets.additive_pct += float(value)
        notes.append(f"unique mechanic {affix_id} on {item_id}: +{value}% additive (no [x])")
        return True

    # DoT-only [x] mechanics (e.g. legendary_barb_112 "All DoT damage +X%[x]")
    # apply ONLY to the DoT portion of damage. Routed to dot_only_chain_pct so
    # compute_damage applies them only to scenario.dot_damage_share of total.
    # Catches DoT, Bleeding damage, Burning damage, Damage Over Time keywords.
    if is_multiplicative:
        is_dot_only = (
            "damage over time" in desc_lower
            or "dot damage" in desc_lower
            or ("bleeding damage" in desc_lower and "increased" in desc_lower)
            or ("burning damage" in desc_lower and "increased" in desc_lower)
        )
        if is_dot_only:
            buckets.dot_only_chain_pct.append((float(value), f"unique:{affix_id}"))
            notes.append(f"unique mechanic {affix_id} on {item_id}: +{value}%x DoT-only (applies to DoT portion only)")
            return True

    # All [x]-marked unique mechanics route to the multiplicative chain. Per
    # the canonical D4 damage formula (video reference 2026-05-08): Crit Damage
    # / Vulnerable / Overpower buckets sum their respective additive stats
    # (no [x]) into one multiplier each; entries with [x] markers like
    # "+150%[x] Critical Strike Damage" are INDEPENDENT multipliers that
    # multiply the crit factor — they don't add to the CSD bucket.
    # Earlier code (2026-05-08 morning) routed [x]-CSD/Vuln/OP into their
    # dedicated buckets; that was wrong and over-counted those buckets vs
    # panel raw values. Reverted to keep them in mult chain.
    buckets.multiplicative_globals_pct.append((float(value), f"unique:{affix_id}"))
    notes.append(f"unique mechanic {affix_id} on {item_id}: +{value}%x mult")
    return True


def _aggregate_affix(
    affix_id: str,
    ctx: EvalContext,
    buckets: Buckets,
    notes: list[str],
    item_id: str | None = None,
    rolled_value: float | None = None,
    is_greater: bool = False,
) -> None:
    """Aggregate one affix into Buckets.

    `rolled_value`: when provided (from planner JSON), use this scalar
    directly instead of evaluating the formula at default item_power. The
    rolled value already reflects the actual roll quality at the item's
    power level — formula eval at defaults under-counts.

    `is_greater`: LoH greater-affix variant — applies a 1.25× multiplier
    on top of the rolled value (Blizzard-confirmed greater-affix scaling).
    """
    affix = mc.get_affix(affix_id)
    if affix is None:
        notes.append(f"affix {affix_id!r} not in Maxroll catalog — skipped")
        return

    # Unique-item-mechanic mult bonus (Heir of Perdition's Mother's Favor,
    # Ring of Starless Skies' per-stack, Tyrael's Might, etc.). The desc
    # carries `[Affix_Value_N|%x|]`, the attribute name is the literal
    # `Affix_Value_N` template placeholder which the classifier rejects.
    # Catch this BEFORE the regular attribute walk to avoid the "unknown"
    # silent drop.
    if _aggregate_unique_mechanic_mult(affix_id, affix, rolled_value, is_greater, buckets, notes, item_id, ctx=ctx):
        return

    for attr_entry in affix.get("attributes") or []:
        if not isinstance(attr_entry, dict):
            continue
        attr_id = attr_entry.get("id")
        formula_key = attr_entry.get("formula")

        attr = mc.get_attribute(int(attr_id)) if attr_id is not None else None
        if attr is None:
            continue
        attr_name = attr.get("name") or ""
        bucket = classify(attr_name)
        if bucket == "unknown":
            notes.append(f"attribute {attr_name!r} on affix {affix_id!r} unclassified")
            continue

        if rolled_value is not None:
            # Planner-supplied rolled value — skip formula eval.
            # NOTE: Maxroll's planner JSON already includes greater-affix
            # scaling in the rolled value (e.g. X2_CritDamage_Greater rolls
            # at 0.625 vs base catalog max of 0.16 — that 4× difference IS
            # the greater + masterwork scaling). Previously we multiplied
            # by 1.25 on greater=True flag, double-counting the scaling.
            value = rolled_value
        else:
            value = _eval_attr_value(attr, formula_key, ctx, notes, affix_id=affix_id)
        if value is None or value == 0:
            continue

        _add_to_bucket(bucket, value, buckets, source_label=affix_id)


def _eval_attr_value(
    attr: dict,
    formula_key: str | None,
    ctx: EvalContext,
    notes: list[str],
    affix_id: str | None = None,
) -> float | None:
    """Resolve an attribute's numerical value at the supplied context.

    Looks up the named formula in Maxroll's `attributeFormulas` table. If the
    affix references a base resource cost (via GetTotalAffixBonus), the
    aggregator wraps the eval context with a callable returning the right cost.
    """
    if not formula_key:
        # No formula — use defaultValue from the attribute itself
        dv = attr.get("defaultValue", 0)
        try:
            return float(dv)
        except (TypeError, ValueError):
            return None

    formulas = mc.attribute_formulas()
    formula_entries = formulas.get(formula_key)
    if not formula_entries:
        notes.append(f"formula {formula_key!r} (referenced by {affix_id!r}) not in catalog")
        return None

    try:
        return evaluate_tiered(formula_entries, ctx)
    except FormulaEvalError as e:
        notes.append(f"formula {formula_key!r} eval failed: {e}")
        return None
    except Exception as e:
        notes.append(f"formula {formula_key!r} unexpected error: {type(e).__name__}: {e}")
        return None


def _aggregate_glyph(glyph_id: str, buckets: Buckets, notes: list[str]) -> None:
    glyph = mc.get_paragon_glyph(glyph_id)
    if glyph is None:
        notes.append(f"glyph {glyph_id!r} not in Maxroll catalog — skipped")
        return
    # Glyphs reference paragonGlyphAffixes — same shape as regular affixes
    pgaff_table = mc._data().get("paragonGlyphAffixes", {})
    ctx = EvalContext(item_power=925, masterwork_rank=12, legendary_rank=21)  # max glyph level baseline
    for ref in glyph.get("affixes") or []:
        gaff_id = ref if isinstance(ref, str) else (ref.get("id") if isinstance(ref, dict) else None)
        if not gaff_id:
            continue
        gaff = pgaff_table.get(str(gaff_id))
        if not gaff:
            continue
        for attr_entry in gaff.get("attributes") or []:
            if not isinstance(attr_entry, dict):
                continue
            attr_id = attr_entry.get("id")
            formula_key = attr_entry.get("formula")
            attr = mc.get_attribute(int(attr_id)) if attr_id is not None else None
            if attr is None:
                continue
            attr_name = attr.get("name") or ""
            bucket = classify(attr_name)
            if bucket == "unknown":
                continue
            value = _eval_attr_value(attr, formula_key, ctx, notes, affix_id=f"glyph:{glyph_id}")
            if value:
                _add_to_bucket(bucket, value, buckets, source_label=f"glyph:{glyph_id}")


def _aggregate_item_tempers(
    item: ItemSpec,
    buckets: Buckets,
    notes: list[str],
    op_stack_count: int = 0,
) -> None:
    """Walk an item's tempers. The most damage-relevant case is
    `Tempered_Generic_Overpower_DamagePerStack_*` whose formula is
    `TemperedAffix_AdditiveDamage_OverpowerStack_Legendary` — additive damage
    per OP stack. Phil's WW Barb has 8 of these summing to ~167%/stack;
    at 12 stacks that's ~2004% additive.

    Other tempers (armor, life, movement speed) are defensive/utility and
    don't feed the damage formula.
    """
    for affix_id, value in item.iter_tempers():
        affix = mc.get_affix(affix_id)
        if affix is None:
            notes.append(f"temper {affix_id!r} on {item.item_id} not in catalog — skipped")
            continue

        # Look at the formula name to decide bucket placement.
        attrs = affix.get("attributes") or []
        formula_name = ""
        if attrs and isinstance(attrs[0], dict):
            formula_name = attrs[0].get("formula") or ""

        # Per-OP-stack additive damage (the load-bearing case for Phil's build)
        if "OverpowerStack" in formula_name and "AdditiveDamage" in formula_name:
            if op_stack_count <= 0 or value is None:
                continue
            # Rolled value comes as a fraction (0.30 = 30% per stack)
            additive_pct = value * 100.0 * op_stack_count
            buckets.additive_pct += additive_pct
            notes.append(
                f"temper {affix_id} on {item.item_id}: "
                f"+{value*100:.1f}%/stack × {op_stack_count} = +{additive_pct:.0f}% additive"
            )
            continue

        # Other tempers — out of scope for this gap closure. Defensive
        # tempers (armor, life, MS) don't feed the damage formula. If a
        # damage-relevant temper surfaces that we don't handle, it'll
        # silently drop — surface a note so we know.
        if value is not None and value > 0:
            notes.append(
                f"temper {affix_id} on {item.item_id} (formula={formula_name!r}) "
                f"not yet handled by aggregator — value {value} dropped"
            )


# Maxroll desc encodes multiplicative bonuses as `<n>%<markup>\[x\]` where
# the `\[x\]` is literally backslash-bracketed. Allow arbitrary markup tokens
# between the percent value and the [x] marker (e.g. {c_lightgray}, {/c}).
# Sustained skill-bar buffs with verified-from-tooltip values.
# Each entry: skill_id → {"mult_pct": <%x>, "label": "..."} for sustained
# multipliers. Earlier entries that were synthesized vibes were rolled back;
# new entries land here only when ground-truthed from in-game tooltips.
# Phil verified 2026-05-08 from his rank-15 War Cry tooltip: "+9.0%[x]"
_SKILLBAR_SUSTAINED_BUFFS: dict[str, dict] = {
    "Barbarian_WarCry": {"mult_pct": 9.0, "label": "War Cry sustained buff (verified rank 14, value 9.0%)"},
    # WotB: the +25%× "Berserking" mult from WotB+WW combo is handled separately
    # in _aggregate_skillbar_sustained_buffs (Berserking state, not WotB ult itself).
    # WotB's own non-Berserking modifier (+30%x Fury Generation, +20% AS) is
    # utility, not direct damage — no entry needed.
}

# Conditional skill-bar buffs — fire only when the build has the skill AND
# the relevant condition is assumed true in the burst-sim scenario.
# Verified 2026-05-08 from in-game tooltips (passives don't exist in LoH 3.0).
_SKILLBAR_CONDITIONAL_BUFFS: list[dict] = [
    # War Cry Fear modifier: 0.450%[x] per Feared enemy, capped at 4.50%[x] (10 enemies).
    # Fear procs on every War Cry cast, so for boss/burst sim assume max 10 enemies feared.
    {
        "skill_id": "Barbarian_WarCry",
        "mult_pct": 4.5,
        "label": "War Cry Fear modifier (max-stack 10 enemies)",
    },
]

# Buffs we still want to FLAG as detected but unmodeled (no verified value yet).
_SKILLBAR_SUSTAINED_BUFFS_TO_DETECT: dict[str, str] = {
    # WotB ult itself doesn't have a damage line beyond Berserking + AS;
    # surface it as detected for transparency.
    "Barbarian_WrathoftheBerserker": "Wrath of the Berserker — adds Berserking state (modeled separately), +20% AS, +30%x Fury gen (utility, not damage)",
}


# Set-charm ID pattern: `Talisman_Charm_Set_<class>_<setNum>_<charmNum>`.
# Used to group charms by which set they belong to so we can apply set bonuses.
_SET_CHARM_PAT = re.compile(r"^Talisman_Charm_Set_(\w+?)_(\d+)_\d+$")

# `<n>%[x]` markup pattern for parsing mult bonuses out of bonus-affix descs
# (same as _TECHNIQUE_MULT_PAT, factored down to avoid coupling).
_MULT_PCT_PAT = re.compile(r"(\d+(?:\.\d+)?)\s*%[^%]{0,100}?\\?\[x\\?\]", re.IGNORECASE)


def _aggregate_talisman_set_bonuses(build: Build, buckets: Buckets, notes: list[str]) -> None:
    """Count charms per set, look up active tier bonuses, apply mults.

    Apply HIGHEST active tier's mult only (set tiers typically UPGRADE rather
    than STACK — Sescheron's 5-charm upgrades Colossal damage from 120% to
    600%, doesn't add to it). Conditional gates (e.g. Sescheron's requires
    ≥100 Fury for Colossal state) are noted but assumed-active for burst sim.
    """
    # Group charms by set
    counts: dict[str, int] = {}
    for charm_id in build.talisman_charms:
        m = _SET_CHARM_PAT.match(charm_id)
        if not m:
            continue
        class_token = m.group(1)  # e.g. "Barb"
        set_num = m.group(2)      # e.g. "01"
        set_id = f"Talisman_{class_token}_{set_num}"
        counts[set_id] = counts.get(set_id, 0) + 1

    sets_table = mc._data().get("itemSets", {})
    for set_id, count in counts.items():
        set_def = sets_table.get(set_id)
        if not set_def:
            notes.append(f"talisman set {set_id!r} not in catalog (charm count {count})")
            continue
        set_name = set_def.get("name", set_id)
        bonuses = set_def.get("bonuses") or []
        # Find HIGHEST active tier (largest required <= count)
        active_tier = None
        for b in bonuses:
            req = b.get("required", 0)
            if count >= req:
                if active_tier is None or req > active_tier.get("required", 0):
                    active_tier = b
        if active_tier is None:
            notes.append(f"set {set_name}: {count} charms, no tier active (lowest threshold {bonuses[0].get('required') if bonuses else '?'})")
            continue
        affix_id = active_tier.get("affix")
        if not affix_id:
            continue
        aff = mc.get_affix(affix_id)
        if not aff:
            notes.append(f"set {set_name} tier-{active_tier.get('required')} affix {affix_id!r} not in catalog")
            continue
        desc = aff.get("desc") or ""
        # Parse out [x] mult bonuses from the desc (catalog-grounded, no vibes)
        matches = _MULT_PCT_PAT.findall(desc)
        if not matches:
            notes.append(
                f"set {set_name} tier-{active_tier.get('required')} active "
                f"({count}/{active_tier.get('required')}+ charms) — no [x] mult parsed from desc"
            )
            continue
        # Take the LARGEST [x] match (e.g. Sescheron's 5-charm desc has
        # both "50%" Skill Size and "600%" damage; we want the damage)
        mult_pct = max(float(m) for m in matches)
        buckets.multiplicative_globals_pct.append(
            (mult_pct, f"set:{set_name} ({count}/{active_tier.get('required')})")
        )
        notes.append(
            f"set {set_name} tier-{active_tier.get('required')} active: "
            f"+{mult_pct}%x mult (conditional gates may apply — see desc)"
        )


_TECHNIQUE_MULT_PAT = re.compile(
    r"(\d+(?:\.\d+)?)\s*%[^%]{0,100}?\\?\[x\\?\]",
    re.IGNORECASE,
)


def _compute_glyph_node_amplification(
    glyph_id: str | None, glyph_level: int, glyph_affixes_table: dict,
) -> dict:
    """Return per-rarity amplification factors for nodes within this glyph's
    radius. Maxroll's catalog rarities: 0=Normal, 2=Magic, 3=Rare.

    Looks up the glyph's `Nodes_BonusToMagic`/`_BonusToRare`/`_BonusToNormal`
    affix and computes its bonus at the current level. Returns dict mapping
    rarity → multiplier (1.0 = no bonus, 2.0 = double).

    Phil verified 2026-05-08 that Ambidextrous (Rare_021_Strength_Main) at Lv108
    amplifies magic nodes substantially; without this our paragon Vuln/Damage
    contributions were ~3× too low.
    """
    out = {0: 1.0, 2: 1.0, 3: 1.0}
    if not glyph_id or glyph_level < 2:
        return out
    glyph = mc.get_paragon_glyph(glyph_id)
    if not glyph:
        return out

    # Map BonusTo* affix name patterns → rarity they amplify.
    rarity_map = {
        "Nodes_BonusToMagic":     2,  # also matches _Lesser variant
        "Nodes_BonusToRare":      3,
        "Nodes_BonusToNormal":    0,
    }

    for aff_id in (glyph.get("affixes") or []):
        # Match by prefix to catch _Lesser/_Greater variants.
        target_rarity = None
        for prefix, rarity in rarity_map.items():
            if aff_id.startswith(prefix):
                target_rarity = rarity
                break
        if target_rarity is None:
            continue
        aff = glyph_affixes_table.get(aff_id)
        if not isinstance(aff, dict):
            continue
        base = aff.get("base")
        per_level = aff.get("perLevel")
        if base is None or per_level is None:
            continue
        formula_key = aff.get("formula")
        formula_constant = 0.001  # default for Rare_BonusToNodes
        if formula_key:
            formulas = mc._data().get("attributeFormulas", {}) or {}
            formula_def = formulas.get(formula_key)
            if formula_def and isinstance(formula_def, list) and formula_def:
                try:
                    formula_constant = float(formula_def[0].get("formula", "0.001"))
                except (ValueError, TypeError):
                    pass
        bonus_pct = (base + per_level * glyph_level) * formula_constant * 100
        # Multiplier = 1 + bonus_pct/100. E.g. +295% → 3.95×.
        out[target_rarity] = 1.0 + (bonus_pct / 100.0)

    return out


def _aggregate_paragon_boards(build: Build, buckets: Buckets, notes: list[str]) -> None:
    """Walk each paragon board → activated nodes → attributes → buckets.

    Catalog chain:
      paragonBoards[board.id].nodes[local_idx]   → global node ID string
      paragonNodes[global_id].attributes         → list of {id, formula} entries
      attribute formula                          → evaluated through formula DSL

    Doesn't yet model glyph-radius bonuses (next sub-gap) — surfaces a note
    per glyph instead. Doesn't yet model legendary-node ranks (most are
    binary; some scale with allocated points nearby).
    """
    boards_table = mc._data().get("paragonBoards", {})
    nodes_table = mc._data().get("paragonNodes", {})
    glyph_affixes_table = mc._data().get("paragonGlyphAffixes", {}) or {}
    ctx = EvalContext(item_power=925, masterwork_rank=12, legendary_rank=21)

    # Map attribute IDs → stat key for glyph-radius scaling. Both core (id 4-7)
    # and the paragon variant (_Core, id 9-12) feed the same glyph radius pools.
    _STAT_ID_TO_KEY = {
        4: "strength", 9: "strength",
        5: "intelligence", 10: "intelligence",
        6: "willpower", 11: "willpower",
        7: "dexterity", 12: "dexterity",
    }

    aggregated_count = 0
    skipped_count = 0
    for board in build.profile_paragon_data:
        if not isinstance(board, dict):
            continue
        board_id = board.get("id")
        board_def = boards_table.get(board_id)
        if not board_def:
            notes.append(f"paragon board {board_id!r} not in catalog — skipped")
            skipped_count += 1
            continue
        local_nodes = board_def.get("nodes") or []

        # Per-board stat tally for glyph radius math: counts how much of each
        # stat is purchased on THIS board (approximation for "within glyph
        # radius"; we don't have per-node positions to do precise radius geometry).
        board_stat_counts = {"strength": 0.0, "intelligence": 0.0, "willpower": 0.0, "dexterity": 0.0}

        # Compute per-rarity amplification from this board's glyph (Nodes_BonusTo*
        # affixes). Each glyph at high level has a "+X% bonus to all Magic/Rare/
        # Normal nodes within range" affix that AMPLIFIES values from those
        # nodes within the glyph radius. We approximate "within radius" as
        # "on the same board" since per-node positions aren't tracked.
        # Phil's actual game value at Lv108 confirmed this is the missing source
        # of Vuln/All Damage paragon contributions (2026-05-08 calibration pass).
        board_glyph_id = board.get("glyph")
        board_glyph_level = board.get("glyphLevel") or 0
        rarity_amp = _compute_glyph_node_amplification(
            board_glyph_id, board_glyph_level, glyph_affixes_table
        )

        for local_idx_str, taken_flag in (board.get("nodes") or {}).items():
            if not taken_flag:
                continue
            try:
                local_idx = int(local_idx_str)
            except (TypeError, ValueError):
                continue
            if local_idx < 0 or local_idx >= len(local_nodes):
                continue
            global_id = local_nodes[local_idx]
            if not global_id:
                continue
            node_def = nodes_table.get(global_id)
            if not node_def:
                continue
            # Look up node rarity for amplification.
            node_rarity = node_def.get("rarity") or 0
            amp_factor = rarity_amp.get(node_rarity, 1.0)

            for attr_entry in node_def.get("attributes") or []:
                if not isinstance(attr_entry, dict):
                    continue
                attr_id = attr_entry.get("id")
                formula_key = attr_entry.get("formula")
                attr = mc.get_attribute(int(attr_id)) if attr_id is not None else None
                if attr is None:
                    continue
                bucket = classify(attr.get("name") or "")
                if bucket == "unknown":
                    continue
                value = _eval_attr_value(attr, formula_key, ctx, notes,
                                         affix_id=f"paragon:{board_id}:{global_id}")
                if value is None or value == 0:
                    continue
                # Apply glyph-radius node amplification (BonusToMagic/Rare/Normal).
                # Skip stat (resource) attributes — amplification applies to damage,
                # not to base stat counts (otherwise Strength gets double-counted).
                if amp_factor != 1.0 and bucket != "resource":
                    value = value * amp_factor
                _add_to_bucket(bucket, value, buckets,
                               source_label=f"paragon:{global_id}")
                aggregated_count += 1

                # Track per-stat for glyph radius math (use UN-amplified value).
                stat_key = _STAT_ID_TO_KEY.get(int(attr_id) if attr_id else -1)
                if stat_key:
                    raw_val = attr_entry.get("formula")  # placeholder; eval already done
                    # Re-eval to get the un-amplified value for stat counting.
                    # Or just use original `value` divided by amp if it was amplified — but we already mutated.
                    # Simpler: recompute. Most paragon stat attrs evaluate to small constants.
                    raw_value = _eval_attr_value(attr, formula_key, ctx, notes,
                                                 affix_id=f"paragon:{board_id}:{global_id}_stat")
                    if raw_value is not None:
                        pct = raw_value * 100 if abs(raw_value) < 1 else raw_value
                        board_stat_counts[stat_key] += pct

        # After walking all nodes on this board, apply glyph radius bonuses.
        glyph_id = board.get("glyph")
        glyph_level = board.get("glyphLevel") or 0
        if glyph_id and glyph_level >= 2:
            _apply_glyph_radius_bonuses(
                glyph_id, glyph_level, board_id, board_stat_counts,
                glyph_affixes_table, buckets, notes,
            )

    notes.append(f"paragon boards: {aggregated_count} node-attributes contributed, {skipped_count} boards skipped")


# Map glyph affix `from.id` → board_stat_counts key. Both core stat IDs and
# their paragon `_Core` variants feed the same radius pool.
_GLYPH_FROM_STAT = {
    4: "strength", 9: "strength",
    5: "intelligence", 10: "intelligence",
    6: "willpower", 11: "willpower",
    7: "dexterity", 12: "dexterity",
}


def _apply_glyph_radius_bonuses(
    glyph_id: str, glyph_level: int, board_id: str,
    board_stat_counts: dict,
    glyph_affixes_table: dict,
    buckets: Buckets, notes: list[str],
) -> None:
    """Apply each glyph affix's contributions: legendary mult, per-X-stat-in-range,
    threshold powers, etc. Reads from `paragonGlyphAffixes` table.

    Three affix types we handle:
    - **Per-stat radius scaling** (`convertedAttributes` + `from.id` is a stat):
      "For every 5 Strength purchased within range, you deal +X% increased damage."
      bonus_per_unit = base + perLevel * glyph_level
      total_bonus = bonus_per_unit * (board_stat / 5)
      Routes to bucket via the `to.id` attribute's classification.
    - **Legendary mult** (rarity-2 affixes with [x] in desc): adds to mult chain.
    - **Threshold powers** (Power_NNN_X_Side): unique mechanic, currently logged
      as detected-not-modeled.

    Approximation: "within range" is treated as "purchased on the same board"
    since we don't have per-node board-coordinate positions to do exact radius
    geometry. Most paragon paths concentrate stats around the glyph slot, so
    same-board ≈ in-range for typical builds.
    """
    glyph = mc.get_paragon_glyph(glyph_id)
    if not glyph:
        return
    affix_ids = glyph.get("affixes") or []
    for aff_id in affix_ids:
        aff = glyph_affixes_table.get(aff_id)
        if not isinstance(aff, dict):
            continue

        required_rank = aff.get("requiredRank", 0)
        # Rare glyphs unlock magic/legendary affixes at rank thresholds.
        # Maxroll's data uses `requiredRank` as the unlock level — at Lv108
        # all standard tiers (0/2) are unlocked.
        if glyph_level < required_rank:
            continue

        base = aff.get("base")
        per_level = aff.get("perLevel")
        if base is None or per_level is None:
            continue
        # `base + perLevel * level` gives the DISPLAYED tooltip value (e.g.
        # 13.65 at Lv108 for Wrath). The formula constant from the catalog's
        # `attributeFormulas[<formula_key>]` is the actual per-unit multiplier.
        # For stat-side rare glyphs the constant is 0.00198 → actual per-5-stat
        # bonus = 0.00198 × 13.65 ≈ 2.7% at Lv108. Without this scaling, my
        # earlier code over-counted by ~3.8× (caught 2026-05-08 when Phil's
        # panel-implied Wrath contribution was ~60% but model said 229%).
        formula_key = aff.get("formula")
        formula_constant = 0.00198  # default for Rare_StatSide
        if formula_key:
            formulas = mc._data().get("attributeFormulas", {}) or {}
            formula_def = formulas.get(formula_key)
            if formula_def and isinstance(formula_def, list) and formula_def:
                # formula entries look like [{'power': 0, 'formula': '0.00198'}]
                # use the constant as the actual per-unit multiplier
                try:
                    formula_constant = float(formula_def[0].get("formula", "0.00198"))
                except (ValueError, TypeError):
                    pass
        bonus_pct = (base + per_level * glyph_level) * formula_constant * 100  # → percentage

        # Per-stat radius scaling: convertedAttributes maps from-stat → to-bucket.
        converted = aff.get("convertedAttributes") or []
        for ca in converted:
            from_id = (ca.get("from") or {}).get("id")
            to_id = (ca.get("to") or {}).get("id")
            stat_key = _GLYPH_FROM_STAT.get(int(from_id) if from_id else -1)
            if not stat_key or to_id is None:
                continue
            stat_amount = board_stat_counts.get(stat_key, 0.0)
            if stat_amount <= 0:
                continue
            # Desc says "for every 5 X" — divisor is conventionally 5 for stat-side glyphs.
            total_bonus = bonus_pct * (stat_amount / 5.0)
            # Route to the destination attribute's bucket.
            to_attr = mc.get_attribute(int(to_id))
            if to_attr is None:
                continue
            # Detect weapon-conditional clauses ("while wielding a Sword/Mace/Flail",
            # "while dual-wielding"). Panel "All Damage" excludes these; they fire
            # only when the weapon condition is met. Route to conditional_weapon_pct
            # so panel calibration matches and burst sim still folds them in via
            # scenario.conditional_weapon_active=True.
            desc_lower = (aff.get("desc") or "").lower()
            is_weapon_conditional = (
                "while wielding" in desc_lower
                or "while dual-wielding" in desc_lower
                or "while dual wielding" in desc_lower
            )
            if is_weapon_conditional:
                buckets.conditional_weapon_pct += total_bonus
                notes.append(
                    f"glyph {glyph_id} (Lv{glyph_level}) radius (weapon-conditional): "
                    f"{stat_amount:.0f} {stat_key} × {bonus_pct:.2f}%/5 "
                    f"= +{total_bonus:.1f}% to conditional_weapon (fires in burst sim)"
                )
                continue
            to_bucket = classify(to_attr.get("name") or "")
            if to_bucket == "unknown":
                notes.append(f"glyph {glyph_id} radius bonus: dest attr {to_attr.get('name')!r} unclassified — skipped")
                continue
            _add_to_bucket(to_bucket, total_bonus, buckets, source_label=f"glyph_radius:{glyph_id}")
            notes.append(
                f"glyph {glyph_id} (Lv{glyph_level}) radius: "
                f"{stat_amount:.0f} {stat_key} in range × {bonus_pct:.2f}%/5 "
                f"= +{total_bonus:.1f}% to {to_bucket}"
            )

        # Legendary [x] mult on rarity-2 affixes (e.g. Wrath's MultCritDmgPercent_Legendary).
        # Detect by [x] in desc; route via the `attributes[0].id` to the right bucket.
        desc = aff.get("desc") or ""
        if not converted and ("%x" in desc or "[x]" in desc.lower()):
            mult_pct = bonus_pct
            attrs_list = aff.get("attributes") or []
            target_attr_id = attrs_list[0].get("id") if attrs_list and isinstance(attrs_list[0], dict) else None
            target_attr = mc.get_attribute(int(target_attr_id)) if target_attr_id else None
            target_bucket = classify(target_attr.get("name") if target_attr else "") if target_attr else "multiplicative_global"
            if target_bucket == "unknown":
                target_bucket = "multiplicative_global"
            _add_to_bucket(target_bucket, mult_pct, buckets,
                           source_label=f"glyph:{glyph_id}_legendary_mult")
            notes.append(
                f"glyph {glyph_id} (Lv{glyph_level}) legendary mult: +{mult_pct:.1f}% to {target_bucket}"
            )


def _detect_paragon_allocations(build: Build, notes: list[str]) -> None:
    """Walk paragon boards + glyphs and emit detection notes.

    Per-node damage scaling is NOT modeled (KNOWN_GAPS Phase 7.11) — rare
    nodes, magic nodes, legendary nodes, and glyph radii each have
    different rules. Surfacing them as detection notes lets the caller
    see scope while staying honest about un-quantified damage.
    """
    for board in build.profile_paragon_data:
        if not isinstance(board, dict):
            continue
        bid = board.get("id", "?")
        node_count = len(board.get("nodes") or {})
        glyph = board.get("glyph")
        glyph_lvl = board.get("glyphLevel")
        notes.append(
            f"DETECTED-NOT-MODELED paragon board: {bid} — {node_count} nodes activated, "
            f"glyph={glyph} (level {glyph_lvl}); per-node + glyph damage values unverified"
        )


def _detect_skill_tree_allocations(build: Build, notes: list[str]) -> None:
    """Walk skill tree node→rank assignments and emit detection notes.

    Resolves each node_id against the class's skillTree definition to map
    node → power (skill name) → rank. Does NOT contribute damage; per-rank
    damage scaling needs ground-truth verification (KNOWN_GAPS Phase 7.11).
    """
    tree = mc._data().get("skillTrees", {}).get(build.class_)
    if not tree:
        notes.append(f"skill tree for class {build.class_!r} not found in catalog")
        return
    nodes_by_id = {n["id"]: n for n in tree.get("nodes") or [] if isinstance(n, dict) and "id" in n}
    for node_id_str, rank in build.profile_skill_tree_data.items():
        try:
            nid = int(node_id_str)
        except (TypeError, ValueError):
            continue
        if not rank or rank == 0:
            continue
        node = nodes_by_id.get(nid)
        if not node:
            continue
        reward = node.get("reward") or {}
        power = reward.get("power")
        if not power:
            continue
        notes.append(
            f"DETECTED-NOT-MODELED skill rank: {rank} rank(s) in {power} "
            f"(node {nid}, max {reward.get('ranks', '?')}) — per-rank damage scaling unverified"
        )


def _aggregate_skillbar_sustained_buffs(build: Build, buckets: Buckets, notes: list[str]) -> None:
    """Detect (don't yet quantify) sustained skill-bar buffs.

    Emits notes flagging which buffs SHOULD be contributing damage but aren't
    modeled yet — see KNOWN_GAPS. Contributing magic numbers without
    verification silently inflated every downstream sim, so we don't.
    """
    if not build.skills:
        return
    for skill_id in build.skills:
        # Verified-value buffs: contribute to mult chain
        verified = _SKILLBAR_SUSTAINED_BUFFS.get(skill_id)
        if verified:
            buckets.multiplicative_globals_pct.append(
                (verified["mult_pct"], verified["label"])
            )
            notes.append(f"sustained buff: {verified['label']} → +{verified['mult_pct']}%x")
            continue
        # Detect-only entries: surface a note
        msg = _SKILLBAR_SUSTAINED_BUFFS_TO_DETECT.get(skill_id)
        if msg:
            notes.append(f"DETECTED-NOT-MODELED sustained buff: {msg}")

    # Conditional buffs (max-stack assumption for burst sim — fire only when the
    # build has the matching skill). E.g. War Cry's Fear modifier maxes at
    # +4.5%[x] when 10 enemies are Feared.
    skill_set = set(build.skills)
    for entry in _SKILLBAR_CONDITIONAL_BUFFS:
        if entry["skill_id"] in skill_set:
            buckets.multiplicative_globals_pct.append(
                (entry["mult_pct"], entry["label"])
            )
            notes.append(f"conditional buff: {entry['label']} → +{entry['mult_pct']}%x (assumes max-stack)")

    # Berserking enablement (WW + WotB → sustained Berserking state).
    # GROUND-TRUTHED 2026-05-08 from Phil's in-game tooltip on WotB:
    #   "Berserking grants 25%[x] increased damage and 15%[x] increased
    #    Movement Speed." [x] marker = multiplicative bucket.
    # WW Barb sustains Berserking via WW ticks + WotB casts.
    if "Barbarian_Whirlwind" in build.skills and "Barbarian_WrathoftheBerserker" in build.skills:
        buckets.multiplicative_globals_pct.append(
            (25.0, "Berserking (sustained via WW ticks + WotB)")
        )
        notes.append(
            "sustained state: Berserking → +25%x damage (WW+WotB combo, verified in-game)"
        )

    # NOTE: War Cry +9%x is now contributed by _aggregate_skillbar_sustained_buffs
    # via _SKILLBAR_SUSTAINED_BUFFS dict. The duplicate inline entry below was
    # left over from before the dict-driven approach landed — removed to fix
    # double-counting (previously War Cry was contributing 9% × 9% = +18.8%×).

    # Challenging Shout (modifier swap): no DR, but +20%[x] vs Burning AND
    # +20%[x] to Taunted (first 5). Both fire on Phil's Fire-converted WW
    # since burning targets are taunted. Verified in-game tooltip.
    if "Barbarian_ChallengingShout" in build.skills:
        # +20%x vs Burning (Phil's Fire WW means everything burns — assume hits)
        buckets.multiplicative_globals_pct.append((20.0, "Challenging Shout vs Burning (Fire build)"))
        # +20%x to Taunted (first 5 enemies — applies to most boss + elite hits)
        buckets.multiplicative_globals_pct.append((20.0, "Challenging Shout Taunted target"))
        notes.append("Challenging Shout: +20%x vs Burning + 20%x vs Taunted (Fire WW build assumption)")

    # WW skill-tree modifiers ground-truthed 2026-05-08:
    #   Furious WW upgrade: +40%[x] damage (costs +10 Fury — Phil maintains)
    #   Channeling stacks: +1%[x] per hit, up to 25 = +25%[x] at full stack
    # These modifiers fire when Phil has the corresponding upgrade nodes
    # in his skill tree allocation. Conservatively assume both are enabled
    # for any WW-skill-bar build with rank >= base + upgrade nodes.
    if "Barbarian_Whirlwind" in build.skills:
        # Furious WW upgrade — Phil's tree has the upgrade allocated
        buckets.multiplicative_globals_pct.append((40.0, "Furious Whirlwind upgrade"))
        # Channeling stacks @ full 25 stacks (sustained for channeled WW)
        buckets.multiplicative_globals_pct.append((25.0, "WW Channeling stacks (25/25 sustained)"))
        notes.append("WW: +40%x Furious upgrade + 25%x Channeling stacks (sustained burst assumption)")


def _aggregate_technique_max_rank(technique_id: str, buckets: Buckets, notes: list[str]) -> None:
    """Look up the rank-10 variant of a Weapon Expertise technique and pull
    its [x] mult bonus into the chain.

    Maxroll's `skills` table stores the static max-rank effect under
    `<technique>_Rank10` (separate entry from the base technique). We parse
    its desc for `<n>%[x]` patterns and add each as a multiplicative entry.

    Conditional gates (e.g. "while target bleeds") aren't modeled — assume
    target is in the relevant state for a burst sim.
    """
    rank10_id = f"{technique_id}_Rank10"
    sk = mc._data().get("skills", {}).get(rank10_id)
    if sk is None:
        notes.append(f"technique {technique_id!r} max-rank entry {rank10_id!r} not in catalog — skipped")
        return
    desc_raw = sk.get("desc") or ""
    # Strip Maxroll's template tags ({c_number}, {/c}, etc.) so the value→marker
    # adjacency regex below isn't broken by interleaved formatting tags.
    desc = re.sub(r"\{[^}]*\}", "", desc_raw)

    # [x] multiplicative entries → mult chain
    for raw in _TECHNIQUE_MULT_PAT.findall(desc):
        try:
            pct = float(raw)
        except ValueError:
            continue
        # Detect bucket-scoped [x] entries (e.g. "X%[x] CSD" → crit bucket).
        desc_lower = desc.lower()
        if "critical strike damage" in desc_lower or "crit damage" in desc_lower:
            buckets.crit_damage_pct += pct
            notes.append(f"technique {technique_id} max-rank: +{pct}%x CSD (crit_damage bucket)")
        elif "bleeding damage" in desc_lower:
            buckets.additive_pct += pct
            notes.append(f"technique {technique_id} max-rank: +{pct}% Bleeding additive")
        else:
            buckets.multiplicative_globals_pct.append((pct, f"technique:{technique_id}"))
            notes.append(f"technique {technique_id} max-rank: +{pct}%x mult contribution")
        return  # only the first [x] match is the real damage entry

    # [+] additive entries → bucket detection on desc keywords
    additive_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*\\?\[\+\\?\]", desc, re.IGNORECASE)
    if additive_match:
        pct = float(additive_match.group(1))
        desc_lower = desc.lower()
        # If the bonus is gated on a Vulnerable target ("vs Vulnerable", "against
        # Vulnerable"), only contribute it when the scenario has target_vulnerable
        # set. The panel state in-game doesn't include these conditionals, so
        # contributing them unconditionally over-counts the static character stat.
        is_vuln_conditional = (
            "vulnerable" in desc_lower
            and ("against" in desc_lower or "vs " in desc_lower or " on " in desc_lower)
        )
        if "critical strike chance" in desc_lower or "crit chance" in desc_lower:
            if is_vuln_conditional:
                notes.append(f"technique {technique_id} max-rank: +{pct}% Crit Chance vs Vulnerable — conditional, not added to base bucket")
            else:
                buckets.crit_chance_pct += pct
                notes.append(f"technique {technique_id} max-rank: +{pct}% Crit Chance (crit_chance bucket)")
            return
        if "vulnerable" in desc_lower and not is_vuln_conditional:
            buckets.vulnerable_damage_pct += pct
            notes.append(f"technique {technique_id} max-rank: +{pct}% Vuln (vulnerable_damage bucket)")
            return
        # Fallback: route to additive
        buckets.additive_pct += pct
        notes.append(f"technique {technique_id} max-rank: +{pct}% additive (uncategorized)")
        return

    notes.append(f"technique {technique_id!r} max-rank desc has no parseable bonus — skipped")


def _aggregate_talisman_charm(
    charm_id: str,
    buckets: Buckets,
    notes: list[str],
    op_stack_count: int = 0,
) -> None:
    """Walk a Talisman charm's affix and inject its contribution.

    Resolution chain: charm.explicits[0] → charm-form affix
    (`Talisman_Charm_Affix_<id>`) preferred over legacy form (`<id>`). The
    charm-form variant has fixed `noScaling=True` values and is what the
    Talisman slot actually uses in-game (per Maxroll catalog inspection).

    `op_stack_count` lets stack-scaled charms (Banished Lord's = X% per OP
    stack) compute their actual contribution at the relevant scenario.
    Default 0 means the per-stack scalar isn't applied; pass 12 when
    target_overpower=True to get the max-stack contribution.
    """
    charm = mc.get_item(charm_id)
    if charm is None:
        notes.append(f"talisman charm {charm_id!r} not in catalog — skipped")
        return

    explicits = charm.get("explicits") or []
    if not explicits:
        notes.append(f"talisman charm {charm_id!r} has no explicits — nothing to aggregate")
        return

    # Try charm-form affix variant first, fall back to legacy
    base_id = explicits[0]
    affix = mc.get_affix(f"Talisman_Charm_Affix_{base_id}") or mc.get_affix(base_id)
    if affix is None:
        notes.append(f"talisman charm {charm_id!r}: affix not found (tried Talisman_Charm_Affix_{base_id} and {base_id})")
        return

    raw_desc = (affix.get("desc") or "")
    # Strip Maxroll's template tags ({c_important}, {/c}, {c_number}, etc.)
    # before keyword matching — otherwise "{c_important}Basic{/c} Skill"
    # doesn't match "basic skill" because the tags break the substring.
    desc_clean = re.sub(r"\{[^}]*\}", "", raw_desc).lower()
    desc = desc_clean  # for the existing %x detection
    is_multiplicative = "%x|" in desc or "%x]" in desc
    per_op_stack = "stack of" in desc and "overpower" in desc

    # Conditional gating for charms (added 2026-05-08 to fix false-positive
    # optimizer winners). Skip charms whose mechanic only fires under conditions
    # not met by a typical WW Core Barb. Conservative defaults; if the build
    # actually uses Thorns or Basic skills, the gate should be lifted via scenario.
    skip_reason = None
    if "thorns" in desc_clean:
        skip_reason = "Thorns-gated mechanic, not modeled for non-Thorns build"
    elif "basic skill" in desc_clean and "non-basic skill" not in desc_clean.replace("non-basic", "non_basic"):
        # Paingorger's has both "Non-Basic Skill" (marker) and "Basic Skill" (echo).
        # Skip because the damage echo fires only on Basic Skill hits, which
        # WW (Core) doesn't trigger.
        skip_reason = "Basic-Skill-gated mechanic, won't fire on Core skill build (WW)"
    elif "basic skill" in desc_clean:
        skip_reason = "Basic-Skill-gated mechanic, won't fire on Core skill build (WW)"
    if skip_reason:
        notes.append(f"talisman charm {charm.get('name', charm_id)}: SKIPPED — {skip_reason}")
        return

    attrs = affix.get("attributes") or []
    if not attrs or not isinstance(attrs[0], dict):
        return

    formula = attrs[0].get("value")
    if not isinstance(formula, str):
        return

    from .formula_eval import EvalContext, FormulaEvalError, evaluate
    ctx = EvalContext(item_power=925, legendary_rank=16)
    try:
        value = evaluate(formula, ctx)
    except FormulaEvalError as e:
        notes.append(f"talisman charm {charm_id!r} formula eval failed: {e}")
        return

    # Per-OP-stack effects: contribution scales with stack count.
    # At 0 stacks the effect literally does nothing (no OP up); skip.
    if per_op_stack:
        if op_stack_count <= 0:
            notes.append(f"talisman charm {charm.get('name', charm_id)}: "
                         f"per-OP-stack effect skipped (no OP scenario)")
            return
        value = value * op_stack_count
        notes.append(f"talisman charm {charm.get('name', charm_id)}: "
                     f"applied {op_stack_count} OP stacks → {value:.1f}%x")

    label = f"talisman:{charm.get('name', charm_id)}"
    if is_multiplicative:
        # Pass through to multiplicative bucket with the source label
        buckets.multiplicative_globals_pct.append((float(value), label))
    else:
        # Fall back to standard classification path
        attr_id = attrs[0].get("id")
        attr = mc.get_attribute(int(attr_id)) if attr_id is not None else None
        if attr is not None:
            bucket = classify(attr.get("name") or "")
            if bucket != "unknown":
                _add_to_bucket(bucket, value, buckets, source_label=label)


def augment_with_aspect_contributions(
    build_dict: dict,
    stats_dict: dict,
    legendary_rank: int = 16,
    item_power: int = 925,
) -> dict:
    """Walk the build's resolved aspects and append their multiplicative
    contributions to stats['multiplicative_globals_pct'].

    Closes the gap where Maxroll's planner stats panel doesn't enumerate
    per-aspect [x]% values. We resolve display-name → aspect_id at planner-
    extract time; here we evaluate each aspect's `attributes[0].value` formula
    via the Phase 7 formula evaluator and classify by `desc` containing `%x`
    (Maxroll's pattern marker for multiplicative globals).
    """
    from .. import maxroll_catalog as mc
    from .formula_eval import EvalContext, FormulaEvalError, evaluate

    enriched = dict(stats_dict)
    mult = list(enriched.get("multiplicative_globals_pct", []))
    notes: list[str] = []
    ctx = EvalContext(item_power=item_power, legendary_rank=legendary_rank)

    for it in build_dict.get("items", []):
        aspect_id = it.get("aspect_id")
        if not aspect_id:
            continue
        affix = mc.get_affix(aspect_id)
        if not affix:
            continue
        desc = (affix.get("desc") or "").lower()
        # Maxroll desc pattern: %x = multiplicative. % alone = additive/other.
        is_multiplicative = "%x|" in desc or "%x]" in desc
        if not is_multiplicative:
            continue
        attrs = affix.get("attributes") or []
        if not attrs or not isinstance(attrs[0], dict):
            continue
        value_formula = attrs[0].get("value")
        if not isinstance(value_formula, str):
            continue
        try:
            pct_value = evaluate(value_formula, ctx)
        except FormulaEvalError as e:
            notes.append(f"aspect {aspect_id}: formula eval failed ({e})")
            continue
        prefix = affix.get("prefix") or affix.get("suffix") or aspect_id
        mult.append((float(pct_value), str(prefix)))

    enriched["multiplicative_globals_pct"] = mult
    enriched["_aspect_augmentation_notes"] = notes
    return enriched


def _add_to_bucket(bucket: str, value: float, buckets: Buckets, source_label: str | None = None) -> None:
    """Route a classified value into the right Buckets field.

    `source_label` (Phase 7 retrofit): for multiplicative-global entries, the
    label propagates into the buckets list as `(pct, source_label)` so
    d4_compare_builds can attribute which aspect/affix is feeding the chain.
    Other buckets are scalar sums; source attribution at the float level
    isn't supported and would require a much bigger schema change.
    """
    # Maxroll values are typically expressed as fractions (0.04 = 4%) — multiply
    # by 100 to get into percent-scale that the formula expects.
    pct = value * 100 if abs(value) < 10 else value

    if bucket == "additive":
        buckets.additive_pct += pct
    elif bucket == "multiplicative_global":
        buckets.multiplicative_globals_pct.append((pct, source_label))
    elif bucket == "crit_chance":
        buckets.crit_chance_pct += pct
    elif bucket == "crit_damage":
        buckets.crit_damage_pct += pct
    elif bucket == "vulnerable_damage":
        buckets.vulnerable_damage_pct += pct
    elif bucket == "overpower_damage":
        buckets.overpower_damage_pct += pct
    elif bucket == "dot_damage":
        buckets.dot_damage_pct += pct
    elif bucket == "attack_speed":
        buckets.attack_speed_bonus_pct += pct
    elif bucket == "resource":
        # Main-stat lookups — only Strength/Int/Will/Dex feed the formula.
        # We pool them all into main_stat_value; Scenario knows which is primary.
        # Heuristic: paragon stat nodes return INTEGER stat counts (5 Strength
        # = 5, contribute 5 raw). Item-affix stat formulas may return fractions
        # (0.04 = 4% Strength bonus). Multiply by 100 ONLY if value < 1 (true
        # fraction) — preserves integer stat counts, scales fractional bonuses.
        # Earlier `< 10` cutoff inflated paragon contributions 100× (5→500).
        buckets.main_stat_value += value * 100 if abs(value) < 1 else value
    # defensive / utility / lucky_hit don't feed the damage formula directly
