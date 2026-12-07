"""Meta-Gate: Check RUN-3 core wheel slimming and experiments packaging decoupling (E4, M3, H-G1)."""

from __future__ import annotations

import ast
import importlib.util
import os
import re
import subprocess
import sys
import tomllib
import zipfile
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from qb_cubie import EBT, WorldState

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYPROJECT_PATH = PROJECT_ROOT / "pyproject.toml"
EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"
EXPERIMENTS_PYPROJECT_PATH = EXPERIMENTS_DIR / "pyproject.toml"
MANIFEST_PATH = PROJECT_ROOT / "MANIFEST.in"
UV_LOCK_PATH = PROJECT_ROOT / "uv.lock"
CHECK_WHEEL_PATH = PROJECT_ROOT / "scripts" / "check_wheel.py"
BENCHMARKS_WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "benchmarks.yml"
SMOKE_INSTALLED_PATH = PROJECT_ROOT / "tests" / "wheel" / "smoke_installed.py"
FROZEN_ADAPTER_TEST_PATH = PROJECT_ROOT / "tests" / "tests_meta" / "test_frozen_adapter_interpreter.py"
PYTEST_REPORT_TEST_PATH = PROJECT_ROOT / "tests" / "tests_meta" / "test_pytest_report_diagnostics.py"

EXPECTED_CORE_MANIFEST_LINES = frozenset(
    {
        "include scripts/check_wheel.py",
        "include tests/wheel/smoke_installed.py",
        "include tests/wheel/tk_contract.py",
    }
)
FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS = (
    "[benchmarks]",
    "benchmark_installed.py",
    "benchmark_custom_installed.py",
    "benchmark_base_installed.py",
    "benchmark_measurement_installed.py",
    "ollama_agents_installed.py",
    "QB_CUBIE_TEST_WHEEL_SHA256",
)
_FORBIDDEN_BENCHMARKS_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])benchmarks(?![A-Za-z0-9_])")
_REQ_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+")


def _load_check_wheel_module() -> ModuleType:
    """Lazily load scripts/check_wheel.py via stdlib importlib."""
    if not CHECK_WHEEL_PATH.is_file():
        raise FileNotFoundError(f"Missing wheel verification script: {CHECK_WHEEL_PATH}")
    spec = importlib.util.spec_from_file_location("check_wheel_slimming_probe", CHECK_WHEEL_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _requirement_names(requirements: Any) -> set[str]:
    """Extract normalized PEP-503 requirement names from a list of requirement strings."""
    if not isinstance(requirements, list):
        return set()
    names: set[str] = set()
    for item in requirements:
        if isinstance(item, str):
            match = _REQ_NAME_RE.match(item.strip())
            if match is not None:
                names.add(match.group(0).lower().replace("_", "-"))
    return names


def _write_synthetic_wheel(path: Path, entries: dict[str, bytes]) -> Path:
    """Create a minimal synthetic wheel ZIP archive with exact member payloads."""
    with zipfile.ZipFile(path, "w") as archive:
        for member_name, payload in entries.items():
            archive.writestr(member_name, payload)
    return path


def _valid_core_wheel_entries(
    *,
    dist_info: str = "qb_cubie-0.1.5.dist-info",
    top_level_txt: bytes | None = b"qb_cubie\n",
    entry_points_txt: bytes | None = b"[console_scripts]\nqb-cubie = qb_cubie.cli:main\n",
    metadata_txt: bytes | None = (
        b"Metadata-Version: 2.4\n"
        b"Name: qb-cubie\n"
        b"Version: 0.1.5\n"
        b"Provides-Extra: linters\n"
    ),
    extra_entries: dict[str, bytes] | None = None,
    include_qb_cubie: bool = True,
) -> dict[str, bytes]:
    """Build synthetic core wheel ZIP entries with selective overrides for mutant probes."""
    entries: dict[str, bytes] = {}
    if include_qb_cubie:
        entries["qb_cubie/__init__.py"] = b""
        entries["qb_cubie/py.typed"] = b""
    entries[f"{dist_info}/WHEEL"] = b"Wheel-Version: 1.0\nGenerator: synthetic\nRoot-Is-Purelib: true\n"
    if top_level_txt is not None:
        entries[f"{dist_info}/top_level.txt"] = top_level_txt
    if entry_points_txt is not None:
        entries[f"{dist_info}/entry_points.txt"] = entry_points_txt
    if metadata_txt is not None:
        entries[f"{dist_info}/METADATA"] = metadata_txt
    if extra_entries:
        entries.update(extra_entries)
    return entries


def _accepts_wheel(validator: Callable[[Path], Any], wheel_path: Path) -> bool:
    """Return True iff calling validator(wheel_path) completes without raising."""
    try:
        validator(wheel_path)
    except (RuntimeError, OSError, zipfile.BadZipFile, KeyError, ValueError):
        return False
    return True


def _rejects_wheel_with_runtime_error(validator: Callable[[Path], Any], wheel_path: Path) -> bool:
    """Return True iff validator(wheel_path) raises RuntimeError mentioning wheel_path.name."""
    try:
        validator(wheel_path)
    except RuntimeError as exc:
        return wheel_path.name in str(exc) and bool(str(exc).strip())
    return False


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


def _collect_executable_strings(func_node: ast.FunctionDef) -> list[str]:
    """Return string constants inside a function body, excluding a leading docstring."""
    body = func_node.body
    start = 1 if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ) else 0
    strings: list[str] = []
    for stmt in body[start:]:
        for node in ast.walk(stmt):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                strings.append(node.value)
    return strings


