from __future__ import annotations

import sqlite3

from .embed import EMBEDDING_VERSION, embed


def _embed_for(*parts: str) -> bytes:
    return embed(" ".join(p for p in parts if p))


def _ensure_patch(conn: sqlite3.Connection, patch_id: str | None) -> None:
    if patch_id is None:
        return
    conn.execute("INSERT OR IGNORE INTO patches(id) VALUES (?)", (patch_id,))


def add_fact(
    conn: sqlite3.Connection,
    topic: str,
    body: str,
    source_id: int | None = None,
    patch_id: str | None = None,
    confidence: str = "reported",
) -> int:
    _ensure_patch(conn, patch_id)
    cur = conn.execute(
        """INSERT INTO facts(topic, body, confidence, source_id, patch_id, embedding_version)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (topic, body, confidence, source_id, patch_id, EMBEDDING_VERSION),
    )
    fact_id = cur.lastrowid
    conn.execute(
        "INSERT INTO vec_facts(id, embedding) VALUES (?, ?)",
        (fact_id, _embed_for(topic, body)),
    )
    conn.commit()
    return fact_id


def add_artifact(
    conn: sqlite3.Connection,
    name: str,
    kind: str,
    body: str,
    source_id: int | None = None,
    patch_id: str | None = None,
) -> int:
    _ensure_patch(conn, patch_id)
    cur = conn.execute(
        """INSERT INTO artifacts(name, kind, body, source_id, patch_id, embedding_version)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, kind, body, source_id, patch_id, EMBEDDING_VERSION),
    )
    aid = cur.lastrowid
    conn.execute(
        "INSERT INTO vec_artifacts(id, embedding) VALUES (?, ?)",
        (aid, _embed_for(name, body)),
    )
    conn.commit()
    return aid


def upsert_build_artifact(
    conn: sqlite3.Connection,
    name: str,
    body: str,
    source_id: int | None = None,
    patch_id: str | None = None,
) -> tuple[int, str]:
    """Insert-or-update a build artifact keyed on (name, kind='build', source_id).

    Why builds need this and facts don't: build artifacts evolve. Re-running
    `d4_ingest_guide` on the same URL after a Maxroll author updates the guide
    should REPLACE the body, not duplicate the row. Cosine-dedup at 0.92
    (designed for facts) is wrong for builds — two near-identical builds may
    legitimately co-exist; an updated build at the same identity should not.

    Identity tuple: (name, kind='build', source_id). When source_id is None
    we fall back to (name, kind='build') so manual seeds also dedupe.

    Returns (artifact_id, action) where action ∈ {"inserted", "updated"}.
    """
    _ensure_patch(conn, patch_id)

    if source_id is not None:
        existing = conn.execute(
            """SELECT id FROM artifacts
               WHERE name = ? AND kind = 'build' AND source_id = ?
               ORDER BY id DESC LIMIT 1""",
            (name, source_id),
        ).fetchone()
    else:
        existing = conn.execute(
            """SELECT id FROM artifacts
               WHERE name = ? AND kind = 'build' AND source_id IS NULL
               ORDER BY id DESC LIMIT 1""",
            (name,),
        ).fetchone()

    if existing is not None:
        aid = existing["id"]
        conn.execute(
            """UPDATE artifacts SET body = ?, patch_id = ?, embedding_version = ?
               WHERE id = ?""",
            (body, patch_id, EMBEDDING_VERSION, aid),
        )
        # Re-embed: delete the old vec row, insert the new one
        conn.execute("DELETE FROM vec_artifacts WHERE id = ?", (aid,))
        conn.execute(
            "INSERT INTO vec_artifacts(id, embedding) VALUES (?, ?)",
            (aid, _embed_for(name, body)),
        )
        conn.commit()
        return aid, "updated"

    aid = add_artifact(conn, name=name, kind="build", body=body, source_id=source_id, patch_id=patch_id)
    return aid, "inserted"


def add_heuristic(
    conn: sqlite3.Connection,
    topic: str,
    rule: str,
    source_id: int | None = None,
) -> int:
    cur = conn.execute(
        """INSERT INTO heuristics(topic, rule, source_id, embedding_version)
           VALUES (?, ?, ?, ?)""",
        (topic, rule, source_id, EMBEDDING_VERSION),
    )
    hid = cur.lastrowid
    conn.execute(
        "INSERT INTO vec_heuristics(id, embedding) VALUES (?, ?)",
        (hid, _embed_for(topic, rule)),
    )
    conn.commit()
    return hid


def add_lesson(conn: sqlite3.Connection, topic: str, body: str) -> int:
    cur = conn.execute(
        """INSERT INTO lessons(topic, body, embedding_version)
           VALUES (?, ?, ?)""",
        (topic, body, EMBEDDING_VERSION),
    )
    lid = cur.lastrowid
    conn.execute(
        "INSERT INTO vec_lessons(id, embedding) VALUES (?, ?)",
        (lid, _embed_for(topic, body)),
    )
    conn.commit()
    return lid


def update_fact_body(conn: sqlite3.Connection, fact_id: int, body: str) -> None:
    row = conn.execute("SELECT topic FROM facts WHERE id = ?", (fact_id,)).fetchone()
    if row is None:
        raise KeyError(f"no fact with id {fact_id}")
    conn.execute("UPDATE facts SET body = ? WHERE id = ?", (body, fact_id))
    conn.execute("DELETE FROM vec_facts WHERE id = ?", (fact_id,))
    conn.execute(
        "INSERT INTO vec_facts(id, embedding) VALUES (?, ?)",
        (fact_id, _embed_for(row["topic"], body)),
    )
    conn.commit()
