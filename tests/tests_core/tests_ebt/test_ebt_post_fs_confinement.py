"""Check M5 post.fs path confinement expectations for EBT."""

from __future__ import annotations

import os
import tempfile
import venv
from functools import partial
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from qb_cubie import EBT, PickleCodec, PyVenv, TempFS, WorldState

pytestmark = pytest.mark.ebt


def _mark_execution(marker: Path) -> str:
    """Record target execution on disk so fail-fast guards can check whether the target ran."""
    marker.write_text("executed", encoding="utf-8")
    return "executed"


def _create_symlink_target(link_name: str, target_path: str, is_dir: bool = False) -> str:
    """Create a symlink inside the active arena workspace."""
    link = Path(link_name)
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(target_path, target_is_directory=is_dir)
    return "linked"


def _create_symlink_loop_target() -> str:
    """Create a cyclic symlink pair inside the active arena workspace."""
    Path("loop_a").symlink_to("loop_b")
    Path("loop_b").symlink_to("loop_a")
    return "looped"


def _write_confined_workspace() -> str:
    """Populate a confined workspace with nested files and internal symlinks."""
    Path("nested").mkdir(parents=True, exist_ok=True)
    Path("nested/out.txt").write_text("confined-nested", encoding="utf-8")
    Path("a/b").mkdir(parents=True, exist_ok=True)
    Path("a/c.txt").write_text("confined-parent-norm", encoding="utf-8")
    Path("target.txt").write_text("internal-link-payload", encoding="utf-8")
    Path("alias.txt").symlink_to("target.txt")
    Path("abs_alias.txt").symlink_to(Path("target.txt").resolve())
    Path("sub").mkdir(parents=True, exist_ok=True)
    Path("sub/back.txt").symlink_to(Path("..") / "target.txt")
    if os.name != "nt":
        Path("foo:bar.txt").write_text("colon-ok", encoding="utf-8")
    return "ok"


def _is_symlink_predicate(path: Path) -> bool:
    """Check whether callable predicates receive the un-dereferenced workspace symlink path."""
    return path.is_symlink() and path.read_text(encoding="utf-8") == "internal-link-payload"


def _is_dir_predicate(path: Path) -> bool:
    """Return True when the inspected path is an existing directory."""
    return path.is_dir()


def _require_symlinks(tmp_path: Path) -> None:
    """Skip symlink-dependent runtime tests only when the OS refuses symlink creation."""
    probe_target = tmp_path / "_symlink_probe_target.txt"
    probe_link = tmp_path / "_symlink_probe_link.txt"
    probe_target.write_text("probe", encoding="utf-8")
    try:
        probe_link.symlink_to(probe_target)
    except (NotImplementedError, OSError) as error:
        pytest.skip(f"Symlink creation unavailable on this host: {error}")
    finally:
        if probe_link.is_symlink():
            probe_link.unlink()
        if probe_target.exists():
            probe_target.unlink()


