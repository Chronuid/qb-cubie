"""Stateless step evaluation, pattern matching, and filesystem diff helpers for EBT."""

from collections import deque
import os
from pathlib import Path, PurePath, PureWindowsPath
import re
import time
import types
from typing import Any, Callable, Optional, Set, TypeVar, Union, get_args, get_origin

from ._execution import RemoteException, exception_details, qualified_name
from ._files import same_contents
from .protocols import EvaluationTrace, ExceptionExpectation, UNSPECIFIED, WorldState

_MAX_SYMLINK_DEPTH = 40
_PathT = TypeVar("_PathT", bound=PurePath)


def evaluate_step(
    pre_idx: int,
    t_step_start: float,
    pre_state: WorldState,
    post_state: WorldState,
    outcome: WorldState,
    *,
    target: Any,
    run_id: str,
    fs_ignores: Set[str],
    arena_ignores: Set[str],
) -> EvaluationTrace:
    """Evaluate the outcome against the expected post-state and return the trace."""
    __tracebackhide__ = True
    diffs = calculate_diffs(post_state, outcome, fs_ignores=fs_ignores, arena_ignores=arena_ignores)
    return EvaluationTrace(
        step_id=f"{run_id}_{pre_idx}",
        target=getattr(target, "__name__", str(target)),
        pre=pre_state,
        post=post_state,
        outcome=outcome,
        evaluation=not bool(diffs),
        diffs=diffs or None,
        duration=time.perf_counter() - t_step_start,
    )


def calculate_diffs(
    post: WorldState, outcome: WorldState, *, fs_ignores: Set[str], arena_ignores: Set[str],
) -> dict[str, Any]:
    """Aggregate exception, return, arena and filesystem differences."""
    __tracebackhide__ = True
    diffs: dict[str, Any] = {}
    append_diff(diffs, "raises", exception_diff(post, outcome))
    if post.returns is not UNSPECIFIED:
        append_diff(diffs, "returns", return_diff(post, outcome))
    if post.arena:
        append_diff(diffs, "arena", evaluate_arena(post.arena, outcome.arena, arena_ignores))
    if post.fs:
        append_diff(diffs, "fs", filesystem_diff(post, outcome, fs_ignores))
    return diffs


def exception_diff(post: WorldState, outcome: WorldState) -> dict[str, Any] | None:
    """Compare declared exception expectations against the observed outcome exception."""
    if post.raises is not None:
        return expected_exception_diff(post.raises, outcome.exception)
    if outcome.exception is not None:
        return {"expected": None, "actual": exception_details(outcome.exception)}
    return None


def expected_exception_diff(expected: ExceptionExpectation, error: Exception | None) -> dict[str, Any] | None:
    """Check whether an observed exception matches the expected type and optional message."""
    matches = (
        qualified_name(expected.exception_type) in error.type_mro
        if isinstance(error, RemoteException) else isinstance(error, expected.exception_type)
    )
    if matches and (expected.match is None or re.search(expected.match, str(error)) is not None):
        return None
    return {
        "expected": {"type": qualified_name(expected.exception_type), "match": expected.match},
        "actual": exception_details(error),
    }


def return_diff(post: WorldState, outcome: WorldState) -> dict[str, Any] | None:
    """Evaluate return value expectations unless the target raised an exception."""
    if outcome.exception is not None:
        return {"expected": str(post.returns), "error": "Target raised instead of returning."}
    return evaluate_func(post, outcome)


def filesystem_diff(post: WorldState, outcome: WorldState, fs_ignores: Set[str]) -> dict[str, Any] | None:
    """Validate and evaluate declared post-state filesystem expectations."""
    if not isinstance(post.fs, dict):
        raise TypeError("STATE-GUARD: post_state.fs must be a dict.")
    return evaluate_fs(post.fs, outcome.fs, fs_ignores)


def append_diff(diffs: dict[str, Any], key: str, val: Any) -> None:
    """Validate the data type and append identified diffs to the target dictionary."""
    __tracebackhide__ = True
    if val is not None:
        if not isinstance(val, dict):
            raise TypeError(f"STATE-GUARD: {key} evaluation must return a dict.")
        diffs[key] = val


def evaluate_arena(expected_arena: Any, outcome_arena: Optional[str], arena_ignores: Set[str]) -> Optional[dict[str, Any]]:
    """Compare the expected and observed arena topology."""
    __tracebackhide__ = True
    if not isinstance(expected_arena, str) and not hasattr(expected_arena, "env_path"):
        return None if outcome_arena is None else {"error": "Unexpected arena present in outcome."}
    if not outcome_arena:
        return {"error": "Outcome arena is completely missing."}
    host = Path(expected_arena) if isinstance(expected_arena, str) else Path(str(expected_arena.env_path))
    actual = Path(outcome_arena)
    if not actual.exists() or not host.exists():
        return {"error": f"Missing paths. Arena: {actual.exists()}, Host: {host.exists()}"}
    return arena_diff(host, actual, arena_ignores)


