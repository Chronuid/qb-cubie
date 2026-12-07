"""RED contracts for optional Ruff adapter, JSON integrity, process status, and STATE-GUARDs (RUN-2, M10-M15)."""

import importlib
import json
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

import qb_cubie
import qb_cubie.core
import qb_cubie.core.linters
from qb_cubie import EBT, AstLinter, ExceptionExpectation, LinterDiagnostic, WorldState

CLEAN_SOURCE = "x = 1\n"
VIOLATION_SOURCE = "import os\nprint(missing)\n"
SYNTAX_ERROR_SOURCE = "def broken(:\n"

VALID_FINDING: dict[str, Any] = {
    "filename": "-",
    "code": "F401",
    "name": "unused-import",
    "location": {"row": 1, "column": 8},
    "message": "`os` imported but unused",
    "severity": "error",
    "fix": {"message": "Remove unused import: `os`"},
}


def _resolve_ruff_module() -> Any:
    """Dynamically import qb_cubie.core.linters.ruff without breaking collection in PHASE_RED."""
    return importlib.import_module("qb_cubie.core.linters.ruff")


def _resolve_ruff_class() -> Any:
    """Dynamically resolve the Ruff adapter class without breaking collection in PHASE_RED."""
    return _resolve_ruff_module().Ruff


def _build_ruff(*args: Any, **kwargs: Any) -> Any:
    """Instantiate Ruff dynamically so static mypy remains green during PHASE_RED."""
    ruff_cls = _resolve_ruff_class()
    return ruff_cls(*args, **kwargs)


@pytest.fixture
def simulated_ruff_process(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., list[tuple[list[str], str | None]]]:
    """Replace only subprocess.run in Ruff while keeping command building and JSON parsing real."""
    calls: list[tuple[list[str], str | None]] = []

    def configure(
        returncode: int,
        stdout: str = "[]",
        stderr: str = "",
    ) -> list[tuple[list[str], str | None]]:
        ruff_module = _resolve_ruff_module()

        def run(
            cmd: list[str],
            *,
            input: str | None = None,
            text: bool,
            capture_output: bool,
            encoding: str | None = None,
            errors: str | None = None,
        ) -> subprocess.CompletedProcess[str]:
            assert text is True
            assert capture_output is True
            assert encoding == "utf-8"
            assert errors == "replace"
            calls.append((list(cmd), input))
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

        monkeypatch.setattr(ruff_module.subprocess, "run", run)
        return calls

    return configure


# --- M10: Public re-exports, lazy resolution, and installation hint ---


def test_ruff_public_exports_and_all_identity() -> None:
    """Ruff should be identically exported from qb_cubie, qb_cubie.core, and qb_cubie.core.linters."""
    direct_cls = _resolve_ruff_class()
    top_pkg: Any = qb_cubie
    core_pkg: Any = qb_cubie.core
    linters_pkg: Any = qb_cubie.core.linters
    top_cls = top_pkg.Ruff
    core_cls = core_pkg.Ruff
    linters_cls = linters_pkg.Ruff

    assert top_cls is direct_cls
    assert core_cls is direct_cls
    assert linters_cls is direct_cls
    assert "Ruff" in qb_cubie.__all__
    assert "Ruff" in qb_cubie.core.__all__
    assert "Ruff" in getattr(linters_pkg, "__all__", ())
    assert direct_cls().name == "Ruff"


