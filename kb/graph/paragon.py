"""Paragon pass: glyphs, glyph affixes, nodes, and board positions.

Shapes verified directly 2026-06-11 (the schema-archaeology Layer 3 paragon
claims were agent-read; several field names differed — e.g. .gaf carries
flStartingBonusScalar/flAddedBonusScalarPerLevel and arBonusAttributes, not
the 'base'/'perLevel'/'attributes' the agent reported):

- ParagonGlyphAffix (.gaf): per-level scaling bonus feeding NAMED attributes
  (arBonusAttributes[].__eAttribute_name__ — so kb.graph.buckets classifies
  glyph bonuses automatically; MultDmgPercentAll_Legendary feeds the op-7
  Multiplicative_Damage_Percent_All_From_Skills). Stat-conversions live in
  unk_e80c332 (source→destination AttributeSpecifier pairs). `unk_12a5abd`
  is the radius CANDIDATE (values {1,500,100}) — recorded raw, semantics
  open (schema-archaeology open question 4).
- ParagonGlyph (.gph): rarity, per-class usability (same CLASS_INDEX order),
  arAffixes → .gaf SNO refs.
- ParagonNode (.pgn): ptAttributes are the same AttributeSpecifier shape as
  affixes (reuses the affix value resolver); legendary nodes attach
  snoPassivePower instead.
- ParagonBoard (.pbd): nWidth=21, arEntries 441 node SNO refs (null = empty
  cell); position = (idx % nWidth, idx // nWidth) — now [data], was inferred.

Every type ships a placeholder named 'Axe Bad Data' — counted (issue
`placeholder_file_skipped`), never parsed; report invariant is
total_files == parsed + parse_errors + placeholders.

Known unparsed (recorded, not lost): glyph LEVEL CAP is implicit in
GameBalance/ParagonGlyphExperienceTable.gam.json (entry count), so per-level
scalars extrapolate unbounded until that's read; ParagonThreshold (.pth)
target files are not in the dump — gating structure is captured
(threshold_selectors), threshold VALUES are not.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .affixes import _classes_from_array, _value_spec
from .d4data import META_DIR, attribute_formula_entries, _require
from .model import AffixPassReport, ValueSpec

GLYPH_AFFIX_DIR = META_DIR / "ParagonGlyphAffix"
GLYPH_DIR = META_DIR / "ParagonGlyph"
NODE_DIR = META_DIR / "ParagonNode"
BOARD_DIR = META_DIR / "ParagonBoard"

_PLACEHOLDER = "Axe Bad Data"


@dataclass(frozen=True)
class StatConversion:
    source_attr: str | None
    dest_attr: str | None


@dataclass
class GlyphAffixNode:
    sno_id: int
    name: str
    bonus_op_raw: int | None  # eBonusOperation — semantics unverified
    start_scalar: float | None
    per_level_scalar: float | None
    bonus_attrs: list[tuple[int, str | None]]  # (eAttribute, name) → buckets
    conversions: list[StatConversion]
    bonus_passive_power: str | None  # snoBonusPassivePower — 159 power-style
    # glyph effects live here (PR #17 review defect 1)
    threshold_selectors: tuple[str, ...]  # arThresholdSelector → .pth SNOs
    budget_formula: str | None
    radius_candidate: int | None  # unk_12a5abd, raw — semantics OPEN
    required_rarity: int | None
    affected_node_rarity: int | None
    tags: tuple[str, ...]
    issues: list[str] = field(default_factory=list)


@dataclass
class GlyphNode:
    sno_id: int
    name: str
    rarity: int | None
    classes: tuple[str, ...]
    affix_names: tuple[str, ...]  # → GlyphAffixNode.name


@dataclass
class ParagonNodeDef:
    sno_id: int
    name: str
    rarity_raw: int | None
    attributes: list[tuple[int, str | None, ValueSpec]]
    bonus_attr_indices: tuple[int, ...]  # which attributes are THRESHOLD-GATED
    # bonuses (PR #17 review defect 2): rare nodes gate ptAttributes[i] for
    # i in ptBonusAttributeIndices behind arThresholdSelector stat checks —
    # scorers must not credit them unconditionally
    threshold_selectors: tuple[str, ...]  # .pth SNO names (files NOT in dump)
    has_socket: bool  # glyph socket node (one per board)
    is_gate: bool  # board gate node
    passive_power: str | None  # legendary nodes
    tags: tuple[str, ...]
    issues: list[str] = field(default_factory=list)


@dataclass
class BoardNode:
    sno_id: int
    name: str
    width: int
    positions: dict[tuple[int, int], str]  # (x, y) -> ParagonNode name


def _tags(raw: dict, key: str = "arSkillTags") -> tuple[str, ...]:
    return tuple(
        name
        for t in raw.get(key) or []
        if (name := (t or {}).get("name")) is not None
    )


def parse_glyph_affix(path: Path) -> GlyphAffixNode:
    raw = json.loads(path.read_text())
    issues: list[str] = []
    bonus_attrs = [
        (a.get("eAttribute", 0), a.get("__eAttribute_name__"))
        for a in raw.get("arBonusAttributes") or []
    ]
    conversions = [
        StatConversion(
            source_attr=(c.get("tSourceAttribute") or {}).get("__eAttribute_name__"),
            dest_attr=(c.get("tDestinationAttribute") or {}).get(
                "__eAttribute_name__"
            ),
        )
        for c in raw.get("unk_e80c332") or []
    ]
    bonus_power = (raw.get("snoBonusPassivePower") or {}).get("name")
    node_bonus = raw.get("eAffectedNodeRarity") is not None
    if not bonus_attrs and not conversions and not bonus_power and not node_bonus:
        issues.append("glyph_affix_without_effect")
    return GlyphAffixNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".gaf.json"),
        bonus_op_raw=raw.get("eBonusOperation"),
        start_scalar=raw.get("flStartingBonusScalar"),
        per_level_scalar=raw.get("flAddedBonusScalarPerLevel"),
        bonus_attrs=bonus_attrs,
        conversions=conversions,
        bonus_passive_power=bonus_power,
        threshold_selectors=tuple(
            name
            for t in raw.get("arThresholdSelector") or []
            if (name := (t or {}).get("name")) is not None
        ),
        budget_formula=(raw.get("gbidPowerBudgetFormula") or {}).get("name"),
        radius_candidate=raw.get("unk_12a5abd"),
        required_rarity=raw.get("eRequiredRarity"),
        affected_node_rarity=raw.get("eAffectedNodeRarity"),
        tags=_tags(raw, "arAffixSkillTags"),
        issues=issues,
    )


def parse_glyph(path: Path) -> GlyphNode:
    raw = json.loads(path.read_text())
    return GlyphNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".gph.json"),
        rarity=raw.get("eRarity"),
        classes=_classes_from_array(raw.get("fUsableByClass")),
        affix_names=tuple(
            name
            for a in raw.get("arAffixes") or []
            if (name := (a or {}).get("name")) is not None
        ),
    )


def parse_paragon_node(path: Path, formulas: dict) -> ParagonNodeDef:
    raw = json.loads(path.read_text())
    issues: list[str] = []
    attributes = []
    for attr in raw.get("ptAttributes") or []:
        spec = _value_spec(attr, formulas, issues)
        attributes.append(
            (attr.get("eAttribute", 0), attr.get("__eAttribute_name__"), spec)
        )
        flat = ((attr.get("szFlatAttribLevelFormula") or {}).get("value") or "").strip()
        if flat not in ("", "0"):
            issues.append("node_flat_level_formula_unhandled")
    passive = (raw.get("snoPassivePower") or {}).get("name")
    has_socket = bool(raw.get("bHasSocket"))
    is_gate = bool(raw.get("bIsGate"))
    if not attributes and not passive and not (has_socket or is_gate):
        issues.append("node_without_attributes_or_power")
    return ParagonNodeDef(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".pgn.json"),
        rarity_raw=raw.get("eRarityOverride"),
        attributes=attributes,
        bonus_attr_indices=tuple(raw.get("ptBonusAttributeIndices") or []),
        threshold_selectors=tuple(
            name
            for t in raw.get("arThresholdSelector") or []
            if (name := (t or {}).get("name")) is not None
        ),
        has_socket=has_socket,
        is_gate=is_gate,
        passive_power=passive,
        tags=_tags(raw),
        issues=issues,
    )


def parse_board(path: Path) -> BoardNode:
    raw = json.loads(path.read_text())
    width = raw.get("nWidth") or 0
    positions: dict[tuple[int, int], str] = {}
    for idx, entry in enumerate(raw.get("arEntries") or []):
        name = (entry or {}).get("name")
        if name and width:
            positions[(idx % width, idx // width)] = name
    return BoardNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".pbd.json"),
        width=width,
        positions=positions,
    )


def build_paragon_layer() -> tuple[
    dict[str, list], AffixPassReport
]:
    """Parse all four paragon types. Returns ({'glyph_affixes': [...],
    'glyphs': [...], 'nodes': [...], 'boards': [...]}, report)."""
    _require()
    formulas = attribute_formula_entries()
    report = AffixPassReport()
    out: dict[str, list] = {
        "glyph_affixes": [],
        "glyphs": [],
        "nodes": [],
        "boards": [],
    }

    jobs = (
        (GLYPH_AFFIX_DIR, "*.gaf.json", "glyph_affixes", parse_glyph_affix),
        (GLYPH_DIR, "*.gph.json", "glyphs", parse_glyph),
        (NODE_DIR, "*.pgn.json", "nodes", lambda p: parse_paragon_node(p, formulas)),
        (BOARD_DIR, "*.pbd.json", "boards", parse_board),
    )
    placeholders = 0
    for directory, pattern, key, parser in jobs:
        for path in sorted(directory.glob(pattern)):
            report.total_files += 1
            if path.name.startswith(_PLACEHOLDER):
                report.count_issue("placeholder_file_skipped")
                placeholders += 1
                continue
            try:
                node = parser(path)
            except (json.JSONDecodeError, OSError, AttributeError, TypeError, KeyError):
                report.parse_errors += 1
                continue
            report.parsed += 1
            for issue in getattr(node, "issues", []):
                report.count_issue(issue.split(":", 1)[0])
            out[key].append(node)

    return out, report
