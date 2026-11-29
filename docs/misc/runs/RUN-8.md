# RUN-8: `Wheel / windows-2022` — `developer_agent` ruft Basis-Python statt Venv-Python für `pytest` auf (Einzel-Agent)

- **Modus:** Fokussierter Einzel-Agenten-Durchlauf (**kein** Orchestrator-/Subagenten-Modus; schlanke Phasen-Disziplin `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`)
- **TGD-Übersicht:** [docs/tgd/README.md](../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-8` *(Ablage: `docs/misc/runs/RUN-8.md`)*
- **Ausgangs-Commit (`HEAD`):** `f023ad44` *(Branch `experimental`: `docs(runs): add RUN-4_SUMMARY.md`)*
- **Herkunft:** `Mensch + Gemini-App`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Behebung des letzten verbleibenden `Wheel / windows-2022`-Fehlers (`Python 3.13` & `3.14`) in `tests/wheel/ollama_agents_installed.py::test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence`:
  1. **Lokalisierung:** Die exakte Stelle in `experiments/benchmarks/` (und ggf. `experiments/ollama-agents/` oder `scripts/check_wheel.py`) finden, die den Python-Interpreter für den `pytest --junitxml=...`-Subprozess im `developer_agent`-Benchmark bestimmt und unter Windows auf das Basis-Python (`C:\hostedtoolcache\windows\Python\3.13.17\x64\python.exe`) statt auf das aktive Venv-Python (`...\venv\Scripts\python.exe`) auflöst (z. B. `Path(sys.executable).resolve()`, `sys._base_executable`, `shutil.which("python")` oder `PATH`-Verlust im Subprozess-Environment).
  2. **Falsifikation (`PHASE_RED`):** Deterministischen Linux-Regressionstest schreiben, der belegt, dass der `developer_agent`-`pytest`-Aufruf den aktiven Venv-Interpreter (`sys.executable`) beibehält und nicht auf einen Basis-Interpreter ohne `pytest` abdriftet.
  3. **Fix (`PHASE_GREEN`):** Minimal-invasiver Fix (Allowlist: `experiments/benchmarks/`, `experiments/ollama-agents/`, `scripts/check_wheel.py`, `tests/`) + Verifikation der betroffenen Tests, `ruff` und (falls lokal ausführbar) `scripts/check_wheel.py`.
  4. **Doku-Abgleich (`LIVING_DOCS`):** Falls nötig, [CI_PLATFORM_STATUS.md](../../../CI_PLATFORM_STATUS.md) ehrlich aktualisieren (inkl. Hinweis, dass die finale `Wheel / windows-2022`-Bestätigung auf GitHub Actions noch aussteht).
- **Out-of-Scope:**
  - Keine Änderungen an `src/qb_cubie/` (alle 6 `Repository`-Jobs inkl. `windows-2022` sind grün), `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py` oder `KNOWN_ISSUES.md`.
  - Kein Version-Bump und keine Release-Vorbereitung.
- **Stopp-Regel:** Bei unerwarteten Änderungen an `src/qb_cubie/` oder fremden Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- **Working-Tree-Hinweis (Pre-Flight):** `docs/misc/lake/CI-DATA-4.md` liegt lokal als erwartete Eingabedatei im Arbeitsverzeichnis (kein Klasse-3-Stopp; bei Commits per `git add <allowlist>` sauber trennen).
- **Eindeutiger Diagnose-Befund aus `RUN-4` / `CI-DATA-4.md`:**
  - `scripts/check_wheel.py` führt den Test aus mit:
    `C:\Users\runneradmin\AppData\Local\Temp\qb-cubie-wheel-...\venv\Scripts\python.exe -I -m pytest ...`
  - `developer-calibration` (Repetition 1 & 2) startet den internen `pytest`-Lauf jedoch mit dem Basis-Interpreter:
    `command=['C:\\hostedtoolcache\\windows\\Python\\3.13.17\\x64\\python.exe', '-I', '-B', '-m', 'pytest', ..., '--junitxml=...\\pytest.xml', ...]`
  - Ergebnis: `exit_code=1`, `stderr='C:\\hostedtoolcache\\windows\\Python\\3.13.17\\x64\\python.exe: No module named pytest'` $\to$ `Missing or invalid pytest JUnit report`.

## 3. Arbeits- & Git-Regeln
- **Einzel-Agenten-Disziplin:** Kein Orchestrator-/Subagenten-Spawning, keine `SERIES`-Dokumente; fokussiert und direkt arbeiten.
- **Gates:** Betroffene Tests (inkl. neuem Regressionstest), `ruff` auf geänderten Dateien und bei Doku-Änderungen `tests/test_doc_frame.py` & `tests/test_doc_ensurance.py` grün nachweisen.
- **Git-Disziplin:** Lokale Commits auf `experimental` mit explizitem `git add <allowlist>` sind erwünscht; **kein `git push`**, kein Release-Tagging.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` innerhalb der Scope-Schranke.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [CI-DATA-4.md](../lake/CI-DATA-4.md) — aktueller `Wheel / windows-2022`-Fehlerlog mit `No module named pytest`
- [RUN-4_SUMMARY.md](./orchestrator_attempt_2/RUN-4_SUMMARY.md) — Kontext der Diagnostik-Härtung aus `RUN-4`
- [scripts/check_wheel.py](../../../scripts/check_wheel.py) — Venv-Aufruf mit `python -I`

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md) — nur zum Nachschlagen konkreter Prüfkommandos
- [CI_PLATFORM_STATUS.md](../../../CI_PLATFORM_STATUS.md) — nur für abschließenden `LIVING_DOCS`-Abgleich
- `experiments/benchmarks/` & `experiments/ollama-agents/` — gezielt per Suche nach `cubie-developer-tests-` oder `Missing or invalid pytest JUnit report` öffnen