def _contains_forbidden_check_wheel_token(text: str) -> bool:
    """Return True if a main() string references the removed benchmarks profile or scripts."""
    return _FORBIDDEN_BENCHMARKS_TOKEN_RE.search(text) is not None or any(
        token in text for token in FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS
    )


def _clean_isolated_env() -> dict[str, str]:
    """Return an environment stripped of Python, Pytest, and Cubie overrides."""
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("PYTHON", "PYTEST", "QB_CUBIE_", "CUBIE_"))
    }
    env["PYTHONUTF8"] = "1"
    return env


def _probe_meta_test_experiments_bootstrap(test_file: Path) -> bool:
    """Check whether a meta-test loads ollama_agents/cubie_benchmarks solely via its own experiments/ bootstrap."""
    probe_code = (
        "import importlib\n"
        "import importlib.machinery\n"
        "import importlib.util\n"
        "import sys\n"
        "from pathlib import Path\n"
        "\n"
        f"experiments_root = Path({str(EXPERIMENTS_DIR.resolve())!r}).resolve()\n"
        f"test_path = Path({str(test_file.resolve())!r}).resolve()\n"
        "sys.path = [\n"
        "    entry for entry in sys.path\n"
        "    if not (entry and Path(entry).resolve().is_relative_to(experiments_root))\n"
        "]\n"
        "for name in list(sys.modules):\n"
        "    if name == 'ollama_agents' or name.startswith('ollama_agents.') or name == 'cubie_benchmarks' or name.startswith('cubie_benchmarks.'):\n"
        "        del sys.modules[name]\n"
        "\n"
        "class _ExperimentsOnlyBlocker:\n"
        "    def find_spec(self, fullname, path=None, target=None):\n"
        "        top = fullname.split('.', 1)[0]\n"
        "        if top not in ('ollama_agents', 'cubie_benchmarks'):\n"
        "            return None\n"
        "        candidates = path if path is not None else sys.path\n"
        "        allowed = [\n"
        "            str(entry) for entry in candidates\n"
        "            if entry and Path(str(entry)).resolve().is_relative_to(experiments_root)\n"
        "        ]\n"
        "        if not allowed:\n"
        "            raise ModuleNotFoundError(f'Blocked site-packages import of {fullname!r}', name=fullname)\n"
        "        spec = importlib.machinery.PathFinder.find_spec(fullname, allowed, target)\n"
        "        if spec is None:\n"
        "            raise ModuleNotFoundError(f'Not found under experiments/: {fullname!r}', name=fullname)\n"
        "        return spec\n"
        "\n"
        "sys.meta_path.insert(0, _ExperimentsOnlyBlocker())\n"
        "for blocked_name in ('ollama_agents', 'cubie_benchmarks'):\n"
        "    try:\n"
        "        importlib.import_module(blocked_name)\n"
        "    except ModuleNotFoundError:\n"
        "        pass\n"
        "    else:\n"
        "        raise SystemExit(f'Blocker failed to block {blocked_name}')\n"
        "\n"
        "spec = importlib.util.spec_from_file_location('isolated_meta_probe', test_path)\n"
        "assert spec is not None and spec.loader is not None\n"
        "module = importlib.util.module_from_spec(spec)\n"
        "sys.modules[spec.name] = module\n"
        "spec.loader.exec_module(module)\n"
        "oa_file = Path(sys.modules['ollama_agents'].__file__).resolve()\n"
        "cb_file = Path(sys.modules['cubie_benchmarks'].__file__).resolve()\n"
        "assert oa_file.is_relative_to(experiments_root / 'ollama-agents'), oa_file\n"
        "assert cb_file.is_relative_to(experiments_root / 'benchmarks'), cb_file\n"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-c", probe_code],
        cwd=PROJECT_ROOT,
        env=_clean_isolated_env(),
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )
    return result.returncode == 0


# ======================================================================================================================
# M-W1..M-W7: Deterministic RED core wheel slimming & decoupling contracts (E4, M3, H-G1)
# ======================================================================================================================


