<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese & Entwurf: `RUN-3` — Wheel-Entschlackung (`E4`, `M3`, `H-G1`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~05:30 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/misc/runs/run_004_gutachten/RUN-3.md`, `docs/misc/runs/RUN-004.md`, `GUTACHTEN.md`, `pyproject.toml`, `MANIFEST.in`, `uv.lock`, `scripts/check_wheel.py`, `scripts/classify_ci_changes.py`, `.github/workflows/{ci,release,benchmarks}.yml`, `tests/tests_meta/{test_pep561_packaging_contract,test_frozen_adapter_interpreter,test_pytest_report_diagnostics,test_wheel_diagnostics}.py`, `tests/test_doc_ensurance.py`, `tests/wheel/{smoke_installed,benchmark*_installed,ollama_agents_installed}.py`, `experiments/`-Bestand, `README.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `3d8d842e`)
- **Git-Log:** `3d8d842e` ("docs(packaging): close BUG-012 and document PEP-561 wheel smoke checks")

---

```text
Knoten:   NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Run:      run_004_gutachten/RUN-3 (E4, M3, H-G1: Wheel-Entschlackung)
Scope:    Ausschließlich docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-3.md (0 Diff in src/, tests/, pyproject.toml, scripts/, experiments/, .github/, produktive docs/).
HEAD:     3d8d842e5a0976546b0dc41fa0af40f0a84bec8b ("docs(packaging): close BUG-012 and document PEP-561 wheel smoke checks")
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **Auslagerung ohne Dateiverschiebung (`[FAKT]` / Empfehlung `Option B`):** `../../../../../../experiments/benchmarks/cubie_benchmarks` und `experiments/ollama-agents/ollama_agents/` liegen bereits im Repository unter `experiments/` und sind gegenseitig gekoppelt (`cubie_benchmarks.scaffolding.ollama` $\leftrightarrow$ `ollama_agents.pilot.*`). Ein einzelnes lokales Paket **`experiments/pyproject.toml`** (Distribution `qb-cubie-experiments`, `cubie-bench`-CLI, `data/**/*`, `swebench`-Extra) löst sie ohne `git mv` und ohne Bruch bestehender Pfadreferenzen sauber aus dem Haupt-`pyproject.toml` heraus.
2. **Vollständige Bereinigung des Core-Distributions-Vertrags (`[FAKT]`):** Haupt-`../../../../../../pyproject.toml` liefert künftig ausschließlich `qb_cubie` (`src/`, `py.typed`, CLI `qb-cubie`, Extra `linters`); `benchmarks`, `swebench`, `cubie-bench`, `ollama_agents` und `cubie_benchmarks` entfallen vollständig aus `pyproject.toml`, `MANIFEST.in` und `uv.lock` (aktualisierbar offline via `uv lock --offline`). Sogar das eigene Studien-Dockerfile `experiments/testguided-study/Dockerfile.cubie:8` musste bislang `cubie_benchmarks`, `ollama_agents` und `cubie-bench` nach der Installation manuell aus `site-packages` löschen.
3. **Schärfung von `../../../../../../scripts/check_wheel.py` (`[FAKT]`):** Eine neue stdlib-only Funktion `verify_wheel_manifest(wheel_path)` wird fail-fast **vor** `venv.EnvBuilder` verdrahtet und prüft das Wheel-ZIP strikt auf Top-Level-Pakete `== {"qb_cubie"}`, genau ein `*.dist-info`, `console_scripts == {"qb-cubie"}` (kein `cubie-bench`), Abwesenheit von `Provides-Extra: benchmarks`/`swebench` in `METADATA` sowie `top_level.txt == {"qb_cubie"}`. Gleichzeitig entfallen das `benchmarks`-Profil und der `../../../../../../experiments`-Fixture-Copy in `check_wheel.py::main()`, während die Core-Venv-Probe explizit `ollama_agents` und `cubie_benchmarks` als abwesend prüft.
4. **Kritische Schicht-Übergangs- & CI-Funde für `PHASE_RED` (`[BLOCKER]` vorab entschärft):** Die Inventur deckte **vier** potenzielle `GREEN_AUDIT`- bzw. CI-Fallen auf, die gezielt in `PHASE_RED` (und `../../../../../../.github/workflows/benchmarks.yml` in `PHASE_GREEN`) abgefangen werden:
   - `tests/tests_meta/test_pep561_packaging_contract.py:211,216,309` prüft übergangsweise noch `"preserves_cubie_benchmarks_data": True` in `../../../../../../pyproject.toml`.
   - `tests/tests_meta/test_frozen_adapter_interpreter.py:14–18` und `tests/tests_meta/test_pytest_report_diagnostics.py:8–11` importieren `ollama_agents` und `cubie_benchmarks` ohne `sys.path`-Bootstrap — nach `uv sync --locked --group dev` würden sie in CI mit `ModuleNotFoundError` bei der Collection abstürzen!
   - `.github/workflows/benchmarks.yml:85,109` ruft `uv run --no-sync cubie-bench` direkt nach `uv sync` auf und benötigt einen expliziten Schritt `uv pip install --python .venv/bin/python --no-deps -e ./experiments`.
   - `git mv` der 5 Legacy-Dateien `tests/wheel/{benchmark*_installed,ollama_agents_installed}.py` nach `../../../../../../experiments` würde die TGD-Schreibgrenzen sowohl in `PHASE_RED` als auch in `PHASE_GREEN` verletzen und `tests/tests_meta/test_wheel_diagnostics.py:9` brechen — sie verbleiben daher unberührt im Checkout, werden aber aus `MANIFEST.in` und `scripts/check_wheel.py` entfernt.

---

## 1. Decision Record (`E10` / `H-D3`)

- **Warum `../../../../../../experiments/pyproject.toml` statt zweier Pakete oder `git mv`?** `cubie_benchmarks` (`scaffolding/ollama.py:34–36,77,92`) und `ollama_agents` (`pilot/{freeze,live,observations,validation}.py`) importieren einander gegenseitig. Zwei getrennte Distributionen erzeugten eine zirkuläre Abhängigkeit; ein `git mv` würde `../../../../../../experiments/tests/conftest.py`, `test_ci_platform_stage1.py`, `test_ci_platform_stage3.py` und Doku-Links unnötig aufreißen. `experiments/pyproject.toml` bündelt beide bestehenden Ordner verlustfrei in einer lokalen Distribution `qb-cubie-experiments`.
- **Warum `swebench` zusammen mit `benchmarks` aus Root-`../../../../../../pyproject.toml` auslagern?** `../../../../../../src/qb_cubie` enthält `0` Referenzen auf `swebench` oder `pyarrow`; beide Extras gehören laut `GUIDE_Benchmarks.md:7–8` exklusiv zum experimentellen Benchmark-Bereich und gehören in `experiments/pyproject.toml`.
- **Warum die Übergangs-Tests in `PHASE_RED` statt erst in `GREEN_AUDIT` anpassen?** Die Schicht-Übergangs-Analyse zeigt deterministisch, dass `test_pep561_packaging_contract.py` (`preserves_cubie_benchmarks_data`) und die beiden Meta-Tests (`test_frozen_adapter_interpreter.py`, `test_pytest_report_diagnostics.py`) sonst in `PHASE_GREEN` bzw. nach `uv sync` brechen würden. Durch gezielte Bereinigung in `PHASE_RED` bleibt `PHASE_GREEN` strikt bei `0` Diff in `tests/**/*.py`.
- **Warum `tests/wheel/{benchmark*_installed,ollama_agents_installed}.py` nicht verschieben/löschen?** Vermeidet TGD-Schreibgrenzenkonflikte (`../../../../../../tests` vs. `experiments/`), erhält `tests/tests_meta/test_wheel_diagnostics.py` grün und wahrt die `RUN-3`-Out-of-Scope-Schranke („keine Löschung der Benchmark-Logik“), während `MANIFEST.in` und `scripts/check_wheel.py` diese Dateien vollständig aus sdist, Wheel und Core-Wheel-Check ausschließen.

---

## 2. Vollständige Repository-Inventur (`[FAKT]`)

Alle Fundstellen von `ollama_agents`, `cubie_benchmarks`, `cubie-bench`, `[benchmarks]` und `[swebench]` wurden über `git grep` und Direktlektüre vermessen:

### 2.1 Verpackung, Lockfile, Build & CI-Workflows

| Datei / Pfad | Zeilen (`[FAKT]`) | Aktueller Inhalt / Befund | Behandlung in `RUN-3` (Phase) |
| :--- | :--- | :--- | :--- |
| [`../../../../../../pyproject.toml`](../../../../../../pyproject.toml) | `31–32`, `36`, `58–59`, `64–65`, `69` | Deklariert Extras `benchmarks` (`pytest`) & `swebench` (`pyarrow`), Script `cubie-bench`, `packages.find` auf `experiments/{ollama-agents,benchmarks}`, `package-dir` & `package-data` für `cubie_benchmarks` (`data/**/*`). | **`PHASE_GREEN`:** Vollständig auf Core (`qb_cubie`, `src`, `py.typed`, `qb-cubie`, `linters`) reduzieren. |
| [`MANIFEST.in`](../../../../../../MANIFEST.in) | `4–9` | Bündelt `tests/wheel/{benchmark*_installed,ollama_agents_installed}.py` und `../../../../../../experiments/tests/benchmarks/fixtures/phase3` in die Core-sdist. | **`PHASE_GREEN`:** Zeilen `4–9` entfernen; nur `../../../../../../scripts/check_wheel.py`, `tests/wheel/smoke_installed.py`, `tests/wheel/tk_contract.py` behalten. |
| [`../../../../../../uv.lock`](../../../../../../uv.lock) | `qb-cubie`-Block & `pyarrow` | Lockt `provides-extras = ["linters", "benchmarks", "swebench"]` und `pyarrow` unter `qb-cubie`. `uv lock --check --offline` bestätigt Offline-Lauffähigkeit (`0.91ms`). | **`PHASE_GREEN`:** Mit `uv lock --offline` aktualisieren und mit `uv lock --check --offline` verifizieren (sonst bricht `uv sync --locked` in `ci.yml`!). |
| [`../../../../../../scripts/check_wheel.py`](../../../../../../scripts/check_wheel.py) | `5`, `10`, `295`, `307–308`, `320–347` | Kopiert komplettes `../../../../../../tests/wheel` + `experiments/tests/benchmarks/fixtures/phase3`, testet `profile == "benchmarks"` mit `wheels[0][benchmarks]` und 5 Benchmark-/Ollama-Suiten; prüft **kein** Wheel-Top-Level-Manifest. | **`PHASE_GREEN`:** Neue `verify_wheel_manifest(wheel_path)` vor `EnvBuilder`; Profile auf `("core", "linters")` reduzieren; `ollama_agents`/`cubie_benchmarks` in Core-`find_spec`-Prüfung aufnehmen; nur `smoke_installed.py` & `tk_contract.py` kopieren. |
| [`../../../../../../.github/workflows/ci.yml`](../../../../../../.github/workflows/ci.yml) | `59`, `82–84`, `107–113` | `uv sync --locked --group dev`, `uv build`, `python scripts/check_wheel.py dist`, `pytest`. Keine direkte `benchmarks`/`cubie-bench`-Referenz. | **Unverändert** (bleibt durch `../../../../../../uv.lock`-Update & Test-Bootstrap in `PHASE_RED` voll lauffähig). |
| [`../../../../../../.github/workflows/release.yml`](../../../../../../.github/workflows/release.yml) | `19–25`, `101–104` | Ruft `ci.yml` (`workflow_call`) und `scripts/check_wheel.py dist`. Keine Benchmark-Referenz. | **Unverändert** (erbt automatisch das gehärtete Wheel-Manifest-Gate). |
| [`../../../../../../.github/workflows/benchmarks.yml`](../../../../../../.github/workflows/benchmarks.yml) | `85`, `106`, `109` | Führt `uv sync --locked --group dev` aus, installiert optional gefrorenes `qb_cubie-*.whl` und startet danach `uv run --no-sync cubie-bench run-frozen ...`. | **`PHASE_GREEN`:** Nach Installation des optionalen gefrorenen Wheels expliziten Schritt `uv pip install --python .venv/bin/python --no-deps -e ./experiments` ergänzen. |

### 2.2 Test-Suite (`../../../../../../tests` — Schicht-Übergangs-Check!)

| Datei / Pfad | Zeilen (`[FAKT]`) | Aktueller Zustand & Risiko | Behandlung in `RUN-3` (Phase) |
| :--- | :--- | :--- | :--- |
| [`../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`](../../../../../../tests/tests_meta/test_pep561_packaging_contract.py) | `211`, `216`, `309` | `[BLOCKER]` Übergangs-Assertion aus `RUN-2`: `"preserves_cubie_benchmarks_data": isinstance(bench_data, list) and "data/**/*" in bench_data`. Schlägt in `PHASE_GREEN` deterministisch fehl! | **`PHASE_RED`:** Übergangs-Key `"preserves_cubie_benchmarks_data"` sauber entfernen (SRP: `M-P2` prüft `BUG-012` `qb_cubie`/`py.typed`, neuer `test_wheel_slimming_contract.py` prüft `E4`/`M3`). |
| [`../../../../../../tests/tests_meta/test_frozen_adapter_interpreter.py`](../../../../../../tests/tests_meta/test_frozen_adapter_interpreter.py) | `14–18`, `25–26` | `[BLOCKER]` Top-Level-Imports von `ollama_agents` und `cubie_benchmarks` ohne `sys.path`-Bootstrap. Bricht nach `uv sync` im bereinigten `.venv` bei Collection mit `ModuleNotFoundError`! | **`PHASE_RED`:** Expliziten `../../../../../../experiments/benchmarks`- & `experiments/ollama-agents`-Pfad-Bootstrap (analog `test_ci_platform_stage1.py` / `stage3.py`, ruff- & mypy-sauber ohne `E402` und ohne unnötige `# type: ignore`) einführen. |
| [`../../../../../../tests/tests_meta/test_pytest_report_diagnostics.py`](../../../../../../tests/tests_meta/test_pytest_report_diagnostics.py) | `8–11` | `[BLOCKER]` Identisches Top-Level-Import-Problem für `cubie_benchmarks` und `ollama_agents` ohne `sys.path`-Bootstrap. | **`PHASE_RED`:** Identischen expliziten `../../../../../../experiments`-Bootstrap einführen. |
| [`../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py`](../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py) | `451`, `499` | Nutzt bereits `monkeypatch.syspath_prepend(str(PROJECT_ROOT / "experiments" / ...))`. | **Unverändert** (bleibt grün, da `../../../../../../experiments`-Verzeichnisse nicht verschoben werden). |
| [`../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage3.py`](../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage3.py) | `20–21`, `161–163` | Nutzt bereits `sys.path.insert(0, str(BENCHMARKS_SRC))` und `BENCHMARKS_DATA`. | **Unverändert** (bleibt grün). |
| [`../../../../../../tests/tests_meta/test_wheel_diagnostics.py`](../../../../../../tests/tests_meta/test_wheel_diagnostics.py) | `9`, `14` | Lädt `../../../../../../tests/wheel/ollama_agents_installed.py` direkt per Dateipfad (`spec_from_file_location`), importiert zur Ladezeit kein `ollama_agents`. | **Unverändert** (bleibt grün, da `../../../../../../tests/wheel/ollama_agents_installed.py` im Repo verbleibt). |
| [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py) | `25–46` | Prüft bereits `find_spec("cubie") is None`, prüft aber noch nicht Abwesenheit von `ollama_agents`, `cubie_benchmarks`, `benchmarks`/`swebench`-Extras und `cubie-bench`-CLI. | **`PHASE_RED`:** Um Laufzeit-Assertions gegen `ollama_agents`, `cubie_benchmarks`, `benchmarks`/`swebench`-Extras und `cubie-bench`-Entrypoint ergänzen. |
| `tests/wheel/{benchmark*_installed,ollama_agents_installed}.py` | 5 Dateien | Nicht in normaler `pytest`-Collection; bislang nur von `check_wheel.py` im `benchmarks`-Profil aufgerufen. | **Unverändert im Repo belassen** (aus `MANIFEST.in` und `check_wheel.py` gelöst; kein TGD-Schreibgrenzenbruch, keine Löschung). |
| [`../../../../../../tests/test_doc_ensurance.py`](../../../../../../tests/test_doc_ensurance.py) | `13–23` | `DOC_EXCLUDES` enthält bereits `"experiments"` (Zeile `16`) — per SSOT-Import auch für `../../../../../../tests/test_doc_frame.py` aktiv. | **Unverändert** (neues Paket unter `../../../../../../experiments` ist bereits sicher abgedeckt). |
| `src/qb_cubie/**` | — | `git grep` liefert **`0` Treffer** für `ollama_agents`, `cubie_benchmarks`, `cubie-bench`, `swebench`, `pyarrow`. | **Unverändert** (`0` Diff gemäß `RUN-3`-Scope). |

