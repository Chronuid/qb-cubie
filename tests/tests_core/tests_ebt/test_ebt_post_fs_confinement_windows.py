"""Check Windows extended-length path confinement contracts for EBT post.fs evaluation."""

from __future__ import annotations

from collections import deque
from pathlib import Path, PureWindowsPath
from typing import Any, cast

import pytest

from qb_cubie.core._ebt_evaluation import (
    _follow_confined_link,
    _resolve_confined_junction,
)

pytestmark = pytest.mark.ebt


class _StubWinPath:
    """Minimal Windows path stub supplying readlink, is_junction, and resolve on POSIX hosts."""

    def __init__(
        self,
        *,
        link_target: PureWindowsPath | None = None,
        junction_target: PureWindowsPath | None = None,
    ) -> None:
        """Configure optional symlink and junction targets for confinement unit tests."""
        self._link_target = link_target
        self._junction_target = junction_target

    def readlink(self) -> PureWindowsPath:
        """Return the configured Windows symlink target."""
        if self._link_target is None:
            raise AssertionError("readlink() called without configured link_target.")
        return self._link_target

    def is_junction(self) -> bool:
        """Report whether this stub represents a Windows directory junction."""
        return self._junction_target is not None

    def resolve(self) -> PureWindowsPath:
        """Return the configured Windows junction target."""
        if self._junction_target is None:
            raise AssertionError("resolve() called without configured junction_target.")
        return self._junction_target


def _as_path(value: Any) -> Path:
    """Adapt PureWindowsPath or stub objects to the Path parameter type without inline ignores."""
    return cast(Path, value)


# ========== POSITIVE CONTRACTS: WINDOWS EXTENDED-LENGTH INTERNAL LINKS (M1–M3) ========================================


@pytest.mark.parametrize(
    ("root_str", "target_str", "expected_parts"),
    [
        (r"C:\ws", r"\\?\C:\ws\target.txt", ["target.txt"]),
        (r"\\server\share\ws", r"\\?\UNC\server\share\ws\target.txt", ["target.txt"]),
        (r"\\server\share\ws", r"\\?\unc\server\share\ws\target.txt", ["target.txt"]),
        (r"\\?\C:\ws", r"C:\ws\target.txt", ["target.txt"]),
        (r"\\?\UNC\server\share\ws", r"\\server\share\ws\nested\target.txt", ["nested", "target.txt"]),
    ],
    ids=[
        "win-drive",
        "win-unc",
        "win-unc-lower",
        "win-root-extended",
        "win-unc-root-extended",
    ],
)
def test_follow_confined_link_accepts_windows_extended_length_internal_targets(
    root_str: str,
    target_str: str,
    expected_parts: list[str],
) -> None:
    """M1-M3: Extended-length Windows internal symlink targets and roots should normalize symmetrically."""
    root = _as_path(PureWindowsPath(root_str))
    candidate = _StubWinPath(link_target=PureWindowsPath(target_str))
    pending: deque[str] = deque()

    current, followed = _follow_confined_link(
        _as_path(candidate),
        root,
        root,
        "abs_alias.txt",
        pending,
        0,
    )

    assert current == root
    assert followed == 1
    assert list(pending) == expected_parts


# ========== NEGATIVE CONTROLS: WINDOWS EXTENDED-LENGTH ESCAPES (M-H4 / M4–M7) =========================================


@pytest.mark.parametrize(
    ("root_str", "target_str"),
    [
        (r"C:\ws", r"\\?\C:\outside\secret.txt"),
        (r"\\server\share\ws", r"\\?\UNC\evil\share\secret.txt"),
        (r"\\server\share\ws", r"\\?\UNC\server\share\outside\secret.txt"),
        (r"C:\ws", r"\\?\Volume{1234}\secret.txt"),
        (r"C:\ws", r"\\?\relative\escape.txt"),
        (r"C:\ws", r"\\?\C:relative.txt"),
    ],
    ids=[
        "win-drive-escape",
        "win-unc-evil",
        "win-unc-sibling",
        "win-volume-guid",
        "win-relative-after-strip",
        "win-drive-relative",
    ],
)
def test_follow_confined_link_rejects_windows_extended_length_escapes(
    root_str: str,
    target_str: str,
) -> None:
    """M-H4 (M4-M6): Extended-length Windows escapes, Volume GUIDs, and non-absolute targets must raise STATE-GUARD."""
    root = PureWindowsPath(root_str)
    candidate = _StubWinPath(link_target=PureWindowsPath(target_str))
    pending: deque[str] = deque()
    raw = "escape_link.txt"

    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        _follow_confined_link(
            _as_path(candidate),
            _as_path(root),
            _as_path(root),
            raw,
            pending,
            0,
        )

    assert raw in str(caught.value)


def test_follow_confined_link_keeps_dotdot_segments_for_confinement_loop() -> None:
    """M-H4 (M7): Stripped extended-length links containing '..' must expose '..' first for the confinement loop."""
    root = _as_path(PureWindowsPath(r"C:\ws"))
    candidate = _StubWinPath(link_target=PureWindowsPath(r"\\?\C:\ws\..\outside\secret.txt"))
    pending: deque[str] = deque()

    current, followed = _follow_confined_link(
        _as_path(candidate),
        root,
        root,
        "dotdot_link.txt",
        pending,
        0,
    )

    assert current == root
    assert followed == 1
    assert list(pending) == ["..", "outside", "secret.txt"]
    assert not current.parent.is_relative_to(root)


# ========== JUNCTION CONFINEMENT: WINDOWS EXTENDED-LENGTH PREFIXES (M8) ===============================================


@pytest.mark.parametrize(
    ("root_str", "target_str", "expected_str"),
    [
        (r"C:\ws", r"\\?\C:\ws\sub", r"C:\ws\sub"),
        (r"\\?\C:\ws", r"C:\ws\sub", r"\\?\C:\ws\sub"),
        (r"\\server\share\ws", r"\\?\UNC\server\share\ws\sub", r"\\server\share\ws\sub"),
    ],
    ids=[
        "win-junction-extended-target",
        "win-junction-extended-root",
        "win-junction-unc",
    ],
)
def test_resolve_confined_junction_accepts_windows_extended_length_internal_targets(
    root_str: str,
    target_str: str,
    expected_str: str,
) -> None:
    """M8: Internal Windows junctions with extended-length prefixes should resolve inside root_resolved."""
    root = PureWindowsPath(root_str)
    candidate = _StubWinPath(junction_target=PureWindowsPath(target_str))

    resolved = _resolve_confined_junction(_as_path(candidate), _as_path(root), "sub/file.txt")

    assert resolved == _as_path(PureWindowsPath(expected_str))


@pytest.mark.parametrize(
    ("root_str", "target_str"),
    [
        (r"C:\ws", r"\\?\C:\outside"),
        (r"\\server\share\ws", r"\\?\UNC\evil\share\sub"),
        (r"C:\ws", r"\\?\Volume{1234}\sub"),
    ],
    ids=[
        "win-junction-escape",
        "win-junction-unc-escape",
        "win-junction-volume-guid",
    ],
)
def test_resolve_confined_junction_rejects_windows_extended_length_escapes(
    root_str: str,
    target_str: str,
) -> None:
    """M-H4 (M8): Escape Windows junctions with extended-length prefixes must raise STATE-GUARD."""
    root = PureWindowsPath(root_str)
    candidate = _StubWinPath(junction_target=PureWindowsPath(target_str))
    raw = "junction_escape/file.txt"

    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        _resolve_confined_junction(_as_path(candidate), _as_path(root), raw)

    assert raw in str(caught.value)
