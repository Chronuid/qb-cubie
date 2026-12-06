"""Central symbol-scoped lint waivers with exact AST resolution and stale-waiver diagnostics."""

from __future__ import annotations

import ast
import dataclasses
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final

from ..linter import LinterDiagnostic
from ..service_core.guards import validate_non_empty_str

IN_MEMORY_PATH: Final[str] = "IN_MEMORY"
STALE_WAIVER_RULE_ID: Final[str] = "CUBIE-WAIVER-STALE"
_IN_MEMORY_ALIASES: Final[frozenset[str]] = frozenset(
    {"-", "<string>", "mock_module", IN_MEMORY_PATH}
)
_GLOB_CHARS: Final[frozenset[str]] = frozenset("*?[]")
_SCOPE_NODES: Final = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_UNPARSEABLE: Final[object] = object()

__all__ = [
    "IN_MEMORY_PATH",
    "STALE_WAIVER_RULE_ID",
    "LintWaiver",
    "apply_waivers",
    "resolve_enclosing_symbol",
    "validate_waiver_base_dir",
    "validate_waivers",
]


def _normalize_waiver_path(value: Any) -> str:
    """Validate and normalize a LintWaiver path to POSIX format without globs."""
    if isinstance(value, Path):
        text = value.as_posix()
    elif isinstance(value, str):
        text = value
    else:
        raise TypeError(f"STATE-GUARD: path must be str or Path; got {type(value).__name__}.")
    if not text.strip():
        raise ValueError("STATE-GUARD: path must not be empty or blank.")
    normalized = text.replace("\\", "/")
    if any(ch in _GLOB_CHARS for ch in normalized):
        raise ValueError(f"STATE-GUARD: path must not contain glob wildcards: {value!r}.")
    if normalized.endswith("/"):
        raise ValueError(f"STATE-GUARD: path must refer to a file, not a directory: {value!r}.")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    if not normalized or normalized == "." or normalized.endswith("/."):
        raise ValueError(f"STATE-GUARD: path must refer to a concrete file: {value!r}.")
    return normalized


def _validate_symbol(value: Any) -> str | None:
    """Validate an optional dot-separated qualified Python symbol name."""
    if value is None:
        return None
    text = validate_non_empty_str(value, "symbol")
    if not all(part.isidentifier() for part in text.split(".")):
        raise ValueError(f"STATE-GUARD: symbol must be a dotted Python identifier: {value!r}.")
    return text


def _validate_tool(value: Any) -> str | None:
    """Validate an optional non-empty linter tool name."""
    if value is None:
        return None
    return validate_non_empty_str(value, "tool")


@dataclasses.dataclass(frozen=True)
class LintWaiver:
    """Declarative symbol- or module-scoped waiver for a specific linter diagnostic."""

    path: str
    rule_id: str
    reason: str
    symbol: str | None = None
    tool: str | None = None

    def __post_init__(self) -> None:
        """Validate and normalize all waiver fields at construction time."""
        object.__setattr__(self, "path", _normalize_waiver_path(self.path))
        validate_non_empty_str(self.rule_id, "rule_id")
        validate_non_empty_str(self.reason, "reason")
        _validate_symbol(self.symbol)
        _validate_tool(self.tool)


def validate_waiver_base_dir(value: Any) -> Path | None:
    """Validate an optional base directory used to resolve relative LintWaiver paths."""
    if value is None:
        return None
    if isinstance(value, Path):
        return value
    if isinstance(value, str):
        return Path(validate_non_empty_str(value, "waiver_base_dir"))
    raise TypeError(
        f"STATE-GUARD: waiver_base_dir must be str, Path, or None; got {type(value).__name__}."
    )


def _canonicalize_waiver_path(waiver_path: str, base_dir: Path) -> str:
    """Resolve a normalized waiver path against base_dir or preserve IN_MEMORY."""
    if waiver_path == IN_MEMORY_PATH:
        return IN_MEMORY_PATH
    candidate = Path(waiver_path)
    resolved = candidate.resolve() if candidate.is_absolute() else (base_dir / candidate).resolve()
    return os.path.normcase(str(resolved))


