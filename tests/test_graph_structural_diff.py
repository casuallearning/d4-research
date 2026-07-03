"""Structure-level GameBalance differ (patch-day gap B).

The file-level cases drive `_diff_file` directly with synthetic JSON strings
(no git), so they run everywhere — no vendor clone needed. The family case
monkeypatches `_git`. A guarded real-data smoke test exercises the full
`diff_structural` against the vendor clone's own history when it is present.
"""

from __future__ import annotations

import json

import pytest

from kb.graph import structural_diff as sd


def _gam(entries: list[dict], root_extra: dict | None = None) -> str:
    """Minimal `.gam.json` payload: {ptData:[{tEntries:[...]}], ...}."""
    doc = {
        "__fileName__": "x.gam",
        "__type__": "GameBalanceDef",
        "ptData": [{"dwType": 0, "tEntries": entries}],
    }
    if root_extra:
        doc.update(root_extra)
    return json.dumps(doc)


def _entry(name: str, **fields) -> dict:
    return {"__type__": "E", "tHeader": {"szName": name}, **fields}


def test_byte_identical_is_null_result():
    raw = _gam([_entry("A", dwMaxTalentRanks=3)])
    d = sd._diff_file("T", raw, raw)
    assert d.changed is False
    assert d.details == [] and d.noise == [] and d.error is None


def test_added_entry():
    old = _gam([_entry("A"), _entry("B")])
    new = _gam([_entry("A"), _entry("B"), _entry("C")])
    d = sd._diff_file("T", old, new)
    assert d.changed is True
    assert any("entry count 2 -> 3" in x and "Δ+1" in x for x in d.details)
    assert any("named entries ADDED (1)" in x and "C" in x for x in d.details)


def test_removed_entry():
    old = _gam([_entry("A"), _entry("B"), _entry("C")])
    new = _gam([_entry("A"), _entry("B")])
    d = sd._diff_file("T", old, new)
    assert d.changed is True
    assert any("Δ-1" in x for x in d.details)
    assert any("named entries REMOVED (1)" in x and "C" in x for x in d.details)


def test_reshaped_entry_field_added():
    """Same names/count, but a NEW named field appears on entries — the
    talent-cut / restructure signal a value-only diff would miss."""
    old = _gam([_entry("A", dwMaxTalentRanks=3)])
    new = _gam([_entry("A", dwMaxTalentRanks=3, eShapeShiftForm=1)])
    d = sd._diff_file("T", old, new)
    assert d.changed is True
    assert any("entry fields ADDED" in x and "eShapeShiftForm" in x for x in d.details)
    # count/name unchanged -> those deltas must NOT appear
    assert not any("entry count" in x for x in d.details)


def test_value_only_change_is_collapsed_not_structural():
    """Bytes differ, shape byte-identical (a scalar tuned / id renumbered) ->
    NOT a structural delta. This is the PR #78 principle applied at structure
    level: an id renumber changes bytes, not shape."""
    old = _gam([_entry("A", dwMaxTalentRanks=3, snoPower=1170)])
    new = _gam([_entry("A", dwMaxTalentRanks=5, snoPower=1173)])  # tuning + renumber
    d = sd._diff_file("T", old, new)
    assert d.changed is False
    assert d.details == []
    assert any("value/tuning/id-renumber only" in n for n in d.noise)


def test_unk_hash_field_churn_collapsed():
    """d4data's `unk_<hash>` placeholder names churn between builds; a field-key
    delta made only of unk renames is collapsed to noise, never a shape delta."""
    old = _gam([_entry("A", unk_94e270e=1)])
    new = _gam([_entry("A", unk_ab12cd3=1)])  # same field, new hash name
    d = sd._diff_file("T", old, new)
    assert d.changed is False, "unk-hash rename must not read as a shape change"
    assert any("unknown-field" in n and "collapsed" in n for n in d.noise)


def test_unk_churn_does_not_mask_a_real_named_field():
    """A real named field added ALONGSIDE unk churn still reports the named
    change AND collapses the unk part — the negative control for the filter."""
    old = _gam([_entry("A", unk_94e270e=1)])
    new = _gam([_entry("A", unk_ab12cd3=1, eNewRealField=2)])
    d = sd._diff_file("T", old, new)
    assert d.changed is True
    assert any("entry fields ADDED" in x and "eNewRealField" in x for x in d.details)
    assert any("unknown-field" in n for n in d.noise)


