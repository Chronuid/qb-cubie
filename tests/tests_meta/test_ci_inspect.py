"""Offline contract tests (S1-S15) for scripts/inspect_ci.py."""

from __future__ import annotations

import ast
import importlib.util
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from tests.test_styleguide import FUNCTION_LIMIT, MODULE_LIMIT, body_lines

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = PROJECT_ROOT / "scripts" / "inspect_ci.py"

ANSI_RE_MARKER = "\x1b["
RUN_ID = 48002644099
WIN_314_JOB_ID = 147261313671
WIN_313_JOB_ID = 147261313704
UBUNTU_JOB_ID = 147261313712
WHEEL_WIN_314_JOB_ID = 147261313755
SKIPPED_JOB_ID = 147261316698
OLDER_JOB_ID = 147200000001
GENERIC_JOB_ID = 147261313799
EMPTY_JOB_ID = 147261313800


def _load_inspect_module() -> ModuleType:
    """Lazily load scripts/inspect_ci.py so Phase-Red collection stays clean."""
    if not SCRIPT_PATH.is_file():
        raise FileNotFoundError(f"Missing CI inspection script: {SCRIPT_PATH}")
    spec = importlib.util.spec_from_file_location("inspect_ci", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _make_steps(failed: bool = True, *, with_timestamps: bool = True) -> list[dict[str, Any]]:
    """Build realistic GitHub Actions step metadata."""
    return [
        {
            "number": 1,
            "name": "Set up job",
            "status": "completed",
            "conclusion": "success",
            "started_at": "2026-12-08T06:40:00Z" if with_timestamps else None,
            "completed_at": "2026-12-08T06:40:05Z" if with_timestamps else None,
        },
        {
            "number": 7,
            "name": "Run fast repository tests",
            "status": "completed",
            "conclusion": "failure" if failed else "success",
            "started_at": "2026-12-08T06:41:00Z" if with_timestamps else None,
            "completed_at": "2026-12-08T06:41:10Z" if with_timestamps else None,
        },
        {
            "number": 9,
            "name": "Complete job",
            "status": "completed",
            "conclusion": "success",
            "started_at": "2026-12-08T06:41:20Z" if with_timestamps else None,
            "completed_at": "2026-12-08T06:41:22Z" if with_timestamps else None,
        },
    ]


def _make_pytest_raw_log(*, extra_failure: str | None = None, crlf: bool = True) -> str:
    """Build a realistic Windows/Ubuntu raw log with BOM, ANSI, timestamps, and pytest failures."""
    sep = "\r\n" if crlf else "\n"
    lines = [
        "2026-12-08T06:40:01.0010000Z ##[group]Set up job",
        "2026-12-08T06:40:03.0020000Z Runner Image Provisioner",
        "2026-12-08T06:41:00.1000000Z ##[group]Run fast repository tests",
        "2026-12-08T06:41:02.2000000Z \x1b[31m=================================== FAILURES ===================================\x1b[0m",
        "2026-12-08T06:41:03.3000000Z _________ test_post_fs_allows_confined_paths_and_internal_symlinks _________",
        "2026-12-08T06:41:04.4000000Z E   AssertionError: symlink privilege required on Windows",
        "2026-12-08T06:41:05.5000000Z =========================== short test summary info ============================",
        "2026-12-08T06:41:06.0099816Z \x1b[31mFAILED\x1b[0m tests/test_fs.py::test_post_fs_allows_confined_paths_and_internal_symlinks - AssertionError",
        "2026-12-08T06:41:06.1099816Z \x1b[31mFAILED\x1b[0m tests/test_mypy.py::test_mypy_escapes_default_dot_excludes_for_pyvenv_files - AssertionError",
    ]
    if extra_failure:
        lines.append(f"2026-12-08T06:41:06.2099816Z FAILED {extra_failure} - RuntimeError")
    lines.extend(
        [
            "2026-12-08T06:41:07.5000000Z ================= 2 failed, 140 passed in 6.42s =================",
            "2026-12-08T06:41:08.5000000Z ##[error]Process completed with exit code 1.",
            "2026-12-08T06:41:21.0000000Z Post job cleanup.",
        ]
    )
    return "\ufeff" + sep.join(lines) + sep


def _make_generic_raw_log() -> str:
    """Build a non-pytest failure log with ##[error] and build output."""
    lines = [
        "2026-12-08T06:40:01.0010000Z ##[group]Set up job",
        "2026-12-08T06:41:01.0000000Z ##[group]Run fast repository tests",
        "2026-12-08T06:41:03.0000000Z error: Failed to resolve wheel dependency foo==9.9.9",
        "2026-12-08T06:41:04.0000000Z uv sync returned status 2",
        "2026-12-08T06:41:05.0000000Z ##[error]Process completed with exit code 2.",
        "2026-12-08T06:41:21.0000000Z Post job cleanup.",
    ]
    return "\ufeff" + "\n".join(lines) + "\n"


def _make_fixture_routes(*, extra_win313_failure: str | None = None) -> dict[str, tuple[int, str, str]]:
    """Build deterministic fake gh api responses for runs, jobs, and logs."""
    workflow_runs: list[dict[str, Any]] = [
        {
            "id": RUN_ID + 1,
            "name": "CI",
            "head_branch": "main",
            "head_sha": "abcdef1234567890",
            "status": "completed",
            "conclusion": "success",
            "created_at": "2026-12-08T07:00:00Z",
            "updated_at": "2026-12-08T07:05:00Z",
        },
        {
            "id": RUN_ID,
            "name": "CI",
            "head_branch": "main",
            "head_sha": "e0c7bbb400000000",
            "status": "completed",
            "conclusion": "failure",
            "created_at": "2026-12-08T06:40:00Z",
            "updated_at": "2026-12-08T06:42:00Z",
        },
    ]
    runs_payload: dict[str, Any] = {"total_count": 2, "workflow_runs": workflow_runs}
    run_detail = workflow_runs[1]
    jobs_payload = {
        "total_count": 3,
        "jobs": [
            {
                "id": WIN_314_JOB_ID,
                "name": "Repository / windows-2022 / Python 3.14",
                "status": "completed",
                "conclusion": "failure",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:22Z",
                "steps": _make_steps(failed=True),
            },
            {
                "id": WIN_313_JOB_ID,
                "name": "Repository / windows-2022 / Python 3.13",
                "status": "completed",
                "conclusion": "failure",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:25Z",
                "steps": _make_steps(failed=True),
            },
            {
                "id": UBUNTU_JOB_ID,
                "name": "Repository / ubuntu-24.04 / Python 3.14",
                "status": "completed",
                "conclusion": "success",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:10Z",
                "steps": _make_steps(failed=False),
            },
        ],
    }
    return {
        "repos/Chronuid/qb-cubie/actions/runs?per_page=10": (0, json.dumps(runs_payload), ""),
        "repos/Chronuid/qb-cubie/actions/runs?per_page=20": (0, json.dumps(runs_payload), ""),
        f"repos/Chronuid/qb-cubie/actions/runs/{RUN_ID}": (0, json.dumps(run_detail), ""),
        f"repos/Chronuid/qb-cubie/actions/runs/{RUN_ID}/jobs?per_page=100&page=1": (0, json.dumps(jobs_payload), ""),
        f"repos/Chronuid/qb-cubie/actions/jobs/{WIN_314_JOB_ID}/logs": (0, _make_pytest_raw_log(crlf=True), ""),
        f"repos/Chronuid/qb-cubie/actions/jobs/{WIN_313_JOB_ID}/logs": (
            0,
            _make_pytest_raw_log(extra_failure=extra_win313_failure, crlf=True),
            "",
        ),
        f"repos/Chronuid/qb-cubie/actions/jobs/{UBUNTU_JOB_ID}/logs": (0, _make_pytest_raw_log(crlf=False), ""),
        f"repos/Chronuid/qb-cubie/actions/jobs/{GENERIC_JOB_ID}/logs": (0, _make_generic_raw_log(), ""),
        f"repos/Chronuid/qb-cubie/actions/jobs/{EMPTY_JOB_ID}/logs": (0, "", ""),
    }


def _make_fake_transport(
    mod: ModuleType,
    routes: dict[str, tuple[int, str, str]],
) -> tuple[Any, list[list[str]]]:
    """Create a recording Fake GhTransport backed by a route map."""
    calls: list[list[str]] = []

    def transport(args: Sequence[str]) -> Any:
        call_list = list(args)
        calls.append(call_list)
        endpoint = next((item for item in call_list if item.startswith("repos/")), "")
        if endpoint in routes:
            code, out, err = routes[endpoint]
            return mod.CommandResult(returncode=code, stdout=out, stderr=err)
        return mod.CommandResult(returncode=1, stdout="", stderr=f"HTTP 404: Not Found ({endpoint})")

    return transport, calls


# ======================================================================================================================
# S1: Input & Repo Guards (STATE-GUARD)
# ======================================================================================================================


@pytest.mark.parametrize(
    "raw_url, expected",
    [
        ("https://github.com/Chronuid/qb-cubie.git", "Chronuid/qb-cubie"),
        ("https://github.com/Chronuid/qb-cubie", "Chronuid/qb-cubie"),
        ("git@github.com:Chronuid/qb-cubie.git", "Chronuid/qb-cubie"),
        ("Chronuid/qb-cubie", "Chronuid/qb-cubie"),
    ],
)
def test_s1_valid_repo_resolution(raw_url: str, expected: str) -> None:
    """S1a: Valid HTTPS, SSH, and slug repository formats should normalize to owner/repo."""
    mod = _load_inspect_module()
    assert mod.parse_repo_slug(raw_url) == expected


@pytest.mark.parametrize(
    "argv",
    [
        ["runs", "--repo", "../escape"],
        ["runs", "--repo", ""],
        ["runs", "--repo", "missing-slash"],
        ["summary", "--repo", "Chronuid/qb-cubie", "--run", "0"],
        ["summary", "--repo", "Chronuid/qb-cubie", "--run", "-5"],
        ["runs", "--repo", "Chronuid/qb-cubie", "--max-lines", "0"],
        ["runs", "--repo", "Chronuid/qb-cubie", "--max-chars", "0"],
        ["log", "--repo", "Chronuid/qb-cubie", "--job", "123", "--context", "-1"],
        ["log", "--repo", "Chronuid/qb-cubie", "--job", "123", "--grep", "[unclosed"],
    ],
)
def test_s1_invalid_inputs_fail_before_transport(
    argv: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    """S1b: Invalid repo, IDs, budgets, context, or regex must exit 2 with zero transport calls."""
    mod = _load_inspect_module()
    transport, calls = _make_fake_transport(mod, {})
    code = mod.main(argv, transport=transport)
    captured = capsys.readouterr()
    assert code == 2
    assert calls == []
    assert captured.err.strip() != ""


def test_s1_validate_positive_int_rejects_non_numeric() -> None:
    """S1b: Numeric ID guard must reject non-numeric strings like 'abc' with ValueError."""
    mod = _load_inspect_module()
    with pytest.raises(ValueError):
        mod.validate_positive_int("job", "abc")


# ======================================================================================================================
# S2: Canonical Log Normalization
# ======================================================================================================================


def test_s2_canonical_log_normalization_and_raw_mode(capsys: pytest.CaptureFixture[str]) -> None:
    """S2: Normalizer strips BOM, CRLF, ANSI, and parses timestamps; --raw keeps exact bytes."""
    mod = _load_inspect_module()
    raw = (
        "\ufeff"
        "2026-12-08T06:41:06.0099816Z \x1b[31mFAILED\x1b[0m tests/a.py::test_x\r\n"
        "plain line without timestamp\r\n"
    )
    parsed = mod.normalize_log(raw)
    assert len(parsed) == 2
    assert parsed[0] == mod.LogLine(
        lineno=1,
        timestamp="2026-12-08T06:41:06.0099816Z",
        text="FAILED tests/a.py::test_x",
    )
    assert parsed[1] == mod.LogLine(
        lineno=2,
        timestamp=None,
        text="plain line without timestamp",
    )

    routes = {f"repos/Chronuid/qb-cubie/actions/jobs/{WIN_314_JOB_ID}/logs": (0, raw, "")}
    transport, _ = _make_fake_transport(mod, routes)
    code = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--job", str(WIN_314_JOB_ID), "--raw"],
        transport=transport,
    )
    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == raw


# ======================================================================================================================
# S3: Step Time-Window Slicing & Fallback
# ======================================================================================================================


def test_s3_step_slicing_timestamp_fallback_and_missing_step() -> None:
    """S3: Step slicing supports timestamp windows, ##[group] fallback, and clear missing-step error."""
    mod = _load_inspect_module()
    lines = mod.normalize_log(_make_pytest_raw_log(crlf=True))
    steps_with_ts = [mod.parse_step_info(item) for item in _make_steps(failed=True, with_timestamps=True)]
    step, sliced = mod.slice_step_lines(lines, steps_with_ts, "7")
    assert step.number == 7
    assert all("Runner Image Provisioner" not in line.text for line in sliced)
    assert all("Post job cleanup." not in line.text for line in sliced)
    assert any("FAILED tests/test_fs.py::test_post_fs_allows_confined_paths_and_internal_symlinks" in line.text for line in sliced)

    steps_no_ts = [mod.parse_step_info(item) for item in _make_steps(failed=True, with_timestamps=False)]
    step_fb, sliced_fb = mod.slice_step_lines(lines, steps_no_ts, "fast repository")
    assert step_fb.name == "Run fast repository tests"
    assert any("##[error]Process completed with exit code 1." in line.text for line in sliced_fb)
    assert all("Post job cleanup." not in line.text for line in sliced_fb)

    with pytest.raises(mod.InspectError) as exc_info:
        mod.slice_step_lines(lines, steps_with_ts, "nonexistent-step")
    assert exc_info.value.exit_code == 1
    assert "Run fast repository tests" in str(exc_info.value)


# ======================================================================================================================
# S4: Failure Extraction (Pytest & Generic)
# ======================================================================================================================


def test_s4_extracts_pytest_and_generic_failures() -> None:
    """S4: Extractor captures pytest node IDs + summary and falls back to ##[error] + tail for non-pytest logs."""
    mod = _load_inspect_module()
    steps = tuple(mod.parse_step_info(item) for item in _make_steps(failed=True))
    pytest_job = mod.JobSummary(
        job_id=WIN_314_JOB_ID,
        name="Repository / windows-2022 / Python 3.14",
        status="completed",
        conclusion="failure",
        duration_s=82,
        failed_step="Run fast repository tests",
        steps=steps,
    )
    pytest_groups = mod.extract_job_failures(pytest_job, mod.normalize_log(_make_pytest_raw_log()))
    fingerprints = [group.fingerprint for group in pytest_groups]
    assert "pytest:tests/test_fs.py::test_post_fs_allows_confined_paths_and_internal_symlinks" in fingerprints
    assert "pytest:tests/test_mypy.py::test_mypy_escapes_default_dot_excludes_for_pyvenv_files" in fingerprints
    assert any("2 failed" in "\n".join(group.excerpt) for group in pytest_groups)

    generic_job = mod.JobSummary(
        job_id=GENERIC_JOB_ID,
        name="Build / ubuntu-24.04",
        status="completed",
        conclusion="failure",
        duration_s=40,
        failed_step="Run fast repository tests",
        steps=steps,
    )
    generic_groups = mod.extract_job_failures(generic_job, mod.normalize_log(_make_generic_raw_log()))
    assert len(generic_groups) >= 1
    joined_excerpt = "\n".join(generic_groups[0].excerpt)
    assert "Process completed with exit code 2." in joined_excerpt
    assert "Failed to resolve wheel dependency" in joined_excerpt


# ======================================================================================================================
# S5: Cross-Job Matrix Deduplication
# ======================================================================================================================


def test_s5_cross_job_deduplication_and_no_dedup(capsys: pytest.CaptureFixture[str]) -> None:
    """S5: Identical matrix failures collapse into one group; unique failures stay separate; --no-dedup disables it."""
    mod = _load_inspect_module()
    routes = _make_fixture_routes(extra_win313_failure="tests/test_win313.py::test_only_313")
    transport, _ = _make_fake_transport(mod, routes)

    code = mod.main(
        ["failures", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--format", "json"],
        transport=transport,
    )
    out = json.loads(capsys.readouterr().out)
    assert code == 0
    by_fp = {item["fingerprint"]: item for item in out["failure_groups"]}
    shared_fp = "pytest:tests/test_fs.py::test_post_fs_allows_confined_paths_and_internal_symlinks"
    unique_fp = "pytest:tests/test_win313.py::test_only_313"
    assert len(by_fp[shared_fp]["jobs"]) == 2
    assert by_fp[shared_fp]["count"] == 2
    assert len(by_fp[unique_fp]["jobs"]) == 1
    assert by_fp[unique_fp]["count"] == 1

    code_no_dedup = mod.main(
        ["failures", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--no-dedup", "--format", "json"],
        transport=transport,
    )
    out_no_dedup = json.loads(capsys.readouterr().out)
    assert code_no_dedup == 0
    shared_entries = [item for item in out_no_dedup["failure_groups"] if item["fingerprint"] == shared_fp]
    assert len(shared_entries) == 2


# ======================================================================================================================
# S6: Bounded Output & Truncation Invariant
# ======================================================================================================================


def test_s6_bounded_output_and_truncation_markers() -> None:
    """S6: Budget enforces max_lines and max_chars, marks truncation explicitly, and keeps tail when requested."""
    mod = _load_inspect_module()
    lines = [f"line-{idx:04d} " + ("x" * 90) for idx in range(1, 501)]

    by_lines = mod.apply_budget(lines, max_lines=25, max_chars=100_000, keep_tail=True)
    assert len(by_lines.lines) == 25
    assert by_lines.truncated is True
    assert by_lines.omitted_lines == 475
    assert by_lines.total_lines == 500
    assert by_lines.lines[-1].startswith("line-0500 ")

    by_chars = mod.apply_budget(lines, max_lines=500, max_chars=800, keep_tail=True)
    assert by_chars.truncated is True
    assert by_chars.omitted_lines > 0
    assert by_chars.total_lines == 500
    assert len("\n".join(by_chars.lines)) <= 800
    assert by_chars.lines[-1].startswith("line-0500 ")


# ======================================================================================================================
# S7: Anti-Silent-Empty, Error Diagnostics & Secret Redaction
# ======================================================================================================================


def test_s7_empty_log_never_vacuous_and_redacts_secrets(capsys: pytest.CaptureFixture[str]) -> None:
    """S7: Empty failed job log emits explicit empty-log warning; API/auth errors exit 1/2 and redact SAS/tokens."""
    mod = _load_inspect_module()
    empty_jobs = {
        "total_count": 1,
        "jobs": [
            {
                "id": EMPTY_JOB_ID,
                "name": "Empty / windows-2022",
                "status": "completed",
                "conclusion": "failure",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:00Z",
                "steps": _make_steps(failed=True),
            }
        ],
    }
    routes = _make_fixture_routes()
    routes[f"repos/Chronuid/qb-cubie/actions/runs/{RUN_ID}/jobs?per_page=100&page=1"] = (0, json.dumps(empty_jobs), "")
    transport, _ = _make_fake_transport(mod, routes)

    code = mod.main(
        ["failures", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--format", "json"],
        transport=transport,
    )
    payload = json.loads(capsys.readouterr().out)
    assert code == 0
    assert "empty-log" in payload["warnings"]

    sas_err = "GET https://blob.core.windows.net/log?sig=SECRET123%2Babc&se=2026 Authorization: Bearer ghp_1234567890"
    err_routes = {
        f"repos/Chronuid/qb-cubie/actions/jobs/{WIN_314_JOB_ID}/logs": (1, "", f"HTTP 410 Gone: {sas_err}"),
    }
    err_transport, _ = _make_fake_transport(mod, err_routes)
    err_code = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--job", str(WIN_314_JOB_ID)],
        transport=err_transport,
    )
    err_out = capsys.readouterr().err
    assert err_code == 1
    assert "SECRET123" not in err_out
    assert "ghp_1234567890" not in err_out
    assert "[REDACTED]" in err_out

    def missing_gh(_args: Sequence[str]) -> Any:
        raise FileNotFoundError("gh not found")

    missing_code = mod.main(["runs", "--repo", "Chronuid/qb-cubie"], transport=missing_gh)
    missing_err = capsys.readouterr().err
    assert missing_code == 2
    assert "gh" in missing_err.lower()


# ======================================================================================================================
# S8: Dual-Format Parity (text vs. json)
# ======================================================================================================================


@pytest.mark.parametrize(
    "sub_argv, expected_marker",
    [
        (["runs", "--repo", "Chronuid/qb-cubie"], str(RUN_ID)),
        (["summary", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID)], "windows-2022"),
        (["failures", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID)], "test_post_fs_allows_confined_paths_and_internal_symlinks"),
        (["log", "--repo", "Chronuid/qb-cubie", "--job", str(WIN_314_JOB_ID), "--tail", "5"], "Process completed with exit code 1."),
    ],
)
def test_s8_dual_format_parity(
    sub_argv: list[str],
    expected_marker: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """S8: All subcommands produce clean text and deterministic single-object JSON without ANSI."""
    mod = _load_inspect_module()
    transport, _ = _make_fake_transport(mod, _make_fixture_routes())

    code_json = mod.main([*sub_argv, "--format", "json"], transport=transport)
    out_json = capsys.readouterr().out
    assert code_json == 0
    assert ANSI_RE_MARKER not in out_json
    parsed = json.loads(out_json)
    assert isinstance(parsed, dict)
    assert expected_marker in json.dumps(parsed)

    code_text = mod.main([*sub_argv, "--format", "text"], transport=transport)
    out_text = capsys.readouterr().out
    assert code_text == 0
    assert ANSI_RE_MARKER not in out_text
    assert expected_marker in out_text


# ======================================================================================================================
# S9: Targeted Drill-Down (log) & Transport Fidelity
# ======================================================================================================================


def test_s9_log_drilldown_filters_and_transport_fidelity(capsys: pytest.CaptureFixture[str]) -> None:
    """S9: log supports job substring, ambiguous error, grep+context, lines/head/tail, and never calls gh run view."""
    mod = _load_inspect_module()
    transport, calls = _make_fake_transport(mod, _make_fixture_routes())

    code_grep = mod.main(
        [
            "log",
            "--repo",
            "Chronuid/qb-cubie",
            "--run",
            str(RUN_ID),
            "--job",
            "windows-2022 / Python 3.14",
            "--grep",
            "FAILED ",
            "--context",
            "1",
            "--format",
            "json",
        ],
        transport=transport,
    )
    grep_data = json.loads(capsys.readouterr().out)
    assert code_grep == 0
    linenos = [item["lineno"] for item in grep_data["lines"]]
    assert 7 in linenos and 8 in linenos and 9 in linenos and 10 in linenos

    code_ambig = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--job", "windows-2022"],
        transport=transport,
    )
    ambig_err = capsys.readouterr().err
    assert code_ambig == 1
    assert "Python 3.13" in ambig_err and "Python 3.14" in ambig_err

    code_range = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--job", str(WIN_314_JOB_ID), "--lines", "4:6", "--format", "json"],
        transport=transport,
    )
    range_data = json.loads(capsys.readouterr().out)
    assert code_range == 0
    assert [item["lineno"] for item in range_data["lines"]] == [4, 5, 6]

    assert calls
    assert all(call[:2] == ["gh", "api"] for call in calls)
    assert all("view" not in call for call in calls)
    assert any(f"repos/Chronuid/qb-cubie/actions/jobs/{WIN_314_JOB_ID}/logs" in call for call in calls)


