"""RED contract specifications for RUN-1: TagMetadata parity, STATE-GUARD, and RBT reporting.

Covers mutants M1-M10 from HYPOTHESIS_RUN-1.md (E1-E6):
- M1: Covariant TagMetadata TypeAlias, public re-exports, and MyPy positive/negative probes.
- M2: STATE-GUARD rejection of str, bytes, bytearray, memoryview, and range.
- M3: STATE-GUARD rejection of set, frozenset, scalars, generators, and arbitrary objects.
- M4: STATE-GUARD rejection of non-str mapping keys and non-str sequence elements.
- M5: Symmetric normalization (None -> None, Mapping -> dict, Sequence -> list) without tags or [].
- M6: Shallow-copy aliasing isolation for EBT, RBT, and propagated ReviewData.tags.
- M7: Post-init mutation revalidation in _arrange() before target or reviewer execution.
- M8: RBT._report() propagation, identity/report preservation, silent mode, and reviewer precedence.
- M9: PytestReporter rendering of ReviewData.tags (including empty/None, collisions, python -O).
- M10: RUN-3 scope boundary (RBT.run() returns None).
"""

from __future__ import annotations

import importlib
import os
import pickle
import re
import subprocess
import sys
from collections import deque
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
from typing import Any, cast

import pytest

from qb_cubie import EBT, WorldState
from qb_cubie.core.protocols import ReviewData
from qb_cubie.core.rbt import RBT, HeadlessReviewer, HumanReviewer

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PATH = str(PROJECT_ROOT / "src")
STATE_GUARD_TAGS_PATTERN = r"STATE-GUARD:.*tags"


class _SpyTarget:
    """Callable spy tracking how often an EBT target is invoked."""

    def __init__(self, return_value: Any = "ok") -> None:
        self.calls: int = 0
        self.return_value = return_value

    def __call__(self) -> Any:
        self.calls += 1
        return self.return_value


class _StubReviewer:
    """Returns a configured ReviewData and records review calls."""

    def __init__(self, result: ReviewData) -> None:
        self.result = result
        self.calls: list[tuple[str | None, str]] = []

    def review(self, target: str | None, check: str) -> ReviewData:
        self.calls.append((target, check))
        return self.result


class _RecordingReporter:
    """Collects ReviewData objects without raising AssertionError."""

    def __init__(self) -> None:
        self.results: list[ReviewData] = []

    def report(self, result: ReviewData) -> None:
        self.results.append(result)


def _construct_review_data(
    *,
    passed: bool = True,
    report: dict[str, Any] | None = None,
    tags: Any = None,
    include_tags: bool = True,
) -> ReviewData:
    """Invoke ReviewData dynamically so static mypy checks stay clean before ReviewData.tags exists."""
    ctor: Any = ReviewData
    kwargs: dict[str, Any] = {"passed": passed}
    if report is not None:
        kwargs["report"] = report
    if include_tags:
        kwargs["tags"] = tags
    return cast(ReviewData, ctor(**kwargs))


def _read_review_tags(result: ReviewData) -> Any:
    """Read ReviewData.tags with an explicit contract assertion if the field is missing."""
    assert hasattr(result, "tags"), "ReviewData must define a 'tags' attribute."
    dynamic_result: Any = result
    return dynamic_result.tags


def _run_mypy_snippet(tmp_path: Path, filename: str, source: str) -> subprocess.CompletedProcess[str]:
    """Run mypy in an isolated cache against a generated snippet using src/ on MYPYPATH."""
    probe_file = tmp_path / filename
    probe_file.write_text(source, encoding="utf-8")
    config_file = tmp_path / "mypy.ini"
    config_file.write_text("[mypy]\n", encoding="utf-8")
    env = {
        **os.environ,
        "MYPYPATH": SRC_PATH,
        "MYPY_CACHE_DIR": str(tmp_path / "mypy-cache"),
    }
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy",
            f"--config-file={config_file}",
            "--show-error-codes",
            "--no-error-summary",
            "--no-pretty",
            str(probe_file),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        env=env,
        check=False,
    )


def _configure_mock_tk_session(
    monkeypatch: pytest.MonkeyPatch,
    reviewer: HumanReviewer,
    *sessions: tuple[str, str],
) -> None:
    """Replace Tkinter widgets so HumanReviewer executes deterministically without a display."""
    pending = deque(sessions)

    def create_window() -> SimpleNamespace:
        assert pending, "Unexpected extra review window"
        decision, text = pending.popleft()
        window = SimpleNamespace(
            title=lambda *args: None,
            attributes=lambda *args: None,
            destroyed=False,
            text=text,
        )

        def destroy() -> None:
            window.destroyed = True

        def wait_window() -> None:
            if decision == "pass":
                reviewer._on_pass()
            elif decision == "fail":
                reviewer._on_fail()
            else:
                destroy()

        window.destroy = destroy
        window.wait_window = wait_window
        return window

    def build_widgets(self: Any) -> None:
        self._text_widget = SimpleNamespace(get=lambda *args: self._root.text)

    monkeypatch.setattr("qb_cubie.core.rbt._load_tk", lambda: SimpleNamespace(Tk=create_window))
    monkeypatch.setattr(HumanReviewer, "_build_widgets", build_widgets)


