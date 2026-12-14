"""RED contracts for configurable MyPy adapter options and STATE-GUARDs (RUN-2, M1-M5)."""

import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from qb_cubie import (
    EBT,
    AstLinter,
    ExceptionExpectation,
    LinterDiagnostic,
    MyPy,
    WorldState,
)

CLEAN_SOURCE = "answer: int = 42\n"
TYPED_UNREACHABLE_SOURCE = "def typed_dead() -> int:\n    return 1\n    x = 2\n"
UNTYPED_UNREACHABLE_SOURCE = 'def test_dead():\n    return 1\n    x: int = "bad"\n'
UNTYPED_CLEAN_SOURCE = "def test_clean():\n    x: int = 1\n    return x\n"
UNTYPED_STRICT_SOURCE = "def sample(x):\n    return x\n"
PRETTY_ERROR_SOURCE = 'x: int = "bad"\n'


def _build_mypy(*args: Any, **kwargs: Any) -> Any:
    """Instantiate MyPy dynamically so static mypy remains green during PHASE_RED."""
    mypy_cls: Any = MyPy
    return mypy_cls(*args, **kwargs)


@pytest.fixture
def simulated_mypy_process(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., list[list[str]]]:
    """Replace only subprocess.run in MyPy while preserving command building and parsing."""
    calls: list[list[str]] = []

    def configure(returncode: int, stdout: str = "", stderr: str = "") -> list[list[str]]:
        def run(
            cmd: list[str],
            *,
            text: bool,
            capture_output: bool,
            encoding: str | None = None,
            errors: str | None = None,
        ) -> subprocess.CompletedProcess[str]:
            assert text is True
            assert capture_output is True
            assert encoding == "utf-8"
            assert errors == "replace"
            calls.append(list(cmd))
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

        monkeypatch.setattr("qb_cubie.core.linters.mypy.subprocess.run", run)
        return calls

    return configure


# --- M1: Default backward compatibility ---


