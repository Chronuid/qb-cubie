"""RED contracts for central symbol-scoped LintWaiver, AST resolution, stale detection, and MyPy SSOT (RUN-2)."""

from __future__ import annotations

import dataclasses
import importlib
import inspect
import subprocess
import sys
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from qb_cubie import (
    EBT,
    AstLinter,
    LinterDiagnostic,
    NoInlineSuppressionRule,
    Ruff,
    SourceLinter,
    WorldState,
)

pytestmark = pytest.mark.linter

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _load_symbol(module_name: str, symbol_name: str) -> Any:
    """Dynamically resolve a symbol so PHASE_RED stays free of inline suppressions."""
    module = importlib.import_module(module_name)
    if not hasattr(module, symbol_name):
        raise AssertionError(f"Expected symbol '{symbol_name}' in '{module_name}'.")
    return getattr(module, symbol_name)


def _load_waiver_api() -> tuple[Any, str]:
    """Load LintWaiver and STALE_WAIVER_RULE_ID from qb_cubie.core.linters.waivers."""
    waiver_cls = _load_symbol("qb_cubie.core.linters.waivers", "LintWaiver")
    stale_id = _load_symbol("qb_cubie.core.linters.waivers", "STALE_WAIVER_RULE_ID")
    return waiver_cls, stale_id


def _build_ast_linter(*linters: Any, **kwargs: Any) -> Any:
    """Construct AstLinter dynamically so additive keyword arguments type-check in PHASE_RED."""
    linter_cls: Any = AstLinter
    return linter_cls(*linters, **kwargs)


def _ruff_ble_s102() -> Ruff:
    """Build an isolated Ruff backend selecting BLE001 and S102."""
    return Ruff(select=("E4", "E7", "E9", "F", "BLE001", "S102", "B010"), isolated=True)


class _StubLinter:
    """Minimal Linter protocol backend returning predetermined diagnostics."""

    def __init__(self, name: str, diagnostics: Sequence[LinterDiagnostic]) -> None:
        self._name = name
        self._diagnostics = list(diagnostics)
        self.excludes: list[str] = []

    @property
    def name(self) -> str:
        """Return configured stub linter name."""
        return self._name

    def register_excludes(self, excludes: list[str]) -> None:
        """Record registered excludes to satisfy the Linter protocol."""
        self.excludes.extend(excludes)

    def check(self, target: str | Path) -> list[LinterDiagnostic]:
        """Return a fresh copy of the configured diagnostics."""
        _ = target
        return list(self._diagnostics)


def _diag(
    file_path: str,
    line: int,
    *,
    rule_id: str = "BLE001",
    linter_name: str = "Ruff",
    message: str = "Synthetic diagnostic",
) -> LinterDiagnostic:
    """Construct a minimal LinterDiagnostic for deterministic waiver unit tests."""
    return LinterDiagnostic(
        file_path=file_path,
        linter_name=linter_name,
        rule_id=rule_id,
        line=line,
        column=1,
        message=message,
        severity="error",
    )


# ======================================================================================================================
# 1. PUBLIC EXPORT SYMMETRY, STDLIB ISOLATION & BACKWARD COMPATIBILITY (M12, E1, H5)
# ======================================================================================================================