### 2.3 Verzeichnis `../../../../../../experiments` & Dokumentation (`LIVING_DOCS`-Backlog)

- **Struktur unter `../../../../../../experiments` (`[FAKT]`):**
  - `../../../../../../experiments/benchmarks/cubie_benchmarks` (inkl. `data/{base,shipping,smoke,GUIDE_Benchmarks.md,GUIDE_Ollama-Agents.md}`) — **keine** `pyproject.toml` vorhanden.
  - `../../../../../../experiments/ollama-agents/ollama_agents` (inkl. `README.md`, `swebench/Dockerfile`) — **keine** `pyproject.toml` vorhanden.
  - `experiments/tests/conftest.py:10–12` fügt bereits `../../../../../../experiments/ollama-agents`, `experiments/benchmarks` und `src` zu `sys.path` hinzu und lädt `cubie_benchmarks.pytest_plugin` → bleibt ohne Änderung voll lauffähig!
  - `experiments/testguided-study/Dockerfile.cubie:8` entfernte bisher manuell `cubie_benchmarks`, `ollama_agents` und `/usr/local/bin/cubie-bench` nach `pip install qb-cubie` (belegt realen Leidensdruck von `M3`).
  - `experiments/benchmarks/cubie_benchmarks/swebench/source.py:105` erwähnt in einer Fehlermeldung noch `qb-cubie[swebench]` — bleibt in `RUN-3` gemäß Out-of-Scope („keine fachliche Änderung der Benchmark-Logik“) unberührt (optionaler späterer Cleanup).
