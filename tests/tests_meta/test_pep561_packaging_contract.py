"""Meta-Gate: Check BUG-012 PEP-561 py.typed packaging and consumer smoke contracts."""

from __future__ import annotations

import ast
import importlib.util
import os
import shutil
import subprocess
import sys
import tomllib
import venv
import zipfile
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

import qb_cubie
from qb_cubie import EBT, WorldState

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PACKAGE_DIR = PROJECT_ROOT / "src" / "qb_cubie"
PY_TYPED_PATH = SRC_PACKAGE_DIR / "py.typed"
PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"
CHECK_WHEEL_PATH = PROJECT_ROOT / "scripts" / "check_wheel.py"

CORE_REQUIRED_EXPORTS = frozenset(
    {"EBT", "WorldState", "TempFS", "PyVenv", "AstLinter", "MyPy", "Pylint", "Ruff"}
)
RUN6_REQUIRED_EXPORTS = frozenset(
    {"RBT", "HeadlessReviewer", "HumanReviewer", "RunTrace", "ArenaBuilder", "DocEnsurance"}
)
FORBIDDEN_DOCFRAME_EXPORTS = frozenset({"DocFrame"})
EXPECTED_CHECK_WHEEL_HOOKS = (
    "verify_wheel_typing_marker",
    "verify_installed_public_exports",
    "verify_consumer_mypy",
)
_RELAXATION_TOKENS = (
    "follow_untyped_imports",
    "follow-untyped-imports",
    "ignore_missing_imports",
    "ignore-missing-imports",
)
_CONSUMER_POSITIVE_SNIPPET = (
    "import qb_cubie\n"
    "from qb_cubie import (\n"
    "    ArenaBuilder,\n"
    "    AstLinter,\n"
    "    CstLinter,\n"
    "    DocEnsurance,\n"
    "    EBT,\n"
    "    HeadlessReviewer,\n"
    "    HumanReviewer,\n"
    "    MyPy,\n"
    "    Pylint,\n"
    "    PyVenv,\n"
    "    RBT,\n"
    "    Ruff,\n"
    "    RunTrace,\n"
    "    TempFS,\n"
    "    WorldState,\n"
    ")\n"
    "ws: WorldState = WorldState(args=([1, 2],), returns=3)\n"
    "case: EBT = EBT(target=sum, pre=ws, post=ws)\n"
    "trace: RunTrace = case.run()\n"
    "_ok: bool = trace.evaluation\n"
    "_exports = (\n"
    "    ArenaBuilder,\n"
    "    AstLinter,\n"
    "    CstLinter,\n"
    "    DocEnsurance,\n"
    "    HeadlessReviewer,\n"
    "    HumanReviewer,\n"
    "    MyPy,\n"
    "    Pylint,\n"
    "    PyVenv,\n"
    "    RBT,\n"
    "    Ruff,\n"
    "    TempFS,\n"
    "    case,\n"
    "    trace,\n"
    "    _ok,\n"
    ")\n"
)
_CONSUMER_NEGATIVE_SNIPPET = (
    "from qb_cubie import EBT, WorldState\n"
    "case = EBT(target=sum, pre=WorldState(args=([1, 2],)), post=WorldState(returns=3))\n"
    "bad: int = case\n"
)


def _load_check_wheel_module() -> ModuleType:
    """Lazily load scripts/check_wheel.py via stdlib importlib."""
    if not CHECK_WHEEL_PATH.is_file():
        raise FileNotFoundError(f"Missing wheel verification script: {CHECK_WHEEL_PATH}")
    spec = importlib.util.spec_from_file_location("check_wheel_contract_probe", CHECK_WHEEL_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _clean_consumer_env() -> dict[str, str]:
    """Return an isolated environment stripped of Python, MyPy, Pytest, and Cubie overrides."""
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("PYTHON", "MYPY", "PYTEST", "QB_CUBIE_", "CUBIE_"))
    }
    env["PYTHONUTF8"] = "1"
    return env


