"""Check src/qb_cubie and tests via qb_cubie.AstLinter, SourceLinter, and central LintWaiver."""

from __future__ import annotations

import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from qb_cubie import (
    STALE_WAIVER_RULE_ID,
    AstLinter,
    LinterDiagnostic,
    LintWaiver,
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
ALL_TESTS_EXCLUDES: tuple[str, ...] = (".arenas", "tests/fixtures/bad_code.py")

SRC_RUFF_WAIVER_SPECS: tuple[tuple[str, str, str, str], ...] = (
    (
        "src/qb_cubie/core/_ebt_evaluation.py",
        "BLE001",
        "filesystem_entry",
        "User filesystem predicate boundary captures arbitrary predicate exceptions.",
    ),
    (
        "src/qb_cubie/core/_execution.py",
        "BLE001",
        "CaptureTarget.__call__",
        "Target execution boundary captures arbitrary user exceptions into RunOutcome.",
    ),
    (
        "src/qb_cubie/core/arenas/_tempfs_runner.py",
        "BLE001",
        "_call_target",
        "Subprocess runner boundary captures arbitrary target exceptions for IPC transport.",
    ),
    (
        "src/qb_cubie/core/arenas/_tempfs_runner.py",
        "BLE001",
        "_serialize_result",
        "Subprocess runner boundary falls back when result serialization fails.",
    ),
    (
        "src/qb_cubie/core/ebt.py",
        "BLE001",
        "EBT._cleanup_arena",
        "Arena teardown protects the primary failure by attaching cleanup errors as notes.",
    ),
    (
        "src/qb_cubie/core/multiprocessors.py",
        "BLE001",
        "_TaskFailure.__reduce__",
        "Cross-process failure pickling falls back cleanly when payload serialization fails.",
    ),
    (
        "src/qb_cubie/core/multiprocessors.py",
        "BLE001",
        "_restore_task_failure",
        "Cross-process failure restoration falls back when exception unpickling fails.",
    ),
    (
        "src/qb_cubie/core/multiprocessors.py",
        "BLE001",
        "MultiprocessRunner._run",
        "Worker orchestration captures arbitrary worker exceptions into structured failures.",
    ),
    (
        "src/qb_cubie/core/multiprocessors.py",
        "BLE001",
        "MultiprocessRunner._cleanup",
        "Worker pool teardown suppresses secondary shutdown exceptions safely.",
    ),
    (
        "src/qb_cubie/core/reporter.py",
        "BLE001",
        "JsonReporter._description",
        "JSON reporting falls back safely if custom object description raises.",
    ),
    (
        "src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py",
        "S102",
        "_execute_single_step",
        "DocEnsurance intentionally executes verified Markdown Python snippets via exec.",
    ),
    (
        "src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py",
        "BLE001",
        "_execute_single_step",
        "DocEnsurance captures arbitrary snippet runtime exceptions to compare against raises=.",
    ),
    (
        "src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py",
        "B010",
        "DocEnsurance._configure_arena",
        "Optional runtime timeout attribute is set dynamically on heterogeneous Arena instances.",
    ),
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


def build_src_ruff_waivers() -> tuple[LintWaiver, ...]:
    """Instantiate the 13 central symbol-scoped Ruff LintWaiver entries for src/qb_cubie."""
    return tuple(
        LintWaiver(path=path, rule_id=rule_id, symbol=symbol, tool="Ruff", reason=reason)
        for path, rule_id, symbol, reason in SRC_RUFF_WAIVER_SPECS
    )


def _assert_src_root_non_empty() -> None:
    """Guard against vacuous scans by checking whether src/qb_cubie and pyvenv.py exist."""
    assert SRC_ROOT.is_dir(), f"Expected source package directory at {SRC_ROOT}."
    assert (SRC_ROOT / "core" / "arenas" / "pyvenv.py").is_file()
    assert any(SRC_ROOT.rglob("*.py")), f"No Python modules found under {SRC_ROOT}."


def _assert_tests_root_non_empty() -> None:
    """Guard against vacuous test scans by checking whether top-level and nested test modules exist."""
    assert TESTS_ROOT.is_dir(), f"Expected tests directory at {TESTS_ROOT}."
    for name in ("test_lint.py", "test_doc_frame.py", "test_doc_ensurance.py"):
        assert (TESTS_ROOT / name).is_file()
    assert (
        TESTS_ROOT
        / "tests_core"
        / "tests_services"
        / "tests_doc_frame"
        / "test_docframe_foot_and_ruleset.py"
    ).is_file()
    assert any(TESTS_ROOT.rglob("*.py")), f"No Python modules found under {TESTS_ROOT}."


def _format_ini_value(value: Any) -> str:
    """Render a TOML override value into mypy.ini INI syntax."""
    if isinstance(value, bool):
        return "True" if value else "False"
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value)


def _load_mypy_override_sections() -> list[str]:
    """Read [[tool.mypy.overrides]] from pyproject.toml and render mypy.ini sections."""
    pyproject = PROJECT_ROOT / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    overrides = data.get("tool", {}).get("mypy", {}).get("overrides", ())
    sections: list[str] = []
    for entry in overrides:
        modules = entry.get("module", ())
        module_list = (modules,) if isinstance(modules, str) else tuple(modules)
        body = [
            f"{key} = {_format_ini_value(value)}"
            for key, value in entry.items()
            if key != "module"
        ]
        for module_name in module_list:
            sections.append("\n".join([f"[mypy-{module_name}]", *body]))
    return sections


def _build_ruff() -> Ruff:
    """Build an isolated Ruff backend covering syntax, imports, BLE001, S102, and B010."""
    return Ruff(select=("E4", "E7", "E9", "F", "BLE001", "S102", "B010"), isolated=True)


def _build_pylint(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    ignore: Sequence[str] = (),
) -> Pylint:
    """Build an isolated Pylint backend checking unreachable code."""
    rcfile = tmp_path / "empty.pylintrc"
    if not rcfile.exists():
        rcfile.write_text("", encoding="utf-8")
    pylint_home = tmp_path / "pylint-cache"
    pylint_home.mkdir(exist_ok=True)
    monkeypatch.setenv("PYLINTHOME", str(pylint_home))
    extra_args = [
        f"--rcfile={rcfile}",
        "--enable=unreachable",
        "--reports=n",
        "--score=n",
        "--persistent=n",
        "--jobs=1",
    ]
    if ignore:
        extra_args.append(f"--ignore={','.join(ignore)}")
    return Pylint(
        disable=("all",),
        extra_args=tuple(extra_args),
    )


def _build_mypy(tmp_path: Path, *, platform: str | None = None) -> MyPy:
    """Build an isolated MyPy backend independent of MYPYPATH with pyproject.toml overrides."""
    cfg = tmp_path / "mypy.ini"
    if not cfg.exists():
        sections = [
            f"[mypy]\nmypy_path = {(PROJECT_ROOT / 'src').as_posix()}",
            *_load_mypy_override_sections(),
        ]
        cfg.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    cache_name = f"mypy-cache-{platform}" if platform is not None else "mypy-cache"
    cache_dir = tmp_path / cache_name
    extra_args = [
        "--warn-unused-ignores",
        "--show-column-numbers",
        "--no-pretty",
        f"--cache-dir={cache_dir}",
    ]
    if platform is not None:
        extra_args.extend(["--platform", platform])
    return MyPy(
        warn_unreachable=True,
        check_untyped_defs=True,
        config_file=cfg,
        extra_args=tuple(extra_args),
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
    """Run Ruff (with central waivers), Pylint, and MyPy on src/qb_cubie without MYPYPATH."""
    _assert_src_root_non_empty()
    monkeypatch.delenv("MYPYPATH", raising=False)
    backend = _build_backend(tool, tmp_path, monkeypatch)
    if tool == "ruff":
        linter = AstLinter(
            backend,
            waivers=build_src_ruff_waivers(),
            waiver_base_dir=PROJECT_ROOT,
        )
    else:
        linter = AstLinter(backend)
    diagnostics = linter.check(SRC_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.parametrize("tool", TOOLS)
def test_all_tests_lint(
    tool: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Run Ruff, Pylint, and MyPy across all of tests/ (excluding .arenas and fixtures/bad_code.py)."""
    _assert_tests_root_non_empty()
    monkeypatch.delenv("MYPYPATH", raising=False)
    backend = (
        _build_pylint(tmp_path, monkeypatch, ignore=("bad_code.py",))
        if tool == "pylint"
        else _build_backend(tool, tmp_path, monkeypatch)
    )
    linter = AstLinter(backend, excludes=ALL_TESTS_EXCLUDES)
    diagnostics = linter.check(TESTS_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.parametrize("platform", ("linux", "darwin", "win32"))
def test_all_tests_mypy_cross_platform(
    platform: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Run MyPy across tests/ for all CI target platforms with identical flags and excludes."""
    _assert_tests_root_non_empty()
    assert ALL_TESTS_EXCLUDES == (".arenas", "tests/fixtures/bad_code.py")
    monkeypatch.delenv("MYPYPATH", raising=False)
    linter = AstLinter(_build_mypy(tmp_path, platform=platform), excludes=ALL_TESTS_EXCLUDES)
    diagnostics = linter.check(TESTS_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.parametrize(
    "tool, code, expected_rule_id",
    [
        ("ruff", "print(undefined_name)\n", "F821"),
        (
            "ruff",
            "def f() -> int:\n    try:\n        return 1\n    except Exception:\n        return 0\n",
            "BLE001",
        ),
        ("ruff", "def f(src: str) -> None:\n    exec(src)\n", "S102"),
        ("ruff", "def f(obj: object) -> None:\n    setattr(obj, 'timeout', 1)\n", "B010"),
        ("pylint", "def sample():\n    return 1\n    print('dead')\n", "W0101"),
        ("mypy", "def sample():\n    return 1\n    print('dead')\n", "unreachable"),
        ("mypy", "value: int = 1  # type: ignore[assignment]\n", "unused-ignore"),
    ],
    ids=[
        "ruff-f821",
        "ruff-ble001",
        "ruff-s102",
        "ruff-b010",
        "pylint-w0101",
        "mypy-unreachable",
        "mypy-unused-ignore",
    ],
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


def test_ruff_waiver_calibration(tmp_path: Path) -> None:
    """Calibrate symbol-scoped Ruff waivers: suppress target, fail neighbor, flag stale waiver."""
    probe = tmp_path / "waiver_probe.py"
    probe.write_text(
        "def allowed_boundary() -> int:\n"
        "    try:\n"
        "        return 1\n"
        "    except Exception:\n"
        "        return 0\n\n"
        "def unwaived_neighbor() -> int:\n"
        "    try:\n"
        "        return 2\n"
        "    except Exception:\n"
        "        return 0\n",
        encoding="utf-8",
    )

    raw_diags = AstLinter(_build_ruff()).check(probe)
    assert [diag.rule_id for diag in raw_diags] == ["BLE001", "BLE001"], _format_diagnostics(raw_diags)

    target_waiver = LintWaiver(
        path="waiver_probe.py",
        rule_id="BLE001",
        symbol="allowed_boundary",
        tool="Ruff",
        reason="Calibrate symbol-scoped waiver on target boundary.",
    )
    scoped_diags = AstLinter(
        _build_ruff(),
        waivers=[target_waiver],
        waiver_base_dir=tmp_path,
    ).check(probe)
    assert len(scoped_diags) == 1, _format_diagnostics(scoped_diags)
    assert scoped_diags[0].rule_id == "BLE001"
    assert scoped_diags[0].line == 10

    both_waived_with_stale = [
        target_waiver,
        LintWaiver(
            path="waiver_probe.py",
            rule_id="BLE001",
            symbol="unwaived_neighbor",
            tool="Ruff",
            reason="Cover neighbor during stale-waiver probe.",
        ),
        LintWaiver(
            path="waiver_probe.py",
            rule_id="S102",
            symbol="allowed_boundary",
            tool="Ruff",
            reason="Unused S102 waiver must trigger stale diagnostic.",
        ),
    ]
    stale_diags = AstLinter(
        _build_ruff(),
        waivers=both_waived_with_stale,
        waiver_base_dir=tmp_path,
    ).check(probe)
    assert len(stale_diags) == 1, _format_diagnostics(stale_diags)
    assert stale_diags[0].rule_id == STALE_WAIVER_RULE_ID == "CUBIE-WAIVER-STALE"
    assert stale_diags[0].severity == "error"
    assert stale_diags[0].linter_name == "AstLinter"
    assert stale_diags[0].node_type == "WAIVER"


@pytest.mark.parametrize("tool", TOOLS)
def test_linter_accepts_clean_source(
    tool: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Positive control: clean Python code should trigger zero diagnostics on each backend."""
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
    """A combined AstLinter(Ruff, Pylint, MyPy) should aggregate diagnostics from all three backends."""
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
    """Default .venv exclusion should skip .venv/ directories without swallowing pyvenv.py modules."""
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
def test_src_has_no_inline_suppressions() -> None:
    """Check for zero inline linter suppressions across src/qb_cubie."""
    _assert_src_root_non_empty()
    linter = AstLinter(SourceLinter([NoInlineSuppressionRule()]))
    diagnostics = linter.check(SRC_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.fast
def test_all_tests_have_no_inline_suppressions() -> None:
    """Check for zero inline linter suppressions across tests/ (excluding .arenas)."""
    _assert_tests_root_non_empty()
    linter = AstLinter(SourceLinter([NoInlineSuppressionRule()], excludes=[".arenas"]))
    diagnostics = linter.check(TESTS_ROOT)
    assert diagnostics == [], _format_diagnostics(diagnostics)


@pytest.mark.fast
def test_source_linter_suppression_calibration() -> None:
    """Calibrate strict NoInlineSuppressionRule across blanket and code-specific suppressions."""
    strict_linter = AstLinter(SourceLinter([NoInlineSuppressionRule()]))

    strict_faults = (
        "value = 1  # noqa\n",
        "value = 1  # noqa: BLE001\n",
        "value: int = 1  # type: ignore\n",
        "value: int = 1  # type: ignore[assignment]\n",
        "value = 1  # pylint: disable=all\n",
        "value = 1  # pylint: disable=unreachable\n",
        "value = 1  # pyright: ignore\n",
        "value = 1  # pyright: ignore[reportGeneralTypeIssues]\n",
    )
    for source in strict_faults:
        diags = strict_linter.check(source)
        assert len(diags) == 1 and diags[0].rule_id == "META-NO-INLINE-SUPPRESSION", source

    positive_controls = (
        "answer: int = 42  # regular comment explaining business logic\n",
        'literal = "# noqa: BLE001 # type: ignore[assignment] # pylint: disable=all # pyright: ignore"\n',
    )
    for source in positive_controls:
        assert strict_linter.check(source) == [], source