def _sno_ref(name: str, raw: int) -> dict:
    """A DT_SNO reference slot (the ParagonBoard `arEntries` shape): the target
    lives in `name` (semantic), `__raw__` is the numeric SNO id (cascade churn)."""
    return {
        "__type__": "DT_SNO",
        "__raw__": raw,
        "__targetFileName__": f"base/meta/ParagonNode/{name}.pgn",
        "groupName": "ParagonNode",
        "name": name,
    }


def _pbd(slots: list) -> str:
    """A ParagonBoard `.pbd.json`: entries live in ROOT-level `arEntries`, not
    ptData/tEntries. Regression fixture for the schema-aware entry read."""
    return json.dumps({
        "__fileName__": "b.pbd",
        "__type__": "ParagonBoardDef",
        "nWidth": 21,
        "arEntries": slots,
    })


def _node(attr_name: str, eattr: int = 161) -> str:
    """A ParagonNode `.pgn.json`: a single object (no entry array). The granted
    attribute's semantic name lives in the `__eAttribute_name__` sidecar."""
    return json.dumps({
        "__fileName__": "n.pgn",
        "__type__": "ParagonNodeDef",
        "ptAttributes": [
            {"__type__": "AttributeSpecifier", "eAttribute": eattr,
             "__eAttribute_name__": attr_name},
        ],
    })


def test_board_arentries_is_read_not_just_tentries():
    """Root cause #2: boards store slots in root `arEntries`. Reading only
    ptData/tEntries reported entry_count=0 and went dark. A slot added to
    arEntries must register as an entry-count delta."""
    old = _pbd([None, _sno_ref("NodeA", 100)])
    new = _pbd([None, _sno_ref("NodeA", 100), _sno_ref("NodeB", 200)])
    d = sd._diff_file("Board", old, new)
    assert d.changed is True
    assert any("entry count 2 -> 3" in x for x in d.details)  # arEntries WAS read


def test_reference_retarget_surfaces():
    """Root cause #1: a slot repointed to a different node (DT_SNO `name`
    changes) is a STRUCTURAL retarget — the Warlock-board case in miniature."""
    old = _pbd([_sno_ref("OldTarget", 100)])
    new = _pbd([_sno_ref("NewTarget", 100)])
    d = sd._diff_file("Board", old, new)
    assert d.changed is True
    assert any("reference targets ADDED (1)" in x and "NewTarget" in x for x in d.details)
    assert any("reference targets REMOVED (1)" in x and "OldTarget" in x for x in d.details)


def test_reference_id_renumber_only_is_collapsed():
    """PR #78 negative control for references: a DT_SNO whose numeric `__raw__`
    id renumbers while its `name` is unchanged is the SAME semantic target — it
    must collapse to value-only, never surface as a retarget."""
    old = _pbd([_sno_ref("SameTarget", 100)])
    new = _pbd([_sno_ref("SameTarget", 999)])  # only the numeric id moved
    d = sd._diff_file("Board", old, new)
    assert d.changed is False, "an SNO id renumber with an unchanged name must collapse"
    assert any("value/tuning/id-renumber only" in n for n in d.noise)


def test_eattribute_sidecar_retarget_surfaces():
    """A node's granted attribute swapped (`__eAttribute_name__` changes) is a
    structural retarget — the Warlock_Rare_018 case."""
    old = _node("Warlock_Demonform_Damage_Bonus")
    new = _node("Resource_Max_Bonus")
    d = sd._diff_file("Node", old, new)
    assert d.changed is True
    assert any("Resource_Max_Bonus" in x for x in d.details)
    assert any("Warlock_Demonform_Damage_Bonus" in x for x in d.details)


def test_eattribute_id_renumber_with_same_name_is_collapsed():
    """PR #78 negative control for sidecars: the numeric `eAttribute` renumbers
    (the 3.1.0 cascade) but `__eAttribute_name__` is unchanged -> same semantic
    attribute, collapsed. This is why 217/222 modified nodes stay noise."""
    old = _node("Resource_Max_Bonus", eattr=1170)
    new = _node("Resource_Max_Bonus", eattr=1173)  # cascade renumber only
    d = sd._diff_file("Node", old, new)
    assert d.changed is False, "id renumber with an unchanged sidecar name must collapse"
    assert any("value/tuning/id-renumber only" in n for n in d.noise)


def test_root_key_added():
    old = _gam([_entry("A")])
    new = _gam([_entry("A")], root_extra={"ptPostprocessed": {}})
    d = sd._diff_file("T", old, new)
    assert d.changed is True
    assert any("root keys ADDED" in x and "ptPostprocessed" in x for x in d.details)


