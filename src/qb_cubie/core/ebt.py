"""Example-Based Testing (EBT) orchestrator and execution context."""

import dataclasses
import functools
import re as re
import time
import uuid
from typing import Any, Callable as Callable, Final, List, Optional, Set

from . import _ebt_evaluation, _ebt_validation
from ._ebt_snapshot import (
    _ProcessResourceReference as _ProcessResourceReference,
    _Snapshot as _Snapshot,
    snapshot as _snapshot,
)
from ._execution import CaptureTarget, CapturedResult
from .arenas.hydration import normalize_fs
from .multiprocessors import LokyProcessor, MultiprocessManager, PickleProcessor, _validate_max_workers
from .protocols import (
    Arena, EvaluationTrace, Multiprocessor, Quantor, Reporter,
    RunTrace, StateInput, TagMetadata, UNSPECIFIED, WorldState,
    evaluate_step_logic, validate_bool_expect, validate_tags,
)
from .reporter import PytestReporter

_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()


# ========== EXAMPLE-BASED-TESTING =====================================================================================


@dataclasses.dataclass(frozen=True)
class EBTContext:
    """Immutable execution context passed into singleprocess and multiprocess workers."""

    target: Any
    arena: Optional[Arena]
    post_states: List[WorldState]
    run_id: str
    fs_ignores: Set[str]
    arena_ignores: Set[str]


