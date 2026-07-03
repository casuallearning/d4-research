"""Build validator — enforces game rules against d4data atoms + hand-coded constants.

Rules (each emits a ValidationError on failure):
  R1  class_known           the build's class is one of the 8 known classes
  R2  slot_count            armor + jewelry slot counts match SLOT_COUNTS exactly
  R3  weapon_config         weapon slots match a legal config for the class
  R4  item_exists           every item_id resolves in the d4data catalog
  R5  item_class_match      item is usable by the build's class
  R6  item_on_slot          item's snoItemType matches the assigned slot
  R7  affix_exists          every affix_id resolves
  R8  affix_class_match     affix is usable by the class
  R9  affix_on_slot         affix's arAllowedItemLabels permits this slot (or is unrestricted)
  R10 affix_count_cap       (#affixes) ≤ item.nForcedMaxAffixCount when set (>=0)
  R11 temper_count          (#tempers) ≤ TEMPERS_PER_ITEM_TYPE for this slot/item type
  R12 gem_socket_count      (#gems) ≤ GEMS_PER_SLOT for this slot
  R13 paragon_board_count   (#boards) ≤ MAX_PARAGON_BOARDS
  R14 glyph_class_match     (warning) glyph is usable by the class

R1-R12 emit errors by default. R13-R14 emit warnings.
"""

from __future__ import annotations

import json
from typing import Callable

from . import catalog
from .build import Build, ItemSpec, ValidationError, ValidationReport
from .rules import (
    GEMS_PER_SLOT,
    JEWELRY_TYPES,
    MAX_PARAGON_BOARDS,
    OFFHAND_TYPES,
    ONE_HANDED_WEAPONS,
    SLOT_COUNTS,
    TEMPERS_PER_ITEM_TYPE,
    TWO_HANDED_WEAPONS,
    WEAPON_CONFIGS_BY_CLASS,
)


OVERRIDE_TOPIC_PREFIX = "validator_override:"


def validate(
    build: Build,
    strict: bool = True,
    overrides_loader: Callable[[], list[dict]] | None = None,
) -> ValidationReport:
    """Run all validator rules over a build.

    If `overrides_loader` is provided (a zero-arg callable returning a list of
    override dicts), matching overrides demote errors to warnings — so a
    user-flagged false positive doesn't re-fire on every revalidation. The
    validator itself stays free of any persistence dependency; the caller
    decides where the overrides live (MCP layer wraps the SQLite query).
    See `load_overrides_from_db()` for a default loader and `record_override()`
    for the writer-side helper.
    """
    report = ValidationReport(valid=True)
    errors: list[ValidationError] = []
    warnings: list[ValidationError] = []

    _check_class(build, errors)
    _check_slot_counts(build, errors)
    _check_weapon_class_expertise(build, errors)
    _check_weapon_config(build, errors)
    _check_paragon(build, warnings)

    for item in build.items:
        _check_item(build, item, errors)

    if overrides_loader is not None:
        try:
            overrides = overrides_loader()
        except Exception:
            overrides = []
        errors, demoted = _apply_overrides(errors, overrides)
        warnings.extend(demoted)

    report.errors = errors
    report.warnings = warnings

    if strict:
        report.valid = not errors
    else:
        report.valid = True
        # In lenient mode, errors are demoted to warnings.
        report.warnings = warnings + errors
        report.errors = []

    return report


def _apply_overrides(
    errors: list[ValidationError], overrides: list[dict]
) -> tuple[list[ValidationError], list[ValidationError]]:
    """Demote errors that match any of the supplied overrides → warnings."""
    if not overrides:
        return errors, []

    kept: list[ValidationError] = []
    demoted: list[ValidationError] = []
    for err in errors:
        matched = next((o for o in overrides if _override_matches(o, err)), None)
        if matched is None:
            kept.append(err)
            continue
        e2 = ValidationError(
            rule=err.rule,
            severity="warning",
            message=f"{err.message}  [override: {matched.get('justification', '(no reason)')}]",
            slot=err.slot,
            item_id=err.item_id,
            affix_id=err.affix_id,
        )
        demoted.append(e2)
    return kept, demoted


