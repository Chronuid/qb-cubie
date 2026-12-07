"""Prüfung der expliziten Quantoren-Deklaration ('all' / 'exists') in EBT.

Die gewünschten Verträge stehen im Sinne von Cubie-TGD bewusst ohne xfail-Marker.
"""

from __future__ import annotations

import json
from functools import partial
from pathlib import Path
from typing import Any

import pytest

from qb_cubie import EBT, WorldState
from qb_cubie.core.protocols import (
    EvaluationTrace,
    ExceptionExpectation,
    evaluate_step_logic,
)
from qb_cubie.core.reporter import JsonReporter

# ========== DUMMY TARGETS =========================================================================


def target_normalize(raw: str) -> str:
    """Beispiel-Funktion für String-Normalisierung."""
    return raw.strip().lower()


def target_flaky_route(route: str) -> str:
    """Simuliert erfolgreiche und fehlschlagende Routen."""
    return "ok" if route == "/health" else "error"


def target_identity(value: Any) -> Any:
    """Gibt den übergebenen Wert unverändert zurück."""
    return value


def target_raise_value_error(message: str) -> None:
    """Wirft einen ValueError mit gegebener Meldung."""
    raise ValueError(message)


def record_call(marker: Path, value: Any = 42) -> Any:
    """Protokolliert einen Target-Aufruf auf der Platte für Guard-Prüfungen."""
    with marker.open("a", encoding="utf-8") as stream:
        stream.write("executed")
    return value


def _is_cubie_prefix(value: Any) -> bool:
    return isinstance(value, str) and value.startswith("cu")


def _is_cubie(value: Any) -> bool:
    return value == "cubie"


