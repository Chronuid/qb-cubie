"""RED contract specifications for RUN-3: RBT ReviewTrace return value & JsonReporter parity.

Covers mutants M1-M10 from HYPOTHESIS_RUN-3.md (E1-E6):
- M1: ReviewTrace & ReviewTraceReporter SSOT exports, __all__, and isolated MyPy probes.
- M2: ReviewTrace.__post_init__ STATE-GUARDs and valid edge-case normalization.
- M3: RBT.run() -> ReviewTrace & rbt.review_trace across reviewers, targets, tags, and run_ids.
- M4: Lifecycle reset on pre-report errors, inspection after PytestReporter failure, and copy isolation.
- M5: Backward-compatible dual dispatch in RBT._report() and accepts_review_trace STATE-GUARD.
- M6: PytestReporter.report(ReviewTrace) direct/delayed formatting and python -O resilience.
- M7: JsonReporter schema_version=1 / kind='review' direct/delayed persistence and python -I read probe.
- M8: Standalone ReviewData, non-JSON values/cycles/broken __repr__, dispatch precedence, and STATE-GUARDs.
- M9: Atomic replacement on os.replace failure, OSError propagation, and multi-run stability.
- M10: Non-regression of RunTrace and ServiceReportProtocol schema_version=1 JSON formats.
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import math
import os
import re
import subprocess
import sys
from collections import deque
from collections.abc import Callable
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
from typing import Any, ClassVar

import pytest

from qb_cubie import EBT, JsonReporter, PytestReporter, WorldState
from qb_cubie.core.protocols import ReviewData
from qb_cubie.core.rbt import RBT, HeadlessReviewer, HumanReviewer
from qb_cubie.core.service_core.reporting import ServiceReport

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PATH = str(PROJECT_ROOT / "src")
REVIEW_JSON_KEYS: frozenset[str] = frozenset(
    {
        "schema_version",
        "kind",
        "run_id",
        "target",
        "check",
        "reviewer_name",
        "passed",
        "duration",
        "tags",
        "report",
    }
)
RUN_TRACE_JSON_KEYS: frozenset[str] = frozenset(
    {
        "schema_version",
        "run_id",
        "target",
        "expect",
        "evaluation",
        "duration",
        "pre_quantor",
        "post_quantor",
        "arena",
        "traces",
    }
)
SERVICE_REPORT_JSON_KEYS: frozenset[str] = frozenset(
    {
        "schema_version",
        "service",
        "target",
        "passed",
        "files_checked",
        "changed_files",
        "diagnostics",
        "metadata",
    }
)
_UNSET: Any = object()


class _StubReviewer:
    """Returns a configured ReviewData (or raises) and records review invocations."""

    def __init__(self, result: Any, *, error: BaseException | None = None) -> None:
        self.result = result
        self.error = error
        self.calls: list[tuple[str | None, str]] = []

    def review(self, target: str | None, check: str) -> ReviewData:
        self.calls.append((target, check))
        if self.error is not None:
            raise self.error
        return self.result


class _RecordingDataReporter:
    """Legacy Reporter[ReviewData] without accepts_review_trace opt-in."""

    def __init__(self) -> None:
        self.results: list[ReviewData] = []

    def report(self, result: ReviewData) -> None:
        self.results.append(result)


class _ClassAttrTraceReporter:
    """Custom ReviewTraceReporter opting in via ClassVar[bool] = True."""

    accepts_review_trace: ClassVar[bool] = True

    def __init__(self) -> None:
        self.traces: list[Any] = []

    def report(self, trace: Any, /) -> None:
        self.traces.append(trace)


class _PropertyTraceReporter:
    """Custom ReviewTraceReporter opting in via a read-only boolean property."""

    def __init__(self) -> None:
        self.traces: list[Any] = []

    @property
    def accepts_review_trace(self) -> bool:
        return True

    def report(self, trace: Any, /) -> None:
        self.traces.append(trace)


class _BrokenRepr:
    """Object whose __repr__ raises on every call to test diagnostic resilience."""

    def __repr__(self) -> str:
        raise RuntimeError("repr exploded")


def _sample_target_function() -> str:
    return "ok"


def _get_review_trace_cls() -> Any:
    """Dynamically resolve ReviewTrace so test collection succeeds before implementation."""
    protocols_mod: Any = importlib.import_module("qb_cubie.core.protocols")
    assert hasattr(protocols_mod, "ReviewTrace"), "qb_cubie.core.protocols must define ReviewTrace."
    return protocols_mod.ReviewTrace


def _build_review_trace(**kwargs: Any) -> Any:
    """Construct ReviewTrace dynamically with valid defaults for omitted fields."""
    defaults: dict[str, Any] = {
        "run_id": "cubie_review_0001",
        "check": "Verify quality",
        "target": "SampleTarget",
        "reviewer_name": "HeadlessReviewer",
        "passed": True,
        "report": {"text": "Looks good"},
        "tags": {"origin": "core"},
        "duration": 0.01,
    }
    defaults.update(kwargs)
    trace_cls = _get_review_trace_cls()
    return trace_cls(**defaults)


def _make_rbt(
    *,
    check: str = "Verify quality",
    target: Any = "SampleTarget",
    reviewer: Any = None,
    tags: Any = None,
    reporter: Any = _UNSET,
) -> RBT:
    """Instantiate RBT through Any so RED tests stay MyPy-clean before reporter union expands."""
    ctor: Any = RBT
    kwargs: dict[str, Any] = {
        "check": check,
        "target": target,
        "reviewer": reviewer,
        "tags": tags,
    }
    if reporter is not _UNSET:
        kwargs["reporter"] = reporter
    return ctor(**kwargs)


def _run_rbt(rbt: RBT) -> Any:
    """Invoke RBT.run() dynamically so RED tests stay MyPy-clean while run() returns None."""
    run_fn: Callable[[], Any] = rbt.run
    return run_fn()


def _read_review_trace(rbt: RBT) -> Any:
    """Read rbt.review_trace with an explicit assertion if the attribute is missing."""
    assert hasattr(rbt, "review_trace"), "RBT must expose a public 'review_trace' attribute."
    dynamic_rbt: Any = rbt
    return dynamic_rbt.review_trace


def _report_with(reporter: Any, payload: Any) -> None:
    """Call reporter.report(payload) dynamically so RED tests pass static mypy."""
    reporter.report(payload)


def _run_mypy_snippet(tmp_path: Path, filename: str, source: str) -> subprocess.CompletedProcess[str]:
    """Run mypy in an isolated cache against a generated snippet using src/ on MYPYPATH."""
    probe_file = tmp_path / filename
    probe_file.write_text(source, encoding="utf-8")
    config_file = tmp_path / "mypy.ini"
    config_file.write_text("[mypy]\n", encoding="utf-8")
    env = {
        **os.environ,
        "MYPYPATH": SRC_PATH,
        "MYPY_CACHE_DIR": str(tmp_path / "mypy-cache"),
    }
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy",
            f"--config-file={config_file}",
            "--show-error-codes",
            "--no-error-summary",
            "--no-pretty",
            str(probe_file),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        env=env,
        check=False,
    )


def _configure_mock_tk_session(
    monkeypatch: pytest.MonkeyPatch,
    reviewer: HumanReviewer,
    *sessions: tuple[str, str],
) -> None:
    """Replace Tkinter widgets so HumanReviewer can execute without a display."""
    pending = deque(sessions)

    def create_window() -> SimpleNamespace:
        assert pending, "Unexpected extra review window"
        decision, text = pending.popleft()
        window = SimpleNamespace(
            title=lambda *args: None,
            attributes=lambda *args: None,
            destroyed=False,
            text=text,
        )

        def destroy() -> None:
            window.destroyed = True

        def wait_window() -> None:
            if decision == "pass":
                reviewer._on_pass()
            elif decision == "fail":
                reviewer._on_fail()
            else:
                destroy()

        window.destroy = destroy
        window.wait_window = wait_window
        return window

    def build_widgets(self: Any) -> None:
        self._text_widget = SimpleNamespace(get=lambda *args: self._root.text)

    monkeypatch.setattr("qb_cubie.core.rbt._load_tk", lambda: SimpleNamespace(Tk=create_window))
    monkeypatch.setattr(HumanReviewer, "_build_widgets", build_widgets)


def _strict_json_loads(raw: str) -> dict[str, Any]:
    """Parse JSON while rejecting NaN/Infinity constants strictly."""

    def _reject_constant(token: str) -> Any:
        raise ValueError(f"Non-standard JSON constant encountered: {token!r}")

    parsed = json.loads(raw, parse_constant=_reject_constant)
    assert isinstance(parsed, dict)
    return parsed


# ========== M1: EXPORTS, __all__, RUNTIME PROTOCOL, AND ISOLATED MYPY PROBES =========================================


def test_m1_review_trace_and_reporter_protocol_exports_and_all(tmp_path: Path) -> None:
    """M1: ReviewTrace and ReviewTraceReporter should be SSOT in protocols and re-exported in core and top-level."""
    protocols_mod: Any = importlib.import_module("qb_cubie.core.protocols")
    core_mod: Any = importlib.import_module("qb_cubie.core")
    root_mod: Any = importlib.import_module("qb_cubie")

    for symbol in ("ReviewTrace", "ReviewTraceReporter"):
        assert hasattr(protocols_mod, symbol), f"qb_cubie.core.protocols must define {symbol}."
        assert hasattr(core_mod, symbol), f"qb_cubie.core must re-export {symbol}."
        assert hasattr(root_mod, symbol), f"qb_cubie must re-export {symbol}."
        assert symbol in getattr(core_mod, "__all__", []), f"{symbol} missing from qb_cubie.core.__all__."
        assert symbol in getattr(root_mod, "__all__", []), f"{symbol} missing from qb_cubie.__all__."
        assert getattr(core_mod, symbol) is getattr(protocols_mod, symbol)
        assert getattr(root_mod, symbol) is getattr(protocols_mod, symbol)

    trace_cls = protocols_mod.ReviewTrace
    protocol_cls = protocols_mod.ReviewTraceReporter
    assert dataclasses.is_dataclass(trace_cls), "ReviewTrace must be a dataclass."
    field_names = [f.name for f in dataclasses.fields(trace_cls)]
    assert field_names == [
        "run_id",
        "check",
        "target",
        "reviewer_name",
        "passed",
        "report",
        "tags",
        "duration",
    ]
    assert getattr(JsonReporter, "accepts_review_trace", None) is True
    assert isinstance(JsonReporter(tmp_path / "probe.json"), protocol_cls)
    assert isinstance(_ClassAttrTraceReporter(), protocol_cls)
    assert isinstance(_PropertyTraceReporter(), protocol_cls)
    assert not isinstance(_RecordingDataReporter(), protocol_cls)
    assert not isinstance(PytestReporter(), protocol_cls)


def test_m1_mypy_accepts_review_trace_return_and_valid_reporters(tmp_path: Path) -> None:
    """M1 (positive probe): MyPy should accept ReviewTrace return, JsonReporter, PytestReporter, and custom reporters."""
    snippet = """\
