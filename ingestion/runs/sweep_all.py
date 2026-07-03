"""Sweep trusted sources → extract → embed-dedupe → write to KB.

Usage:
  python ingestion/runs/sweep_all.py --source maxroll --patch loh_1.0 [--dry-run]
  python ingestion/runs/sweep_all.py --source all --patch loh_1.0

Dry-run writes proposed entries to ingestion/pending/sweep_<ts>/<source>.jsonl
for human review. Without --dry-run, entries are committed via writer/writeback.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

from kb.db import REPO_ROOT, connect
from kb.embed import EMBEDDING_DIM, embed
from kb.extract import extract_entries
from kb.scrape import http_client
from kb.scrape import fextralife as fextralife_scraper
from kb.scrape import icy_veins as icy_veins_scraper
from kb.scrape import maxroll as maxroll_scraper
from kb.scrape import patch_notes as patch_notes_scraper
from kb.sources import add_source
from kb.writer import add_artifact, add_fact, add_heuristic

PENDING_DIR = REPO_ROOT / "ingestion" / "pending"
DUPLICATE_THRESHOLD = 0.92

SOURCES = {
    "maxroll": (maxroll_scraper.iter_guides, "maxroll_guide"),
    "icy_veins": (icy_veins_scraper.iter_guides, "icy_veins_guide"),
    "fextralife": (fextralife_scraper.iter_pages, "wiki"),
    "patch_notes": (patch_notes_scraper.iter_patches, "patch_notes"),
}


def _unpack(blob: bytes) -> list[float]:
    return list(struct.unpack(f"<{EMBEDDING_DIM}f", blob))


def _is_duplicate(conn, body: str) -> bool:
    qvec = embed(body)
    rows = conn.execute(
        "SELECT embedding FROM vec_facts WHERE embedding MATCH ? ORDER BY distance ASC LIMIT 1",
        (qvec,),
    ).fetchall()
    if not rows:
        return False
    qf = _unpack(qvec)
    ef = _unpack(rows[0]["embedding"])
    sim = sum(a * b for a, b in zip(qf, ef))
    return sim >= DUPLICATE_THRESHOLD


def _commit_entry(conn, entry: dict, source_id: int, patch_id: str | None) -> str:
    et = entry.get("type")
    confidence = entry.get("confidence", "reported")
    if et == "fact":
        topic = entry.get("topic") or "(untitled)"
        body = entry.get("body") or ""
        if not body or _is_duplicate(conn, body):
            return "skipped"
        add_fact(conn, topic=topic, body=body, source_id=source_id, patch_id=patch_id, confidence=confidence)
        return "fact"
    if et == "artifact":
        name = entry.get("name") or "(untitled)"
        kind = entry.get("kind") or "build"
        body = entry.get("body") or ""
        if not body:
            return "skipped"
        add_artifact(conn, name=name, kind=kind, body=body, source_id=source_id, patch_id=patch_id)
        return "artifact"
    if et == "heuristic":
        topic = entry.get("topic") or "(untitled)"
        rule = entry.get("rule") or ""
        if not rule:
            return "skipped"
        add_heuristic(conn, topic=topic, rule=rule, source_id=source_id)
        return "heuristic"
    return "skipped"


async def run_one_source(name: str, patch_id: str | None, dry_run: bool) -> dict:
    iter_fn, source_type = SOURCES[name]
    counts = {"pages": 0, "extracted": 0, "fact": 0, "artifact": 0, "heuristic": 0, "skipped": 0}
    pending_subdir = None
    if dry_run:
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        pending_subdir = PENDING_DIR / f"sweep_{ts}"
        pending_subdir.mkdir(parents=True, exist_ok=True)
        outfile = pending_subdir / f"{name}.jsonl"
    else:
        outfile = None

    conn = connect() if not dry_run else None

    async with await http_client() as client:
        async for page in iter_fn(client):
            counts["pages"] += 1
            try:
                entries = extract_entries(page.markdown, source_url=page.url, patch_id=patch_id)
            except Exception as e:
                print(f"[{name}] extract failed for {page.url}: {e}")
                continue
            counts["extracted"] += len(entries)
            if dry_run:
                with outfile.open("a") as f:
                    for e in entries:
                        f.write(json.dumps({"url": page.url, **e}) + "\n")
            else:
                source_id = add_source(conn, url=page.url, raw_text=page.markdown, source_type=source_type)
                for entry in entries:
                    kind = _commit_entry(conn, entry, source_id, patch_id)
                    counts[kind] = counts.get(kind, 0) + 1

    if conn is not None:
        conn.close()

    return {"source": name, "dry_run": dry_run, "pending_dir": str(pending_subdir) if pending_subdir else None, "counts": counts}


async def _main_async(sources: list[str], patch_id: str | None, dry_run: bool) -> list[dict]:
    return [await run_one_source(s, patch_id, dry_run) for s in sources]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, help=f"one of {list(SOURCES.keys())} or 'all'")
    p.add_argument("--patch", default=None, help="patch_id tag for provenance (e.g. loh_1.0)")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    sources = list(SOURCES.keys()) if args.source == "all" else [args.source]
    for s in sources:
        if s not in SOURCES:
            raise SystemExit(f"unknown source: {s}")

    results = asyncio.run(_main_async(sources, args.patch, args.dry_run))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
