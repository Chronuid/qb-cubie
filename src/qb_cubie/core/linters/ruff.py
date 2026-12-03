"""Optional Ruff linter adapter implementing the Linter protocol via JSON output."""

from __future__ import annotations

from collections.abc import Sequence
import json
from pathlib import Path
import subprocess
from typing import Any, List, Optional, Union

from ..linter import (
    LinterDiagnostic,
    _ensure_installed,
    _validate_bool,
    _validate_executable,
    _validate_non_empty_str_sequence,
)
from ..service_core.guards import validate_str_sequence


class Ruff:
    """Implements the Linter protocol to execute Ruff and parse its JSON output."""

    def __init__(
        self,
        executable: Optional[Union[str, Sequence[str]]] = None,
        excludes: Optional[Sequence[str]] = None,
        *,
        select: Optional[Sequence[str]] = None,
        ignore: Optional[Sequence[str]] = None,
        isolated: bool = False,
        extra_args: Optional[Sequence[str]] = None,
    ) -> None:
        self._executable = _validate_executable(executable)
        self._excludes = set(validate_str_sequence(excludes, "excludes", allow_none=True))
        self._select = _validate_non_empty_str_sequence(select, "select")
        self._ignore = _validate_non_empty_str_sequence(ignore, "ignore")
        self._isolated = _validate_bool(isolated, "isolated")
        self._extra_args = _validate_non_empty_str_sequence(extra_args, "extra_args")

    @property
    def name(self) -> str:
        """Return the display name of the Ruff linter adapter."""
        return "Ruff"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Merge validated exclusion patterns into the internal registry."""
        self._excludes.update(validate_str_sequence(excludes, "excludes", allow_none=False))

    def check(self, target: Union[str, Path]) -> List[LinterDiagnostic]:
        """Run Ruff on a code string or filesystem path and return structured diagnostics."""
        cmd = self._build_command(target)
        process = self._execute_subprocess(cmd, target)
        self._guard_process_success(process, cmd)
        return self._read_analysis(process, cmd)

    def _build_command(self, target: Union[str, Path]) -> List[str]:
        """Construct the Ruff CLI command in canonical option order."""
        cmd = [*self._resolve_executable(), "check", "--output-format=json", "--no-cache"]
        cmd.extend(self._option_flags())
        if self._excludes and isinstance(target, Path):
            for excl in sorted(self._excludes):
                cmd.extend(["--extend-exclude", excl])
        cmd.extend(self._extra_args)
        return cmd

    def _option_flags(self) -> List[str]:
        """Build configured Ruff CLI flags in deterministic order."""
        flags: List[str] = []
        if self._isolated:
            flags.append("--isolated")
        if self._select:
            flags.append(f"--select={','.join(self._select)}")
        if self._ignore:
            flags.append(f"--ignore={','.join(self._ignore)}")
        return flags

    def _read_analysis(self, process: subprocess.CompletedProcess[str], cmd: List[str]) -> List[LinterDiagnostic]:
        """Validate Ruff's JSON payload and enforce diagnostic consistency on exit code 1."""
        try:
            diagnostics = _parse_json(process.stdout)
        except (ValueError, TypeError) as error:
            raise self._process_error(process, cmd, "Invalid JSON analysis") from error
        if process.returncode == 1 and not diagnostics:
            raise self._process_error(process, cmd, "Diagnostic status without diagnostics")
        return diagnostics

    def _resolve_executable(self) -> List[str]:
        """Resolve the configured or environment Ruff executable command."""
        if self._executable is not None:
            return list(self._executable)
        return _ensure_installed("ruff", "QB_CUBIE_RUFF_PATH", in_linters_extra=False)

    @staticmethod
    def _execute_subprocess(cmd: List[str], target: Union[str, Path]) -> subprocess.CompletedProcess[str]:
        """Execute Ruff either against stdin ('-') or a filesystem path."""
        if isinstance(target, str):
            cmd.append("-")
            return subprocess.run(cmd, input=target, text=True, capture_output=True, encoding="utf-8", errors="replace")
        cmd.append(str(target))
        return subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace")

    @staticmethod
    def _guard_process_success(process: subprocess.CompletedProcess[str], cmd: List[str]) -> None:
        """Accept only clean analysis (0) or reported diagnostics (1)."""
        if process.returncode not in (0, 1):
            raise Ruff._process_error(process, cmd, "Invalid process status")

    @staticmethod
    def _process_error(process: subprocess.CompletedProcess[str], cmd: List[str], reason: str) -> RuntimeError:
        """Build a diagnostic RuntimeError for Ruff process or payload failures."""
        return RuntimeError(
            f"Linter 'Ruff' failed with exit code {process.returncode}: {reason}.\n"
            f"Command: {' '.join(cmd)}\nStdout: {process.stdout}\nStderr: {process.stderr}"
        )


def _parse_json(stdout: str) -> List[LinterDiagnostic]:
    """Parse structured Ruff JSON output into uniform diagnostics."""
    payload = json.loads(stdout)
    if not isinstance(payload, list):
        raise ValueError("Expected a JSON list of Ruff diagnostics.")
    return [_parse_item(item) for item in payload]


def _parse_item(item: Any) -> LinterDiagnostic:
    """Validate and convert a single Ruff JSON finding into a LinterDiagnostic."""
    if not isinstance(item, dict):
        raise ValueError("Expected each Ruff diagnostic to be a JSON object.")
    line, column = _parse_location(item.get("location"))
    rule_id, node_name = _extract_identifiers(item)
    return LinterDiagnostic(
        file_path=_require_str(item, "filename"), linter_name="Ruff", rule_id=rule_id,
        line=line, column=column, message=_require_str(item, "message"),
        severity=_extract_severity(item), node_name=node_name, suggestions=_extract_suggestion(item.get("fix")),
    )


def _require_str(item: dict[str, Any], key: str) -> str:
    """Return a required string field from a Ruff finding or raise ValueError."""
    value = item.get(key)
    if not isinstance(value, str):
        raise ValueError(f"Expected string field '{key}' in Ruff diagnostic.")
    return value


def _parse_location(location: Any) -> tuple[int, int]:
    """Extract strict integer (row, column) coordinates from a Ruff location object."""
    if not isinstance(location, dict):
        raise ValueError("Expected Ruff diagnostic location object.")
    row = location.get("row")
    column = location.get("column")
    if isinstance(row, bool) or not isinstance(row, int) or isinstance(column, bool) or not isinstance(column, int):
        raise ValueError("Expected integer row and column in Ruff diagnostic location.")
    return row, column


def _extract_identifiers(item: dict[str, Any]) -> tuple[str, str]:
    """Resolve rule_id and node_name from Ruff's code and name fields."""
    code = item.get("code")
    name = item.get("name")
    if (code is not None and not isinstance(code, str)) or (name is not None and not isinstance(name, str)):
        raise ValueError("Expected string or null for Ruff code/name fields.")
    rule_id = code or name
    if not rule_id:
        raise ValueError("Missing non-empty code or name in Ruff diagnostic.")
    return rule_id, name or ""


def _extract_severity(item: dict[str, Any]) -> str:
    """Resolve optional Ruff severity with fallback to 'error'."""
    severity = item.get("severity")
    if severity is not None and not isinstance(severity, str):
        raise ValueError("Expected string or null for Ruff severity field.")
    return severity or "error"


def _extract_suggestion(fix: Any) -> Optional[str]:
    """Extract a non-empty fix suggestion message when provided by Ruff."""
    if not isinstance(fix, dict):
        return None
    message = fix.get("message")
    return message if isinstance(message, str) and message else None