from pathlib import Path
from typing import ClassVar
from qb_cubie import JsonReporter, PytestReporter, ReviewTrace, ReviewTraceReporter
from qb_cubie.core import (
    ReviewTrace as CoreReviewTrace,
    ReviewTraceReporter as CoreReviewTraceReporter,
)
from qb_cubie.core.protocols import (
    ReviewData,
    ReviewTrace as ProtoReviewTrace,
    ReviewTraceReporter as ProtoReviewTraceReporter,
)
from qb_cubie.core.rbt import HeadlessReviewer, RBT


class LegacyDataReporter:
    def report(self, result: ReviewData) -> None:
        _ = result.passed


class ClassVarTraceReporter:
    accepts_review_trace: ClassVar[bool] = True

    def report(self, trace: ReviewTrace, /) -> None:
        _ = trace.run_id


class PropertyTraceReporter:
    @property
    def accepts_review_trace(self) -> bool:
        return True

    def report(self, trace: ReviewTrace, /) -> None:
        _ = trace.reviewer_name


reviewer = HeadlessReviewer(answer=True)
json_rep = JsonReporter(Path("review.json"))
pytest_rep = PytestReporter()
class_trace_rep: ReviewTraceReporter = ClassVarTraceReporter()
prop_trace_rep: CoreReviewTraceReporter = PropertyTraceReporter()
json_as_proto: ProtoReviewTraceReporter = json_rep

rbt_default = RBT(check="c", reviewer=reviewer)
trace_default: ReviewTrace = rbt_default.run()
stored_trace: ReviewTrace | None = rbt_default.review_trace

