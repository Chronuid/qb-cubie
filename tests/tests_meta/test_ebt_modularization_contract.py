"""Meta-Gate: Check ebt.py modularization, DAG acyclicity, compatibility, and styleguide calibration (E7)."""

from __future__ import annotations

import ast
import pickle
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

import pytest

import qb_cubie
import qb_cubie.core as core_pkg
from qb_cubie import EBT, ExceptionExpectation, TempFS, WorldState
from qb_cubie.core import ebt as ebt_module
from tests.test_styleguide import FUNCTION_LIMIT, MODULE_LIMIT, body_lines
from tests.tests_core.tests_services.test_service_architecture_gate import (
    SERVICE_MODULE_LINE_LIMIT,
)

pytestmark = pytest.mark.meta

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
CORE_DIR: Final[Path] = PROJECT_ROOT / "src" / "qb_cubie" / "core"
EBT_FILE: Final[Path] = CORE_DIR / "ebt.py"
EBT_LINE_BUDGET: Final[int] = 450

REQUIRED_SUBMODULES: Final[tuple[str, ...]] = (
    "_ebt_snapshot.py",
    "_ebt_validation.py",
    "_ebt_evaluation.py",
)
REQUIRED_SUBMODULE_STEMS: Final[tuple[str, ...]] = tuple(
    filename.removesuffix(".py") for filename in REQUIRED_SUBMODULES
)
EXPECTED_SUBMODULE_SYMBOLS: Final[dict[str, frozenset[str]]] = {
    "_ebt_snapshot.py": frozenset({"_ProcessResourceReference", "_Snapshot", "snapshot"}),
    "_ebt_validation.py": frozenset(
        {
            "parse_state_config",
            "validate_state_expects",
            "parse_quantor_wrapper",
            "validate_wrapper_keys",
            "validate_quantor",
            "validate_states",
            "normalize_args",
            "normalize_kwargs",
        }
    ),
    "_ebt_evaluation.py": frozenset(
        {
            "evaluate_step",
            "calculate_diffs",
            "evaluate_arena",
            "evaluate_fs",
            "compare_paths",
            "evaluate_func",
            "compare",
            "generate_diff",
            "collect_topology",
        }
    ),
}
EXTRACTED_TOP_LEVEL_SNAPSHOT_SYMBOLS: Final[frozenset[str]] = frozenset(
    {"_ProcessResourceReference", "_Snapshot", "_snapshot"}
)
EXTRACTED_PURE_WORKER_METHODS: Final[tuple[str, ...]] = (
    "_parse_state_config",
    "_validate_state_expects",
    "_parse_quantor_wrapper",
    "_validate_wrapper_keys",
    "_validate_quantor",
    "_validate_states",
    "_normalize_args",
    "_normalize_kwargs",
    "_evaluate_arena",
    "_evaluate_fs",
    "_compare_paths",
    "_evaluate_func",
    "_compare",
    "_generate_diff",
    "_collect_topology",
)
EXTRACTED_CONTEXT_WRAPPER_METHODS: Final[tuple[str, ...]] = (
    "_evaluate_step",
    "_calculate_diffs",
)
REQUIRED_PUBLIC_EXPORTS: Final[frozenset[str]] = frozenset(
    {"EBT", "ebt", "WorldState", "TempFS", "PyVenv"}
)
FORBIDDEN_PUBLIC_INTERNAL_EXPORTS: Final[frozenset[str]] = frozenset(
    {
        "_ebt_snapshot",
        "_ebt_validation",
        "_ebt_evaluation",
        "_Snapshot",
        "_ProcessResourceReference",
        "_snapshot",
        "EBTContext",
        "parse_state_config",
        "evaluate_step",
        "calculate_diffs",
        "generate_diff",
        "collect_topology",
        "evaluate_fs",
        "compare",
    }
)
LEGACY_STAR_IMPORT_SYMBOLS: Final[frozenset[str]] = frozenset(
    {"EBT", "EBTContext", "WorldState", "Any", "Callable", "re"}
)


def _line_count(path: Path) -> int:
    """Return physical line count of a UTF-8 source file."""
    return len(path.read_text(encoding="utf-8").splitlines())