class EBT:
    """Runs concrete examples against result patterns; the Hoare triple is a structural analogy, not a proof."""

    # With multiprocessing enabled, max_workers optionally caps each built-in
    # pool in addition to CPU and input counts. None adds no user limit; a
    # positive integer is required otherwise. The cap applies per EBT instance.

    _pre: Any
    _post: Any

    def __init__(
        self, target: Any, arena: Optional[Arena] = None,
        pre: StateInput = None,
        post: StateInput = None,
        expect: bool = True, custom_id: Optional[str] = None,
        reporter: Reporter[RunTrace] | None = _DEFAULT_REPORTER,
        multiprocessing: bool = False,
        multiprocessors: Optional[List[Multiprocessor]] = None,
        tags: TagMetadata = None, *, max_workers: int | None = None,
    ):
        _validate_max_workers(max_workers)
        self.max_workers = max_workers
        self.tags: TagMetadata = validate_tags(tags, "EBT.tags")
        self._configure_states(target, arena, pre, post, expect)
        self._configure_reporting(reporter, custom_id)
        self._configure_processors(multiprocessing, multiprocessors)
        self._outcome: List[WorldState] = []
        self._t_run_start: float | None = None
        self._run_duration: float | None = None
        self._run_evaluation: bool | None = None
        self._traces: List[EvaluationTrace] = []
        self.run_trace: RunTrace | None = None

    # ---------- SERVICES ----------------------------------------------------------------------------------------------

    def run(self) -> RunTrace:
        """Execute a fresh run and return a detached historical snapshot."""
        __tracebackhide__ = True
        started = self._start_run()
        self._arrange()
        self._validate()
        self._run_duration = time.perf_counter() - started
        return self._report()

    @property
    def pre(self) -> list[WorldState]:
        """Return the configured pre-states."""
        return self._pre

    @pre.setter
    def pre(self, value: StateInput) -> None:
        """Store reassigned pre-states so the next arrange resets non-wrapper quantors."""
        self._pre = value
        self._pre_reassigned = True

    @property
    def post(self) -> list[WorldState]:
        """Return the configured post-states."""
        return self._post

    @post.setter
    def post(self, value: StateInput) -> None:
        """Store reassigned post-states so the next arrange resets non-wrapper quantors."""
        self._post = value
        self._post_reassigned = True

    # ---------- SUB-SERVICES ------------------------------------------------------------------------------------------

    def _configure_states(
        self, target: Any, arena: Arena | None,
        pre: StateInput, post: StateInput, expect: bool,
    ) -> None:
        self.target = target
        self.arena = arena
        self._pre_reassigned = self._post_reassigned = False
        self._pre, self.pre_quantor = self._parse_state_config(pre, "pre", "all")
        self._post, self.post_quantor = self._parse_state_config(post, "post", "exists")
        self.expect = validate_bool_expect(expect, "EBT.expect")
        self.FS_IGNORES: Set[str] = {""}
        self.ARENA_IGNORES: Set[str] = {
            "bin", "Scripts", "pyvenv.cfg", "CACHEDIR.TAG", ".gitignore", ".lock",
            "__pycache__", "_virtualenv.pth", "_virtualenv.py",
        }

    def _configure_reporting(self, reporter: Reporter[RunTrace] | None, custom_id: str | None) -> None:
        self.reporter = reporter
        self.custom_id = custom_id or self.__class__.__name__.lower()
        self._run_id = f"cubie_run_{self.custom_id}_{uuid.uuid4().hex[:8]}"

    def _configure_processors(self, multiprocessing: bool, processors: list[Multiprocessor] | None) -> None:
        self.MULTIPROCESSING = multiprocessing or False
        self.MULTIPROCESSORS: List[Multiprocessor] = [PickleProcessor(), LokyProcessor()]
        if processors:
            self.MULTIPROCESSORS.extend(processors)

    def _initialize_results(self) -> None:
        self._outcome = []
        self._t_run_start = None
        self._run_duration = None
        self._run_evaluation = None
        self._traces = []
        self.run_trace = None

    def _start_run(self) -> float:
        self._run_id = f"cubie_run_{self.custom_id}_{uuid.uuid4().hex}"
        self._initialize_results()
        started = time.perf_counter()
        self._t_run_start = started
        return started

    def _arrange(self) -> None:
        """Validate all declared states before normalizing their filesystems."""
        __tracebackhide__ = True
        _validate_max_workers(self.max_workers)
        validate_bool_expect(self.expect, "EBT.expect")
        self.tags = validate_tags(self.tags, "EBT.tags")
        self._arrange_states()
        for state in (*self.pre, *self.post):
            state.validate_exception_contract()
        for state, fs in self._normalized_states():
            state.fs = fs

    def _arrange_states(self) -> None:
        """Parse, reset reassigned quantors, and validate pre/post state contracts."""
        pre_default: Quantor = "all" if self._pre_reassigned else self.pre_quantor
        post_default: Quantor = "exists" if self._post_reassigned else self.post_quantor
        self._pre, self.pre_quantor = self._parse_state_config(self._pre, "pre", pre_default)
        self._post, self.post_quantor = self._parse_state_config(self._post, "post", post_default)
        self._pre_reassigned = False
        self._post_reassigned = False

    def _normalized_states(self) -> list[tuple[WorldState, dict]]:
        normalized = [
            (field, index, state, self._normalize_fs(state.fs, f"{field}[{index}].fs"))
            for field, states in (("pre", self.pre), ("post", self.post))
            for index, state in enumerate(states)
        ]
        for field, index, _, fs in normalized:
            if field == "post":
                for key in fs:
                    _ebt_evaluation.validate_fs_key(key, f"post[{index}].fs")
        return [(state, fs) for _, _, state, fs in normalized]

    def _validate(self) -> None:
        """Execute the pre-states and evaluate the outcome against post-states under their quantifiers."""
        __tracebackhide__ = True
        if not self.MULTIPROCESSING:
            self._validate_singleprocess()
        else:
            self._validate_multiprocess()

    def _report(self) -> RunTrace:
        """Evaluate the run, dispatch the trace to the reporter, and return it."""
        __tracebackhide__ = True
        self._evaluate_run()
        if self.run_trace is None:
            raise TypeError("STATE-GUARD: No run_trace found.")
        trace = self.run_trace
        if self.reporter:
            self.reporter.report(trace)
        return trace

    # ---------- PROCESSING-STRATEGIES ---------------------------------------------------------------------------------

    def _build_context(self) -> EBTContext:
        """Safely encapsulates the volatile OOP state into an FP record."""
        return EBTContext(
            target=self.target,
            arena=self.arena,
            post_states=_snapshot(self.post),
            run_id=self._run_id,
            fs_ignores=set(self.FS_IGNORES),
            arena_ignores=set(self.ARENA_IGNORES),
        )

    def _validate_singleprocess(self) -> None:
        """Sequential processing, reusing the unified task logic."""
        __tracebackhide__ = True
        ctx = self._build_context()
        for pre_idx, pre_state in enumerate(self.pre):
            outcome, traces = self._process_single_task(pre_idx, pre_state, ctx)
            self._outcome.append(outcome)
            self._traces.extend(traces)

    def _validate_multiprocess(self) -> None:
        """Execute tasks through the multiprocessor facade."""
        __tracebackhide__ = True
        for outcome, traces in self._multiprocess_results():
            self._outcome.append(outcome)
            self._traces.extend(traces)

    def _multiprocess_results(self) -> list[tuple[WorldState, list[EvaluationTrace]]]:
        task_func = functools.partial(self._process_single_task, ctx=self._build_context())
        manager = MultiprocessManager(
            pre_states=self.pre, post_states=self.post, task_func=task_func,
            processors=self.MULTIPROCESSORS, max_workers=self.max_workers,
        )
        raw_results = manager.execute()
        if isinstance(raw_results, Exception):
            raise raw_results
        if raw_results is None:
            raise RuntimeError("STATE-GUARD: MultiprocessManager.execute() returned None (FAIL).")
        return list(raw_results)

    @staticmethod
    def _process_single_task(pre_idx: int, pre_state: WorldState, ctx: EBTContext) -> tuple[WorldState, List[EvaluationTrace]]:
        """Observe and evaluate one task while preserving its arena lifecycle."""
        __tracebackhide__ = True
        started = time.perf_counter()
        arena = pre_state.arena if hasattr(pre_state.arena, "setup") else ctx.arena
        try:
            outcome, traces = EBT._observe_task(pre_idx, pre_state, ctx, arena, started)
        except BaseException as error:
            EBT._cleanup_arena(arena, error)
            raise
        if arena:
            arena.teardown()
        return outcome, traces

    @staticmethod
    def _observe_task(
        pre_idx: int, pre_state: WorldState, ctx: EBTContext, arena: Arena | None, started: float,
    ) -> tuple[WorldState, list[EvaluationTrace]]:
        # Snapshot declarations before target code can mutate them.
        recorded_pre, recorded_posts = _snapshot((pre_state, ctx.post_states))
        outcome = EBT._execute_step(
            pre_state, ctx.target, arena,
            capture_exceptions=any(post.raises is not None for post in recorded_posts),
        )
        traces = EBT._task_traces(pre_idx, recorded_pre, recorded_posts, outcome, ctx, started)
        return _snapshot((outcome, traces))

    @staticmethod
    def _task_traces(
        pre_idx: int, recorded_pre: WorldState, recorded_posts: list[WorldState],
        outcome: WorldState, ctx: EBTContext, started: float,
    ) -> list[EvaluationTrace]:
        traces = []
        for post in recorded_posts:
            trace = EBT._evaluate_step(
                pre_idx=pre_idx, t_step_start=started, ctx=ctx,
                pre_state=recorded_pre, post_state=post, outcome=outcome,
            )
            traces.append(trace)
        return traces

    @staticmethod
    def _cleanup_arena(arena: Arena | None, error: BaseException) -> None:
        if arena:
            try:
                arena.teardown()
            except Exception as cleanup_error:
                error.add_note(f"Arena teardown also failed: {cleanup_error}")

    # ---------- HELPER ------------------------------------------------------------------------------------------------

    def _evaluate_run(self) -> None:
        """Evaluate the quantifiers and record the completed run."""
        __tracebackhide__ = True
        steps = self._group_traces_by_step()
        successes = [self._evaluate_step_logic(traces, self.post_quantor) for traces in steps.values()]
        success = all(successes) if self.pre_quantor == "all" else any(successes)
        self._run_evaluation = success if self.expect else not success
        self.run_trace = RunTrace(
            run_id=self._run_id, arena=_snapshot(self.arena),
            target=getattr(self.target, "__name__", str(self.target)), expect=self.expect,
            traces=_snapshot(self._traces), evaluation=self._run_evaluation,
            duration=self._run_duration, pre_quantor=self.pre_quantor, post_quantor=self.post_quantor,
        )

    @staticmethod
    def _execute_step(
        pre_state: WorldState,
        target: Any,
        active_arena: Optional[Arena],
        *, capture_exceptions: bool = False,
    ) -> WorldState:
        """Execute one target call and normalize its observed outcome."""
        __tracebackhide__ = True
        args = EBT._normalize_args(pre_state.args)
        kwargs = EBT._normalize_kwargs(pre_state.kwargs)
        execution_target = CaptureTarget(target) if capture_exceptions else target
        result, outcome = EBT._invoke_target(pre_state, execution_target, args, kwargs, active_arena)
        if capture_exceptions:
            EBT._apply_captured(outcome, result)
        return outcome

    @staticmethod
    def _invoke_target(
        pre_state: WorldState, target: Any, args: tuple, kwargs: dict, arena: Arena | None,
    ) -> tuple[Any, WorldState]:
        if arena:
            arena.setup(pre_state)
            result = arena.execute(target, args, kwargs)
            return result, arena.get_state()
        result = target(*args, **kwargs)
        return result, WorldState(returns=result)

    @staticmethod
    def _apply_captured(outcome: WorldState, captured: Any) -> None:
        if not isinstance(captured, CapturedResult):
            raise TypeError("Arena did not preserve the captured target result.")
        outcome.returns = UNSPECIFIED if captured.exception is not None else captured.value
        outcome.exception = captured.exception

    @staticmethod
    def _evaluate_step(
        pre_idx: int, t_step_start: float, pre_state: WorldState,
        post_state: WorldState, outcome: WorldState, ctx: EBTContext,
    ) -> EvaluationTrace:
        """Evaluates the outcome against the expected post-state and returns the trace."""
        __tracebackhide__ = True
        return _ebt_evaluation.evaluate_step(
            pre_idx=pre_idx, t_step_start=t_step_start, pre_state=pre_state,
            post_state=post_state, outcome=outcome, target=ctx.target,
            run_id=ctx.run_id, fs_ignores=ctx.fs_ignores, arena_ignores=ctx.arena_ignores,
        )

    @staticmethod
    def _calculate_diffs(post: WorldState, outcome: WorldState, ctx: EBTContext) -> dict[str, Any]:
        """Aggregate exception, return, arena and filesystem differences."""
        __tracebackhide__ = True
        return _ebt_evaluation.calculate_diffs(
            post, outcome, fs_ignores=ctx.fs_ignores, arena_ignores=ctx.arena_ignores
        )

    @staticmethod
    def _normalize_fs(fs_raw: Any, field: str = "fs") -> dict:
        """Normalize filesystem shorthand while rejecting ambiguous basenames."""
        __tracebackhide__ = True
        return normalize_fs(fs_raw, field)

    @staticmethod
    def _evaluate_step_logic(traces: List[EvaluationTrace], post_quantor: Quantor = "exists") -> bool:
        """Evaluate the boolean success of a single step purely under post_quantor."""
        __tracebackhide__ = True
        return evaluate_step_logic(traces, post_quantor)

    def _group_traces_by_step(self) -> dict[str, List[EvaluationTrace]]:
        """Groups all recorded traces by their execution step ID."""
        __tracebackhide__ = True
        steps: dict[str, List[EvaluationTrace]] = {}
        for t in self._traces:
            steps.setdefault(t.step_id, []).append(t)
        return steps

    # ---------- COMPATIBILITY DELEGATES -------------------------------------------------------------------------------

    _parse_state_config = staticmethod(_ebt_validation.parse_state_config)
    _validate_state_expects = staticmethod(_ebt_validation.validate_state_expects)
    _parse_quantor_wrapper = staticmethod(_ebt_validation.parse_quantor_wrapper)
    _validate_wrapper_keys = staticmethod(_ebt_validation.validate_wrapper_keys)
    _validate_quantor = staticmethod(_ebt_validation.validate_quantor)
    _validate_states = staticmethod(_ebt_validation.validate_states)
    _normalize_args = staticmethod(_ebt_validation.normalize_args)
    _normalize_kwargs = staticmethod(_ebt_validation.normalize_kwargs)

    _append_diff = staticmethod(_ebt_evaluation.append_diff)
    _exception_diff = staticmethod(_ebt_evaluation.exception_diff)
    _expected_exception_diff = staticmethod(_ebt_evaluation.expected_exception_diff)
    _return_diff = staticmethod(_ebt_evaluation.return_diff)
    _evaluate_arena = staticmethod(_ebt_evaluation.evaluate_arena)
    _evaluate_fs = staticmethod(_ebt_evaluation.evaluate_fs)
    _compare_paths = staticmethod(_ebt_evaluation.compare_paths)
    _evaluate_func = staticmethod(_ebt_evaluation.evaluate_func)
    _compare = staticmethod(_ebt_evaluation.compare)
    _generate_diff = staticmethod(_ebt_evaluation.generate_diff)
    _collect_topology = staticmethod(_ebt_evaluation.collect_topology)
