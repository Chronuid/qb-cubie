# RUN-3: Windows-2022-Kompatibilität abschließen (`CI-Data-2`-Befunde & Matrix-Vertrag)

- **Modus:** Kontrollierter, voll-autonomer Praxistest im AGY-Orchestrator-Modus (`DEV-GUIDE_Run-Documents.md` §2.4 *Ticket-Zerlegung* & geschichtete SRP-Zyklen)
- **Knoten-Kette:** `ANALYSIS` -> SRP-Ticket-Zerlegung (`Typ C` `SERIES` + `Typ B` Folge-Runs) -> sequenziell pro Schicht: `HYPOTHESIS` (situativ) -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run-Leitfaden:** [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3.md`)*
- **Ausgangs-Commit (`HEAD`):** `0c0338cc` *(Branch `experimental`: "Got the CI-Data-2" — aktuellen `HEAD` im Pre-Flight verifizieren)*
- **Herkunft:** `Mensch (<3) + AGY (Gemini 4 Neon, High)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Herstellung der vollständigen `windows-2022`-Plattformkompatibilität durch systematische Aufarbeitung aller in `CI-Data-2` (Python 3.13 & 3.14) belegten Restbefunde als **geschichtete, SRP-geschnittene TGD-Serie** gemäß [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md):
  1. **Einstieg (`NODE_ANALYSIS`):** Tiefenanalyse der fünf isolierten Befund-Cluster aus `CI-Data-2` sowie Ableitung eines `Typ C`-Serienrahmens (`SERIES_WINDOWS_COMPAT.md`) samt fokussierten `Typ B`-Folge-Runs (`RUN-3a.md` .. `RUN-3e.md`):
     - **Cluster 1 — `DocEnsurance` / `InMemoryWorkspaceView` (`1` Repo-Fehler, `windows-2022` 3.13 & 3.14):** `tests/test_doc_ensurance.py::test_docs_code_examples` meldet in `docs/services/GUIDE_Service-Core.md:238` (`WorkspaceView-Checks`) ein `False` am 4. Check (`view.has_path("/virtual_repo/docs/.assets/cubie-small.png")` bei `root=Path("/virtual_repo")`).
     - **Cluster 2 — Symlink-Relokation & Win32-`\\?\`-Testvertrag (`2` Repo-Fehler, `windows-2022` 3.13 & 3.14):** In `tests/tests_core/tests_arenas/test_ci_platform_stage1.py` schlagen `test_relocate_link_handles_symlinked_base_prefix` (rohes `os.readlink()` liefert `\\?\`-Pfad in der Assertion) und `test_relocate_link_strips_win32_extended_length_prefix` (doppeltes `\\?\`-Präfix im Windows-Monkeypatch / `_readlink_target()`) fehl.
     - **Cluster 3 — Backslash-Regressionstest in `test_ebt_hydration_boundaries.py` (`2` Repo-Fehler, `windows-2022` 3.13 & 3.14):** `test_hydration_error_preserves_backslash_destination_without_escaping[{tempfs,pyvenv}-nested-parent]` löst auf Windows keinen `ValueError` aus (`r"nested\sub/../../outside"` zählt unter Windows als 2 Ebenen statt 1). Prüfen, ob reiner Test-Portabilitätsfehler oder zusätzlicher `hydration.py`-Vertrag nötig ist.
     - **Cluster 4 — `Wheel / windows-2022`: `developer_agent` `infrastructure_error` (`1` Wheel-Fehler, `windows-2022` 3.13 & 3.14 — Fortführung `RUN-2` Cluster D):** `tests/wheel/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` besteht `reviewer-calibration` (4 Attempts), scheitert jedoch in `developer-calibration` (2 Attempts) mit `status='infrastructure_error'` und `error=None`. Ursachenanalyse des `developer_agent`-Pfads unter Windows (`experiments/ollama-agents/`, `experiments/benchmarks/`, `scripts/check_wheel.py`) sowie Prüfung der Diagnostik-Extraktion (`error=None`).
     - **Cluster 5 — CI-Matrix-Vertrag (`M12`) & Status-Sync (`1` Repo-Fehler auf `ubuntu-24.04`, `macos-15`, `windows-2022`):** Nach dem bewussten Re-Enablement von `windows-2022` in `.github/workflows/ci.yml` (`f1ee857c`) als **abschließende Schicht** den `M12`-Guard in `tests/tests_meta/test_ci_workflow_docs_gate.py` auf die 3-OS-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022`) anpassen und [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) ehrlich aktualisieren (inkl. offenem Hinweis auf ausstehende GitHub-Actions-Bestätigung inkl. `-m slow` auf `windows-2022`).
  2. **Sequenzielle Abarbeitung:** Alle lokal deterministisch falsifizier- und verifizierbaren Schichten strikt sequenziell bis `LIVING_DOCS` abarbeiten, bevor die abschließende `M12`-/Doku-Schicht läuft.