@pytest.fixture(scope="module")
def offline_pyvenv_base(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Provision a minimal offline base venv compatible with PickleCodec."""
    base = tmp_path_factory.mktemp("post-fs-pyvenv-base")
    venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt").create(base)
    return base


# ========== M-H1: LEXICAL TRAVERSAL & ABSOLUTE KEYS (FAIL-FAST) =======================================================


@pytest.mark.parametrize(
    ("escape_kind", "use_dir_predicate"),
    [
        ("parent-file", False),
        ("bare-parent", True),
        ("nested-parent", False),
        ("backslash-parent", False),
        ("absolute-file", False),
    ],
)
def test_post_fs_rejects_traversal_and_absolute_keys_fail_fast(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    escape_kind: str,
    use_dir_predicate: bool,
) -> None:
    """M-H1: Lexical traversal and absolute post.fs keys should fail fast with STATE-GUARD before arena.setup()."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    # Place a real matching host file in scratch so unpatched code passes (no vacuous RED).
    outside = scratch / "escape.txt"
    outside.write_text("host secret", encoding="utf-8")
    ref = tmp_path / "ref.txt"
    ref.write_text("host secret", encoding="utf-8")

    key_map = {
        "parent-file": "../escape.txt",
        "bare-parent": "..",
        "nested-parent": "nested/../../escape.txt",
        "backslash-parent": r"nested\..\..\escape.txt",
        "absolute-file": str(outside),
    }
    bad_key = key_map[escape_kind]
    expected_val: Any = _is_dir_predicate if use_dir_predicate else str(ref)
    original_fs = {bad_key: expected_val}
    post_state = WorldState(fs=dict(original_fs))

    arena = TempFS()
    setup_spy = Mock(wraps=arena.setup)
    monkeypatch.setattr(arena, "setup", setup_spy)
    marker = tmp_path / "target-called"
    original_entries = set(scratch.iterdir())

    case = EBT(
        target=partial(_mark_execution, marker),
        arena=arena,
        post=post_state,
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert bad_key in str(caught.value)
    assert not marker.exists(), "Lexical post.fs escape must fail before target execution"
    setup_spy.assert_not_called()
    assert arena.workspace_path is None
    assert case.run_trace is None
    assert post_state.fs == original_fs
    assert set(scratch.iterdir()) == original_entries


def test_post_fs_rejects_traversal_before_pyvenv_setup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    offline_pyvenv_base: Path,
) -> None:
    """M-H1 (PyVenv parity): Lexical post.fs escape should fail fast before PyVenv.setup()."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    outside = scratch / "escape.txt"
    outside.write_text("host secret", encoding="utf-8")
    ref = tmp_path / "ref.txt"
    ref.write_text("host secret", encoding="utf-8")

    arena = PyVenv(env_path=offline_pyvenv_base, codec=PickleCodec())
    setup_spy = Mock(wraps=arena.setup)
    monkeypatch.setattr(arena, "setup", setup_spy)
    marker = tmp_path / "pyvenv-called"

    case = EBT(
        target=partial(Path.write_text, marker, "executed", encoding="utf-8"),
        arena=arena,
        post=WorldState(fs={"../escape.txt": str(ref)}),
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert "../escape.txt" in str(caught.value)
    assert not marker.exists()
    setup_spy.assert_not_called()
    assert arena.workspace_path is None
    assert case.run_trace is None


# ========== M-H2: INVALID, NUL, EMPTY & CROSS-PLATFORM ANCHORED KEYS ==================================================


@pytest.mark.parametrize(
    ("bad_key", "expected_fragment"),
    [
        ("", "''"),
        ("out\x00.txt", "out\\x00.txt"),
        ("/etc/hosts", "/etc/hosts"),
        (r"\Windows\win.ini", r"\Windows\win.ini"),
        (r"C:\Windows\win.ini", r"C:\Windows\win.ini"),
        ("C:relative.txt", "C:relative.txt"),
        (r"\\server\share\file.txt", r"\\server\share\file.txt"),
        (b"out.txt", "b'out.txt'"),
        (123, "123"),
    ],
    ids=[
        "empty-string",
        "nul-byte",
        "posix-root",
        "windows-backslash-root",
        "windows-drive-abs",
        "windows-drive-rel",
        "windows-unc",
        "bytes-key",
        "int-key",
    ],
)
def test_post_fs_rejects_invalid_and_cross_platform_anchored_keys(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bad_key: Any,
    expected_fragment: str,
) -> None:
    """M-H2: Empty, NUL, non-str, and POSIX/Windows anchored post.fs keys should raise ValueError('STATE-GUARD:')."""
    ref = tmp_path / "ref.txt"
    ref.write_text("ok", encoding="utf-8")
    arena = TempFS()
    setup_spy = Mock(wraps=arena.setup)
    monkeypatch.setattr(arena, "setup", setup_spy)
    marker = tmp_path / "called"

    case = EBT(
        target=partial(_mark_execution, marker),
        arena=arena,
        post=WorldState(fs={bad_key: str(ref)}),
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert expected_fragment in str(caught.value)
    assert not marker.exists()
    setup_spy.assert_not_called()
    assert arena.workspace_path is None
    assert case.run_trace is None

    # Defense-in-depth: direct evaluate_fs without _arrange() should apply the same guard.
    with pytest.raises(ValueError, match="STATE-GUARD:") as direct_caught:
        EBT._evaluate_fs({bad_key: str(ref)}, str(tmp_path), set())
    assert expected_fragment in str(direct_caught.value)


# ========== M-H3: EXPECT=FALSE, MULTIPROCESSING & MISSING ARENA =======================================================


@pytest.mark.parametrize("expect", [True, False], ids=["expect-true", "expect-false"])
@pytest.mark.parametrize("use_arena", [False, True], ids=["no-arena", "with-tempfs"])
@pytest.mark.parametrize("multiprocessing", [False, True], ids=["singleprocess", "multiprocess"])
def test_post_fs_escape_not_inverted_by_expect_false_mp_or_missing_arena(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    expect: bool,
    use_arena: bool,
    multiprocessing: bool,
) -> None:
    """M-H3: expect=False, multiprocessing=True, and outcome_fs=None should not swallow or invert post.fs escapes."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    monkeypatch.setattr("qb_cubie.core.multiprocessors.os.cpu_count", lambda: 2)

    outside = scratch / "escape.txt"
    outside.write_text("host secret", encoding="utf-8")
    ref = tmp_path / "ref.txt"
    ref.write_text("host secret", encoding="utf-8")
    marker = tmp_path / "called"

    first_post = WorldState(fs={"ok.txt": str(ref)})
    escape_post = WorldState(fs={"../escape.txt": str(ref)})
    arena = TempFS() if use_arena else None

    case = EBT(
        target=partial(_mark_execution, marker),
        arena=arena,
        post=[first_post, escape_post],
        expect=expect,
        multiprocessing=multiprocessing,
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert "../escape.txt" in str(caught.value)
    assert not marker.exists()
    assert case.run_trace is None
    assert first_post.fs == {"ok.txt": str(ref)}
    assert escape_post.fs == {"../escape.txt": str(ref)}
    if arena is not None:
        assert arena.workspace_path is None

    # Direct defense-in-depth check when outcome_fs is None.
    with pytest.raises(ValueError, match="STATE-GUARD:") as direct_caught:
        EBT._evaluate_fs({"../escape.txt": str(ref)}, None, set())
    assert "../escape.txt" in str(direct_caught.value)


# ========== M-H4: RUNTIME SYMLINK ESCAPES & LOOPS =====================================================================


@pytest.mark.parametrize(
    ("scenario", "post_key"),
    [
        ("file-symlink", "escape_link.txt"),
        ("relative-dir-symlink", "alias/escape.txt"),
        ("dangling-symlink", "dangling_escape.txt"),
        ("symlink-loop", "loop_a"),
    ],
)
@pytest.mark.parametrize("expect", [True, False], ids=["expect-true", "expect-false"])
def test_post_fs_rejects_runtime_symlink_escapes_and_loops(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    scenario: str,
    post_key: str,
    expect: bool,
) -> None:
    """M-H4: Runtime symlinks escaping the workspace or forming loops should raise STATE-GUARD and clean up the arena."""
    _require_symlinks(tmp_path)
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))

    outside = scratch / "escape.txt"
    outside.write_text("host secret", encoding="utf-8")
    ref = tmp_path / "ref.txt"
    ref.write_text("host secret", encoding="utf-8")
    original_entries = set(scratch.iterdir())

    if scenario == "file-symlink":
        target: Any = partial(_create_symlink_target, "escape_link.txt", str(outside), False)
    elif scenario == "relative-dir-symlink":
        target = partial(_create_symlink_target, "alias", "..", True)
    elif scenario == "dangling-symlink":
        target = partial(_create_symlink_target, "dangling_escape.txt", str(scratch / "missing_host.txt"), False)
    else:
        target = _create_symlink_loop_target

    arena = TempFS()
    case = EBT(
        target=target,
        arena=arena,
        post=WorldState(fs={post_key: str(ref)}),
        expect=expect,
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert post_key in str(caught.value)
    assert arena.workspace_path is None
    assert case.run_trace is None
    assert set(scratch.iterdir()) == original_entries


def test_post_fs_runtime_symlink_escape_propagates_through_multiprocessing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """M-H4 (Multiprocessing): Runtime symlink escape should raise ValueError('STATE-GUARD:') via MultiprocessManager."""
    _require_symlinks(tmp_path)
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    monkeypatch.setattr("qb_cubie.core.multiprocessors.os.cpu_count", lambda: 2)

    outside = scratch / "escape.txt"
    outside.write_text("host secret", encoding="utf-8")
    ref = tmp_path / "ref.txt"
    ref.write_text("host secret", encoding="utf-8")

    case = EBT(
        target=partial(_create_symlink_target, "escape_link.txt", str(outside), False),
        arena=TempFS(),
        pre=[WorldState(), WorldState()],
        post=WorldState(fs={"escape_link.txt": str(ref)}),
        multiprocessing=True,
        reporter=None,
    )
    with pytest.raises(ValueError, match="STATE-GUARD:") as caught:
        case.run()

    assert "escape_link.txt" in str(caught.value)
    assert case.run_trace is None


# ========== M-H5: CALIBRATION ANCHOR (CONFINED PATHS & INTERNAL SYMLINKS STAY GREEN) ==================================


def test_post_fs_allows_confined_paths_and_internal_symlinks(tmp_path: Path) -> None:
    """M-H5: Legitimate relative paths, '.', in-workspace '..', internal symlinks, and missing confined diffs should stay valid."""
    _require_symlinks(tmp_path)

    ref_dir = tmp_path / "ref_root"
    (ref_dir / "nested").mkdir(parents=True)
    (ref_dir / "nested" / "out.txt").write_text("confined-nested", encoding="utf-8")
    (ref_dir / "a" / "b").mkdir(parents=True)
    (ref_dir / "a" / "c.txt").write_text("confined-parent-norm", encoding="utf-8")
    (ref_dir / "target.txt").write_text("internal-link-payload", encoding="utf-8")
    (ref_dir / "alias.txt").write_text("internal-link-payload", encoding="utf-8")
    (ref_dir / "abs_alias.txt").write_text("internal-link-payload", encoding="utf-8")
    (ref_dir / "sub").mkdir()
    (ref_dir / "sub" / "back.txt").write_text("internal-link-payload", encoding="utf-8")
    if os.name != "nt":
        (ref_dir / "foo:bar.txt").write_text("colon-ok", encoding="utf-8")

    post_fs: dict[str, Any] = {
        ".": str(ref_dir),
        "nested/out.txt": str(ref_dir / "nested" / "out.txt"),
        "a/b/../c.txt": str(ref_dir / "a" / "c.txt"),
        "alias.txt": _is_symlink_predicate,
        "abs_alias.txt": str(ref_dir / "target.txt"),
        "sub/back.txt": str(ref_dir / "target.txt"),
    }
    if os.name != "nt":
        post_fs["foo:bar.txt"] = str(ref_dir / "foo:bar.txt")

    ok_result = EBT(
        target=_write_confined_workspace,
        arena=TempFS(),
        post=WorldState(returns="ok", fs=post_fs),
        reporter=None,
    ).run()
    assert ok_result is not None
    assert ok_result.evaluation is True
    assert ok_result.traces is not None
    assert len(ok_result.traces) == 1
    assert not ok_result.traces[0].diffs

    # A missing but confined relative key should report a normal diff instead of raising STATE-GUARD.
    missing_result = EBT(
        target=_write_confined_workspace,
        arena=TempFS(),
        post=WorldState(fs={"nested/not_created.txt": str(ref_dir / "target.txt")}),
        reporter=None,
    ).run()
    assert missing_result is not None
    assert missing_result.evaluation is False
    assert missing_result.traces is not None
    assert missing_result.traces[0].diffs is not None
    assert "nested/not_created.txt" in missing_result.traces[0].diffs["fs"]
