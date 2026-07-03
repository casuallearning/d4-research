"""Condition pass: d4data ConditionDefinition files → typed condition trees.

Conditions are the gates on conditional affixes ("while you have 4+ Overpower",
"set equipped") — schema-archaeology Layer 4. Only the leaf types the damage
graph needs are decoded (AttributeSubcondition with flValue thresholds,
GameVariableValueSubcondition with nValue); every other leaf is kept as an
OPAQUE entry with its type name so nothing vanishes silently.

Comparison ops are recorded raw. Evidence note for op 5: the Barb Talisman
2-charm tier is gated by `Set_Item_Count [op5] flValue=2` and activates AT two
charms, so op 5 reads >= (greater-or-equal), not strict greater [inferred,
gameplay-grounded].
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Union

from .d4data import META_DIR, _require

CONDITION_DIR = META_DIR / "Condition"

_LOGIC_TYPES = {
    "AllLogicSubcondition": "all",
    "AnyLogicSubcondition": "any",
}
_DECODED_LEAF_TYPES = {"AttributeSubcondition", "GameVariableValueSubcondition"}
# container fields on otherwise-opaque shapes whose subtrees must not vanish
# (PR #16 review: AtLeastLogic n-of-m, NotLogic.ptCondition, ConditionWrapper)
_CHILD_FIELDS = ("arConditions", "ptCondition", "ptInlineCondition")


@dataclass(frozen=True)
class ConditionLeaf:
    leaf_type: str
    negate: bool
    decoded: bool
    comparison_op: int | None = None
    attr_id: int | None = None
    attr_name: str | None = None
    threshold: float | None = None
    n_param: int | None = None
    variable: str | None = None  # designer variable (GBID group 45) name


@dataclass(frozen=True)
class ConditionLogic:
    op: str  # 'all' | 'any' | 'at_least' | 'not' | 'opaque:<type>'
    negate: bool
    children: tuple[Union["ConditionLogic", ConditionLeaf], ...]
    minimum: int | None = None  # AtLeastLogicSubcondition's n-of-m (nMinimum)


@dataclass
class ConditionNode:
    sno_id: int
    name: str
    roots: tuple[Union[ConditionLogic, ConditionLeaf], ...]

    def leaves(self) -> Iterator[ConditionLeaf]:
        def walk(c):
            if isinstance(c, ConditionLeaf):
                yield c
            else:
                for child in c.children:
                    yield from walk(child)

        for root in self.roots:
            yield from walk(root)


def _children(raw: dict) -> tuple[Union[ConditionLogic, ConditionLeaf], ...]:
    out = []
    for f in _CHILD_FIELDS:
        v = raw.get(f)
        if isinstance(v, dict):
            v = [v]
        for c in v or []:
            if isinstance(c, dict):
                out.append(_parse_subcondition(c))
    # ConditionWrapper nests one level deeper, inside a tCondition field
    tc = raw.get("tCondition")
    if isinstance(tc, dict):
        for c in tc.get("ptInlineCondition") or []:
            if isinstance(c, dict):
                out.append(_parse_subcondition(c))
    return tuple(out)


def _parse_subcondition(raw: dict) -> Union[ConditionLogic, ConditionLeaf]:
    ctype = raw.get("__type__", "?")
    negate = bool(raw.get("bNegate"))

    if ctype in _LOGIC_TYPES:
        return ConditionLogic(
            op=_LOGIC_TYPES[ctype],
            negate=negate,
            children=tuple(
                _parse_subcondition(c) for c in raw.get("arConditions") or []
            ),
        )

    if ctype == "AtLeastLogicSubcondition":
        return ConditionLogic(
            op="at_least",
            negate=negate,
            children=tuple(
                _parse_subcondition(c) for c in raw.get("arConditions") or []
            ),
            minimum=raw.get("nMinimum"),
        )

    if ctype == "NotLogicSubcondition":
        return ConditionLogic(op="not", negate=negate, children=_children(raw))

    if ctype == "AttributeSubcondition":
        return ConditionLeaf(
            leaf_type=ctype,
            negate=negate,
            decoded=True,
            comparison_op=raw.get("eComparisonOp"),
            attr_id=raw.get("eAttribute"),
            attr_name=raw.get("__eAttribute_name__"),
            threshold=raw.get("flValue"),
            n_param=raw.get("nParam"),
        )

    if ctype == "GameVariableValueSubcondition":
        var = (raw.get("gbidDesignerVariable") or {}).get("name")
        return ConditionLeaf(
            leaf_type=ctype,
            negate=negate,
            decoded=True,
            comparison_op=raw.get("eComparisonOp"),
            threshold=raw.get("nValue"),
            variable=var,
        )

    # opaque shape — but never drop a subtree it might carry (PR #16 review)
    children = _children(raw)
    if children:
        return ConditionLogic(op=f"opaque:{ctype}", negate=negate, children=children)
    return ConditionLeaf(leaf_type=ctype, negate=negate, decoded=False)


def parse_condition_file(path: Path) -> ConditionNode:
    raw = json.loads(path.read_text())
    return ConditionNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".cnd.json"),
        roots=tuple(
            _parse_subcondition(c) for c in raw.get("ptRootCondition") or [] if c
        ),
    )


def load_condition(name: str) -> ConditionNode | None:
    """Load one condition by its enable-condition name (as referenced from
    AffixNode.conditions). Returns None when the file doesn't exist — callers
    count that, not swallow it."""
    _require()
    path = CONDITION_DIR / f"{name}.cnd.json"
    if not path.exists():
        return None
    return parse_condition_file(path)


def set_item_thresholds(condition: ConditionNode) -> list[tuple[int | None, float]]:
    """(set nParam, required count) for every Set_Item_Count leaf.

    The comparison op observed is 5 on every Talisman set condition; the
    2-charm tier activates at flValue=2, so 5 reads >= [inferred]."""
    return [
        (leaf.n_param, leaf.threshold)
        for leaf in condition.leaves()
        if leaf.decoded and leaf.attr_name == "Set_Item_Count"
        and leaf.threshold is not None
    ]
