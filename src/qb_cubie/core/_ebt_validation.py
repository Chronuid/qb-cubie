"""Stateless validation and normalization helpers for EBT state contracts."""

from typing import Any

from .protocols import Quantor, WorldState


def parse_state_config(
    raw_value: Any, field: str, default_quantor: Quantor,
) -> tuple[list[WorldState], Quantor]:
    """Normalize and validate a WorldState, list, None, or quantor wrapper dict."""
    __tracebackhide__ = True
    if raw_value is None:
        states, quantor = [WorldState()], default_quantor
    elif isinstance(raw_value, WorldState):
        states, quantor = [raw_value], default_quantor
    elif isinstance(raw_value, dict):
        states, quantor = parse_quantor_wrapper(raw_value, field)
    else:
        validate_states(raw_value, field)
        states, quantor = raw_value, default_quantor
    validate_state_expects(states, field, quantor)
    return states, quantor


def validate_state_expects(states: list[WorldState], field: str, quantor: Quantor) -> None:
    """Enforce bool expect flags and reject expect=False in pre or under post='exists'."""
    __tracebackhide__ = True
    for index, state in enumerate(states):
        state.validate_expect()
        if not state.expect and (field == "pre" or quantor == "exists"):
            context = "in pre" if field == "pre" else "under post_quantor='exists'"
            raise ValueError(
                f"STATE-GUARD: {field}[{index}].expect=False is forbidden {context}; "
                "use WorldState(expect=True) or post={'quantor': 'all', 'states': [...]}."
            )


def parse_quantor_wrapper(wrapper: dict[str, Any], field: str) -> tuple[list[WorldState], Quantor]:
    """Validate a quantor wrapper dict and normalize its declared states."""
    __tracebackhide__ = True
    validate_wrapper_keys(wrapper, field)
    quantor = validate_quantor(wrapper["quantor"], field)
    states = wrapper["states"]
    if isinstance(states, WorldState):
        return [states], quantor
    validate_states(states, f"{field}['states']", allow_none=False)
    return states, quantor


def validate_wrapper_keys(wrapper: dict[str, Any], field: str) -> None:
    """Validate required and allowed keys on a quantor wrapper dictionary."""
    __tracebackhide__ = True
    if not wrapper:
        raise TypeError(
            f"STATE-GUARD: {field} dict must define 'quantor' and 'states', "
            "or pass a WorldState, a list of WorldStates or None."
        )
    extra = set(wrapper) - {"quantor", "states"}
    if extra:
        raise ValueError(
            f"STATE-GUARD: {field} wrapper has unexpected keys: {', '.join(sorted(map(str, extra)))}."
        )
    missing = [key for key in ("quantor", "states") if key not in wrapper]
    if missing:
        raise ValueError(f"STATE-GUARD: {field} wrapper is missing required key(s): {', '.join(missing)}.")


def validate_quantor(quantor: Any, field: str) -> Quantor:
    """Validate an explicit quantor string ('all' or 'exists')."""
    __tracebackhide__ = True
    if not isinstance(quantor, str):
        raise TypeError(
            f"STATE-GUARD: {field}['quantor'] must be a str ('all' or 'exists'); received {type(quantor).__name__}."
        )
    if quantor == "all":
        return "all"
    if quantor == "exists":
        return "exists"
    raise ValueError(f"STATE-GUARD: {field}['quantor'] must be 'all' or 'exists'; received {quantor!r}.")


def validate_states(states: Any, field: str, *, allow_none: bool = True) -> None:
    """Validate that a normalized state container is a nonempty list of WorldStates."""
    __tracebackhide__ = True
    if not isinstance(states, list):
        expected = (
            "a WorldState, a list of WorldStates or None" if allow_none
            else "a WorldState or a list of WorldStates"
        )
        raise TypeError(f"STATE-GUARD: {field} must be {expected}; received {type(states).__name__}.")
    if not states:
        raise ValueError(f"STATE-GUARD: {field} must not be an empty list.")
    for index, state in enumerate(states):
        if not isinstance(state, WorldState):
            raise TypeError(f"STATE-GUARD: {field}[{index}] must be a WorldState; received {type(state).__name__}.")


def normalize_args(args_raw: Any) -> tuple[Any, ...]:
    """Normalize arguments into a tuple and prevent accidental string unpacking."""
    __tracebackhide__ = True
    if args_raw is None:
        return ()
    if isinstance(args_raw, (list, tuple)):
        return tuple(args_raw)
    return (args_raw,)


def normalize_kwargs(kwargs: Any) -> dict[str, Any]:
    """Normalize optional keyword arguments and reject non-dict mappings."""
    if kwargs is None:
        return {}
    if not isinstance(kwargs, dict):
        raise TypeError(f"STATE-GUARD: Expected a dict for 'kwargs', but received {type(kwargs).__name__}.")
    return kwargs
