"""Power pass: d4data PowerDefinition files → PowerNode graph nodes.

Schema map: docs/effect-graph/schema-archaeology.md (Layer 1). v0 extracts
payload/buff/resource formula STRINGS plus the local SF_N table; expand_sf()
textually resolves local references and surfaces everything external
(Table(), Mod.UpgradeN, PowerTag cross-refs) — numeric evaluation is a later
layer.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .d4data import iter_power_files
from .model import AffixPassReport, BuffSpec, PayloadSpec, PowerNode, ResourceCost

_SF_REF = re.compile(r"\bSF_(\d+)\b")
# externals, matched in order: quoted cross-file refs (PowerTag./Affix.),
# Mod.* flags, then any identifier — optionally #qualified (Resource_Cur#Fury)
# or called with args (AffixIsEquipped(...)). After full SF expansion every
# remaining identifier is by definition not locally resolvable.
_EXTERNAL = re.compile(
    r"(?:PowerTag|Affix)\.\w+\.\"[^\"]+\""
    r"|Mod\.\w+"
    r"|[A-Za-z_]\w*(?:#\w+)?\s*\(?"
)


def _formula(obj: dict | None) -> str | None:
    value = ((obj or {}).get("value") or "").strip()
    return value or None


def _tag_name(tag: dict | None) -> str | None:
    return ((tag or {}).get("gbidSkillTag") or {}).get("name")


def parse_power_file(path: Path) -> PowerNode:
    raw = json.loads(path.read_text())
    issues: list[str] = []

    # keep empties: "" (designer left blank) and a missing index are
    # different facts; expand_sf reports them as empty: vs unresolved:
    script_formulas: dict[int, str] = {}
    for idx, entry in enumerate(raw.get("ptScriptFormulas") or []):
        value = ((entry.get("tFormula") or {}).get("value"))
        if value is not None:
            script_formulas[idx] = value.strip()

    payloads: list[PayloadSpec] = []
    for pl in raw.get("arPayloads") or []:
        damage = _formula(((pl.get("tDamage") or {}).get("tHitpointScalar")))
        if damage is None:
            issues.append("payload_without_damage_formula")
        payloads.append(
            PayloadSpec(
                payload_id=pl.get("dwPayloadId", -1),
                damage_formula=damage,
                forced_damage_type=pl.get("eForcedDamageType", -1),
                # nested one level down (tBuffToApply); joins on BuffSpec.dw_id.
                # snoBuffFromPower (cross-power application) is always null in
                # Barb files — revisit if another class uses it.
                buff_ids_applied=tuple(
                    (b.get("tBuffToApply") or {}).get("dwBuffToUseDataID", -1)
                    for b in pl.get("arBuffsToApply") or []
                ),
            )
        )

    buffs: list[BuffSpec] = []
    for b in raw.get("arBuffs") or []:
        deals_dot = bool(b.get("bDealsDOT"))
        dot = _formula(((b.get("tDOT") or {}).get("tDamage") or {}).get("tHitpointScalar"))
        if deals_dot and dot is None:
            issues.append("dot_buff_without_damage_formula")
        buffs.append(
            BuffSpec(
                dw_id=b.get("dwID", -1),
                buff_id_raw=b.get("dwBuffId", -1),
                deals_dot=deals_dot,
                dot_formula=dot,
                duration_formula=_formula(b.get("tDuration")),
            )
        )

    resource_costs = [
        ResourceCost(
            type_raw=r.get("eType", -1),
            min_required=_formula(r.get("tMinRequired")),
            channel_cost=_formula(r.get("tChannellingCost")),
        )
        for r in raw.get("arResourceCosts") or []
    ]

    return PowerNode(
        sno_id=raw.get("__snoID__", -1),
        name=path.name.removesuffix(".pow.json"),
        primary_tag=_tag_name(raw.get("tPrimaryTag")),
        tags=tuple(
            name
            for t in raw.get("arSkillTags") or []
            if (name := _tag_name(t)) is not None
        ),
        damage_type=raw.get("eDamageType"),
        uses_weapon_expertise=bool(raw.get("bUsesWeaponExpertise")),
        overkill_stacked=bool(raw.get("bOverkillStacked")),
        class_scalar_raw=raw.get("eClassBaseDamageScalar"),
        payloads=payloads,
        script_formulas=script_formulas,
        buffs=buffs,
        resource_costs=resource_costs,
        linked_passives=tuple(
            name
            for p in raw.get("arLinkedPassivePowers") or []
            if (name := (p or {}).get("name")) is not None
        ),
        # clear-time axis raw fields (loop 2 #16 slice 2). tCooldownTime unblocks
        # burst(window, cooldown); ePowerTargetingType + tAttackRadius are the
        # declared-shape evidence power_shape.py reads. Kept RAW (unevaluated) —
        # this pass is extraction-only; a Mod-flag/SF cooldown resolves later.
        cooldown_formula=_formula(raw.get("tCooldownTime")),
        targeting_type=raw.get("ePowerTargetingType"),
        attack_radius_formula=_formula(raw.get("tAttackRadius")),
        issues=issues,
    )


def _collect_externals(expanded: str) -> list[str]:
    """Every dependency the expanded formula can't resolve locally.

    After full SF expansion, any remaining identifier is external: function
    calls (with or without args), bare attribute refs (incl. #qualified),
    Mod.* flags, quoted PowerTag./Affix. cross-refs, sLevel. Sentinels from
    expansion (UNRESOLVED_SF_N / EMPTY_SF_N) are reported as
    unresolved:/empty: entries.
    """
    externals: set[str] = set()
    for m in _EXTERNAL.finditer(expanded):
        token = m.group(0).strip()
        if token.startswith("UNRESOLVED_SF_"):
            externals.add(token.replace("UNRESOLVED_SF_", "unresolved:SF_"))
        elif token.startswith("EMPTY_SF_"):
            externals.add(token.replace("EMPTY_SF_", "empty:SF_"))
        elif token.endswith("("):
            externals.add(f"{token.rstrip(' (')}(…)")
        else:
            externals.add(token.strip())
    return sorted(externals)


def expand_sf(
    formula: str, script_formulas: dict[int, str], max_depth: int = 20
) -> tuple[str, list[str]]:
    """Textually expand local SF_N references; return (expanded, externals).

    Missing SF indices surface as unresolved:SF_N, designer-blank ones as
    empty:SF_N, cycles as max_depth_exceeded — never raises (no-silent-caps).
    """
    expanded = formula
    cycle = False
    for _ in range(max_depth):
        def sub(m: re.Match) -> str:
            idx = int(m.group(1))
            if idx not in script_formulas:
                return f"UNRESOLVED_SF_{idx}"
            if not script_formulas[idx]:
                return f"EMPTY_SF_{idx}"
            return f"({script_formulas[idx]})"

        new = _SF_REF.sub(sub, expanded)
        if new == expanded:
            break
        expanded = new
    else:
        cycle = True

    externals = _collect_externals(expanded)
    if cycle:
        externals = ["max_depth_exceeded"] + externals
    return expanded, externals


def build_power_nodes(
    prefix: str = "Barbarian_",
) -> tuple[list[PowerNode], AffixPassReport]:
    """Parse every power file matching the filename prefix."""
    report = AffixPassReport()
    nodes: list[PowerNode] = []

    for path in iter_power_files(prefix):
        report.total_files += 1
        try:
            node = parse_power_file(path)
        except (json.JSONDecodeError, OSError, AttributeError, TypeError, KeyError):
            report.parse_errors += 1
            continue
        report.parsed += 1
        for issue in node.issues:
            report.count_issue(issue.split(":", 1)[0])
        nodes.append(node)

    return nodes, report
