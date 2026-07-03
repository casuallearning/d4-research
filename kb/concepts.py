from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import yaml

from .db import REPO_ROOT

SEED_PATH = REPO_ROOT / "seed" / "concepts.yaml"

_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")


def load_seed(conn: sqlite3.Connection, path: Path | None = None) -> int:
    """Load seed/concepts.yaml into the concepts table. Returns count loaded."""
    src = Path(path) if path else SEED_PATH
    data = yaml.safe_load(src.read_text())
    n = 0
    for term, syns in (data or {}).items():
        syns_list = list(syns) if syns else []
        conn.execute(
            "INSERT OR REPLACE INTO concepts(term, synonyms) VALUES (?, ?)",
            (term, json.dumps(syns_list)),
        )
        n += 1
    conn.commit()
    return n


def _alias_map(conn: sqlite3.Connection) -> dict[str, str]:
    """Map every alias (lowercased) to its canonical term."""
    out: dict[str, str] = {}
    for row in conn.execute("SELECT term, synonyms FROM concepts"):
        canonical = row["term"]
        out[canonical.lower()] = canonical
        for s in json.loads(row["synonyms"] or "[]"):
            out[s.lower()] = canonical
    return out


def expand(conn: sqlite3.Connection, query: str, max_variants: int = 3) -> list[str]:
    """Return up to `max_variants` query strings: original + canonicalized rewrites."""
    aliases = _alias_map(conn)
    tokens = _TOKEN_RE.findall(query)
    if not tokens:
        return [query]

    # Variant 1: canonicalize known aliases token-by-token.
    canonical_tokens = [aliases.get(t.lower(), t) for t in tokens]
    canonical_query = " ".join(canonical_tokens)

    variants = [query]
    if canonical_query != query and canonical_query not in variants:
        variants.append(canonical_query)

    # Variant 2: append matched canonicals as an OR-style hint (helps both FTS and embedding).
    extras = sorted({c for t, c in zip(tokens, canonical_tokens) if c.lower() != t.lower()})
    if extras:
        boosted = query + " " + " ".join(extras)
        if boosted not in variants:
            variants.append(boosted)

    return variants[:max_variants]