# ========== M1: TAGMETADATA EXPORT & STATIC MYPY CONTRACTS ============================================================


def test_m1_tag_metadata_ssot_export_and_public_all() -> None:
    """M1: TagMetadata is defined in protocols and re-exported identically in core and top-level."""
    protocols_mod: Any = importlib.import_module("qb_cubie.core.protocols")
    core_mod: Any = importlib.import_module("qb_cubie.core")
    root_mod: Any = importlib.import_module("qb_cubie")

    assert hasattr(protocols_mod, "TagMetadata"), "qb_cubie.core.protocols must export TagMetadata"
    assert hasattr(core_mod, "TagMetadata"), "qb_cubie.core must re-export TagMetadata"
    assert hasattr(root_mod, "TagMetadata"), "qb_cubie must re-export TagMetadata"
    assert "TagMetadata" in getattr(core_mod, "__all__", []), "TagMetadata missing from qb_cubie.core.__all__"
    assert "TagMetadata" in getattr(root_mod, "__all__", []), "TagMetadata missing from qb_cubie.__all__"

    proto_alias = protocols_mod.TagMetadata
    assert core_mod.TagMetadata is proto_alias
    assert root_mod.TagMetadata is proto_alias


def test_m1_mypy_accepts_covariant_tag_metadata_across_ebt_rbt_and_review_data(tmp_path: Path) -> None:
    """M1 (positive probe): MyPy accepts None, dict, TypedDict, MappingProxyType, list, and tuple."""
    snippet = """\
from types import MappingProxyType
from typing import Any, TypedDict
from qb_cubie import EBT, TagMetadata
from qb_cubie.core import TagMetadata as CoreTagMetadata
from qb_cubie.core.protocols import ReviewData, TagMetadata as ProtoTagMetadata
from qb_cubie.core.rbt import HeadlessReviewer, RBT


class _StructuredTags(TypedDict):
    origin: str
    kind: str


def _target() -> int:
    return 1


dict_any: dict[str, Any] = {"origin": "core", "priority": 1}
dict_str: dict[str, str] = {"origin": "core", "kind": "unit"}
typed_tags: _StructuredTags = {"origin": "core", "kind": "review"}
proxy_tags: MappingProxyType[str, Any] = MappingProxyType({"origin": "core", "count": 2})
list_tags: list[str] = ["smoke", "fast"]
tuple_tags: tuple[str, ...] = ("smoke", "fast")
alias_tags: TagMetadata = dict_any
core_alias_tags: CoreTagMetadata = tuple_tags
proto_alias_tags: ProtoTagMetadata = None
reviewer = HeadlessReviewer(answer=True)

samples: tuple[TagMetadata, ...] = (
    None,
    dict_any,
    dict_str,
    typed_tags,
    proxy_tags,
    list_tags,
    tuple_tags,
    alias_tags,
)
for sample in samples:
    e = EBT(target=_target, tags=sample, reporter=None)
    r = RBT(check="c", reviewer=reviewer, tags=sample, reporter=None)
    d = ReviewData(passed=True, tags=sample)
    t_e: TagMetadata = e.tags
    t_r: TagMetadata = r.tags
    t_d: TagMetadata = d.tags

EBT(target=_target, tags=dict_any, reporter=None)
EBT(target=_target, tags=dict_str, reporter=None)
EBT(target=_target, tags=typed_tags, reporter=None)
EBT(target=_target, tags=proxy_tags, reporter=None)
EBT(target=_target, tags=list_tags, reporter=None)
EBT(target=_target, tags=tuple_tags, reporter=None)
EBT(target=_target, tags=None, reporter=None)
RBT(check="c", reviewer=reviewer, tags=dict_any, reporter=None)
RBT(check="c", reviewer=reviewer, tags=dict_str, reporter=None)
RBT(check="c", reviewer=reviewer, tags=typed_tags, reporter=None)
RBT(check="c", reviewer=reviewer, tags=proxy_tags, reporter=None)
RBT(check="c", reviewer=reviewer, tags=list_tags, reporter=None)
RBT(check="c", reviewer=reviewer, tags=tuple_tags, reporter=None)
RBT(check="c", reviewer=reviewer, tags=core_alias_tags, reporter=None)
RBT(check="c", reviewer=reviewer, tags=proto_alias_tags, reporter=None)
ReviewData(passed=True, tags=dict_any)
ReviewData(passed=True, tags=dict_str)
ReviewData(passed=True, tags=typed_tags)
ReviewData(passed=True, tags=proxy_tags)
ReviewData(passed=True, tags=list_tags)
ReviewData(passed=True, tags=tuple_tags)
ReviewData(passed=True, tags=None)
"""
    proc = _run_mypy_snippet(tmp_path, "positive_tags_probe.py", snippet)
    assert proc.returncode == 0, f"MyPy rejected valid TagMetadata usage:\n{proc.stdout}\n{proc.stderr}"