def load_overrides_from_db(conn) -> list[dict]:
    """Default loader: pull validator-override lessons from a SQLite connection.

    Lives outside `validate()`'s import surface so the validator stays free
    of persistence-layer dependencies. The MCP server passes
    `lambda: load_overrides_from_db(conn)` as the `overrides_loader` arg.
    """
    rows = conn.execute(
        "SELECT body FROM lessons WHERE topic LIKE ?",
        (f"{OVERRIDE_TOPIC_PREFIX}%",),
    ).fetchall()
    out: list[dict] = []
    for r in rows:
        try:
            out.append(json.loads(r["body"]))
        except (TypeError, ValueError, json.JSONDecodeError):
            continue
    return out


def _override_matches(override: dict, err: ValidationError) -> bool:
    if override.get("rule") != err.rule:
        return False
    for key in ("item_id", "slot", "affix_id"):
        v = override.get(key)
        if v is None:
            continue
        if getattr(err, key) != v:
            return False
    return True


def record_override(
    conn,
    rule: str,
    justification: str,
    item_id: str | None = None,
    slot: str | None = None,
    affix_id: str | None = None,
) -> int:
    """Persist a validator override as a lesson row. Future `validate(...)` calls
    with `overrides_loader=lambda: load_overrides_from_db(conn)` will demote
    matching errors to warnings."""
    from .writer import add_lesson

    body = json.dumps({
        "rule": rule,
        "item_id": item_id,
        "slot": slot,
        "affix_id": affix_id,
        "justification": justification,
    })
    return add_lesson(conn, topic=f"{OVERRIDE_TOPIC_PREFIX}{rule}", body=body)


def _err(rule: str, message: str, **fields) -> ValidationError:
    return ValidationError(rule=rule, severity="error", message=message, **fields)


def _warn(rule: str, message: str, **fields) -> ValidationError:
    return ValidationError(rule=rule, severity="warning", message=message, **fields)


# ---------- Top-level checks ----------


def _check_class(build: Build, errors: list[ValidationError]) -> None:
    known = {pc.get("__fileName__", "").rsplit("/", 1)[-1].split(".")[0]
             for pc in catalog.all_player_classes()
             if pc and pc.get("__fileName__")}
    # Fallback to index order if PlayerClass files weren't loadable.
    if not known:
        known = set(catalog.class_index_order())
    if build.class_ not in known:
        errors.append(_err("class_known", f"unknown class {build.class_!r}; expected one of {sorted(known)}"))


def _check_slot_counts(build: Build, errors: list[ValidationError]) -> None:
    counts: dict[str, int] = {}
    for it in build.items:
        slot_key = _normalize_slot(it.slot)
        if slot_key in SLOT_COUNTS:
            counts[slot_key] = counts.get(slot_key, 0) + 1
    for slot, expected in SLOT_COUNTS.items():
        actual = counts.get(slot, 0)
        if actual != expected:
            errors.append(
                _err("slot_count", f"slot {slot}: expected {expected}, got {actual}", slot=slot)
            )


def _check_weapon_class_expertise(build: Build, errors: list[ValidationError]) -> None:
    """Data-driven check: every assigned weapon's type must be in the class's
    arWeaponExpertiseData (sourced from PlayerClass JSON, not hand-coded)."""
    allowed = catalog.class_weapon_types(build.class_)
    if not allowed:
        # Class isn't in the dump (e.g. Warlock if d4data is pre-LoH) — skip.
        return
    for it in build.items:
        if not _normalize_slot(it.slot).startswith("Weapon"):
            continue
        item = catalog.get_item(it.item_id)
        if item is None:
            continue  # R4 will fire
        wtype = catalog.item_slot(item)
        if wtype and wtype not in allowed:
            errors.append(
                _err(
                    "weapon_class_expertise",
                    f"{build.class_} cannot wield {wtype} (allowed: {sorted(allowed)})",
                    slot=it.slot, item_id=it.item_id,
                )
            )


