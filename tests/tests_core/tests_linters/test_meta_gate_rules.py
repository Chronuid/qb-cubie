"""RED contracts for SourceRule, SourceLinter, and built-in meta-gate rules (RUN-4, M1-M12)."""

import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import libcst as cst
import pytest

from qb_cubie import (
    EBT,
    AstLinter,
    CstLinter,
    CstRule,
    LinterDiagnostic,
    WorldState,
)
from qb_cubie.core.linter import DEFAULT_EXCLUDES

PROJECT_ROOT = Path(__file__).resolve().parents[3]


# --- Dynamic symbol resolvers (keep collection & mypy clean during PHASE_RED) ---


def _resolve_linter_symbol(name: str) -> Any:
    """Resolve a symbol from qb_cubie.core.linter dynamically."""
    module: Any = importlib.import_module("qb_cubie.core.linter")
    return getattr(module, name)


def _resolve_rules_module() -> Any:
    """Resolve qb_cubie.core.linters.rules dynamically without collection-time ImportError."""
    return importlib.import_module("qb_cubie.core.linters.rules")


def _resolve_rule(name: str) -> Any:
    """Resolve a built-in rule class or constant from qb_cubie.core.linters.rules."""
    return getattr(_resolve_rules_module(), name)


def _build_source_linter(*args: Any, **kwargs: Any) -> Any:
    """Instantiate SourceLinter dynamically."""
    cls: Any = _resolve_linter_symbol("SourceLinter")
    return cls(*args, **kwargs)


def _build_cst_linter(*args: Any, **kwargs: Any) -> Any:
    """Instantiate CstLinter dynamically for mixed CstRule + SourceRule tests."""
    cls: Any = CstLinter
    return cls(*args, **kwargs)


def _build_rule(name: str, *args: Any, **kwargs: Any) -> Any:
    """Instantiate a built-in rule dynamically."""
    cls: Any = _resolve_rule(name)
    return cls(*args, **kwargs)


def _format_diagnostics(diagnostics: list[LinterDiagnostic]) -> str:
    """Format diagnostics for actionable failure output."""
    return "\n".join(
        f"{d.file_path}:{d.line}:{d.column} [{d.rule_id}/{d.severity}] ({d.node_name}) {d.message}"
        for d in diagnostics
    )


def _has_dict_tag_hint(message: str, key: str) -> bool:
    """Return True when message recommends dict syntax and not an invalid set literal."""
    set_single = f"tags={{'{key}'}}"
    set_double = f'tags={{"{key}"}}'
    dict_single = f"'{key}':"
    dict_double = f'"{key}":'
    return (
        set_single not in message
        and set_double not in message
        and (dict_single in message or dict_double in message)
    )


def _seed_files(root: Path, content: str, subdirs: tuple[str, ...]) -> None:
    """Seed bad.py files across the requested subdirectories."""
    for sub in subdirs:
        folder = root / sub
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "bad.py").write_text(content, encoding="utf-8")


class _ForbidEvalCstRule(CstRule):
    """Minimal LibCST rule flagging every eval(...) call for mixed-mode CstLinter tests."""

    def visit_Call(self, node: cst.Call) -> None:
        if isinstance(node.func, cst.Name) and node.func.value == "eval":
            self.add_diagnostic(
                node=node,
                rule_id="CST001",
                message="Use of eval() is prohibited.",
                node_name="eval",
            )


class _CustomSourceRule:
    """Minimal user-defined SourceRule for @runtime_checkable protocol checks."""

    def analyze(self, source: str, path: Path | None = None) -> list[LinterDiagnostic]:
        _ = (source, path)
        return []


# ======================================================================================
# M1: SourceLinter (excludes, path guards, STATE-GUARDs) & libcst-less subprocess probe
# ======================================================================================


def test_source_linter_default_excludes_and_basic_targets(tmp_path: Path) -> None:
    """M1: SourceLinter should exclude DEFAULT_EXCLUDES and handle str, file, empty dir, and dir."""
    rule = _build_rule("NoInlineSuppressionRule")
    linter = _build_source_linter(rules=[rule])
    assert linter.name == "Source-Linter"

    in_mem = linter.check("value = 1  # noqa: F401\n")
    assert len(in_mem) == 1, _format_diagnostics(in_mem)
    assert in_mem[0].file_path == "IN_MEMORY"
    assert in_mem[0].rule_id == "META-NO-INLINE-SUPPRESSION"
    assert in_mem[0].line == 1
    assert in_mem[0].severity == "error"

    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    assert linter.check(empty_dir) == []

    clean_file = tmp_path / "clean.py"
    clean_file.write_text("value: int = 1\n", encoding="utf-8")
    assert linter.check(clean_file) == []

    bad_file = tmp_path / "bad_single.py"
    bad_file.write_text("x = 1\ny = 2  # noqa\n", encoding="utf-8")
    file_diags = linter.check(bad_file)
    assert len(file_diags) == 1, _format_diagnostics(file_diags)
    assert file_diags[0].file_path == str(bad_file)
    assert file_diags[0].line == 2
    assert file_diags[0].rule_id == "META-NO-INLINE-SUPPRESSION"

    workspace = tmp_path / "workspace"
    _seed_files(workspace, "value = 1  # noqa: F401\n", (".venv", "__pycache__", ".git", "src"))
    expected_file = (workspace / "src" / "bad.py").resolve()
    dir_diags = linter.check(workspace)
    assert len(dir_diags) == 1, _format_diagnostics(dir_diags)
    assert dir_diags[0].rule_id == "META-NO-INLINE-SUPPRESSION"
    assert Path(dir_diags[0].file_path).resolve() == expected_file
    assert not any(excl in Path(dir_diags[0].file_path).parts for excl in DEFAULT_EXCLUDES)


def test_source_linter_keep_default_excludes_false_scans_default_dirs(tmp_path: Path) -> None:
    """M1: SourceLinter(keep_default_excludes=False) should scan .venv and __pycache__."""
    _seed_files(tmp_path, "value = 1  # noqa\n", (".venv", "__pycache__", "src"))
    linter = _build_source_linter(
        rules=[_build_rule("NoInlineSuppressionRule")],
        keep_default_excludes=False,
    )
    diags = linter.check(tmp_path)
    expected_paths = {
        (tmp_path / ".venv" / "bad.py").resolve(),
        (tmp_path / "__pycache__" / "bad.py").resolve(),
        (tmp_path / "src" / "bad.py").resolve(),
    }
    assert len(diags) == 3, _format_diagnostics(diags)
    assert all(d.rule_id == "META-NO-INLINE-SUPPRESSION" for d in diags)
    assert {Path(d.file_path).resolve() for d in diags} == expected_paths


def test_source_linter_additive_excludes_and_register_excludes(tmp_path: Path) -> None:
    """M1: Custom excludes and register_excludes should combine additively with DEFAULT_EXCLUDES."""
    _seed_files(tmp_path, "value = 1  # noqa\n", (".venv", "extra", "added", "src"))
    linter = _build_source_linter(
        rules=[_build_rule("NoInlineSuppressionRule")],
        excludes=["extra"],
    )
    linter.register_excludes(["added"])
    diags = linter.check(tmp_path)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert Path(diags[0].file_path).resolve() == (tmp_path / "src" / "bad.py").resolve()


@pytest.mark.parametrize("case", ["missing_file", "missing_dir", "broken_symlink"])
def test_source_linter_rejects_nonexistent_path(tmp_path: Path, case: str) -> None:
    """M1: SourceLinter.check should reject missing files, missing dirs, and broken symlinks."""
    if case == "missing_file":
        target = tmp_path / "does_not_exist.py"
    elif case == "missing_dir":
        target = tmp_path / "missing_dir"
    else:
        target = tmp_path / "dangling.py"
        target.symlink_to(tmp_path / "missing_target.py")

    linter = _build_source_linter(rules=[_build_rule("NoInlineSuppressionRule")])
    with pytest.raises(FileNotFoundError, match=r"STATE-GUARD:"):
        linter.check(target)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX mkfifo required")