def _has_len_five(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 5


def _starts_with_om(value: Any) -> bool:
    return isinstance(value, str) and value.startswith("om")


def _gt_minus_ten(value: Any) -> bool:
    return isinstance(value, int) and value > -10


@pytest.fixture(name="execution_mode", params=[False, True], ids=["singleprocess", "multiprocess"])
def _execution_mode_fixture(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> bool:
    """Führt Verträge sowohl im Einzelprozess als auch im Worker-Pool aus."""
    monkeypatch.setattr("qb_cubie.core.multiprocessors.os.cpu_count", lambda: 2)
    return bool(request.param)


# ========== GRUPPE A: BASELINE-PARITÄT ============================================================


def test_quantor_explicit_matches_implicit_default(execution_mode: bool) -> None:
    """Explizite Standard-Quantoren sollten identische Ergebnisse und Traces wie implizite liefern."""
    ws1, ws2 = WorldState(args=("  TEXT ",)), WorldState(args=("TeXt",))
    ws_out = WorldState(returns="text")
    pre_cfg: Any = {"quantor": "all", "states": [ws1, ws2]}
    post_cfg: Any = {"quantor": "exists", "states": ws_out}
    implicit = EBT(
        target=target_normalize,
        pre=[ws1, ws2],
        post=ws_out,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    explicit = EBT(
        target=target_normalize,
        pre=pre_cfg,
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert implicit is not None and explicit is not None
    assert implicit.evaluation is True and explicit.evaluation is True
    assert explicit.pre_quantor == "all"
    assert explicit.post_quantor == "exists"
    assert len(explicit.traces or []) == len(implicit.traces or []) == 2
    assert [t.evaluation for t in explicit.traces or []] == [True, True]


def test_quantor_single_worldstate_in_dict_wrapper(execution_mode: bool) -> None:
    """Ein einzelner WorldState unter 'states' sollte für pre und post normalisiert werden."""
    pre_cfg: Any = {"quantor": "all", "states": WorldState(args=("  Cubie ",))}
    post_cfg: Any = {"quantor": "exists", "states": WorldState(returns="cubie")}
    trace = EBT(
        target=target_normalize,
        pre=pre_cfg,
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is True
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "exists"
    assert len(trace.traces or []) == 1


# ========== GRUPPE B: PRE-QUANTOR ('all' VS. 'exists') ============================================


def test_pre_quantor_all_aborts_on_first_failure() -> None:
    """pre='all' sollte scheitern und den ersten fehlgeschlagenen Schritt melden."""
    pre_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(args=("/health",)),
            WorldState(args=("/broken",)),
            WorldState(args=("/health",)),
        ],
    }
    post_ws = WorldState(returns="ok")
    case = EBT(target=target_flaky_route, pre=pre_cfg, post=post_ws)
    with pytest.raises(AssertionError) as error:
        case.run()
    trace = case.run_trace
    assert trace is not None
    assert trace.evaluation is False
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "exists"
    assert len(trace.traces or []) == 3
    failed = [item.step_id for item in (trace.traces or []) if not item.evaluation]
    assert failed == [f"{trace.run_id}_1"]
    assert f"for step '{trace.run_id}_1':" in str(error.value)
    neg_trace = EBT(
        target=target_flaky_route,
        pre=pre_cfg,
        post=post_ws,
        expect=False,
        reporter=None,
    ).run()
    assert neg_trace is not None and neg_trace.evaluation is True


def test_pre_quantor_all_reports_first_of_multiple_failures() -> None:
    """Bei mehreren Fehlschlägen unter pre='all' sollte PytestReporter den ersten Schritt melden."""
    pre_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(args=("/health",)),
            WorldState(args=("/broken-1",)),
            WorldState(args=("/broken-2",)),
        ],
    }
    case = EBT(
        target=target_flaky_route,
        pre=pre_cfg,
        post=WorldState(returns="ok"),
    )
    with pytest.raises(AssertionError) as error:
        case.run()
    trace = case.run_trace
    assert trace is not None
    assert [item.evaluation for item in (trace.traces or [])] == [True, False, False]
    assert f"for step '{trace.run_id}_1':" in str(error.value)
    assert f"for step '{trace.run_id}_2':" not in str(error.value)


def test_pre_quantor_exists_succeeds_if_one_input_matches(execution_mode: bool) -> None:
    """pre='exists' sollte bestehen, sobald mindestens ein Eingang die Nachbedingung erfüllt."""
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [
            WorldState(args=("/down-1",)),
            WorldState(args=("/health",)),
            WorldState(args=("/down-2",)),
        ],
    }
    trace = EBT(
        target=target_flaky_route,
        pre=pre_cfg,
        post=WorldState(returns="ok"),
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is True
    assert trace.pre_quantor == "exists"
    assert trace.post_quantor == "exists"
    assert [item.evaluation for item in (trace.traces or [])] == [False, True, False]


@pytest.mark.parametrize("expect, expected_eval", [(True, False), (False, True)])
def test_pre_quantor_exists_fails_when_all_inputs_fail(
    execution_mode: bool,
    expect: bool,
    expected_eval: bool,
) -> None:
    """pre='exists' sollte scheitern, wenn kein einziger Eingang post erfüllt."""
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(args=("/down-1",)), WorldState(args=("/down-2",))],
    }
    trace = EBT(
        target=target_flaky_route,
        pre=pre_cfg,
        post=WorldState(returns="ok"),
        expect=expect,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is expected_eval
    assert trace.pre_quantor == "exists"
    assert trace.post_quantor == "exists"
    assert [item.evaluation for item in (trace.traces or [])] == [False, False]


# ========== GRUPPE C: POST-QUANTOR ('exists' VS. 'all') ===========================================


def test_post_quantor_exists_passes_on_partial_match(execution_mode: bool) -> None:
    """post='exists' sollte bei einem Treffer bestehen und alle Zielmuster protokollieren."""
    post_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(returns=99), WorldState(returns=10), WorldState(returns=0)],
    }
    trace = EBT(
        target=target_identity,
        pre=WorldState(args=(10,)),
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is True
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "exists"
    assert len(trace.traces or []) == 3
    assert [item.evaluation for item in (trace.traces or [])] == [False, True, False]


def test_post_quantor_all_requires_every_post_predicate(execution_mode: bool) -> None:
    """post='all' sollte alle Ziel-Prädikate gleichzeitig einfordern."""
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(returns=str),
            WorldState(returns=lambda val: val == "cubie"),
            WorldState(returns=lambda val: len(val) == 5),
        ],
    }
    trace = EBT(
        target=target_normalize,
        pre=WorldState(args=("  Cubie  ",)),
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is True
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "all"
    assert [item.evaluation for item in (trace.traces or [])] == [True, True, True]


@pytest.mark.parametrize("fail_index", [0, 1, 2], ids=["first", "middle", "last"])
@pytest.mark.parametrize("expect, expected_eval", [(True, False), (False, True)])
def test_post_quantor_all_fails_if_single_predicate_violated(
    fail_index: int,
    expect: bool,
    expected_eval: bool,
) -> None:
    """post='all' sollte unabhängig von der Position scheitern, sobald ein Prädikat verletzt wird."""
    states = [
        WorldState(returns=str),
        WorldState(returns=lambda val: val == "cubie"),
        WorldState(returns=lambda val: len(val) == 5),
    ]
    failing_predicates: list[Any] = [
        int,
        lambda val: val == "other",
        lambda val: len(val) == 99,
    ]
    states[fail_index] = WorldState(returns=failing_predicates[fail_index])
    post_cfg: Any = {"quantor": "all", "states": states}
    trace = EBT(
        target=target_normalize,
        pre=WorldState(args=("  Cubie  ",)),
        post=post_cfg,
        expect=expect,
        reporter=None,
    ).run()
    assert trace is not None
    assert trace.evaluation is expected_eval
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "all"
    expected_matches = [idx != fail_index for idx in range(3)]
    assert [item.evaluation for item in (trace.traces or [])] == expected_matches


# ========== GRUPPE D: KREUZ-KOMBINATIONEN, REPORTER & MULTIPROCESSING =============================


def test_inverted_quantors_pre_exists_post_all(execution_mode: bool) -> None:
    """pre='exists' x post='all' sollte bestehen, wenn ein Eingang alle Prädikate erfüllt."""
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(args=("  no ",)), WorldState(args=("  Cubie  ",))],
    }
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(returns=_is_cubie_prefix),
            WorldState(returns=_is_cubie),
            WorldState(returns=_has_len_five),
        ],
    }
    trace = EBT(
        target=target_normalize,
        pre=pre_cfg,
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is True
    assert trace.pre_quantor == "exists"
    assert trace.post_quantor == "all"
    assert [item.evaluation for item in (trace.traces or [])] == [
        False, False, False, True, True, True,
    ]


@pytest.mark.parametrize("expect, expected_eval", [(True, False), (False, True)])
def test_inverted_quantors_pre_exists_post_all_rejects_split_satisfaction(
    execution_mode: bool,
    expect: bool,
    expected_eval: bool,
) -> None:
    """pre='exists' x post='all' sollte bei verteilter Erfüllung ohne Volltreffer scheitern."""
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(args=("  alpha ",)), WorldState(args=("  omega_long  ",))],
    }
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(returns=_has_len_five),
            WorldState(returns=_starts_with_om),
        ],
    }
    trace = EBT(
        target=target_normalize,
        pre=pre_cfg,
        post=post_cfg,
        expect=expect,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is expected_eval
    assert trace.pre_quantor == "exists"
    assert trace.post_quantor == "all"
    assert [item.evaluation for item in (trace.traces or [])] == [True, False, False, True]


@pytest.mark.parametrize(
    "value, expect, expected_eval",
    [
        (42, True, True),
        (-20, True, False),
        (-1, True, False),
        (-2, True, False),
        (-1, False, True),
        (-20, False, True),
    ],
    ids=[
        "valid-positive",
        "fails-second-positive-predicate",
        "violates-first-negative-filter",
        "violates-second-negative-filter",
        "negative-filter-expect-false",
        "positive-predicate-expect-false",
    ],
)
def test_post_quantor_all_with_negative_worldstate_expect_false(
    execution_mode: bool,
    value: int,
    expect: bool,
    expected_eval: bool,
) -> None:
    """post='all' sollte alle positiven Prädikate einfordern und an jedem expect=False-Treffer scheitern."""
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(returns=int),
            WorldState(returns=_gt_minus_ten),
            WorldState(returns=-1, expect=False),
            WorldState(returns=-2, expect=False),
        ],
    }
    trace = EBT(
        target=target_identity,
        pre=WorldState(args=(value,)),
        post=post_cfg,
        expect=expect,
        reporter=None,
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    assert trace.evaluation is expected_eval
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "all"


@pytest.mark.parametrize("expect, expected_eval", [(True, False), (False, True)])
def test_double_negation_guard_with_exception_contract(
    expect: bool,
    expected_eval: bool,
) -> None:
    """post='all' sollte auch mehrere Ausnahmeverträge konjunktiv prüfen und auf Index 0 reagieren."""
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(raises=ExceptionExpectation(ValueError, match=r"^expected")),
            WorldState(raises=ExceptionExpectation(ValueError)),
        ],
    }
    trace = EBT(
        target=target_raise_value_error,
        pre=WorldState(args=("unexpected error",)),
        post=post_cfg,
        expect=expect,
        reporter=None,
    ).run()
    assert trace is not None
    assert trace.evaluation is expected_eval
    assert trace.pre_quantor == "all"
    assert trace.post_quantor == "all"
    assert [item.evaluation for item in (trace.traces or [])] == [False, True]