- **Dokumentation für `NODE_LIVING_DOCS` (nicht in `PHASE_RED`/`PHASE_GREEN` anfassen!):**
  - [`../../../../../../README.md`](../../../../../../README.md) (`82–90`): Abschnitt *„Experimentelle Benchmarks außerhalb des Core“* präzisieren (Core-Wheel liefert ausschließlich `qb_cubie`; lokale Installation der Experimente über `uv pip install -e ./experiments` bzw. `pip install -e ./experiments`, `cubie-bench guide` kommt aus dem lokalen Paket `../../../../../../experiments`).
  - [`../../../../../dev/DEV-GUIDE_Release-Preparation.md`](../../../../../dev/DEV-GUIDE_Release-Preparation.md) (`175–177`): Wheel-Referenzen für `GUIDE_Ollama-Agents.md`, `../../../../../../experiments/ollama-agents/README.md` und `experiments/ollama-agents/swebench/Dockerfile` an das neue Core-vs.-Experiments-Setup angleichen (plus `experiments/pyproject.toml` als lokale Versionsreferenz vermerken, falls gewünscht).
  - [`../../../../../feature-drafts/GUIDE_Benchmarks.md`](../../../../../feature-drafts/GUIDE_Benchmarks.md) (`29`): Kurzbeschreibung aktualisieren (`../../../../../../experiments`-Paket statt Core-Extras `benchmarks`/`swebench`).
  - `../../../../../../CHANGELOG.md` (Abschnitt `[Unreleased]` / nächster Release-Entwurf): Packaging-Migration (`E4`/`M3`) protokollieren.
  - *(Hinweis: Historische Referenzen in älteren `../../../../../../CHANGELOG.md`-Einträgen, `docs/misc/forensics/`, `experiments/testguided-study/` und eingefrorenen Studienartefakten bleiben unverändert; `experiments/`-interne Guides unter `experiments/benchmarks/.../data/` und `experiments/ollama-agents/README.md` liegen in `DOC_EXCLUDES` und sind optional separat nachführbar.)*

---

## 3. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

