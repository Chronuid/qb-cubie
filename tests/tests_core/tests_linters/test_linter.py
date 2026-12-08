from pathlib import Path

from qb_cubie import (
    EBT,
    AstLinter,
    CloudpickleCodec,
    LinterDiagnostic,
    Pylint,
    PyVenv,
    TempFS,
    WorldState,
)


def test_linter_aggregation():
    linter = AstLinter(Pylint())
    EBT(
        arena=TempFS(),
        target=linter.check,
        pre=WorldState(fs={"bad_code.py": "tests/fixtures/bad_code.py"}),
        post=WorldState(
            returns=lambda actual: len(actual) > 0 and isinstance(actual[0], LinterDiagnostic)
        )
    ).run()


def test_linter_discovery_and_ignores():
    """Checks whether the .venv directory is excluded."""
    linter = AstLinter(Pylint())
    EBT(
        arena=PyVenv("tests/.arenas/linter_env", codec=CloudpickleCodec()),
        target=linter.check,
        pre=WorldState(fs={".venv/bad_code.py": "tests/fixtures/bad_code.py"}),
        post=WorldState(returns=[]),
    ).run()


def test_linter_custom_excludes():
    """Checks whether the linter inspects only the defined folders, taking 'excludes' configurations into account."""
    linter = AstLinter(Pylint(excludes=["custom_dir"]))
    EBT(
        arena=PyVenv("tests/.arenas/linter_env", codec=CloudpickleCodec()),
        target=linter.check,
        pre=WorldState(
            args=(Path("src")),
            fs={
                ".": "tests/fixtures/bad_code.py",
                "src/custom_dir/bad_code.py": "tests/fixtures/bad_code.py",
            },
        ),
        post=WorldState(returns=[])
    ).run()


def test_linter_checks_in_memory():
    """Checks whether the AstLinter can accept code directly."""
    linter = AstLinter(Pylint())
    bad_code_string = "import sys\ndef foo():\n    pass\n"
    EBT(
        target=linter.check,
        pre=WorldState(args=(bad_code_string,)),
        post=WorldState(returns=lambda diag: len(diag) > 0 and isinstance(diag[0], LinterDiagnostic))
    ).run()