def arena_diff(host: Path, actual: Path, ignores: Set[str]) -> dict[str, Any] | None:
    """Generate a topology diff between expected host and observed arena directories."""
    return generate_diff(
        collect_topology(host, ignores, is_arena=True),
        collect_topology(actual, ignores, is_arena=True),
    )


def validate_fs_key(relative: Any, field: str = "post.fs") -> str:
    """Validate that a filesystem expectation key is a confined relative path string."""
    __tracebackhide__ = True
    if not isinstance(relative, (str, os.PathLike)):
        raise ValueError(f"STATE-GUARD: Invalid {field} path {relative!r}: expected a relative path string.")
    raw = os.fspath(relative)
    if not isinstance(raw, str):
        raise ValueError(f"STATE-GUARD: Invalid {field} path {relative!r}: expected a relative path string.")
    if not raw or "\x00" in raw:
        raise ValueError(f"STATE-GUARD: Invalid {field} path {raw!r}: empty or NUL-containing path is forbidden.")
    if Path(raw).anchor or PureWindowsPath(raw).anchor:
        raise ValueError(f"STATE-GUARD: Invalid {field} path '{raw}': expected a relative filesystem path.")
    _check_lexical_depth(Path(raw).parts, raw, field)
    _check_lexical_depth(PureWindowsPath(raw).parts, raw, field)
    return raw


def _check_lexical_depth(parts: tuple[str, ...], raw: str, field: str) -> None:
    """Reject relative path segments that lexically step above the workspace root."""
    depth = 0
    for part in parts:
        if part == "..":
            depth -= 1
            if depth < 0:
                raise ValueError(f"STATE-GUARD: Invalid {field} path '{raw}': path escapes workspace.")
        elif part and part != ".":
            depth += 1


def _confine_fs_path(outcome_root: Path, root_resolved: Path, relative: Any) -> Path:
    """Walk path components, symlinks, and junctions to check confinement without dereferencing."""
    raw = validate_fs_key(relative, "post.fs")
    pending = deque(Path(raw).parts)
    current = root_resolved
    followed = 0
    while pending:
        part = pending.popleft()
        if not part or part == ".":
            continue
        candidate = current.parent if part == ".." else current / part
        if not candidate.is_relative_to(root_resolved):
            raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': path escapes workspace.")
        if candidate.is_symlink():
            current, followed = _follow_confined_link(candidate, current, root_resolved, raw, pending, followed)
        else:
            current = _resolve_confined_junction(candidate, root_resolved, raw)
    return outcome_root / raw


def _strip_extended_length_prefix(path: _PathT) -> _PathT:
    """Remove a Windows extended-length prefix when the result remains absolute."""
    raw = str(path)
    if raw[:8].upper() == "\\\\?\\UNC\\":
        stripped = type(path)("\\\\" + raw[8:])
    elif raw.startswith("\\\\?\\"):
        stripped = type(path)(raw[4:])
    else:
        return path
    return stripped if stripped.is_absolute() else path


def _follow_confined_link(
    candidate: Path, current: Path, root_resolved: Path, raw: str, pending: deque[str], followed: int,
) -> tuple[Path, int]:
    """Expand one workspace symlink into pending segments while checking confinement and loop limits."""
    followed += 1
    if followed > _MAX_SYMLINK_DEPTH:
        raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': symlink loop or excessive link depth.")
    link = _strip_extended_length_prefix(candidate.readlink())
    root = _strip_extended_length_prefix(root_resolved)
    if link.anchor:
        if not link.is_absolute() or not link.is_relative_to(root):
            raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': symlink escapes workspace.")
        current = root_resolved
        parts = link.relative_to(root).parts
    else:
        parts = link.parts
    pending.extendleft(reversed(parts))
    return current, followed


def _resolve_confined_junction(candidate: Path, root_resolved: Path, raw: str) -> Path:
    """Resolve a Windows junction and reject any target outside root_resolved."""
    resolved = _strip_extended_length_prefix(candidate.resolve() if candidate.is_junction() else candidate)
    root = _strip_extended_length_prefix(root_resolved)
    if not resolved.is_relative_to(root):
        raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': junction escapes workspace.")
    return root_resolved / resolved.relative_to(root)


def evaluate_fs(expected_fs: dict[str, Any], outcome_fs: Optional[str], fs_ignores: Set[str]) -> Optional[dict[str, Any]]:
    """Compare each declared filesystem scope or callable predicate."""
    __tracebackhide__ = True
    for relative in expected_fs:
        validate_fs_key(relative, "post.fs")
    if not outcome_fs:
        return {"error": "Outcome FS is missing."}
    outcome_root = Path(outcome_fs)
    root_resolved = outcome_root.resolve()
    diffs: dict[str, Any] = {}
    for relative, expected in expected_fs.items():
        actual = _confine_fs_path(outcome_root, root_resolved, relative)
        diff = filesystem_entry(actual, expected, fs_ignores)
        if diff:
            diffs[relative] = diff
    return diffs or None


