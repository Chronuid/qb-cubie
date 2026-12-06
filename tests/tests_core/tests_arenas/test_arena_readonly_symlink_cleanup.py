"""**Tries to** specify M6 symlink- and junction-safe read-only cleanup contracts for arenas."""

from __future__ import annotations

import os
import shutil
import stat
import tempfile
import venv
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from qb_cubie import PickleCodec, PyVenv, TempFS, WorldState
from qb_cubie.core.arenas import pyvenv, tempfs

pytestmark = pytest.mark.arena

_RemoveHandler = Callable[[Any, str, BaseException], None]


def _is_posix_non_root() -> bool:
    """Return True on non-root POSIX systems where 0o555/0o000 directory permissions are enforced."""
    return os.name == "posix" and getattr(os, "geteuid", lambda: 1)() != 0


def _require_posix_non_root() -> None:
    """Skip OS permission-bit teardown tests when running on non-POSIX hosts or as root."""
    if not _is_posix_non_root():
        pytest.skip("POSIX non-root permission enforcement required for real 0o555/0o000 teardown tests.")


def _restore_tree_permissions(root: Path) -> None:
    """Unlock non-symlink directories and files under root during test cleanup after expected RED failures."""
    if not root.exists():
        return
    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        if not current_path.is_symlink():
            os.chmod(current_path, 0o700)
        for name in dirs:
            entry = current_path / name
            if not entry.is_symlink():
                os.chmod(entry, 0o700)
        for name in files:
            entry = current_path / name
            if not entry.is_symlink():
                os.chmod(entry, 0o600)