def test_source_linter_rejects_unsuitable_path(tmp_path: Path) -> None:
    """M1: SourceLinter.check should reject existing paths that are neither files nor directories."""
    fifo_path = tmp_path / "named_pipe"
    os.mkfifo(fifo_path)
    linter = _build_source_linter(rules=[_build_rule("NoInlineSuppressionRule")])
    with pytest.raises(ValueError, match=r"STATE-GUARD:"):
        linter.check(fifo_path)


@pytest.mark.parametrize("bad_target", [123, None], ids=["int-target", "none-target"])
def test_source_linter_rejects_non_path_or_str_target(bad_target: Any) -> None:
    """M1: SourceLinter.check should reject targets that are neither str nor Path."""
    linter = _build_source_linter(rules=[_build_rule("NoInlineSuppressionRule")])
    with pytest.raises(TypeError, match=r"STATE-GUARD:"):
        linter.check(bad_target)


@pytest.mark.parametrize(
    "args, kwargs",
    [
        ("not-a-rule-seq", {}),
        (None, {}),
        ([object()], {}),
        (["rule"], {}),
        ([], {"excludes": ".venv"}),
        ([], {"excludes": b".venv"}),
        ([], {"excludes": {".venv": True}}),
        ([], {"excludes": [123]}),
        ([], {"keep_default_excludes": 1}),
        ([], {"keep_default_excludes": 0}),
        ([], {"keep_default_excludes": "yes"}),
        ([], {"keep_default_excludes": None}),
    ],
    ids=[
        "rules-bare-str",
        "rules-none",
        "rules-non-protocol-item",
        "rules-str-item",
        "excludes-bare-str",
        "excludes-bytes",
        "excludes-dict",
        "excludes-non-str-item",
        "keep-default-int-1",
        "keep-default-int-0",
        "keep-default-str",
        "keep-default-none",
    ],
)
def test_source_linter_init_state_guards(args: Any, kwargs: dict[str, Any]) -> None:
    """M1: Check whether SourceLinter.__init__ applies strict STATE-GUARD validation."""
    with pytest.raises(TypeError, match=r"STATE-GUARD:"):
        _build_source_linter(args, **kwargs)


@pytest.mark.parametrize(
    "bad_excludes",
    [".venv", b".venv", None, {".venv": True}, [123]],
    ids=["bare-str", "bytes", "none", "dict", "non-str-item"],
)
def test_source_linter_register_excludes_state_guard(bad_excludes: Any) -> None:
    """M1: Check whether SourceLinter.register_excludes applies STATE-GUARD against invalid excludes."""
    linter = _build_source_linter(rules=[])
    with pytest.raises(TypeError, match=r"STATE-GUARD:"):
        linter.register_excludes(bad_excludes)


def test_source_linter_and_builtin_rules_work_without_libcst_subprocess(tmp_path: Path) -> None:
    """M1: Subprocess blocking libcst via sys.meta_path should run SourceLinter + all 4 rules."""
    script = (
        "import importlib, sys\n"
        "from pathlib import Path\n"
        f"sys.path.insert(0, {str(PROJECT_ROOT / 'src')!r})\n"
        "for mod in list(sys.modules):\n"
        "    if mod == 'libcst' or mod.startswith('libcst.'):\n"
        "        del sys.modules[mod]\n"
        "class _BlockLibcst:\n"
        "    def find_spec(self, fullname, path, target=None):\n"
        "        if fullname == 'libcst' or fullname.startswith('libcst.'):\n"
        "            raise ModuleNotFoundError('libcst blocked for core isolation probe')\n"
        "        return None\n"
        "sys.meta_path.insert(0, _BlockLibcst())\n"
        "import qb_cubie\n"
        "import qb_cubie.core\n"
        "import qb_cubie.core.linters\n"
        "import qb_cubie.core.linters.rules as rules_mod\n"
        "try:\n"
        "    qb_cubie.CstLinter([])\n"
        "except RuntimeError as exc:\n"
        "    assert 'qb-cubie[linters]' in str(exc), str(exc)\n"
        "else:\n"
        "    raise AssertionError('Expected CstLinter([]) to raise RuntimeError without libcst')\n"
        "linter = qb_cubie.SourceLinter(rules=[\n"
        "    rules_mod.NoInlineSuppressionRule(),\n"
        "    rules_mod.NoCrossProductRule(),\n"
        "    rules_mod.NoLonelyNegationRule(),\n"
        "    rules_mod.TagContractRule(required_keys=('kind',)),\n"
        "])\n"
        "clean = \"EBT(target=f, post=WorldState(returns=1), tags={'kind': 'unit'})\\n\"\n"
        "assert linter.check(clean) == []\n"
        "faulty = (\n"
        "    'x = 1  # noqa: F401\\n'\n"
        "    'EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)])\\n'\n"
        ")\n"
        "diags = linter.check(faulty)\n"
        "rule_ids = {d.rule_id for d in diags}\n"
        "assert rule_ids == {'META-NO-INLINE-SUPPRESSION', 'META-EBT-CROSS-PRODUCT', 'META-TAG-MISSING'}, rule_ids\n"
    )
    process = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert process.returncode == 0, f"STDOUT:\n{process.stdout}\nSTDERR:\n{process.stderr}"


# ======================================================================================
# M2: Public exports across all 4 package levels, SourceRule Protocol, CstLinter bridge
# ======================================================================================


def test_public_exports_and_all_identity_across_four_package_levels() -> None:
    """M2: All 4 rules, SourceRule, and SourceLinter should be exported with identity and __all__."""
    linter_mod: Any = importlib.import_module("qb_cubie.core.linter")
    rules_mod: Any = _resolve_rules_module()
    linters_mod: Any = importlib.import_module("qb_cubie.core.linters")
    core_mod: Any = importlib.import_module("qb_cubie.core")
    root_mod: Any = importlib.import_module("qb_cubie")

    rule_names = (
        "NoInlineSuppressionRule",
        "NoCrossProductRule",
        "NoLonelyNegationRule",
        "TagContractRule",
    )
    assert hasattr(rules_mod, "DEFAULT_SUPPRESSION_PATTERNS")
    assert "DEFAULT_SUPPRESSION_PATTERNS" in rules_mod.__all__
    assert isinstance(rules_mod.DEFAULT_SUPPRESSION_PATTERNS, tuple)
    assert len(rules_mod.DEFAULT_SUPPRESSION_PATTERNS) == 4

    for name in rule_names:
        canonical = getattr(rules_mod, name)
        for mod in (rules_mod, linters_mod, core_mod, root_mod):
            assert name in mod.__all__, f"{name} missing from {mod.__name__}.__all__"
            assert getattr(mod, name) is canonical, f"{name} identity mismatch on {mod.__name__}"

    for symbol in ("SourceRule", "SourceLinter"):
        canonical = getattr(linter_mod, symbol)
        for mod in (core_mod, root_mod):
            assert symbol in mod.__all__, f"{symbol} missing from {mod.__name__}.__all__"
            assert getattr(mod, symbol) is canonical, f"{symbol} identity mismatch on {mod.__name__}"


def test_source_rule_protocol_is_runtime_checkable() -> None:
    """M2: SourceRule should be @runtime_checkable and match all 4 built-in rules plus custom rules."""
    source_rule_proto = _resolve_linter_symbol("SourceRule")
    instances = [
        _build_rule("NoInlineSuppressionRule"),
        _build_rule("NoCrossProductRule"),
        _build_rule("NoLonelyNegationRule"),
        _build_rule("TagContractRule", required_keys=("kind",)),
        _CustomSourceRule(),
    ]
    for inst in instances:
        assert isinstance(inst, source_rule_proto)
    assert not isinstance(object(), source_rule_proto)