def test_pytest_reporter_reports_when_pre_exists_all_fail() -> None:
    """PytestReporter sollte einen AssertionError melden, wenn alle pre='exists'-Läufe scheitern."""
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(args=("/down-1",)), WorldState(args=("/down-2",))],
    }
    case = EBT(
        target=target_flaky_route,
        pre=pre_cfg,
        post=WorldState(returns="ok"),
    )
    with pytest.raises(AssertionError) as error:
        case.run()
    assert case.run_trace is not None
    assert case.run_trace.evaluation is False
    message = str(error.value)
    assert "EBT-Assert failed" in message
    assert "Target: target_flaky_route" in message
    assert "[Q-State 0] Validation: Mismatch" in message


def test_pytest_reporter_selects_step_failing_post_all() -> None:
    """PytestReporter sollte bei post='all' den Schritt mit partiellem Mismatch auswählen."""
    post_cfg: Any = {
        "quantor": "all",
        "states": [
            WorldState(returns=str),
            WorldState(returns=lambda val: val == "cubie"),
        ],
    }
    case = EBT(
        target=target_normalize,
        pre=[WorldState(args=("  Cubie  ",)), WorldState(args=("  other ",))],
        post=post_cfg,
    )
    with pytest.raises(AssertionError) as error:
        case.run()
    trace = case.run_trace
    assert trace is not None
    assert trace.evaluation is False
    message = str(error.value)
    assert f"for step '{trace.run_id}_1':" in message
    assert "[Q-State 0] Validation: Matched" in message
    assert "[Q-State 1] Validation: Mismatch" in message


