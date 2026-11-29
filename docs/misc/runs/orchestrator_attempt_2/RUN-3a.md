# RUN-3a: Cluster 1 — `InMemoryWorkspaceView._normalize_query()` (`service_core`)

- **Knoten-Kette:** `PHASE_RED` -> `PHASE_GREEN` *(kein `HYPOTHESIS`/`LIVING_DOCS` nötig; `GUIDE_Service-Core.md` bleibt unverändert)*
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3a` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3a.md`)*
- **Ausgangs-Commit (`HEAD`):** `67295ba8`
- **Herkunft:** `AGY Orchestrator (Gemini 4 Neon, Medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Behebung des `windows-2022`-Fehlers in `InMemoryWorkspaceView._normalize_query()` (`src/qb_cubie/core/service_core/workspace.py:74`), sodass laufwerkslose verankerte Pfade (`/virtual_repo/...`) auch unter Windows (`PureWindowsPath`, `is_absolute() == False`, `anchor == "\\"`) über `_strip_root()` normalisiert werden.
- **Out-of-Scope:** Keine Änderungen an `docs/services/GUIDE_Service-Core.md`, anderen `service_core`-Modulen oder anderen `RUN-3`-Clustern.
- **API-/Stopp-Regel:** Keine öffentlichen API-Erweiterungen; bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- `ANALYSIS_WINDOWS_COMPAT.md` (Entscheidung `E1`): Deterministische Linux-Falsifikation per `monkeypatch.setattr(ws, "Path", PureWindowsPath)` in `tests/tests_core/tests_service_core/test_workspace.py` (rot vor Fix, grün nach Fix).

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** `PHASE_RED` und `PHASE_GREEN` laufen jeweils in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder Knoten endet mit einem lokalen Commit (`git add <allowlist>`, kein `git push`; `SERIES_WINDOWS_COMPAT.md` und `RUN-3*.md` bleiben unstaged).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E1` Standard-Empfehlung).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md) — Abschnitt Cluster 1 & `E1`
- [workspace.py](../../../../src/qb_cubie/core/service_core/workspace.py) — `InMemoryWorkspaceView._normalize_query()`
- [test_workspace.py](../../../../tests/tests_core/tests_service_core/test_workspace.py) — bestehende Workspace-Tests

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
