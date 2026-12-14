#!/usr/bin/env python3
"""Agent-friendly GitHub Actions CI inspector using gh api instead of gh run view."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import urlencode

_REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_REPO_URL_RE = re.compile(r"^(?:https?://github\.com/|git@github\.com:)([^/]+/[^/]+?)(?:\.git)?/?$")
_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
_TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z)(?: (.*))?$")
_PYTEST_FAIL_RE = re.compile(r"^FAILED\s+(\S+)(?:\s+-\s+(.*))?$")
_PYTEST_SUMMARY_RE = re.compile(r"^=+\s+.*\b\d+\s+failed\b.*=+$")
_SECRET_RES = (
    (re.compile(r"([?&](?:sig|token)=)[^&\s'\"]+", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"(Authorization:\s*)(?:Bearer\s+|token\s+)?\S+", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)\b"), "[REDACTED]"),
)
_AUTH_HINTS = ("gh auth login", "not logged into", "http 401", "authentication failed")
_COMMON_FLAGS: tuple[tuple[str, dict[str, Any]], ...] = (("--repo", {"default": None}), ("--format", {"choices": ("text", "json"), "default": "text"}), ("--max-lines", {"type": int, "default": 120}), ("--max-chars", {"type": int, "default": 16000}), ("--timeout", {"type": int, "default": 30}))
_SUBCMD_SPECS: dict[str, tuple[tuple[str, dict[str, Any]], ...]] = {
    "runs": (("--limit", {"type": int, "default": 10}), *(("--" + k, {"default": None}) for k in ("branch", "workflow", "status", "conclusion", "sha"))),
    "summary": (("--run", {"default": None}), ("--failed-run", {"action": "store_true"})),
    "failures": (("--run", {"default": None}), ("--job", {"default": None}), ("--no-dedup", {"action": "store_true"})),
    "log": (*(("--" + k, {"default": None}) for k in ("job", "run", "step", "grep", "lines")), ("--failed-run", {"action": "store_true"}), ("--context", {"type": int, "default": 0}), ("--tail", {"type": int, "default": None}), ("--head", {"type": int, "default": None}), ("--keep-timestamps", {"action": "store_true"}), ("--raw", {"action": "store_true"})),
}


class InspectError(Exception):
    """Structured inspection error carrying a deterministic CLI exit code."""

    def __init__(self, message: str, *, exit_code: int = 1) -> None:
        """Store error message and exit code."""
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True)
class CommandResult:
    """Result returned by a gh subprocess or injected test transport."""
    returncode: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class LogLine:
    """Single normalized CI log line with 1-based line number and optional UTC timestamp."""
    lineno: int
    timestamp: str | None
    text: str


@dataclass(frozen=True)
class StepInfo:
    """Normalized metadata for a single GitHub Actions job step."""
    number: int
    name: str
    status: str
    conclusion: str
    started_at: str | None
    completed_at: str | None


@dataclass(frozen=True)
class JobSummary:
    """Compact summary of a GitHub Actions job including its steps."""
    job_id: int
    name: str
    status: str
    conclusion: str
    duration_s: int | None
    failed_step: str | None
    steps: tuple[StepInfo, ...]


@dataclass(frozen=True)
class FailureGroup:
    """Deduplicated or single-job CI failure cluster with bounded excerpt."""
    fingerprint: str
    kind: str
    summary: str
    jobs: tuple[str, ...]
    job_ids: tuple[int, ...]
    step: str | None
    excerpt: tuple[str, ...]


@dataclass(frozen=True)
class BudgetedLines:
    """Bounded line slice with explicit truncation metadata."""
    lines: tuple[str, ...]
    truncated: bool
    omitted_lines: int
    total_lines: int


GhTransport = Callable[[Sequence[str]], CommandResult]


def main(argv: Sequence[str] | None = None, *, transport: GhTransport | None = None) -> int:
    """Run the CLI and return a deterministic exit code (0=ok, 1=API/missing, 2=input/auth)."""
    handlers = {"runs": _cmd_runs, "summary": _cmd_summary, "failures": _cmd_failures, "log": _cmd_log}
    try:
        if (ns := _parse_args(argv)) is None:
            return 0
        _validate_args(ns)
        raw_repo = ns.repo
        if raw_repo is None:
            p = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True, timeout=10, check=False)
            if p.returncode != 0 or not p.stdout.strip():
                raise InspectError("could not resolve git origin remote; pass --repo owner/repo", exit_code=2)
            raw_repo = p.stdout.strip()
        return handlers[ns.command](ns, parse_repo_slug(raw_repo), transport or _make_gh_transport(ns.timeout))
    except InspectError as exc:
        print(f"error: {redact_secrets(str(exc))}", file=sys.stderr)
        return exc.exit_code
    except (FileNotFoundError, ValueError, re.error) as exc:
        print(f"error: {'gh CLI not found: ' if isinstance(exc, FileNotFoundError) else ''}{redact_secrets(str(exc))}", file=sys.stderr)
        return 2


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace | None:
    """Build and execute the CLI argument parser with default summary routing."""
    common = argparse.ArgumentParser(add_help=False)
    for flag, kw in _COMMON_FLAGS:
        common.add_argument(flag, **kw)
    parser = argparse.ArgumentParser(prog="inspect_ci.py", description="Inspect GitHub Actions CI via gh api (default command: summary on latest run).")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, opts in _SUBCMD_SPECS.items():
        sp = sub.add_parser(name, parents=[common])
        for flag, kwargs in opts:
            sp.add_argument(flag, **kwargs)
    tokens = list(sys.argv[1:] if argv is None else argv)
    if not tokens or (tokens[0].startswith("-") and tokens[0] not in ("-h", "--help")):
        tokens = ["summary", *tokens]
    try:
        return parser.parse_args(tokens)
    except SystemExit as exc:
        if exc.code == 0:
            return None
        raise InspectError("invalid CLI arguments", exit_code=exc.code if isinstance(exc.code, int) else 2) from exc


def _validate_args(ns: argparse.Namespace) -> None:
    """Validate CLI inputs before any transport call is executed."""
    for name in ("max_lines", "max_chars", "timeout", "run", "limit", "tail", "head"):
        if (val := getattr(ns, name, None)) is not None:
            validate_positive_int(name.replace("_", "-"), val)
    if ns.repo is not None:
        parse_repo_slug(ns.repo)
    if ns.command != "log":
        return
    if (ns.job is not None and not str(ns.job).strip()) or ns.context < 0:
        raise ValueError("job must be non-empty and context must be >= 0")
    if ns.grep is not None:
        re.compile(ns.grep)
    if ns.lines is not None:
        _parse_line_range(ns.lines)


def _cmd_runs(ns: argparse.Namespace, repo: str, gh: GhTransport) -> int:
    """Fetch and render recent workflow runs."""
    params = {"per_page": ns.limit, **{k: getattr(ns, k) for k in ("branch", "status") if getattr(ns, k)}}
    raw_runs = _gh_api_json(gh, f"repos/{repo}/actions/runs?{urlencode(params)}").get("workflow_runs", [])
    runs = [dict(r) for r in raw_runs if (not ns.workflow or ns.workflow.lower() in str(r.get("name", "")).lower()) and (not ns.conclusion or str(r.get("conclusion", "")).lower() == ns.conclusion.lower()) and (not ns.sha or str(r.get("head_sha", "")).startswith(ns.sha))]
    rows = [f"{r['id']}  {r.get('conclusion') or r.get('status')}  {r.get('head_branch')}  {str(r.get('head_sha', ''))[:8]}  {r.get('name')}" for r in runs]
    _emit(ns.format, {"repo": repo, "runs": runs}, apply_budget(rows, max_lines=ns.max_lines, max_chars=ns.max_chars))
    return 0


def _cmd_summary(ns: argparse.Namespace, repo: str, gh: GhTransport) -> int:
    """Fetch and render a single workflow run and its job matrix."""
    run = _resolve_run(repo, gh, run_id=ns.run, failed_only=ns.failed_run)
    jobs = _fetch_jobs(repo, int(run["id"]), gh)
    head = f"run={run['id']} conclusion={run.get('conclusion') or run.get('status')} branch={run.get('head_branch')} sha={str(run.get('head_sha', ''))[:8]}"
    rows = [head, *(f"{j.job_id}  {j.conclusion or j.status:<9}  {(f'{j.duration_s}s' if j.duration_s is not None else '-'):>5}  {j.name}" + (f" step={j.failed_step}" if j.failed_step else "") for j in jobs)]
    job_dicts = [{"job_id": j.job_id, "name": j.name, "status": j.status, "conclusion": j.conclusion, "duration_s": j.duration_s, "failed_step": j.failed_step} for j in jobs]
    _emit(ns.format, {"repo": repo, "run_id": int(run["id"]), "conclusion": run.get("conclusion"), "status": run.get("status"), "jobs": job_dicts}, apply_budget(rows, max_lines=ns.max_lines, max_chars=ns.max_chars))
    return 0


def _cmd_failures(ns: argparse.Namespace, repo: str, gh: GhTransport) -> int:
    """Fetch failed job logs, extract failures, deduplicate, and render a compact digest."""
    run = _resolve_run(repo, gh, run_id=ns.run, failed_only=ns.run is None)
    jobs = _fetch_jobs(repo, int(run["id"]), gh)
    targets = [_match_item(jobs, ns.job, lambda j: j.job_id, lambda j: j.name, "job")] if ns.job is not None else [j for j in jobs if j.conclusion == "failure"]
    if not targets:
        raise InspectError("no failed jobs found in run", exit_code=1)
    raw_groups, warnings = [], []
    for job in targets:
        lines_log = normalize_log(_gh_api_text(gh, f"repos/{repo}/actions/jobs/{job.job_id}/logs"))
        (warnings.append("empty-log") if not lines_log else raw_groups.extend(extract_job_failures(job, lines_log)))
    groups = raw_groups if ns.no_dedup else deduplicate_failures(raw_groups)
    lines = [f"run={run['id']} failure_groups={len(groups)}", *(f"warning: {w}" for w in warnings)]
    for g in groups:
        lines.extend([f"[{g.kind} x{len(g.jobs)}] {g.summary}", f"  jobs: {', '.join(g.jobs)}", *(f"  {item}" for item in g.excerpt)])
    group_dicts = [{"fingerprint": g.fingerprint, "kind": g.kind, "summary": g.summary, "count": len(g.jobs), "jobs": list(g.jobs), "job_ids": list(g.job_ids), "step": g.step, "excerpt": list(g.excerpt)} for g in groups]
    _emit(ns.format, {"repo": repo, "run_id": int(run["id"]), "failure_groups": group_dicts, "warnings": warnings}, apply_budget(lines, max_lines=ns.max_lines, max_chars=ns.max_chars, keep_tail=True))
    return 0


def _cmd_log(ns: argparse.Namespace, repo: str, gh: GhTransport) -> int:
    """Fetch and slice a single job log by step, grep, range, head, or tail."""
    job = _resolve_log_job(ns, repo, gh)
    raw = _gh_api_text(gh, f"repos/{repo}/actions/jobs/{job.job_id}/logs")
    if ns.raw:
        sys.stdout.write(raw)
        return 0
    lines = normalize_log(raw)
    warnings = ["empty-log"] if not lines else []
    selected = _filter_log_lines(lines, job.steps, ns)
    formatted = [f"{l.lineno}: {(f'{l.timestamp} ' if ns.keep_timestamps and l.timestamp else '')}{l.text}" for l in selected] or (["warning: empty-log"] if warnings else [])
    budget = apply_budget(formatted, max_lines=ns.max_lines, max_chars=ns.max_chars, keep_tail=ns.tail is not None)
    line_dicts = [{"lineno": l.lineno, "timestamp": l.timestamp, "text": l.text} for l in selected[: len(budget.lines)]]
    _emit(ns.format, {"repo": repo, "job_id": job.job_id, "job_name": job.name, "warnings": warnings, "lines": line_dicts}, budget)
    return 0


def _resolve_log_job(ns: argparse.Namespace, repo: str, gh: GhTransport) -> JobSummary:
    """Resolve a numeric job ID directly or select a job from the target run."""
    if ns.job is not None and ns.job.isdigit():
        jid = validate_positive_int("job", ns.job)
        return _parse_job(_gh_api_json(gh, f"repos/{repo}/actions/jobs/{jid}")) if ns.step else JobSummary(jid, str(jid), "", "", None, None, ())
    run = _resolve_run(repo, gh, run_id=ns.run, failed_only=ns.failed_run)
    jobs = _fetch_jobs(repo, int(run["id"]), gh)
    if ns.job is not None:
        return _match_item(jobs, ns.job, lambda j: j.job_id, lambda j: j.name, "job")
    if not jobs:
        raise InspectError("no jobs found in run", exit_code=1)
    return next((j for j in jobs if j.conclusion == "failure"), jobs[0])


def parse_repo_slug(raw: str) -> str:
    """Normalize a GitHub HTTPS/SSH URL or owner/repo string into owner/repo."""
    slug = match.group(1) if (match := _REPO_URL_RE.match(raw.strip())) else raw.strip()
    if not _REPO_SLUG_RE.match(slug) or ".." in slug.split("/"):
        raise ValueError(f"invalid GitHub repository slug: {raw!r}")
    return slug


def validate_positive_int(name: str, raw: object) -> int:
    """Validate that raw represents a strictly positive integer."""
    try:
        value = int("" if isinstance(raw, bool) else str(raw))
    except ValueError as exc:
        raise ValueError(f"{name} must be a positive integer") from exc
    if value <= 0:
        raise ValueError(f"{name} must be > 0")
    return value


def redact_secrets(text: str) -> str:
    """Redact SAS signatures, Authorization headers, and GitHub tokens from text."""
    for pattern, repl in _SECRET_RES:
        text = pattern.sub(repl, text)
    return text


def normalize_log(raw: bytes | str) -> list[LogLine]:
    """Strip BOM, CRLF, and ANSI codes while preserving line numbers and UTC timestamps."""
    text = (raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw).removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return [LogLine(i, m.group(1), m.group(2) or "") if (m := _TS_RE.match(c)) else LogLine(i, None, c) for i, line in enumerate(text.splitlines(), 1) for c in (_ANSI_RE.sub("", line),)]


def parse_step_info(raw: Mapping[str, Any]) -> StepInfo:
    """Convert a GitHub Actions API step dictionary into a frozen StepInfo."""
    return StepInfo(int(raw.get("number", 0)), str(raw.get("name", "")), str(raw.get("status", "")), str(raw.get("conclusion") or ""), raw.get("started_at"), raw.get("completed_at"))


def slice_step_lines(lines: Sequence[LogLine], steps: Sequence[StepInfo], selector: str) -> tuple[StepInfo, list[LogLine]]:
    """Slice a flat job log to a single step using timestamps with ##[group] fallback."""
    step = _match_item(steps, selector, lambda s: s.number, lambda s: s.name, "step")
    start, end = _parse_iso_utc(step.started_at), _parse_iso_utc(step.completed_at)
    if start is not None and end is not None:
        lo, hi = start - timedelta(seconds=1), end + timedelta(seconds=1)
        if idxs := [i for i, l in enumerate(lines) if (ts := _parse_iso_utc(l.timestamp)) and lo <= ts <= hi]:
            return step, list(lines[idxs[0] : idxs[-1] + 1])
    idx = next((i for i, l in enumerate(lines) if l.text.startswith("##[group]") and step.name.lower() in l.text.lower()), None)
    if idx is None:
        return step, []
    out = [lines[idx]]
    for line in lines[idx + 1 :]:
        if line.text.startswith(("##[group]", "Post job cleanup.")):
            break
        out.append(line)
    return step, out