def test_m1_mypy_rejects_invalid_tag_types_across_ebt_rbt_and_review_data(tmp_path: Path) -> None:
    """M1 (negative probe): MyPy emits [arg-type] on every invalid tag call for EBT, RBT, and ReviewData."""
    header = [
        "from qb_cubie import EBT",
        "from qb_cubie.core.protocols import ReviewData",
        "from qb_cubie.core.rbt import HeadlessReviewer, RBT",
        "",
        "def _target() -> int:",
        "    return 1",
        "",
        "reviewer = HeadlessReviewer(answer=True)",
        "bad_int: int = 42",
        "bad_set: set[str] = {'smoke'}",
        "bad_dict: dict[int, str] = {1: 'a'}",
        "bad_list: list[int] = [1, 2]",
    ]
    bad_calls = [
        ("ebt_int", "EBT(target=_target, tags=bad_int, reporter=None)"),
        ("ebt_set", "EBT(target=_target, tags=bad_set, reporter=None)"),
        ("ebt_int_key", "EBT(target=_target, tags=bad_dict, reporter=None)"),
        ("ebt_int_list", "EBT(target=_target, tags=bad_list, reporter=None)"),
        ("rbt_int", "RBT(check='c', reviewer=reviewer, tags=bad_int, reporter=None)"),
        ("rbt_set", "RBT(check='c', reviewer=reviewer, tags=bad_set, reporter=None)"),
        ("rbt_int_key", "RBT(check='c', reviewer=reviewer, tags=bad_dict, reporter=None)"),
        ("rbt_int_list", "RBT(check='c', reviewer=reviewer, tags=bad_list, reporter=None)"),
        ("review_int", "ReviewData(passed=True, tags=bad_int)"),
        ("review_set", "ReviewData(passed=True, tags=bad_set)"),
        ("review_int_key", "ReviewData(passed=True, tags=bad_dict)"),
        ("review_int_list", "ReviewData(passed=True, tags=bad_list)"),
    ]
    lines = list(header)
    expected_lines: dict[int, str] = {}
    for label, call in bad_calls:
        lines.append(call)
        expected_lines[len(lines)] = label

    proc = _run_mypy_snippet(tmp_path, "negative_tags_probe.py", "\n".join(lines) + "\n")
    assert proc.returncode != 0, "MyPy unexpectedly accepted invalid tag types."

    arg_type_lines = {
        int(match.group(1))
        for match in re.finditer(r":(\d+): error: .*\[arg-type\]", proc.stdout)
    }
    missing = {
        f"line {line_no} ({label})"
        for line_no, label in expected_lines.items()
        if line_no not in arg_type_lines
    }
    assert not missing, (
        f"Missing [arg-type] diagnostics for {sorted(missing)}.\n"
        f"MyPy output:\n{proc.stdout}\n{proc.stderr}"
    )


# ========== M2 / M3 / M4: RUNTIME STATE-GUARD ON EBT, RBT, AND REVIEWDATA =============================================


_M2_STRING_AND_RANGE_FACTORIES: list[tuple[str, Callable[[], Any]]] = [
    ("str-nonempty", lambda: "smoke"),
    ("str-empty", lambda: ""),
    ("bytes", lambda: b"smoke"),
    ("bytearray", lambda: bytearray(b"x")),
    ("memoryview", lambda: memoryview(b"x")),
    ("range-empty", lambda: range(0)),
    ("range-nonempty", lambda: range(2)),
]

_M3_SET_SCALAR_AND_GENERATOR_FACTORIES: list[tuple[str, Callable[[], Any]]] = [
    ("set-nonempty", lambda: {"a"}),
    ("set-empty", set),
    ("frozenset", lambda: frozenset({"a"})),
    ("int", lambda: 42),
    ("bool", lambda: True),
    ("float", lambda: 3.14),
    ("generator", lambda: (item for item in ["a"])),
    ("object", object),
]

_M4_INVALID_CONTAINER_ELEMENT_FACTORIES: list[tuple[str, Callable[[], Any], str | None]] = [
    ("dict-int-key", lambda: {1: "a"}, "int"),
    ("dict-none-key", lambda: {None: "a"}, "NoneType"),
    ("dict-bool-key", lambda: {True: "a"}, "bool"),
    ("mappingproxy-int-key", lambda: MappingProxyType({1: "a"}), "int"),
    ("list-int-item-index-1", lambda: ["ok", 42], "1"),
    ("list-none-item", lambda: [None], "NoneType"),
    ("tuple-nested-list-index-1", lambda: ("ok", ["nested"]), "1"),
    ("tuple-bool-item-index-1", lambda: ("ok", True), "1"),
]


