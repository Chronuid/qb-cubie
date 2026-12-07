"""RED contracts for Pylint adapter STATE-GUARDs, extra_args, and deterministic CLI flags (RUN-6, M-R6-10..M-R6-14)."""

from __future__ import annotations

import inspect
import os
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
    Pylint,
    WorldState,
)

pytestmark = pytest.mark.linter

CLEAN_SOURCE = "ANSWER = 42\n"
UNREACHABLE_SOURCE = "def dead() -> int:\n    return 1\n    return 2\n"


def _build_pylint(*args: Any, **kwargs: Any) -> Any:
    """Instantiate Pylint dynamically so static mypy remains green during PHASE_RED."""
    pylint_cls: Any = Pylint
    return pylint_cls(*args, **kwargs)


@pytest.fixture
def simulated_pylint_process(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., list[list[str]]]:
    """Replace only subprocess.run in Pylint while preserving command building and parsing."""
    calls: list[list[str]] = []

    def configure(returncode: int, stdout: str = "[]", stderr: str = "") -> list[list[str]]:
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
            _ = input
            calls.append(list(cmd))
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

        monkeypatch.setattr("qb_cubie.core.linters.pylint.subprocess.run", run)
        return calls

    return configure


# --- M-R6-10, M-R6-11, M-R6-12: STATE-GUARDs & defensive copying ---


