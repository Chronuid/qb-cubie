"""RED contracts for Windows cross-drive MyPy subprocess cwd handling (RUN-004-1, M1-M11)."""

from __future__ import annotations

import ntpath
import os
import posixpath
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from typing import Any

import pytest

from qb_cubie import AstLinter, LintWaiver, MyPy
from qb_cubie.core.linters.waivers import apply_waivers

pytestmark = pytest.mark.linter

_ORIG_NT_SPLITDRIVE = ntpath.splitdrive
_ORIG_OS_PATH = os.path

CLEAN_SOURCE = "answer: int = 42\n"
UNREACHABLE_SOURCE = "def dead() -> int:\n    return 1\n    x = 2\n"
TYPE_ERROR_SOURCE = 'broken: int = "nope"\n'


@dataclass(frozen=True)
class SubprocessCall:
    """Captured command and keyword arguments from a mocked subprocess.run call."""

    cmd: list[str]
    kwargs: dict[str, Any]


@pytest.fixture
def spy_mypy_subprocess(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., list[SubprocessCall]]:
    """Replace subprocess.run in MyPy with a spy capturing cmd and all kwargs."""
    calls: list[SubprocessCall] = []

    def configure(
        returncode: int = 0,
        stdout: str = "",
        stderr: str = "",
    ) -> list[SubprocessCall]:
        def run(
            cmd: list[str],
            **kwargs: Any,
        ) -> subprocess.CompletedProcess[str]:
            assert kwargs.get("text") is True
            assert kwargs.get("capture_output") is True
            assert kwargs.get("encoding") == "utf-8"
            assert kwargs.get("errors") == "replace"
            calls.append(SubprocessCall(cmd=list(cmd), kwargs=dict(kwargs)))
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

        monkeypatch.setattr("qb_cubie.core.linters.mypy.subprocess.run", run)
        return calls

    return configure


class _OsPathProxy:
    """Proxy os.path for MyPy tests without mutating global ntpath.splitdrive."""

    def __init__(self, splitdrive_fn: Callable[[Any], tuple[Any, Any]]) -> None:
        self.splitdrive = splitdrive_fn

    def __getattr__(self, name: str) -> Any:
        return getattr(_ORIG_OS_PATH, name)


class _OsProxy:
    """Proxy os inside qb_cubie.core.linters.mypy so pathlib and pytest keep real os.path."""

    def __init__(self, splitdrive_fn: Callable[[Any], tuple[Any, Any]]) -> None:
        self.path = _OsPathProxy(splitdrive_fn)

    def __getattr__(self, name: str) -> Any:
        return getattr(os, name)


def _is_abs_no_hook(raw: str) -> bool:
    """Check path absoluteness without invoking a potentially patched os.path.isabs."""
    if os.name == "posix":
        return raw.startswith("/")
    drv, tail = _ORIG_NT_SPLITDRIVE(raw)
    return bool(drv and tail[:1] in ("/", "\\"))


def _make_nt_splitdrive(
    mount_table: dict[Path, str],
    default_prefix: str = "D:",
) -> Callable[[Any], tuple[str, str] | tuple[bytes, bytes]]:
    """Map filesystem roots to Windows drive or UNC prefixes without recursing on ntpath."""
    mounts = [(os.fspath(root), win_prefix) for root, win_prefix in mount_table.items()]

    def fake_splitdrive(path: Any) -> tuple[str, str] | tuple[bytes, bytes]:
        raw = os.fspath(path)
        if isinstance(raw, bytes):
            return b"", raw
        for root, win_prefix in mounts:
            if raw == root or raw.startswith(root + os.sep):
                return _ORIG_NT_SPLITDRIVE(win_prefix + raw[len(root) :])
        if _is_abs_no_hook(raw):
            _, tail = _ORIG_NT_SPLITDRIVE(raw)
            if not tail.startswith(("/", "\\")):
                tail = os.sep + tail
            return _ORIG_NT_SPLITDRIVE(default_prefix + tail)
        return _ORIG_NT_SPLITDRIVE(raw)

    return fake_splitdrive


def _patch_mypy_splitdrive(
    monkeypatch: pytest.MonkeyPatch,
    splitdrive_fn: Callable[[Any], tuple[Any, Any]],
) -> None:
    """Bind splitdrive only on MyPy's os proxy so global ntpath and pathlib stay intact."""
    monkeypatch.setattr("qb_cubie.core.linters.mypy.os", _OsProxy(splitdrive_fn))


# --- M1: Cross-drive directory target ---


