"""Diagnostic rules for Markdown frames powered by core.service_core.rules."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from ...protocols import Diagnostic, validate_severity
from ...service_core.rules import FileContextCache, WorkspaceCheckRuleProtocol
from ...service_core.workspace import FileSource
from ._catalog_scanner import parse_frame_spans
from ._markdown_links import iter_markdown_links
from .adapters import prepare_docframe_workspace
from .frame_blocks import ProvenanceBlock, resolve_banner_rel_path
from .presets import FramePattern, validate_foot_span_mode
from .protocols import DocumentCatalog, FrameRenderContext, FrameSpan

_DocFrameContext = tuple[DocumentCatalog, dict[str, FramePattern]]
_ParsedSpans = tuple[list[FrameSpan], list[int]]


def _parse_and_validate_spans(
    file_path: str,
    content: str,
    patterns: dict[str, FramePattern],
) -> _ParsedSpans:
    """Parse qb:frame spans once per file and validate that every frame_id is known."""
    spans, unclosed = parse_frame_spans(content)
    _validate_known_patterns(spans, patterns, file_path)
    return spans, unclosed


def _requires_foot_zone(
    spans: Sequence[FrameSpan],
    patterns: Mapping[str, FramePattern],
    require_foot: bool | None,
) -> bool:
    """Determine whether a parsed document requires a zone='foot' qb:frame block."""
    if require_foot is not None:
        return require_foot
    return any(not patterns[span.frame_id].optional_foot for span in spans)


def _has_missing_zones(
    spans: list[FrameSpan],
    unclosed: list[int],
    patterns: dict[str, FramePattern],
    *,
    require_foot: bool | None = None,
) -> tuple[bool, int, str]:
    """Check whether a document has unclosed tags or is missing required head, foot, or router zones."""
    if unclosed:
        return True, unclosed[0], "Unclosed qb:frame comment block in document."
    zones = {s.zone for s in spans}
    need_foot = _requires_foot_zone(spans, patterns, require_foot)
    if "head" not in zones or (need_foot and "foot" not in zones):
        return True, 1, "Document is missing required 'head' or 'foot' qb:frame block."
    for span in spans:
        if patterns[span.frame_id].router and "router" not in zones:
            return True, span.start_line, f"Document using {span.frame_id} is missing required zone='router' block."
    return False, 1, ""


def _validate_known_patterns(
    spans: Sequence[FrameSpan], patterns: dict[str, FramePattern], file_path: str
) -> None:
    """Raise a STATE-GUARD ValueError if any span uses an unknown pattern or forbidden foot mode."""
    for span in spans:
        if span.frame_id not in patterns:
            raise ValueError(f"STATE-GUARD: Unknown FramePattern id {span.frame_id!r} in {file_path}.")
        validate_foot_span_mode(patterns[span.frame_id], span)


def _find_incomplete_provenance(span: FrameSpan, pattern: FramePattern) -> str | None:
    """Return the first missing or empty required provenance key in a head span, or None."""
    prov = next((b for b in pattern.head if span.zone == "head" and isinstance(b, ProvenanceBlock)), None)
    if prov is None:
        return None
    existing = prov._parse_existing_bullets(span.inner_content)
    overrides = prov._extract_attr_overrides(span.attrs)
    return next((k for k in prov.required_keys if not overrides.get(k, existing.get(k, "")).strip()), None)


def _find_broken_route_in_span(file_path: Path, span: FrameSpan, catalog: DocumentCatalog) -> str | None:
    """Return the first missing asset or link target referenced by a frame span via WorkspaceView."""
    workspace = catalog.workspace
    if workspace is None:
        return None
    broken_banner = _find_broken_banner(span, catalog.root, workspace)
    if broken_banner is not None:
        return broken_banner
    return _find_broken_link_in_content(file_path, span.inner_content, workspace)


def _find_broken_banner(span: FrameSpan, root: Path, workspace: Any) -> str | None:
    """Return the resolved banner relative path when a span's banner attribute points to a missing file."""
    banner = span.attrs.get("banner", "").strip()
    if not banner:
        return None
    banner_rel = resolve_banner_rel_path(banner, root, workspace)
    return banner_rel if not workspace.has_path(banner_rel) else None


def _find_broken_link_in_content(file_path: Path, content: str, workspace: Any) -> str | None:
    """Return the first local Markdown link target in content that is missing or unclosed."""
    for link in iter_markdown_links(content):
        clean = link.target.split("#", 1)[0].split("?", 1)[0].strip()
        if not clean or clean.startswith(("http://", "https://", "mailto:")):
            continue
        if not link.closed:
            return clean
        if not workspace.has_path((file_path.resolve().parent / clean).resolve()):
            return clean
    return None


