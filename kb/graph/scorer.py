"""Nucleus scorer v1: structural super-linearity over the effect graph.

A *nucleus* is a stack family whose mechanics multiply each other:
cap raisers (more stacks) × per-stack/stack-scaled payoffs (each stack worth
more) — super-linear by construction. Engine candidates (mechanics that can
generate the stacks) are ANNOTATED but not scored: PR #19 review measured
~96% base-rate buff-carrying among granting affixes, so engine presence
barely discriminates until sustain-rate modeling exists.

v1 exists because v0's gate was vacuous (PR #19 review): its detectors could
express exactly one nucleus game-wide. v1 generalizes both axes:

  families — Keyword_<token> tags [data] ∪ MaxStacks owners resolved via
             nParam → SNO (ANY power, not just <Family>_Power named) with the
             family token derived by majority vote over the cap-raiser affix
             names (Max<Token> / Max_?imum<Token> / <Token>Stacks patterns)
             [name-inferred, vote recorded]
  payoffs  — attrs containing the family token that land in a damage bucket
             [data], OR carry 'Damage' in an unknown-bucket custom attr name
             [name-inferred] (the Resolve payoffs are custom attrs absent
             from attributes.json — bucket-only detection can't see them)

THE v1 GATE: Spiritborn's Resolve family — 15 cap raisers, payoffs under
non-Per_Stack vocabulary, invisible to every v0 axis — must emerge as a
complete (caps+payoffs) nucleus from structure alone, with no Resolve-related
name in this module (enforced by the source-purity test).

HONEST LIMITS of the passing gate (PR #20 review):
- 'complete' here = caps ∧ payoffs; v0's definition also required an engine.
  The hidden family has ZERO engine annotation — no Keyword tag for it exists,
  so the engine axis is structurally blind to it even on its home class. By
  the Banished-Lord rule (ceiling without engine ≠ build), completeness is a
  structural signal, not a build claim.
- Its detected payoffs are on-spend/conditional, not per-stack — raising the
  cap does not mechanically multiply them; super-linearity for this family is
  interpretation, not structure. (The one genuinely per-stack attr is a
  stats compound, rejected as not-a-damage-payoff.)
- Completeness via class-generic tempers holds on ALL 8 classes; the per-class
  signal is in component COUNTS (home class far richest), not completeness.
- Answer space under v1 vocabulary: exactly the 3 MaxStacks owners game-wide;
  2 emerge, the third (single compound stats attr) fails data-true.

v1 still scores STRUCTURE, not magnitude: score = (1 + caps) × (1 + payoffs).
Roll formulas ride along for reading, never aggregated. Every unmatched item
is counted (no-silent-caps).
"""

from __future__ import annotations

import collections
import functools
import re
from dataclasses import dataclass, field

from .assemble import EffectGraph
from .buckets import (
    DAMAGE_ADDITIVE,
    DAMAGE_MULTIPLICATIVE,
    UNKNOWN,
    _DENY,  # the damage-relevance deny list must also guard name inference
    assign_bucket,
)
from .d4data import sno_name
from .tempers import ALLOWED, EXCLUDED, NO_RECIPE, is_temper, temper_gate

_POWER_GROUP = 29
_KEYWORD = re.compile(r"^Keyword_(\w+)$")
_MAX_STACKS_ATTR = "MaxStacks"
_CHANCE = re.compile(r"chance", re.IGNORECASE)
_PER_STACK = re.compile(r"per_?stack", re.IGNORECASE)
# token candidates from cap-raiser AFFIX names
_TOKEN_PATTERNS = (
    re.compile(r"Max(?:imum)?_?([A-Z][a-z]+)"),
    re.compile(r"([A-Z][a-z]+)Stacks"),
)
_DAMAGE_BUCKETS = {DAMAGE_ADDITIVE, DAMAGE_MULTIPLICATIVE}


@dataclass
class Component:
    kind: str  # cap_raiser | damage_payoff | support | tagged_mechanic
    affix_name: str
    detail: str  # attr name / power name
    bucket: str | None
    roll: str | None  # formula string — informational, NOT aggregated
    engine_candidate: bool = False
    provenance: str = ""


@dataclass
class Family:
    token: str
    owner_power: str | None  # stack-owning Power SNO name, when known
    provenance: str  # 'keyword-tag' | 'maxstacks-owner+name-vote' | both


