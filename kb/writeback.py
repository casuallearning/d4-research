"""Web-lookup write-back: turn an extracted web snippet into a fact, with embed-dedup.

dedup policy:
  - cosine ≥ 0.92  → skip insert, return the matching fact_id
  - cosine ≥ 0.85 + different patch_id → insert + supersede correction
  - else            → fresh insert with confidence='reported'
"""

from __future__ import annotations

import sqlite3
import struct

from .embed import EMBEDDING_DIM, embed
from .sources import add_source
from .writer import add_fact

DUPLICATE_THRESHOLD = 0.92
SUPERSEDE_THRESHOLD = 0.85


def _unpack_embedding(blob: bytes) -> list[float]:
    return list(struct.unpack(f"<{EMBEDDING_DIM}f", blob))


def _cosine(a: list[float], b: list[float]) -> float:
    # Both vectors are normalize_embeddings=True from bge-small, so dot product = cosine.
    return sum(x * y for x, y in zip(a, b))


def _nearest_fact(conn: sqlite3.Connection, qvec: bytes, top_k: int = 3) -> list[tuple[int, float, str | None]]:
    """Return [(fact_id, cosine_sim, patch_id), ...] for the top-k nearest existing facts."""
    rows = conn.execute(
        """SELECT id, embedding, distance FROM vec_facts
           WHERE embedding MATCH ?
           ORDER BY distance ASC
           LIMIT ?""",
        (qvec, top_k),
    ).fetchall()
    out: list[tuple[int, float, str | None]] = []
    qvec_floats = _unpack_embedding(qvec)
    for r in rows:
        fid = r["id"]
        vec_floats = _unpack_embedding(r["embedding"])
        sim = _cosine(qvec_floats, vec_floats)
        patch_row = conn.execute("SELECT patch_id FROM facts WHERE id = ?", (fid,)).fetchone()
        out.append((fid, sim, patch_row["patch_id"] if patch_row else None))
    return out


def write_web_finding(
    conn: sqlite3.Connection,
    *,
    query: str,
    url: str,
    extracted_text: str,
    source_type: str,
    patch_id: str | None = None,
) -> dict:
    """Insert a web finding as a fact (with dedup). Returns the action taken.

    Action shape:
      {"action": "skipped_duplicate", "fact_id": int, "similarity": float}
      {"action": "inserted", "fact_id": int}
      {"action": "inserted_supersede", "fact_id": int, "superseded_id": int}
    """
    body = extracted_text.strip()
    if not body:
        raise ValueError("extracted_text is empty")

    qvec = embed(body)

    matches = _nearest_fact(conn, qvec, top_k=3)
    for existing_id, sim, existing_patch in matches:
        if sim >= DUPLICATE_THRESHOLD:
            return {"action": "skipped_duplicate", "fact_id": existing_id, "similarity": sim}

    source_id = add_source(conn, url=url, raw_text=extracted_text, source_type=source_type)
    new_id = add_fact(
        conn,
        topic=query,
        body=body,
        source_id=source_id,
        patch_id=patch_id,
        confidence="reported",
    )

    for existing_id, sim, existing_patch in matches:
        if sim >= SUPERSEDE_THRESHOLD and existing_patch != patch_id and patch_id is not None:
            conn.execute(
                """INSERT INTO corrections(target_table, target_id, correction_type, note, source_id)
                   VALUES ('facts', ?, 'supersede', ?, ?)""",
                (existing_id, f"superseded by fact {new_id} (sim={sim:.3f})", source_id),
            )
            conn.commit()
            return {"action": "inserted_supersede", "fact_id": new_id, "superseded_id": existing_id}

    return {"action": "inserted", "fact_id": new_id}
