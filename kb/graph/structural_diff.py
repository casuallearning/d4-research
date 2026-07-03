"""Structure-level GameBalance diff for patch-day (KNOWN_GAPS: gap B).

The reprice pass diffs Power/Affix *formulas*. It is blind to STRUCTURAL
GameBalance changes — a skill-tree restructure, a cut talent, a new/removed
paragon board or glyph, a temper-recipe reshape. The 3.1.0 skill-tree
restructure went completely unnoticed for exactly this reason.

This module diffs a curated target list at the STRUCTURE level only:
entries/files added or removed, entry-count deltas, and field-shape (key)
changes. It reads old and new content from the vendor clone's own git history
(same mechanism as reprice.py: `git show <ref>:<path>` / `git diff`).

Schema-noise (PR #78) is handled BY CONSTRUCTION, not by importing the affix
cascade detector: a structure-level diff never inspects scalar values, so an
attribute-ID renumber cascade (which changes bytes but not shape) can never
surface as a structural entry. The two places noise could still leak are
explicitly collapsed:
  * a target whose bytes differ but whose shape is byte-for-byte identical is
    reported as a value-only change (tuning / id renumber), NOT a structural
    delta, and
  * d4data's `unk_<hash>` auto-named fields (the extractor's placeholder for
    un-reversed fields) churn their hash between builds; a field-key delta made
    up ONLY of `unk_*` renames is collapsed into a noise note, not listed.

Byte-identical target -> a single "no structural changes" line. The null result
is signal: SkillTreeRewards was byte-identical across 3.0.4->3.1.0 while the UI
visibly restructured, which is itself worth recording.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field

from .d4data import D4DATA_ROOT  # noqa: F401  (kept for provenance / callers)
from .reprice import _git

_META = "json/base/meta"

# Curated structural targets. Single `.gam.json` files get a deep shape diff;
# directory families get a file-set (added/removed/modified) diff. Grounded in
# the 3.1.0 vendor tree — a target that matches nothing at either ref is
# reported LOUDLY (a rename in a future patch must surface, never silently
# cover zero). (label, kind, d4data-repo-relative path).
#
# Runes: LoH folded "set runes" into the Talisman slot (covered below); the
# ritual/invoker runes have no dedicated structural GameBalance file — they are
# scattered Power_Rune_* / Runeword_* powers and Rune_* items, so they ride the
# power/affix reprice pass, not this structural list. Recorded here so the gap
# is documented, not silently missing.
STRUCTURAL_TARGETS: list[tuple[str, str, str]] = [
    # skill tree — the 3.1.0 UI-restructure blind spot
    ("SkillTreeRewards", "file", f"{_META}/GameBalance/SkillTreeRewards.gam.json"),
    ("Warplans_SkillTreeRewards", "file",
     f"{_META}/GameBalance/Warplans_SkillTreeRewards.gam.json"),
    # sets / talismans (LoH: the Talisman slot replaced set-rune terminology)
    ("Talisman_DesignerVariable", "file",
     f"{_META}/GameBalance/Talisman_DesignerVariable.gam.json"),
    ("TalismanItemTag", "file", f"{_META}/GameBalance/TalismanItemTag.gam.json"),
    # paragon — xp tables (files) + boards/glyphs/nodes (families)
    ("ParagonExperienceTable", "file",
     f"{_META}/GameBalance/ParagonExperienceTable.gam.json"),
    ("ParagonGlyphExperienceTable", "file",
     f"{_META}/GameBalance/ParagonGlyphExperienceTable.gam.json"),
    ("ParagonBoard/", "family", f"{_META}/ParagonBoard"),
    ("ParagonGlyph/", "family", f"{_META}/ParagonGlyph"),
    ("ParagonGlyphAffix/", "family", f"{_META}/ParagonGlyphAffix"),
    ("ParagonNode/", "family", f"{_META}/ParagonNode"),
    # temper
    ("TemperRecipeFamily", "file",
     f"{_META}/GameBalance/TemperRecipeFamily.gam.json"),
    ("TemperedItemLabelGroups", "file",
     f"{_META}/GameBalance/TemperedItemLabelGroups.gam.json"),
]


@dataclass
class TargetDiff:
    label: str
    kind: str  # "file" | "family"
    changed: bool  # True iff a STRUCTURAL delta was found (drives the summary)
    details: list[str] = field(default_factory=list)  # shape deltas, human text
    noise: list[str] = field(default_factory=list)  # collapsed value/hash churn
    error: str | None = None  # per-target failure — kept non-fatal


def _load_blob(sha: str, path: str) -> str | None:
    """Content of `path` at `sha`, or None if it doesn't exist there."""
    try:
        return _git(["show", f"{sha}:{path}"])
    except subprocess.CalledProcessError:
        return None