| Kriterium | **Option A:** Zwei getrennte Pakete (`experiments/benchmarks/pyproject.toml` + `experiments/ollama-agents/pyproject.toml`) | **Option B (Standard-Empfehlung):** Ein lokales Paket `../../../../../../experiments/pyproject.toml` (`qb-cubie-experiments`, ohne `git mv`) | **Option C:** Physische Umstrukturierung (`git mv` nach `experiments/benchmarks/src/` + `[tool.uv.workspace]` im Root) |
| :--- | :--- | :--- | :--- |
| **Leitidee** | Jedes Unterverzeichnis unter `../../../../../../experiments` erhält eine eigene `pyproject.toml`. | Genau eine `../../../../../../experiments/pyproject.toml` deklariert `cubie_benchmarks` und `ollama_agents` über `packages.find` + `package-dir` an ihrem bestehenden Ort. | `ollama_agents` wird per `git mv` in ein `benchmarks`-Paket verschoben; Haupt-`../../../../../../pyproject.toml` führt `[tool.uv.workspace]` ein. |
| **Koppelungs-Verhalten** | `[RISIKO]` **Zirkuläre Distribution-Abhängigkeit:** `cubie_benchmarks/scaffolding/ollama.py` importiert `ollama_agents`, und `ollama_agents/pilot/*` importiert `cubie_benchmarks`. | **Zyklenfrei in einer Distribution:** Beide eng gekoppelten Experimentierpakete teilen sich sauber eine lokale Distribution (`qb-cubie-experiments`). | Zyklenfrei, aber nur um den Preis von >100 verschobenen Dateien und gebrochenen Repo-Pfaden. |
| **Diff-Größe & Pfad-Stabilität** | Mittel, erfordert zwei Editable-Installs in Workflows & Doku (`-e experiments/benchmarks -e experiments/ollama-agents`). | **Minimal & stabil:** `0` `git mv`-Operationen; `../../../../../../experiments/tests/conftest.py`, `test_ci_platform_stage{1,3}.py` und Doku-Links bleiben unbeschädigt. | `[RISIKO]` Hoher Churn; bricht `../../../../../../experiments/tests/conftest.py`, `test_ci_platform_stage{1,3}.py`, `docs/README.md` und verschmutzt Root-`pyproject.toml` wieder mit `experiments/`-Referenzen. |
| **Core-Wheel-Trennung** | Sauber, aber umständliche lokale Installation. | **Maximal sauber:** Root-`../../../../../../pyproject.toml` hat `0` Referenzen auf `experiments/`; lokal genügt ein Befehl (`uv pip install --no-deps -e ./experiments`). | `[RISIKO]` `[tool.uv.workspace]` koppelt `../../../../../../uv.lock` erneut an Experiment-Abhängigkeiten (`pyarrow` bleibt in Root-`uv.lock`!). |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Zirkuläre Abhängigkeiten erschweren `pip`/`uv`-Auflösung. | `[RISIKO]` `../../../../../../experiments` enthält neben den beiden Paketen auch `testguided-study/` und `tests/` — erfordert zwingend `include-package-data = false` und explizites `packages.find.where`/`include`, damit keine Studienartefakte ins Experiments-Wheel gelangen. | `[RISIKO]` Unnötiger Umbau entgegen `RUN-3`-Scope und erneute Lockfile-Vermischung. |

**Entscheidung:** **Option B** löst die gegenseitige Kopplung von `cubie_benchmarks` und `ollama_agents` ohne `git mv`, hält Root-`../../../../../../pyproject.toml` sowie `uv.lock` zu 100 % frei von Experiment-Ballast und vermeidet jede Kollision mit bestehenden Tests und Dokumenten.

---

## 4. Konkretes Zieldesign (`Soll`-Spezifikation)

### 4.1 Neues lokales Paket: `../../../../../../experiments/pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "qb-cubie-experiments"
version = "0.1.5"
description = "Experimental benchmarks and Ollama agents for qb-cubie (separate from the qb-cubie core wheel)"
requires-python = ">=3.13"
dependencies = [
    "qb-cubie>=0.1.5",
    "pytest>=9.2,<10",
]

[project.optional-dependencies]
swebench = ["pyarrow>=19,<24"]

[project.scripts]
cubie-bench = "cubie_benchmarks.cli:main"

[tool.setuptools]
include-package-data = false

[tool.setuptools.packages.find]
where = ["benchmarks", "ollama-agents"]
include = ["cubie_benchmarks", "cubie_benchmarks.*", "ollama_agents", "ollama_agents.*"]
namespaces = false

[tool.setuptools.package-dir]
cubie_benchmarks = "benchmarks/cubie_benchmarks"
ollama_agents = "ollama-agents/ollama_agents"