@pytest.mark.parametrize(
    "value_factory",
    [factory for _, factory in _M2_STRING_AND_RANGE_FACTORIES],
    ids=[case_id for case_id, _ in _M2_STRING_AND_RANGE_FACTORIES],
)
def test_m2_state_guard_rejects_string_bytes_and_range_tags(value_factory: Callable[[], Any]) -> None:
    """M2: str, bytes, bytearray, memoryview, and range raise STATE-GUARD TypeError on EBT, RBT, and ReviewData."""
    spy_target = _SpyTarget()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        EBT(target=spy_target, tags=value_factory(), reporter=None)
    assert spy_target.calls == 0

    spy_reviewer = _StubReviewer(ReviewData(passed=True))
    raw_rbt_tags: Any = value_factory()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        RBT(check="Check", reviewer=spy_reviewer, tags=raw_rbt_tags, reporter=None)
    assert spy_reviewer.calls == []

    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        _construct_review_data(passed=True, tags=value_factory())


@pytest.mark.parametrize(
    "value_factory",
    [factory for _, factory in _M3_SET_SCALAR_AND_GENERATOR_FACTORIES],
    ids=[case_id for case_id, _ in _M3_SET_SCALAR_AND_GENERATOR_FACTORIES],
)
def test_m3_state_guard_rejects_sets_scalars_generators_and_objects(value_factory: Callable[[], Any]) -> None:
    """M3: set, frozenset, scalars, generators, and arbitrary objects raise STATE-GUARD TypeError."""
    spy_target = _SpyTarget()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        EBT(target=spy_target, tags=value_factory(), reporter=None)
    assert spy_target.calls == 0

    spy_reviewer = _StubReviewer(ReviewData(passed=True))
    raw_rbt_tags: Any = value_factory()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        RBT(check="Check", reviewer=spy_reviewer, tags=raw_rbt_tags, reporter=None)
    assert spy_reviewer.calls == []

    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        _construct_review_data(passed=True, tags=value_factory())


@pytest.mark.parametrize(
    "value_factory, detail_token",
    [(factory, token) for _, factory, token in _M4_INVALID_CONTAINER_ELEMENT_FACTORIES],
    ids=[case_id for case_id, _, _ in _M4_INVALID_CONTAINER_ELEMENT_FACTORIES],
)
def test_m4_state_guard_rejects_non_str_keys_and_items(
    value_factory: Callable[[], Any],
    detail_token: str | None,
) -> None:
    """M4: Mappings with non-str keys and sequences with non-str items raise STATE-GUARD TypeError."""
    spy_target = _SpyTarget()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN) as ebt_err:
        EBT(target=spy_target, tags=value_factory(), reporter=None)
    assert spy_target.calls == 0
    if detail_token is not None:
        assert detail_token in str(ebt_err.value)

    spy_reviewer = _StubReviewer(ReviewData(passed=True))
    raw_rbt_tags: Any = value_factory()
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN) as rbt_err:
        RBT(check="Check", reviewer=spy_reviewer, tags=raw_rbt_tags, reporter=None)
    assert spy_reviewer.calls == []
    if detail_token is not None:
        assert detail_token in str(rbt_err.value)

    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN) as review_err:
        _construct_review_data(passed=True, tags=value_factory())
    if detail_token is not None:
        assert detail_token in str(review_err.value)


def test_m4_mapping_accepts_arbitrary_any_values_with_str_keys() -> None:
    """M4 positive counterpart: Mapping[str, Any] tolerates heterogeneous metadata values."""
    payload: Any = {"count": 42, "active": True, "nested": [1, 2], "missing": None}
    ebt = EBT(target=_SpyTarget(), tags=payload, reporter=None)
    rbt = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), tags=payload, reporter=None)
    review = _construct_review_data(passed=True, tags=payload)

    assert type(ebt.tags) is dict and ebt.tags == payload
    assert type(rbt.tags) is dict and rbt.tags == payload
    review_tags = _read_review_tags(review)
    assert type(review_tags) is dict and review_tags == payload


# ========== M5: SYMMETRIC NORMALIZATION WITHOUT `tags or []` DEFECT ===================================================


def test_m5_omitted_tags_default_to_none_symmetrically() -> None:
    """M5: Omitting tags yields None on EBT, RBT, and ReviewData (eliminating RBT's tags or [])."""
    ebt = EBT(target=_SpyTarget(), reporter=None)
    rbt = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), reporter=None)
    review = ReviewData(passed=True)

    assert ebt.tags is None
    assert rbt.tags is None
    assert _read_review_tags(review) is None