def _create_pipless_venv(venv_dir: Path) -> tuple[Path, Path]:
    """Create a pipless virtual environment and return (venv_python, purelib_path)."""
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(venv_dir)
    venv_python = venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    purelib_raw = subprocess.check_output(
        [str(venv_python), "-I", "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
        text=True,
        env=_clean_consumer_env(),
        timeout=60,
    ).strip()
    return venv_python, Path(purelib_raw)


def _run_offline_consumer_mypy(
    *,
    work_dir: Path,
    target_python: Path,
    snippet: str,
    cache_name: str,
) -> subprocess.CompletedProcess[str]:
    """Run strict offline mypy against an isolated target venv outside the repository."""
    config_file = work_dir / "consumer_mypy.ini"
    config_file.write_text("[mypy]\n", encoding="utf-8")
    cache_dir = work_dir / cache_name
    return subprocess.run(
        [
            str(sys.executable),
            "-I",
            "-m",
            "mypy",
            "--config-file",
            str(config_file),
            "--cache-dir",
            str(cache_dir),
            "--no-incremental",
            "--python-executable",
            str(target_python),
            "-c",
            snippet,
        ],
        cwd=work_dir,
        env=_clean_consumer_env(),
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )


def _write_synthetic_wheel(path: Path, entries: dict[str, bytes]) -> Path:
    """Create a minimal synthetic wheel ZIP archive with exact member payloads."""
    with zipfile.ZipFile(path, "w") as archive:
        for member_name, payload in entries.items():
            archive.writestr(member_name, payload)
    return path


def _raises_runtime_error_with_py_typed(fn: Callable[[Path], Any], wheel_path: Path) -> bool:
    """Return True iff calling fn(wheel_path) raises RuntimeError mentioning py.typed."""
    try:
        fn(wheel_path)
    except RuntimeError as exc:
        return "py.typed" in str(exc)
    return False


def _has_consecutive_pair(command: list[str], first: str, second: str) -> bool:
    """Return True iff command contains [first, second] as adjacent arguments."""
    return any(
        command[idx] == first and command[idx + 1] == second
        for idx in range(len(command) - 1)
    )


def _has_cli_option(command: list[str], flag: str, value: str) -> bool:
    """Return True iff command passes flag with value via '--flag value' or '--flag=value'."""
    return _has_consecutive_pair(command, flag, value) or f"{flag}={value}" in command


def _execute_probe_snippet(snippet: str) -> bool:
    """Parse and run a Python probe snippet in an isolated child process, returning True on exit 0."""
    ast.parse(snippet)
    result = subprocess.run(
        [sys.executable, "-I", "-c", snippet],
        cwd=PROJECT_ROOT,
        env=_clean_consumer_env(),
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )
    return result.returncode == 0


def _inspect_mp1_py_typed_marker(marker_path: Path) -> dict[str, bool]:
    """Evaluate M-P1: src/qb_cubie/py.typed exists as a regular, non-symlink 0-byte file."""
    exists = marker_path.exists()
    is_regular_file = exists and marker_path.is_file() and not marker_path.is_symlink()
    raw_bytes = marker_path.read_bytes() if is_regular_file else None
    return {
        "marker_exists": exists,
        "marker_is_regular_file": is_regular_file,
        "marker_is_not_directory": not marker_path.is_dir(),
        "marker_is_empty_zero_bytes": raw_bytes == b"",
    }


def _inspect_mp2_pyproject(pyproject_text: str) -> dict[str, bool]:
    """Evaluate M-P2: pyproject.toml declares qb_cubie py.typed package-data and Typing :: Typed."""
    data = tomllib.loads(pyproject_text)
    project = data.get("project", {})
    classifiers = project.get("classifiers", [])
    setuptools_cfg = data.get("tool", {}).get("setuptools", {})
    package_data = setuptools_cfg.get("package-data", {})
    qb_cubie_data = package_data.get("qb_cubie", [])
    return {
        "include_package_data_stays_false": setuptools_cfg.get("include-package-data") is False,
        "qb_cubie_declares_py_typed": isinstance(qb_cubie_data, list) and "py.typed" in qb_cubie_data,
        "no_hyphenated_qb_cubie_typo_key": "qb-cubie" not in package_data,
        "declares_typing_typed_classifier": isinstance(classifiers, list) and "Typing :: Typed" in classifiers,
    }


def _collect_local_calls(func_node: ast.FunctionDef) -> dict[str, list[int]]:
    """Collect direct call names and source line numbers inside a function definition."""
    calls: dict[str, list[int]] = {}
    for node in ast.walk(func_node):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                calls.setdefault(node.func.id, []).append(node.lineno)
            elif isinstance(node.func, ast.Attribute):
                calls.setdefault(f".{node.func.attr}", []).append(node.lineno)
    return calls


def _collect_reachable_calls_from_main(tree: ast.Module) -> tuple[set[str], dict[str, list[int]]]:
    """Return all function names transitively reachable from main() and direct calls in main()."""
    top_funcs = {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    }
    main_node = top_funcs.get("main")
    if main_node is None:
        return set(), {}
    direct_main_calls = _collect_local_calls(main_node)
    reachable: set[str] = set()
    queue = [name for name in direct_main_calls if not name.startswith(".")]
    while queue:
        current = queue.pop()
        if current in reachable:
            continue
        reachable.add(current)
        callee_node = top_funcs.get(current)
        if callee_node is not None:
            for nested in _collect_local_calls(callee_node):
                if not nested.startswith(".") and nested not in reachable:
                    queue.append(nested)
    return reachable, direct_main_calls


def _imported_top_level_modules(tree: ast.Module) -> set[str]:
    """Extract all top-level imported module names from a parsed Python module."""
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name.split(".", maxsplit=1)[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module is not None:
            modules.add(node.module.split(".", maxsplit=1)[0])
    return modules


# ======================================================================================================================
# M-P1..M-P7: Deterministic RED PEP-561 packaging & consumer smoke contracts (BUG-012)
# ======================================================================================================================


def test_ebt_mp1_py_typed_marker_exists_and_is_empty() -> None:
    """Mutant M-P1: src/qb_cubie/py.typed should exist as a regular 0-byte PEP-561 marker file."""

    def inspect_marker() -> dict[str, bool]:
        return _inspect_mp1_py_typed_marker(PY_TYPED_PATH)

    EBT(
        target=inspect_marker,
        post=WorldState(
            returns={
                "marker_exists": True,
                "marker_is_regular_file": True,
                "marker_is_not_directory": True,
                "marker_is_empty_zero_bytes": True,
            }
        ),
        custom_id="bug012_mp1_py_typed_marker_empty",
    ).run()


def test_ebt_mp2_pyproject_declares_pep561_package_data_and_classifier() -> None:
    """Mutant M-P2: pyproject.toml should include qb_cubie py.typed package-data and Typing :: Typed."""

    def inspect_pyproject() -> dict[str, bool]:
        return _inspect_mp2_pyproject(PYPROJECT_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_pyproject,
        post=WorldState(
            returns={
                "include_package_data_stays_false": True,
                "qb_cubie_declares_py_typed": True,
                "no_hyphenated_qb_cubie_typo_key": True,
                "declares_typing_typed_classifier": True,
            }
        ),
        custom_id="bug012_mp2_pyproject_package_data_and_classifier",
    ).run()


def test_ebt_mp3_check_wheel_zip_validator_enforces_empty_py_typed(tmp_path: Path) -> None:
    """Mutant M-P3: verify_wheel_typing_marker should accept 0-byte qb_cubie/py.typed and reject defects."""

    def inspect_zip_validator() -> dict[str, bool]:
        mod = _load_check_wheel_module()
        validator = getattr(mod, "verify_wheel_typing_marker", None)
        if not callable(validator):
            return {
                "has_verify_wheel_typing_marker": False,
                "accepts_empty_py_typed": False,
                "rejects_missing_py_typed": False,
                "rejects_partial_py_typed": False,
                "rejects_whitespace_py_typed": False,
                "rejects_nested_only_py_typed": False,
            }

        valid_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-valid.whl",
            {"qb_cubie/__init__.py": b"", "qb_cubie/py.typed": b""},
        )
        missing_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing.whl",
            {"qb_cubie/__init__.py": b""},
        )
        partial_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-partial.whl",
            {"qb_cubie/__init__.py": b"", "qb_cubie/py.typed": b"partial\n"},
        )
        whitespace_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-whitespace.whl",
            {"qb_cubie/__init__.py": b"", "qb_cubie/py.typed": b"\n"},
        )
        nested_only_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-nested.whl",
            {"qb_cubie/__init__.py": b"", "qb_cubie/core/py.typed": b""},
        )

        try:
            validator(valid_wheel)
            accepts_empty = True
        except (RuntimeError, OSError, zipfile.BadZipFile, KeyError, ValueError):
            accepts_empty = False

        return {
            "has_verify_wheel_typing_marker": True,
            "accepts_empty_py_typed": accepts_empty,
            "rejects_missing_py_typed": _raises_runtime_error_with_py_typed(validator, missing_wheel),
            "rejects_partial_py_typed": _raises_runtime_error_with_py_typed(validator, partial_wheel),
            "rejects_whitespace_py_typed": _raises_runtime_error_with_py_typed(validator, whitespace_wheel),
            "rejects_nested_only_py_typed": _raises_runtime_error_with_py_typed(validator, nested_only_wheel),
        }

    EBT(
        target=inspect_zip_validator,
        post=WorldState(
            returns={
                "has_verify_wheel_typing_marker": True,
                "accepts_empty_py_typed": True,
                "rejects_missing_py_typed": True,
                "rejects_partial_py_typed": True,
                "rejects_whitespace_py_typed": True,
                "rejects_nested_only_py_typed": True,
            }
        ),
        custom_id="bug012_mp3_wheel_zip_typing_marker_validator",
    ).run()


