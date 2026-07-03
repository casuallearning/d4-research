"""Load build spec JSON files from kb/builds/specs/.

Specs are the canonical source-of-truth for a build's gear state. Edit the
JSON directly with the Edit tool — never hand-modify a Python override.
"""

from __future__ import annotations

import json
from pathlib import Path

_SPECS_DIR = Path(__file__).parent / "specs"


def spec_path(name: str) -> Path:
    """Resolve `name` to a spec JSON path. `name` may be the bare stem
    (e.g. 'phil_ww_barb') or include the .json extension."""
    if not name.endswith(".json"):
        name = f"{name}.json"
    return _SPECS_DIR / name


def load_spec(name: str) -> dict:
    """Load a build spec by name. Returns the build dict ready for
    `Build.from_dict` / `simulate_from_build`."""
    p = spec_path(name)
    if not p.exists():
        raise FileNotFoundError(f"build spec not found: {p}")
    return json.loads(p.read_text())


def save_spec(name: str, build: dict) -> Path:
    """Write a build dict to a spec JSON. Used for canonical real-gear
    corrections only — theorycraft iterations stay in-memory."""
    p = spec_path(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(build, indent=2))
    return p


def list_specs() -> list[str]:
    """Return names (without .json extension) of all available specs."""
    if not _SPECS_DIR.exists():
        return []
    return sorted(p.stem for p in _SPECS_DIR.glob("*.json"))