# ======================================================================================================================
# S10: Static & Style Hygiene Gate
# ======================================================================================================================


def test_s10_script_style_and_no_inline_suppressions() -> None:
    """S10: scripts/inspect_ci.py obeys module/function size limits, one-line docstrings, and zero suppressions."""
    assert SCRIPT_PATH.is_file(), f"Missing CI inspection script: {SCRIPT_PATH}"
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    lines = source.splitlines()
    assert len(lines) <= MODULE_LIMIT, f"{len(lines)} lines exceeds {MODULE_LIMIT}"

    forbidden = ("# noqa", "# type: ignore", "# pylint: disable")
    for idx, line in enumerate(lines, start=1):
        for marker in forbidden:
            assert marker not in line, f"Forbidden inline suppression {marker!r} at line {idx}"

    tree = ast.parse(source, filename=str(SCRIPT_PATH))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            size = len(body_lines(source, node))
            assert size <= FUNCTION_LIMIT, f"{node.name} has {size} body lines (max {FUNCTION_LIMIT})"
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(node)
            if doc is not None:
                assert len(doc.splitlines()) == 1, f"{getattr(node, 'name', '<module>')} docstring must be one line"


def _make_extended_fixture_routes(
    *,
    latest_failed: bool = False,
    include_wheel: bool = False,
    include_skipped_neg_dur: bool = False,
) -> dict[str, tuple[int, str, str]]:
    """Build extended fake gh api routes covering green latest runs, wheel matrix jobs, and skipped jobs."""
    routes = _make_fixture_routes()
    green_run_id = RUN_ID + 1
    green_jobs: dict[str, Any] = {
        "total_count": 1,
        "jobs": [
            {
                "id": UBUNTU_JOB_ID,
                "name": "Repository / ubuntu-24.04 / Python 3.14",
                "status": "completed",
                "conclusion": "success",
                "started_at": "2026-12-08T07:00:00Z",
                "completed_at": "2026-12-08T07:01:10Z",
                "steps": _make_steps(failed=False),
            }
        ],
    }
    routes[f"repos/Chronuid/qb-cubie/actions/runs/{green_run_id}/jobs?per_page=100&page=1"] = (
        0,
        json.dumps(green_jobs),
        "",
    )
    failed_jobs_payload = json.loads(routes[f"repos/Chronuid/qb-cubie/actions/runs/{RUN_ID}/jobs?per_page=100&page=1"][1])
    if include_wheel:
        failed_jobs_payload["jobs"].append(
            {
                "id": WHEEL_WIN_314_JOB_ID,
                "name": "Wheel / windows-2022 / Python 3.14",
                "status": "completed",
                "conclusion": "success",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:05Z",
                "steps": _make_steps(failed=False),
            }
        )
        failed_jobs_payload["total_count"] = len(failed_jobs_payload["jobs"])
        routes[f"repos/Chronuid/qb-cubie/actions/jobs/{WHEEL_WIN_314_JOB_ID}/logs"] = (0, _make_pytest_raw_log(crlf=True), "")
    if include_skipped_neg_dur:
        failed_jobs_payload["jobs"].append(
            {
                "id": SKIPPED_JOB_ID,
                "name": "Documentation Gates",
                "status": "completed",
                "conclusion": "skipped",
                "started_at": "2026-12-08T06:40:01Z",
                "completed_at": "2026-12-08T06:40:00Z",
                "steps": [],
            }
        )
        failed_jobs_payload["total_count"] = len(failed_jobs_payload["jobs"])
    routes[f"repos/Chronuid/qb-cubie/actions/runs/{RUN_ID}/jobs?per_page=100&page=1"] = (
        0,
        json.dumps(failed_jobs_payload),
        "",
    )
    if latest_failed:
        runs_payload = json.loads(routes["repos/Chronuid/qb-cubie/actions/runs?per_page=10"][1])
        runs_payload["workflow_runs"] = list(reversed(runs_payload["workflow_runs"]))
        encoded_runs = json.dumps(runs_payload)
        routes["repos/Chronuid/qb-cubie/actions/runs?per_page=10"] = (0, encoded_runs, "")
        routes["repos/Chronuid/qb-cubie/actions/runs?per_page=20"] = (0, encoded_runs, "")
    routes[f"repos/Chronuid/qb-cubie/actions/jobs/{OLDER_JOB_ID}"] = (
        0,
        json.dumps(
            {
                "id": OLDER_JOB_ID,
                "run_id": RUN_ID - 10,
                "name": "Repository / windows-2022 / Python 3.14",
                "status": "completed",
                "conclusion": "failure",
                "started_at": "2026-12-08T06:40:00Z",
                "completed_at": "2026-12-08T06:41:22Z",
                "steps": _make_steps(failed=True),
            }
        ),
        "",
    )
    routes[f"repos/Chronuid/qb-cubie/actions/jobs/{OLDER_JOB_ID}/logs"] = (0, _make_pytest_raw_log(crlf=True), "")
    return routes


