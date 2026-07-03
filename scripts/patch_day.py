"""Patch-day automation (epic #2, KNOWN_GAPS 10f): pull both data sources;
when either version changes, run the reprice pass, run the suite to trip drift
pins, regenerate every pinned artifact ONLY IF the suite is green, and open a
PR with the report.

Hardened for unattended operation (PR #34 review):
- refuses to run unless the checkout is on main with a CLEAN tree (P1)
- date-stamped branch, no force-push, bails if the branch exists (P2)
- absolute gh path for launchd's minimal PATH (P3)
- vendor pull failures exit LOUDLY instead of reading as no-change (P6)
- allow-empty commit so maxroll-only pin trips still surface
- pytest failure ids go into the PR body (logs in /tmp get purged)

Patch-day post-mortem hardening (PR #7, KNOWN_GAPS gaps A & B):
- GAP A (suite gate): the 3.1.0 refresh regenerated all 8 build docs with a
  BROKEN evaluator (the RandomFloat gap) — every OP additive silently read
  0.00 in committed artifacts because nothing gated regen on a green suite. The
  suite now runs AFTER reprice but BEFORE regenerating committed artifacts; a
  red suite still writes the reprice + structural reports (drift-pin evidence)
  but SKIPS derived-artifact regen and marks the PR body loudly.
- GAP B (structural diff): the 3.1.0 skill-tree restructure went unnoticed
  because patch_day only diffs Power/Affix formulas. A structure-level
  GameBalance diff (kb/graph/structural_diff.py) now runs alongside reprice,
  loud-but-nonfatal.

launchd note: StartCalendarInterval fires at next wake if asleep at 06:00,
skipped if powered off. Exit 0 with no side effects when nothing changed.
"""
from __future__ import annotations

import datetime
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GH = shutil.which("gh") or "/opt/homebrew/bin/gh"
CLASSES = ("Barbarian", "Sorcerer", "Necromancer", "Druid", "Rogue",
           "Paladin", "Warlock", "Spiritborn")


def run(cmd, check=True, **kw):
    r = subprocess.run(cmd, cwd=REPO, text=True, capture_output=True, **kw)
    if check and r.returncode != 0:
        raise SystemExit(f"FATAL: {' '.join(map(str, cmd))} -> {r.returncode}\n{r.stderr}")
    return r


@dataclass
class SuiteResult:
    failed: bool
    n_failures: int  # 0 when green, or when a red run's count can't be parsed
    tail: str  # last ~12 lines of pytest output for the PR body


def parse_suite_result(returncode: int, stdout: str) -> SuiteResult:
    """returncode is authoritative for pass/fail; the failure COUNT is parsed
    from pytest's summary line (`3 failed, 197 passed in ...`). A red run whose
    count can't be parsed (e.g. a collection error) reports n_failures=0 and the
    gate marker says so rather than inventing a number."""
    tail = "\n".join(stdout.strip().splitlines()[-12:])
    failed = returncode != 0
    m = re.search(r"(\d+) failed", stdout)
    n = int(m.group(1)) if m else 0
    return SuiteResult(failed, n, tail)


def regen_artifacts(classes=CLASSES) -> None:
    """Regenerate the DERIVED committed artifacts (per-class candidate + build
    docs). Gated on a green suite — see apply_suite_gate / gap A."""
    from kb.graph.builds import render_builds
    from kb.graph.candidates import render_candidates
    for cls in classes:
        (REPO / f"docs/effect-graph/candidates/{cls.lower()}.md").write_text(
            render_candidates(cls))
        (REPO / f"docs/effect-graph/builds/{cls.lower()}.md").write_text(
            render_builds(cls))


def apply_suite_gate(result: SuiteResult, report_lines: list, regen) -> None:
    """Gap A gate: run the DERIVED-artifact regen only on a green suite.

    The reprice + structural reports are the drift-pin EVIDENCE and are written
    unconditionally by the caller (a red suite is often the pins correctly
    tripping on real data changes). What is gated here is the set of DERIVED
    committed artifacts (build/candidate docs) — regenerating those against a
    broken evaluator is what corrupted the 3.1.0 refresh. `regen` is a zero-arg
    callable so the gate is unit-testable without importing the graph."""
    report_lines.append("suite:\n```\n" + result.tail + "\n```")
    if result.failed:
        detail = f"{result.n_failures} failing tests" if result.n_failures \
            else "failure count unparsed from output"
        report_lines.append(
            f"**ARTIFACT REGEN SKIPPED — suite red ({detail}); regen after "
            "fixes.** Reprice + structural reports ARE committed (drift-pin "
            "evidence); the derived build/candidate docs are NOT regenerated, to "
            "avoid committing artifacts built by a broken evaluator (gap A, the "
            "3.1.0 RandomFloat post-mortem).")
        report_lines.append(
            "**DRIFT PINS TRIPPED — adversarial review required before merge.**")
        return
    regen()
    report_lines.append("regenerated 16 candidate/build docs (suite green)")


