"""Meta-contract guarding pytest marker topology, auto-tagging, and Makefile profiles."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Final

import pytest

from tests import conftest as tests_conftest

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
TESTS_ROOT: Final[Path] = PROJECT_ROOT / "tests"
PYPROJECT_PATH: Final[Path] = PROJECT_ROOT / "pyproject.toml"
MAKEFILE_PATH: Final[Path] = PROJECT_ROOT / "Makefile"

SPEED_MARKERS: Final[frozenset[str]] = frozenset({"fast", "slow"})
PRUNED_TEST_DIRS: Final[frozenset[str]] = frozenset({".arenas", "__pycache__"})

EXPECTED_DIRECTORY_SUBSYSTEM_MARKERS: Final[dict[str, tuple[str, ...]]] = {
    "tests/tests_core/tests_ebt/": ("ebt",),
    "tests/tests_core/tests_arenas/": ("arena",),
    "tests/tests_core/tests_multiprocessors/": ("multiprocess",),
    "tests/tests_core/tests_linters/": ("linter",),
    "tests/tests_core/tests_services/": ("services",),
    "tests/tests_core/tests_service_core/": ("services",),
    "tests/tests_user_workflows/": ("workflows",),
    "tests/tests_cli/": ("services", "workflows"),
    "tests/tests_meta/": ("meta",),
}

EXPECTED_SLOW_FILES: Final[tuple[str, ...]] = (
    "tests/tests_core/tests_arenas/test_ebt_resource_limits.py",
    "tests/tests_core/tests_multiprocessors/test_mp_xdist.py",
    "tests/tests_core/tests_linters/test_mypy.py",
    "tests/tests_core/tests_linters/test_linter.py",
    "tests/tests_core/tests_linters/test_linter_ast.py",
    "tests/tests_user_workflows/test_pytest_process.py",
    "tests/tests_user_workflows/test_quality_gate.py",
)

_COLLECTOR_SCRIPT: Final[str] = (
    "import json, pathlib, sys, pytest\n"
    "class _Collector:\n"
    "    def __init__(self):\n"
    "        self.items = {}\n"
    "    @pytest.hookimpl(trylast=True)\n"
    "    def pytest_collection_finish(self, session):\n"
    "        for item in session.items:\n"
    "            self.items[item.nodeid] = sorted({m.name for m in item.iter_markers()})\n"
    "out_path = pathlib.Path(sys.argv[1])\n"
    "cache_dir = pathlib.Path(sys.argv[2])\n"
    "collector = _Collector()\n"
    "code = pytest.main(\n"
    "    ['--collect-only', '-q', '-o', 'addopts=', '-o', f'cache_dir={cache_dir}', 'tests'],\n"
    "    plugins=[collector],\n"
    ")\n"
    "if code != 0:\n"
    "    sys.exit(code)\n"
    "out_path.write_text(json.dumps(collector.items), encoding='utf-8')\n"
)

_MAKEFILE_TARGET_RE: Final[re.Pattern[str]] = re.compile(r"^([a-zA-Z0-9_-]+):")
_MAKEFILE_MARKER_RE: Final[re.Pattern[str]] = re.compile(r"\$\(PYTEST\)[^\n]*\s-m\s+([A-Za-z0-9_]+)\b")


def _registered_pyproject_markers() -> tuple[str, ...]:
    """Read registered pytest marker names from pyproject.toml."""
    data = tomllib.loads(PYPROJECT_PATH.read_text(encoding="utf-8"))
    raw_markers = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("markers", ())
    names = tuple(entry.split(":", 1)[0].strip() for entry in raw_markers if entry.strip())
    assert names, "No pytest markers registered in pyproject.toml."
    return names


def _makefile_marker_profiles() -> dict[str, str]:
    """Extract Makefile test targets that filter pytest by a single marker via -m <marker>."""
    profiles: dict[str, str] = {}
    current_target: str | None = None
    for line in MAKEFILE_PATH.read_text(encoding="utf-8").splitlines():
        target_match = _MAKEFILE_TARGET_RE.match(line)
        if target_match and not line.startswith("."):
            current_target = target_match.group(1)
            continue
        if current_target is not None and line.startswith("\t"):
            marker_match = _MAKEFILE_MARKER_RE.search(line)
            if marker_match:
                profiles[current_target] = marker_match.group(1)
    assert profiles, "No Makefile targets with `-m <marker>` profiles discovered."
    return profiles


def _existing_test_directory_names() -> set[str]:
    """Collect real directory segment names under tests/ while pruning caches and arenas."""
    names: set[str] = set()
    for directory, children, _files in TESTS_ROOT.walk():
        children[:] = [name for name in children if name not in PRUNED_TEST_DIRS]
        for child in children:
            names.add(child)
    return names


@pytest.fixture(scope="module")
def collected_item_markers(tmp_path_factory: pytest.TempPathFactory) -> dict[str, frozenset[str]]:
    """Collect all test items once in a clean subprocess and return each item's resolved markers."""
    work_dir = tmp_path_factory.mktemp("marker_topology")
    out_file = work_dir / "markers.json"
    cache_dir = work_dir / "pytest_cache"
    env = {**os.environ, "PYTEST_ADDOPTS": ""}
    proc = subprocess.run(
        [sys.executable, "-c", _COLLECTOR_SCRIPT, str(out_file), str(cache_dir)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=env,
    )
    assert proc.returncode == 0, f"Marker collection subprocess failed:\n{proc.stdout}\n{proc.stderr}"
    raw_mapping: dict[str, list[str]] = json.loads(out_file.read_text(encoding="utf-8"))
    assert raw_mapping, "Pytest collection returned zero test items."
    return {nodeid: frozenset(markers) for nodeid, markers in raw_mapping.items()}


def test_all_registered_pyproject_markers_collect_at_least_one_test(
    collected_item_markers: dict[str, frozenset[str]],
) -> None:
    """Every marker registered in pyproject.toml must match at least one collected test."""
    registered = _registered_pyproject_markers()
    counts = {
        marker: sum(1 for item_markers in collected_item_markers.values() if marker in item_markers)
        for marker in registered
    }
    empty = [marker for marker, count in counts.items() if count == 0]
    assert empty == [], f"Registered markers with 0 collected tests: {empty} (counts={counts})"


def test_all_makefile_marker_profiles_collect_at_least_one_test(
    collected_item_markers: dict[str, frozenset[str]],
) -> None:
    """Every Makefile -m <marker> profile must reference a registered marker with > 0 tests."""
    registered = set(_registered_pyproject_markers())
    profiles = _makefile_marker_profiles()
    unregistered = {
        target: marker for target, marker in profiles.items() if marker not in registered
    }
    assert unregistered == {}, f"Makefile profiles reference unregistered markers: {unregistered}"

    empty_profiles = [
        f"{target} (-m {marker})"
        for target, marker in profiles.items()
        if not any(marker in item_markers for item_markers in collected_item_markers.values())
    ]
    assert empty_profiles == [], f"Makefile profiles collecting 0 tests: {empty_profiles}"


def test_conftest_dir_and_file_markers_match_real_paths() -> None:
    """Every DIR_MARKERS segment and FILE_MARKERS relative path in tests/conftest.py must exist."""
    registered = set(_registered_pyproject_markers())
    assert tests_conftest.DIR_MARKERS, "tests.conftest.DIR_MARKERS must not be empty."
    assert tests_conftest.FILE_MARKERS, "tests.conftest.FILE_MARKERS must not be empty."

    existing_dirs = _existing_test_directory_names()
    missing_dirs = sorted(
        segment for segment in tests_conftest.DIR_MARKERS if segment not in existing_dirs
    )
    assert missing_dirs == [], f"Stale DIR_MARKERS entries not found under tests/: {missing_dirs}"

    missing_files = sorted(
        rel_path
        for rel_path in tests_conftest.FILE_MARKERS
        if not (TESTS_ROOT / rel_path).is_file()
    )
    assert missing_files == [], f"Stale FILE_MARKERS paths not found under tests/: {missing_files}"

    unknown_markers: list[str] = []
    for source_name, table in (
        ("DIR_MARKERS", tests_conftest.DIR_MARKERS),
        ("FILE_MARKERS", tests_conftest.FILE_MARKERS),
    ):
        for key, marker_tuple in table.items():
            for marker in marker_tuple:
                if marker not in registered:
                    unknown_markers.append(f"{source_name}[{key!r}] -> {marker!r}")
    assert unknown_markers == [], f"Unregistered markers in tests/conftest.py: {unknown_markers}"


def test_every_collected_item_has_speed_and_category_marker(
    collected_item_markers: dict[str, frozenset[str]],
) -> None:
    """Every collected test must carry exactly one speed marker (fast/slow) and >= 1 category marker."""
    category_markers = set(_registered_pyproject_markers()) - SPEED_MARKERS
    bad_speed: list[str] = []
    missing_category: list[str] = []

    for nodeid, markers in sorted(collected_item_markers.items()):
        speed = markers & SPEED_MARKERS
        if len(speed) != 1:
            bad_speed.append(f"{nodeid}: speed={sorted(speed)}")
        if not (markers & category_markers):
            missing_category.append(nodeid)

    assert bad_speed == [], (
        f"Tests with missing or conflicting fast/slow markers ({len(bad_speed)}):\n"
        + "\n".join(bad_speed[:20])
    )
    assert missing_category == [], (
        f"Tests without any subsystem/category marker ({len(missing_category)}):\n"
        + "\n".join(missing_category[:20])
    )


def test_subsystem_directories_assign_expected_markers(
    collected_item_markers: dict[str, frozenset[str]],
) -> None:
    """Every test inside a subsystem directory must carry its expected subsystem marker(s)."""
    missing_assignments: list[str] = []
    for prefix, expected_markers in EXPECTED_DIRECTORY_SUBSYSTEM_MARKERS.items():
        matching_nodes = [nodeid for nodeid in collected_item_markers if nodeid.startswith(prefix)]
        assert matching_nodes, f"Expected at least one collected test under {prefix!r}."
        for nodeid in matching_nodes:
            item_markers = collected_item_markers[nodeid]
            missing = [marker for marker in expected_markers if marker not in item_markers]
            if missing:
                missing_assignments.append(f"{nodeid}: missing {missing}")
    assert missing_assignments == [], (
        f"Directory auto-tagging gaps ({len(missing_assignments)}):\n"
        + "\n".join(missing_assignments[:20])
    )


def test_heavy_test_modules_are_marked_slow(
    collected_item_markers: dict[str, frozenset[str]],
) -> None:
    """Known subprocess/timeout/scaling heavy modules must be excluded from the fast default."""
    unmarked_slow: list[str] = []
    for rel_file in EXPECTED_SLOW_FILES:
        matching_nodes = [
            nodeid for nodeid in collected_item_markers if nodeid.startswith(rel_file + "::")
        ]
        assert matching_nodes, f"Expected at least one collected test in {rel_file!r}."
        for nodeid in matching_nodes:
            if "slow" not in collected_item_markers[nodeid]:
                unmarked_slow.append(nodeid)
    assert unmarked_slow == [], (
        f"Heavy tests leaking into fast default ({len(unmarked_slow)}):\n"
        + "\n".join(unmarked_slow[:20])
    )
