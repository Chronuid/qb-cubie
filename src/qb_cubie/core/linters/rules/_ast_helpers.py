"""Shared stdlib AST, diagnostic, and STATE-GUARD helpers for built-in meta-gate rules."""

from __future__ import annotations

import ast
from collections.abc import Mapping, Sequence, Set as AbstractSet
from pathlib import Path
from typing import Any, List, Optional

from ...linter import LinterDiagnostic
from ...protocols import VALID_SEVERITIES
from ...service_core.guards import validate_str_sequence


def validate_rule_severity(value: Any) -> str:
    """Validate that a configured rule severity is a supported string value."""
    if not isinstance(value, str):
        raise TypeError(f"STATE-GUARD: severity must be a str; received {type(value).__name__}.")
    if value not in VALID_SEVERITIES:
        raise ValueError(f"STATE-GUARD: severity must be one of {VALID_SEVERITIES}; received {value!r}.")
    return value


def validate_bool_flag(value: Any, field: str) -> bool:
    """Validate that value is strictly a bool while rejecting ints and other types."""
    if type(value) is not bool:
        raise TypeError(f"STATE-GUARD: {field} must be a bool; received {type(value).__name__}.")
    return value


def validate_required_str_sequence(value: Any, field: str) -> tuple[str, ...]:
    """Validate a non-empty sequence of non-blank strings."""
    items = validate_str_sequence(value, field, allow_none=False)
    if not items:
        raise ValueError(f"STATE-GUARD: {field} must not be empty.")
    if any(not item.strip() for item in items):
        raise ValueError(f"STATE-GUARD: Entries in {field} must not be empty or blank.")
    return items


def resolve_file_path(path: Optional[Path]) -> str:
    """Return the string representation of path or IN_MEMORY when omitted."""
    return str(path) if path is not None else "IN_MEMORY"


def parse_module_or_error(
    source: str,
    path: Optional[Path],
    linter_name: str,
) -> tuple[Optional[ast.Module], List[LinterDiagnostic]]:
    """Parse Python source with stdlib ast or return a fatal E999 diagnostic."""
    try:
        return ast.parse(source), []
    except SyntaxError as exc:
        return None, [make_syntax_error_diagnostic(path, linter_name, exc)]


def make_syntax_error_diagnostic(
    path: Optional[Path],
    linter_name: str,
    error: SyntaxError,
) -> LinterDiagnostic:
    """Convert a Python SyntaxError into a fatal E999 LinterDiagnostic."""
    line = error.lineno if error.lineno is not None else 1
    column = max((error.offset or 1) - 1, 0)
    message = error.msg or str(error)
    return LinterDiagnostic(
        file_path=resolve_file_path(path),
        linter_name=linter_name,
        rule_id="E999",
        line=line,
        column=column,
        message=message,
        severity="fatal",
    )


def make_node_diagnostic(
    path: Optional[Path],
    linter_name: str,
    node: ast.AST,
    *,
    rule_id: str,
    message: str,
    severity: str,
    node_name: str = "",
) -> LinterDiagnostic:
    """Build a LinterDiagnostic anchored to an AST node's coordinates."""
    return LinterDiagnostic(
        file_path=resolve_file_path(path),
        linter_name=linter_name,
        rule_id=rule_id,
        line=getattr(node, "lineno", 1),
        column=getattr(node, "col_offset", 0),
        message=message,
        severity=severity,
        node_type=type(node).__name__,
        node_name=node_name,
    )


def collect_import_aliases(tree: ast.Module, canonical_names: Sequence[str]) -> dict[str, str]:
    """Map ImportFrom alias names to their matching canonical target names."""
    wanted = set(canonical_names)
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name in wanted and alias.asname:
                    aliases[alias.asname] = alias.name
    return aliases


def resolve_call_target(
    node: ast.AST,
    canonical_names: frozenset[str],
    aliases: Mapping[str, str],
) -> Optional[str]:
    """Return the canonical target name if node calls a tracked symbol or alias."""
    if not isinstance(node, ast.Call):
        return None
    if isinstance(node.func, ast.Name):
        if node.func.id in canonical_names:
            return node.func.id
        return aliases.get(node.func.id)
    if isinstance(node.func, ast.Attribute) and node.func.attr in canonical_names:
        return node.func.attr
    return None


def iter_calls_in_order(tree: ast.Module) -> List[ast.Call]:
    """Return all AST Call nodes sorted deterministically by source coordinates."""
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return sorted(calls, key=lambda call: (call.lineno, call.col_offset))


def literal_string(node: Optional[ast.AST]) -> Optional[str]:
    """Return the Python str value of a static string constant node, or None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def is_none_constant(node: Optional[ast.AST]) -> bool:
    """Return True when node is the static None literal."""
    return isinstance(node, ast.Constant) and node.value is None


def is_bool_constant(node: Optional[ast.AST], expected: bool) -> bool:
    """Return True when node is strictly the static bool literal expected."""
    return isinstance(node, ast.Constant) and node.value is expected


def extract_dict_entry(dict_node: ast.Dict, target_key: str) -> Optional[ast.expr]:
    """Return the value expression for target_key in a dict literal, or None."""
    found: Optional[ast.expr] = None
    for key, value in zip(dict_node.keys, dict_node.values):
        if key is not None and literal_string(key) == target_key:
            found = value
    return found


def extract_call_params(
    call: ast.Call,
    positional_map: Mapping[int, str],
    tracked_keys: AbstractSet[str],
) -> dict[str, ast.expr]:
    """Extract tracked call parameters from positional, keyword, and literal **kwargs."""
    params: dict[str, ast.expr] = {}
    _collect_positional_params(call.args, positional_map, params)
    _collect_keyword_params(call.keywords, tracked_keys, params)
    return params


def _collect_positional_params(
    args: Sequence[ast.expr],
    positional_map: Mapping[int, str],
    params: dict[str, ast.expr],
) -> None:
    """Populate params from positional arguments up to the first starred argument."""
    for idx, arg in enumerate(args):
        if isinstance(arg, ast.Starred):
            break
        if idx in positional_map:
            params[positional_map[idx]] = arg


def _collect_keyword_params(
    keywords: Sequence[ast.keyword],
    tracked_keys: AbstractSet[str],
    params: dict[str, ast.expr],
) -> None:
    """Populate params from explicit keywords and literal **kwargs dictionaries."""
    for kw in keywords:
        if kw.arg is not None:
            if kw.arg in tracked_keys:
                params[kw.arg] = kw.value
        elif isinstance(kw.value, ast.Dict):
            _merge_dict_kwargs(kw.value, tracked_keys, params)


def _merge_dict_kwargs(
    dict_node: ast.Dict,
    tracked_keys: AbstractSet[str],
    params: dict[str, ast.expr],
) -> None:
    """Extract tracked string-keyed entries from a literal **kwargs dictionary."""
    for key, value in zip(dict_node.keys, dict_node.values):
        key_str = literal_string(key)
        if key_str is not None and key_str in tracked_keys:
            params[key_str] = value


def is_explicitly_negative_worldstate(
    expr: ast.expr,
    ws_names: frozenset[str],
    ws_aliases: Mapping[str, str],
) -> bool:
    """Return True when expr is a WorldState call with static expect=False or None."""
    if resolve_call_target(expr, ws_names, ws_aliases) is None or not isinstance(expr, ast.Call):
        return False
    params = extract_call_params(expr, {5: "expect"}, frozenset({"expect"}))
    expect_expr = params.get("expect")
    return is_bool_constant(expect_expr, False) or is_none_constant(expect_expr)