@pytest.fixture(scope="module")
def offline_pyvenv_base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Provision a minimal offline base venv compatible with PickleCodec."""
    base = tmp_path_factory.mktemp("cleanup-pyvenv-base")
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(base)
    return base


def _make_arena(arena_kind: str, base_path: Path) -> TempFS | PyVenv:
    """Construct a fresh TempFS or PyVenv arena instance."""
    if arena_kind == "tempfs":
        return TempFS()
    return PyVenv(env_path=base_path, codec=PickleCodec())


# ========== M-H6: HOST PERMISSIONS BEHIND SYMLINKS MUST STAY INTACT ===================================================


@pytest.mark.parametrize("arena_kind", ["tempfs", "pyvenv"])
@pytest.mark.parametrize("target_kind", ["file", "dir"])
def test_arena_teardown_preserves_host_permissions_behind_symlinks(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    offline_pyvenv_base: Path,
    arena_kind: str,
    target_kind: str,
) -> None:
    """M-H6: Arena teardown removes symlinks in 0o555 dirs without calling chmod on read-only host targets."""
    _require_posix_non_root()
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    if target_kind == "file":
        host_target = tmp_path / "host_readonly.txt"
        host_target.write_text("immutable host content", encoding="utf-8")
        os.chmod(host_target, 0o444)
        expected_mode = 0o444
    else:
        host_target = tmp_path / "host_readonly_dir"
        host_target.mkdir()
        (host_target / "keep.txt").write_text("immutable dir content", encoding="utf-8")
        os.chmod(host_target, 0o555)
        expected_mode = 0o555

    arena = _make_arena(arena_kind, offline_pyvenv_base)
    arena.setup(WorldState())
    workspace = arena.workspace_path
    assert workspace is not None

    locked_dir = workspace / "locked_dir"
    locked_dir.mkdir()
    # Keep the symlink as the sole entry so os.unlink deterministically triggers PermissionError.
    (locked_dir / "link_to_host").symlink_to(host_target, target_is_directory=(target_kind == "dir"))
    os.chmod(locked_dir, 0o555)

    try:
        arena.teardown()
        assert not workspace.exists()
        assert arena.workspace_path is None
        assert stat.S_IMODE(os.lstat(host_target).st_mode) == expected_mode
        if target_kind == "file":
            assert host_target.read_text(encoding="utf-8") == "immutable host content"
        else:
            assert (host_target / "keep.txt").read_text(encoding="utf-8") == "immutable dir content"
    finally:
        if host_target.is_dir():
            os.chmod(host_target, 0o700)
        elif host_target.exists():
            os.chmod(host_target, 0o600)
        _restore_tree_permissions(scratch)
        if workspace.exists():
            shutil.rmtree(workspace, ignore_errors=True)


# ========== M-H7: DANGLING SYMLINKS & 0o000 DIRECTORIES MUST CLEAN UP =================================================


@pytest.mark.parametrize("arena_kind", ["tempfs", "pyvenv"])
@pytest.mark.parametrize("case_kind", ["dangling-in-0555", "symlink-in-0000"])
def test_arena_teardown_cleans_dangling_symlink_and_unreadable_dir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    offline_pyvenv_base: Path,
    arena_kind: str,
    case_kind: str,
) -> None:
    """M-H7: Arena teardown cleanly deletes dangling symlinks in 0o555 dirs and symlinks inside 0o000 dirs."""
    _require_posix_non_root()
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    host_file: Path | None = None
    arena = _make_arena(arena_kind, offline_pyvenv_base)
    arena.setup(WorldState())
    workspace = arena.workspace_path
    assert workspace is not None

    if case_kind == "dangling-in-0555":
        locked_dir = workspace / "locked_dir"
        locked_dir.mkdir()
        (locked_dir / "dangling_link").symlink_to(tmp_path / "does_not_exist_on_host")
        os.chmod(locked_dir, 0o555)
    else:
        host_file = tmp_path / "host_sealed_target.txt"
        host_file.write_text("sealed host content", encoding="utf-8")
        os.chmod(host_file, 0o444)
        sealed_dir = workspace / "sealed_dir"
        sealed_dir.mkdir()
        (sealed_dir / "link_to_host").symlink_to(host_file)
        os.chmod(sealed_dir, 0o000)

    try:
        arena.teardown()
        assert not workspace.exists()
        assert arena.workspace_path is None
        if host_file is not None:
            assert stat.S_IMODE(os.lstat(host_file).st_mode) == 0o444
            assert host_file.read_text(encoding="utf-8") == "sealed host content"
    finally:
        if host_file is not None and host_file.exists():
            os.chmod(host_file, 0o600)
        _restore_tree_permissions(scratch)
        if workspace.exists():
            shutil.rmtree(workspace, ignore_errors=True)


# ========== M-H8: PLATFORM-INDEPENDENT DIRECT UNIT CONTRACT (POSIX + WINDOWS + ROOT) ==================================


@pytest.mark.parametrize(
    "handler",
    [tempfs._remove_readonly, pyvenv._remove_readonly],
    ids=["tempfs", "pyvenv"],
)
@pytest.mark.parametrize("entry_kind", ["symlink", "junction", "symlink-parent"])
def test_remove_readonly_skips_chmod_on_links_and_junctions_directly(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    handler: _RemoveHandler,
    entry_kind: str,
) -> None:
    """M-H8: _remove_readonly never invokes os.chmod on symlinks, Windows junctions, or symlink parents."""
    parent = str(tmp_path / "locked_parent")
    entry = str(tmp_path / "locked_parent" / "child_entry")

    lstat_modes: dict[str, int] = {
        "symlink": stat.S_IFLNK | 0o777,
        "junction": stat.S_IFDIR | 0o555,
        "symlink-parent": stat.S_IFREG | 0o444,
    }
    parent_modes: dict[str, int] = {
        "symlink": stat.S_IFDIR | 0o555,
        "junction": stat.S_IFDIR | 0o555,
        "symlink-parent": stat.S_IFLNK | 0o777,
    }

    chmod_calls: list[tuple[str, int]] = []
    unlink_calls: list[str] = []

    def fake_lstat(path: str | os.PathLike[str]) -> Any:
        key = os.fspath(path)
        if key == entry:
            return SimpleNamespace(st_mode=lstat_modes[entry_kind])
        if key == parent:
            return SimpleNamespace(st_mode=parent_modes[entry_kind])
        raise AssertionError(f"Unexpected lstat target: {key}")

    def fake_chmod(path: str | os.PathLike[str], mode: int) -> None:
        chmod_calls.append((os.fspath(path), mode))

    def fake_isjunction(path: str | os.PathLike[str]) -> bool:
        return entry_kind == "junction" and os.fspath(path) == entry

    def fake_unlink(path: str) -> None:
        unlink_calls.append(path)

    monkeypatch.setattr(os, "lstat", fake_lstat)
    monkeypatch.setattr(os, "chmod", fake_chmod)
    monkeypatch.setattr(os.path, "isjunction", fake_isjunction)
    monkeypatch.setattr(os, "unlink", fake_unlink)

    handler(os.unlink, entry, PermissionError("Access denied"))

    assert unlink_calls == [entry]
    chmod_targets = [target for target, _ in chmod_calls]
    if entry_kind in {"symlink", "junction"}:
        assert entry not in chmod_targets
        assert chmod_calls == [(parent, 0o555 | stat.S_IWUSR | stat.S_IXUSR)]
    else:
        assert parent not in chmod_targets
        assert chmod_calls == [(entry, 0o444 | stat.S_IWUSR)]


# ========== CALIBRATION ANCHORS (GREEN BASELINE BEFORE & AFTER FIX) ===================================================


@pytest.mark.parametrize("arena_kind", ["tempfs", "pyvenv"])
def test_arena_teardown_still_removes_regular_readonly_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    offline_pyvenv_base: Path,
    arena_kind: str,
) -> None:
    """Calibration: Regular 0o444 files inside 0o555 workspace directories continue to be removed cleanly."""
    _require_posix_non_root()
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    arena = _make_arena(arena_kind, offline_pyvenv_base)
    arena.setup(WorldState())
    workspace = arena.workspace_path
    assert workspace is not None

    locked_dir = workspace / "ro_dir"
    locked_dir.mkdir()
    ro_file = locked_dir / "ro_file.txt"
    ro_file.write_text("regular readonly", encoding="utf-8")
    os.chmod(ro_file, 0o444)
    os.chmod(locked_dir, 0o555)

    try:
        arena.teardown()
        assert not workspace.exists()
        assert arena.workspace_path is None
    finally:
        _restore_tree_permissions(scratch)
        if workspace.exists():
            shutil.rmtree(workspace, ignore_errors=True)


@pytest.mark.parametrize(
    "handler",
    [tempfs._remove_readonly, pyvenv._remove_readonly],
    ids=["tempfs", "pyvenv"],
)
@pytest.mark.parametrize("error", [FileNotFoundError("missing"), RuntimeError("unexpected")])
def test_remove_readonly_propagates_non_permission_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    handler: _RemoveHandler,
    error: BaseException,
) -> None:
    """Calibration: Non-PermissionError exceptions are re-raised unchanged without touching chmod."""
    chmod_calls: list[tuple[str, int]] = []
    monkeypatch.setattr(os, "chmod", lambda p, m: chmod_calls.append((os.fspath(p), m)))

    with pytest.raises(type(error), match=str(error)):
        handler(os.unlink, str(tmp_path / "anything"), error)

    assert chmod_calls == []