- **Out-of-Scope:**
  - **`BUG-004`** und **`BUG-010`** in [KNOWN_ISSUES.md](../../../../KNOWN_ISSUES.md) bleiben unangetastet.
  - Kein Entfernen oder Rück-Einfrieren von `windows-2022` in [`.github/workflows/ci.yml`](../../../../.github/workflows/ci.yml), außer die Stopp-Regel bei Cluster 4 greift explizit.
  - Keine spekulativen Refactorings außerhalb der in `CI-Data-2` belegten Ursachen und keine Änderungen an nicht-betroffenen `experiments/`-Studienverträgen.
- **API-/Stopp-Regel:**
  - Bei ungeplanten öffentlichen API-Erweiterungen oder fremden Klasse-3-Altlasten vorab stoppen.
  - **Ehrlichkeits-Schranke für Cluster 4:** Lässt sich die Windows-Ursache von `developer_agent` (`infrastructure_error`) aus Code- und Subprozess-Analyse lokal **nicht** zweifelsfrei nachweisen und durch einen deterministischen Linux-Test falsifizieren, **nicht raten** — stattdessen die echte Fehlerquelle in `_assert_stage_completed()` sichtbar machen (so dass `error` / Evidenz nicht mehr `None` ist) und `CI_PLATFORM_STATUS.md` ehrlich als „Windows-CI-Verifikation ausstehend“ markieren.