def _cached_incomplete_provenance(
    span: FrameSpan, pattern: FramePattern, cache: FileContextCache
) -> str | None:
    """Return cached incomplete provenance result for one span within the current file."""
    key = f"doc_frame:prov:{span.start_idx}:{span.end_idx}"
    return cache.get_or_compute(key, lambda: _find_incomplete_provenance(span, pattern))


def _cached_broken_route(
    path_obj: Path, span: FrameSpan, catalog: DocumentCatalog, cache: FileContextCache
) -> str | None:
    """Return cached broken route result for one span within the current file."""
    key = f"doc_frame:route:{span.start_idx}:{span.end_idx}"
    return cache.get_or_compute(key, lambda: _find_broken_route_in_span(path_obj, span, catalog))


class _DocFrameRuleBase:
    """Shared WorkspaceCheckRuleProtocol base for DocFrame diagnostic rules."""

    rule_id: str
    severity: str

    @property
    def context_key(self) -> str:
        """Return the shared cache key so all DocFrame rules reuse one catalog build."""
        return "doc_frame"

    @property
    def depends_on(self) -> tuple[str, ...]:
        """Return prerequisite rule IDs that suppress this rule on the same file when failing."""
        return ()

    def prepare_workspace(self, sources: Sequence[FileSource], options: Mapping[str, Any]) -> _DocFrameContext:
        """Build or reuse the shared DocumentCatalog and FramePattern map via adapters."""
        return prepare_docframe_workspace(sources, options)

    def check_file(
        self,
        source: FileSource,
        workspace_ctx: _DocFrameContext,
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Parse spans once per file via file_cache and dispatch to the concrete rule."""
        catalog, patterns = workspace_ctx
        parsed = file_cache.get_or_compute(
            "doc_frame:parsed_spans",
            lambda: _parse_and_validate_spans(source.path, source.content, patterns),
        )
        return self._check_parsed(source.path, parsed, catalog, patterns, file_cache)

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Evaluate a pre-parsed Markdown document against this frame rule."""
        raise NotImplementedError


# ========== DOC-FRAME DIAGNOSTIC RULES ================================================================================
@dataclass(frozen=True)
class DocFrameMissing(_DocFrameRuleBase):
    """Flag Markdown files missing required head, foot, or router qb:frame blocks."""

    severity: str = "error"
    rule_id: str = "DOCFRAME-MISSING"
    require_foot: bool | None = None

    def __post_init__(self) -> None:
        validate_severity(self.severity)
        if self.require_foot is not None and not isinstance(self.require_foot, bool):
            raise TypeError("STATE-GUARD: require_foot must be a bool or None.")

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Emit DOCFRAME-MISSING when a document lacks valid head, foot, or router blocks."""
        _ = (catalog, file_cache)
        spans, unclosed = parsed
        missing, line, msg = _has_missing_zones(spans, unclosed, patterns, require_foot=self.require_foot)
        if missing:
            return [Diagnostic(file_path, self.rule_id, line, msg, severity=self.severity)]
        return []


@dataclass(frozen=True)
class DocFrameProvenanceIncomplete(_DocFrameRuleBase):
    """Flag CUBIE_DOC_FRAME_2 documents with missing or empty required provenance fields."""

    severity: str = "error"
    rule_id: str = "DOCFRAME-PROVENANCE-INCOMPLETE"

    def __post_init__(self) -> None:
        validate_severity(self.severity)

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Emit DOCFRAME-PROVENANCE-INCOMPLETE when a required provenance key is blank or absent."""
        _ = catalog
        spans, unclosed = parsed
        if unclosed:
            return []
        for span in spans:
            missing_key = _cached_incomplete_provenance(span, patterns[span.frame_id], file_cache)
            if missing_key is not None:
                msg = f"Required provenance field '{missing_key}' is missing or empty."
                return [Diagnostic(file_path, self.rule_id, span.start_line, msg, severity=self.severity)]
        return []


@dataclass(frozen=True)
class DocFrameBrokenRoute(_DocFrameRuleBase):
    """Flag qb:frame blocks that reference non-existent Markdown routes or banner assets."""

    severity: str = "error"
    rule_id: str = "DOCFRAME-BROKEN-ROUTE"

    def __post_init__(self) -> None:
        validate_severity(self.severity)

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Emit DOCFRAME-BROKEN-ROUTE when a linked document or banner asset is missing."""
        _ = patterns
        spans, unclosed = parsed
        if unclosed:
            return []
        path_obj = Path(file_path)
        for span in spans:
            broken = _cached_broken_route(path_obj, span, catalog, file_cache)
            if broken is not None:
                msg = f"Broken route or asset reference in frame ({span.zone}): {broken!r} not found."
                return [Diagnostic(file_path, self.rule_id, span.start_line, msg, severity=self.severity)]
        return []


@dataclass(frozen=True)
class DocFrameOutdated(_DocFrameRuleBase):
    """Flag qb:frame blocks whose stored content diverges from the current DocumentCatalog."""

    severity: str = "error"
    rule_id: str = "DOCFRAME-OUTDATED"
    allow_empty_foot: bool = False

    def __post_init__(self) -> None:
        validate_severity(self.severity)
        if not isinstance(self.allow_empty_foot, bool):
            raise TypeError("STATE-GUARD: allow_empty_foot must be a bool.")

    @property
    def depends_on(self) -> tuple[str, ...]:
        """Skip outdated checks on files that already failed DOCFRAME-MISSING."""
        return ("DOCFRAME-MISSING",)

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Emit DOCFRAME-OUTDATED when a well-formed frame zone differs from freshly rendered output."""
        spans, unclosed = parsed
        missing, _, _ = _has_missing_zones(spans, unclosed, patterns, require_foot=None)
        if missing:
            return []
        return self._check_spans_sync(Path(file_path), spans, catalog, patterns, file_cache)

    def _check_spans_sync(
        self,
        path_obj: Path,
        spans: list[FrameSpan],
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Compare each valid frame span against freshly rendered output with span-level cascade guards."""
        rel_path = path_obj.resolve().relative_to(catalog.root).as_posix()
        for span in spans:
            pat = patterns[span.frame_id]
            if self._should_skip_span(path_obj, span, catalog, pat, file_cache):
                continue
            ctx = FrameRenderContext(path_obj.resolve(), rel_path, catalog, span)
            if span.inner_content.strip() != pat.render_zone(span.zone, ctx).strip():
                msg = f"Frame zone '{span.zone}' ({span.frame_id}) is out of sync; run DocFrame.update()."
                return [Diagnostic(str(path_obj), self.rule_id, span.start_line, msg, severity=self.severity)]
        return []

    def _should_skip_span(
        self,
        path_obj: Path,
        span: FrameSpan,
        catalog: DocumentCatalog,
        pat: FramePattern,
        file_cache: FileContextCache,
    ) -> bool:
        """Return True when an upstream span error or allowed empty foot zone suppresses outdated checks."""
        if self._has_upstream_span_error(path_obj, span, catalog, pat, file_cache):
            return True
        if span.zone != "foot" or span.attrs.get("mode") == "auto":
            return False
        return (self.allow_empty_foot or pat.optional_foot) and not _has_markdown_links(span.inner_content)

    @staticmethod
    def _has_upstream_span_error(
        path_obj: Path, span: FrameSpan, catalog: DocumentCatalog, pat: FramePattern, file_cache: FileContextCache
    ) -> bool:
        """Return True when provenance or route checks already reported an upstream error for span."""
        return bool(
            _cached_incomplete_provenance(span, pat, file_cache)
            or _cached_broken_route(path_obj, span, catalog, file_cache)
        )


def _has_markdown_links(content: str) -> bool:
    """Return True when content contains at least one closed standard Markdown link."""
    return any(
        not link.is_image and bool(link.label.strip()) and bool(link.target.strip()) and link.closed
        for link in iter_markdown_links(content)
    )


@dataclass(frozen=True)
class DocFrameFootLinks(_DocFrameRuleBase):
    """Flag documents whose foot qb:frame zone is missing or contains no standard Markdown links."""

    severity: str = "error"
    rule_id: str = "DOCFRAME-FOOT-LINKS"

    def __post_init__(self) -> None:
        validate_severity(self.severity)

    def _check_parsed(
        self,
        file_path: str,
        parsed: _ParsedSpans,
        catalog: DocumentCatalog,
        patterns: dict[str, FramePattern],
        file_cache: FileContextCache,
    ) -> list[Diagnostic]:
        """Emit DOCFRAME-FOOT-LINKS when the foot zone is absent or lacks Markdown links."""
        _ = (catalog, patterns, file_cache)
        spans, unclosed = parsed
        if unclosed:
            return []
        foot_spans = [s for s in spans if s.zone == "foot"]
        if not foot_spans:
            return [Diagnostic(file_path, self.rule_id, 1, "Document is missing a 'foot' qb:frame link list.", severity=self.severity)]
        for span in foot_spans:
            if not _has_markdown_links(span.inner_content):
                return [Diagnostic(file_path, self.rule_id, span.start_line, "Footer frame zone contains no Markdown links.", severity=self.severity)]
        return []


DocFrameMissingRule = DocFrameMissing
DocFrameOutdatedRule = DocFrameOutdated
DocFrameBrokenRouteRule = DocFrameBrokenRoute
DocFrameProvenanceRule = DocFrameProvenanceIncomplete
DocFrameFootLinksRule = DocFrameFootLinks

CUBIE_DOCFRAME_RULES: Final[tuple[WorkspaceCheckRuleProtocol, ...]] = (
    DocFrameMissing(severity="error"),
    DocFrameOutdated(severity="error"),
    DocFrameBrokenRoute(severity="error"),
    DocFrameProvenanceIncomplete(severity="error"),
)