def test_file_added_and_removed():
    added = sd._diff_file("T", None, _gam([_entry("A")]))
    assert added.changed and "ADDED" in added.details[0]
    removed = sd._diff_file("T", _gam([_entry("A")]), None)
    assert removed.changed and "REMOVED" in removed.details[0]


def test_file_missing_at_both_refs_is_loud():
    d = sd._diff_file("T", None, None)
    assert d.changed is False
    assert d.error and "not found at either ref" in d.error


def test_unparseable_new_blob_errors_nonfatally():
    d = sd._diff_file("T", _gam([_entry("A")]), "{not valid json")
    assert d.error and "parse failed" in d.error


def _family_fake_git(name_status: str, blobs: dict):
    """Dispatching fake `_git`: name-status for `diff`, JSON blobs for `show`
    (keyed by (ref, path)), 'present' for `ls-tree`."""
    def fake(args):
        if args[0] == "diff":
            return name_status
        if args[0] == "show":
            ref, _, path = args[1].partition(":")
            return blobs[(ref, path)]
        if args[0] == "ls-tree":
            return "present\n"
        raise AssertionError(f"unexpected git call: {args}")
    return fake


def test_family_diff_classifies_modified_by_shape(monkeypatch):
    """Family diff: added/removed files are always structural; modified files
    are shape-classified — a genuinely RESHAPED file is listed, a value-only
    (tuning/id-renumber) file is collapsed to noise (the PR #78 rule)."""
    base = "json/base/meta/ParagonBoard"
    name_status = (
        f"A\t{base}/New_Board.prg.json\n"
        f"D\t{base}/Old_Board.prg.json\n"
        f"D\t{base}/Cut_Board.prg.json\n"
        f"M\t{base}/Reshaped_Board.prg.json\n"
        f"M\t{base}/Tuned_Board.prg.json\n"
    )
    blobs = {
        # reshaped: an entry appears
        ("old", f"{base}/Reshaped_Board.prg.json"): _gam([_entry("A")]),
        ("new", f"{base}/Reshaped_Board.prg.json"): _gam([_entry("A"), _entry("B")]),
        # tuned: only a scalar value changes -> value-only, collapsed
        ("old", f"{base}/Tuned_Board.prg.json"): _gam([_entry("A", snoPower=100)]),
        ("new", f"{base}/Tuned_Board.prg.json"): _gam([_entry("A", snoPower=103)]),
    }
    monkeypatch.setattr(sd, "_git", _family_fake_git(name_status, blobs))
    d = sd._diff_family("ParagonBoard/", base, "old", "new")
    assert d.changed is True
    assert any("files ADDED (1)" in x and "New_Board" in x for x in d.details)
    assert any("files REMOVED (2)" in x for x in d.details)
    assert any("files RESHAPED (1)" in x and "Reshaped_Board" in x for x in d.details)
    # the value-only modified file is collapsed, NOT listed as reshaped
    assert not any("Tuned_Board" in x for x in d.details)
    assert any("1 modified file(s) were value-only" in n for n in d.noise)
    assert any("file-count Δ-1" in x for x in d.details)  # +1 added, -2 removed


def test_family_only_value_churn_is_not_structural(monkeypatch):
    """A family whose only change is value/id-renumber churn across modified
    files is NOT a structural change — the 3.1.0 attr-ID cascade case."""
    base = "json/base/meta/ParagonNode"
    name_status = (
        f"M\t{base}/Node_A.pgn.json\n"
        f"M\t{base}/Node_B.pgn.json\n"
    )
    blobs = {
        ("old", f"{base}/Node_A.pgn.json"): _gam([_entry("A", v=1)]),
        ("new", f"{base}/Node_A.pgn.json"): _gam([_entry("A", v=2)]),
        ("old", f"{base}/Node_B.pgn.json"): _gam([_entry("B", v=1)]),
        ("new", f"{base}/Node_B.pgn.json"): _gam([_entry("B", v=9)]),
    }
    monkeypatch.setattr(sd, "_git", _family_fake_git(name_status, blobs))
    d = sd._diff_family("ParagonNode/", base, "old", "new")
    assert d.changed is False, "pure value churn must not read as structural"
    assert d.details == []
    assert any("2 modified file(s) were value-only" in n for n in d.noise)


def test_family_no_change_but_present_is_null_result(monkeypatch):
    calls = {"n": 0}

    def fake_git(args):
        calls["n"] += 1
        if args[0] == "diff":
            return ""  # no A/D/M
        return "json/base/meta/ParagonBoard/Some_Board.prg.json\n"  # ls-tree: present

    monkeypatch.setattr(sd, "_git", fake_git)
    d = sd._diff_family("ParagonBoard/", "json/base/meta/ParagonBoard", "old", "new")
    assert d.changed is False and d.error is None and d.details == []