def _parse_module(path: Path) -> ast.Module:
    """Parse a Python source file into an AST Module."""
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _imported_core_targets(path: Path) -> set[str]:
    """Return referenced module names inside qb_cubie.core (or 'qb_cubie' package root)."""
    tree = _parse_module(path)
    targets: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.name
                if name in {"qb_cubie", "qb_cubie.core"}:
                    targets.add(name)
                elif name.startswith("qb_cubie.core."):
                    targets.add(name.split(".")[2])
        elif isinstance(node, ast.ImportFrom):
            module = node.module
            if node.level == 1:
                if module is None:
                    targets.update(alias.name for alias in node.names)
                else:
                    targets.add(module.split(".")[0])
            elif node.level == 2:
                if module is None:
                    targets.add("qb_cubie")
                elif module == "core":
                    targets.update(alias.name for alias in node.names)
                elif module.startswith("core."):
                    targets.add(module.split(".")[1])
            elif node.level == 0 and module is not None:
                if module == "qb_cubie":
                    targets.add("qb_cubie")
                elif module == "qb_cubie.core":
                    targets.update(alias.name for alias in node.names)
                elif module.startswith("qb_cubie.core."):
                    targets.add(module.split(".")[2])
    return targets


def _find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Detect directed cycles in an adjacency map using DFS."""
    state: dict[str, int] = {}
    stack: list[str] = []
    cycles: list[list[str]] = []

    def dfs(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for neighbor in sorted(graph.get(node, ())):
            neighbor_state = state.get(neighbor, 0)
            if neighbor_state == 1:
                start = stack.index(neighbor)
                cycles.append([*stack[start:], neighbor])
            elif neighbor_state == 0 and neighbor in graph:
                dfs(neighbor)
        stack.pop()
        state[node] = 2

    for node in sorted(graph):
        if state.get(node, 0) == 0:
            dfs(node)
    return cycles


def _top_level_defined_names(tree: ast.Module) -> set[str]:
    """Collect top-level class and function names defined in an AST module."""
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
    }


def _is_tracebackhide_assign(stmt: ast.stmt) -> bool:
    """Return True if stmt is `__tracebackhide__ = True`."""
    if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
        return False
    target = stmt.targets[0]
    return isinstance(target, ast.Name) and target.id == "__tracebackhide__"


def _effective_statements(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.stmt]:
    """Return function body statements excluding leading docstring and __tracebackhide__."""
    body = list(node.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return [stmt for stmt in body if not _is_tracebackhide_assign(stmt)]


def _is_single_return_call(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Return True if a function body is strictly a single delegating `return func(...)`."""
    stmts = _effective_statements(node)
    return (
        len(stmts) == 1
        and isinstance(stmts[0], ast.Return)
        and isinstance(stmts[0].value, ast.Call)
    )


def _star_import_names(module: Any) -> set[str]:
    """Return the exact symbol set exposed by `from module import *`."""
    if hasattr(module, "__all__"):
        return set(module.__all__)
    return {name for name in vars(module) if not name.startswith("_")}


def _mutate_and_format(payload: list[int]) -> dict[str, Any]:
    """Mutate input list and return structured summary to probe snapshot isolation."""
    payload.append(999)
    return {"label": f"ok-{len(payload)}", "count": len(payload)}


def _raise_bad_input() -> None:
    """Raise a predictable ValueError for post.raises checks."""
    raise ValueError("bad-input-42")


def _uppercase_file() -> str:
    """Read in.txt from the active TempFS workspace and write uppercased out.txt."""
    text = Path("in.txt").read_text(encoding="utf-8").upper()
    Path("out.txt").write_text(text, encoding="utf-8")
    return text


def _double_value(value: int) -> int:
    """Picklable worker target for singleprocess vs. multiprocessing parity."""
    return value * 2


def test_ebt_me1_module_line_budget_under_450() -> None:
    """M-E1: src/qb_cubie/core/ebt.py should stay strictly below 450 physical lines."""
    size = _line_count(EBT_FILE)
    assert size < EBT_LINE_BUDGET, (
        f"{EBT_FILE} has {size} lines, expected < {EBT_LINE_BUDGET} "
        "to preserve headroom for RUN-6."
    )


def test_ebt_me2_private_submodules_exist_within_budget() -> None:
    """M-E2: All three private EBT helper submodules should exist, be non-empty, and <= MODULE_LIMIT."""
    missing = [name for name in REQUIRED_SUBMODULES if not (CORE_DIR / name).is_file()]
    assert not missing, f"Missing private EBT submodules in {CORE_DIR}: {missing}"

    violations: list[str] = []
    for name in REQUIRED_SUBMODULES:
        path = CORE_DIR / name
        size = _line_count(path)
        tree = _parse_module(path)
        if size == 0 or not tree.body:
            violations.append(f"{path}: submodule must not be empty")
        elif size > MODULE_LIMIT:
            violations.append(f"{path}: {size} lines exceeds MODULE_LIMIT={MODULE_LIMIT}")
    assert not violations, "\n".join(violations)


