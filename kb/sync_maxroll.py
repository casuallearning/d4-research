"""Sync Maxroll's d4-tools data file (the underlying calculator data).

Source: https://assets-ng.maxroll.gg/d4-tools/game/data.min.json (~11 MB JSON)
Published per-patch by Maxroll, served via Cloudflare-cached public CDN.
Schema version is the ?376b600d-style query string; ETag also identifies the
build.

Local cache layout:
  data/maxroll/data.min.json       canonical JSON
  data/maxroll/data.min.json.etag  ETag from last successful fetch
  data/maxroll/last_sync.json      {"fetched_at", "etag", "bytes", "version"}
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .db import REPO_ROOT

DATA_URL = "https://assets-ng.maxroll.gg/d4-tools/game/data.min.json"
USER_AGENT = "d4research/0.1 (personal-use planner data sync; respectful ETag check)"

CACHE_DIR = REPO_ROOT / "data" / "maxroll"
ETAG_PATH = CACHE_DIR / "data.min.json.etag"
META_PATH = CACHE_DIR / "last_sync.json"

# Fixture-subset marker: the CI catalog fixture (tests/fixtures/maxroll_subset/)
# carries this sentinel so `catalog_is_subset()` can tell the derived slice apart
# from the real dump. Full-catalog census tests gate on the complete dump.
FIXTURE_MARKER_NAME = ".maxroll_fixture_subset"


def _resolve_data_path() -> Path:
    """Locate the Maxroll catalog dump.

    Order: explicit `D4_MAXROLL_DATA` env var (CI points this at the fixture) →
    the real gitignored sync at data/maxroll/data.min.json → the committed CI
    fixture slice at tests/fixtures/maxroll_subset/data.min.json → fall back to
    the real path (absent, so `DATA_PATH.exists()` is False and catalog tests
    self-skip). Sync always writes to the real path, never the fixture.
    """
    env = os.environ.get("D4_MAXROLL_DATA")
    if env:
        path = Path(env)
        if not path.exists():
            print(
                f"WARNING: D4_MAXROLL_DATA={env!r} is set but the file is "
                f"missing — catalog-gated tests will SKIP, not run.",
                file=sys.stderr,
            )
        return path
    real = CACHE_DIR / "data.min.json"
    if real.exists():
        return real
    fixture = REPO_ROOT / "tests" / "fixtures" / "maxroll_subset" / "data.min.json"
    if fixture.exists():
        return fixture
    return real


# Canonical local cache path (where sync writes); DATA_PATH may point at the
# fixture for read paths when the real dump is absent.
CACHE_PATH = CACHE_DIR / "data.min.json"
DATA_PATH = _resolve_data_path()


def catalog_is_subset() -> bool:
    """True when the resolved catalog is the curated CI slice, not the real dump."""
    return (DATA_PATH.parent / FIXTURE_MARKER_NAME).exists()


@dataclass
class SyncResult:
    action: str  # "downloaded" | "not_modified" | "no_local"
    etag: str | None
    bytes: int
    version: str | None
    fetched_at: str

    def to_dict(self) -> dict:
        return self.__dict__


def _read_local_etag() -> str | None:
    if ETAG_PATH.exists():
        return ETAG_PATH.read_text().strip() or None
    return None


def _write_meta(etag: str | None, n_bytes: int, version: str | None) -> str:
    fetched_at = datetime.now(timezone.utc).isoformat()
    META_PATH.write_text(
        json.dumps(
            {"fetched_at": fetched_at, "etag": etag, "bytes": n_bytes, "version": version},
            indent=2,
        )
    )
    return fetched_at


def sync(force: bool = False, timeout: float = 30.0) -> SyncResult:
    """Fetch the data file if remote ETag differs (or `force=True`).

    Returns a SyncResult describing what happened. On `not_modified`, the
    local file is unchanged.
    """
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    local_etag = None if force else _read_local_etag()

    headers = {"User-Agent": USER_AGENT}
    if local_etag:
        headers["If-None-Match"] = local_etag

    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(DATA_URL, headers=headers)

    if resp.status_code == 304:
        # Local copy is current.
        n_bytes = DATA_PATH.stat().st_size if DATA_PATH.exists() else 0
        version = _peek_version(DATA_PATH) if DATA_PATH.exists() else None
        fetched_at = _write_meta(local_etag, n_bytes, version)
        return SyncResult(
            action="not_modified",
            etag=local_etag,
            bytes=n_bytes,
            version=version,
            fetched_at=fetched_at,
        )

    resp.raise_for_status()
    # ETags are opaque tokens (may include W/ weak prefix and quoted values).
    # Save verbatim so If-None-Match matches on next request.
    new_etag = resp.headers.get("etag") or None

    # Schema-shape assertion: fail loud if Maxroll restructures the file.
    # We commit the new bytes only if the basic shape still parses.
    _validate_shape(resp.content)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_bytes(resp.content)
    if new_etag:
        ETAG_PATH.write_text(new_etag)
    version = _peek_version(CACHE_PATH)
    fetched_at = _write_meta(new_etag, len(resp.content), version)

    return SyncResult(
        action="downloaded",
        etag=new_etag,
        bytes=len(resp.content),
        version=version,
        fetched_at=fetched_at,
    )


REQUIRED_TOP_LEVEL_KEYS = {
    "version",
    "affixes",
    "items",
    "classes",
    "skills",
    "paragonBoards",
    "paragonNodes",
    "paragonGlyphs",
    "attributes",
    "attributeFormulas",
    "itemTypes",
    "temperingRecipes",
    "temperingGroups",
}


class MaxrollSchemaError(RuntimeError):
    pass


def _validate_shape(blob: bytes) -> None:
    """Parse + assert top-level keys exist. Raises MaxrollSchemaError loudly so
    a Maxroll restructure doesn't silently corrupt our local cache."""
    try:
        data = json.loads(blob)
    except json.JSONDecodeError as e:
        raise MaxrollSchemaError(f"downloaded blob is not valid JSON: {e}") from e
    if not isinstance(data, dict):
        raise MaxrollSchemaError(f"top-level shape is {type(data).__name__}, expected dict")
    missing = REQUIRED_TOP_LEVEL_KEYS - data.keys()
    if missing:
        raise MaxrollSchemaError(
            f"Maxroll data file missing expected top-level keys: {sorted(missing)}. "
            f"Schema may have changed — investigate before relying on the cached file."
        )
    # Spot-check a sample item to catch mid-level restructures.
    items = data["items"]
    if not isinstance(items, dict) or not items:
        raise MaxrollSchemaError("`items` is empty or not a dict")
    sample_key = next(iter(items))
    sample = items[sample_key]
    if not isinstance(sample, dict):
        raise MaxrollSchemaError(f"items entry {sample_key!r} is {type(sample).__name__}, expected dict")


def _peek_version(path: Path) -> str | None:
    """Read just the `version` field from the JSON without parsing the whole file."""
    try:
        with path.open("rb") as f:
            head = f.read(2048).decode("utf-8", errors="ignore")
        # The file starts with {"version":N,... — pull N out cheaply
        marker = '"version":'
        idx = head.find(marker)
        if idx < 0:
            return None
        rest = head[idx + len(marker):].lstrip()
        # version may be int or string; capture until comma
        end = rest.find(",")
        if end < 0:
            return None
        return rest[:end].strip().strip('"')
    except OSError:
        return None


def status() -> dict:
    """Read last_sync.json without doing any network call."""
    if META_PATH.exists():
        return json.loads(META_PATH.read_text())
    return {"fetched_at": None, "etag": None, "bytes": 0, "version": None}


if __name__ == "__main__":
    result = sync()
    print(json.dumps(result.to_dict(), indent=2))
