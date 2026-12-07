"""Meta-Gate 4: Check service architecture, strict isolation, and core-promotion contracts."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path
from typing import Final

import libcst as cst
import pytest

from qb_cubie import EBT, CstLinter, CstRule, LinterDiagnostic, WorldState

ISOLATION_RULE_ID: Final[str] = "META-SERVICE-ISOLATION"
PURE_IO_RULE_ID: Final[str] = "META-SERVICE-PURE-DOMAIN-IO"
DOMAIN_COUPLING_RULE_ID: Final[str] = "META-SERVICE-DOMAIN-COUPLING"
CORE_NEUTRALITY_RULE_ID: Final[str] = "META-SERVICE-CORE-NEUTRALITY"
CLI_LAZY_RULE_ID: Final[str] = "META-CLI-NO-EAGER-SERVICE-IMPORT"
SERVICE_MODULE_LINE_LIMIT: Final[int] = 500
PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[3]
SERVICES_ROOT: Final[Path] = PROJECT_ROOT / "src" / "qb_cubie" / "core" / "services"
SERVICE_CORE_ROOT: Final[Path] = PROJECT_ROOT / "src" / "qb_cubie" / "core" / "service_core"
CLI_ENTRY_FILE: Final[Path] = PROJECT_ROOT / "src" / "qb_cubie" / "cli.py"
CYCLE_1_SERVICE_CORE_MODULES: Final[tuple[str, ...]] = (
    "__init__.py",
    "guards.py",
    "workspace.py",
    "rules.py",
    "reporting.py",
)
CYCLE_2_SERVICE_CORE_MODULES: Final[tuple[str, ...]] = (
    "markdown.py",
    "cli_spec.py",
)

pytestmark = [pytest.mark.meta, pytest.mark.services]
SCAN_EXCLUDES: Final[list[str]] = [".arenas", ".venv", "__pycache__", ".git", ".pytest_cache"]
SERVICE_PREFIXES: Final[tuple[str, ...]] = ("qb_cubie.core.services", "qb_cubie.services")
IMPERATIVE_SHELL_FILENAMES: Final[frozenset[str]] = frozenset(
    {"__init__.py", "__main__.py", "adapters.py", "cli.py"}
)
FORBIDDEN_IO_CALLS: Final[frozenset[str]] = frozenset({"open", "print"})
FORBIDDEN_IO_ATTR_CALLS: Final[frozenset[str]] = frozenset(
    {
        "open",
        "read_text",
        "write_text",
        "read_bytes",
        "write_bytes",
        "exists",
        "is_file",
        "is_dir",
        "rglob",
        "glob",
        "iterdir",
        "mkdir",
        "unlink",
        "stat",
        "cwd",
    }
)
FORBIDDEN_DOC_FRAME_SYMBOLS: Final[frozenset[str]] = frozenset(
    {"DocFrame", "FramePattern", "DocumentCatalog", "render_zone"}
)
FORBIDDEN_SERVICE_DOMAIN_SYMBOLS: Final[frozenset[str]] = frozenset(
    {"DocEnsurance", "DocFrame", "FramePattern", "DocumentCatalog", "ExamplePattern", "TaggedScope"}
)


def _discover_service_packages() -> list[str]:
    """Return sorted names of all concrete service packages under src/qb_cubie/core/services/."""
    return sorted(
        entry.name
        for entry in SERVICES_ROOT.iterdir()
        if entry.is_dir() and not entry.name.startswith("_") and (entry / "__init__.py").is_file()
    )


def _format_diagnostics(diagnostics: list[LinterDiagnostic]) -> str:
    """Format linter diagnostics with file, line, rule ID, and message."""
    return "\n".join(
        f"{d.file_path}:{d.line}:{d.column} [{d.rule_id}] {d.message}"
        for d in diagnostics
    )


def _service_depth_from_file(file_path: str, service_name: str, default_level: int = 2) -> int:
    """Compute the relative-import dot count that reaches qb_cubie.core.services from file_path."""
    if not file_path or file_path in {"<string>", "IN_MEMORY"}:
        return default_level
    try:
        rel = Path(file_path).resolve().relative_to((SERVICES_ROOT / service_name).resolve())
    except ValueError:
        return default_level
    return len(rel.parts) + 1


def _extract_sibling_from_absolute(module_path: str, service_name: str) -> str | None:
    """Return the imported sibling service name if module_path targets another service."""
    for prefix in SERVICE_PREFIXES:
        if module_path == prefix:
            return None
        if module_path.startswith(f"{prefix}."):
            remainder = module_path[len(prefix) + 1 :]
            target_service = remainder.split(".", 1)[0]
            if target_service and target_service != service_name:
                return target_service
    return None


def _imported_names(node: cst.ImportFrom) -> list[str]:
    """Return the top-level symbol names imported by a 'from ... import ...' node."""
    if isinstance(node.names, cst.ImportStar):
        return ["*"]
    return [alias.name.value for alias in node.names if isinstance(alias.name, cst.Name)]


class ServiceIsolationImportRule(CstRule):
    """Detect any cross-service import from a sibling package under qb_cubie.core.services."""

    def __init__(self, service_name: str, *, default_services_level: int = 2) -> None:
        super().__init__()
        self.service_name = service_name
        self.default_services_level = default_services_level

    def _report_cross_import(self, node: cst.CSTNode, target: str) -> None:
        """Record a META-SERVICE-ISOLATION diagnostic for a forbidden sibling import."""
        self.add_diagnostic(
            node=node,
            rule_id=ISOLATION_RULE_ID,
            message=(
                f"Service '{self.service_name}' darf keinen Geschwister-Service '{target}' "
                "importieren (DEV-GUIDE_Services.md: Null Querkopplung)."
            ),
            node_name=target,
        )

    def visit_Import(self, node: cst.Import) -> None:
        """Inspect direct 'import ...' statements for sibling service references."""
        if not self._module:
            return
        for alias in node.names:
            module_path = self._module.code_for_node(alias.name)
            sibling = _extract_sibling_from_absolute(module_path, self.service_name)
            if sibling is not None:
                self._report_cross_import(alias, module_path)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        """Inspect absolute and relative 'from ... import ...' statements for sibling imports."""
        if not self._module:
            return
        module_path = self._module.code_for_node(node.module) if node.module is not None else ""
        if node.relative:
            self._check_relative_import(node, len(node.relative), module_path)
        else:
            self._check_absolute_from_import(node, module_path)

    def _check_relative_import(self, node: cst.ImportFrom, level: int, module_path: str) -> None:
        """Flag relative imports that step up to services/ and enter a sibling service."""
        services_level = _service_depth_from_file(
            self._current_file_path, self.service_name, self.default_services_level
        )
        if level != services_level:
            return
        if module_path:
            target_service = module_path.split(".", 1)[0]
            if target_service != self.service_name:
                self._report_cross_import(node, f"{'.' * level}{module_path}")
            return
        for imported in _imported_names(node):
            if imported != self.service_name:
                self._report_cross_import(node, f"{'.' * level}{imported}")

    def _check_absolute_from_import(self, node: cst.ImportFrom, module_path: str) -> None:
        """Flag absolute 'from qb_cubie.core.services...' imports targeting a sibling."""
        sibling = _extract_sibling_from_absolute(module_path, self.service_name)
        if sibling is not None:
            self._report_cross_import(node, module_path)
            return
        if module_path in SERVICE_PREFIXES:
            for imported in _imported_names(node):
                if imported != self.service_name:
                    self._report_cross_import(node, f"{module_path}.{imported}")


def build_service_isolation_linter(service_name: str, *, default_services_level: int = 2) -> CstLinter:
    """Create the configured CstLinter instance for Meta-Gate 4 service isolation checks."""
    rule = ServiceIsolationImportRule(service_name, default_services_level=default_services_level)
    return CstLinter(rules=[rule], excludes=SCAN_EXCLUDES)


class PureDomainIoRule(CstRule):
    """Detect forbidden I/O imports, file/console calls, and sys.argv in pure domain modules."""

    def _report_io(self, node: cst.CSTNode, symbol: str) -> None:
        """Record a META-SERVICE-PURE-DOMAIN-IO diagnostic for forbidden I/O usage."""
        self.add_diagnostic(
            node=node,
            rule_id=PURE_IO_RULE_ID,
            message=(
                f"Verbotene I/O-Operation '{symbol}' im reinen Domain-Modul "
                "(DEV-GUIDE_Services.md: Functional Core / Imperative Shell)."
            ),
            node_name=symbol,
        )

    def visit_Import(self, node: cst.Import) -> None:
        """Flag 'import subprocess' inside pure domain modules."""
        if not self._module:
            return
        for alias in node.names:
            module_path = self._module.code_for_node(alias.name)
            if module_path == "subprocess" or module_path.startswith("subprocess."):
                self._report_io(alias, module_path)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        """Flag 'from subprocess import ...' inside pure domain modules."""
        if not self._module or node.relative or node.module is None:
            return
        module_path = self._module.code_for_node(node.module)
        if module_path == "subprocess" or module_path.startswith("subprocess."):
            self._report_io(node, module_path)

    def visit_Call(self, node: cst.Call) -> None:
        """Flag direct open()/print() and Path file-I/O method calls in pure domain modules."""
        if isinstance(node.func, cst.Name) and node.func.value in FORBIDDEN_IO_CALLS:
            self._report_io(node, node.func.value)
        elif isinstance(node.func, cst.Attribute) and node.func.attr.value in FORBIDDEN_IO_ATTR_CALLS:
            self._report_io(node, node.func.attr.value)

    def visit_Attribute(self, node: cst.Attribute) -> None:
        """Flag direct sys.argv access in pure domain modules."""
        if isinstance(node.value, cst.Name) and node.value.value == "sys" and node.attr.value == "argv":
            self._report_io(node, "sys.argv")


def build_pure_domain_io_linter() -> CstLinter:
    """Create the configured CstLinter instance for pure domain I/O checks."""
    return CstLinter(rules=[PureDomainIoRule()], excludes=SCAN_EXCLUDES)


def _is_services_module_path(module_path: str) -> bool:
    """Return True if an absolute module path points into qb_cubie's services layer."""
    return any(module_path == prefix or module_path.startswith(f"{prefix}.") for prefix in SERVICE_PREFIXES)


