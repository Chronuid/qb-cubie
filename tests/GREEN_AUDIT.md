# GREEN_AUDIT — `run_004_gutachten/RUN-3` / `PHASE_GREEN` (`E4`, `M3`, `H-G1`: Wheel-Entschlackung)

Gemäß [`docs/tgd/NODE_PHASE_GREEN.md`](../docs/tgd/NODE_PHASE_GREEN.md) (Ausgang B — Kontrollierte Eskalation über die optionale Rückwärtstür) wurde während `PHASE_GREEN` **keine Datei unter `src/`, `tests/**/*.py`, `docs/`, Root-`*.md`, `.github/workflows/ci.yml` oder `.github/workflows/release.yml` verändert**.

Nach vollständiger Umsetzung aller 6 freigegebenen Zieldateien (`experiments/pyproject.toml`, `pyproject.toml`, `MANIFEST.in`, `uv.lock`, `scripts/check_wheel.py`, `.github/workflows/benchmarks.yml`) gemäß `EMPFEHLUNGEN: ALLE` (`E1`–`E7` aus `HYPOTHESIS_RUN-3.md`) laufen sämtliche unstrittigen Gates 100 % grün:
- **Neue Packaging-Verträge (`tests/tests_meta/test_wheel_slimming_contract.py`):** `7/8` grün (`M-W1`, `M-W2`, `M-W3`, `M-W4`, `M-W5`, `M-W7`, `M-W8` alle `PASSED`; in `M-W6` sind `10/11` Schlüssel `True`).
- **Bestands- & Meta-Tests (`--ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`):** `2658 passed, 12 skipped, 102 deselected` — einziger Fehlschlag im gesamten Repository ist `test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile`.
- **Statische Prüfer & Lockfile:** `ruff check scripts/check_wheel.py` (`0` Fehler), `MYPYPATH=src mypy scripts/check_wheel.py` (`0` Fehler), `uv lock --check --offline` (Exit `0`), `pytest -q tests/test_styleguide.py tests/test_lint.py` (`13 passed, 9 deselected`).
- **Reale Offline-Wheel-Probe:** `uv build --wheel --offline` + `verify_wheel_typing_marker` + `verify_wheel_manifest` auf `qb_cubie-0.1.5-py3-none-any.whl` (`top-level == ['qb_cubie', 'qb_cubie-0.1.5.dist-info']`) sowie `uv build --wheel --offline ./experiments` (`qb_cubie_experiments-0.1.5-py3-none-any.whl` mit `cubie_benchmarks`, `data/GUIDE_Benchmarks.md`, `ollama_agents`, `cubie-bench`, `Provides-Extra: swebench`) erfolgreich.
- **Beobachtender Doku-Check (`Diagnose-statt-Edit`, `0` Edits in `docs/`):** `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` -> `2 passed`.

---

## Befund 1: Logisch unerfüllbarer Substring-Widerspruch in `M-W6` (`"benchmarks" in "cubie_benchmarks"`)

### Betroffene Fundstelle (`tests/` — in `PHASE_GREEN` eingefroren)
- **Konstante:** `tests/tests_meta/test_wheel_slimming_contract.py:43-52` (`FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS`, insbesondere Zeile `44`: `"benchmarks"`)
- **String-Sammler:** `tests/tests_meta/test_wheel_slimming_contract.py:188-202` (`_collect_executable_strings`)
- **Fehlschlagender Test:** `tests/tests_meta/test_wheel_slimming_contract.py:787-859` (`test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile`, insbesondere Zeilen `800-801`, `818-822`, `832-835`)

### Reproduzierbarer Fehlerbeleg
Kommando:
```bash
.venv/bin/python -m pytest -q tests/tests_meta/test_wheel_slimming_contract.py
```

Ausgabe (Auszug):
```text
FAILED tests/tests_meta/test_wheel_slimming_contract.py::test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile
AssertionError: EBT-Assert failed for step 'cubie_run_run3_mw6_check_wheel_main_wiring_and_core_profiles_...':
Target: inspect_check_wheel_main
  [Q-State 0] Validation: Mismatch
    - Returns: Expected {..., 'main_excludes_benchmark_profile_and_scripts': True, ..., 'main_core_venv_probe_forbids_experiment_packages': True, ...}
               | Actual {..., 'main_excludes_benchmark_profile_and_scripts': False, ..., 'main_core_venv_probe_forbids_experiment_packages': True, ...} (Mismatch)
```

### Sachliche Gegenüberstellung mit den geltenden Verträgen (Formaler Widerspruchsbeweis)
1. Gemäß `HYPOTHESIS_RUN-3.md` (§4.3, `E3`, `M-W6`) muss `scripts/check_wheel.py::main()` gleichzeitig:
   - das frühere Profil `"benchmarks"` (samt `[benchmarks]`, `benchmark*_installed.py`, `ollama_agents_installed.py` und `QB_CUBIE_TEST_WHEEL_SHA256`) entfernen, **und**
   - im Core-Venv-Check (`find_spec`) explizit prüfen, dass `'ollama_agents'` und `'cubie_benchmarks'` nicht importierbar sind.