def test_cstlinter_mixed_mode_runs_cst_and_source_rules_together(tmp_path: Path) -> None:
    """M2: CstLinter should execute CstRule and SourceRule together on strings and disk files."""
    seen_paths: list[Path | None] = []

    def _origin_for(path: Path) -> str | None:
        seen_paths.append(path)
        return "core" if "tests_core" in path.parts else None

    mixed_linter = _build_cst_linter(
        rules=[
            _ForbidEvalCstRule(),
            _build_rule("NoInlineSuppressionRule"),
            _build_rule("NoCrossProductRule"),
            _build_rule("TagContractRule", path_to_origin=_origin_for),
        ],
    )
    mixed_source = (
        'eval("1")\n'
        "value = 1  # noqa: F401\n"
        "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
        "tags={'origin': 'cli'})\n"
    )

    in_mem = mixed_linter.check(mixed_source)
    assert seen_paths == []
    assert len(in_mem) == 3, _format_diagnostics(in_mem)
    assert {(d.rule_id, d.line, d.file_path) for d in in_mem} == {
        ("CST001", 1, "IN_MEMORY"),
        ("META-NO-INLINE-SUPPRESSION", 2, "IN_MEMORY"),
        ("META-EBT-CROSS-PRODUCT", 3, "IN_MEMORY"),
    }

    disk_file = tmp_path / "tests_core" / "test_mixed.py"
    disk_file.parent.mkdir(parents=True)
    disk_file.write_text(mixed_source, encoding="utf-8")
    on_disk = mixed_linter.check(disk_file)
    assert seen_paths == [disk_file]
    assert len(on_disk) == 4, _format_diagnostics(on_disk)
    assert {(d.rule_id, d.line, d.file_path) for d in on_disk} == {
        ("CST001", 1, str(disk_file)),
        ("META-NO-INLINE-SUPPRESSION", 2, str(disk_file)),
        ("META-EBT-CROSS-PRODUCT", 3, str(disk_file)),
        ("META-TAG-ORIGIN-MISMATCH", 3, str(disk_file)),
    }


# ======================================================================================
# M3 & M4: NoInlineSuppressionRule
# ======================================================================================


@pytest.mark.parametrize(
    "clean_source",
    [
        "x = 1\ny = x + 2\n",
        'literal_noqa = "# noqa: F401"\n',
        'literal_type = "# type: ignore[arg-type]"\n',
        'literal_pylint = "# pylint: disable=W0101"\n',
        'literal_pyright = "# pyright: ignore[reportUnknownVariableType]"\n',
        '"""Docstring mentioning # noqa and # type: ignore and # pylint: disable=all."""\n',
        'x = 1\ntext = f"value {x} # noqa: E501 # type: ignore"\n',
        'raw_text = r"# noqa # pyright: ignore"\n',
        "# No quality issues in this module\nx = 1\n",
        "# Check pylint docs for configuration options\nx = 1\n",
        "# Pyright configuration notes without suppression\nx = 1\n",
        "# Types are documented here\nx = 1\n",
    ],
    ids=[
        "plain-code",
        "string-noqa",
        "string-type-ignore",
        "string-pylint-disable",
        "string-pyright-ignore",
        "docstring-suppressions",
        "fstring-suppressions",
        "raw-string-suppressions",
        "comment-no-quality",
        "comment-pylint-docs",
        "comment-pyright-notes",
        "comment-types-notes",
    ],
)
def test_no_inline_suppression_accepts_clean_probes(clean_source: str) -> None:
    """M3: Strings, docstrings, f-strings, and regular comments should yield zero diagnostics."""
    rule = _build_rule("NoInlineSuppressionRule")
    assert rule.analyze(clean_source) == []


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_col",
    [
        ("x = 1  # noqa\n", 1, 7),
        ("x = 1  # noqa: F401\n", 1, 7),
        ("x = 1  # ruff: noqa: F401\n", 1, 7),
        ("x = 1  # type: ignore\n", 1, 7),
        ("x = 1  # type:   ignore[arg-type]\n", 1, 7),
        ("x = 1  # pylint: disable=W0101\n", 1, 7),
        ("x = 1  # pylint: disable-next=unused-variable\n", 1, 7),
        ("x = 1  # pyright: ignore[reportGeneralTypeIssues]\n", 1, 7),
        ("# Regular header\nx = 1  # NOQA: E501\n", 2, 7),
        ("x = 1  # noqa: F401  # type: ignore[arg-type]\n", 1, 7),
    ],
    ids=[
        "bare-noqa",
        "noqa-code",
        "ruff-noqa",
        "type-ignore",
        "type-ignore-spaces-bracket",
        "pylint-disable",
        "pylint-disable-next",
        "pyright-ignore",
        "case-insensitive-line-offset",
        "two-patterns-single-comment-dedup",
    ],
)
def test_no_inline_suppression_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_col: int,
) -> None:
    """M3: All default suppression families should trigger 1 diagnostic with expected coordinates."""
    rule = _build_rule("NoInlineSuppressionRule")
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    diag = diags[0]
    assert diag.rule_id == "META-NO-INLINE-SUPPRESSION"
    assert diag.line == expected_line
    assert diag.column == expected_col
    assert diag.severity == "error"
    assert diag.file_path == "IN_MEMORY"


def test_no_inline_suppression_custom_patterns_case_sensitive_and_path(tmp_path: Path) -> None:
    """M4: Custom patterns, case_sensitive=True, custom rule_id/severity, and file path should work."""
    custom_rule = _build_rule(
        "NoInlineSuppressionRule",
        patterns=["# nosec", r"\bmy-ignore\b"],
        case_sensitive=True,
        rule_id="CUSTOM-SUPP",
        severity="warning",
    )
    assert custom_rule.analyze("x = 1  # noqa\n") == []
    assert custom_rule.analyze("x = 1  # NOSEC B101\n") == []

    sample = tmp_path / "sample.py"
    sample.write_text("a = 1  # nosec B101\nb = 2  # my-ignore\n", encoding="utf-8")
    diags = custom_rule.analyze(sample.read_text(encoding="utf-8"), path=sample)
    assert len(diags) == 2, _format_diagnostics(diags)
    assert [(d.rule_id, d.severity, d.line, d.column, d.file_path) for d in diags] == [
        ("CUSTOM-SUPP", "warning", 1, 7, str(sample)),
        ("CUSTOM-SUPP", "warning", 2, 7, str(sample)),
    ]


@pytest.mark.parametrize(
    "broken_source",
    [
        'x = "# noqa\n',
        "def f(\n    x = 1\n",
        "def f():\n    x = 1\n  y = 2\n",
    ],
    ids=["unterminated-string-tokenerror", "unclosed-paren-tokenerror", "bad-indentation-error"],
)
def test_no_inline_suppression_converts_token_and_indent_errors_to_e999(
    tmp_path: Path,
    broken_source: str,
) -> None:
    """M4: TokenError and IndentationError should produce a fatal E999 diagnostic instead of crashing."""
    rule = _build_rule("NoInlineSuppressionRule")
    sample = tmp_path / "broken.py"
    diags = rule.analyze(broken_source, path=sample)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "E999"
    assert diags[0].severity == "fatal"
    assert diags[0].file_path == str(sample)


# ======================================================================================
# M5 & M6: NoCrossProductRule
# ======================================================================================


