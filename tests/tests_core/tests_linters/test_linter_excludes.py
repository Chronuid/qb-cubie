"""RED contracts for AstLinter and CstLinter default exclude protection (RUN-2, M6-M9)."""

import importlib
from pathlib import Path
from typing import Any

import libcst as cst
import pytest

from qb_cubie import (
    EBT,
    AstLinter,
    CstLinter,
    CstRule,
    ExceptionExpectation,
    LinterDiagnostic,
    Pylint,
    WorldState,
)
from qb_cubie.core.linter import DEFAULT_EXCLUDES


class _ForbidEvalRule(CstRule):
    """Minimal deterministic CST rule flagging every eval(...) call."""

    def visit_Call(self, node: cst.Call) -> None:
        if isinstance(node.func, cst.Name) and node.func.value == "eval":
            self.add_diagnostic(
                node=node,
                rule_id="CST001",
                message="Use of eval() is forbidden.",
            )


class _RecordingLinter:
    """Minimal Linter double recording registered excludes without invoking subprocesses."""

    def __init__(self) -> None:
        self.registered_calls: list[list[str]] = []

    @property
    def name(self) -> str:
        return "RecordingLinter"

    def register_excludes(self, excludes: list[str]) -> None:
        self.registered_calls.append(list(excludes))

    def check(self, target: str | Path) -> list[LinterDiagnostic]:
        _ = target
        return []


def _build_ast_linter(*args: Any, **kwargs: Any) -> Any:
    """Instantiate AstLinter dynamically so static mypy remains green during PHASE_RED."""
    cls: Any = AstLinter
    return cls(*args, **kwargs)


def _build_cst_linter(*args: Any, **kwargs: Any) -> Any:
    """Instantiate CstLinter dynamically so static mypy remains green during PHASE_RED."""
    cls: Any = CstLinter
    return cls(*args, **kwargs)


def _resolve_ruff_class() -> Any:
    """Resolve qb_cubie.core.linters.ruff.Ruff dynamically without collection-time ImportError."""
    module: Any = importlib.import_module("qb_cubie.core.linters.ruff")
    return module.Ruff


def _seed_workspace(
    root: Path,
    content: str,
    *,
    with_pyproject: bool,
    subdirs: tuple[str, ...],
) -> None:
    """Create a synthetic project workspace with bad.py files across the requested subdirectories."""
    if with_pyproject:
        (root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    for sub in subdirs:
        folder = root / sub
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "bad.py").write_text(content, encoding="utf-8")


# --- M6: AstLinter keeps DEFAULT_EXCLUDES despite pyproject.toml ---


@pytest.mark.parametrize("backend", ["pylint", "cst", "ruff"], ids=["pylint", "cst", "ruff"])
def test_astlinter_keeps_default_excludes_despite_pyproject_toml(
    tmp_path: Path,
    backend: str,
) -> None:
    """AstLinter should exclude .venv, __pycache__, and .git even when pyproject.toml exists."""
    subdirs = (".venv", "__pycache__", ".git", "src")
    if backend == "pylint":
        _seed_workspace(tmp_path, "def broken(:\n", with_pyproject=True, subdirs=subdirs)
        linter = AstLinter(Pylint())
        expected_rules = {"E0001"}
        expected_count = 1
        expected_linter = "Pylint"
    elif backend == "cst":
        _seed_workspace(tmp_path, 'eval("1")\n', with_pyproject=True, subdirs=subdirs)
        linter = AstLinter(CstLinter(rules=[_ForbidEvalRule()]))
        expected_rules = {"CST001"}
        expected_count = 1
        expected_linter = "_ForbidEvalRule"
    else:
        _seed_workspace(
            tmp_path,
            "import os\nprint(missing)\n",
            with_pyproject=True,
            subdirs=subdirs,
        )
        ruff_cls = _resolve_ruff_class()
        linter = AstLinter(ruff_cls(isolated=True, select=["F401", "F821"]))
        expected_rules = {"F401", "F821"}
        expected_count = 2
        expected_linter = "Ruff"

    expected_file = (tmp_path / "src" / "bad.py").resolve()

    def only_src_diagnostics(diagnostics: list[LinterDiagnostic]) -> bool:
        if len(diagnostics) != expected_count:
            return False
        return (
            {diag.rule_id for diag in diagnostics} == expected_rules
            and all(diag.linter_name == expected_linter for diag in diagnostics)
            and all(Path(diag.file_path).resolve() == expected_file for diag in diagnostics)
            and all(
                not any(excl in Path(diag.file_path).parts for excl in DEFAULT_EXCLUDES)
                for diag in diagnostics
            )
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=only_src_diagnostics),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