def _is_unk(key: str) -> bool:
    """d4data names un-reversed fields `unk_<hash>`; the hash churns between
    builds without a semantic change — the structural analog of PR #78's
    attribute-ID renumber noise. `__type__`/`__typeHash__` are stable meta keys,
    not unk churn."""
    return key.startswith("unk_")


def _cap(prefix: str, names, limit: int = 15) -> str:
    ordered = sorted(names)
    shown = ordered[:limit]
    suffix = "" if len(ordered) <= limit else f", … (+{len(ordered) - limit} more)"
    return f"{prefix}: {', '.join(shown)}{suffix}"


def _entries(data) -> list:
    """The primary entry list, SCHEMA-AWARE: `ptData[0].tEntries` for a
    `.gam.json` payload, else root-level `arEntries` for a `.pbd.json` board.
    Single-object files (`.pgn` nodes, `.gph`/`.gaf` glyphs) have neither and
    return [] — their signal is carried by root_keys + ref_names, not an entry
    count. (Reading only tEntries was the bug that made every ParagonBoard read
    entry_count=0 and go dark on the highest-value targets.)"""
    if not isinstance(data, dict):
        return []
    try:
        pt = data["ptData"][0]
        if isinstance(pt, dict) and isinstance(pt.get("tEntries"), list):
            return pt["tEntries"]
    except (KeyError, IndexError, TypeError):
        pass
    if isinstance(data.get("arEntries"), list):
        return data["arEntries"]
    return []


def _entry_name(entry) -> str | None:
    if not isinstance(entry, dict):
        return None
    header = entry.get("tHeader")
    if isinstance(header, dict) and header.get("szName"):
        return header["szName"]
    return entry.get("szName")  # some tables carry a flat szName


# d4data emits `__<field>_name__` sidecar keys that resolve a numeric enum/id to
# its human name (e.g. `__eAttribute_name__` next to `eAttribute`). These names
# are RENUMBER-IMMUNE — a slot-insertion cascade moves the numeric id, not its
# resolved name — yet flip on a genuine retarget, so keying on them is PR
# #78-safe by construction.
_NAME_SIDECAR = re.compile(r"^__.*_name__$")


def _ref_names(data) -> set[str]:
    """Every SEMANTIC reference-target token in the document, found by walking
    the whole tree: `name` on DT_SNO / DT_GBID reference objects, plus every
    `__<field>_name__` sidecar value. This is what surfaces a retarget — a
    paragon slot repointed to a different node (board `name` DamageInDemonform
    -> MaximumDominance), a node's granted attribute swapped
    (`__eAttribute_name__` Warlock_Demonform_Damage_Bonus -> Resource_Max_Bonus),
    a dropped `gbidFormula` GBID — all of which live in VALUES under stable
    keys and were invisible to a keys-and-counts-only fingerprint. Numeric ids
    (`__raw__`, `eAttribute`, `snoPassivePower`) are deliberately NOT captured:
    a name is a semantic target, an id is a scalar the cascade churns."""
    out: set[str] = set()

    def walk(o) -> None:
        if isinstance(o, dict):
            if o.get("__type__") in ("DT_SNO", "DT_GBID") and isinstance(
                o.get("name"), str
            ):
                out.add(o["name"])
            for key, value in o.items():
                if _NAME_SIDECAR.match(key) and isinstance(value, str):
                    out.add(value)
                else:
                    walk(value)
        elif isinstance(o, list):
            for value in o:
                walk(value)

    walk(data)
    return out


def _fingerprint(raw: str) -> dict:
    """Structure-only fingerprint: root keys, entry count, the set of named
    entries, the union of entry field-keys, and the set of semantic reference
    targets. No scalar values (that keeps an id renumber / tuning change out of
    the diff) — but reference NAMES are semantic, not scalar, so a genuine
    retarget still surfaces."""
    data = json.loads(raw)
    root_keys = sorted(data.keys()) if isinstance(data, dict) else []
    entries = _entries(data)
    names: set[str] = set()
    field_keys: set[str] = set()
    for entry in entries:
        name = _entry_name(entry)
        if name is not None:
            names.add(name)
        if isinstance(entry, dict):
            field_keys.update(entry.keys())
    return {
        "root_keys": set(root_keys),
        "entry_count": len(entries),
        "entry_names": names,
        "field_keys": field_keys,
        "ref_names": _ref_names(data),
    }


