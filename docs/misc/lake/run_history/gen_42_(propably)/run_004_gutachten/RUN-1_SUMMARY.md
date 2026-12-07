<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-1 Summary: Release-CI-Gating (`E2`, `M1`, `BUG-011`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~05:02 (CET)
- **Synthesebasis:** `RUN-1.md`, `HYPOTHESIS_RUN-1.md`, Commits `5505580b` (`RED`), `76926e4b` (`GREEN`), `b8080a83` (`LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `b8080a83`)
- **Git-Log:** `b8080a83` ("docs(release): close BUG-011 and document CI-gated release workflow")

---

```text
Zyklus:        run_004_gutachten/RUN-1 (Schicht 1, P0 — E2 / M1 / BUG-011)
Baseline/Ende: 449558f4 -> b8080a83 (3 atomare Commits, 0 GREEN_AUDIT, kein git push)
Ergebnis:      Vollständig abgeschlossen (alle Gates grün)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-1` hat **`BUG-011` (`M1` / `E2`)** vollständig geschlossen: `../../../../../../.github/workflows/release.yml` ruft `.github/workflows/ci.yml` jetzt zwingend über lokales `workflow_call` (`with: force_full_ci: true`) auf und koppelt `release` (`needs: ci`) sowie `pypi-publish` (`needs: [ci, release]`) hart an alle 13 CI-Jobs (6× OS/Python-Matrix + `docs` + `wheel`). Alle drei TGD-Schreibknoten schlossen ohne `GREEN_AUDIT` mit `0` Schreibgrenzen-Verletzungen und **`2643 passed`** ab.

## Decision Record (`E10`)

1. **Lokales `workflow_call` statt Check-Run-Polling (`E1`):** Deterministisch, nativ durch GitHub Actions auf `GITHUB_SHA` gepinnt, kein Race-Condition-Fenster und keine Polling-Skripte.
2. **Explizites Input `force_full_ci: true` statt `github.event_name == 'workflow_call'` (`E2`):** GitHub Actions vererbt im Reusable-Workflow den Caller-Event (`push`/`workflow_dispatch`); das explizite Boolean-Input garantiert `13/13` CI-Jobs ohne Änderung an `../../../../../../scripts/classify_ci_changes.py`.
3. **`on.push.branches: ['**']` zur Tag-Deduplizierung (`E3`):** Vermeidet doppelte Matrix-Läufe bei Tag-Pushs `v*`, ohne Branch-CI durch isoliertes `tags-ignore:` abzuschalten.
4. **100 % Stdlib-Strukturparser für Workflow-Verträge (`E5`):** Da `PyYAML` im `.venv` nicht installiert ist, validiert `test_release_workflow_ci_gate.py` alle 9 Mutanten (`M-R1`..`M-R9`) kommentarsensitiv ohne neue Abhängigkeit.
5. **Dokumentations-Abschluss (`E6`):** `BUG-011` nach `../../../SOLVED_ISSUES.md` archiviert und `DEV-GUIDE_Release-Preparation.md` auf die 3-Job-Kette (`ci` → `release` → `pypi-publish`) synchronisiert.

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `5505580b` | `test(ci): add release workflow CI-matrix gating contract tests (BUG-011)` | `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` (`+843`) |
| `PHASE_GREEN` | `76926e4b` | `ci(release): gate release and PyPI publish behind full CI workflow_call (BUG-011)` | `../../../../../../.github/workflows/ci.yml`, `.github/workflows/release.yml` (`+22/-4`) |
| `LIVING_DOCS` | `b8080a83` | `docs(release): close BUG-011 and document CI-gated release workflow` | `../../../../../../KNOWN_ISSUES.md`, `docs/misc/lake/SOLVED_ISSUES.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md` (`+22/-32`) |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-1.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue Verträge | `.venv/bin/python -m pytest -q tests/tests_meta/test_release_workflow_ci_gate.py` | `7 failed, 2 passed` (`M-R1`..`M-R7` rot) |
| `PHASE_RED` F3 Hygiene | `ruff check` & `MYPYPATH=src mypy` auf neuer Testdatei | `All checks passed!`, `0 issues` |
| `PHASE_GREEN` Workflow-Verträge | `.venv/bin/python -m pytest -q tests/tests_meta/test_release_workflow_ci_gate.py tests/tests_meta/test_ci_workflow_docs_gate.py` | `40 passed in 2.49s` |
| `PHASE_GREEN` Voll-Suite & Stil | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2643 passed, 12 skipped, 102 deselected` |
| `LIVING_DOCS` Doku-Gates | `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | `2 passed in 23.42s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-1.md](RUN-1.md) • [HYPOTHESIS_RUN-1.md](HYPOTHESIS_RUN-1.md) • [DEV-GUIDE_Release-Preparation.md](../../../../../dev/DEV-GUIDE_Release-Preparation.md) • [SOLVED_ISSUES.md](../../../SOLVED_ISSUES.md)
<!-- /qb:frame -->