def test_json_reporter_persists_explicit_quantors(tmp_path: Path, execution_mode: bool) -> None:
    """JsonReporter sollte explizite pre_quantor- und post_quantor-Felder im JSON-Dokument persistieren."""
    report_path = tmp_path / "quantor_report.json"
    pre_cfg: Any = {
        "quantor": "exists",
        "states": [WorldState(args=("  no ",)), WorldState(args=("  Cubie  ",))],
    }
    post_cfg: Any = {
        "quantor": "all",
        "states": [WorldState(returns=_is_cubie_prefix), WorldState(returns=_has_len_five)],
    }
    trace = EBT(
        target=target_normalize,
        pre=pre_cfg,
        post=post_cfg,
        reporter=JsonReporter(report_path),
        multiprocessing=execution_mode,
    ).run()
    assert trace is not None
    document = json.loads(report_path.read_text(encoding="utf-8"))
    assert document["run_id"] == trace.run_id
    assert document["evaluation"] is True
    assert document["pre_quantor"] == "exists"
    assert document["post_quantor"] == "all"
    assert len(document["traces"]) == 4


# ========== GRUPPE E: STATE-GUARDS, FEHLERBEHANDLUNG & REVALIDIERUNG ==============================


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize(
    "bad_quantor",
    ["any", "none", "", "ALL", " exists ", "Exists"],
    ids=["any", "none", "empty", "upper-all", "padded-exists", "title-exists"],
)
def test_guard_rejects_unknown_quantor_value(
    tmp_path: Path,
    field: str,
    bad_quantor: str,
) -> None:
    """STATE-GUARD sollte unbekannte Quantor-Strings inkl. Case-/Whitespace-Varianten abweisen."""
    marker = tmp_path / "called"
    bad_cfg = {"quantor": bad_quantor, "states": [WorldState()]}
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises((ValueError, TypeError)) as error:
        EBT(target=partial(record_call, marker), pre=pre_val, post=post_val, reporter=None).run()
    assert "all" in str(error.value) and "exists" in str(error.value)
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize(
    "bad_cfg, expected_tokens",
    [
        ({}, ("quantor", "states")),
        ({"quantor": "all"}, ("states",)),
        ({"quantor": "exists"}, ("states",)),
        ({"states": [WorldState()]}, ("quantor",)),
        ({"quantor": "all", "states": [WorldState()], "extra": 1}, ("extra",)),
    ],
    ids=[
        "empty-dict",
        "missing-states-all",
        "missing-states-exists",
        "missing-quantor",
        "extra-key",
    ],
)
def test_guard_rejects_malformed_wrapper_keys(
    tmp_path: Path,
    field: str,
    bad_cfg: dict[str, Any],
    expected_tokens: tuple[str, ...],
) -> None:
    """STATE-GUARD sollte bei fehlenden Pflichtschlüsseln oder Zusatzschlüsseln vor Ausführung greifen."""
    marker = tmp_path / "called"
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises((ValueError, TypeError)) as error:
        EBT(target=partial(record_call, marker), pre=pre_val, post=post_val, reporter=None).run()
    msg = str(error.value)
    assert any(token in msg for token in expected_tokens)
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize("quantor_val", ["all", "exists"])
def test_guard_rejects_empty_states_collection(
    tmp_path: Path,
    execution_mode: bool,
    field: str,
    quantor_val: str,
) -> None:
    """STATE-GUARD sollte Vacuous Pass bei leerer 'states'-Menge via ValueError verhindern."""
    marker = tmp_path / "called"
    bad_cfg: dict[str, Any] = {"quantor": quantor_val, "states": []}
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises(ValueError, match="states"):
        EBT(
            target=partial(record_call, marker),
            pre=pre_val,
            post=post_val,
            reporter=None,
            multiprocessing=execution_mode,
        ).run()
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize(
    "bad_quantor", [None, True, False, 1], ids=["none", "true", "false", "int"],
)
def test_guard_rejects_non_string_quantor_type(
    tmp_path: Path,
    field: str,
    bad_quantor: Any,
) -> None:
    """STATE-GUARD sollte Nicht-Strings wie None, bool oder int als TypeError abweisen."""
    marker = tmp_path / "called"
    bad_cfg = {"quantor": bad_quantor, "states": [WorldState()]}
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises(TypeError, match="quantor"):
        EBT(target=partial(record_call, marker), pre=pre_val, post=post_val, reporter=None).run()
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize(
    "bad_states",
    [None, 42, "state", (WorldState(),), [None], [WorldState(), "bad"]],
    ids=["none", "int", "str", "tuple", "list-of-none", "mixed-list"],
)
def test_guard_rejects_invalid_states_in_wrapper(
    tmp_path: Path,
    field: str,
    bad_states: Any,
) -> None:
    """STATE-GUARD sollte ungültige Container oder Elemente unter 'states' als TypeError abweisen."""
    marker = tmp_path / "called"
    bad_cfg = {"quantor": "all", "states": bad_states}
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises(TypeError) as error:
        EBT(target=partial(record_call, marker), pre=pre_val, post=post_val, reporter=None).run()
    msg = str(error.value)
    assert "states" in msg
    assert "WorldState" in msg
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
def test_default_reporter_rejects_invalid_quantor_wrapper(tmp_path: Path, field: str) -> None:
    """Auch mit aktivem Standard-PytestReporter sollten STATE-GUARDs vor der Ausführung greifen."""
    marker = tmp_path / "called"
    bad_cfg: dict[str, Any] = {"quantor": "all", "states": []}
    pre_val: Any = bad_cfg if field == "pre" else WorldState()
    post_val: Any = bad_cfg if field == "post" else WorldState()
    with pytest.raises(ValueError, match="states"):
        EBT(target=partial(record_call, marker), pre=pre_val, post=post_val).run()
    assert not marker.exists()


