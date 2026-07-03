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

    text = "\n".join(out)
    _enforce_claims_discipline(text)
    return text
