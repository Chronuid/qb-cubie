"""Experimental framework for declarative acceptance tests, reviews, and static code analysis."""

# `EBT` (Example-Based Testing):
#     Runs finite examples against result patterns; successful runs are not general correctness proofs.
#
# `RBT` (Review-Based Testing):
#     Orchestrates review pipelines bridging automated targets with human or machine reviewers.
#
# `arenas` (`PyVenv`, `TempFS`):
#     Provides temporary workspaces and child processes without an OS security boundary.
#
# `linters` (`AstLinter`, `CstLinter`, `Pylint`, `MyPy`, `Ruff`):
#     Provides static code analysis, linting, and concrete syntax tree validation tools.
#
# `protocols` & `WorldState`:
#     Defines foundational protocols, execution states, and IPC serialization codecs.

from importlib import import_module
from typing import TYPE_CHECKING, Any

from .core import ebt, multiprocessors, protocols, rbt, reporter
from .core.arenas.tempfs import TempFS
from .core.arenas.pyvenv import ArenaBuilder, PyVenv
from .core.arenas.codecs import CloudpickleCodec, MSGspecCodec, PickleCodec
from .core.protocols import (
    WorldState,
    DeviceResources,
    UNSPECIFIED,
    ExceptionExpectation,
    TagMetadata,
    RunTrace,
    ReviewTrace,
    ReviewTraceReporter,
)
from .core.reporter import JsonReporter, PytestReporter
from .core._execution import RemoteException
from .core.linter import Linter, LinterDiagnostic, AstLinter, SourceRule, SourceLinter, CstRule, CstLinter
from .core.ebt import EBT
from .core.rbt import HeadlessReviewer, HumanReviewer, RBT
from .core.linters.mypy import MyPy
from .core.linters.pylint import Pylint
from .core.linters.ruff import Ruff
from .core.linters.waivers import LintWaiver, STALE_WAIVER_RULE_ID
from .core.linters.rules import (
    NoCrossProductRule,
    NoInlineSuppressionRule,
    NoLonelyNegationRule,
    TagContractRule,
)

if TYPE_CHECKING:
    from .core.services.doc_ensurance import DocEnsurance as DocEnsurance

__all__ = [
    "WorldState",
    "UNSPECIFIED",
    "ExceptionExpectation",
    "TagMetadata",
    "RunTrace",
    "ReviewTrace",
    "ReviewTraceReporter",
    "JsonReporter",
    "PytestReporter",
    "RemoteException",
    "PickleCodec",
    "CloudpickleCodec",
    "MSGspecCodec",
    "TempFS",
    "PyVenv",
    "ArenaBuilder",
    "DeviceResources",
    "ebt",
    "EBT",
    "multiprocessors",
    "protocols",
    "rbt",
    "RBT",
    "HeadlessReviewer",
    "HumanReviewer",
    "reporter",
    "DocEnsurance",
    "Linter",
    "LinterDiagnostic",
    "AstLinter",
    "SourceRule",
    "SourceLinter",
    "CstRule",
    "CstLinter",
    "Pylint",
    "MyPy",
    "Ruff",
    "LintWaiver",
    "STALE_WAIVER_RULE_ID",
    "NoInlineSuppressionRule",
    "NoCrossProductRule",
    "NoLonelyNegationRule",
    "TagContractRule",
]


def __getattr__(name: str) -> Any:
    """Lazily resolve top-level service exports without loading services on core import."""
    if name == "DocEnsurance":
        return getattr(import_module(".core.services.doc_ensurance", __name__), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