def _core_depth_from_file(file_path: str, default_level: int = 2) -> int:
    """Compute the relative-import dot count that reaches qb_cubie.core from service_core."""
    if not file_path or file_path in {"<string>", "IN_MEMORY"}:
        return default_level
    try:
        rel = Path(file_path).resolve().relative_to(SERVICE_CORE_ROOT.resolve())
    except ValueError:
        return default_level
    return len(rel.parts) + 1


class ServiceCoreNeutralityRule(CstRule):
    """Detect reverse imports from core/service_core into core/services or domain-specific symbols."""

    def __init__(self, *, default_core_level: int = 2) -> None:
        super().__init__()
        self.default_core_level = default_core_level

    def _report_violation(self, node: cst.CSTNode, target: str) -> None:
        """Record a META-SERVICE-CORE-NEUTRALITY diagnostic for reverse service coupling."""
        self.add_diagnostic(
            node=node,
            rule_id=CORE_NEUTRALITY_RULE_ID,
            message=(
                f"service_core muss domänenneutral bleiben und darf '{target}' nicht referenzieren "
                "(HYPOTHESIS.md H6: strikte Einbahnstraße services.* -> core.service_core)."
            ),
            node_name=target,
        )

    def visit_Import(self, node: cst.Import) -> None:
        """Inspect direct 'import ...' statements for reverse imports into services."""
        if not self._module:
            return
        for alias in node.names:
            module_path = self._module.code_for_node(alias.name)
            if _is_services_module_path(module_path):
                self._report_violation(alias, module_path)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        """Inspect absolute and relative 'from ... import ...' statements for service coupling."""
        if not self._module:
            return
        module_path = self._module.code_for_node(node.module) if node.module is not None else ""
        if node.relative:
            core_level = _core_depth_from_file(self._current_file_path, self.default_core_level)
            if len(node.relative) != core_level:
                return
            if module_path and module_path.split(".", 1)[0] == "services":
                self._report_violation(node, f"{'.' * core_level}{module_path}")
                return
            if not module_path and "services" in _imported_names(node):
                self._report_violation(node, f"{'.' * core_level}services")
            return
        if _is_services_module_path(module_path):
            self._report_violation(node, module_path)
            return
        if module_path in {"qb_cubie.core", "qb_cubie"} and "services" in _imported_names(node):
            self._report_violation(node, f"{module_path}.services")

    def visit_Name(self, node: cst.Name) -> None:
        """Flag direct symbol references to concrete service domain types in service_core."""
        if node.value in FORBIDDEN_SERVICE_DOMAIN_SYMBOLS:
            self._report_violation(node, node.value)


