"""RED contracts for RUN-6 top-level exports, core symmetry, and lazy DocEnsurance isolation (M-R6-4..M-R6-6)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

import qb_cubie
from qb_cubie import core as qb_cubie_core
from qb_cubie.core.arenas.pyvenv import ArenaBuilder
from qb_cubie.core.protocols import RunTrace
from qb_cubie.core.rbt import RBT, HeadlessReviewer, HumanReviewer
from qb_cubie.core.services.doc_ensurance import DocEnsurance

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RUN6_CORE_SYMBOLS: dict[str, object] = {
    "RBT": RBT,
    "HeadlessReviewer": HeadlessReviewer,
    "HumanReviewer": HumanReviewer,
    "RunTrace": RunTrace,
    "ArenaBuilder": ArenaBuilder,
}
RUN6_TOP_LEVEL_SYMBOLS: dict[str, object] = {
    **RUN6_CORE_SYMBOLS,
    "DocEnsurance": DocEnsurance,
}


def _run_isolated_python(script: str) -> subprocess.CompletedProcess[str]:
    """Execute a short probe script in a fresh Python subprocess inside the repo."""
    return subprocess.run(
        [sys.executable, "-c", script],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_top_level_exports_expose_all_six_run6_symbols_with_exact_identity() -> None:
    """Mutant M-R6-4: qb_cubie.__all__ and attributes should resolve all six RUN-6 symbols to their canonical objects."""
    exported_list = list(qb_cubie.__all__)
    assert len(exported_list) == len(set(exported_list)), "Duplicate entries in qb_cubie.__all__"

    exported_set = set(exported_list)
    for name, expected_obj in RUN6_TOP_LEVEL_SYMBOLS.items():
        assert name in exported_set, f"{name!r} missing from qb_cubie.__all__"
        assert hasattr(qb_cubie, name), f"{name!r} not resolvable on qb_cubie"
        assert getattr(qb_cubie, name) is expected_obj


def test_core_package_exports_five_run6_core_symbols_symmetrically() -> None:
    """Mutant M-R6-4: qb_cubie.core.__all__ and attributes should mirror the five RUN-6 core symbols."""
    exported_list = list(qb_cubie_core.__all__)
    assert len(exported_list) == len(set(exported_list)), "Duplicate entries in qb_cubie.core.__all__"

    exported_set = set(exported_list)
    for name, expected_obj in RUN6_CORE_SYMBOLS.items():
        assert name in exported_set, f"{name!r} missing from qb_cubie.core.__all__"
        assert hasattr(qb_cubie_core, name), f"{name!r} not resolvable on qb_cubie.core"
        assert getattr(qb_cubie_core, name) is expected_obj


def test_importing_qb_cubie_keeps_doc_ensurance_strictly_lazy_with_services_blocked() -> None:
    """Mutant M-R6-5: importing qb_cubie should succeed with services blocked and load zero service or tk modules."""
    expected_top_level = tuple(sorted(RUN6_TOP_LEVEL_SYMBOLS))
    expected_core = tuple(sorted(RUN6_CORE_SYMBOLS))
    probe_script = (
        "import sys\n"
        "BLOCKED = ('qb_cubie.core.services', 'qb_cubie.core.service_core.markdown', 'tkinter')\n"
        "class _Blocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked eager dependency: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _Blocker())\n"
        "import qb_cubie\n"
        f"expected_all = {expected_top_level!r}\n"
        "missing_all = [name for name in expected_all if name not in qb_cubie.__all__]\n"
        "assert not missing_all, f'Missing RUN-6 exports in qb_cubie.__all__: {missing_all!r}'\n"
        f"for core_name in {expected_core!r}:\n"
        "    assert hasattr(qb_cubie, core_name), f'Core export missing: {core_name}'\n"
        "assert 'DocEnsurance' not in qb_cubie.__dict__, 'DocEnsurance must be lazy, not eagerly bound'\n"
        "leaked = [\n"
        "    m for m in sys.modules\n"
        "    if any(m == b or m.startswith(b + '.') for b in BLOCKED)\n"
        "]\n"
        "assert not leaked, f'Eagerly leaked blocked modules on import qb_cubie: {leaked!r}'\n"
    )

    result = _run_isolated_python(probe_script)
    assert result.returncode == 0, f"Lazy top-level import probe failed:\n{result.stdout}\n{result.stderr}"


def test_lazy_doc_ensurance_import_succeeds_with_doc_frame_blocked() -> None:
    """Mutant M-R6-5: from qb_cubie import DocEnsurance should resolve lazily without leaking doc_frame or tkinter."""
    probe_script = (
        "import importlib, sys\n"
        "BLOCKED = ('qb_cubie.core.services.doc_frame', 'tkinter')\n"
        "class _SiblingBlocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked sibling/GUI module: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _SiblingBlocker())\n"
        "import qb_cubie\n"
        "pre_services = [m for m in sys.modules if m == 'qb_cubie.core.services' or m.startswith('qb_cubie.core.services.')]\n"
        "assert not pre_services, f'Services already loaded before accessing DocEnsurance: {pre_services!r}'\n"
        "from qb_cubie import DocEnsurance\n"
        "canonical = importlib.import_module('qb_cubie.core.services.doc_ensurance').DocEnsurance\n"
        "assert DocEnsurance is canonical\n"
        "assert qb_cubie.DocEnsurance is canonical\n"
        "leaked = [\n"
        "    m for m in sys.modules\n"
        "    if any(m == b or m.startswith(b + '.') for b in BLOCKED)\n"
        "]\n"
        "assert not leaked, f'Leaked doc_frame or tkinter on DocEnsurance import: {leaked!r}'\n"
    )

    result = _run_isolated_python(probe_script)
    assert result.returncode == 0, f"Lazy DocEnsurance probe failed:\n{result.stdout}\n{result.stderr}"


def test_docframe_and_unknown_attributes_are_not_exported_on_qb_cubie() -> None:
    """Mutant M-R6-6 (negative guard): DocFrame and unknown names should stay absent and raise AttributeError."""
    assert "DocFrame" not in qb_cubie.__all__
    assert "DocFrame" not in qb_cubie_core.__all__
    assert not hasattr(qb_cubie, "DocFrame")

    for forbidden_name in ("DocFrame", "__nonexistent_run6_symbol__"):
        with pytest.raises(AttributeError):
            getattr(qb_cubie, forbidden_name)