def test_ruff_missing_binary_is_lazy_and_omits_linters_extra_hint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing ruff should allow instantiation and fail at check() with a QB_CUBIE_RUFF_PATH hint."""
    monkeypatch.delenv("QB_CUBIE_RUFF_PATH", raising=False)
    monkeypatch.setattr("qb_cubie.core.linter.shutil.which", lambda _: None)
    monkeypatch.setattr("qb_cubie.core.linter.importlib.util.find_spec", lambda _: None)

    ruff = _build_ruff()
    with pytest.raises(RuntimeError) as error:
        ruff.check(CLEAN_SOURCE)

    message = str(error.value)
    assert "ruff" in message.lower()
    assert "QB_CUBIE_RUFF_PATH" in message
    assert "qb-cubie[linters]" not in message


def test_ruff_env_var_executable_override(
    monkeypatch: pytest.MonkeyPatch,
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
) -> None:
    """QB_CUBIE_RUFF_PATH should override executable discovery."""
    monkeypatch.setenv("QB_CUBIE_RUFF_PATH", "custom-env-ruff")
    calls = simulated_ruff_process(0, "[]")

    result = EBT(
        target=_build_ruff().check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()

    assert result is not None
    assert result.evaluation is True
    assert calls == [
        (["custom-env-ruff", "check", "--output-format=json", "--no-cache", "-"], CLEAN_SOURCE)
    ]


# --- M11: Real Ruff checks (in-memory, file, syntax error) & diagnostic mapping ---


def test_ruff_in_memory_detects_f401_and_f821_with_exact_fields() -> None:
    """AstLinter(Ruff(...)) should map F401 and F821 from stdin into expected LinterDiagnostic fields."""
    linter = AstLinter(_build_ruff(isolated=True, select=["F401", "F821"]))

    def matches_f401_and_f821(diagnostics: list[LinterDiagnostic]) -> bool:
        if len(diagnostics) != 2:
            return False
        by_code = {diag.rule_id: diag for diag in diagnostics}
        if set(by_code) != {"F401", "F821"}:
            return False
        f401 = by_code["F401"]
        f821 = by_code["F821"]
        return (
            f401.linter_name == "Ruff"
            and f401.file_path == "-"
            and f401.line == 1
            and f401.column == 8
            and f401.severity == "error"
            and f401.node_name == "unused-import"
            and "os" in f401.message
            and isinstance(f401.suggestions, str)
            and "os" in f401.suggestions
            and f821.linter_name == "Ruff"
            and f821.file_path == "-"
            and f821.line == 2
            and f821.column == 7
            and f821.severity == "error"
            and f821.node_name == "undefined-name"
            and "missing" in f821.message
            and f821.suggestions is None
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(VIOLATION_SOURCE,)),
        post=WorldState(returns=matches_f401_and_f821),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_ruff_file_target_clean_violation_and_syntax_error(tmp_path: Path) -> None:
    """Real Ruff should handle clean files, violating files, and syntax errors consistently."""
    clean_file = tmp_path / "clean.py"
    clean_file.write_text(CLEAN_SOURCE, encoding="utf-8")
    bad_file = tmp_path / "bad.py"
    bad_file.write_text(VIOLATION_SOURCE, encoding="utf-8")

    linter = _build_ruff(isolated=True, select=["F401", "F821"])

    clean_res = EBT(
        target=linter.check,
        pre=WorldState(args=(clean_file,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert clean_res is not None
    assert clean_res.evaluation is True

    expected_bad_path = bad_file.resolve()

    def matches_bad_file(diagnostics: list[LinterDiagnostic]) -> bool:
        return (
            len(diagnostics) == 2
            and {diag.rule_id for diag in diagnostics} == {"F401", "F821"}
            and all(diag.linter_name == "Ruff" for diag in diagnostics)
            and all(diag.severity == "error" for diag in diagnostics)
            and all(Path(diag.file_path).resolve() == expected_bad_path for diag in diagnostics)
        )

    bad_res = EBT(
        target=linter.check,
        pre=WorldState(args=(bad_file,)),
        post=WorldState(returns=matches_bad_file),
        reporter=None,
    ).run()
    assert bad_res is not None
    assert bad_res.evaluation is True

    def matches_syntax_error(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) >= 1 and all(
            diag.linter_name == "Ruff"
            and diag.rule_id == "invalid-syntax"
            and diag.severity == "error"
            and diag.line >= 1
            for diag in diagnostics
        )

    syntax_res = EBT(
        target=_build_ruff(isolated=True).check,
        pre=WorldState(args=(SYNTAX_ERROR_SOURCE,)),
        post=WorldState(returns=matches_syntax_error),
        reporter=None,
    ).run()
    assert syntax_res is not None
    assert syntax_res.evaluation is True


def test_ruff_fallback_fields_for_legacy_json_shape(
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
) -> None:
    """When code or severity is omitted/null, Ruff should fall back to name and 'error'."""
    legacy_payload = [
        {
            "filename": "sample.py",
            "code": None,
            "name": "syntax-error",
            "location": {"row": 3, "column": 5},
            "message": "Unexpected token",
            "fix": {"message": ""},
        }
    ]
    simulated_ruff_process(1, json.dumps(legacy_payload))
    expected = LinterDiagnostic(
        file_path="sample.py",
        linter_name="Ruff",
        rule_id="syntax-error",
        line=3,
        column=5,
        message="Unexpected token",
        severity="error",
        node_name="syntax-error",
        suggestions=None,
    )

    result = EBT(
        target=_build_ruff(executable="ruff-test-double").check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[expected]),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True
    assert isinstance(result.traces, list)
    assert result.traces[0].outcome.returns == [expected]


# --- M12: CLI options (select, ignore, isolated, extra_args, --extend-exclude) ---


def test_ruff_cli_flags_and_sorted_extend_exclude(
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
    tmp_path: Path,
) -> None:
    """Ruff should build canonical CLI flags and emit sorted --extend-exclude only for Path targets."""
    calls = simulated_ruff_process(0, "[]")
    linter = _build_ruff(
        executable=("ruff-test-double",),
        excludes=["z_dir", "a_dir"],
        select=("F401", "F821"),
        ignore=("E501",),
        isolated=True,
        extra_args=("--preview",),
    )

    for target in (CLEAN_SOURCE, tmp_path):
        result = EBT(
            target=linter.check,
            pre=WorldState(args=(target,)),
            post=WorldState(returns=[]),
            reporter=None,
        ).run()
        assert result is not None
        assert result.evaluation is True

    assert calls == [
        (
            [
                "ruff-test-double",
                "check",
                "--output-format=json",
                "--no-cache",
                "--isolated",
                "--select=F401,F821",
                "--ignore=E501",
                "--preview",
                "-",
            ],
            CLEAN_SOURCE,
        ),
        (
            [
                "ruff-test-double",
                "check",
                "--output-format=json",
                "--no-cache",
                "--isolated",
                "--select=F401,F821",
                "--ignore=E501",
                "--extend-exclude",
                "a_dir",
                "--extend-exclude",
                "z_dir",
                "--preview",
                str(tmp_path),
            ],
            None,
        ),
    ]


def test_ruff_real_select_ignore_isolated_and_directory_excludes(tmp_path: Path) -> None:
    """Real Ruff should honor ignore filtering, isolated vs pyproject.toml, and directory excludes."""
    ignore_linter = _build_ruff(isolated=True, select=["F401", "F821"], ignore=["F401"])

    def only_f821(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].linter_name == "Ruff"
            and diagnostics[0].rule_id == "F821"
            and diagnostics[0].line == 2
            and diagnostics[0].severity == "error"
        )

    ignore_res = EBT(
        target=ignore_linter.check,
        pre=WorldState(args=(VIOLATION_SOURCE,)),
        post=WorldState(returns=only_f821),
        reporter=None,
    ).run()
    assert ignore_res is not None
    assert ignore_res.evaluation is True

    iso_root = tmp_path / "iso_project"
    iso_root.mkdir()
    (iso_root / "pyproject.toml").write_text(
        '[tool.ruff.lint]\nignore = ["F401"]\n',
        encoding="utf-8",
    )
    iso_sample = iso_root / "sample.py"
    iso_sample.write_text("import os\n", encoding="utf-8")

    non_isolated = EBT(
        target=_build_ruff(isolated=False).check,
        pre=WorldState(args=(iso_sample,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert non_isolated is not None
    assert non_isolated.evaluation is True

    def detects_f401(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].linter_name == "Ruff"
            and diagnostics[0].rule_id == "F401"
            and diagnostics[0].line == 1
        )

    isolated = EBT(
        target=_build_ruff(isolated=True).check,
        pre=WorldState(args=(iso_sample,)),
        post=WorldState(returns=detects_f401),
        reporter=None,
    ).run()
    assert isolated is not None
    assert isolated.evaluation is True

    excl_root = tmp_path / "excl_project"
    excl_root.mkdir()
    (excl_root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    for sub in (".venv", "__pycache__", "custom_dir", "src"):
        folder = excl_root / sub
        folder.mkdir()
        (folder / "bad.py").write_text("import os\n", encoding="utf-8")

    expected_src = (excl_root / "src" / "bad.py").resolve()
    dir_linter = _build_ruff(
        isolated=True,
        select=["F401"],
        excludes=[".venv", "__pycache__", "custom_dir"],
    )

    def only_src_f401(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].linter_name == "Ruff"
            and diagnostics[0].rule_id == "F401"
            and Path(diagnostics[0].file_path).resolve() == expected_src
        )

    excl_res = EBT(
        target=dir_linter.check,
        pre=WorldState(args=(excl_root,)),
        post=WorldState(returns=only_src_f401),
        reporter=None,
    ).run()
    assert excl_res is not None
    assert excl_res.evaluation is True


# --- M13: Process status guard ---


@pytest.mark.parametrize(
    "returncode",
    [-9, -15, 2, 127],
    ids=["killed", "terminated", "usage-error", "missing-command"],
)
@pytest.mark.parametrize(
    "stdout, stderr",
    [
        ("", ""),
        ("", "fatal ruff error\n"),
        ("[]", ""),
        (json.dumps([VALID_FINDING]), "partial analysis\n"),
    ],
    ids=["silent", "stderr-only", "empty-json", "partial-json"],
)
def test_ruff_invalid_process_status_cannot_publish_an_analysis(
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
    returncode: int,
    stdout: str,
    stderr: str,
) -> None:
    """Exit codes outside (0, 1) should propagate as RuntimeError with diagnostics suppressed."""
    calls = simulated_ruff_process(returncode, stdout, stderr)
    reports: list[Any] = []

    class RecordingReporter:
        def report(self, trace: Any) -> None:
            reports.append(trace)

    case = EBT(
        target=_build_ruff(executable="ruff-test-double").check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=RecordingReporter(),
    )
    with pytest.raises(RuntimeError) as error:
        case.run()

    assert len(calls) == 1
    assert reports == []
    assert case.run_trace is None
    message = str(error.value)
    assert "Ruff" in message
    assert "Invalid process status" in message
    assert re.search(rf"(?<![\w-]){returncode}(?!\w)", message)
    for argument in calls[0][0]:
        assert argument in message
    for output in (stdout, stderr):
        if output.strip():
            assert output.strip() in message


def test_ruff_negative_ebt_expectation_does_not_accept_tool_crash(
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
) -> None:
    """Even under EBT(expect=False), a Ruff process crash should raise RuntimeError."""
    simulated_ruff_process(-9, "", "killed")
    with pytest.raises(RuntimeError, match=r"Ruff.*Invalid process status"):
        EBT(
            target=_build_ruff(executable="ruff-test-double").check,
            pre=WorldState(args=(CLEAN_SOURCE,)),
            post=WorldState(returns=[]),
            expect=False,
            reporter=None,
        ).run()


def test_ruff_real_child_exit_and_invalid_flag() -> None:
    """Real subprocess exit code 2 (stand-in and invalid Ruff flag) should fail closed."""
    stand_in = EBT(
        target=_build_ruff(executable=[sys.executable, "-c", "raise SystemExit(2)"]).check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    )
    with pytest.raises(RuntimeError, match=r"Ruff.*exit code 2"):
        stand_in.run()
    assert stand_in.run_trace is None

    bad_flag = EBT(
        target=_build_ruff(extra_args=["--definitely-unknown-flag"]).check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    )
    with pytest.raises(RuntimeError, match=r"Ruff.*exit code 2"):
        bad_flag.run()
    assert bad_flag.run_trace is None


# --- M14: JSON payload integrity guard ---


@pytest.mark.parametrize(
    "returncode, stdout, expected_reason",
    [
        (0, "", "Invalid JSON analysis"),
        (1, "", "Invalid JSON analysis"),
        (1, "[]", "Diagnostic status without diagnostics"),
        (0, "{}", "Invalid JSON analysis"),
        (0, "null", "Invalid JSON analysis"),
        (0, "true", "Invalid JSON analysis"),
        (0, "[broken", "Invalid JSON analysis"),
        (0, "[1]", "Invalid JSON analysis"),
        (1, "[{}]", "Invalid JSON analysis"),
        (1, json.dumps([{**VALID_FINDING, "filename": 123}]), "Invalid JSON analysis"),
        (1, json.dumps([{**VALID_FINDING, "message": None}]), "Invalid JSON analysis"),
        (1, json.dumps([{**VALID_FINDING, "location": {}}]), "Invalid JSON analysis"),
        (
            1,
            json.dumps([{**VALID_FINDING, "location": {"row": True, "column": 1}}]),
            "Invalid JSON analysis",
        ),
        (
            1,
            json.dumps([{**VALID_FINDING, "location": {"row": 1, "column": False}}]),
            "Invalid JSON analysis",
        ),
        (
            1,
            json.dumps([{**VALID_FINDING, "code": None, "name": ""}]),
            "Invalid JSON analysis",
        ),
        (
            1,
            json.dumps([{**VALID_FINDING, "code": "", "name": None}]),
            "Invalid JSON analysis",
        ),
    ],
    ids=[
        "empty-stdout-rc0",
        "empty-stdout-rc1",
        "empty-list-rc1",
        "object-json",
        "null-json",
        "bool-json",
        "broken-json",
        "non-dict-item",
        "empty-dict-item",
        "non-str-filename",
        "non-str-message",
        "missing-location-fields",
        "bool-location-row",
        "bool-location-column",
        "missing-code-and-empty-name",
        "empty-code-and-missing-name",
    ],
)
def test_ruff_malformed_json_or_missing_evidence_is_tool_error(
    simulated_ruff_process: Callable[..., list[tuple[list[str], str | None]]],
    returncode: int,
    stdout: str,
    expected_reason: str,
) -> None:
    """Malformed, incomplete, or contradictory JSON output should raise RuntimeError."""
    simulated_ruff_process(returncode, stdout)
    case = EBT(
        target=_build_ruff(executable="ruff-test-double").check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    )
    with pytest.raises(RuntimeError, match=f"Ruff.*{expected_reason}"):
        case.run()
    assert case.run_trace is None


# --- M15: STATE-GUARDs ---


@pytest.mark.parametrize(
    "kwargs, expected_exc",
    [
        ({"isolated": 1}, TypeError),
        ({"isolated": "true"}, TypeError),
        ({"isolated": None}, TypeError),
        ({"select": "F401"}, TypeError),
        ({"select": b"F401"}, TypeError),
        ({"select": {"F401": True}}, TypeError),
        ({"select": [123]}, TypeError),
        ({"select": [""]}, ValueError),
        ({"select": ["   "]}, ValueError),
        ({"ignore": "E501"}, TypeError),
        ({"ignore": [""]}, ValueError),
        ({"extra_args": "--isolated"}, TypeError),
        ({"extra_args": [""]}, ValueError),
        ({"excludes": ".venv"}, TypeError),
        ({"excludes": [123]}, TypeError),
        ({"executable": []}, ValueError),
        ({"executable": ""}, ValueError),
        ({"executable": "   "}, ValueError),
        ({"executable": [""]}, ValueError),
        ({"executable": 123}, TypeError),
        ({"executable": [123]}, TypeError),
    ],
    ids=[
        "isolated-int",
        "isolated-str",
        "isolated-none",
        "select-bare-str",
        "select-bytes",
        "select-dict",
        "select-non-str-item",
        "select-empty-item",
        "select-blank-item",
        "ignore-bare-str",
        "ignore-empty-item",
        "extra-args-bare-str",
        "extra-args-empty-item",
        "excludes-bare-str",
        "excludes-non-str-item",
        "executable-empty-list",
        "executable-empty-str",
        "executable-blank-str",
        "executable-empty-token",
        "executable-int",
        "executable-non-str-item",
    ],
)
def test_ruff_init_state_guards_reject_invalid_options(
    kwargs: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """Check whether Ruff.__init__ applies strict STATE-GUARDs on all configuration parameters."""
    result = EBT(
        target=_build_ruff,
        pre=WorldState(kwargs=kwargs),
        post=WorldState(raises=ExceptionExpectation(expected_exc, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


@pytest.mark.parametrize(
    "bad_excludes",
    [".venv", b".venv", None, {".venv": True}, [123]],
    ids=["bare-str", "bytes", "none", "dict", "non-str-item"],
)
def test_ruff_register_excludes_state_guard(bad_excludes: Any) -> None:
    """Ruff.register_excludes should reject bare strings, bytes, None, mappings, and non-str items."""
    linter = _build_ruff(executable="ruff-test-double")
    result = EBT(
        target=linter.register_excludes,
        pre=WorldState(args=(bad_excludes,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True