# ======================================================================================================================
# S11: Bare-Invocation & Root-Flag-Default
# ======================================================================================================================


def test_s11_bare_invocation_and_root_flags_default_to_summary(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """S11: Bare invocation and root flags route to summary; unknown positional command exits 2."""
    mod = _load_inspect_module()
    transport, calls = _make_fake_transport(mod, _make_extended_fixture_routes())

    def fake_git_run(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            args=["git", "remote", "get-url", "origin"],
            returncode=0,
            stdout="https://github.com/Chronuid/qb-cubie.git\n",
            stderr="",
        )

    monkeypatch.setattr(mod.subprocess, "run", fake_git_run)
    code_bare = mod.main([], transport=transport)
    cap_bare = capsys.readouterr()
    assert code_bare == 0
    assert cap_bare.err == ""
    assert f"run={RUN_ID + 1}" in cap_bare.out

    code_json = mod.main(["--repo", "Chronuid/qb-cubie", "--format", "json"], transport=transport)
    cap_json = capsys.readouterr()
    assert code_json == 0
    assert cap_json.err == ""
    assert json.loads(cap_json.out)["run_id"] == RUN_ID + 1

    code_failed = mod.main(
        ["--repo", "Chronuid/qb-cubie", "--failed-run", "--format", "json"],
        transport=transport,
    )
    cap_failed = capsys.readouterr()
    assert code_failed == 0
    assert cap_failed.err == ""
    assert json.loads(cap_failed.out)["run_id"] == RUN_ID

    calls.clear()
    code_unknown = mod.main(["unknown-cmd"], transport=transport)
    cap_unknown = capsys.readouterr()
    assert code_unknown == 2
    assert cap_unknown.err.strip() != ""
    assert calls == []


# ======================================================================================================================
# S12: Zero-Flag log & Job-Auto-Selection
# ======================================================================================================================


def test_s12_zero_flag_log_auto_selection_and_direct_job_step_lookup(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """S12: log auto-selects failed/first job, supports --failed-run, and resolves numeric job steps directly."""
    mod = _load_inspect_module()

    t_fail, _ = _make_fake_transport(mod, _make_extended_fixture_routes(latest_failed=True, include_wheel=True))
    code_fail = mod.main(["log", "--repo", "Chronuid/qb-cubie", "--format", "json"], transport=t_fail)
    cap_fail = capsys.readouterr()
    assert code_fail == 0
    assert cap_fail.err == ""
    assert json.loads(cap_fail.out)["job_id"] == WIN_314_JOB_ID

    t_green, _ = _make_fake_transport(mod, _make_extended_fixture_routes(latest_failed=False))
    code_green = mod.main(["log", "--repo", "Chronuid/qb-cubie", "--format", "json"], transport=t_green)
    cap_green = capsys.readouterr()
    assert code_green == 0
    assert cap_green.err == ""
    assert json.loads(cap_green.out)["job_id"] == UBUNTU_JOB_ID

    code_failed_run = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--failed-run", "--format", "json"],
        transport=t_green,
    )
    cap_failed_run = capsys.readouterr()
    assert code_failed_run == 0
    assert cap_failed_run.err == ""
    assert json.loads(cap_failed_run.out)["job_id"] == WIN_314_JOB_ID

    t_direct, direct_calls = _make_fake_transport(mod, _make_extended_fixture_routes(latest_failed=False))
    code_direct = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--job", str(OLDER_JOB_ID), "--step", "7", "--format", "json"],
        transport=t_direct,
    )
    cap_direct = capsys.readouterr()
    assert code_direct == 0
    assert cap_direct.err == ""
    direct_payload = json.loads(cap_direct.out)
    assert direct_payload["job_id"] == OLDER_JOB_ID
    line_texts = [item["text"] for item in direct_payload["lines"]]
    assert any("FAILED tests/test_fs.py::test_post_fs_allows_confined_paths_and_internal_symlinks" in t for t in line_texts)
    assert all("Runner Image Provisioner" not in t for t in line_texts)
    assert all("Post job cleanup." not in t for t in line_texts)
    assert any(f"repos/Chronuid/qb-cubie/actions/jobs/{OLDER_JOB_ID}" in call for call in direct_calls)
    assert all("actions/runs" not in " ".join(call) for call in direct_calls)


