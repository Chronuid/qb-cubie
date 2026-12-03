"""Token-based built-in meta-gate rule prohibiting inline linter suppressions."""

from __future__ import annotations

from collections.abc import Sequence
import io
from pathlib import Path
import re
import tokenize
from typing import Final, List, Optional

from ...linter import LinterDiagnostic
from ...service_core.guards import validate_non_empty_str
from ._ast_helpers import (
    resolve_file_path,
    validate_bool_flag,
    validate_required_str_sequence,
    validate_rule_severity,
)

DEFAULT_SUPPRESSION_PATTERNS: Final[tuple[str, ...]] = (
    r"\bnoqa\b",
    r"\btype\s*:\s*ignore\b",
    r"\bpylint\s*:\s*disable\b",
    r"\bpyright\s*:\s*ignore\b",
)


class NoInlineSuppressionRule:
    """Detect inline linter-suppression comments via Python's stdlib tokenizer."""

    def __init__(
        self,
        patterns: Optional[Sequence[str]] = None,
        *,
        case_sensitive: bool = False,
        rule_id: str = "META-NO-INLINE-SUPPRESSION",
        severity: str = "error",
    ) -> None:
        raw_patterns = DEFAULT_SUPPRESSION_PATTERNS if patterns is None else validate_required_str_sequence(patterns, "patterns")
        self._case_sensitive = validate_bool_flag(case_sensitive, "case_sensitive")
        self._compiled = _compile_patterns(raw_patterns, case_sensitive=self._case_sensitive)
        self._rule_id = validate_non_empty_str(rule_id, "rule_id")
        self._severity = validate_rule_severity(severity)

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]:
        """Scan comment tokens in source and return diagnostics for forbidden suppressions."""
        diagnostics: List[LinterDiagnostic] = []
        try:
            for token in tokenize.generate_tokens(io.StringIO(source).readline):
                if token.type == tokenize.COMMENT:
                    self._inspect_comment(token, path, diagnostics)
        except (tokenize.TokenError, IndentationError) as exc:
            return [self._make_token_error(path, exc)]
        return diagnostics

    def _inspect_comment(
        self,
        token: tokenize.TokenInfo,
        path: Optional[Path],
        diagnostics: List[LinterDiagnostic],
    ) -> None:
        """Emit at most one diagnostic when a comment matches any suppression pattern."""
        matched = _match_first_pattern(token.string, self._compiled)
        if matched is not None:
            diagnostics.append(self._build_comment_diagnostic(token, path, matched.pattern))

    def _build_comment_diagnostic(
        self,
        token: tokenize.TokenInfo,
        path: Optional[Path],
        pattern: str,
    ) -> LinterDiagnostic:
        """Build a suppression diagnostic anchored to the matched comment token."""
        return LinterDiagnostic(
            file_path=resolve_file_path(path),
            linter_name=self.__class__.__name__,
            rule_id=self._rule_id,
            line=token.start[0],
            column=token.start[1],
            message=f"Inline linter suppression comment is prohibited: {token.string.strip()}",
            severity=self._severity,
            node_type="COMMENT",
            node_name=pattern,
        )

    def _make_token_error(
        self,
        path: Optional[Path],
        error: tokenize.TokenError | IndentationError,
    ) -> LinterDiagnostic:
        """Convert a tokenizer or indentation failure into a fatal E999 diagnostic."""
        line, column, message = _extract_token_error_details(error)
        return LinterDiagnostic(
            file_path=resolve_file_path(path),
            linter_name=self.__class__.__name__,
            rule_id="E999",
            line=line,
            column=column,
            message=message,
            severity="fatal",
        )


def _compile_patterns(
    patterns: tuple[str, ...],
    *,
    case_sensitive: bool,
) -> tuple[re.Pattern[str], ...]:
    """Compile suppression regex patterns and raise STATE-GUARD ValueError on syntax errors."""
    flags = 0 if case_sensitive else re.IGNORECASE
    compiled: list[re.Pattern[str]] = []
    for pattern in patterns:
        try:
            compiled.append(re.compile(pattern, flags))
        except re.error as exc:
            raise ValueError(f"STATE-GUARD: Invalid suppression pattern {pattern!r}: {exc}") from exc
    return tuple(compiled)


def _match_first_pattern(
    comment: str,
    compiled: tuple[re.Pattern[str], ...],
) -> Optional[re.Pattern[str]]:
    """Return the first compiled suppression pattern matching comment, or None."""
    for pattern in compiled:
        if pattern.search(comment) is not None:
            return pattern
    return None


def _extract_token_error_details(
    error: tokenize.TokenError | IndentationError,
) -> tuple[int, int, str]:
    """Extract 1-based line, 0-based column, and message from a token or indentation error."""
    if isinstance(error, IndentationError):
        line = error.lineno if error.lineno is not None else 1
        column = max((error.offset or 1) - 1, 0)
        return line, column, error.msg or str(error)
    message = str(error.args[0]) if error.args else str(error)
    coords = error.args[1] if len(error.args) > 1 and isinstance(error.args[1], tuple) else (1, 0)
    return int(coords[0]), int(coords[1]), message
