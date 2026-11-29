# RUN-2a: Cluster A — Pfad-Escaping in `hydration.py` (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-2a` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-2a.md`)*
- **Ausgangs-Commit (`HEAD`):** `e90e1715`
- **Herkunft:** `AGY Orchestrator (RUN-2 SRP-Zerlegung)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Behebung von Cluster A (46 historische Windows-Repo-Fehler) durch Bereinigung des `!r`-Pfad-Escapings in `src/qb_cubie/core/arenas/hydration.py` (`_filesystem_mapping()` und `_Hydrator._invalid()`), sodass Windows-Backslash-Pfade unverdoppelt in Fehlermeldungen erscheinen, sowie Linux-deterministische Backslash-Regressionstests.
- **Out-of-Scope:** Cluster B, C, D; keine Änderungen an `.github/workflows/ci.yml`, `test_ci_workflow_docs_gate.py`, `BUG-004`, `BUG-010`.
- **API-/Stopp-Regel:** Bei ungeplanten öffentlichen API-Erweiterungen oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Laut [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) (§2.1) formatiert `src/qb_cubie/core/arenas/hydration.py` Pfad-Strings per `!r` (`repr()`), was unter Windows Backslashes zu `\\` verdoppelt und 46 Assertions in `test_ebt_fs_collisions.py`, `test_ebt_hydration_boundaries.py` und `test_settings_bundle.py` bricht (`E1: Option A`).

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach explizitem `git add <allowlist>` (`kein git push`). Unversionierte `RUN-*.md` / `SERIES_*.md` unter `docs/misc/runs/orchestrator_attempt_2/` sind Klasse-2-Artefakte und werden **nicht** mitcommittet.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` gemäß `E1: Option A` aus `ANALYSIS_WINDOWS_UNFREEZE.md`.
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) — §2.1 & `E1`
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — für `LIVING_DOCS`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- Betroffene Dateien (erst im zuständigen Knoten lesen): `src/qb_cubie/core/arenas/hydration.py`, `tests/tests_core/tests_ebt/test_ebt_fs_collisions.py`, `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py`, `tests/tests_user_workflows/test_settings_bundle.py`
