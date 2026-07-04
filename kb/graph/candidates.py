"""Render per-class nucleus candidates to provenance-tagged markdown.

The output discipline (docs/PROCESS.md): every claim carries its provenance,
every candidate carries the scorer's assumptions verbatim, and the strongest
allowed language is "structure says" — the word 'verified' may not appear.
Each doc ends with the in-game verification checklist that playtest must
answer before any candidate becomes a build claim.
"""

from __future__ import annotations

import re

from .assemble import build_effect_graph
from .scorer import NucleusCandidate, score_nuclei

_FORBIDDEN_WORDS = ("verified", "confirmed", "proven", "guaranteed")
# word-boundary matched ('provenance' must not trip 'proven')


def _enforce_claims_discipline(text: str) -> None:
    """Real raise, not assert — must survive python -O (PR #21 review)."""
    for word in _FORBIDDEN_WORDS:
        if re.search(rf"\b{word}\b", text, re.IGNORECASE):
            raise ValueError(f"claims discipline: {word!r} in candidates doc")


def _fmt_roll(roll: str | None) -> str:
    if not roll:
        return ""
    # the vendor dump itself contains truncated formula strings (e.g.
    # SealAffix_Max_Resolve is missing its closing paren in d4data) — label
    # them so readers don't blame the pipeline
    truncated = roll.count("(") != roll.count(")")
    suffix = " `[source-truncated]`" if truncated else ""
    return f", roll `{roll}`{suffix}"


def _scoped_roll(comp, graph) -> str | None:
    """The scoped-surface 'formula ceiling' the doc promises: the payoff roll with
    the desc bracket's self-affix `Affix_Value_N` refs substituted for the affix's
    attribute formulas (loop3 #23). RENDER-ONLY — the scorer's Component.roll keeps
    the raw `Affix_Value_N` symbol so nucleus_magnitude/decompose evaluate it as
    (correctly) unevaluable and a lone scoped mult never inflates a scope nucleus
    into a build's selected nucleus. Falls back to the raw roll when the affix or a
    referenced attribute is absent, or on a dual-source `#` cross-ref (never a
    guess). Rolls with no Affix_Value ref (escaped-x `N%[x]`, seal runtime-stat
    formulas) pass through unchanged."""
    from .descshapes import resolve_affix_value_refs

    if graph is None or not comp.roll:
        return comp.roll
    affix = graph.affixes_by_name.get(comp.affix_name)
    if affix is None:
        return comp.roll
    return resolve_affix_value_refs(comp.roll, affix) or comp.roll


def _component_lines(cand: NucleusCandidate) -> list[str]:
    lines = []
    for kind, title in (
        ("cap_raiser", "Cap raisers"),
        ("damage_payoff", "Damage payoffs"),
        ("support", "Support"),
    ):
        comps = cand.of_kind(kind)
        if not comps:
            continue
        lines.append(f"**{title}** ({len(comps)}):")
        for c in sorted(comps, key=lambda x: x.affix_name):
            bucket = f", bucket `{c.bucket}`" if c.bucket else ""
            lines.append(
                f"- `{c.affix_name}` → {c.detail}{bucket}{_fmt_roll(c.roll)}"
                f" — `[{c.provenance}]`"
            )
        lines.append("")
    gated = [c for c in cand.components if c.kind.startswith("gated:")]
    if gated:
        lines.append(
            f"**Recipe-gated out** (listed, never scored — item-layer class "
            f"gate or no known recipe, [maxroll]): {len(gated)}"
        )
        for c in sorted(gated, key=lambda x: x.affix_name):
            lines.append(
                f"- `{c.affix_name}` ({c.kind.removeprefix('gated:')}) — "
                f"`[{c.provenance}]`"
            )
        lines.append("")
    engines = [c for c in cand.components if c.engine_candidate]
    if engines:
        blind_note = ""
    elif "keyword-tag" not in cand.family.provenance:
        blind_note = (
            " — the engine axis is blind to this family (no Keyword tag); "
            "sustain is UNANSWERED"
        )
    else:
        blind_note = " — tagged mechanics exist but none grant a buff power"
    lines.append(
        f"**Engine candidates** (annotation only, not scored): "
        f"{len(engines)}{blind_note}"
    )
    # ALL of them — a [:8] cap here silently dropped the only class-native
    # engine candidate from this very doc (PR #21 review)
    for c in sorted(engines, key=lambda x: x.affix_name):
        lines.append(f"- `{c.affix_name}` grants `{c.detail}` — `[{c.provenance}]`")
    lines.append("")
    return lines


def _is_scope_nucleus(cand: NucleusCandidate) -> bool:
    """Scope-resolved surfaces (scorer PASS 2.7-2.9) carry a
    'scope-resolved:<category>' family provenance and never a cap raiser, so
    they are never `complete`. Stack families ('keyword-tag' /
    'maxstacks-owner+name-vote') never match this prefix."""
    return cand.family.provenance.startswith("scope-resolved:")


