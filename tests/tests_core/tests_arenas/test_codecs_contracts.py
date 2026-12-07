"""RED contracts for IPC codec diagnostics and CloudpickleCodec API cleanup (RUN-6, M-R6-8..M-R6-9)."""

from __future__ import annotations

import inspect
import pickle
from pathlib import Path
from typing import Any

import pytest

from qb_cubie import (
    EBT,
    CloudpickleCodec,
    ExceptionExpectation,
    MSGspecCodec,
    WorldState,
)

pytestmark = pytest.mark.arena

EXPECTED_CODEC_HINT = "`PyVenv(codec=qb_cubie.CloudpickleCodec())`"
BROKEN_CODEC_HINT = "`PyVenv(codec=qb_cubie.CloudpickleCodec()`"


def _build_cloudpickle_codec(*args: Any, **kwargs: Any) -> Any:
    """Instantiate CloudpickleCodec dynamically so static mypy stays green across RED and GREEN."""
    codec_cls: Any = CloudpickleCodec
    return codec_cls(*args, **kwargs)


def _sample_target(value: Any) -> Any:
    return value


def test_msgspec_serialization_error_returns_single_well_formed_message() -> None:
    """Mutant M-R6-8: MSGspecCodec._serialization_error should return a 1-arg TypeError with balanced snippet."""
    original = TypeError("Encoding objects of type object is unsupported")
    err = MSGspecCodec._serialization_error(original)

    assert isinstance(err, TypeError)
    assert len(err.args) == 1
    assert isinstance(err.args[0], str)

    rendered = str(err)
    assert rendered == err.args[0]
    assert not rendered.startswith("('")
    assert "Encoding objects of type object is unsupported" in rendered
    assert EXPECTED_CODEC_HINT in rendered
    assert BROKEN_CODEC_HINT not in rendered
    assert "cant " not in rendered
    assert "yet.)" not in rendered


def test_msgspec_dump_unserializable_payload_raises_single_arg_type_error(tmp_path: Path) -> None:
    """Mutant M-R6-8: MSGspecCodec.dump should wrap unserializable payloads into a 1-arg TypeError."""
    out_file = tmp_path / "payload.msgpack"

    with pytest.raises(TypeError) as exc_info:
        MSGspecCodec.dump((_sample_target, (object(),), {}, []), str(out_file))

    err = exc_info.value
    assert len(err.args) == 1
    assert isinstance(err.args[0], str)
    rendered = str(err)
    assert rendered == err.args[0]
    assert not rendered.startswith("('")
    assert "IPC Serialization Error:" in rendered
    assert EXPECTED_CODEC_HINT in rendered
    assert BROKEN_CODEC_HINT not in rendered
    assert err.__cause__ is None
    assert err.__suppress_context__ is True


def test_cloudpickle_codec_exposes_zero_arg_signature_without_dead_isolation_hook() -> None:
    """Mutant M-R6-9: CloudpickleCodec should omit the no-op isolation parameter and placeholder hook."""
    codec = CloudpickleCodec()
    params = inspect.signature(CloudpickleCodec).parameters

    assert "isolation" not in params
    assert len(params) == 0
    assert not hasattr(codec, "isolation")
    assert not hasattr(CloudpickleCodec, "_apply_dependency_isolation")


@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((), {"isolation": 1}),
        ((), {"isolation": 0}),
        ((1,), {}),
        ((0,), {}),
    ],
    ids=["kwarg-isolation-1", "kwarg-isolation-0", "positional-1", "positional-0"],
)
def test_cloudpickle_codec_rejects_removed_isolation_arguments(
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> None:
    """Mutant M-R6-9: passing removed isolation positional or keyword arguments should fail fast with TypeError."""
    result = EBT(
        target=_build_cloudpickle_codec,
        pre=WorldState(args=args, kwargs=kwargs),
        post=WorldState(raises=ExceptionExpectation(TypeError)),
        reporter=None,
    ).run()
    assert result is not None
    assert result.evaluation is True


def test_calibration_cloudpickle_codec_dump_load_and_pickle_roundtrip(tmp_path: Path) -> None:
    """Calibration: parameterless CloudpickleCodec should preserve dump/load and multiprocessing picklability."""
    codec = CloudpickleCodec()
    rehydrated = pickle.loads(pickle.dumps(codec))
    assert isinstance(rehydrated, CloudpickleCodec)

    out_file = tmp_path / "payload.cpkl"
    rehydrated.dump((_sample_target, (-7,), {}, ["some_pkg"]), str(out_file))
    loaded = CloudpickleCodec.load(str(out_file))

    assert callable(loaded["target"])
    assert loaded["target"](-7) == -7
    assert loaded["args"] == (-7,)
    assert loaded["kwargs"] == {}
    assert loaded["decontams"] == ["some_pkg"]
    assert loaded["capture_exception"] is False