def test_family_missing_path_is_loud(monkeypatch):
    monkeypatch.setattr(sd, "_git", lambda args: "")  # empty diff AND empty ls-tree
    d = sd._diff_family("Gone/", "json/base/meta/Gone", "old", "new")
    assert d.changed is False
    assert d.error and "not found at new ref" in d.error


def test_render_report_marks_null_results_and_summary():
    results = [
        sd.TargetDiff("Changed", "file", True, ["entry count 1 -> 2 (Δ+1)"]),
        sd.TargetDiff("Same", "file", False),
        sd.TargetDiff("Broken", "file", False, error="parse failed: X"),
    ]
    doc = sd.render_structural_report(results, "abc123def456", "789ghi012jkl", "3.1.0")
    assert "**1/3 targets changed" in doc
    assert "1 target(s) errored" in doc
    assert "no structural changes" in doc  # the null result is rendered
    assert "⚠️ parse failed" in doc


# --- real-vendor regression (guarded) -----------------------------------------
# Synthetic fixtures alone let the differ pass while blind to the real board
# schema (the bug this rev fixes). These pin the ACTUAL 3.1.0 Warlock retarget
# against the vendor clone's own history, gated data-present per the #83 lesson.

_WARLOCK_OLD = "d9d723ed"  # the pull immediately before the Warlock retarget


def _warlock_refs_ok():
    from kb.graph.d4data import have_d4data
    from kb.graph.reprice import resolve_ref
    return have_d4data() and resolve_ref(_WARLOCK_OLD) is not None


@pytest.mark.skipif(not _warlock_refs_ok(), reason=f"vendor/d4data or {_WARLOCK_OLD} unreachable")
def test_real_warlock_board_retarget_is_structural():
    """The live 3.1.0 board retarget (6 slots Generic_Magic_DamageInDemonform ->
    Generic_Magic_MaximumDominance) must report as STRUCTURAL, not value noise —
    the exact miss this rev fixes."""
    path = "json/base/meta/ParagonBoard/Paragon_Warlock_03.pbd.json"
    d = sd._diff_file("Paragon_Warlock_03",
                      sd._load_blob(_WARLOCK_OLD, path), sd._load_blob("HEAD", path))
    assert d.changed is True, "real Warlock-board retarget wrongly read as noise"
    joined = " ".join(d.details)
    assert "Generic_Magic_MaximumDominance" in joined
    assert not any("value/tuning/id-renumber only" in n for n in d.noise)


@pytest.mark.skipif(not _warlock_refs_ok(), reason=f"vendor/d4data or {_WARLOCK_OLD} unreachable")
def test_real_warlock_node_retarget_is_structural():
    """Warlock_Rare_018 swapped its granted attribute (Warlock_Demonform_Damage_
    Bonus -> Resource_Max_Bonus) and dropped a gbidFormula GBID — a nested
    reference change under stable keys, structural not noise."""
    path = "json/base/meta/ParagonNode/Warlock_Rare_018.pgn.json"
    d = sd._diff_file("Warlock_Rare_018",
                      sd._load_blob(_WARLOCK_OLD, path), sd._load_blob("HEAD", path))
    assert d.changed is True
    joined = " ".join(d.details)
    assert "Resource_Max_Bonus" in joined
    assert "Warlock_Demonform_Damage_Bonus" in joined


# --- real-data smoke (guarded) -------------------------------------------------

def _have_refs():
    from kb.graph.d4data import have_d4data
    from kb.graph.reprice import resolve_ref
    return have_d4data() and resolve_ref("57c2a30353") is not None


@pytest.mark.skipif(not _have_refs(), reason="vendor/d4data or 3.0.1 SHA unreachable")
def test_real_structural_diff_smoke():
    """Against the real 3.0.1 -> HEAD history: the full target list runs, every
    result is accounted for, and the whole thing is deterministic (no crash)."""
    from kb.graph.reprice import resolve_ref

    old = resolve_ref("57c2a30353")
    new = resolve_ref("HEAD")
    results = sd.diff_structural(old, new)
    assert len(results) == len(sd.STRUCTURAL_TARGETS)
    # every target is classified; no unhandled crash leaked past the container
    for r in results:
        assert r.changed in (True, False)
    doc = sd.render_structural_report(results, old, new, "smoke")
    assert doc.startswith("# Structural changes")
