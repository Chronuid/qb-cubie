# test_ebt_ipc_contract.py
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

import qb_cubie
from qb_cubie import EBT, PyVenv
from qb_cubie.core.protocols import WorldState

# ===== DUMMY TARGETS ==================================================================================================

def pure_function(a: int, b: int) -> int:
    return a + b


def is_native_path(value) -> bool:
    # Import inside the arena so a copied module should not mask a type mismatch.
    from pathlib import Path
    return isinstance(value, Path) and type(value) is type(Path("project"))


class LinterProfile:
    def __init__(self) -> None:
        self.rules: list[Callable[[object], bool]] = [lambda node: node is not None]


class StatefulProbe:
    dynamic_rule: Callable[[object], bool]
    profile: LinterProfile

    def __init__(self, use_complex_state: bool = False) -> None:
        self.runs = 0
        self.name = "default_probe"
        if use_complex_state:
            self.profile = LinterProfile()

    def check(self, code: str) -> bool:
        self.runs += 1
        return True

    @classmethod
    def factory(cls) -> StatefulProbe:
        return cls()

    @staticmethod
    def is_valid(code: str) -> bool:
        return len(code) > 0


# ===== IPC CODEC CONTRACT SUITE =======================================================================================

class TestIPCCodecContract:
    """
    Definiert die Anforderungen an die IPC-Serialisierung der PyVenv-Arena.
    Ein vollständig implementierter Codec sollte alle folgenden EBT-Aufrufe
    über die Prozessgrenze transportieren und ausführen können.
    """

    @pytest.fixture
    def arena(self) -> PyVenv:
        return PyVenv("tests/.arenas/empty_venv", codec=qb_cubie.CloudpickleCodec())

    def test_pure_function_serialization(self, arena: PyVenv):
        """Ein Codec sollte reine Funktionen übertragen können."""
        EBT(
            arena=arena,
            target=pure_function,
            pre=WorldState(args=(1, 2)),
            post=WorldState(returns=3)
        ).run()

    @pytest.mark.parametrize("argument_kind", ["args", "kwargs"])
    def test_path_keeps_native_type(self, arena: PyVenv, argument_kind: str):
        """Path arguments should retain the arena's native pathlib class identity."""
        path = Path("project")
        pre = WorldState(args=(path,)) if argument_kind == "args" else WorldState(kwargs={"value": path})
        EBT(
            arena=arena,
            target=is_native_path,
            pre=pre,
            post=WorldState(returns=True)
        ).run()

    def test_static_and_class_method_serialization(self, arena: PyVenv):
        """Ein Codec sollte ungebundene Klassenmethoden übertragen können."""
        EBT(
            arena=arena,
            target=StatefulProbe.is_valid,
            pre=WorldState(args=("code",)),
            post=WorldState(returns=True)
        ).run()

    def test_bound_method_with_simple_state(self, arena: PyVenv):
        """Ein Codec sollte gebundene Methoden einer Instanz (mit primitiven Zuständen) rehydrieren können."""
        probe = StatefulProbe(use_complex_state=False)

        EBT(
            arena=arena,
            target=probe.check,
            pre=WorldState(args=("x = 1",)),
            post=WorldState(returns=True)
        ).run()

    def test_bound_method_with_complex_object_state(self, arena: PyVenv):
        """Ein Codec sollte gebundene Methoden rehydrieren können, deren Instanzen komplexe Sub-Objekte enthalten."""
        probe = StatefulProbe(use_complex_state=True)

        EBT(
            arena=arena,
            target=probe.check,
            pre=WorldState(args=("x = 1",)),
            post=WorldState(returns=True)
        ).run()

    def test_bound_method_with_functional_state(self, arena: PyVenv):
        """Ein Codec sollte gebundene Methoden rehydrieren können, die rohe Callables (Lambdas) im __dict__ halten."""
        probe = StatefulProbe(use_complex_state=False)
        probe.dynamic_rule = lambda node: node is not None

        EBT(
            arena=arena,
            target=probe.check,
            pre=WorldState(args=("x = 1",)),
            post=WorldState(returns=True)
        ).run()

    def test_dynamic_predicates_in_kwargs(self, arena: PyVenv):
        """
        Ein Codec sollte Callables innerhalb des Test-Payloads (z. B. in Args/Kwargs) serialisieren können,
        da EBT dynamische Prädikate zur Laufzeit unterstützt.
        """
        def predicate(actual: int) -> bool:
            return actual == 3

        EBT(
            arena=arena,
            target=pure_function,
            pre=WorldState(args=(1, 2)),
            post=WorldState(returns=predicate)
        ).run()
