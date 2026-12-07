"""Regression tests for subprocess diagnostics when pytest JUnit XML is missing or invalid."""

from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS_PATHS = (
    PROJECT_ROOT / "experiments" / "benchmarks",
    PROJECT_ROOT / "experiments" / "ollama-agents",
)


def _ensure_experiments_on_sys_path() -> None:
    """Keep local experiment package roots importable without site-packages installation."""
    for path in EXPERIMENTS_PATHS:
        resolved = str(path)
        if resolved not in sys.path:
            sys.path.insert(0, resolved)


def _import_experiment_module(module_name: str) -> Any:
    """Import a local experiment module after bootstrapping experiments/ onto sys.path."""
    _ensure_experiments_on_sys_path()
    return importlib.import_module(module_name)


benchmark_pytest = _import_experiment_module("cubie_benchmarks.execution._pytest")
ExecutionError = _import_experiment_module("cubie_benchmarks.execution._process").ExecutionError
developer_tools = _import_experiment_module("ollama_agents.developer.tools")
AdapterError = _import_experiment_module("ollama_agents.errors").AdapterError


def test_developer_observe_surfaces_bounded_subprocess_diagnostics_on_missing_junit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether developer.tools.observe surfaces exit_code, command, and bounded stdout/stderr when pytest.xml is missing."""
    root = tmp_path / "project"
    archive = tmp_path / "archive"
    (root / "tests").mkdir(parents=True)
    archive.mkdir(parents=True)

    long_stdout = "HEAD_OUT_" + ("x" * 20_000) + "_TAIL_OUT"
    long_stderr = "HEAD_ERR_" + ("y" * 20_000) + "_TAIL_ERR"

    def fake_process(
        command: list[str],
        cwd: Path,
        environment: dict[str, str],
        timeout: float,
        out: Any,
        err: Any,
    ) -> dict[str, Any]:
        return {"exit_code": 2, "stdout": long_stdout, "stderr": long_stderr}

    monkeypatch.setattr(developer_tools, "_process", fake_process)

    with pytest.raises(AdapterError) as exc_info:
        developer_tools.observe(root, archive, timeout=5.0)

    assert exc_info.value.status == "infrastructure_error"
    message = str(exc_info.value)
    assert re.search(r"exit_code\D*2\b", message)
    assert "command" in message.lower()
    assert "--junitxml=" in message
    assert "stderr" in message.lower()
    assert "stdout" in message.lower()
    assert "_TAIL_ERR" in message
    assert "_TAIL_OUT" in message
    assert "HEAD_ERR_" not in message
    assert "HEAD_OUT_" not in message
    assert len(message) < 10_000


def test_developer_observe_surfaces_subprocess_diagnostics_on_invalid_junit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether developer.tools.observe surfaces subprocess diagnostics when pytest.xml is malformed."""
    root = tmp_path / "project"
    archive = tmp_path / "archive"
    (root / "tests").mkdir(parents=True)
    archive.mkdir(parents=True)
    (archive / "pytest.xml").write_text("<broken-xml", encoding="utf-8")

    def fake_process(
        command: list[str],
        cwd: Path,
        environment: dict[str, str],
        timeout: float,
        out: Any,
        err: Any,
    ) -> dict[str, Any]:
        return {"exit_code": 3, "stdout": "dev-stdout-marker", "stderr": "dev-stderr-marker"}

    monkeypatch.setattr(developer_tools, "_process", fake_process)

    with pytest.raises(AdapterError) as exc_info:
        developer_tools.observe(root, archive, timeout=5.0)

    assert exc_info.value.status == "infrastructure_error"
    message = str(exc_info.value)
    assert re.search(r"exit_code\D*3\b", message)
    assert "--junitxml=" in message
    assert "dev-stderr-marker" in message
    assert "dev-stdout-marker" in message


def test_benchmark_observe_surfaces_bounded_subprocess_diagnostics_on_missing_junit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether cubie_benchmarks.execution._pytest.observe surfaces returncode, command, and bounded stdout/stderr."""
    directory = tmp_path / "repo"
    tests_dir = directory / "tests"
    tests_dir.mkdir(parents=True)
    record = tmp_path / "evidence" / "pytest.json"
    record.parent.mkdir(parents=True)

    long_stdout = "HEAD_OUT_" + ("x" * 20_000) + "_TAIL_OUT"
    long_stderr = "HEAD_ERR_" + ("y" * 20_000) + "_TAIL_ERR"

    def fake_invoke(
        context: dict[str, Any],
        command: list[str],
        cwd: Path,
        rec: Path,
    ) -> dict[str, Any]:
        return {
            "command": command,
            "returncode": 2,
            "stdout": long_stdout,
            "stderr": long_stderr,
            "timed_out": False,
        }

    monkeypatch.setattr(benchmark_pytest, "invoke", fake_invoke)

    with pytest.raises(ExecutionError) as exc_info:
        benchmark_pytest.observe({"agent": {}, "reference": {}}, directory, tests_dir, record)

    assert exc_info.value.status == "infrastructure_error"
    message = str(exc_info.value)
    assert re.search(r"returncode\D*2\b", message)
    assert "command" in message.lower()
    assert "--junitxml=" in message
    assert "stderr" in message.lower()
    assert "stdout" in message.lower()
    assert "_TAIL_ERR" in message
    assert "_TAIL_OUT" in message
    assert "HEAD_ERR_" not in message
    assert "HEAD_OUT_" not in message
    assert len(message) < 10_000


def test_benchmark_observe_surfaces_subprocess_diagnostics_on_invalid_junit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether cubie_benchmarks.execution._pytest.observe surfaces subprocess diagnostics when pytest.xml is malformed."""
    directory = tmp_path / "repo"
    tests_dir = directory / "tests"
    tests_dir.mkdir(parents=True)
    record = tmp_path / "evidence" / "pytest.json"
    record.parent.mkdir(parents=True)
    record.with_suffix(".xml").write_text("<broken-xml", encoding="utf-8")

    def fake_invoke(
        context: dict[str, Any],
        command: list[str],
        cwd: Path,
        rec: Path,
    ) -> dict[str, Any]:
        return {
            "command": command,
            "returncode": 4,
            "stdout": "bench-stdout-marker",
            "stderr": "bench-stderr-marker",
            "timed_out": False,
        }

    monkeypatch.setattr(benchmark_pytest, "invoke", fake_invoke)

    with pytest.raises(ExecutionError) as exc_info:
        benchmark_pytest.observe({"agent": {}, "reference": {}}, directory, tests_dir, record)

    assert exc_info.value.status == "infrastructure_error"
    message = str(exc_info.value)
    assert re.search(r"returncode\D*4\b", message)
    assert "--junitxml=" in message
    assert "bench-stderr-marker" in message
    assert "bench-stdout-marker" in message
