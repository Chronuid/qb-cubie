import pytest

from qb_cubie.core.ebt import EBT
from qb_cubie.core.protocols import WorldState

# ========== TARGETS ===================================================================================================

def target_normalize(text: str) -> str:
    """Standardizes a string (lowercase, no spaces)."""
    return text.strip().lower()

def target_echo(value: int) -> int:
    """Returns the exact value (simulates, for example, a discretized value range)."""
    return value

def target_math(a: int, b: int) -> int:
    """Performs a simple multiplication."""
    return a * b

# ========== ALLQUANTOR (N:1 Mapping) ==================================================================================

def test_forall_green():
    """Checks: All pre-states should lead to the same post-state (logical AND)."""
    EBT(
        target=target_normalize,
        pre=[
            WorldState(args=("TEXT",)),
            WorldState(args=(" text ",)),
            WorldState(args=("TeXt",))
        ],
        post=WorldState(returns="text"),
    ).run()

def test_forall_red():
    """Checks: If even a single pre-state fails, the entire test should fail."""
    EBT(
        target=target_normalize,
        pre=[
            WorldState(args=("TEXT",)),
            WorldState(args=(" text ",)),
            WorldState(args=("FEHLER",)) # This run breaks the logical AND (results in "error")
        ],
        post=WorldState(returns="text"),
        expect=False
    ).run()

# ========== EXISTENZQUANTOR (1:N Mapping) =============================================================================

def test_exists_green():
    """Checks: The test should pass if the result lies within the set of permitted post-states (logical OR)."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(3,)),
        post=[
            WorldState(returns=1),
            WorldState(returns=2),
            WorldState(returns=3), # Hit!
            WorldState(returns=4)
        ]
    ).run()

def test_exists_red():
    """Checks: The test should fail if the result is not found in any of the declared post-states."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(99,)),
        post=[
            WorldState(returns=1),
            WorldState(returns=2),
            WorldState(returns=3)
        ],
        expect=False
    ).run()

# ========== MIXED (N:M Mapping) =======================================================================================

def test_forall_exists_green():
    """Checks: For EVERY pre-state, AT LEAST ONE post-state should apply."""
    EBT(
        target=target_math,
        pre=[ # We are testing 1x2, 2x2, 3x2. The functional results are: 2, 4, 6.
            WorldState(args=(1, 2)),
            WorldState(args=(2, 2)),
            WorldState(args=(3, 2))
        ],
        post=[ # The functional results should be: 2, 4, 6 or 8.
            WorldState(returns=2),
            WorldState(returns=4),
            WorldState(returns=6),
            WorldState(returns=8)
        ],
        tags={"meta:cross-product-reason": "Intentionally tests EBT's forall-exists (N:M) quantifier matrix."},
    ).run()

def test_forall_exists_red():
    """Checks: If even a single pre-state does not lead to any of the permitted post-states, the test should fail."""
    EBT(
        target=target_math,
        pre=[
            WorldState(args=(1, 2)),  # Returns 2 (Hit)
            WorldState(args=(5, 5)),  # Returns 25 (Failure: Not defined in any post set!)
        ],
        post=[
            WorldState(returns=2),
            WorldState(returns=4)
        ],
        expect=False,
        tags={"meta:cross-product-reason": "Intentionally tests failure of an N:M quantifier matrix when one pre-state misses all post-states."},
    ).run()


# ========== MIXED QUANTOR INVERTIONS  =================================================================================

def test_mixed_expect_exists_green():
    """Checks: Output = 3 (allowed). It should yield a positive match and not violate any negative filter."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(3,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=lambda v: 0 <= v <= 6),
                WorldState(returns=0, expect=False),
                WorldState(returns=6, expect=False),
            ],
        },
    ).run()

def test_mixed_expect_exists_red_lower_bound():
    """Checks: Output = 0. Although it matches a declaration, it violates the negative filter."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(0,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=lambda v: 0 <= v <= 6),
                WorldState(returns=0, expect=False),
                WorldState(returns=6, expect=False),
            ],
        },
        expect=False,
    ).run()

def test_mixed_expect_exists_red_upper_bound():
    """Checks: Output = 6. Should violate the upper negative filter."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(6,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=lambda v: 0 <= v <= 6),
                WorldState(returns=0, expect=False),
                WorldState(returns=6, expect=False),
            ],
        },
        expect=False,
    ).run()

# ========== LOCAL EXPECT (1:1 Mapping) ================================================================================

def test_single_local_expect_true_green():
    """Checks: Local expect=True should work without lists."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(1,)),
        post=WorldState(returns=1, expect=True),
    ).run()