def build_service_core_neutrality_linter(*, default_core_level: int = 2) -> CstLinter:
    """Create the configured CstLinter instance for Meta-Gate 4 service_core neutrality checks."""
    return CstLinter(rules=[ServiceCoreNeutralityRule(default_core_level=default_core_level)], excludes=SCAN_EXCLUDES)


class CliNoEagerServiceImportRule(CstRule):
    """Detect direct static imports of concrete service packages inside the CLI composition root."""

    def _report_eager_import(self, node: cst.CSTNode, target: str) -> None:
        """Record a META-CLI-NO-EAGER-SERVICE-IMPORT diagnostic for eager service imports in cli.py."""
        self.add_diagnostic(
            node=node,
            rule_id=CLI_LAZY_RULE_ID,
            message=(
                f"Composition Root cli.py darf keinen Service '{target}' statisch importieren "
                "(HYPOTHESIS.md H5: Lazy CLI-Registry über service_core.cli_spec)."
            ),
            node_name=target,
        )

    def visit_Import(self, node: cst.Import) -> None:
        """Flag direct 'import qb_cubie.core.services...' statements inside cli.py."""
        if not self._module:
            return
        for alias in node.names:
            module_path = self._module.code_for_node(alias.name)
            if _is_services_module_path(module_path):
                self._report_eager_import(alias, module_path)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        """Flag absolute or relative 'from ...services...' imports inside cli.py."""
        if not self._module:
            return
        module_path = self._module.code_for_node(node.module) if node.module is not None else ""
        if node.relative:
            if module_path in {"core.services", "services"} or module_path.startswith(("core.services.", "services.")):
                self._report_eager_import(node, f"{'.' * len(node.relative)}{module_path}")
                return
            if module_path in {"", "core"} and "services" in _imported_names(node):
                suffix = f"{module_path}.services" if module_path else "services"
                self._report_eager_import(node, f"{'.' * len(node.relative)}{suffix}")
            return
        if _is_services_module_path(module_path):
            self._report_eager_import(node, module_path)
            return
        if module_path in {"qb_cubie.core", "qb_cubie"} and "services" in _imported_names(node):
            self._report_eager_import(node, f"{module_path}.services")


def build_cli_lazy_import_linter() -> CstLinter:
    """Create the configured CstLinter instance for Meta-Gate 4 CLI lazy-loading checks."""
    return CstLinter(rules=[CliNoEagerServiceImportRule()], excludes=SCAN_EXCLUDES)


# ========== 1. WÄCHTER-KALIBRIERUNG: SERVICE-ISOLATION (CLEAN / FAULT / FILE PROBES) ==================================


