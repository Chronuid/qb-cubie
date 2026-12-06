from __future__ import annotations
from collections.abc import Sequence
import dataclasses
import importlib
import importlib.util
import os
from pathlib import Path
import shutil
import sys
from typing import TYPE_CHECKING, Any, Final, List, Optional, Protocol, Union, runtime_checkable

from .service_core.guards import validate_non_empty_str, validate_str_sequence
from .service_core.workspace import crawl_files, normalize_excludes

if TYPE_CHECKING:
    from .linters.waivers import LintWaiver as LintWaiver
    from .linters.waivers import STALE_WAIVER_RULE_ID as STALE_WAIVER_RULE_ID

_CST_AVAILABLE = True
try:
    import libcst as cst
    from libcst.metadata import PositionProvider

    from libcst import CSTVisitor as _CstVisitorBase
except ImportError:
    _CST_AVAILABLE = False
    if not TYPE_CHECKING:
        cst = None
        PositionProvider = None
        _CstVisitorBase = object


def _ensure_installed(tool_name: str, env_var: str, *, in_linters_extra: bool = True) -> list[str]:
    """Resolve the requested tool or explain how to install it."""
    env_path = os.getenv(env_var)
    if env_path:
        return [env_path]
    tool_path = shutil.which(tool_name)
    if tool_path:
        return [tool_path]
    if importlib.util.find_spec(tool_name):
        return [sys.executable, "-m", tool_name]
    raise RuntimeError(_installation_hint(tool_name, env_var, in_linters_extra=in_linters_extra))


def _installation_hint(tool_name: str, env_var: str, *, in_linters_extra: bool = True) -> str:
    """Build an actionable installation hint for a missing external linter."""
    lines = [f"Linter check failed: '{tool_name}' was not found in the environment."]
    if in_linters_extra:
        lines.append("-> Install the optional tools with: python -m pip install 'qb-cubie[linters]'")
    lines.append(f"-> Tip: Run 'uv add {tool_name}' (for the project) or 'uv pip install {tool_name}' (temporarily).")
    lines.append(f"-> Alternatively, you can set the path via the environment variable {env_var}.")
    return "\n".join(lines)


def _validate_bool(value: Any, field: str) -> bool:
    """Validate that value is strictly a bool and reject ints or other types."""
    if type(value) is not bool:
        raise TypeError(f"STATE-GUARD: {field} must be a bool; received {type(value).__name__}.")
    return value


def _validate_non_empty_str_sequence(value: Any, field: str) -> tuple[str, ...]:
    """Validate an optional sequence of non-blank strings."""
    items = validate_str_sequence(value, field, allow_none=True)
    if any(not item.strip() for item in items):
        raise ValueError(f"STATE-GUARD: Entries in {field} must not be empty or blank.")
    return items


def _validate_executable(value: Any) -> Optional[tuple[str, ...]]:
    """Validate an optional executable string or non-empty sequence of non-blank tokens."""
    if value is None:
        return None
    if isinstance(value, str):
        return (validate_non_empty_str(value, "executable"),)
    items = _validate_non_empty_str_sequence(value, "executable")
    if not items:
        raise ValueError("STATE-GUARD: executable must not be empty.")
    return items


def _validate_check_target(target: Any) -> Union[str, Path]:
    """Validate that a linter check target is either a source string or a Path."""
    if isinstance(target, (str, Path)):
        return target
    raise TypeError(f"STATE-GUARD: target must be a str or Path; received {type(target).__name__}.")


def _validate_source_rules(rules: Any) -> List[SourceRule]:
    """Validate that rules is a sequence of SourceRule protocol instances."""
    if isinstance(rules, (str, bytes)) or not isinstance(rules, Sequence):
        raise TypeError(f"STATE-GUARD: rules must be a sequence of SourceRule; received {type(rules).__name__}.")
    validated: List[SourceRule] = []
    for item in rules:
        if not isinstance(item, SourceRule):
            raise TypeError(f"STATE-GUARD: Each rule must implement SourceRule; received {type(item).__name__}.")
        validated.append(item)
    return validated


def _collect_linters(linters: tuple[Union[Linter, List[Linter], type], ...]) -> List[Linter]:
    """Flatten linter instances, lists, and classes into an ordered backend list."""
    collected: List[Linter] = []
    for item in linters:
        if isinstance(item, type):
            collected.append(item())
        elif isinstance(item, list):
            collected.extend(item)
        else:
            collected.append(item)
    return collected


