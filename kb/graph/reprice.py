"""Patch reprice pass: diff power mechanics across d4data versions.

The seasonal loop's REPRICE stage (ROADMAP): when a patch lands, diff the
effect-graph-relevant content between the old and new dumps and report every
repriced node — structured formula diffs, not prose patch notes.

The old version comes from the vendor clone's own git history (vendor/d4data
is a git repo; `git show <ref>:<path>`). Defaults to HEAD@{1}, i.e. the state
before the last `git pull`. A missing ref or unparseable old file is COUNTED,
never skipped silently.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .d4data import D4DATA_ROOT, POWER_DIR
from .model import PowerNode
from .powers import parse_power_file

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .payload_eval import PowerNet
    from .stackpair import StackPair


@dataclass
class RepriceEntry:
    power: str
    change: str  # added | removed | damage_formula | script_formula | buffs | other
    detail: str  # human-readable old -> new


@dataclass
class RepriceReport:
    old_ref: str = ""
    files_changed: int = 0
    compared: int = 0
    added: int = 0
    removed: int = 0
    old_unparseable: int = 0
    unchanged_mechanics: int = 0  # changed file, but no graph-relevant delta
    schema_noise: int = 0  # compared, differed, but ONLY by an attribute-ID
    # renumber that belongs to the patch's global slot-insertion cascade
    # (formulas/statics/classes/conditions byte-identical) — collapsed, not
    # listed. See _cascade_shifts / _renumber_only_pairs for the provenance.
    schema_noise_shifts: dict[int, int] = field(default_factory=dict)  # id-shift
    # amount -> #attributes collapsed with that shift (across all noise affixes)
    counts: dict[str, int] = field(default_factory=dict)
    # payload-level NET (powers only; empty on the affix pass). Keyed by power
    # name. A power lands here iff it had a damage_formula/script_formula/
    # stack_pair delta -- the deltas that can move a payload's output.
    power_nets: dict[str, "PowerNet"] = field(default_factory=dict)
    net_evaluable: int = 0  # powers whose NET yielded an informative signal
    net_not_evaluable: int = 0  # had payloads, none evaluable on both sides
    net_no_payloads: int = 0  # formula delta but no arPayloads to evaluate

    def count(self, key: str) -> None:
        self.counts[key] = self.counts.get(key, 0) + 1

    def record_net(self, net: "PowerNet") -> None:
        self.power_nets[net.power] = net
        if not net.has_payloads:
            self.net_no_payloads += 1
        elif net.evaluable:
            self.net_evaluable += 1
        else:
            self.net_not_evaluable += 1

    def note_schema_noise(self, pairs: list[tuple[int, int]]) -> None:
        """Record one renumber-only affix and the id-shift of each attribute."""
        self.schema_noise += 1
        for old, new in pairs:
            s = new - old
            self.schema_noise_shifts[s] = self.schema_noise_shifts.get(s, 0) + 1


def _git(args: list[str]) -> str:
    return subprocess.run(
        ["git", "-C", str(D4DATA_ROOT)] + args,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def resolve_ref(ref: str = "HEAD@{1}") -> str | None:
    """Resolve to a SHA — reflog refs move on every pull, so reports and
    tests must pin the SHA, not the symbol (PR #25 review D4)."""
    try:
        return _git(["rev-parse", "--verify", ref]).strip()
    except subprocess.CalledProcessError:
        return None


def ref_available(ref: str = "HEAD@{1}") -> bool:
    return resolve_ref(ref) is not None


def changed_power_paths(old_ref: str = "HEAD@{1}") -> list[tuple[str, str]]:
    """[(status, repo-relative path)] for power files changed since old_ref."""
    out = _git(
        ["diff", "--name-status", old_ref, "HEAD", "--", "json/base/meta/Power/"]
    )
    rows = []
    for line in out.splitlines():
        status, _, path = line.partition("\t")
        if path.endswith(".pow.json"):
            rows.append((status.strip(), path.strip()))
    return rows


def _parse_at_ref(path: str, ref: str) -> PowerNode | None:
    try:
        raw = _git(["show", f"{ref}:{path}"])
    except subprocess.CalledProcessError:
        return None
    # reuse the file parser via a temp-free path: parse from the same logic
    import tempfile, pathlib

    with tempfile.NamedTemporaryFile(
        "w", suffix=".pow.json", delete=False
    ) as handle:
        handle.write(raw)
        tmp = pathlib.Path(handle.name)
    try:
        node = parse_power_file(tmp)
        # name from the real path, not the temp file
        node.name = path.rsplit("/", 1)[1].removesuffix(".pow.json")
        return node
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        return None
    finally:
        tmp.unlink(missing_ok=True)


class _Missing:
    """Absent-payload sentinel (vs damage_formula=None). Stable repr — the
    default object() repr leaks a per-process memory address into rendered
    reports, breaking committed-report reproducibility (first hit in 3.1.0,
    the first delta with added/removed payloads)."""

    def __repr__(self) -> str:
        return "<absent>"


_MISSING = _Missing()


def _mechanic_delta(
    old: PowerNode, new: PowerNode, pairs: "Iterable[StackPair]" = ()
) -> list[RepriceEntry]:
    """Structured formula diff for one power.

    `pairs`: detected per-stack x max-stack StackPairs for THIS power (as the
    source of the paired SFs). When BOTH members of a pair changed to numeric-
    literal values, the two independent script_formula deltas are SUPPRESSED
    and replaced by ONE `stack_pair` entry reporting the PRODUCT delta -- so an
    inverse paired move (Oath SF_5 0.08->0.8 with SF_6 10->1) reads as the wash
    it is, not as +900%. A pair with only one member changed stays as its raw
    scalar delta (negative control). Detection lives in kb/graph/stackpair.py.
    """
    from .stackpair import product_delta_detail

    entries: list[RepriceEntry] = []
    pair_entries: list[RepriceEntry] = []
    suppressed_sf: set[int] = set()
    for pair in pairs:
        detail = product_delta_detail(pair, old, new)
        if detail is None:
            continue
        suppressed_sf.update(pair.sf_indices)
        pair_entries.append(RepriceEntry(new.name, "stack_pair", detail))
    if old.damage_type != new.damage_type:
        entries.append(
            RepriceEntry(
                new.name, "damage_type", f"eDamageType {old.damage_type} -> {new.damage_type}"
            )
        )
    old_payloads = {
        p.payload_id: (p.damage_formula, p.forced_damage_type) for p in old.payloads
    }
    new_payloads = {
        p.payload_id: (p.damage_formula, p.forced_damage_type) for p in new.payloads
    }
    for pid in sorted(set(old_payloads) | set(new_payloads)):
        a = old_payloads.get(pid, _MISSING)
        b = new_payloads.get(pid, _MISSING)
        if a != b:
            entries.append(
                RepriceEntry(
                    new.name,
                    "damage_formula",
                    f"payload {pid} (formula, forced_type): {a!r} -> {b!r}",
                )
            )
    for i in sorted(set(old.script_formulas) | set(new.script_formulas)):
        if i in suppressed_sf:
            continue  # folded into a stack_pair product entry below
        a, b = old.script_formulas.get(i), new.script_formulas.get(i)
        if a != b:
            entries.append(
                RepriceEntry(new.name, "script_formula", f"SF_{i}: {a!r} -> {b!r}")
            )
    entries.extend(pair_entries)
    # durations included: uptime modeling cares (PR #25 review D2)
    old_buffs = {
        (b.dw_id, b.deals_dot, b.dot_formula, b.duration_formula) for b in old.buffs
    }
    new_buffs = {
        (b.dw_id, b.deals_dot, b.dot_formula, b.duration_formula) for b in new.buffs
    }
    if old_buffs != new_buffs:
        changed = sorted(
            str(t[0]) for t in old_buffs.symmetric_difference(new_buffs)
        )
        entries.append(
            RepriceEntry(
                new.name,
                "buffs",
                f"buff set changed (dw_ids touched: {sorted(set(changed))})",
            )
        )
    return entries


def render_reprice_report(
    entries: list[RepriceEntry], report: RepriceReport, title: str
) -> str:
    """Markdown report. Power pass: each power's payloads are evaluated old vs
    new (the **net** headline); the verbatim field diffs stay under it as
    evidence. Affix pass: [data] field diffs only (no payload to evaluate)."""
    import collections

    from .payload_eval import payload_lines, summary_line

    has_net = bool(report.power_nets)
    header = (
        f"Files changed: {report.files_changed} | mechanics compared: "
        f"{report.compared} | with graph-relevant deltas: "
        f"{report.compared - report.unchanged_mechanics - report.schema_noise} "
        f"| schema-noise (attr-id renumber): {report.schema_noise} "
        f"| added: {report.added} | removed: {report.removed} "
        f"| old-unparseable: {report.old_unparseable}"
    )
    if has_net:
        header += (
            f"\nPayload NET: {report.net_evaluable} evaluable | "
            f"{report.net_not_evaluable} not-evaluable | "
            f"{report.net_no_payloads} no-payload "
            f"(of {len(report.power_nets)} powers with a payload-moving delta)"
        )
    lines = [
        f"# Reprice report — {title}",
        "",
        "First-class output of the patch-diff loop (ROADMAP REPRICE stage):",
        "structured formula diffs from primary data, not prose patch notes.",
        f"Generated by `kb/graph/reprice.py` against `{report.old_ref}`.",
        "",
        header,
        f"Change counts: {report.counts}",
        "",
    ]
    if has_net:
        lines += [
            "The **net** line leads each power: its payloads evaluated old vs new",
            "at sLevel=15, max roll (the rank-15 Table anchor), reported as the",
            "ratio range across evaluable payloads. Field diffs stay below it as",
            "[data] evidence. `Mod.*` upgrade flags are enumerated per-combination",
            "(tagged variants) and `Affix_Value_N#…` cross-refs resolved at the",
            "pinned roll; payloads whose formula still carries an unresolved term",
            "(cross-power `PowerTag` imports, runtime combat stats, seasonal-perk",
            "functions) are counted not-evaluable, not guessed — see the header",
            "tally.",
            "",
        ]
    else:
        lines += [
            "Every entry is [data] (old/new strings verbatim). Affix deltas are",
            "listed, not interpreted — the payload evaluator prices power output,",
            "not affix rolls.",
            "",
        ]
    if report.schema_noise:
        shift_str = (
            ", ".join(
                f"{'+' if s >= 0 else ''}{s}: {n}"
                for s, n in sorted(report.schema_noise_shifts.items())
            )
            or "none"
        )
        lines.append(
            f"**Schema noise (collapsed, not listed below):** {report.schema_noise} "
            "affixes changed by a global attribute-ID renumber ONLY — resolved "
            "formula strings, static values, class gate, and conditions all byte-"
            "identical, and every id-shift belongs to the patch's slot-insertion "
            f"cascade. Attribute id-shift distribution: {shift_str}. Repoints that "
            "keep the formula but jump the id off-cascade are NOT collapsed; they "
            "appear as affix_attributes entries below."
        )
        lines.append("")
    by_power = collections.defaultdict(list)
    for e in entries:
        by_power[e.power].append(e)
    for power in sorted(by_power):
        lines.append(f"## {power}")
        net = report.power_nets.get(power)
        if net is not None:
            lines.append(f"- **net**: {summary_line(net)}")
            for sub in payload_lines(net):
                lines.append(f"  - {sub}")
        for e in by_power[power]:
            detail = (
                e.detail
                if len(e.detail) < 400
                else e.detail[:400] + " …[truncated for display; full strings in data]"
            )
            lines.append(f"- **{e.change}**: `{detail}`")
        lines.append("")
    return "\n".join(lines)


def changed_affix_paths(old_ref: str = "HEAD@{1}") -> list[tuple[str, str]]:
    out = _git(
        ["diff", "--name-status", old_ref, "HEAD", "--", "json/base/meta/Affix/"]
    )
    rows = []
    for line in out.splitlines():
        status, _, path = line.partition("\t")
        if path.endswith(".aff.json"):
            rows.append((status.strip(), path.strip()))
    return rows


def _affix_fingerprint(path_or_raw, formulas) -> tuple | None:
    """Mechanic-relevant affix surface: attr ids + value sources + statics +
    class gate + conditions. Both versions resolve against the CURRENT
    AttributeFormulas table — gbid-table content changes are out of scope
    here (recorded in the report doc)."""
    import pathlib
    import tempfile

    from .affixes import parse_affix_file

    if isinstance(path_or_raw, str):
        with tempfile.NamedTemporaryFile("w", suffix=".aff.json", delete=False) as h:
            h.write(path_or_raw)
            tmp = pathlib.Path(h.name)
        try:
            node = parse_affix_file(tmp, formulas)
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
            return None
        finally:
            tmp.unlink(missing_ok=True)
    else:
        node = parse_affix_file(path_or_raw, formulas)
    return (
        tuple(
            (a.attr_id, a.value.kind, a.value.inline_formula, a.value.gbid)
            for a in node.attributes
        ),
        node.static_values,
        node.classes,
        node.conditions,
    )


def _renumber_only_pairs(old_fp: tuple, new_fp: tuple) -> list[tuple[int, int]] | None:
    """Candidate attribute-ID renumber pairs for a changed affix fingerprint.

    Returns the list of (old_id, new_id) pairs when the ONLY difference between
    the two fingerprints is attribute-ID renumbering — every attribute's value
    source (kind, inline formula, gbid) is byte-identical position-for-position,
    and the static values, class gate, and conditions are unchanged. Returns
    None the instant anything else moves, so a value change riding along with a
    renumber is NEVER swallowed (the negative control): if a formula, static,
    class, or condition differs, or an attribute is added/removed/reordered, the
    caller reports it as a real delta.

    NOTE: identical-formula + id-change is NECESSARY but not SUFFICIENT to prove
    schema noise — a designer can repoint an affix to a different attribute id
    while keeping the formula string (Talisman ...MinionDamage 1231->260, the
    War Sigil tempered tags 369->INT_MIN). Those are real reprices. Whether a
    candidate shift is genuine schema noise is decided globally in
    _cascade_shifts; this function only screens the per-attribute surface.
    """
    old_attrs, old_rest = old_fp[0], old_fp[1:]
    new_attrs, new_rest = new_fp[0], new_fp[1:]
    if old_rest != new_rest:
        return None  # static_values / classes / conditions moved -> real delta
    if len(old_attrs) != len(new_attrs):
        return None  # attribute added/removed -> real delta
    pairs: list[tuple[int, int]] = []
    for oa, na in zip(old_attrs, new_attrs):
        # attribute tuple is (attr_id, kind, inline_formula, gbid); a renumber
        # touches only element 0. Anything else different -> a genuine reprice.
        if oa[1:] != na[1:]:
            return None
        if oa[0] != na[0]:
            pairs.append((oa[0], na[0]))
    return pairs or None


def _cascade_shifts(comparable: list[tuple[str, tuple, tuple]]) -> set[int]:
    """The patch's global attribute-ID renumber shifts, attested by the diff.

    A slot-insertion cascade moves ids UP by a small, SYSTEMIC amount: inserting
    k DataAttributes slots shifts every id at/after an insertion point by +1..+k,
    and the same +delta recurs across hundreds of affixes. A shift qualifies as
    renumber noise only if it is:
      * POSITIVE — insertions never move an id down or onto a sentinel; every
        real repoint in the wild (1231->260, 369->INT_MIN, 828->-1) is negative,
        so positivity alone screens them out, and
      * attested in BULK — a systemic cascade recurs across hundreds of affixes;
        a shift seen a handful of times is a coincidence or a one-off repoint,
        not a cascade, so it stays a reported delta ("when in doubt, report it").

    The 3.1.0 positive-shift distribution is bimodal with a wide dead zone:
    {+1: 287, +2: 1, +3: 2833} — the two genuine cascade legs attest in the
    hundreds/thousands, the lone +2 repoint (AdditionalCharmSlot 828->830) once.
    A `c >= 2` gate would let a SECOND coincidental +2 anywhere silently attest
    that repoint into the cascade and swallow both. So the threshold sits inside
    the empty [4, 280] band: `max(10, 0.5% of renumber-only affixes)` — the 10
    floor guards tiny patches, the 0.5% term scales with patch size. Detected,
    never hardcoded to +3.
    """
    import collections

    freq: collections.Counter[int] = collections.Counter()
    candidates = 0
    for _name, old_fp, new_fp in comparable:
        pairs = _renumber_only_pairs(old_fp, new_fp)
        if pairs is None:
            continue
        candidates += 1
        for old, new in pairs:
            freq[new - old] += 1
    threshold = max(10, candidates // 200)  # 0.5% of renumber-only affixes
    return {s for s, c in freq.items() if s > 0 and c >= threshold}


def reprice_affixes(
    old_ref: str = "HEAD@{1}",
) -> tuple[list[RepriceEntry], RepriceReport]:
    """Affix-side reprice (PR #25 review D1: 212 affix files changed in
    3.0.3 — counts unchanged, contents not).

    Two passes: parse every changed affix once (pass 1, bucketing add/remove/
    unparseable and stashing the fingerprint pair of each comparable file), then
    classify (pass 2). The split exists because the schema-noise filter needs
    the GLOBAL id-shift population — a systemic slot-insertion cascade vs a lone
    repoint — before it can collapse renumber churn (3.1.0: 2,725/2,852 affix
    deltas were the +3 cascade).

    NO product-delta fold here (unlike reprice_powers' `stack_pair` entry): a
    detected AffixStackPair whose per-stack coeff AND cap static both move stays
    two independent deltas. Deferred, not overlooked — see KNOWN_GAPS.md
    "reprice_affixes product-delta path" (74/78 pairs carry a symbolic per-stack
    coeff product_delta skips; the magnitude lives in the out-of-scope gbid
    table; the fingerprint pass never builds the node detect_affix_pair needs)."""
    from .d4data import AFFIX_DIR, attribute_formula_entries

    sha = resolve_ref(old_ref) or old_ref
    report = RepriceReport(old_ref=sha)
    entries: list[RepriceEntry] = []
    formulas = attribute_formula_entries()

    comparable: list[tuple[str, tuple, tuple]] = []
    for status, path in changed_affix_paths(old_ref):
        report.files_changed += 1
        name = path.rsplit("/", 1)[1].removesuffix(".aff.json")
        if status == "A":
            report.added += 1
            entries.append(RepriceEntry(name, "affix_added", "new affix"))
            continue
        if status == "D":
            report.removed += 1
            entries.append(RepriceEntry(name, "affix_removed", "affix removed"))
            continue
        try:
            old_raw = _git(["show", f"{sha}:{path}"])
        except subprocess.CalledProcessError:
            report.old_unparseable += 1
            continue
        old_fp = _affix_fingerprint(old_raw, formulas)
        if old_fp is None:
            report.old_unparseable += 1
            continue
        new_fp = _affix_fingerprint(AFFIX_DIR / f"{name}.aff.json", formulas)
        report.compared += 1
        comparable.append((name, old_fp, new_fp))

    cascade = _cascade_shifts(comparable)

    for name, old_fp, new_fp in comparable:
        if old_fp == new_fp:
            report.unchanged_mechanics += 1
            continue
        pairs = _renumber_only_pairs(old_fp, new_fp)
        if pairs is not None and all((new - old) in cascade for old, new in pairs):
            # global renumber cascade: collapsed into the report header + one
            # summary line, NOT emitted per-affix (pure schema churn). A pair
            # whose shift is not in the cascade (a repoint) falls through below.
            report.note_schema_noise(pairs)
            continue
        for label, a, b in zip(
            ("attributes", "static_values", "classes", "conditions"),
            old_fp,
            new_fp,
        ):
            if a != b:
                entries.append(
                    RepriceEntry(name, f"affix_{label}", f"{a!r} -> {b!r}")
                )
                report.count(f"affix_{label}")
    return entries, report


# deltas that can move a payload's numeric output -> trigger a NET evaluation.
# buffs/damage_type-only powers don't touch arPayloads, so they get NO net line
# (the negative control: a damage-type flip must not fabricate a NET).
_NET_TRIGGER_KINDS = frozenset({"damage_formula", "script_formula", "stack_pair"})


def reprice_powers(
    old_ref: str = "HEAD@{1}",
) -> tuple[list[RepriceEntry], RepriceReport]:
    from .payload_eval import evaluate_power_net
    from .stackpair import build_power_pair_index

    sha = resolve_ref(old_ref) or old_ref
    report = RepriceReport(old_ref=sha)
    entries: list[RepriceEntry] = []
    # per-stack x max-stack pairs, keyed by the source power being diffed —
    # built once from HEAD (the current wiring), so an inverse paired move
    # reports its product delta instead of two masquerading scalars.
    pair_index = build_power_pair_index()

    for status, path in changed_power_paths(old_ref):
        report.files_changed += 1
        name = path.rsplit("/", 1)[1].removesuffix(".pow.json")
        if status == "A":
            report.added += 1
            entries.append(RepriceEntry(name, "added", "new power in this patch"))
            continue
        if status == "D":
            report.removed += 1
            entries.append(RepriceEntry(name, "removed", "power removed"))
            continue
        old = _parse_at_ref(path, sha)
        if old is None:
            report.old_unparseable += 1
            continue
        new = parse_power_file(POWER_DIR / f"{name}.pow.json")
        delta = _mechanic_delta(old, new, pair_index.get(name, ()))
        report.compared += 1
        if delta:
            for e in delta:
                report.count(e.change)
            entries.extend(delta)
            # payload-level NET: only when a delta could move a payload's output
            if any(e.change in _NET_TRIGGER_KINDS for e in delta):
                report.record_net(evaluate_power_net(old, new))
        else:
            report.unchanged_mechanics += 1
    return entries, report