# ======================================================================================================================
# S13: Clean --help & Non-Negative Duration
# ======================================================================================================================


def test_s13_clean_help_and_non_negative_duration(capsys: pytest.CaptureFixture[str]) -> None:
    """S13: --help exits 0 with empty stderr and mentions summary default; negative job durations normalize to None/-."""
    mod = _load_inspect_module()

    code_help = mod.main(["--help"])
    cap_help = capsys.readouterr()
    assert code_help == 0
    assert cap_help.err == ""
    assert "summary" in cap_help.out.lower()

    code_log_help = mod.main(["log", "--help"])
    cap_log_help = capsys.readouterr()
    assert code_log_help == 0
    assert cap_log_help.err == ""
    assert "--job" in cap_log_help.out

    transport, _ = _make_fake_transport(mod, _make_extended_fixture_routes(include_skipped_neg_dur=True))
    code_json = mod.main(
        ["summary", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--format", "json"],
        transport=transport,
    )
    cap_json = capsys.readouterr()
    assert code_json == 0
    assert cap_json.err == ""
    jobs_by_id = {item["job_id"]: item for item in json.loads(cap_json.out)["jobs"]}
    assert jobs_by_id[SKIPPED_JOB_ID]["duration_s"] is None

    code_text = mod.main(
        ["summary", "--repo", "Chronuid/qb-cubie", "--run", str(RUN_ID), "--format", "text"],
        transport=transport,
    )
    cap_text = capsys.readouterr()
    assert code_text == 0
    assert cap_text.err == ""
    assert "-1s" not in cap_text.out
    assert "Documentation Gates" in cap_text.out


# ======================================================================================================================
# S14: Direct Executability (#! & +x)
# ======================================================================================================================


def test_s14_direct_script_executability() -> None:
    """S14: scripts/inspect_ci.py starts with python3 shebang, has +x bit, and runs directly on POSIX."""
    first_line = SCRIPT_PATH.read_text(encoding="utf-8").splitlines()[0]
    assert first_line == "#!/usr/bin/env python3"
    assert os.access(SCRIPT_PATH, os.X_OK), f"{SCRIPT_PATH} must be executable (+x)"
    command = [str(SCRIPT_PATH), "--help"] if os.name == "posix" else [sys.executable, str(SCRIPT_PATH), "--help"]
    proc = subprocess.run(command, capture_output=True, text=True, timeout=10, check=False)
    assert proc.returncode == 0
    assert proc.stderr == ""
    assert "summary" in proc.stdout.lower()


# ======================================================================================================================
# S15: Realistic Repository+Wheel Matrix Parity
# ======================================================================================================================


def test_s15_repository_and_wheel_matrix_parity(capsys: pytest.CaptureFixture[str]) -> None:
    """S15: Ambiguous Repository/Wheel substring fails with both candidates; full Repository selector matches cleanly."""
    mod = _load_inspect_module()
    transport, _ = _make_fake_transport(mod, _make_extended_fixture_routes(include_wheel=True))

    code_ambig = mod.main(
        ["log", "--repo", "Chronuid/qb-cubie", "--failed-run", "--job", "windows-2022 / Python 3.14"],
        transport=transport,
    )
    cap_ambig = capsys.readouterr()
    assert code_ambig == 1
    assert "Repository / windows-2022 / Python 3.14" in cap_ambig.err
    assert "Wheel / windows-2022 / Python 3.14" in cap_ambig.err

    code_exact = mod.main(
        [
            "log",
            "--repo",
            "Chronuid/qb-cubie",
            "--failed-run",
            "--job",
            "Repository / windows-2022 / Python 3.14",
            "--format",
            "json",
        ],
        transport=transport,
    )
    cap_exact = capsys.readouterr()
    assert code_exact == 0
    assert cap_exact.err == ""
    assert json.loads(cap_exact.out)["job_id"] == WIN_314_JOB_ID