def filesystem_entry(actual: Path, expected: Any, ignores: Set[str]) -> dict[str, Any] | None:
    """Evaluate a single filesystem entry via callable predicate or path comparison."""
    if not callable(expected):
        return compare_paths(actual, Path(expected), ignores)
    try:
        return None if expected(actual) else {"error": "Callable eval failed."}
    except Exception as error:
        return {"error": f"Callable raised Exception: {error}"}


def compare_paths(arena_path: Path, host_path: Path, fs_ignores: Set[str]) -> Optional[dict[str, Any]]:
    """Compare individual files or delegate recursive deep scans to the diff generator."""
    __tracebackhide__ = True
    if not arena_path.exists() or not host_path.exists():
        return {"error": f"Path not found. Arena: {arena_path.exists()}, Host: {host_path.exists()}"}
    if host_path.is_dir() and arena_path.is_dir():
        return generate_diff(
            collect_topology(host_path, fs_ignores), collect_topology(arena_path, fs_ignores)
        )
    if host_path.is_file() and arena_path.is_file():
        # Diff entries are relative to the compared object. A single file
        # denotes itself, independently of its host reference's basename.
        if not same_contents(arena_path, host_path):
            return {"modified": ["."]}
        return None
    return {"error": "Topology mismatch (file vs dir)."}


def evaluate_func(post_state: WorldState, outcome: WorldState) -> Optional[dict[str, Any]]:
    """Evaluate functional return values dynamically."""
    __tracebackhide__ = True
    if compare(post_state.returns, outcome.returns):
        return None
    return {"expected": str(post_state.returns), "actual": outcome.returns}


def compare(exp: Any, act: Any) -> bool:
    """Route patterns to their matching strategy."""
    if exp is Any:
        return True
    if is_union(exp):
        return cmp_union(exp, act)
    if isinstance(exp, type):
        return isinstance(act, exp)
    if isinstance(exp, re.Pattern):
        return cmp_regex(exp, act)
    return compare_value(exp, act)


def compare_value(exp: Any, act: Any) -> bool:
    """Evaluate callables, nested containers, or direct equality."""
    if callable(exp):
        return cmp_call(exp, act)
    if isinstance(exp, (dict, list, tuple)):
        return cmp_nest(exp, act)
    return bool(exp == act)


def is_union(exp: Any) -> bool:
    """Check if the expected value is a union type."""
    origin = get_origin(exp)
    return origin is Union or type(exp) is getattr(types, "UnionType", type(None))


def cmp_union(exp: Any, act: Any) -> bool:
    """Evaluate union types against the actual value."""
    return any(compare(arg, act) for arg in get_args(exp))


def cmp_regex(exp: re.Pattern[Any], act: Any) -> bool:
    """Evaluate a regular expression against the actual value."""
    return False if act is None else bool(exp.match(str(act)))


def cmp_call(exp: Callable[..., Any], act: Any) -> bool:
    """Evaluate a callable predicate and treat raised exceptions as mismatches."""
    try:
        return bool(exp(act))
    except (TypeError, ValueError, AttributeError, KeyError, IndexError):
        return False


def cmp_nest(exp: Any, act: Any) -> bool:
    """Recursively evaluate nested data structures."""
    if isinstance(exp, dict) and isinstance(act, dict):
        if exp.keys() != act.keys():
            return False
        return all(compare(exp[k], act[k]) for k in exp)
    if isinstance(exp, (list, tuple)) and isinstance(act, (list, tuple)):
        if len(exp) != len(act):
            return False
        return all(compare(e, a) for e, a in zip(exp, act))
    return False


def generate_diff(expected: dict[Path, Path], actual: dict[Path, Path]) -> Optional[dict[str, list[str]]]:
    """Describe missing, unexpected and modified paths."""
    __tracebackhide__ = True
    exp_keys, act_keys = set(expected), set(actual)
    diff = {
        "missing": [path.as_posix() for path in sorted(exp_keys - act_keys)],
        "unexpected": [path.as_posix() for path in sorted(act_keys - exp_keys)],
        "modified": modified_paths(expected, actual),
    }
    return {key: value for key, value in diff.items() if value} or None


def modified_paths(expected: dict[Path, Path], actual: dict[Path, Path]) -> list[str]:
    """Return sorted relative paths whose type or file contents differ."""
    modified: list[str] = []
    for path in sorted(expected.keys() & actual.keys()):
        exp, act = expected[path], actual[path]
        if exp.is_dir() != act.is_dir() or (exp.is_file() and not same_contents(act, exp)):
            modified.append(path.as_posix())
    return modified


def collect_topology(base_dir: Path, ignores: Set[str], is_arena: bool = False) -> dict[Path, Path]:
    """Collect regular files and directories, including empty ones, within scope."""
    __tracebackhide__ = True
    files: dict[Path, Path] = {}
    for item in base_dir.rglob("*"):
        if not (item.is_file() or item.is_dir()):
            continue
        rel_path = item.relative_to(base_dir)
        if any(p in ignores for p in rel_path.parts):
            continue
        if is_arena and (item.suffix == ".pyc" or any(p.endswith(".dist-info") for p in rel_path.parts)):
            continue
        files[rel_path] = item
    return files
