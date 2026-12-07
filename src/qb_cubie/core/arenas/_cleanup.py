"""Read-only-aware cleanup helpers for arena workspace teardown."""

import os
import shutil
import stat
from typing import Any


def _unlock_entry(path: str, *, dir_bits: int, file_bits: int) -> int:
    """Return lstat mode and add owner permissions unless path is a symlink or junction."""
    mode = os.lstat(path).st_mode
    if not stat.S_ISLNK(mode) and not os.path.isjunction(path):
        extra = dir_bits if stat.S_ISDIR(mode) else file_bits
        os.chmod(path, stat.S_IMODE(mode) | extra)
    return mode


def remove_readonly(func: Any, path: str, exc: BaseException) -> None:
    """Clear read-only bits on non-symlink entries and parents during tree removal."""
    if not isinstance(exc, PermissionError):
        raise exc
    mode = _unlock_entry(
        path,
        dir_bits=stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR,
        file_bits=stat.S_IWUSR,
    )
    parent = os.path.dirname(path)
    if func in (os.unlink, os.rmdir) and parent:
        _unlock_entry(
            parent,
            dir_bits=stat.S_IWUSR | stat.S_IXUSR,
            file_bits=stat.S_IWUSR,
        )
    if func in (os.open, os.scandir, os.listdir) and stat.S_ISDIR(mode):
        shutil.rmtree(path, onexc=remove_readonly)
        return
    func(path)
