"""AST-based built-in meta-gate rule enforcing static tag taxonomy contracts on EBT/RBT."""

from __future__ import annotations

import ast
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Final, List, Optional

from ...linter import LinterDiagnostic
from ...service_core.guards import validate_non_empty_str, validate_str_sequence
from ._ast_helpers import (
    collect_import_aliases,
    extract_call_params,
    is_none_constant,
    iter_calls_in_order,
    literal_string,
    make_node_diagnostic,
    parse_module_or_error,
    resolve_call_target,
    validate_required_str_sequence,
    validate_rule_severity,
)

_TARGET_TAGS_POSITION: Final[dict[str, int]] = {"EBT": 9, "RBT": 3}
_TAGS_KEYS: Final[frozenset[str]] = frozenset({"tags"})


class TagContractRule:
    """Enforce static tag taxonomy contracts on EBT/RBT calls via stdlib AST analysis."""

    def __init__(
        self,
        required_keys: Optional[Sequence[str]] = None,
        allowed_values: Optional[Mapping[str, Sequence[str]]] = None,
        path_to_origin: Optional[Callable[[Path], Optional[str]]] = None,
        *,
        origin_key: str = "origin",
        targets: Sequence[str] = ("EBT", "RBT"),
        severity: str = "error",
    ) -> None:
        self._required_keys = _validate_required_keys(required_keys)
        self._allowed_values = _validate_allowed_values(allowed_values)
        self._path_to_origin = _validate_path_to_origin(path_to_origin)
        self._origin_key = validate_non_empty_str(origin_key, "origin_key")
        self._targets = validate_required_str_sequence(targets, "targets")
        self._targets_set = frozenset(self._targets)
        self._severity = validate_rule_severity(severity)
        if not self._required_keys and not self._allowed_values and self._path_to_origin is None:
            raise ValueError(
                "STATE-GUARD: TagContractRule requires at least one of required_keys, allowed_values, or path_to_origin."
            )

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]:
        """Validate static tag contracts on all matching target calls in source."""
        tree, errors = parse_module_or_error(source, path, self.__class__.__name__)
        if tree is None:
            return errors
        expected_origin = self._resolve_expected_origin(path)
        aliases = collect_import_aliases(tree, self._targets)
        diagnostics: List[LinterDiagnostic] = []
        for call in iter_calls_in_order(tree):
            target_name = resolve_call_target(call, self._targets_set, aliases)
            if target_name is not None:
                diagnostics.extend(self._inspect_call(call, target_name, path, expected_origin))
        return diagnostics

    def _resolve_expected_origin(self, path: Optional[Path]) -> Optional[str]:
        """Evaluate path_to_origin when path is provided and validate its return value."""
        if path is None or self._path_to_origin is None:
            return None
        result: Any = self._path_to_origin(path)
        if result is None:
            return None
        if not isinstance(result, str):
            raise TypeError(f"STATE-GUARD: path_to_origin must return str or None; received {type(result).__name__}.")
        if not result.strip():
            raise ValueError("STATE-GUARD: path_to_origin must not return an empty or blank string.")
        return result

    def _inspect_call(
        self,
        call: ast.Call,
        target_name: str,
        path: Optional[Path],
        expected_origin: Optional[str],
    ) -> List[LinterDiagnostic]:
        """Validate the tags argument of a single EBT/RBT call without cascade spam."""
        effective_required = _effective_required_keys(self._required_keys, self._origin_key, expected_origin)
        pos_idx = _TARGET_TAGS_POSITION.get(target_name)
        pos_map = {pos_idx: "tags"} if pos_idx is not None else {}
        tags_expr = extract_call_params(call, pos_map, _TAGS_KEYS).get("tags")
        if tags_expr is None or is_none_constant(tags_expr):
            return self._handle_missing_tags(call, target_name, path, effective_required)
        entries, structural_error = self._extract_static_tags(call, tags_expr, path)
        if structural_error is not None:
            return [structural_error]
        return self._validate_entries(call, entries, path, effective_required, expected_origin)

    def _handle_missing_tags(
        self,
        call: ast.Call,
        target_name: str,
        path: Optional[Path],
        effective_required: tuple[str, ...],
    ) -> List[LinterDiagnostic]:
        """Emit META-TAG-MISSING when required keys or origin apply to an untagged call."""
        if not effective_required:
            return []
        msg = f"{target_name} call is missing required tags dictionary (expected keys: {', '.join(effective_required)})."
        return [self._diag(call, path, "META-TAG-MISSING", msg, target_name)]

    def _extract_static_tags(
        self,
        call: ast.Call,
        tags_expr: ast.expr,
        path: Optional[Path],
    ) -> tuple[dict[str, ast.expr], Optional[LinterDiagnostic]]:
        """Parse a static string-keyed dict literal or return an invalid-type/dynamic diagnostic."""
        non_dict_type = _static_non_dict_type_name(tags_expr)
        if non_dict_type is not None:
            msg = f"tags must be a static dict literal, received {non_dict_type}."
            return {}, self._diag(call, path, "META-TAG-INVALID-TYPE", msg, non_dict_type)
        if not isinstance(tags_expr, ast.Dict):
            msg = "tags expression must be a static dict literal and cannot be dynamic."
            return {}, self._diag(call, path, "META-TAG-DYNAMIC", msg, "tags")
        entries = _extract_dict_entries(tags_expr)
        if entries is None:
            msg = "tags dict must use only static string keys without ** unpacking."
            return {}, self._diag(call, path, "META-TAG-DYNAMIC", msg, "tags")
        return entries, None

    def _validate_entries(
        self,
        call: ast.Call,
        entries: dict[str, ast.expr],
        path: Optional[Path],
        effective_required: tuple[str, ...],
        expected_origin: Optional[str],
    ) -> List[LinterDiagnostic]:
        """Validate required keys, allowed values, and expected origin on static tag entries."""
        diagnostics: List[LinterDiagnostic] = []
        for key in effective_required:
            if key not in entries:
                diagnostics.append(self._diag(call, path, "META-TAG-MISSING-KEY", f"Missing required tag key {key!r}.", key))
        for key in _ordered_checked_keys(effective_required, self._allowed_values):
            if key in entries:
                diag = self._validate_key_value(call, key, entries[key], path, effective_required, expected_origin)
                if diag is not None:
                    diagnostics.append(diag)
        return diagnostics

    def _validate_key_value(
        self,
        call: ast.Call,
        key: str,
        val_expr: ast.expr,
        path: Optional[Path],
        effective_required: tuple[str, ...],
        expected_origin: Optional[str],
    ) -> Optional[LinterDiagnostic]:
        """Validate one checked tag value for dynamism, blankness, allowed enum, and origin."""
        if not isinstance(val_expr, ast.Constant):
            if isinstance(val_expr, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
                return self._diag(call, path, "META-TAG-INVALID-VALUE", f"Tag {key!r} must be a scalar value.", key)
            return self._diag(call, path, "META-TAG-DYNAMIC", f"Tag {key!r} value must be a static literal.", key)
        return self._validate_constant_value(call, key, val_expr.value, path, effective_required, expected_origin)

    def _validate_constant_value(
        self,
        call: ast.Call,
        key: str,
        value: Any,
        path: Optional[Path],
        effective_required: tuple[str, ...],
        expected_origin: Optional[str],
    ) -> Optional[LinterDiagnostic]:
        """Validate a static constant value against required, allowed_values, and origin contracts."""
        if key in effective_required and (value is None or (isinstance(value, str) and not value.strip())):
            return self._diag(call, path, "META-TAG-INVALID-VALUE", f"Required tag {key!r} must not be empty or None.", key)
        if key in self._allowed_values:
            allowed = self._allowed_values[key]
            if not isinstance(value, str) or value not in allowed:
                return self._diag(call, path, "META-TAG-INVALID-VALUE", f"Tag {key!r} must be one of {allowed}; received {value!r}.", key)
        if expected_origin is not None and key == self._origin_key and (not isinstance(value, str) or value != expected_origin):
            msg = f"Tag {key!r} expected {expected_origin!r} for {path}, received {value!r}."
            return self._diag(call, path, "META-TAG-ORIGIN-MISMATCH", msg, key)
        return None

    def _diag(
        self,
        call: ast.Call,
        path: Optional[Path],
        rule_id: str,
        message: str,
        node_name: str,
    ) -> LinterDiagnostic:
        """Create a TagContractRule diagnostic anchored to call."""
        return make_node_diagnostic(
            path, self.__class__.__name__, call,
            rule_id=rule_id, message=message, severity=self._severity, node_name=node_name,
        )


def _validate_required_keys(value: Any) -> tuple[str, ...]:
    """Validate optional required_keys sequence of non-blank strings preserving order."""
    if value is None:
        return ()
    items = validate_str_sequence(value, "required_keys", allow_none=False)
    if any(not item.strip() for item in items):
        raise ValueError("STATE-GUARD: Entries in required_keys must not be empty or blank.")
    return tuple(dict.fromkeys(items))


def _validate_allowed_values(value: Any) -> dict[str, tuple[str, ...]]:
    """Validate optional allowed_values mapping from non-blank keys to non-empty string sequences."""
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise TypeError(f"STATE-GUARD: allowed_values must be a mapping or None; received {type(value).__name__}.")
    validated: dict[str, tuple[str, ...]] = {}
    for key, choices in value.items():
        clean_key = validate_non_empty_str(key, "allowed_values key")
        validated[clean_key] = validate_required_str_sequence(choices, f"allowed_values[{clean_key!r}]")
    return validated


def _validate_path_to_origin(value: Any) -> Optional[Callable[[Path], Optional[str]]]:
    """Validate that path_to_origin is either None or callable."""
    if value is not None and not callable(value):
        raise TypeError(f"STATE-GUARD: path_to_origin must be callable or None; received {type(value).__name__}.")
    return value


def _effective_required_keys(
    required_keys: tuple[str, ...],
    origin_key: str,
    expected_origin: Optional[str],
) -> tuple[str, ...]:
    """Combine required_keys with origin_key when expected_origin applies without duplicates."""
    if expected_origin is None or origin_key in required_keys:
        return required_keys
    return (*required_keys, origin_key)


def _ordered_checked_keys(
    effective_required: tuple[str, ...],
    allowed_values: Mapping[str, tuple[str, ...]],
) -> tuple[str, ...]:
    """Return unique checked keys in deterministic declaration order."""
    return tuple(dict.fromkeys((*effective_required, *allowed_values.keys())))


def _static_non_dict_type_name(node: ast.expr) -> Optional[str]:
    """Return the Python type name if node is a static non-dict literal, else None."""
    if isinstance(node, ast.List):
        return "list"
    if isinstance(node, ast.Tuple):
        return "tuple"
    if isinstance(node, ast.Set):
        return "set"
    if isinstance(node, ast.Constant):
        return type(node.value).__name__
    return None


def _extract_dict_entries(dict_node: ast.Dict) -> Optional[dict[str, ast.expr]]:
    """Extract static string-keyed entries from dict_node, or None if any key is dynamic."""
    entries: dict[str, ast.expr] = {}
    for key, value in zip(dict_node.keys, dict_node.values):
        key_str = literal_string(key)
        if key_str is None:
            return None
        entries[key_str] = value
    return entries