def test_lint_waiver_exports_and_stdlib_isolation() -> None:
    """Mutant M12: LintWaiver & STALE_WAIVER_RULE_ID should export symmetrically with zero libcst/service leaks."""
    canonical_cls, canonical_stale_id = _load_waiver_api()
    assert canonical_stale_id == "CUBIE-WAIVER-STALE"

    export_modules = (
        ("qb_cubie.core.linters.waivers", True),
        ("qb_cubie.core.linters", True),
        ("qb_cubie.core.linter", False),
        ("qb_cubie.core", True),
        ("qb_cubie", True),
    )
    for mod_name, requires_all in export_modules:
        mod = importlib.import_module(mod_name)
        assert getattr(mod, "LintWaiver", None) is canonical_cls, f"LintWaiver mismatch in {mod_name}"
        assert getattr(mod, "STALE_WAIVER_RULE_ID", None) == "CUBIE-WAIVER-STALE", (
            f"STALE_WAIVER_RULE_ID mismatch in {mod_name}"
        )
        if requires_all:
            exported = list(mod.__all__)
            assert len(exported) == len(set(exported)), f"Duplicate __all__ entries in {mod_name}"
            assert "LintWaiver" in exported, f"LintWaiver missing from {mod_name}.__all__"
            assert "STALE_WAIVER_RULE_ID" in exported, f"STALE_WAIVER_RULE_ID missing from {mod_name}.__all__"

    probe_script = (
        "import sys\n"
        "BLOCKED = ('libcst', 'qb_cubie.core.services', 'qb_cubie.core.service_core.markdown', 'tkinter')\n"
        "class _Blocker:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        for prefix in BLOCKED:\n"
        "            if fullname == prefix or fullname.startswith(prefix + '.'):\n"
        "                raise ModuleNotFoundError(f'Blocked eager import: {fullname}')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _Blocker())\n"
        "from qb_cubie import LintWaiver, STALE_WAIVER_RULE_ID\n"
        "from qb_cubie.core.linters.waivers import LintWaiver as CanonicalWaiver\n"
        "assert LintWaiver is CanonicalWaiver\n"
        "assert STALE_WAIVER_RULE_ID == 'CUBIE-WAIVER-STALE'\n"
        "leaked = [\n"
        "    m for m in sys.modules\n"
        "    if any(m == b or m.startswith(b + '.') for b in BLOCKED)\n"
        "]\n"
        "assert not leaked, f'Blocked modules leaked: {leaked!r}'\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", probe_script],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 0, f"Stdlib isolation probe failed:\n{proc.stdout}\n{proc.stderr}"


def test_ast_linter_backward_compatibility_and_signature() -> None:
    """Mutant M12/H5: Existing AstLinter calls should stay unchanged while new waiver kwargs should be keyword-only."""
    legacy_empty = AstLinter()
    assert legacy_empty.check("x = 1\n") == []
    legacy_source = AstLinter(SourceLinter([]), excludes=["tmp"], keep_default_excludes=False)
    assert legacy_source.check("x = 1\n") == []

    params = inspect.signature(AstLinter.__init__).parameters
    for name, expected_default in (
        ("waivers", None),
        ("check_stale_waivers", True),
        ("waiver_base_dir", None),
    ):
        assert name in params, f"Missing AstLinter.__init__ parameter: {name!r}"
        assert params[name].default is expected_default
        assert params[name].kind is inspect.Parameter.KEYWORD_ONLY


# ======================================================================================================================
# 2. STATE-GUARD VALIDATION FOR LintWaiver & AstLinter (M7, E2)
# ======================================================================================================================


def test_lint_waiver_normalization_and_immutability() -> None:
    """Mutant M7: LintWaiver should normalize paths to POSIX, strip './', and be frozen."""
    waiver_cls, _ = _load_waiver_api()

    w1 = waiver_cls(path="./src\\pkg\\mod.py", rule_id="BLE001", symbol="Class.method", reason="Boundary.")
    assert w1.path == "src/pkg/mod.py"
    assert w1.rule_id == "BLE001"
    assert w1.symbol == "Class.method"
    assert w1.tool is None
    assert w1.reason == "Boundary."

    w2 = waiver_cls(path=Path("src/pkg/mod.py"), rule_id="S102", reason="Exec boundary.", tool="Ruff")
    assert w2.path == "src/pkg/mod.py"
    assert w2.symbol is None
    assert w2.tool == "Ruff"

    w_mem = waiver_cls(path="IN_MEMORY", rule_id="BLE001", symbol="f", reason="In-memory target.")
    assert w_mem.path == "IN_MEMORY"

    with pytest.raises(dataclasses.FrozenInstanceError):
        w1.path = "other.py"