def main() -> int:
    sys.path.insert(0, str(REPO))
    from kb.sync_maxroll import sync, status

    # P1: never touch a dirty tree or someone else's branch
    if run(["git", "status", "--porcelain"]).stdout.strip():
        raise SystemExit("FATAL: working tree dirty — refusing to run unattended")
    branch_now = run(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if branch_now != "main":
        raise SystemExit(f"FATAL: on {branch_now!r}, not main — refusing")

    st = status() or {}
    old_mx = st.get("version") if isinstance(st, dict) else getattr(st, "version", None)
    mx = sync()
    old_sha = run(["git", "-C", "vendor/d4data", "rev-parse", "HEAD"]).stdout.strip()
    run(["git", "-C", "vendor/d4data", "pull", "--ff-only"])  # P6: loud on failure
    new_sha = run(["git", "-C", "vendor/d4data", "rev-parse", "HEAD"]).stdout.strip()
    new_ver = (REPO / "vendor/d4data/buildVersion.txt").read_text().strip()

    mx_changed = mx.action == "downloaded" and mx.version != old_mx
    d4_changed = new_sha != old_sha
    if not (mx_changed or d4_changed):
        print(f"patch-day: no change (maxroll {mx.version}, d4data {new_ver})")
        return 0

    print(f"patch-day: CHANGE (maxroll {old_mx}->{mx.version}, d4data {new_ver})")
    stamp = datetime.date.today().isoformat()
    branch = f"data/patch-refresh-{new_ver.replace('.', '-')}-{stamp}"
    # P2: never clobber an existing branch
    if run(["git", "ls-remote", "--heads", "origin", branch]).stdout.strip():
        raise SystemExit(f"FATAL: {branch} already exists on origin — manual review pending?")
    run(["git", "pull", "--ff-only"])
    run(["git", "checkout", "-b", branch])

    report_lines = []
    if d4_changed:
        # reprice + structural reports are DRIFT-PIN EVIDENCE: written and
        # committed unconditionally, before the suite gate (gap A).
        from kb.graph.reprice import render_reprice_report, reprice_affixes, reprice_powers
        pe, pr_ = reprice_powers(old_sha)
        ae, ar = reprice_affixes(old_sha)
        doc = render_reprice_report(pe, pr_, f"d4data -> {new_ver} (powers)")
        doc += "\n\n" + render_reprice_report(ae, ar, f"d4data -> {new_ver} (affixes)")
        out = REPO / f"docs/effect-graph/reprice/{new_ver}.md"
        out.write_text(doc)
        report_lines.append(
            f"reprice: {pr_.compared - pr_.unchanged_mechanics} power deltas, "
            f"{ar.compared - ar.unchanged_mechanics} affix deltas -> {out.name}")

        # GAP B: structural GameBalance diff. Loud-but-nonfatal — a structural
        # differ crash must not sink the unattended refresh (reprice + gate are
        # unaffected). The report is deterministic diff-of-raw-data evidence, so
        # it commits regardless of suite status, same as the reprice report.
        try:
            from kb.graph.structural_diff import diff_structural, render_structural_report
            changes = diff_structural(old_sha, new_sha)
            sdoc = render_structural_report(changes, old_sha, new_sha, new_ver)
            sout = REPO / f"docs/effect-graph/structural/structural-changes-{new_ver}.md"
            sout.parent.mkdir(parents=True, exist_ok=True)
            sout.write_text(sdoc)
            n_changed = sum(1 for c in changes if c.changed)
            n_err = sum(1 for c in changes if c.error)
            report_lines.append(
                f"structural: {n_changed}/{len(changes)} targets changed"
                + (f", {n_err} errored" if n_err else "")
                + f" -> {sout.name}")
        except Exception as exc:  # noqa: BLE001 — cron: never kill the refresh
            report_lines.append(
                f"**STRUCTURAL DIFF FAILED (non-fatal): {exc!r}** — reprice, "
                "suite gate, and regen are unaffected.")

    # GAP A suite gate: the suite runs AFTER the data pull + reprice but BEFORE
    # regenerating committed artifacts. Green -> regen; red -> skip regen, keep
    # the (already-written) evidence reports, and mark the PR body loudly.
    suite = run([".venv/bin/python", "-m", "pytest", "-q", "-rf"], check=False)
    result = parse_suite_result(suite.returncode, suite.stdout)
    failed = result.failed
    apply_suite_gate(result, report_lines, regen_artifacts)

    run(["git", "add", "-A"])
    run(["git", "commit", "--allow-empty", "-m",
         f"Patch-day refresh: maxroll {mx.version} / d4data {new_ver}"])
    run(["git", "push", "-u", "origin", branch])
    body = ("Automated patch-day refresh (scripts/patch_day.py).\n\n"
            + "\n\n".join(report_lines)
            + "\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)")
    pr = run([GH, "pr", "create", "--title", f"Patch-day refresh: {new_ver}",
              "--body", body] + (["--draft"] if failed else []), check=False)
    print(pr.stdout or pr.stderr)
    run(["git", "checkout", "main"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
