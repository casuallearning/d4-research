"""Tests for build spec loader."""

from __future__ import annotations

import json

import pytest

from kb.build import Build
from kb.builds.loader import list_specs, load_spec, save_spec, spec_path
from kb.sim.engine import simulate_from_build
from kb.sim.formula import Scenario


def test_list_specs_includes_phil():
    assert "phil_ww_barb" in list_specs()


def test_load_spec_returns_dict_with_required_keys():
    spec = load_spec("phil_ww_barb")
    assert isinstance(spec, dict)
    assert spec.get("class") == "Barbarian"
    assert isinstance(spec.get("items"), list)
    # 12 gear slots + the Talisman_Seal item (the JSON-refreshed spec
    # carries the seal as an item row; PR #50)
    assert len(spec["items"]) == 13


def test_load_spec_accepts_extension_or_stem():
    a = load_spec("phil_ww_barb")
    b = load_spec("phil_ww_barb.json")
    assert a == b


def test_load_spec_unknown_raises():
    with pytest.raises(FileNotFoundError):
        load_spec("does_not_exist")


def test_loaded_spec_simulates():
    spec = load_spec("phil_ww_barb")
    s = Scenario(target_crit=True, target_vulnerable=True, target_overpower=True)
    out = simulate_from_build(spec, s)
    assert out.total > 0  # post-fix: weapon-damage sentinel ensures non-zero


def test_loaded_spec_constructs_build_dataclass():
    spec = load_spec("phil_ww_barb")
    b = Build.from_dict(spec)
    assert b.class_ == "Barbarian"
    slots = {it.slot for it in b.items}
    assert "Weapon_Alt_Main" in slots
    assert "Weapon_Alt_Off" in slots


def test_save_spec_roundtrips(tmp_path, monkeypatch):
    """save_spec → load_spec → equality."""
    monkeypatch.setattr("kb.builds.loader._SPECS_DIR", tmp_path)
    sample = {"class": "Sorcerer", "items": [], "skills": [], "paragon_boards": [], "glyphs": {}}
    save_spec("test_build", sample)
    loaded = load_spec("test_build")
    assert loaded == sample


def test_spec_path_resolves_under_specs_dir():
    p = spec_path("phil_ww_barb")
    assert p.name == "phil_ww_barb.json"
    assert p.parent.name == "specs"