trace_json: CoreReviewTrace = RBT(check="c", reviewer=reviewer, reporter=json_rep).run()
trace_legacy: ProtoReviewTrace = RBT(check="c", reviewer=reviewer, reporter=LegacyDataReporter()).run()
trace_class: ReviewTrace = RBT(check="c", reviewer=reviewer, reporter=class_trace_rep).run()
trace_prop: ReviewTrace = RBT(check="c", reviewer=reviewer, reporter=prop_trace_rep).run()
trace_silent: ReviewTrace = RBT(check="c", reviewer=reviewer, reporter=None).run()

pytest_rep.report(trace_default)
json_rep.report(trace_silent)
json_rep.report(ReviewData(passed=True))
_ = (stored_trace, trace_json, trace_legacy, trace_class, trace_prop, json_as_proto)
"""
    proc = _run_mypy_snippet(tmp_path, "positive_review_trace_probe.py", snippet)
    assert proc.returncode == 0, f"MyPy rejected valid ReviewTrace/reporter usage:\n{proc.stdout}\n{proc.stderr}"


def test_m1_mypy_rejects_unopted_trace_reporter_and_invalid_reporter_calls(tmp_path: Path) -> None:
    """M1 (negative probe): MyPy should emit line-exact [arg-type] for unopted trace reporters and invalid payloads."""
    header = [
        "from pathlib import Path",
        "from qb_cubie import JsonReporter, PytestReporter, ReviewTrace",
        "from qb_cubie.core.rbt import HeadlessReviewer, RBT",
        "",
        "class UnoptedTraceReporter:",
        "    def report(self, trace: ReviewTrace) -> None:",
        "        _ = trace.run_id",
        "",
        "class WrongTypeReporter:",
        "    def report(self, trace: int) -> None:",
        "        _ = trace",
        "",
        "reviewer = HeadlessReviewer(answer=True)",
        "json_rep = JsonReporter(Path('review.json'))",
        "pytest_rep = PytestReporter()",
    ]
    bad_calls = [
        ("rbt_unopted_trace_reporter", "RBT(check='c', reviewer=reviewer, reporter=UnoptedTraceReporter())"),
        ("rbt_wrong_type_reporter", "RBT(check='c', reviewer=reviewer, reporter=WrongTypeReporter())"),
        ("json_reporter_int", "json_rep.report(123)"),
        ("pytest_reporter_int", "pytest_rep.report(123)"),
    ]
    lines = list(header)
    expected_lines: dict[int, str] = {}
    for label, call in bad_calls:
        lines.append(call)
        expected_lines[len(lines)] = label

    proc = _run_mypy_snippet(tmp_path, "negative_review_trace_probe.py", "\n".join(lines) + "\n")
    assert proc.returncode != 0, "MyPy unexpectedly accepted invalid reporter usage."
    assert "[attr-defined]" not in proc.stdout, (
        f"Import/export error masked MyPy negative probe:\n{proc.stdout}\n{proc.stderr}"
    )

    arg_type_lines = {
        int(match.group(1))
        for match in re.finditer(r":(\d+): error: .*\[arg-type\]", proc.stdout)
    }
    missing = {
        f"line {line_no} ({label})"
        for line_no, label in expected_lines.items()
        if line_no not in arg_type_lines
    }
    assert not missing, (
        f"Missing [arg-type] diagnostics for {sorted(missing)}.\n"
        f"MyPy output:\n{proc.stdout}\n{proc.stderr}"
    )


# ========== M2: REVIEWTRACE.__post_init__ STATE-GUARDS & EDGE CASES ==================================================


@pytest.mark.parametrize(
    "overrides, expected_exc",
    [
        ({"run_id": ""}, ValueError),
        ({"run_id": "   \t "}, ValueError),
        ({"run_id": 123}, TypeError),
        ({"run_id": None}, TypeError),
        ({"check": 123}, TypeError),
        ({"check": None}, TypeError),
        ({"target": 42}, TypeError),
        ({"target": ["x"]}, TypeError),
        ({"reviewer_name": ""}, ValueError),
        ({"reviewer_name": "  "}, ValueError),
        ({"reviewer_name": 123}, TypeError),
        ({"reviewer_name": None}, TypeError),
        ({"passed": 1}, TypeError),
        ({"passed": 0}, TypeError),
        ({"passed": None}, TypeError),
        ({"passed": "True"}, TypeError),
        ({"report": "bad"}, TypeError),
        ({"report": None}, TypeError),
        ({"report": [("k", "v")]}, TypeError),
        ({"report": 99}, TypeError),
        ({"tags": "smoke"}, TypeError),
        ({"tags": {1: "a"}}, TypeError),
        ({"tags": ["ok", 2]}, TypeError),
        ({"tags": {"a"}}, TypeError),
        ({"duration": True}, TypeError),
        ({"duration": False}, TypeError),
        ({"duration": "0.5"}, TypeError),
        ({"duration": -0.001}, ValueError),
        ({"duration": -1}, ValueError),
        ({"duration": float("nan")}, ValueError),
        ({"duration": float("inf")}, ValueError),
        ({"duration": float("-inf")}, ValueError),
    ],
    ids=[
        "run_id-empty",
        "run_id-blank",
        "run_id-int",
        "run_id-none",
        "check-int",
        "check-none",
        "target-int",
        "target-list",
        "reviewer_name-empty",
        "reviewer_name-blank",
        "reviewer_name-int",
        "reviewer_name-none",
        "passed-int-1",
        "passed-int-0",
        "passed-none",
        "passed-str",
        "report-str",
        "report-none",
        "report-list",
        "report-int",
        "tags-str",
        "tags-int-key",
        "tags-non-str-item",
        "tags-set",
        "duration-bool-true",
        "duration-bool-false",
        "duration-str",
        "duration-negative-float",
        "duration-negative-int",
        "duration-nan",
        "duration-pos-inf",
        "duration-neg-inf",
    ],
)
def test_m2_review_trace_state_guards_reject_invalid_fields(
    overrides: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """M2: Check whether ReviewTrace.__post_init__ applies STATE-GUARDs across all fields."""
    with pytest.raises(expected_exc, match=r"STATE-GUARD:"):
        _build_review_trace(**overrides)


def test_m2_review_trace_accepts_valid_edge_values_and_shallow_copies_containers() -> None:
    """M2 (positive edge probe): valid boundary values should pass and report/tags should be shallow-copied."""
    source_report = {"text": "Initial"}
    source_tags = {"origin": "core"}
    minimal = _build_review_trace(
        check="",
        target=None,
        passed=False,
        report={},
        tags={},
        duration=0.0,
    )
    assert minimal.check == ""
    assert minimal.target is None
    assert minimal.passed is False
    assert minimal.report == {}
    assert minimal.tags == {}
    assert minimal.duration == 0.0

    with_int_zero_duration = _build_review_trace(
        report=MappingProxyType(source_report),
        tags=("smoke", "fast"),
        duration=0,
    )
    assert type(with_int_zero_duration.report) is dict
    assert with_int_zero_duration.report == {"text": "Initial"}
    assert with_int_zero_duration.tags == ["smoke", "fast"]
    assert with_int_zero_duration.duration == 0.0

    copied = _build_review_trace(report=source_report, tags=source_tags, duration=None)
    source_report["text"] = "Mutated"
    source_tags["origin"] = "mutated"
    assert copied.report == {"text": "Initial"}
    assert copied.tags == {"origin": "core"}
    assert copied.duration is None


# ========== M3: RBT.run() -> ReviewTrace & rbt.review_trace ==========================================================


@pytest.mark.parametrize("passed", [True, False], ids=["pass", "fail"])
def test_m3_rbt_run_returns_review_trace_for_headless_reviewer(passed: bool) -> None:
    """M3: RBT.run() with HeadlessReviewer should return ReviewTrace and update rbt.review_trace."""
    trace_cls = _get_review_trace_cls()
    rbt = _make_rbt(
        check="Headless quality check",
        target="SpecDoc",
        reviewer=HeadlessReviewer(answer=passed),
        tags={"origin": "ci"},
        reporter=None,
    )
    trace = _run_rbt(rbt)

    assert isinstance(trace, trace_cls)
    assert trace is _read_review_trace(rbt)
    assert isinstance(trace.run_id, str) and trace.run_id.startswith("cubie_review_")
    assert trace.check == "Headless quality check"
    assert trace.target == "SpecDoc"
    assert trace.reviewer_name == "HeadlessReviewer"
    assert trace.passed is passed
    assert trace.report == {}
    assert trace.tags == {"origin": "ci"}
    assert isinstance(trace.duration, float) and math.isfinite(trace.duration) and trace.duration >= 0.0


@pytest.mark.parametrize(
    "decision, note, expected_passed, expected_report",
    [
        ("pass", "Approved in GUI", True, {"text": "Approved in GUI"}),
        ("close", "Ignored unsubmitted", False, {}),
    ],
    ids=["human-pass", "human-close-fail"],
)
def test_m3_rbt_run_returns_review_trace_for_human_reviewer(
    monkeypatch: pytest.MonkeyPatch,
    decision: str,
    note: str,
    expected_passed: bool,
    expected_report: dict[str, Any],
) -> None:
    """M3: RBT.run() with HumanReviewer should return ReviewTrace with reviewer_name='HumanReviewer'."""
    trace_cls = _get_review_trace_cls()
    reviewer = HumanReviewer()
    _configure_mock_tk_session(monkeypatch, reviewer, (decision, note))
    rbt = _make_rbt(
        check="Manual UX check",
        target="Dialog",
        reviewer=reviewer,
        tags=["manual", "ui"],
        reporter=None,
    )
    trace = _run_rbt(rbt)

    assert isinstance(trace, trace_cls)
    assert trace is _read_review_trace(rbt)
    assert trace.reviewer_name == "HumanReviewer"
    assert trace.check == "Manual UX check"
    assert trace.target == "Dialog"
    assert trace.passed is expected_passed
    assert trace.report == expected_report
    assert trace.tags == ["manual", "ui"]
    assert isinstance(trace.duration, float) and trace.duration >= 0.0


@pytest.mark.parametrize(
    "raw_target, expected_target",
    [
        (None, None),
        ("LiteralTarget", "LiteralTarget"),
        (_sample_target_function, "_sample_target_function"),
        (Path("docs/sample.md"), str(Path("docs/sample.md"))),
    ],
    ids=["none-target", "str-target", "callable-target", "path-target"],
)
def test_m3_rbt_run_normalizes_target_and_enforces_reviewer_tag_precedence(
    raw_target: Any,
    expected_target: str | None,
) -> None:
    """M3: ReviewTrace should record normalized target and preserve reviewer tag precedence."""
    trace_cls = _get_review_trace_cls()
    reviewer = _StubReviewer(
        ReviewData(passed=True, report={"text": "Detailed", "score": 10}, tags=["reviewer-wins"])
    )
    rbt = _make_rbt(
        check="Precedence check",
        target=raw_target,
        reviewer=reviewer,
        tags={"origin": "rbt-fallback"},
        reporter=None,
    )
    trace = _run_rbt(rbt)

    assert isinstance(trace, trace_cls)
    assert trace.target == expected_target
    assert trace.reviewer_name == "_StubReviewer"
    assert trace.passed is True
    assert trace.report == {"text": "Detailed", "score": 10}
    assert trace.tags == ["reviewer-wins"]


def test_m3_repeated_rbt_runs_generate_distinct_run_ids() -> None:
    """M3: Consecutive RBT.run() executions should produce distinct ReviewTrace objects and run_ids."""
    rbt = _make_rbt(
        check="Repeat check",
        target="Spec",
        reviewer=HeadlessReviewer(answer=True),
        reporter=None,
    )
    first = _run_rbt(rbt)
    second = _run_rbt(rbt)

    assert first is not second
    assert first.run_id != second.run_id
    assert _read_review_trace(rbt) is second


# ========== M4: LIFECYCLE RESET, INSPECTION AFTER PYTEST FAILURE, AND COPY ISOLATION =================================


@pytest.mark.parametrize(
    "failure_mode, expected_exc",
    [
        ("invalid_tags", TypeError),
        ("reviewer_raises", RuntimeError),
        ("none_result", RuntimeError),
    ],
    ids=["arrange-invalid-tags", "review-exception", "review-none-result"],
)
def test_m4_review_trace_resets_before_failed_rerun(
    failure_mode: str,
    expected_exc: type[Exception],
) -> None:
    """M4: rbt.review_trace should start as None and reset to None when a subsequent run fails pre-report."""
    reviewer = _StubReviewer(ReviewData(passed=True, report={"text": "Run 1"}))
    rbt = _make_rbt(check="Lifecycle check", target="Target", reviewer=reviewer, reporter=None)
    assert _read_review_trace(rbt) is None

    first = _run_rbt(rbt)
    assert first is _read_review_trace(rbt)

    if failure_mode == "invalid_tags":
        dynamic_rbt: Any = rbt
        dynamic_rbt.tags = "not-valid-tags"
    elif failure_mode == "reviewer_raises":
        reviewer.error = RuntimeError("reviewer exploded")
    else:
        reviewer.result = None

    with pytest.raises(expected_exc):
        _run_rbt(rbt)

    assert _read_review_trace(rbt) is None
    assert rbt._result is None


def test_m4_review_trace_remains_inspectable_after_pytest_reporter_assertion() -> None:
    """M4: Failed default PytestReporter run should raise AssertionError while keeping rbt.review_trace populated."""
    trace_cls = _get_review_trace_cls()
    reviewer = _StubReviewer(ReviewData(passed=False, report={"text": "Failed gate"}))
    rbt = _make_rbt(
        check="CI gate",
        target="ReleaseNotes",
        reviewer=reviewer,
        tags={"stage": "ci"},
    )
    with pytest.raises(AssertionError, match="Failed gate"):
        _run_rbt(rbt)

    trace = _read_review_trace(rbt)
    assert isinstance(trace, trace_cls)
    assert trace.passed is False
    assert trace.check == "CI gate"
    assert trace.target == "ReleaseNotes"
    assert trace.reviewer_name == "_StubReviewer"
    assert trace.report == {"text": "Failed gate"}
    assert trace.tags == {"stage": "ci"}


@pytest.mark.parametrize(
    "initial_tags, mutate_tags",
    [
        ({"origin": "core"}, lambda t: t.__setitem__("origin", "mutated")),
        (["smoke"], lambda t: t.append("mutated")),
    ],
    ids=["dict-tags", "list-tags"],
)
def test_m4_review_trace_isolates_report_and_tags_from_post_run_mutations(
    initial_tags: Any,
    mutate_tags: Callable[[Any], None],
) -> None:
    """M4: Mutating rbt.tags or rbt._result after run() should not alter the returned ReviewTrace."""
    original_tags_snapshot = dict(initial_tags) if isinstance(initial_tags, dict) else list(initial_tags)
    reviewer = _StubReviewer(ReviewData(passed=True, report={"text": "Frozen"}))
    rbt = _make_rbt(
        check="Isolation check",
        target="Spec",
        reviewer=reviewer,
        tags=initial_tags,
        reporter=None,
    )
    trace = _run_rbt(rbt)

    mutate_tags(rbt.tags)
    assert rbt._result is not None
    rbt._result.report["text"] = "Tampered"
    mutate_tags(rbt._result.tags)

    assert trace.tags == original_tags_snapshot
    assert trace.report == {"text": "Frozen"}


def test_m4_direct_pipeline_report_without_start_run_generates_defensive_run_id() -> None:
    """M4: Manual _arrange/_review/_report invocation should still produce a valid ReviewTrace with run_id."""
    trace_cls = _get_review_trace_cls()
    rbt = _make_rbt(
        check="Manual pipe",
        target="PipeTarget",
        reviewer=_StubReviewer(ReviewData(passed=True, report={"text": "Direct"})),
        reporter=None,
    )
    rbt._arrange()
    rbt._review()
    report_fn: Callable[[], Any] = rbt._report
    trace = report_fn()

    assert isinstance(trace, trace_cls)
    assert trace is _read_review_trace(rbt)
    assert isinstance(trace.run_id, str) and trace.run_id.startswith("cubie_review_")


# ========== M5: DUAL DISPATCH IN RBT._report() & STATE-GUARD =========================================================


@pytest.mark.parametrize("passed", [True, False], ids=["pass", "fail"])
def test_m5_legacy_reporter_gets_review_data_while_trace_reporters_get_review_trace(passed: bool) -> None:
    """M5: Legacy Reporter[ReviewData] should keep identity; ReviewTraceReporter should receive ReviewTrace."""
    trace_cls = _get_review_trace_cls()

    # Legacy Reporter[ReviewData]
    legacy_result = ReviewData(passed=passed, report={"text": "Legacy"})
    legacy_reporter = _RecordingDataReporter()
    legacy_rbt = _make_rbt(
        check="Legacy dispatch",
        target="T1",
        reviewer=_StubReviewer(legacy_result),
        reporter=legacy_reporter,
    )
    legacy_trace = _run_rbt(legacy_rbt)
    assert isinstance(legacy_trace, trace_cls)
    assert legacy_trace is _read_review_trace(legacy_rbt)
    assert len(legacy_reporter.results) == 1
    assert legacy_reporter.results[0] is legacy_result
    assert legacy_rbt._result is legacy_result

    # Opt-in ReviewTraceReporter (ClassVar & @property)
    for trace_reporter in (_ClassAttrTraceReporter(), _PropertyTraceReporter()):
        result = ReviewData(passed=passed, report={"text": "Trace"})
        rbt = _make_rbt(
            check="Trace dispatch",
            target="T2",
            reviewer=_StubReviewer(result),
            reporter=trace_reporter,
        )
        trace = _run_rbt(rbt)
        assert isinstance(trace, trace_cls)
        assert trace is _read_review_trace(rbt)
        assert len(trace_reporter.traces) == 1
        assert trace_reporter.traces[0] is trace
        assert rbt._result is result


@pytest.mark.parametrize(
    "bad_flag",
    [False, 1, "yes", None],
    ids=["bool-false", "int-1", "str-yes", "none"],
)
def test_m5_invalid_accepts_review_trace_triggers_state_guard_without_calling_report(
    bad_flag: Any,
) -> None:
    """M5: Any accepts_review_trace value other than True should trigger STATE-GUARD TypeError without reporting."""
    calls: list[Any] = []

    class _BadOptInReporter:
        accepts_review_trace: Any = bad_flag

        def report(self, trace: Any, /) -> None:
            calls.append(trace)

    rbt = _make_rbt(
        check="Guard check",
        target="T",
        reviewer=_StubReviewer(ReviewData(passed=True)),
        reporter=_BadOptInReporter(),
    )
    with pytest.raises(TypeError, match=r"STATE-GUARD:.*accepts_review_trace"):
        _run_rbt(rbt)

    assert calls == []


# ========== M6: PYTESTREPORTER.REPORT(REVIEWTRACE) & PYTHON -O =======================================================


def test_m6_pytest_reporter_accepts_passing_review_trace_without_error() -> None:
    """M6: PytestReporter().report(ReviewTrace(passed=True)) should succeed without raising."""
    trace = _build_review_trace(passed=True, report={"text": "Clean"}, tags={"origin": "core"})
    _report_with(PytestReporter(), trace)


@pytest.mark.parametrize(
    "tags, report, expected_message",
    [
        (
            {"origin": "core", "kind": "review"},
            {"text": "Needs work"},
            "\n--- Report ---\nTags: origin=core, kind=review\n- text: Needs work",
        ),
        (
            ["smoke", "ci"],
            {"text": "Needs work"},
            "\n--- Report ---\nTags: smoke, ci\n- text: Needs work",
        ),
        (
            None,
            {"text": "Plain failure"},
            "\n--- Report ---\n- text: Plain failure",
        ),
        (
            {},
            {"text": "Empty dict tags"},
            "\n--- Report ---\n- text: Empty dict tags",
        ),
        (
            [],
            {"text": "Empty list tags"},
            "\n--- Report ---\n- text: Empty list tags",
        ),
        (
            {"origin": "core"},
            {"tags": "from-report", "text": "Collision"},
            "\n--- Report ---\nTags: origin=core\n- tags: from-report\n- text: Collision",
        ),
    ],
    ids=["dict-tags", "list-tags", "none-tags", "empty-dict-tags", "empty-list-tags", "report-tags-collision"],
)
def test_m6_pytest_reporter_delayed_review_trace_renders_exact_failure_report(
    tags: Any,
    report: dict[str, Any],
    expected_message: str,
) -> None:
    """M6: Delayed PytestReporter().report(trace) should format failed ReviewTrace identically to ReviewData."""
    rbt = _make_rbt(
        check="Delayed check",
        target="Spec",
        reviewer=_StubReviewer(ReviewData(passed=False, report=report)),
        tags=tags,
        reporter=None,
    )
    trace = _run_rbt(rbt)

    with pytest.raises(AssertionError) as err:
        _report_with(PytestReporter(), trace)

    assert str(err.value) == expected_message


@pytest.mark.parametrize("passed", [False, True], ids=["fail-under-O", "pass-under-O"])
def test_m6_pytest_reporter_enforces_review_trace_assertions_under_python_optimize(passed: bool) -> None:
    """M6: PytestReporter().report(ReviewTrace) should stay effective under python -O."""
    script = (
        f"import sys\nsys.path.insert(0, {SRC_PATH!r})\n"
        "if __debug__:\n    raise RuntimeError('Optimization mode not active')\n"
        "from qb_cubie import PytestReporter, ReviewTrace\n"
        f"trace = ReviewTrace(run_id='cubie_review_opt', check='Opt check', target='T', "
        f"reviewer_name='HeadlessReviewer', passed={passed!r}, "
        "report={'text': 'Opt failure'}, tags={'origin': 'ci'}, duration=0.0)\n"
        "PytestReporter().report(trace)\n"
    )
    proc = subprocess.run(
        [sys.executable, "-O", "-c", script],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=False,
    )
    if passed:
        assert proc.returncode == 0, proc.stderr
    else:
        assert proc.returncode != 0
        assert "AssertionError" in proc.stderr
        assert "--- Report ---" in proc.stderr
        assert "Tags: origin=ci" in proc.stderr
        assert "- text: Opt failure" in proc.stderr


# ========== M7: JSONREPORTER PARITY (DIRECT, DELAYED, SCHEMA_VERSION=1, PYTHON -I) ===================================


@pytest.mark.parametrize("mode", ["direct", "delayed"], ids=["direct", "delayed"])
@pytest.mark.parametrize("passed", [True, False], ids=["pass", "fail"])
@pytest.mark.parametrize(
    "tags, raw_target, expected_target",
    [
        ({"origin": "user", "priority": 2}, "CheckoutPage", "CheckoutPage"),
        (["ui", "a11y"], _sample_target_function, "_sample_target_function"),
        (None, None, None),
    ],
    ids=["dict-tags-str-target", "list-tags-callable-target", "none-tags-none-target"],
)
def test_m7_json_reporter_persists_rbt_review_trace_schema_v1(
    tmp_path: Path,
    mode: str,
    passed: bool,
    tags: Any,
    raw_target: Any,
    expected_target: str | None,
) -> None:
    """M7: JsonReporter should write schema_version=1 / kind='review' JSON directly and delayed without asserting."""
    out_path = tmp_path / "review.json"
    reviewer = _StubReviewer(ReviewData(passed=passed, report={"text": "Audit verdict", "score": 4}))
    reporter: Any = JsonReporter(out_path) if mode == "direct" else None
    rbt = _make_rbt(
        check="Release audit",
        target=raw_target,
        reviewer=reviewer,
        tags=tags,
        reporter=reporter,
    )
    trace = _run_rbt(rbt)
    if mode == "delayed":
        assert not out_path.exists()
        _report_with(JsonReporter(out_path), trace)

    raw_text = out_path.read_text(encoding="utf-8")
    assert raw_text.endswith("\n")
    raw_text.encode("ascii")
    doc = _strict_json_loads(raw_text)

    assert set(doc.keys()) == REVIEW_JSON_KEYS
    assert type(doc["schema_version"]) is int and doc["schema_version"] == 1
    assert doc["kind"] == "review"
    assert doc["run_id"] == trace.run_id
    assert doc["target"] == expected_target
    assert doc["check"] == "Release audit"
    assert doc["reviewer_name"] == "_StubReviewer"
    assert doc["passed"] is passed
    assert isinstance(doc["duration"], float) and doc["duration"] == trace.duration and doc["duration"] >= 0.0
    assert doc["tags"] == tags
    assert doc["report"] == {"text": "Audit verdict", "score": 4}


def test_m7_json_reporter_review_trace_readable_in_isolated_python_process(tmp_path: Path) -> None:
    """M7: Persisted RBT JSON artifact should be self-contained and readable via stdlib-only python -I."""
    out_path = tmp_path / "isolated_review.json"
    reviewer = _StubReviewer(
        ReviewData(
            passed=False,
            report={"text": "Ümlaut ✓", "line": 7},
            tags={"origin": "audit"},
        )
    )
    rbt = _make_rbt(
        check="Audit check",
        target="docs/spec.md",
        reviewer=reviewer,
        reporter=JsonReporter(out_path),
    )
    trace = _run_rbt(rbt)

    reader_code = (
        "import json, pathlib, sys; "
        "d = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')); "
        "assert d['schema_version'] == 1; "
        "assert d['kind'] == 'review'; "
        "assert d['passed'] is False; "
        "assert d['target'] == 'docs/spec.md'; "
        "assert d['check'] == 'Audit check'; "
        "assert d['tags'] == {'origin': 'audit'}; "
        "assert d['report'] == {'text': 'Ümlaut ✓', 'line': 7}; "
        "print(f\"{d['run_id']}|{d['reviewer_name']}|{d['passed']}\")"
    )
    proc = subprocess.run(
        [sys.executable, "-I", "-c", reader_code, str(out_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == f"{trace.run_id}|_StubReviewer|False"


# ========== M8: STANDALONE REVIEWDATA, NON-JSON VALUES/CYCLES, PRECEDENCE & STATE-GUARDS =============================


def test_m8_json_reporter_persists_standalone_review_data_with_null_context(tmp_path: Path) -> None:
    """M8: JsonReporter should persist standalone ReviewData in schema_version=1 / kind='review' with null context."""
    out_path = tmp_path / "standalone_review.json"
    review_data = ReviewData(
        passed=False,
        report={"text": "Manual note", "count": 3},
        tags=["manual", "spot-check"],
    )
    _report_with(JsonReporter(out_path), review_data)

    doc = _strict_json_loads(out_path.read_text(encoding="utf-8"))
    assert set(doc.keys()) == REVIEW_JSON_KEYS
    assert type(doc["schema_version"]) is int and doc["schema_version"] == 1
    assert doc["kind"] == "review"
    assert doc["run_id"] is None
    assert doc["target"] is None
    assert doc["check"] is None
    assert doc["reviewer_name"] is None
    assert doc["duration"] is None
    assert doc["passed"] is False
    assert doc["tags"] == ["manual", "spot-check"]
    assert doc["report"] == {"text": "Manual note", "count": 3}


def test_m8_json_reporter_serializes_non_json_values_cycles_and_broken_repr(tmp_path: Path) -> None:
    """M8: JsonReporter should encode Path, NaN, inf, set, cycles, and broken __repr__ under allow_nan=False."""
    out_path = tmp_path / "complex_review.json"
    cyclic: dict[str, Any] = {"label": "loop"}
    cyclic["self"] = cyclic
    sample_path = Path("artifacts/out.txt")
    report_payload: dict[str, Any] = {
        "text": "Complex evidence",
        "artifact": sample_path,
        "nan_val": float("nan"),
        "inf_val": float("inf"),
        "neg_inf_val": float("-inf"),
        "labels": {"beta", "alpha"},
        "pair": (1, True),
        "broken": _BrokenRepr(),
        "cycle": cyclic,
    }
    tag_payload: dict[str, Any] = {
        "origin": "audit",
        "artifact": sample_path,
        "broken": _BrokenRepr(),
        "nan_tag": float("nan"),
    }
    rbt = _make_rbt(
        check="Complex serialization",
        target="Payload",
        reviewer=_StubReviewer(ReviewData(passed=True, report=report_payload, tags=tag_payload)),
        reporter=JsonReporter(out_path),
    )
    _run_rbt(rbt)

    doc = _strict_json_loads(out_path.read_text(encoding="utf-8"))
    assert doc["schema_version"] == 1
    assert doc["kind"] == "review"
    encoded_report = doc["report"]
    assert encoded_report["text"] == "Complex evidence"
    assert encoded_report["artifact"] == {
        "kind": "value",
        "type": encoded_report["artifact"]["type"],
        "value": str(sample_path),
    }
    assert encoded_report["nan_val"]["kind"] == "description"
    assert encoded_report["inf_val"]["kind"] == "description"
    assert encoded_report["neg_inf_val"]["kind"] == "description"
    assert encoded_report["labels"]["kind"] == "value"
    assert [item["value"] for item in encoded_report["labels"]["value"]] == ["alpha", "beta"]
    assert encoded_report["pair"] == [1, True]
    assert encoded_report["broken"]["kind"] == "description"
    assert encoded_report["broken"]["description"] == "<description unavailable>"
    assert encoded_report["cycle"]["label"] == "loop"
    assert encoded_report["cycle"]["self"] == {"kind": "cycle", "type": "builtins.dict"}

    encoded_tags = doc["tags"]
    assert encoded_tags["origin"] == "audit"
    assert encoded_tags["artifact"]["value"] == str(sample_path)
    assert encoded_tags["broken"]["description"] == "<description unavailable>"
    assert encoded_tags["nan_tag"]["kind"] == "description"


@pytest.mark.parametrize(
    "field_name, bad_value, expected_exc",
    [
        ("passed", "yes", TypeError),
        ("passed", 1, TypeError),
        ("report", "not-a-mapping", TypeError),
        ("tags", 123, TypeError),
        ("tags", "plain-string", TypeError),
    ],
    ids=["passed-str", "passed-int", "report-str", "tags-int", "tags-str"],
)
def test_m8_json_reporter_rejects_tampered_review_data_without_creating_file(
    tmp_path: Path,
    field_name: str,
    bad_value: Any,
    expected_exc: type[Exception],
) -> None:
    """M8: Tampered ReviewData should trigger STATE-GUARD error in JsonReporter without creating a file."""
    out_path = tmp_path / "tampered_review_data.json"
    tampered: Any = ReviewData(passed=True, report={"text": "ok"}, tags={"origin": "core"})
    setattr(tampered, field_name, bad_value)

    with pytest.raises(expected_exc, match=r"STATE-GUARD:"):
        _report_with(JsonReporter(out_path), tampered)

    assert not out_path.exists()


@pytest.mark.parametrize(
    "field_name, bad_value, expected_exc",
    [
        ("passed", 1, TypeError),
        ("report", "bad", TypeError),
        ("tags", 123, TypeError),
        ("duration", -0.5, ValueError),
        ("duration", float("nan"), ValueError),
        ("duration", True, TypeError),
    ],
    ids=["passed-int", "report-str", "tags-int", "duration-negative", "duration-nan", "duration-bool"],
)
def test_m8_json_reporter_rejects_tampered_review_trace_without_creating_file(
    tmp_path: Path,
    field_name: str,
    bad_value: Any,
    expected_exc: type[Exception],
) -> None:
    """M8: Tampered ReviewTrace should trigger STATE-GUARD error in JsonReporter without creating a file."""
    out_path = tmp_path / "tampered_review_trace.json"
    tampered = _build_review_trace()
    setattr(tampered, field_name, bad_value)

    with pytest.raises(expected_exc, match=r"STATE-GUARD:"):
        _report_with(JsonReporter(out_path), tampered)

    assert not out_path.exists()


def test_m8_json_reporter_routes_review_subclass_with_diagnostics_attr_as_review_and_rejects_unknown(
    tmp_path: Path,
) -> None:
    """M8: ReviewData/ReviewTrace dispatch should precede ServiceReportProtocol; unknown payloads should write nothing."""

    class _ReviewDataWithDiagnostics(ReviewData):
        target: str = "shadow"
        diagnostics: tuple[Any, ...] = ()

    review_path = tmp_path / "shadow_review.json"
    _report_with(JsonReporter(review_path), _ReviewDataWithDiagnostics(passed=True, report={"text": "Still review"}))
    doc = _strict_json_loads(review_path.read_text(encoding="utf-8"))
    assert doc["kind"] == "review"
    assert set(doc.keys()) == REVIEW_JSON_KEYS

    for bad_payload in (123, object()):
        invalid_path = tmp_path / f"invalid_{type(bad_payload).__name__}.json"
        with pytest.raises(TypeError):
            _report_with(JsonReporter(invalid_path), bad_payload)
        assert not invalid_path.exists()


# ========== M9: ATOMICITY, ERROR PROPAGATION, AND MULTI-RUN STABILITY ================================================


def test_m9_json_reporter_atomic_replace_preserves_previous_file_on_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """M9: Failed os.replace should preserve previous RBT JSON bytes and leave zero temporary files behind."""
    out_path = tmp_path / "report.json"
    reporter = JsonReporter(out_path)
    rbt = _make_rbt(
        check="Atomic check",
        target="Spec",
        reviewer=_StubReviewer(ReviewData(passed=True, report={"text": "First"})),
        reporter=reporter,
    )
    _run_rbt(rbt)
    previous_bytes = out_path.read_bytes()

    def _fail_replace(*args: Any) -> None:
        raise OSError("replacement failed")

    monkeypatch.setattr(os, "replace", _fail_replace)
    rbt.reviewer = _StubReviewer(ReviewData(passed=False, report={"text": "Second"}))
    with pytest.raises(OSError, match="replacement failed"):
        _run_rbt(rbt)

    assert out_path.read_bytes() == previous_bytes
    assert sorted(p.name for p in tmp_path.iterdir()) == ["report.json"]


def test_m9_json_reporter_propagates_oserror_when_target_is_directory(tmp_path: Path) -> None:
    """M9: Writing an RBT JSON report onto a directory path should raise OSError instead of succeeding."""
    dir_path = tmp_path / "existing_dir"
    dir_path.mkdir()
    rbt = _make_rbt(
        check="Dir error check",
        target="Spec",
        reviewer=HeadlessReviewer(answer=True),
        reporter=JsonReporter(dir_path),
    )
    with pytest.raises(OSError):
        _run_rbt(rbt)


def test_m9_reused_rbt_with_distinct_json_paths_preserves_earlier_report(tmp_path: Path) -> None:
    """M9: Reusing one RBT across distinct JsonReporter paths should preserve the first artifact unchanged."""
    first_path = tmp_path / "first.json"
    second_path = tmp_path / "second.json"
    rbt = _make_rbt(
        check="Multi-run audit",
        target="Version 1",
        reviewer=HeadlessReviewer(answer=True),
        tags={"run": "one"},
        reporter=JsonReporter(first_path),
    )
    first_trace = _run_rbt(rbt)
    first_bytes = first_path.read_bytes()

    dynamic_rbt: Any = rbt
    dynamic_rbt.target = "Version 2"
    dynamic_rbt.reviewer = HeadlessReviewer(answer=False)
    dynamic_rbt.tags = {"run": "two"}
    dynamic_rbt.reporter = JsonReporter(second_path)
    second_trace = _run_rbt(rbt)

    assert first_path.read_bytes() == first_bytes
    first_doc = _strict_json_loads(first_path.read_text(encoding="utf-8"))
    second_doc = _strict_json_loads(second_path.read_text(encoding="utf-8"))
    assert first_doc["run_id"] == first_trace.run_id
    assert second_doc["run_id"] == second_trace.run_id
    assert first_trace.run_id != second_trace.run_id
    assert first_doc["passed"] is True and first_doc["target"] == "Version 1"
    assert second_doc["passed"] is False and second_doc["target"] == "Version 2"


# ========== M10: NON-REGRESSION OF RUNTRACE AND SERVICEREPORTPROTOCOL SCHEMAS ========================================


def test_m10_json_reporter_preserves_run_trace_and_service_report_schemas_alongside_review_trace(
    tmp_path: Path,
) -> None:
    """M10: RunTrace and ServiceReportProtocol schema_version=1 keys should remain untouched alongside ReviewTrace."""
    ebt_path = tmp_path / "ebt.json"
    service_path = tmp_path / "service.json"
    review_path = tmp_path / "review.json"

    ebt_trace = EBT(
        target=lambda: 7,
        post=WorldState(returns=7),
        reporter=JsonReporter(ebt_path),
    ).run()
    assert ebt_trace is not None
    ebt_doc = _strict_json_loads(ebt_path.read_text(encoding="utf-8"))
    assert set(ebt_doc.keys()) == RUN_TRACE_JSON_KEYS
    assert "kind" not in ebt_doc
    assert ebt_doc["schema_version"] == 1
    assert ebt_doc["run_id"] == ebt_trace.run_id
    assert ebt_doc["evaluation"] is True

    service_report = ServiceReport(
        service="demo",
        target="src",
        passed=True,
        diagnostics=(),
        files_checked=1,
    )
    JsonReporter(service_path).report(service_report)
    service_doc = _strict_json_loads(service_path.read_text(encoding="utf-8"))
    assert set(service_doc.keys()) == SERVICE_REPORT_JSON_KEYS
    assert "kind" not in service_doc
    assert service_doc["schema_version"] == 1
    assert service_doc["service"] == "demo"
    assert service_doc["passed"] is True

    review_rbt = _make_rbt(
        check="Parity check",
        target="src",
        reviewer=HeadlessReviewer(answer=True),
        reporter=JsonReporter(review_path),
    )
    review_trace = _run_rbt(review_rbt)
    review_doc = _strict_json_loads(review_path.read_text(encoding="utf-8"))
    assert set(review_doc.keys()) == REVIEW_JSON_KEYS
    assert review_doc["schema_version"] == 1
    assert review_doc["kind"] == "review"
    assert review_doc["run_id"] == review_trace.run_id
    assert review_doc["passed"] is True
