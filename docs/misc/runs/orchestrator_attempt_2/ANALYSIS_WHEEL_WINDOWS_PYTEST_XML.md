<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Analyse: `Wheel / windows-2022` — Fehlende `pytest.xml` im `developer_agent`-Study-Test (`RUN-4`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 29. November 2026, ~06:21 (CET)
- **Synthesebasis:** `docs/misc/lake/CI-Data-3_Wheel_windows-2022_Python_3.13.md`, `tests/wheel/ollama_agents_installed.py`, `scripts/check_wheel.py`, `experiments/ollama-agents/ollama_agents/developer/tools.py`, `experiments/ollama-agents/ollama_agents/developer/adapter.py`, `experiments/ollama-agents/ollama_agents/reviewer/tools.py`, `experiments/benchmarks/cubie_benchmarks/execution/_pytest.py`, `experiments/benchmarks/cubie_benchmarks/execution/_process.py`, `experiments/benchmarks/cubie_benchmarks/measurement/_adapters.py`, `experiments/benchmarks/cubie_benchmarks/adapters/_transport.py`, `experiments/benchmarks/cubie_benchmarks/scaffolding/ollama.py`, `experiments/ollama-agents/ollama_agents/pilot/live.py`, `pyproject.toml`
- **Stand:** qb-cubie (`v0.1.3`, Branch `experimental`, Commit `37854bd9`)
- **Git-Log:** `37854bd9` ("Tried to prepare orchestrator_attempt_2/RUN-4.md ... and fixed a small whoopsie")

---
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

1. **`[BLOCKER]` Q1 — Herkunft und Ehrlichkeits-Schranke zur fehlenden `pytest.xml`:** Der `infrastructure_error` (`Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\Users\\RUNNER~1\\AppData\\Local\\Temp\\cubie-developer-tests-...\\pytest.xml'`) stammt exakt aus [`experiments/ollama-agents/ollama_agents/developer/tools.py:44`](../../../experiments/ollama-agents/ollama_agents/developer/tools.py#L38-L44) (erkennbar am Temp-Präfix `cubie-developer-tests-` in Zeile 15). Bemerkenswert ist der Kontrast im selben CI-Lauf (`CI-Data-3` Zeile 128 `...F`): `test_both_installed_smoke_sets_keep_model_calls_usage_and_hash_bound_evidence` **besteht** auf `windows-2022` (inklusive `developer_agent`, Leerzeichen in `'relocated example'` und identischem `RUNNER~1`-`TEMP`), während erst `test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` (`measure_smoke` -> `freeze_suite` -> `run_frozen_suite`) scheitert. Der strukturelle Unterschied liegt in `archive_adapters` ([`cubie_benchmarks/measurement/_adapters.py:26`](../../../experiments/benchmarks/cubie_benchmarks/measurement/_adapters.py#L24-L27)), das `command[0]` von `sys.executable` auf `Path(sys.executable).name` (`'python.exe'`) umschreibt. Da `developer/tools.py:44` jedoch `exit_code`, `stdout`, `stderr` und `command` verschluckt und Windows-`venvlauncher.exe`/`CreateProcess`-Verhalten unter Linux nicht falsifizierbar ist, greift hier ausdrücklich die **Ehrlichkeits-Schranke** aus [`RUN-4.md`](./RUN-4.md): keine spekulativen Rewrites ohne Windows-Diagnostik.
2. **`[RISIKO]` Q2 — Verschluckte Subprozess-Diagnostik an zwei Stellen:** Sowohl [`experiments/ollama-agents/ollama_agents/developer/tools.py:43-44`](../../../experiments/ollama-agents/ollama_agents/developer/tools.py#L43-L44) als auch [`experiments/benchmarks/cubie_benchmarks/execution/_pytest.py:74-75`](../../../experiments/benchmarks/cubie_benchmarks/execution/_pytest.py#L68-L75) fangen `(OSError, ET.ParseError, KeyError)` beim Parsen der JUnit-XML ab und verwerfen dabei `exit_code`/`returncode`, `stdout`, `stderr` und `command` aus der Fehlermeldung (`AdapterError` bzw. `ExecutionError`).
3. **`[HINWEIS]` Q3 — `pip`-Reinstall-Meldung in `scripts/check_wheel.py`:** Die Meldung `"qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel."` (`CI-Data-3` Zeilen 81 und 118) entsteht durch die gestufte Extra-Installation in [`scripts/check_wheel.py:89,99,101`](../../../scripts/check_wheel.py#L89-L101) (erst Core-Wheel, dann `wheel[linters]`, dann `wheel[benchmarks]`). Das Verhalten ist **harmlos und beabsichtigt**; `pip` überspringt lediglich die erneute Installation von `qb-cubie==0.1.3` und löst nur die Extra-Abhängigkeiten auf. Kein Fix nötig.
4. **Übergabe im TGD-Baukasten:** Es bestehen keine offenen Architekturentscheidungen, die ein separates `NODE_HYPOTHESIS` erfordern. Der Zyklus kann direkt in **`NODE_PHASE_RED`** übergehen.

---

## 2. Detailanalyse nach Untersuchungsfragen (Q1–Q3)

### Q1: Fehlende `pytest.xml` auf `windows-2022` (`Ist`, `Hypothese`, `Evidenzlücke`)

#### Beobachteter `Ist`-Zustand
- **Fehlerstelle:** In `CI-Data-3_Wheel_windows-2022_Python_3.13.md` (Zeilen 128, 183, 196) schlägt ausschließlich der 4. Test in [`tests/wheel/ollama_agents_installed.py:238-267`](../../../tests/wheel/ollama_agents_installed.py#L238-L267) (`test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence`) fehl. `reviewer-calibration` besteht, beide `developer-calibration`-Läufe (Repetition 1 & 2) enden mit:
  - `status='infrastructure_error'`, `error=None`, `process_reason=None`, `benchmark='developer_agent'`
  - `reason="Missing or invalid pytest JUnit report: [Errno 2] No such file or directory: 'C:\\\\Users\\\\RUNNER~1\\\\AppData\\\\Local\\\\Temp\\\\cubie-developer-tests-...\\\\pytest.xml'"`
- **Exakter Auslöser:** Der Temp-Pfad `cubie-developer-tests-` belegt eindeutig [`experiments/ollama-agents/ollama_agents/developer/tools.py:15-44`](../../../experiments/ollama-agents/ollama_agents/developer/tools.py#L13-L44) (nicht `cubie_benchmarks/execution/_pytest.py:29`, das `record.with_suffix(".xml")` nutzt).
- **Kommandokonstruktion in `developer/tools.py:26-37`:**
  - `config, junit = root / 'pytest.ini', archive / 'pytest.xml'` (Zeile 28), wobei `archive = Path(temporary)` aus `tempfile.TemporaryDirectory(prefix='cubie-developer-tests-')` stammt (Zeilen 15, 23).
  - `environment`: Kopie von `os.environ` ohne `PYTHONPATH`, `PYTHONHOME`, `PYTEST_ADDOPTS`, `PYTEST_PLUGINS`, ergänzt um `PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'`, `PYTHONDONTWRITEBYTECODE='1'` (Zeilen 30-32).
  - `command`: `[sys.executable, '-I', '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--import-mode=importlib', '--confcutdir=' + str(root), '-c', str(config), '--junitxml=' + str(junit), str(root / 'tests')]` (Zeilen 33-35).
  - Ausführung via `_process(command, root, environment, timeout, out, err)` in [`experiments/ollama-agents/ollama_agents/reviewer/tools.py:60-75`](../../../experiments/ollama-agents/ollama_agents/reviewer/tools.py#L60-L75): `subprocess.Popen` ohne Shell (`shell=False`), `cwd=root`, `creationflags=CREATE_NEW_PROCESS_GROUP` auf Windows. `_process` kehrte regulär zurück (kein `OSError`, kein `agent_timeout`).
- **Falsifizierte Ursachen (durch `test_both_installed_smoke_sets` im selben CI-Lauf widerlegt):**
  - **Leerzeichen im Study-Pfad (`root = tmp_path / 'calibrated study'`):** `developer/tools.py` arbeitet in `TemporaryDirectory(prefix='cubie-developer-tests-')` unabhängig von `calibrated study`. Zudem bestand `test_both_installed_smoke_sets` (`tests/wheel/ollama_agents_installed.py:141-180`) auf `windows-2022` mit `moved = tmp_path / 'relocated example'` (ebenfalls Leerzeichen) und rief dabei erfolgreich `developer/tools.py` auf (`assert outcomes == {'assertion_failure', 'passed'}`, Zeile 166).
  - **8.3-Temp-Pfad (`RUNNER~1`) & `check_wheel.py`-Umgebung:** Beide Tests laufen im selben `check_wheel.py`-Prozess mit identischem `TEMP`/`TMP` (`C:\Users\RUNNER~1\AppData\Local\Temp`) und identischer `build_wheel_environment`-Konfiguration (`scripts/check_wheel.py:23-57`).
  - **Bare `pytest`-Aufruf:** `tools.py:33` verwendet `[sys.executable, '-I', '-B', '-m', 'pytest', ...]`, kein bloßes `pytest`-Executable.
- **Einziger beobachteter Pipeline-Unterschied zwischen Test 2 (grün) und Test 4 (rot):**
  - Test 2 startet `cli('run', '--suite', root / 'sets/developer.toml')` via `cubie-bench.exe`; `agents/developer.toml` enthält `command = [sys.executable, '-I', 'process.py', ...]` ([`scaffolding/ollama.py:123`](../../../experiments/benchmarks/cubie_benchmarks/scaffolding/ollama.py#L123)).
  - Test 4 ruft in-process `measure_smoke()` -> `freeze_suite()` -> `archive_adapters()` ([`cubie_benchmarks/measurement/_adapters.py:24-27`](../../../experiments/benchmarks/cubie_benchmarks/measurement/_adapters.py#L24-L27)) auf. Zeile 26 schreibt `command[0]` explizit um: `Path(sys.executable).name if index == 0 and argument == sys.executable ...` → `'python.exe'`.
  - `JsonlProcess` ([`_transport.py:24`](../../../experiments/benchmarks/cubie_benchmarks/adapters/_transport.py#L24)) startet anschließend `['python.exe', '-I', 'process.py', ...]` mit `env=_environment()` ([`execution/_process.py:71-85`](../../../experiments/benchmarks/cubie_benchmarks/execution/_process.py#L71-L85)), wobei `PATH` mit `str(Path(sys.executable).parent)` (`venv\Scripts`) beginnt.

#### `Hypothese` & `Evidenzlücke`
- **Hypothese:** Auf Windows (`venv` ohne Symlinks, `venvlauncher.exe`-Kopie unter `venv\Scripts\python.exe`) könnte der Aufruf von `'python.exe'` (ohne Verzeichnispfad) mit `-I` unter `env=_environment()` dazu führen, dass `sys.executable` im Kindprozess `process.py` auf das Basis-Python statt auf `venv\Scripts\python.exe` zeigt (in dem `pytest` fehlt) oder `python -I -B -m pytest` aus einem anderen Grund mit Exit-Code != 0 abbricht, ohne `pytest.xml` zu schreiben.
- **Evidenzlücke (Ehrlichkeits-Schranke):** Da `developer/tools.py:44` `exit_code`, `stdout` und `stderr` verschluckt hat und `CreateProcess` / `venvlauncher.exe` auf `windows-2022` unter Linux nicht reproduzierbar sind, ist diese Hypothese auf Linux **nicht deterministisch beweis- oder falsifizierbar**. Gemäß `RUN-4.md` darf kein spekulativer Umbau an `_adapters.py` oder `tools.py` vorgenommen werden.

---

### Q2: Verschluckte Subprozess-Diagnostik & Design zur Sichtbarmachung

| Datei & Stelle | Aktuelles Verhalten (`Ist`) | Verschluckte Felder | Design-Vorschlag (`Soll`) |
| :--- | :--- | :--- | :--- |
| [`experiments/ollama-agents/ollama_agents/developer/tools.py:38-44`](../../../experiments/ollama-agents/ollama_agents/developer/tools.py#L38-L44) | `except (OSError, ET.ParseError, KeyError) as error:` wirft `AdapterError('infrastructure_error', f'Missing or invalid pytest JUnit report: {error}')` | `result['exit_code']`, `result['stdout']`, `result['stderr']`, `command` | Kleinen Formatter `_diagnostic(command, result)` ergänzen: hängt `exit_code`, `command` sowie gekürzte Enden von `stderr` und `stdout` (z. B. jeweils letzte 1000 Zeichen, gestrippt) an den `AdapterError`-Reason an. Propagiert automatisch über `DeveloperAdapter.develop()` (`adapter.py:40`) in `reason` und `tool_result['validation_error']` (`adapter.py:106`). |
| [`experiments/benchmarks/cubie_benchmarks/execution/_pytest.py:19,68-75`](../../../experiments/benchmarks/cubie_benchmarks/execution/_pytest.py#L68-L75) | `_cases(junit)` erhält nur `path`; `except (OSError, ET.ParseError, KeyError) as error:` wirft `ExecutionError("infrastructure_error", f"Missing or invalid pytest JUnit report: {error}")` | `result["returncode"]`, `result["stdout"]`, `result["stderr"]`, `result["command"]` in der `ExecutionError`-Meldung (obwohl `invoke()` die Daten in `record` auf Platte schreibt) | `_cases(junit, result)` symmetrisch zu `_container_report()` (`_pytest.py:64`) erweitern: `returncode`, `command` und gekürzte `stderr`/`stdout`-Auszüge in die `ExecutionError`-Meldung aufnehmen. |

Beispielstruktur der Diagnosemeldung (nicht-ausführbares Text-Format):

```text
Missing or invalid pytest JUnit report: <error> (exit_code=<N>, command=<cmd>, stderr=<tail>, stdout=<tail>)
```

---

### Q3: `pip`-Reinstall-Meldung in `scripts/check_wheel.py`

- **Fundstelle:** [`scripts/check_wheel.py:89-104`](../../../scripts/check_wheel.py#L89-L104):
  1. Zeile 89 installiert das Core-Wheel (`pip install ... <wheel>`).
  2. Zeile 99 installiert `f"{wheels[0]}[linters]"` → erzeugt `CI-Data-3` Zeile 81 (`qb-cubie is already installed with the same version as the provided wheel. Use --force-reinstall to force an installation of the wheel.`), installiert danach aber korrekt alle `[linters]`-Abhängigkeiten (`libcst`, `mypy`, `pylint` etc., Zeilen 82–104).
  3. Zeile 101 installiert `f"{wheels[0]}[benchmarks]"` → erzeugt `CI-Data-3` Zeile 118 (dieselbe Meldung); da `cubie_benchmarks` und `ollama_agents` bereits im Wheel gebündelt sind (`pyproject.toml:56-64`) und `pytest==9.2.0` bereits in Zeile 96 installiert wurde, sind alle Anforderungen bereits erfüllt.
- **Klassifikation:** **Harmloser Hinweis (`[HINWEIS]`)**, kein reales Risiko. Die gestufte Installation testet gezielt zuerst das isolierte Core-Profil (`smoke_installed.py` ohne `pytest`/Linter-Leaks), danach `[linters]` und `[benchmarks]`, jeweils gefolgt von `pip check` (Zeile 104). Ein `--force-reinstall` wäre unnötig. **Empfehlung:** `scripts/check_wheel.py` unverändert belassen.

---

## 3. Entscheidungsmatrix (`E1..En`) für den weiteren Zyklus

| ID | Thema | Optionen | Standard-Empfehlung (`[Empfehlung]`) | Scope-Prüfung (`RUN-4.md`) |
| :-: | :--- | :--- | :--- | :--- |
| **E1** | Q1 (Ursache fehlende `pytest.xml` auf `windows-2022`) | A) Spekulativ `_adapters.py` / `tools.py` umbauen<br/>B) Ehrlichkeits-Schranke einhalten, erst Diagnostik (E2/E3) ausrollen | **[Empfehlung] Option B:** Keine spekulativen Änderungen an `_adapters.py` oder der `pytest`-Kommando-Semantik ohne Windows-Diagnosebeleg. | Voll im Scope (`RUN-4.md` Ehrlichkeits-Schranke) |
| **E2** | Q2 (`developer/tools.py` Subprozess-Diagnostik) | A) Nur `exit_code` anhängen<br/>B) `exit_code`, `command` sowie gekürzte `stderr`/`stdout`-Auszüge bei JUnit-Fehler durchreichen | **[Empfehlung] Option B:** Vollständige, längenbegrenzte Subprozess-Diagnostik (`exit_code`, `command`, `stderr`, `stdout`) in `AdapterError('infrastructure_error', ...)` aufnehmen. | Erlaubt (`experiments/ollama-agents/`, `tests/`) |
| **E3** | Q2 (`cubie_benchmarks/execution/_pytest.py` Parität) | A) Unverändert lassen<br/>B) `_cases()` symmetrisch mit `returncode`, `command`, `stderr`, `stdout` härten | **[Empfehlung] Option B:** Symmetrische Diagnose-Absicherung in `_pytest.py::_cases()`, analog zu `_container_report()`. | Erlaubt (`experiments/benchmarks/`, `tests/`) |
| **E4** | Q3 (`scripts/check_wheel.py` pip-Log) | A) Flags ändern (`--force-reinstall` o. ä.)<br/>B) Unverändert belassen | **[Empfehlung] Option B:** Keine Änderung an `scripts/check_wheel.py`; Log-Meldung ist erwartetes `pip`-Verhalten bei inkrementellen Extras. | Erlaubt (`scripts/check_wheel.py` bleibt bei 0 Diff) |

---

## 4. Verifikationstabelle & Übergabe

| Prüfschritt | Ergebnis / Zustand |
| :--- | :--- |
| Pre-Flight `git status --short && git log -n 1 --oneline` | Sauberer Ausgangsstand auf `experimental` (`37854bd9`) |
| Schreibgrenze | Ausschließlich `docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md` erstellt (`0` Diff in `src/`, `tests/`, `experiments/`, `scripts/`, anderen `docs/`) |
| `docframe update` (2×), `docframe check`, `docensurance check` | Nach Erstellung ausgeführt (siehe Abschlussbericht) |

**Nächster Knoten:** Kein separates `NODE_HYPOTHESIS` erforderlich. Direkter Übergang zu **`NODE_PHASE_RED`** (deterministische Linux-Tests für die Diagnose-Durchreichung in `developer/tools.py` und `cubie_benchmarks/execution/_pytest.py` bei fehlender/ungültiger `pytest.xml`), anschließend `NODE_PHASE_GREEN` und `NODE_LIVING_DOCS` (`CI_PLATFORM_STATUS.md`).