@pytest.mark.parametrize(
    "raw_factory, expected_type, expected_value",
    [
        (lambda: None, type(None), None),
        (dict, dict, {}),
        (list, list, []),
        (tuple, list, []),
        (lambda: ("a", "b"), list, ["a", "b"]),
        (lambda: ["a", "b"], list, ["a", "b"]),
        (lambda: MappingProxyType({"origin": "core", "rank": 1}), dict, {"origin": "core", "rank": 1}),
        (lambda: {"origin": "core", "rank": 1}, dict, {"origin": "core", "rank": 1}),
    ],
    ids=[
        "explicit-none",
        "empty-dict",
        "empty-list",
        "empty-tuple",
        "tuple-to-list",
        "list-preserved",
        "mappingproxy-to-dict",
        "dict-preserved",
    ],
)
def test_m5_symmetric_normalization_preserves_container_semantics(
    raw_factory: Callable[[], Any],
    expected_type: type[Any],
    expected_value: Any,
) -> None:
    """M5: None stays None, Mapping normalizes to dict, Sequence normalizes to list across all three types."""
    ebt = EBT(target=_SpyTarget(), tags=raw_factory(), reporter=None)
    raw_rbt: Any = raw_factory()
    rbt = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), tags=raw_rbt, reporter=None)
    review = _construct_review_data(passed=True, tags=raw_factory())

    assert type(ebt.tags) is expected_type and ebt.tags == expected_value
    assert type(rbt.tags) is expected_type and rbt.tags == expected_value
    review_tags = _read_review_tags(review)
    assert type(review_tags) is expected_type and review_tags == expected_value


def test_m5_normalized_tags_are_deepcopy_and_pickle_safe() -> None:
    """M5 / H3: Normalized dict/list tags remain deepcopy- and pickle-compatible (e.g. from MappingProxyType)."""
    proxy: Any = MappingProxyType({"origin": "core", "rank": 2})
    ebt = EBT(target=_SpyTarget(), tags=proxy, reporter=None)
    rbt = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), tags=proxy, reporter=None)

    assert type(ebt.tags) is dict
    assert type(rbt.tags) is dict
    assert deepcopy(ebt.tags) == {"origin": "core", "rank": 2}
    assert pickle.loads(pickle.dumps(ebt.tags)) == {"origin": "core", "rank": 2}
    assert deepcopy(rbt.tags) == {"origin": "core", "rank": 2}
    assert pickle.loads(pickle.dumps(rbt.tags)) == {"origin": "core", "rank": 2}


# ========== M6: SHALLOW-COPY ALIASING ISOLATION =======================================================================


def test_m6_constructor_creates_shallow_copy_for_dict_and_list_inputs() -> None:
    """M6: Mutating caller-owned dict or list after construction does not mutate EBT, RBT, or ReviewData."""
    dict_input: Any = {"origin": "core"}
    list_input: Any = ["smoke"]

    ebt_dict = EBT(target=_SpyTarget(), tags=dict_input, reporter=None)
    rbt_dict = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), tags=dict_input, reporter=None)
    review_dict = _construct_review_data(passed=True, tags=dict_input)

    ebt_list = EBT(target=_SpyTarget(), tags=list_input, reporter=None)
    rbt_list = RBT(check="Check", reviewer=_StubReviewer(ReviewData(passed=True)), tags=list_input, reporter=None)
    review_list = _construct_review_data(passed=True, tags=list_input)

    dict_input["injected"] = "mutated"
    list_input.append("mutated")

    assert ebt_dict.tags == {"origin": "core"} and ebt_dict.tags is not dict_input
    assert rbt_dict.tags == {"origin": "core"} and rbt_dict.tags is not dict_input
    assert _read_review_tags(review_dict) == {"origin": "core"}
    assert _read_review_tags(review_dict) is not dict_input

    assert ebt_list.tags == ["smoke"] and ebt_list.tags is not list_input
    assert rbt_list.tags == ["smoke"] and rbt_list.tags is not list_input
    assert _read_review_tags(review_list) == ["smoke"]
    assert _read_review_tags(review_list) is not list_input


def test_m6_rbt_propagation_isolates_review_data_tags_from_later_rbt_mutation() -> None:
    """M6: Mutating rbt.tags after rbt.run() does not alias or mutate the reported ReviewData.tags."""
    dict_reporter = _RecordingReporter()
    rbt_dict = RBT(
        check="Audit",
        reviewer=_StubReviewer(ReviewData(passed=True)),
        tags=cast(Any, {"origin": "core"}),
        reporter=dict_reporter,
    )
    rbt_dict.run()
    rbt_dict_tags: Any = rbt_dict.tags
    rbt_dict_tags["after_run"] = "changed"
    reported_dict_tags = _read_review_tags(dict_reporter.results[0])
    assert reported_dict_tags == {"origin": "core"}
    assert reported_dict_tags is not rbt_dict.tags

    list_reporter = _RecordingReporter()
    rbt_list = RBT(
        check="Audit",
        reviewer=_StubReviewer(ReviewData(passed=True)),
        tags=["smoke"],
        reporter=list_reporter,
    )
    rbt_list.run()
    rbt_list_tags: Any = rbt_list.tags
    rbt_list_tags.append("after_run")
    reported_list_tags = _read_review_tags(list_reporter.results[0])
    assert reported_list_tags == ["smoke"]
    assert reported_list_tags is not rbt_list.tags