@pytest.mark.parametrize(
    "clean_source",
    [
        "EBT(target=f, pre=WorldState(), post=WorldState())\n",
        "EBT(target=f, pre=[p1, p2], post=WorldState(returns='ok'))\n",
        "EBT(target=f, pre=[p1, p2], post=[WorldState(returns='ok')])\n",
        "EBT(target=f, pre=WorldState(args=(1,)), post=[WorldState(returns=1), WorldState(returns=2)])\n",
        "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=99, expect=False)])\n",
        (
            "EBT(target=f, pre=[p1, p2], "
            "post={'quantor': 'all', 'states': [WorldState(returns=3), WorldState(returns=99, expect=False)]})\n"
        ),
        (
            "EBT(target=f, pre=[p1, p2], "
            "post={'quantor': 'all', 'states': [WorldState(returns=1, expect=False), WorldState(returns=2, expect=False)]})\n"
        ),
        (
            "EBT(target=f, pre=[p1, p2], "
            "post={'quantor': 'all', 'states': [WorldState(returns=int), WorldState(returns=3)]})\n"
        ),
        (
            "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': 'Tests N:M quantifier matrix'})\n"
        ),
        (
            "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': 'Line 1 ' 'Line 2'})\n"
        ),
        (
            "qb_cubie.EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': 'Qualified call justified'})\n"
        ),
        (
            "from qb_cubie import EBT as MyEBT\n"
            "MyEBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': 'Alias justified'})\n"
        ),
        (
            "from qb_cubie import WorldState as WS\n"
            "EBT(target=f, pre=[p1, p2], post=[WS(returns=1), WS(returns=99, expect=False)])\n"
        ),
        "other_func(pre=[p1, p2], post=[q1, q2])\n",
        'example = "EBT(target=f, pre=[p1, p2], post=[q1, q2])"\n',
    ],
    ids=[
        "single-1x1",
        "many-pre-single-post-object",
        "many-pre-single-post-list",
        "single-pre-many-post",
        "many-pre-one-positive-one-negative-list",
        "many-pre-one-positive-one-negative-dict",
        "many-pre-only-negative-posts",
        "many-pre-conjunctive-post-all",
        "justified-cross-product",
        "justified-concatenated-reason",
        "justified-attribute-ebt",
        "justified-import-alias",
        "worldstate-import-alias-negative",
        "non-ebt-call",
        "string-literal",
    ],
)
def test_no_cross_product_accepts_clean_probes(clean_source: str) -> None:
    """M5/M6: 1xN, Nx1, post quantor=all, 1pos+1neg, and justified NxM calls should pass."""
    rule = _build_rule("NoCrossProductRule")
    assert rule.analyze(clean_source) == []


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_matrix",
    [
        ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)])\n", 1, "2x2"),
        ("EBT(target=f, pre=(p1, p2), post=(WorldState(returns=1), WorldState(returns=2)))\n", 1, "2x2"),
        ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1, expect=True), WorldState(returns=2)])\n", 1, "2x2"),
        ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1, expect=0), WorldState(returns=2)])\n", 1, "2x2"),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2), "
            "WorldState(returns=99, expect=False)])\n"),
            1,
            "2x2",
        ),
        ("EBT(f, None, [p1, p2], [WorldState(returns=1), WorldState(returns=2)])\n", 1, "2x2"),
        (
            "EBT(target=f, **{'pre': [p1, p2], 'post': [WorldState(returns=1), WorldState(returns=2)]})\n",
            1,
            "2x2",
        ),
        ("qb_cubie.EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)])\n", 1, "2x2"),
        (
            ("from qb_cubie import EBT as MyEBT\n"
            "MyEBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)])\n"),
            2,
            "2x2",
        ),
        ("# Kommentar\nEBT(target=f, pre=[p1, p2, p3], post=[q1, q2, q3, q4])\n", 2, "3x4"),
        (
            ("EBT(target=f, pre={'quantor': 'all', 'states': [p1, p2]}, "
            "post=[WorldState(returns=1), WorldState(returns=2)])\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], "
            "post={'quantor': 'exists', 'states': [WorldState(returns=1), WorldState(returns=2)]})\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre={'quantor': 'exists', 'states': [p1, p2]}, "
            "post={'quantor': 'exists', 'states': [WorldState(returns=1), WorldState(returns=2)]})\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': ''})\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': '   '})\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:cross-product-reason': True})\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags=['meta:cross-product-reason'])\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags=('meta:cross-product-reason',))\n"),
            1,
            "2x2",
        ),
        (
            ("EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
            "tags={'meta:other': 'not the cross-product key'})\n"),
            1,
            "2x2",
        ),
    ],
    ids=[
        "list-2x2",
        "tuple-2x2",
        "explicit-expect-true-2x2",
        "expect-int-zero-is-not-false",
        "two-positive-one-negative",
        "positional-args-2x2",
        "literal-kwargs-2x2",
        "attribute-ebt-2x2",
        "import-alias-2x2",
        "line-offset-3x4",
        "dict-pre-list-post-2x2",
        "list-pre-dict-post-exists-2x2",
        "dict-pre-dict-post-exists-2x2",
        "empty-reason-string",
        "whitespace-reason-string",
        "non-string-reason-bool",
        "list-tag-without-reason",
        "tuple-tag-without-reason",
        "unrelated-tag-key",
    ],
)
def test_no_cross_product_detects_fault_probes(
    bad_source: str,
    expected_line: int,
    expected_matrix: str,
) -> None:
    """M5/M6: Unjustified cross-products should report META-EBT-CROSS-PRODUCT with dict hint."""
    rule = _build_rule("NoCrossProductRule")
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    diag = diags[0]
    assert diag.rule_id == "META-EBT-CROSS-PRODUCT"
    assert diag.line == expected_line
    assert diag.node_name == expected_matrix
    assert diag.severity == "error"
    assert _has_dict_tag_hint(diag.message, "meta:cross-product-reason"), diag.message


def test_no_cross_product_custom_wrapper_names_and_reason_key() -> None:
    """M5/M6: Custom ebt_names, worldstate_names, and reason_tag_key should be respected."""
    rule = _build_rule(
        "NoCrossProductRule",
        reason_tag_key="custom:matrix-reason",
        ebt_names=("EBT", "AppEBT"),
        worldstate_names=("WorldState", "AppWS"),
    )
    clean_neg = "AppEBT(target=f, pre=[p1, p2], post=[AppWS(returns=1), AppWS(returns=2, expect=False)])\n"
    assert rule.analyze(clean_neg) == []

    clean_justified = (
        "AppEBT(target=f, pre=[p1, p2], post=[AppWS(returns=1), AppWS(returns=2)], "
        "tags={'custom:matrix-reason': 'Required pairwise check'})\n"
    )
    assert rule.analyze(clean_justified) == []

    wrong_key = (
        "AppEBT(target=f, pre=[p1, p2], post=[AppWS(returns=1), AppWS(returns=2)], "
        "tags={'meta:cross-product-reason': 'Wrong key'})\n"
    )
    diags = rule.analyze(wrong_key)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-EBT-CROSS-PRODUCT"
    assert diags[0].node_name == "2x2"
    assert _has_dict_tag_hint(diags[0].message, "custom:matrix-reason"), diags[0].message


# ======================================================================================
# M7 & M8: NoLonelyNegationRule
# ======================================================================================


