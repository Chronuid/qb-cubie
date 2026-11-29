# RUN-2b: Cluster C — Arena/Relocation & `spawn`-Einzelbefunde (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-2b` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-2b.md`)*
- **Ausgangs-Commit (`HEAD`):** Stabilisierter Abschluss von `RUN-2a`
- **Herkunft:** `AGY Orchestrator (RUN-2 SRP-Zerlegung)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Behebung der drei isolierten Befunde aus Cluster C:
  1. `src/qb_cubie/core/arenas/_relocation.py` (`_relocate_link`): Normalisierung von Windows-`\\?\`-Extended-Length-Pfaden aus `os.readlink()` + Linux-`monkeypatch`-Test in `tests/tests_core/tests_arenas/test_ci_platform_stage1.py`.
  2. `tests/tests_core/tests_arenas/test_ci_platform_stage2.py`: Lokale Funktion `invoke_cowsay` auf Modulebene (`_invoke_cowsay`) heben + Linux-Picklability-Test für `PickleCodec`.
  3. `tests/tests_core/tests_arenas/test_arena_requirements.py`: Regex für unvollständige `pyvenv.cfg` auf `(?:missing|failed to locate) pyvenv\.cfg` erweitern (`E2: Option A`).
- **Out-of-Scope:** Cluster A, B, D; keine Änderungen an `.github/workflows/ci.yml`, `test_ci_workflow_docs_gate.py`, `BUG-004`, `BUG-010`.
- **API-/Stopp-Regel:** Bei ungeplanten öffentlichen API-Erweiterungen oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Laut [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) (§2.3 & `E2`) schlagen diese 3 Einzeltests auf `windows-2022` wegen `\\?\`-Symlink-Zielen, nicht-pickelbarem lokalem Callable und `venvlauncher.exe`-Fehlermeldung fehl.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach explizitem `git add <allowlist>` (`kein git push`). Unversionierte `RUN-*.md` / `SERIES_*.md` unter `docs/misc/runs/orchestrator_attempt_2/` sind Klasse-2-Artefakte und werden **nicht** mitcommittet.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` gemäß `E2: Option A` aus `ANALYSIS_WINDOWS_UNFREEZE.md`.
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) — §2.3 & `E2`
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — für `LIVING_DOCS`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- Betroffene Dateien (erst im zuständigen Knoten lesen): `src/qb_cubie/core/arenas/_relocation.py`, `tests/tests_core/tests_arenas/test_ci_platform_stage1.py`, `tests/tests_core/tests_arenas/test_ci_platform_stage2.py`, `tests/tests_core/tests_arenas/test_arena_requirements.py`