def test_ebt_mw1_root_pyproject_contains_only_qb_cubie_core() -> None:
    """Mutant M-W1: Root pyproject.toml should package exclusively qb_cubie core without experimental artifacts."""

    def inspect_root_pyproject() -> dict[str, bool]:
        data = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
        project = data.get("project", {})
        optional_deps = project.get("optional-dependencies", {})
        scripts = project.get("scripts", {})
        setuptools_cfg = data.get("tool", {}).get("setuptools", {})
        packages_find = setuptools_cfg.get("packages", {}).get("find", {})
        where = packages_find.get("where", [])
        include = packages_find.get("include", [])
        package_dir = setuptools_cfg.get("package-dir", {})
        package_data = setuptools_cfg.get("package-data", {})

        return {
            "optional_deps_keeps_linters": (
                isinstance(optional_deps.get("linters"), list) and bool(optional_deps.get("linters"))
            ),
            "optional_deps_excludes_benchmarks": "benchmarks" not in optional_deps,
            "optional_deps_excludes_swebench": "swebench" not in optional_deps,
            "scripts_contains_only_qb_cubie": (
                set(scripts.keys()) == {"qb-cubie"} and scripts.get("qb-cubie") == "qb_cubie.cli:main"
            ),
            "scripts_excludes_cubie_bench": "cubie-bench" not in scripts,
            "include_package_data_is_false": setuptools_cfg.get("include-package-data") is False,
            "packages_find_where_only_src": where == ["src"],
            "packages_find_include_only_qb_cubie": (
                isinstance(include, list) and set(include) == {"qb_cubie", "qb_cubie.*"}
            ),
            "packages_find_namespaces_false": packages_find.get("namespaces") is False,
            "package_dir_only_src": package_dir == {"": "src"},
            "package_data_only_qb_cubie_py_typed": package_data == {"qb_cubie": ["py.typed"]},
        }

    EBT(
        target=inspect_root_pyproject,
        post=WorldState(
            returns={
                "optional_deps_keeps_linters": True,
                "optional_deps_excludes_benchmarks": True,
                "optional_deps_excludes_swebench": True,
                "scripts_contains_only_qb_cubie": True,
                "scripts_excludes_cubie_bench": True,
                "include_package_data_is_false": True,
                "packages_find_where_only_src": True,
                "packages_find_include_only_qb_cubie": True,
                "packages_find_namespaces_false": True,
                "package_dir_only_src": True,
                "package_data_only_qb_cubie_py_typed": True,
            }
        ),
        custom_id="run3_mw1_root_pyproject_core_only",
    ).run()


def test_ebt_mw2_experiments_pyproject_packages_benchmarks_and_ollama_agents() -> None:
    """Mutant M-W2: experiments/pyproject.toml should define a separate local package backed by real directories."""

    def inspect_experiments_pyproject() -> dict[str, bool]:
        if not EXPERIMENTS_PYPROJECT_PATH.is_file():
            return {
                "experiments_pyproject_exists": False,
                "uses_setuptools_build_meta": False,
                "distinct_experiments_package_name": False,
                "requires_python_313": False,
                "depends_on_qb_cubie": False,
                "depends_on_pytest": False,
                "declares_swebench_pyarrow_extra": False,
                "declares_cubie_bench_script": False,
                "excludes_core_qb_cubie_script": False,
                "include_package_data_is_false": False,
                "packages_find_where_exact": False,
                "packages_find_include_exact": False,
                "packages_find_namespaces_false": False,
                "package_dir_maps_both_packages": False,
                "bench_package_dir_exists_with_init": False,
                "ollama_package_dir_exists_with_init": False,
                "bench_guide_data_exists_on_disk": False,
                "package_data_includes_benchmarks_data": False,
            }

        data = tomllib.loads(EXPERIMENTS_PYPROJECT_PATH.read_text(encoding="utf-8"))
        build_system = data.get("build-system", {})
        project = data.get("project", {})
        dep_names = _requirement_names(project.get("dependencies", []))
        optional_deps = project.get("optional-dependencies", {})
        swebench_names = _requirement_names(optional_deps.get("swebench", []))
        scripts = project.get("scripts", {})
        setuptools_cfg = data.get("tool", {}).get("setuptools", {})
        packages_find = setuptools_cfg.get("packages", {}).get("find", {})
        where = packages_find.get("where", [])
        include = packages_find.get("include", [])
        package_dir = setuptools_cfg.get("package-dir", {})
        package_data = setuptools_cfg.get("package-data", {})

        bench_rel = package_dir.get("cubie_benchmarks")
        ollama_rel = package_dir.get("ollama_agents")
        experiments_root = EXPERIMENTS_DIR.resolve()
        bench_dir = (experiments_root / bench_rel).resolve() if isinstance(bench_rel, str) else None
        ollama_dir = (experiments_root / ollama_rel).resolve() if isinstance(ollama_rel, str) else None
        bench_data = package_data.get("cubie_benchmarks", [])

        return {
            "experiments_pyproject_exists": True,
            "uses_setuptools_build_meta": build_system.get("build-backend") == "setuptools.build_meta",
            "distinct_experiments_package_name": project.get("name") == "qb-cubie-experiments",
            "requires_python_313": (
                isinstance(project.get("requires-python"), str) and ">=3.13" in project["requires-python"]
            ),
            "depends_on_qb_cubie": "qb-cubie" in dep_names,
            "depends_on_pytest": "pytest" in dep_names,
            "declares_swebench_pyarrow_extra": "pyarrow" in swebench_names,
            "declares_cubie_bench_script": scripts.get("cubie-bench") == "cubie_benchmarks.cli:main",
            "excludes_core_qb_cubie_script": "qb-cubie" not in scripts,
            "include_package_data_is_false": setuptools_cfg.get("include-package-data") is False,
            "packages_find_where_exact": (
                isinstance(where, list) and set(where) == {"benchmarks", "ollama-agents"}
            ),
            "packages_find_include_exact": (
                isinstance(include, list)
                and set(include)
                == {"cubie_benchmarks", "cubie_benchmarks.*", "ollama_agents", "ollama_agents.*"}
            ),
            "packages_find_namespaces_false": packages_find.get("namespaces") is False,
            "package_dir_maps_both_packages": (
                isinstance(bench_rel, str)
                and isinstance(ollama_rel, str)
                and set(package_dir.keys()) == {"cubie_benchmarks", "ollama_agents"}
            ),
            "bench_package_dir_exists_with_init": (
                bench_dir is not None
                and bench_dir.is_relative_to(experiments_root)
                and (bench_dir / "__init__.py").is_file()
            ),
            "ollama_package_dir_exists_with_init": (
                ollama_dir is not None
                and ollama_dir.is_relative_to(experiments_root)
                and (ollama_dir / "__init__.py").is_file()
            ),
            "bench_guide_data_exists_on_disk": (
                bench_dir is not None
                and bench_dir.is_relative_to(experiments_root)
                and (bench_dir / "data" / "GUIDE_Benchmarks.md").is_file()
            ),
            "package_data_includes_benchmarks_data": (
                isinstance(bench_data, list) and "data/**/*" in bench_data
            ),
        }

    EBT(
        target=inspect_experiments_pyproject,
        post=WorldState(
            returns={
                "experiments_pyproject_exists": True,
                "uses_setuptools_build_meta": True,
                "distinct_experiments_package_name": True,
                "requires_python_313": True,
                "depends_on_qb_cubie": True,
                "depends_on_pytest": True,
                "declares_swebench_pyarrow_extra": True,
                "declares_cubie_bench_script": True,
                "excludes_core_qb_cubie_script": True,
                "include_package_data_is_false": True,
                "packages_find_where_exact": True,
                "packages_find_include_exact": True,
                "packages_find_namespaces_false": True,
                "package_dir_maps_both_packages": True,
                "bench_package_dir_exists_with_init": True,
                "ollama_package_dir_exists_with_init": True,
                "bench_guide_data_exists_on_disk": True,
                "package_data_includes_benchmarks_data": True,
            }
        ),
        custom_id="run3_mw2_experiments_pyproject_contract",
    ).run()