@dataclass
class NucleusCandidate:
    family: Family
    components: list[Component] = field(default_factory=list)
    score: float = 0.0
    assumptions: tuple[str, ...] = (
        "v1 scores structure (component counts), not magnitudes",
        "engine candidates annotated, not scored (~96% base rate, PR #19)",
        "name-inferred payoffs accepted for custom attrs absent from "
        "attributes.json — provenance marks each",
    )

    def of_kind(self, kind: str) -> list[Component]:
        return [c for c in self.components if c.kind == kind]

    @property
    def complete(self) -> bool:
        return bool(self.of_kind("cap_raiser")) and bool(
            self.of_kind("damage_payoff")
        )


@dataclass
class ScorerReport:
    families_considered: int = 0
    affixes_scanned: int = 0
    unmatched_maxstacks_owners: list[str] = field(default_factory=list)
    token_votes: dict[str, dict[str, int]] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=dict)

    def count(self, key: str) -> None:
        self.counts[key] = self.counts.get(key, 0) + 1


def _roll_of(attr) -> str | None:
    spec = attr.value
    if spec.kind == "inline":
        return spec.inline_formula
    if spec.kind == "gbid" and spec.ranges:
        return spec.ranges[-1].formula
    return None


_TOKEN_STOPWORDS = {"Max", "Maximum", "Stack", "Stacks"}


def _token_candidates(affix_name: str) -> list[str]:
    out = []
    for pat in _TOKEN_PATTERNS:
        out.extend(t for t in pat.findall(affix_name) if t not in _TOKEN_STOPWORDS)
    return out


def _gate_component(comp: Component, class_name: str, report: ScorerReport) -> Component:
    """Apply the temper recipe gate (item-layer class gate — primary source
    is manual items' fUsableByClass [data], Maxroll fallback [maxroll]).

    EXCLUDED / NO_RECIPE components keep their data but move to a 'gated:'
    kind so they are listed, never scored. ALLOWED tempers carry their
    granting recipe in provenance; unknown gates are counted."""
    if not is_temper(comp.affix_name):
        return comp
    verdict, gate = temper_gate(comp.affix_name, class_name)
    if verdict == ALLOWED:
        comp.provenance += f"; recipe:{gate.recipe_name}[{gate.provenance}]"
    elif verdict in (EXCLUDED, NO_RECIPE):
        comp.kind = f"gated:{comp.kind}"
        comp.provenance += f"; recipe-gate:{verdict}"
        report.count(f"temper_{verdict}")
    else:
        comp.provenance += "; recipe-gate:unknown"
        report.count("temper_unknown_gate")
    return comp


def _escaped_scope_payoff(esc, category: str, target: str) -> Component:
    """Build the scope-nucleus damage_payoff for one escaped-x (`N%\\[x\\]`) mult
    resolved to (category, target). PURE (no graph / no d4data) so the conditional
    and ramp routing is unit-testable without a live catalog affix.

    Value from value_source at the PINNED roll: a ramp shape ('up to N%[x]') pins to
    its sustained CEILING, the same discipline the worn escaped-x consumer's
    _escaped_worn_value uses; the base's value_source rides in provenance (the
    ceiling has no separate static index in EscapedXMult).

    CONDITIONAL DISCIPLINE: the scorer has no conditional lane — it counts STRUCTURE
    (PASS 2.7 already counts conditional scoped pipe-x mults, e.g. a 'target:
    Vulnerable' bracket, as a plain damage_payoff). So a conditional / proc /
    enemy-amp escaped-x is priced at the documented uptime=1.0 ceiling too, but the
    gate + ceiling assumption is tagged verbatim into detail and provenance (the
    'conditional payoffs assume 100% uptime [assumed; symmetric across nuclei]'
    convention), never laundered as unconditional."""
    frac = esc.ramp_ceiling if esc.ramp_ceiling is not None else esc.value
    detail = f"escaped-x -> {category} {target}"
    prov = f"scope-resolved:{category}; escaped-x[{esc.source_class}]; value {esc.value_source}"
    if esc.ramp_ceiling is not None:
        detail += f" [ramp ceiling {esc.ramp_ceiling * 100:g}%[x], sustained]"
        prov += "; ramp-ceiling(sustained-uptime=1.0)"
    gate = esc.condition or (
        "proc" if esc.proc else ("enemy in amp state" if esc.enemy_amp else None)
    )
    if gate is not None:
        detail += f" [gated on '{gate}'; uptime=1.0 ceiling assumed]"
        prov += f"; conditional('{gate}')-priced-at-ceiling"
    return Component(
        kind="damage_payoff",
        affix_name=esc.affix_name,
        detail=detail,
        bucket=DAMAGE_MULTIPLICATIVE,
        roll=f"{frac * 100:g}%[x]",
        provenance=prov,
    )


