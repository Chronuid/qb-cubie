"""Check multi-platform mypy typing and Windows text-shebang/CRLF relocation contracts (origin: test_ci_platform_stage3.py)."""

import subprocess
import sys
from pathlib import Path

import pytest

from qb_cubie.core.arenas._relocation import relocate_scripts

PROJECT_ROOT = Path(__file__).resolve().parents[3]


# ========== C1: MULTI-PLATFORM MYPY CONTRACT (macos-15 & win32) ======================================================


@pytest.mark.parametrize("platform", ["linux", "darwin", "win32"])
def test_src_mypy_passes_for_all_ci_platforms(platform: str) -> None:
    """Check whether strict mypy with --warn-unreachable passes for Linux, macOS, and Windows."""
    result = subprocess.run(
        [
            sys.executable, "-m", "mypy",
            "--warn-unreachable", "--check-untyped-defs",
            "--platform", platform,
            str(PROJECT_ROOT / "src"),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert result.returncode == 0, f"mypy --platform {platform} failed:\n{result.stdout}\n{result.stderr}"


# ========== C2: WINDOWS TEXT-SHEBANG & CRLF RELOCATION CONTRACT ======================================================


@pytest.mark.parametrize("interpreter", ["python.exe", "pythonw.exe"])
@pytest.mark.parametrize("line_ending", [b"\n", b"\r\n"], ids=["lf", "crlf"])
def test_relocation_rewrites_windows_python_exe_text_shebangs(
    tmp_path: Path, interpreter: str, line_ending: bytes,
) -> None:
    """Check whether Scripts/<tool> shebangs targeting python.exe/pythonw.exe (e.g. dill) relocate."""
    base = tmp_path / "base_env"
    clone = tmp_path / "clone_env"
    (base / "Scripts").mkdir(parents=True)
    (clone / "Scripts").mkdir(parents=True)

    script = clone / "Scripts" / "get_gprof"
    original_shebang = f"#!{base}\\Scripts\\{interpreter}".encode()
    script.write_bytes(original_shebang + line_ending + b"print('ok')" + line_ending)

    relocate_scripts(base, clone)

    rewritten = script.read_bytes()
    assert str(base).encode("utf-8") not in rewritten
    assert str(clone).encode("utf-8") in rewritten


def test_relocation_rewrites_crlf_shell_trampoline(tmp_path: Path) -> None:
    """Check whether CRLF shell trampolines written on Windows relocate without rejecting the header."""
    base = tmp_path / "base_env"
    clone = tmp_path / "clone_env"
    (base / "bin").mkdir(parents=True)
    (clone / "bin").mkdir(parents=True)

    script = clone / "bin" / "tool"
    script.write_bytes(
        f"#!/bin/sh\r\n'''exec' '{base}/bin/python' \"$0\" \"$@\"\r\n' '''\r\nprint('ok')\r\n".encode()
    )

    relocate_scripts(base, clone)

    rewritten = script.read_bytes()
    assert str(base).encode("utf-8") not in rewritten
    assert str(clone).encode("utf-8") in rewritten


def test_relocation_rejects_non_executable_unsupported_shebang_script(tmp_path: Path) -> None:
    """Check whether extensionless unsupported shebang scripts are rejected even without POSIX +x bits."""
    base = tmp_path / "base_env"
    clone = tmp_path / "clone_env"
    (base / "Scripts").mkdir(parents=True)
    (clone / "Scripts").mkdir(parents=True)

    script = clone / "Scripts" / "custom-shell"
    script.write_bytes(f"#!/bin/sh\nexec '{base}/Scripts/helper'\n".encode())
    script.chmod(0o644)

    with pytest.raises(RuntimeError, match="Unsupported console entry point"):
        relocate_scripts(base, clone)
