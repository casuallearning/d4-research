"""Affix pass: d4data AffixDefinition files → AffixNode graph nodes.

Schema map: docs/effect-graph/schema-archaeology.md (Layer 2). Every value is
catalog-grounded to a d4data SNO id; anything the parser can't extract is
counted in the report, never silently dropped.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .d4data import (
    CLASS_INDEX,
    attribute_formula_entries,
    iter_affix_files,
)
from .model import AffixAttribute, AffixNode, AffixPassReport, ValueRange, ValueSpec

_TRIVIAL_FORMULAS = {None, "", "0"}


def _classes_from_array(arr: list[int] | None) -> tuple[str, ...]:
    """Allowed classes; empty tuple = no gate AT THE AFFIX LAYER.

    Caution: all-zero does NOT imply class-generic content — 172 of 204
    all-zero files are class-named (legendary_sorc_004, Gloves_Unique_Rogue_101,
    ...) with the real gate living on the attached power/item. Surfaced
    upstream as `unrestricted_at_affix_layer`; the power/item passes must
    re-derive the true gate.
    """
    if not arr or not any(arr):
        return ()
    return tuple(CLASS_INDEX[i] for i, v in enumerate(arr) if v and i < len(CLASS_INDEX))


def _value_spec(
    attr: dict[str, Any],
    formulas: dict[str, list[dict[str, Any]]],
    node_issues: list[str],
) -> ValueSpec:
    inline_raw = (attr.get("szAttributeFormula") or {}).get("value")
    inline = None if inline_raw in _TRIVIAL_FORMULAS else inline_raw
    gbid = (attr.get("gbidFormula") or {}).get("name")

    # gbid wins when it resolves: it carries the live item-power-segmented
    # roll, while a coexisting inline string is a flat designer default
    # (117 affixes have both; see PR #13 review).
    if gbid:
        ranges = []
        for r in formulas.get(gbid, []):
            vr = r.get("tValueRange") or {}
            ranges.append(
                ValueRange(
                    item_power_start=r.get("nItemPowerRangeStart", 0),
                    formula=(r.get("tFormula") or {}).get("value", ""),
                    lo=vr.get("rangeValue1"),
                    hi=vr.get("rangeValue2"),
                )
            )
        if ranges:
            if inline:
                node_issues.append("inline_and_gbid_both_present")
            return ValueSpec(
                kind="gbid", gbid=gbid, inline_formula=inline, ranges=tuple(ranges)
            )
        node_issues.append(f"gbid_formula_unresolved:{gbid}")
        if inline:
            return ValueSpec(kind="inline", inline_formula=inline, gbid=gbid)
        return ValueSpec(kind="none", gbid=gbid)

    if inline:
        return ValueSpec(kind="inline", inline_formula=inline)
    return ValueSpec(kind="none")


def parse_affix_file(
    path: Path, formulas: dict[str, list[dict[str, Any]]]
) -> AffixNode:
    raw = json.loads(path.read_text())
    issues: list[str] = []

    attributes: list[AffixAttribute] = []
    for entry in raw.get("ptItemAffixAttributes") or []:
        attr = entry.get("tAttribute") or {}
        spec = _value_spec(attr, formulas, issues)
        if spec.kind == "none":
            issues.append("attribute_without_value_source")
        if "eAttribute" not in attr:
            # present in all 6,127 files today; if the schema drops it the
            # 0 fallback would silently collide with a real id
            issues.append("attribute_missing_eAttribute")
        attributes.append(
            AffixAttribute(
                attr_id=attr.get("eAttribute", 0),
                attr_name=attr.get("__eAttribute_name__"),
                n_param=attr.get("nParam", -1),
                value=spec,
            )
        )
    if not attributes and not raw.get("snoPassivePower"):
        issues.append("no_attributes_and_no_passive_power")

    if not raw.get("fAllowedForPlayerClass") or not any(
        raw["fAllowedForPlayerClass"]
    ):
        issues.append("unrestricted_at_affix_layer")

    conditions = tuple(
        c.get("name", "?") for c in raw.get("arEnableCondition") or [] if c
    )
    family = (raw.get("gbidAffixFamily") or {}).get("name")
    passive = (raw.get("snoPassivePower") or {}).get("name")

    return AffixNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".aff.json"),
        attributes=attributes,
        classes=_classes_from_array(raw.get("fAllowedForPlayerClass")),
        item_labels=tuple(raw.get("arAllowedItemLabels") or []),
        is_tempered=bool(raw.get("bIsTemperedAffix")),
        affix_type_raw=raw.get("eAffixType"),
        magic_type_raw=raw.get("eMagicType"),
        conditions=conditions,
        passive_power=passive,
        family=family,
        item_power_min=raw.get("nItemPowerMin"),
        item_power_max=raw.get("nItemPowerMax"),
        static_values=tuple(raw.get("arStaticValues") or []),
        tags=tuple(
            name
            for t in raw.get("arAffixSkillTags") or []
            if (name := (t or {}).get("name")) is not None
        ),
        issues=issues,
    )


def build_affix_nodes(
    class_filter: str | None = None,
) -> tuple[list[AffixNode], AffixPassReport]:
    """Parse every affix file; optionally keep only one class + unrestricted.

    class_filter: a CLASS_INDEX name (e.g. "Barbarian"). Nodes with an empty
    classes tuple (unrestricted) always pass the filter.
    """
    formulas = attribute_formula_entries()
    report = AffixPassReport()
    nodes: list[AffixNode] = []

    for path in iter_affix_files():
        report.total_files += 1
        try:
            node = parse_affix_file(path, formulas)
        except (json.JSONDecodeError, OSError, AttributeError, TypeError, KeyError):
            # one structurally weird vendor file must not abort the other 6k
            report.parse_errors += 1
            continue
        if class_filter and node.classes and class_filter not in node.classes:
            report.filtered_out_by_class += 1
            continue
        report.parsed += 1
        for issue in node.issues:
            report.count_issue(issue.split(":", 1)[0])
        nodes.append(node)

    return nodes, report