def extract_job_failures(job: JobSummary, lines: Sequence[LogLine]) -> list[FailureGroup]:
    """Extract pytest or generic failure groups from a normalized job log."""
    if not lines:
        return []
    scope = list(lines)
    if job.failed_step and job.steps:
        try:
            _, sliced = slice_step_lines(lines, job.steps, job.failed_step)
            scope = sliced or scope
        except InspectError:
            pass
    if pytest_groups := _extract_pytest_groups(job, scope):
        return pytest_groups
    errors = [l.text for l in scope if l.text.startswith("##[error]")]
    tail = [l.text for l in scope[-10:] if l.text]
    primary = errors[0] if errors else (tail[-1] if tail else "unknown failure")
    return [FailureGroup(f"error:{primary}", "generic", primary, (job.name,), (job.job_id,), job.failed_step, tuple(dict.fromkeys([*tail, *errors])))]


def deduplicate_failures(groups: Sequence[FailureGroup]) -> list[FailureGroup]:
    """Collapse identical failure fingerprints across matrix jobs into single groups."""
    merged: dict[str, FailureGroup] = {}
    for g in groups:
        cur = merged.get(g.fingerprint)
        merged[g.fingerprint] = g if cur is None else FailureGroup(cur.fingerprint, cur.kind, cur.summary, cur.jobs + tuple(j for j in g.jobs if j not in cur.jobs), cur.job_ids + tuple(i for i in g.job_ids if i not in cur.job_ids), cur.step or g.step, cur.excerpt)
    return list(merged.values())