def scoped_surface_lines(ranked: list[NucleusCandidate], graph=None) -> list[str]:
    """Render the scope-resolved surfaces as a CEILING INVENTORY, never a build
    score. These are the per-skill / skill-tag / damage-type named-[x],
    escaped-x and set-tier mult surfaces the stack-family model is blind to
    (scorer PASS 2.7-2.9): each is a SEPARATE scope-keyed nucleus with no cap
    raiser, so it is not `complete`, never enters the ranking, and never folds
    into any aggregate. The section exists so surfaces the scorer already knows
    about (e.g. Barbarian_Earthquake's scoped mults) stop being invisible.

    HONESTY DISCIPLINE (mirrors the scorer provenance verbatim): the 'structural
    score' here is `(1 + payoff count)` — a COUNT of how many priced mult
    surfaces share the scope, NOT a magnitude and NOT a build score; conditional
    / proc / ramp payoffs are priced at their uptime=1.0 CEILING with the gate
    tagged in detail + provenance, never laundered as unconditional. Rendering
    only — zero scoring change."""
    scope_cands = [c for c in ranked if _is_scope_nucleus(c)]

    lines = [
        "## Scoped surfaces (scope-resolved named-[x] ceilings — NOT build "
        "scores, NOT in the ranking above)",
        "",
        "Per-skill / skill-tag / damage-type mult surfaces the scorer resolved",
        "from the named-[x], escaped-x and set-tier chains the stack-family",
        "model is blind to (scorer PASS 2.7-2.9). Each is a SEPARATE scope-keyed",
        "nucleus: it carries no cap raiser, so it is never `complete`, never",
        "enters the ranking above, and never folds into any aggregate number.",
        "Its 'structural score' is `(1 + payoff count)` — a COUNT of how many",
        "priced mult surfaces share the scope, a ceiling inventory, NOT a",
        "magnitude and NOT a build score. Conditional / proc / ramp payoffs are",
        "priced at their uptime=1.0 CEILING with the gate tagged verbatim in",
        "detail + provenance (the scorer has no conditional lane — the same",
        "discipline as the main payoffs), never laundered as unconditional;",
        "set-tier payoffs carry their SetItemBonus piece gate, so a capstone is",
        "one payoff, never a free-standing charm.",
        "",
    ]
    if not scope_cands:
        lines += ["No scope-resolved surfaces on this class.", ""]
        return lines

    for cand in scope_cands:
        category = cand.family.provenance.removeprefix("scope-resolved:")
        scope_key = f"scope:{category}:{cand.family.token}"
        payoffs = sorted(cand.of_kind("damage_payoff"), key=lambda x: x.affix_name)
        lines += [
            f"### `{scope_key}` — structural score {cand.score:g}",
            "",
            f"Scope: `{category}` → `{cand.family.token}` "
            f"(provenance `[{cand.family.provenance}]`)",
            "",
            f"Priced payoffs ({len(payoffs)}; scoped ceilings, not build scores):",
        ]
        for c in payoffs:
            bucket = f", bucket `{c.bucket}`" if c.bucket else ""
            lines.append(
                f"- `{c.affix_name}` → {c.detail}{bucket}{_fmt_roll(_scoped_roll(c, graph))}"
                f" — `[{c.provenance}]`"
            )
        lines.append("")
    return lines


def render_candidates(class_name: str) -> str:
    graph = build_effect_graph(class_name)
    ranked, report = score_nuclei(graph)
    complete = [c for c in ranked if c.complete]

    out = [
        f"# {class_name} — nucleus candidates (structural scorer v1)",
        "",
        "**Strongest claim available: structure-says.** Nothing here is a build",
        "recommendation; magnitudes are unscored, engines unmodeled, conditions",
        "unevaluated. See assumptions on each candidate and the checklist at the",
        "bottom — playtest answers gate any promotion to a build claim",
        "(docs/PROCESS.md claims discipline).",
        "",
        "**Class gates:** tempers are gated at the RECIPE layer",
        "(kb/graph/tempers.py — primary source: manual items' fUsableByClass",
        "[data]; Maxroll as fallback/cross-check): allowed tempers carry their",
        "granting manual in provenance;",
        "excluded/no-recipe tempers appear under 'Recipe-gated out', never",
        "scored. no_recipe ≠ unobtainable (coverage caveats in KNOWN_GAPS).",
        "Non-temper components still ride the affix-layer gate only.",
        "",
        f"Scorer report: {report.families_considered} families considered, "
        f"{report.affixes_scanned} affixes scanned, "
        f"{len(complete)} complete nuclei. "
        f"Token votes: {report.token_votes}",
        "",
    ]

    for rank, cand in enumerate(complete, 1):
        out += [
            f"## {rank}. {cand.family.token} — structural score {cand.score:g}",
            "",
            f"Stack owner: `{cand.family.owner_power or 'unknown'}` "
            f"(family provenance `[{cand.family.provenance}]`)",
            "",
            *_component_lines(cand),
            "Assumptions (verbatim from scorer):",
            *[f"- {a}" for a in cand.assumptions],
            "",
        ]

    out += [
        "## In-game verification checklist",
        "",
        "Playtest items that gate promotion of any candidate above:",
        "",
    ]
    for cand in complete:
        token = cand.family.token
        engines = [c for c in cand.components if c.engine_candidate]
        out.append(
            f"- [ ] {token}: does {class_name} GENERATE {token} stacks at a "
            f"rate that sustains a raised cap? (engine question; "
            f"{len(engines)} candidate(s) annotated)"
        )
        out.append(
            f"- [ ] {token}: read one payoff tooltip in-game and record the "
            f"rolled value vs the formula ceiling shown above"
        )
        caps = sorted(cand.of_kind("cap_raiser"), key=lambda c: c.affix_name)
        if caps:
            out.append(
                f"- [ ] {token}: check the cap raise applies (buff bar stack "
                f"count) with `{caps[0].affix_name}` equipped"
            )
    out.append("")

    out += scoped_surface_lines(ranked, graph)

    text = "\n".join(out)
    _enforce_claims_discipline(text)
    return text