def _compare_shape(old_raw: str, new_raw: str) -> tuple[list[str], list[str], str | None]:
    """Structure-level delta between two non-identical blobs.

    Returns (details, noise, error). `details` is the list of STRUCTURAL deltas
    (root keys, entry count, named entries, named field-shape); empty when the
    only difference is scalar values (tuning / id renumber) or `unk_*` hash
    churn — both collapsed into `noise`. `error` is set on a JSON parse failure.
    Shared by the single-file and family-modified-file paths so both apply the
    identical PR #78 value-vs-shape distinction."""
    try:
        old_fp, new_fp = _fingerprint(old_raw), _fingerprint(new_raw)
    except (json.JSONDecodeError, TypeError, KeyError) as exc:
        return [], [], f"parse failed: {exc!r}"

    details: list[str] = []
    noise: list[str] = []

    added_rk = new_fp["root_keys"] - old_fp["root_keys"]
    removed_rk = old_fp["root_keys"] - new_fp["root_keys"]
    if added_rk:
        details.append(f"root keys ADDED: {sorted(added_rk)}")
    if removed_rk:
        details.append(f"root keys REMOVED: {sorted(removed_rk)}")

    if old_fp["entry_count"] != new_fp["entry_count"]:
        delta = new_fp["entry_count"] - old_fp["entry_count"]
        details.append(
            f"entry count {old_fp['entry_count']} -> {new_fp['entry_count']} "
            f"(Δ{delta:+d})"
        )

    added_names = new_fp["entry_names"] - old_fp["entry_names"]
    removed_names = old_fp["entry_names"] - new_fp["entry_names"]
    if added_names:
        details.append(_cap(f"named entries ADDED ({len(added_names)})", added_names))
    if removed_names:
        details.append(
            _cap(f"named entries REMOVED ({len(removed_names)})", removed_names)
        )

    # reference RETARGETS (semantic, renumber-immune — the paragon board/node
    # signal a keys-and-counts fingerprint was blind to).
    added_refs = new_fp["ref_names"] - old_fp["ref_names"]
    removed_refs = old_fp["ref_names"] - new_fp["ref_names"]
    if added_refs:
        details.append(_cap(f"reference targets ADDED ({len(added_refs)})", added_refs))
    if removed_refs:
        details.append(
            _cap(f"reference targets REMOVED ({len(removed_refs)})", removed_refs)
        )

    added_fk = new_fp["field_keys"] - old_fp["field_keys"]
    removed_fk = old_fp["field_keys"] - new_fp["field_keys"]
    added_named = {k for k in added_fk if not _is_unk(k)}
    removed_named = {k for k in removed_fk if not _is_unk(k)}
    if added_named:
        details.append(f"entry fields ADDED: {sorted(added_named)}")
    if removed_named:
        details.append(f"entry fields REMOVED: {sorted(removed_named)}")
    unk_churn = (len(added_fk) - len(added_named)) + (len(removed_fk) - len(removed_named))
    if unk_churn:
        noise.append(
            f"{unk_churn} unknown-field (`unk_*`) hash rename(s) collapsed "
            "(extractor noise, structural analog of PR #78)"
        )

    if not details:
        # bytes differ, shape byte-identical -> value-only churn: tuning numbers
        # or an attribute-ID renumber. Collapsed, never listed (the PR #78 rule).
        noise.append(
            "content changed but structure identical — value/tuning/id-renumber "
            "only, no structural delta"
        )
    return details, noise, None


def _diff_file(label: str, old_raw: str | None, new_raw: str | None) -> TargetDiff:
    if old_raw is None and new_raw is None:
        return TargetDiff(label, "file", False,
                          error="path not found at either ref (renamed?)")
    if old_raw is None:
        return TargetDiff(label, "file", True, ["file ADDED in this patch"])
    if new_raw is None:
        return TargetDiff(label, "file", True, ["file REMOVED in this patch"])
    if old_raw == new_raw:
        return TargetDiff(label, "file", False)  # byte-identical -> null result

    details, noise, error = _compare_shape(old_raw, new_raw)
    if error:
        return TargetDiff(label, "file", True, error=error)
    return TargetDiff(label, "file", bool(details), details, noise)


# Modified files per family that get shape-classified. The paragon families top
# out near 560 files; 2000 leaves generous headroom while still guarding a
# runaway future patch (over the cap -> counted + logged, never silently
# dropped). Each classified file is one `git show` per side.
_FAMILY_MODIFY_SCAN_CAP = 2000