# ========== M7: POST-INIT MUTATION REVALIDATION IN `_arrange()` =======================================================


@pytest.mark.parametrize(
    "initial_tags, mutate",
    [
        ({"origin": "core"}, lambda case: setattr(case, "tags", "bad-string")),
        ({"origin": "core"}, lambda case: setattr(case, "tags", {"bad-set"})),
        ({"origin": "core"}, lambda case: setattr(case, "tags", 123)),
        (["ok"], lambda case: case.tags.append(99)),
        ({"ok": 1}, lambda case: case.tags.__setitem__(1, "non-str-key")),
    ],
    ids=[
        "reassign-str",
        "reassign-set",
        "reassign-int",
        "in-place-list-append-int",
        "in-place-dict-int-key",
    ],
)
def test_m7_ebt_revalidates_mutated_tags_before_target_execution(
    initial_tags: Any,
    mutate: Callable[[Any], None],
) -> None:
    """M7: EBT._arrange() rejects reassigned or in-place mutated tags before calling the target."""
    spy = _SpyTarget(return_value="ok")
    case = EBT(target=spy, post=WorldState(returns="ok"), tags=initial_tags, reporter=None)
    mutate(case)
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        case.run()
    assert spy.calls == 0
    assert case.run_trace is None


@pytest.mark.parametrize(
    "initial_tags, mutate",
    [
        ({"origin": "core"}, lambda case: setattr(case, "tags", "bad-string")),
        ({"origin": "core"}, lambda case: setattr(case, "tags", {"bad-set"})),
        ({"origin": "core"}, lambda case: setattr(case, "tags", 123)),
        (["ok"], lambda case: case.tags.append(99)),
        ({"ok": 1}, lambda case: case.tags.__setitem__(1, "non-str-key")),
    ],
    ids=[
        "reassign-str",
        "reassign-set",
        "reassign-int",
        "in-place-list-append-int",
        "in-place-dict-int-key",
    ],
)
def test_m7_rbt_revalidates_mutated_tags_before_reviewer_execution(
    initial_tags: Any,
    mutate: Callable[[Any], None],
) -> None:
    """M7: RBT._arrange() rejects reassigned or in-place mutated tags before calling the reviewer."""
    reviewer = _StubReviewer(ReviewData(passed=True))
    case = RBT(check="Check", reviewer=reviewer, tags=initial_tags, reporter=None)
    mutate(case)
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        case.run()
    assert reviewer.calls == []


def test_m7_reused_ebt_and_rbt_reject_tags_mutated_before_second_run() -> None:
    """M7: Revalidating tags in _arrange() also guards reused EBT and RBT instances on subsequent runs."""
    spy = _SpyTarget(return_value="ok")
    ebt = EBT(target=spy, post=WorldState(returns="ok"), tags=["valid"], reporter=None)
    first_trace = ebt.run()
    assert first_trace is not None and first_trace.evaluation is True
    assert spy.calls == 1

    ebt_tags: Any = ebt.tags
    ebt_tags.append(42)
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        ebt.run()
    assert spy.calls == 1
    assert ebt.run_trace is None

    reviewer = _StubReviewer(ReviewData(passed=True))
    rbt = RBT(check="Check", reviewer=reviewer, tags=["valid"], reporter=None)
    rbt.run()
    assert len(reviewer.calls) == 1

    rbt_tags: Any = rbt.tags
    rbt_tags.append(42)
    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        rbt.run()
    assert len(reviewer.calls) == 1


# ========== M8: RBT._report() PROPAGATION, IDENTITY, SILENT MODE & REVIEWER PRECEDENCE ================================


@pytest.mark.parametrize("passed", [True, False], ids=["pass", "fail"])
@pytest.mark.parametrize(
    "raw_tags, expected_type, expected_tags",
    [
        ({"origin": "core", "kind": "review"}, dict, {"origin": "core", "kind": "review"}),
        (("smoke", "manual"), list, ["smoke", "manual"]),
    ],
    ids=["dict-tags", "tuple-tags"],
)
def test_m8_rbt_propagates_tags_preserving_identity_and_report_payload(
    passed: bool,
    raw_tags: Any,
    expected_type: type[Any],
    expected_tags: Any,
) -> None:
    """M8: RBT._report() attaches normalized tags to ReviewData without mutating report or breaking identity."""
    result = ReviewData(passed=passed, report={"text": "Original note", "score": 9})
    reviewer = _StubReviewer(result)
    reporter = _RecordingReporter()
    rbt = RBT(check="Audit", target="Mod", reviewer=reviewer, tags=raw_tags, reporter=reporter)

    rbt.run()

    assert len(reporter.results) == 1
    assert reporter.results[0] is result
    assert rbt._result is result
    assert reporter.results[0].report == {"text": "Original note", "score": 9}
    propagated = _read_review_tags(reporter.results[0])
    assert type(propagated) is expected_type and propagated == expected_tags


