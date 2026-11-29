"""Classify GitHub Actions changed paths to route docs-only commits away from the full CI matrix."""

from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

_ZERO_SHA_RE = re.compile(r"^0+$")


@dataclass(frozen=True)
class ChangeDecision:
    """Immutable CI routing decision produced by change classification."""

    docs_only: bool
    run_docs_gate: bool
    run_full_matrix: bool
    reason: str = ""


def is_docs_only_path(raw_path: object) -> bool:
    """Return True only when raw_path belongs strictly to the documentation allowlist."""
    if not isinstance(raw_path, str):
        return False
    norm = raw_path.strip().replace("\\", "/")
    if not norm or norm.startswith("/") or norm.endswith("/"):
        return False
    parts = norm.split("/")
    if any(part in {"", ".."} for part in parts):
        return False
    if norm.startswith("docs/") and len(norm) > 5:
        return True
    if "/" not in norm and norm.endswith(".md"):
        return True
    return norm == "tests/README.md"


def classify_paths(paths: Sequence[str] | None) -> ChangeDecision:
    """Classify a collection of changed paths with fail-safe fallback to the full matrix."""
    if paths is None:
        return ChangeDecision(docs_only=False, run_docs_gate=False, run_full_matrix=True, reason="unresolved-diff")
    path_list = list(paths)
    if not path_list:
        return ChangeDecision(docs_only=False, run_docs_gate=False, run_full_matrix=True, reason="empty-diff")
    docs_only = all(is_docs_only_path(path) for path in path_list)
    reason = "docs-only" if docs_only else "non-docs-present"
    return ChangeDecision(
        docs_only=docs_only,
        run_docs_gate=docs_only,
        run_full_matrix=not docs_only,
        reason=reason,
    )


def _run_git(args: Sequence[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[bytes] | None:
    """Execute a git command safely and return None on OS or timeout failure."""
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None


def _parse_nul_paths(raw: bytes) -> list[str]:
    """Decode NUL-delimited git diff --name-only output into relative path strings."""
    return [entry.decode("utf-8", errors="surrogateescape") for entry in raw.split(b"\x00") if entry]


def _git_diff_names(diff_spec: str, *, base_sha: str | None = None, cwd: Path | None = None) -> list[str] | None:
    """Run git diff -z --name-only for a validated ref range or return None on failure."""
    args = ["-c", "core.quotePath=false", "diff", "-z", "--name-only"]
    if base_sha is not None:
        args.extend([base_sha, diff_spec])
    else:
        args.append(diff_spec)
    proc = _run_git(args, cwd=cwd)
    if proc is None or proc.returncode != 0:
        return None
    return _parse_nul_paths(proc.stdout)


def _resolve_push_paths(environ: Mapping[str, str], *, cwd: Path | None = None) -> list[str] | None:
    """Resolve changed file paths for a GitHub push event."""
    before = environ.get("GITHUB_BEFORE_SHA", "").strip()
    sha = environ.get("GITHUB_SHA", "").strip() or "HEAD"
    if not before or _ZERO_SHA_RE.match(before):
        return None
    check = _run_git(["cat-file", "-e", f"{before}^{{commit}}"], cwd=cwd)
    if check is None or check.returncode != 0:
        return None
    return _git_diff_names(sha, base_sha=before, cwd=cwd)


def _resolve_pr_paths(environ: Mapping[str, str], *, cwd: Path | None = None) -> list[str] | None:
    """Resolve changed file paths for a GitHub pull_request event."""
    base_ref = environ.get("GITHUB_BASE_REF", "").strip()
    if not base_ref:
        return None
    for candidate in (f"origin/{base_ref}", base_ref):
        verify = _run_git(["rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}"], cwd=cwd)
        if verify is not None and verify.returncode == 0:
            return _git_diff_names(f"{candidate}...HEAD", cwd=cwd)
    return None


def resolve_changed_paths(env: Mapping[str, str] | None = None, *, cwd: Path | None = None) -> list[str] | None:
    """Resolve changed repository paths from GitHub Actions environment variables."""
    environ = os.environ if env is None else env
    event = environ.get("GITHUB_EVENT_NAME", "").strip()
    if event == "push":
        return _resolve_push_paths(environ, cwd=cwd)
    if event in {"pull_request", "pull_request_target"}:
        return _resolve_pr_paths(environ, cwd=cwd)
    return None


def classify_event(env: Mapping[str, str] | None = None, *, cwd: Path | None = None) -> ChangeDecision:
    """Classify the current GitHub Actions event into docs-only vs. full-matrix routing."""
    return classify_paths(resolve_changed_paths(env, cwd=cwd))


def write_github_output(decision: ChangeDecision, output_path: str | None) -> None:
    """Append CI routing booleans to GITHUB_OUTPUT when configured."""
    if not output_path:
        return
    lines = (
        f"docs_only={str(decision.docs_only).lower()}\n"
        f"run_docs_gate={str(decision.run_docs_gate).lower()}\n"
        f"run_full_matrix={str(decision.run_full_matrix).lower()}\n"
    )
    with Path(output_path).open("a", encoding="utf-8") as handle:
        handle.write(lines)


def main() -> int:
    """Classify CI changes, populate GITHUB_OUTPUT, and log the routing decision."""
    decision = classify_event()
    write_github_output(decision, os.environ.get("GITHUB_OUTPUT"))
    print(
        f"docs_only={str(decision.docs_only).lower()} "
        f"run_docs_gate={str(decision.run_docs_gate).lower()} "
        f"run_full_matrix={str(decision.run_full_matrix).lower()} "
        f"reason={decision.reason}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
