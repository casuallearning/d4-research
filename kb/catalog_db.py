"""SQLite catalog tables — hybrid query layer over the in-memory catalog.

Why hybrid: the aggregator's hot path (per-affix walk during sim) uses the
in-memory dict from `kb.maxroll_catalog` because it's O(1) and avoids per-call
SQL roundtrips. SQL tables here exist for query-heavy operations:

- "All Barb-eligible Helms with [%x|] in desc, ranked by max-roll value"
- "All paragon nodes that contribute to additive bucket vs multiplicative"
- "All aspects whose desc mentions 'per Fury'"

These are the queries the optimizer + template generator + ad-hoc theorycraft
need. Cleaner than scanning 11k items in Python every time.

Bootstrap: tables are created lazily on first use (`ensure_catalog_tables`).
Population: `populate_catalog_tables(conn, force=False)` reads the in-memory
catalog and writes structured rows. Refresh after `d4_maxroll_sync`.

Caching: tables version-tagged with the Maxroll data version (from
`mc.maxroll_status()['version']`). `populate_catalog_tables` is a no-op if
the version matches what's already loaded.
"""

from __future__ import annotations

import json
import re
import sqlite3
from typing import Any

from . import maxroll_catalog as mc


_SCHEMA_VERSION = 1  # bump when changing column shapes

_CATALOG_SCHEMA = """
CREATE TABLE IF NOT EXISTS catalog_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE IF NOT EXISTS catalog_items (
    item_id TEXT PRIMARY KEY,
    name TEXT,
    item_type TEXT,
    magic_type INTEGER,
    class_filter_barb INTEGER,
    class_filter_sorc INTEGER,
    class_filter_druid INTEGER,
    class_filter_rogue INTEGER,
    class_filter_necro INTEGER,
    class_filter_spiritborn INTEGER,
    class_filter_paladin INTEGER,
    class_filter_warlock INTEGER,
    raw_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_items_name ON catalog_items(name);
CREATE INDEX IF NOT EXISTS idx_items_type ON catalog_items(item_type);

CREATE TABLE IF NOT EXISTS catalog_affixes (
    affix_id TEXT PRIMARY KEY,
    name_prefix TEXT,
    affix_type INTEGER,
    category INTEGER,
    desc TEXT,
    desc_has_xmult INTEGER,        -- 1 if desc has [%x|] marker
    desc_has_per_resource INTEGER, -- 1 if desc has 'per Fury|Spirit|Mana|...'
    desc_has_per_stack INTEGER,    -- 1 if desc has 'per stack' / 'each stack'
    class_filter_barb INTEGER,
    class_filter_sorc INTEGER,
    class_filter_druid INTEGER,
    class_filter_rogue INTEGER,
    class_filter_necro INTEGER,
    class_filter_spiritborn INTEGER,
    class_filter_paladin INTEGER,
    class_filter_warlock INTEGER,
    item_labels TEXT,              -- comma-joined
    raw_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_affixes_xmult ON catalog_affixes(desc_has_xmult);
CREATE INDEX IF NOT EXISTS idx_affixes_per_resource ON catalog_affixes(desc_has_per_resource);
CREATE INDEX IF NOT EXISTS idx_affixes_per_stack ON catalog_affixes(desc_has_per_stack);

CREATE TABLE IF NOT EXISTS catalog_paragon_nodes (
    node_id TEXT PRIMARY KEY,
    name TEXT,
    rarity INTEGER,
    tags TEXT,                     -- comma-joined
    raw_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_paragon_rarity ON catalog_paragon_nodes(rarity);

CREATE TABLE IF NOT EXISTS catalog_glyphs (
    glyph_id TEXT PRIMARY KEY,
    name TEXT,
    rarity INTEGER,
    class_filter_barb INTEGER,
    class_filter_sorc INTEGER,
    class_filter_druid INTEGER,
    class_filter_rogue INTEGER,
    class_filter_necro INTEGER,
    class_filter_spiritborn INTEGER,
    class_filter_paladin INTEGER,
    class_filter_warlock INTEGER,
    raw_json TEXT
);

CREATE TABLE IF NOT EXISTS catalog_item_sets (
    set_id TEXT PRIMARY KEY,
    name TEXT,
    raw_json TEXT
);
"""


