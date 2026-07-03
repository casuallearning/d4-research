"""Discovery pages: mutable Phil-authored hypothesis notebooks with state lifecycle.

Lifecycle:
  hypothesis  → tested, debunked
  tested      → established, debunked
  established → (terminal)
  debunked    → (terminal)

History rows are written automatically by the discoveries_history_trg trigger
on body/state UPDATE.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

VALID_TRANSITIONS = {
    "hypothesis": {"tested", "debunked"},
    "tested": {"established", "debunked"},
    "established": set(),
    "debunked": set(),
}


def add_discovery(
    conn: sqlite3.Connection,
    title: str,
    hypothesis: str,
    body: str,
    class_: str | None = None,
    state: str = "hypothesis",
    related_facts: list[int] | None = None,
    related_artifacts: list[int] | None = None,
) -> int:
    if state not in VALID_TRANSITIONS:
        raise ValueError(f"invalid state {state!r}")
    cur = conn.execute(
        """INSERT INTO discoveries(title, class, hypothesis, body, state, related_facts, related_artifacts)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            title,
            class_,
            hypothesis,
            body,
            state,
            json.dumps(related_facts or []),
            json.dumps(related_artifacts or []),
        ),
    )
    conn.commit()
    return cur.lastrowid


def update_discovery(
    conn: sqlite3.Connection,
    discovery_id: int,
    body: str | None = None,
    state: str | None = None,
    related_facts: list[int] | None = None,
    related_artifacts: list[int] | None = None,
) -> None:
    row = conn.execute(
        "SELECT state FROM discoveries WHERE id = ?", (discovery_id,)
    ).fetchone()
    if row is None:
        raise KeyError(f"no discovery with id {discovery_id}")

    if state is not None:
        current = row["state"]
        if state not in VALID_TRANSITIONS:
            raise ValueError(f"invalid state {state!r}")
        if state != current and state not in VALID_TRANSITIONS[current]:
            raise ValueError(f"illegal transition: {current} → {state}")

    fields = []
    values: list = []
    if body is not None:
        fields.append("body = ?")
        values.append(body)
    if state is not None:
        fields.append("state = ?")
        values.append(state)
    if related_facts is not None:
        fields.append("related_facts = ?")
        values.append(json.dumps(related_facts))
    if related_artifacts is not None:
        fields.append("related_artifacts = ?")
        values.append(json.dumps(related_artifacts))
    if not fields:
        return

    fields.append("updated_at = ?")
    values.append(datetime.now(timezone.utc).isoformat())
    values.append(discovery_id)

    conn.execute(
        f"UPDATE discoveries SET {', '.join(fields)} WHERE id = ?",
        values,
    )
    conn.commit()


def get_discovery(conn: sqlite3.Connection, discovery_id: int) -> dict | None:
    row = conn.execute(
        "SELECT * FROM discoveries WHERE id = ?", (discovery_id,)
    ).fetchone()
    if row is None:
        return None
    return _row_to_dict(row)


def list_discoveries(
    conn: sqlite3.Connection,
    class_: str | None = None,
    state: str | None = None,
    topic: str | None = None,
) -> list[dict]:
    where = []
    params: list = []
    if class_:
        where.append("class = ?")
        params.append(class_)
    if state:
        where.append("state = ?")
        params.append(state)
    if topic:
        where.append("(title LIKE ? OR hypothesis LIKE ? OR body LIKE ?)")
        like = f"%{topic}%"
        params.extend([like, like, like])

    sql = "SELECT * FROM discoveries"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY updated_at DESC"

    return [_row_to_dict(r) for r in conn.execute(sql, params).fetchall()]


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["related_facts"] = json.loads(d.get("related_facts") or "[]")
    d["related_artifacts"] = json.loads(d.get("related_artifacts") or "[]")
    return d