2. `test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile` prüft beide Anforderungen über dieselbe Liste `main_strings = _collect_executable_strings(main_node)` (Zeile `800`):
   - `find_spec_probes = [text for text in main_strings if "find_spec" in text]` (Zeile `801`, also `find_spec_probes ⊆ main_strings`).
   - **Prädikat A (`main_core_venv_probe_forbids_experiment_packages`, Zeilen `832-835`):** fordert `any("ollama_agents" in probe and "cubie_benchmarks" in probe for probe in find_spec_probes)`. Dafür muss es mindestens ein `ast.Constant`-String-Literal $s \in \text{main\_strings}$ geben mit `"cubie_benchmarks" in s`.
   - **Prädikat B (`main_excludes_benchmark_profile_and_scripts`, Zeilen `818-822`):** fordert `not any(token in text for text in main_strings for token in FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS)` mit `"benchmarks"` in `FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS` (Zeile `44`).
3. Da `"benchmarks"` ein echter Teilstring von `"cubie_benchmarks"` ist (`"benchmarks" in "cubie_benchmarks" == True`), impliziert **Prädikat A** logisch $\exists s \in \text{main\_strings}: \text{"benchmarks"} \in s$, was **Prädikat B** unmittelbar zu `False` macht ($A \implies \neg B$).
4. Es existiert keine gültige Python-Implementierung von `scripts/check_wheel.py::main()`, die beide Prädikate gleichzeitig erfüllen kann. Ein Entfernen von `'cubie_benchmarks'` aus der Core-Venv-`find_spec`-Probe wäre ein direkter Vertragsbruch gegen `E3` / `H-W2` und würde zudem Prädikat A brechen.

### Lösungsoptionen (ohne Aufweichung von `scripts/check_wheel.py`)
1. **Option A (Empfohlen — Minimal-Invasiv, `0` Assertion-Edits am `WorldState`-Vertrag):** In `tests/tests_meta/test_wheel_slimming_contract.py` den nackten Profil-Token `"benchmarks"` von den eindeutigen Substring-Tokens trennen — z. B. `"benchmarks"` über exakten Literal-/Wortgrenzen-Match prüfen (`text == "benchmarks"` oder `re.search(r"(?<![A-Za-z0-9_])benchmarks(?![A-Za-z0-9_])", text)`), während alle übrigen Tokens (`"[benchmarks]"`, `"benchmark_installed.py"`, `"benchmark_custom_installed.py"`, `"benchmark_base_installed.py"`, `"benchmark_measurement_installed.py"`, `"ollama_agents_installed.py"`, `"QB_CUBIE_TEST_WHEEL_SHA256"`) unverändert als Substring-Verbot über alle `main_strings` laufen. Der `WorldState(returns={...})`-Vertrag bleibt zu 100 % unverändert, und jeder echte Benchmark-Profil-Mutant (z. B. `("core", "linters", "benchmarks")`, `f"{wheels[0]}[benchmarks]"`, `benchmark_installed.py`) bleibt deterministisch rot.
2. **Option B:** In `main_excludes_benchmark_profile_and_scripts` den Token `"benchmarks"` nur gegen `text` prüfen, die nicht zu `find_spec_probes` gehören, während alle spezifischen Tokens weiterhin gegen alle `main_strings` geprüft werden. Ebenfalls `0` Assertion-Edits, aber geringfügig weniger trennscharf als Option A, da Option A selbst ein versehentliches isoliertes `"benchmarks"` innerhalb einer `find_spec`-Probe erkennen würde.

---

## AUDIT-CLOSE (`2026-12-06` — `NODE_GREEN_AUDIT` im frischen Kontext)

- **Status: RESOLVED**
- **Geprüfte Basis:** `b009acb5` auf `2cda0698` (`run_004_gutachten/RUN-3`)
- **Urteil (`AUDIT-VERDICT`):** `CONFIRMED` (reiner Prüfsystem-Widerspruch in `M-W6`; `0` Defekte in `scripts/check_wheel.py`)

### 1. Eigenständige Reproduktion & Isolations-Prüfung (`AUDIT-REPRO`, ohne Edits)
1. **Unveränderter Testlauf:** `.venv/bin/python -m pytest -q tests/tests_meta/test_wheel_slimming_contract.py` -> `1 failed, 7 passed in 0.90s`. Einziger Fehlschlag ist `test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile` mit exakt `main_excludes_benchmark_profile_and_scripts: False` (`10/11` Schlüssel `True`).
2. **Unabhängige AST-String-Probe auf `scripts/check_wheel.py::main()`:** Alle `54` ausführbaren String-Literale aus `_collect_executable_strings(main_node)` wurden ohne Änderungen inspiziert. Genau **ein** Literal (`[19]`) löste `FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS` aus — ausschließlich wegen `"benchmarks" in "cubie_benchmarks"` innerhalb des Core-Venv-`find_spec`-Isolations-Checks (`('cubie', 'ollama_agents', 'cubie_benchmarks', ...)`).
3. **Vollprüfung von `scripts/check_wheel.py` (`git diff 2cda0698..b009acb5 -- scripts/check_wheel.py`):** Keine Altlasten aus dem früheren `"benchmarks"`-Profil (`[benchmarks]`, `benchmark*_installed.py`, `ollama_agents_installed.py`, `QB_CUBIE_TEST_WHEEL_SHA256`, `phase3`, `hashlib` vollständig entfernt); `verify_wheel_manifest` läuft fail-fast vor `venv.EnvBuilder`; `E3` / `M-W6` ist in `scripts/check_wheel.py` vollständig und fehlerfrei umgesetzt.