@pytest.mark.parametrize(
    "clean_source",
    [
        "import re\nfrom pathlib import Path\n",
        "from qb_cubie import EBT, WorldState\n",
        "from qb_cubie.core.protocols import Arena, Reporter\n",
        "from ...linter import DEFAULT_EXCLUDES\n",
        "from ...protocols import Reporter\n",
        "from .protocols import DocFrameReport\n",
        "from qb_cubie.core.services.doc_frame.protocols import DocumentCatalog\n",
        'note = "from ..doc_ensurance.protocols import DocDiagnostic"\n',
    ],
    ids=[
        "stdlib-imports",
        "top-level-qb_cubie",
        "core-protocols-absolute",
        "core-linter-relative",
        "core-protocols-relative",
        "same-service-relative",
        "same-service-absolute",
        "string-literal-only",
    ],
)
def test_service_isolation_rule_accepts_clean_probes(clean_source: str) -> None:
    """Clean probe: stdlib, core, same-service, and string-only sources should yield zero diagnostics."""
    linter = build_service_isolation_linter("doc_frame")
    EBT(
        target=linter.check,
        pre=WorldState(args=(clean_source,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_node",
    [
        (
            "from ..doc_ensurance.protocols import DocDiagnostic\n",
            1,
            "..doc_ensurance.protocols",
        ),
        (
            "def _run():\n    from ..doc_frame.doc_frame import DocFrame\n",
            2,
            "..doc_frame.doc_frame",
        ),
        (
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n"
            "    from ..doc_ensurance.protocols import DocDiagnostic\n",
            3,
            "..doc_ensurance.protocols",
        ),
        (
            "from qb_cubie.core.services.doc_ensurance.protocols import DocDiagnostic\n",
            1,
            "qb_cubie.core.services.doc_ensurance.protocols",
        ),
        (
            "import qb_cubie.core.services.doc_ensurance\n",
            1,
            "qb_cubie.core.services.doc_ensurance",
        ),
        (
            "import os, qb_cubie.core.services.doc_ensurance as de\n",
            1,
            "qb_cubie.core.services.doc_ensurance",
        ),
        (
            "from .. import doc_ensurance\n",
            1,
            "..doc_ensurance",
        ),
        (
            "from qb_cubie.core.services import doc_ensurance\n",
            1,
            "qb_cubie.core.services.doc_ensurance",
        ),
    ],
    ids=[
        "relative-sibling-top-level",
        "relative-sibling-lazy-function",
        "relative-sibling-type-checking",
        "absolute-from-sibling",
        "absolute-import-sibling",
        "multi-import-sibling-alias",
        "relative-parent-import-sibling",
        "absolute-services-import-sibling",
    ],
)
def test_service_isolation_rule_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_node: str,
) -> None:
    """Fault probe: any cross-service import should trigger META-SERVICE-ISOLATION with exact line."""
    service_name = "doc_ensurance" if "doc_frame" in bad_source else "doc_frame"
    linter = build_service_isolation_linter(service_name)

    def has_expected_diagnostic(diagnostics: list[LinterDiagnostic]) -> bool:
        if len(diagnostics) != 1:
            return False
        diag = diagnostics[0]
        return (
            diag.rule_id == ISOLATION_RULE_ID
            and diag.line == expected_line
            and diag.node_name == expected_node
        )

    EBT(
        target=linter.check,
        pre=WorldState(args=(bad_source,)),
        post=WorldState(returns=has_expected_diagnostic),
    ).run()


def test_service_isolation_rule_reports_file_path_on_disk(tmp_path: Path) -> None:
    """File probe: diagnostics should report the concrete file path and line on disk."""
    bad_file = tmp_path / "broken_service_module.py"
    bad_file.write_text(
        "import re\nfrom ..doc_ensurance.protocols import DocDiagnostic\n",
        encoding="utf-8",
    )
    diagnostics = build_service_isolation_linter("doc_frame").check(bad_file)
    assert len(diagnostics) == 1, _format_diagnostics(diagnostics)
    assert diagnostics[0].file_path == str(bad_file)
    assert diagnostics[0].rule_id == ISOLATION_RULE_ID
    assert diagnostics[0].line == 2


# ========== 2. WÄCHTER-KALIBRIERUNG: PURE DOMAIN I/O (CLEAN / FAULT PROBES) ===========================================


@pytest.mark.parametrize(
    "clean_source",
    [
        "from pathlib import Path\ndef norm(p: str) -> str:\n    return Path(p).as_posix()\n",
        "from dataclasses import dataclass\n@dataclass(frozen=True)\nclass Item:\n    name: str\n",
        'hint = "Use print(result) or Path.read_text() in adapters."\n',
        "def check(workspace, rel: str) -> bool:\n    return workspace.has_path(rel)\n",
    ],
    ids=[
        "pure-path-manipulation",
        "frozen-dataclass",
        "string-literal-mentioning-io",
        "workspace-view-has-path-port",
    ],
)
def test_pure_domain_io_rule_accepts_clean_probes(clean_source: str) -> None:
    """Clean probe: pure path logic, dataclasses, strings, and WorkspaceView port should yield zero diagnostics."""
    linter = build_pure_domain_io_linter()
    EBT(
        target=linter.check,
        pre=WorldState(args=(clean_source,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_symbol",
    [
        ("import subprocess\n", 1, "subprocess"),
        ("from subprocess import run\n", 1, "subprocess"),
        ("def load(p):\n    return open(p)\n", 2, "open"),
        ("def load(p):\n    return p.read_text()\n", 2, "read_text"),
        ("def save(p, text):\n    p.write_text(text)\n", 2, "write_text"),
        ("def debug(x):\n    print(x)\n", 2, "print"),
        ("import sys\nARGS = sys.argv[1:]\n", 2, "sys.argv"),
        ("def probe(p):\n    return p.exists()\n", 2, "exists"),
        ("def probe(p):\n    return p.is_file()\n", 2, "is_file"),
        ("def probe(p):\n    return list(p.rglob('*.md'))\n", 2, "rglob"),
        ("def make(p):\n    p.mkdir()\n", 2, "mkdir"),
        ("from pathlib import Path\ndef here():\n    return Path.cwd()\n", 3, "cwd"),
    ],
    ids=[
        "import-subprocess",
        "from-subprocess",
        "builtin-open",
        "path-read-text",
        "path-write-text",
        "builtin-print",
        "sys-argv",
        "path-exists",
        "path-is-file",
        "path-rglob",
        "path-mkdir",
        "path-cwd",
    ],
)
def test_pure_domain_io_rule_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_symbol: str,
) -> None:
    """Fault probe: forbidden I/O and filesystem probes should trigger META-SERVICE-PURE-DOMAIN-IO."""
    linter = build_pure_domain_io_linter()

    def has_expected_diagnostic(diagnostics: list[LinterDiagnostic]) -> bool:
        if len(diagnostics) != 1:
            return False
        diag = diagnostics[0]
        return (
            diag.rule_id == PURE_IO_RULE_ID
            and diag.line == expected_line
            and diag.node_name == expected_symbol
        )

    EBT(
        target=linter.check,
        pre=WorldState(args=(bad_source,)),
        post=WorldState(returns=has_expected_diagnostic),
    ).run()


# ========== 2b. WÄCHTER-KALIBRIERUNG: SERVICE-CORE NEUTRALITY (CLEAN / FAULT / FILE PROBES) ===========================


@pytest.mark.parametrize(
    "clean_source",
    [
        "from pathlib import Path\nfrom dataclasses import dataclass\n",
        "from qb_cubie.core.protocols import Diagnostic, ServiceReportProtocol\n",
        "from ..protocols import DiagnosticProtocol\nfrom .guards import validate_choice\n",
        'doc = "Services like DocFrame or DocEnsurance consume core.service_core."\n',
    ],
    ids=[
        "stdlib-only",
        "core-protocols-absolute",
        "core-relative-imports",
        "string-literal-mentioning-services",
    ],
)
def test_service_core_neutrality_rule_accepts_clean_probes(clean_source: str) -> None:
    """Clean probe: stdlib, core, and string-only sources in service_core should yield zero diagnostics."""
    linter = build_service_core_neutrality_linter()
    EBT(
        target=linter.check,
        pre=WorldState(args=(clean_source,)),
        post=WorldState(returns=[]),
    ).run()


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_node",
    [
        ("from qb_cubie.core.services.doc_frame import DocFrame\n", 1, "qb_cubie.core.services.doc_frame"),
        ("import qb_cubie.core.services.doc_ensurance\n", 1, "qb_cubie.core.services.doc_ensurance"),
        ("from ..services.doc_frame import presets\n", 1, "..services.doc_frame"),
        ("from .. import services\n", 1, "..services"),
        ("from qb_cubie.core import services\n", 1, "qb_cubie.core.services"),
        ("def check(x):\n    return isinstance(x, FramePattern)\n", 2, "FramePattern"),
    ],
    ids=[
        "absolute-from-service",
        "absolute-import-service",
        "relative-from-services-submodule",
        "relative-import-services",
        "absolute-core-import-services",
        "domain-symbol-reference",
    ],
)
def test_service_core_neutrality_rule_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_node: str,
) -> None:
    """Fault probe: reverse service imports and domain symbols should trigger META-SERVICE-CORE-NEUTRALITY."""
    linter = build_service_core_neutrality_linter()

    def has_expected_diagnostic(diagnostics: list[LinterDiagnostic]) -> bool:
        return any(
            diag.rule_id == CORE_NEUTRALITY_RULE_ID
            and diag.line == expected_line
            and diag.node_name == expected_node
            for diag in diagnostics
        )

    EBT(
        target=linter.check,
        pre=WorldState(args=(bad_source,)),
        post=WorldState(returns=has_expected_diagnostic),
    ).run()


