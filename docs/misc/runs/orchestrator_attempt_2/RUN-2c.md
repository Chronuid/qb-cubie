# RUN-2c: Cluster D (Diagnostik-Härtung) & Cluster B Doku-Sync (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `PHASE_RED` (Test-Diagnostik-Härtung & Verifikation) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-2c` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-2c.md`)*
- **Ausgangs-Commit (`HEAD`):** Stabilisierter Abschluss von `RUN-2b`
- **Herkunft:** `AGY Orchestrator (RUN-2 SRP-Zerlegung)`

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  1. Testseitige Diagnostik-Härtung in `tests/wheel/ollama_agents_installed.py` (Zeile 207): Bei nicht-`completed` Study-Runs oder fehlender `evidence_complete` aussagekräftige Fehlerdetails (`stage`, `evidence_complete`, `status`, `error`) ausgeben, ohne `experiments/` zu verändern (`E4: Option A`).
  2. Ehrlicher Doku-Sync in `CI_PLATFORM_STATUS.md` (`LIVING_DOCS`): Cluster B als in `v0.1.3` (`Service-Core`, `workspace.py:164`) behoben ausweisen (`E3: Option A`), den Status von Cluster A, C und D aktualisieren und `windows-2022` weiterhin ehrlich als eingefroren bis zum GitHub-Actions-Lauf kennzeichnen.
- **Out-of-Scope:** Keine Änderungen an `experiments/`, `.github/workflows/ci.yml`, `test_ci_workflow_docs_gate.py`, `BUG-004`, `BUG-010`.
- **API-/Stopp-Regel:** Keine Änderungen an `src/` oder `experiments/`.

## 2. Kontext-Delta
- Laut [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) (§2.2, §2.4 & `E3`/`E4`) ist Cluster B in `v0.1.3` bereits behoben, während Cluster D unter Linux mangels Windows-Runner-Fehlerdetails nicht falsifizierbar ist.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach explizitem `git add <allowlist>` (`kein git push`). Unversionierte `RUN-*.md` / `SERIES_*.md` unter `docs/misc/runs/orchestrator_attempt_2/` sind Klasse-2-Artefakte und werden **nicht** mitcommittet.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` gemäß `E3: Option A` und `E4: Option A`.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) — §2.2, §2.4, `E3`, `E4`
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — für `LIVING_DOCS`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- `tests/wheel/ollama_agents_installed.py` (erst im zuständigen Knoten lesen)
