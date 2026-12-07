# RUN-4 Abschlussbericht: `Wheel / windows-2022` — `pytest.xml` `infrastructure_error` & Subprozess-Diagnostik

- **Run / Zyklus:** `orchestrator_attempt_2/RUN-4`
- **Ausgangs-Commit (`HEAD`):** `37854bd9` *("Tried to prepare orchestrator_attempt_2/RUN-4.md ... and fixed a small whoopsie")*
- **Analyse-Bericht:** [ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md](./ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md)
- **Status:** Alle TGD-Knoten (`ANALYSIS` -> `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`) lokal auf `experimental` abgeschlossen (kein `git push`). Gemäß der **Ehrlichkeits-Schranke** aus [RUN-4.md](./RUN-4.md) wurden keine spekulativen Änderungen an `_adapters.py` oder `../../../../../../scripts/check_wheel.py` vorgenommen; stattdessen ist die zuvor verschluckte `pytest`-Subprozess-Diagnostik deterministisch abgesichert.

---

## 1. Abgeschlossene Knoten & Commits (lokal auf `experimental`, kein `git push`)

| Zyklus / Knoten | Commit | Scope & Ergebnis |
| :--- | :--- | :--- |
| **`RUN-4` (`ANALYSIS`)** | `15946529` | Tiefenanalyse von `CI-Data-3`, `developer/tools.py`, `cubie_benchmarks/execution/_pytest.py` und `../../../../../../scripts/check_wheel.py` in [ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md](./ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md). Nachweis der Ehrlichkeits-Schranke (Q1), Identifikation verschluckter Diagnostik an zwei Stellen (Q2) und Entwarnung zum `pip --force-reinstall`-Hinweis (Q3); `NODE_HYPOTHESIS` nicht erforderlich. |
| **`RUN-4` (`PHASE_RED`)** | `73ca475e` | Vier deterministische Linux-Regressionstests in `../../../../../../tests/tests_meta/test_pytest_report_diagnostics.py` für fehlende und ungültige `pytest.xml` in `ollama_agents.developer.tools.observe` und `cubie_benchmarks.execution._pytest.observe` (initial `4 failed`, `ruff`/`mypy` grün). |
| **`RUN-4` (`PHASE_GREEN`)** | `2a59c86e` | Begrenzte Subprozess-Diagnostik (`exit_code`/`returncode`, `command`, letzte 1000 Zeichen `stderr`/`stdout`) in `../../../../../../experiments/ollama-agents/ollama_agents/developer/tools.py` (`_diagnostic()`) und `experiments/benchmarks/cubie_benchmarks/execution/_pytest.py` (`_cases()` / `_diagnostic()`); `0` Diff in `src/qb_cubie/` und `scripts/check_wheel.py`. |
| **`RUN-4` (`LIVING_DOCS`)** | `0b0c7542` | `../../../../../../CI_PLATFORM_STATUS.md` ehrlich aktualisiert (alle 6 `Repository`-Jobs sowie `Wheel / ubuntu-24.04` & `Wheel / macos-15` grün; `Wheel / windows-2022` mit `RUN-4`-Diagnosehärtung und offenem GitHub-Actions-Vorbehalt dokumentiert). |

---

## 2. Zentrale Befunde (`Q1`–`Q3`)

1. **Q1 (Herkunft & Ehrlichkeits-Schranke):** Der `infrastructure_error` stammt aus `../../../../../../experiments/ollama-agents/ollama_agents/developer/tools.py` (`cubie-developer-tests-`). Da `test_both_installed_smoke_sets_keep_model_calls_usage_and_hash_bound_evidence` auf `windows-2022` im selben CI-Lauf bestand (inklusive Leerzeichen in `'relocated example'` und `RUNNER~1`-`TEMP`), scheiden Pfadleerzeichen, 8.3-Temp-Pfade und ein fehlender `pytest`-Wrapper als alleinige Ursache aus. Der strukturelle Unterschied in `test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` ist `archive_adapters` (`cubie_benchmarks/measurement/_adapters.py:26`), das `command[0]` auf `'python.exe'` umschreibt. Da `developer/tools.py` die Subprozess-Ausgabe verschluckte und Windows-`CreateProcess`/`venvlauncher.exe`-Verhalten unter Linux nicht falsifizierbar ist, greift die Ehrlichkeits-Schranke.
2. **Q2 (Subprozess-Diagnostik):** `developer/tools.py` und `cubie_benchmarks/execution/_pytest.py` reichen beim Fehlen/Ungültigsein von `pytest.xml` nun `exit_code`/`returncode`, `command` sowie gekürzte `stderr`/`stdout`-Enden (`[-1000:]`) in `AdapterError` bzw. `ExecutionError` durch.
3. **Q3 (`../../../../../../scripts/check_wheel.py`):** Die `pip`-Meldung `"qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel."` entsteht durch die gestufte Extra-Installation (`wheel`, `wheel[linters]`, `wheel[benchmarks]`) und ist harmlos.

---

## 3. Abschließende End-to-End-Verifikation

- **Gesamt-Testsuite (`.venv/bin/python -m pytest -q`):** `2087 passed, 12 skipped, 102 deselected, 6 warnings in 280.80s` (Exit `0`; inkl. `test_doc_frame.py`, `test_doc_ensurance.py`, `test_styleguide.py`, `test_ci_workflow_docs_gate.py` und `test_pytest_report_diagnostics.py`).
- **Out-of-Scope-Integrität (`git diff 37854bd9 -- src/qb_cubie .github/workflows/ci.yml KNOWN_ISSUES.md`):** Leer (`0` Diff).

---

## 4. Offener Verifikationspunkt für GitHub Actions (`windows-2022`)

- **`Wheel / windows-2022` (`Python 3.13` & `3.14`):** Nach Push auf `experimental` liefert der nächste GitHub-Actions-Lauf über `AdapterError` nun den exakten `exit_code`, das ausgeführte `command` sowie `stderr`/`stdout` der fehlgeschlagenen `developer-calibration`-Subprozesse, sodass die konkrete Windows-Ursache direkt am CI-Log ablesbar wird.
