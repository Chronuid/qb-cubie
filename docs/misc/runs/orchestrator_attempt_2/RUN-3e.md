# RUN-3e: Cluster 5 — `M12` 3-OS-Matrix, `ci.yml`-Kommentare & `CI_PLATFORM_STATUS.md`

- **Knoten-Kette:** `PHASE_RED`/`PHASE_GREEN` (`M12`-Test + `.github/workflows/ci.yml`-Kommentarbereinigung) -> `LIVING_DOCS` (`CI_PLATFORM_STATUS.md`)
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3e` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3e.md`)*
- **Ausgangs-Commit (`HEAD`):** Abschluss-Commit von `RUN-3d`
- **Herkunft:** `AGY Orchestrator (Gemini 4 Neon, Medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  1. `tests/tests_meta/test_ci_workflow_docs_gate.py` (`M12`): Erwartete Matrix auf `["os: [ubuntu-24.04, macos-15, windows-2022]", "os: [ubuntu-24.04, macos-15, windows-2022]"]` aktualisieren.
  2. `.github/workflows/ci.yml`: Veraltete Freeze-Kommentare (Zeilen 64–65, 90–91) bereinigen, ohne die 3-OS-Matrix zu verändern.
  3. `CI_PLATFORM_STATUS.md` (`LIVING_DOCS`): Plattformstatus ehrlich auf den aktuellen Stand bringen (Cluster 1–3 lokal behoben & falsifiziert; Cluster 4 mit `reason`-Diagnostik gehärtet; `windows-2022` in `ci.yml` aktiv, vollständige GitHub-Actions-Bestätigung inkl. `-m slow` und `Wheel` steht noch aus).
- **Out-of-Scope:** Kein Entfernen/Einfrieren von `windows-2022` in `.github/workflows/ci.yml`; keine Änderungen an `KNOWN_ISSUES.md` (`BUG-004`, `BUG-010`) oder `src/`.
- **API-/Stopp-Regel:** Bei Klasse-3-Altlasten oder unerwarteten `docframe`/`docensurance`-Fehlern vorab stoppen.

## 2. Kontext-Delta
- `ANALYSIS_WINDOWS_COMPAT.md` (Entscheidung `E5`): `M12` schlägt aktuell auf allen Plattformen fehl, da `f1ee857c` `windows-2022` bereits reaktiviert hat.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Code-/Test-Update und `LIVING_DOCS` laufen in jeweils frischen Subagenten-Kontexten.
- **Zwischen-Commits:** Jeder Knoten endet mit einem lokalen Commit (`git add <allowlist>`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E5` Standard-Empfehlung).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md) — Abschnitt Cluster 5 & `E5`
- [test_ci_workflow_docs_gate.py](../../../../tests/tests_meta/test_ci_workflow_docs_gate.py) — `M12`-Guard
- [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) — CI-Matrix & Kommentare
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — Status-Dokument für `LIVING_DOCS`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/NODE_LIVING_DOCS.md](../../../tgd/NODE_LIVING_DOCS.md) — verbindlicher `LIVING_DOCS`-Vertrag