def test_cross_drive_directory_target_sets_cwd_to_target(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M1: Cross-drive directory targets should set subprocess cwd to target."""
    caller_dir = tmp_path / "d_repo"
    caller_dir.mkdir()
    c_drive = tmp_path / "c_drive"
    target = c_drive / "pkg"
    target.mkdir(parents=True)

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({c_drive: "C:"}, "D:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert calls[0].kwargs.get("cwd") == target
    assert "--show-absolute-path" in calls[0].cmd
    assert calls[0].cmd[-1] == str(target)


# --- M2: Cross-drive file target ---


def test_cross_drive_file_target_sets_cwd_to_parent(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M2: Cross-drive file targets should set subprocess cwd to target.parent."""
    caller_dir = tmp_path / "d_repo"
    caller_dir.mkdir()
    c_drive = tmp_path / "c_drive"
    pkg = c_drive / "pkg"
    pkg.mkdir(parents=True)
    target = pkg / "bad.py"
    target.write_text(CLEAN_SOURCE, encoding="utf-8")

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({c_drive: "C:"}, "D:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert calls[0].kwargs.get("cwd") == target.parent
    assert calls[0].kwargs.get("cwd") != target
    assert "--show-absolute-path" in calls[0].cmd
    assert calls[0].cmd[-1] == str(target)


# --- M3: Cross-drive nonexistent target and parent ---


def test_cross_drive_nonexistent_target_and_parent_omits_cwd(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M3: Nonexistent cross-drive paths with nonexistent parent must omit cwd."""
    caller_dir = tmp_path / "d_repo"
    caller_dir.mkdir()
    c_drive = tmp_path / "c_drive"
    target = c_drive / "missing" / "bad.py"

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({c_drive: "C:"}, "D:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert "cwd" not in calls[0].kwargs
    assert "--show-absolute-path" not in calls[0].cmd


# --- M4: Case-insensitive Windows same-drive comparison ---


def test_same_drive_case_insensitive_windows_omits_cwd(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M4: Windows drive comparison must be case-insensitive (c: == C:)."""
    caller_dir = tmp_path / "c_repo"
    caller_dir.mkdir()
    c_lower = tmp_path / "c_lower"
    target = c_lower / "pkg"
    target.mkdir(parents=True)

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({c_lower: "c:"}, "C:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert "cwd" not in calls[0].kwargs
    assert "--show-absolute-path" not in calls[0].cmd


# --- M5: POSIX same-drive preservation ---


def test_posix_same_drive_omits_cwd_and_preserves_command(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M5: POSIX targets should omit cwd and keep the CLI command byte-identical."""
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    monkeypatch.chdir(tmp_path)
    _patch_mypy_splitdrive(monkeypatch, posixpath.splitdrive)
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(pkg)

    assert diagnostics == []
    assert len(calls) == 1
    assert "cwd" not in calls[0].kwargs
    assert calls[0].cmd == [
        "mypy-test-double",
        "--show-error-codes",
        "--no-error-summary",
        str(pkg),
    ]


# --- M6: Inline string target ---


def test_inline_string_target_never_sets_cwd(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M6: Inline code string targets (-c) must never set cwd or --show-absolute-path."""
    caller_dir = tmp_path / "d_repo"
    caller_dir.mkdir()
    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({}, "D:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(CLEAN_SOURCE)

    assert diagnostics == []
    assert len(calls) == 1
    assert "cwd" not in calls[0].kwargs
    assert "--show-absolute-path" not in calls[0].cmd
    assert calls[0].cmd[-2:] == ["-c", CLEAN_SOURCE]


# --- M7: Relative config_file absolutization only on cross-drive switch ---


def test_cross_drive_absolutizes_relative_config_file_only_on_switch(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M7: Relative config_file should be absolutized only when cwd switches."""
    caller_dir = tmp_path / "caller"
    (caller_dir / "configs").mkdir(parents=True)
    cross_root = tmp_path / "other_drive"
    cross_pkg = cross_root / "pkg"
    cross_pkg.mkdir(parents=True)
    same_pkg = caller_dir / "same_pkg"
    same_pkg.mkdir()

    monkeypatch.chdir(caller_dir)
    expected_abs_config = os.path.abspath("configs/mypy.ini")
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({cross_root: "C:"}, "D:"))
    calls = spy_mypy_subprocess()

    linter = MyPy(executable="mypy-test-double", config_file="configs/mypy.ini")
    assert linter.check(cross_pkg) == []
    assert linter.check(same_pkg) == []

    assert len(calls) == 2
    cross_call, same_call = calls
    assert cross_call.kwargs.get("cwd") == cross_pkg
    assert "--show-absolute-path" in cross_call.cmd
    assert cross_call.cmd[cross_call.cmd.index("--config-file") + 1] == expected_abs_config

    assert "cwd" not in same_call.kwargs
    assert "--show-absolute-path" not in same_call.cmd
    assert same_call.cmd[same_call.cmd.index("--config-file") + 1] == "configs/mypy.ini"


# --- M8: End-to-end real mypy with relative config_file, DEFAULT_EXCLUDES, and waivers.py ---


def test_cross_drive_real_mypy_loads_relative_config_and_resolves_waivers(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M8: Real cross-drive mypy run loads relative config and emits waiver-compatible paths."""
    caller_dir = tmp_path / "caller"
    caller_dir.mkdir()
    (caller_dir / "mypy.ini").write_text("[mypy]\nwarn_unreachable = True\n", encoding="utf-8")

    target_root = tmp_path / "target_drive"
    pkg = target_root / "pkg"
    pkg.mkdir(parents=True)
    bad_file = pkg / "bad.py"
    bad_file.write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    ignored_file = pkg / ".venv" / "ignored.py"
    ignored_file.parent.mkdir(parents=True)
    ignored_file.write_text(TYPE_ERROR_SOURCE, encoding="utf-8")
    cache_dir = tmp_path / "mypy_cache"

    real_run = subprocess.run
    observed_cwds: list[Path | None] = []

    def recording_run(*args: Any, **kwargs: Any) -> subprocess.CompletedProcess[str]:
        observed_cwds.append(kwargs.get("cwd"))
        return real_run(*args, **kwargs)

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({target_root: "C:"}, "D:"))
    monkeypatch.setattr("qb_cubie.core.linters.mypy.subprocess.run", recording_run)

    linter = AstLinter(
        MyPy(
            config_file="mypy.ini",
            extra_args=(f"--cache-dir={cache_dir}",),
        )
    )
    diagnostics = linter.check(pkg)

    assert observed_cwds == [pkg]
    assert len(diagnostics) == 1
    diag = diagnostics[0]
    assert diag.rule_id == "unreachable"
    assert Path(diag.file_path).is_absolute()
    assert Path(diag.file_path).resolve() == bad_file.resolve()

    waiver = LintWaiver(
        path=str(bad_file.resolve()),
        rule_id="unreachable",
        symbol="dead",
        tool="Mypy",
        reason="Verify cross-drive absolute diagnostic path resolves in waivers.py.",
    )
    remaining = apply_waivers(
        diagnostics,
        (waiver,),
        target=pkg,
        check_stale_waivers=True,
        waiver_base_dir=caller_dir,
    )
    assert remaining == []


# --- M9: Strict subprocess.run mock compatibility ---


def test_same_drive_does_not_pass_cwd_kwarg_to_strict_mock(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M9: Same-drive and inline runs must omit cwd so strict mocks without cwd keep working."""
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    monkeypatch.chdir(tmp_path)
    calls: list[list[str]] = []

    def strict_run(
        cmd: list[str],
        *,
        text: bool,
        capture_output: bool,
        encoding: str | None = None,
        errors: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        assert text is True
        assert capture_output is True
        assert encoding == "utf-8"
        assert errors == "replace"
        calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr("qb_cubie.core.linters.mypy.subprocess.run", strict_run)
    linter = MyPy(executable="mypy-test-double")

    assert linter.check(pkg) == []
    assert linter.check(CLEAN_SOURCE) == []
    assert len(calls) == 2


# --- M10: UNC share target detected as cross-drive ---


def test_unc_share_target_detected_as_cross_drive(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M10: UNC share paths should be detected as cross-drive against a drive-letter cwd."""
    caller_dir = tmp_path / "c_repo"
    caller_dir.mkdir()
    unc_root = tmp_path / "unc_share"
    target = unc_root / "pkg"
    target.mkdir(parents=True)

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({unc_root: r"\\server\share"}, "C:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert calls[0].kwargs.get("cwd") == target
    assert "--show-absolute-path" in calls[0].cmd


# --- M11: Relative Windows target treated as same-drive ---


def test_relative_windows_target_treated_as_same_drive(
    spy_mypy_subprocess: Callable[..., list[SubprocessCall]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M11: Relative Windows targets without a drive prefix must not trigger a cwd switch."""
    caller_dir = tmp_path / "d_repo"
    (caller_dir / "src" / "pkg").mkdir(parents=True)
    target = Path("src/pkg")

    monkeypatch.chdir(caller_dir)
    _patch_mypy_splitdrive(monkeypatch, _make_nt_splitdrive({}, "D:"))
    calls = spy_mypy_subprocess()

    diagnostics = MyPy(executable="mypy-test-double").check(target)

    assert diagnostics == []
    assert len(calls) == 1
    assert "cwd" not in calls[0].kwargs
    assert "--show-absolute-path" not in calls[0].cmd


# --- M12: Proxy isolation and recursion safety for Windows ntpath.splitdrive ---


def test_fake_splitdrive_avoids_ntpath_recursion_and_global_mutation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M12: Cross-drive test helper must not recurse or mutate global ntpath.splitdrive."""
    caller_dir = tmp_path / "caller"
    caller_dir.mkdir()
    c_drive = tmp_path / "c_drive"
    c_drive.mkdir()
    monkeypatch.chdir(caller_dir)

    fake = _make_nt_splitdrive({c_drive: "C:"}, "D:")
    _patch_mypy_splitdrive(monkeypatch, fake)

    from qb_cubie.core.linters import mypy as mypy_module

    assert ntpath.splitdrive(r"C:\pkg") == ("C:", r"\pkg")
    assert PureWindowsPath("C:/pkg").with_suffix(".py") == PureWindowsPath("C:/pkg.py")
    assert mypy_module.os.path.abspath("mypy.ini") == os.path.abspath("mypy.ini")

    monkeypatch.setattr(ntpath, "splitdrive", fake)
    assert fake(c_drive / "pkg") == ("C:", os.sep + "pkg")
    assert fake(caller_dir)[0] == "D:"
    assert fake("rel/pkg") == ("", "rel/pkg")