# ========== LINTER ====================================================================================================


@dataclasses.dataclass
class LinterDiagnostic:
    file_path: str
    linter_name: str
    rule_id: str
    line: int
    column: int
    message: str
    severity: str
    node_type: str = ""
    node_name: str = ""
    suggestions: List[str] | str | None = None


class Linter(Protocol):
    """Defines the uniform execution contract for static code analysis tools."""

    @property
    def name(self) -> str:
        """Provides the display name of the integrated linter."""
        ...

    def register_excludes(self, excludes: list[str]) -> None:
        """Merges new directory patterns into the internal exclusion registry."""
        ...

    def check(self, target: Union[str, Path]) -> list[LinterDiagnostic]:
        """Executes the analysis on the given target and returns structured diagnostics."""
        ...


DEFAULT_EXCLUDES: Final = [".venv", "__pycache__", ".git"]


# ========== SOURCE-RULE & SOURCE-LINTER ===============================================================================


@runtime_checkable
class SourceRule(Protocol):
    """Defines a dependency-free Python source rule returning structured diagnostics."""

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]:
        """Analyze Python source text with optional file path and return diagnostics."""
        ...


class SourceLinter:
    """Implements the Linter protocol for dependency-free SourceRule validation."""

    def __init__(
        self,
        rules: Sequence[SourceRule],
        excludes: Optional[Sequence[str]] = None,
        *,
        keep_default_excludes: bool = True,
    ) -> None:
        self.rules: List[SourceRule] = _validate_source_rules(rules)
        keep_defaults = _validate_bool(keep_default_excludes, "keep_default_excludes")
        base: Sequence[str] = DEFAULT_EXCLUDES if keep_defaults else ()
        self._excludes = set(normalize_excludes(excludes, base=base))

    @property
    def name(self) -> str:
        """Return the display name of the source linter."""
        return "Source-Linter"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Merge new exclusion patterns into the internal exclusion registry."""
        self._excludes.update(validate_str_sequence(excludes, "excludes", allow_none=False))

    def check(self, target: Union[str, Path]) -> List[LinterDiagnostic]:
        """Execute source rules on a string, file, or recursively on a directory."""
        validated = _validate_check_target(target)
        if isinstance(validated, str):
            return self._analyze_source(validated, None)
        return self._check_path(validated)

    def _check_path(self, target: Path) -> List[LinterDiagnostic]:
        """Validate a Path target and run source rules on a file or directory."""
        if not target.exists():
            raise FileNotFoundError(f"STATE-GUARD: Target path does not exist: {target}")
        if target.is_file():
            return self._analyze_source(target.read_text(encoding="utf-8"), target)
        if target.is_dir():
            return self._check_directory(target)
        raise ValueError(f"STATE-GUARD: Target path is neither a file nor a directory: {target}")

    def _check_directory(self, root: Path) -> List[LinterDiagnostic]:
        """Run source rules across all non-excluded Python files in a directory."""
        diagnostics: List[LinterDiagnostic] = []
        for file_path in crawl_files(root, pattern="*.py", excludes=self._excludes):
            source = file_path.read_text(encoding="utf-8")
            diagnostics.extend(self._analyze_source(source, file_path))
        return diagnostics

    def _analyze_source(self, source_code: str, path: Optional[Path]) -> List[LinterDiagnostic]:
        """Run all registered source rules against source text and optional file path."""
        diagnostics: List[LinterDiagnostic] = []
        for rule in self.rules:
            diagnostics.extend(rule.analyze(source_code, path))
        return diagnostics


# ========== ABSTRACT-SYNTAX-TREE ======================================================================================


class AstLinter:
    """Orchestrates multiple linter backends and aggregates their diagnostic results."""

    def __init__(
        self,
        *linters: Union[Linter, List[Linter], type],
        excludes: Optional[Sequence[str]] = None,
        keep_default_excludes: bool = True,
        waivers: Optional[Sequence[LintWaiver]] = None,
        check_stale_waivers: bool = True,
        waiver_base_dir: Optional[Union[str, Path]] = None,
    ) -> None:
        self.linters: List[Linter] = _collect_linters(linters)
        self._keep_default_excludes = _validate_bool(keep_default_excludes, "keep_default_excludes")
        self._check_stale_waivers = _validate_bool(check_stale_waivers, "check_stale_waivers")
        waivers_mod = _waivers_module() if (waivers is not None or waiver_base_dir is not None) else None
        self._waiver_base_dir: Optional[Path] = (
            waivers_mod.validate_waiver_base_dir(waiver_base_dir) if waivers_mod is not None else None
        )
        self._waivers: tuple[LintWaiver, ...] = (
            waivers_mod.validate_waivers(waivers, self._waiver_base_dir) if waivers_mod is not None else ()
        )
        validated = list(validate_str_sequence(excludes, "excludes", allow_none=True))
        if validated:
            self.register_excludes(validated)

    @property
    def name(self) -> str:
        """Provides the display name of the orchestrated linter bundle."""
        names = "+".join(linter.name for linter in self.linters)
        return f"AST-Linter({names})" if names else "AST-Linter"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Propagates exclusion patterns to all orchestrated linters."""
        validated = list(validate_str_sequence(excludes, "excludes", allow_none=False))
        for linter in self.linters:
            linter.register_excludes(validated)

    def check(self, target: Optional[Union[str, Path]] = None) -> List[LinterDiagnostic]:
        """Runs all registered linters against the resolved target and merges diagnostics."""
        resolved_target = self._resolve_target(target)
        self._propagate_excludes()
        all_diagnostics: List[LinterDiagnostic] = []
        for linter in self.linters:
            all_diagnostics.extend(linter.check(resolved_target))
        if not self._waivers:
            return all_diagnostics
        return _waivers_module().apply_waivers(
            all_diagnostics,
            self._waivers,
            target=resolved_target,
            check_stale_waivers=self._check_stale_waivers,
            waiver_base_dir=self._waiver_base_dir,
        )

    def _propagate_excludes(self) -> None:
        """Injects default exclusions into all linters when keep_default_excludes is enabled."""
        if self._keep_default_excludes:
            for linter in self.linters:
                linter.register_excludes(list(DEFAULT_EXCLUDES))

    @staticmethod
    def _resolve_target(target: Optional[Union[str, Path]]) -> Union[str, Path]:
        """Resolves the given target or falls back to the current working directory."""
        if target is not None:
            return target
        return Path.cwd()


