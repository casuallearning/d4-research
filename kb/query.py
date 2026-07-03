"""Hybrid retrieval: FTS5 + sqlite-vec, fused via Reciprocal Rank Fusion.

Query expansion uses concepts.expand to canonicalize aliases (ww → Whirlwind),
then for each variant we run both an FTS5 BM25 query and a vector cosine query.
All resulting rank lists are fused by RRF (k=60). Final payload is intentionally
flat — `{type, id, topic, body}` — so the assistant cannot accidentally hedge
on canonical answers. Provenance lives behind d4_get(entry_type, id).
"""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from typing import Iterable

from .concepts import expand
from .embed import embed

RRF_K = 60
PER_QUERY_LIMIT = 50

TABLES = {
    "facts":      {"fts": "facts_fts",      "vec": "vec_facts",      "title": "topic", "body": "body"},
    "artifacts":  {"fts": "artifacts_fts",  "vec": "vec_artifacts",  "title": "name",  "body": "body"},
    "heuristics": {"fts": "heuristics_fts", "vec": "vec_heuristics", "title": "topic", "body": "rule"},
    "lessons":    {"fts": "lessons_fts",    "vec": "vec_lessons",    "title": "topic", "body": "body"},
}

# Strip FTS-meaningful punctuation from user queries so we don't hand bad syntax to MATCH.
_FTS_SAFE = re.compile(r"[^\w\s'\-]+")


def _fts_query(text: str) -> str:
    """Sanitize a user query for FTS5 MATCH. We OR the tokens — wider recall,
    RRF handles ranking."""
    cleaned = _FTS_SAFE.sub(" ", text).strip()
    tokens = [t for t in cleaned.split() if t]
    if not tokens:
        return '""'
    return " OR ".join(f'"{t}"' for t in tokens)


def _fts_rank(conn: sqlite3.Connection, table_key: str, query: str, limit: int) -> list[int]:
    spec = TABLES[table_key]
    fts_q = _fts_query(query)
    rows = conn.execute(
        f"""SELECT rowid FROM {spec['fts']}
            WHERE {spec['fts']} MATCH ?
            ORDER BY bm25({spec['fts']}) ASC
            LIMIT ?""",
        (fts_q, limit),
    ).fetchall()
    return [r["rowid"] for r in rows]


def _vec_rank(conn: sqlite3.Connection, table_key: str, query: str, limit: int) -> list[int]:
    spec = TABLES[table_key]
    qvec = embed(query)
    rows = conn.execute(
        f"""SELECT id FROM {spec['vec']}
            WHERE embedding MATCH ?
            ORDER BY distance ASC
            LIMIT ?""",
        (qvec, limit),
    ).fetchall()
    return [r["id"] for r in rows]


def _rrf_fuse(rank_lists: Iterable[list[int]], k: int = RRF_K) -> list[tuple[int, float]]:
    scores: dict[int, float] = defaultdict(float)
    for ranks in rank_lists:
        for pos, rid in enumerate(ranks):
            scores[rid] += 1.0 / (k + pos + 1)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


def _hydrate(conn: sqlite3.Connection, table_key: str, ids: list[int]) -> dict[int, dict]:
    if not ids:
        return {}
    spec = TABLES[table_key]
    placeholders = ",".join("?" * len(ids))
    rows = conn.execute(
        f"SELECT id, {spec['title']} AS title, {spec['body']} AS body FROM {table_key} WHERE id IN ({placeholders})",
        ids,
    ).fetchall()
    return {
        r["id"]: {"type": _singularize(table_key), "id": r["id"], "topic": r["title"], "body": r["body"]}
        for r in rows
    }


def _singularize(table: str) -> str:
    return {"facts": "fact", "artifacts": "artifact", "heuristics": "heuristic", "lessons": "lesson"}[table]


def hybrid_search(
    conn: sqlite3.Connection,
    query: str,
    tables: list[str] | None = None,
    limit: int = 10,
    filters: dict | None = None,  # reserved for future {include_discoveries, class, patch}
) -> list[dict]:
    """Run hybrid (FTS5 + vector) search over the given tables, RRF-fused."""
    tables = tables or list(TABLES.keys())
    variants = expand(conn, query)

    rank_lists: list[list[int]] = []
    table_for_id: dict[int, str] = {}

    for table_key in tables:
        for v in variants:
            for ids in (
                _fts_rank(conn, table_key, v, PER_QUERY_LIMIT),
                _vec_rank(conn, table_key, v, PER_QUERY_LIMIT),
            ):
                # Tag IDs with their table to keep namespaces separate during fusion.
                tagged = [_pack(table_key, i) for i in ids]
                rank_lists.append(tagged)

    fused = _rrf_fuse(rank_lists)

    # Hydrate top-N per table, then re-merge in fused order.
    by_table: dict[str, list[int]] = defaultdict(list)
    fused_order: list[tuple[str, int]] = []
    for packed, _score in fused:
        table_key, rid = _unpack(packed)
        by_table[table_key].append(rid)
        fused_order.append((table_key, rid))
        if len(fused_order) >= limit * len(tables):
            break

    hydrated_by_table = {tk: _hydrate(conn, tk, rids) for tk, rids in by_table.items()}

    out: list[dict] = []
    seen: set[tuple[str, int]] = set()
    for table_key, rid in fused_order:
        if (table_key, rid) in seen:
            continue
        seen.add((table_key, rid))
        row = hydrated_by_table.get(table_key, {}).get(rid)
        if row is not None:
            out.append(row)
        if len(out) >= limit:
            break
    return out


# Pack/unpack table tag into an int so RRF dict keys stay hashable scalars.
_TABLE_INDEX = {tk: i for i, tk in enumerate(TABLES.keys())}
_INDEX_TABLE = {i: tk for tk, i in _TABLE_INDEX.items()}
_SHIFT = 1 << 32


def _pack(table_key: str, rid: int) -> int:
    return _TABLE_INDEX[table_key] * _SHIFT + rid


def _unpack(packed: int) -> tuple[str, int]:
    return _INDEX_TABLE[packed // _SHIFT], packed % _SHIFT
