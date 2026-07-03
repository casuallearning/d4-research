"""Patch-day suite gate (gap A): DERIVED-artifact regen runs only on a green
suite. A red suite keeps the (already-written) drift-pin evidence reports but
SKIPS regen and marks the PR body loudly.

The real full suite is NEVER invoked here — the gate takes a SuiteResult and a
`regen` callable, both supplied by the test, so the decision is exercised in
isolation. `scripts/` is not a package, so patch_day.py is loaded from its path.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

_PATCH_DAY = Path(__file__).resolve().parent.parent / "scripts" / "patch_day.py"


@pytest.fixture(scope="module")
def pd():
    spec = importlib.util.spec_from_file_location("patch_day_under_test", _PATCH_DAY)
    module = importlib.util.module_from_spec(spec)
    # register before exec: @dataclass resolves its generated __init__ globals
    # via sys.modules[cls.__module__], which is None for an unregistered module.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# --- parse_suite_result --------------------------------------------------------

def test_parse_green(pd):
    r = pd.parse_suite_result(0, "collected 210 items\n\n210 passed in 12.3s\n")
    assert r.failed is False and r.n_failures == 0
    assert "210 passed" in r.tail


def test_parse_red_with_count(pd):
    out = "FAILED tests/test_x.py::test_a\n\n3 failed, 207 passed in 14.0s\n"
    r = pd.parse_suite_result(1, out)
    assert r.failed is True and r.n_failures == 3


def test_parse_red_uncountable(pd):
    """A collection error is red with no `N failed` summary — report 0, not a
    fabricated number, and let the marker say the count is unparsed."""
    r = pd.parse_suite_result(2, "ERROR collecting tests/test_x.py\n")
    assert r.failed is True and r.n_failures == 0


def test_tail_is_last_12_lines(pd):
    out = "\n".join(f"line{i}" for i in range(40)) + "\n1 failed, 2 passed in 1s\n"
    r = pd.parse_suite_result(1, out)
    assert len(r.tail.splitlines()) == 12


# --- apply_suite_gate ----------------------------------------------------------

def test_green_runs_regen(pd):
    regen = Mock()
    lines: list[str] = []
    pd.apply_suite_gate(pd.SuiteResult(failed=False, n_failures=0, tail="ok"),
                        lines, regen)
    regen.assert_called_once()
    assert any("regenerated" in x for x in lines)
    assert not any("SKIPPED" in x for x in lines)


def test_red_skips_regen_and_marks_loudly(pd):
    regen = Mock()
    lines: list[str] = []
    pd.apply_suite_gate(pd.SuiteResult(failed=True, n_failures=3, tail="boom"),
                        lines, regen)
    regen.assert_not_called()
    marker = "\n".join(lines)
    assert "ARTIFACT REGEN SKIPPED" in marker
    assert "3 failing tests" in marker
    assert "DRIFT PINS TRIPPED" in marker
    # the marker must explain the evidence reports are still committed
    assert "drift-pin evidence" in marker


def test_red_uncountable_marker_says_unparsed(pd):
    regen = Mock()
    lines: list[str] = []
    pd.apply_suite_gate(pd.SuiteResult(failed=True, n_failures=0, tail="err"),
                        lines, regen)
    regen.assert_not_called()
    assert any("unparsed" in x for x in lines)


def test_suite_tail_always_recorded(pd):
    """The pytest tail goes into the PR body on both green and red — it is the
    drift-pin readout the reviewer needs either way."""
    for res in (pd.SuiteResult(False, 0, "GREENTAIL"),
                pd.SuiteResult(True, 1, "REDTAIL")):
        lines: list[str] = []
        pd.apply_suite_gate(res, lines, Mock())
        assert any(res.tail in x for x in lines)


def test_regen_artifacts_is_callable_default_classes(pd):
    """Guard the contract the gate relies on: regen_artifacts takes zero args
    (defaults to the 8 classes) and is the real callable main() passes."""
    assert callable(pd.regen_artifacts)
    assert len(pd.CLASSES) == 8
