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
                    detail=f"scope '{dm.scope}' -> {st.category} {target}",
                    bucket=DAMAGE_MULTIPLICATIVE,
                    roll=dm.formula,
                    provenance=f"scope-resolved:{st.category}",
                )
            )
            report.count("scope_resolved_mult")

    # NOTE: report.families_considered stays the count of STACK families (set in
    # pass 2, before scope nuclei exist) — it intentionally does NOT include the
    # scope nuclei, which are counted separately via report.counts["scope_resolved_mult"]
    # and never render in the candidates doc (they lack a cap_raiser -> not
    # `complete`). So len(ranked) > families_considered by the scope-nuclei count.

    for cand in candidates.values():
        caps = len(cand.of_kind("cap_raiser"))
        payoffs = len(cand.of_kind("damage_payoff"))
        cand.score = (1 + caps) * (1 + payoffs)

    ranked = sorted(candidates.values(), key=lambda c: (-c.score, c.family.token))
    return ranked, report
