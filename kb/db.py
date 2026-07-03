from __future__ import annotations

import sqlite3
from pathlib import Path

import sqlite_vec

if not hasattr(sqlite3.Connection, "enable_load_extension"):
    raise RuntimeError(
        "Your Python's sqlite3 was built without --enable-loadable-sqlite-extensions "
        "(common on macOS python.org installer). Use Homebrew Python "
        "(brew install python@3.14) or another build with extension loading enabled."
    )

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"
DEFAULT_DB = REPO_ROOT / "d4_kb.db"


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    """Open the d4_kb.db, load sqlite-vec, bootstrap schema if absent."""
    db_path = Path(path) if path else DEFAULT_DB
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 3000")

    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)

    _bootstrap_schema(conn)
    return conn


def _bootstrap_schema(conn: sqlite3.Connection) -> None:
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_meta'"
    ).fetchone()
    if row is not None:
        return
    sql = SCHEMA_PATH.read_text()
    conn.executescript(sql)
    conn.commit()