@pytest.mark.parametrize(
    "clean_source",
    [
        "EBT(target=f)\n",
        "EBT(target=f, post=None)\n",
        "EBT(target=f, post=WorldState(returns=1))\n",
        "EBT(target=f, post=WorldState(returns=1, expect=True))\n",
        "EBT(target=f, post=WorldState(returns=1, expect=0))\n",
        "EBT(target=f, post=WorldState(raises=ExceptionExpectation(ValueError)))\n",
        "EBT(target=f, post=WorldState(returns=1), expect=False)\n",
        "EBT(target=f, post={'quantor': 'all', 'states': [WorldState(returns=1), WorldState(returns=99, expect=False)]})\n",
        "EBT(target=f, post={'quantor': 'all', 'states': (WorldState(returns=99, expect=False), WorldState(returns=1))})\n",
        "EBT(target=f, post=WorldState(returns=1, expect=flag))\n",
        "EBT(target=f, post={'quantor': 'all', 'states': [q1, WorldState(returns=99, expect=False)]})\n",
        "EBT(target=f, post=expected_states)\n",
        "EBT(target=f, post=WorldState(returns=99, expect=False), tags=['meta:negative-invariant'])\n",
        "EBT(target=f, post=WorldState(returns=99, expect=False), tags=('meta:negative-invariant',))\n",
        "EBT(target=f, post=WorldState(returns=99, expect=False), tags={'meta:negative-invariant': True})\n",
        (
            "EBT(target=f, post=WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant': 'Rejects sentinel error code'})\n"
        ),
        (
            "EBT(target=f, post=WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant': 'Part 1 ' 'Part 2'})\n"
        ),
        (
            "qb_cubie.EBT(target=f, post=qb_cubie.WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant': True})\n"
        ),
        "other_func(post=WorldState(returns=99, expect=False))\n",
        'example = "EBT(target=f, post=WorldState(returns=99, expect=False))"\n',
    ],
    ids=[
        "omitted-post",
        "none-post",
        "single-positive-default",
        "single-positive-explicit",
        "expect-int-zero-not-negative",
        "exception-expectation-is-positive",
        "default-mode-ebt-expect-false-is-clean",
        "mixed-list-pos-and-neg",
        "mixed-tuple-neg-and-pos",
        "dynamic-expect-expression",
        "mixed-opaque-post-list",
        "dynamic-post-variable",
        "exempt-list-tag",
        "exempt-tuple-tag",
        "exempt-dict-true",
        "exempt-dict-reason",
        "exempt-dict-concat-reason",
        "exempt-qualified-call-dict",
        "non-ebt-call",
        "string-literal",
    ],
)
def test_no_lonely_negation_accepts_clean_probes(clean_source: str) -> None:
    """M7/M8: Positive, ExceptionExpectation, mixed, dynamic, default EBT(expect=False), and RUN-1 tags should pass."""
    rule = _build_rule("NoLonelyNegationRule")
    assert rule.analyze(clean_source) == []


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_node_name",
    [
        ("EBT(target=f, post=WorldState(returns=99, expect=False))\n", 1, "0pos/1neg"),
        ("EBT(target=f, post=WorldState(expect=False))\n", 1, "0pos/1neg"),
        ("EBT(target=f, post=WorldState(returns=99, expect=None))\n", 1, "0pos/1neg"),
        ("EBT(target=f, post=WorldState(None, None, None, None, 99, False))\n", 1, "0pos/1neg"),
        ("EBT(target=f, post=WorldState(returns=99, **{'expect': False}))\n", 1, "0pos/1neg"),
        (
            ("EBT(target=f, post=[WorldState(returns=404, expect=False), "
            "WorldState(returns=500, expect=False)])\n"),
            1,
            "0pos/2neg",
        ),
        (
            ("EBT(target=f, post=(WorldState(returns=404, expect=False), "
            "WorldState(returns=500, expect=False)))\n"),
            1,
            "0pos/2neg",
        ),
        ("EBT(f, None, p1, WorldState(returns=99, expect=False))\n", 1, "0pos/1neg"),
        ("EBT(target=f, **{'post': WorldState(returns=99, expect=False)})\n", 1, "0pos/1neg"),
        ("qb_cubie.EBT(target=f, post=qb_cubie.WorldState(returns=99, expect=False))\n", 1, "0pos/1neg"),
        (
            ("from qb_cubie import EBT as MyEBT, WorldState as WS\n"
            "MyEBT(target=f, post=WS(returns=99, expect=False))\n"),
            2,
            "0pos/1neg",
        ),
        (
            "EBT(target=f, post=WorldState(returns=99, expect=False), tags={'meta:negative-invariant'})\n",
            1,
            "0pos/1neg",
        ),
        (
            ("EBT(target=f, post=WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant', 'safety'})\n"),
            1,
            "0pos/1neg",
        ),
        ("EBT(target=f, post=WorldState(returns=99, expect=False), tags=set())\n", 1, "0pos/1neg"),
        ("EBT(target=f, post=WorldState(returns=99, expect=False), tags={'meta:other': True})\n", 1, "0pos/1neg"),
        (
            ("EBT(target=f, post=WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant': False})\n"),
            1,
            "0pos/1neg",
        ),
        (
            ("EBT(target=f, post=WorldState(returns=99, expect=False), "
            "tags={'meta:negative-invariant': '   '})\n"),
            1,
            "0pos/1neg",
        ),
        (
            ("# Kommentar\nEBT(target=f, post=[WorldState(returns=1, expect=False), "
            "WorldState(returns=2, expect=False), WorldState(returns=3, expect=False)])\n"),
            2,
            "0pos/3neg",
        ),
        (
            "EBT(target=f, post={'quantor': 'all', 'states': WorldState(returns=99, expect=False)})\n",
            1,
            "0pos/1neg",
        ),
        (
            ("EBT(target=f, post={'quantor': 'all', 'states': [WorldState(returns=404, expect=False), "
            "WorldState(returns=500, expect=False)]})\n"),
            1,
            "0pos/2neg",
        ),
    ],
    ids=[
        "single-expect-false",
        "unrestricted-expect-false",
        "single-expect-none",
        "positional-worldstate-expect-false",
        "kwargs-worldstate-expect-false",
        "list-two-negatives",
        "tuple-two-negatives",
        "positional-ebt-post",
        "kwargs-ebt-post",
        "qualified-ebt-and-worldstate",
        "import-alias-ebt-and-worldstate",
        "set-tag-single-rejected-run1",
        "set-tag-multi-rejected-run1",
        "empty-tag-set-rejected",
        "unrelated-tag-dict",
        "dict-tag-false",
        "dict-tag-whitespace",
        "line-offset-three-negatives",
        "dict-wrapper-single-negative",
        "dict-wrapper-two-negatives",
    ],
)
def test_no_lonely_negation_detects_fault_probes_and_rejects_set_tags(
    bad_source: str,
    expected_line: int,
    expected_node_name: str,
) -> None:
    """M7: 0pos/Kneg contracts (including invalid RUN-1 set tags) should report META-EBT-LONELY-NEGATION."""
    rule = _build_rule("NoLonelyNegationRule")
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    diag = diags[0]
    assert diag.rule_id == "META-EBT-LONELY-NEGATION"
    assert diag.line == expected_line
    assert diag.node_name == expected_node_name
    assert diag.severity == "error"
    assert _has_dict_tag_hint(diag.message, "meta:negative-invariant"), diag.message


@pytest.mark.parametrize(
    "source",
    [
        "EBT(target=f, post=WorldState(returns=1), expect=False)\n",
        "EBT(f, None, p1, WorldState(returns=1), False)\n",
        "EBT(target=f, post=WorldState(returns=1), **{'expect': False})\n",
        "EBT(target=f, post=WorldState(returns=1), expect=False, tags={'meta:negative-invariant'})\n",
    ],
    ids=["keyword-expect-false", "positional-expect-false", "kwargs-expect-false", "set-tag-rejected"],
)
def test_no_lonely_negation_opt_in_flag_ebt_expect_false(source: str) -> None:
    """M8: flag_ebt_expect_false=True should flag untagged EBT(..., expect=False) with node_name=ebt-expect-false."""
    strict_rule = _build_rule("NoLonelyNegationRule", flag_ebt_expect_false=True)
    diags = strict_rule.analyze(source)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-EBT-LONELY-NEGATION"
    assert diags[0].line == 1
    assert diags[0].node_name == "ebt-expect-false"
    assert diags[0].severity == "error"
    assert _has_dict_tag_hint(diags[0].message, "meta:negative-invariant"), diags[0].message


def test_no_lonely_negation_opt_in_exemptions_and_double_negation_dedup() -> None:
    """M8: Opt-in flag should respect RUN-1 exemptions, ignore expect=0, and emit 1 diag on double negation."""
    strict_rule = _build_rule("NoLonelyNegationRule", flag_ebt_expect_false=True)

    assert (
        strict_rule.analyze(
            "EBT(target=f, post=WorldState(returns=1), expect=False, "
            "tags={'meta:negative-invariant': 'Red probe'})\n"
        )
        == []
    )
    assert (
        strict_rule.analyze(
            "EBT(target=f, post=WorldState(returns=1), expect=False, "
            "tags=['meta:negative-invariant'])\n"
        )
        == []
    )
    assert strict_rule.analyze("EBT(target=f, post=WorldState(returns=1), expect=0)\n") == []

    double_neg = "EBT(target=f, post=WorldState(returns=99, expect=False), expect=False)\n"
    diags = strict_rule.analyze(double_neg)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-EBT-LONELY-NEGATION"
    assert diags[0].node_name == "0pos/1neg"


# ======================================================================================
# M9 & M10: TagContractRule
# ======================================================================================


