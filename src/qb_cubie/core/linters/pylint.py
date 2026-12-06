from __future__ import annotations

from collections.abc import Sequence
import json
import os
from pathlib import Path
import subprocess
from typing import List, Optional, Union

from ..linter import (
    LinterDiagnostic,
    _ensure_installed,
    _validate_executable,
    _validate_non_empty_str_sequence,
)
from ..service_core.guards import validate_str_sequence

# ------- PYLINT -------------------------------------------------------------------------------------------------------

_PYLINT_REGEX_META = frozenset(".+*?(){}|$")


def _escape_pylint_path_pattern(pattern: str) -> str:
    """Escape regex metacharacters without backslashes for Pylint ignore-paths."""
    return "".join(f"[{char}]" if char in _PYLINT_REGEX_META else char for char in pattern)


def _normalize_pylint_target(target: Path) -> str:
    """Normalize dot-segment targets lexically so Pylint does not resolve them via sys.path."""
    if target.name in ("", ".."):
        return os.path.abspath(target)
    return str(target)


class Pylint:
    """Implements the Linter protocol to execute Pylint and parse its output."""

    def __init__(
        self,
        executable: Optional[Union[str, Sequence[str]]] = None,
        excludes: Optional[Sequence[str]] = None,
        disable: Optional[Sequence[str]] = None,
        *,
        extra_args: Optional[Sequence[str]] = None,
    ) -> None:
        self._executable = _validate_executable(executable)
        self._excludes = set(validate_str_sequence(excludes, "excludes", allow_none=True))
        self._disable = _validate_non_empty_str_sequence(disable, "disable")
        self._extra_args = _validate_non_empty_str_sequence(extra_args, "extra_args")

    @property
    def name(self) -> str:
        """Provides the display name of the integrated linter."""
        return "Pylint"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Merge validated exclusion patterns into the internal registry."""
        self._excludes.update(validate_str_sequence(excludes, "excludes", allow_none=False))

    def check(self, target: Union[str, Path]) -> List[LinterDiagnostic]:
        """Executes the analysis on the given target and returns structured diagnostics."""
        cmd = self._build_command(target)
        process = self._execute_subprocess(cmd, target)
        self._guard_process_success(process, cmd)
        return self._read_analysis(process, cmd)

    def _build_command(self, target: Union[str, Path]) -> List[str]:
        """Construct the CLI command with sorted exclusion paths, disables, and extra arguments."""
        cmd = [*self._resolve_executable(), "-f", "json"]
        if self._disable:
            cmd.append(f"--disable={','.join(self._disable)}")
        if self._excludes and isinstance(target, Path):
            patterns = [f".*{_escape_pylint_path_pattern(excl)}.*" for excl in sorted(self._excludes)]
            cmd.append(f"--ignore-paths={','.join(patterns)}")
        cmd.extend(self._extra_args)
        return cmd

    def _parse_json(self, stdout: str) -> List[LinterDiagnostic]:
        """Parse structured Pylint output into uniform diagnostics."""
        payload = json.loads(stdout)
        required = {"path", "message-id", "line", "column", "message", "type"}
        if not isinstance(payload, list) or any(
            not isinstance(item, dict) or not required.issubset(item) for item in payload
        ):
            raise ValueError("Expected a JSON list of Pylint diagnostics.")
        return [self._diagnostic(error) for error in payload]

    def _read_analysis(self, process: subprocess.CompletedProcess[str], cmd: List[str]) -> List[LinterDiagnostic]:
        """Reject missing or malformed analysis evidence."""
        try:
            diagnostics = self._parse_json(process.stdout)
        except (ValueError, TypeError) as error:
            raise self._process_error(process, cmd, "Invalid JSON analysis") from error
        if process.returncode and not diagnostics:
            raise self._process_error(process, cmd, "Diagnostic status without diagnostics")
        return diagnostics

    def _diagnostic(self, error: dict) -> LinterDiagnostic:
        return LinterDiagnostic(
            file_path=error.get("path", "UNKNOWN"), linter_name=self.name,
            rule_id=error.get("message-id", "UNKNOWN"),
            line=error.get("line", 0), column=error.get("column", 0),
            message=error.get("message", ""), severity=error.get("type", "error"),
            node_name=error.get("obj", ""),
        )

    def _resolve_executable(self) -> List[str]:
        """Resolve the configured or environment Pylint executable command."""
        if self._executable is not None:
            return list(self._executable)
        return _ensure_installed("pylint", "QB_CUBIE_PYLINT_PATH")

    @staticmethod
    def _execute_subprocess(cmd: List[str], target: Union[str, Path]) -> subprocess.CompletedProcess[str]:
        """Executes the Pylint process either against a file path or via stdin."""
        if isinstance(target, str):
            cmd.extend(["--from-stdin", "mock_module"])
            return subprocess.run(cmd, input=target, text=True, capture_output=True, encoding="utf-8", errors="replace")
        cmd.append(_normalize_pylint_target(target))
        return subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace")

    @staticmethod
    def _guard_process_success(process: subprocess.CompletedProcess[str], cmd: List[str]) -> None:
        """Accept only success or combinations of the five diagnostic status bits."""
        if process.returncode < 0 or process.returncode & ~31:
            raise Pylint._process_error(process, cmd, "Invalid process status")

    @staticmethod
    def _process_error(process: subprocess.CompletedProcess[str], cmd: List[str], reason: str) -> RuntimeError:
        return RuntimeError(
            f"Linter 'Pylint' failed with exit code {process.returncode}: {reason}.\n"
            f"Command: {' '.join(cmd)}\nStdout: {process.stdout}\nStderr: {process.stderr}"
        )