def _waiver_dedup_key(
    waiver: LintWaiver, base_dir: Path
) -> tuple[str, str, str | None, str | None]:
    """Build the canonical uniqueness key for duplicate LintWaiver detection."""
    tool_key = waiver.tool.casefold() if waiver.tool is not None else None
    canon = _canonicalize_waiver_path(waiver.path, base_dir)
    return (canon, waiver.rule_id, waiver.symbol, tool_key)


def _require_waiver(item: Any) -> LintWaiver:
    """Validate that a waiver sequence entry is an instance of LintWaiver."""
    if not isinstance(item, LintWaiver):
        raise TypeError(
            f"STATE-GUARD: Each waiver must be a LintWaiver; got {type(item).__name__}."
        )
    return item


def validate_waivers(waivers: Any, base_dir: Path | None = None) -> tuple[LintWaiver, ...]:
    """Validate a sequence of LintWaiver instances and reject duplicate canonical keys."""
    if waivers is None:
        return ()
    if isinstance(waivers, (str, bytes)) or not isinstance(waivers, Sequence):
        raise TypeError(
            f"STATE-GUARD: waivers must be a sequence of LintWaiver; got {type(waivers).__name__}."
        )
    effective_base = base_dir if base_dir is not None else Path.cwd()
    seen: set[tuple[str, str, str | None, str | None]] = set()
    validated: list[LintWaiver] = []
    for raw in waivers:
        item = _require_waiver(raw)
        key = _waiver_dedup_key(item, effective_base)
        if key in seen:
            raise ValueError(
                f"STATE-GUARD: Duplicate LintWaiver for {item.path!r} ({item.rule_id})."
            )
        seen.add(key)
        validated.append(item)
    return tuple(validated)


def _collect_symbol_spans(
    node: ast.AST, prefix: tuple[str, ...], spans: list[tuple[int, int, str]]
) -> None:
    """Collect (start_line, end_line, qualified_name) spans in preorder for scope definitions."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, _SCOPE_NODES):
            chain = (*prefix, child.name)
            start = min([child.lineno, *(dec.lineno for dec in child.decorator_list)])
            end = child.end_lineno if child.end_lineno is not None else child.lineno
            spans.append((start, end, ".".join(chain)))
            _collect_symbol_spans(child, chain, spans)
        else:
            _collect_symbol_spans(child, prefix, spans)


def _parse_symbol_spans(source: str) -> list[tuple[int, int, str]] | None:
    """Parse source into symbol spans, returning None on syntax errors (fail-closed)."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    spans: list[tuple[int, int, str]] = []
    _collect_symbol_spans(tree, (), spans)
    return spans


def _lookup_symbol(spans: Sequence[tuple[int, int, str]], line: int) -> str | None:
    """Return the deepest enclosing qualified symbol covering line, or None for module level."""
    for start, end, name in reversed(spans):
        if start <= line <= end:
            return name
    return None


def resolve_enclosing_symbol(source: str, line: int) -> str | None | object:
    """Resolve the exact enclosing qualified AST symbol for a 1-based line or _UNPARSEABLE."""
    spans = _parse_symbol_spans(source)
    if spans is None:
        return _UNPARSEABLE
    return _lookup_symbol(spans, line)


def _resolve_diagnostic_path(file_path: str, base_dir: Path) -> tuple[str, Path | None]:
    """Canonicalize a diagnostic file path and return its key plus readable Path if any."""
    if file_path in _IN_MEMORY_ALIASES:
        return IN_MEMORY_PATH, None
    raw = Path(file_path.replace("\\", "/"))
    if raw.is_absolute():
        resolved = raw.resolve()
        return os.path.normcase(str(resolved)), resolved
    base_candidate = base_dir / raw
    if base_candidate.is_file():
        resolved = base_candidate.resolve()
    elif (Path.cwd() / raw).is_file():
        resolved = (Path.cwd() / raw).resolve()
    else:
        resolved = base_candidate.resolve()
    return os.path.normcase(str(resolved)), resolved