# --- M7: AstLinter(keep_default_excludes=False) opts out even without pyproject.toml ---


@pytest.mark.parametrize("backend", ["cst", "pylint"], ids=["cst", "pylint"])
def test_astlinter_keep_default_excludes_false_scans_venv_without_pyproject(
    tmp_path: Path,
    backend: str,
) -> None:
    """Opting out with keep_default_excludes=False should prevent automatic DEFAULT_EXCLUDES injection."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "clean.py").write_text(
        '"""Clean control module."""\nVALUE = 1\n',
        encoding="utf-8",
    )
    venv_dir = tmp_path / ".venv"
    venv_dir.mkdir()
    venv_bad = venv_dir / "bad.py"

    if backend == "cst":
        venv_bad.write_text('eval("1")\n', encoding="utf-8")
        inner = _build_cst_linter(rules=[_ForbidEvalRule()], keep_default_excludes=False)
        linter = _build_ast_linter(inner, keep_default_excludes=False)
        expected_rule = "CST001"
        expected_linter = "_ForbidEvalRule"
    else:
        venv_bad.write_text("def broken(:\n", encoding="utf-8")
        linter = _build_ast_linter(Pylint(), keep_default_excludes=False)
        expected_rule = "E0001"
        expected_linter = "Pylint"

    expected_path = venv_bad.resolve()

    def found_in_venv(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].rule_id == expected_rule
            and diagnostics[0].linter_name == expected_linter
            and Path(diagnostics[0].file_path).resolve() == expected_path
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=found_in_venv),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize("with_pyproject", [False, True], ids=["no-pyproject", "with-pyproject"])
def test_astlinter_propagation_depends_only_on_keep_default_excludes(
    tmp_path: Path,
    with_pyproject: bool,
) -> None:
    """AstLinter should propagate DEFAULT_EXCLUDES iff keep_default_excludes=True, ignoring pyproject.toml."""
    if with_pyproject:
        (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")

    spy_default = _RecordingLinter()
    _build_ast_linter(spy_default, keep_default_excludes=True).check(tmp_path)
    flattened_default = {entry for call in spy_default.registered_calls for entry in call}
    assert set(DEFAULT_EXCLUDES).issubset(flattened_default)

    spy_opt_out = _RecordingLinter()
    _build_ast_linter(spy_opt_out, keep_default_excludes=False).check(tmp_path)
    assert spy_opt_out.registered_calls == []


# --- M8: Additive excludes, register_excludes, and AstLinter STATE-GUARDs ---


def test_astlinter_excludes_and_register_excludes_are_additive_with_defaults(
    tmp_path: Path,
) -> None:
    """Custom excludes and register_excludes should combine additively with DEFAULT_EXCLUDES."""
    _seed_workspace(
        tmp_path,
        'eval("1")\n',
        with_pyproject=True,
        subdirs=(".venv", "__pycache__", "custom_dir", "later_dir", "src"),
    )
    linter = _build_ast_linter(
        _build_cst_linter(rules=[_ForbidEvalRule()]),
        excludes=["custom_dir"],
    )
    linter.register_excludes(["later_dir"])
    expected_file = (tmp_path / "src" / "bad.py").resolve()

    def only_src_finding(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].rule_id == "CST001"
            and diagnostics[0].line == 1
            and diagnostics[0].severity == "error"
            and Path(diagnostics[0].file_path).resolve() == expected_file
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=only_src_finding),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize(
    "kwargs",
    [
        {"keep_default_excludes": 1},
        {"keep_default_excludes": 0},
        {"keep_default_excludes": "yes"},
        {"keep_default_excludes": None},
        {"excludes": "custom"},
        {"excludes": b"custom"},
        {"excludes": {"custom": True}},
        {"excludes": [123]},
    ],
    ids=[
        "keep-default-int-1",
        "keep-default-int-0",
        "keep-default-str",
        "keep-default-none",
        "excludes-bare-str",
        "excludes-bytes",
        "excludes-dict",
        "excludes-non-str-item",
    ],
)
def test_astlinter_init_state_guards(kwargs: dict[str, Any]) -> None:
    """AstLinter.__init__ should reject non-bool keep_default_excludes and invalid excludes."""
    result = EBT(
        target=_build_ast_linter,
        pre=WorldState(args=(_RecordingLinter(),), kwargs=kwargs),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize(
    "bad_excludes",
    [".venv", b".venv", None, {".venv": True}, [123]],
    ids=["bare-str", "bytes", "none", "dict", "non-str-item"],
)
def test_astlinter_register_excludes_state_guard(bad_excludes: Any) -> None:
    """Checks whether AstLinter.register_excludes applies STATE-GUARD against bare str, None, and non-str."""
    linter: Any = AstLinter(_RecordingLinter())
    result = EBT(
        target=linter.register_excludes,
        pre=WorldState(args=(bad_excludes,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


# --- M9: Standalone CstLinter default excludes, opt-out, additivity, and STATE-GUARDs ---


def test_cstlinter_standalone_keeps_default_excludes_by_default(tmp_path: Path) -> None:
    """Standalone CstLinter should exclude .venv, __pycache__, and .git by default."""
    _seed_workspace(
        tmp_path,
        'eval("1")\n',
        with_pyproject=False,
        subdirs=(".venv", "__pycache__", ".git", "src"),
    )
    linter = CstLinter(rules=[_ForbidEvalRule()])
    expected_file = (tmp_path / "src" / "bad.py").resolve()

    def only_src_finding(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].rule_id == "CST001"
            and diagnostics[0].linter_name == "_ForbidEvalRule"
            and diagnostics[0].line == 1
            and diagnostics[0].severity == "error"
            and Path(diagnostics[0].file_path).resolve() == expected_file
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=only_src_finding),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_cstlinter_standalone_opt_out_scans_default_excluded_dirs(tmp_path: Path) -> None:
    """Standalone CstLinter(keep_default_excludes=False) should scan .venv and __pycache__."""
    _seed_workspace(
        tmp_path,
        'eval("1")\n',
        with_pyproject=False,
        subdirs=(".venv", "__pycache__", "src"),
    )
    linter = _build_cst_linter(rules=[_ForbidEvalRule()], keep_default_excludes=False)
    expected_paths = {
        (tmp_path / ".venv" / "bad.py").resolve(),
        (tmp_path / "__pycache__" / "bad.py").resolve(),
        (tmp_path / "src" / "bad.py").resolve(),
    }

    def all_three_found(diagnostics: list[LinterDiagnostic]) -> bool:
        return (
            len(diagnostics) == 3
            and all(diag.rule_id == "CST001" for diag in diagnostics)
            and {Path(diag.file_path).resolve() for diag in diagnostics} == expected_paths
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=all_three_found),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_cstlinter_standalone_excludes_are_additive_with_defaults(tmp_path: Path) -> None:
    """Standalone CstLinter should preserve DEFAULT_EXCLUDES when user excludes are supplied."""
    _seed_workspace(
        tmp_path,
        'eval("1")\n',
        with_pyproject=False,
        subdirs=(".venv", "extra", "added", "src"),
    )
    linter = _build_cst_linter(rules=[_ForbidEvalRule()], excludes=["extra"])
    linter.register_excludes(["added"])
    expected_file = (tmp_path / "src" / "bad.py").resolve()

    def only_src_finding(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].rule_id == "CST001"
            and Path(diagnostics[0].file_path).resolve() == expected_file
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(tmp_path,)),
        post=WorldState(returns=only_src_finding),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize(
    "kwargs",
    [
        {"keep_default_excludes": 1},
        {"keep_default_excludes": "true"},
        {"keep_default_excludes": None},
        {"excludes": ".venv"},
        {"excludes": b".venv"},
        {"excludes": {".venv": True}},
        {"excludes": [123]},
    ],
    ids=[
        "keep-default-int",
        "keep-default-str",
        "keep-default-none",
        "excludes-bare-str",
        "excludes-bytes",
        "excludes-dict",
        "excludes-non-str-item",
    ],
)
def test_cstlinter_init_state_guards(kwargs: dict[str, Any]) -> None:
    """CstLinter.__init__ should reject non-bool keep_default_excludes and invalid excludes."""
    result = EBT(
        target=_build_cst_linter,
        pre=WorldState(args=([_ForbidEvalRule()],), kwargs=kwargs),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize(
    "bad_excludes",
    [".venv", b".venv", None, {".venv": True}, [123]],
    ids=["bare-str", "bytes", "none", "dict", "non-str-item"],
)
def test_cstlinter_register_excludes_state_guard(bad_excludes: Any) -> None:
    """Checks whether CstLinter.register_excludes applies STATE-GUARD against bare str, None, and non-str."""
    linter: Any = CstLinter(rules=[_ForbidEvalRule()])
    result = EBT(
        target=linter.register_excludes,
        pre=WorldState(args=(bad_excludes,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True