def test_ebt_mp4_public_base_exports_contract_matches_current_init() -> None:
    """Mutant M-P4: check_wheel should define a forward-compatible public base-export contract from __init__."""

    def inspect_public_exports_contract() -> dict[str, bool]:
        mod = _load_check_wheel_module()
        required = getattr(mod, "REQUIRED_PUBLIC_BASE_EXPORTS", None)
        build_probe = getattr(mod, "build_public_exports_probe", None)
        verify_exports = getattr(mod, "verify_installed_public_exports", None)
        consumer_snippet = getattr(mod, "_CONSUMER_EXPORTS_SNIPPET", None)

        required_tuple: tuple[str, ...] = (
            tuple(name for name in required if isinstance(name, str) and bool(name))
            if isinstance(required, tuple)
            else ()
        )
        is_str_tuple = isinstance(required, tuple) and len(required_tuple) == len(required)
        required_set = set(required_tuple)
        current_all = set(qb_cubie.__all__)
        snippet_covers_run6 = (
            isinstance(consumer_snippet, str)
            and all(name in consumer_snippet for name in RUN6_REQUIRED_EXPORTS)
            and ".run()" in consumer_snippet
        )

        probe_passes = False
        probe_rejects_missing = False
        probe_rejects_non_all = False
        probe_allows_subset = False
        if callable(build_probe):
            default_snippet = build_probe()
            missing_snippet = build_probe(("EBT", "__missing_export_mutant__"))
            non_all_snippet = build_probe(("EBT", "__name__"))
            subset_snippet = build_probe(("EBT", "WorldState"))
            if all(
                isinstance(code, str) and bool(code.strip())
                for code in (default_snippet, missing_snippet, non_all_snippet, subset_snippet)
            ):
                probe_passes = _execute_probe_snippet(default_snippet)
                probe_rejects_missing = not _execute_probe_snippet(missing_snippet)
                probe_rejects_non_all = not _execute_probe_snippet(non_all_snippet)
                probe_allows_subset = _execute_probe_snippet(subset_snippet)

        return {
            "has_required_exports_tuple": is_str_tuple,
            "has_no_duplicate_exports": is_str_tuple and len(required_tuple) == len(required_set),
            "has_at_least_twenty_exports": len(required_tuple) >= 20,
            "contains_core_required_symbols": CORE_REQUIRED_EXPORTS.issubset(required_set),
            "contains_run6_required_symbols": RUN6_REQUIRED_EXPORTS.issubset(required_set),
            "forbids_docframe_export": required_set.isdisjoint(FORBIDDEN_DOCFRAME_EXPORTS),
            "consumer_snippet_covers_run6_exports_and_run_trace": snippet_covers_run6,
            "all_exports_in_current_init_all": is_str_tuple and required_set.issubset(current_all),
            "all_exports_resolvable_on_qb_cubie": is_str_tuple
            and all(hasattr(qb_cubie, name) for name in required_tuple),
            "has_verify_installed_public_exports": callable(verify_exports),
            "has_build_public_exports_probe": callable(build_probe),
            "probe_passes_on_current_qb_cubie": probe_passes,
            "probe_rejects_missing_export": probe_rejects_missing,
            "probe_rejects_non_all_attribute": probe_rejects_non_all,
            "probe_is_forward_compatible_with_subset": probe_allows_subset,
        }

    EBT(
        target=inspect_public_exports_contract,
        post=WorldState(
            returns={
                "has_required_exports_tuple": True,
                "has_no_duplicate_exports": True,
                "has_at_least_twenty_exports": True,
                "contains_core_required_symbols": True,
                "contains_run6_required_symbols": True,
                "forbids_docframe_export": True,
                "consumer_snippet_covers_run6_exports_and_run_trace": True,
                "all_exports_in_current_init_all": True,
                "all_exports_resolvable_on_qb_cubie": True,
                "has_verify_installed_public_exports": True,
                "has_build_public_exports_probe": True,
                "probe_passes_on_current_qb_cubie": True,
                "probe_rejects_missing_export": True,
                "probe_rejects_non_all_attribute": True,
                "probe_is_forward_compatible_with_subset": True,
            }
        ),
        custom_id="bug012_mp4_public_base_exports_contract",
    ).run()


