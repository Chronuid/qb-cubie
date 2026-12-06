"""Install one wheel in a fresh venv and test it outside the checkout.

Usage: python scripts/check_wheel.py dist
Only the standard library is needed to run this script. Installation may use
the network. Core and optional linter profiles are checked separately;
pytest is installed explicitly as a test harness after checking the core alone.
"""

import argparse
import configparser
import email
import ntpath
import os
import shutil
import subprocess
import sys
import tempfile
import venv
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PUBLIC_BASE_EXPORTS: tuple[str, ...] = (
    "EBT",
    "RBT",
    "HeadlessReviewer",
    "HumanReviewer",
    "WorldState",
    "UNSPECIFIED",
    "ExceptionExpectation",
    "TagMetadata",
    "RunTrace",
    "ReviewTrace",
    "ReviewTraceReporter",
    "JsonReporter",
    "PytestReporter",
    "RemoteException",
    "PickleCodec",
    "CloudpickleCodec",
    "MSGspecCodec",
    "TempFS",
    "PyVenv",
    "ArenaBuilder",
    "DeviceResources",
    "DocEnsurance",
    "Linter",
    "LinterDiagnostic",
    "AstLinter",
    "SourceRule",
    "SourceLinter",
    "CstRule",
    "CstLinter",
    "Pylint",
    "MyPy",
    "Ruff",
    "NoInlineSuppressionRule",
    "NoCrossProductRule",
    "NoLonelyNegationRule",
    "TagContractRule",
)

_CONSUMER_EXPORTS_SNIPPET = (
    "from qb_cubie import (\n"
    "    ArenaBuilder,\n"
    "    AstLinter,\n"
    "    CstLinter,\n"
    "    DocEnsurance,\n"
    "    EBT,\n"
    "    HeadlessReviewer,\n"
    "    HumanReviewer,\n"
    "    MyPy,\n"
    "    Pylint,\n"
    "    PyVenv,\n"
    "    RBT,\n"
    "    Ruff,\n"
    "    RunTrace,\n"
    "    TempFS,\n"
    "    WorldState,\n"
    ")\n"
    "ws: WorldState = WorldState(args=([1, 2],), returns=3)\n"
    "case: EBT = EBT(target=sum, pre=ws, post=ws)\n"
    "trace: RunTrace = case.run()\n"
    "_ok: bool = trace.evaluation\n"
    "_exports = (\n"
    "    ArenaBuilder,\n"
    "    AstLinter,\n"
    "    CstLinter,\n"
    "    DocEnsurance,\n"
    "    HeadlessReviewer,\n"
    "    HumanReviewer,\n"
    "    MyPy,\n"
    "    Pylint,\n"
    "    PyVenv,\n"
    "    RBT,\n"
    "    Ruff,\n"
    "    TempFS,\n"
    "    case,\n"
    "    trace,\n"
    "    _ok,\n"
    ")\n"
)

_CONSUMER_NEGATIVE_SNIPPET = (
    "from qb_cubie import EBT, WorldState\n"
    "case = EBT(target=sum, pre=WorldState(args=([1, 2],)), post=WorldState(returns=3))\n"
    "bad: int = case\n"
)