_XMULT_PAT = re.compile(r"\[Affix_Value_\d+(?:\*\d+)?\s*\|\s*\d?%x\s*\|", re.IGNORECASE)
_PER_RESOURCE_PAT = re.compile(r"per\s+(?:point\s+of\s+)?(Fury|Spirit|Mana|Essence|Energy|Will)", re.IGNORECASE)
_PER_STACK_PAT = re.compile(r"per\s+stack|each\s+stack|per\s+\w+\s+(?:charge|orb|combo)", re.IGNORECASE)


def ensure_catalog_tables(conn: sqlite3.Connection) -> None:
    """Create catalog_* tables if they don't exist. Safe to call repeatedly."""
    conn.executescript(_CATALOG_SCHEMA)
    conn.commit()


def _classfilter_cols(class_filter) -> dict:
    """Map a [bool×8] classFilter list to per-class int columns.

    GROUND-TRUTHED 2026-05-08 by checking Resource_Cost_Reduction_<Class>
    affixes which have unambiguous single-class filters:
      Index 0 = Sorcerer
      Index 1 = Druid
      Index 2 = Barbarian
      Index 3 = Rogue
      Index 4 = Necromancer
      Index 5 = Spiritborn
      Index 6 = Paladin (LoH 3.0)
      Index 7 = Warlock (LoH 3.0)

    Earlier mapping had Barb/Necro swapped — fixed.
    """
    if not isinstance(class_filter, list) or len(class_filter) < 8:
        return {f"class_filter_{c}": 1 for c in
                ("sorc", "druid", "barb", "rogue", "necro", "spiritborn", "paladin", "warlock")}
    return {
        "class_filter_sorc":       int(bool(class_filter[0])),
        "class_filter_druid":      int(bool(class_filter[1])),
        "class_filter_barb":       int(bool(class_filter[2])),
        "class_filter_rogue":      int(bool(class_filter[3])),
        "class_filter_necro":      int(bool(class_filter[4])),
        "class_filter_spiritborn": int(bool(class_filter[5])),
        "class_filter_paladin":    int(bool(class_filter[6])),
        "class_filter_warlock":    int(bool(class_filter[7])),
    }


def populate_catalog_tables(conn: sqlite3.Connection, force: bool = False) -> dict:
    """Read the in-memory catalog and write structured rows.

    Returns a summary dict: {items: N, affixes: N, ...}.
    No-op if catalog version matches the loaded version (unless force=True).
    """
    ensure_catalog_tables(conn)

    catalog_version = mc._data().get("version", "unknown")
    if not force:
        row = conn.execute(
            "SELECT value FROM catalog_meta WHERE key = 'data_version'"
        ).fetchone()
        if row and row["value"] == str(catalog_version):
            return {"status": "already loaded", "version": catalog_version}

    # Wipe + repopulate
    conn.execute("DELETE FROM catalog_items")
    conn.execute("DELETE FROM catalog_affixes")
    conn.execute("DELETE FROM catalog_paragon_nodes")
    conn.execute("DELETE FROM catalog_glyphs")
    conn.execute("DELETE FROM catalog_item_sets")

    summary = {}
    summary["items"] = _populate_items(conn)
    summary["affixes"] = _populate_affixes(conn)
    summary["paragon_nodes"] = _populate_paragon_nodes(conn)
    summary["glyphs"] = _populate_glyphs(conn)
    summary["item_sets"] = _populate_item_sets(conn)

    conn.execute(
        "INSERT OR REPLACE INTO catalog_meta(key, value) VALUES (?, ?)",
        ("data_version", str(catalog_version)),
    )
    conn.execute(
        "INSERT OR REPLACE INTO catalog_meta(key, value) VALUES (?, ?)",
        ("schema_version", str(_SCHEMA_VERSION)),
    )
    conn.commit()
    summary["version"] = catalog_version
    summary["status"] = "populated"
    return summary