def test_ebt_mp5_consumer_mypy_command_is_cross_platform_and_strict(tmp_path: Path) -> None:
    """Mutant M-P5: consumer mypy should avoid /dev/null and untyped relaxation, and catch untyped/Any mutants."""

    def inspect_consumer_mypy_contract() -> dict[str, bool]:
        source = CHECK_WHEEL_PATH.read_text(encoding="utf-8")
        mod = _load_check_wheel_module()
        build_cmd = getattr(mod, "build_consumer_mypy_command", None)
        verify_mypy = getattr(mod, "verify_consumer_mypy", None)

        source_clean = "/dev/null" not in source and all(token not in source for token in _RELAXATION_TOKENS)
        if not callable(build_cmd) or not callable(verify_mypy):
            return {
                "has_build_consumer_mypy_command": callable(build_cmd),
                "has_verify_consumer_mypy": callable(verify_mypy),
                "source_avoids_dev_null_and_relaxation": source_clean,
                "uses_isolated_python_mypy_module": False,
                "passes_explicit_config_file": False,
                "passes_explicit_cache_dir": False,
                "disables_incremental_cache": False,
                "passes_inline_snippet": False,
                "omits_python_executable_by_default": False,
                "supports_optional_target_python": False,
                "command_has_no_dev_null_or_relaxation": False,
                "verify_rejects_missing_py_typed": False,
                "verify_writes_minimal_strict_consumer_ini": False,
                "verify_rejects_any_typed_ebt_mutant": False,
            }

        sample_python = tmp_path / "venv" / "bin" / "python"
        sample_config = tmp_path / "consumer_mypy.ini"
        sample_cache = tmp_path / "mypy-consumer-cache"
        sample_target = tmp_path / "target" / "bin" / "python"
        snippet = "import qb_cubie"

        cmd_default = build_cmd(
            sample_python,
            config_file=sample_config,
            cache_dir=sample_cache,
            snippet=snippet,
        )
        cmd_with_target = build_cmd(
            sample_python,
            config_file=sample_config,
            cache_dir=sample_cache,
            snippet=snippet,
            target_python=sample_target,
        )

        # Synthetic pipless venv 1: qb_cubie WITHOUT py.typed should fail in verify_consumer_mypy.
        vpy_missing, purelib_missing = _create_pipless_venv(tmp_path / "venv-missing-marker")
        pkg_missing = purelib_missing / "qb_cubie"
        pkg_missing.mkdir(parents=True, exist_ok=True)
        (pkg_missing / "__init__.py").write_text("VALUE: int = 1\n", encoding="utf-8")
        work_missing = tmp_path / "work-missing-marker"
        work_missing.mkdir(parents=True, exist_ok=True)
        try:
            verify_mypy(
                Path(sys.executable),
                work_dir=work_missing,
                env=_clean_consumer_env(),
                target_python=vpy_missing,
            )
            rejects_missing_marker = False
        except RuntimeError as exc:
            rejects_missing_marker = bool(str(exc).strip())

        ini_path = work_missing / "consumer_mypy.ini"
        ini_text = ini_path.read_text(encoding="utf-8") if ini_path.is_file() else ""
        writes_minimal_ini = (
            ini_path.is_file()
            and "[mypy]" in ini_text
            and all(token not in ini_text for token in _RELAXATION_TOKENS)
        )

        # Synthetic pipless venv 2: Any-typed qb_cubie WITH empty py.typed defeats positive checks
        # but should be caught by the negative [assignment] counter-probe inside verify_consumer_mypy.
        vpy_any, purelib_any = _create_pipless_venv(tmp_path / "venv-any-mutant")
        pkg_any = purelib_any / "qb_cubie"
        pkg_any.mkdir(parents=True, exist_ok=True)
        (pkg_any / "__init__.py").write_text(
            "from typing import Any\ndef __getattr__(name: str) -> Any: ...\n",
            encoding="utf-8",
        )
        (pkg_any / "py.typed").write_bytes(b"")
        work_any = tmp_path / "work-any-mutant"
        work_any.mkdir(parents=True, exist_ok=True)
        try:
            verify_mypy(
                Path(sys.executable),
                work_dir=work_any,
                env=_clean_consumer_env(),
                target_python=vpy_any,
            )
            rejects_any_mutant = False
        except RuntimeError as exc:
            rejects_any_mutant = bool(str(exc).strip())

        combined_args = cmd_default + cmd_with_target
        return {
            "has_build_consumer_mypy_command": True,
            "has_verify_consumer_mypy": True,
            "source_avoids_dev_null_and_relaxation": source_clean,
            "uses_isolated_python_mypy_module": (
                len(cmd_default) >= 4
                and cmd_default[0] == str(sample_python)
                and "-I" in cmd_default
                and _has_consecutive_pair(cmd_default, "-m", "mypy")
            ),
            "passes_explicit_config_file": _has_cli_option(cmd_default, "--config-file", str(sample_config)),
            "passes_explicit_cache_dir": _has_cli_option(cmd_default, "--cache-dir", str(sample_cache)),
            "disables_incremental_cache": "--no-incremental" in cmd_default,
            "passes_inline_snippet": _has_consecutive_pair(cmd_default, "-c", snippet),
            "omits_python_executable_by_default": not any(
                arg == "--python-executable" or arg.startswith("--python-executable=")
                for arg in cmd_default
            ),
            "supports_optional_target_python": _has_cli_option(
                cmd_with_target,
                "--python-executable",
                str(sample_target),
            ),
            "command_has_no_dev_null_or_relaxation": all(
                "/dev/null" not in arg and all(token not in arg for token in _RELAXATION_TOKENS)
                for arg in combined_args
            ),
            "verify_rejects_missing_py_typed": rejects_missing_marker,
            "verify_writes_minimal_strict_consumer_ini": writes_minimal_ini,
            "verify_rejects_any_typed_ebt_mutant": rejects_any_mutant,
        }

    EBT(
        target=inspect_consumer_mypy_contract,
        post=WorldState(
            returns={
                "has_build_consumer_mypy_command": True,
                "has_verify_consumer_mypy": True,
                "source_avoids_dev_null_and_relaxation": True,
                "uses_isolated_python_mypy_module": True,
                "passes_explicit_config_file": True,
                "passes_explicit_cache_dir": True,
                "disables_incremental_cache": True,
                "passes_inline_snippet": True,
                "omits_python_executable_by_default": True,
                "supports_optional_target_python": True,
                "command_has_no_dev_null_or_relaxation": True,
                "verify_rejects_missing_py_typed": True,
                "verify_writes_minimal_strict_consumer_ini": True,
                "verify_rejects_any_typed_ebt_mutant": True,
            }
        ),
        custom_id="bug012_mp5_consumer_mypy_cross_platform_strict",
    ).run()


