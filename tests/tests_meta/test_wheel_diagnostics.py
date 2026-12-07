"""Unit tests for wheel stage diagnostics in tests/wheel/ollama_agents_installed.py."""

import importlib.util
from pathlib import Path
from typing import Any

import pytest

WHEEL_TEST_PATH = Path(__file__).resolve().parents[1] / "wheel" / "ollama_agents_installed.py"


def _load_wheel_module() -> Any:
    """Load tests/wheel/ollama_agents_installed.py without requiring tests/wheel to be a package."""
    spec = importlib.util.spec_from_file_location("ollama_agents_installed", WHEEL_TEST_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_assert_stage_completed_reports_reason_process_reason_phases_and_stderr(tmp_path: Path) -> None:
    """Check whether incomplete stage assertions surface reason, process_reason, failed phase summary, and stderr."""
    module = _load_wheel_module()
    archive_dir = tmp_path / "archive"
    stderr_file = archive_dir / "episodes" / "ep1" / "transport" / "stderr.log"
    stderr_file.parent.mkdir(parents=True, exist_ok=True)
    stderr_file.write_text(
        "Traceback (most recent call last):\nRuntimeError: developer pytest failed on windows\n",
        encoding="utf-8",
    )

    stage: dict[str, Any] = {
        "stage": "calibration",
        "role": "developer",
        "archive": str(archive_dir),
        "evidence_complete": True,
    }
    runs: list[dict[str, Any]] = [
        {
            "status": "infrastructure_error",
            "error": None,
            "reason": "developer pytest failed",
            "process_reason": "exit_code=1",
            "benchmark": "developer_agent",
            "task_id": "task-1",
            "repetition": 1,
            "attempt": 1,
            "phases": [
                {"phase": "test_design", "status": "completed"},
                {"phase": "green", "status": "failed", "summary": "pytest exited with code 1"},
            ],
        }
    ]

    with pytest.raises(AssertionError) as exc_info:
        module._assert_stage_completed(stage, runs)

    message = str(exc_info.value)
    assert "developer pytest failed" in message
    assert "exit_code=1" in message
    assert "green" in message
    assert "pytest exited with code 1" in message
    assert "developer pytest failed on windows" in message
