# RUN-1: Release-CI-Gating (`E2`, `M1`, `BUG-011`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-1` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-1.md`)*
- **Ausgangs-Commit (`HEAD`):** `449558f4`
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:** `../../../../../../.github/workflows/release.yml` hart an die vollständige CI-Matrix (alle 6 OS/Python-Jobs + `docs` aus `.github/workflows/ci.yml` über `workflow_call` oder verifiziertes Matrix-/Check-Gate auf `GITHUB_SHA`) koppeln, bevor GitHub-Release und PyPI-Upload starten; deterministischer Workflow-Vertragstest in `tests/`; `KNOWN_ISSUES.md` / `SOLVED_ISSUES.md` / Release-Doku in `LIVING_DOCS` synchronisieren.
- **Out-of-Scope:** Keine Änderungen an `../../../../../../src/qb_cubie`, `pyproject.toml` (`RUN-2`/`RUN-3`) oder `scripts/check_wheel.py`; kein Tagging, kein `git push`, kein PyPI-Upload.
- **Produktive Allowlist (`PHASE_GREEN`):** `../../../../../../.github/workflows/release.yml`, `.github/workflows/ci.yml` (sowie ggf. `scripts/classify_ci_changes.py` nur falls für `workflow_call` zwingend nötig; `tests/ = 0`, `docs/ = 0`).
- **API-/Stopp-Regel:** Bei Klasse-3-Altlasten oder ungeplanten Eingriffen außerhalb der Workflow-Dateien vorab stoppen.

## 2. Kontext-Delta
- Laut [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`M1`, `E2`) und [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md) (`BUG-011`) laufen `release.yml` und `ci.yml` bei einem Tag-Push `v*` unabhängig und parallel: `release.yml` publiziert nach alleinigem `check_wheel.py` auf `ubuntu-latest` sofort nach PyPI, ohne den Abschluss der 6-fach OS-/Python-Matrix + `docs` abzuwarten.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene schreibende Knoten endet mit genau einem lokalen, schreibgrenzen-reinen Commit (`test(...)`, `ci(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-1.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-1.md` und `RUN-1_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [.github/workflows/release.yml](../../../../../../.github/workflows/release.yml) — aktueller Release-Workflow (`BUG-011`)
- [.github/workflows/ci.yml](../../../../../../.github/workflows/ci.yml) — vollständige CI-Matrix & `docs`-Gate
- [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md) — Detail-Eintrag zu `BUG-011`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [DEV-GUIDE_Release-Preparation.md](../../../../../dev/DEV-GUIDE_Release-Preparation.md) — Release-Ablauf (für `LIVING_DOCS`)
- [scripts/classify_ci_changes.py](../../../../../../scripts/classify_ci_changes.py) — nur prüfen, falls `workflow_call` mit dem Change-Classifier interagiert