def test_m8_untagged_rbt_preserves_none_tags_and_baseline_equality() -> None:
    """M8: Untagged RBT keeps result.tags as None and preserves equality with ReviewData(passed, report)."""
    result = ReviewData(passed=True, report={"text": "Clean"})
    reporter = _RecordingReporter()
    rbt = RBT(check="Audit", reviewer=_StubReviewer(result), reporter=reporter)

    rbt.run()

    assert reporter.results[0] is result
    assert _read_review_tags(reporter.results[0]) is None
    assert reporter.results[0] == ReviewData(True, {"text": "Clean"})


def test_m8_silent_mode_still_propagates_tags_to_result() -> None:
    """M8: Even when reporter=None, RBT._report() populates self._result.tags."""
    result = ReviewData(passed=True, report={"text": "Silent"})
    rbt = RBT(
        check="Audit",
        reviewer=_StubReviewer(result),
        tags=cast(Any, {"origin": "silent"}),
        reporter=None,
    )

    rbt.run()

    assert rbt._result is result
    assert _read_review_tags(result) == {"origin": "silent"}


def test_m8_explicit_reviewer_tags_take_precedence_over_rbt_tags() -> None:
    """M8: Reviewer-populated ReviewData.tags are preserved instead of overwritten by RBT.tags."""
    result = _construct_review_data(
        passed=True,
        report={"text": "Reviewer provided tags"},
        tags={"source": "reviewer"},
    )
    reporter = _RecordingReporter()
    rbt = RBT(
        check="Audit",
        reviewer=_StubReviewer(result),
        tags=cast(Any, {"source": "rbt"}),
        reporter=reporter,
    )

    rbt.run()

    assert reporter.results[0] is result
    assert _read_review_tags(reporter.results[0]) == {"source": "reviewer"}
    assert rbt.tags == {"source": "rbt"}


def test_m8_invalid_mutated_reviewer_tags_rejected_before_reporter() -> None:
    """M8: If a reviewer returns ReviewData whose tags were mutated to an invalid type, _report() guards it."""
    result = _construct_review_data(passed=True, tags={"source": "reviewer"})
    dynamic_result: Any = result
    dynamic_result.tags = 123
    reporter = _RecordingReporter()
    rbt = RBT(
        check="Audit",
        reviewer=_StubReviewer(result),
        tags=cast(Any, {"source": "rbt"}),
        reporter=reporter,
    )

    with pytest.raises(TypeError, match=STATE_GUARD_TAGS_PATTERN):
        rbt.run()
    assert reporter.results == []


