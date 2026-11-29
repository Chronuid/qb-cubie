# RUN-3c: Cluster 3 — Backslash-Escape-Test in `test_ebt_hydration_boundaries.py`

- **Knoten-Kette:** `PHASE_RED` (reiner Test-Portabilitäts-Fix in `tests/`, `0` `src/`-Diff)
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3c` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3c.md`)*
- **Ausgangs-Commit (`HEAD`):** Abschluss-Commit von `RUN-3b`
- **Herkunft:** `AGY Orchestrator (Gemini 4 Neon, Medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Portabilitäts-Fix in `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` (`test_hydration_error_preserves_backslash_destination_without_escaping`, `nested-parent`-Fall): Änderung von `r"nested\sub/../../outside"` auf `r"nested\sub/../../../outside"` (3 `..`-Sprünge), sodass der Pfad sowohl auf POSIX (1 Ebene) als auch auf Windows (2 Ebenen) aus dem Workspace ausbricht und den erwarteten `ValueError` auslöst.
- **Out-of-Scope:** `0` Änderungen in `src/qb_cubie/core/arenas/hydration.py` oder anderen Dateien.
- **API-/Stopp-Regel:** Bei unerwartetem `hydration.py`-Befund oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- `ANALYSIS_WINDOWS_COMPAT.md` (Entscheidung `E3`): Reiner Test-Portabilitätsfehler durch 2 Verzeichnisebenen unter Windows-Pfadsemantik (`nested` + `sub`).

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Ausführung in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokaler Commit mit `git add tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` (`src/=0`, `docs/=0`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E3` Standard-Empfehlung).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Fixture-Hygiene (`F3`)
- [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md) — Abschnitt Cluster 3 & `E3`
- [test_ebt_hydration_boundaries.py](../../../../tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py) — betroffener Backslash-Regressionstest

### Nur bei Bedarf (`On-Demand`)
- [hydration.py](../../../../src/qb_cubie/core/arenas/hydration.py) — Referenz (nur lesend)