def _check_weapon_config(build: Build, errors: list[ValidationError]) -> None:
    weapon_items = [it for it in build.items if _normalize_slot(it.slot).startswith("Weapon")]
    if not weapon_items:
        # Phil hasn't assigned weapons yet — emit a single error rather than dozens.
        errors.append(_err("weapon_config", "no weapon assigned"))
        return

    # Resolve each weapon item's actual type.
    types: list[tuple[str, str]] = []  # (slot_key, item_type)
    for it in weapon_items:
        item = catalog.get_item(it.item_id)
        if item is None:
            continue  # R4 will fire
        t = catalog.item_slot(item)
        if t:
            types.append((_normalize_slot(it.slot), t))

    if not types:
        return

    configs = WEAPON_CONFIGS_BY_CLASS.get(build.class_, [])
    if not configs:
        errors.append(_err("weapon_config", f"no weapon configs known for class {build.class_}"))
        return

    # Try each config; pass if any matches.
    main_types = [t for s, t in types if s.endswith("Main")]
    off_types = [t for s, t in types if s.endswith("Off")]

    if not main_types:
        errors.append(_err("weapon_config", "no main-hand weapon assigned"))
        return

    main_t = main_types[0]
    off_t = off_types[0] if off_types else None

    for cfg_name, allowed_main, allowed_off in configs:
        if main_t in allowed_main:
            if allowed_off is None and off_t is None:
                return  # 2H, no off-hand → match
            if allowed_off is not None and off_t in allowed_off:
                return  # 1H + valid off-hand → match

    errors.append(
        _err(
            "weapon_config",
            f"weapon combo (main={main_t}, off={off_t}) not legal for {build.class_}",
        )
    )


def _check_paragon(build: Build, warnings: list[ValidationError]) -> None:
    if len(build.paragon_boards) > MAX_PARAGON_BOARDS:
        warnings.append(
            _warn(
                "paragon_board_count",
                f"equipped {len(build.paragon_boards)} boards; max is {MAX_PARAGON_BOARDS}",
            )
        )
    for board, glyph in build.glyphs.items():
        glyph_obj = catalog._load("ParagonGlyph", glyph)
        if glyph_obj is None:
            warnings.append(_warn("glyph_unknown", f"glyph {glyph!r} not in catalog"))
            continue
        cls_flags = glyph_obj.get("fUsableByClass") or []
        allowed = catalog.usable_by_classes(cls_flags)
        if allowed and build.class_ not in allowed:
            warnings.append(
                _warn(
                    "glyph_class_match",
                    f"glyph {glyph!r} not usable by {build.class_} (allowed: {sorted(allowed)})",
                )
            )


# ---------- Per-item checks ----------


def _check_item(build: Build, it: ItemSpec, errors: list[ValidationError]) -> None:
    # Aspect-resolved slots (planner showed an aspect name on a generic
    # legendary base, no specific item identity) skip the per-item catalog
    # checks. The aspect itself is still validated separately.
    if _is_aspect_placeholder_id(it.item_id):
        return
    item = catalog.get_item(it.item_id)
    if item is None:
        errors.append(_err("item_exists", f"item {it.item_id!r} not in catalog", slot=it.slot, item_id=it.item_id))
        return

    # R5: class compatibility
    allowed_classes = catalog.item_allowed_classes(item)
    if allowed_classes and build.class_ not in allowed_classes:
        errors.append(
            _err(
                "item_class_match",
                f"{it.item_id} not usable by {build.class_} (allowed: {sorted(allowed_classes)})",
                slot=it.slot, item_id=it.item_id,
            )
        )

    # R6: item-on-slot
    real_type = catalog.item_slot(item)
    expected_types = _types_for_slot(it.slot)
    if real_type and expected_types and real_type not in expected_types:
        errors.append(
            _err(
                "item_on_slot",
                f"{it.item_id} is type {real_type}, but assigned slot {it.slot} expects {sorted(expected_types)}",
                slot=it.slot, item_id=it.item_id,
            )
        )

    # R10: affix count cap
    forced_max = item.get("nForcedMaxAffixCount")
    if forced_max is not None and forced_max >= 0 and len(it.affixes) > forced_max:
        errors.append(
            _err(
                "affix_count_cap",
                f"{it.item_id}: {len(it.affixes)} affixes specified, cap is {forced_max}",
                slot=it.slot, item_id=it.item_id,
            )
        )

    # R11: temper count
    temper_cap = TEMPERS_PER_ITEM_TYPE.get(real_type or "", None)
    if temper_cap is not None and len(it.tempers) > temper_cap:
        errors.append(
            _err(
                "temper_count",
                f"{it.item_id}: {len(it.tempers)} tempers, cap is {temper_cap} for {real_type}",
                slot=it.slot, item_id=it.item_id,
            )
        )

    # R12: gem socket count
    slot_key = _normalize_slot(it.slot)
    gem_cap = GEMS_PER_SLOT.get(slot_key)
    if gem_cap is not None and len(it.gems) > gem_cap:
        errors.append(
            _err(
                "gem_socket_count",
                f"{it.item_id}: {len(it.gems)} gems, cap is {gem_cap} for {slot_key}",
                slot=it.slot, item_id=it.item_id,
            )
        )

    # R7-R9: each affix
    for aff_id in it.affixes:
        affix = catalog.get_affix(aff_id)
        if affix is None:
            errors.append(
                _err("affix_exists", f"affix {aff_id!r} not in catalog", slot=it.slot, item_id=it.item_id, affix_id=aff_id)
            )
            continue
        # R8: class
        a_classes = catalog.affix_allowed_classes(affix)
        if a_classes and build.class_ not in a_classes:
            errors.append(
                _err(
                    "affix_class_match",
                    f"affix {aff_id} not usable by {build.class_} (allowed: {sorted(a_classes)})",
                    slot=it.slot, item_id=it.item_id, affix_id=aff_id,
                )
            )
        # R9: slot
        allowed_slots = catalog.affix_allowed_slots(affix)
        if allowed_slots and real_type and real_type not in allowed_slots:
            errors.append(
                _err(
                    "affix_on_slot",
                    f"affix {aff_id} not allowed on {real_type} (allowed slots: {sorted(allowed_slots)})",
                    slot=it.slot, item_id=it.item_id, affix_id=aff_id,
                )
            )


