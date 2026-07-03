"""Reproduce-known-builds validation: does the model SURFACE each meta build's
carry mechanism, or is it blind?

The off-season program's purpose is a model that reproduces the ~10-15 known meta
builds; every build it can't reproduce is the work-list. This module makes that
falsifiable and re-runnable: for each class, the build's carry mechanisms are
resolved to concrete d4data SNOs (grounded in the leaderboard + cross-class
analysis, NOT guides — see tests/data/meta_build_validation.json), and
`carry_status` reports whether the CURRENT model scores each carry, lists it in
the unmodeled remainder, or never sees it.

  scored    — the carry is a scored nucleus component (the model reproduces it)
  remainder — the graph KNOWS the carry (a scanned desc/set mult) but it has no
              multiplicative bucket, so it lands listed-not-scored (the dominant
              failure: named-[x] chains the scorer can't price)
  absent    — the model never sees it (script-formula-only mechanics, or a
              mechanism that resolved to no real SNO)

The per-class verdict (blind/partial/agree) and the cross-class work-list fall
out of the aggregate. As roadmap #3-7 land, carries move remainder/absent ->
scored; the regression test re-baselines, turning "the model is blind" from an
assertion into a tracked number.
"""

from __future__ import annotations

import functools

from .assemble import build_effect_graph
from .descshapes import scan_damage_mults, scan_set_tier_mults
from .scorer import score_nuclei


# component kinds the scorer actually PRICES into a nucleus magnitude. A
# 'tagged_mechanic' component is a tag-association the scorer surfaces but does
# NOT price (no [x] magnitude) — so a named-[x] carry that lands there is blind,
# not scored. This is the load-bearing distinction for the work-list.
_PRICED_KINDS = frozenset({"damage_payoff", "cap_raiser", "per_stack_mult", "support"})


@functools.lru_cache(maxsize=8)
def _scored_affixes(class_name: str) -> frozenset[str]:
    """Affix SNOs the scorer PRICES as a damage component for this class — i.e.
    appears with a priced kind, not merely as a tagged_mechanic association."""
    ranked, _ = score_nuclei(build_effect_graph(class_name))
    return frozenset(
        c.affix_name
        for cand in ranked
        for c in cand.components
        if c.kind in _PRICED_KINDS
    )


@functools.lru_cache(maxsize=1)
def _graph_known_mults() -> frozenset[str]:
    """Affixes the graph KNOWS as damage mults (scanned desc + set-tier) — the
    'remainder' pool: present to the pipeline but not necessarily scored."""
    return frozenset(scan_damage_mults()) | frozenset(scan_set_tier_mults())


def carry_status(class_name: str, sno: str | None) -> str:
    """'scored' | 'remainder' | 'absent' for one carry SNO on one class.
    sno=None (a mechanism that resolved to no real catalog SNO) -> 'absent'."""
    if not sno:
        return "absent"
    if sno in _scored_affixes(class_name):
        return "scored"
    if sno in _graph_known_mults():
        return "remainder"
    return "absent"


def classify_verdict(statuses: list[str]) -> str:
    """A class's reproduction verdict from its CHECKABLE carry statuses (the
    caller passes scored/remainder/absent and excludes 'unresolved' — labels with
    no SNO). 'agree' = the model scores every checkable carry; 'partial' = some;
    'blind' = none. CAVEAT: 'agree' means "reproduces its checkable carries", NOT
    full meta reproduction — Sorcerer is 'agree' on its 1 checkable carry (Ball
    Lightning focus) while 3 of its 4 mechanisms are unresolved labels."""
    checkable = [s for s in statuses if s in ("scored", "remainder", "absent")]
    if not checkable:
        return "blind"
    n_scored = checkable.count("scored")
    if n_scored == 0:
        return "blind"
    if n_scored == len(checkable):
        return "agree"
    return "partial"
