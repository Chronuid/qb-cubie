"""AST-based built-in meta-gate rule detecting unjustified EBT cross-product contracts."""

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
    is_explicitly_negative_worldstate,
    iter_calls_in_order,
    literal_string,
    make_node_diagnostic,
    parse_module_or_error,
    resolve_call_target,
    validate_required_str_sequence,
    validate_rule_severity,
)

_EBT_POSITIONAL: Final[dict[int, str]] = {2: "pre", 3: "post", 9: "tags"}
_EBT_KEYS: Final[frozenset[str]] = frozenset({"pre", "post", "tags"})


class NoCrossProductRule:
    """Detect unjustified NxM EBT cross-product contracts via stdlib AST analysis."""

    def __init__(
        self,
        *,
        reason_tag_key: str = "meta:cross-product-reason",
        rule_id: str = "META-EBT-CROSS-PRODUCT",
        severity: str = "error",
        ebt_names: Optional[Sequence[str]] = None,
        worldstate_names: Optional[Sequence[str]] = None,
    ) -> None:
        self._reason_tag_key = validate_non_empty_str(reason_tag_key, "reason_tag_key")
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
        """Inspect all EBT calls in source for unjustified NxM cross-product contracts."""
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
        """Evaluate one EBT call and return a diagnostic when an unjustified NxM matrix is found."""
        params = extract_call_params(call, _EBT_POSITIONAL, _EBT_KEYS)
        pre_n = _count_pre_states(params.get("pre"))
        post_n = _count_positive_post_states(params.get("post"), self._ws_names_set, ws_aliases)
        if pre_n <= 1 or post_n <= 1 or _has_valid_reason(params.get("tags"), self._reason_tag_key):
            return None
        return self._build_diagnostic(call, path, f"{pre_n}x{post_n}")

    def _build_diagnostic(self, call: ast.Call, path: Optional[Path], matrix: str) -> LinterDiagnostic:
        """Create a META-EBT-CROSS-PRODUCT diagnostic with dict-syntax guidance."""
        message = (
            f"Unjustified {matrix} EBT cross-product: add tags={{'{self._reason_tag_key}': '...'}} "
            "or split into separate contracts."
        )
        return make_node_diagnostic(
            path, self.__class__.__name__, call,
            rule_id=self._rule_id, message=message, severity=self._severity, node_name=matrix,
        )


def _count_pre_states(pre_expr: Optional[ast.expr]) -> int:
    """Count statically declared pre-states in an EBT call including dict wrappers."""
    if isinstance(pre_expr, ast.Dict):
        pre_expr = extract_dict_entry(pre_expr, "states")
    if isinstance(pre_expr, (ast.List, ast.Tuple)):
        return len(pre_expr.elts)
    return 1


def _count_positive_post_states(
    post_expr: Optional[ast.expr],
    ws_names: frozenset[str],
    ws_aliases: Mapping[str, str],
) -> int:
    """Count statically declared disjunctive positive post-states (expect != False/None)."""
    if isinstance(post_expr, ast.Dict):
        if literal_string(extract_dict_entry(post_expr, "quantor")) == "all":
            return 1
        post_expr = extract_dict_entry(post_expr, "states")
    if isinstance(post_expr, (ast.List, ast.Tuple)):
        return sum(1 for el in post_expr.elts if not is_explicitly_negative_worldstate(el, ws_names, ws_aliases))
    if post_expr is not None and is_explicitly_negative_worldstate(post_expr, ws_names, ws_aliases):
        return 0
    return 1


def _has_valid_reason(tags_expr: Optional[ast.expr], reason_key: str) -> bool:
    """Return True when tags is a dict with a non-blank string under reason_key."""
    if not isinstance(tags_expr, ast.Dict):
        return False
    reason = literal_string(extract_dict_entry(tags_expr, reason_key))
    return reason is not None and bool(reason.strip())
