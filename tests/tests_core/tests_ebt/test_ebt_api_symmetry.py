"""RED contracts for EBT API symmetry with RBT (RUN-6, M-R6-1..M-R6-3)."""

from __future__ import annotations

import inspect
from typing import Any, get_type_hints

import pytest

from qb_cubie import EBT, PytestReporter, WorldState
from qb_cubie.core import ebt as ebt_mod
from qb_cubie.core.protocols import RunTrace

pytestmark = pytest.mark.ebt


def _double(value: int) -> int:
    return value * 2


def test_ebt_run_and_report_return_annotations_are_non_optional_run_trace() -> None:
    """Mutant M-R6-1: EBT.run() and EBT._report() should declare non-Optional RunTrace return types."""
    run_hints = get_type_hints(EBT.run)
    report_hints = get_type_hints(EBT._report)

    assert run_hints["return"] is RunTrace
    assert report_hints["return"] is RunTrace


def test_ebt_default_reporter_is_shared_module_singleton() -> None:
    """Mutant M-R6-2: EBT.__init__ should bind reporter default to module-level _DEFAULT_REPORTER."""
    assert hasattr(ebt_mod, "_DEFAULT_REPORTER")
    default_reporter: Any = getattr(ebt_mod, "_DEFAULT_REPORTER", None)
    assert isinstance(default_reporter, PytestReporter)

    reporter_param = inspect.signature(EBT.__init__).parameters["reporter"]
    assert reporter_param.default is default_reporter

    case_a = EBT(target=_double, pre=WorldState(args=(2,)), post=WorldState(returns=4))
    case_b = EBT(target=_double, pre=WorldState(args=(3,)), post=WorldState(returns=6))
    case_none = EBT(target=_double, pre=WorldState(args=(2,)), post=WorldState(returns=4), reporter=None)

    assert case_a.reporter is default_reporter
    assert case_b.reporter is default_reporter
    assert case_a.reporter is case_b.reporter
    assert case_none.reporter is None


def test_ebt_run_returns_trace_even_if_reporter_clears_run_trace_and_aborts_stay_none() -> None:
    """Mutant M-R6-3: EBT._report()/run() should return local RunTrace despite reporter mutation; abort should leave None."""
    reported: list[RunTrace] = []
    case_holder: list[EBT] = []

    class ClearingReporter:
        def report(self, trace: RunTrace) -> None:
            reported.append(trace)
            case_holder[0].run_trace = None

    case = EBT(
        target=_double,
        pre=WorldState(args=(2,)),
        post=WorldState(returns=4),
        reporter=ClearingReporter(),
    )
    case_holder.append(case)

    returned = case.run()
    assert isinstance(returned, RunTrace)
    assert len(reported) == 1
    assert returned is reported[0]
    assert returned.evaluation is True

    def fail_target(_value: int) -> int:
        raise RuntimeError("abort before report")

    case.target = fail_target
    with pytest.raises(RuntimeError, match="abort before report"):
        case.run()
    assert case.run_trace is None