@pytest.mark.parametrize(
    "clean_source",
    [
        (
            "EBT(target=f, tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec', "
            "'meta:cross-product-reason': 'Extra keys allowed', 'meta:negative-invariant': True})\n"
        ),
        "RBT(check='Review', target=t, tags={'origin': 'core', 'kind': 'review', 'authority': 'meta'})\n",
        (
            "EBT(f, None, None, None, True, None, None, None, None, "
            "{'origin': 'core', 'kind': 'contract', 'authority': 'spec'})\n"
        ),
        "RBT('Review', t, reviewer, {'origin': 'core', 'kind': 'review', 'authority': 'meta'})\n",
        (
            "RBT(check='Review', **{'tags': {'origin': 'core', 'kind': 'review', 'authority': 'spec'}})\n"
        ),
        (
            "qb_cubie.EBT(target=f, tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec'})\n"
            "qb_cubie.RBT(check='Review', tags={'origin': 'core', 'kind': 'review', 'authority': 'meta'})\n"
        ),
        (
            "from qb_cubie import EBT as MyEBT\n"
            "from qb_cubie.core.rbt import RBT as MyRBT\n"
            "MyEBT(target=f, tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec'})\n"
            "MyRBT(check='Review', tags={'origin': 'core', 'kind': 'review', 'authority': 'meta'})\n"
        ),
        "other_func(tags=['anything'])\n",
    ],
    ids=[
        "ebt-keyword-with-extra-keys",
        "rbt-keyword",
        "ebt-positional-index-9",
        "rbt-positional-index-3",
        "rbt-literal-kwargs",
        "qualified-ebt-and-rbt",
        "aliased-ebt-and-rbt",
        "non-target-call-ignored",
    ],
)
def test_tag_contract_accepts_clean_probes(clean_source: str) -> None:
    """M9: Valid EBT/RBT calls (keyword, positional, kwargs, aliases, extra keys) should pass."""
    rule = _build_rule(
        "TagContractRule",
        required_keys=("origin", "kind", "authority"),
        allowed_values={"kind": ("unit", "contract", "review"), "authority": ("spec", "meta")},
    )
    assert rule.analyze(clean_source) == []


def test_tag_contract_allowed_values_only_allows_omitted_tags() -> None:
    """M9: allowed_values-only rule should allow calls without tags but reject invalid values."""
    rule = _build_rule("TagContractRule", allowed_values={"kind": ("unit", "contract")})
    assert rule.analyze("EBT(target=f)\nRBT(check='c')\n") == []
    assert rule.analyze("EBT(target=f, tags={'other': 'ok'})\n") == []

    diags = rule.analyze("RBT(check='c', tags={'kind': 'invalid'})\n")
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-TAG-INVALID-VALUE"
    assert diags[0].node_name == "kind"


@pytest.mark.parametrize(
    "bad_source, expected_line, expected_node_name",
    [
        ("EBT(target=f)\n", 1, "EBT"),
        ("EBT(target=f, tags=None)\n", 1, "EBT"),
        ("RBT(check='Review', target=t)\n", 1, "RBT"),
        ("RBT('Review', t, reviewer, None)\n", 1, "RBT"),
        ("qb_cubie.RBT(check='Review')\n", 1, "RBT"),
    ],
    ids=[
        "ebt-missing-tags",
        "ebt-tags-none",
        "rbt-missing-tags",
        "rbt-positional-none",
        "qualified-rbt-missing-tags",
    ],
)
def test_tag_contract_reports_meta_tag_missing(
    bad_source: str,
    expected_line: int,
    expected_node_name: str,
) -> None:
    """M9: Missing or None tags should trigger META-TAG-MISSING on EBT and RBT."""
    rule = _build_rule("TagContractRule", required_keys=("origin", "kind"))
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-TAG-MISSING"
    assert diags[0].line == expected_line
    assert diags[0].node_name == expected_node_name
    assert diags[0].severity == "error"


def test_tag_contract_detects_missing_keys_in_declaration_order_and_aliases() -> None:
    """M9: Missing required keys should be reported in declaration order for EBT, RBT, and aliases."""
    rule = _build_rule("TagContractRule", required_keys=("origin", "kind", "authority"))
    source = (
        "from qb_cubie.core.rbt import RBT as Review\n"
        "EBT(target=f, tags={'origin': 'core'})\n"
        "Review('check', t, None, {'authority': 'spec'})\n"
    )
    diags = rule.analyze(source)
    assert [(d.rule_id, d.line, d.node_name) for d in diags] == [
        ("META-TAG-MISSING-KEY", 2, "kind"),
        ("META-TAG-MISSING-KEY", 2, "authority"),
        ("META-TAG-MISSING-KEY", 3, "origin"),
        ("META-TAG-MISSING-KEY", 3, "kind"),
    ]


@pytest.mark.parametrize(
    "bad_source, expected_key",
    [
        ("EBT(target=f, tags={'kind': ''})\n", "kind"),
        ("EBT(target=f, tags={'kind': '   '})\n", "kind"),
        ("EBT(target=f, tags={'kind': None})\n", "kind"),
        ("EBT(target=f, tags={'kind': 'e2e'})\n", "kind"),
        ("EBT(target=f, tags={'kind': 123})\n", "kind"),
        ("EBT(target=f, tags={'kind': True})\n", "kind"),
        ("RBT('check', t, None, {'kind': 'bogus'})\n", "kind"),
    ],
    ids=[
        "empty-required-value",
        "blank-required-value",
        "none-required-value",
        "disallowed-str-value",
        "non-str-int-value",
        "non-str-bool-value",
        "rbt-positional-disallowed-value",
    ],
)
def test_tag_contract_reports_meta_tag_invalid_value(bad_source: str, expected_key: str) -> None:
    """M9: Blank/None required values and disallowed/non-str enum values should report META-TAG-INVALID-VALUE."""
    rule = _build_rule(
        "TagContractRule",
        required_keys=("kind",),
        allowed_values={"kind": ("unit", "contract", "review")},
    )
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-TAG-INVALID-VALUE"
    assert diags[0].line == 1
    assert diags[0].node_name == expected_key


@pytest.mark.parametrize(
    "tags_literal, expected_type_name",
    [
        ("['unit']", "list"),
        ("('unit',)", "tuple"),
        ("{'unit'}", "set"),
        ("'unit'", "str"),
        ("42", "int"),
        ("True", "bool"),
    ],
    ids=["list", "tuple", "set", "str", "int", "bool"],
)
def test_tag_contract_reports_meta_tag_invalid_type(tags_literal: str, expected_type_name: str) -> None:
    """M10: Static non-dict tag literals should report META-TAG-INVALID-TYPE with observed type name."""
    rule = _build_rule("TagContractRule", required_keys=("kind",))
    diags = rule.analyze(f"EBT(target=f, tags={tags_literal})\n")
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-TAG-INVALID-TYPE"
    assert diags[0].line == 1
    assert diags[0].node_name == expected_type_name


@pytest.mark.parametrize(
    "bad_source, expected_node_name",
    [
        ("EBT(target=f, tags=SHARED_TAGS)\n", "tags"),
        ("EBT(target=f, tags=build_tags())\n", "tags"),
        ("EBT(target=f, tags={**BASE, 'kind': 'unit'})\n", "tags"),
        ("EBT(target=f, tags={DYNAMIC_KEY: 'unit'})\n", "tags"),
        ("EBT(target=f, tags={'kind': dynamic_kind})\n", "kind"),
    ],
    ids=[
        "tags-variable",
        "tags-function-call",
        "tags-dict-unpack",
        "tags-dynamic-key",
        "tags-dynamic-checked-value",
    ],
)
def test_tag_contract_reports_meta_tag_dynamic(bad_source: str, expected_node_name: str) -> None:
    """M10: Dynamic tags expressions and dynamic checked values should report META-TAG-DYNAMIC."""
    rule = _build_rule("TagContractRule", required_keys=("kind",))
    diags = rule.analyze(bad_source)
    assert len(diags) == 1, _format_diagnostics(diags)
    assert diags[0].rule_id == "META-TAG-DYNAMIC"
    assert diags[0].line == 1
    assert diags[0].node_name == expected_node_name