def test_ebt_mp6_offline_consumer_mypy_accepts_installed_qb_cubie(tmp_path: Path) -> None:
    """Mutant M-P6: offline consumer mypy should accept real qb_cubie exports and catch EBT-to-int assignment."""

    def inspect_offline_consumer_e2e() -> dict[str, bool]:
        venv_python, purelib = _create_pipless_venv(tmp_path / "consumer-venv")
        installed_pkg = purelib / "qb_cubie"
        shutil.copytree(
            SRC_PACKAGE_DIR,
            installed_pkg,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        work_dir = tmp_path / "consumer-work"
        work_dir.mkdir(parents=True, exist_ok=True)
        work_dir_outside_repo = not work_dir.resolve().is_relative_to(PROJECT_ROOT)

        pos = _run_offline_consumer_mypy(
            work_dir=work_dir,
            target_python=venv_python,
            snippet=_CONSUMER_POSITIVE_SNIPPET,
            cache_name="cache-positive",
        )
        neg = _run_offline_consumer_mypy(
            work_dir=work_dir,
            target_python=venv_python,
            snippet=_CONSUMER_NEGATIVE_SNIPPET,
            cache_name="cache-negative",
        )

        mod = _load_check_wheel_module()
        verify_mypy = getattr(mod, "verify_consumer_mypy", None)
        helper_work_dir = tmp_path / "helper-work"
        helper_work_dir.mkdir(parents=True, exist_ok=True)
        helper_passed = False
        if callable(verify_mypy):
            try:
                verify_mypy(
                    Path(sys.executable),
                    work_dir=helper_work_dir,
                    env=_clean_consumer_env(),
                    target_python=venv_python,
                )
                helper_passed = (helper_work_dir / "consumer_mypy.ini").is_file()
            except (RuntimeError, subprocess.SubprocessError, OSError):
                helper_passed = False

        return {
            "work_dir_outside_repo": work_dir_outside_repo,
            "positive_import_and_exports_exit_zero": pos.returncode == 0,
            "positive_check_no_import_untyped": "[import-untyped]" not in pos.stdout,
            "positive_check_clean_stderr": pos.stderr == "",
            "negative_assignment_exit_one": neg.returncode == 1,
            "negative_assignment_reports_assignment_code": "[assignment]" in neg.stdout,
            "negative_assignment_not_import_untyped": "[import-untyped]" not in neg.stdout,
            "check_wheel_verify_consumer_mypy_passes_on_real_package": helper_passed,
        }

    EBT(
        target=inspect_offline_consumer_e2e,
        post=WorldState(
            returns={
                "work_dir_outside_repo": True,
                "positive_import_and_exports_exit_zero": True,
                "positive_check_no_import_untyped": True,
                "positive_check_clean_stderr": True,
                "negative_assignment_exit_one": True,
                "negative_assignment_reports_assignment_code": True,
                "negative_assignment_not_import_untyped": True,
                "check_wheel_verify_consumer_mypy_passes_on_real_package": True,
            }
        ),
        custom_id="bug012_mp6_offline_consumer_mypy_e2e",
    ).run()


def test_ebt_mp7_check_wheel_main_wires_all_consumer_checks() -> None:
    """Mutant M-P7: scripts/check_wheel.py::main should wire all three consumer checks in fail-fast order."""

    def inspect_main_wiring() -> dict[str, bool]:
        source = CHECK_WHEEL_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source)
        mod = _load_check_wheel_module()
        reachable, direct_main_calls = _collect_reachable_calls_from_main(tree)

        defined_hooks = all(callable(getattr(mod, name, None)) for name in EXPECTED_CHECK_WHEEL_HOOKS)
        typing_marker_lines = direct_main_calls.get("verify_wheel_typing_marker", [])
        env_builder_lines = direct_main_calls.get(".EnvBuilder", [])
        typing_before_venv = bool(typing_marker_lines) and bool(env_builder_lines) and (
            min(typing_marker_lines) < min(env_builder_lines)
        )
        imported_modules = _imported_top_level_modules(tree)
        stdlib_only = imported_modules.issubset(sys.stdlib_module_names | {"__future__"})

        return {
            "defines_all_three_consumer_hooks": defined_hooks,
            "main_reaches_verify_wheel_typing_marker": "verify_wheel_typing_marker" in reachable,
            "main_reaches_verify_installed_public_exports": "verify_installed_public_exports" in reachable,
            "main_reaches_verify_consumer_mypy": "verify_consumer_mypy" in reachable,
            "typing_marker_checked_before_venv_creation": typing_before_venv,
            "preserves_build_wheel_environment_hook": callable(getattr(mod, "build_wheel_environment", None))
            and "build_wheel_environment" in reachable,
            "script_uses_stdlib_only_imports": stdlib_only,
        }

    EBT(
        target=inspect_main_wiring,
        post=WorldState(
            returns={
                "defines_all_three_consumer_hooks": True,
                "main_reaches_verify_wheel_typing_marker": True,
                "main_reaches_verify_installed_public_exports": True,
                "main_reaches_verify_consumer_mypy": True,
                "typing_marker_checked_before_venv_creation": True,
                "preserves_build_wheel_environment_hook": True,
                "script_uses_stdlib_only_imports": True,
            }
        ),
        custom_id="bug012_mp7_check_wheel_main_wiring",
    ).run()