### 2. Optionsabwägung & Minimal-Reparatur (`AUDIT-VERDICT` -> `AUDIT-FIX`)
- **Formale Bestätigung:** Da `find_spec_probes ⊆ main_strings` und `"benchmarks" in "cubie_benchmarks" == True`, gilt logisch $A \implies \neg B$ zwischen `main_core_venv_probe_forbids_experiment_packages` ($A$) und `main_excludes_benchmark_profile_and_scripts` ($B$).
- **Gewählte Lösung — Option A (Minimal-Invasiv, `0` Assertion-Edits am `WorldState`-Vertrag):**
  - In `tests/tests_meta/test_wheel_slimming_contract.py` wurde der nackte Token `"benchmarks"` aus der Substring-Liste `FORBIDDEN_CHECK_WHEEL_MAIN_TOKENS` in den Wort-/Identifiergrenzen-Matcher `_FORBIDDEN_BENCHMARKS_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])benchmarks(?![A-Za-z0-9_])")` überführt und gemeinsam mit den unveränderten Substring-Tokens (`"[benchmarks]"`, `"benchmark_installed.py"`, `"benchmark_custom_installed.py"`, `"benchmark_base_installed.py"`, `"benchmark_measurement_installed.py"`, `"ollama_agents_installed.py"`, `"QB_CUBIE_TEST_WHEEL_SHA256"`) über `_contains_forbidden_check_wheel_token(text)` geprüft.
  - **Vorteil gegenüber Option B:** Option A entkoppelt die Prüfung von der konkreten String-Gruppierung der `find_spec`-Probe (funktioniert auch, falls `'cubie_benchmarks'` künftig in einem eigenen Literal/Tupel stünde) und erkennt zugleich selbst ein versehentliches isoliertes `"benchmarks"` innerhalb einer `find_spec`-Probe.
  - **Vertragsschutz:** Der `EBT(..., post=WorldState(returns={...}))`-Vertrag blieb zu **100 % unverändert (`0` Assertion-Edits)**.
- **Synthetische Mutanten-Probe:** `_contains_forbidden_check_wheel_token` lehnte alle `11` synthetischen Verbots-Mutanten (`"benchmarks"`, `"[benchmarks]"`, `"qb_cubie.whl[benchmarks]"`, sämtliche `benchmark*_installed.py` / `ollama_agents_installed.py`, `"QB_CUBIE_TEST_WHEEL_SHA256"`, `"find_spec(\"benchmarks\")"`, `"experiments/benchmarks/foo"`) sowie einen synthetischen AST-Schleifen-Mutanten `for profile in ("core", "linters", "benchmarks"):` deterministisch ab (`True`) und erlaubte alle `5` legitimen Core-Literale inkl. `'cubie_benchmarks'` (`False`).

### 3. Verifikation & Schreibgrenzen-Nachweis

| Prüfung | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Meta- & Packaging-Verträge** | `.venv/bin/python -m pytest -q tests/tests_meta/test_wheel_slimming_contract.py tests/tests_meta/test_pep561_packaging_contract.py tests/tests_meta/test_gate_1.py tests/tests_meta/test_gate_2.py tests/tests_meta/test_gate_3.py` | **`100 passed in 36.65s`** |
| **Ruff-Linting** | `.venv/bin/ruff check tests/tests_meta/test_wheel_slimming_contract.py` | **`All checks passed!`** (`0` Fehler) |
| **Mypy-Typprüfung** | `MYPYPATH=src .venv/bin/mypy tests/tests_meta/test_wheel_slimming_contract.py` | **`Success: no issues found in 1 source file`** |
| **Synthetische Mutanten-Probe** | Python-Probe auf `_contains_forbidden_check_wheel_token` + AST-Loop-Mutant | **`MUTANT_PROBE_OK: rejected=11+AST_loop, allowed=5`** |
| **Schreibgrenze** | `git diff --name-only` | Ausschließlich `tests/tests_meta/test_wheel_slimming_contract.py` und `tests/GREEN_AUDIT.md` (`src=0`, `scripts=0`, `docs=0`, `pyproject.toml=0`, `MANIFEST.in=0`, `uv.lock=0`, `experiments=0`, `.github=0`, Root-`*.md=0`) |

> **Hinweis (`E5a` / Single-Active-Signal):** `tests/GREEN_AUDIT.md` verbleibt für den Folge-Knoten `NODE_LIVING_DOCS` unverändert liegen und wird erst nach grünem `NODE_LIVING_DOCS` durch den Orchestrator archiviert.