def apply_budget(lines: Sequence[str], *, max_lines: int, max_chars: int, keep_tail: bool = False) -> BudgetedLines:
    """Enforce max_lines and max_chars limits with explicit truncation metadata."""
    validate_positive_int("max_lines", max_lines)
    validate_positive_int("max_chars", max_chars)
    total = len(lines)
    ordered = list(reversed(lines[-max_lines:])) if keep_tail else list(lines[:max_lines])
    kept: list[str] = []
    used, trimmed = 0, False
    for line in ordered:
        extra = len(line) + (1 if kept else 0)
        if used + extra <= max_chars:
            kept.append(line)
            used += extra
            continue
        if not kept:
            kept, trimmed = [line[:max_chars]], True
        break
    final = tuple(reversed(kept) if keep_tail else kept)
    return BudgetedLines(final, (total - len(final)) > 0 or trimmed, total - len(final), total)


def _match_item[T](items: Sequence[T], selector: str, id_fn: Callable[[T], int], name_fn: Callable[[T], str], kind: str) -> T:
    """Match an item by numeric ID or unambiguous case-insensitive substring."""
    if selector.isdigit():
        target = validate_positive_int(kind, selector)
        for item in items:
            if id_fn(item) == target:
                return item
    matches = [item for item in items if selector.lower() in name_fn(item).lower()]
    if len(matches) == 1:
        return matches[0]
    candidates = ", ".join(f"{id_fn(x)}:{name_fn(x)}" for x in (matches or items))
    raise InspectError(f"{kind} {selector!r} not uniquely matched; available: {candidates}", exit_code=1)