def test_m8_headless_and_human_reviewers_receive_propagated_rbt_tags(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """M8: Built-in HeadlessReviewer and HumanReviewer paths propagate RBT.tags cleanly."""
    headless_reporter = _RecordingReporter()
    RBT(
        check="Headless check",
        target="ModuleA",
        reviewer=HeadlessReviewer(answer=False),
        tags=cast(Any, {"origin": "headless", "tier": "fast"}),
        reporter=headless_reporter,
    ).run()
    assert len(headless_reporter.results) == 1
    assert headless_reporter.results[0].passed is False
    assert _read_review_tags(headless_reporter.results[0]) == {"origin": "headless", "tier": "fast"}

    human_reviewer = HumanReviewer()
    _configure_mock_tk_session(monkeypatch, human_reviewer, ("pass", "GUI feedback"))
    human_reporter = _RecordingReporter()
    RBT(
        check="Human check",
        target="ModuleB",
        reviewer=human_reviewer,
        tags=cast(Any, {"origin": "human", "area": "ui"}),
        reporter=human_reporter,
    ).run()
    assert len(human_reporter.results) == 1
    assert human_reporter.results[0].passed is True
    assert human_reporter.results[0].report == {"text": "GUI feedback"}
    assert _read_review_tags(human_reporter.results[0]) == {"origin": "human", "area": "ui"}


# ========== M9: PYTESTREPORTER RENDERING FOR REVIEWDATA.TAGS & PYTHON -O ==============================================


def test_m9_pytest_reporter_renders_mapping_tags_in_insertion_order() -> None:
    """M9: Failed RBT with Mapping tags renders 'Tags: k1=v1, k2=v2' directly under --- Report ---."""
    result = ReviewData(passed=False, report={"text": "Audit rejected"})
    rbt = RBT(
        check="Audit",
        reviewer=_StubReviewer(result),
        tags=cast(Any, {"origin": "core", "kind": "review"}),
    )

    with pytest.raises(AssertionError) as err:
        rbt.run()

    assert str(err.value) == (
        "\n--- Report ---\n"
        "Tags: origin=core, kind=review\n"
        "- text: Audit rejected"
    )


@pytest.mark.parametrize(
    "raw_tags",
    [["smoke", "ui"], ("smoke", "ui")],
    ids=["list-tags", "tuple-tags"],
)
def test_m9_pytest_reporter_renders_sequence_tags(raw_tags: Any) -> None:
    """M9: Failed RBT with Sequence tags renders 'Tags: smoke, ui' directly under --- Report ---."""
    result = ReviewData(passed=False, report={"text": "Visual defect"})
    rbt = RBT(check="Visual check", reviewer=_StubReviewer(result), tags=raw_tags)

    with pytest.raises(AssertionError) as err:
        rbt.run()

    assert str(err.value) == (
        "\n--- Report ---\n"
        "Tags: smoke, ui\n"
        "- text: Visual defect"
    )


@pytest.mark.parametrize(
    "empty_tags",
    [None, {}, [], ()],
    ids=["none", "empty-dict", "empty-list", "empty-tuple"],
)
def test_m9_pytest_reporter_omits_tags_line_when_none_or_empty(empty_tags: Any) -> None:
    """M9: Failed RBT with None or empty tags keeps the baseline report output byte-identical."""
    result = ReviewData(passed=False, report={"text": "Plain failure"})
    rbt = RBT(check="Plain check", reviewer=_StubReviewer(result), tags=empty_tags)

    with pytest.raises(AssertionError) as err:
        rbt.run()

    message = str(err.value)
    assert message == "\n--- Report ---\n- text: Plain failure"
    assert "Tags:" not in message


def test_m9_pytest_reporter_tags_line_does_not_collide_with_report_tags_key() -> None:
    """M9: A 'tags' key inside result.report stays intact alongside the dedicated Tags: header line."""
    tagged_result = ReviewData(passed=False, report={"tags": "from-report", "text": "Failure"})
    rbt_tagged = RBT(
        check="Collision check",
        reviewer=_StubReviewer(tagged_result),
        tags=cast(Any, {"origin": "core"}),
    )
    with pytest.raises(AssertionError) as tagged_err:
        rbt_tagged.run()
    assert str(tagged_err.value) == (
        "\n--- Report ---\n"
        "Tags: origin=core\n"
        "- tags: from-report\n"
        "- text: Failure"
    )

    untagged_result = ReviewData(passed=False, report={"tags": "from-report"})
    rbt_untagged = RBT(check="Collision check", reviewer=_StubReviewer(untagged_result))
    with pytest.raises(AssertionError) as untagged_err:
        rbt_untagged.run()
    assert str(untagged_err.value) == "\n--- Report ---\n- tags: from-report"


@pytest.mark.parametrize(
    "tags_literal, expected_tags_line",
    [
        ("{'origin': 'core', 'kind': 'review'}", "Tags: origin=core, kind=review"),
        ("['smoke', 'opt']", "Tags: smoke, opt"),
    ],
    ids=["dict-under-O", "list-under-O"],
)
def test_m9_pytest_reporter_renders_rbt_tags_under_python_optimize(
    tags_literal: str,
    expected_tags_line: str,
) -> None:
    """M9: Under python -O, failed tagged RBT still raises AssertionError with the rendered Tags: line."""
    script = (
        f"import sys\nsys.path.insert(0, {SRC_PATH!r})\n"
        "if __debug__:\n    raise RuntimeError('Optimization mode not active')\n"
        "from qb_cubie.core.rbt import HeadlessReviewer, RBT\n"
        f"RBT(check='Quality check', target='SampleTarget', "
        f"reviewer=HeadlessReviewer(answer=False), tags={tags_literal}).run()\n"
    )
    proc = subprocess.run(
        [sys.executable, "-O", "-c", script],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=False,
    )
    assert proc.returncode != 0
    assert "AssertionError" in proc.stderr
    assert "--- Report ---" in proc.stderr
    assert expected_tags_line in proc.stderr


# ========== M10: RUN-3 SCOPE BOUNDARY (RBT.run() RETURNS NONE) ========================================================


@pytest.mark.parametrize(
    "raw_tags, use_recording_reporter",
    [
        ({"origin": "core"}, True),
        (["smoke"], False),
        (None, True),
    ],
    ids=["dict-with-reporter", "list-silent", "none-with-reporter"],
)
def test_m10_rbt_run_returns_none_scope_boundary(
    raw_tags: Any,
    use_recording_reporter: bool,
) -> None:
    """M10: RUN-3 scope guard — RBT.run() continues to return None regardless of tags or reporter."""
    reporter: Any = _RecordingReporter() if use_recording_reporter else None
    rbt = RBT(
        check="Boundary check",
        reviewer=_StubReviewer(ReviewData(passed=True)),
        tags=raw_tags,
        reporter=reporter,
    )
    run_fn: Callable[[], Any] = rbt.run
    assert run_fn() is None