# ---------- Helpers ----------


def _is_aspect_placeholder_id(item_id: str) -> bool:
    """Aspect-resolved slots get item_id='_aspect:<display>' from the planner
    extractor (we know the aspect but not the underlying generic legendary
    base). Treat these as resolved for catalog presence checks."""
    return isinstance(item_id, str) and item_id.startswith("_aspect:")


def _normalize_slot(slot: str) -> str:
    """Map free-form slot strings to canonical keys.

    'Ring1' / 'Ring 2' / 'ring' all → 'Ring' for count purposes.
    'Weapon_Main' / 'Weapon_Off' preserved as namespaced keys.
    Item-type names from planner extracts (Sword, Mace, Polearm, etc.) get
    treated as weapon slot indicators — the planner doesn't know main vs off,
    so we map all weapon-class names to 'Weapon_Main' for validator's
    config-pattern check. The actual main-vs-off distinction is informational
    only at v1 (Maxroll cycles weapons; calling all weapon-class slots
    'Weapon_Main' lets the weapon-config rule still validate "is this class
    holding a legal weapon type?").
    """
    s = slot.strip()
    if s.lower().startswith("ring"):
        return "Ring"
    if s.lower().startswith("weapon_main") or s.lower() == "main_hand" or s.lower() == "main":
        return "Weapon_Main"
    if s.lower().startswith("weapon_off") or s.lower() in {"off_hand", "off", "offhand"}:
        return "Weapon_Off"
    if s.lower() == "weapon":
        return "Weapon_Main"
    # Treat any weapon-class item-type name (from the planner extractor) as
    # a weapon slot — same canonical key so weapon-config rules apply.
    weapon_type_names = (
        ONE_HANDED_WEAPONS | TWO_HANDED_WEAPONS | OFFHAND_TYPES
    )
    if s in weapon_type_names:
        return "Weapon_Main" if s not in OFFHAND_TYPES else "Weapon_Off"
    # Title-case the rest.
    return s[:1].upper() + s[1:]


def _types_for_slot(slot: str) -> set[str]:
    """Return the set of d4data ItemType names that are valid for this slot key."""
    key = _normalize_slot(slot)
    if key == "Helm":
        return {"Helm"}
    if key == "Chest":
        return {"Chest", "ChestArmor"}
    if key == "Gloves":
        return {"Gloves"}
    if key == "Pants":
        return {"Pants"}
    if key == "Boots":
        return {"Boots"}
    if key == "Amulet":
        return {"Amulet"}
    if key == "Ring":
        return {"Ring"}
    if key == "Weapon_Main":
        return ONE_HANDED_WEAPONS | TWO_HANDED_WEAPONS
    if key == "Weapon_Off":
        return ONE_HANDED_WEAPONS | OFFHAND_TYPES
    return set()