def _parse_iso_utc(raw: str | None) -> datetime | None:
    """Parse an ISO-8601 UTC timestamp string into a timezone-aware datetime."""
    if not raw:
        return None
    norm = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    if "." in norm:
        head, tail = norm.split(".", 1)
        frac, tz = tail.split("+", 1)
        norm = f"{head}.{frac[:6]}+{tz}"
    try:
        return datetime.fromisoformat(norm)
    except ValueError:
        return None


def _extract_pytest_groups(job: JobSummary, lines: Sequence[LogLine]) -> list[FailureGroup]:
    """Extract one FailureGroup per pytest FAILED node ID with summary context."""
    summary_line = next((l.text for l in lines if _PYTEST_SUMMARY_RE.match(l.text)), "")
    errors = [l.text for l in lines if l.text.startswith("##[error]")]
    groups: list[FailureGroup] = []
    for line in lines:
        if match := _PYTEST_FAIL_RE.match(line.text):
            node_id, reason = match.group(1), (match.group(2) or "FAILED").strip()
            excerpt = tuple(item for item in (line.text, summary_line, *errors[:1]) if item)
            groups.append(FailureGroup(f"pytest:{node_id}", "pytest", f"{node_id} - {reason}", (job.name,), (job.job_id,), job.failed_step, excerpt))
    return groups