@pytest.mark.parametrize("field", ["pre", "post"])
@pytest.mark.parametrize(
    "invalid_cfg, error_type",
    [
        ({"quantor": "all", "states": []}, ValueError),
        ({"quantor": "invalid", "states": [WorldState()]}, (ValueError, TypeError)),
        ({"quantor": True, "states": [WorldState()]}, TypeError),
    ],
    ids=["empty-states", "unknown-quantor", "bool-quantor"],
)
def test_changed_quantor_wrapper_is_revalidated(
    tmp_path: Path,
    execution_mode: bool,
    field: str,
    invalid_cfg: dict[str, Any],
    error_type: type[Exception] | tuple[type[Exception], ...],
) -> None:
    """Mutationen an case.pre oder case.post zwischen Läufen sollten vorab revalidiert werden."""
    marker = tmp_path / "called"
    pre_cfg: Any = {"quantor": "all", "states": [WorldState()]}
    post_cfg: Any = {"quantor": "exists", "states": [WorldState(returns=42)]}
    case = EBT(
        target=partial(record_call, marker),
        pre=pre_cfg,
        post=post_cfg,
        reporter=None,
        multiprocessing=execution_mode,
    )
    previous = case.run()
    assert previous is not None and previous.evaluation is True
    marker.unlink()
    setattr(case, field, invalid_cfg)
    with pytest.raises(error_type):
        case.run()
    assert not marker.exists()
    assert case.run_trace is None
    assert previous.evaluation is True