def test_mypy_default_command_matches_explicit_default_options(
    simulated_mypy_process: Callable[..., list[list[str]]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Default MyPy() and explicit false/None options should produce the legacy CLI command."""
    monkeypatch.chdir(tmp_path)
    clean_file = tmp_path / "clean.py"
    clean_file.write_text(CLEAN_SOURCE, encoding="utf-8")
    calls = simulated_mypy_process(0)

    legacy = MyPy(executable="mypy-test-double")
    explicit_defaults = _build_mypy(
        executable="mypy-test-double",
        strict=False,
        warn_unreachable=False,
        check_untyped_defs=False,
        config_file=None,
        extra_args=None,
    )

    for target in (CLEAN_SOURCE, clean_file):
        for linter in (legacy, explicit_defaults):
            result = EBT(
                target=linter.check,
                pre=WorldState(args=(target,)),
                post=WorldState(returns=[]),
                reporter=None,
            ).run()
            assert result is not None
            assert result.evaluation is True

    expected_str_cmd = [
        "mypy-test-double",
        "--show-error-codes",
        "--no-error-summary",
        "-c",
        CLEAN_SOURCE,
    ]
    expected_path_cmd = [
        "mypy-test-double",
        "--show-error-codes",
        "--no-error-summary",
        str(clean_file),
    ]
    assert calls == [expected_str_cmd, expected_str_cmd, expected_path_cmd, expected_path_cmd]


# --- M2: warn_unreachable & check_untyped_defs ---


def test_mypy_warn_unreachable_and_check_untyped_defs_flag_order(
    simulated_mypy_process: Callable[..., list[list[str]]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """warn_unreachable and check_untyped_defs flags should precede -c and Path targets."""
    monkeypatch.chdir(tmp_path)
    target_file = tmp_path / "sample.py"
    target_file.write_text(UNTYPED_CLEAN_SOURCE, encoding="utf-8")
    calls = simulated_mypy_process(0)

    linter = _build_mypy(
        executable="mypy-test-double",
        warn_unreachable=True,
        check_untyped_defs=True,
    )

    for target in (UNTYPED_CLEAN_SOURCE, target_file):
        result = EBT(
            target=linter.check,
            pre=WorldState(args=(target,)),
            post=WorldState(returns=[]),
            reporter=None,
        ).run()
        assert result is not None
        assert result.evaluation is True

    assert calls == [
        [
            "mypy-test-double",
            "--show-error-codes",
            "--no-error-summary",
            "--warn-unreachable",
            "--check-untyped-defs",
            "-c",
            UNTYPED_CLEAN_SOURCE,
        ],
        [
            "mypy-test-double",
            "--show-error-codes",
            "--no-error-summary",
            "--warn-unreachable",
            "--check-untyped-defs",
            str(target_file),
        ],
    ]


@pytest.mark.parametrize(
    "source, kwargs",
    [
        (TYPED_UNREACHABLE_SOURCE, {"warn_unreachable": True}),
        (
            UNTYPED_UNREACHABLE_SOURCE,
            {"warn_unreachable": True, "check_untyped_defs": True},
        ),
    ],
    ids=["typed-warn-unreachable", "untyped-warn-unreachable-and-check-untyped-defs"],
)
def test_mypy_real_subprocess_detects_unreachable_code(
    source: str,
    kwargs: dict[str, Any],
) -> None:
    """Real MyPy should detect unreachable statements in both typed and untyped functions."""
    linter = _build_mypy(**kwargs)

    def has_unreachable_error(diagnostics: list[LinterDiagnostic]) -> bool:
        if len(diagnostics) != 1:
            return False
        diag = diagnostics[0]
        return (
            diag.linter_name == "Mypy"
            and diag.file_path == "<string>"
            and diag.rule_id == "unreachable"
            and diag.line == 3
            and diag.severity == "error"
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(source,)),
        post=WorldState(returns=has_unreachable_error),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_mypy_real_subprocess_accepts_clean_untyped_function_with_options() -> None:
    """Positive control: clean untyped function should pass with warn_unreachable and check_untyped_defs."""
    linter = _build_mypy(warn_unreachable=True, check_untyped_defs=True)
    result = EBT(
        target=linter.check,
        pre=WorldState(args=(UNTYPED_CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


# --- M3: strict, config_file, extra_args, and deterministic flag ordering ---


@pytest.mark.parametrize(
    "option_kwargs, expected_flags",
    [
        ({"strict": True}, ["--strict"]),
        ({"warn_unreachable": True}, ["--warn-unreachable"]),
        ({"check_untyped_defs": True}, ["--check-untyped-defs"]),
        ({"config_file": "custom_mypy.ini"}, ["--config-file", "custom_mypy.ini"]),
        ({"config_file": Path("custom_mypy.ini")}, ["--config-file", "custom_mypy.ini"]),
        (
            {"extra_args": ("--disallow-any-generics", "--no-implicit-optional")},
            ["--disallow-any-generics", "--no-implicit-optional"],
        ),
    ],
    ids=[
        "strict",
        "warn-unreachable",
        "check-untyped-defs",
        "config-file-str",
        "config-file-path",
        "extra-args-order",
    ],
)
def test_mypy_single_options_produce_expected_cli_flags(
    simulated_mypy_process: Callable[..., list[list[str]]],
    option_kwargs: dict[str, Any],
    expected_flags: list[str],
) -> None:
    """Each MyPy option should map consistently to its CLI flag sequence."""
    calls = simulated_mypy_process(0)
    linter = _build_mypy(executable="mypy-test-double", **option_kwargs)

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()

    assert result is not None
    assert result.evaluation is True
    assert calls == [
        [
            "mypy-test-double",
            "--show-error-codes",
            "--no-error-summary",
            *expected_flags,
            "-c",
            CLEAN_SOURCE,
        ]
    ]


def test_mypy_combined_options_preserve_canonical_order_and_sorted_excludes(
    simulated_mypy_process: Callable[..., list[list[str]]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """All options and sorted excludes should appear in canonical order before the Path target."""
    monkeypatch.chdir(tmp_path)
    cfg = tmp_path / "mypy.ini"
    cfg.write_text("[mypy]\n", encoding="utf-8")
    target_file = tmp_path / "mod.py"
    target_file.write_text(CLEAN_SOURCE, encoding="utf-8")
    calls = simulated_mypy_process(0)

    linter = _build_mypy(
        executable=("mypy-test-double",),
        excludes=["z_dir", "a_dir"],
        strict=True,
        warn_unreachable=True,
        check_untyped_defs=True,
        config_file=cfg,
        extra_args=["--no-incremental", "--follow-imports=silent"],
    )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(target_file,)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()

    assert result is not None
    assert result.evaluation is True
    assert calls == [
        [
            "mypy-test-double",
            "--show-error-codes",
            "--no-error-summary",
            "--strict",
            "--warn-unreachable",
            "--check-untyped-defs",
            "--config-file",
            str(cfg),
            "--exclude",
            "(?i)a_dir",
            "--exclude",
            "(?i)z_dir",
            "--no-incremental",
            "--follow-imports=silent",
            str(target_file),
        ]
    ]


def test_mypy_real_subprocess_strict_flags_untyped_definition() -> None:
    """Real MyPy with strict=True should reject an untyped function with no-untyped-def."""
    linter = _build_mypy(strict=True)

    def has_no_untyped_def(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].linter_name == "Mypy"
            and diagnostics[0].file_path == "<string>"
            and diagnostics[0].rule_id == "no-untyped-def"
            and diagnostics[0].line == 1
            and diagnostics[0].severity == "error"
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(UNTYPED_STRICT_SOURCE,)),
        post=WorldState(returns=has_no_untyped_def),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_mypy_real_subprocess_applies_config_file_and_extra_args(tmp_path: Path) -> None:
    """Real MyPy should honor both config_file and extra_args on untyped unreachable code."""
    cfg = tmp_path / "strict_tests.ini"
    cfg.write_text(
        "[mypy]\nwarn_unreachable = True\ncheck_untyped_defs = True\n",
        encoding="utf-8",
    )

    def has_unreachable(diagnostics: list[LinterDiagnostic]) -> bool:
        return len(diagnostics) == 1 and (
            diagnostics[0].linter_name == "Mypy"
            and diagnostics[0].rule_id == "unreachable"
            and diagnostics[0].line == 3
            and diagnostics[0].severity == "error"
        )

    for linter in (
        _build_mypy(config_file=cfg),
        _build_mypy(extra_args=["--warn-unreachable", "--check-untyped-defs"]),
    ):
        result = EBT(
            target=linter.check,
            pre=WorldState(args=(UNTYPED_UNREACHABLE_SOURCE,)),
            post=WorldState(returns=has_unreachable),
            reporter=None,
        ).run()
        assert result is not None
        assert result.evaluation is True


# --- M4: STATE-GUARDs ---


@pytest.mark.parametrize(
    "kwargs, expected_exc",
    [
        ({"strict": 1}, TypeError),
        ({"strict": "true"}, TypeError),
        ({"warn_unreachable": 1}, TypeError),
        ({"warn_unreachable": "true"}, TypeError),
        ({"check_untyped_defs": None}, TypeError),
        ({"check_untyped_defs": 0}, TypeError),
        ({"config_file": 123}, TypeError),
        ({"config_file": True}, TypeError),
        ({"config_file": ""}, ValueError),
        ({"config_file": "   "}, ValueError),
        ({"extra_args": "--strict"}, TypeError),
        ({"extra_args": b"--strict"}, TypeError),
        ({"extra_args": {"--strict": True}}, TypeError),
        ({"extra_args": [123]}, TypeError),
        ({"extra_args": [""]}, ValueError),
        ({"extra_args": ["   "]}, ValueError),
        ({"excludes": ".venv"}, TypeError),
        ({"excludes": b".venv"}, TypeError),
        ({"excludes": {".venv": True}}, TypeError),
        ({"excludes": [123]}, TypeError),
    ],
    ids=[
        "strict-int",
        "strict-str",
        "warn-unreachable-int",
        "warn-unreachable-str",
        "check-untyped-defs-none",
        "check-untyped-defs-zero",
        "config-file-int",
        "config-file-bool",
        "config-file-empty",
        "config-file-blank",
        "extra-args-bare-str",
        "extra-args-bytes",
        "extra-args-dict",
        "extra-args-non-str-item",
        "extra-args-empty-token",
        "extra-args-blank-token",
        "excludes-bare-str",
        "excludes-bytes",
        "excludes-dict",
        "excludes-non-str-item",
    ],
)
def test_mypy_init_state_guards_reject_invalid_options(
    kwargs: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """Check whether MyPy.__init__ applies strict STATE-GUARDs on all configuration options."""
    result = EBT(
        target=_build_mypy,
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
def test_mypy_register_excludes_state_guard(bad_excludes: Any) -> None:
    """MyPy.register_excludes should reject bare strings, bytes, None, mappings, and non-str items."""
    linter: Any = MyPy(executable="mypy-test-double")
    result = EBT(
        target=linter.register_excludes,
        pre=WorldState(args=(bad_excludes,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


# --- M5: Real subprocess error integrity ---


@pytest.mark.parametrize(
    "case_kind, expected_pattern",
    [
        ("unknown-flag", r"Mypy.*exit code 2"),
        ("missing-config", r"Mypy.*exit code 2"),
        ("pretty-multiline", r"Mypy.*Unrecognized analysis output"),
    ],
    ids=["unknown-flag", "missing-config", "pretty-multiline"],
)
def test_mypy_real_subprocess_fail_closed_on_cli_or_format_errors(
    tmp_path: Path,
    case_kind: str,
    expected_pattern: str,
) -> None:
    """Invalid flags, missing config files, and pretty multiline output should raise RuntimeError."""
    if case_kind == "unknown-flag":
        linter = _build_mypy(extra_args=["--definitely-unknown-flag"])
        source = CLEAN_SOURCE
    elif case_kind == "missing-config":
        linter = _build_mypy(config_file=tmp_path / "does_not_exist.ini")
        source = CLEAN_SOURCE
    else:
        linter = _build_mypy(extra_args=["--pretty"])
        source = PRETTY_ERROR_SOURCE

    case = EBT(
        target=linter.check,
        pre=WorldState(args=(source,)),
        post=WorldState(returns=[]),
        reporter=None,
    )
    with pytest.raises(RuntimeError, match=expected_pattern):
        case.run()
    assert case.run_trace is None


# --- M-R7-04: Regex-escaped dot excludes (.venv vs. pyvenv.py, .git vs. digit.py) ---


def test_mypy_command_escapes_regex_metacharacters_in_excludes(
    simulated_mypy_process: Callable[..., list[list[str]]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Mutant M-R7-04: MyPy should escape regex metacharacters like dots in DEFAULT_EXCLUDES."""
    monkeypatch.chdir(tmp_path)
    target_dir = tmp_path / "pkg"
    target_dir.mkdir()
    calls = simulated_mypy_process(0)

    linter = AstLinter(MyPy(executable="mypy-test-double"))
    diagnostics = linter.check(target_dir)

    assert diagnostics == []
    assert calls == [
        [
            "mypy-test-double",
            "--show-error-codes",
            "--no-error-summary",
            "--exclude",
            r"(?i)\.git",
            "--exclude",
            r"(?i)\.venv",
            "--exclude",
            "(?i)__pycache__",
            str(target_dir),
        ]
    ]


def test_mypy_escapes_default_dot_excludes_for_pyvenv_files(tmp_path: Path) -> None:
    """Mutant M-R7-04: AstLinter(MyPy) should check pyvenv.py and digit.py while excluding .venv and .git."""
    pkg = tmp_path / "pkg"
    venv_dir = pkg / ".venv"
    git_dir = pkg / ".git"
    venv_dir.mkdir(parents=True)
    git_dir.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "pyvenv.py").write_text(TYPED_UNREACHABLE_SOURCE, encoding="utf-8")
    (pkg / "digit.py").write_text(TYPED_UNREACHABLE_SOURCE, encoding="utf-8")
    (venv_dir / "ignored_venv.py").write_text(PRETTY_ERROR_SOURCE, encoding="utf-8")
    (git_dir / "ignored_git.py").write_text(PRETTY_ERROR_SOURCE, encoding="utf-8")

    linter = AstLinter(
        MyPy(
            warn_unreachable=True,
            extra_args=(f"--cache-dir={tmp_path / 'mypy-cache'}",),
        )
    )
    diagnostics = linter.check(pkg)
    diagnosed_files = {Path(diag.file_path).name for diag in diagnostics}

    assert diagnosed_files == {"pyvenv.py", "digit.py"}
    assert all(diag.rule_id == "unreachable" for diag in diagnostics)
    assert "ignored_venv.py" not in diagnosed_files
    assert "ignored_git.py" not in diagnosed_files
