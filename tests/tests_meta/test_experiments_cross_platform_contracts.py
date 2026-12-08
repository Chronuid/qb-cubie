"""Check cross-platform Windows/LF contracts for optional experiments/ packages (decoupled from arena core)."""

from __future__ import annotations

import importlib
import importlib.metadata
import importlib.util
import json
import ntpath
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Literal, Self

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BENCHMARKS_SRC = PROJECT_ROOT / "experiments" / "benchmarks"
BENCHMARKS_DATA = BENCHMARKS_SRC / "cubie_benchmarks" / "data"
OLLAMA_AGENTS_SRC = PROJECT_ROOT / "experiments" / "ollama-agents"


def _require_experiments_dir(path: Path) -> None:
    """Skip cleanly when optional local experiments/ sources are absent."""
    if not path.is_dir():
        pytest.skip(f"Optional experiments directory not present: {path}")


def test_benchmarks_process_windows_env_and_utf8(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether cubie_benchmarks._process isolates Windows env vars and enforces UTF-8."""
    _require_experiments_dir(BENCHMARKS_SRC)
    monkeypatch.syspath_prepend(str(BENCHMARKS_SRC))
    import cubie_benchmarks.execution._process as bench_proc

    fake_env = {
        "SYSTEMROOT": r"C:\Windows",
        "WINDIR": r"C:\Windows",
        "COMSPEC": r"C:\Windows\System32\cmd.exe",
        "PATHEXT": ".COM;.EXE",
        "TEMP": r"C:\Temp",
        "TMP": r"C:\Temp",
        "OPENAI_API_KEY": "secret",
    }
    monkeypatch.setattr(
        bench_proc,
        "os",
        SimpleNamespace(name="nt", environ=fake_env, path=ntpath, pathsep=";"),
    )
    env = bench_proc._environment()
    assert r"C:\Windows\System32" in env["PATH"].split(";")
    assert env["COMSPEC"] == r"C:\Windows\System32\cmd.exe"
    assert env["PATHEXT"] == ".COM;.EXE"
    assert env["PYTHONUTF8"] == "1"
    assert "OPENAI_API_KEY" not in env

    seen_kwargs: list[dict[str, Any]] = []

    class FakePopen:
        def __init__(self, command: Any, **kwargs: Any) -> None:
            seen_kwargs.append(kwargs)
            self.returncode = 0

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *_: object) -> Literal[False]:
            return False

        def communicate(self, timeout: float | None = None) -> tuple[str, str]:
            return ("ok", "")

    monkeypatch.setattr(bench_proc.subprocess, "Popen", FakePopen)
    observed = bench_proc._execute([sys.executable, "-c", "pass"], tmp_path, 5)
    assert observed["returncode"] == 0
    assert seen_kwargs[0]["encoding"] == "utf-8"
    assert seen_kwargs[0]["errors"] == "replace"


def test_ollama_reviewer_tools_uses_windows_kill_on_nt(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether ollama_agents reviewer tools terminate timed-out processes via taskkill on nt."""
    _require_experiments_dir(OLLAMA_AGENTS_SRC)
    monkeypatch.syspath_prepend(str(OLLAMA_AGENTS_SRC))
    import ollama_agents.reviewer.tools as reviewer_tools
    from ollama_agents.errors import AdapterError

    def forbid_killpg(*_args: Any) -> None:
        raise AssertionError("os.killpg must not be called on Windows")

    monkeypatch.setattr(
        reviewer_tools,
        "os",
        SimpleNamespace(name="nt", environ=dict(os.environ), killpg=forbid_killpg),
    )
    popen_kwargs: list[dict[str, Any]] = []
    run_calls: list[list[str]] = []

    class FakeTimeoutPopen:
        def __init__(self, command: Any, **kwargs: Any) -> None:
            popen_kwargs.append(kwargs)
            self.pid = 5432
            self.calls = 0

        def poll(self) -> int | None:
            return None if self.calls < 2 else 1

        def kill(self) -> None:
            self.calls += 1

        def wait(self, timeout: float | None = None) -> int:
            self.calls += 1
            if self.calls == 1:
                raise subprocess.TimeoutExpired(["pytest"], timeout or 0.0)
            return 1

    monkeypatch.setattr(reviewer_tools.subprocess, "Popen", FakeTimeoutPopen)

    def fake_reviewer_run(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[Any]:
        run_calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(reviewer_tools.subprocess, "run", fake_reviewer_run)
    with (
        tempfile.TemporaryFile() as out,
        tempfile.TemporaryFile() as err,
        pytest.raises(AdapterError) as caught,
    ):
        reviewer_tools._process(["pytest"], tmp_path, {}, 0.5, out, err)
    assert caught.value.status == "agent_timeout"
    assert popen_kwargs[0].get("start_new_session") is False
    assert run_calls == [["taskkill", "/F", "/T", "/PID", "5432"]]


def test_smoke_benchmark_solution_matches_acceptance_under_crlf_default_write_text(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether index-initial solution passes byte-exact acceptance when default write_text emits CRLF."""
    _require_experiments_dir(BENCHMARKS_DATA)
    scenario = BENCHMARKS_DATA / "smoke" / "scenarios" / "index-initial"
    solution_src = (scenario / "evaluator" / "solution.py.txt").read_text(encoding="utf-8")
    acceptance_src = (scenario / "evaluator" / "acceptance.py.txt").read_text(encoding="utf-8")

    original_write_text = Path.write_text

    def windows_default_write_text(
        self: Path,
        data: str,
        encoding: str | None = None,
        errors: str | None = None,
        newline: str | None = None,
    ) -> int:
        return original_write_text(
            self,
            data,
            encoding=encoding,
            errors=errors,
            newline="\r\n" if newline is None else newline,
        )

    monkeypatch.setattr(Path, "write_text", windows_default_write_text)

    work = tmp_path / "work"
    work.mkdir()
    solution_path = work / "index_tool.py"
    solution_path.write_bytes(solution_src.encode("utf-8"))
    (work / "acceptance.py").write_bytes(acceptance_src.encode("utf-8"))

    spec = importlib.util.spec_from_file_location("index_tool_under_test", solution_path)
    assert spec is not None and spec.loader is not None
    sol_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sol_mod)
    src_dir = tmp_path / "inputs"
    out_dir = tmp_path / "outputs"
    src_dir.mkdir()
    (src_dir / "b.txt").write_bytes(b"beta\n")
    (src_dir / "a.txt").write_bytes(b"alpha\n")

    sol_mod.build_index(src_dir, out_dir)
    assert (out_dir / "index.txt").read_bytes() == b"a.txt\nb.txt\n"


def test_benchmark_templates_use_explicit_lf_newline_when_writing_text() -> None:
    """Check whether all smoke and base scenario templates pass explicit newline= to write_text."""
    _require_experiments_dir(BENCHMARKS_DATA)
    offenders: list[str] = []
    call_pattern = re.compile(r"\.write_text\(([^)]*)\)")
    for suite in ("smoke", "base"):
        suite_dir = BENCHMARKS_DATA / suite / "scenarios"
        for template in sorted(suite_dir.rglob("*.py.txt")):
            content = template.read_text(encoding="utf-8")
            for match in call_pattern.finditer(content):
                if "newline=" not in match.group(1):
                    offenders.append(template.relative_to(BENCHMARKS_DATA).as_posix())
                    break
    assert offenders == [], f"Templates missing explicit newline= in write_text(): {offenders}"


def test_benchmark_wheel_hash_uses_url2pathname_for_windows_file_urls(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check whether cubie_benchmarks wheel_hash resolves file:// URLs through url2pathname."""
    _require_experiments_dir(BENCHMARKS_SRC)
    monkeypatch.syspath_prepend(str(BENCHMARKS_SRC))
    files_mod = importlib.import_module("cubie_benchmarks.reporting._files")

    wheel = tmp_path / "qb_cubie-0.0.10-py3-none-any.whl"
    wheel.write_bytes(b"fake-wheel-archive")

    class _FakeDist:
        def read_text(self, name: str) -> str | None:
            if name == "direct_url.json":
                return json.dumps({"url": "file:///D:/a/qb-cubie/dist/qb_cubie-0.0.10-py3-none-any.whl"})
            return None

    monkeypatch.setattr(importlib.metadata, "distribution", lambda _name: _FakeDist())
    monkeypatch.setattr(files_mod, "url2pathname", lambda _path: str(wheel))

    assert files_mod.wheel_hash() == files_mod.digest(wheel)