# ========== CONCRETE-SYNTAX-TREE ======================================================================================

# ---------- CST-RULE --------------------------------------------------------------------------------------------------


class CstRule(_CstVisitorBase):
    METADATA_DEPENDENCIES = (PositionProvider,) if _CST_AVAILABLE else ()

    def __init__(self):
        if not _CST_AVAILABLE:
            raise RuntimeError(
                "libcst is required to use CstRule. Install it with: python -m pip install 'qb-cubie[linters]'"
            )
        super().__init__()
        self.diagnostics: List["LinterDiagnostic"] = []
        self._module: cst.Module | None = None
        self._current_file_path: str = "IN_MEMORY"

    def reset(self, file_path: str, module: cst.Module) -> None:
        """Resets the diagnostic state and sets the context for a new file visit."""
        self.diagnostics = []
        self._current_file_path = file_path
        self._module = module

    def add_diagnostic(
        self, node: cst.CSTNode, rule_id: str, message: str,
        severity: str = "error", node_name: str = "",
        replacement_node: Union[cst.CSTNode, List[cst.CSTNode], None] = None,
    ) -> None:
        """Record a diagnostic with coordinates and optional replacement code."""
        pos = self.get_metadata(PositionProvider, node).start
        suggestions = self.route_suggestions(self._module, replacement_node)
        diagnostic = LinterDiagnostic(
            file_path=self._current_file_path, linter_name=self.__class__.__name__,
            rule_id=rule_id, line=pos.line, column=pos.column,
            message=message, severity=severity, node_type=type(node).__name__,
            node_name=node_name, suggestions=suggestions,
        )
        self.diagnostics.append(diagnostic)

    @staticmethod
    def route_suggestions(
        module: cst.Module | None, replacement: cst.CSTNode | list[cst.CSTNode] | None
    ) -> None | list[str] | str:
        suggest: None | list[str] | str = None
        if replacement is not None and module is not None:
            if isinstance(replacement, list):
                suggest = [module.code_for_node(n) for n in replacement]
            else:
                suggest = module.code_for_node(replacement)
        return suggest


# ---------- CST-LINTER ------------------------------------------------------------------------------------------------