def _set_tier_payoff(stm, category: str, target: str) -> Component:
    """Priced damage_payoff for one scoped set-tier mult (PASS 2.9). PURE (no
    graph / no d4data) so the piece-gate + conditional routing is unit-testable
    without a live catalog set power.

    THE GATE IS TAGGED, NEVER DISCOUNTED: the scorer counts STRUCTURE, so a
    capstone still contributes exactly one payoff — but its detail + provenance
    carry the required-pieces requirement so score output distinguishes a gated
    capstone from a free-standing charm (the miss that priced an N-piece capstone
    as if it were independently equippable). None pieces = ungated in group 109.

    proc / condition are priced at the documented uptime=1.0 CEILING with a
    verbatim tag, symmetric with _escaped_scope_payoff (the scorer has no
    conditional lane). per-stack tiers never reach here — the pool is unmodeled,
    so PASS 2.9 LISTS them, mirroring the worn consumer's discipline."""
    detail = f"set-tier '{stm.scope}' -> {category} {target}"
    prov = f"scope-resolved:{category}; set-tier[{stm.power_name}]"
    if stm.replaces:
        detail += " [REPLACES lower tier]"
    if stm.required_pieces is not None:
        detail += f" [{stm.required_pieces}pc set gate]"
        prov += f"; set-tier-gate:{stm.required_pieces}pc[SetItemBonus-109]"
    else:
        prov += "; set-tier-gate:ungated[group-109-silent]"
    if stm.condition:
        detail += f" [gated on '{stm.condition}'; uptime=1.0 ceiling assumed]"
        prov += f"; conditional('{stm.condition}')-priced-at-ceiling"
    if stm.proc:
        detail += " [proc-gated; uptime=1.0 ceiling assumed]"
        prov += "; proc-priced-at-ceiling"
    return Component(
        kind="damage_payoff",
        affix_name=stm.power_name,
        detail=detail,
        bucket=DAMAGE_MULTIPLICATIVE,
        roll=f"{stm.value * 100:g}%[x]",
        provenance=prov,
    )


# ---- stack-pair ceiling corroboration (PASS 2.7 per-stack scope mults) --------
# A scoped mult whose affix is a detected per-stack pair (per-stack coefficient
# capped by a buff tMaxStackCount = affix static, PR #77) must be priced at its
# PAIRED CEILING per-stack × cap, not the raw per-stack — the stack-pair lesson:
# a per-stack 0.8 with cap 1 and a per-stack 0.08 with cap 10 are the same ceiling,
# so unpaired per-stack pricing reads a paired rescale as ±900%. But detect_affix_pair
# reports the cap of ANY buff on the affix's power, which may govern a DIFFERENT
# mechanic than a FLAT scoped mult (a kill-driven size/summon stack, a resource
# threshold). So the ceiling is applied ONLY when the desc the scope scanner already
# matched corroborates that THIS mult ramps to the cap.
_STACK_UP_TO = re.compile(
    r"stack(?:s|ing)?\s+up\s+to\s+(\d+)"      # 'stacks up to N'
    r"|up\s+to\s+(\d+)\s+times"               # 'up to N times'
    r"|up\s+to\s+(\d+)\s+stack(?:s|ing)?",    # 'up to N stacks' (PR #96 goatee: word order)
    re.I,
)
_DESC_BRACKET = re.compile(r"\[([^\]]*)\]")
_INT_TOKEN = re.compile(r"\d+")


@functools.lru_cache(maxsize=None)
def _affix_desc(name: str) -> str:
    """The catalog affix desc, markup-stripped and memoized — the same text the
    scope scanner read, reused here so the ceiling never trusts the detected cap
    alone. '' when the affix carries no desc."""
    from kb import maxroll_catalog as mc

    from .descshapes import strip_markup

    return strip_markup((mc.affixes().get(name) or {}).get("desc")) or ""


def _pair_ceiling_corroborated(
    desc: str, coeff_name: str, cap: float, base_formula: str
) -> bool:
    """Does `desc` corroborate that the scoped per-stack mult `base_formula` (which
    references `coeff_name`) ramps to `cap` stacks — so its honest ceiling is
    per-stack × cap? Two accepted shapes, both read off the matched desc:
      1. a 'stacks up to N times' / 'up to N times' / 'up to N stacks' phrase
         with N == cap;
      2. an explicit CEILING bracket carrying `coeff_name` AND `cap` as a factor —
         the game's own 'up to [coeff*N]' rendering.
    A FLAT scoped mult whose detected cap governs a different mechanic has neither,
    so it is not corroborated (never priced at a fabricated ceiling)."""
    if not float(cap).is_integer():
        return False
    cap_int = int(cap)
    for m in _STACK_UP_TO.finditer(desc):
        if int(m.group(1) or m.group(2) or m.group(3)) == cap_int:
            return True
    for m in _DESC_BRACKET.finditer(desc):
        inner = m.group(1).split("|", 1)[0]
        if coeff_name not in inner or inner.strip() == base_formula.strip():
            continue
        if cap_int in {int(x) for x in _INT_TOKEN.findall(inner)}:
            return True
    return False