## 2. Kontext-Delta
- **Erfolg aus `RUN-2` (`d1f51e5b`):** Der reale GitHub-Actions-Lauf (`f1ee857c` -> `0c0338cc`) bestätigt, dass **Cluster A (46 historische Fehler)**, **Cluster B (6 historische Fehler)** und **2/3 von Cluster C** (`test_arena_requirements.py`, `test_ci_platform_stage2.py`) auf `windows-2022` (Python 3.13 & 3.14) vollständig behoben sind (`2022 passed`, Reduktion von `55` auf `6` Repo-Fehler).
- **Aktive CI-Matrix-Besonderheit (Pre-Flight-Relevant!):** Commit `f1ee857c` hat `windows-2022` in `.github/workflows/ci.yml` bereits reaktiviert. Dadurch ist `tests/tests_meta/test_ci_workflow_docs_gate.py::test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners` derzeit auf **allen** Plattformen (auch lokal auf Linux) rot, bis die abschließende Cluster-5-Schicht abgeschlossen ist. Zwischen-Zyklen (`Cluster 1`–`4`) verifizieren daher gezielt ihre betroffenen Suites sowie `mypy` (`linux` & `win32`) und werten den einzelnen `M12`-Fehlschlag im Gesamtlauf bis Cluster 5 nicht als eigene Regression.
- **Offener Blindspot `-m slow` auf `windows-2022`:** Da `pytest -m "not slow"` in `CI-Data-2` mit Exit-Code `1` abbrach, lief der nachfolgende Schritt `pytest -m slow -q` auf `windows-2022` noch nicht. `CI_PLATFORM_STATUS.md` darf `windows-2022` daher erst nach erfolgreichem GitHub-Actions-Grün (inkl. `-m slow` und `Wheel`) als vollständig verifiziertes Tier 1 ausweisen.
- **Lokale Absicherungs-Gates:** Reguläre Pytest-Suite (`.venv/bin/python -m pytest -q`), Wheel-Check (`scripts/check_wheel.py` / `tests/wheel/ollama_agents_installed.py` falls lokal ausführbar) sowie `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie` und `MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie`.
- **Praxistest-Fokus (`RUN-3` vs. `RUN-2`):** Bewährung der geschichteten `DEV-GUIDE_Run-Documents.md`-Orchestrierung über heterogene Subsysteme hinweg (`service_core`, `arenas`, `experiments`/`wheel`, `meta`-CI-Gate) bei sauberer Trennung von Code-Bug, Test-Portabilitäts-Bug und CI-Vertrags-Update.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset & Anti-Doppel-Lese-Regel:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext; die fachliche Code- und Fixture-Tiefenanalyse erfolgt erst in `NODE_ANALYSIS` / `NODE_HYPOTHESIS`, nicht vorab im Orchestrator.
- **Sequenzielle Ausführung & Klasse-2-Disziplin (`PM5`):** Alle schreibenden Schichten laufen strikt sequenziell im selben Working Tree (`git add <allowlist>`, niemals `git add -A`); vorab angelegte Folge-Tickets (`RUN-3b.md`, ...) und `SERIES_WINDOWS_COMPAT.md` bleiben bis zum Abschluss-Commit unversionierte Klasse-2-Artefakte.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit auf dem aktuellen Branch (`experimental`) nach Schreibgrenzen-Check (**kein `git push`**, kein Release-Tagging).
- **Freigabe (`Consent-by-Exception`):** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `ANALYSIS`/`HYPOTHESIS` innerhalb der Scope-Schranke dieses Dokuments.
- **Abschluss-Hygiene:** Alle Lauf-Artefakte unter `docs/misc/runs/orchestrator_attempt_2/` ablegen (`ANALYSIS*`/`HYPOTHESIS*` im `CUBIE_DOC_FRAME_2`-Format); etwaige `GREEN_AUDIT`-Protokolle bei `RESOLVED` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; am Ende `RUN-3_SUMMARY.md` (inkl. knapper Bewertung der Praxistauglichkeit des AGY-Orchestrator-Modus und offener Verifikationspunkte für GitHub Actions) erstellen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates, `E5a` & `PM1`–`PM8`
- [DEV-GUIDE_Run-Documents.md](../../../dev/DEV-GUIDE_Run-Documents.md) — SRP-Zuschnitt, Typ A–C & Kontext-Ökonomie
- [CI_PLATFORM_STATUS.md](../../../../CI_PLATFORM_STATUS.md) — aktueller Plattformstatus & dokumentierte Vorarbeiten
- [RUN-2_SUMMARY.md](./RUN-2_SUMMARY.md) — abgeschlossene Vorläufe & Übergabe-Kontext aus `RUN-2`
- [CI-Data-2-Repository_windows-2022_Python_3.13.md](../../lake/CI-Data-2-Repository_windows-2022_Python_3.13.md) — alle 6 `Repository / windows-2022`-Fehler (identisch zu Python 3.14)
- [CI-Data-2-Wheel_windows-2022_Python_3.13.md](../../lake/CI-Data-2-Wheel_windows-2022_Python_3.13.md) — `Wheel / windows-2022`-Fehler mit `RUN-2c`-Diagnostik (identisch zu Python 3.14)

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [docs/tgd/README.md](../../../tgd/README.md) — universelle TGD-Invarianten & 3-Klassen-Triage (einzelne `NODE_*.md` erst im jeweiligen Subagenten laden)
- [CI-Data-2.md](../../lake/CI-Data-2.md) sowie die weiteren Rohlogs (`Python_3.14`, `ubuntu-24.04`, `macos-15` in `docs/misc/lake/CI-Data-2-*.md`) — nur zur Gegenprüfung; Python 3.14 spiegelt 3.13 identisch, Linux/macOS melden ausschließlich den `M12`-Fehler
- [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md) — nur bei Rückfragen zu `RUN-2`-Entscheidungen
- [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) & [test_ci_workflow_docs_gate.py](../../../../tests/tests_meta/test_ci_workflow_docs_gate.py) — erst in `ANALYSIS` und der abschließenden Cluster-5-Schicht laden
- [GUIDE_Service-Core.md](../../../services/GUIDE_Service-Core.md) — erst im Subagenten für Cluster 1 (ab Zeile 229) prüfen
- [KNOWN_ISSUES.md](../../../../KNOWN_ISSUES.md) — nur in `LIVING_DOCS` oder bei Abgrenzungsfragen
- [docs/README.md](../../../README.md) & [tests/README.md](../../../../tests/README.md) — Routing-Indizes für gezieltes Nachladen
