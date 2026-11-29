# RUN-4: `Wheel / windows-2022` — `pytest.xml` `infrastructure_error` im `developer_agent`-Study-Test (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `ANALYSIS` -> (`HYPOTHESIS` situativ) -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run-Leitfaden:** [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-4` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-4.md`)*
- **Ausgangs-Commit (`HEAD`):** `<aktuellen HEAD auf Branch experimental im Pre-Flight per git status --short && git log -n 1 --oneline verifizieren>`
- **Herkunft:** `Mensch (:3) + Gemini-App (Gemini 4 Neon, medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Ursachenanalyse und Behebung des letzten verbleibenden `windows-2022`-CI-Fehlers im `Wheel`-Job (`Python 3.13` & `3.14`):
  1. **`NODE_ANALYSIS` (Ursache & Reproduktionspfad):**
     - Lokalisiere die Stelle in `experiments/benchmarks/` (und ggf. `experiments/ollama-agents/`), die `"Missing or invalid pytest JUnit report"` wirft, und kläre, warum `pytest --junitxml=...` unter `windows-2022` im isolierten Wheel-Check (`scripts/check_wheel.py`, `python -I`, `root = tmp_path / 'calibrated study'`, 8.3-Temp-Pfad `RUNNER~1`) keine `pytest.xml` erzeugt (z. B. Executable-Auflösung, `python -I`/Import-Pfad, Quoting/Leerzeichen im Pfad, Windows-Subprozess-Fehler oder verschlucktes `stderr`/`returncode`).
     - Prüfe ergänzend in `scripts/check_wheel.py`, woher die Log-Meldung `"qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel."` stammt (harmlose Doppel-Installation derselben lokalen Wheel-Version vs. echtes Reinstall-/Abhängigkeits-Risiko).
  2. **Gezielter Fix + Absicherung (`PHASE_RED` -> `PHASE_GREEN`):**
     - **Explizite Allowlist-Freigabe:** Änderungen an `experiments/benchmarks/`, `experiments/ollama-agents/`, `scripts/check_wheel.py` und `tests/` sind für diesen Zyklus ausdrücklich zulässig, **sofern** `NODE_ANALYSIS` die Windows-Ursache eindeutig belegt und durch einen deterministischen Linux-Test falsifizierbar macht.
     - Falls `pytest`-Subprozessfehler beim Fehlen von `pytest.xml` bislang still verschluckt werden (`returncode`/`stdout`/`stderr`), diese Diagnose mitabsichern.
  3. **Dokumentations-Abgleich (`NODE_LIVING_DOCS`):**
     - [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) ehrlich auf den neuen Stand bringen: alle 6 `Repository`-Jobs (inkl. `windows-2022` Python `3.13` & `3.14`) sind grün; `Wheel / windows-2022` wartet nach diesem Fix noch auf die abschließende GitHub-Actions-Bestätigung.
- **Out-of-Scope:**
  - Keine Änderungen an `src/qb_cubie/` (sofern kein klar belegter Core-Defekt vorliegt — alle 6 `Repository`-Jobs laufen bereits grün).
  - Keine Änderungen an `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py` oder `KNOWN_ISSUES.md` (`BUG-004`, `BUG-010`).
  - Kein Version-Bump und keine Release-Vorbereitung (folgt erst nach vollständig grüner 3-OS-Matrix).
- **API-/Stopp-Regel:**
  - Bei ungeplanten öffentlichen API-Erweiterungen in `src/qb_cubie/` oder Klasse-3-Altlasten vorab stoppen.
  - **Ehrlichkeits-Schranke:** Lässt sich die Ursache für die fehlende `pytest.xml` unter Linux nicht zweifelsfrei belegen, nicht spekulativ umbauen — stattdessen gezielt die `pytest`-Subprozess-Diagnostik (`returncode`, `stdout`, `stderr`, aufgerufenes Kommando) in die Fehlermeldung durchreichen und ehrlich dokumentieren.

## 2. Kontext-Delta
- **Aktueller GitHub-Actions-Stand (nach `RUN-3` auf `experimental`):**
  - **Grün:** `Classify Changes`, `Wheel / ubuntu-24.04 (3.13 & 3.14)`, `Wheel / macos-15 (3.13 & 3.14)` sowie **alle 6 `Repository`-Jobs** (`ubuntu-24.04`, `macos-15`, **`windows-2022`** × Python `3.13` & `3.14`).
  - **Einziger verbleibender Fehler:** `Wheel / windows-2022 (Python 3.13 & 3.14)` in `tests/wheel/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` (die ersten 4 Wheel-Testdateien bestehen).
- **Konkreter Diagnose-Befund aus `RUN-3d` (`_assert_stage_completed()`):**
  - `reviewer-calibration` (4 Attempts) besteht; `developer-calibration` (Repetition 1 & 2) scheitert jeweils mit:
    - `status='infrastructure_error'`, `error=None`, `process_reason=None`, `benchmark='developer_agent'`
    - `reason="Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\Users\\RUNNER~1\\AppData\\Local\\Temp\\cubie-developer-tests-...\\pytest.xml'"`
- **Zusätzlicher Log-Hinweis:** Im selben Wheel-Lauf erscheint `"qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel."`

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset & Anti-Doppel-Lese-Regel:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext; Code-Inspektion in `experiments/` und `scripts/check_wheel.py` erfolgt erst in `NODE_ANALYSIS`, nicht vorab im Orchestrator.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit auf `experimental` (`git add <allowlist>`, **kein `git push`**, kein Release-Tagging).
- **Freigabe (`Consent-by-Exception`):** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `ANALYSIS`/`HYPOTHESIS` innerhalb der Scope-Schranke dieses Dokuments.
- **Abschluss-Hygiene:** Alle Lauf-Berichte unter `docs/misc/runs/orchestrator_attempt_2/` ablegen (`ANALYSIS*`/`HYPOTHESIS*` im `CUBIE_DOC_FRAME_2`-Format); etwaige `GREEN_AUDIT`-Protokolle bei `RESOLVED` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; am Ende `RUN-4_SUMMARY.md` erstellen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [RUN-3_SUMMARY.md](./RUN-3_SUMMARY.md) — Übergabe-Kontext aus `RUN-3`
- [scripts/check_wheel.py](../../../../scripts/check_wheel.py) — Wheel-Installation & `python -I`-Aufruf
- [tests/wheel/ollama_agents_installed.py](../../../../tests/wheel/ollama_agents_installed.py) — fehlschlagender Wheel-Test (`_assert_stage_completed`)

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [CI-Data-3.md](../../lake/CI-Data-3_Wheel_windows-2022_Python_3.13.md) Roh-Log 
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage (einzelne `NODE_*.md` erst im Subagenten laden)
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — erst für `NODE_LIVING_DOCS`
- `experiments/benchmarks/` & `experiments/ollama-agents/` — erst gezielt in `NODE_ANALYSIS` per Suche nach `Missing or invalid pytest JUnit report` inspizieren