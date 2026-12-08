"""Watchdog-owned process exercising the real EBT/arena lifecycle."""

import json
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any

from qb_cubie import EBT, CloudpickleCodec, PyVenv, TempFS, WorldState


def record_process(directory, name):
    # Include kernel start time so emergency cleanup should not kill a reused PID.
    pid = os.getpid()
    stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    pending = directory / f"{name}.pending"
    pending.write_text(json.dumps([pid, stat[19]]))
    pending.replace(directory / f"{name}.json")


class _RemoteFailureRecorder:
    """Context manager reporting every remote failure to the independent oracle."""

    def __init__(self, observations: dict) -> None:
        self._observations = observations

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        if exc_val is None:
            return False
        self._observations.update(
            error_type=type(exc_val).__name__,
            message=str(exc_val),
            is_timeout=isinstance(exc_val, TimeoutError),
            is_runtime_error=isinstance(exc_val, RuntimeError),
            traceback="".join(traceback.format_exception(exc_type, exc_val, exc_tb)),
        )
        return True


def main(config):
    directory = Path(config["directory"])
    scratch = directory / "scratch"
    scratch.mkdir()
    tempfile.tempdir = str(scratch)
    observations: dict[str, Any] = {}
    arena: TempFS | PyVenv | None = None
    started = time.monotonic()
    with _RemoteFailureRecorder(observations):
        if config["arena"] == "tempfs":
            arena = TempFS(**config["limits"])
        else:
            arena = PyVenv(
                env_path=config["base"], codec=CloudpickleCodec(), **config["limits"],
            )

        def target():
            import subprocess

            record_process(directory, "target")
            (directory / "workspace").write_text(str(Path.cwd()))
            mode = config["mode"]
            if mode.startswith("tree"):
                # Child and grandchild keep inherited output pipes open. Neither
                # creates another session: these are ordinary target descendants.
                script = '''
import json, os, signal, subprocess, sys, time
from pathlib import Path
from typing import Any
directory, role, stubborn = sys.argv[1:]
if stubborn == "yes":
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
pid = os.getpid()
stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
pending = Path(directory) / f"{role}.pending"
pending.write_text(json.dumps([pid, stat[19]]))
pending.replace(Path(directory) / f"{role}.json")
if role == "child":
    subprocess.Popen([sys.executable, "-c", SCRIPT, directory, "grandchild", stubborn])
while True:
    time.sleep(1)
'''
                script = "SCRIPT = " + repr(script) + "\n" + script
                subprocess.Popen([
                    sys.executable, "-c", script, str(directory), "child",
                    "yes" if config.get("stubborn") else "no",
                ])
                deadline = time.monotonic() + 5
                while not (directory / "grandchild.json").exists():
                    if time.monotonic() >= deadline:
                        raise RuntimeError("Probe descendants did not start")
                    time.sleep(0.01)
                (directory / "tree_ready").touch()
            if mode in ("sleep", "tree_timeout"):
                while True:
                    time.sleep(1)
            if mode in ("output", "tree_output"):
                streams = config.get("streams", [1])
                count = config.get("bytes", 65536)
                # os.write also covers native output bypassing Python's print.
                payload = ("ü".encode() * ((count + 1) // 2))[:count]
                for stream in streams:
                    remaining = payload
                    while remaining:
                        remaining = remaining[os.write(stream, remaining):]
                if config.get("hang_after_output"):
                    while True:
                        time.sleep(1)
            return "completed"

        case = EBT(
            target=target, arena=arena, post=WorldState(returns="completed"),
            reporter=None, expect=config.get("expect", True),
        )
        try:
            if config.get("entrypoint") == "run":
                assert arena is not None
                observations["returns"] = arena.run(target, (), {})
            else:
                trace = case.run()
                assert trace.traces is not None
                observations["evaluation"] = trace.evaluation
                observations["trace_count"] = len(trace.traces)
        finally:
            observations["run_trace_present"] = case.run_trace is not None
    observations["elapsed"] = time.monotonic() - started
    observations["workspace_reset"] = arena is not None and arena.workspace_path is None
    observations["scratch_entries"] = [path.name for path in scratch.iterdir()]
    (directory / "result.json").write_text(json.dumps(observations))


if __name__ == "__main__":
    main(json.loads(Path(sys.argv[1]).read_text()))
