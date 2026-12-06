"""Pure-domain Markdown inline link and image scanner with balanced-parenthesis support."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from ...service_core.markdown import FenceTracker


@dataclass(frozen=True)
class MarkdownLink:
    """Parsed inline Markdown link or image with closure status."""

    is_image: bool
    label: str
    target: str
    closed: bool


def iter_markdown_links(content: str) -> Iterator[MarkdownLink]:
    """Yield inline Markdown links and images while ignoring code fences and inline code spans."""
    yield from _scan_inline(_strip_code_fences(content))


def _strip_code_fences(content: str) -> str:
    """Drop fenced code block lines so links inside code fences are ignored."""
    tracker = FenceTracker()
    kept = [line for line in content.splitlines(keepends=True) if not tracker.feed(line)]
    return "".join(kept)


def _scan_inline(text: str) -> Iterator[MarkdownLink]:
    """Yield inline Markdown links and images from fence-free Markdown text."""
    pos = 0
    while pos < len(text):
        ch = text[pos]
        if ch == "\\":
            pos += 2
            continue
        if ch == "`":
            pos = _skip_code_span(text, pos)
            continue
        if ch == "[":
            matched = _match_link_at(text, pos)
            if matched is not None:
                link, pos = matched
                if "[" in link.label:
                    yield from _scan_inline(link.label)
                yield link
                continue
        pos += 1


def _match_link_at(text: str, pos: int) -> tuple[MarkdownLink, int] | None:
    """Parse an inline link or image starting at '[' and return (link, next_pos) or None."""
    close_bracket = _find_closing_bracket(text, pos)
    if close_bracket is None or close_bracket + 1 >= len(text) or text[close_bracket + 1] != "(":
        return None
    is_image = _is_unescaped_bang(text, pos)
    label = text[pos + 1 : close_bracket]
    target, closed, next_pos = _parse_link_tail(text, close_bracket + 1)
    return MarkdownLink(is_image=is_image, label=label, target=target, closed=closed), next_pos


def _is_unescaped_bang(text: str, bracket_pos: int) -> bool:
    """Return True when '[' at bracket_pos is immediately preceded by an unescaped '!'."""
    if bracket_pos == 0 or text[bracket_pos - 1] != "!":
        return False
    slashes = 0
    idx = bracket_pos - 2
    while idx >= 0 and text[idx] == "\\":
        slashes += 1
        idx -= 1
    return slashes % 2 == 0


def _skip_code_span(text: str, pos: int) -> int:
    """Skip a CommonMark inline code span or treat an unmatched backtick run as literal text."""
    end_ticks = pos
    while end_ticks < len(text) and text[end_ticks] == "`":
        end_ticks += 1
    tick_len = end_ticks - pos
    idx = end_ticks
    while idx < len(text):
        hit = text.find("`", idx)
        if hit == -1:
            return end_ticks
        run_end = hit
        while run_end < len(text) and text[run_end] == "`":
            run_end += 1
        if run_end - hit == tick_len:
            return run_end
        idx = run_end
    return end_ticks


def _find_closing_bracket(text: str, start: int) -> int | None:
    """Locate the matching ']' for '[' at start while respecting escapes, nesting, and code spans."""
    idx = start + 1
    depth = 1
    while idx < len(text):
        ch = text[idx]
        if ch == "\\":
            idx += 2
            continue
        if ch == "`":
            idx = _skip_code_span(text, idx)
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return idx
        idx += 1
    return None


def _skip_inline_ws(text: str, pos: int) -> int:
    """Advance pos past spaces, tabs, and at most one single line break."""
    seen_newline = False
    while pos < len(text) and text[pos] in " \t\r\n":
        if text[pos] == "\n":
            if seen_newline:
                break
            seen_newline = True
        pos += 1
    return pos


def _parse_link_tail(text: str, open_paren: int) -> tuple[str, bool, int]:
    """Parse link destination, optional title, and closing ')' starting at '('."""
    idx = _skip_inline_ws(text, open_paren + 1)
    if idx >= len(text):
        return "", False, idx
    if text[idx] == "<":
        dest, angle_closed, after_dest = _parse_angle_dest(text, idx)
        if not angle_closed:
            return dest, False, after_dest
        closed, end_pos = _consume_title_and_close(text, after_dest)
        return dest, closed, end_pos
    dest, balanced, ended_close, after_dest = _parse_balanced_dest(text, idx)
    if not balanced:
        return dest, False, after_dest
    closed, end_pos = _consume_title_and_close(text, after_dest)
    if not closed and ended_close:
        return dest[:-1], False, after_dest
    return dest, closed, end_pos


def _parse_angle_dest(text: str, start: int) -> tuple[str, bool, int]:
    """Parse an angle-bracketed link destination starting at '<'."""
    chars: list[str] = []
    idx = start + 1
    while idx < len(text):
        ch = text[idx]
        if ch == "\\" and idx + 1 < len(text):
            chars.append(text[idx + 1] if text[idx + 1] in "()<>\\" else text[idx : idx + 2])
            idx += 2
            continue
        if ch == ">":
            return "".join(chars), True, idx + 1
        if ch in "\r\n<":
            break
        chars.append(ch)
        idx += 1
    raw_dest = "".join(chars)
    if raw_dest.endswith(")") and raw_dest.count(")") > raw_dest.count("("):
        raw_dest = raw_dest[:-1]
    return raw_dest, False, idx


def _parse_balanced_dest(text: str, start: int) -> tuple[str, bool, bool, int]:
    """Parse a non-angle link destination with balanced parentheses."""
    chars: list[str] = []
    depth, idx, ended_close = 0, start, False
    while idx < len(text) and text[idx] not in " \t\r\n":
        ch = text[idx]
        if ch == "\\" and idx + 1 < len(text):
            chars.append(text[idx + 1] if text[idx + 1] in "()\\" else text[idx : idx + 2])
            ended_close, idx = False, idx + 2
            continue
        if ch == ")" and depth == 0:
            break
        depth += (ch == "(") - (ch == ")")
        ended_close = ch == ")"
        chars.append(ch)
        idx += 1
    return "".join(chars), depth == 0, ended_close, idx


def _consume_title_and_close(text: str, pos: int) -> tuple[bool, int]:
    """Consume optional whitespace and title followed by the closing ')' of a Markdown link."""
    idx = _skip_inline_ws(text, pos)
    if idx < len(text) and text[idx] == ")":
        return True, idx + 1
    if idx < len(text) and text[idx] in ('"', "'", "(") and idx > pos:
        title_end = _skip_link_title(text, idx)
        if title_end is None:
            return False, pos
        after_title = _skip_inline_ws(text, title_end)
        if after_title < len(text) and text[after_title] == ")":
            return True, after_title + 1
    return False, pos


def _skip_link_title(text: str, start: int) -> int | None:
    """Return the index right after a quoted or parenthesized link title, or None if unclosed."""
    opener = text[start]
    closer = ")" if opener == "(" else opener
    idx = start + 1
    while idx < len(text):
        ch = text[idx]
        if ch == "\\":
            idx += 2
            continue
        if ch == closer:
            return idx + 1
        if opener == "(" and ch == "(":
            return None
        idx += 1
    return None