def test_ebt_me3_acyclic_import_dag_no_back_imports() -> None:
    """M-E3: ebt.py should import all three private submodules with zero back-imports and zero cycles."""
    missing = [name for name in REQUIRED_SUBMODULES if not (CORE_DIR / name).is_file()]
    assert not missing, f"Cannot verify DAG; missing submodules: {missing}"

    ebt_imports = _imported_core_targets(EBT_FILE)
    missing_ebt_imports = [stem for stem in REQUIRED_SUBMODULE_STEMS if stem not in ebt_imports]
    assert not missing_ebt_imports, (
        f"{EBT_FILE} must import all private submodules; missing imports: {missing_ebt_imports}"
    )

    graph: dict[str, set[str]] = {"ebt": ebt_imports & set(REQUIRED_SUBMODULE_STEMS)}
    back_import_violations: list[str] = []
    dag_nodes = {"ebt", *REQUIRED_SUBMODULE_STEMS}

    for stem in REQUIRED_SUBMODULE_STEMS:
        path = CORE_DIR / f"{stem}.py"
        sub_imports = _imported_core_targets(path)
        forbidden = sub_imports & {"ebt", "qb_cubie", "qb_cubie.core"}
        if forbidden:
            back_import_violations.append(f"{path}: forbidden back-import(s) {sorted(forbidden)}")
        graph[stem] = sub_imports & dag_nodes

    assert not back_import_violations, "\n".join(back_import_violations)
    cycles = _find_cycles(graph)
    assert not cycles, f"Cyclic import(s) detected in EBT module graph: {cycles}"


