"""Check balanced Markdown link parsing contracts for DocFrame (origin: BUG-010 / test_bug_010_balanced_links.py)."""

from __future__ import annotations

from pathlib import Path

import pytest

from qb_cubie.core.services import (
    CUBIE_DOCFRAME_RULE_SET,
    DocFrame,
    DocFrameBrokenRoute,
    DocFrameFootLinks,
)

pytestmark = pytest.mark.services


def _build_f2_doc(
    *,
    title: str = "BUG-010 Probe",
    prompt_block: str = "",
    foot_content: str = "",
) -> str:
    """Build a self-contained F1-clean CUBIE_DOC_FRAME_2 document with manual foot zone."""
    head_parts = [
        '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="CLI" model="Neon" effort="High" -->',
        f"# {title}",
        "",
        "**Dokument-Informationen & Herkunft:**",
        "- **Plattform / Umgebung:** CLI",
        "- **Modell:** Neon",
        "- **Reasoning-Effort:** High",
        "",
        "---",
    ]
    if prompt_block:
        head_parts.extend(["", prompt_block])
    head_parts.append("<!-- /qb:frame -->")

    lines = [
        "\n".join(head_parts),
        "",
        "## Inhalt",
        "",
        "Isolierter Testkörper für BUG-010.",
        "",
        '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->',
        foot_content,
        "<!-- /qb:frame -->",
        "",
    ]
    return "\n".join(lines)


def _seed_f2_workspace(
    root: Path,
    *,
    foot_content: str,
    prompt_block: str = "",
    existing_targets: tuple[str, ...] = (),
    sync_before_check: bool = True,
) -> Path:
    """Seed a self-contained CUBIE_DOC_FRAME_2 workspace (F1) with optional sibling targets."""
    docs_dir = root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text("[project]\nname='bug-010-fixture'\n", encoding="utf-8")

    for rel_target in existing_targets:
        target_path = docs_dir / rel_target
        target_path.parent.mkdir(parents=True, exist_ok=True)
        if target_path.suffix == ".png":
            target_path.write_bytes(b"PNG")
        else:
            target_path.write_text("# Target\n", encoding="utf-8")

    doc_path = docs_dir / "REPORT.md"
    doc_path.write_text(
        _build_f2_doc(prompt_block=prompt_block, foot_content=foot_content),
        encoding="utf-8",
    )
    if sync_before_check:
        DocFrame.update(target=doc_path)
    return doc_path


# ========== F1 CALIBRATION ANCHOR (GREEN BASELINE BEFORE & AFTER FIX) =================================================