def test_service_core_neutrality_rule_reports_file_path_on_disk(tmp_path: Path) -> None:
    """File probe: reverse service import on disk should report exact file path, rule_id, and line."""
    bad_file = tmp_path / "broken_service_core_module.py"
    bad_file.write_text(
        "from pathlib import Path\nfrom ..services.doc_frame import presets\n",
        encoding="utf-8",
    )
    diagnostics = build_service_core_neutrality_linter().check(bad_file)
    assert len(diagnostics) == 1, _format_diagnostics(diagnostics)
    assert diagnostics[0].file_path == str(bad_file)
    assert diagnostics[0].rule_id == CORE_NEUTRALITY_RULE_ID
    assert diagnostics[0].line == 2


# ========== 3. REPOSITORY GATES: SERVICE-ISOLATION, PURE DOMAIN, BUDGET & CORE PROMOTION ==============================


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_repository_services_have_no_cross_service_imports(service_name: str) -> None:
    """Repository gate (Section 1 & 5.1): a service should not import a sibling service."""
    service_dir = SERVICES_ROOT / service_name
    diagnostics = build_service_isolation_linter(service_name).check(service_dir)
    assert diagnostics == [], (
        f"Cross-service imports found in service '{service_name}':\n"
        f"{_format_diagnostics(diagnostics)}"
    )