class CstLinter:
    """Implements the Linter protocol to execute CST-based Python validation."""

    def __init__(
        self,
        rules: Sequence[Union[CstRule, SourceRule]],
        excludes: Optional[Sequence[str]] = None,
        *,
        keep_default_excludes: bool = True,
    ) -> None:
        if not _CST_AVAILABLE:
            raise RuntimeError(
                "libcst is required to use CstLinter. Install it with: python -m pip install 'qb-cubie[linters]'"
            )
        keep_defaults = _validate_bool(keep_default_excludes, "keep_default_excludes")
        base: Sequence[str] = DEFAULT_EXCLUDES if keep_defaults else ()
        self.rules: List[Union[CstRule, SourceRule]] = list(rules)
        self._excludes = set(normalize_excludes(excludes, base=base))

    @property
    def name(self) -> str:
        """Provides the display name of the integrated linter."""
        return "CST-Linter"

    def register_excludes(self, excludes: Sequence[str]) -> None:
        """Merges new directory patterns into the internal exclusion registry."""
        self._excludes.update(validate_str_sequence(excludes, "excludes", allow_none=False))

    def check(self, target: Union[str, Path]) -> List[LinterDiagnostic]:
        """Executes CST rules on a file, in-memory string, or recursively on a directory."""
        if isinstance(target, str):
            return self._analyze_source(target, "IN_MEMORY")
        return self._check_path(target)

    def _check_path(self, target: Path) -> List[LinterDiagnostic]:
        """Validates a Path target and runs CST rules on a file or directory."""
        if not target.exists():
            raise FileNotFoundError(f"STATE-GUARD: Target path does not exist: {target}")
        if target.is_file():
            return self._analyze_source(target.read_text(encoding="utf-8"), str(target), target)
        if target.is_dir():
            return self._check_directory(target)
        raise ValueError(f"STATE-GUARD: Target path is neither a file nor a directory: {target}")

    def _check_directory(self, root: Path) -> List[LinterDiagnostic]:
        """Runs CST rules across all non-excluded Python files in a directory."""
        diagnostics: List[LinterDiagnostic] = []
        for file_path in self._crawl_directory(root):
            source = file_path.read_text(encoding="utf-8")
            diagnostics.extend(self._analyze_source(source, str(file_path), file_path))
        return diagnostics

    def _crawl_directory(self, root: Path) -> List[Path]:
        """Recursively yields Python files while respecting segment and subpath exclusions."""
        return crawl_files(root, pattern="*.py", excludes=self._excludes)

    def _analyze_source(
        self,
        source_code: str,
        file_path: str,
        path: Optional[Path] = None,
    ) -> List["LinterDiagnostic"]:
        """Parses the source and runs all registered rules against the syntax tree."""
        try:
            tree = cst.parse_module(source_code)
            wrapper = cst.metadata.MetadataWrapper(tree)
        except cst.ParserSyntaxError as error:
            return [self._create_syntax_error(file_path, error)]
        resolved_path = path if path is not None else (None if file_path == "IN_MEMORY" else Path(file_path))
        diagnostics: List[LinterDiagnostic] = []
        for rule in self.rules:
            diagnostics.extend(self._run_rule(rule, source_code, file_path, resolved_path, tree, wrapper))
        return diagnostics

    @staticmethod
    def _run_rule(
        rule: Union[CstRule, SourceRule],
        source_code: str,
        file_path: str,
        path: Optional[Path],
        tree: cst.Module,
        wrapper: cst.metadata.MetadataWrapper,
    ) -> List[LinterDiagnostic]:
        """Execute a single CstRule or SourceRule against the parsed module."""
        if isinstance(rule, SourceRule):
            return list(rule.analyze(source_code, path))
        rule.reset(file_path, tree)
        wrapper.visit(rule)
        return list(rule.diagnostics)

    def _create_syntax_error(self, file_path: str, error: cst.ParserSyntaxError) -> LinterDiagnostic:
        """Generates a fallback diagnostic if the CST parser crashes on invalid syntax."""
        return LinterDiagnostic(
            file_path=file_path,
            linter_name=self.name,
            rule_id="E999",
            line=error.raw_line,
            column=error.raw_column,
            message=error.message,
            severity="fatal",
        )


def _waivers_module() -> Any:
    """Resolve the sibling waivers module lazily to avoid circular linter imports."""
    return importlib.import_module(".linters.waivers", __package__)


def __getattr__(name: str) -> Any:
    """Lazily expose LintWaiver and STALE_WAIVER_RULE_ID from qb_cubie.core.linters.waivers."""
    if name in ("LintWaiver", "STALE_WAIVER_RULE_ID"):
        return getattr(_waivers_module(), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
