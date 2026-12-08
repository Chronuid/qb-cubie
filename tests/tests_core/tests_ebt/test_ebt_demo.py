"""Minimal EBT demonstration tests for positional args, kwargs, zero-arg, and multi-arg targets."""

from qb_cubie import EBT, WorldState


def greet(world: str) -> str:
    """Return a greeting string for the given target name."""
    return f"Hello {world}!"


def test_ebt_single_positional_arg_passes() -> None:
    """Verify EBT passes when a single positional argument produces the expected return value."""
    EBT(pre=WorldState(args="world"), target=greet, post=WorldState(returns="Hello world!")).run()


def test_ebt_single_positional_arg_negative_contract() -> None:
    """Verify EBT with expect=False passes when a single positional argument mismatches."""
    EBT(
        pre=WorldState(args="fail"),
        target=greet,
        post=WorldState(returns="Hello world!"),
        expect=False,
    ).run()


def test_ebt_kwargs_passes() -> None:
    """Verify EBT passes when keyword arguments produce the expected return value."""
    EBT(
        pre=WorldState(kwargs={"world": "world"}),
        target=greet,
        post=WorldState(returns="Hello world!"),
    ).run()


def test_ebt_kwargs_negative_contract() -> None:
    """Verify EBT with expect=False passes when keyword arguments produce a mismatching value."""
    EBT(
        pre=WorldState(kwargs={"world": "fail"}),
        target=greet,
        post=WorldState(returns="Hello world!"),
        expect=False,
    ).run()


def simple_func() -> str:
    """Return a static greeting string without parameters."""
    return "Hello world!"


def test_ebt_zero_arg_target_passes() -> None:
    """Verify EBT passes for a zero-argument target matching its expected return value."""
    EBT(target=simple_func, post=WorldState(returns="Hello world!")).run()


def test_ebt_zero_arg_target_negative_contract() -> None:
    """Verify EBT with expect=False passes when a zero-argument target mismatches."""
    EBT(target=simple_func, post=WorldState(returns="fail"), expect=False).run()


def add(one: int, two: int) -> int:
    """Return the sum of two integers."""
    return one + two


def test_ebt_tuple_args_passes() -> None:
    """Verify EBT passes when tuple positional arguments match the expected sum."""
    EBT(pre=WorldState(args=(1, 2)), target=add, post=WorldState(returns=3)).run()


def test_ebt_tuple_args_negative_contract() -> None:
    """Verify EBT with expect=False passes when tuple positional arguments mismatch."""
    EBT(pre=WorldState(args=(1, 2)), target=add, post=WorldState(returns="fail"), expect=False).run()