def build_wheel_environment(
    base_env,
    *,
    python: Path,
    virtualenv: Path,
    os_name: str | None = None,
    base_prefix: str | None = None,
) -> dict[str, str]:
    """Construct an isolated environment for wheel verification without host linter leaks."""
    target_os = os.name if os_name is None else os_name
    prefix = sys.base_prefix if base_prefix is None else base_prefix
    environment = {
        key: value for key, value in base_env.items()
        if not key.startswith(("PYTHON", "PYTEST", "QB_CUBIE_", "CUBIE_"))
    }
    environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    environment["PYTHONUTF8"] = "1"
    environment["VIRTUAL_ENV"] = str(virtualenv)
    # Only the test venv may supply optional linter executables.
    if target_os == "nt":
        system_root = base_env.get("SystemRoot") or base_env.get("SYSTEMROOT") or r"C:\Windows"
        system_paths = [
            ntpath.dirname(str(python)),
            str(prefix),
            ntpath.join(system_root, "System32"),
            system_root,
            ntpath.join(system_root, "System32", "Wbem"),
        ]
        environment["PATH"] = ";".join(system_paths)
        for var in ("SystemRoot", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP"):
            if var in base_env:
                environment[var] = base_env[var]
    else:
        environment["PATH"] = str(python.parent)
    return environment


def verify_wheel_typing_marker(wheel_path: Path) -> None:
    """Verify that the built wheel contains an empty 0-byte qb_cubie/py.typed PEP-561 marker."""
    marker_member = "qb_cubie/py.typed"
    with zipfile.ZipFile(wheel_path, "r") as archive:
        if marker_member not in archive.namelist():
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' is missing PEP-561 marker '{marker_member}'."
            )
        payload = archive.read(marker_member)
        if payload != b"":
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' contains non-empty '{marker_member}' "
                f"({len(payload)} bytes); expected empty 0-byte PEP-561 marker."
            )


class _CaseSensitiveConfigParser(configparser.ConfigParser):
    """ConfigParser preserving exact option case for wheel entry_points.txt."""

    def optionxform(self, optionstr: str) -> str:
        return optionstr


def verify_wheel_manifest(wheel_path: Path) -> None:
    """Verify that the built core wheel exposes only qb_cubie, qb-cubie, and core extras."""
    with zipfile.ZipFile(wheel_path, "r") as archive:
        members = archive.namelist()
        member_set = set(members)
        dist_info_dirs: set[str] = set()
        top_level_entries: set[str] = set()
        for member in members:
            head = member.split("/", 1)[0]
            if not head:
                continue
            if head.endswith(".dist-info"):
                dist_info_dirs.add(head)
            else:
                top_level_entries.add(head)

        if len(dist_info_dirs) != 1:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' must contain exactly one .dist-info directory; "
                f"found {sorted(dist_info_dirs)!r}."
            )
        if top_level_entries != {"qb_cubie"}:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' must expose only top-level 'qb_cubie'; "
                f"found {sorted(top_level_entries)!r}."
            )

        dist_info = next(iter(dist_info_dirs))

        top_level_member = f"{dist_info}/top_level.txt"
        if top_level_member in member_set:
            declared_top_level = {
                line.strip()
                for line in archive.read(top_level_member).decode("utf-8").splitlines()
                if line.strip()
            }
            if declared_top_level != {"qb_cubie"}:
                raise RuntimeError(
                    f"Wheel '{wheel_path.name}' has unexpected '{top_level_member}' entries "
                    f"{sorted(declared_top_level)!r}; expected ['qb_cubie']."
                )

        entry_points_member = f"{dist_info}/entry_points.txt"
        if entry_points_member not in member_set:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' is missing '{entry_points_member}'."
            )
        parser = _CaseSensitiveConfigParser(interpolation=None)
        try:
            parser.read_string(archive.read(entry_points_member).decode("utf-8"))
        except configparser.Error as exc:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' has invalid '{entry_points_member}': {exc}"
            ) from exc
        if not parser.has_section("console_scripts"):
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' is missing [console_scripts] in '{entry_points_member}'."
            )
        console_scripts = set(parser.options("console_scripts"))
        if console_scripts != {"qb-cubie"}:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' has unexpected console_scripts "
                f"{sorted(console_scripts)!r}; expected ['qb-cubie']."
            )

        metadata_member = f"{dist_info}/METADATA"
        if metadata_member not in member_set:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' is missing '{metadata_member}'."
            )
        metadata = email.message_from_bytes(archive.read(metadata_member))
        provides_extras = {
            value.strip().lower()
            for value in metadata.get_all("Provides-Extra", [])
            if value.strip()
        }
        if "linters" not in provides_extras:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' METADATA is missing required Provides-Extra "
                f"'linters'; found {sorted(provides_extras)!r}."
            )
        forbidden_extras = provides_extras & {"benchmarks", "swebench"}
        if forbidden_extras:
            raise RuntimeError(
                f"Wheel '{wheel_path.name}' METADATA contains forbidden Provides-Extra "
                f"{sorted(forbidden_extras)!r}."
            )