def _discover_pure_domain_files(service_dir: Path, service_name: str) -> list[Path]:
    """Return all non-shell Python modules inside a service expected to remain free of filesystem I/O."""
    shell_names = IMPERATIVE_SHELL_FILENAMES | {f"{service_name}.py"}
    return [path for path in sorted(service_dir.rglob("*.py")) if path.name not in shell_names]


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_repository_service_pure_domain_modules_have_no_io(service_name: str) -> None:
    """Repository gate (Section 2 & 5.1): pure domain modules should not perform I/O or filesystem probes."""
    service_dir = SERVICES_ROOT / service_name
    pure_files = _discover_pure_domain_files(service_dir, service_name)
    assert pure_files, f"Expected pure domain modules in service '{service_name}'."
    linter = build_pure_domain_io_linter()
    diagnostics: list[LinterDiagnostic] = []
    for path in pure_files:
        diagnostics.extend(linter.check(path))
    assert diagnostics == [], (
        f"Forbidden I/O found in pure domain modules of '{service_name}':\n"
        f"{_format_diagnostics(diagnostics)}"
    )


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_service_imports_in_isolation_with_siblings_blocked(service_name: str) -> None:
    """Isolation probe (Section 5.2): importing one service should succeed with all siblings blocked."""
    siblings = [name for name in _discover_service_packages() if name != service_name]
    probe_script = (
        "import importlib, sys\n"
        f"BLOCKED = {tuple(f'qb_cubie.core.services.{s}' for s in siblings)!r}\n"
        "class _SiblingBlocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked sibling service: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _SiblingBlocker())\n"
        f"importlib.import_module('qb_cubie.core.services.{service_name}')\n"
        "leaked = [m for m in sys.modules if any(m == b or m.startswith(b + '.') for b in BLOCKED)]\n"
        "assert not leaked, f'Leaked sibling modules: {leaked}'\n"
    )

    def run_isolation_probe() -> int:
        proc = subprocess.run(
            [sys.executable, "-c", probe_script],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise AssertionError(
                f"Service '{service_name}' failed isolated import (siblings blocked: {siblings}):\n"
                f"{proc.stdout}\n{proc.stderr}"
            )
        return proc.returncode

    EBT(
        target=run_isolation_probe,
        post=WorldState(returns=0),
        reporter=None,
    ).run()


def _internal_module_edges(service_dir: Path, service_name: str) -> dict[str, set[str]]:
    """Build the directed internal import graph across non-facade modules of one service."""
    modules = {
        path.stem: path
        for path in sorted(service_dir.glob("*.py"))
        if path.name not in {"__init__.py", "__main__.py"}
    }
    graph: dict[str, set[str]] = {name: set() for name in modules}
    abs_prefix = f"qb_cubie.core.services.{service_name}."
    for mod_name, path in modules.items():
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level == 1 and node.module:
                    target = node.module.split(".", 1)[0]
                    if target in modules and target != mod_name:
                        graph[mod_name].add(target)
                elif node.level == 0 and node.module and node.module.startswith(abs_prefix):
                    target = node.module[len(abs_prefix) :].split(".", 1)[0]
                    if target in modules and target != mod_name:
                        graph[mod_name].add(target)
    return graph


def _find_cycle(graph: dict[str, set[str]]) -> list[str] | None:
    """Return a directed cycle path if the internal module graph is cyclic, else None."""
    state: dict[str, int] = {}
    stack: list[str] = []

    def dfs(node: str) -> list[str] | None:
        state[node] = 1
        stack.append(node)
        for neighbor in sorted(graph.get(node, ())):
            if state.get(neighbor, 0) == 1:
                return [*stack[stack.index(neighbor) :], neighbor]
            if state.get(neighbor, 0) == 0:
                cycle = dfs(neighbor)
                if cycle is not None:
                    return cycle
        stack.pop()
        state[node] = 2
        return None

    for mod in sorted(graph):
        if state.get(mod, 0) == 0:
            cycle = dfs(mod)
            if cycle is not None:
                return cycle
    return None


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_service_internal_import_graph_is_acyclic(service_name: str) -> None:
    """Layer audit (Section 2 & 5.3): internal module imports inside a service should be acyclic."""
    graph = _internal_module_edges(SERVICES_ROOT / service_name, service_name)
    cycle = _find_cycle(graph)
    assert cycle is None, f"Cyclic internal import in service '{service_name}': {' -> '.join(cycle)}"


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_service_module_size_budget(service_name: str) -> None:
    """Budget audit (Section 2 & 5.3): service modules should stay within 500 lines."""
    service_dir = SERVICES_ROOT / service_name
    violations: list[str] = []
    for path in sorted(service_dir.rglob("*.py")):
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        if line_count > SERVICE_MODULE_LINE_LIMIT:
            rel = path.relative_to(PROJECT_ROOT).as_posix()
            violations.append(
                f"{rel}:1: {line_count} lines (maximum {SERVICE_MODULE_LINE_LIMIT} for services)"
            )
    assert not violations, "\n" + "\n".join(violations)


def test_core_provides_promoted_diagnostic_primitives() -> None:
    """Core promotion (Section 3 & 4): domain-neutral Diagnostic & validate_severity should live in Core."""
    from qb_cubie.core import protocols as core_protocols

    missing = [
        symbol
        for symbol in ("Diagnostic", "VALID_SEVERITIES", "validate_severity")
        if not hasattr(core_protocols, symbol)
    ]
    assert not missing, (
        "Core protocols missing promoted domain-neutral primitives "
        f"(DEV-GUIDE_Services.md Section 3 & 4): {missing}"
    )

    validate_severity = core_protocols.validate_severity
    diagnostic_cls = core_protocols.Diagnostic
    assert validate_severity("error") == "error"
    assert validate_severity("warning") == "warning"
    with pytest.raises(ValueError, match="STATE-GUARD"):
        validate_severity("fatal")
    diag = diagnostic_cls(file_path="doc.md", rule_id="CORE-TEST", line=1, message="msg")
    assert diag.severity == "error"
    with pytest.raises(ValueError, match="STATE-GUARD"):
        diagnostic_cls(file_path="doc.md", rule_id="CORE-TEST", line=1, message="msg", severity="invalid")


def test_doc_ensurance_has_no_doc_frame_domain_coupling() -> None:
    """Domain cleanup (Section 4): doc_ensurance should not contain DocFrame/FramePattern special logic."""
    doc_ensurance_dir = SERVICES_ROOT / "doc_ensurance"
    hits: list[str] = []
    for path in sorted(doc_ensurance_dir.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        rel = path.relative_to(PROJECT_ROOT).as_posix()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_DOC_FRAME_SYMBOLS:
                hits.append(f"{rel}:{node.lineno}: [{DOMAIN_COUPLING_RULE_ID}] Name '{node.id}'")
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in FORBIDDEN_DOC_FRAME_SYMBOLS:
                hits.append(f"{rel}:{node.lineno}: [{DOMAIN_COUPLING_RULE_ID}] String '{node.value}'")
            elif isinstance(node, ast.ImportFrom) and node.module and "doc_frame" in node.module:
                hits.append(f"{rel}:{node.lineno}: [{DOMAIN_COUPLING_RULE_ID}] Import '{node.module}'")
    assert not hits, (
        "DocFrame-specific domain coupling found in doc_ensurance "
        "(DEV-GUIDE_Services.md Section 4):\n" + "\n".join(hits)
    )


# ========== 4. REPOSITORY GATES: SERVICE-CORE NEUTRALITY, ACYCLICITY, BUDGET & ISOLATION ==============================


def _service_core_module_edges() -> dict[str, set[str]]:
    """Build the directed internal import graph across non-facade modules of core/service_core."""
    modules = {
        path.stem: path
        for path in sorted(SERVICE_CORE_ROOT.glob("*.py"))
        if path.name not in {"__init__.py", "__main__.py"}
    }
    graph: dict[str, set[str]] = {name: set() for name in modules}
    abs_prefix = "qb_cubie.core.service_core."
    for mod_name, path in modules.items():
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level == 1 and node.module:
                    target = node.module.split(".", 1)[0]
                    if target in modules and target != mod_name:
                        graph[mod_name].add(target)
                elif node.level == 0 and node.module and node.module.startswith(abs_prefix):
                    target = node.module[len(abs_prefix) :].split(".", 1)[0]
                    if target in modules and target != mod_name:
                        graph[mod_name].add(target)
    return graph


def test_service_core_package_has_cycle_1_modules() -> None:
    """Repository gate (HYPOTHESIS.md H6/E1): core/service_core should provide all Cycle 1 modules."""
    assert SERVICE_CORE_ROOT.is_dir(), f"Missing service_core package directory: {SERVICE_CORE_ROOT}"
    missing = [name for name in CYCLE_1_SERVICE_CORE_MODULES if not (SERVICE_CORE_ROOT / name).is_file()]
    assert not missing, f"Missing Cycle 1 modules in core/service_core/: {missing}"


def test_service_core_has_no_reverse_service_imports() -> None:
    """Repository gate (Mutant M8): core/service_core should not import or reference core/services."""
    assert SERVICE_CORE_ROOT.is_dir(), f"Missing service_core package directory: {SERVICE_CORE_ROOT}"
    py_files = sorted(SERVICE_CORE_ROOT.rglob("*.py"))
    assert py_files, f"No Python modules found under {SERVICE_CORE_ROOT}."
    diagnostics = build_service_core_neutrality_linter().check(SERVICE_CORE_ROOT)
    assert diagnostics == [], (
        "Reverse service imports or domain references found in core/service_core/:\n"
        f"{_format_diagnostics(diagnostics)}"
    )


def test_service_core_internal_import_graph_is_acyclic() -> None:
    """Layer audit (HYPOTHESIS.md H6): internal imports inside core/service_core should form a DAG."""
    assert SERVICE_CORE_ROOT.is_dir(), f"Missing service_core package directory: {SERVICE_CORE_ROOT}"
    graph = _service_core_module_edges()
    assert graph, f"No internal modules found under {SERVICE_CORE_ROOT}."
    cycle = _find_cycle(graph)
    assert cycle is None, f"Cyclic internal import in core/service_core: {' -> '.join(cycle)}"


def test_service_core_module_size_budget() -> None:
    """Budget audit (HYPOTHESIS.md H6): every module in core/service_core should stay within 500 lines."""
    assert SERVICE_CORE_ROOT.is_dir(), f"Missing service_core package directory: {SERVICE_CORE_ROOT}"
    py_files = sorted(SERVICE_CORE_ROOT.rglob("*.py"))
    assert py_files, f"No Python modules found under {SERVICE_CORE_ROOT}."
    violations: list[str] = []
    for path in py_files:
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        if line_count > SERVICE_MODULE_LINE_LIMIT:
            rel = path.relative_to(PROJECT_ROOT).as_posix()
            violations.append(
                f"{rel}:1: {line_count} lines (maximum {SERVICE_MODULE_LINE_LIMIT} for service_core)"
            )
    assert not violations, "\n" + "\n".join(violations)


def test_service_core_imports_in_isolation_with_services_blocked() -> None:
    """Isolation probe: importing core.service_core and Cycle 1 submodules should succeed with services blocked."""
    probe_script = (
        "import importlib, sys\n"
        "BLOCKED = ('qb_cubie.core.services', 'qb_cubie.services')\n"
        "class _ServicesBlocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked services layer: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _ServicesBlocker())\n"
        "for mod in ('qb_cubie.core.service_core', 'qb_cubie.core.service_core.guards', "
        "'qb_cubie.core.service_core.workspace', 'qb_cubie.core.service_core.rules', "
        "'qb_cubie.core.service_core.reporting'):\n"
        "    importlib.import_module(mod)\n"
        "leaked = [m for m in sys.modules if any(m == b or m.startswith(b + '.') for b in BLOCKED)]\n"
        "assert not leaked, f'Leaked service modules: {leaked}'\n"
    )

    def run_isolation_probe() -> int:
        proc = subprocess.run(
            [sys.executable, "-c", probe_script],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise AssertionError(
                "core.service_core failed isolated import with services blocked:\n"
                f"{proc.stdout}\n{proc.stderr}"
            )
        return proc.returncode

    EBT(
        target=run_isolation_probe,
        post=WorldState(returns=0),
        reporter=None,
    ).run()


# ========== 5. WÄCHTER-KALIBRIERUNG & REPO-GATES: ZYKLUS 2 (MARKDOWN, CLI-SPEC, LAZY CLI, LAYOUT) ====================


@pytest.mark.parametrize(
    "clean_source",
    [
        "import argparse\nfrom .core.service_core.cli_spec import CommandSpec, run_command_specs\n",
        'SPECS = (("docframe", "help", "qb_cubie.core.services.doc_frame.cli:COMMAND"),)\n',
        "from qb_cubie.core.service_core import reporting\n",
    ],
    ids=[
        "cli-spec-relative-import",
        "lazy-loader-string-literal",
        "service-core-reporting-import",
    ],
)
def test_cli_lazy_import_rule_accepts_clean_probes(clean_source: str) -> None:
    """Clean probe: cli_spec imports and string-based lazy command specs should yield zero diagnostics."""
    linter = build_cli_lazy_import_linter()
    EBT(
        target=linter.check,
        pre=WorldState(args=(clean_source,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_node",
    [
        ("from .core.services.doc_frame import DocFrame\n", 1, ".core.services.doc_frame"),
        ("from .core.services import doc_ensurance\n", 1, ".core.services"),
        ("from qb_cubie.core.services.doc_ensurance import DocEnsurance\n", 1, "qb_cubie.core.services.doc_ensurance"),
        ("import qb_cubie.core.services.doc_frame\n", 1, "qb_cubie.core.services.doc_frame"),
        ("from .core import services\n", 1, ".core.services"),
    ],
    ids=[
        "relative-core-services-docframe",
        "relative-core-services-package",
        "absolute-core-services-docensurance",
        "absolute-import-docframe",
        "relative-core-import-services",
    ],
)
def test_cli_lazy_import_rule_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_node: str,
) -> None:
    """Fault probe: any static service import in cli.py should trigger META-CLI-NO-EAGER-SERVICE-IMPORT."""
    linter = build_cli_lazy_import_linter()

    def has_expected_diagnostic(diagnostics: list[LinterDiagnostic]) -> bool:
        return (
            len(diagnostics) == 1
            and diagnostics[0].rule_id == CLI_LAZY_RULE_ID
            and diagnostics[0].line == expected_line
            and diagnostics[0].node_name == expected_node
        )

    EBT(
        target=linter.check,
        pre=WorldState(args=(bad_source,)),
        post=WorldState(returns=has_expected_diagnostic),
    ).run()


def test_cli_lazy_import_rule_reports_file_path_on_disk(tmp_path: Path) -> None:
    """File probe: eager service import inside a CLI file on disk should report exact path, rule_id, and line."""
    bad_cli = tmp_path / "broken_cli.py"
    bad_cli.write_text("import sys\nfrom .core.services.doc_frame import DocFrame\n", encoding="utf-8")
    diagnostics = build_cli_lazy_import_linter().check(bad_cli)
    assert len(diagnostics) == 1, _format_diagnostics(diagnostics)
    assert diagnostics[0].file_path == str(bad_cli)
    assert diagnostics[0].rule_id == CLI_LAZY_RULE_ID
    assert diagnostics[0].line == 2


def test_cli_composition_root_has_no_eager_service_imports() -> None:
    """Repository gate (Mutant M7 / H5): src/qb_cubie/cli.py should not statically import any service."""
    diagnostics = build_cli_lazy_import_linter().check(CLI_ENTRY_FILE)
    assert diagnostics == [], (
        "Eager service imports found in src/qb_cubie/cli.py:\n"
        f"{_format_diagnostics(diagnostics)}"
    )


def test_service_core_package_has_cycle_2_modules() -> None:
    """Repository gate (HYPOTHESIS.md H4/H5/E1): core/service_core should provide markdown.py and cli_spec.py."""
    assert SERVICE_CORE_ROOT.is_dir(), f"Missing service_core package directory: {SERVICE_CORE_ROOT}"
    missing = [name for name in CYCLE_2_SERVICE_CORE_MODULES if not (SERVICE_CORE_ROOT / name).is_file()]
    assert not missing, f"Missing Cycle 2 modules in core/service_core/: {missing}"


def test_service_core_cycle_2_imports_in_isolation_with_services_blocked() -> None:
    """Isolation probe (H4/H5): importing service_core.markdown and cli_spec should succeed with services blocked."""
    probe_script = (
        "import importlib, sys\n"
        "BLOCKED = ('qb_cubie.core.services', 'qb_cubie.services')\n"
        "class _ServicesBlocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked services layer: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _ServicesBlocker())\n"
        "for mod in ('qb_cubie.core.service_core.markdown', 'qb_cubie.core.service_core.cli_spec'):\n"
        "    importlib.import_module(mod)\n"
        "leaked = [m for m in sys.modules if any(m == b or m.startswith(b + '.') for b in BLOCKED)]\n"
        "assert not leaked, f'Leaked service modules: {leaked}'\n"
    )

    def run_isolation_probe() -> int:
        proc = subprocess.run(
            [sys.executable, "-c", probe_script],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise AssertionError(
                "Cycle 2 service_core modules failed isolated import with services blocked:\n"
                f"{proc.stdout}\n{proc.stderr}"
            )
        return proc.returncode

    EBT(
        target=run_isolation_probe,
        post=WorldState(returns=0),
        reporter=None,
    ).run()


def test_service_core_domain_neutral_modules_do_not_import_markdown() -> None:
    """Isolation probe (H4(d)): domain-neutral service_core modules should not load optional markdown.py."""
    probe_script = (
        "import importlib, sys\n"
        "BLOCKED = 'qb_cubie.core.service_core.markdown'\n"
        "class _MarkdownBlocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname == BLOCKED or fullname.startswith(BLOCKED + '.'):\n"
        "            raise ModuleNotFoundError(f'Blocked optional markdown layer: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _MarkdownBlocker())\n"
        "for mod in (\n"
        "    'qb_cubie.core.service_core',\n"
        "    'qb_cubie.core.service_core.guards',\n"
        "    'qb_cubie.core.service_core.workspace',\n"
        "    'qb_cubie.core.service_core.rules',\n"
        "    'qb_cubie.core.service_core.reporting',\n"
        "    'qb_cubie.core.service_core.cli_spec',\n"
        "):\n"
        "    importlib.import_module(mod)\n"
        "assert BLOCKED not in sys.modules, 'Optional markdown layer leaked into domain-neutral core!'\n"
    )

    def run_markdown_isolation_probe() -> int:
        proc = subprocess.run(
            [sys.executable, "-c", probe_script],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode != 0:
            raise AssertionError(
                "Domain-neutral service_core modules failed with optional markdown.py blocked:\n"
                f"{proc.stdout}\n{proc.stderr}"
            )
        return proc.returncode

    EBT(
        target=run_markdown_isolation_probe,
        post=WorldState(returns=0),
        reporter=None,
    ).run()


@pytest.mark.parametrize("service_name", _discover_service_packages())
def test_repository_services_provide_canonical_adapters_and_cli(service_name: str) -> None:
    """Layout audit (HYPOTHESIS.md E4 / DEV-GUIDE_Services.md §2): services should provide adapters.py and cli.py."""
    service_dir = SERVICES_ROOT / service_name
    missing = [name for name in ("adapters.py", "cli.py") if not (service_dir / name).is_file()]
    legacy = [name for name in ("_source_loader.py",) if (service_dir / name).is_file()]
    assert not missing and not legacy, (
        f"Service '{service_name}' shell layout mismatch: missing={missing}, legacy={legacy}"
    )