@pytest.mark.parametrize(
    "kwargs, expected_exc",
    [
        ({"executable": ""}, ValueError),
        ({"executable": "   "}, ValueError),
        ({"executable": []}, ValueError),
        ({"executable": [""]}, ValueError),
        ({"executable": ["   "]}, ValueError),
        ({"executable": 123}, TypeError),
        ({"executable": b"pylint"}, TypeError),
        ({"executable": {"pylint": True}}, TypeError),
        ({"executable": [123]}, TypeError),
        ({"excludes": ".venv"}, TypeError),
        ({"excludes": b".venv"}, TypeError),
        ({"excludes": {".venv": True}}, TypeError),
        ({"excludes": [123]}, TypeError),
        ({"disable": "C0114"}, TypeError),
        ({"disable": b"C0114"}, TypeError),
        ({"disable": {"C0114": True}}, TypeError),
        ({"disable": [123]}, TypeError),
        ({"disable": [""]}, ValueError),
        ({"disable": ["   "]}, ValueError),
        ({"extra_args": "--enable=unreachable"}, TypeError),
        ({"extra_args": b"--enable=unreachable"}, TypeError),
        ({"extra_args": {"--enable=unreachable": True}}, TypeError),
        ({"extra_args": [123]}, TypeError),
        ({"extra_args": [""]}, ValueError),
        ({"extra_args": ["   "]}, ValueError),
    ],
    ids=[
        "executable-empty-str",
        "executable-blank-str",
        "executable-empty-list",
        "executable-empty-token",
        "executable-blank-token",
        "executable-int",
        "executable-bytes",
        "executable-dict",
        "executable-non-str-item",
        "excludes-bare-str",
        "excludes-bytes",
        "excludes-dict",
        "excludes-non-str-item",
        "disable-bare-str",
        "disable-bytes",
        "disable-dict",
        "disable-non-str-item",
        "disable-empty-token",
        "disable-blank-token",
        "extra-args-bare-str",
        "extra-args-bytes",
        "extra-args-dict",
        "extra-args-non-str-item",
        "extra-args-empty-token",
        "extra-args-blank-token",
    ],
)
def test_pylint_init_state_guards_reject_invalid_options(
    kwargs: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """Mutants M-R6-10..M-R6-12: Check whether Pylint.__init__ applies strict STATE-GUARDs on all options."""
    result = EBT(
        target=_build_pylint,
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
def test_pylint_register_excludes_state_guard(bad_excludes: Any) -> None:
    """Mutant M-R6-11: Pylint.register_excludes should reject bare strings, bytes, None, mappings, and non-str items."""
    linter: Any = Pylint(executable="pylint-test-double")
    result = EBT(
        target=linter.register_excludes,
        pre=WorldState(args=(bad_excludes,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_pylint_executable_and_sequence_options_are_defensively_copied() -> None:
    """Mutant M-R6-10: mutating caller-owned or resolved executable lists should not mutate Pylint."""
    exe = ["pylint-test-double", "--rcfile=none"]
    disable = ["C0114"]
    extra_args = ["--enable=unreachable"]
    linter = _build_pylint(executable=exe, disable=disable, extra_args=extra_args)

    exe.append("--mutated-caller")
    disable.append("E0001")
    extra_args.append("--mutated-extra")

    resolved = linter._resolve_executable()
    assert resolved == ["pylint-test-double", "--rcfile=none"]

    resolved.append("--mutated-resolved")
    assert linter._resolve_executable() == ["pylint-test-double", "--rcfile=none"]
    assert linter._build_command(CLEAN_SOURCE) == [
        "pylint-test-double",
        "--rcfile=none",
        "-f",
        "json",
        "--disable=C0114",
        "--enable=unreachable",
    ]


def test_pylint_extra_args_is_keyword_only_parameter() -> None:
    """Mutant M-R6-12: extra_args should be declared keyword-only in Pylint.__init__ (MyPy/Ruff parity)."""
    params = inspect.signature(Pylint.__init__).parameters
    assert "extra_args" in params
    assert params["extra_args"].kind is inspect.Parameter.KEYWORD_ONLY

    with pytest.raises(TypeError):
        _build_pylint("pylint-test-double", None, None, ["--enable=unreachable"])


# --- M-R6-13: Deterministic command construction & real subprocess extra_args ---


def test_pylint_command_builds_sorted_excludes_and_appends_extra_args_before_target(
    simulated_pylint_process: Callable[..., list[list[str]]],
    tmp_path: Path,
) -> None:
    """Mutant M-R6-13: Pylint should sort --ignore-paths consistently and place extra_args before target."""
    target_file = tmp_path / "sample.py"
    target_file.write_text(CLEAN_SOURCE, encoding="utf-8")
    calls = simulated_pylint_process(0, "[]")

    linter = _build_pylint(
        executable="pylint-test-double",
        excludes=("z_dir", "a_dir"),
        disable=("C0114", "C0116"),
        extra_args=("--enable=unreachable", "--score=n"),
    )
    linter.register_excludes(("m_dir",))

    for target in (CLEAN_SOURCE, target_file):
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
            "pylint-test-double",
            "-f",
            "json",
            "--disable=C0114,C0116",
            "--enable=unreachable",
            "--score=n",
            "--from-stdin",
            "mock_module",
        ],
        [
            "pylint-test-double",
            "-f",
            "json",
            "--disable=C0114,C0116",
            "--ignore-paths=.*a_dir.*,.*m_dir.*,.*z_dir.*",
            "--enable=unreachable",
            "--score=n",
            str(target_file),
        ],
    ]


def test_pylint_default_command_matches_explicit_none_options(
    simulated_pylint_process: Callable[..., list[list[str]]],
    tmp_path: Path,
) -> None:
    """Mutant M-R6-13: explicit None defaults should produce the legacy Pylint CLI command."""
    target_file = tmp_path / "clean.py"
    target_file.write_text(CLEAN_SOURCE, encoding="utf-8")
    calls = simulated_pylint_process(0, "[]")

    legacy = Pylint(executable="pylint-test-double")
    explicit = _build_pylint(
        executable="pylint-test-double",
        excludes=None,
        disable=None,
        extra_args=None,
    )

    for target in (CLEAN_SOURCE, target_file):
        for linter in (legacy, explicit):
            result = EBT(
                target=linter.check,
                pre=WorldState(args=(target,)),
                post=WorldState(returns=[]),
                reporter=None,
            ).run()
            assert result is not None
            assert result.evaluation is True

    expected_str = ["pylint-test-double", "-f", "json", "--from-stdin", "mock_module"]
    expected_path = ["pylint-test-double", "-f", "json", str(target_file)]
    assert calls == [expected_str, expected_str, expected_path, expected_path]


def test_pylint_real_subprocess_extra_args_enables_unreachable_diagnostic() -> None:
    """Mutant M-R6-13: real pylint with disable=['all'] and extra_args=['--enable=unreachable'] should report W0101."""
    linter = _build_pylint(disable=["all"], extra_args=["--enable=unreachable"])

    def has_only_unreachable(diagnostics: Any) -> bool:
        return (
            isinstance(diagnostics, list)
            and len(diagnostics) == 1
            and isinstance(diagnostics[0], LinterDiagnostic)
            and diagnostics[0].linter_name == "Pylint"
            and diagnostics[0].rule_id == "W0101"
        )

    result = EBT(
        target=linter.check,
        pre=WorldState(args=(UNREACHABLE_SOURCE,)),
        post=WorldState(returns=has_only_unreachable),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


# --- M-R6-14: Real subprocess fail-closed on invalid extra_args ---


def test_pylint_real_subprocess_fail_closed_on_unknown_extra_arg() -> None:
    """Mutant M-R6-14: real pylint with an unknown CLI flag in extra_args should raise RuntimeError and keep run_trace None."""
    linter = _build_pylint(extra_args=["--definitely-unknown-pylint-flag"])
    case = EBT(
        target=linter.check,
        pre=WorldState(args=(CLEAN_SOURCE,)),
        post=WorldState(returns=[]),
        reporter=None,
    )
    with pytest.raises(RuntimeError, match=r"Pylint.*exit code 32"):
        case.run()
    assert case.run_trace is None


# --- M-R7-05: Regex-escaped dot excludes (.venv vs. pyvenv.py, .git vs. digit.py) ---


def test_pylint_command_escapes_regex_metacharacters_in_excludes(
    simulated_pylint_process: Callable[..., list[list[str]]],
    tmp_path: Path,
) -> None:
    """Mutant M-R7-05: Pylint should escape regex metacharacters without backslashes in DEFAULT_EXCLUDES."""
    target_dir = tmp_path / "pkg"
    target_dir.mkdir()
    calls = simulated_pylint_process(0, "[]")

    linter = AstLinter(Pylint(executable="pylint-test-double"))
    diagnostics = linter.check(target_dir)

    assert diagnostics == []
    assert calls == [
        [
            "pylint-test-double",
            "-f",
            "json",
            "--ignore-paths=.*[.]git.*,.*[.]venv.*,.*__pycache__.*",
            str(target_dir),
        ]
    ]
    assert "\\" not in calls[0][3]


def test_pylint_escapes_default_dot_excludes_for_pyvenv_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R7-05: AstLinter(Pylint) should check pyvenv.py and digit.py while excluding .venv and .git."""
    pkg = tmp_path / "pkg"
    venv_dir = pkg / ".venv"
    git_dir = pkg / ".git"
    venv_dir.mkdir(parents=True)
    git_dir.mkdir(parents=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "pyvenv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (pkg / "digit.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (venv_dir / "ignored_venv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (git_dir / "ignored_git.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")

    pylint_home = tmp_path / "pylint-cache"
    pylint_home.mkdir()
    monkeypatch.setenv("PYLINTHOME", str(pylint_home))

    linter = AstLinter(
        Pylint(
            disable=("all",),
            extra_args=(
                "--enable=unreachable",
                "--reports=n",
                "--score=n",
                "--persistent=n",
                "--jobs=1",
            ),
        )
    )
    diagnostics = linter.check(pkg)
    diagnosed_files = {Path(diag.file_path).name for diag in diagnostics}

    assert diagnosed_files == {"pyvenv.py", "digit.py"}
    assert all(diag.rule_id == "W0101" for diag in diagnostics)
    assert "ignored_venv.py" not in diagnosed_files
    assert "ignored_git.py" not in diagnosed_files


def test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R7-05: relative Path('.') should exclude .venv/.git while absolute and relative checks should lint xvenv.py."""
    workspace = tmp_path / "workspace"
    (workspace / ".venv").mkdir(parents=True)
    (workspace / ".git").mkdir(parents=True)
    (workspace / ".venv" / "ignored.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / ".git" / "ignored_git.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "pyvenv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "xvenv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "xgit.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")

    pylint_home = tmp_path / "pylint-cache"
    pylint_home.mkdir()
    monkeypatch.setenv("PYLINTHOME", str(pylint_home))
    monkeypatch.chdir(workspace)

    linter = AstLinter(
        Pylint(
            disable=("all",),
            extra_args=(
                "--enable=unreachable",
                "--reports=n",
                "--score=n",
                "--persistent=n",
                "--jobs=1",
            ),
        )
    )
    for target in (Path("."), workspace):
        diagnostics = linter.check(target)
        diagnosed_files = {Path(diag.file_path).name for diag in diagnostics}
        assert diagnosed_files == {"pyvenv.py", "xvenv.py", "xgit.py"}
        assert all(diag.rule_id == "W0101" for diag in diagnostics)
        assert "ignored.py" not in diagnosed_files
        assert "ignored_git.py" not in diagnosed_files


# --- M-R1-01..M-R1-06: Dot-segment target normalization & PYTHONPATH parity (RUN-1) ---


def _configure_poisoned_pylint_env(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    extra_pythonpath: tuple[Path, ...] = (),
) -> Path:
    """Configure an absolute PYTHONPATH entry containing __init__.py and an isolated PYLINTHOME."""
    poison_dir = tmp_path / "poison_pkg"
    poison_dir.mkdir(exist_ok=True)
    (poison_dir / "__init__.py").write_text("", encoding="utf-8")
    pylint_home = tmp_path / "pylint-cache"
    pylint_home.mkdir(exist_ok=True)
    pythonpath_entries = [str(poison_dir), *(str(path) for path in extra_pythonpath)]
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join(pythonpath_entries))
    monkeypatch.setenv("PYLINTHOME", str(pylint_home))
    return poison_dir


def _build_unreachable_ast_linter() -> AstLinter:
    """Create an AstLinter wrapping Pylint configured solely for deterministic W0101 diagnostics."""
    return AstLinter(
        Pylint(
            disable=("all",),
            extra_args=(
                "--enable=unreachable",
                "--reports=n",
                "--score=n",
                "--persistent=n",
                "--jobs=1",
            ),
        )
    )


def test_pylint_command_normalizes_only_dot_segment_targets(
    simulated_pylint_process: Callable[..., list[list[str]]],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R1-05: Pylint should normalize only dot-segment Path targets via os.path.abspath."""
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    monkeypatch.chdir(workspace)
    calls = simulated_pylint_process(0, "[]")
    linter = Pylint(executable="pylint-test-double")

    dot_targets = (
        Path("."),
        Path("./"),
        Path(".."),
        Path("sub/.."),
        workspace / "sub" / "..",
    )
    passthrough_targets = (
        Path("src/app.py"),
        Path("missing/sub.py"),
        workspace / "clean.py",
    )

    for target in (*dot_targets, *passthrough_targets, CLEAN_SOURCE):
        assert linter.check(target) == []

    expected_calls = [
        ["pylint-test-double", "-f", "json", os.path.abspath(target)]
        for target in dot_targets
    ] + [
        ["pylint-test-double", "-f", "json", str(target)]
        for target in passthrough_targets
    ] + [
        ["pylint-test-double", "-f", "json", "--from-stdin", "mock_module"],
    ]
    assert calls == expected_calls


def test_pylint_dot_target_ignores_poisoned_pythonpath_with_init(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutants M-R1-01, M-R1-06: Path('.') and Path('./') should resist poisoned PYTHONPATH while preserving F0001."""
    _configure_poisoned_pylint_env(tmp_path, monkeypatch)
    workspace = tmp_path / "workspace"
    (workspace / ".venv").mkdir(parents=True)
    (workspace / ".git").mkdir(parents=True)
    (workspace / ".venv" / "ignored.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / ".git" / "ignored_git.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "pyvenv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "xvenv.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "xgit.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    monkeypatch.chdir(workspace)

    linter = _build_unreachable_ast_linter()
    for target in (Path("."), Path("./")):
        diagnostics = linter.check(target)
        diagnosed_files = {Path(diag.file_path).name for diag in diagnostics}
        relative_paths = {Path(diag.file_path).as_posix() for diag in diagnostics}
        rule_ids = {diag.rule_id for diag in diagnostics}

        assert diagnosed_files == {"pyvenv.py", "xvenv.py", "xgit.py"}
        assert relative_paths == {"pyvenv.py", "xvenv.py", "xgit.py"}
        assert rule_ids == {"W0101"}
        assert "F0010" not in rule_ids
        assert "__init__.py" not in diagnosed_files
        assert "ignored.py" not in diagnosed_files
        assert "ignored_git.py" not in diagnosed_files

    missing_diagnostics = linter.check(Path("missing_file.py"))
    assert len(missing_diagnostics) == 1
    assert missing_diagnostics[0].rule_id == "F0001"
    assert Path(missing_diagnostics[0].file_path).as_posix() == "missing_file.py"


def test_pylint_parent_and_nested_dotdot_targets_ignore_poisoned_pythonpath(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R1-02: Path('..'), Path('sub/..'), and absolute sub/.. targets should resist poisoned PYTHONPATH."""
    _configure_poisoned_pylint_env(tmp_path, monkeypatch)
    workspace = tmp_path / "workspace"
    (workspace / ".venv").mkdir(parents=True)
    (workspace / "sub").mkdir()
    (workspace / ".venv" / "ignored.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "a.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")

    linter = _build_unreachable_ast_linter()

    monkeypatch.chdir(workspace / "sub")
    parent_diagnostics = linter.check(Path(".."))
    parent_files = {Path(diag.file_path).name for diag in parent_diagnostics}
    parent_rules = {diag.rule_id for diag in parent_diagnostics}
    assert parent_files == {"a.py"}
    assert parent_rules == {"W0101"}
    assert "F0010" not in parent_rules
    assert "__init__.py" not in parent_files
    assert "ignored.py" not in parent_files

    monkeypatch.chdir(workspace)
    for target in (Path("sub/.."), workspace / "sub" / ".."):
        nested_diagnostics = linter.check(target)
        nested_files = {Path(diag.file_path).name for diag in nested_diagnostics}
        nested_rules = {diag.rule_id for diag in nested_diagnostics}
        assert nested_files == {"a.py"}
        assert nested_rules == {"W0101"}
        assert "F0010" not in nested_rules
        assert "__init__.py" not in nested_files
        assert "ignored.py" not in nested_files


def test_pylint_dot_target_preserves_legitimate_pythonpath_imports(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R1-04: Path('.') under mixed poisoned and legitimate PYTHONPATH should resolve imports without E0401."""
    legit_src = tmp_path / "legit_src"
    (legit_src / "mylib").mkdir(parents=True)
    (legit_src / "mylib" / "__init__.py").write_text("", encoding="utf-8")
    (legit_src / "mylib" / "helper.py").write_text("VALUE = 1\n", encoding="utf-8")
    _configure_poisoned_pylint_env(tmp_path, monkeypatch, extra_pythonpath=(legit_src,))

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "app.py").write_text(
        "from mylib.helper import VALUE\n\n\ndef dead() -> int:\n    return VALUE\n    return 2\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(workspace)

    linter = Pylint(
        disable=("all",),
        extra_args=(
            "--enable=unreachable,import-error",
            "--reports=n",
            "--score=n",
            "--persistent=n",
            "--jobs=1",
        ),
    )
    diagnostics = linter.check(Path("."))
    rule_ids = {diag.rule_id for diag in diagnostics}

    assert len(diagnostics) == 1
    assert Path(diagnostics[0].file_path).as_posix() == "app.py"
    assert diagnostics[0].rule_id == "W0101"
    assert "E0401" not in rule_ids
    assert "F0010" not in rule_ids


def test_pylint_preserves_symlink_excludes_and_file_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mutant M-R1-03: lexical normalization should preserve symlinked .venv excludes and symlinked file_path."""
    _configure_poisoned_pylint_env(tmp_path, monkeypatch)
    real_excluded = tmp_path / "real_excluded"
    external = tmp_path / "external"
    workspace = tmp_path / "workspace"
    real_excluded.mkdir()
    external.mkdir()
    workspace.mkdir()
    (real_excluded / "hidden.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (external / "ext.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")
    (workspace / "visible.py").write_text(UNREACHABLE_SOURCE, encoding="utf-8")

    try:
        (workspace / ".venv").symlink_to(real_excluded, target_is_directory=True)
        (workspace / "linked.py").symlink_to(external / "ext.py")
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not supported in this environment.")

    monkeypatch.chdir(workspace)
    linter = _build_unreachable_ast_linter()

    assert linter.check(Path(".venv")) == []

    linked_diagnostics = linter.check(Path("linked.py"))
    assert len(linked_diagnostics) == 1
    assert linked_diagnostics[0].rule_id == "W0101"
    assert Path(linked_diagnostics[0].file_path).as_posix() == "linked.py"

    dot_diagnostics = linter.check(Path("."))
    dot_files = {Path(diag.file_path).name for diag in dot_diagnostics}
    dot_rules = {diag.rule_id for diag in dot_diagnostics}
    assert dot_files == {"visible.py", "linked.py"}
    assert dot_rules == {"W0101"}
    assert "hidden.py" not in dot_files
    assert "F0010" not in dot_rules
    assert "__init__.py" not in dot_files
