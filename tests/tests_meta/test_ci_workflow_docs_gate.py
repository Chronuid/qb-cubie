"""Meta-Gate: Check BUG-009 CI path classifier and docs-only workflow routing in .github/workflows/ci.yml."""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from qb_cubie import EBT, TempFS, WorldState

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CLASSIFIER_PATH = PROJECT_ROOT / "scripts" / "classify_ci_changes.py"
CI_WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "ci.yml"


def _load_classifier_module() -> ModuleType:
    """Lazily load scripts/classify_ci_changes.py so Phase-Red pytest collection stays clean."""
    if not CLASSIFIER_PATH.is_file():
        raise FileNotFoundError(f"Missing CI classifier script: {CLASSIFIER_PATH}")
    spec = importlib.util.spec_from_file_location("classify_ci_changes", CLASSIFIER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _project_decision(decision: Any) -> dict[str, bool]:
    """Extract routing booleans and mutual-exclusivity invariant from ChangeDecision."""
    docs_only = bool(decision.docs_only)
    run_docs_gate = bool(decision.run_docs_gate)
    run_full_matrix = bool(decision.run_full_matrix)
    return {
        "docs_only": docs_only,
        "run_docs_gate": run_docs_gate,
        "run_full_matrix": run_full_matrix,
        "exclusive_invariant": (run_docs_gate == docs_only) and (run_full_matrix == (not docs_only)),
    }


def _git(repo: Path, *args: str) -> str:
    """Run a git command inside repo and return stripped stdout."""
    proc = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    return proc.stdout.strip()


def _commit_file(repo: Path, rel_path: str, content: str, message: str) -> str:
    """Write or update rel_path inside repo, commit it, and return the commit SHA."""
    target = repo / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    _git(repo, "add", rel_path)
    _git(repo, "commit", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def _seed_temp_git_repo(repo: Path) -> dict[str, str]:
    """Create a temporary Git repository with base, docs-only, and code commits plus origin/main."""
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "Cubie CI Test")
    _git(repo, "config", "user.email", "ci-test@cubie.local")
    base_sha = _commit_file(repo, "README.md", "# Base\n", "chore: init base")
    _git(repo, "update-ref", "refs/remotes/origin/main", base_sha)
    docs_sha = _commit_file(repo, "docs/GUIDE_TGD.md", "# Docs\n", "docs: add guide")
    code_sha = _commit_file(repo, "src/app.py", "def ok() -> int:\n    return 1\n", "feat: add app")
    return {"base_sha": base_sha, "docs_sha": docs_sha, "code_sha": code_sha}


def _parse_github_output(output_file: Path) -> dict[str, str]:
    """Parse key=value lines written to GITHUB_OUTPUT."""
    parsed: dict[str, str] = {}
    for line in output_file.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, val = line.split("=", 1)
            parsed[key.strip()] = val.strip()
    return parsed


def _strip_yaml_comment(line: str) -> str:
    """Remove trailing unquoted YAML comments from a single line."""
    in_single = False
    in_double = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (idx == 0 or line[idx - 1].isspace()):
            return line[:idx].rstrip()
    return line.rstrip()


def _extract_top_section(text: str, section_name: str) -> list[str]:
    """Return raw lines belonging to a top-level YAML key in .github/workflows/ci.yml."""
    lines = text.splitlines()
    captured: list[str] = []
    in_section = False
    for line in lines:
        stripped = line.strip()
        if not in_section:
            if re.match(rf"^{re.escape(section_name)}:\s*$", line):
                in_section = True
            continue
        if stripped and not line[0].isspace() and not stripped.startswith("#"):
            break
        captured.append(line)
    return captured


def _extract_jobs_blocks(text: str) -> dict[str, str]:
    """Split the top-level jobs: section into {job_id: job_block_text} using stdlib only."""
    jobs_lines = _extract_top_section(text, "jobs")
    blocks: dict[str, list[str]] = {}
    current_job: str | None = None
    for line in jobs_lines:
        match = re.match(r"^  ([A-Za-z0-9_-]+):\s*(?:#.*)?$", line)
        if match:
            current_job = match.group(1)
            blocks[current_job] = [line]
        elif current_job is not None:
            blocks[current_job].append(line)
    return {name: "\n".join(lines) for name, lines in blocks.items()}


def _extract_run_blocks(workflow_text: str) -> list[str]:
    """Extract all single-line and multiline YAML run: command bodies from a workflow."""
    lines = workflow_text.splitlines()
    runs: list[str] = []
    idx = 0
    while idx < len(lines):
        raw = lines[idx]
        match = re.match(r"^(\s*)(?:-\s*)?run:\s*(.*)$", raw)
        if not match:
            idx += 1
            continue
        base_indent = len(match.group(1))
        rest = match.group(2).strip()
        if rest in {"|", "|-", "|+", ">", ">-", ">+"}:
            block: list[str] = []
            idx += 1
            while idx < len(lines):
                sub = lines[idx]
                if sub.strip() == "":
                    block.append("")
                    idx += 1
                    continue
                sub_indent = len(sub) - len(sub.lstrip(" "))
                if sub_indent <= base_indent:
                    break
                block.append(sub)
                idx += 1
            runs.append("\n".join(block))
            continue
        runs.append(rest)
        idx += 1
    return runs


# ======================================================================================================================
# M9: Fail-Safe on empty or None changed-file lists (anti all([]) == True)
# ======================================================================================================================


@pytest.mark.parametrize("raw_paths", [[], (), None], ids=["empty-list", "empty-tuple", "none"])
def test_ebt_m9_classify_paths_empty_or_none_forces_full_matrix(raw_paths: Any) -> None:
    """Mutant M9: Empty or None path collections should fail safe to run_full_matrix=True."""

    def run_classify() -> dict[str, bool]:
        mod = _load_classifier_module()
        return _project_decision(mod.classify_paths(raw_paths))

    EBT(
        target=run_classify,
        post=WorldState(
            returns={
                "docs_only": False,
                "run_docs_gate": False,
                "run_full_matrix": True,
                "exclusive_invariant": True,
            }
        ),
        custom_id=f"bug009_m9_empty_{type(raw_paths).__name__}",
    ).run()


# ======================================================================================================================
# M10: Positive & negative path allowlist matrix
# ======================================================================================================================


@pytest.mark.parametrize(
    "path",
    [
        "docs/GUIDE_TGD.md",
        "docs/.assets/cubie-small.png",
        "README.md",
        "KNOWN_ISSUES.md",
        "CHANGELOG.md",
        "tests/README.md",
    ],
    ids=["docs-guide", "docs-asset", "root-readme", "root-known-issues", "root-changelog", "tests-readme"],
)
def test_ebt_m10_docs_only_allowlist_positive_paths(path: str) -> None:
    """Mutant M10: Allowed docs paths should route exclusively to the fast docs gate."""

    def classify_single() -> dict[str, Any]:
        mod = _load_classifier_module()
        return {
            "is_docs": mod.is_docs_only_path(path),
            **_project_decision(mod.classify_paths([path])),
        }

    EBT(
        target=classify_single,
        post=WorldState(
            returns={
                "is_docs": True,
                "docs_only": True,
                "run_docs_gate": True,
                "run_full_matrix": False,
                "exclusive_invariant": True,
            }
        ),
        custom_id=f"bug009_m10_pos_{path.replace('/', '_').replace('.', '_')}",
    ).run()


@pytest.mark.parametrize(
    "path",
    [
        "src/qb_cubie/cli.py",
        "tests/test_doc_frame.py",
        "tests/test_doc_ensurance.py",
        "pyproject.toml",
        "uv.lock",
        "scripts/classify_ci_changes.py",
        ".github/workflows/ci.yml",
        ".github/PULL_REQUEST_TEMPLATE.md",
        "docs/../src/qb_cubie/cli.py",
        "",
    ],
    ids=[
        "src-cli",
        "test-doc-frame",
        "test-doc-ensurance",
        "pyproject",
        "uv-lock",
        "classifier-script",
        "ci-yml",
        "github-pr-template",
        "path-traversal",
        "empty-string",
    ],
)
def test_ebt_m10_non_docs_paths_force_full_matrix(path: str) -> None:
    """Mutant M10: Non-docs, test, config, traversal, and blank paths should fail safe to full matrix."""

    def classify_single() -> dict[str, Any]:
        mod = _load_classifier_module()
        return {
            "is_docs": mod.is_docs_only_path(path),
            **_project_decision(mod.classify_paths([path])),
        }

    EBT(
        target=classify_single,
        post=WorldState(
            returns={
                "is_docs": False,
                "docs_only": False,
                "run_docs_gate": False,
                "run_full_matrix": True,
                "exclusive_invariant": True,
            }
        ),
        custom_id=f"bug009_m10_neg_{path.replace('/', '_').replace('.', '_') or 'blank'}",
    ).run()


def test_ebt_m10_mixed_and_multi_docs_lists() -> None:
    """Mutant M10: Mixed docs+code lists should force full matrix while pure multi-docs lists take docs gate."""

    def run_multi(paths: list[str]) -> dict[str, bool]:
        mod = _load_classifier_module()
        return _project_decision(mod.classify_paths(paths))

    EBT(
        target=run_multi,
        pre=WorldState(args=(["docs/README.md", "src/qb_cubie/cli.py"],)),
        post=WorldState(
            returns={
                "docs_only": False,
                "run_docs_gate": False,
                "run_full_matrix": True,
                "exclusive_invariant": True,
            }
        ),
        custom_id="bug009_m10_mixed_list",
    ).run()

    EBT(
        target=run_multi,
        pre=WorldState(args=(["docs/GUIDE_TGD.md", "README.md", "tests/README.md"],)),
        post=WorldState(
            returns={
                "docs_only": True,
                "run_docs_gate": True,
                "run_full_matrix": False,
                "exclusive_invariant": True,
            }
        ),
        custom_id="bug009_m10_multi_docs_list",
    ).run()


# ======================================================================================================================
# M11: GitHub event & git subprocess resolution + GITHUB_OUTPUT contract
# ======================================================================================================================


@pytest.mark.parametrize(
    "scenario, expected_outputs",
    [
        (
            "workflow_dispatch",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
        (
            "unknown_event",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
        (
            "push_zero_sha",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
        (
            "push_invalid_before",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
        (
            "push_docs_only",
            {"docs_only": "true", "run_docs_gate": "true", "run_full_matrix": "false"},
        ),
        (
            "push_code_change",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
        (
            "pull_request_docs_only",
            {"docs_only": "true", "run_docs_gate": "true", "run_full_matrix": "false"},
        ),
        (
            "pull_request_code_change",
            {"docs_only": "false", "run_docs_gate": "false", "run_full_matrix": "true"},
        ),
    ],
)
def test_ebt_m11_git_event_classification_and_github_output(
    scenario: str, expected_outputs: dict[str, str]
) -> None:
    """Mutant M11: Classifier should resolve push/pull_request git diffs and write GITHUB_OUTPUT."""

    def run_event_subprocess() -> dict[str, Any]:
        assert CLASSIFIER_PATH.is_file(), f"Missing CI classifier script: {CLASSIFIER_PATH}"
        repo = Path.cwd() / "repo"
        repo.mkdir(parents=True, exist_ok=True)
        shas = _seed_temp_git_repo(repo)
        output_file = Path.cwd() / "github_output.txt"
        env = dict(os.environ)
        env["GITHUB_OUTPUT"] = str(output_file)
        if scenario == "workflow_dispatch":
            env["GITHUB_EVENT_NAME"] = "workflow_dispatch"
        elif scenario == "unknown_event":
            env["GITHUB_EVENT_NAME"] = "schedule"
        elif scenario == "push_zero_sha":
            env["GITHUB_EVENT_NAME"] = "push"
            env["GITHUB_BEFORE_SHA"] = "0" * 40
            env["GITHUB_SHA"] = shas["docs_sha"]
        elif scenario == "push_invalid_before":
            env["GITHUB_EVENT_NAME"] = "push"
            env["GITHUB_BEFORE_SHA"] = "deadbeef" * 5
            env["GITHUB_SHA"] = shas["docs_sha"]
        elif scenario == "push_docs_only":
            env["GITHUB_EVENT_NAME"] = "push"
            env["GITHUB_BEFORE_SHA"] = shas["base_sha"]
            env["GITHUB_SHA"] = shas["docs_sha"]
        elif scenario == "push_code_change":
            env["GITHUB_EVENT_NAME"] = "push"
            env["GITHUB_BEFORE_SHA"] = shas["docs_sha"]
            env["GITHUB_SHA"] = shas["code_sha"]
        elif scenario == "pull_request_docs_only":
            _git(repo, "checkout", "-q", shas["docs_sha"])
            env["GITHUB_EVENT_NAME"] = "pull_request"
            env["GITHUB_BASE_REF"] = "main"
        elif scenario == "pull_request_code_change":
            _git(repo, "checkout", "-q", shas["code_sha"])
            env["GITHUB_EVENT_NAME"] = "pull_request"
            env["GITHUB_BASE_REF"] = "main"

        proc = subprocess.run(
            [sys.executable, str(CLASSIFIER_PATH)],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        assert proc.returncode == 0, f"Classifier failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}"
        return {
            "returncode": proc.returncode,
            "outputs": _parse_github_output(output_file),
        }

    EBT(
        target=run_event_subprocess,
        arena=TempFS(),
        post=WorldState(returns={"returncode": 0, "outputs": expected_outputs}),
        custom_id=f"bug009_m11_event_{scenario}",
    ).run()


# ======================================================================================================================
# M12: Stdlib structural & security contract on .github/workflows/ci.yml (no PyYAML!)
# ======================================================================================================================


def test_ebt_m12_ci_workflow_changes_job_contract() -> None:
    """Mutant M12: ci.yml should define changes job with outputs, fetch-depth: 0, script call, and env-only context."""

    def inspect_changes_job() -> dict[str, bool]:
        text = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
        jobs = _extract_jobs_blocks(text)
        changes = jobs.get("changes", "")
        run_bodies = _extract_run_blocks(text)
        return {
            "has_changes_job": bool(changes),
            "has_outputs": all(key in changes for key in ("docs_only:", "run_docs_gate:", "run_full_matrix:")),
            "has_fetch_depth_zero": bool(re.search(r"fetch-depth:\s*0\b", changes)),
            "calls_classifier_script": "scripts/classify_ci_changes.py" in changes,
            "passes_github_ctx_via_env": "env:" in changes and "${{ github." in changes,
            "no_inline_expressions_in_run": all("${{" not in body for body in run_bodies),
        }

    EBT(
        target=inspect_changes_job,
        post=WorldState(
            returns={
                "has_changes_job": True,
                "has_outputs": True,
                "has_fetch_depth_zero": True,
                "calls_classifier_script": True,
                "passes_github_ctx_via_env": True,
                "no_inline_expressions_in_run": True,
            }
        ),
        custom_id="bug009_m12_changes_job_contract",
    ).run()


def test_ebt_m12_ci_workflow_docs_job_contract() -> None:
    """Mutant M12: ci.yml should define docs job on ubuntu-24.04 gated on run_docs_gate running doc gates."""

    def inspect_docs_job() -> dict[str, bool]:
        text = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
        docs = _extract_jobs_blocks(text).get("docs", "")
        return {
            "has_docs_job": bool(docs),
            "runs_on_ubuntu": bool(re.search(r"runs-on:\s*ubuntu-24\.04\b", docs)),
            "needs_changes": bool(re.search(r"needs:\s*changes\b", docs)),
            "if_run_docs_gate": "needs.changes.outputs.run_docs_gate == 'true'" in docs,
            "runs_doc_gates": "tests/test_doc_frame.py tests/test_doc_ensurance.py" in docs,
        }

    EBT(
        target=inspect_docs_job,
        post=WorldState(
            returns={
                "has_docs_job": True,
                "runs_on_ubuntu": True,
                "needs_changes": True,
                "if_run_docs_gate": True,
                "runs_doc_gates": True,
            }
        ),
        custom_id="bug009_m12_docs_job_contract",
    ).run()


def test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners() -> None:
    """Mutant M12: wheel & tests jobs should gate on run_full_matrix, permissions should stay read-only, 3-OS matrix active."""

    def inspect_gating_and_security() -> dict[str, bool]:
        text = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
        perms = "\n".join(_extract_top_section(text, "permissions"))
        jobs = _extract_jobs_blocks(text)
        wheel = jobs.get("wheel", "")
        tests_job = jobs.get("tests", "")
        active_lines = [_strip_yaml_comment(line) for line in text.splitlines()]
        active_os_lines = [line.strip() for line in active_lines if line.strip().startswith("os:")]
        return {
            "permissions_contents_read": bool(re.search(r"contents:\s*read\b", perms)),
            "wheel_needs_changes": bool(re.search(r"needs:\s*changes\b", wheel)),
            "wheel_if_full_matrix": "needs.changes.outputs.run_full_matrix == 'true'" in wheel,
            "tests_needs_changes": bool(re.search(r"needs:\s*changes\b", tests_job)),
            "tests_if_full_matrix": "needs.changes.outputs.run_full_matrix == 'true'" in tests_job,
            "active_3os_matrix": len(active_os_lines) == 2
            and all("windows-2022" in line for line in active_os_lines),
            "expected_active_os_matrices": active_os_lines
            == [
                "os: [ubuntu-24.04, macos-15, windows-2022]",
                "os: [ubuntu-24.04, macos-15, windows-2022]",
            ],
        }

    EBT(
        target=inspect_gating_and_security,
        post=WorldState(
            returns={
                "permissions_contents_read": True,
                "wheel_needs_changes": True,
                "wheel_if_full_matrix": True,
                "tests_needs_changes": True,
                "tests_if_full_matrix": True,
                "active_3os_matrix": True,
                "expected_active_os_matrices": True,
            }
        ),
        custom_id="bug009_m12_full_matrix_gating_and_runners",
    ).run()
