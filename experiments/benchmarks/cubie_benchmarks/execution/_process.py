"""Run trusted smoke tools with bounded time and isolated environment variables."""

import ntpath
import os
import posixpath
import signal
import subprocess
import sys
import time
from pathlib import Path

from cubie_benchmarks.reporting._files import write_json


class ExecutionError(Exception):
    """Carry a structured execution failure without a fabricated evaluation."""

    def __init__(self, status, reason):
        """Initialize a structured execution failure."""
        super().__init__(reason)
        self.status = status


def invoke(context, command, directory, record):
    """Execute one tool call within episode time and call budgets."""
    remaining = context["deadline"] - time.monotonic()
    if remaining <= 0:
        raise ExecutionError("agent_timeout", "Episode wall time exhausted")
    context["tool_calls"] += 1
    if context["tool_calls"] > context["run"]["budgets"].get("tool_calls", float("inf")):
        raise ExecutionError("budget_exceeded", "tool_calls budget exhausted")
    observed = _execute(command, directory, remaining)
    write_json(record, observed)
    if observed["timed_out"]:
        raise ExecutionError("agent_timeout", "Episode process exceeded wall_time_seconds")
    return observed


def _execute(command, directory, timeout):
    """Capture a bounded subprocess observation in an isolated environment."""
    started = time.time()
    env = _environment()
    resolved = _command(command, env)
    with subprocess.Popen(resolved, cwd=directory, env=env, text=True,
                          encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=os.name != "nt") as process:
        stdout, stderr, timed_out = _communicate(process, timeout)
        return {"command": resolved, "returncode": process.returncode, "stdout": stdout,
                "stderr": stderr, "timed_out": timed_out, "started_at": started, "finished_at": time.time()}


def _communicate(process, timeout):
    """Collect subprocess output and terminate timed-out process trees."""
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return stdout, stderr, False
    except subprocess.TimeoutExpired:
        _kill(process)
        stdout, stderr = process.communicate()
        return stdout, stderr, True


def _kill(process):
    """Terminate the complete started process group or Windows process tree."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def _command(command, env=None):
    """Resolve bare executable names against the active runtime before OS app-dir search."""
    if not command:
        return list(command)
    head = command[0]
    path_mod = ntpath if os.name == "nt" else posixpath
    dirname, basename = path_mod.split(head)
    if dirname:
        return list(command)
    current_name = path_mod.basename(sys.executable)
    current_stem = path_mod.splitext(current_name)[0]
    if basename == current_name or (os.name == "nt" and basename.lower() in {current_name.lower(), current_stem.lower()}):
        return [sys.executable, *command[1:]]
    if env and "PATH" in env:
        resolved = _which(basename, env["PATH"], path_mod)
        if resolved is not None:
            return [resolved, *command[1:]]
    return list(command)


def _which(name, path_value, path_mod):
    """Search explicit PATH entries without implicitly checking cwd or caller dirs."""
    extensions = [""]
    separator = ";" if os.name == "nt" else os.pathsep
    if os.name == "nt":
        pathext = [ext for ext in (os.environ.get("PATHEXT") or ".EXE;.BAT;.CMD").split(";") if ext]
        if not any(name.lower().endswith(ext.lower()) for ext in pathext):
            extensions = pathext
    for entry in path_value.split(separator):
        if not entry:
            continue
        for ext in extensions:
            candidate = path_mod.join(entry, f"{name}{ext}")
            if Path(candidate).is_file() and (os.name == "nt" or os.access(candidate, os.X_OK)):
                return candidate
    return None


def _environment():
    """Build a subprocess environment without inherited provider credentials."""
    names = {"SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "LANG", "LC_ALL"}
    path_entries = [str(Path(sys.executable).parent)]
    if os.name == "nt":
        system_root = os.environ.get("SYSTEMROOT") or os.environ.get("SystemRoot") or r"C:\Windows"
        path_entries.extend([
            os.path.join(system_root, "System32"),
            system_root,
            os.path.join(system_root, "System32", "Wbem"),
        ])
    return {**{key: value for key, value in os.environ.items() if key in names},
            "PATH": os.pathsep.join(path_entries),
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUTF8": "1"}