def _filter_log_lines(lines: Sequence[LogLine], steps: Sequence[StepInfo], ns: argparse.Namespace) -> list[LogLine]:
    """Apply step, line-range, grep+context, head, and tail filters to normalized lines."""
    cur = list(lines)
    if ns.step:
        _, cur = slice_step_lines(cur, steps, ns.step)
    if ns.lines:
        start, end = _parse_line_range(ns.lines)
        cur = [l for l in cur if start <= l.lineno <= end]
    if ns.grep:
        pat = re.compile(ns.grep)
        keep = {j for i, l in enumerate(cur) if pat.search(l.text) for j in range(max(0, i - ns.context), min(len(cur), i + ns.context + 1))}
        cur = [cur[idx] for idx in sorted(keep)]
    if ns.head is not None:
        cur = cur[: ns.head]
    if ns.tail is not None:
        cur = cur[-ns.tail :]
    return cur


def _parse_line_range(spec: str) -> tuple[int, int]:
    """Parse an inclusive 1-based A:B line range."""
    parts = spec.split(":")
    start, end = (validate_positive_int("lines-start", parts[0]), validate_positive_int("lines-end", parts[1])) if len(parts) == 2 else (1, 0)
    if len(parts) != 2 or start > end:
        raise ValueError(f"invalid --lines range {spec!r}; expected A:B with A <= B")
    return start, end


