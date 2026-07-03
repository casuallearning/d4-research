from __future__ import annotations

import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .db import REPO_ROOT

SOURCES_DIR = REPO_ROOT / "data" / "sources"


def add_source(
    conn: sqlite3.Connection,
    url: str | None,
    raw_text: str,
    source_type: str,
    fetched_at: str | None = None,
) -> int:
    """Persist raw_text under data/sources/<sha256>.txt and upsert a row in `sources`.

    Returns the source_id. Idempotent on repeated calls with the same raw_text.
    """
    sha = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    path = SOURCES_DIR / f"{sha}.txt"
    if not path.exists():
        path.write_text(raw_text, encoding="utf-8")

    fetched_at = fetched_at or datetime.now(timezone.utc).isoformat()

    row = conn.execute("SELECT id FROM sources WHERE sha256 = ?", (sha,)).fetchone()
    if row is not None:
        return row["id"]

    cur = conn.execute(
        "INSERT INTO sources(url, fetched_at, sha256, source_type) VALUES (?, ?, ?, ?)",
        (url, fetched_at, sha, source_type),
    )
    conn.commit()
    return cur.lastrowid
