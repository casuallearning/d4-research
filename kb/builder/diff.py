"""Bucket diff with source attribution.

Phase 7 retrofit made `multiplicative_globals_pct` entries `(pct, source_label)`
tuples. This module groups by source and reports per-source contribution
delta between two builds, enabling answers like "Build B has 2.3× chain
because of Sescheron Colossal."

Backward compat: bare floats in the multiplicative_globals_pct list are
accumulated under `(unattributed)` so existing test fixtures and v1 stat
inputs still work.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from ..sim.formula import Buckets


@dataclass
class BucketDiff:
    additive_delta_pct: float
    multiplicative_chain_a: float
    multiplicative_chain_b: float
    multiplicative_per_source: list[dict]
    crit_damage_delta_pct: float
    vulnerable_damage_delta_pct: float
    overpower_damage_delta_pct: float

    def to_dict(self) -> dict:
        return {
            "additive_delta_pct": self.additive_delta_pct,
            "multiplicative_chain_a": self.multiplicative_chain_a,
            "multiplicative_chain_b": self.multiplicative_chain_b,
            "multiplicative_per_source": self.multiplicative_per_source,
            "crit_damage_delta_pct": self.crit_damage_delta_pct,
            "vulnerable_damage_delta_pct": self.vulnerable_damage_delta_pct,
            "overpower_damage_delta_pct": self.overpower_damage_delta_pct,
        }


def diff_buckets(a: Buckets, b: Buckets) -> BucketDiff:
    a_per_source = _sum_by_source(a.multiplicative_globals_pct)
    b_per_source = _sum_by_source(b.multiplicative_globals_pct)
    sources = set(a_per_source) | set(b_per_source)

    per_source = []
    for src in sources:
        ap = a_per_source.get(src, 0.0)
        bp = b_per_source.get(src, 0.0)
        per_source.append({
            "source": src or "(unattributed)",
            "a_pct": ap,
            "b_pct": bp,
            "delta": bp - ap,
        })
    per_source.sort(key=lambda r: abs(r["delta"]), reverse=True)

    return BucketDiff(
        additive_delta_pct=b.additive_pct - a.additive_pct,
        multiplicative_chain_a=_chain_product(a.multiplicative_globals_pct),
        multiplicative_chain_b=_chain_product(b.multiplicative_globals_pct),
        multiplicative_per_source=per_source,
        crit_damage_delta_pct=b.crit_damage_pct - a.crit_damage_pct,
        vulnerable_damage_delta_pct=b.vulnerable_damage_pct - a.vulnerable_damage_pct,
        overpower_damage_delta_pct=b.overpower_damage_pct - a.overpower_damage_pct,
    )


def _sum_by_source(entries) -> dict:
    out: dict = defaultdict(float)
    for e in entries:
        if isinstance(e, (int, float)):
            out[None] += float(e)
        else:
            pct = float(e[0])
            src = e[1] if len(e) > 1 else None
            out[src] += pct
    return dict(out)


def _chain_product(entries) -> float:
    chain = 1.0
    for e in entries:
        pct = e if isinstance(e, (int, float)) else e[0]
        chain *= 1.0 + (pct / 100.0)
    return chain