def build_public_exports_probe(
    exports: tuple[str, ...] = REQUIRED_PUBLIC_BASE_EXPORTS,
) -> str:
    """Build a Python snippet verifying required public exports and a minimal EBT run."""
    return (
        f"expected = {exports!r}\n"
        "import qb_cubie\n"
        "exported = set(qb_cubie.__all__)\n"
        "missing_all = [name for name in expected if name not in exported]\n"
        "assert not missing_all, f'Missing exports in qb_cubie.__all__: {missing_all!r}'\n"
        "missing_attrs = [name for name in expected if not hasattr(qb_cubie, name)]\n"
        "assert not missing_attrs, f'Unresolvable attributes on qb_cubie: {missing_attrs!r}'\n"
        "assert qb_cubie.EBT(\n"
        "    target=sum,\n"
        "    pre=qb_cubie.WorldState(args=([1, 2],)),\n"
        "    post=qb_cubie.WorldState(returns=3),\n"
        ").run().evaluation is True\n"
    )


def verify_installed_public_exports(
    python: Path,
    *,
    cwd: Path,
    env: dict[str, str],
    exports: tuple[str, ...] = REQUIRED_PUBLIC_BASE_EXPORTS,
    timeout: int = 300,
) -> None:
    """Verify required public base exports in an isolated core virtual environment."""
    subprocess.run(
        [str(python), "-I", "-c", build_public_exports_probe(exports)],
        cwd=cwd,
        env=env,
        check=True,
        timeout=timeout,
    )


def build_consumer_mypy_command(
    python: Path,
    *,
    config_file: Path,
    cache_dir: Path,
    snippet: str,
    target_python: Path | None = None,
) -> list[str]:
    """Build a cross-platform strict consumer mypy command using an explicit config file."""
    command = [
        str(python),
        "-I",
        "-m",
        "mypy",
        "--config-file",
        str(config_file),
        "--cache-dir",
        str(cache_dir),
        "--no-incremental",
    ]
    if target_python is not None:
        command.extend(["--python-executable", str(target_python)])
    command.extend(["-c", snippet])
    return command


def _run_consumer_mypy_probe(
    python: Path,
    *,
    work_dir: Path,
    config_file: Path,
    cache_dir: Path,
    env: dict[str, str],
    snippet: str,
    target_python: Path | None,
    timeout: int,
) -> subprocess.CompletedProcess[str]:
    """Execute one isolated consumer mypy probe and capture stdout and stderr."""
    command = build_consumer_mypy_command(
        python,
        config_file=config_file,
        cache_dir=cache_dir,
        snippet=snippet,
        target_python=target_python,
    )
    return subprocess.run(
        command,
        cwd=work_dir,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )


def verify_consumer_mypy(
    python: Path,
    *,
    work_dir: Path,
    env: dict[str, str],
    target_python: Path | None = None,
    timeout: int = 300,
) -> None:
    """Verify strict external consumer mypy resolution and typed assignment rejection."""
    config_file = work_dir / "consumer_mypy.ini"
    config_file.write_text("[mypy]\n", encoding="utf-8")
    cache_dir = work_dir / "mypy-consumer-cache"
    consumer_env = {
        key: value for key, value in env.items() if not key.startswith("MYPY")
    }

    for label, snippet in (
        ("import", "import qb_cubie"),
        ("public-exports", _CONSUMER_EXPORTS_SNIPPET),
    ):
        result = _run_consumer_mypy_probe(
            python,
            work_dir=work_dir,
            config_file=config_file,
            cache_dir=cache_dir,
            env=consumer_env,
            snippet=snippet,
            target_python=target_python,
            timeout=timeout,
        )
        if (
            result.returncode != 0
            or "[import-untyped]" in result.stdout
            or result.stderr.strip() != ""
        ):
            raise RuntimeError(
                f"Consumer mypy {label} probe failed (rc={result.returncode}): "
                f"stdout={result.stdout!r} stderr={result.stderr!r}"
            )

    negative = _run_consumer_mypy_probe(
        python,
        work_dir=work_dir,
        config_file=config_file,
        cache_dir=cache_dir,
        env=consumer_env,
        snippet=_CONSUMER_NEGATIVE_SNIPPET,
        target_python=target_python,
        timeout=timeout,
    )
    if (
        negative.returncode != 1
        or "[assignment]" not in negative.stdout
        or "[import-untyped]" in negative.stdout
    ):
        raise RuntimeError(
            f"Consumer mypy negative counter-probe did not report [assignment] "
            f"(rc={negative.returncode}): stdout={negative.stdout!r} stderr={negative.stderr!r}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel_dir", type=Path, help="Directory containing exactly one qb-cubie wheel")
    args = parser.parse_args()
    wheels = list(args.wheel_dir.resolve().glob("qb_cubie-*.whl"))
    if len(wheels) != 1:
        parser.error(f"Expected exactly one qb-cubie wheel, found {len(wheels)} in {args.wheel_dir}")
    verify_wheel_typing_marker(wheels[0])
    verify_wheel_manifest(wheels[0])

    # Do not inherit source paths, Python startup hooks or pytest configuration.
    with tempfile.TemporaryDirectory(prefix="qb-cubie-wheel-") as temporary:
        root = Path(temporary).resolve()
        if root.is_relative_to(PROJECT_ROOT):
            raise RuntimeError("The temporary test directory must be outside the checkout (check TMPDIR/TEMP)")
        virtualenv = root / "venv"
        venv.EnvBuilder(with_pip=True, symlinks=os.name != "nt").create(virtualenv)
        python = virtualenv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        environment = build_wheel_environment(os.environ, python=python, virtualenv=virtualenv)
        tests = root / "tests"
        tests.mkdir()
        for filename in ("smoke_installed.py", "tk_contract.py"):
            shutil.copy2(PROJECT_ROOT / "tests" / "wheel" / filename, tests / filename)
        config = root / "pytest.ini"
        config.write_text("[pytest]\n", encoding="utf-8")

        def run(*arguments, timeout=300):
            subprocess.run(
                [str(python), "-I", *arguments], cwd=root, env=environment,
                check=True, timeout=timeout,
            )

        run("-m", "pip", "install", "--disable-pip-version-check", str(wheels[0]))
        run("-m", "pip", "check")
        run(
            "-c",
            "import importlib.util; from pathlib import Path; import sys; import qb_cubie; "
            "assert all(importlib.util.find_spec(name) is None for name in "
            "('cubie', 'ollama_agents', 'cubie_benchmarks', 'pytest', 'hypothesis', 'xdist', "
            "'ruff', 'libcst', 'mypy', 'pylint', 'fsspec', 'path')); "
            "scripts_dir = Path(sys.executable).resolve().parent; "
            "assert not (scripts_dir / 'cubie-bench').exists() "
            "and not (scripts_dir / 'cubie-bench.exe').exists(); "
            "assert qb_cubie.EBT(target=sum, pre=qb_cubie.WorldState(args=([1, 2],)), "
            "post=qb_cubie.WorldState(returns=3)).run().evaluation is True",
        )
        verify_installed_public_exports(python, cwd=root, env=environment)
        run("-m", "pip", "install", "--disable-pip-version-check", "pytest==9.2.0")
        for profile in ("core", "linters"):
            if profile == "linters":
                run("-m", "pip", "install", "--disable-pip-version-check", f"{wheels[0]}[linters]")
            environment["QB_CUBIE_WHEEL_PROFILE"] = profile
            run("-m", "pip", "check")
            if profile == "linters":
                verify_consumer_mypy(python, work_dir=root, env=environment)
            run("-m", "pytest", "-q", "--import-mode=importlib", "-c", str(config), str(tests / "smoke_installed.py"))


if __name__ == "__main__":
    main()