def test_tag_contract_path_to_origin_semantics_and_guard(tmp_path: Path) -> None:
    """M10: Check whether path_to_origin rejects mismatches, missing dedup, path=None skip, None opt-out, and callback guards."""
    core_file = tmp_path / "tests_core" / "test_engine.py"
    helper_file = tmp_path / "helpers" / "conftest.py"

    def _origin_mapper(path: Path) -> str | None:
        return "core" if "tests_core" in path.parts else None

    # 1. Combined required_keys + path_to_origin: match, mismatch, missing origin (dedup!)
    rule = _build_rule(
        "TagContractRule",
        required_keys=("origin", "kind"),
        path_to_origin=_origin_mapper,
    )
    assert rule.analyze("EBT(target=f, tags={'origin': 'core', 'kind': 'unit'})\n", path=core_file) == []

    mismatch = rule.analyze("EBT(target=f, tags={'origin': 'cli', 'kind': 'unit'})\n", path=core_file)
    assert len(mismatch) == 1, _format_diagnostics(mismatch)
    assert mismatch[0].rule_id == "META-TAG-ORIGIN-MISMATCH"
    assert mismatch[0].node_name == "origin"
    assert mismatch[0].file_path == str(core_file)

    missing_origin = rule.analyze("EBT(target=f, tags={'kind': 'unit'})\n", path=core_file)
    assert len(missing_origin) == 1, _format_diagnostics(missing_origin)
    assert missing_origin[0].rule_id == "META-TAG-MISSING-KEY"
    assert missing_origin[0].node_name == "origin"

    # 2. path_to_origin-only rule: None opt-out on helper file, required on core file
    origin_only = _build_rule("TagContractRule", path_to_origin=_origin_mapper, origin_key="layer")
    assert origin_only.analyze("EBT(target=f)\n", path=helper_file) == []
    missing_for_core = origin_only.analyze("EBT(target=f)\n", path=core_file)
    assert len(missing_for_core) == 1
    assert missing_for_core[0].rule_id == "META-TAG-MISSING"
    missing_layer_key = origin_only.analyze("EBT(target=f, tags={'kind': 'unit'})\n", path=core_file)
    assert len(missing_layer_key) == 1
    assert missing_layer_key[0].rule_id == "META-TAG-MISSING-KEY"
    assert missing_layer_key[0].node_name == "layer"

    # 3. path=None should not invoke path_to_origin
    called: list[Path] = []

    def _never_called(path: Path) -> str | None:
        called.append(path)
        return "core"

    in_mem_rule = _build_rule("TagContractRule", required_keys=("origin",), path_to_origin=_never_called)
    assert in_mem_rule.analyze("EBT(target=f, tags={'origin': 'anything'})\n", path=None) == []
    assert called == []

    # 4. Invalid callback return values should trigger STATE-GUARD
    bad_type_rule = _build_rule("TagContractRule", path_to_origin=lambda _p: 123)
    with pytest.raises(TypeError, match=r"STATE-GUARD:"):
        bad_type_rule.analyze("EBT(target=f, tags={'origin': 'core'})\n", path=core_file)

    bad_blank_rule = _build_rule("TagContractRule", path_to_origin=lambda _p: "   ")
    with pytest.raises(ValueError, match=r"STATE-GUARD:"):
        bad_blank_rule.analyze("EBT(target=f, tags={'origin': 'core'})\n", path=core_file)


# ======================================================================================
# M11: Constructor STATE-GUARDs across all 4 rules & SyntaxError -> E999
# ======================================================================================


@pytest.mark.parametrize(
    "rule_name, kwargs, expected_exc",
    [
        # NoInlineSuppressionRule
        ("NoInlineSuppressionRule", {"patterns": "noqa"}, TypeError),
        ("NoInlineSuppressionRule", {"patterns": b"noqa"}, TypeError),
        ("NoInlineSuppressionRule", {"patterns": {"noqa": True}}, TypeError),
        ("NoInlineSuppressionRule", {"patterns": [123]}, TypeError),
        ("NoInlineSuppressionRule", {"patterns": []}, ValueError),
        ("NoInlineSuppressionRule", {"patterns": [""]}, ValueError),
        ("NoInlineSuppressionRule", {"patterns": ["   "]}, ValueError),
        ("NoInlineSuppressionRule", {"patterns": ["[unclosed"]}, ValueError),
        ("NoInlineSuppressionRule", {"case_sensitive": 1}, TypeError),
        ("NoInlineSuppressionRule", {"case_sensitive": "no"}, TypeError),
        ("NoInlineSuppressionRule", {"rule_id": 123}, TypeError),
        ("NoInlineSuppressionRule", {"rule_id": "   "}, ValueError),
        ("NoInlineSuppressionRule", {"severity": 123}, TypeError),
        ("NoInlineSuppressionRule", {"severity": "fatal"}, ValueError),
        # NoCrossProductRule
        ("NoCrossProductRule", {"reason_tag_key": 123}, TypeError),
        ("NoCrossProductRule", {"reason_tag_key": ""}, ValueError),
        ("NoCrossProductRule", {"rule_id": 123}, TypeError),
        ("NoCrossProductRule", {"rule_id": "  "}, ValueError),
        ("NoCrossProductRule", {"severity": 123}, TypeError),
        ("NoCrossProductRule", {"severity": "info"}, ValueError),
        ("NoCrossProductRule", {"ebt_names": "EBT"}, TypeError),
        ("NoCrossProductRule", {"ebt_names": [123]}, TypeError),
        ("NoCrossProductRule", {"ebt_names": []}, ValueError),
        ("NoCrossProductRule", {"ebt_names": [""]}, ValueError),
        ("NoCrossProductRule", {"worldstate_names": "WorldState"}, TypeError),
        ("NoCrossProductRule", {"worldstate_names": []}, ValueError),
        # NoLonelyNegationRule
        ("NoLonelyNegationRule", {"exempt_tag": 123}, TypeError),
        ("NoLonelyNegationRule", {"exempt_tag": "   "}, ValueError),
        ("NoLonelyNegationRule", {"flag_ebt_expect_false": 1}, TypeError),
        ("NoLonelyNegationRule", {"flag_ebt_expect_false": "yes"}, TypeError),
        ("NoLonelyNegationRule", {"rule_id": 123}, TypeError),
        ("NoLonelyNegationRule", {"rule_id": ""}, ValueError),
        ("NoLonelyNegationRule", {"severity": "critical"}, ValueError),
        ("NoLonelyNegationRule", {"ebt_names": "EBT"}, TypeError),
        ("NoLonelyNegationRule", {"worldstate_names": []}, ValueError),
        # TagContractRule
        ("TagContractRule", {}, ValueError),
        ("TagContractRule", {"required_keys": [], "allowed_values": {}}, ValueError),
        ("TagContractRule", {"required_keys": "origin"}, TypeError),
        ("TagContractRule", {"required_keys": [123]}, TypeError),
        ("TagContractRule", {"required_keys": [""]}, ValueError),
        ("TagContractRule", {"allowed_values": ["unit"]}, TypeError),
        ("TagContractRule", {"allowed_values": {123: ("unit",)}}, TypeError),
        ("TagContractRule", {"allowed_values": {"kind": "unit"}}, TypeError),
        ("TagContractRule", {"allowed_values": {"kind": [123]}}, TypeError),
        ("TagContractRule", {"allowed_values": {"": ("unit",)}}, ValueError),
        ("TagContractRule", {"allowed_values": {"kind": ()}}, ValueError),
        ("TagContractRule", {"allowed_values": {"kind": ("   ",)}}, ValueError),
        ("TagContractRule", {"path_to_origin": "not_callable"}, TypeError),
        ("TagContractRule", {"path_to_origin": 123}, TypeError),
        ("TagContractRule", {"required_keys": ("origin",), "origin_key": 123}, TypeError),
        ("TagContractRule", {"required_keys": ("origin",), "origin_key": "  "}, ValueError),
        ("TagContractRule", {"required_keys": ("origin",), "targets": "EBT"}, TypeError),
        ("TagContractRule", {"required_keys": ("origin",), "targets": [123]}, TypeError),
        ("TagContractRule", {"required_keys": ("origin",), "targets": []}, ValueError),
        ("TagContractRule", {"required_keys": ("origin",), "targets": [""]}, ValueError),
        ("TagContractRule", {"required_keys": ("origin",), "severity": 123}, TypeError),
        ("TagContractRule", {"required_keys": ("origin",), "severity": "fatal"}, ValueError),
    ],
)
def test_builtin_rules_constructor_state_guards(
    rule_name: str,
    kwargs: dict[str, Any],
    expected_exc: type[Exception],
) -> None:
    """M11: Check whether all 4 built-in rules apply strict constructor STATE-GUARD checks."""
    with pytest.raises(expected_exc, match=r"STATE-GUARD:"):
        _build_rule(rule_name, **kwargs)