def test_ebt_me4_submodules_own_core_responsibilities() -> None:
    """M-E4: Submodules should define real core responsibilities without copy-paste duplication in ebt.py."""
    missing_files = [name for name in REQUIRED_SUBMODULES if not (CORE_DIR / name).is_file()]
    assert not missing_files, f"Missing private EBT submodules: {missing_files}"

    missing_symbols: list[str] = []
    for filename, required in EXPECTED_SUBMODULE_SYMBOLS.items():
        defined = _top_level_defined_names(_parse_module(CORE_DIR / filename))
        absent = sorted(required - defined)
        if absent:
            missing_symbols.append(f"{filename}: missing {absent}")
    assert not missing_symbols, "\n".join(missing_symbols)

    ebt_tree = _parse_module(EBT_FILE)
    ebt_top_level = _top_level_defined_names(ebt_tree)
    duplicated_snapshot = sorted(ebt_top_level & EXTRACTED_TOP_LEVEL_SNAPSHOT_SYMBOLS)
    assert not duplicated_snapshot, (
        f"{EBT_FILE} must import snapshot helpers from _ebt_snapshot instead of defining: "
        f"{duplicated_snapshot}"
    )

    ebt_class = next(
        (node for node in ebt_tree.body if isinstance(node, ast.ClassDef) and node.name == "EBT"),
        None,
    )
    assert ebt_class is not None, f"Class EBT not found in {EBT_FILE}"

    method_defs = {
        node.name: node
        for node in ebt_class.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    duplication_violations: list[str] = []
    for name in (*EXTRACTED_PURE_WORKER_METHODS, *EXTRACTED_CONTEXT_WRAPPER_METHODS):
        func_node = method_defs.get(name)
        if func_node is not None and not _is_single_return_call(func_node):
            duplication_violations.append(
                f"EBT.{name} in {EBT_FILE} still contains full implementation instead of thin delegation"
            )
    assert not duplication_violations, "\n".join(duplication_violations)


def test_ebt_me5_public_api_remains_clean_and_run6_compatible() -> None:
    """M-E5: Public __all__ should preserve core exports, stay free of private EBT internals, and allow RUN-6."""
    assert qb_cubie.EBT is ebt_module.EBT
    assert core_pkg.EBT is ebt_module.EBT

    top_all = set(qb_cubie.__all__)
    core_all = set(core_pkg.__all__)
    assert REQUIRED_PUBLIC_EXPORTS <= top_all, f"Missing in qb_cubie.__all__: {REQUIRED_PUBLIC_EXPORTS - top_all}"
    assert REQUIRED_PUBLIC_EXPORTS <= core_all, (
        f"Missing in qb_cubie.core.__all__: {REQUIRED_PUBLIC_EXPORTS - core_all}"
    )

    for label, exports in (("qb_cubie.__all__", top_all), ("qb_cubie.core.__all__", core_all)):
        leaked = sorted(exports & FORBIDDEN_PUBLIC_INTERNAL_EXPORTS)
        assert not leaked, f"{label} leaked internal EBT symbol(s): {leaked}"
        private_ebt = sorted(name for name in exports if name.startswith("_ebt"))
        assert not private_ebt, f"{label} leaked private _ebt* name(s): {private_ebt}"


def test_ebt_me6_backward_compatibility_and_legacy_namespace(tmp_path: Path) -> None:
    """M-E6: Legacy EBT delegates, EBTContext/snapshot pickling, and star-import namespace should remain intact."""
    star_names = _star_import_names(ebt_module)
    missing_star = sorted(LEGACY_STAR_IMPORT_SYMBOLS - star_names)
    assert not missing_star, f"qb_cubie.core.ebt lost legacy star-import symbol(s): {missing_star}"
    ebt_namespace = vars(ebt_module)
    assert ebt_namespace["re"] is re
    assert ebt_namespace["WorldState"] is WorldState
    assert ebt_namespace["Any"] is Any
    assert ebt_namespace["Callable"] is not None

    ctx_cls = ebt_module.EBTContext
    assert ctx_cls.__module__ == "qb_cubie.core.ebt"
    ctx = ctx_cls(
        target=_double_value,
        arena=None,
        post_states=[WorldState(returns=4)],
        run_id="compat-run",
        fs_ignores={""},
        arena_ignores={"__pycache__"},
    )
    assert pickle.loads(pickle.dumps(ctx)) == ctx

    ref_cls = ebt_module._ProcessResourceReference
    ref = ref_cls(resource_type="dict", resource_id="res-1")
    assert pickle.loads(pickle.dumps(ref)) == ref

    original: dict[str, list[int]] = {"items": [1, 2]}
    copied = ebt_module._snapshot(original)
    assert copied == original
    copied["items"].append(3)
    assert original["items"] == [1, 2]

    for method_name in (*EXTRACTED_PURE_WORKER_METHODS, *EXTRACTED_CONTEXT_WRAPPER_METHODS):
        assert callable(getattr(EBT, method_name, None)), f"EBT.{method_name} must remain callable"

    exp_dir = tmp_path / "exp"
    act_dir = tmp_path / "act"
    exp_dir.mkdir()
    act_dir.mkdir()
    (exp_dir / "same.txt").write_text("ok", encoding="utf-8")
    (act_dir / "same.txt").write_text("ok", encoding="utf-8")
    (exp_dir / "missing.txt").write_text("gone", encoding="utf-8")
    (act_dir / "extra.txt").write_text("new", encoding="utf-8")

    exp_top = {Path("same.txt"): exp_dir / "same.txt", Path("missing.txt"): exp_dir / "missing.txt"}
    act_top = {Path("same.txt"): act_dir / "same.txt", Path("extra.txt"): act_dir / "extra.txt"}
    assert EBT._generate_diff(exp_top, exp_top) is None
    assert EBT._generate_diff(exp_top, act_top) == {
        "missing": ["missing.txt"],
        "unexpected": ["extra.txt"],
    }

    ref_out = tmp_path / "ref_out.txt"
    ref_out.write_text("HELLO", encoding="utf-8")
    out_dir = tmp_path / "outcome_fs"
    out_dir.mkdir()
    (out_dir / "out.txt").write_text("HELLO", encoding="utf-8")
    assert EBT._evaluate_fs({"out.txt": str(ref_out)}, str(out_dir), {""}) is None
    (out_dir / "out.txt").write_text("DIFFERENT", encoding="utf-8")
    assert EBT._evaluate_fs({"out.txt": str(ref_out)}, str(out_dir), {""}) == {
        "out.txt": {"modified": ["."]}
    }

    assert EBT._compare(Any, object()) is True
    assert EBT._compare(int | str, "abc") is True
    assert EBT._compare(re.compile(r"^v\d+$"), "v4") is True
    def is_greater_than_five(value: int) -> bool:
        return value > 5

    predicate: Callable[[int], bool] = is_greater_than_five
    assert EBT._compare(predicate, 10) is True
    assert EBT._compare({"k": [1, int]}, {"k": [1, 2]}) is True
    assert EBT._compare({"k": [1, int]}, {"k": [1, "nope"]}) is False

    states, quantor = EBT._parse_state_config(WorldState(returns=1), "post", "exists")
    assert quantor == "exists"
    assert len(states) == 1 and states[0].returns == 1
    with pytest.raises(ValueError, match="STATE-GUARD"):
        EBT._parse_state_config({"quantor": "invalid", "states": [WorldState()]}, "post", "exists")


def test_ebt_me7_end_to_end_behavior_and_multiprocessing_parity(tmp_path: Path) -> None:
    """M-E7: Singleprocess, patterns, snapshot isolation, raises, TempFS, and multiprocessing should stay identical."""
    single_trace = EBT(
        target=_mutate_and_format,
        pre=WorldState(args=([1, 2],)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns={"label": re.compile(r"^ok-\d+$"), "count": int | str}),
                WorldState(returns=lambda res: res["count"] == 3),
                WorldState(returns={"label": "bad", "count": 0}, expect=False),
            ],
        },
        reporter=None,
    ).run()
    assert single_trace is not None
    assert single_trace.evaluation is True
    assert single_trace.pre_quantor == "all"
    assert single_trace.post_quantor == "all"
    assert single_trace.traces is not None
    assert single_trace.traces[0].pre.args == ([1, 2],)

    raises_trace = EBT(
        target=_raise_bad_input,
        pre=WorldState(),
        post=WorldState(raises=ExceptionExpectation(ValueError, match=r"bad-input-\d+")),
        reporter=None,
    ).run()
    assert raises_trace is not None
    assert raises_trace.evaluation is True

    in_file = tmp_path / "in.txt"
    expected_out = tmp_path / "expected_out.txt"
    in_file.write_text("cubie-run4", encoding="utf-8")
    expected_out.write_text("CUBIE-RUN4", encoding="utf-8")
    fs_trace = EBT(
        target=_uppercase_file,
        arena=TempFS(),
        pre=WorldState(fs={"in.txt": str(in_file)}),
        post=WorldState(returns="CUBIE-RUN4", fs={"out.txt": str(expected_out)}),
        reporter=None,
    ).run()
    assert fs_trace is not None
    assert fs_trace.evaluation is True

    pre_batch = [WorldState(args=(3,)), WorldState(args=(4,))]
    post_contract = WorldState(returns=lambda value: isinstance(value, int) and value % 2 == 0 and value >= 6)
    seq_trace = EBT(
        target=_double_value,
        pre=pre_batch,
        post=post_contract,
        multiprocessing=False,
        reporter=None,
    ).run()
    mp_trace = EBT(
        target=_double_value,
        pre=pre_batch,
        post=post_contract,
        multiprocessing=True,
        max_workers=2,
        reporter=None,
    ).run()
    assert seq_trace is not None and mp_trace is not None
    assert seq_trace.evaluation is True
    assert mp_trace.evaluation is True
    assert seq_trace.traces is not None and mp_trace.traces is not None
    assert sorted(t.outcome.returns for t in seq_trace.traces) == [6, 8]
    assert sorted(t.outcome.returns for t in mp_trace.traces) == [6, 8]


def test_ebt_me8_styleguide_limits_calibrated_and_consistent() -> None:
    """M-E8: Styleguide limits should stay calibrated at 20/500 and aligned with SERVICE_MODULE_LINE_LIMIT."""
    assert MODULE_LIMIT == 500
    assert MODULE_LIMIT == SERVICE_MODULE_LINE_LIMIT
    assert FUNCTION_LIMIT == 20

    def build_sample(body_count: int) -> tuple[str, ast.FunctionDef]:
        source = (
            "def sample(value: int) -> int:\n"
            '    """One-line docstring."""\n'
            + "    value += 1\n" * body_count
        )
        node = ast.parse(source).body[0]
        assert isinstance(node, ast.FunctionDef)
        return source, node

    src_18, node_18 = build_sample(18)
    src_20, node_20 = build_sample(20)
    src_21, node_21 = build_sample(21)

    assert len(body_lines(src_18, node_18)) == 18 <= FUNCTION_LIMIT
    assert len(body_lines(src_20, node_20)) == 20 <= FUNCTION_LIMIT
    assert len(body_lines(src_21, node_21)) == 21 > FUNCTION_LIMIT
