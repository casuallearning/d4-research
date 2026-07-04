"""Build decomposition: where a loadout's modeled damage comes from.

Issue #44: run REAL builds (meta guide artifacts, Phil's specs) through the
graph and emit — nucleus family, package multiplier from the build's actual
selection, the scoreable worn multipliers, and the UNMODELED REMAINDER named
per item. The remainder column is the point: every entry is a known model
gap attached to a build whose ladder performance is known, not silent error.

Input shape: the KB build-spec dict (artifacts table / kb/builds/specs/*):
items[] with item_id / aspect_id / tempers / gems; optional talisman_seal /
talisman_charms. Guide artifacts often carry empty affix/temper lists —
what the extractor didn't capture is REPORTED as not-extracted, never
guessed.

Value discipline (PR #45): worn-form raw rolls are display units and may
score; charm-form values only from the corroborated registry; per-resource
mults (e.g. 2%[x] per point of Fury) are listed with the resource pool
named as the missing input, never multiplied.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .assemble import build_effect_graph
from .build_profile import build_runs_path, derive_build_profile
from .descshapes import (
    rank_for_roll,
    resolve_formula,
    scan_affixes,
    scan_damage_mults,
    scan_escaped_x_mults,
)
from .evaluate import evaluate_roll
from .items import _item_record
from .magnitude import nucleus_magnitude
from .scope_resolve import resolve_scope
from .scorer import score_nuclei

# slots whose imprints get the [game-known] 2H doubling
_TWO_HANDED_SLOTS = {
    "TwoHandedMace", "TwoHandedSword", "TwoHandedAxe", "Polearm", "Bow",
    "Crossbow", "Staff", "TwoHanded", "Weapon_Alt_Main", "Weapon_Alt_Off",
}


@dataclass
class WornMult:
    source: str  # "item:slot affix"
    formula: str
    per_unit: str | None
    scoreable: bool
    note: str
    value: float | None = None  # resolved mult fraction (0.8 = x1.8); None
    # when unevaluable / per-resource / uncorroborated
    conditional: str | None = None  # condition text when uptime-gated


@dataclass
class DecompositionReport:
    build_name: str
    class_name: str
    nucleus_family: str | None
    family_votes: dict[str, int]
    selection: dict[str, int]
    package_multiplier: float | None
    stacks: float | None
    top_sources: list[tuple[str, str, float]]  # (affix, role, value)
    worn_mults: list[WornMult] = field(default_factory=list)
    remainder: list[str] = field(default_factory=list)  # named gaps
    assumptions: list[str] = field(default_factory=list)
    worn_product: float = 1.0  # unconditional flat worn mults, multiplied
    worn_product_conditional: float = 1.0  # incl. condition-gated [100% uptime]
    build_estimate: float | None = None  # nucleus x worn products [sim-says]
    set_mults: list[str] = field(default_factory=list)  # active set-tier
    # mult lines (value/scope/condition rendered)
    set_scenario: float = 1.0  # generic-scope set mults at full condition
    # uptime [flagged]; scoped ones listed only
    # Roadmap #2c: scoped worn mults the build actually runs (Gladiator-gated)
    # fold here, NOT into worn_product — kept SEPARATE so the pinned
    # package_multiplier x worn_product = build_estimate identity cannot move.
    # The product is an UPPER BOUND (assumes the scoped paths fully overlap the
    # build's damage); collapsing it into build_estimate needs a per-path damage
    # split + leaderboard validation (deferred).
    scoped_path_product: float = 1.0
    scoped_path_mults: list[str] = field(default_factory=list)  # folded (source) lines


def _affixes_of_item(item: dict) -> list[str]:
    """Affix names an item contributes: its aspect imprint, a unique's
    forced/inherent affixes (via the Item file), explicit affix lines."""
    out: list[str] = []
    if item.get("aspect_id"):
        out.append(item["aspect_id"])
    iid = item.get("item_id") or ""
    if iid and not iid.startswith("_aspect:"):
        _, affixes = _item_record(iid)
        out.extend(sorted(affixes))
    for line in item.get("affixes") or []:
        if isinstance(line, dict) and line.get("affix_id"):
            out.append(line["affix_id"])
    return out


class _F:  # tiny shim so resolve_formula can take an arbitrary formula
    def __init__(self, formula):
        self.formula = formula


def _worn_mult_value(graph, affix_name: str, dm, slot: str) -> float | None:
    """Resolved mult fraction for a FLAT worn x-mark mult. Worn-form raw
    rolls are display units [PR #45 rule]; aspect ranks via the catalog
    mapping; slot-aware imprint potency [game-known]: 2H ×2, Amulet ×1.5
    (PR #47 review — the amulet bonus was missing). Ramp shapes ('up to
    [F*k]') score the CEILING: sustained play sits there, same ceiling
    discipline as the nucleus stacks [flagged by caller]."""
    from .descshapes import _aspect_affix_names
    from kb import maxroll_catalog as mc

    affix = graph.affixes_by_name.get(affix_name)
    if affix is None:
        return None
    formula = resolve_formula(
        _F(dm.ramp_ceiling) if dm.ramp_ceiling else dm, affix
    )
    if formula is None:
        return None
    res = evaluate_roll(
        formula, roll="max", legendary_rank=rank_for_roll(affix_name, "max")
    )
    if res.value is None:
        return None
    value = res.value / 100.0
    is_codex_aspect = (
        affix_name in _aspect_affix_names()
        and (mc.affixes().get(affix_name) or {}).get("category") == 0
    )
    if is_codex_aspect:
        if slot in _TWO_HANDED_SLOTS:
            value *= 2.0
        elif slot == "Amulet":
            value *= 1.5
    return value


def _escaped_worn_value(esc) -> tuple[float, str]:
    """Scored mult FRACTION for a worn escaped-x mult + its value provenance.

    The value is taken from value_source — the d4data arStaticValues slot the
    baked designer constant was traced to (Cathan 200 -> static_index:1) — not
    the rendered desc number [PR #12b discipline (c)]: the escaped-x scan derived
    EscapedXMult.value from the desc, so here we CORROBORATE that number against
    the static slot it claims, and downgrade the provenance honestly when the
    d4data file is absent (a fixture without the affix's .aff.json). A ramp shape
    ('up to N%[x]') scores its sustained CEILING — the same ceiling discipline the
    bracket path's _worn_mult_value uses."""
    from .descshapes import _affix_static_values

    frac = esc.ramp_ceiling if esc.ramp_ceiling is not None else esc.value
    if esc.value_source.startswith("static_index:"):
        idx = int(esc.value_source.split(":", 1)[1])
        statics = _affix_static_values(esc.affix_name)
        if idx < len(statics):
            # arStaticValues stores the constant as a percent-int (Cathan 200) OR a
            # fraction (Malice 0.10) — accept either, mirroring _escaped_value_source.
            if (
                abs(statics[idx] - esc.value) < 1e-4
                or abs(statics[idx] / 100.0 - esc.value) < 1e-4
            ):
                return frac, esc.value_source
            # the slot IS present but its constant disagrees with the desc number:
            # corroboration was attempted and FAILED — keep the desc value, say so
            # honestly (never claim it was corroborated).
            return frac, (
                f"{esc.value_source} [static slot {idx}={statics[idx]:g} disagrees "
                f"with desc {esc.value:g} — desc value used, uncorroborated]"
            )
        # the static file is absent (a fixture without the affix's .aff.json) or the
        # index is past the loaded array — nothing to corroborate against, so the
        # desc value stands unconfirmed (NOT "desc-corroborated": no check succeeded).
        return frac, f"{esc.value_source} [static file absent — desc value used, uncorroborated]"
    return frac, "desc_literal [no static corroboration]"


def _escaped_cleartime_note(esc) -> str:
    """The cleartime producer's profile for a conditional/proc escaped-x shape,
    where derivable (design §a/§b) — attached to the conditional line so the
    consumer's condition tag carries the producer's uptime profile. Empty when the
    shape can't be profiled (a per-stack ramp driver raises there)."""
    try:
        from .cleartime import profile_from_desc_shape

        prof = profile_from_desc_shape(esc).profile
        if prof.kind == "conditional":
            # the producer's uptime is INFORMATIONAL — the conditional product folds
            # at the 1.0 ceiling (below), so flag it as not-applied to avoid reading
            # as a contradiction of the '100% uptime' fold note it sits beside.
            return (
                f" [cleartime: conditional(trigger={prof.trigger!r}, "
                f"uptime={prof.uptime:g}) — informational, not applied to the fold]"
            )
        return f" [cleartime: {prof.kind} — informational, not applied to the fold]"
    except Exception:
        return ""


def decompose_build(build: dict, name: str = "build") -> DecompositionReport:
    class_name = build.get("class") or "Barbarian"
    graph = build_effect_graph(class_name)
    ranked, _ = score_nuclei(graph)
    by_family = {c.family.token.lower(): c for c in ranked}
    comp_to_family: dict[str, str] = {}
    for cand in ranked:
        for comp in cand.components:
            comp_to_family.setdefault(comp.affix_name, cand.family.token.lower())

    report = DecompositionReport(
        build_name=name,
        class_name=class_name,
        nucleus_family=None,
        family_votes={},
        selection={},
        package_multiplier=None,
        stacks=None,
        top_sources=[],
    )

    cap_hits = scan_affixes()
    mults = scan_damage_mults()
    escaped = scan_escaped_x_mults()  # PR #12b: net-new named-[x] worn consumer
    # Roadmap #2c: the build's run-profile feeds the Gladiator-scope gate below.
    profile = derive_build_profile(graph, build)
    if profile.primary_missing:
        report.assumptions.append(
            f"{name}: build profile INCOMPLETE (no power file for "
            f"{', '.join(profile.missing)}) — scoped worn mults are listed, not "
            f"folded (the run-profile can't be trusted to gate a partial skill bar)"
        )
    worn_affixes: list[tuple[str, str]] = []  # (slot, affix)
    # PR #12b: worn escaped-x mults collected in the vote loop, folded post-nucleus
    escaped_worn: list[tuple[str, str, object]] = []  # (slot, affix, EscapedXMult)

    for item in build.get("items") or []:
        slot = item.get("slot") or "?"
        names = _affixes_of_item(item)
        if not names and not item.get("tempers"):
            report.remainder.append(
                f"{slot} ({item.get('item_id')}): nothing extracted by the "
                f"guide ingester (affix lines not captured) [not-extracted]"
            )
        for affix_name in names:
            worn_affixes.append((slot, affix_name))
        for temper in item.get("tempers") or []:
            tid = temper.get("affix_id") if isinstance(temper, dict) else None
            if tid:
                worn_affixes.append((slot, tid))
        if item.get("gems"):
            report.remainder.append(
                f"{slot}: {len(item['gems'])} gem/rune socket(s) "
                f"[gems + runewords unmodeled]"
            )

    _set_resource_bonus = [0.0]  # Maximum-resource raises from active set tiers
    set_counts: dict[str, int] = {}
    for charm in build.get("talisman_charms") or []:
        cid = charm if isinstance(charm, str) else charm.get("affix_id")
        if not cid:
            continue
        if cid.startswith("Talisman_Charm_Set_"):
            # set charms carry no forced affixes; their effect is the SET
            # TIER bonuses (talisman.py) — fabricating Talisman_Charm_Affix_
            # names lost Sescheron's 600%[x] Colossal (PR #46 review)
            set_key = cid.removeprefix("Talisman_Charm_Set_").rsplit("_", 1)[0]
            set_counts[set_key] = set_counts.get(set_key, 0) + 1
            continue
        worn_affixes.append((
            "Talisman",
            f"Talisman_Charm_Affix_{cid.removeprefix('Talisman_Charm_Unique_').removeprefix('Talisman_Charm_Affix_')}"
            if cid.startswith("Talisman_Charm_") else cid,
        ))
    if set_counts:
        for set_key, count in set_counts.items():
            from kb import maxroll_catalog as mc
            from .descshapes import scan_set_tier_mults
            from .setbonus import load_set_bonus_gates, required_pieces

            tier_mults = scan_set_tier_mults()
            regular_mults = mults  # bracket-form mults (Small-set template rolls)
            entry = (mc.item_sets() or {}).get(f"Talisman_{set_key}")
            display = (entry or {}).get("name", set_key)
            # Piece gates are primary-sourced from SetItemBonus group 109
            # (Pipeline loop #1): required_pieces() DRIVES the piece check and
            # the catalog is demoted to display-name + fallback. When the
            # catalog lacks a set (drift, or a patch-day cold-start before the
            # itemSets sync — the `entry is None` path), the set is still gated
            # from the loader instead of being skipped uncosted.
            if entry is not None:
                set_bonuses = [
                    (b.get("affix"), b.get("required"))
                    for b in entry.get("bonuses") or []
                ]
            else:
                set_bonuses = sorted(
                    (g.affix_name, g.required)
                    for g in load_set_bonus_gates()
                    if g.set_name == f"Talisman_{set_key}" and g.affix_name
                )
                if not set_bonuses:
                    report.remainder.append(
                        f"Talisman: {count}x {set_key} charms — set in neither "
                        f"the catalog's itemSets nor SetItemBonus group 109 [named]"
                    )
                    continue
            generic_values: list[tuple[float, bool, str | None]] = []
            for power, catalog_required in set_bonuses:
                if not power:
                    continue
                # primary-source gate drives the check; the catalog value is a
                # fallback only where group 109 is silent (Pipeline loop #1)
                required = required_pieces(power) or catalog_required
                if required is None:
                    continue
                if count < required:
                    report.remainder.append(
                        f"Talisman: {display} {required}pc "
                        f"NOT active ({count}/{required} charms)"
                    )
                    continue
                tm = tier_mults.get(power)
                if tm is None and power in regular_mults:
                    dm = regular_mults[power]
                    report.set_mults.append(
                        f"Talisman: {display} {required}pc "
                        f"ACTIVE: bracket-form mult `{dm.formula}`"
                        + (f", scoped to {dm.scope}" if dm.scope else "")
                        + " — template roll, LISTED (units per PR #45 rule)"
                    )
                    continue
                if tm is None:
                    # active non-mult tiers can still carry MAX-RESOURCE
                    # raises that feed per-resource mult pools (Sescheron
                    # t3: 'Your Maximum Fury is increased by 50')
                    from .descshapes import strip_markup as _sm
                    from kb import maxroll_catalog as _mc

                    d = _sm((_mc.affixes().get(power) or {}).get("desc"))
                    rm = re.search(
                        r"Maximum (Fury|Energy|Mana|Essence|Spirit|Vigor)"
                        r"(?:\s+is)?\s+increased by (\d+)", d or "", re.I
                    )
                    if rm:
                        report.assumptions.append(
                            f"{set_key} {required}pc: +{rm.group(2)} Maximum "
                            f"{rm.group(1)} [maxroll-desc] — feeds resource pool"
                        )
                        _set_resource_bonus[0] += float(rm.group(2))
                    report.remainder.append(
                        f"Talisman: {display} {required}pc "
                        f"active — no scanned damage mult (scanner scope: "
                        f"escaped + bracket x-marks) [named]"
                    )
                    continue
                attrs = []
                if tm.scope:
                    attrs.append(f"scoped to {tm.scope}")
                if tm.per_stack:
                    attrs.append("PER-STACK (pool unmodeled)")
                if tm.proc:
                    attrs.append("'When...' proc-gated (uptime unmodeled)")
                if tm.condition:
                    attrs.append(f"while {tm.condition}")
                line = (
                    f"Talisman: {display} {required}pc "
                    f"ACTIVE: x{1 + tm.value:.2f}"
                    + (" REPLACES lower tier" if tm.replaces else "")
                    + (f" ({'; '.join(attrs)})" if attrs else "")
                    + " [maxroll-desc escaped x-mark]"
                )
                from .descshapes import strip_markup as _sm2
                from kb import maxroll_catalog as _mc2

                d2 = _sm2((_mc2.affixes().get(power) or {}).get("desc"))
                rm2 = re.search(
                    r"Maximum (Fury|Energy|Mana|Essence|Spirit|Vigor)"
                    r"(?:\s+is)?\s+increased by (\d+)", d2 or "", re.I
                )
                if rm2:
                    report.assumptions.append(
                        f"{set_key} {required}pc: +{rm2.group(2)} Maximum "
                        f"{rm2.group(1)} [maxroll-desc] — feeds resource pool"
                    )
                    _set_resource_bonus[0] += float(rm2.group(2))
                report.set_mults.append(line)
                # CONSERVATIVE: only positively-generic, non-per-stack,
                # non-proc mults enter the scenario (PR #48 review — the
                # first draft inverted the scope discipline on ~16/51)
                if tm.scope is None and not tm.per_stack and not tm.proc:
                    generic_values.append((tm.value, tm.replaces, tm.condition))
            if generic_values:
                repl = [v for v, r, _ in generic_values if r]
                base = [v for v, r, _ in generic_values if not r]
                factor = 1.0
                if repl:
                    factor *= 1 + max(repl)
                    for v in base:
                        report.assumptions.append(
                            f"{set_key}: lower-tier x{1+v:.2f} superseded by "
                            f"the 'damage to' tier [desc semantics]"
                        )
                else:
                    for v in base:
                        factor *= 1 + v
                report.set_scenario *= factor
                conds = {c for _, _, c in generic_values if c}
                report.assumptions.append(
                    f"{set_key} set scenario x{factor:.2f}"
                    + (f" gated on: {', '.join(sorted(conds))} [assumed 100% "
                       f"uptime; uptime is build-dependent]" if conds else "")
                )

    for seal in build.get("talisman_seal") or []:
        sid = seal.get("affix_id") if isinstance(seal, dict) else seal
        if sid:
            worn_affixes.append(("Seal", sid))

    # family vote + selection assembly. Dedupe (slot, affix): a unique's
    # main affix arrives via BOTH the item record and explicit affix lines.
    seen: set[tuple[str, str]] = set()
    deduped: list[tuple[str, str]] = []
    for pair in worn_affixes:
        if pair not in seen:
            seen.add(pair)
            deduped.append(pair)
    worn_affixes = deduped
    selection: dict[str, int] = {}
    voted_slot: dict[str, str] = {}
    for slot, affix_name in worn_affixes:
        fam = comp_to_family.get(affix_name)
        if fam is None:
            hit = cap_hits.get(affix_name)
            dm = mults.get(affix_name)
            if hit and not hit.over_cap:
                fam = hit.family
            elif dm and dm.per_stack_family:
                fam = dm.per_stack_family
        if fam:
            report.family_votes[fam] = report.family_votes.get(fam, 0) + 1
            selection[affix_name] = selection.get(affix_name, 0) + 1
            voted_slot[affix_name] = slot
            continue
        dm = mults.get(affix_name)
        if dm is not None:
            scoreable = dm.per_unit is None
            note = (
                "flat x-mark mult, worn-form raw scoreable"
                if scoreable
                else f"per {dm.per_unit} — resource/condition pool unmodeled; listed"
            )
            report.worn_mults.append(
                WornMult(f"{slot}: {affix_name}", dm.formula, dm.per_unit, scoreable, note)
            )
            continue
        esc = escaped.get(affix_name)
        if esc is not None and esc.source_class != "set_power":
            # PR #12b: a net-new escaped-x worn mult (seal / charm-mirror / aspect /
            # unique / generic — the named-[x] baked constants the bracket detector
            # is blind to). Collected here, folded post-nucleus with the same
            # discipline the bracket worn path uses. DEDUP: source_class set_power
            # is the set-tier path's authority (the 52-overlap; discipline (d)), and
            # an affix ALSO in scan_damage_mults was already consumed by the `dm is
            # not None` branch above — so reaching here means escaped-x is its ONLY
            # shape (structural dedup, no double-count with the bracket path).
            escaped_worn.append((slot, affix_name, esc))
            continue
        report.remainder.append(
            f"{slot}: {affix_name} [no graph component, no desc shape — "
            f"stat line / defensive / unmodeled mechanic]"
        )

    # nucleus = the voted family whose evaluated package is LARGEST (a
    # 1-1-1 vote tie must not resolve by dict order)
    best = None
    for fam in report.family_votes:
        cand = by_family.get(fam)
        fam_selection = {
            a: n for a, n in selection.items()
            if comp_to_family.get(a) == fam
            or (cap_hits.get(a) and not cap_hits[a].over_cap and cap_hits[a].family == fam)
            or (mults.get(a) and mults[a].per_stack_family == fam)
        }
        if not (cand and fam_selection):
            continue
        m = nucleus_magnitude(cand, fam_selection)
        if best is None or m.package_multiplier > best[2].package_multiplier:
            best = (fam, fam_selection, m)
    if best is not None and best[2].package_multiplier > 1.0:
        fam, fam_selection, m = best
        report.nucleus_family = fam
        report.selection = fam_selection
        report.package_multiplier = m.package_multiplier
        report.stacks = m.stacks
        report.top_sources = sorted(
            ((c.affix_name, c.role, c.value) for c in m.components),
            key=lambda x: -abs(x[2]),
        )[:5]
        # APPEND — set-tier assumptions were recorded earlier; assignment
        # silently dropped them
        report.assumptions = report.assumptions + list(m.assumptions)
        for r in m.rejected:
            name = r.split(":", 1)[0]
            dm = mults.get(name)
            if dm is not None:
                report.worn_mults.append(
                    WornMult(
                        f"{voted_slot.get(name, '?')}: {name}",
                        dm.formula,
                        dm.per_unit,
                        dm.per_unit is None,
                        "x-mark mult detected; nucleus-path rejected "
                        f"({'per ' + dm.per_unit if dm.per_unit else 'flat'}"
                        f"{'; while ' + dm.condition if dm.condition else ''})",
                    )
                )
            else:
                report.remainder.append(f"nucleus-rejected: {r}")
    # CONSERVATION (PR #46 review KILL): voted affixes outside the winning
    # family's selection must not vanish — route to worn_mults or remainder
    final_selection = set(report.selection)
    for affix_name, slot in voted_slot.items():
        if affix_name in final_selection:
            continue
        dm = mults.get(affix_name)
        if dm is not None:
            report.worn_mults.append(
                WornMult(
                    f"{slot}: {affix_name}",
                    dm.formula,
                    dm.per_unit,
                    dm.per_unit is None,
                    "voted a non-winning family; x-mark mult "
                    f"({'per ' + dm.per_unit if dm.per_unit else 'flat'})",
                )
            )
        else:
            report.remainder.append(
                f"{slot}: {affix_name} [voted family "
                f"'{comp_to_family.get(affix_name)}' — outside the winning "
                f"nucleus; unmodeled here]"
            )

    # resource pool derivation for per-resource mults (issue #42, the
    # per-Fury hypothesis): flat Resource_Max affix values [data] + Selig
    # doubling [maxroll-desc] + class base [game-known]
    from .defense import resource_pool, is_resource_doubler

    selig_worn = any(
        is_resource_doubler(it.get("item_id") or "")
        for it in build.get("items") or []
    )
    max_bonus = 0.0
    pool_conflicts: list[str] = []
    for it in build.get("items") or []:
        for a in it.get("affixes") or []:
            aid = a.get("affix_id") or a.get("id") or ""
            if "Resource_Max" in aid:
                vals = a.get("values") or []
                if vals:
                    max_bonus += float(vals[0])
                    # spec rolls sometimes exceed what the affix formula can
                    # produce (PR #51 review: Grandfather rolls [29]/[20]
                    # across Phil's two specs while the d4data formula is a
                    # flat 10 — masterwork-or-stale, unexplained). Flag, don't
                    # silently trust the spec value.
                    if "Grandfather" in aid and float(vals[0]) > 10:
                        pool_conflicts.append(
                            f"{aid}={vals[0]} but d4data formula = flat 10 "
                            f"[spec-vs-data conflict, unexplained]"
                        )
    pool, pool_notes = resource_pool(
        build.get("class") or "",
        max_bonus + _set_resource_bonus[0],
        selig=selig_worn,
    )
    if _set_resource_bonus[0]:
        pool_notes.append(f"+{_set_resource_bonus[0]:g} from active set tiers [maxroll-desc]")
    pool_notes.extend(pool_conflicts)
    # max resource also moves with talents/paragon (Barbarian_Talent_05:
    # +5xsLevel Max Fury) — NOT modeled here; pools are gear-only floors.
    if pool is not None:
        pool_notes.append("gear-only; talent/paragon Max-resource raises unmodeled")

    # worn-mult PRODUCT: flat worn-form mults multiply (raws are display
    # units); condition-gated ones enter the conditional product with the
    # 100%-uptime flag; per-stack-nonfamily stays listed; PER-RESOURCE
    # mults score at the DERIVED POOL when derivable (full-pool ceiling,
    # uptime flagged) — the rolled value is per point [worn-form raw].
    # ONLY "per point of <resource>" pricing × pool — NOT throughput
    # ("per Energy Consumed"), snapshot ("per Mana you had when Summoned"),
    # or per-type ("per Spirit type") mults (PR #51 review: the broad
    # resource-name match would wrongly price all three at full pool).
    _per_point = re.compile(
        r"point of (Fury|Energy|Mana|Essence|Spirit|Vigor)", re.I
    )
    for wm in report.worn_mults:
        if wm.per_unit is not None:
            if pool is not None and _per_point.search(wm.per_unit):
                affix_name = wm.source.split(": ", 1)[-1]
                affix = graph.affixes_by_name.get(affix_name)
                dm2 = mults.get(affix_name)
                # charm forms only when their raw equals the worn twin's
                # (the Banished lesson: charm units can differ)
                if affix_name.startswith("Talisman_Charm_Affix_"):
                    from kb import maxroll_catalog as _mc3

                    twin = affix_name.removeprefix("Talisman_Charm_Affix_")
                    a1 = (_mc3.affixes().get(affix_name) or {}).get("attributes")
                    a2 = (_mc3.affixes().get(twin) or {}).get("attributes")
                    if not (a1 and a2 and a1[0].get("value") == a2[0].get("value")):
                        wm.note += "; charm-form units unverified vs worn twin — listed"
                        continue
                if affix is not None and dm2 is not None:
                    f = resolve_formula(dm2, affix)
                    if f:
                        res = evaluate_roll(f, roll="max", legendary_rank=rank_for_roll(affix_name, "max"))
                        if res.value is not None:
                            # MAX-roll coefficient (ceiling) × ACTUAL gear pool
                            # — a deliberate ceiling, not the spec's rolled
                            # coefficient (PR #51 review: the whole per-resource
                            # number is the full-pool ceiling anyway; using the
                            # rolled coeff would shave ~1% and mix regimes).
                            per_point = res.value / 100.0  # display % -> fraction
                            value = per_point * pool
                            wm.value = value
                            wm.conditional = f"at FULL pool ({pool:g})"
                            wm.note += f"; per-resource: max-roll coeff x actual pool {pool:g} [{'; '.join(pool_notes)}] — CEILING, current-resource uptime flagged"
                            report.worn_product_conditional *= 1 + value
                            report.assumptions.append(
                                f"{affix_name}: x{1+value:.2f} at FULL {wm.per_unit} "
                                f"pool {pool:g} [derived; uptime build-dependent — "
                                f"drains/spenders starve it]"
                            )
            continue  # per-resource/per-unit: never in the UNCONDITIONAL product
        affix_name = wm.source.split(": ", 1)[-1]
        slot = wm.source.split(":", 1)[0]
        dm = mults.get(affix_name)
        if dm is None:
            continue
        if dm.scope is not None:
            # Roadmap #2c: a SCOPED mult applies only to the damage PATH it names.
            # Resolve the scope, then split: fold ONLY a path the build actually
            # runs (the Gladiator gate), into the SEPARATE scoped_path_product —
            # never the global worn_product. Everything else stays listed.
            st = resolve_scope(dm.scope, class_name)
            if st.category in ("bucket", "unresolvable") or st.intersect is not None:
                # bucket-scoped (Critical Strike/Vulnerable/Overpower) double-counts
                # the nucleus — it already owns those additive buckets (incl. the
                # Banished Lord charm); global/None is 'global_unverified'
                # (list-don't-fold); unresolvable lists by discipline. A two-axis
                # COMPOUND ('Pyromancy Critical Strike' = skill_tag Skill_Fire
                # INTERSECT crit) carries a bucket axis in st.intersect — its crit
                # half double-counts the nucleus, so it lists too (the category is
                # skill_tag/specific_skill but the intersect makes it bucket-scoped).
                wm.note += (
                    f"; SCOPED to '{dm.scope}' ({st.reason}) — listed, not "
                    f"multiplied (nucleus owns this bucket / unresolvable)"
                )
                continue
            if affix_name in report.selection:
                # the nucleus already priced this affix into package_multiplier —
                # folding its scoped mult again double-counts (structural guard,
                # keyed on selection membership not the loadout du jour).
                wm.note += (
                    f"; SCOPED to '{dm.scope}' — already priced by the nucleus "
                    f"(in selection), not double-folded"
                )
                continue
            if profile.primary_missing:
                wm.note += (
                    f"; SCOPED to '{dm.scope}' -> {st.category} {list(st.target)} "
                    f"— reprice DEFERRED (build profile incomplete)"
                )
                continue
            if not build_runs_path(st, profile):
                # the Gladiator gate: this build does not run that skill/tag/element
                # (e.g. Cremator's Fire mult on a physical Whirlwind Barb)
                wm.note += (
                    f"; SCOPED to '{dm.scope}' -> {st.category} {list(st.target)} "
                    f"— build does not run this path, listed not folded"
                )
                continue
            value = _worn_mult_value(graph, affix_name, dm, slot)
            if value is None:
                wm.note += (
                    f"; SCOPED to '{dm.scope}' — gate passed but value "
                    f"unevaluable, listed"
                )
                continue
            wm.value = value
            wm.conditional = dm.condition
            wm.note += (
                f"; SCOPED to '{dm.scope}' -> {st.category} {list(st.target)} "
                f"— build RUNS this path, folded to scoped-path product "
                f"(separate from build_estimate)"
            )
            report.scoped_path_product *= 1 + value
            report.scoped_path_mults.append(wm.source)
            continue
        value = _worn_mult_value(graph, affix_name, dm, slot)
        if value is None:
            continue
        wm.value = value
        wm.conditional = dm.condition
        if dm.ramp_ceiling:
            report.assumptions.append(
                f"{affix_name}: ramp shape scored at its CEILING "
                f"(sustained play assumed) [flagged]"
            )
        if dm.condition:
            report.worn_product_conditional *= 1 + value
            report.assumptions.append(
                f"{affix_name}: x{1 + value:.2f} gated on '{dm.condition}' "
                f"[assumed 100% uptime in the conditional product]"
            )
        else:
            report.worn_product *= 1 + value

    # -- worn escaped-x mults (PR #12b): the net-new named-[x] baked constants on
    # equipped seals / charm-mirrors / aspects / uniques / generics — the shapes
    # scan_set_tier_mults consumes for its 52 set powers, now folded for the 38
    # non-set-power ones the worn loop was blind to. SAME fold discipline as the
    # bracket path above: a global flat mult -> the unconditional product; a
    # gameplay-condition / proc / enemy-amp gate -> the CONDITIONAL product (never
    # the unconditional one); a scope -> the Gladiator gate's scoped-path product
    # or listed; a per-resource / per-stack driver -> listed (pool unmodeled). The
    # value is value_source-traced (never the desc number); imprint 2H/amulet
    # doubling is NOT applied (unverified for baked escaped-x constants — deferred).
    for slot, affix_name, esc in escaped_worn:
        value, vprov = _escaped_worn_value(esc)
        wm = WornMult(
            f"{slot}: {affix_name}",
            f"escaped-x {esc.value * 100:g}%[x]"
            + (f" (up to {esc.ramp_ceiling * 100:g}%[x])" if esc.ramp_ceiling else ""),
            esc.per_unit,
            False,
            f"escaped-x mult [{esc.source_class}; value {vprov}]",
        )
        report.worn_mults.append(wm)
        if affix_name in report.selection:
            wm.note += "; already priced by the nucleus (in selection), not double-folded"
            continue
        if esc.per_unit is not None:
            # per-resource / per-point ramp: the pool is unmodeled (the bracket
            # per-unit discipline) — listed, never multiplied.
            wm.note += f"; per {esc.per_unit} — resource/stack pool unmodeled, listed"
            continue
        if esc.scope is not None:
            st = resolve_scope(esc.scope, class_name)
            if st.category in ("bucket", "unresolvable") or st.intersect is not None:
                # bucket-scoped double-counts the nucleus's own additive bucket;
                # unresolvable / compound-bucket lists by discipline (mirrors the
                # bracket scoped path).
                wm.note += (
                    f"; SCOPED to '{esc.scope}' ({st.reason}) — listed, not "
                    f"multiplied (nucleus owns this bucket / unresolvable)"
                )
                continue
            if profile.primary_missing:
                wm.note += (
                    f"; SCOPED to '{esc.scope}' -> {st.category} {list(st.target)} "
                    f"— reprice DEFERRED (build profile incomplete)"
                )
                continue
            if not build_runs_path(st, profile):
                wm.note += (
                    f"; SCOPED to '{esc.scope}' -> {st.category} {list(st.target)} "
                    f"— build does not run this path, listed not folded"
                )
                continue
            wm.value = value
            wm.scoreable = True
            wm.conditional = esc.condition
            wm.note += (
                f"; SCOPED to '{esc.scope}' -> {st.category} {list(st.target)} "
                f"— build RUNS this path, folded to scoped-path product (separate "
                f"from build_estimate)"
            )
            report.scoped_path_product *= 1 + value
            report.scoped_path_mults.append(wm.source)
            continue
        # gameplay condition / proc / enemy-amplification -> a CONDITIONAL term: its
        # realized uptime is a build-dependent INPUT, never folded into the
        # unconditional product (mirrors the bracket dm.condition path). enemy-amp
        # requires the enemy to be in the amp state, so it is conditional too.
        gate = None
        if esc.condition:
            gate = esc.condition
        elif esc.proc:
            gate = "proc"
        elif esc.enemy_amp:
            gate = "enemy in amp state"
        if gate is not None:
            wm.value = value
            wm.scoreable = True
            wm.conditional = gate
            ct = _escaped_cleartime_note(esc) if (esc.condition or esc.proc) else ""
            wm.note += (
                f"; CONDITIONAL on '{gate}' [folded at the 1.0 uptime CEILING in "
                f"the conditional product; realized uptime is a build INPUT]{ct}"
            )
            report.worn_product_conditional *= 1 + value
            report.assumptions.append(
                f"{affix_name}: x{1 + value:.2f} gated on '{gate}' [escaped-x; "
                f"assumed 100% uptime in the conditional product]"
            )
            continue
        # global flat baked-constant mult -> the unconditional product (a global
        # named-[x] that holds). ramp ceilings scored at the ceiling, flagged.
        wm.value = value
        wm.scoreable = True
        if esc.ramp_ceiling is not None:
            report.assumptions.append(
                f"{affix_name}: escaped-x ramp scored at its CEILING x{1 + value:.2f} "
                f"(sustained play assumed) [flagged]"
            )
        report.worn_product *= 1 + value

    report.worn_product_conditional *= report.worn_product
    if report.package_multiplier is not None:
        report.build_estimate = report.package_multiplier * report.worn_product
        report.assumptions.append(
            "build_estimate = nucleus package x UNCONDITIONAL worn product "
            "[sim-says; set tiers/paragon/skills/stats still outside]"
        )

    for key, label in (
        ("skills", "skill bar / payload-per-cast"),
        ("paragon_boards", "paragon boards"),
        ("glyphs", "glyphs"),
    ):
        val = build.get(key)
        n = len(val) if val else 0
        report.remainder.append(
            f"{label}: {n} entries [outside the model — census gaps #2/#5]"
            if n
            else f"{label}: not extracted/empty [outside the model]"
        )
    return report


def render_decomposition(report: DecompositionReport) -> str:
    lines = [
        f"## {report.build_name} ({report.class_name})",
        "",
        f"- nucleus family: **{report.nucleus_family or 'none detected'}** "
        f"(votes: {report.family_votes})",
    ]
    if report.package_multiplier is not None:
        lines.append(
            f"- nucleus package: **×{report.package_multiplier:.1f}** at "
            f"{report.stacks:g} stacks [sim-says]"
        )
        lines.append("- top sources:")
        for affix, role, value in report.top_sources:
            lines.append(f"  - `{affix}` ({role}) {value:+.2f}")
    if report.worn_mults:
        lines.append("- worn x-mark mults outside the nucleus:")
        for wm in report.worn_mults:
            v = f" = x{1 + wm.value:.2f}" if wm.value is not None else ""
            c = f" [while {wm.conditional}]" if wm.conditional else ""
            lines.append(f"  - {wm.source} — `{wm.formula}`{v}{c} ({wm.note})")
        lines.append(
            f"- worn product: x{report.worn_product:.2f} unconditional; "
            f"x{report.worn_product_conditional:.2f} with condition-gated "
            f"[100% uptime assumed]"
        )
    if report.build_estimate is not None:
        lines.append(
            f"- **build estimate: x{report.build_estimate:.1f}** (nucleus x "
            f"unconditional worn product) [sim-says; named remainder excluded]"
        )
    if report.scoped_path_mults:
        lines.append(
            f"- scoped-path mults the build RUNS (Gladiator-gated): "
            f"x{report.scoped_path_product:.2f} — SEPARATE from build estimate "
            f"[upper bound, assumes full path overlap; folding into the estimate "
            f"needs a per-path damage split + leaderboard validation]:"
        )
        for s in report.scoped_path_mults:
            lines.append(f"  - {s}")
    if report.set_mults:
        lines.append("- active set-tier mults:")
        for s in report.set_mults:
            lines.append(f"  - {s}")
        if report.set_scenario != 1.0:
            lines.append(
                f"- set scenario: x{report.set_scenario:.2f} (generic-scope "
                f"tiers at full condition uptime [flagged]) — estimate x "
                f"set scenario = x{(report.build_estimate or 1) * report.set_scenario:.0f}"
            )
    lines.append("- **unmodeled remainder** (named, never silent):")
    for r in report.remainder:
        lines.append(f"  - {r}")
    lines.append("")
    return "\n".join(lines)