def test_ebt_mw3_manifest_and_uv_lock_exclude_experiment_packaging() -> None:
    """Mutant M-W3: MANIFEST.in and uv.lock should exclude experiment scripts, fixtures, extras, and pyarrow."""

    def inspect_manifest_and_lock() -> dict[str, bool]:
        manifest_lines = [
            line.strip()
            for line in MANIFEST_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        manifest_set = set(manifest_lines)

        lock_data = tomllib.loads(UV_LOCK_PATH.read_text(encoding="utf-8"))
        packages = lock_data.get("package", [])
        package_names = {pkg.get("name") for pkg in packages if isinstance(pkg, dict)}
        qb_pkg = next(
            (pkg for pkg in packages if isinstance(pkg, dict) and pkg.get("name") == "qb-cubie"),
            None,
        )
        opt_deps = qb_pkg.get("optional-dependencies", {}) if isinstance(qb_pkg, dict) else {}
        metadata = qb_pkg.get("metadata", {}) if isinstance(qb_pkg, dict) else {}
        provides_extras = metadata.get("provides-extras", [])
        requires_dist = metadata.get("requires-dist", [])

        return {
            "manifest_keeps_required_core_entries": EXPECTED_CORE_MANIFEST_LINES.issubset(manifest_set),
            "manifest_has_exact_core_entries": manifest_set == EXPECTED_CORE_MANIFEST_LINES,
            "manifest_excludes_experiment_paths": not any(
                token in line
                for line in manifest_lines
                for token in ("benchmark", "ollama_agents", "experiments")
            ),
            "uv_lock_has_qb_cubie_package": qb_pkg is not None,
            "uv_lock_opt_deps_keeps_linters": "linters" in opt_deps,
            "uv_lock_opt_deps_excludes_benchmarks": "benchmarks" not in opt_deps,
            "uv_lock_opt_deps_excludes_swebench": "swebench" not in opt_deps,
            "uv_lock_provides_extras_keeps_linters": (
                isinstance(provides_extras, list) and "linters" in provides_extras
            ),
            "uv_lock_provides_extras_excludes_benchmarks_swebench": (
                isinstance(provides_extras, list)
                and "benchmarks" not in provides_extras
                and "swebench" not in provides_extras
            ),
            "uv_lock_requires_dist_excludes_pyarrow_and_bench_extras": not any(
                isinstance(entry, dict)
                and (
                    entry.get("name") == "pyarrow"
                    or "benchmarks" in str(entry.get("marker", ""))
                    or "swebench" in str(entry.get("marker", ""))
                )
                for entry in requires_dist
            ),
            "uv_lock_excludes_pyarrow_package": "pyarrow" not in package_names,
        }

    EBT(
        target=inspect_manifest_and_lock,
        post=WorldState(
            returns={
                "manifest_keeps_required_core_entries": True,
                "manifest_has_exact_core_entries": True,
                "manifest_excludes_experiment_paths": True,
                "uv_lock_has_qb_cubie_package": True,
                "uv_lock_opt_deps_keeps_linters": True,
                "uv_lock_opt_deps_excludes_benchmarks": True,
                "uv_lock_opt_deps_excludes_swebench": True,
                "uv_lock_provides_extras_keeps_linters": True,
                "uv_lock_provides_extras_excludes_benchmarks_swebench": True,
                "uv_lock_requires_dist_excludes_pyarrow_and_bench_extras": True,
                "uv_lock_excludes_pyarrow_package": True,
            }
        ),
        custom_id="run3_mw3_manifest_and_uv_lock_core_only",
    ).run()


def test_ebt_mw4_verify_wheel_manifest_enforces_top_level_qb_cubie_only(tmp_path: Path) -> None:
    """Mutant M-W4: verify_wheel_manifest should accept clean core wheels and reject top-level/dist-info defects."""

    def inspect_top_level_manifest_validator() -> dict[str, bool]:
        mod = _load_check_wheel_module()
        validator = getattr(mod, "verify_wheel_manifest", None)
        if not callable(validator):
            return {
                "has_verify_wheel_manifest": False,
                "accepts_valid_core_wheel": False,
                "rejects_ollama_agents_package": False,
                "rejects_cubie_benchmarks_package": False,
                "rejects_rogue_top_level_file": False,
                "rejects_data_scripts_cubie_bench": False,
                "rejects_empty_package_tree_vacuous_wheel": False,
                "rejects_missing_dist_info": False,
                "rejects_duplicate_dist_info": False,
            }

        valid_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-valid.whl",
            _valid_core_wheel_entries(),
        )
        ollama_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-ollama.whl",
            _valid_core_wheel_entries(extra_entries={"ollama_agents/__init__.py": b""}),
        )
        benchmarks_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-benchmarks.whl",
            _valid_core_wheel_entries(extra_entries={"cubie_benchmarks/__init__.py": b""}),
        )
        rogue_file_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-rogue.whl",
            _valid_core_wheel_entries(extra_entries={"rogue.py": b"x = 1\n"}),
        )
        data_script_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-data-script.whl",
            _valid_core_wheel_entries(
                extra_entries={"qb_cubie-0.1.5.data/scripts/cubie-bench": b"#!/usr/bin/env python\n"}
            ),
        )
        empty_pkg_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-empty-pkg.whl",
            _valid_core_wheel_entries(include_qb_cubie=False),
        )
        missing_dist_info_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-no-distinfo.whl",
            {"qb_cubie/__init__.py": b"", "qb_cubie/py.typed": b""},
        )
        duplicate_dist_info_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-dup-distinfo.whl",
            _valid_core_wheel_entries(
                extra_entries={"other_pkg-0.1.0.dist-info/METADATA": b"Name: other-pkg\n"}
            ),
        )

        return {
            "has_verify_wheel_manifest": True,
            "accepts_valid_core_wheel": _accepts_wheel(validator, valid_wheel),
            "rejects_ollama_agents_package": _rejects_wheel_with_runtime_error(validator, ollama_wheel),
            "rejects_cubie_benchmarks_package": _rejects_wheel_with_runtime_error(validator, benchmarks_wheel),
            "rejects_rogue_top_level_file": _rejects_wheel_with_runtime_error(validator, rogue_file_wheel),
            "rejects_data_scripts_cubie_bench": _rejects_wheel_with_runtime_error(validator, data_script_wheel),
            "rejects_empty_package_tree_vacuous_wheel": _rejects_wheel_with_runtime_error(
                validator, empty_pkg_wheel
            ),
            "rejects_missing_dist_info": _rejects_wheel_with_runtime_error(validator, missing_dist_info_wheel),
            "rejects_duplicate_dist_info": _rejects_wheel_with_runtime_error(
                validator, duplicate_dist_info_wheel
            ),
        }

    EBT(
        target=inspect_top_level_manifest_validator,
        post=WorldState(
            returns={
                "has_verify_wheel_manifest": True,
                "accepts_valid_core_wheel": True,
                "rejects_ollama_agents_package": True,
                "rejects_cubie_benchmarks_package": True,
                "rejects_rogue_top_level_file": True,
                "rejects_data_scripts_cubie_bench": True,
                "rejects_empty_package_tree_vacuous_wheel": True,
                "rejects_missing_dist_info": True,
                "rejects_duplicate_dist_info": True,
            }
        ),
        custom_id="run3_mw4_verify_wheel_manifest_top_level",
    ).run()


