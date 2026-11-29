# RUN-8: `Wheel / windows-2022` — `pytest.xml` `infrastructure_error` im `developer_agent`-Test (Einzel-Agent)

- **Modus:** Fokussierter Einzel-Agenten-Durchlauf (**kein** Orchestrator-/Subagenten-Modus; schlanke Phasen-Disziplin `ANALYSIS` -> `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`)
- **TGD-Übersicht:** [docs/tgd/README.md](../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run-Leitfaden:** [DEV-GUIDE_Run-Documents.md](../../dev/DEV-GUIDE_Run-Documents.md)
- **Run / Zyklus:** `RUN-8` *(Ablage: `docs/misc/runs/RUN-8.md`)*
- **Ausgangs-Commit (`HEAD`):** `f023ad44` *(Branch `experimental`: `docs(runs): add RUN-4_SUMMARY.md`)*
- **Herkunft:** `Mensch + Gemini-App`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Gezielte Ursachenanalyse und Behebung des verbleibenden `Wheel / windows-2022`-Fehlers (`Python 3.13` & `3.14`) in `tests/wheel/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence`:
  1. **Delta-Prüfung gegen `RUN-4`:** Zuerst [`RUN-4_SUMMARY.md`](./orchestrator_attempt_2/RUN-4_SUMMARY.md) und [`CI-DATA-4.md`](../lake/CI-DATA-4.md) abgleichen, um Doppelarbeit zu vermeiden und exakt festzustellen, was `RUN-4` bereits adressiert hat und warum `developer-calibration` weiterhin mit `Missing or invalid pytest JUnit report: ... pytest.xml` fehlschlägt.
  2. **Ursachen- & Fix-Pfad:** Die konkrete Stelle in `experiments/benchmarks/` (und ggf. `experiments/ollama-agents/` oder `scripts/check_wheel.py`) lokalisieren, an der `pytest --junitxml=...` unter Windows scheitert oder `pytest.xml` nicht erzeugt wird (inkl. Prüfung von `python -I`, Pfad-/Leerzeichen-Handling bei `calibrated study`, 8.3-Temp-Pfad `RUNNER~1` und ggf. verschlucktem Subprozess-`stderr`/`returncode`).
  3. **Falsifikation & Umsetzung (`PHASE_RED` -> `PHASE_GREEN`):** Deterministischen Linux-Regressionstest schreiben, Fix minimal-invasiv umsetzen (Allowlist: `experiments/benchmarks/`, `experiments/ollama-agents/`, `scripts/check_wheel.py`, `tests/`) und betroffene Test- sowie Linter-Gates grün nachweisen.
  4. **Doku-Abgleich (`LIVING_DOCS`):** Falls sich der Plattformstatus ändert, [`CI_PLATFORM_STATUS.md`](../../../CI_PLATFORM_STATUS.md) ehrlich nachziehen (inkl. Hinweis auf ausstehende `windows-2022`-CI-Bestätigung).
- **Out-of-Scope:**
  - Keine Änderungen an `src/qb_cubie/` (alle 6 `Repository`-Jobs inkl. `windows-2022` sind grün), `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py` oder `KNOWN_ISSUES.md`.
  - Kein Version-Bump und keine Release-Vorbereitung.
- **API-/Stopp-Regel:**
  - **Ehrlichkeits-Schranke:** Lässt sich die Windows-Ursache lokal nicht eindeutig nachweisen und falsifizieren, **nicht spekulativ patchen** — stattdessen die fehlende `pytest`-Subprozess-Diagnostik (`returncode`, Kommando, `stdout`/`stderr`) in die Fehlermeldung durchreichen und klar dokumentieren.
  - Sollte `CI-DATA-4.md` zeitlich noch vor `RUN-4` liegen (z. B. veraltetes Log ohne `RUN-4`-Änderungen), vor dem ersten Edit kurz stoppen und den Befund melden.

## 2. Kontext-Delta
- **Working-Tree-Hinweis für Pre-Flight (`3-Klassen-Triage`):** `docs/misc/lake/CI-DATA-4.md` liegt aktuell lokal als `AM` im Arbeitsverzeichnis und ist **ausdrücklich als erwartete Eingabedatei** für diesen Lauf freigegeben (kein Klasse-3-Stopp; bei lokalen Commits bitte sauber per `git add <allowlist>` trennen).
- **Aktueller CI-Befund (`CI-DATA-4.md`):**
  - Die ersten 4 Wheel-Testdateien sowie `reviewer-calibration` (4 Attempts) bestehen.
  - `developer-calibration` (Repetition 1 & 2) meldet jeweils:
    - `status='infrastructure_error'`, `error=None`, `process_reason=None`
    - `reason="Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\Users\\RUNNER~1\\AppData\\Local\\Temp\\cubie-developer-tests-...\\pytest.xml'"`
  - Zudem erscheint beim Wheel-Install-Schritt die Meldung `qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.`

## 3. Arbeits- & Git-Regeln
- **Schlanke Einzel-Agenten-Ausführung:** Kein Subagenten-Spawning, keine neuen `SERIES`-Dokumente oder mehrstufigen Ticket-Zerlegungen; direkt und fokussiert arbeiten.
- **Phasen-Disziplin:** Test-Red-Nachweis vor dem Fix dokumentieren, Schreibgrenzen einhalten und am Ende betroffene Tests, `ruff`, `mypy` (falls `src/`/`scripts/` betroffen) sowie bei Doku-Änderungen `tests/test_doc_frame.py` & `tests/test_doc_ensurance.py` grün nachweisen.
- **Git-Disziplin:** Lokale Commits auf `experimental` mit explizitem `git add <allowlist>` sind erwünscht; **kein `git push`**, kein Release-Tagging.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` innerhalb der oben genannten Scope-Schranke.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [CI-DATA-4.md](../lake/CI-DATA-4.md) — aktueller `Wheel / windows-2022`-Fehlerlog
- [RUN-4_SUMMARY.md](./orchestrator_attempt_2/RUN-4_SUMMARY.md) — Vorarbeit & bereits getroffene Änderungen aus `RUN-4`
- [scripts/check_wheel.py](../../../scripts/check_wheel.py) — Wheel-Installation & `python -I`-Ausführung
- [tests/wheel/ollama_agents_installed.py](../../../tests/wheel/ollama_agents_installed.py) — fehlschlagender Wheel-Test

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md) — nur zum Nachschlagen konkreter Prüfkommandos
- [CI_PLATFORM_STATUS.md](../../../CI_PLATFORM_STATUS.md) — nur falls ein `LIVING_DOCS`-Update nötig wird
- `experiments/benchmarks/` & `experiments/ollama-agents/` — gezielt per Suche nach `Missing or invalid pytest JUnit report` inspizieren