@pytest.mark.parametrize("ebt_expect", [True, False], ids=["ebt-expect-true", "ebt-expect-false"])
@pytest.mark.parametrize(
    "invalid_post",
    [
        WorldState(returns=99, expect=False),
        [WorldState(returns=int), WorldState(returns=99, expect=False)],
        {"quantor": "exists", "states": WorldState(returns=99, expect=False)},
        {
            "quantor": "exists",
            "states": [WorldState(returns=int), WorldState(returns=99, expect=False)],
        },
    ],
    ids=[
        "implicit-exists-single-negative",
        "implicit-exists-mixed-list",
        "explicit-exists-single-negative",
        "explicit-exists-mixed-list",
    ],
)
def test_guard_rejects_negative_worldstate_under_post_exists(
    tmp_path: Path,
    execution_mode: bool,
    ebt_expect: bool,
    invalid_post: Any,
) -> None:
    """STATE-GUARD sollte WorldState(expect=False) unter post='exists' (implizit, explizit & nach Mutation) abweisen."""
    marker = tmp_path / "called"
    with pytest.raises(ValueError, match="STATE-GUARD"):
        EBT(
            target=partial(record_call, marker),
            pre=WorldState(args=(42,)),
            post=invalid_post,
            expect=ebt_expect,
            reporter=None,
            multiprocessing=execution_mode,
        ).run()
    assert not marker.exists()

    # In-Place-Mutation von post[0].expect = False vor einem Zweitlauf sollte ebenfalls abgewiesen werden.
    mutable_state = WorldState(returns=42, expect=True)
    case = EBT(
        target=partial(record_call, marker),
        pre=WorldState(args=(42,)),
        post=[mutable_state],
        expect=ebt_expect,
        reporter=None,
        multiprocessing=execution_mode,
    )
    first_trace = case.run()
    assert first_trace is not None
    marker.unlink()
    mutable_state.expect = False
    with pytest.raises(ValueError, match="STATE-GUARD"):
        case.run()
    assert not marker.exists()


