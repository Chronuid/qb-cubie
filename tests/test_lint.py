"""Check src/qb_cubie and top-level tests via qb_cubie.AstLinter and SourceLinter."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest

from qb_cubie import (
    AstLinter,
    LinterDiagnostic,
    MyPy,
    NoInlineSuppressionRule,
    Pylint,
    Ruff,
    SourceLinter,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src" / "qb_cubie"
TESTS_ROOT = PROJECT_ROOT / "tests"
TOOLS = ("ruff", "pylint", "mypy")

SRC_FORBIDDEN_SUPPRESSIONS: tuple[str, ...] = (
    r"\btype\s*:\s*ignore\s*(?:$|#)",
    r"\bnoqa\s*(?:$|#)",
    r"\bpylint\s*:\s*disable\b",
    r"\bpyright\s*:\s*ignore\b",
)

MULTI_DEFECT_PROBE = (
    "def sample() -> int:\n"
    "    value: int = 1  # type: ignore[assignment]\n"
    "    _ = undefined_name\n"
    "    return value\n"
    "    return 0\n"
)

IGNORED_VENV_PROBE = (
    "def ignored_broken() -> int:\n"
    "    _ = ignored_undefined\n"
    "    return 1\n"
    "    return 2\n"
)


def _top_level_test_files() -> tuple[Path, ...]:
    """Discover top-level tests/test_*.py modules with non-empty sanity guards."""
    files = tuple(sorted(TESTS_ROOT.glob("test_*.py")))
    assert files, "No top-level test_*.py modules found under tests/."
    names = {path.name for path in files}
    assert {"test_lint.py", "test_doc_frame.py", "test_doc_ensurance.py"}.issubset(names)
    return files


def _assert_src_root_non_empty() -> None:
    """Guard against vacuous scans by verifying src/qb_cubie and pyvenv.py exist."""
    assert SRC_ROOT.is_dir(), f"Expected source package directory at {SRC_ROOT}."
    assert (SRC_ROOT / "core" / "arenas" / "pyvenv.py").is_file()
    assert any(SRC_ROOT.rglob("*.py")), f"No Python modules found under {SRC_ROOT}."


def _build_ruff() -> Ruff:
    """Build an isolated Ruff backend covering syntax, import, and undefined-name checks."""
    return Ruff(select=("E4", "E7", "E9", "F"), isolated=True)


def _build_pylint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Pylint:
    """Build an isolated Pylint backend checking unreachable code."""
    rcfile = tmp_path / "empty.pylintrc"
    if not rcfile.exists():
        rcfile.write_text("", encoding="utf-8")
    pylint_home = tmp_path / "pylint-cache"
    pylint_home.mkdir(exist_ok=True)
    monkeypatch.setenv("PYLINTHOME", str(pylint_home))
    return Pylint(
        disable=("all",),
        extra_args=(
            f"--rcfile={rcfile}",
            "--enable=unreachable",
            "--reports=n",
            "--score=n",
            "--persistent=n",
            "--jobs=1",
        ),
    )


def _build_mypy(tmp_path: Path) -> MyPy:
    """Build an isolated MyPy backend independent of MYPYPATH with unused-ignore checks."""
    cfg = tmp_path / "mypy.ini"
    if not cfg.exists():
        cfg.write_text(
            f"[mypy]\nmypy_path = {(PROJECT_ROOT / 'src').as_posix()}\n",
            encoding="utf-8",
        )
    cache_dir = tmp_path / "mypy-cache"
    return MyPy(
        warn_unreachable=True,
        check_untyped_defs=True,
        config_file=cfg,
        extra_args=(
            "--warn-unused-ignores",
            "--show-column-numbers",
            "--no-pretty",
            f"--cache-dir={cache_dir}",
        ),
    )


def _build_backend(
    tool: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Ruff | Pylint | MyPy:
    """Instantiate the requested isolated linter backend."""
    if tool == "ruff":
        return _build_ruff()
    if tool == "pylint":
        return _build_pylint(tmp_path, monkeypatch)
    if tool == "mypy":
        return _build_mypy(tmp_path)
    raise ValueError(f"Unsupported linter tool: {tool!r}")


def _format_diagnostics(diagnostics: Sequence[LinterDiagnostic]) -> str:
    """Render structured LinterDiagnostic findings for actionable assertion output."""
    lines = [
        f"[{diag.linter_name}] {diag.file_path}:{diag.line}:{diag.column} "
        f"{diag.rule_id}: {diag.message}"
        for diag in diagnostics
    ]
    return f"Found {len(diagnostics)} diagnostic(s):\n" + "\n".join(lines)


@pytest.mark.parametrize("tool", TOOLS)
def test_src_lint(tool: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run Ruff, Pylint, and MyPy on src/qb_cubie via AstLinter without MYPYPATH."""
    _assert_src_root_non_empty()
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(_build_backend(tool, tmp_path, monkeypatch))
    diagnostics = linter.check(SRC_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.parametrize("tool", TOOLS)
def test_top_level_tests_lint(
    tool: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Run Ruff, Pylint, and MyPy on top-level tests/test_*.py without MYPYPATH."""
    files = _top_level_test_files()
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(_build_backend(tool, tmp_path, monkeypatch))
    diagnostics: list[LinterDiagnostic] = []
    for path in files:
        diagnostics.extend(linter.check(path))
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.parametrize(
    "tool, code, expected_rule_id",
    [
        ("ruff", "print(undefined_name)\n", "F821"),
        ("pylint", "def sample():\n    return 1\n    print('dead')\n", "W0101"),
        ("mypy", "def sample():\n    return 1\n    print('dead')\n", "unreachable"),
        ("mypy", "value: int = 1  # type: ignore[assignment]\n", "unused-ignore"),
    ],
    ids=["ruff-f821", "pylint-w0101", "mypy-unreachable", "mypy-unused-ignore"],
)
def test_linter_detects_regressions(
    tool: str,
    code: str,
    expected_rule_id: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Calibrate each AstLinter backend against a real faulty probe module."""
    probe = tmp_path / "probe.py"
    probe.write_text(code, encoding="utf-8")
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(_build_backend(tool, tmp_path, monkeypatch))
    diagnostics = linter.check(probe)
    assert len(diagnostics) >= 1, f"Expected {expected_rule_id} from {tool}, got no diagnostics."
    rule_ids = {diag.rule_id for diag in diagnostics}
    assert expected_rule_id in rule_ids, _format_diagnostics(diagnostics)


@pytest.mark.parametrize("tool", TOOLS)
def test_linter_accepts_clean_source(
    tool: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Positive control: clean Python code triggers zero diagnostics on each backend."""
    probe = tmp_path / "probe.py"
    probe.write_text("def sample() -> int:\n    return 1\n", encoding="utf-8")
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(_build_backend(tool, tmp_path, monkeypatch))
    diagnostics = linter.check(probe)
    assert diagnostics == [], _format_diagnostics(diagnostics)


def test_ast_linter_aggregates_all_configured_backends(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A combined AstLinter(Ruff, Pylint, MyPy) aggregates diagnostics from all three backends."""
    probe = tmp_path / "multi_defect.py"
    probe.write_text(MULTI_DEFECT_PROBE, encoding="utf-8")
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(
        _build_ruff(),
        _build_pylint(tmp_path, monkeypatch),
        _build_mypy(tmp_path),
    )
    diagnostics = linter.check(probe)
    rule_ids = {diag.rule_id for diag in diagnostics}
    linter_names = {diag.linter_name for diag in diagnostics}
    assert {"F821", "W0101", "unused-ignore"}.issubset(rule_ids), _format_diagnostics(diagnostics)
    assert linter_names == {"Ruff", "Pylint", "Mypy"}, _format_diagnostics(diagnostics)


def test_ast_linter_checks_pyvenv_module_while_excluding_venv(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Default .venv exclusion excludes .venv/ directories without swallowing pyvenv.py modules."""
    pkg = tmp_path / "pkg"
    venv_dir = pkg / ".venv"
    venv_dir.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "pyvenv.py").write_text(MULTI_DEFECT_PROBE, encoding="utf-8")
    (venv_dir / "ignored.py").write_text(IGNORED_VENV_PROBE, encoding="utf-8")
    monkeypatch.delenv("MYPYPATH", raising=False)

    linter = AstLinter(
        _build_ruff(),
        _build_pylint(tmp_path, monkeypatch),
        _build_mypy(tmp_path),
    )
    diagnostics = linter.check(pkg)
    pyvenv_linters = {
        diag.linter_name for diag in diagnostics if Path(diag.file_path).name == "pyvenv.py"
    }
    pyvenv_rules = {
        diag.rule_id for diag in diagnostics if Path(diag.file_path).name == "pyvenv.py"
    }
    assert pyvenv_linters == {"Ruff", "Pylint", "Mypy"}, _format_diagnostics(diagnostics)
    assert {"F821", "W0101", "unused-ignore"}.issubset(pyvenv_rules), _format_diagnostics(diagnostics)
    assert all(Path(diag.file_path).name != "ignored.py" for diag in diagnostics), (
        _format_diagnostics(diagnostics)
    )


@pytest.mark.fast
def test_top_level_tests_have_no_inline_suppressions() -> None:
    """Enforce zero inline linter suppressions across all top-level tests/test_*.py files."""
    files = _top_level_test_files()
    linter = AstLinter(SourceLinter([NoInlineSuppressionRule()]))
    diagnostics: list[LinterDiagnostic] = []
    for path in files:
        diagnostics.extend(linter.check(path))
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.fast
def test_src_has_no_blanket_or_disallowed_suppressions() -> None:
    """Enforce zero blanket type-ignore/noqa, pylint-disable, or pyright-ignore comments in src/qb_cubie."""
    _assert_src_root_non_empty()
    linter = AstLinter(SourceLinter([NoInlineSuppressionRule(patterns=SRC_FORBIDDEN_SUPPRESSIONS)]))
    diagnostics = linter.check(SRC_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.fast
def test_source_linter_suppression_calibration() -> None:
    """Calibrate both strict and src-blanket NoInlineSuppressionRule policies."""
    strict_linter = AstLinter(SourceLinter([NoInlineSuppressionRule()]))
    src_linter = AstLinter(SourceLinter([NoInlineSuppressionRule(patterns=SRC_FORBIDDEN_SUPPRESSIONS)]))

    strict_faults = (
        "value: int = 1  # type: ignore[assignment]\n",
        "value = 1  # noqa: BLE001\n",
    )
    for source in strict_faults:
        diags = strict_linter.check(source)
        assert len(diags) == 1 and diags[0].rule_id == "META-NO-INLINE-SUPPRESSION"
    assert strict_linter.check("answer: int = 42  # regular comment\n") == []

    src_faults = (
        "value = 1  # type: ignore\n",
        "value = 1  # type: ignore  # missing code\n",
        "value = 1  # noqa\n",
        "value = 1  # noqa  # missing code\n",
        "value = 1  # pylint: disable=unreachable\n",
        "value = 1  # pyright: ignore[reportGeneralTypeIssues]\n",
    )
    for source in src_faults:
        diags = src_linter.check(source)
        assert len(diags) == 1 and diags[0].rule_id == "META-NO-INLINE-SUPPRESSION", source

    src_allowed = (
        "import cloudpickle  # type: ignore[import-untyped]\n",
        "import loky  # type: ignore[import-untyped]  # no PEP 561 stubs\n",
        "try:\n    pass\nexcept Exception:  # noqa: BLE001 -- process boundary\n    pass\n",
    )
    for source in src_allowed:
        assert src_linter.check(source) == [], source