def _make_gh_transport(timeout: int) -> GhTransport:
    """Create a subprocess-backed gh transport with shell=False and fixed timeout."""
    def _run(args: Sequence[str]) -> CommandResult:
        try:
            p = subprocess.run(list(args), capture_output=True, text=True, timeout=timeout, check=False)
            return CommandResult(p.returncode, p.stdout, p.stderr)
        except subprocess.TimeoutExpired as exc:
            raise InspectError(f"gh command timed out after {timeout}s", exit_code=1) from exc
    return _run


def _gh_api_text(gh: GhTransport, endpoint: str) -> str:
    """Execute gh api for endpoint and return stdout or raise InspectError."""
    res = gh(["gh", "api", endpoint])
    if res.returncode != 0:
        msg = redact_secrets(res.stderr.strip() or res.stdout.strip() or f"gh api failed ({res.returncode})")
        raise InspectError(msg, exit_code=2 if any(h in msg.lower() for h in _AUTH_HINTS) else 1)
    return res.stdout


def _gh_api_json(gh: GhTransport, endpoint: str) -> dict[str, Any]:
    """Execute gh api and decode a JSON object response."""
    try:
        parsed = json.loads(_gh_api_text(gh, endpoint))
    except json.JSONDecodeError as exc:
        raise InspectError(f"invalid JSON from {endpoint}: {exc}", exit_code=1) from exc
    if not isinstance(parsed, dict):
        raise InspectError(f"unexpected JSON payload from {endpoint}", exit_code=1)
    return parsed


def _resolve_run(repo: str, gh: GhTransport, *, run_id: str | None, failed_only: bool) -> dict[str, Any]:
    """Resolve an explicit run ID or select the latest (or latest failed) workflow run."""
    if run_id is not None:
        return _gh_api_json(gh, f"repos/{repo}/actions/runs/{validate_positive_int('run', run_id)}")
    runs = _gh_api_json(gh, f"repos/{repo}/actions/runs?per_page={20 if failed_only else 10}").get("workflow_runs", [])
    for run in runs:
        if not failed_only or run.get("conclusion") == "failure":
            return dict(run)
    raise InspectError("no matching workflow run found", exit_code=1)


def _parse_job(raw: Mapping[str, Any]) -> JobSummary:
    """Convert a GitHub Actions API job dictionary into a frozen JobSummary."""
    steps = tuple(parse_step_info(item) for item in raw.get("steps", []))
    failed = next((s.name for s in steps if s.conclusion == "failure"), None)
    start, end = _parse_iso_utc(raw.get("started_at")), _parse_iso_utc(raw.get("completed_at"))
    dur = (secs if (secs := int((end - start).total_seconds())) >= 0 else None) if start and end else None
    return JobSummary(int(raw["id"]), str(raw.get("name", "")), str(raw.get("status", "")), str(raw.get("conclusion") or ""), dur, failed, steps)


def _fetch_jobs(repo: str, run_id: int, gh: GhTransport) -> list[JobSummary]:
    """Fetch all paginated jobs for a workflow run."""
    jobs: list[JobSummary] = []
    page = 1
    while True:
        data = _gh_api_json(gh, f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100&page={page}")
        batch = data.get("jobs", [])
        jobs.extend(_parse_job(raw) for raw in batch)
        if not batch or len(jobs) >= int(data.get("total_count", len(jobs))):
            return jobs
        page += 1


def _emit(fmt: str, payload: Mapping[str, Any], budget: BudgetedLines) -> None:
    """Write either deterministic JSON or budgeted text to stdout."""
    if fmt == "json":
        print(json.dumps({**payload, "truncated": budget.truncated, "omitted_lines": budget.omitted_lines, "total_lines": budget.total_lines}, sort_keys=True))
        return
    if budget.lines:
        print("\n".join(budget.lines))
    if budget.truncated:
        print(f"[truncated: omitted {budget.omitted_lines} of {budget.total_lines} lines; refine with --step/--grep/--tail/--max-lines]")


if __name__ == "__main__":
    raise SystemExit(main())