@pytest.mark.parametrize(
    "invalid_pre",
    [
        WorldState(args=(42,), expect=False),
        [WorldState(args=(42,)), WorldState(args=(7,), expect=False)],
        {"quantor": "all", "states": [WorldState(args=(42,), expect=False)]},
        {"quantor": "exists", "states": [WorldState(args=(42,), expect=False)]},
    ],
    ids=[
        "single-pre-expect-false",
        "list-pre-expect-false",
        "wrapper-all-pre-expect-false",
        "wrapper-exists-pre-expect-false",
    ],
)
def test_guard_rejects_negative_worldstate_in_pre(
    tmp_path: Path,
    execution_mode: bool,
    invalid_pre: Any,
) -> None:
    """STATE-GUARD sollte WorldState(expect=False) in pre in allen Strukturformen und nach Mutation abweisen."""
    marker = tmp_path / "called"
    with pytest.raises(ValueError, match="STATE-GUARD"):
        EBT(
            target=partial(record_call, marker),
            pre=invalid_pre,
            post=WorldState(returns=42),
            reporter=None,
            multiprocessing=execution_mode,
        ).run()
    assert not marker.exists()

    mutable_pre = WorldState(args=(42,), expect=True)
    case = EBT(
        target=partial(record_call, marker),
        pre=[mutable_pre],
        post=WorldState(returns=42),
        reporter=None,
        multiprocessing=execution_mode,
    )
    first_trace = case.run()
    assert first_trace is not None and first_trace.evaluation is True
    marker.unlink()
    mutable_pre.expect = False
    with pytest.raises(ValueError, match="STATE-GUARD"):
        case.run()
    assert not marker.exists()


@pytest.mark.parametrize(
    "bad_expect",
    [None, 1, 0, "true", []],
    ids=["none", "int-one", "int-zero", "str-true", "empty-list"],
)
def test_guard_rejects_non_bool_expect_on_worldstate_and_ebt(
    tmp_path: Path,
    bad_expect: Any,
) -> None:
    """STATE-GUARD sollte striktes bool für WorldState.expect und EBT.expect einfordern (auch gegen int 1/0 und Mutation)."""
    marker = tmp_path / "called"

    with pytest.raises(TypeError, match="STATE-GUARD"):
        bad_ws = WorldState(returns=42, expect=bad_expect)
        EBT(
            target=partial(record_call, marker),
            pre=WorldState(args=(42,)),
            post={"quantor": "all", "states": [bad_ws]},
            reporter=None,
        ).run()
    assert not marker.exists()

    with pytest.raises(TypeError, match="STATE-GUARD"):
        EBT(
            target=partial(record_call, marker),
            pre=WorldState(args=(42,)),
            post=WorldState(returns=42),
            expect=bad_expect,
            reporter=None,
        ).run()
    assert not marker.exists()

    ws = WorldState(returns=42, expect=True)
    case = EBT(
        target=partial(record_call, marker),
        pre=WorldState(args=(42,)),
        post={"quantor": "all", "states": [ws]},
        reporter=None,
    )
    first_trace = case.run()
    assert first_trace is not None and first_trace.evaluation is True
    marker.unlink()

    ws.expect = bad_expect
    with pytest.raises(TypeError, match="STATE-GUARD"):
        case.run()
    assert not marker.exists()

    ws.expect = True
    case.expect = bad_expect
    with pytest.raises(TypeError, match="STATE-GUARD"):
        case.run()
    assert not marker.exists()