def test_ebt_mw5_verify_wheel_manifest_validates_entrypoints_metadata_and_top_level(tmp_path: Path) -> None:
    """Mutant M-W5: Check whether verify_wheel_manifest checks entry_points.txt, METADATA extras, and top_level.txt."""

    def inspect_metadata_manifest_validator() -> dict[str, bool]:
        mod = _load_check_wheel_module()
        validator = getattr(mod, "verify_wheel_manifest", None)
        if not callable(validator):
            return {
                "has_verify_wheel_manifest": False,
                "accepts_valid_wheel_without_optional_top_level_txt": False,
                "rejects_cubie_bench_in_entry_points": False,
                "rejects_missing_qb_cubie_in_entry_points": False,
                "rejects_missing_console_scripts_section": False,
                "rejects_missing_entry_points_file": False,
                "rejects_benchmarks_extra_in_metadata": False,
                "rejects_swebench_extra_in_metadata": False,
                "rejects_missing_linters_extra_in_metadata": False,
                "rejects_missing_metadata_file": False,
                "rejects_extra_entry_in_top_level_txt": False,
                "rejects_empty_top_level_txt": False,
            }

        no_top_level_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-no-toplevel.whl",
            _valid_core_wheel_entries(top_level_txt=None),
        )
        cubie_bench_ep_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-cubie-bench-ep.whl",
            _valid_core_wheel_entries(
                entry_points_txt=(
                    b"[console_scripts]\n"
                    b"qb-cubie = qb_cubie.cli:main\n"
                    b"cubie-bench = cubie_benchmarks.cli:main\n"
                )
            ),
        )
        missing_qb_cubie_ep_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing-qb-cubie-ep.whl",
            _valid_core_wheel_entries(entry_points_txt=b"[console_scripts]\n"),
        )
        missing_section_ep_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing-section-ep.whl",
            _valid_core_wheel_entries(entry_points_txt=b"[pytest11]\ndemo = qb_cubie.cli:main\n"),
        )
        missing_ep_file_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing-ep-file.whl",
            _valid_core_wheel_entries(entry_points_txt=None),
        )
        benchmarks_extra_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-benchmarks-extra.whl",
            _valid_core_wheel_entries(
                metadata_txt=(
                    b"Metadata-Version: 2.4\n"
                    b"Name: qb-cubie\n"
                    b"Version: 0.1.5\n"
                    b"Provides-Extra: linters\n"
                    b"Provides-Extra: benchmarks\n"
                )
            ),
        )
        swebench_extra_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-swebench-extra.whl",
            _valid_core_wheel_entries(
                metadata_txt=(
                    b"Metadata-Version: 2.4\n"
                    b"Name: qb-cubie\n"
                    b"Version: 0.1.5\n"
                    b"Provides-Extra: linters\n"
                    b"Provides-Extra: swebench\n"
                )
            ),
        )
        missing_linters_extra_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing-linters-extra.whl",
            _valid_core_wheel_entries(
                metadata_txt=(
                    b"Metadata-Version: 2.4\n"
                    b"Name: qb-cubie\n"
                    b"Version: 0.1.5\n"
                )
            ),
        )
        missing_metadata_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-missing-metadata.whl",
            _valid_core_wheel_entries(metadata_txt=None),
        )
        extra_top_level_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-extra-toplevel.whl",
            _valid_core_wheel_entries(top_level_txt=b"qb_cubie\nollama_agents\n"),
        )
        empty_top_level_wheel = _write_synthetic_wheel(
            tmp_path / "qb_cubie-0.1.5-empty-toplevel.whl",
            _valid_core_wheel_entries(top_level_txt=b"\n"),
        )

        return {
            "has_verify_wheel_manifest": True,
            "accepts_valid_wheel_without_optional_top_level_txt": _accepts_wheel(
                validator, no_top_level_wheel
            ),
            "rejects_cubie_bench_in_entry_points": _rejects_wheel_with_runtime_error(
                validator, cubie_bench_ep_wheel
            ),
            "rejects_missing_qb_cubie_in_entry_points": _rejects_wheel_with_runtime_error(
                validator, missing_qb_cubie_ep_wheel
            ),
            "rejects_missing_console_scripts_section": _rejects_wheel_with_runtime_error(
                validator, missing_section_ep_wheel
            ),
            "rejects_missing_entry_points_file": _rejects_wheel_with_runtime_error(
                validator, missing_ep_file_wheel
            ),
            "rejects_benchmarks_extra_in_metadata": _rejects_wheel_with_runtime_error(
                validator, benchmarks_extra_wheel
            ),
            "rejects_swebench_extra_in_metadata": _rejects_wheel_with_runtime_error(
                validator, swebench_extra_wheel
            ),
            "rejects_missing_linters_extra_in_metadata": _rejects_wheel_with_runtime_error(
                validator, missing_linters_extra_wheel
            ),
            "rejects_missing_metadata_file": _rejects_wheel_with_runtime_error(
                validator, missing_metadata_wheel
            ),
            "rejects_extra_entry_in_top_level_txt": _rejects_wheel_with_runtime_error(
                validator, extra_top_level_wheel
            ),
            "rejects_empty_top_level_txt": _rejects_wheel_with_runtime_error(
                validator, empty_top_level_wheel
            ),
        }

    EBT(
        target=inspect_metadata_manifest_validator,
        post=WorldState(
            returns={
                "has_verify_wheel_manifest": True,
                "accepts_valid_wheel_without_optional_top_level_txt": True,
                "rejects_cubie_bench_in_entry_points": True,
                "rejects_missing_qb_cubie_in_entry_points": True,
                "rejects_missing_console_scripts_section": True,
                "rejects_missing_entry_points_file": True,
                "rejects_benchmarks_extra_in_metadata": True,
                "rejects_swebench_extra_in_metadata": True,
                "rejects_missing_linters_extra_in_metadata": True,
                "rejects_missing_metadata_file": True,
                "rejects_extra_entry_in_top_level_txt": True,
                "rejects_empty_top_level_txt": True,
            }
        ),
        custom_id="run3_mw5_verify_wheel_manifest_entrypoints_metadata_top_level",
    ).run()