def test_single_local_expect_true_red():
    """Checks: If a single positive expectation mismatches, the test should fail as expected."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(99,)),
        post=WorldState(returns=1, expect=True),
        expect=False,
    ).run()


def test_local_expect_false_green():
    """Checks: Local expect=False should allow a matching positive state when the forbidden value is absent."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(1,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=int),
                WorldState(returns=99, expect=False),
            ],
        },
    ).run()


def test_local_expect_false_red():
    """Checks: If the forbidden state occurs despite a positive type match, the test should fail."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(99,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=int),
                WorldState(returns=99, expect=False),
            ],
        },
        expect=False,
    ).run()


# ========== NEGATIVE FILTERS ==========================================================================================

def test_negative_filters_green():
    """Checks: Negative filters should pass when a positive contract matches and no forbidden state occurs."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(200,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=lambda status: 200 <= status < 600),
                WorldState(returns=404, expect=False),
                WorldState(returns=500, expect=False),
            ],
        },
    ).run()


def test_negative_filters_red():
    """Checks: Even when a positive range matches, hitting any negative filter should fail the test."""
    EBT(
        target=target_echo,
        pre=WorldState(args=(404,)),
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=lambda status: 200 <= status < 600),
                WorldState(returns=404, expect=False),
                WorldState(returns=500, expect=False),
            ],
        },
        expect=False,
    ).run()


# ========== ENUMERATION & TRACING =====================================================================================

def test_step_id_enumeration():
    """Checks: The step_ids for quantifier lists should be enumerated by index (_0, _1, _2)."""
    ebt_instance = EBT( # We instantiate the object explicitly so that we can access the internal traces after the run.
        target=target_normalize,
        pre=[
            WorldState(args=("TEXT",)),
            WorldState(args=(" text ",)),
            WorldState(args=("TeXt",))
        ],
        post=WorldState(returns="text")
    )
    ebt_instance.run()
    traces = ebt_instance._traces
    base_id = ebt_instance._run_id

    # 1. Do we have exactly 3 traces?
    assert len(traces) == 3, "Traces were not generated for all pre-states."
    # 2. Do the IDs end with the incrementing indices?
    assert traces[0].step_id.endswith("_0"), f"Expected suffix '_0', got: {traces[0].step_id}"
    assert traces[1].step_id.endswith("_1"), f"Expected suffix '_1', got: {traces[1].step_id}"
    assert traces[2].step_id.endswith("_2"), f"Expected suffix '_2', got: {traces[2].step_id}"
    # 3. Does the concatenation of run_id and index match exactly?
    assert traces[0].step_id == f"{base_id}_0"
    assert traces[1].step_id == f"{base_id}_1"
    assert traces[2].step_id == f"{base_id}_2"

# ========== REPORT FORMATTING & ID ROUTING ============================================================================

def test_report_string_formatting():
    """Checks: the report should format step_id (physical run) and Q-states (evaluations)."""
    ebt_instance = EBT(
        target=target_echo,
        pre=WorldState(args=(6,)),
        post=[WorldState(returns=0),WorldState(returns=1)]
    )
    with pytest.raises(AssertionError) as excinfo:
        ebt_instance.run()
    error_msg = str(excinfo.value)
    base_id = ebt_instance._run_id
    # 1. Check whether the physical execution is declared as index 0.
    assert f"for step '{base_id}_0':" in error_msg
    # 2. Check whether the list of postconditions increments as Q-states.
    assert "[Q-State 0]" in error_msg
    assert "[Q-State 1]" in error_msg


def test_step_id_failure_in_forall():
    """Checks: If a universal quantifier terminates prematurely, the corresponding step_id should be reported."""
    ebt_instance = EBT(
        target=target_normalize,
        pre=[
            WorldState(args=("TEXT",)), # Index 0: Results in "text" (Match -> Passed)
            WorldState(args=(" text ",)), # Index 1: Results in "text" (Match -> Passed)
            WorldState(args=("FEHLER",)) # Index 2: Results in "fehler" (Mismatch -> Triggers the crash!)
        ],
        post=WorldState(returns="text")
    )
    with pytest.raises(AssertionError) as excinfo:
        ebt_instance.run()
    error_msg = str(excinfo.value)
    base_id = ebt_instance._run_id
    # The error should explicitly occur at index 2 (the third pre-state), since the first two completed.
    assert f"for step '{base_id}_2':" in error_msg