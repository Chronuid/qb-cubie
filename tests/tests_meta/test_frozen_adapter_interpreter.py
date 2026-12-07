"""Regression tests checking whether frozen process adapters keep the active venv interpreter."""

from __future__ import annotations

import importlib
import ntpath
import shutil
import subprocess
import sys
import time
import tomllib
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


ollama_agents = _import_experiment_module("ollama_agents")
JsonlProcess = _import_experiment_module("cubie_benchmarks.adapters._transport").JsonlProcess
benchmark_process = _import_experiment_module("cubie_benchmarks.execution._process")
archive_adapters = _import_experiment_module("cubie_benchmarks.measurement._adapters").archive_adapters

AGENT_SCRIPT = """import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ollama_agents.developer import tools as developer_tools
from ollama_agents.errors import AdapterError

project = Path(sys.argv[1])
archive = Path(sys.argv[2])
try:
    observed = developer_tools.observe(project, archive, timeout=30.0)
    payload = {
        "schema_version": 1,
        "type": "probe",
        "executable": sys.executable,
        "test_outcome": observed["test_outcome"],
    }
except AdapterError as error:
    payload = {
        "schema_version": 1,
        "type": "error",
        "executable": sys.executable,
        "status": error.status,
        "reason": str(error),
    }
sys.stdout.write(json.dumps(payload) + "\\n")
sys.stdout.flush()
"""


def _base_executable() -> str:
    """Read sys._base_executable for type checkers."""
    base = getattr(sys, "_base_executable", "")
    assert isinstance(base, str) and base
    return base


def _make_base_redirect_popen(real_popen: Any) -> Any:
    """Simulate Windows CreateProcessW searching the base executable dir before PATH for bare names."""

    def wrapped_popen(command: list[str], *args: Any, **kwargs: Any) -> Any:
        adjusted = list(command)
        if adjusted and Path(adjusted[0]).name == adjusted[0]:
            adjusted[0] = _base_executable()
        return real_popen(adjusted, *args, **kwargs)

    return wrapped_popen


def test_frozen_developer_adapter_preserves_venv_python_for_pytest(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Frozen adapters using bare interpreter names should still invoke pytest with the active venv Python."""
    base_executable = _base_executable()
    assert sys.executable != base_executable, "Test requires running inside an active venv"
    base_check = subprocess.run(
        [base_executable, "-I", "-B", "-m", "pytest", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert base_check.returncode != 0, "Base interpreter unexpectedly has pytest installed"

    adapter_dir = tmp_path / "adapter"
    adapter_dir.mkdir()
    (adapter_dir / "agent.py").write_text(AGENT_SCRIPT, encoding="utf-8")
    shutil.copytree(
        Path(ollama_agents.__file__).resolve().parent,
        adapter_dir / "ollama_agents",
        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
    )

    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    (project / "tests" / "test_ok.py").write_text(
        "def test_truth():\n    assert 1 + 1 == 2\n",
        encoding="utf-8",
    )
    archive = tmp_path / "archive"
    archive.mkdir()

    bundle = tmp_path / "bundle"
    (bundle / "inputs" / "agents").mkdir(parents=True)
    prepared = {
        "agents": {
            "dev": {
                "cwd": adapter_dir,
                "config": {
                    "schema_version": 1,
                    "id": "dev",
                    "transport": "jsonl-v1",
                    "cwd": ".",
                    "command": [sys.executable, "-I", "agent.py", str(project), str(archive)],
                    "capabilities": ["workspace_changes"],
                    "adapter_files": ["ollama_agents"],
                },
            }
        }
    }
    archive_adapters(prepared, bundle)
    frozen_agent = tomllib.loads((bundle / "inputs" / "agents" / "dev.toml").read_text(encoding="utf-8"))
    assert frozen_agent["command"][0] == Path(sys.executable).name
    assert not Path(frozen_agent["command"][0]).is_absolute()

    frozen_cwd = bundle / "inputs" / "adapters" / "dev"
    monkeypatch.setattr(
        "cubie_benchmarks.adapters._transport.subprocess.Popen",
        _make_base_redirect_popen(subprocess.Popen),
    )

    with JsonlProcess(frozen_agent["command"], frozen_cwd, time.monotonic() + 30.0) as peer:
        response = peer.exchange({"schema_version": 1, "type": "ping"})

    assert response["type"] == "probe", response
    assert response["executable"] == sys.executable
    assert response["test_outcome"] == "passed"


def test_execution_invoke_preserves_venv_python_for_bare_command(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Direct subprocess execution should resolve bare interpreter names before Windows CreateProcessW search."""
    assert sys.executable != _base_executable()
    monkeypatch.setattr(
        benchmark_process.subprocess,
        "Popen",
        _make_base_redirect_popen(subprocess.Popen),
    )
    record = tmp_path / "record.json"
    context = {"deadline": time.monotonic() + 30.0, "tool_calls": 0, "run": {"budgets": {"tool_calls": 5}}}
    observed = benchmark_process.invoke(
        context,
        [Path(sys.executable).name, "-I", "-c", "import sys; print(sys.executable)"],
        tmp_path,
        record,
    )
    assert observed["returncode"] == 0
    assert observed["stdout"].strip() == sys.executable


def test_bare_windows_python_names_resolve_to_active_venv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Should resolve bare python/python.exe names to sys.executable while leaving explicit or missing paths intact."""
    fake_venv_python = r"C:\Temp\qb-wheel\venv\Scripts\python.exe"
    monkeypatch.setattr(benchmark_process.sys, "executable", fake_venv_python)
    monkeypatch.setattr(benchmark_process.os, "name", "nt")

    env = {"PATH": r"C:\Temp\qb-wheel\venv\Scripts;C:\Windows\System32"}
    assert benchmark_process._command(["python.exe", "-I", "process.py"], env) == [
        fake_venv_python,
        "-I",
        "process.py",
    ]
    assert benchmark_process._command(["python", "-I", "process.py"], env) == [
        fake_venv_python,
        "-I",
        "process.py",
    ]
    assert benchmark_process._command(["./agent.py", "--flag"], env) == ["./agent.py", "--flag"]
    assert benchmark_process._command([r".\agent.py", "--flag"], env) == [r".\agent.py", "--flag"]
    assert benchmark_process._command(["missing-agent-executable"], env) == ["missing-agent-executable"]

    # Should not pick up an executable from cwd instead of PATH.
    (tmp_path / "tool-exe").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert benchmark_process._command(["tool-exe"], env) == ["tool-exe"]
    assert ntpath.basename(fake_venv_python) == "python.exe"