def test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile() -> None:
    """Mutant M-W6: scripts/check_wheel.py::main should wire verify_wheel_manifest fail-fast and drop benchmarks."""

    def inspect_check_wheel_main() -> dict[str, bool]:
        source = CHECK_WHEEL_PATH.read_text(encoding="utf-8")
        tree = ast.parse(source)
        mod = _load_check_wheel_module()
        reachable, direct_main_calls = _collect_reachable_calls_from_main(tree)

        main_node = next(
            (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main"),
            None,
        )
        main_strings = _collect_executable_strings(main_node) if main_node is not None else []
        find_spec_probes = [text for text in main_strings if "find_spec" in text]

        manifest_lines = direct_main_calls.get("verify_wheel_manifest", [])
        env_builder_lines = direct_main_calls.get(".EnvBuilder", [])
        manifest_before_venv = bool(manifest_lines) and bool(env_builder_lines) and (
            min(manifest_lines) < min(env_builder_lines)
        )
        imported_modules = _imported_top_level_modules(tree)

        return {
            "defines_verify_wheel_manifest": callable(getattr(mod, "verify_wheel_manifest", None)),
            "main_reaches_verify_wheel_manifest": "verify_wheel_manifest" in reachable,
            "manifest_checked_before_venv_creation": manifest_before_venv,
            "script_uses_stdlib_only_imports": imported_modules.issubset(
                sys.stdlib_module_names | {"__future__"}
            ),
            "script_drops_unused_hashlib_import": "hashlib" not in imported_modules,
            "main_excludes_benchmark_profile_and_scripts": not any(
                _contains_forbidden_check_wheel_token(text) for text in main_strings
            ),
            "main_does_not_copy_experiments_phase3_fixture": not any(
                "experiments" in text or "phase3" in text for text in main_strings
            ),
            "main_references_only_core_wheel_tests": (
                "smoke_installed.py" in main_strings and "tk_contract.py" in main_strings
            ),
            "main_checks_core_and_linters_profiles": (
                "core" in main_strings and "linters" in main_strings
            ),
            "main_core_venv_probe_forbids_experiment_packages": any(
                "ollama_agents" in probe and "cubie_benchmarks" in probe
                for probe in find_spec_probes
            ),
            "main_core_venv_probe_forbids_cubie_bench_script": any(
                "cubie-bench" in text for text in main_strings
            ),
        }

    EBT(
        target=inspect_check_wheel_main,
        post=WorldState(
            returns={
                "defines_verify_wheel_manifest": True,
                "main_reaches_verify_wheel_manifest": True,
                "manifest_checked_before_venv_creation": True,
                "script_uses_stdlib_only_imports": True,
                "script_drops_unused_hashlib_import": True,
                "main_excludes_benchmark_profile_and_scripts": True,
                "main_does_not_copy_experiments_phase3_fixture": True,
                "main_references_only_core_wheel_tests": True,
                "main_checks_core_and_linters_profiles": True,
                "main_core_venv_probe_forbids_experiment_packages": True,
                "main_core_venv_probe_forbids_cubie_bench_script": True,
            }
        ),
        custom_id="run3_mw6_check_wheel_main_wiring_and_core_profiles",
    ).run()


def test_ebt_mw7_benchmarks_workflow_installs_local_experiments_package() -> None:
    """Mutant M-W7: .github/workflows/benchmarks.yml should install ./experiments with --no-deps before cubie-bench."""

    def inspect_benchmarks_workflow() -> dict[str, bool]:
        if not BENCHMARKS_WORKFLOW_PATH.is_file():
            return {
                "workflow_exists": False,
                "syncs_locked_dev_environment": False,
                "installs_local_experiments_editable_no_deps": False,
                "experiments_install_uses_venv_python": False,
                "experiments_install_after_frozen_wheel_step": False,
                "experiments_install_before_cubie_bench_run": False,
            }

        lines = BENCHMARKS_WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
        sync_idx = next(
            (idx for idx, line in enumerate(lines) if "uv sync --locked --group dev" in line),
            None,
        )
        frozen_wheel_idx = next(
            (idx for idx, line in enumerate(lines) if "Verify and install the frozen wheel" in line),
            None,
        )
        experiments_install_idx = next(
            (
                idx
                for idx, line in enumerate(lines)
                if "uv pip install" in line
                and "--no-deps" in line
                and "-e" in line
                and "./experiments" in line
            ),
            None,
        )
        cubie_bench_idx = next(
            (idx for idx, line in enumerate(lines) if "cubie-bench run-frozen" in line),
            None,
        )
        install_line = lines[experiments_install_idx] if experiments_install_idx is not None else ""

        return {
            "workflow_exists": True,
            "syncs_locked_dev_environment": sync_idx is not None,
            "installs_local_experiments_editable_no_deps": experiments_install_idx is not None,
            "experiments_install_uses_venv_python": (
                "--python" in install_line and ".venv/bin/python" in install_line
            ),
            "experiments_install_after_frozen_wheel_step": (
                frozen_wheel_idx is not None
                and experiments_install_idx is not None
                and experiments_install_idx > frozen_wheel_idx
            ),
            "experiments_install_before_cubie_bench_run": (
                cubie_bench_idx is not None
                and experiments_install_idx is not None
                and experiments_install_idx < cubie_bench_idx
            ),
        }

    EBT(
        target=inspect_benchmarks_workflow,
        post=WorldState(
            returns={
                "workflow_exists": True,
                "syncs_locked_dev_environment": True,
                "installs_local_experiments_editable_no_deps": True,
                "experiments_install_uses_venv_python": True,
                "experiments_install_after_frozen_wheel_step": True,
                "experiments_install_before_cubie_bench_run": True,
            }
        ),
        custom_id="run3_mw7_benchmarks_workflow_installs_experiments",
    ).run()


# ======================================================================================================================
# M-W8 Calibration: Anti-vacuous-pass & bootstrap decoupling check (GREEN in PHASE_RED and PHASE_GREEN)
# ======================================================================================================================


def test_ebt_mw8_calibration_smoke_and_meta_tests_decoupled_from_core_wheel() -> None:
    """Calibration M-W8: Check whether smoke_installed checks core isolation and meta-tests self-bootstrap experiments/."""

    def calibrate_decoupling() -> dict[str, bool]:
        smoke_source = SMOKE_INSTALLED_PATH.read_text(encoding="utf-8")
        smoke_tree = ast.parse(smoke_source)
        smoke_strings: list[str] = []
        for node in smoke_tree.body:
            if isinstance(node, ast.FunctionDef):
                smoke_strings.extend(_collect_executable_strings(node))

        frozen_source = FROZEN_ADAPTER_TEST_PATH.read_text(encoding="utf-8")
        report_source = PYTEST_REPORT_TEST_PATH.read_text(encoding="utf-8")
        meta_sources_clean = all(
            "# type: ignore" not in src and "# noqa" not in src
            for src in (frozen_source, report_source)
        )

        return {
            "smoke_checks_ollama_agents_absent": "ollama_agents" in smoke_strings,
            "smoke_checks_cubie_benchmarks_absent": "cubie_benchmarks" in smoke_strings,
            "smoke_checks_benchmarks_extra_absent": "benchmarks" in smoke_strings,
            "smoke_checks_swebench_extra_absent": "swebench" in smoke_strings,
            "smoke_checks_console_scripts_and_cubie_bench_absent": (
                "console_scripts" in smoke_strings and "cubie-bench" in smoke_strings
            ),
            "meta_tests_have_no_inline_suppressions": meta_sources_clean,
            "frozen_adapter_test_bootstraps_without_site_packages": _probe_meta_test_experiments_bootstrap(
                FROZEN_ADAPTER_TEST_PATH
            ),
            "pytest_report_test_bootstraps_without_site_packages": _probe_meta_test_experiments_bootstrap(
                PYTEST_REPORT_TEST_PATH
            ),
        }

    EBT(
        target=calibrate_decoupling,
        post=WorldState(
            returns={
                "smoke_checks_ollama_agents_absent": True,
                "smoke_checks_cubie_benchmarks_absent": True,
                "smoke_checks_benchmarks_extra_absent": True,
                "smoke_checks_swebench_extra_absent": True,
                "smoke_checks_console_scripts_and_cubie_bench_absent": True,
                "meta_tests_have_no_inline_suppressions": True,
                "frozen_adapter_test_bootstraps_without_site_packages": True,
                "pytest_report_test_bootstraps_without_site_packages": True,
            }
        ),
        custom_id="run3_mw8_calibration_smoke_and_meta_bootstrap",
    ).run()