[tool.setuptools.package-data]
"cubie_benchmarks" = ["data/**/*"]
```

### 4.2 Bereinigtes Haupt-`../../../../../../pyproject.toml` & `MANIFEST.in` & `uv.lock`

1. **`../../../../../../pyproject.toml` (Änderungs-Delta):**
   - `[project.optional-dependencies]`: nur noch `linters = ["libcst>=1.9,<2", "mypy>=2.4.1,<3", "pylint>=4.1.3,<5"]` (`benchmarks` und `swebench` entfernen).
   - `[project.scripts]`: nur noch `qb-cubie = "qb_cubie.cli:main"` (`cubie-bench` entfernen).
   - `[tool.setuptools.packages.find]`: `where = ["src"]`, `include = ["qb_cubie", "qb_cubie.*"]`, `namespaces = false`.
   - `[tool.setuptools.package-dir]`: nur noch `"" = "src"`.
   - `[tool.setuptools.package-data]`: nur noch `"qb_cubie" = ["py.typed"]`.
2. **`MANIFEST.in` (Zielzustand):**
   ```text
   include scripts/check_wheel.py
   include tests/wheel/smoke_installed.py
   include tests/wheel/tk_contract.py
   ```
3. **`../../../../../../uv.lock`:** In `PHASE_GREEN` per `uv lock --offline` neu generieren und per `uv lock --check --offline` verifizieren (entfernt `benchmarks`/`swebench` aus dem `qb-cubie`-Block und `pyarrow` aus dem Core-Lockfile).

### 4.3 Schärfung von `../../../../../../scripts/check_wheel.py` (stdlib-only!)

Neue Hilfsfunktion (vor `venv.EnvBuilder` direkt neben `verify_wheel_typing_marker(wheels[0])` in `main()` aufgerufen):

```text
verify_wheel_manifest(wheel_path: Path) -> None
  1. Öffnet wheel_path via zipfile.ZipFile (nur Stdlib: zipfile, configparser, email).
  2. Partitioniert archive.namelist() am ersten "/":
     - Alle Einträge mit Kopf "*.dist-info" -> dist_info_dirs (genau 1 erforderlich!).
     - Alle übrigen nicht-leeren Einträge -> top_level_entries.
     - Muss exakt top_level_entries == {"qb_cubie"} erfüllen (fängt ollama_agents,
       cubie_benchmarks, fremde Top-Level-Dateien, *.data/scripts/* UND leere Wheels!).
  3. Prüft "<dist_info>/top_level.txt" (falls vorhanden):
     - Menge der nicht-leeren Zeilen muss exakt {"qb_cubie"} sein.
  4. Prüft "<dist_info>/entry_points.txt" (via configparser mit optionxform = str):
     - Datei und Sektion [console_scripts] müssen existieren.
     - Schlüsselmenge von [console_scripts] muss exakt {"qb-cubie"} sein
       (verhindert sowohl fehlendes qb-cubie als auch verbleibendes cubie-bench!).
  5. Prüft "<dist_info>/METADATA" (via email.message_from_bytes):
     - Datei muss existieren.
     - Provides-Extra-Header müssen "linters" enthalten und dürfen weder
       "benchmarks" noch "swebench" enthalten.
  6. Bei jeder Verletzung: aussagekräftiger RuntimeError mit wheel_path.name und Befund.
```

Zusätzliche Bereinigungen in `scripts/check_wheel.py::main()`:
- Modul-Docstring aktualisieren (Core + optional `linters`, keine `benchmarks`).
- Ungenutztes `import hashlib` entfernen (wird nach Wegfall des `benchmarks`-Profils nicht mehr verwendet; verhindert ruff `F401`).
- Nur `../../../../../../tests/wheel/smoke_installed.py` und `tests/wheel/tk_contract.py` in `root / "tests"` kopieren (kein `experiments/tests/benchmarks/fixtures/phase3`-Copy!).
- Core-Venv-Check (Zeile `320–324`): `'ollama_agents'` und `'cubie_benchmarks'` in die verbotene `find_spec`-Liste aufnehmen sowie sicherstellen, dass kein `cubie-bench`/`cubie-bench.exe` neben `python` liegt.
- Profilschleife auf `for profile in ("core", "linters"):` verkürzen; alle `if profile == "benchmarks":`-Zweige entfernen; stets `smoke_installed.py` ausführen.

### 4.4 Aktualisierung von `../../../../../../.github/workflows/benchmarks.yml`

Nach dem Schritt *„Verify and install the frozen wheel when required“* (Zeile `107`) und vor *„Execute frozen measurement and enforce gates“* (Zeile `108`) einen expliziten Installationsschritt einfügen:

```yaml
      - name: Install local experimental benchmark package
        run: uv pip install --python .venv/bin/python --no-deps -e ./experiments
```

Durch `--no-deps` bleibt ein zuvor installiertes gefrorenes `qb_cubie-*.whl` samt `direct_url.json` und SHA-256-Identität vollständig unberührt, während `cubie-bench`, `cubie_benchmarks` und `ollama_agents` im `.venv` bereitstehen.

---

## 5. Falsifizierbare Kernhypothesen (`H-W1`–`H-W4`)

### `H-W1`: *Reine Core-Wheel-Grenze ohne Funktionsverlust der Experimente*
- **(a) Ist-Befund (`[FAKT]`):** `pyproject.toml:31–32,36,58–59,64–65,69` liefert `ollama_agents`, `cubie_benchmarks` (samt `data/**/*`), `cubie-bench` sowie die Extras `benchmarks` und `swebench` im PyPI-Haupt-Wheel `qb-cubie` aus.
- **(b) Hypothese & Soll-Skizze:** Durch Verlagerung dieser Einträge nach `../../../../../../experiments/pyproject.toml` (`qb-cubie-experiments`) und Bereinigung von `pyproject.toml`, `MANIFEST.in` und `uv.lock` liefert das Core-Wheel ausschließlich `qb_cubie`, während die lokalen Experiment-Tests (`experiments/tests/`) und der Benchmark-Workflow unverändert arbeitsfähig bleiben.
- **(c) Gegenhypothese / Risiko (`[RISIKO]`):** Versteckte Stellen im Repo-Testbaum oder in Workflows verlassen sich implizit auf eine Editable-Installation von `ollama_agents`/`cubie_benchmarks` durch das Haupt-`../../../../../../pyproject.toml` (wie bei `test_frozen_adapter_interpreter.py`, `test_pytest_report_diagnostics.py` und `benchmarks.yml` bereits gefunden).
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn nach `uv lock --offline` + `uv sync --locked --group dev` entweder `pytest -q` im Repo-Root scheitert, ein gebautes Core-Wheel noch Einträge außerhalb `{"qb_cubie"}` / `*.dist-info` enthält oder `../../../../../../experiments/pyproject.toml` nicht als eigenständiges Paket mit `cubie-bench`, `cubie_benchmarks` (`data/**/*`) und `ollama_agents` validiert.

### `H-W2`: *Fail-Fast-Wheel-Manifest-Wächter (`verify_wheel_manifest`) in `../../../../../../scripts/check_wheel.py`*
- **(a) Ist-Befund (`[FAKT]`):** `../../../../../../scripts/check_wheel.py` prüft seit `RUN-2` zwar `qb_cubie/py.typed`, besitzt aber keine Prüfung auf unerlaubte Top-Level-Pakete, fremde `console_scripts` (`cubie-bench`) oder unerlaubte `Provides-Extra`-Header (`benchmarks`/`swebench`) im gebauten Wheel-ZIP.
- **(b) Hypothese & Soll-Skizze:** Eine stdlib-only Funktion `verify_wheel_manifest(wheel_path)` direkt vor `venv.EnvBuilder` erkennt jede Kontamination von ZIP-Top-Level, `top_level.txt`, `entry_points.txt` und `METADATA` deterministisch und offline in Millisekunden — noch vor einer Venv-Erstellung.
- **(c) Gegenhypothese / Risiko (`[RISIKO]`):** Eine zu enge Prüfung auf wheel-interne Metadaten (z. B. feste Dateiliste in `*.dist-info` oder strikte Gleichheit auf alle künftigen Extras) könnte bei regulären `setuptools`-Upgrades oder in späteren Zyklen (`RUN-6`) falsche Fehlalarme erzeugen.
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn `verify_wheel_manifest` einen der synthetischen Mutanten (`M-W4`, `M-W5`) durchlässt, ein real mit `uv build --wheel` gebautes Core-Wheel fälschlich ablehnt oder Nicht-Stdlib-Imports in `../../../../../../scripts/check_wheel.py` einführt.

### `H-W3`: *Schicht-Übergangs-Entkopplung verhindert `GREEN_AUDIT`-Eskalation*
- **(a) Ist-Befund (`[FAKT]`):** `test_pep561_packaging_contract.py:216` fordert explizit `"preserves_cubie_benchmarks_data": True`, und `test_frozen_adapter_interpreter.py:14–18` sowie `test_pytest_report_diagnostics.py:8–11` importieren `ollama_agents`/`cubie_benchmarks` ohne `sys.path`-Bootstrap.
- **(b) Hypothese & Soll-Skizze:** Werden diese drei Testdateien (plus die Core-Isolations-Assertions in `../../../../../../tests/wheel/smoke_installed.py`) bereits regulär in `PHASE_RED` angepasst und gegen die Bestands-Suite verifiziert, läuft `PHASE_GREEN` mit **`0` Diff in `tests/**/*.py`** und **`0` `GREEN_AUDIT`-Eskalationen** grün durch.
- **(c) Gegenhypothese / Risiko (`[RISIKO]`):** Ein unentdeckter vierter Test im Repo-Testbaum importiert `cubie_benchmarks`/`ollama_agents` ebenfalls implizit über `.venv/site-packages`, was erst nach einem frischen `uv sync` auffällt.
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn in `PHASE_GREEN` nach `uv sync --locked --group dev` ein unveränderter Test unter `../../../../../../tests` mit `ModuleNotFoundError` oder einer veralteten `cubie_benchmarks`-Assertion scheitert.

### `H-W4`: *Synchronisierte Lockfile- & Benchmark-Workflow-Kette*
- **(a) Ist-Befund (`[FAKT]`):** `ci.yml:59,107` und `benchmarks.yml:85` verwenden striktes `uv sync --locked --group dev`; `benchmarks.yml:109` ruft `uv run --no-sync cubie-bench` auf.
- **(b) Hypothese & Soll-Skizze:** Durch `uv lock --offline` in `PHASE_GREEN` und die Ergänzung von `uv pip install --python .venv/bin/python --no-deps -e ./experiments` in `benchmarks.yml` bleiben sowohl `ci.yml` als auch `benchmarks.yml` vollständig konsistent und reproduzierbar.
- **(c) Gegenhypothese / Risiko (`[RISIKO]`):** `uv lock --offline` könnte fehlschlagen, falls `uv` für das Entfernen von Extras unerwartet Online-Metadaten anfordert (dann wäre reguläres `uv lock` erforderlich).
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn `uv lock --check --offline` nach der `../../../../../../pyproject.toml`-Änderung nicht mit Exit `0` abschließt oder `benchmarks.yml` keinen lokalen `./experiments`-Installationsschritt vor `cubie-bench` enthält.

---

## 6. Vier-Säulen-Meta-QA & Mutanten-Überlebens-Matrix

### 6.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)
- **Prüfung:** Die positive Bedingung *„`qb_cubie` ist im Wheel enthalten“* subsumiert **nicht** *„`ollama_agents` und `cubie_benchmarks` fehlen“* — und umgekehrt subsumiert *„keine Experiment-Ordner im ZIP“* **nicht** *„`qb_cubie` existiert und `entry_points.txt` enthält `qb-cubie` ohne `cubie-bench`“*.
- **Maßnahme:** `verify_wheel_manifest` erzwingt exakte Mengengleichheit (`top_level == {"qb_cubie"}` **und** `console_scripts == {"qb-cubie"}` **und** `linters` in `Provides-Extra` bei gleichzeitigem Verbot von `benchmarks`/`swebench`). Ebenso trennen `M-W4` und `M-W5` positive Akzeptanzfälle und isolierte Negativ-Mutanten sauber voneinander.

### 6.2 Säule 2 — Prädikatenlogische Tautologien
- **Prüfung:** Keine ODER-verknüpften Fallback-Assertions (wie „entweder `entry_points.txt` fehlt oder enthält kein `cubie-bench`“ — das wäre blind gegen den Verlust von `qb-cubie`!). Alle Einzelkriterien werden als deterministische `dict[str, bool]`-Verträge über `EBT` mit exakter Konjunktion (`all True`) geprüft.
- **Konkrete Absicherung:** Ein `check_wheel.py`-Test auf `verify_wheel_manifest` darf niemals ein `except Exception` als generischen Erfolg werten; stattdessen muss jede Negativ-Probe exakt `RuntimeError` mit aussagekräftiger Meldung werfen, während die Positiv-Probe ohne Exception durchläuft.

### 6.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)
- **Identifizierte Falle 1 (Leeres Wheel):** Ein naiver Verbots-Check *„weder `ollama_agents` noch `cubie_benchmarks` in `namelist()`“* würde auf einem leeren ZIP-Archiv (nur `.dist-info/`, `0` Python-Dateien) grün durchlaufen! **Abwehr:** `top_level_entries == {"qb_cubie"}` + expliziter Mutant `empty_wheel` in `M-W4`.
- **Identifizierte Falle 2 (Toter Wächter):** Ein implementiertes `verify_wheel_manifest`, das nie aus `main()` aufgerufen wird, lässt alle Unit-Tests (`M-W4`, `M-W5`) grün, schützt aber das reale Wheel nie! **Abwehr:** `M-W6` prüft per AST-Erreichbarkeit und Zeilennummernvergleich, dass `verify_wheel_manifest` aus `main()` **vor** `venv.EnvBuilder` aufgerufen wird.
- **Identifizierte Falle 3 (Leere Glob-/Pfad-Deklaration in `../../../../../../experiments/pyproject.toml`):** Ein syntaktisch gültiges `../../../../../../experiments/pyproject.toml` mit falschem `package-dir`-Pfad würde bei bloßem TOML-Parsing unbemerkt bleiben! **Abwehr:** `M-W2` prüft nicht nur TOML-Werte, sondern auch die physische Existenz der abgebildeten Verzeichnisse, `__init__.py`-Dateien und `data/GUIDE_Benchmarks.md` auf Platte.
- **Identifizierte Falle 4 (Import-Abhängigkeit in Meta-Tests):** Solange `.venv` lokal noch den alten Editable-Install aus `HEAD` enthält, merken `test_frozen_adapter_interpreter.py` und `test_pytest_report_diagnostics.py` in `PHASE_RED` nicht, ob sie ohne `site-packages`-Install wirklich isoliert importierbar sind! **Abwehr:** Die Kalibrierungs-Probe `M-W8` lädt beide Module im isolierten Kindprozess (`python -I` mit geblocktem `site-packages`-Zugriff auf `ollama_agents`/`cubie_benchmarks` via `sys.meta_path` oder bereinigtem `sys.path`) und falsifiziert die Selbstständigkeit ihres `../../../../../../experiments`-Bootstraps sofort in `PHASE_RED`.

### 6.4 Säule 4 — Mutanten-Überlebens-Matrix (`M-W1`–`M-W7` + Kalibrierung `M-W8`)

**Neue Ziel-Testdatei für `PHASE_RED`:** `../../../../../../tests/tests_meta/test_wheel_slimming_contract.py` (`pytestmark = pytest.mark.meta`, rein offline, kein Netzwerk, keine `uv build`-Downloads im Unit-Test).

| ID | Kern-Mutant / Defekt | Ziel-Testfunktion in `../../../../../../tests/tests_meta/test_wheel_slimming_contract.py` | Status `PHASE_RED` | Status `PHASE_GREEN` |
| :-: | :--- | :--- | :-: | :-: |
| **`M-W1`** | Root-`../../../../../../pyproject.toml` enthält weiterhin `experiments/*` in `where`, `ollama_agents`/`cubie_benchmarks` in `include`/`package-dir`/`package-data`, `cubie-bench` in `[project.scripts]` oder `benchmarks`/`swebench` in Extras (oder verliert `qb_cubie`/`py.typed`/`qb-cubie`/`linters`). | `test_ebt_mw1_root_pyproject_contains_only_qb_cubie_core` | **RED** | **GREEN** |
| **`M-W2`** | `../../../../../../experiments/pyproject.toml` fehlt, nutzt Namen `qb-cubie`, vergisst `cubie-bench`, `data/**/*`, `qb-cubie`/`pytest`-Dependencies oder `swebench`-Extra, aktiviert `include-package-data = true` oder zeigt auf nicht existierende `package-dir`-Ordner. | `test_ebt_mw2_experiments_pyproject_packages_benchmarks_and_ollama_agents` | **RED** | **GREEN** |
| **`M-W3`** | `MANIFEST.in` bündelt weiterhin `benchmark*_installed.py`, `ollama_agents_installed.py` oder `experiments/...` (oder verliert Core-Einträge); `../../../../../../uv.lock` listet unter `qb-cubie` weiterhin `benchmarks`/`swebench` oder `pyarrow`. | `test_ebt_mw3_manifest_and_uv_lock_exclude_experiment_packaging` | **RED** | **GREEN** |
| **`M-W4`** | `scripts/check_wheel.py::verify_wheel_manifest` fehlt, lehnt ein sauberes Core-Wheel ab oder akzeptiert Mutanten mit `ollama_agents/`, `cubie_benchmarks/`, `rogue.py`, `*.data/scripts/cubie-bench`, leerem Paketbaum (`0pos`) oder fehlendem/doppeltem `*.dist-info`. | `test_ebt_mw4_verify_wheel_manifest_enforces_top_level_qb_cubie_only` | **RED** | **GREEN** |
| **`M-W5`** | `verify_wheel_manifest` übersieht `cubie-bench` in `entry_points.txt`, fehlendes `qb-cubie` bzw. fehlende `entry_points.txt`, `Provides-Extra: benchmarks`/`swebench` bzw. fehlendes `linters` in `METADATA` oder Fremdeinträge in `top_level.txt`. | `test_ebt_mw5_verify_wheel_manifest_validates_entrypoints_metadata_and_top_level` | **RED** | **GREEN** |
| **`M-W6`** | `scripts/check_wheel.py::main` ruft `verify_wheel_manifest` nicht vor `EnvBuilder` auf, führt weiter `profile == "benchmarks"` / `benchmark*_installed.py` / `ollama_agents_installed.py` aus, kopiert `experiments/.../phase3`, prüft `ollama_agents`/`cubie_benchmarks` im Core-Venv nicht oder verletzt Stdlib-only. | `test_ebt_mw6_check_wheel_main_wires_manifest_check_and_drops_benchmark_profile` | **RED** | **GREEN** |
| **`M-W7`** | `../../../../../../.github/workflows/benchmarks.yml` startet `cubie-bench` nach `uv sync` ohne vorgelagerte Installation des lokalen `./experiments`-Pakets. | `test_ebt_mw7_benchmarks_workflow_installs_local_experiments_package` | **RED** | **GREEN** |
| **`M-W8`** *(Kalibrierung)* | `../../../../../../tests/wheel/smoke_installed.py` prüft keine Core-Isolation gegen `ollama_agents`/`cubie_benchmarks`/`cubie-bench`/`benchmarks`/`swebench`, oder `test_frozen_adapter_interpreter.py` / `test_pytest_report_diagnostics.py` hängen noch an `.venv/site-packages` statt eigenem `experiments/`-Bootstrap. | `test_ebt_mw8_calibration_smoke_and_meta_tests_decoupled_from_core_wheel` | **GREEN** *(Anti-Vacuous-Pass & Bootstrap-Nachweis direkt in `PHASE_RED`!)* | **GREEN** |

### 6.5 Gate-Kollisions- & Generalisierungsprobe

| Bestehendes Gate | Kollisionsprüfung (`[FAKT]`) | Ergebnis / Vorsorge |
| :--- | :--- | :--- |
| `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` (`RUN-2`) | **Kollision gefunden:** Zeile `211,216,309` prüft `"preserves_cubie_benchmarks_data": True`. Zudem prüft `M-P7` Stdlib-only und `verify_wheel_typing_marker` vor `EnvBuilder` in `../../../../../../scripts/check_wheel.py`. | `preserves_cubie_benchmarks_data` in `PHASE_RED` entfernen; `verify_wheel_manifest` bleibt 100 % stdlib-only und steht neben `verify_wheel_typing_marker` vor `EnvBuilder`. |
| `../../../../../../tests/tests_meta/test_frozen_adapter_interpreter.py` & `test_pytest_report_diagnostics.py` | **Kollision gefunden:** Top-Level-Imports aus `ollama_agents` / `cubie_benchmarks` ohne `sys.path`-Bootstrap. | In `PHASE_RED` auf expliziten `../../../../../../experiments`-Bootstrap + Lazy-/Helper-Import umstellen (`ruff` & `mypy` sauber, keine `E402`, keine toten `# type: ignore`). |
| `../../../../../../tests/tests_meta/test_wheel_diagnostics.py` | Lädt `../../../../../../tests/wheel/ollama_agents_installed.py` relativ zu `tests/`. | Datei bleibt im Checkout (nur aus `MANIFEST.in` & `check_wheel.py` entfernt) $\to$ `0` Kollision. |
| `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` & `test_ci_workflow_docs_gate.py` | Prüfen `ci.yml`, `release.yml` und `../../../../../../scripts/classify_ci_changes.py`. | Keine Kollision (`ci.yml`/`release.yml` unverändert, `check_wheel.py`-Aufruf bleibt identisch). |
| `../../../../../../tests/test_doc_frame.py` & `tests/test_doc_ensurance.py` | `DOC_EXCLUDES` in `tests/test_doc_ensurance.py:16` schließt `"experiments"` bereits aus. | `0` Kollision durch `../../../../../../experiments/pyproject.toml`. |
| `../../../../../../tests/test_styleguide.py` & `tests/test_lint.py` | Scannen nur `../../../../../../src/qb_cubie` (`tests/conftest.py:100`). | `0` Diff in `../../../../../../src` $\to$ garantiert grün. Für `PHASE_RED` zusätzlich F3-Hygiene (`ruff check` + `MYPYPATH=src mypy`) auf allen geänderten Testdateien einhalten. |

---

## 7. Entscheidungsmatrix (`E1`–`E7`) für *Consent-by-Exception*

Im Folge-`RUN` genügt **`EMPFEHLUNGEN: ALLE`** (plus eventuelle explizite Ausnahmen):

| ID | Gestaltungsfrage | **Standard-Empfehlung** | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Ablage & Zuschnitt des ausgelagerten Pakets unter `../../../../../../experiments`** | **Option B:** Genau eine neue Datei **`../../../../../../experiments/pyproject.toml`** (Distribution `qb-cubie-experiments`, `cubie-bench`-CLI, `cubie_benchmarks` inkl. `data/**/*` + `ollama_agents`, `include-package-data = false`), **ohne** `git mv` der bestehenden Unterordner `../../../../../../experiments/benchmarks` und `experiments/ollama-agents/`. | Zwei getrennte Pakete erzeugen zirkuläre Abhängigkeiten (`cubie_benchmarks` $\leftrightarrow$ `ollama_agents`); `git mv` erzeugt >100 Datei-Moves und bricht Test-/Doku-Pfade. |
| **`E2`** | **Umgang mit Extras `benchmarks` und `swebench` in Root-`../../../../../../pyproject.toml`, `MANIFEST.in` & `uv.lock`** | **Beide Extras aus Root entfernen** (`benchmarks`-Abhängigkeit `pytest` wird Pflicht-Dependency in `../../../../../../experiments/pyproject.toml`, `swebench = ["pyarrow>=19,<24"]` wandert als Optional-Extra nach `experiments/pyproject.toml`); `MANIFEST.in` auf die 3 Core-Dateien kürzen; `uv.lock` per `uv lock --offline` synchronisieren. | Verbleibendes `swebench` ließe `pyarrow` sinnlos im Core-Wheel-Metadata/`../../../../../../uv.lock`; veraltetes `uv.lock` bricht `uv sync --locked` in `ci.yml`. |
| **`E3`** | **Zuschnitt von `scripts/check_wheel.py::verify_wheel_manifest` und Profil-Matrix** | **Strikter stdlib-only ZIP-Manifest-Check** (`top_level == {"qb_cubie"}`, genau ein `*.dist-info`, `top_level.txt == {"qb_cubie"}`, `console_scripts == {"qb-cubie"}`, `linters` in `Provides-Extra`, Verbot von `benchmarks`/`swebench`) fail-fast vor `EnvBuilder`; Profile auf `("core", "linters")` begrenzen; Core-`find_spec` um `ollama_agents`/`cubie_benchmarks` erweitern; `phase3`-Copy und ungenutztes `hashlib` entfernen. | Ohne `top_level`/`entry_points`/`METADATA`-Check könnten Reste von `cubie-bench`, `data/**/*` oder `Provides-Extra: benchmarks` unbemerkt ins PyPI-Wheel durchrutschen. |
| **`E4`** | **Schicht-Übergangs-Bereinigung bestehender Tests in `PHASE_RED`** | **Vorab in `PHASE_RED` bereinigen:** (1) `preserves_cubie_benchmarks_data` aus `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` entfernen; (2) expliziten `experiments/`-Pfad-Bootstrap in `test_frozen_adapter_interpreter.py` und `test_pytest_report_diagnostics.py` einbauen; (3) Core-Isolations-Assertions in `tests/wheel/smoke_installed.py` ergänzen. | Unterbleibt dies in `PHASE_RED`, scheitert `PHASE_GREEN` deterministisch an `test_pep561_packaging_contract.py` und `uv sync` bricht die CI-Collection mit `ModuleNotFoundError` $\to$ vermeidbarer `GREEN_AUDIT`. |
| **`E5`** | **Umgang mit den 5 Legacy-Benchmark-Wheel-Skripten in `../../../../../../tests/wheel`** | **Unverändert im Checkout belassen, aber aus `MANIFEST.in` und `../../../../../../scripts/check_wheel.py` herauslösen** (nicht löschen, nicht per `git mv` verschieben). | Ein `git mv` nach `../../../../../../experiments` verletzt die TGD-Schreibgrenzen (`tests/` vs. `experiments/`) und bricht `tests/tests_meta/test_wheel_diagnostics.py`; Löschen verstößt gegen `RUN-3`-Out-of-Scope. |
| **`E6`** | **Synchronisation von `../../../../../../.github/workflows/benchmarks.yml`** | **Ergänzen in `PHASE_GREEN`:** Expliziter Schritt `uv pip install --python .venv/bin/python --no-deps -e ./experiments` vor `uv run --no-sync cubie-bench run-frozen ...` (`ci.yml` und `release.yml` unverändert). | Ohne diesen Schritt schlägt der manuelle Benchmark-Workflow künftig mit fehlendem `cubie-bench` fehl. |
| **`E7`** | **Ziel-Dateiliste für `PHASE_RED`, `PHASE_GREEN` und `LIVING_DOCS`** | **Strikt nach TGD-Allowlist trennen:** `PHASE_RED` schreibt nur `../../../../../../tests/tests_meta/test_wheel_slimming_contract.py` (neu), `test_pep561_packaging_contract.py`, `test_frozen_adapter_interpreter.py`, `test_pytest_report_diagnostics.py` und `tests/wheel/smoke_installed.py`. `PHASE_GREEN` schreibt nur `pyproject.toml`, `MANIFEST.in`, `uv.lock`, `experiments/pyproject.toml`, `scripts/check_wheel.py` und `.github/workflows/benchmarks.yml` (+ reale Live-Verifikation mit `uv build --wheel` & `uv lock --check --offline`). `LIVING_DOCS` synchronisiert `README.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md`, `docs/feature-drafts/GUIDE_Benchmarks.md` und `CHANGELOG.md`. | Vermischung verletzt atomare Knoten-Commits (`E10` / `H-D1` / `PM1` / `PM3`). |

---

## 8. Verifikations- & Stichproben-Tabelle

| Prüfschritt | Kommando / Primärquelle | Ergebnis (`[FAKT]`) |
| :--- | :--- | :--- |
| **Pre-Flight-Triage** | `git status --short && git log -n 3 --oneline` | `HEAD = 3d8d842e` (`docs(packaging): close BUG-012...`); nur `../../../../runs` untracked (`0` Klasse-3-Altlasten). |
| **Repo-weite Inventur** | `git grep -n -E '(ollama_agents\|ollama-agents\|cubie_benchmarks\|cubie-bench\|benchmarks\|swebench)'` über `../../../../../../src`, `tests/`, `scripts/`, `.github/`, `docs/`, `experiments/` | Alle Referenzen lückenlos erfasst: `0` Treffer in `../../../../../../src/qb_cubie`; 3 Schicht-Übergangs-Blocker in `tests/tests_meta/`; 1 Workflow-Lücke in `.github/workflows/benchmarks.yml:109`; Bestätigung in `experiments/testguided-study/Dockerfile.cubie:8`. |
| **Struktur- & Kopplungs-Check `../../../../../../experiments`** | `find experiments -maxdepth 2` · `find experiments -name 'pyproject.toml'` · `git grep -n 'ollama_agents' -- experiments/benchmarks/cubie_benchmarks/` | `../../../../../../experiments/benchmarks/cubie_benchmarks` und `experiments/ollama-agents/ollama_agents/` liegen bereits unter `experiments/` ohne eigene `pyproject.toml` und importieren sich wechselseitig. |
| **Lockfile- & Offline-Fähigkeit** | `uv --version` · `uv lock --check --offline` · `../../../../../../.venv/bin/python` Modul-Probe | `uv 0.11.3` aktiv; `uv lock --check --offline` grün (`Resolved 32 packages in 0.91ms`); `.venv` enthält `tomllib` (Stdlib), kein `setuptools`/`pip` $\to$ Offline-Vertragstests müssen rein stdlib-basiert (`zipfile`/`tomllib`/`ast`) arbeiten. |
| **`DOC_EXCLUDES`- & Gate-Prüfung** | Lektüre `../../../../../../tests/test_doc_ensurance.py`, `tests/test_styleguide.py`, `tests/test_lint.py`, `tests/tests_meta/test_pep561_packaging_contract.py` | `"experiments"` ist in `DOC_EXCLUDES` (Zeile `16`); `test_pep561_packaging_contract.py:211,216,309` identifiziert; `test_styleguide.py`/`test_lint.py` scannen nur `../../../../../../src`. |
| **Berichts-Abnahme (`HYPOTHESIS_RUN-3.md`)** | `.venv/bin/python -m qb_cubie docframe update` (2×), `docframe check --format text`, `docensurance check --format text`, `git status --short` | `docframe update` (2×): `Updated 0 file(s); all frames up to date.`; `docframe check`: `OK` (Exit `0`); `docensurance check`: `OK` (Exit `0`); `git status --short`: nur `../../../../runs` untracked (`0` produktive Diffs). |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[RUN-3 Ticket](RUN-3.md) • [RUN-004 Serie](../RUN-004.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [Knoten `NODE_HYPOTHESIS`](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [pyproject.toml](../../../../../../pyproject.toml) • [scripts/check_wheel.py](../../../../../../scripts/check_wheel.py)
<!-- /qb:frame -->