def _read_diagnostic_source(
    canon_key: str, source_path: Path | None, target: str | Path
) -> str | None:
    """Read Python source text for an in-memory target or filesystem path (fail-closed)."""
    if canon_key == IN_MEMORY_PATH:
        return target if isinstance(target, str) else None
    if source_path is None or not source_path.is_file():
        return None
    try:
        return source_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _load_spans_for_key(
    canon_key: str,
    source_path: Path | None,
    target: str | Path,
    cache: dict[str, list[tuple[int, int, str]] | None],
) -> list[tuple[int, int, str]] | None:
    """Load and cache AST symbol spans for a canonical diagnostic file key."""
    if canon_key in cache:
        return cache[canon_key]
    source = _read_diagnostic_source(canon_key, source_path, target)
    spans = None if source is None else _parse_symbol_spans(source)
    cache[canon_key] = spans
    return spans


def _index_waivers(
    waivers: Sequence[LintWaiver],
    base_dir: Path,
) -> dict[tuple[str, str], list[tuple[int, LintWaiver]]]:
    """Group waivers by (canonical_path, rule_id) for fast diagnostic lookup."""
    index: dict[tuple[str, str], list[tuple[int, LintWaiver]]] = {}
    for idx, waiver in enumerate(waivers):
        key = (_canonicalize_waiver_path(waiver.path, base_dir), waiver.rule_id)
        index.setdefault(key, []).append((idx, waiver))
    return index


def _matches_tool(waiver: LintWaiver, linter_name: str) -> bool:
    """Return True when waiver applies to linter_name (case-insensitive or wildcard None)."""
    return waiver.tool is None or waiver.tool.casefold() == linter_name.casefold()


def _build_stale_diagnostic(waiver: LintWaiver) -> LinterDiagnostic:
    """Build the deterministic CUBIE-WAIVER-STALE error diagnostic for an unused waiver."""
    symbol_label = waiver.symbol or "<module>"
    return LinterDiagnostic(
        file_path=waiver.path,
        linter_name="AstLinter",
        rule_id=STALE_WAIVER_RULE_ID,
        line=1,
        column=0,
        message=(
            f"Stale LintWaiver matched no diagnostic: rule_id={waiver.rule_id!r}, "
            f"symbol={symbol_label!r} (reason: {waiver.reason})"
        ),
        severity="error",
        node_type="WAIVER",
        node_name=symbol_label,
    )


def _match_diagnostic(
    diag: LinterDiagnostic,
    waiver_index: dict[tuple[str, str], list[tuple[int, LintWaiver]]],
    base_dir: Path,
    target: str | Path,
    span_cache: dict[str, list[tuple[int, int, str]] | None],
) -> list[int]:
    """Return indices of all waivers matching diag, or an empty list if none match."""
    canon_key, source_path = _resolve_diagnostic_path(diag.file_path, base_dir)
    candidates = [
        (idx, w)
        for idx, w in waiver_index.get((canon_key, diag.rule_id), ())
        if _matches_tool(w, diag.linter_name)
    ]
    if not candidates:
        return []
    spans = _load_spans_for_key(canon_key, source_path, target, span_cache)
    if spans is None:
        return []
    resolved_symbol = _lookup_symbol(spans, diag.line)
    return [idx for idx, w in candidates if w.symbol == resolved_symbol]


def apply_waivers(
    diagnostics: Sequence[LinterDiagnostic],
    waivers: Sequence[LintWaiver],
    *,
    target: str | Path,
    check_stale_waivers: bool = True,
    waiver_base_dir: Path | None = None,
) -> list[LinterDiagnostic]:
    """Filter matching diagnostics and append stale-waiver errors when enabled."""
    if not waivers:
        return list(diagnostics)
    base_dir = waiver_base_dir if waiver_base_dir is not None else Path.cwd()
    waiver_index = _index_waivers(waivers, base_dir)
    span_cache: dict[str, list[tuple[int, int, str]] | None] = {}
    matched_indices: set[int] = set()
    remaining: list[LinterDiagnostic] = []
    for diag in diagnostics:
        hits = _match_diagnostic(diag, waiver_index, base_dir, target, span_cache)
        if hits:
            matched_indices.update(hits)
        else:
            remaining.append(diag)
    if check_stale_waivers:
        remaining.extend(
            _build_stale_diagnostic(waiver)
            for idx, waiver in enumerate(waivers)
            if idx not in matched_indices
        )
    return remaining