# ======================================================================================================================
# M-P6 Calibration: Anti-vacuous-pass negative control (GREEN in PHASE_RED and PHASE_GREEN)
# ======================================================================================================================


def test_ebt_mp6_calibration_consumer_mypy_rejects_package_without_py_typed(tmp_path: Path) -> None:
    """Calibration: isolated offline consumer mypy should consistently reject qb_cubie without py.typed."""

    def calibrate_untyped_rejection() -> dict[str, bool]:
        venv_python, purelib = _create_pipless_venv(tmp_path / "calibration-venv")
        installed_pkg = purelib / "qb_cubie"
        shutil.copytree(
            SRC_PACKAGE_DIR,
            installed_pkg,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        (installed_pkg / "py.typed").unlink(missing_ok=True)
        work_dir = tmp_path / "calibration-work"
        work_dir.mkdir(parents=True, exist_ok=True)
        result = _run_offline_consumer_mypy(
            work_dir=work_dir,
            target_python=venv_python,
            snippet="import qb_cubie",
            cache_name="cache-calibration",
        )
        return {
            "work_dir_outside_repo": not work_dir.resolve().is_relative_to(PROJECT_ROOT),
            "marker_absent_in_calibration_venv": not (installed_pkg / "py.typed").exists(),
            "rejects_untyped_import_exit_one": result.returncode == 1,
            "reports_import_untyped_error_code": "[import-untyped]" in result.stdout,
            "stderr_is_clean": result.stderr == "",
        }

    EBT(
        target=calibrate_untyped_rejection,
        post=WorldState(
            returns={
                "work_dir_outside_repo": True,
                "marker_absent_in_calibration_venv": True,
                "rejects_untyped_import_exit_one": True,
                "reports_import_untyped_error_code": True,
                "stderr_is_clean": True,
            }
        ),
        custom_id="bug012_mp6_calibration_untyped_rejected",
    ).run()