def _populate_items(conn: sqlite3.Connection) -> int:
    n = 0
    for item_id, item in mc._data().get("items", {}).items():
        if not isinstance(item, dict):
            continue
        cf = _classfilter_cols(item.get("classFilter"))
        conn.execute(
            "INSERT OR REPLACE INTO catalog_items "
            "(item_id, name, item_type, magic_type, "
            " class_filter_barb, class_filter_sorc, class_filter_druid, class_filter_rogue, "
            " class_filter_necro, class_filter_spiritborn, class_filter_paladin, class_filter_warlock, "
            " raw_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                item_id, item.get("name"), item.get("type"), item.get("magicType"),
                cf["class_filter_barb"], cf["class_filter_sorc"], cf["class_filter_druid"], cf["class_filter_rogue"],
                cf["class_filter_necro"], cf["class_filter_spiritborn"], cf["class_filter_paladin"], cf["class_filter_warlock"],
                json.dumps(item, ensure_ascii=False),
            ),
        )
        n += 1
    return n


def _populate_affixes(conn: sqlite3.Connection) -> int:
    n = 0
    for aff_id, aff in mc._data().get("affixes", {}).items():
        if not isinstance(aff, dict):
            continue
        desc = aff.get("desc") or ""
        cf = _classfilter_cols(aff.get("classFilter"))
        item_labels = aff.get("itemLabels") or []
        conn.execute(
            "INSERT OR REPLACE INTO catalog_affixes "
            "(affix_id, name_prefix, affix_type, category, desc, "
            " desc_has_xmult, desc_has_per_resource, desc_has_per_stack, "
            " class_filter_barb, class_filter_sorc, class_filter_druid, class_filter_rogue, "
            " class_filter_necro, class_filter_spiritborn, class_filter_paladin, class_filter_warlock, "
            " item_labels, raw_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                aff_id, aff.get("prefix"), aff.get("affixType"), aff.get("category"),
                desc,
                int(bool(_XMULT_PAT.search(desc))),
                int(bool(_PER_RESOURCE_PAT.search(desc))),
                int(bool(_PER_STACK_PAT.search(desc))),
                cf["class_filter_barb"], cf["class_filter_sorc"], cf["class_filter_druid"], cf["class_filter_rogue"],
                cf["class_filter_necro"], cf["class_filter_spiritborn"], cf["class_filter_paladin"], cf["class_filter_warlock"],
                ",".join(str(x) for x in item_labels),
                json.dumps(aff, ensure_ascii=False),
            ),
        )
        n += 1
    return n


def _populate_paragon_nodes(conn: sqlite3.Connection) -> int:
    n = 0
    for node_id, node in mc._data().get("paragonNodes", {}).items():
        if not isinstance(node, dict):
            continue
        tags = node.get("tags") or []
        conn.execute(
            "INSERT OR REPLACE INTO catalog_paragon_nodes "
            "(node_id, name, rarity, tags, raw_json) VALUES (?,?,?,?,?)",
            (
                node_id, node.get("name"), node.get("rarity"),
                ",".join(tags),
                json.dumps(node, ensure_ascii=False),
            ),
        )
        n += 1
    return n


def _populate_glyphs(conn: sqlite3.Connection) -> int:
    n = 0
    for g_id, g in mc._data().get("paragonGlyphs", {}).items():
        if not isinstance(g, dict):
            continue
        cf = _classfilter_cols(g.get("classFilter"))
        conn.execute(
            "INSERT OR REPLACE INTO catalog_glyphs "
            "(glyph_id, name, rarity, "
            " class_filter_barb, class_filter_sorc, class_filter_druid, class_filter_rogue, "
            " class_filter_necro, class_filter_spiritborn, class_filter_paladin, class_filter_warlock, "
            " raw_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                g_id, g.get("name"), g.get("rarity"),
                cf["class_filter_barb"], cf["class_filter_sorc"], cf["class_filter_druid"], cf["class_filter_rogue"],
                cf["class_filter_necro"], cf["class_filter_spiritborn"], cf["class_filter_paladin"], cf["class_filter_warlock"],
                json.dumps(g, ensure_ascii=False),
            ),
        )
        n += 1
    return n