def score_nuclei(graph: EffectGraph) -> tuple[list[NucleusCandidate], ScorerReport]:
    report = ScorerReport()

    # ---- PASS 1: derive families ------------------------------------------
    keyword_tokens: set[str] = set()
    for affix in graph.affixes_by_name.values():
        for tag in affix.tags:
            m = _KEYWORD.match(tag)
            if m:
                keyword_tokens.add(m.group(1))

    # MaxStacks owners: nParam -> Power SNO; token by majority vote over the
    # referencing affix names
    owner_votes: dict[str, collections.Counter] = collections.defaultdict(
        collections.Counter
    )
    for affix in graph.affixes_by_name.values():
        for attr in affix.attributes:
            if attr.attr_name == _MAX_STACKS_ATTR and attr.n_param not in (-1, None):
                owner = sno_name(_POWER_GROUP, attr.n_param)
                if owner is None:
                    report.unmatched_maxstacks_owners.append(
                        f"{affix.name}:nParam={attr.n_param}->unresolved-sno"
                    )
                    continue
                for token in _token_candidates(affix.name):
                    owner_votes[owner][token] += 1

    families: dict[str, Family] = {}  # canonical lowercase token -> Family

    def register(token: str, owner: str | None, provenance: str) -> Family:
        key = token.lower()
        if key in families:
            f = families[key]
            if owner and not f.owner_power:
                families[key] = Family(
                    token=f.token, owner_power=owner, provenance=f"{f.provenance}+{provenance}"
                )
            return families[key]
        f = Family(token=token, owner_power=owner, provenance=provenance)
        families[key] = f
        return f

    for token in keyword_tokens:
        register(token, None, "keyword-tag")
    for owner, votes in owner_votes.items():
        # owner_votes entries only exist after an increment, so votes is
        # never empty; token-less owners surface in pass 2 as
        # '-not-in-families' (PR #20 review)
        report.token_votes[owner] = dict(votes)
        token, _ = votes.most_common(1)[0]
        register(token, owner, "maxstacks-owner+name-vote")

    owner_to_family = {
        f.owner_power: f for f in families.values() if f.owner_power
    }
    candidates: dict[str, NucleusCandidate] = {
        key: NucleusCandidate(family=f) for key, f in families.items()
    }

    # ---- PASS 2: components ------------------------------------------------
    for affix in graph.affixes_by_name.values():
        report.affixes_scanned += 1

        for attr in affix.attributes:
            name = attr.attr_name or ""

            # cap raisers: family via nParam -> owner SNO [data]
            if attr.attr_name == _MAX_STACKS_ATTR and attr.n_param not in (-1, None):
                owner = sno_name(_POWER_GROUP, attr.n_param)
                fam = owner_to_family.get(owner) if owner else None
                if fam is None:
                    if owner is not None:
                        report.unmatched_maxstacks_owners.append(
                            f"{affix.name}:owner={owner}-not-in-families"
                        )
                    continue
                candidates[fam.token.lower()].components.append(
                    _gate_component(
                        Component(
                            kind="cap_raiser",
                            affix_name=affix.name,
                            detail=f"MaxStacks(nParam->{owner})",
                            bucket=None,
                            roll=_roll_of(attr),
                            provenance="data:nParam->Power-SNO",
                        ),
                        graph.class_name,
                        report,
                    )
                )
                report.count("cap_raiser")
                continue

            # payoffs / support: family token in attr name
            for key, cand in candidates.items():
                token = cand.family.token.lower()
                if token not in name.lower():
                    continue
                bucket = assign_bucket(name)
                if bucket.bucket in _DAMAGE_BUCKETS:
                    # thread the REAL bucket provenance — flattening to
                    # 'data:bucket' published convention-inferred buckets as
                    # operator-derived (PR #32 review D2)
                    provenance = f"bucket:{bucket.provenance}"
                elif (
                    bucket.bucket == UNKNOWN
                    and "damage" in name.lower()
                    and not _DENY.search(name)
                    # PR #20 review D1: without the deny guard,
                    # *_DamageReduction custom attrs scored as payoffs
                ):
                    provenance = "name-inferred:custom-attr-damage-name"
                elif _CHANCE.search(name):
                    cand.components.append(
                        _gate_component(
                            Component(
                                kind="support",
                                affix_name=affix.name,
                                detail=name,
                                bucket=bucket.bucket,
                                roll=_roll_of(attr),
                                provenance="name:token+chance",
                            ),
                            graph.class_name,
                            report,
                        )
                    )
                    report.count("support")
                    continue
                else:
                    report.count("token_attr_not_payoff")
                    continue
                per_stack = bool(_PER_STACK.search(name))
                cand.components.append(
                    _gate_component(
                        Component(
                            kind="damage_payoff",
                            affix_name=affix.name,
                            detail=name + (" [per-stack]" if per_stack else ""),
                            bucket=bucket.bucket,
                            roll=_roll_of(attr),
                            provenance=provenance,
                        ),
                        graph.class_name,
                        report,
                    )
                )
                report.count("damage_payoff")

        # engine annotation: Keyword-tagged mechanic granting a buff power
        for tag in affix.tags:
            m = _KEYWORD.match(tag)
            if not m or not affix.passive_power:
                continue
            key = m.group(1).lower()
            if key not in candidates:
                continue
            power = graph.powers_by_name.get(affix.passive_power)
            candidates[key].components.append(
                Component(
                    kind="tagged_mechanic",
                    affix_name=affix.name,
                    detail=affix.passive_power,
                    bucket=None,
                    roll=(
                        affix.attributes[0].value.inline_formula
                        if affix.attributes
                        else None
                    ),
                    engine_candidate=bool(power and power.buffs),
                    provenance="data:Keyword-tag+grants-power",
                )
            )
            report.count("tagged_mechanic")

    report.families_considered = len(candidates)

    # ---- PASS 2.5: desc-shape cap raisers ----------------------------------
    # Cap raises whose semantics exist only in description text — invisible
    # to attribute-spec detection (coverage-census gap #1). Affix-level class
    # arrays already filtered graph membership, so class gating is inherited.
    # over_cap shapes are charm-registry territory (magnitude), not added here.
    from .descshapes import resolve_formula, scan_affixes

    for affix_name, hit in scan_affixes().items():
        if hit.over_cap or hit.family not in candidates:
            continue
        if affix_name.startswith("Talisman_Charm_"):
            # charm semantics are earned per charm (PR #38) — the charm twin
            # of a desc raiser must not double-stack with the worn form
            report.count("desc_raiser_charm_form_skipped")
            continue
        affix = graph.affixes_by_name.get(affix_name)
        if affix is None:
            continue  # class-filtered out, or charm/talisman variant absent
        cand = candidates[hit.family]
        if any(c.affix_name == affix_name and c.kind == "cap_raiser" for c in cand.components):
            continue  # already found via attribute spec — don't double-count
        # the raise VALUE comes from the desc itself (literal, or the desc's
        # own bracketed formula with Affix_Value_N resolved) — NEVER from
        # attributes[0] blindly: paladin_036's attr 1 is a damage mult while
        # its Fervor raise is the literal 1
        if hit.const_value is not None:
            roll = str(hit.const_value)
        else:
            roll = resolve_formula(hit, affix)
        if roll is None:
            report.count("desc_raiser_value_unresolved")
            continue
        cand.components.append(
            Component(
                kind="cap_raiser",
                affix_name=affix_name,
                detail=f"desc:Maximum {hit.family}"
                + (f" while {hit.condition}" if hit.condition else ""),
                bucket=None,
                roll=roll,
                provenance="maxroll-desc:max-raiser",
            )
        )
        report.count("cap_raiser_desc_shape")

    # ---- PASS 2.6: desc-detected per-stack family mults --------------------
    # x-marked "[...] increased damage per stack of <family>" descs are
    # family mechanics even WITHOUT a Keyword tag (the While-Healthy amulet
    # carries only FILTER_Build tags). They join as tagged_mechanic; the
    # magnitude layer scores them via the x-mark path (registry precedence).
    from .descshapes import scan_damage_mults

    for affix_name, dm in scan_damage_mults().items():
        fam_key = dm.per_stack_family
        if fam_key is None:
            continue
        if fam_key not in candidates:
            # a per-stack mult for a family with no candidate on this class
            # — counted, not silently dropped (PR #45 review)
            report.count("desc_mult_family_without_candidate")
            continue
        affix = graph.affixes_by_name.get(affix_name)
        if affix is None:
            continue
        cand = candidates[fam_key]
        if any(c.affix_name == affix_name for c in cand.components):
            continue
        power = graph.powers_by_name.get(affix.passive_power) if affix.passive_power else None
        cand.components.append(
            Component(
                kind="tagged_mechanic",
                affix_name=affix_name,
                detail=affix.passive_power or f"desc:per-stack {fam_key} mult",
                bucket=None,
                roll=(
                    affix.attributes[0].value.inline_formula
                    if affix.attributes
                    else None
                ),
                engine_candidate=bool(power and power.buffs),
                provenance="maxroll-desc:x-mark-per-stack",
            )
        )
        report.count("tagged_mechanic_desc_mult")

    # ---- PASS 2.7: scope-resolved named-[x] mult nuclei --------------------
    # The named-[x] chains the stack-family model is blind to (cross-class gap
    # #1): a "Ball Lightning deals [x] increased damage" mult is neither a
    # cap-raiser nor a family-token payoff, so it lands in the remainder. Here
    # the 2b scope resolver turns each REMAINDER scoped mult into a priced
    # damage_payoff on a scope-keyed nucleus (per skill / skill-tag / element),
    # so the meta carries surface as their own competing nuclei. SURGICAL: only
    # currently-UN-componented mults are processed (existing nuclei — which drive
    # the calibration anchors — are untouched), and bucket/compound/None scopes
    # are excluded (they'd double-count the additive crit/vuln/OP buckets).
    from .scope_resolve import resolve_scope
    from .stackpair import detect_affix_pair

    # already PRICED (damage_payoff/cap_raiser/support) on a stack family -> the
    # gauge already counts it scored, leave it. A scope mult attached only as an
    # unpriced tagged_mechanic (or not at all = remainder) is what we surface —
    # on a SEPARATE scope nucleus, so the stack family's score is untouched.
    priced: set[str] = {
        c.affix_name
        for cand in candidates.values()
        for c in cand.components
        if c.kind in ("damage_payoff", "cap_raiser", "support")
    }
    for affix_name, dm in scan_damage_mults().items():
        if dm.scope is None or dm.per_stack_family is not None:
            continue
        if affix_name in priced:
            continue  # already scored on a stack family — don't re-price
        if graph.affixes_by_name.get(affix_name) is None:
            continue  # class-filtered out of this class's graph
        st = resolve_scope(dm.scope, graph.class_name)
        # only specific_skill / skill_tag / damage_type fold; bucket-scoped or a
        # compound bucket axis (st.intersect) double-counts the nucleus; cross-
        # class leaks + None resolve to unresolvable/global -> skipped
        if not st.resolvable or st.intersect is not None:
            continue
        if st.category not in ("specific_skill", "skill_tag", "damage_type"):
            continue
        # stack-pair ceiling: if this affix is a detected per-stack pair (per-stack
        # coefficient capped by a buff tMaxStackCount = affix static, PR #77) AND the
        # matched desc corroborates that THIS scoped mult ramps to that cap, price at
        # the PAIRED CEILING per-stack × cap — not the raw per-stack, which reads a
        # paired rescale as ±900% (the stack-pair lesson). Affix-level, so resolved
        # once per affix; both sides ride in provenance.
        roll = dm.formula
        detail_suffix = ""
        prov_suffix = ""
        affix_node = graph.affixes_by_name.get(affix_name)
        pair = detect_affix_pair(affix_node) if affix_node is not None else None
        if pair is not None:
            coeff_name = next(
                (a.attr_name for a in affix_node.attributes
                 if a.attr_id == pair.per_stack_attr_id),
                None,
            )
            if (
                coeff_name
                and coeff_name in (dm.formula or "")
                and _pair_ceiling_corroborated(
                    _affix_desc(affix_name), coeff_name, pair.cap_value, dm.formula
                )
            ):
                roll = f"({dm.formula}) * {pair.cap_value:g}"
                detail_suffix = f" [per-stack × cap {pair.cap_value:g} ceiling]"
                prov_suffix = (
                    f"; stack-pair-ceiling(per-stack={dm.formula}, "
                    f"cap={pair.cap_value:g})[{pair.provenance}]"
                )
                report.count("scope_pair_ceiling_priced")
        # NB: the scope-payoff roll keeps the desc bracket's RAW formula
        # (`Affix_Value_1`) in Component.roll — nucleus_magnitude/decompose
        # evaluate it, and a raw Affix_Value_N is (correctly) unevaluable there, so
        # a lone scoped mult never inflates a scope nucleus into a build's selected
        # nucleus. The Affix_Value_N -> attribute-formula resolution is a RENDER
        # concern (the scoped-surface 'formula ceiling'), applied in
        # candidates.scoped_surface_lines, NOT here (loop3 #23).
        # a union scope ('Shadow and Cold', 'Trap and Grenade') feeds EVERY one
        # of its resolved targets — one scope nucleus per target (no current meta
        # carry is a union, so this is inert today, but keying off target[0] alone
        # would silently under-surface a union mult once one matters)
        for target in st.target:
            scope_key = f"scope:{st.category}:{target}"
            cand = candidates.get(scope_key)
            if cand is None:
                cand = NucleusCandidate(
                    family=Family(
                        token=target,
                        owner_power=target if st.category == "specific_skill" else None,
                        provenance=f"scope-resolved:{st.category}",
                    )
                )
                candidates[scope_key] = cand
            if any(c.affix_name == affix_name for c in cand.components):
                continue
            cand.components.append(
                Component(
                    kind="damage_payoff",
                    affix_name=affix_name,
                    detail=f"scope '{dm.scope}' -> {st.category} {target}"
                    + detail_suffix,
                    bucket=DAMAGE_MULTIPLICATIVE,
                    roll=roll,
                    provenance=f"scope-resolved:{st.category}" + prov_suffix,
                )
            )
            report.count("scope_resolved_mult")

    # ---- PASS 2.8: scope-resolved named-[x] ESCAPED-x mult nuclei --------------
    # The OTHER named-[x] population the stack-family model is blind to: baked
    # designer constants rendered as `N%\[x\]` (aspects / seals / uniques / charm
    # mirrors / generics — set_power is the set-tier path's authority), the pipe-x
    # bracket detector never sees them. PR #12b landed the WORN consumer (decompose)
    # for these; this is its deferred SCORER twin — each currently-un-priced SCOPED
    # escaped-x mult becomes a priced damage_payoff on the SAME scope-keyed nucleus
    # PASS 2.7 builds (so a skill's pipe-x and escaped-x surface accumulate on one
    # competing nucleus). Identical gates/exclusions to PASS 2.7 (the Gladiator-
    # scoped-mult fold lineage): bucket-scoped / compound-axis (st.intersect) /
    # unresolvable / non-(skill|tag|element) / cross-class leaks are all excluded
    # (they'd double-count the additive crit/vuln/OP buckets the nucleus owns).
    from .descshapes import scan_escaped_x_mults

    # FRESH priced set — recomputed AFTER pass 2.7 so it also covers the pipe-x
    # scope payoffs pass 2.7 just added (dedup (a) bracket-first: an affix carried by
    # BOTH scanners was already priced by the bracket path — an element mult that is
    # a pipe-x AND an escaped-x; the pipe-x won, so escaped-x must not re-add it) and
    # any stack-family payoff (stack-first). Per-nucleus identity guard below.
    escaped_priced: set[str] = {
        c.affix_name
        for cand in candidates.values()
        for c in cand.components
        if c.kind in ("damage_payoff", "cap_raiser", "support")
    }
    for affix_name, esc in scan_escaped_x_mults().items():
        if esc.source_class == "set_power":
            continue  # dedup (b): scan_set_tier_mults owns the 52 set powers
        if esc.scope is None:
            continue  # global escaped-x are the worn consumer's job, not a scope
            # nucleus (PASS 2.7 skips scope=None mults for the same reason)
        if affix_name in escaped_priced:
            report.count("escaped_scope_already_priced")
            continue  # dedup (a)/(c): already scored on a stack or pipe-x nucleus
        if graph.affixes_by_name.get(affix_name) is None:
            # not in THIS class's graph — either class-filtered (a Necro unique on a
            # Barb) or absent from every graph (the 2 s2_temp_* seasonal affixes with
            # no loader entry, on every class). Counted, not silently dropped, so a
            # graph-absent scoped escaped-x is observable (the arm's "nothing
            # dropped" discipline — #92 goatee: this branch was the one exception).
            report.count("escaped_scope_graph_absent")
            continue
        if esc.source_class == "charm_mirror":
            # charm twin of a worn unique power — pricing both would double-stack the
            # one mechanic on one nucleus (the PASS 2.5 charm-form discipline, PR #38).
            # Keyed off the classified source_class (the field exists for exactly this)
            # rather than a name prefix — every Talisman_Charm_Affix_* escaped-x maps
            # to this bucket, so the check is behaviour-identical and self-describing.
            report.count("escaped_scope_charm_form_skipped")
            continue
        if esc.per_unit is not None:
            # per-resource / per-point ramp: the pool is unmodeled — listed, never
            # priced (the worn escaped-x path's per_unit discipline, PR #12b)
            report.count("escaped_scope_per_unit_listed")
            continue
        st = resolve_scope(esc.scope, graph.class_name)
        if not st.resolvable or st.intersect is not None:
            report.count("escaped_scope_excluded_unresolvable_or_compound")
            continue
        if st.category not in ("specific_skill", "skill_tag", "damage_type"):
            report.count("escaped_scope_excluded_bucket_or_other")
            continue
        for target in st.target:
            scope_key = f"scope:{st.category}:{target}"
            cand = candidates.get(scope_key)
            if cand is None:
                cand = NucleusCandidate(
                    family=Family(
                        token=target,
                        owner_power=target if st.category == "specific_skill" else None,
                        provenance=f"scope-resolved:{st.category}",
                    )
                )
                candidates[scope_key] = cand
            if any(c.affix_name == affix_name for c in cand.components):
                continue
            cand.components.append(_escaped_scope_payoff(esc, st.category, target))
            report.count("escaped_scope_resolved_mult")

    # ---- PASS 2.9: scope-resolved SET-TIER mult nuclei (piece-gated) ------------
    # The set-power named-[x] chains: scan_set_tier_mults is their authority (PASS
    # 2.8 defers every set_power to here — dedup (b)). Each scoped, resolvable
    # set-tier mult becomes a priced damage_payoff on the SAME scope-keyed nucleus
    # PASS 2.7/2.8 build, TAGGED with its SetItemBonus piece gate so a capstone
    # never scores as a free-standing charm. Identical scope exclusions to 2.7/2.8
    # (bucket-scoped / compound-axis / unresolvable / non-(skill|tag|element) are
    # dropped, counted). per-stack tiers are LISTED (pool unmodeled), mirroring the
    # worn consumer + PASS 2.8's per_unit discipline.
    from .descshapes import scan_set_tier_mults

    # bracket-first: a set power already priced (a scoped pipe-x bracket in 2.7 —
    # today the 4 catalog set brackets are all scope=None, so none are, but the
    # guard keeps set_tier deferential to a real bracket if one appears).
    set_priced: set[str] = {
        c.affix_name
        for cand in candidates.values()
        for c in cand.components
        if c.kind in ("damage_payoff", "cap_raiser", "support")
    }
    for power_name, stm in scan_set_tier_mults().items():
        if stm.scope is None:
            report.count("set_tier_global_skipped")
            continue  # global set mults are the worn consumer's job, not a scope nucleus
        if stm.per_stack:
            report.count("set_tier_per_stack_listed")
            continue  # pool unmodeled — listed, never priced
        if power_name in set_priced:
            report.count("set_tier_already_priced")
            continue  # bracket-first dedup
        if graph.affixes_by_name.get(power_name) is None:
            report.count("set_tier_graph_absent")
            continue  # not in THIS class's graph (a set power of another class)
        st = resolve_scope(stm.scope, graph.class_name)
        if not st.resolvable or st.intersect is not None:
            report.count("set_tier_excluded_unresolvable_or_compound")
            continue
        if st.category not in ("specific_skill", "skill_tag", "damage_type"):
            report.count("set_tier_excluded_bucket_or_other")
            continue
        for target in st.target:
            scope_key = f"scope:{st.category}:{target}"
            cand = candidates.get(scope_key)
            if cand is None:
                cand = NucleusCandidate(
                    family=Family(
                        token=target,
                        owner_power=target if st.category == "specific_skill" else None,
                        provenance=f"scope-resolved:{st.category}",
                    )
                )
                candidates[scope_key] = cand
            if any(c.affix_name == power_name for c in cand.components):
                continue
            cand.components.append(_set_tier_payoff(stm, st.category, target))
            report.count("set_tier_resolved_mult")

    # NOTE: report.families_considered stays the count of STACK families (set in
    # pass 2, before scope nuclei exist) — it intentionally does NOT include the
    # scope nuclei, which are counted separately via report.counts["scope_resolved_mult"]
    # (pipe-x) + report.counts["escaped_scope_resolved_mult"] (escaped-x) +
    # report.counts["set_tier_resolved_mult"] (set-tier) and never render in the
    # candidates doc (they lack a cap_raiser -> not `complete`). So len(ranked) >
    # families_considered by the scope-nuclei count.

    for cand in candidates.values():
        caps = len(cand.of_kind("cap_raiser"))
        payoffs = len(cand.of_kind("damage_payoff"))
        cand.score = (1 + caps) * (1 + payoffs)

    ranked = sorted(candidates.values(), key=lambda c: (-c.score, c.family.token))
    return ranked, report