@pytest.mark.parametrize(
    "kwargs, expected_exc",
    [
        ({"path": 123}, TypeError),
        ({"path": None}, TypeError),
        ({"path": b"src/a.py"}, TypeError),
        ({"path": ["src/a.py"]}, TypeError),
        ({"path": ""}, ValueError),
        ({"path": "   "}, ValueError),
        ({"path": "src/*.py"}, ValueError),
        ({"path": "src/?.py"}, ValueError),
        ({"path": "src/[ab].py"}, ValueError),
        ({"path": "src/pkg/"}, ValueError),
        ({"path": "./"}, ValueError),
        ({"path": "."}, ValueError),
        ({"rule_id": 123}, TypeError),
        ({"rule_id": None}, TypeError),
        ({"rule_id": ""}, ValueError),
        ({"rule_id": "   "}, ValueError),
        ({"reason": 123}, TypeError),
        ({"reason": None}, TypeError),
        ({"reason": ""}, ValueError),
        ({"reason": "   "}, ValueError),
        ({"symbol": 123}, TypeError),
        ({"symbol": ["func"]}, TypeError),
        ({"symbol": ""}, ValueError),
        ({"symbol": "   "}, ValueError),
        ({"symbol": "123invalid"}, ValueError),
        ({"symbol": "Class..method"}, ValueError),
        ({"symbol": ".leading"}, ValueError),
        ({"symbol": "trailing."}, ValueError),
        ({"symbol": "bad-name"}, ValueError),
        ({"symbol": "Class.method()"}, ValueError),
        ({"tool": 123}, TypeError),
        ({"tool": ["Ruff"]}, TypeError),
        ({"tool": ""}, ValueError),
        ({"tool": "   "}, ValueError),
    ],
)
def test_waiver_state_guards_reject_invalid_fields(
    kwargs: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """Mutant M7: LintWaiver should reject invalid types, globs, trailing slashes, empty fields, and bad symbols."""
    waiver_cls, _ = _load_waiver_api()
    base: dict[str, Any] = {
        "path": "src/mod.py",
        "rule_id": "BLE001",
        "reason": "Justified boundary.",
        "symbol": "func",
        "tool": "Ruff",
    }
    base.update(kwargs)
    with pytest.raises(expected_exc, match=r"STATE-GUARD:"):
        waiver_cls(**base)


def test_waiver_and_astlinter_state_guards() -> None:
    """Mutant M7: AstLinter should reject invalid waiver collections, duplicates, non-bool flags, and bad base dirs."""
    waiver_cls, _ = _load_waiver_api()
    valid = waiver_cls(path="src/mod.py", rule_id="BLE001", symbol="fn", tool="Ruff", reason="Valid.")

    for bad_waivers in ("src/mod.py", b"src/mod.py", 42, [123], ["not-a-waiver"]):
        with pytest.raises(TypeError, match=r"STATE-GUARD:"):
            _build_ast_linter(waivers=bad_waivers)

    for bad_bool in (1, 0, "true", None):
        with pytest.raises(TypeError, match=r"STATE-GUARD:"):
            _build_ast_linter(waivers=[valid], check_stale_waivers=bad_bool)

    for bad_dir_type in (123, b"/tmp", ["/tmp"]):
        with pytest.raises(TypeError, match=r"STATE-GUARD:"):
            _build_ast_linter(waivers=[valid], waiver_base_dir=bad_dir_type)

    for bad_dir_value in ("", "   "):
        with pytest.raises(ValueError, match=r"STATE-GUARD:"):
            _build_ast_linter(waivers=[valid], waiver_base_dir=bad_dir_value)

    dup_normalized = waiver_cls(
        path="./src\\mod.py", rule_id="BLE001", symbol="fn", tool="ruff", reason="Duplicate key."
    )
    with pytest.raises(ValueError, match=r"STATE-GUARD:"):
        _build_ast_linter(waivers=[valid, dup_normalized])

    # Distinct rule_id, symbol, or tool on the same path should be accepted
    distinct = [
        valid,
        waiver_cls(path="src/mod.py", rule_id="S102", symbol="fn", tool="Ruff", reason="Other rule."),
        waiver_cls(path="src/mod.py", rule_id="BLE001", symbol="other", tool="Ruff", reason="Other symbol."),
        waiver_cls(path="src/mod.py", rule_id="BLE001", symbol=None, tool="Ruff", reason="Module level."),
        waiver_cls(path="src/mod.py", rule_id="BLE001", symbol="fn", tool="Pylint", reason="Other tool."),
        waiver_cls(path="src/mod.py", rule_id="BLE001", symbol="fn", tool=None, reason="Tool-agnostic."),
    ]
    linter = _build_ast_linter(waivers=distinct)
    assert isinstance(linter, AstLinter)


# ======================================================================================================================
# 3. EXACT AST SYMBOL RESOLUTION, DECORATORS, ISOLATION & FAIL-CLOSED (M1, M2, M3, M5)
# ======================================================================================================================


def test_valid_symbol_waiver_suppresses_matching_diagnostic(tmp_path: Path) -> None:
    """Mutant M1: Exact symbol waivers should match top-level, async, Class.method, outer.inner, and decorator lines."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "symbols.py"
    probe.write_text(
        "def identity(fn):\n"
        "    return fn\n\n"
        "@identity\n"
        "def decorated_fn() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n\n"
        "async def async_fn() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n\n"
        "class Box:\n"
        "    @identity\n"
        "    def run(self) -> int:\n"
        "        try:\n"
        "            return 1\n"
        "        except Exception:\n"
        "            return 0\n\n"
        "def outer() -> int:\n"
        "    def inner() -> int:\n"
        "        try:\n"
        "            return 1\n"
        "        except Exception:\n"
        "            return 0\n"
        "    return inner()\n",
        encoding="utf-8",
    )

    # Pre-waiver baseline via real Ruff should indicate 4 BLE001 hits exist
    raw_ruff = AstLinter(_ruff_ble_s102()).check(probe)
    assert [d.rule_id for d in raw_ruff] == ["BLE001", "BLE001", "BLE001", "BLE001"]

    ruff_waivers = [
        waiver_cls(path="symbols.py", rule_id="BLE001", symbol="decorated_fn", tool="Ruff", reason="Top-level."),
        waiver_cls(path="symbols.py", rule_id="BLE001", symbol="async_fn", tool="Ruff", reason="Async def."),
        waiver_cls(path="symbols.py", rule_id="BLE001", symbol="Box.run", tool="Ruff", reason="Class method."),
        waiver_cls(path="symbols.py", rule_id="BLE001", symbol="outer.inner", tool="Ruff", reason="Nested def."),
    ]
    assert (
        _build_ast_linter(_ruff_ble_s102(), waivers=ruff_waivers, waiver_base_dir=tmp_path).check(probe) == []
    )

    # Decorator lines (line 4 for decorated_fn, line 18 for Box.run) belong to their decorated symbols
    stub = _StubLinter(
        "Custom",
        [
            _diag(str(probe), 4, rule_id="DEC001", linter_name="Custom"),
            _diag(str(probe), 18, rule_id="DEC001", linter_name="Custom"),
        ],
    )
    assert len(AstLinter(stub).check(probe)) == 2
    dec_waivers = [
        waiver_cls(path="symbols.py", rule_id="DEC001", symbol="decorated_fn", tool="Custom", reason="Dec fn."),
        waiver_cls(path="symbols.py", rule_id="DEC001", symbol="Box.run", tool="Custom", reason="Dec method."),
    ]
    assert _build_ast_linter(stub, waivers=dec_waivers, waiver_base_dir=tmp_path).check(probe) == []


def test_waiver_does_not_leak_to_neighbor_function_or_sibling_method(tmp_path: Path) -> None:
    """Mutant M2: Symbol waivers should not leak to neighbor functions, sibling methods, or outer/class scopes."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "isolation.py"
    probe.write_text(
        "def allowed() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n\n"
        "def neighbor() -> int:\n"
        "    try:\n"
        "        return 2\n"
        "    except Exception:\n"
        "        return 0\n\n"
        "class Widget:\n"
        "    def allowed_method(self) -> int:\n"
        "        try:\n"
        "            return 1\n"
        "        except Exception:\n"
        "            return 0\n\n"
        "    def sibling_method(self) -> int:\n"
        "        try:\n"
        "            return 2\n"
        "        except Exception:\n"
        "            return 0\n\n"
        "def outer() -> int:\n"
        "    def inner() -> int:\n"
        "        try:\n"
        "            return 1\n"
        "        except Exception:\n"
        "            return 0\n"
        "    try:\n"
        "        return inner()\n"
        "    except Exception:\n"
        "        return 0\n",
        encoding="utf-8",
    )

    raw = AstLinter(_ruff_ble_s102()).check(probe)
    assert len(raw) == 6

    waivers = [
        waiver_cls(path="isolation.py", rule_id="BLE001", symbol="allowed", tool="Ruff", reason="Allowed fn."),
        waiver_cls(
            path="isolation.py", rule_id="BLE001", symbol="Widget.allowed_method", tool="Ruff", reason="Allowed method."
        ),
        waiver_cls(path="isolation.py", rule_id="BLE001", symbol="outer.inner", tool="Ruff", reason="Inner only."),
    ]
    remaining = _build_ast_linter(_ruff_ble_s102(), waivers=waivers, waiver_base_dir=tmp_path).check(probe)
    # neighbor (line 10), Widget.sibling_method (line 23), and outer's own except (line 34) should remain!
    assert [(d.rule_id, d.line) for d in remaining] == [("BLE001", 10), ("BLE001", 23), ("BLE001", 34)]

    # Class-level waiver ("Widget") should not prefix-match "Widget.allowed_method" or "Widget.sibling_method"
    class_only = waiver_cls(
        path="isolation.py", rule_id="BLE001", symbol="Widget", tool="Ruff", reason="Class body only."
    )
    class_diags = _build_ast_linter(
        _ruff_ble_s102(),
        waivers=[class_only],
        waiver_base_dir=tmp_path,
        check_stale_waivers=False,
    ).check(probe)
    assert len(class_diags) == 6


def test_module_level_waiver_does_not_suppress_function_body(tmp_path: Path) -> None:
    """Mutant M5: symbol=None should match module-level diagnostics exclusively and should not suppress functions."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "mod_level.py"
    probe.write_text(
        "exec('x = 1')\n\n"
        "def inside() -> None:\n"
        "    exec('y = 2')\n",
        encoding="utf-8",
    )

    raw = AstLinter(_ruff_ble_s102()).check(probe)
    assert [(d.rule_id, d.line) for d in raw] == [("S102", 1), ("S102", 4)]

    mod_waiver = waiver_cls(
        path="mod_level.py", rule_id="S102", symbol=None, tool="Ruff", reason="Module-level exec only."
    )
    remaining = _build_ast_linter(_ruff_ble_s102(), waivers=[mod_waiver], waiver_base_dir=tmp_path).check(probe)
    assert [(d.rule_id, d.line) for d in remaining] == [("S102", 4)]


def test_waiver_respects_rule_id_and_tool_boundaries(tmp_path: Path) -> None:
    """Mutant M3: Waivers should match exact rule_id and case-insensitive tool (or any tool when tool=None)."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "boundaries.py"
    probe.write_text(
        "def worker(src: str) -> int:\n"
        "    try:\n"
        "        exec(src)\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n",
        encoding="utf-8",
    )

    # 1. BLE001 waiver should not suppress S102 in the same function
    raw_ruff = AstLinter(_ruff_ble_s102()).check(probe)
    assert {d.rule_id for d in raw_ruff} == {"BLE001", "S102"}
    ble_only = waiver_cls(
        path="boundaries.py", rule_id="BLE001", symbol="worker", tool="ruff", reason="Case-insensitive Ruff."
    )
    remaining = _build_ast_linter(_ruff_ble_s102(), waivers=[ble_only], waiver_base_dir=tmp_path).check(probe)
    assert [d.rule_id for d in remaining] == ["S102"]

    # 2. Tool filter should isolate Ruff from Pylint; tool=None should match both
    stub_ruff = _StubLinter("Ruff", [_diag(str(probe), 5, rule_id="R001", linter_name="Ruff")])
    stub_pylint = _StubLinter("Pylint", [_diag(str(probe), 5, rule_id="R001", linter_name="Pylint")])

    ruff_waiver = waiver_cls(
        path="boundaries.py", rule_id="R001", symbol="worker", tool="RUFF", reason="Ruff only."
    )
    diags_tool_filtered = _build_ast_linter(
        stub_ruff, stub_pylint, waivers=[ruff_waiver], waiver_base_dir=tmp_path
    ).check(probe)
    assert [(d.linter_name, d.rule_id) for d in diags_tool_filtered] == [("Pylint", "R001")]

    any_tool_waiver = waiver_cls(
        path="boundaries.py", rule_id="R001", symbol="worker", tool=None, reason="Any tool."
    )
    assert (
        _build_ast_linter(stub_ruff, stub_pylint, waivers=[any_tool_waiver], waiver_base_dir=tmp_path).check(probe)
        == []
    )


def test_unparseable_and_missing_source_fail_closed(tmp_path: Path) -> None:
    """Syntax-error or unreadable files should fail closed (neither symbol=None nor named waivers should suppress them)."""
    waiver_cls, stale_id = _load_waiver_api()
    broken = tmp_path / "broken.py"
    broken.write_text("def broken(:\n    pass\n", encoding="utf-8")

    stub_syntax = _StubLinter("Ruff", [_diag(str(broken), 1, rule_id="E999", linter_name="Ruff")])
    waivers = [
        waiver_cls(path="broken.py", rule_id="E999", symbol=None, tool="Ruff", reason="Module attempt."),
        waiver_cls(path="broken.py", rule_id="E999", symbol="broken", tool="Ruff", reason="Named attempt."),
    ]
    diags = _build_ast_linter(stub_syntax, waivers=waivers, waiver_base_dir=tmp_path).check(broken)
    rule_ids = [d.rule_id for d in diags]
    assert "E999" in rule_ids
    assert rule_ids.count(stale_id) == 2

    ghost_path = tmp_path / "ghost.py"
    stub_ghost = _StubLinter("Ruff", [_diag(str(ghost_path), 1, rule_id="BLE001", linter_name="Ruff")])
    ghost_waiver = waiver_cls(
        path="ghost.py", rule_id="BLE001", symbol=None, tool="Ruff", reason="Missing file."
    )
    ghost_diags = _build_ast_linter(stub_ghost, waivers=[ghost_waiver], waiver_base_dir=tmp_path).check(tmp_path)
    assert {d.rule_id for d in ghost_diags} == {"BLE001", stale_id}


# ======================================================================================================================
# 4. PATH MATCHING, BASE DIR & IN_MEMORY ALIASES (M1, E2)
# ======================================================================================================================


def test_waiver_path_normalization_and_base_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Mutant M1: Relative, absolute, backslash, cwd-default, and IN_MEMORY paths should match consistently."""
    waiver_cls, _ = _load_waiver_api()
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    mod = pkg / "sample.py"
    mod.write_text(
        "def guarded() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n",
        encoding="utf-8",
    )

    # Backslash + leading './' relative waiver with explicit waiver_base_dir should match absolute diagnostic path
    win_waiver = waiver_cls(
        path=".\\pkg\\sample.py", rule_id="BLE001", symbol="guarded", tool="Ruff", reason="Backslash path."
    )
    assert _build_ast_linter(_ruff_ble_s102(), waivers=[win_waiver], waiver_base_dir=tmp_path).check(mod) == []

    # Default waiver_base_dir=None should resolve relative waiver against Path.cwd()
    monkeypatch.chdir(tmp_path)
    rel_waiver = waiver_cls(
        path="pkg/sample.py", rule_id="BLE001", symbol="guarded", tool="Ruff", reason="CWD base."
    )
    assert _build_ast_linter(_ruff_ble_s102(), waivers=[rel_waiver]).check(mod) == []

    # Absolute waiver should match backend returning relative path
    abs_waiver = waiver_cls(
        path=mod.resolve(), rule_id="BLE001", symbol="guarded", tool="Ruff", reason="Abs waiver."
    )
    rel_stub = _StubLinter("Ruff", [_diag("pkg/sample.py", 4, rule_id="BLE001", linter_name="Ruff")])
    assert _build_ast_linter(rel_stub, waivers=[abs_waiver], waiver_base_dir=tmp_path).check(mod) == []

    # IN_MEMORY alias should match '-', '<string>', 'mock_module', and 'IN_MEMORY' on in-memory source strings
    in_mem_source = (
        "def mem_fn() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n"
    )
    mem_waiver = waiver_cls(
        path="IN_MEMORY", rule_id="BLE001", symbol="mem_fn", tool=None, reason="In-memory check."
    )
    assert _build_ast_linter(_ruff_ble_s102(), waivers=[mem_waiver]).check(in_mem_source) == []

    for pseudo_path in ("-", "<string>", "mock_module", "IN_MEMORY"):
        stub = _StubLinter("Stub", [_diag(pseudo_path, 4, rule_id="BLE001", linter_name="Stub")])
        assert _build_ast_linter(stub, waivers=[mem_waiver]).check(in_mem_source) == []


# ======================================================================================================================
# 5. MULTI-HIT WAIVER, STALE WAIVER (CUBIE-WAIVER-STALE) & EBT INTEGRATION (M4, M6, H2)
# ======================================================================================================================


def test_single_symbol_waiver_covers_multiple_hits_in_same_function(tmp_path: Path) -> None:
    """Mutant M6: One LintWaiver should suppress multiple hits of the same rule inside one method (no stale error)."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "multi_hit.py"
    probe.write_text(
        "class Failure:\n"
        "    def __reduce__(self) -> tuple[object, ...]:\n"
        "        try:\n"
        "            first = 1\n"
        "        except Exception:\n"
        "            first = 0\n"
        "        try:\n"
        "            second = 2\n"
        "        except Exception:\n"
        "            second = 0\n"
        "        return (first, second)\n",
        encoding="utf-8",
    )

    raw = AstLinter(_ruff_ble_s102()).check(probe)
    assert [d.rule_id for d in raw] == ["BLE001", "BLE001"]

    waiver = waiver_cls(
        path="multi_hit.py",
        rule_id="BLE001",
        symbol="Failure.__reduce__",
        tool="Ruff",
        reason="Covers both serialization fallbacks in __reduce__.",
    )
    assert _build_ast_linter(_ruff_ble_s102(), waivers=[waiver], waiver_base_dir=tmp_path).check(probe) == []


@pytest.mark.parametrize(
    "case_id, source, waiver_kwargs",
    [
        (
            "clean-code",
            "def clean() -> int:\n    return 1\n",
            {"path": "probe.py", "rule_id": "BLE001", "symbol": "clean", "tool": "Ruff", "reason": "No longer needed."},
        ),
        (
            "typo-path",
            "def target() -> int:\n    try:\n        return 1\n    except Exception:\n        return 0\n",
            {"path": "typo_probe.py", "rule_id": "BLE001", "symbol": "target", "tool": "Ruff", "reason": "Path typo."},
        ),
        (
            "renamed-symbol",
            "def renamed() -> int:\n    return 1\n",
            {"path": "probe.py", "rule_id": "BLE001", "symbol": "old_name", "tool": "Ruff", "reason": "Renamed fn."},
        ),
        (
            "wrong-rule-id",
            "def target() -> int:\n    return 1\n",
            {"path": "probe.py", "rule_id": "S102", "symbol": "target", "tool": "Ruff", "reason": "Wrong rule."},
        ),
        (
            "wrong-tool",
            "def target() -> int:\n    return 1\n",
            {"path": "probe.py", "rule_id": "BLE001", "symbol": "target", "tool": "Pylint", "reason": "Wrong tool."},
        ),
        (
            "stale-module-waiver",
            "ANSWER = 42\n",
            {"path": "probe.py", "rule_id": "S102", "symbol": None, "tool": "Ruff", "reason": "Unused module waiver."},
        ),
    ],
    ids=["clean-code", "typo-path", "renamed-symbol", "wrong-rule-id", "wrong-tool", "stale-module-waiver"],
)
def test_stale_waiver_emits_error_diagnostic(
    tmp_path: Path,
    case_id: str,
    source: str,
    waiver_kwargs: dict[str, Any],
) -> None:
    """Mutant M4: Unused waivers should emit CUBIE-WAIVER-STALE unless check_stale_waivers=False."""
    _ = case_id
    waiver_cls, stale_id = _load_waiver_api()
    probe = tmp_path / "probe.py"
    probe.write_text(source, encoding="utf-8")

    waiver = waiver_cls(**waiver_kwargs)
    diags = _build_ast_linter(_ruff_ble_s102(), waivers=[waiver], waiver_base_dir=tmp_path).check(probe)
    stale_diags = [d for d in diags if d.rule_id == stale_id]
    assert len(stale_diags) == 1
    stale = stale_diags[0]
    assert stale.rule_id == "CUBIE-WAIVER-STALE"
    assert stale.severity == "error"
    assert stale.linter_name == "AstLinter"
    assert stale.node_type == "WAIVER"
    assert stale.file_path == waiver.path
    assert stale.line == 1
    assert stale.column == 0
    assert stale.node_name == (waiver.symbol or "<module>")
    assert waiver.rule_id in stale.message
    assert waiver.reason in stale.message

    # Opt-out should suppress stale diagnostics
    diags_opt_out = _build_ast_linter(
        _ruff_ble_s102(),
        waivers=[waiver],
        waiver_base_dir=tmp_path,
        check_stale_waivers=False,
    ).check(probe)
    assert all(d.rule_id != stale_id for d in diags_opt_out)


def test_ebt_fails_on_stale_waiver_and_passes_on_valid_waiver(tmp_path: Path) -> None:
    """Mutant M4: EBT should natively fail on CUBIE-WAIVER-STALE and pass when waivers are valid."""
    waiver_cls, _ = _load_waiver_api()
    probe = tmp_path / "ebt_probe.py"
    probe.write_text(
        "def boundary() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n",
        encoding="utf-8",
    )

    valid_waiver = waiver_cls(
        path="ebt_probe.py", rule_id="BLE001", symbol="boundary", tool="Ruff", reason="Active waiver."
    )
    stale_waiver = waiver_cls(
        path="ebt_probe.py", rule_id="S102", symbol="boundary", tool="Ruff", reason="Stale waiver."
    )

    valid_linter = _build_ast_linter(_ruff_ble_s102(), waivers=[valid_waiver], waiver_base_dir=tmp_path)
    valid_trace = EBT(
        target=valid_linter.check,
        pre=WorldState(args=(probe,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert valid_trace.evaluation is True

    stale_linter = _build_ast_linter(
        _ruff_ble_s102(), waivers=[valid_waiver, stale_waiver], waiver_base_dir=tmp_path
    )
    stale_trace = EBT(
        target=stale_linter.check,
        pre=WorldState(args=(probe,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert stale_trace.evaluation is False


# ======================================================================================================================
# 6. .arenas EXCLUSION & pyproject.toml MYPY OVERRIDES SSOT CONTRACT (M10, M11, E5)
# ======================================================================================================================


def test_suppression_scan_excludes_arenas_while_checking_nested_tests(tmp_path: Path) -> None:
    """Mutant M10: Recursive suppression scan should ignore .arenas/ while catching nested test suppressions."""
    arena_file = tmp_path / ".arenas" / "venv_copy" / "site.py"
    arena_file.parent.mkdir(parents=True)
    arena_file.write_text(
        "import cloudpickle  # type: ignore[import-untyped]\n"
        "x = 1  # noqa: BLE001\n",
        encoding="utf-8",
    )
    nested_test = tmp_path / "tests_core" / "test_nested_probe.py"
    nested_test.parent.mkdir(parents=True)
    nested_test.write_text("value = 1  # noqa: BLE001\n", encoding="utf-8")

    linter = AstLinter(SourceLinter([NoInlineSuppressionRule()], excludes=[".arenas"]))
    diags = linter.check(tmp_path)
    assert len(diags) == 1
    assert diags[0].rule_id == "META-NO-INLINE-SUPPRESSION"
    assert Path(diags[0].file_path).resolve() == nested_test.resolve()


def test_pyproject_declares_untyped_dependency_mypy_overrides() -> None:
    """Mutant M11/E5: pyproject.toml should define [tool.mypy] and ignore_missing_imports for cloudpickle & loky."""
    pyproject_path = PROJECT_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    mypy_cfg = data.get("tool", {}).get("mypy")
    assert isinstance(mypy_cfg, dict), "Missing [tool.mypy] section in pyproject.toml."
    assert mypy_cfg.get("mypy_path") == "src", "Expected [tool.mypy] mypy_path = 'src' in pyproject.toml."

    overrides = mypy_cfg.get("overrides")
    assert isinstance(overrides, list) and overrides, "Missing [[tool.mypy.overrides]] in pyproject.toml."

    ignored_modules: set[str] = set()
    for entry in overrides:
        if isinstance(entry, dict) and entry.get("ignore_missing_imports") is True:
            mods = entry.get("module")
            if isinstance(mods, str):
                ignored_modules.add(mods)
            elif isinstance(mods, list):
                ignored_modules.update(str(m) for m in mods)

    required = {"cloudpickle", "cloudpickle.*", "loky", "loky.*"}
    assert required.issubset(ignored_modules), (
        f"Missing ignore_missing_imports overrides in pyproject.toml: {sorted(required - ignored_modules)}"
    )