def _populate_item_sets(conn: sqlite3.Connection) -> int:
    n = 0
    for s_id, s in mc._data().get("itemSets", {}).items():
        if not isinstance(s, dict):
            continue
        conn.execute(
            "INSERT OR REPLACE INTO catalog_item_sets "
            "(set_id, name, raw_json) VALUES (?,?,?)",
            (s_id, s.get("name"), json.dumps(s, ensure_ascii=False)),
        )
        n += 1
    return n


# --- Query helpers (the actual user-facing API) ---


_CLASS_NAME_TO_COL = {
    "barb": "barb", "barbarian": "barb",
    "sorc": "sorc", "sorcerer": "sorc",
    "druid": "druid",
    "rogue": "rogue",
    "necro": "necro", "necromancer": "necro",
    "spiritborn": "spiritborn",
    "paladin": "paladin",
    "warlock": "warlock",
}


def _class_filter_col(class_: str) -> str:
    """Map class name (full or short, case-insensitive) to its column name."""
    short = _CLASS_NAME_TO_COL.get(class_.lower())
    if short is None:
        raise ValueError(f"unknown class {class_!r}. Valid: {sorted(set(_CLASS_NAME_TO_COL.values()))}")
    return f"class_filter_{short}"


def query_affixes_with_xmult(conn: sqlite3.Connection, class_: str | None = None,
                              limit: int = 50) -> list[dict]:
    """All affixes whose desc has [%x|] markers (multiplicative damage).

    Optional class_ filter restricts to affixes usable by that class.
    Returns list of {affix_id, desc, ...}.
    """
    where = ["desc_has_xmult = 1"]
    params: list[Any] = []
    if class_:
        col = _class_filter_col(class_)
        where.append(f"{col} = 1")
    sql = f"SELECT affix_id, name_prefix, desc FROM catalog_affixes WHERE {' AND '.join(where)} LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def query_affixes_with_per_resource(conn: sqlite3.Connection, resource: str | None = None,
                                     limit: int = 50) -> list[dict]:
    """Affixes whose desc has per-Fury/Spirit/Mana/etc patterns.

    Optional `resource` filter (e.g. 'Fury') refines via desc LIKE.
    """
    sql = "SELECT affix_id, desc FROM catalog_affixes WHERE desc_has_per_resource = 1"
    params: list[Any] = []
    if resource:
        sql += " AND desc LIKE ?"
        params.append(f"%per {resource}%")
        sql += " OR desc LIKE ?"
        params.append(f"%per point of {resource}%")
    sql += " LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def query_items_for_class(conn: sqlite3.Connection, class_: str,
                           item_type: str | None = None, limit: int = 100) -> list[dict]:
    """Items usable by class, optionally filtered by item_type (e.g. 'Helm', 'Amulet')."""
    col = _class_filter_col(class_)
    sql = f"SELECT item_id, name, item_type FROM catalog_items WHERE {col} = 1"
    params: list[Any] = []
    if item_type:
        sql += " AND item_type = ?"
        params.append(item_type)
    sql += " LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def query_paragon_nodes_with_tag(conn: sqlite3.Connection, tag: str, limit: int = 50) -> list[dict]:
    """Paragon nodes whose tag list contains the given tag."""
    rows = conn.execute(
        "SELECT node_id, name, rarity, tags FROM catalog_paragon_nodes "
        "WHERE tags LIKE ? LIMIT ?",
        (f"%{tag}%", limit),
    ).fetchall()
    return [dict(r) for r in rows]


def query_raw_json(conn: sqlite3.Connection, table: str, row_id: str) -> dict | None:
    """Fetch the full raw JSON for a row by ID. Useful for ad-hoc inspection."""
    pk_col = {
        "catalog_items": "item_id",
        "catalog_affixes": "affix_id",
        "catalog_paragon_nodes": "node_id",
        "catalog_glyphs": "glyph_id",
        "catalog_item_sets": "set_id",
    }.get(table)
    if pk_col is None:
        raise ValueError(f"unknown catalog table {table!r}")
    row = conn.execute(
        f"SELECT raw_json FROM {table} WHERE {pk_col} = ?", (row_id,)
    ).fetchone()
    if row is None:
        return None
    return json.loads(row["raw_json"])