def test_evaluate_step_logic_enforces_pure_quantor_invariants() -> None:
    """evaluate_step_logic sollte Quantoren rein ohne Q+/Q--Split oder Vacuous-True unter 'exists' auswerten."""
    assert evaluate_step_logic([], "exists") is False
    assert evaluate_step_logic([], "all") is True

    pos_hit = EvaluationTrace(
        step_id="run_0",
        target="target_identity",
        pre=WorldState(args=(99,)),
        post=WorldState(returns=int, expect=True),
        outcome=WorldState(returns=99),
        evaluation=True,
    )
    neg_hit = EvaluationTrace(
        step_id="run_0",
        target="target_identity",
        pre=WorldState(args=(99,)),
        post=WorldState(returns=99, expect=False),
        outcome=WorldState(returns=99),
        evaluation=True,
    )
    neg_miss = EvaluationTrace(
        step_id="run_0",
        target="target_identity",
        pre=WorldState(args=(42,)),
        post=WorldState(returns=99, expect=False),
        outcome=WorldState(returns=42),
        evaluation=False,
    )

    assert evaluate_step_logic([pos_hit, neg_hit], "all") is False
    assert evaluate_step_logic([pos_hit, neg_miss], "all") is True

    with pytest.raises(ValueError, match="STATE-GUARD"):
        evaluate_step_logic([pos_hit, neg_hit], "exists")


def test_sticky_quantor_resets_on_reassignment_and_persists_on_rerun(
    execution_mode: bool,
) -> None:
    """Explizite Quantoren sollten Zweitläufe ohne Neuzuweisung überleben, bei Neuzuweisung aber auf den Standard zurückspringen."""
    # --- Teil 1: post-Lebenszyklus ('all' -> Rerun bleibt 'all' -> In-Place bleibt 'all' -> Reassign wird 'exists') ---
    post_case: Any = EBT(
        target=target_identity,
        pre=WorldState(args=(1,)),
        post={
            "quantor": "all",
            "states": [WorldState(returns=int), WorldState(returns=1)],
        },
        reporter=None,
        multiprocessing=execution_mode,
    )
    run1 = post_case.run()
    assert run1.evaluation is True and run1.post_quantor == "all"

    # Zweitlauf OHNE Neuzuweisung von post: post_quantor sollte 'all' bleiben.
    post_case.pre = WorldState(args=(2,))
    run2 = post_case.run()
    assert run2.evaluation is False and run2.post_quantor == "all"

    # In-Place-Listenmutation auf post: post_quantor sollte 'all' bleiben.
    post_case.post.append(WorldState(returns=lambda v: v > 0))
    run3 = post_case.run()
    assert run3.evaluation is False and run3.post_quantor == "all"

    # Attribut-Neuzuweisung einer einfachen Liste ohne Dict-Wrapper: post_quantor sollte auf 'exists' zurückspringen.
    post_case.post = [WorldState(returns=1), WorldState(returns=2)]
    run4 = post_case.run()
    assert run4.post_quantor == "exists"
    assert run4.evaluation is True

    # Attribut-Neuzuweisung eines einzelnen WorldState bzw. None setzt post_quantor ebenfalls auf 'exists'
    post_case.post = {"quantor": "all", "states": [WorldState(returns=2)]}
    assert post_case.run().post_quantor == "all"
    post_case.post = WorldState(returns=2)
    assert post_case.run().post_quantor == "exists"
    post_case.post = {"quantor": "all", "states": [WorldState(returns=2)]}
    assert post_case.run().post_quantor == "all"
    post_case.post = None
    assert post_case.run().post_quantor == "exists"

    # --- Teil 2: pre-Lebenszyklus ('exists' -> Rerun bleibt 'exists' -> Reassign wird 'all') ---
    pre_case: Any = EBT(
        target=target_identity,
        pre={
            "quantor": "exists",
            "states": [WorldState(args=(1,)), WorldState(args=(2,))],
        },
        post=WorldState(returns=1),
        reporter=None,
        multiprocessing=execution_mode,
    )
    pre_run1 = pre_case.run()
    assert pre_run1.evaluation is True and pre_run1.pre_quantor == "exists"

    # Zweitlauf OHNE Neuzuweisung von pre: pre_quantor sollte 'exists' bleiben.
    pre_run2 = pre_case.run()
    assert pre_run2.evaluation is True and pre_run2.pre_quantor == "exists"

    # Attribut-Neuzuweisung einer einfachen Liste ohne Dict-Wrapper: pre_quantor sollte auf 'all' zurückspringen.
    pre_case.pre = [WorldState(args=(1,)), WorldState(args=(2,))]
    pre_run3 = pre_case.run()
    assert pre_run3.pre_quantor == "all"
    assert pre_run3.evaluation is False
