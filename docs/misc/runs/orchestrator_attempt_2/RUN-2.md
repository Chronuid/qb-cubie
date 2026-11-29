# RUN-2: Windows-Freeze-Aufarbeitung & SRP-Zyklus-Zerlegung (Voll-autonomer TGD-Praxistest)

- **Modus:** Voll-autonomer Praxistest im AGY-Orchestrator-Modus (Anwendung von `DEV-GUIDE_Run-Documents.md` §2.4 *Ticket-Zerlegung* & modularem TGD-Baukasten)
- **Knoten-Kette:** `ANALYSIS` -> SRP-Ticket-Zerlegung (`Typ C` `SERIES` + `Typ B` Folge-Runs) -> sequenziell pro Zyklus: `HYPOTHESIS` (situativ) -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run-Leitfaden:** [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-2` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-2.md`)*
- **Ausgangs-Commit (`HEAD`):** `daef9bee` *("Mutated DEV-GUIDE_Run-Documents <3" — aktuellen `HEAD` im Pre-Flight verifizieren)*
- **Herkunft:** `Mensch (<3) + AGY (Gemini 4 Neon, High)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Systematische, lokal auf Linux verifizierbare Aufarbeitung des eingefrorenen `windows-2022`-Plattformstatus als **geschichtete / iterative TGD-Serie** gemäß [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md):
  1. **Einstieg (`NODE_ANALYSIS`):** Drift-Abgleich der historischen Windows-Befunde (`v0.0.10`, `b550b663`) gegen den heutigen `v0.1.3`-Bestand (+61 Commits, umstrukturierte `src/`-/`tests/`-Pfade, neue Subsysteme) sowie Verifikation der vier bekannten Fehler-Cluster:
     - **Cluster A (Pfad-Escaping in Fehlertext-Assertions, 46 Repo-Fehler):** `str(path)` vs. `repr()`-Backslashes (`test_ebt_fs_collisions.py`, `test_ebt_hydration_boundaries.py`, `test_settings_bundle.py`).
     - **Cluster B (OS-/Case-abhängige Datei- & Diagnose-Sortierung, 6 Repo-Fehler):** deterministische Ordnung in `DocFrame` / `DocEnsurance` (`test_docframe_cli.py`, `test_docframe_rules_and_guards.py`, `test_doc_ensurance.py`).
     - **Cluster C (Arena-/Relocation- & `spawn`-Einzelbefunde, 3 Repo-Fehler):** `test_arena_requirements.py`, `test_ci_platform_stage1.py`, `test_ci_platform_stage2.py`.
     - **Cluster D (`Wheel / windows-2022`, 1 Fehler):** `tests/wheel/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` (Ursachenanalyse & Diagnostik-Härtung für nicht-`completed` Study-Runs).
  2. **SRP-Zerlegung & sequenzielle Ausführung:** Auf Basis der Analyse einen schlanken `Typ C`-Serienrahmen (`SERIES_WINDOWS_UNFREEZE.md`) samt fokussierten `Typ B`-Folge-Runs (`RUN-2a.md`, `RUN-2b.md`, ...) schneiden und die lokal deterministisch falsifizier- und verifizierbaren Zyklen strikt sequenziell bis `LIVING_DOCS` abarbeiten (inkl. ehrlicher Aktualisierung von [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md)).
- **Out-of-Scope:**
  - **Kein eigenmächtiges Re-Enablement von `windows-2022` in [`.github/workflows/ci.yml`](../../../../.github/workflows/ci.yml)** und keine Änderung des `M12`-Guards in [`test_ci_workflow_docs_gate.py`](../../../../tests/tests_meta/test_ci_workflow_docs_gate.py): Da der lokale Host unter Linux läuft, kann ein echtes `windows-2022`-Grün erst nach menschlichem Review/`git push` auf GitHub Actions belegt werden. Die finale CI-Aktivierung wird lediglich als wartendes Folge-Ticket (`Klasse 2`) im Serien-Fahrplan vorgesehen.
  - **`BUG-004`** und **`BUG-010`** aus [KNOWN_ISSUES.md](../../../../KNOWN_ISSUES.md) bleiben unangetastet.
  - Keine spekulativen Refactorings außerhalb der belegten Windows-Kompatibilitätsursachen.
- **API-/Stopp-Regel:** Bei ungeplanten öffentlichen API-Erweiterungen, unauflösbaren Widersprüchen ohne echte Windows-Laufzeit (insb. falls Cluster D unter Linux nicht eindeutig falsifizierbar ist) oder Klasse-3-Altlasten vorab stoppen bzw. den betroffenen Teil-Cluster ehrlich als Windows-Runner-abhängig ausweisen statt zu raten.

## 2. Kontext-Delta
- Seit dem Freeze (`b550b663`, `v0.0.10`) liegen **61 Commits** bis `HEAD` (`daef9bee`, `v0.1.3`), u. a. die Projekt-Umstrukturierung (`011e1ee6`), der `Service-Core`-Umbau, `BUG-008` (`DocFrame`/`DocEnsurance`) und `BUG-009` (`scripts/classify_ci_changes.py` + `docs`-Gate).
- Aktuelle Ablagepfade der in [`CI-Data.md`](../../lake/CI-Data.md) gelisteten Testdateien:
  - `tests/tests_core/tests_ebt/test_ebt_fs_collisions.py`
  - `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py`
  - `tests/tests_user_workflows/test_settings_bundle.py`
  - `tests/tests_core/tests_services/tests_doc_ensurance/test_doc_ensurance.py`
  - `tests/tests_cli/test_docframe_cli.py`
  - `tests/tests_core/tests_services/tests_doc_frame/test_docframe_rules_and_guards.py`
  - `tests/tests_core/tests_arenas/test_arena_requirements.py`
  - `tests/tests_core/tests_arenas/test_ci_platform_stage1.py`
  - `tests/tests_core/tests_arenas/test_ci_platform_stage2.py`
  - `tests/wheel/ollama_agents_installed.py`
- Neben den regulären Gates dient `MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie` als lokal ausführbare statische Windows-Absicherung.
- Praxistest-Fokus gegenüber `RUN-1`: Prüfen, wie wirksam die neue `DEV-GUIDE_Run-Documents.md`-Disziplin (SRP-Schnitt, zweistufiges `Must-Read`/`On-Demand`, Anti-Doppel-Lese-Regel) Kontextverbrauch, Diff-Größe und Audit-Radius reduziert.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext; die fachliche Tiefenanalyse des Quellcodes erfolgt erst in `NODE_ANALYSIS` / `NODE_HYPOTHESIS`, nicht vorab im Orchestrator.
- **Sequenzielle Ausführung & Klasse-2-Disziplin (`PM5`):** Alle schreibenden Zyklen laufen strikt sequenziell im selben Working Tree; vorab angelegte Folge-Tickets (`RUN-2b.md`, ...) bleiben unversionierte Klasse-2-Artefakte und werden niemals im Commit eines vorherigen Zyklus mitcommittet.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach Schreibgrenzen-Check (**kein `git push`**, kein Release-Tagging).
- **Freigabe (`Consent-by-Exception`):** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `ANALYSIS`/`HYPOTHESIS` innerhalb der Scope-Schranke dieses Dokuments.
- **Abschluss-Hygiene:** Alle Lauf-Artefakte unter `docs/misc/runs/orchestrator_attempt_2/` ablegen (`ANALYSIS*`/`HYPOTHESIS*` im `CUBIE_DOC_FRAME_2`-Format); etwaige `GREEN_AUDIT`-Protokolle bei `RESOLVED` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; am Ende `RUN-2_SUMMARY.md` (inkl. knapper Rückmeldung zur Praxistauglichkeit von `DEV-GUIDE_Run-Documents.md` und des AGY-Orchestrator-Modus) erstellen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates, `E5a` & `PM1`–`PM8`
- [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md) — SRP-Zuschnitt, Typ A–C & Kontext-Ökonomie
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — dokumentierter Freeze-Status & Stufen 1–3
- [CI-Data.md](../../lake/CI-Data.md) — historische Windows-CI-Rohdaten (`Wheel` & `Repository`)

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [docs/tgd/README.md](../../../tgd/README.md) — universelle TGD-Invarianten & 3-Klassen-Triage (einzelne `NODE_*.md` erst im jeweiligen Subagenten laden)
- [ANALYSIS_CI_MATRIX.md](../../lake/ANALYSIS_CI_MATRIX.md) — nur bei Rückfragen zu historischen Stufe-1–3-Designentscheidungen
- [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) & [test_ci_workflow_docs_gate.py](../../../../tests/tests_meta/test_ci_workflow_docs_gate.py) — nur zur Verifikation der Out-of-Scope-CI-Grenze (`M12`)
- [KNOWN_ISSUES.md](../../../../KNOWN_ISSUES.md) — nur in `LIVING_DOCS` oder bei Abgrenzungsfragen
- [docs/README.md](../../../README.md) & [tests/README.md](../../../../tests/README.md) — Routing-Indizes für gezieltes Nachladen im jeweiligen Knoten