def _diff_family(label: str, path: str, old_sha: str, new_sha: str) -> TargetDiff:
    try:
        out = _git(["diff", "--name-status", old_sha, new_sha, "--", path])
    except subprocess.CalledProcessError as exc:
        return TargetDiff(label, "family", True, error=f"git diff failed: {exc!r}")

    added, removed, modified = [], [], []
    for line in out.splitlines():
        status, _, rel = line.partition("\t")
        code = status.strip()[:1]
        rel = rel.strip()
        name = rel.rsplit("/", 1)[-1]
        if code == "A":
            added.append(name)
        elif code == "D":
            removed.append(name)
        elif code == "M":
            modified.append((name, rel))
        # R/C (rename/copy) are vanishingly rare in these dumps; ignored.

    if not (added or removed or modified):
        try:
            listing = _git(["ls-tree", "--name-only", new_sha, "--", path])
        except subprocess.CalledProcessError:
            listing = ""
        if not listing.strip():
            return TargetDiff(label, "family", False,
                              error="family path not found at new ref (renamed?)")
        return TargetDiff(label, "family", False)  # unchanged -> null result

    # Shape-classify modified files: only genuinely RESHAPED files are listed;
    # value-only / id-renumber churn (the attr-ID cascade — 222 ParagonNodes in
    # 3.1.0) is collapsed, honoring the PR #78 don't-re-report rule at the file
    # level too. Added/removed files are always structural.
    reshaped: list[str] = []
    value_only = 0
    unparsed = 0
    to_scan = modified[:_FAMILY_MODIFY_SCAN_CAP]
    for name, rel in to_scan:
        old_raw = _load_blob(old_sha, rel)
        new_raw = _load_blob(new_sha, rel)
        if old_raw is None or new_raw is None:  # unexpected for an M file
            reshaped.append(name)
            continue
        d, _n, err = _compare_shape(old_raw, new_raw)
        if err:
            unparsed += 1
        elif d:
            reshaped.append(name)
        else:
            value_only += 1

    details: list[str] = []
    noise: list[str] = []
    if added:
        details.append(_cap(f"files ADDED ({len(added)})", added))
    if removed:
        details.append(_cap(f"files REMOVED ({len(removed)})", removed))
    if reshaped:
        details.append(_cap(f"files RESHAPED ({len(reshaped)})", reshaped))
    net = len(added) - len(removed)
    if net:
        details.append(f"file-count Δ{net:+d}")
    if value_only:
        noise.append(
            f"{value_only} modified file(s) were value-only (tuning/id-renumber), "
            "collapsed"
        )
    if unparsed:
        noise.append(f"{unparsed} modified file(s) could not be parsed for shape")
    if len(modified) > _FAMILY_MODIFY_SCAN_CAP:
        noise.append(
            f"{len(modified) - _FAMILY_MODIFY_SCAN_CAP} further modified file(s) "
            f"NOT shape-classified (scan cap {_FAMILY_MODIFY_SCAN_CAP})"
        )
    # structural iff a file was added, removed, or genuinely reshaped — a family
    # of pure value churn is NOT a structural change (that's the whole point).
    return TargetDiff(label, "family", bool(added or removed or reshaped), details, noise)


def diff_structural(
    old_sha: str, new_sha: str, targets: list[tuple[str, str, str]] | None = None
) -> list[TargetDiff]:
    """Structure-level diff of every curated target between two vendor refs.

    One target crashing is contained to that target's `error` field — the rest
    of the list still runs. (patch_day.py wraps the whole call again, so even a
    catastrophic failure is loud-but-nonfatal for the unattended refresh.)"""
    results: list[TargetDiff] = []
    for label, kind, path in (targets or STRUCTURAL_TARGETS):
        try:
            if kind == "file":
                results.append(
                    _diff_file(
                        label, _load_blob(old_sha, path), _load_blob(new_sha, path)
                    )
                )
            else:
                results.append(_diff_family(label, path, old_sha, new_sha))
        except Exception as exc:  # noqa: BLE001 — contain per-target, keep going
            results.append(TargetDiff(label, kind, True, error=f"unexpected: {exc!r}"))
    return results


def render_structural_report(
    results: list[TargetDiff], old_sha: str, new_sha: str, version: str
) -> str:
    changed = [r for r in results if r.changed]
    errored = [r for r in results if r.error]
    summary = f"**{len(changed)}/{len(results)} targets changed"
    summary += (f"; {len(errored)} target(s) errored (see ⚠️ below).**" if errored
                else ".**")
    lines = [
        f"# Structural changes — d4data {version}",
        "",
        "Structure-level GameBalance diff (patch-day gap B): entries/files added",
        "or removed, entry-count deltas, and field-shape changes across a curated",
        "target list. VALUE-only churn — tuning numbers and the attribute-ID",
        "renumber cascade (cf. PR #78) — is collapsed, never listed: an id renumber",
        "changes bytes, not shape. A byte-identical target is a null result (the",
        "null result is signal — cf. SkillTreeRewards byte-identical while the",
        "3.1.0 UI restructured).",
        f"Generated by `kb/graph/structural_diff.py`, `{old_sha[:12]}` -> "
        f"`{new_sha[:12]}`.",
        "",
        summary,
        "",
    ]
    for r in results:
        lines.append(f"## {r.label} ({r.kind})")
        if r.error:
            lines.append(f"- ⚠️ {r.error}")
        if r.details:
            for detail in r.details:
                lines.append(f"- {detail}")
        elif not r.error:
            lines.append("- no structural changes")
        for note in r.noise:
            lines.append(f"- _(collapsed)_ {note}")
        lines.append("")
    return "\n".join(lines)
