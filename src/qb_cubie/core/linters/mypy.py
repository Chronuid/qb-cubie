from __future__ import annotations

from collections.abc import Sequence
import os
from pathlib import Path
import re
import subprocess
from typing import Any, List, Optional, Union

from ..linter import (
    LinterDiagnostic,
    _ensure_installed,
    _validate_bool,
    _validate_executable,
    _validate_non_empty_str_sequence,
)
from ..service_core.guards import validate_non_empty_str, validate_str_sequence


def _validate_config_file(value: Any) -> Optional[str]:
    """Validate an optional Mypy config file path string or Path."""
    if value is None:
        return None
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, str):
        return validate_non_empty_str(value, "config_file")
    raise TypeError(f"STATE-GUARD: config_file must be a str, Path, or None; received {type(value).__name__}.")


def _is_cross_drive(target: Path) -> bool:
    """Return whether a filesystem target resides on a different drive than cwd."""
    target_drive, _ = os.path.splitdrive(os.fspath(target))
    if not target_drive:
        return False
    cwd_drive, _ = os.path.splitdrive(os.getcwd())
    return target_drive.casefold() != cwd_drive.casefold()


def _resolve_subprocess_cwd(target: Union[str, Path]) -> Optional[Path]:
    """Return an existing target directory as cwd only for cross-drive Path targets."""
    if not isinstance(target, Path) or not _is_cross_drive(target):
        return None
    if target.is_dir():
        return target
    if target.parent.is_dir():
        return target.parent
    return None


class MyPy:
    """Implements the Linter protocol to execute Mypy and parse its stdout."""

    _MYPY_REGEX = re.compile(
        r"^(?P<path>.+?):"
        r"(?P<line>\d+):"
        r"(?:(?P<col>\d+):)?\s*(?P<severity>error|note|warning):"
        r"\s*(?P<msg>.*?)\s*(?:\[(?P<code>.*)])?$"
    )

    def __init__(
        self,
        executable: Optional[Union[str, Sequence[str]]] = None,
        excludes: Optional[Sequence[str]] = None,
        *,
        strict: bool = False,
        warn_unreachable: bool = False,
        check_untyped_defs: bool = False,
        config_file: Optional[Union[str, Path]] = None,
        extra_args: Optional[Sequence[str]] = None,
    ) -> None:
        self._executable = _validate_executable(executable)
        self._excludes = set(validate_str_sequence(excludes, "excludes", allow_none=True))
        self._strict = _validate_bool(strict, "strict")
        self._warn_unreachable = _validate_bool(warn_unreachable, "warn_unreachable")
        self._check_untyped_defs = _validate_bool(check_untyped_defs, "check_untyped_defs")
        self._config_file = _validate_config_file(config_file)
        self._extra_args = _validate_non_empty_str_sequence(extra_args, "extra_args")

    @property
    def name(self) -> str:
        """Return the display name of the Mypy linter adapter."""
        return "Mypy"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Merge validated exclusion patterns into the internal registry."""
        self._excludes.update(validate_str_sequence(excludes, "excludes", allow_none=False))

    def check(self, target: Union[str, Path]) -> List["LinterDiagnostic"]:
        """Execute Mypy on a code string or filesystem path and return diagnostics."""
        cwd = _resolve_subprocess_cwd(target)
        cmd = self._build_command(target, cwd=cwd)
        process = self._execute_subprocess(cmd, target, cwd=cwd)
        self._guard_process_success(process, cmd)
        try:
            diagnostics = self._parse_stdout(process.stdout)
        except ValueError as error:
            raise self._process_error(process, cmd, "Unrecognized analysis output") from error
        if process.returncode == 1 and not any(item.severity == "error" for item in diagnostics):
            raise self._process_error(process, cmd, "Error status without recognized error diagnostics")
        return diagnostics

    def _build_command(self, target: Union[str, Path], *, cwd: Optional[Path] = None) -> List[str]:
        """Construct the Mypy CLI command in canonical option order."""
        cmd = [*self._resolve_executable(), "--show-error-codes", "--no-error-summary"]
        cmd.extend(self._option_flags(cwd=cwd))
        if cwd is not None:
            cmd.append("--show-absolute-path")
        if self._excludes and isinstance(target, Path):
            for excl in sorted(self._excludes):
                cmd.extend(["--exclude", f"(?i){re.escape(excl)}"])
        cmd.extend(self._extra_args)
        return cmd

    def _option_flags(self, *, cwd: Optional[Path] = None) -> List[str]:
        """Build configured Mypy CLI flags in deterministic order."""
        flags: List[str] = []
        if self._strict:
            flags.append("--strict")
        if self._warn_unreachable:
            flags.append("--warn-unreachable")
        if self._check_untyped_defs:
            flags.append("--check-untyped-defs")
        if self._config_file is not None:
            config_path = os.path.abspath(self._config_file) if cwd is not None else self._config_file
            flags.extend(["--config-file", config_path])
        return flags

    def _parse_stdout(self, stdout: str) -> List[LinterDiagnostic]:
        """Parse Mypy stdout lines into structured diagnostics."""
        diagnostics = []
        for line in stdout.splitlines():
            if not line.strip():
                continue
            match = self._MYPY_REGEX.match(line)
            if match is None:
                raise ValueError(f"Unrecognized Mypy diagnostic: {line}")
            diagnostics.append(self._diagnostic(match.groupdict()))
        return diagnostics

    def _diagnostic(self, groups: dict[str, Any]) -> LinterDiagnostic:
        """Convert parsed regex groups into a LinterDiagnostic."""
        return LinterDiagnostic(
            file_path=groups["path"], linter_name=self.name,
            rule_id=groups.get("code") or "type-error",
            line=int(groups["line"]),
            column=int(groups["col"]) if groups["col"] else 0,
            message=groups["msg"], severity=groups["severity"],
        )

    def _resolve_executable(self) -> List[str]:
        """Resolve the configured or environment Mypy executable command."""
        if self._executable is not None:
            return list(self._executable)
        return _ensure_installed("mypy", "QB_CUBIE_MYPY_PATH")

    @staticmethod
    def _execute_subprocess(
        cmd: List[str],
        target: Union[str, Path],
        *,
        cwd: Optional[Path] = None,
    ) -> subprocess.CompletedProcess[str]:
        """Execute the Mypy subprocess against an inline snippet or filesystem path."""
        cmd.extend(["-c", target] if isinstance(target, str) else [str(target)])
        if cwd is not None:
            return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, encoding="utf-8", errors="replace")
        return subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace")

    @staticmethod
    def _guard_process_success(process: subprocess.CompletedProcess[str], cmd: List[str]) -> None:
        """Accept only successful analysis (0) or reported diagnostics (1)."""
        if process.returncode not in (0, 1):
            raise MyPy._process_error(process, cmd, "Invalid process status")

    @staticmethod
    def _process_error(process: subprocess.CompletedProcess[str], cmd: List[str], reason: str) -> RuntimeError:
        """Build a diagnostic RuntimeError for Mypy process or output failures."""
        return RuntimeError(
            f"Linter 'Mypy' failed with exit code {process.returncode}: {reason}.\n"
            f"Command: {' '.join(cmd)}\nStdout: {process.stdout}\nStderr: {process.stderr}"
        )
