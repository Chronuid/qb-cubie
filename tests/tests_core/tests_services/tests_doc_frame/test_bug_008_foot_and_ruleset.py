"""**Tries to** specify BUG-008 contracts: optional_foot, curated/manual foot preservation, rule decoupling, and single-instance rules=."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import libcst as cst
import pytest

from qb_cubie import EBT, CstLinter, CstRule, ExceptionExpectation, TempFS, WorldState
from qb_cubie.core.protocols import Diagnostic
from qb_cubie.core.services import (
    CUBIE_DOC_FRAME_1,
    CUBIE_DOC_FRAME_2,
    CUBIE_DOC_FRAME_3,
    CUBIE_DOC_RULES,
    CUBIE_DOC_STYLE,
    CUBIE_DOCFRAME_RULE_SET,
    EPISTEMIC_NOTICE_TEXT,
    STD_FOOTER_BLOCKS,
    DocEnsurance,
    DocFrame,
    DocFrameBrokenRoute,
    DocFrameFootLinks,
    DocFrameMissing,
    DocFrameOutdated,
    DocFrameProvenanceIncomplete,
    DocRuleSet,
    FramePattern,
    FrameRuleProfile,
    NoOutput,
)
from tests.test_doc_frame import REPO_DOCFRAME_RULES

pytestmark = pytest.mark.services

_VALID_CODE_DOC = (
    "# Guide\n\n"
    "Ausreichend lange Erklärung für ein funktionierendes Python-Beispiel.\n\n"
    "```python\n"
    "print(2 + 2)\n"
    "```\n\n"
    "<details>\n<summary>Ergebnis</summary>\n\n```text\n4\n```\n</details>\n"
)

_EMPTY_OUT_CODE_DOC = (
    "# Guide\n\n"
    "Ausreichend lange Erklärung für ein Beispiel ohne Ergebnisausgabe.\n\n"
    "```python\n"
    "value = 21 * 2\n"
    "```\n\n"
    "<details>\n<summary>Ergebnis</summary>\n\n```text\n```\n</details>\n"
)

_PRINT_CODE_DOC = (
    "# Guide\n\n"
    "Ausreichend lange Erklärung für ein Beispiel mit einem print-Aufruf.\n\n"
    "```python\n"
    "print('hello')\n"
    "```\n\n"
    "<details>\n<summary>Ergebnis</summary>\n\n```text\nhello\n```\n</details>\n"
)

_HIGH_COMPLEXITY_CODE_DOC = (
    "# Guide\n\n"
    "Ausreichend lange Erklärung für ein Beispiel mit mehr als dreißig Codezeilen.\n\n"
    "```python\n"
    + "\n".join("value = 1" for _ in range(31))
    + "\nprint(value)\n```\n\n"
    "<details>\n<summary>Ergebnis</summary>\n\n```text\n1\n```\n</details>\n"
)


class _LegacyFileCheckProbe:
    """Minimal FileCheckProtocol probe for single-instance rules= parity tests."""

    rule_id = "LEGACY-FILE-RULE"
    severity = "error"
    context_key = "legacy"

    def prepare_context(self, target: str | Path, excludes: Sequence[str], patterns: Sequence[Any]) -> str:
        """Return a marker string proving legacy prepare_context was called."""
        _ = (target, excludes, patterns)
        return "legacy_ctx"

    def check_file(self, file_path: str, content: str, context: Any) -> list[Diagnostic]:
        """Emit a diagnostic when 'LEGACY_FAIL' appears in content."""
        if context == "legacy_ctx" and "LEGACY_FAIL" in content:
            return [Diagnostic(file_path, self.rule_id, 1, "Legacy check triggered")]
        return []


class _NoPrintCstRule(CstRule):
    """Minimal CstRule flagging print() calls for single-instance CstLinter tests."""

    def visit_Call(self, node: cst.Call) -> None:
        """Record a CST-NO-PRINT diagnostic when encountering a print() call."""
        if isinstance(node.func, cst.Name) and node.func.value == "print":
            self.add_diagnostic(node, "CST-NO-PRINT", "print() flagged.")


def _framed_f1_doc(title: str, banner: str = "cubie-logo-written.png", body: str = "Body.") -> str:
    """Build a minimal CUBIE_DOC_FRAME_1 document."""
    return (
        f'<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="{banner}" -->\n'
        f'<div align="center">\n\n# {title}\n\n![Cubie](.assets/{banner})\n\n'
        f"Kurze Zusammenfassung.\n\n---\n\n{EPISTEMIC_NOTICE_TEXT}\n\n---\n\n"
        "</div>\n<!-- /qb:frame -->\n\n"
        f"{body}\n\n"
        '<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->\n<!-- /qb:frame -->\n'
    )


def _seed_synced_workspace(root: Path) -> Path:
    """Seed a full minimal DocFrame project tree (F1) and synchronize all base frames."""
    for folder in ("docs/.assets", "docs/services", "experiments"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text("[project]\nname='bug-008-fixture'\n", encoding="utf-8")
    for asset in ("cubie-banner.png", "cubie-logo-written.png", "cubie-small.png"):
        (root / "docs" / ".assets" / asset).write_bytes(b"PNG")
    (root / "README.md").write_text(_framed_f1_doc("Root", "cubie-banner.png"), encoding="utf-8")
    (root / "docs" / "GUIDE_Quality-Assurance.md").write_text(_framed_f1_doc("QA"), encoding="utf-8")
    (root / "docs" / "services" / "GUIDE_DocEnsurance.md").write_text(_framed_f1_doc("Service"), encoding="utf-8")
    (root / "experiments" / "unframed.md").write_text("# Excluded\n", encoding="utf-8")
    DocFrame.update(target=root, excludes=("experiments",))
    return root


def _seed_preset_doc(
    root: Path,
    preset_id: str,
    foot_block: str,
    *,
    custom_patterns: Sequence[FramePattern] = (),
) -> Path:
    """Seed a workspace with a synced head/router document for preset_id and append foot_block."""
    _seed_synced_workspace(root)
    patterns = (CUBIE_DOC_FRAME_1, CUBIE_DOC_FRAME_2, CUBIE_DOC_FRAME_3, *custom_patterns)
    if preset_id == "CUBIE_DOC_FRAME_1":
        target_path = root / "docs" / "TARGET.md"
        target_path.write_text(_framed_f1_doc("Target"), encoding="utf-8")
    elif preset_id == "CUBIE_DOC_FRAME_2":
        target_path = root / "docs" / "REPORT.md"
        doc = (
            '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="CLI" model="Neon" effort="High" -->\n'
            "# Report\n\n**Dokument-Informationen & Herkunft:**\n"
            "- **Plattform / Umgebung:** CLI\n- **Modell:** Neon\n- **Reasoning-Effort:** High\n\n"
            "---\n\n<!-- /qb:frame -->\n\nBody.\n\n"
            '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->\n<!-- /qb:frame -->\n'
        )
        target_path.write_text(doc, encoding="utf-8")
    elif preset_id == "CUBIE_DOC_FRAME_3":
        idx_dir = root / "docs" / "idx"
        idx_dir.mkdir(parents=True, exist_ok=True)
        (idx_dir / "ITEM.md").write_text(_framed_f1_doc("Item"), encoding="utf-8")
        target_path = idx_dir / "README.md"
        doc = (
            '<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="head" banner="cubie-logo-written.png" -->\n'
            '<div align="center">\n\n# Index\n\n![Cubie](../.assets/cubie-logo-written.png)\n\n'
            f"Index.\n\n---\n\n{EPISTEMIC_NOTICE_TEXT}\n\n---\n\n</div>\n<!-- /qb:frame -->\n\n"
            '<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="router" mode="table" dir="." recursive="false" -->\n'
            "<!-- /qb:frame -->\n\n"
            '<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="foot" -->\n<!-- /qb:frame -->\n'
        )
        target_path.write_text(doc, encoding="utf-8")
    else:
        target_path = root / "docs" / "CUSTOM.md"
        doc = (
            f'<!-- qb:frame id="{preset_id}" zone="head" env="CLI" model="Neon" effort="High" -->\n'
            "# Custom\n\n**Dokument-Informationen & Herkunft:**\n"
            "- **Plattform / Umgebung:** CLI\n- **Modell:** Neon\n- **Reasoning-Effort:** High\n\n"
            "---\n\n<!-- /qb:frame -->\n\nBody.\n\n"
            f'<!-- qb:frame id="{preset_id}" zone="foot" -->\n<!-- /qb:frame -->\n'
        )
        target_path.write_text(doc, encoding="utf-8")
    DocFrame.update(target=root, pattern=patterns, excludes=("experiments",))
    marker = f'<!-- qb:frame id="{preset_id}" zone="foot" -->'
    prefix = target_path.read_text(encoding="utf-8").split(marker)[0]
    target_path.write_text(f"{prefix}{foot_block}", encoding="utf-8")
    return target_path


def _curated_links_for(preset_id: str) -> str:
    """Return valid workspace-relative curated links for preset_id."""
    if preset_id == "CUBIE_DOC_FRAME_3":
        return "[Item](./ITEM.md)"
    return "[QA-Handbuch](./GUIDE_Quality-Assurance.md) • [DocEnsurance](./services/GUIDE_DocEnsurance.md)"


def _diag_summary(report: Any) -> list[tuple[str, str, str]]:
    """Project diagnostics to (filename, rule_id, severity) tuples."""
    return [(Path(d.file_path).name, d.rule_id, d.severity) for d in report.diagnostics]


# ======================================================================================================================
# M1: FramePattern.optional_foot & STATE-GUARD
# ======================================================================================================================


@pytest.mark.parametrize(
    "pattern, expected_optional",
    [
        (CUBIE_DOC_FRAME_1, False),
        (CUBIE_DOC_FRAME_2, True),
        (CUBIE_DOC_FRAME_3, True),
    ],
    ids=["frame-1-strict", "frame-2-optional", "frame-3-optional"],
)
def test_ebt_m1_preset_optional_foot_flags(pattern: FramePattern, expected_optional: bool) -> None:
    """Mutant M1: Standard presets expose exact optional_foot booleans."""

    def read_flag() -> bool:
        return getattr(pattern, "optional_foot")  # noqa: B009

    EBT(
        target=read_flag,
        post=WorldState(returns=expected_optional),
        custom_id=f"bug008_m1_optional_foot_{pattern.id.lower()}",
    ).run()


@pytest.mark.parametrize("bad_optional", [1, "true", None], ids=["int-1", "str-true", "none"])
def test_ebt_m1_frame_pattern_optional_foot_state_guard(bad_optional: Any) -> None:
    """Mutant M1: FramePattern.optional_foot rejects non-bool values with TypeError STATE-GUARD."""

    def construct_invalid(value: Any) -> FramePattern:
        kwargs: dict[str, Any] = {"id": "CUSTOM_OPT", "optional_foot": value}
        return FramePattern(**kwargs)

    EBT(
        target=construct_invalid,
        pre=WorldState(args=(bad_optional,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        custom_id=f"bug008_m1_optional_foot_guard_{type(bad_optional).__name__}",
    ).run()


# ======================================================================================================================
# M2: Curated Markdown links in zone="foot" for FRAME_2 / FRAME_3
# ======================================================================================================================


@pytest.mark.parametrize(
    "preset_id, leading_blank",
    [
        ("CUBIE_DOC_FRAME_2", True),
        ("CUBIE_DOC_FRAME_2", False),
        ("CUBIE_DOC_FRAME_3", True),
        ("CUBIE_DOC_FRAME_3", False),
    ],
    ids=["frame2-leading-blank", "frame2-compact", "frame3-leading-blank", "frame3-compact"],
)
def test_ebt_m2_curated_footer_checked_and_preserved_byte_identical(
    preset_id: str, leading_blank: bool
) -> None:
    """Mutant M2: Curated foot links pass REPO_DOCFRAME_RULES and stay byte-identical across DocFrame.update()."""
    links = _curated_links_for(preset_id)
    sep = "\n\n" if leading_blank else "\n"
    foot_block = f'<!-- qb:frame id="{preset_id}" zone="foot" -->{sep}{links}\n<!-- /qb:frame -->\n'

    def run_curated_flow() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, preset_id, foot_block)
        initial_text = doc_path.read_text(encoding="utf-8")
        check_before = DocFrame.check(
            target=root,
            rules=REPO_DOCFRAME_RULES,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        first_update = DocFrame.update(target=root, excludes=("experiments",))
        after_first = doc_path.read_text(encoding="utf-8")
        second_update = DocFrame.update(target=root, excludes=("experiments",))
        after_second = doc_path.read_text(encoding="utf-8")
        return {
            "passed": check_before.passed,
            "files_checked_positive": check_before.files_checked >= 4,
            "diagnostics": _diag_summary(check_before),
            "first_updated": first_update.updated_files,
            "second_updated": second_update.updated_files,
            "preserved_run1": after_first == initial_text,
            "preserved_run2": after_second == initial_text,
        }

    EBT(
        target=run_curated_flow,
        arena=TempFS(),
        post=WorldState(
            returns={
                "passed": True,
                "files_checked_positive": True,
                "diagnostics": [],
                "first_updated": (),
                "second_updated": (),
                "preserved_run1": True,
                "preserved_run2": True,
            }
        ),
        custom_id=f"bug008_m2_curated_{preset_id.lower()}_{leading_blank}",
    ).run()


# ======================================================================================================================
# M3: mode="manual" preservation & invalid mode STATE-GUARD
# ======================================================================================================================


@pytest.mark.parametrize(
    "preset_id, variant",
    [
        ("CUBIE_DOC_FRAME_2", "empty"),
        ("CUBIE_DOC_FRAME_2", "centered_logo"),
        ("CUBIE_DOC_FRAME_3", "empty"),
        ("CUBIE_DOC_FRAME_3", "centered_logo"),
    ],
    ids=["frame2-manual-empty", "frame2-manual-centered", "frame3-manual-empty", "frame3-manual-centered"],
)
def test_ebt_m3_manual_mode_preserves_empty_and_centered_foot(preset_id: str, variant: str) -> None:
    """Mutant M3: mode='manual' preserves empty and <div align='center'>+cubie-small.png footers on FRAME_2/3."""
    if variant == "empty":
        foot_block = f'<!-- qb:frame id="{preset_id}" zone="foot" mode="manual" -->\n<!-- /qb:frame -->\n'
    else:
        asset_rel = "../.assets/cubie-small.png" if preset_id == "CUBIE_DOC_FRAME_3" else ".assets/cubie-small.png"
        links = _curated_links_for(preset_id)
        foot_block = (
            f'<!-- qb:frame id="{preset_id}" zone="foot" mode="manual" -->\n\n'
            f'<div align="center">\n\n![Cubie]({asset_rel})\n\n{links}\n\n</div>\n<!-- /qb:frame -->\n'
        )

    def run_manual_flow() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, preset_id, foot_block)
        initial_text = doc_path.read_text(encoding="utf-8")
        first_update = DocFrame.update(target=root, excludes=("experiments",))
        after_first = doc_path.read_text(encoding="utf-8")
        second_update = DocFrame.update(target=root, excludes=("experiments",))
        after_second = doc_path.read_text(encoding="utf-8")
        check_report = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {
            "first_updated": first_update.updated_files,
            "second_updated": second_update.updated_files,
            "preserved_run1": after_first == initial_text,
            "preserved_run2": after_second == initial_text,
            "check_passed": check_report.passed,
            "outdated_count": sum(1 for d in check_report.diagnostics if d.rule_id == "DOCFRAME-OUTDATED"),
        }

    EBT(
        target=run_manual_flow,
        arena=TempFS(),
        post=WorldState(
            returns={
                "first_updated": (),
                "second_updated": (),
                "preserved_run1": True,
                "preserved_run2": True,
                "check_passed": True,
                "outdated_count": 0,
            }
        ),
        custom_id=f"bug008_m3_manual_{preset_id.lower()}_{variant}",
    ).run()


@pytest.mark.parametrize("action", ["update", "check"])
def test_ebt_m3_invalid_foot_mode_raises_state_guard(action: str) -> None:
    """Mutant M3: Invalid foot mode attribute raises ValueError STATE-GUARD."""
    foot_block = '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="invalid" -->\n<!-- /qb:frame -->\n'

    def trigger_invalid_mode(op: str) -> Any:
        root = Path.cwd()
        _seed_preset_doc(root, "CUBIE_DOC_FRAME_2", foot_block)
        if op == "update":
            return DocFrame.update(target=root, excludes=("experiments",))
        return DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )

    EBT(
        target=trigger_invalid_mode,
        arena=TempFS(),
        pre=WorldState(args=(action,)),
        post=WorldState(raises=ExceptionExpectation(ValueError, match=r"STATE-GUARD:")),
        custom_id=f"bug008_m3_invalid_mode_{action}",
    ).run()


# ======================================================================================================================
# M4: Strict CUBIE_DOC_FRAME_1 rejects mode="manual" & normalizes curated/empty foot
# ======================================================================================================================


@pytest.mark.parametrize("action", ["update", "check"])
def test_ebt_m4_strict_frame_1_rejects_manual_mode(action: str) -> None:
    """Mutant M4: mode='manual' on strict CUBIE_DOC_FRAME_1 raises ValueError STATE-GUARD."""
    foot_block = '<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" mode="manual" -->\n[QA](./GUIDE_Quality-Assurance.md)\n<!-- /qb:frame -->\n'

    def trigger_strict_manual(op: str) -> Any:
        root = Path.cwd()
        _seed_preset_doc(root, "CUBIE_DOC_FRAME_1", foot_block)
        if op == "update":
            return DocFrame.update(target=root, excludes=("experiments",))
        return DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )

    EBT(
        target=trigger_strict_manual,
        arena=TempFS(),
        pre=WorldState(args=(action,)),
        post=WorldState(raises=ExceptionExpectation(ValueError, match=r"STATE-GUARD:")),
        custom_id=f"bug008_m4_strict_frame1_manual_{action}",
    ).run()


@pytest.mark.parametrize(
    "foot_inner, expected_rules",
    [
        ("[QA](./GUIDE_Quality-Assurance.md)", [("TARGET.md", "DOCFRAME-OUTDATED", "error")]),
        (
            "",
            [
                ("TARGET.md", "DOCFRAME-OUTDATED", "error"),
                ("TARGET.md", "DOCFRAME-FOOT-LINKS", "error"),
            ],
        ),
    ],
    ids=["curated-foot-on-frame1", "empty-foot-on-frame1"],
)
def test_ebt_m4_strict_frame_1_still_normalizes_and_flags_foot(
    foot_inner: str, expected_rules: list[tuple[str, str, str]]
) -> None:
    """Mutant M4: Strict CUBIE_DOC_FRAME_1 without mode flags curated/empty foot and normalizes via update()."""
    foot_block = f'<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->\n{foot_inner}\n<!-- /qb:frame -->\n'

    def run_strict_check_and_update() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, "CUBIE_DOC_FRAME_1", foot_block)
        before = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        upd = DocFrame.update(target=root, excludes=("experiments",))
        after = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {
            "before_passed": before.passed,
            "before_diags": _diag_summary(before),
            "updated_target": "docs/TARGET.md" in upd.updated_files,
            "has_std_logo": "![Cubie](.assets/cubie-small.png)" in doc_path.read_text(encoding="utf-8"),
            "after_passed": after.passed,
        }

    EBT(
        target=run_strict_check_and_update,
        arena=TempFS(),
        post=WorldState(
            returns={
                "before_passed": False,
                "before_diags": expected_rules,
                "updated_target": True,
                "has_std_logo": True,
                "after_passed": True,
            }
        ),
        custom_id=f"bug008_m4_strict_frame1_{'empty' if not foot_inner else 'curated'}",
    ).run()


# ======================================================================================================================
# M5: Auto-signature counter-probe, empty default footer, and mode="auto"
# ======================================================================================================================


@pytest.mark.parametrize(
    "preset_id, attr_part, foot_inner, expected_before_diags",
    [
        ("CUBIE_DOC_FRAME_2", "", "", [("REPORT.md", "DOCFRAME-FOOT-LINKS", "warning")]),
        ("CUBIE_DOC_FRAME_3", "", "", [("README.md", "DOCFRAME-FOOT-LINKS", "warning")]),
        (
            "CUBIE_DOC_FRAME_2",
            "",
            "<center>\n![Old](.assets/cubie-small.png)\n[QA](./GUIDE_Quality-Assurance.md)\n</center>",
            [("REPORT.md", "DOCFRAME-OUTDATED", "error")],
        ),
        (
            "CUBIE_DOC_FRAME_3",
            "",
            '<div align="center">\n![Old](../.assets/cubie-small.png)\n[Item](./ITEM.md)\n</div>',
            [("README.md", "DOCFRAME-OUTDATED", "error")],
        ),
        (
            "CUBIE_DOC_FRAME_2",
            ' mode="auto"',
            "[QA](./GUIDE_Quality-Assurance.md)",
            [("REPORT.md", "DOCFRAME-OUTDATED", "error")],
        ),
        (
            "CUBIE_DOC_FRAME_3",
            ' mode="auto"',
            "",
            [
                ("README.md", "DOCFRAME-OUTDATED", "error"),
                ("README.md", "DOCFRAME-FOOT-LINKS", "warning"),
            ],
        ),
    ],
    ids=[
        "frame2-empty-default",
        "frame3-empty-default",
        "frame2-stale-center-auto-sig",
        "frame3-stale-div-auto-sig",
        "frame2-mode-auto-overrides-curated",
        "frame3-mode-auto-empty",
    ],
)
def test_ebt_m5_auto_signature_default_empty_and_mode_auto(
    preset_id: str,
    attr_part: str,
    foot_inner: str,
    expected_before_diags: list[tuple[str, str, str]],
) -> None:
    """Mutant M5: Empty default foot, stale auto-signature, and mode='auto' update to STD_FOOTER_BLOCKS."""
    foot_block = f'<!-- qb:frame id="{preset_id}" zone="foot"{attr_part} -->\n{foot_inner}\n<!-- /qb:frame -->\n'

    def run_auto_flow() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, preset_id, foot_block)
        before = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        first_upd = DocFrame.update(target=root, excludes=("experiments",))
        second_upd = DocFrame.update(target=root, excludes=("experiments",))
        after = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {
            "before_diags": _diag_summary(before),
            "first_updated_non_empty": len(first_upd.updated_files) == 1,
            "second_updated": second_upd.updated_files,
            "has_canonical_logo": "![Cubie](" in doc_path.read_text(encoding="utf-8")
            and "cubie-small.png)" in doc_path.read_text(encoding="utf-8"),
            "after_passed": after.passed,
            "after_diags": _diag_summary(after),
        }

    EBT(
        target=run_auto_flow,
        arena=TempFS(),
        post=WorldState(
            returns={
                "before_diags": expected_before_diags,
                "first_updated_non_empty": True,
                "second_updated": (),
                "has_canonical_logo": True,
                "after_passed": True,
                "after_diags": [],
            }
        ),
        custom_id=f"bug008_m5_{preset_id.lower()}_{len(expected_before_diags)}_{bool(attr_part)}",
    ).run()


# ======================================================================================================================
# M6: Omitting zone="foot" & DocFrameMissing(require_foot=...)
# ======================================================================================================================


@pytest.mark.parametrize(
    "preset_id, expected_file",
    [
        ("CUBIE_DOC_FRAME_2", "REPORT.md"),
        ("CUBIE_DOC_FRAME_3", "README.md"),
    ],
    ids=["footless-frame-2", "footless-frame-3"],
)
def test_ebt_m6_footless_frame_2_and_3_pass_with_warning(preset_id: str, expected_file: str) -> None:
    """Mutant M6: Omitting zone='foot' on FRAME_2/3 emits DOCFRAME-FOOT-LINKS warning and passes."""

    def run_footless() -> dict[str, Any]:
        root = Path.cwd()
        _seed_preset_doc(root, preset_id, "")
        report = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {
            "passed": report.passed,
            "files_checked_ok": report.files_checked >= 4,
            "diagnostics": _diag_summary(report),
        }

    EBT(
        target=run_footless,
        arena=TempFS(),
        post=WorldState(
            returns={
                "passed": True,
                "files_checked_ok": True,
                "diagnostics": [(expected_file, "DOCFRAME-FOOT-LINKS", "warning")],
            }
        ),
        custom_id=f"bug008_m6_footless_{preset_id.lower()}",
    ).run()


@pytest.mark.parametrize(
    "preset_id, missing_kwargs, omit_router, expected_passed, expected_diags",
    [
        ("CUBIE_DOC_FRAME_2", {}, False, True, []),
        ("CUBIE_DOC_FRAME_3", {}, False, True, []),
        ("CUBIE_DOC_FRAME_2", {"require_foot": True}, False, False, [("REPORT.md", "DOCFRAME-MISSING", "error")]),
        ("CUBIE_DOC_FRAME_1", {"require_foot": False}, False, True, []),
        ("CUBIE_DOC_FRAME_1", {}, False, False, [("TARGET.md", "DOCFRAME-MISSING", "error")]),
        ("CUBIE_DOC_FRAME_3", {}, True, False, [("README.md", "DOCFRAME-MISSING", "error")]),
    ],
    ids=[
        "default-frame2-footless-ok",
        "default-frame3-footless-ok",
        "require-foot-true-frame2-fails",
        "require-foot-false-frame1-ok",
        "default-frame1-footless-fails",
        "default-frame3-routerless-fails",
    ],
)
def test_ebt_m6_docframe_missing_require_foot_matrix(
    preset_id: str,
    missing_kwargs: dict[str, Any],
    omit_router: bool,
    expected_passed: bool,
    expected_diags: list[tuple[str, str, str]],
) -> None:
    """Mutant M6: DocFrameMissing(require_foot=None|True|False) enforces preset optionality and router requirement."""

    def run_missing_matrix() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, preset_id, "")
        if omit_router:
            head_only = doc_path.read_text(encoding="utf-8").split(
                '<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="router"'
            )[0]
            doc_path.write_text(head_only, encoding="utf-8")
        rule = DocFrameMissing(**missing_kwargs)
        report = DocFrame.check(
            target=root,
            rules=rule,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {"passed": report.passed, "diagnostics": _diag_summary(report)}

    EBT(
        target=run_missing_matrix,
        arena=TempFS(),
        post=WorldState(returns={"passed": expected_passed, "diagnostics": expected_diags}),
        custom_id=f"bug008_m6_missing_{preset_id.lower()}_{omit_router}_{missing_kwargs.get('require_foot')}",
    ).run()


@pytest.mark.parametrize("bad_require_foot", ["yes", 1], ids=["str-yes", "int-1"])
def test_ebt_m6_docframe_missing_require_foot_state_guard(bad_require_foot: Any) -> None:
    """Mutant M6: DocFrameMissing.require_foot rejects non-bool values with TypeError STATE-GUARD."""

    def construct_missing(value: Any) -> DocFrameMissing:
        kwargs: dict[str, Any] = {"require_foot": value}
        return DocFrameMissing(**kwargs)

    EBT(
        target=construct_missing,
        pre=WorldState(args=(bad_require_foot,)),
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        custom_id=f"bug008_m6_require_foot_guard_{type(bad_require_foot).__name__}",
    ).run()


# ======================================================================================================================
# M7: Anti-Vacuous-Pass, decoupled FrameRuleProfile, & broken link in curated foot
# ======================================================================================================================


@pytest.mark.parametrize(
    "preset_id, fault_kind, expected_diags",
    [
        (
            "CUBIE_DOC_FRAME_2",
            "missing_provenance",
            [
                ("REPORT.md", "DOCFRAME-PROVENANCE-INCOMPLETE", "error"),
                ("REPORT.md", "DOCFRAME-FOOT-LINKS", "warning"),
            ],
        ),
        (
            "CUBIE_DOC_FRAME_2",
            "stale_head",
            [
                ("REPORT.md", "DOCFRAME-OUTDATED", "error"),
                ("REPORT.md", "DOCFRAME-FOOT-LINKS", "warning"),
            ],
        ),
        (
            "CUBIE_DOC_FRAME_3",
            "stale_router",
            [
                ("README.md", "DOCFRAME-OUTDATED", "error"),
                ("README.md", "DOCFRAME-FOOT-LINKS", "warning"),
            ],
        ),
    ],
    ids=["footless-f2-missing-prov", "footless-f2-stale-head", "footless-f3-stale-router"],
)
def test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass(
    preset_id: str, fault_kind: str, expected_diags: list[tuple[str, str, str]]
) -> None:
    """Mutant M7: Footless FRAME_2/3 still fail deterministically on broken provenance, head, or router."""

    def run_anti_vacuous() -> dict[str, Any]:
        root = Path.cwd()
        doc_path = _seed_preset_doc(root, preset_id, "")
        text = doc_path.read_text(encoding="utf-8")
        if fault_kind == "missing_provenance":
            text = text.replace(' model="Neon"', "").replace("- **Modell:** Neon", "- **Modell:** ")
        elif fault_kind == "stale_head":
            text = text.replace("- **Modell:** Neon", "- **Modell:** OutdatedModel")
        elif fault_kind == "stale_router":
            text = text.replace("| [Item](./ITEM.md) | Kurze Zusammenfassung. |", "| [Stale](./ITEM.md) | Alt. |")
        doc_path.write_text(text, encoding="utf-8")
        report = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {"passed": report.passed, "diagnostics": _diag_summary(report)}

    EBT(
        target=run_anti_vacuous,
        arena=TempFS(),
        post=WorldState(returns={"passed": False, "diagnostics": expected_diags}),
        custom_id=f"bug008_m7_anti_vacuous_{fault_kind}",
    ).run()


@pytest.mark.parametrize("use_custom_strict_pattern", [False, True], ids=["frame2-profile", "custom-strict-profile"])
def test_ebt_m7_decoupled_profile_without_allow_empty_foot_passes(use_custom_strict_pattern: bool) -> None:
    """Mutant M7: Decoupled FrameRuleProfile with DocFrameFootLinks(warning) passes empty foot without allow_empty_foot."""

    def run_decoupled_profile() -> dict[str, Any]:
        root = Path.cwd()
        if use_custom_strict_pattern:
            custom_pat = FramePattern(id="CUSTOM_PROFILE", head=CUBIE_DOC_FRAME_2.head, foot=STD_FOOTER_BLOCKS)
            _seed_preset_doc(
                root,
                "CUSTOM_PROFILE",
                '<!-- qb:frame id="CUSTOM_PROFILE" zone="foot" -->\n<!-- /qb:frame -->\n',
                custom_patterns=(custom_pat,),
            )
            patterns: tuple[FramePattern, ...] = (
                CUBIE_DOC_FRAME_1,
                CUBIE_DOC_FRAME_2,
                CUBIE_DOC_FRAME_3,
                custom_pat,
            )
            target_pattern = custom_pat
            expected_file = "CUSTOM.md"
        else:
            _seed_preset_doc(
                root,
                "CUBIE_DOC_FRAME_2",
                '<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->\n<!-- /qb:frame -->\n',
            )
            patterns = (CUBIE_DOC_FRAME_1, CUBIE_DOC_FRAME_2, CUBIE_DOC_FRAME_3)
            target_pattern = CUBIE_DOC_FRAME_2
            expected_file = "REPORT.md"

        profile = FrameRuleProfile(
            pattern=target_pattern,
            rules=(
                DocFrameMissing(),
                DocFrameOutdated(),
                DocFrameBrokenRoute(),
                DocFrameProvenanceIncomplete(),
                DocFrameFootLinks(severity="warning"),
            ),
        )
        report = DocFrame.check(
            target=root,
            pattern=patterns,
            rules=profile,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {
            "passed": report.passed,
            "diagnostics": _diag_summary(report),
            "expected_file": expected_file,
        }

    expected_name = "CUSTOM.md" if use_custom_strict_pattern else "REPORT.md"
    EBT(
        target=run_decoupled_profile,
        arena=TempFS(),
        post=WorldState(
            returns={
                "passed": True,
                "diagnostics": [(expected_name, "DOCFRAME-FOOT-LINKS", "warning")],
                "expected_file": expected_name,
            }
        ),
        custom_id=f"bug008_m7_decoupled_profile_{use_custom_strict_pattern}",
    ).run()


@pytest.mark.parametrize(
    "preset_id, expected_file",
    [("CUBIE_DOC_FRAME_2", "REPORT.md"), ("CUBIE_DOC_FRAME_3", "README.md")],
    ids=["frame2-broken-curated-link", "frame3-broken-curated-link"],
)
def test_ebt_m7_broken_link_in_curated_foot_reports_broken_route(preset_id: str, expected_file: str) -> None:
    """Mutant M7: Broken local link in curated FRAME_2/3 foot reports DOCFRAME-BROKEN-ROUTE error."""
    foot_block = f'<!-- qb:frame id="{preset_id}" zone="foot" -->\n[Missing](./DOES_NOT_EXIST.md)\n<!-- /qb:frame -->\n'

    def run_broken_curated() -> dict[str, Any]:
        root = Path.cwd()
        _seed_preset_doc(root, preset_id, foot_block)
        report = DocFrame.check(
            target=root,
            rules=CUBIE_DOCFRAME_RULE_SET,  # type: ignore[arg-type]
            excludes=("experiments",),
            reporter=None,
        )
        return {"passed": report.passed, "diagnostics": _diag_summary(report)}

    EBT(
        target=run_broken_curated,
        arena=TempFS(),
        post=WorldState(
            returns={"passed": False, "diagnostics": [(expected_file, "DOCFRAME-BROKEN-ROUTE", "error")]}
        ),
        custom_id=f"bug008_m7_broken_curated_{preset_id.lower()}",
    ).run()


# ======================================================================================================================
# M8: Direct single-instance rules= in DocFrame.check() and DocEnsurance() + STATE-GUARDs
# ======================================================================================================================


def _build_docframe_rule_candidate(kind: str) -> Any:
    """Construct a single-instance rule candidate for DocFrame.check()."""
    if kind == "ruleset":
        return CUBIE_DOCFRAME_RULE_SET
    if kind == "profile":
        return FrameRuleProfile(
            pattern=CUBIE_DOC_FRAME_1,
            rules=(DocFrameMissing(), DocFrameOutdated(), DocFrameBrokenRoute(), DocFrameFootLinks()),
        )
    if kind == "missing_rule":
        return DocFrameMissing()
    return _LegacyFileCheckProbe()


@pytest.mark.parametrize(
    "kind",
    ["ruleset", "profile", "missing_rule", "file_check_protocol"],
    ids=["docframe-ruleset", "frame-rule-profile", "docframe-missing", "legacy-file-check"],
)
def test_ebt_m8_docframe_check_single_instance_rules_parity(kind: str) -> None:
    """Mutant M8: DocFrame.check(rules=<single>) matches 1-tuple parity on both clean and faulty workspaces."""

    def run_parity() -> dict[str, Any]:
        clean_root = Path.cwd() / "clean"
        fault_root = Path.cwd() / "fault"
        _seed_synced_workspace(clean_root)
        _seed_synced_workspace(fault_root)
        qa_fault = fault_root / "docs" / "GUIDE_Quality-Assurance.md"
        if kind == "file_check_protocol":
            qa_fault.write_text(qa_fault.read_text(encoding="utf-8") + "\nLEGACY_FAIL\n", encoding="utf-8")
        else:
            qa_fault.write_text('<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" -->\n# QA\n<!-- /qb:frame -->\n', encoding="utf-8")

        rule = _build_docframe_rule_candidate(kind)
        clean_single = DocFrame.check(
            target=clean_root, rules=rule, excludes=("experiments",), reporter=None
        )
        clean_tuple = DocFrame.check(
            target=clean_root, rules=(rule,), excludes=("experiments",), reporter=None
        )
        fault_single = DocFrame.check(
            target=fault_root, rules=rule, excludes=("experiments",), reporter=None
        )
        fault_tuple = DocFrame.check(
            target=fault_root, rules=(rule,), excludes=("experiments",), reporter=None
        )
        return {
            "clean_parity": (clean_single.passed, clean_single.files_checked, _diag_summary(clean_single))
            == (clean_tuple.passed, clean_tuple.files_checked, _diag_summary(clean_tuple)),
            "clean_passed": clean_single.passed,
            "clean_files_ok": clean_single.files_checked >= 3,
            "fault_parity": (fault_single.passed, fault_single.files_checked, _diag_summary(fault_single))
            == (fault_tuple.passed, fault_tuple.files_checked, _diag_summary(fault_tuple)),
            "fault_failed": not fault_single.passed and len(fault_single.diagnostics) >= 1,
        }

    EBT(
        target=run_parity,
        arena=TempFS(),
        post=WorldState(
            returns={
                "clean_parity": True,
                "clean_passed": True,
                "clean_files_ok": True,
                "fault_parity": True,
                "fault_failed": True,
            }
        ),
        custom_id=f"bug008_m8_docframe_single_{kind}",
    ).run()


def test_ebt_m8_docframe_check_rules_state_guards() -> None:
    """Mutant M8: DocFrame.check rejects scalar/str/bytes/bool/int with TypeError and () with ValueError."""

    def call_bad_type(bad_rules: Any) -> Any:
        root = Path.cwd()
        _seed_synced_workspace(root)
        return DocFrame.check(target=root, rules=bad_rules, excludes=("experiments",), reporter=None)

    EBT(
        target=call_bad_type,
        arena=TempFS(),
        pre=[
            WorldState(args=("bad",)),
            WorldState(args=("",)),
            WorldState(args=(b"x",)),
            WorldState(args=(True,)),
            WorldState(args=(42,)),
        ],
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        custom_id="bug008_m8_docframe_rules_type_guard",
    ).run()

    EBT(
        target=call_bad_type,
        arena=TempFS(),
        pre=WorldState(args=((),)),
        post=WorldState(raises=ExceptionExpectation(ValueError, match=r"STATE-GUARD:")),
        custom_id="bug008_m8_docframe_rules_empty_guard",
    ).run()


def _build_doc_ensurance_candidate(kind: str) -> Any:
    """Construct a single-instance rule candidate for DocEnsurance()."""
    if kind == "doc_ruleset":
        return DocRuleSet(rules=CUBIE_DOC_RULES)
    if kind == "doc_rule_protocol":
        return NoOutput(severity="error")
    if kind == "workspace_rule_protocol":
        return DocFrameMissing(severity="error")
    if kind == "file_check_protocol":
        return _LegacyFileCheckProbe()
    return CstLinter(rules=[_NoPrintCstRule()])


@pytest.mark.parametrize(
    "kind",
    [
        "doc_ruleset",
        "doc_rule_protocol",
        "workspace_rule_protocol",
        "file_check_protocol",
        "cst_linter",
    ],
    ids=["doc-ruleset", "doc-rule", "workspace-rule", "file-check", "cst-linter"],
)
def test_ebt_m8_doc_ensurance_single_instance_rules_parity(kind: str) -> None:
    """Mutant M8: DocEnsurance(rules=<single>) matches 1-tuple rule IDs and diagnostics parity."""

    def run_parity() -> dict[str, Any]:
        root = Path.cwd()
        guide = root / "GUIDE_Demo.md"
        if kind == "doc_ruleset":
            guide.write_text(_HIGH_COMPLEXITY_CODE_DOC, encoding="utf-8")
        elif kind == "doc_rule_protocol":
            guide.write_text(_EMPTY_OUT_CODE_DOC, encoding="utf-8")
        elif kind == "workspace_rule_protocol":
            guide.write_text(_VALID_CODE_DOC, encoding="utf-8")
        elif kind == "file_check_protocol":
            guide.write_text(_VALID_CODE_DOC + "\nLEGACY_FAIL\n", encoding="utf-8")
        else:
            guide.write_text(_PRINT_CODE_DOC, encoding="utf-8")

        rule = _build_doc_ensurance_candidate(kind)
        svc_single = DocEnsurance(target=root, pattern=CUBIE_DOC_STYLE, rules=rule, arena=TempFS(), reporter=None)
        svc_tuple = DocEnsurance(target=root, pattern=CUBIE_DOC_STYLE, rules=(rule,), arena=TempFS(), reporter=None)
        rep_single = svc_single.run()
        rep_tuple = svc_tuple.run()
        diags_single = [(Path(d.file_path).name, d.rule_id, d.severity) for d in rep_single.diagnostics]
        diags_tuple = [(Path(d.file_path).name, d.rule_id, d.severity) for d in rep_tuple.diagnostics]
        return {
            "rule_ids_match": [r.rule_id for r in svc_single.rules] == [r.rule_id for r in svc_tuple.rules],
            "passed_match": rep_single.passed == rep_tuple.passed,
            "passed": rep_single.passed,
            "diags_match": diags_single == diags_tuple,
            "has_expected_diag": len(diags_single) >= 1,
        }

    EBT(
        target=run_parity,
        arena=TempFS(),
        post=WorldState(
            returns={
                "rule_ids_match": True,
                "passed_match": True,
                "passed": False,
                "diags_match": True,
                "has_expected_diag": True,
            }
        ),
        custom_id=f"bug008_m8_docensurance_single_{kind}",
    ).run()


def test_ebt_m8_doc_ensurance_rules_state_guards_and_empty_tuple_preserved() -> None:
    """Mutant M8: DocEnsurance preserves rules=() (['DOC-OUT']) and rejects str/bytes/bool/int with TypeError STATE-GUARD."""

    def call_bad_rules(bad_rules: Any) -> Any:
        return DocEnsurance(target=_EMPTY_OUT_CODE_DOC, rules=bad_rules, arena=TempFS(), reporter=None)

    def inspect_empty_tuple() -> dict[str, Any]:
        svc = DocEnsurance(target=_EMPTY_OUT_CODE_DOC, rules=(), arena=TempFS(), reporter=None)
        report = svc.run()
        return {
            "rule_ids": [r.rule_id for r in svc.rules],
            "passed": report.passed,
            "diags": list(report.diagnostics),
        }

    EBT(
        target=call_bad_rules,
        pre=[
            WorldState(args=("bad",)),
            WorldState(args=("",)),
            WorldState(args=(b"x",)),
            WorldState(args=(True,)),
            WorldState(args=(42,)),
        ],
        post=WorldState(raises=ExceptionExpectation(TypeError, match=r"STATE-GUARD:")),
        custom_id="bug008_m8_docensurance_rules_type_guard",
    ).run()

    EBT(
        target=inspect_empty_tuple,
        post=WorldState(returns={"rule_ids": ["DOC-OUT"], "passed": True, "diags": []}),
        custom_id="bug008_m8_docensurance_empty_tuple_preserved",
    ).run()
