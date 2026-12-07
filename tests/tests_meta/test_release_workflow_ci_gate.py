"""Meta-Gate: Check BUG-011 release workflow CI-matrix and docs gating via workflow_call."""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from qb_cubie import EBT, WorldState

pytestmark = pytest.mark.meta

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CI_WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "ci.yml"
RELEASE_WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "release.yml"
CLASSIFIER_PATH = PROJECT_ROOT / "scripts" / "classify_ci_changes.py"

EXPECTED_LOCAL_CI_WORKFLOW = "./.github/workflows/ci.yml"
_BLOCK_SCALAR_MARKERS = frozenset({"|", "|-", "|+", ">", ">-", ">+"})
_GATE_BYPASS_RE = re.compile(r"\b(?:always|failure)\s*\(", re.IGNORECASE)
_BROKEN_WORKFLOW_CALL_EVENT_RE = re.compile(r"github\.event_name\s*==\s*['\"]workflow_call['\"]")
_FORCE_FULL_CI_BRANCH_RE = re.compile(r"^\(?\s*inputs\.force_full_ci\s*==\s*true\s*\)?$")


def _load_classifier_module() -> ModuleType:
    """Lazily load scripts/classify_ci_changes.py via stdlib importlib."""
    if not CLASSIFIER_PATH.is_file():
        raise FileNotFoundError(f"Missing CI classifier script: {CLASSIFIER_PATH}")
    spec = importlib.util.spec_from_file_location("classify_ci_changes", CLASSIFIER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _strip_yaml_comment(line: str) -> str:
    """Remove trailing unquoted YAML comments while preserving quoted '#' characters."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (idx == 0 or line[idx - 1].isspace()):
            return line[:idx].rstrip()
    return line.rstrip()


def _unquote_yaml_scalar(raw: str) -> str:
    """Strip surrounding whitespace and matching single or double YAML quotes."""
    value = raw.strip()
    if len(value) >= 2 and value[0] == "'" and value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        return value[1:-1]
    return value


def _extract_top_section(text: str, section_name: str) -> list[str]:
    """Return raw lines belonging to a top-level YAML mapping key (indent 0)."""
    lines = text.splitlines()
    captured: list[str] = []
    in_section = False
    header_re = re.compile(rf"^{re.escape(section_name)}:\s*$")
    for line in lines:
        clean = _strip_yaml_comment(line)
        if not in_section:
            if header_re.match(clean):
                in_section = True
            continue
        if clean and not clean[0].isspace():
            break
        captured.append(line)
    return captured


def _extract_jobs_blocks(text: str) -> dict[str, list[str]]:
    """Split top-level jobs: section into {job_id: raw_job_lines} at 2-space indentation."""
    jobs_lines = _extract_top_section(text, "jobs")
    blocks: dict[str, list[str]] = {}
    current_job: str | None = None
    job_key_re = re.compile(r"^  ([A-Za-z0-9_-]+):\s*$")
    for line in jobs_lines:
        clean = _strip_yaml_comment(line)
        match = job_key_re.match(clean)
        if match:
            current_job = match.group(1)
            blocks[current_job] = [line]
        elif current_job is not None:
            blocks[current_job].append(line)
    return blocks


def _has_indented_key(lines: list[str], key: str, indent: int) -> bool:
    """Return True if an active YAML mapping key exists at the exact target indentation."""
    pattern = re.compile(rf"^ {{{indent}}}{re.escape(key)}:(?:\s.*)?$")
    return any(pattern.match(_strip_yaml_comment(line)) is not None for line in lines)


def _extract_indented_block(lines: list[str], key: str, indent: int) -> list[str]:
    """Return raw child lines belonging to a YAML key at exact indentation."""
    header_re = re.compile(rf"^ {{{indent}}}{re.escape(key)}:\s*$")
    captured: list[str] = []
    in_block = False
    for line in lines:
        clean = _strip_yaml_comment(line)
        if not in_block:
            if header_re.match(clean):
                in_block = True
            continue
        if not clean:
            captured.append(line)
            continue
        sub_indent = len(clean) - len(clean.lstrip(" "))
        if sub_indent < indent:
            break
        if sub_indent == indent:
            stripped = clean.lstrip(" ")
            if not (stripped == "-" or stripped.startswith("- ")):
                break
        captured.append(line)
    return captured


def _extract_scalar_field(lines: list[str], key: str, indent: int) -> str | None:
    """Extract an inline or block-scalar string value for a key at exact indentation."""
    pattern = re.compile(rf"^ {{{indent}}}{re.escape(key)}:[ \t]*(.*)$")
    idx = 0
    while idx < len(lines):
        clean = _strip_yaml_comment(lines[idx])
        match = pattern.match(clean)
        if not match:
            idx += 1
            continue
        rest = match.group(1).strip()
        if not rest:
            return None
        if rest in _BLOCK_SCALAR_MARKERS:
            parts: list[str] = []
            idx += 1
            while idx < len(lines):
                sub = lines[idx]
                if not sub.strip():
                    idx += 1
                    continue
                sub_indent = len(sub) - len(sub.lstrip(" "))
                if sub_indent <= indent:
                    break
                parts.append(sub.strip())
                idx += 1
            return " ".join(parts) if parts else None
        return _unquote_yaml_scalar(rest)
    return None


def _parse_inline_yaml_list(scalar: str) -> list[str]:
    """Parse a bracketed inline YAML sequence like [ci, release] or ['**']."""
    inner = scalar[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    current: list[str] = []
    in_single = False
    in_double = False
    for ch in inner:
        if ch == "'" and not in_double:
            in_single = not in_single
            current.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            current.append(ch)
        elif ch == "," and not in_single and not in_double:
            item = _unquote_yaml_scalar("".join(current))
            if item:
                items.append(item)
            current = []
        else:
            current.append(ch)
    tail = _unquote_yaml_scalar("".join(current))
    if tail:
        items.append(tail)
    return items


def _parse_yaml_list_field(lines: list[str], key: str, indent: int) -> list[str]:
    """Parse scalar, inline-list, or block-list values for a key at exact indentation."""
    scalar = _extract_scalar_field(lines, key, indent)
    if scalar is not None:
        if scalar.startswith("[") and scalar.endswith("]"):
            return _parse_inline_yaml_list(scalar)
        return [scalar]
    block = _extract_indented_block(lines, key, indent)
    items: list[str] = []
    for line in block:
        clean = _strip_yaml_comment(line).strip()
        if clean.startswith("- "):
            item = _unquote_yaml_scalar(clean[2:])
            if item:
                items.append(item)
    return items


def _parse_needs_field(job_lines: list[str]) -> set[str]:
    """Parse a GitHub Actions job needs: field (scalar, inline list, or block list)."""
    return set(_parse_yaml_list_field(job_lines, "needs", indent=4))


def _parse_flat_mapping(lines: list[str]) -> dict[str, str]:
    """Parse flat indented key: value entries inside a YAML mapping block."""
    mapping: dict[str, str] = {}
    pair_re = re.compile(r"^[ ]+([A-Za-z0-9_-]+):[ \t]*(.+)$")
    for line in lines:
        clean = _strip_yaml_comment(line)
        match = pair_re.match(clean)
        if match:
            mapping[match.group(1)] = _unquote_yaml_scalar(match.group(2))
    return mapping


def _parse_permissions_from_section(section_lines: list[str]) -> dict[str, str]:
    """Parse top-level permissions: lines into {scope: level}."""
    return _parse_flat_mapping(section_lines)


def _parse_job_permissions(job_lines: list[str]) -> dict[str, str]:
    """Parse job-level permissions: into {scope: level}, preserving scalar shorthands."""
    scalar = _extract_scalar_field(job_lines, "permissions", indent=4)
    if scalar is not None:
        return {"__scalar__": scalar}
    return _parse_flat_mapping(_extract_indented_block(job_lines, "permissions", indent=4))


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
        if rest in _BLOCK_SCALAR_MARKERS:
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


def _unwrap_expression(expr: str) -> str:
    """Strip an optional outer ${{ ... }} wrapper from a GitHub Actions expression."""
    stripped = expr.strip()
    if stripped.startswith("${{") and stripped.endswith("}}"):
        return stripped[3:-2].strip()
    return stripped


def _has_gate_bypass_condition(if_expr: str | None) -> bool:
    """Return True if an if: expression contains always() or failure() gate bypasses."""
    if if_expr is None:
        return False
    return _GATE_BYPASS_RE.search(_unwrap_expression(if_expr)) is not None


def _has_force_full_ci_or_output(if_expr: str | None, output_flag: str) -> bool:
    """Return True if if_expr is a disjunction of inputs.force_full_ci == true and output_flag."""
    if if_expr is None:
        return False
    body = _unwrap_expression(if_expr)
    branches = [part.strip() for part in body.split("||")]
    if len(branches) < 2:
        return False
    output_re = re.compile(rf"^\(?\s*needs\.changes\.outputs\.{re.escape(output_flag)}\s*==\s*['\"]true['\"]\s*\)?$")
    has_force = any(_FORCE_FULL_CI_BRANCH_RE.match(branch) is not None for branch in branches)
    has_output = any(output_re.match(branch) is not None for branch in branches)
    return has_force and has_output


def _has_broken_workflow_call_event_check(workflow_text: str) -> bool:
    """Return True if any active line checks github.event_name == 'workflow_call'."""
    return any(
        _BROKEN_WORKFLOW_CALL_EVENT_RE.search(_strip_yaml_comment(line)) is not None
        for line in workflow_text.splitlines()
    )


def _inspect_mr1_release_ci_dependency(release_text: str) -> dict[str, bool]:
    """Evaluate M-R1: release.yml defines a ci gate job and release depends on it."""
    jobs = _extract_jobs_blocks(release_text)
    ci_lines = jobs.get("ci", [])
    release_lines = jobs.get("release", [])
    release_active = "\n".join(_strip_yaml_comment(line) for line in release_lines)
    return {
        "has_min_three_jobs": len(jobs) >= 3,
        "has_ci_job": "ci" in jobs,
        "has_release_job": "release" in jobs,
        "ci_uses_local_workflow": _extract_scalar_field(ci_lines, "uses", 4) == EXPECTED_LOCAL_CI_WORKFLOW,
        "release_needs_ci": "ci" in _parse_needs_field(release_lines),
        "release_no_gate_bypass": not _has_gate_bypass_condition(_extract_scalar_field(release_lines, "if", 4)),
        "release_keeps_wheel_check": "scripts/check_wheel.py" in release_active,
    }


def _inspect_mr2_pypi_publish_gating(release_text: str) -> dict[str, bool]:
    """Evaluate M-R2: pypi-publish requires both ci and release without always()/failure() bypass."""
    jobs = _extract_jobs_blocks(release_text)
    pypi_lines = jobs.get("pypi-publish", [])
    pypi_if = _extract_scalar_field(pypi_lines, "if", 4)
    return {
        "has_pypi_publish_job": "pypi-publish" in jobs,
        "pypi_needs_ci_and_release": {"ci", "release"}.issubset(_parse_needs_field(pypi_lines)),
        "pypi_no_gate_bypass": not _has_gate_bypass_condition(pypi_if),
        "pypi_preserves_dispatch_guard": (
            pypi_if is not None and "workflow_dispatch" in pypi_if and "inputs.publish_pypi" in pypi_if
        ),
    }


def _inspect_mr3_local_ci_ref(release_text: str) -> dict[str, bool]:
    """Evaluate M-R3: jobs.ci pins exact local workflow path on GITHUB_SHA with valid caller schema."""
    jobs = _extract_jobs_blocks(release_text)
    ci_lines = jobs.get("ci", [])
    uses_val = _extract_scalar_field(ci_lines, "uses", 4)
    target_exists = (
        uses_val is not None
        and uses_val.startswith("./")
        and (PROJECT_ROOT / uses_val.removeprefix("./")).is_file()
    )
    return {
        "has_ci_job": "ci" in jobs,
        "uses_exact_local_ci_workflow": uses_val == EXPECTED_LOCAL_CI_WORKFLOW,
        "uses_has_no_external_ref": uses_val is not None and "@" not in uses_val and uses_val.startswith("./"),
        "target_workflow_file_exists": target_exists,
        "ci_caller_has_no_runs_on": _extract_scalar_field(ci_lines, "runs-on", 4) is None,
        "ci_caller_has_no_steps": not _has_indented_key(ci_lines, "steps", 4),
    }


def _inspect_mr4_workflow_call_and_input(ci_text: str, release_text: str) -> dict[str, bool]:
    """Evaluate M-R4: ci.yml exposes workflow_call.inputs.force_full_ci and release.yml passes true."""
    on_lines = _extract_top_section(ci_text, "on")
    workflow_call_lines = _extract_indented_block(on_lines, "workflow_call", indent=2)
    inputs_lines = _extract_indented_block(workflow_call_lines, "inputs", indent=4)
    force_lines = _extract_indented_block(inputs_lines, "force_full_ci", indent=6)
    force_props = _parse_flat_mapping(force_lines)

    release_jobs = _extract_jobs_blocks(release_text)
    ci_with_props = _parse_flat_mapping(_extract_indented_block(release_jobs.get("ci", []), "with", indent=4))
    return {
        "ci_has_workflow_call_trigger": _has_indented_key(on_lines, "workflow_call", indent=2),
        "ci_declares_force_full_ci_input": _has_indented_key(inputs_lines, "force_full_ci", indent=6),
        "force_full_ci_type_boolean": force_props.get("type") == "boolean",
        "force_full_ci_not_required": force_props.get("required") == "false",
        "force_full_ci_default_true": force_props.get("default") == "true",
        "release_ci_passes_force_full_ci_true": ci_with_props.get("force_full_ci") == "true",
    }


def _inspect_mr5_ci_matrix_and_docs_conditions(ci_text: str) -> dict[str, bool]:
    """Evaluate M-R5: docs, wheel, and tests force-run on inputs.force_full_ci without broken event_name."""
    jobs = _extract_jobs_blocks(ci_text)
    docs_lines = jobs.get("docs", [])
    wheel_lines = jobs.get("wheel", [])
    tests_lines = jobs.get("tests", [])
    return {
        "has_required_ci_jobs": {"changes", "docs", "wheel", "tests"}.issubset(jobs.keys()),
        "docs_forces_or_routes_on_flag": _has_force_full_ci_or_output(
            _extract_scalar_field(docs_lines, "if", 4),
            "run_docs_gate",
        ),
        "wheel_forces_or_routes_on_flag": _has_force_full_ci_or_output(
            _extract_scalar_field(wheel_lines, "if", 4),
            "run_full_matrix",
        ),
        "tests_forces_or_routes_on_flag": _has_force_full_ci_or_output(
            _extract_scalar_field(tests_lines, "if", 4),
            "run_full_matrix",
        ),
        "docs_wheel_tests_need_changes": all(
            "changes" in _parse_needs_field(job_lines) for job_lines in (docs_lines, wheel_lines, tests_lines)
        ),
        "no_broken_workflow_call_event_name_check": not _has_broken_workflow_call_event_check(ci_text),
    }


def _inspect_mr6_ci_push_trigger(ci_text: str) -> dict[str, bool]:
    """Evaluate M-R6: ci.yml on.push scopes to branches: ['**'] to avoid duplicate tag runs."""
    on_lines = _extract_top_section(ci_text, "on")
    push_lines = _extract_indented_block(on_lines, "push", indent=2)
    branches = _parse_yaml_list_field(push_lines, "branches", indent=4)
    return {
        "has_push_trigger": _has_indented_key(on_lines, "push", indent=2),
        "has_pull_request_trigger": _has_indented_key(on_lines, "pull_request", indent=2),
        "has_workflow_dispatch_trigger": _has_indented_key(on_lines, "workflow_dispatch", indent=2),
        "push_specifies_all_branches_wildcard": "**" in branches,
        "push_has_no_tags_filter": not _has_indented_key(push_lines, "tags", indent=4)
        and not _has_indented_key(push_lines, "tags-ignore", indent=4),
        "push_has_no_branches_ignore": not _has_indented_key(push_lines, "branches-ignore", indent=4),
    }


def _inspect_mr7_release_permissions_and_runs(release_text: str) -> dict[str, bool]:
    """Evaluate M-R7: Check whether release.yml applies least-privilege per job and zero inline ${{ in run: blocks."""
    top_perms = _parse_permissions_from_section(_extract_top_section(release_text, "permissions"))
    jobs = _extract_jobs_blocks(release_text)
    run_bodies = _extract_run_blocks(release_text)
    return {
        "top_level_permissions_read_only": top_perms == {"contents": "read"},
        "ci_job_permissions_read_only": "ci" in jobs and _parse_job_permissions(jobs["ci"]) == {"contents": "read"},
        "release_job_permissions_contents_write_only": (
            "release" in jobs and _parse_job_permissions(jobs["release"]) == {"contents": "write"}
        ),
        "pypi_job_permissions_id_token_write_only": (
            "pypi-publish" in jobs and _parse_job_permissions(jobs["pypi-publish"]) == {"id-token": "write"}
        ),
        "release_has_run_blocks": len(run_bodies) >= 1,
        "no_inline_expressions_in_release_run_blocks": all("${{" not in body for body in run_bodies),
    }


# ======================================================================================================================
# M-R1..M-R7: Deterministic RED release-workflow CI gating contracts (BUG-011)
# ======================================================================================================================


def test_ebt_mr1_release_job_depends_on_local_ci_workflow_call() -> None:
    """Mutant M-R1: release.yml should gate release behind a local ci workflow_call job without bypass."""

    def inspect_release() -> dict[str, bool]:
        return _inspect_mr1_release_ci_dependency(RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_release,
        post=WorldState(
            returns={
                "has_min_three_jobs": True,
                "has_ci_job": True,
                "has_release_job": True,
                "ci_uses_local_workflow": True,
                "release_needs_ci": True,
                "release_no_gate_bypass": True,
                "release_keeps_wheel_check": True,
            }
        ),
        custom_id="bug011_mr1_release_depends_on_ci_gate",
    ).run()


def test_ebt_mr2_pypi_publish_requires_ci_and_release_without_bypass() -> None:
    """Mutant M-R2: pypi-publish should require both ci and release without always()/failure() bypass."""

    def inspect_pypi() -> dict[str, bool]:
        return _inspect_mr2_pypi_publish_gating(RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_pypi,
        post=WorldState(
            returns={
                "has_pypi_publish_job": True,
                "pypi_needs_ci_and_release": True,
                "pypi_no_gate_bypass": True,
                "pypi_preserves_dispatch_guard": True,
            }
        ),
        custom_id="bug011_mr2_pypi_publish_requires_ci_and_release",
    ).run()


def test_ebt_mr3_ci_gate_pins_local_workflow_without_external_ref() -> None:
    """Mutant M-R3: jobs.ci should call exact ./.github/workflows/ci.yml on GITHUB_SHA with valid caller schema."""

    def inspect_local_ref() -> dict[str, bool]:
        return _inspect_mr3_local_ci_ref(RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_local_ref,
        post=WorldState(
            returns={
                "has_ci_job": True,
                "uses_exact_local_ci_workflow": True,
                "uses_has_no_external_ref": True,
                "target_workflow_file_exists": True,
                "ci_caller_has_no_runs_on": True,
                "ci_caller_has_no_steps": True,
            }
        ),
        custom_id="bug011_mr3_local_ci_workflow_ref",
    ).run()


def test_ebt_mr4_ci_workflow_call_and_force_full_ci_contract() -> None:
    """Mutant M-R4: ci.yml should declare workflow_call.inputs.force_full_ci and release.yml should pass true."""

    def inspect_workflow_call() -> dict[str, bool]:
        ci_text = CI_WORKFLOW_PATH.read_text(encoding="utf-8")
        release_text = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8")
        return _inspect_mr4_workflow_call_and_input(ci_text, release_text)

    EBT(
        target=inspect_workflow_call,
        post=WorldState(
            returns={
                "ci_has_workflow_call_trigger": True,
                "ci_declares_force_full_ci_input": True,
                "force_full_ci_type_boolean": True,
                "force_full_ci_not_required": True,
                "force_full_ci_default_true": True,
                "release_ci_passes_force_full_ci_true": True,
            }
        ),
        custom_id="bug011_mr4_workflow_call_force_full_ci",
    ).run()


def test_ebt_mr5_ci_matrix_and_docs_never_skipped_on_force_full_ci() -> None:
    """Mutant M-R5: docs, wheel, and tests should run on inputs.force_full_ci == true without event_name bug."""

    def inspect_ci_conditions() -> dict[str, bool]:
        return _inspect_mr5_ci_matrix_and_docs_conditions(CI_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_ci_conditions,
        post=WorldState(
            returns={
                "has_required_ci_jobs": True,
                "docs_forces_or_routes_on_flag": True,
                "wheel_forces_or_routes_on_flag": True,
                "tests_forces_or_routes_on_flag": True,
                "docs_wheel_tests_need_changes": True,
                "no_broken_workflow_call_event_name_check": True,
            }
        ),
        custom_id="bug011_mr5_ci_matrix_and_docs_force_full_ci",
    ).run()


def test_ebt_mr6_ci_push_trigger_avoids_duplicate_tag_runs_without_branch_blackout() -> None:
    """Mutant M-R6: ci.yml should scope on.push to branches: ['**'] so tags avoid duplicate runs while branches stay active."""

    def inspect_push_trigger() -> dict[str, bool]:
        return _inspect_mr6_ci_push_trigger(CI_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_push_trigger,
        post=WorldState(
            returns={
                "has_push_trigger": True,
                "has_pull_request_trigger": True,
                "has_workflow_dispatch_trigger": True,
                "push_specifies_all_branches_wildcard": True,
                "push_has_no_tags_filter": True,
                "push_has_no_branches_ignore": True,
            }
        ),
        custom_id="bug011_mr6_ci_push_branch_wildcard",
    ).run()


def test_ebt_mr7_release_permissions_least_privilege_and_run_hygiene() -> None:
    """Mutant M-R7: Check whether release.yml applies least-privilege permissions per job and zero ${{ inside run: blocks."""

    def inspect_permissions_and_runs() -> dict[str, bool]:
        return _inspect_mr7_release_permissions_and_runs(RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8"))

    EBT(
        target=inspect_permissions_and_runs,
        post=WorldState(
            returns={
                "top_level_permissions_read_only": True,
                "ci_job_permissions_read_only": True,
                "release_job_permissions_contents_write_only": True,
                "pypi_job_permissions_id_token_write_only": True,
                "release_has_run_blocks": True,
                "no_inline_expressions_in_release_run_blocks": True,
            }
        ),
        custom_id="bug011_mr7_release_permissions_and_run_hygiene",
    ).run()


# ======================================================================================================================
# M-R8 & M-R9: Regression anchor & Stdlib YAML parser mutant self-calibration (GREEN in PHASE_RED)
# ======================================================================================================================


def test_ebt_mr8_classifier_fail_safe_on_workflow_call_event() -> None:
    """Mutant M-R8: classify_ci_changes.py should stay fail-safe and mutually exclusive on workflow_call and tag pushes."""

    def inspect_classifier() -> dict[str, Any]:
        mod = _load_classifier_module()
        wf_call = mod.classify_event({"GITHUB_EVENT_NAME": "workflow_call"})
        tag_push = mod.classify_event(
            {
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_BEFORE_SHA": "0" * 40,
                "GITHUB_SHA": "HEAD",
            }
        )
        return {
            "workflow_call_fail_safe": (
                wf_call.docs_only is False and wf_call.run_docs_gate is False and wf_call.run_full_matrix is True
            ),
            "tag_push_zero_before_fail_safe": (
                tag_push.docs_only is False and tag_push.run_docs_gate is False and tag_push.run_full_matrix is True
            ),
        }

    EBT(
        target=inspect_classifier,
        post=WorldState(
            returns={
                "workflow_call_fail_safe": True,
                "tag_push_zero_before_fail_safe": True,
            }
        ),
        custom_id="bug011_mr8_classifier_fail_safe_regression",
    ).run()


def test_ebt_mr9_yaml_contract_parser_rejects_commented_and_misplaced_directives() -> None:
    """Mutant M-R9: Stdlib YAML parser should reject comments, misplaced keys, bypasses, and accept valid YAML variants."""

    def calibrate_parser() -> dict[str, bool]:
        commented_and_misplaced_release = (
            "name: Fake Release\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  # ci:\n"
            "  #   uses: ./.github/workflows/ci.yml\n"
            "  release:\n"
            "    # needs: ci\n"
            "    runs-on: ubuntu-latest\n"
            "    permissions:\n"
            "      contents: write\n"
            "    steps:\n"
            "      - name: Misplaced keys in steps\n"
            "        needs: ci\n"
            "        uses: ./.github/workflows/ci.yml\n"
            "        run: |\n"
            "          # needs: ci\n"
            '          echo "${{ github.ref }}"\n'
            "  pypi-publish:\n"
            "    needs: [ci, release]\n"
            "    if: always()\n"
            "    permissions:\n"
            "      contents: write\n"
            "      id-token: write\n"
        )
        external_ref_and_escalated_release = (
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  ci:\n"
            "    uses: Chronuid/qb-cubie/.github/workflows/ci.yml@main\n"
            "    runs-on: ubuntu-latest\n"
            "    permissions:\n"
            "      contents: write\n"
            "  release:\n"
            "    needs: ci\n"
            "    if: failure()\n"
            "  pypi-publish:\n"
            "    needs: release\n"
        )
        broken_ci = (
            "on:\n"
            "  push:\n"
            "    tags-ignore:\n"
            "      - 'v*'\n"
            "  pull_request:\n"
            "  workflow_dispatch:\n"
            "  # workflow_call:\n"
            "jobs:\n"
            "  changes:\n"
            "    runs-on: ubuntu-24.04\n"
            "  docs:\n"
            "    needs: changes\n"
            "    if: inputs.force_full_ci == true && needs.changes.outputs.run_docs_gate == 'true'\n"
            "  wheel:\n"
            "    needs: changes\n"
            "    if: github.event_name == 'workflow_call' || needs.changes.outputs.run_full_matrix == 'true'\n"
            "  tests:\n"
            "    needs: changes\n"
            "    if: needs.changes.outputs.run_full_matrix == 'true'\n"
        )
        clean_ci_block_style = (
            "on:\n"
            "  push:\n"
            "    branches:\n"
            "      - '**' # keep all branches\n"
            "  pull_request:\n"
            "  workflow_dispatch:\n"
            "  workflow_call:\n"
            "    inputs:\n"
            "      force_full_ci:\n"
            "        description: 'Force full matrix and docs'\n"
            "        required: false\n"
            "        type: boolean\n"
            "        default: true\n"
            "jobs:\n"
            "  changes:\n"
            "    runs-on: ubuntu-24.04\n"
            "  docs:\n"
            "    needs: changes\n"
            "    if: inputs.force_full_ci == true || needs.changes.outputs.run_docs_gate == 'true'\n"
            "  wheel:\n"
            "    needs: changes\n"
            "    if: ${{ inputs.force_full_ci == true || needs.changes.outputs.run_full_matrix == 'true' }}\n"
            "  tests:\n"
            "    needs: [changes]\n"
            "    if: inputs.force_full_ci == true || needs.changes.outputs.run_full_matrix == 'true'\n"
        )
        clean_release_block_list = (
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  ci:\n"
            "    name: 'Full CI #Gate' # trailing comment\n"
            "    uses: ./.github/workflows/ci.yml\n"
            "    with:\n"
            "      force_full_ci: true\n"
            "    permissions:\n"
            "      contents: read\n"
            "  release:\n"
            "    needs:\n"
            "      - ci # block list\n"
            "    permissions:\n"
            "      contents: write\n"
            "    steps:\n"
            "      - run: python scripts/check_wheel.py dist\n"
            "  pypi-publish:\n"
            "    needs:\n"
            "    - ci\n"
            "    - release\n"
            "    if: ${{ github.event_name != 'workflow_dispatch' || inputs.publish_pypi }}\n"
            "    permissions:\n"
            "      id-token: write\n"
        )

        fault_mr1 = _inspect_mr1_release_ci_dependency(commented_and_misplaced_release)
        fault_mr2 = _inspect_mr2_pypi_publish_gating(commented_and_misplaced_release)
        fault_mr3 = _inspect_mr3_local_ci_ref(external_ref_and_escalated_release)
        fault_mr5 = _inspect_mr5_ci_matrix_and_docs_conditions(broken_ci)
        fault_mr6 = _inspect_mr6_ci_push_trigger(broken_ci)
        fault_mr7_misplaced = _inspect_mr7_release_permissions_and_runs(commented_and_misplaced_release)
        fault_mr7_escalated = _inspect_mr7_release_permissions_and_runs(external_ref_and_escalated_release)

        clean_mr1 = _inspect_mr1_release_ci_dependency(clean_release_block_list)
        clean_mr2 = _inspect_mr2_pypi_publish_gating(clean_release_block_list)
        clean_mr3 = _inspect_mr3_local_ci_ref(clean_release_block_list)
        clean_mr4 = _inspect_mr4_workflow_call_and_input(clean_ci_block_style, clean_release_block_list)
        clean_mr5 = _inspect_mr5_ci_matrix_and_docs_conditions(clean_ci_block_style)
        clean_mr6 = _inspect_mr6_ci_push_trigger(clean_ci_block_style)
        clean_mr7 = _inspect_mr7_release_permissions_and_runs(clean_release_block_list)

        return {
            "rejects_commented_ci_job": not fault_mr1["has_ci_job"],
            "rejects_commented_and_misplaced_needs": not fault_mr1["release_needs_ci"],
            "rejects_always_bypass_on_pypi": not fault_mr2["pypi_no_gate_bypass"],
            "rejects_failure_bypass_on_release": not _inspect_mr1_release_ci_dependency(
                external_ref_and_escalated_release
            )["release_no_gate_bypass"],
            "rejects_external_at_ref_and_runs_on": (
                not fault_mr3["uses_exact_local_ci_workflow"]
                and not fault_mr3["uses_has_no_external_ref"]
                and not fault_mr3["ci_caller_has_no_runs_on"]
            ),
            "rejects_and_instead_of_or_condition": not fault_mr5["docs_forces_or_routes_on_flag"],
            "rejects_broken_workflow_call_event_name": not fault_mr5["no_broken_workflow_call_event_name_check"],
            "rejects_tags_ignore_without_branches": (
                not fault_mr6["push_specifies_all_branches_wildcard"] and not fault_mr6["push_has_no_tags_filter"]
            ),
            "rejects_inline_expr_in_run_block": not fault_mr7_misplaced["no_inline_expressions_in_release_run_blocks"],
            "rejects_ci_privilege_escalation": not fault_mr7_escalated["ci_job_permissions_read_only"],
            "preserves_quoted_hash_in_comments": (
                _strip_yaml_comment("    name: 'Full CI #Gate' # trailing comment") == "    name: 'Full CI #Gate'"
            ),
            "accepts_inline_branches_list": (
                "**" in _parse_yaml_list_field(["    branches: ['**']"], "branches", indent=4)
            ),
            "clean_probes_all_pass": (
                all(clean_mr1.values())
                and all(clean_mr2.values())
                and all(clean_mr3.values())
                and all(clean_mr4.values())
                and all(clean_mr5.values())
                and all(clean_mr6.values())
                and all(clean_mr7.values())
            ),
        }

    EBT(
        target=calibrate_parser,
        post=WorldState(
            returns={
                "rejects_commented_ci_job": True,
                "rejects_commented_and_misplaced_needs": True,
                "rejects_always_bypass_on_pypi": True,
                "rejects_failure_bypass_on_release": True,
                "rejects_external_at_ref_and_runs_on": True,
                "rejects_and_instead_of_or_condition": True,
                "rejects_broken_workflow_call_event_name": True,
                "rejects_tags_ignore_without_branches": True,
                "rejects_inline_expr_in_run_block": True,
                "rejects_ci_privilege_escalation": True,
                "preserves_quoted_hash_in_comments": True,
                "accepts_inline_branches_list": True,
                "clean_probes_all_pass": True,
            }
        ),
        custom_id="bug011_mr9_parser_self_calibration",
    ).run()