def test_docframe_fixture_baseline_normal_links_and_missing_target(tmp_path: Path) -> None:
    """F1 calibration: Check whether CUBIE_DOC_FRAME_2 fixture syncs idempotently and handles normal links."""
    doc_path = _seed_f2_workspace(
        tmp_path,
        foot_content="[Normal](./normal.md)",
        existing_targets=("normal.md",),
        sync_before_check=True,
    )
    second_update = DocFrame.update(target=doc_path)
    assert second_update.updated_files == ()

    ok_report = DocFrame.check(target=doc_path, rules=CUBIE_DOCFRAME_RULE_SET, reporter=None)
    assert ok_report.files_checked == 1
    assert ok_report.passed is True
    assert ok_report.diagnostics == ()

    (tmp_path / "docs" / "normal.md").unlink()
    broken_report = DocFrame.check(target=doc_path, rules=CUBIE_DOCFRAME_RULE_SET, reporter=None)
    assert broken_report.files_checked == 1
    assert broken_report.passed is False
    assert [d.rule_id for d in broken_report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert "'./normal.md'" in broken_report.diagnostics[0].message


# ========== M-H9: BALANCED PARENS, ANGLES, TITLES & FRAGMENTS (VALID TARGETS) =========================================


@pytest.mark.parametrize(
    ("markdown_link", "target_rel_path"),
    [
        ("[Report](./report(1).md)", "report(1).md"),
        ("[Nested](./a(b(c)).md)", "a(b(c)).md"),
        ("[NestedFragment](./a(b(c)).md#sec(2)?v=(1))", "a(b(c)).md"),
        (r"[Escaped](./report\(1\).md)", "report(1).md"),
        ('[DoubleTitle](./report(1).md "Doc (v1)")', "report(1).md"),
        ("[SingleTitle](./report(1).md 'Doc (v1)')", "report(1).md"),
        ("[ParenTitle](./report(1).md (Doc Title))", "report(1).md"),
        ('[Angled](<./report (1).md> "Title")', "report (1).md"),
    ],
    ids=[
        "single-parens",
        "nested-parens",
        "nested-parens-fragment-query",
        "escaped-parens",
        "double-quoted-title",
        "single-quoted-title",
        "paren-title",
        "angle-brackets-with-spaces-and-title",
    ],
)
def test_docframe_broken_route_accepts_balanced_parens_angles_titles_and_fragments(
    tmp_path: Path,
    markdown_link: str,
    target_rel_path: str,
) -> None:
    """M-H9: DocFrame.update() -> check() should accept existing targets with balanced parens, escapes, angles, titles, and fragments."""
    doc_path = _seed_f2_workspace(
        tmp_path,
        foot_content=markdown_link,
        existing_targets=(target_rel_path,),
        sync_before_check=True,
    )
    assert (tmp_path / "docs" / target_rel_path).is_file()

    report = DocFrame.check(target=doc_path, rules=CUBIE_DOCFRAME_RULE_SET, reporter=None)
    assert report.files_checked == 1
    assert report.passed is True
    assert report.diagnostics == ()


# ========== M-H10: MISSING PAREN TARGETS & UNBALANCED LINKS ===========================================================


@pytest.mark.parametrize(
    ("markdown_link", "expected_reported_target", "existing_targets"),
    [
        ("[Missing](./missing(1).md)", "./missing(1).md", ()),
        ("[MissingNested](./a(b(c)).md#sec(2))", "./a(b(c)).md", ()),
        (r"[MissingEscaped](./missing\(1\).md)", "./missing(1).md", ()),
        ('[MissingTitled](./missing(1).md "Doc (v1)")', "./missing(1).md", ()),
        ('[MissingAngled](<./missing (1).md> "Title")', "./missing (1).md", ()),
        ("[UnclosedParenWithLiteralFile](./report(1.md)", "./report(1.md", ("report(1.md",)),
        ("[UnclosedAtEol](./report(1.md", "./report(1.md", ("report(1.md",)),
        ("[UnclosedAngle](<./report (1).md)", "./report (1).md", ("report (1).md",)),
    ],
    ids=[
        "missing-single-parens",
        "missing-nested-parens",
        "missing-escaped-parens",
        "missing-titled",
        "missing-angled",
        "unbalanced-open-paren",
        "unclosed-at-eol",
        "unclosed-angle-bracket",
    ],
)
def test_docframe_broken_route_flags_missing_paren_targets_and_unbalanced_links(
    tmp_path: Path,
    markdown_link: str,
    expected_reported_target: str,
    existing_targets: tuple[str, ...],
) -> None:
    """M-H10: Missing paren targets should report full untruncated paths and unclosed/unbalanced links should emit DOCFRAME-BROKEN-ROUTE."""
    doc_path = _seed_f2_workspace(
        tmp_path,
        foot_content=markdown_link,
        existing_targets=existing_targets,
        sync_before_check=True,
    )

    report = DocFrame.check(target=doc_path, rules=(DocFrameBrokenRoute(),), reporter=None)
    assert report.files_checked == 1
    assert report.passed is False
    assert [d.rule_id for d in report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert repr(expected_reported_target) in report.diagnostics[0].message


def test_docframe_broken_route_flags_extra_closing_paren_target(tmp_path: Path) -> None:
    """M-H10 (Regression guard): Extra closing paren should terminate target early and flag missing truncated route."""
    doc_path = _seed_f2_workspace(
        tmp_path,
        foot_content="[ExtraClose](./report1).md)",
        existing_targets=("report(1).md",),
        sync_before_check=True,
    )

    report = DocFrame.check(target=doc_path, rules=(DocFrameBrokenRoute(),), reporter=None)
    assert report.files_checked == 1
    assert report.passed is False
    assert [d.rule_id for d in report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert "'./report1'" in report.diagnostics[0].message


# ========== M-H11: CODE SPANS, CODE FENCES, EXTERNAL URLS & PROSE PARENS ==============================================


def test_docframe_ignores_code_spans_fences_external_and_prose_parens(tmp_path: Path) -> None:
    """M-H11: Links inside inline code spans, fenced blocks, external URLs, anchors, and trailing prose parens should not false-fail."""
    prompt_fences = (
        "```text\n"
        "[FenceBacktick](./missing_fence(1).md)\n"
        "```\n\n"
        "~~~text\n"
        "[FenceTilde](./missing_tilde(2).md)\n"
        "~~~"
    )
    foot_content = (
        "Inline code: `[SingleTick](./missing_inline(1).md)` and ``[DoubleTick](./missing_inline(2).md)``\n"
        "[Wiki](https://en.wikipedia.org/wiki/Function_(mathematics))\n"
        "[Mail](mailto:user(1)@example.com)\n"
        "[Anchor](#section(1))\n"
        "[Valid](./valid.md) (Hinweis zu (1))"
    )
    doc_path = _seed_f2_workspace(
        tmp_path,
        prompt_block=prompt_fences,
        foot_content=foot_content,
        existing_targets=("valid.md",),
        sync_before_check=True,
    )

    report = DocFrame.check(target=doc_path, rules=CUBIE_DOCFRAME_RULE_SET, reporter=None)
    assert report.files_checked == 1
    assert report.passed is True
    assert report.diagnostics == ()


# ========== M-H12: UNMATCHED BACKTICK, NESTED IMAGE LABEL & FOOT-LINKS PARITY =========================================


def test_unmatched_backtick_nested_image_and_foot_links_parity(tmp_path: Path) -> None:
    """M-H12: Unmatched backtick should not mask later broken links, nested images should be checked, and FootLinks should reject fake/unclosed links."""
    # 1. Single unmatched literal backtick should not swallow the rest of the line.
    backtick_root = tmp_path / "backtick_case"
    backtick_doc = _seed_f2_workspace(
        backtick_root,
        foot_content="Hinweis ` siehe [Broken](./missing(1).md)",
        sync_before_check=True,
    )
    backtick_report = DocFrame.check(target=backtick_doc, rules=(DocFrameBrokenRoute(),), reporter=None)
    assert backtick_report.files_checked == 1
    assert backtick_report.passed is False
    assert [d.rule_id for d in backtick_report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert "'./missing(1).md'" in backtick_report.diagnostics[0].message

    # 2a. Nested image inside link label — both valid.
    nested_ok_root = tmp_path / "nested_ok"
    nested_ok_doc = _seed_f2_workspace(
        nested_ok_root,
        foot_content="[![Logo](.assets/cubie(1).png)](./report(1).md)",
        existing_targets=(".assets/cubie(1).png", "report(1).md"),
        sync_before_check=True,
    )
    nested_ok_report = DocFrame.check(target=nested_ok_doc, rules=CUBIE_DOCFRAME_RULE_SET, reporter=None)
    assert nested_ok_report.files_checked == 1
    assert nested_ok_report.passed is True
    assert nested_ok_report.diagnostics == ()

    # 2b. Nested image inside link label — missing inner image with parens.
    nested_bad_img_root = tmp_path / "nested_bad_img"
    nested_bad_img_doc = _seed_f2_workspace(
        nested_bad_img_root,
        foot_content="[![Logo](.assets/missing(1).png)](./report(1).md)",
        existing_targets=("report(1).md",),
        sync_before_check=True,
    )
    nested_bad_img_report = DocFrame.check(target=nested_bad_img_doc, rules=(DocFrameBrokenRoute(),), reporter=None)
    assert nested_bad_img_report.files_checked == 1
    assert nested_bad_img_report.passed is False
    assert [d.rule_id for d in nested_bad_img_report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert "'.assets/missing(1).png'" in nested_bad_img_report.diagnostics[0].message

    # 2c. Nested image inside link label — missing outer link with parens.
    nested_bad_link_root = tmp_path / "nested_bad_link"
    nested_bad_link_doc = _seed_f2_workspace(
        nested_bad_link_root,
        foot_content="[![Logo](.assets/cubie(1).png)](./missing_outer(1).md)",
        existing_targets=(".assets/cubie(1).png",),
        sync_before_check=True,
    )
    nested_bad_link_report = DocFrame.check(target=nested_bad_link_doc, rules=(DocFrameBrokenRoute(),), reporter=None)
    assert nested_bad_link_report.files_checked == 1
    assert nested_bad_link_report.passed is False
    assert [d.rule_id for d in nested_bad_link_report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]
    assert "'./missing_outer(1).md'" in nested_bad_link_report.diagnostics[0].message

    # 3a. DocFrameFootLinks rejects code-span-only pseudo links.
    foot_code_root = tmp_path / "foot_code_only"
    foot_code_doc = _seed_f2_workspace(
        foot_code_root,
        foot_content="`[Fake](./report(1).md)`",
        existing_targets=("report(1).md",),
        sync_before_check=True,
    )
    foot_code_report = DocFrame.check(target=foot_code_doc, rules=(DocFrameFootLinks(severity="error"),), reporter=None)
    assert foot_code_report.files_checked == 1
    assert foot_code_report.passed is False
    assert [d.rule_id for d in foot_code_report.diagnostics] == ["DOCFRAME-FOOT-LINKS"]

    # 3b. DocFrameFootLinks rejects unclosed/unbalanced links.
    foot_unclosed_root = tmp_path / "foot_unclosed_only"
    foot_unclosed_doc = _seed_f2_workspace(
        foot_unclosed_root,
        foot_content="[Broken](./report(1.md)",
        existing_targets=("report(1.md",),
        sync_before_check=True,
    )
    foot_unclosed_report = DocFrame.check(
        target=foot_unclosed_doc,
        rules=(DocFrameFootLinks(severity="error"),),
        reporter=None,
    )
    assert foot_unclosed_report.files_checked == 1
    assert foot_unclosed_report.passed is False
    assert [d.rule_id for d in foot_unclosed_report.diagnostics] == ["DOCFRAME-FOOT-LINKS"]

    # 3c. DocFrameFootLinks accepts a valid balanced-paren link.
    foot_valid_root = tmp_path / "foot_valid"
    foot_valid_doc = _seed_f2_workspace(
        foot_valid_root,
        foot_content="[Report](./report(1).md)",
        existing_targets=("report(1).md",),
        sync_before_check=True,
    )
    foot_valid_report = DocFrame.check(
        target=foot_valid_doc,
        rules=(DocFrameFootLinks(severity="error"),),
        reporter=None,
    )
    assert foot_valid_report.files_checked == 1
    assert foot_valid_report.passed is True
    assert foot_valid_report.diagnostics == ()
