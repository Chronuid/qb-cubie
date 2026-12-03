"""AST-based built-in meta-gate rule detecting lonely negative EBT contracts."""

from __future__ import annotations

import ast
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final, List, Optional

from ...linter import LinterDiagnostic
from ...service_core.guards import validate_non_empty_str
from ._ast_helpers import (
    collect_import_aliases,
    extract_call_params,
    extract_dict_entry,
    is_bool_constant,
    is_explicitly_negative_worldstate,
    is_none_constant,
    iter_calls_in_order,
    literal_string,
    make_node_diagnostic,
    parse_module_or_error,
    resolve_call_target,
    validate_bool_flag,
    validate_required_str_sequence,
    validate_rule_severity,
)

_EBT_POSITIONAL: Final[dict[int, str]] = {2: "pre", 3: "post", 4: "expect", 9: "tags"}
_EBT_KEYS: Final[frozenset[str]] = frozenset({"pre", "post", "expect", "tags"})


class NoLonelyNegationRule:
    """Detect EBT post-state contracts containing only negative WorldStates (0pos/Kneg)."""

    def __init__(
        self,
        *,
        exempt_tag: str = "meta:negative-invariant",
        flag_ebt_expect_false: bool = False,
        rule_id: str = "META-EBT-LONELY-NEGATION",
        severity: str = "error",
        ebt_names: Optional[Sequence[str]] = None,
        worldstate_names: Optional[Sequence[str]] = None,
    ) -> None:
        self._exempt_tag = validate_non_empty_str(exempt_tag, "exempt_tag")
        self._flag_ebt_expect_false = validate_bool_flag(flag_ebt_expect_false, "flag_ebt_expect_false")
        self._rule_id = validate_non_empty_str(rule_id, "rule_id")
        self._severity = validate_rule_severity(severity)
        self._ebt_names = ("EBT",) if ebt_names is None else validate_required_str_sequence(ebt_names, "ebt_names")
        self._ws_names = (
            ("WorldState",)
            if worldstate_names is None
            else validate_required_str_sequence(worldstate_names, "worldstate_names")
        )
        self._ebt_names_set = frozenset(self._ebt_names)
        self._ws_names_set = frozenset(self._ws_names)

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]:
        """Inspect all EBT calls in source for lonely negative contracts without opt-in tags."""
        tree, errors = parse_module_or_error(source, path, self.__class__.__name__)
        if tree is None:
            return errors
        ebt_aliases = collect_import_aliases(tree, self._ebt_names)
        ws_aliases = collect_import_aliases(tree, self._ws_names)
        diagnostics: List[LinterDiagnostic] = []
        for call in iter_calls_in_order(tree):
            if resolve_call_target(call, self._ebt_names_set, ebt_aliases) is not None:
                diag = self._inspect_call(call, path, ws_aliases)
                if diag is not None:
                    diagnostics.append(diag)
        return diagnostics

    def _inspect_call(
        self,
        call: ast.Call,
        path: Optional[Path],
        ws_aliases: Mapping[str, str],
    ) -> Optional[LinterDiagnostic]:
        """Evaluate one EBT call for 0pos/Kneg post-states or opt-in expect=False."""
        params = extract_call_params(call, _EBT_POSITIONAL, _EBT_KEYS)
        if _has_exempt_tag(params.get("tags"), self._exempt_tag):
            return None
        post_states = _extract_post_worldstates(params.get("post"), self._ws_names_set, ws_aliases)
        if post_states and all(is_explicitly_negative_worldstate(s, self._ws_names_set, ws_aliases) for s in post_states):
            return self._build_post_diagnostic(call, path, len(post_states))
        if self._flag_ebt_expect_false and is_bool_constant(params.get("expect"), False):
            return self._build_expect_false_diagnostic(call, path)
        return None

    def _build_post_diagnostic(self, call: ast.Call, path: Optional[Path], count: int) -> LinterDiagnostic:
        """Create a diagnostic for a 0pos/Kneg post-state contract."""
        message = (
            f"Lonely negation ({count}x negative post WorldState without positive goal): "
            f"add a positive WorldState(...) or opt in via tags={{'{self._exempt_tag}': True}}."
        )
        return make_node_diagnostic(
            path, self.__class__.__name__, call,
            rule_id=self._rule_id, message=message, severity=self._severity, node_name=f"0pos/{count}neg",
        )

    def _build_expect_false_diagnostic(self, call: ast.Call, path: Optional[Path]) -> LinterDiagnostic:
        """Create a diagnostic for an untagged EBT(..., expect=False) contract."""
        message = (
            "Lonely negation (EBT expect=False without exemption tag): "
            f"opt in via tags={{'{self._exempt_tag}': '...'}}."
        )
        return make_node_diagnostic(
            path, self.__class__.__name__, call,
            rule_id=self._rule_id, message=message, severity=self._severity, node_name="ebt-expect-false",
        )


def _extract_post_worldstates(
    post_expr: Optional[ast.expr],
    ws_names: frozenset[str],
    ws_aliases: Mapping[str, str],
) -> Optional[List[ast.expr]]:
    """Return all statically declared WorldState calls in post, or None if unknown."""
    if post_expr is None or is_none_constant(post_expr):
        return None
    if isinstance(post_expr, ast.Dict):
        post_expr = extract_dict_entry(post_expr, "states")
        if post_expr is None:
            return None
    if resolve_call_target(post_expr, ws_names, ws_aliases) is not None:
        return [post_expr]
    if isinstance(post_expr, (ast.List, ast.Tuple)):
        return _extract_sequence_worldstates(post_expr.elts, ws_names, ws_aliases)
    return None


def _extract_sequence_worldstates(
    elements: Sequence[ast.expr],
    ws_names: frozenset[str],
    ws_aliases: Mapping[str, str],
) -> Optional[List[ast.expr]]:
    """Return elements when every entry is a static WorldState call, else None."""
    if not elements:
        return None
    states: List[ast.expr] = []
    for elem in elements:
        if isinstance(elem, ast.Starred) or resolve_call_target(elem, ws_names, ws_aliases) is None:
            return None
        states.append(elem)
    return states


def _has_exempt_tag(tags_expr: Optional[ast.expr], exempt_tag: str) -> bool:
    """Return True when tags carries a valid RUN-1 list, tuple, or dict exemption."""
    if isinstance(tags_expr, (ast.List, ast.Tuple)):
        return any(not isinstance(el, ast.Starred) and literal_string(el) == exempt_tag for el in tags_expr.elts)
    if isinstance(tags_expr, ast.Dict):
        val = extract_dict_entry(tags_expr, exempt_tag)
        if val is None:
            return False
        if is_bool_constant(val, True):
            return True
        text = literal_string(val)
        return text is not None and bool(text.strip())
    return False
