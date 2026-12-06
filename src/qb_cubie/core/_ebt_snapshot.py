"""Proxy-safe historical deep-copying helpers for EBT runs."""

from collections.abc import Iterator
from copy import deepcopy
import dataclasses
from multiprocessing.managers import BaseProxy
import types
from typing import Any


@dataclasses.dataclass(frozen=True)
class _ProcessResourceReference:
    """Historical identity of a process resource, without a live connection."""

    resource_type: str
    resource_id: str


def snapshot(value: Any) -> Any:
    """Deep-copy data without dereferencing process manager resources."""
    return _Snapshot().copy(value)


class _Snapshot:
    """Collect process manager proxies before deep-copying nested objects."""

    def __init__(self) -> None:
        self.memo: dict[int, Any] = {}
        self.visited: set[int] = set()

    def copy(self, value: Any) -> Any:
        """Return a detached deep copy replacing live proxies with references."""
        self._collect(value)
        return deepcopy(value, self.memo)

    def _collect(self, item: Any) -> None:
        if id(item) in self.visited:
            return
        self.visited.add(id(item))
        if isinstance(item, BaseProxy):
            token = getattr(item, "_token")
            self.memo[id(item)] = _ProcessResourceReference(token.typeid, token.id)
        else:
            for child in self._children(item):
                self._collect(child)

    @staticmethod
    def _children(item: Any) -> Iterator[Any]:
        if isinstance(item, dict):
            for key, value in item.items():
                yield key
                yield value
        elif isinstance(item, (list, tuple, set, frozenset)):
            yield from item
        elif dataclasses.is_dataclass(item) and not isinstance(item, type):
            yield from (getattr(item, field.name) for field in dataclasses.fields(item))
        elif not isinstance(item, (type, types.FunctionType, types.MethodType)) and hasattr(item, "__dict__"):
            yield vars(item)