@pytest.mark.parametrize(
    "rule_name, kwargs",
    [
        ("NoCrossProductRule", {}),
        ("NoLonelyNegationRule", {}),
        ("TagContractRule", {"required_keys": ("kind",)}),
    ],
    ids=["NoCrossProductRule", "NoLonelyNegationRule", "TagContractRule"],
)
def test_ast_rules_convert_syntax_error_to_fatal_e999(
    tmp_path: Path,
    rule_name: str,
    kwargs: dict[str, Any],
) -> None:
    """M11: AST-based rules should return a fatal E999 diagnostic on SyntaxError instead of crashing."""
    rule = _build_rule(rule_name, **kwargs)
    broken = "def broken(:\n"

    in_mem = rule.analyze(broken)
    assert len(in_mem) == 1, _format_diagnostics(in_mem)
    assert in_mem[0].rule_id == "E999"
    assert in_mem[0].severity == "fatal"
    assert in_mem[0].file_path == "IN_MEMORY"

    sample = tmp_path / "syntax_broken.py"
    on_disk = rule.analyze(broken, path=sample)
    assert len(on_disk) == 1, _format_diagnostics(on_disk)
    assert on_disk[0].rule_id == "E999"
    assert on_disk[0].severity == "fatal"
    assert on_disk[0].file_path == str(sample)


# ======================================================================================
# M12: End-to-End 3rd-party multi-layer scenario, repo dogfooding, test_gate_3 parity
# ======================================================================================


def test_end_to_end_third_party_multilayer_meta_gate_suite(tmp_path: Path) -> None:
    """M12: 10-15 line third-party SourceLinter + AstLinter composition should pass clean and flag all 4 rules."""
    origin_map = {"tests_core": "core", "tests_cli": "cli"}

    (tmp_path / "tests_core").mkdir()
    (tmp_path / "tests_cli").mkdir()
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".arenas").mkdir()

    (tmp_path / "tests_core" / "test_engine.py").write_text(
        "from qb_cubie import EBT, WorldState\n"
        "from qb_cubie.core.rbt import RBT\n"
        "EBT(\n"
        "    target=sum,\n"
        "    pre=WorldState(args=([1, 2],)),\n"
        "    post=WorldState(returns=3),\n"
        "    tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec', 'subject': 'sum'},\n"
        ")\n"
        "EBT(\n"
        "    target=sum,\n"
        "    pre=[WorldState(args=([1],)), WorldState(args=([2],))],\n"
        "    post=[WorldState(returns=1), WorldState(returns=2)],\n"
        "    tags={\n"
        "        'origin': 'core',\n"
        "        'kind': 'contract',\n"
        "        'authority': 'spec',\n"
        "        'subject': 'matrix',\n"
        "        'meta:cross-product-reason': 'Explicit N:M quantifier matrix',\n"
        "    },\n"
        ")\n"
        "RBT(\n"
        "    check='Verify engine invariants',\n"
        "    target='engine.py',\n"
        "    tags={'origin': 'core', 'kind': 'review', 'authority': 'meta', 'subject': 'engine'},\n"
        ")\n",
        encoding="utf-8",
    )
    (tmp_path / "tests_cli" / "test_cli.py").write_text(
        "from qb_cubie import EBT, WorldState\n"
        "EBT(\n"
        "    target=str,\n"
        "    pre=WorldState(args=(1,)),\n"
        "    post=WorldState(returns='1'),\n"
        "    tags={'origin': 'cli', 'kind': 'unit', 'authority': 'spec', 'subject': 'cli'},\n"
        ")\n"
        "EBT(\n"
        "    target=str,\n"
        "    post=WorldState(returns='bad'),\n"
        "    expect=False,\n"
        "    tags={\n"
        "        'origin': 'cli',\n"
        "        'kind': 'unit',\n"
        "        'authority': 'spec',\n"
        "        'subject': 'neg',\n"
        "        'meta:negative-invariant': 'Intentional red probe',\n"
        "    },\n"
        ")\n",
        encoding="utf-8",
    )
    excluded_garbage = (
        "x = 1  # noqa: F401\n"
        "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)])\n"
        "EBT(target=f, post=WorldState(returns=99, expect=False))\n"
    )
    (tmp_path / ".venv" / "ignored_bad.py").write_text(excluded_garbage, encoding="utf-8")
    (tmp_path / ".arenas" / "ignored_bad.py").write_text(excluded_garbage, encoding="utf-8")

    linter = _build_source_linter(
        rules=[
            _build_rule("NoInlineSuppressionRule"),
            _build_rule("NoCrossProductRule"),
            _build_rule("NoLonelyNegationRule", flag_ebt_expect_false=True),
            _build_rule(
                "TagContractRule",
                required_keys=("origin", "kind", "authority", "subject"),
                allowed_values={
                    "kind": ("unit", "contract", "review"),
                    "authority": ("spec", "meta"),
                },
                path_to_origin=lambda p: next((v for k, v in origin_map.items() if k in p.parts), None),
            ),
        ],
        excludes=[".arenas"],
    )

    assert linter.check(tmp_path) == []
    assert AstLinter(linter).check(tmp_path) == []

    # Now inject one concrete violation per rule into active layers
    (tmp_path / "tests_core" / "test_violations.py").write_text(
        "x = 1  # noqa: F401\n"
        "EBT(target=f, pre=[p1, p2], post=[WorldState(returns=1), WorldState(returns=2)], "
        "tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec', 'subject': 'cp'})\n"
        "EBT(target=f, post=WorldState(returns=1), expect=False, "
        "tags={'origin': 'core', 'kind': 'unit', 'authority': 'spec', 'subject': 'neg'})\n"
        "EBT(target=f, post=WorldState(returns=1))\n",
        encoding="utf-8",
    )
    (tmp_path / "tests_cli" / "test_origin_bad.py").write_text(
        "RBT(check='Review', tags={'origin': 'core', 'kind': 'review', 'authority': 'meta', 'subject': 'cli'})\n",
        encoding="utf-8",
    )

    diags = AstLinter(linter).check(tmp_path)
    summary = {(d.rule_id, Path(d.file_path).name, d.line) for d in diags}
    assert len(diags) == 5, _format_diagnostics(diags)
    assert summary == {
        ("META-NO-INLINE-SUPPRESSION", "test_violations.py", 1),
        ("META-EBT-CROSS-PRODUCT", "test_violations.py", 2),
        ("META-EBT-LONELY-NEGATION", "test_violations.py", 3),
        ("META-TAG-MISSING", "test_violations.py", 4),
        ("META-TAG-ORIGIN-MISMATCH", "test_origin_bad.py", 1),
    }


def test_repo_dogfooding_builtin_ebt_meta_gates_on_qb_cubie_tests() -> None:
    """M12: Built-in NoCrossProductRule and NoLonelyNegationRule should report zero findings on qb-cubie/tests/."""
    linter = _build_source_linter(
        rules=[
            _build_rule("NoCrossProductRule"),
            _build_rule("NoLonelyNegationRule"),
        ],
        excludes=[".arenas"],
    )
    result = EBT(
        target=linter.check,
        pre=WorldState(args=(PROJECT_ROOT / "tests",)),
        post=WorldState(returns=[]),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_gate_3_and_builtin_lonely_negation_both_recommend_run1_dict_syntax() -> None:
    """M12: Both test_gate_3.py and NoLonelyNegationRule should avoid RUN-1-invalid set-literal hints."""
    gate_3: Any = importlib.import_module("tests.tests_meta.test_gate_3")
    sample = "EBT(target=f, post=WorldState(returns=99, expect=False))\n"

    gate_3_diags = gate_3.build_lonely_negation_linter().check(sample)
    assert len(gate_3_diags) == 1, _format_diagnostics(gate_3_diags)
    assert _has_dict_tag_hint(gate_3_diags[0].message, "meta:negative-invariant"), gate_3_diags[0].message

    builtin_diags = _build_rule("NoLonelyNegationRule").analyze(sample)
    assert len(builtin_diags) == 1, _format_diagnostics(builtin_diags)
    assert _has_dict_tag_hint(builtin_diags[0].message, "meta:negative-invariant"), builtin_diags[0].message
