<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese & Entwurf: `RUN-7` — Eigen-Dogfooding (`../../../../../../tests/test_lint.py` auf `AstLinter` + `--warn-unused-ignores`) (`E8`, `M4`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~10:00 (CET)
- **Synthesebasis:** `RUN-7.md`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/GUIDE_Quality-Assurance.md`, `docs/core/GUIDE_Linter.md`, `GUTACHTEN.md`, `CHANGELOG.md`, `pyproject.toml`, `.github/workflows/ci.yml`, `tests/conftest.py`, `tests/test_lint.py`, `tests/test_doc_frame.py`, `tests/test_doc_ensurance.py`, `tests/test_default_collection_contract.py`, `tests/test_styleguide.py`, `tests/tests_core/tests_linters/{test_mypy.py,test_mypy_options.py,test_pylint_options.py}`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/arenas/codecs.py`, `src/qb_cubie/core/linter.py`, `src/qb_cubie/core/linters/{__init__.py,mypy.py,ruff.py,pylint.py,rules/suppression.py}`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `f7441c2a`)
- **Git-Log:** `f7441c2a` ("docs(api): document RUN-6 top-level exports, EBT.run symmetry, codecs and Pylint adapter (E5)")

---

```text
Knoten:   NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Run:      run_004_gutachten/RUN-7 (E8, M4, H-G2: Eigen-Dogfooding tests/test_lint.py auf AstLinter + --warn-unused-ignores)
Scope:    Ausschließlich docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-7.md (0 Diff in src/, tests/, scripts/, produktiven docs/, Root-*.md).
HEAD:     f7441c2a (Abschluss RUN-6; erwartete Klasse-1/2-Laufartefakte unter docs/misc/runs/run_004_gutachten/ unberührt).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[BLOCKER-ADAPTER-BUG]` Unescapte Regex-Excludes in `MyPy` und `Pylint` schließen `pyvenv.py` still aus (`[FAKT]`):** `AstLinter._propagate_excludes()` (`linter.py:255–259`) injiziert `DEFAULT_EXCLUDES = [".venv", "__pycache__", ".git"]`. Da `MyPy._build_command()` (`mypy.py:87`: `f"(?i){excl}"`) und `Pylint._build_command()` (`pylint.py:58`: `f".*{excl}.*"`) keinen `re.escape(excl)`-Schutz nutzen, wirkt `.` in `.venv` als Regex-Wildcard und matcht den Teilstring `yvenv` in **`../../../../../../src/qb_cubie/core/arenas/pyvenv.py`** (sowie `test_pyvenv_workspace_isolation.py`). Die Live-Probe auf einer absichtlich defekten `pkg/pyvenv.py` bestätigt: `AstLinter(Pylint(...))` meldet **`0` Diagnosen** (stiller *Vacuous Pass*!), und `AstLinter(MyPy(...))` schließt die Datei komplett aus (`exit code 2: There are no .py[i] files`). **Minimaler Fix (`E1`):** `re.escape(excl)` in `mypy.py:87` (1 Zeile) und `pylint.py:58` (2 Zeilen inkl. `import re`) — 100 % abwärtskompatibel zu `test_mypy_options.py:301–304` und `test_pylint_options.py:233`.
2. **`[FAKT]` Exakte Ist-Vermessung der toten `# type: ignore`-Kommentare nach `RUN-6` (`5` Funde):**
   - `../../../../../../src/qb_cubie` (`68` Dateien, `1,83 s`): exakt **3 tote `# type: ignore[import-untyped]`** in [`src/qb_cubie/core/arenas/codecs.py`](../../../../src/qb_cubie/core/arenas/codecs.py) Zeilen **`169`, `178`, `204`** (Zeile `155` bleibt aktiv, da MyPy `[import-untyped]` einmalig pro Modul prüft; gegenüber `GUTACHTEN.md:128` sind die Zeilennummern durch `RUN-6` um `-4/-6/-6` verschoben).
   - `tests/test_*.py` (`5` Top-Level-Dateien, `0,69 s`): exakt **2 tote `# type: ignore[arg-type]`** in [`../../../../../../tests/test_doc_ensurance.py`](../../../../../../tests/test_doc_ensurance.py) Zeile **`39`** und [`../../../../../../tests/test_doc_frame.py`](../../../../../../tests/test_doc_frame.py) Zeile **`66`**. `ruff` (`0,01 s`) und `pylint` (`4,94 s`) melden `0` Fehler auf `../../../../../../src/qb_cubie` und allen 5 `tests/test_*.py`.
3. **`[FAKT]` `SourceLinter([NoInlineSuppressionRule()])`-Inventur ermöglicht präzises zweistufiges Dogfooding:**
   - Auf `tests/test_*.py` (`0,001 s`): exakt die **2** genannten toten Suppressions $\to$ nach Bereinigung in `PHASE_RED` **`0` Treffer** (strikte Null-Toleranz sofort aktivierbar!).
   - Auf `../../../../../../src/qb_cubie` (`0,040 s`): **22** Treffer = **3 tot** (`codecs.py:169, 178, 204`) + **6 aktive, technisch notwendige `# type: ignore[...]`** (`cloudpickle`/`loky` ohne Stubs sowie `rules.py:250`) + **13 begründete `# noqa: ...`** (`10× BLE001`, `1× S102`, `1× B010`, `1× F403`). **Blanket-Suppressions** (`# type: ignore` ohne Code, `# noqa` ohne Code) sowie `# pylint: disable` und `# pyright: ignore`: **`0` Treffer** in ganz `src/qb_cubie` $\to$ idealer zweistufiger Guard (`E3`).
4. **`[BLOCKER-VORAB-GELÖST]` `MYPYPATH`-Entkopplung & empirisches Laufzeitbudget (`H-G2`):** Ohne gesetztes `MYPYPATH=src` meldet `mypy tests/test_*.py` im lokalen `.venv` `[import-not-found]` für `qb_cubie`. Ein isoliertes `config_file` mit `mypy_path = <PROJECT_ROOT/src>` + `--cache-dir=<tmp_path>/mypy-cache` löst dies plattformunabhängig (`1,78 s` auf `../../../../../../src/qb_cubie`, `1,19 s` über alle 5 Top-Level-Tests). Da `tests/test_lint.py` in `tests/conftest.py:26` bereits den Marker `slow` trägt, beträgt die Laufzeitänderung im Fast-Profil **`+0,04 s`** (bei `@pytest.mark.fast` für `SourceLinter`-Tests, sonst `+0,00 s`) und im Slow-Profil **`+~7–8 s`** (`~15–16 s` vs. `7,92 s` Baseline) — weit unter der `>+60 s`-Schranke.
5. **`PM1`-sauberer `PHASE_RED`/`PHASE_GREEN`-Schnitt (`0` `GREEN_AUDIT`):** `PHASE_RED` (`tests/**/*.py` exklusiv) bereinigt die 2 toten `# type: ignore` in `tests/test_doc_frame.py:66` und `tests/test_doc_ensurance.py:39`, stellt `../../../../../../tests/test_lint.py` auf `AstLinter` + `SourceLinter` um und ergänzt die `re.escape`-Vertragstests in `test_mypy_options.py`/`test_pylint_options.py` $\to$ deterministisch **ROT** gegen unverändertes `src/`. `PHASE_GREEN` (`src/**/*.py` exklusiv, **`0` Edits in `tests/`**) entfernt die 3 toten `# type: ignore` in `codecs.py:169, 178, 204` und ergänzt `re.escape(excl)` in `mypy.py:87` & `pylint.py:58` $\to$ komplett **GRÜN**.

---

## 1. Decision Record (`E10` / `H-D3`)

- **Warum den entdeckten `re.escape(excl)`-Bug in `mypy.py` & `pylint.py` direkt in `RUN-7` beheben (statt Workaround `keep_default_excludes=False`)?** `RUN-7.md` gestattet kleine, empirisch nachgewiesene Adapter-Fixes ausdrücklich. Ein Workaround (`keep_default_excludes=False` nur in `tests/test_lint.py`) würde den echten Bug im öffentlichen `AstLinter`-Defaultverhalten stehen lassen — jedes Projekt (inklusive `qb-cubie` selbst) verlöre bei `AstLinter(MyPy(), Pylint())` stillschweigend die Prüfung jeder Datei mit `pyvenv`, `digit`, `legit` etc. im Pfad. Der Fix umfasst lediglich `re.escape(excl)` an 2 Stellen (`mypy.py:87`, `pylint.py:58`), ist 100 % abwärtskompatibel zu allen bestehenden CLI-Vertragstests und belegt den direkten Mehrwert des Eigen-Dogfoodings (`H-G2`).
- **Warum `mypy_path = <PROJECT_ROOT/src>` in die isolierte `mypy.ini` statt `MYPYPATH`-Env-Abhängigkeit schreiben?** `.github/workflows/ci.yml:113` startet `uv run --no-sync python -m pytest -m slow -q` ohne `MYPYPATH=src`, und lokale `.venv`-Läufe ohne Editable-Sync scheitern ohne `MYPYPATH` an `import-not-found` auf `tests/test_*.py`. Da `../../../../../../tests/test_lint.py` bereits eine isolierte temporäre `mypy.ini` via `MyPy(..., config_file=...)` erzeugt, macht `mypy_path = {(PROJECT_ROOT / "src").as_posix()}` den Test vollständig selbstragend und umgebungsunabhängig (Linux, macOS, Windows).
- **Warum `NoInlineSuppressionRule` zweistufig (strikt auf `tests/test_*.py`, Blanket-/Pylint-/Pyright-Guard auf `../../../../../../src/qb_cubie`) statt globaler Null-Toleranz auf `src/`?** In `../../../../../../src/qb_cubie` sind 19 der 22 gefundenen Suppressions technisch unvermeidbar (`cloudpickle` und `loky` liefern keine PEP-561-Typstubs; `BLE001`/`S102`/`B010`/`F403` sichern bewusst Ausnahmegrenzen in IPC-Runnern, Multiprocessing und `DocEnsurance`). Ein pauschales Verbot auf `src/` würde entweder echte Schutzlogik aufbrechen oder ein künstliches Allowlist-Gebastel erzeugen. Die zweistufige Policy nutzt `NoInlineSuppressionRule` nativ mit ihrer dokumentierten `patterns`-API: `0` Suppressions in `tests/test_*.py`, `0` unqualifizierte Blanket-Suppressions (`# type: ignore` ohne `[code]`, `# noqa` ohne `: CODE`) und `0` `pylint: disable`/`pyright: ignore` in `src/qb_cubie` — kombiniert mit `MyPy(..., extra_args=["--warn-unused-ignores"])` gegen tote `type: ignore[...]`.
- **Warum die 2 toten `# type: ignore[arg-type]` in `tests/test_doc_frame.py:66` und `tests/test_doc_ensurance.py:39` bereits in `PHASE_RED` bereinigen?** Beide Dateien liegen auf der `PHASE_RED`-Allowlist (`tests/**/*.py`) und sind in `PHASE_GREEN` streng eingefroren (`PM1`). Ohne ihre F3-Bereinigung in `PHASE_RED` könnte `PHASE_GREEN` `../../../../../../tests/test_lint.py` nicht grün machen, ohne `PM1` zu verletzen oder einen vermeidbaren `GREEN_AUDIT` auszulösen. Das rote Signal in `PHASE_RED` bleibt durch die 3 toten `# type: ignore` in `src/qb_cubie/core/arenas/codecs.py:169, 178, 204` und die 2 neuen `re.escape`-Adapter-Verträge zu 100 % deterministisch.

---

## 2. Empirische Bestandsaufnahme (`[FAKT]`)

### 2.1 Live-Vermessung der Linter & Laufzeiten (Stand `HEAD` `f7441c2a`)

Alle folgenden Messungen wurden am 06.12.2026 rein lesend im `.venv` des Repositories ausgeführt:

| Messpunkt | Ausgeführtes Kommando / Probe | Exit-Code | Befunde | Gemessene Laufzeit |
| :--- | :--- | :-: | :--- | :-: |
| **MyPy `../../../../../../src` (mit `MYPYPATH=src`)** | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores --show-error-codes src/qb_cubie` | `1` | `3` Fehler (`unused-ignore`): `codecs.py:169, 178, 204` (68 Dateien) | **`1,83 s`** |
| **MyPy `../../../../../../src` (ohne `MYPYPATH`)** | `.venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores --show-error-codes src/qb_cubie` | `1` | `3` Fehler (`unused-ignore`): `codecs.py:169, 178, 204` (warm cache) | **`0,12 s`** |
| **MyPy `tests/test_*.py` (mit `MYPYPATH=src`)** | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores --show-error-codes tests/test_*.py` | `1` | `5` Fehler (`unused-ignore`): `codecs.py:169, 178, 204` (via Import-Folge), `tests/test_doc_ensurance.py:39`, `tests/test_doc_frame.py:66` | **`0,69 s`** |
| **MyPy `tests/test_*.py` (ohne `MYPYPATH`)** | `.venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores --show-error-codes tests/test_*.py` | `1` | `3× [import-not-found]` (`qb_cubie` nicht gefunden) + `2× [unused-ignore]` (`test_doc_ensurance.py:39`, `test_doc_frame.py:66`) | **`0,16 s`** |
| **Ruff `../../../../../../src` + `tests/test_*.py`** | `.venv/bin/ruff check --isolated --no-cache --select=E4,E7,E9,F src/qb_cubie tests/test_*.py` | `0` | `0` Fehler (`All checks passed!`) | **`0,01 s`** |
| **Pylint `../../../../../../src` + `tests/test_*.py`** | `.venv/bin/pylint --disable=all --enable=unreachable --reports=n --score=n --persistent=n --jobs=1 src/qb_cubie tests/test_*.py` | `0` | `0` Fehler | **`4,94 s`** |
| **`SourceLinter` auf `../../../../../../src/qb_cubie`** | `SourceLinter([NoInlineSuppressionRule()]).check(Path("src/qb_cubie"))` | `0` | `22` Treffer (3 tot, 6 aktiv `type: ignore`, 13 aktiv `noqa`) | **`0,040 s`** |
| **`SourceLinter` Blanket-Guard auf `../../../../../../src/qb_cubie`** | `SourceLinter([NoInlineSuppressionRule(patterns=BLANKET_PATTERNS)]).check(Path("src/qb_cubie"))` | `0` | **`0` Treffer** | **`0,040 s`** |
| **`SourceLinter` auf `tests/test_*.py`** | `SourceLinter([NoInlineSuppressionRule()]).check(p)` über alle 5 Top-Level-Dateien | `0` | `2` Treffer: `test_doc_ensurance.py:39`, `test_doc_frame.py:66` | **`0,001 s`** |
| **Baseline `pytest tests/test_lint.py`** | `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py --durations=0` | `0` | `9 passed` (Pylint `4,46 s`, MyPy `1,81 s`, Rest `1,65 s`) | **`7,92 s`** |
| **Prototyp `AstLinter` auf `../../../../../../src/qb_cubie`** | `AstLinter(Ruff)` / `AstLinter(Pylint)` / `AstLinter(MyPy)` mit `mypy_path` in `mypy.ini` (ohne `MYPYPATH`-Env) | — | Ruff `0` (`0,03 s`), Pylint `0` (`4,26 s`), MyPy `3` (`1,78 s`) | **`6,07 s`** |
| **Prototyp `AstLinter` auf `tests/test_*.py` (5×)** | `AstLinter(...)` über alle 5 Top-Level-Tests (geteilter MyPy-Cache, ohne `MYPYPATH`-Env) | — | Ruff `0` (`0,13 s`), MyPy `5` unique (`1,19 s`), Pylint `0` (`6,15 s`) | **`7,47 s`** |

> [!NOTE]
> **Dateimengen-Parität (`../../../../../../src` vs. `src/qb_cubie/`):** Direkt verifiziert via `Path.rglob("*.py")`: `src/**/*.py` umfasst exakt **`68`** Dateien, `src/qb_cubie/**/*.py` umfasst exakt dieselben **`68`** Dateien (`diff = set()`). Die 5 Top-Level-Testdateien `tests/test_*.py` sind exakt: `test_default_collection_contract.py`, `test_doc_ensurance.py`, `test_doc_frame.py`, `test_lint.py` und `test_styleguide.py`.

### 2.2 Vollständige Inventur aller Inline-Suppressions (`SourceLinter` + `NoInlineSuppressionRule`)

#### A. `tests/test_*.py` (5 Dateien — `2` Funde, `100 %` tot)

| Datei & Zeile | Kommentar | Status nach Live-MyPy | Aktion (`RUN-7`) |
| :--- | :--- | :--- | :--- |
| `tests/test_doc_ensurance.py:39` | `# type: ignore[arg-type]` | **Tot (`[unused-ignore]`)** — `DocEnsurance(rules=...)` akzeptiert `DocRuleSet` seit `BUG-008` direkt | Entfernen in **`PHASE_RED`** |
| `tests/test_doc_frame.py:66` | `# type: ignore[arg-type]` | **Tot (`[unused-ignore]`)** — `DocFrame.check(rules=...)` akzeptiert `DocFrameRuleSet` seit `BUG-008` direkt | Entfernen in **`PHASE_RED`** |

*(Hinweis: Auch `NoCrossProductRule()` und `NoLonelyNegationRule()` melden auf allen 5 `tests/test_*.py`-Dateien `0` Treffer.)*

#### B. `../../../../../../src/qb_cubie` (68 Dateien — `22` Funde: `3` tot, `19` aktiv & begründet)

| Kategorie | Anzahl | Exakte Fundstellen | Bewertung & Aktion |
| :--- | :-: | :--- | :--- |
| **Tote `# type: ignore[import-untyped]`** | **3** | `src/qb_cubie/core/arenas/codecs.py:169, 178, 204` | **Tot (`[unused-ignore]`)** — Zeile `155` deckt das Modul bereits ab $\to$ **entfernen in `PHASE_GREEN`** |
| **Aktive `# type: ignore[import-untyped]`** | **5** | `core/arenas/_tempfs_runner.py:23`, `core/arenas/codecs.py:155`, `core/arenas/tempfs.py:12`, `core/multiprocessors.py:10, 15` | **Legitim & aktiv** — Drittpakete `cloudpickle` und `loky` liefern keine Typstubs |
| **Aktive `# type: ignore[return-value]`** | **1** | `core/service_core/rules.py:250` | **Legitim & aktiv** — typsichere Rückgabe in generischer Regel-Helper-Funktion |
| **Qualifizierte `# noqa: ...`** | **13** | `_execution.py:26` (`BLE001`), `_tempfs_runner.py:33, 40` (`BLE001`), `multiprocessors.py:33, 37, 49, 424, 465` (`BLE001`), `reporter.py:397` (`BLE001`), `doc_ensurance.py:102` (`S102`), `103` (`BLE001`), `262` (`B010`), `docframe.py:3` (`F403`) | **Legitim & qualifiziert** — gezielte Ausnahmegrenzen und Kompatibilitäts-Re-Export (`docframe.py:3`) |
| **Blanket-Suppressions / `pylint: disable` / `pyright: ignore`** | **0** | *(keine)* | **`0` Treffer** — direkt als dauerhafter Regressions-Guard auf `../../../../../../src/qb_cubie` verankerbar (`E3`) |

### 2.3 Entdeckter Adapter-Bug: Unescapte Regex-Excludes in `MyPy` & `Pylint` (`[BLOCKER]`)

**Beobachtete Ursache in `../../../../../../src/qb_cubie/core/linters`:**
- `src/qb_cubie/core/linter.py:144`: `DEFAULT_EXCLUDES: Final = [".venv", "__pycache__", ".git"]`
- `src/qb_cubie/core/linter.py:255–259`: `AstLinter._propagate_excludes()` injiziert `DEFAULT_EXCLUDES` bei jedem `AstLinter.check()` in alle Backends (solange `keep_default_excludes=True`).
- `src/qb_cubie/core/linters/mypy.py:87`: `cmd.extend(["--exclude", f"(?i){excl}"])` — **kein `re.escape(excl)`!**
- `src/qb_cubie/core/linters/pylint.py:58`: `patterns = [f".*{excl}.*" for excl in sorted(self._excludes)]` — **kein `re.escape(excl)`!**

**Empirische Reproduktion (Live-Probe am 06.12.2026 auf temporärem Paket `pkg/pyvenv.py` mit `return x` Typfehler, `unreachable` und `undefined_name`):**
- `AstLinter(Ruff(...)).check(pkg)` $\to$ `1` Diagnose (`F821` auf `pkg/pyvenv.py`) — **korrekt** (`Ruff` nutzt Glob-Matching `--extend-exclude .venv`).
- `AstLinter(Pylint(...)).check(pkg)` $\to$ **`0` Diagnosen (`[]`)** — `pkg/pyvenv.py` wurde durch `--ignore-paths=.*.venv.*` still übersprungen (**realer *Vacuous Pass*!**).
- `AstLinter(MyPy(...)).check(pkg)` $\to$ **`RuntimeError` (Exit-Code `2`: `There are no .py[i] files in directory '.../pkg'`)** — `pkg/pyvenv.py` wurde durch `--exclude (?i).venv` komplett ausgeschlossen!

**Repo-weite Kollisionsprüfung (`re.search` über alle `.py`-Dateien in `../../../../../../src` und `tests/`):**
- `(?i).venv` kollidiert aktuell mit **`../../../../../../src/qb_cubie/core/arenas/pyvenv.py`** und **`../../../../../../tests/tests_core/tests_arenas/test_pyvenv_workspace_isolation.py`**.
- `(?i).git` kollidiert mit jedem künftigen Pfad mit `digit`, `legit`, `agit` usw.

**Verifizierte Gegenprobe mit `re.escape(excl)`:**
- `MyPy`: `--exclude (?i)\.venv` + `--exclude (?i)\.git` $\to$ meldet alle 3 Fehler in `pkg/pyvenv.py` + `unreachable` in `pkg/digit.py`, ignoriert `pkg/.venv/ignored.py` zuverlässig.
- `Pylint`: `--ignore-paths=.*\.git.*,.*\.venv.*,.*__pycache__.*` $\to$ meldet `W0101` in `pkg/pyvenv.py` und `pkg/digit.py`, ignoriert `pkg/.venv/ignored.py` zuverlässig.
- **Kompatibilitätsprüfung gegen bestehende Tests (`[FAKT]`):**
  - `tests/tests_core/tests_linters/test_mypy_options.py:301–304` prüft `excludes=["z_dir", "a_dir"]` $\to$ `re.escape("a_dir") == "a_dir"` (100 % unverändert).
  - `tests/tests_core/tests_linters/test_pylint_options.py:233` prüft `excludes=("z_dir", "a_dir", "m_dir")` $\to$ `re.escape(...)` liefert identisches `"--ignore-paths=.*a_dir.*,.*m_dir.*,.*z_dir.*"` (100 % unverändert).
  - `tests/tests_core/tests_linters/test_mypy.py:87–104` prüft funktional via `PyVenv`, dass `.venv/bad_types.py` ausgeschlossen bleibt (`returns=[]`) — die Erwähnung `--exclude (?i).venv` steht nur im Docstring (Z. `91`).

### 2.4 Bestands-Referenzen, Marker & CI-Einbindung

- **Keine Meta-Test-Kollision auf `../../../../../../tests/test_lint.py`:** `grep -rn "test_lint" tests/ .github/ pyproject.toml` liefert ausschließlich `tests/conftest.py:26`, `tests/README.md:77, 81, 82` und `../../../../../../tests/test_lint.py` selbst. Kein Test unter `tests/tests_meta/` importiert Hilfsfunktionen (wie `run_linter` oder `COMMANDS`) aus `tests/test_lint.py`.
- **`tests/conftest.py:26, 74–85, 96–107`:**
  - `FILE_MARKERS["test_lint.py"] = ("meta", "linter", "lint", "slow")`.
  - `pytest_collection_modifyitems` ehrt explizite `@pytest.mark.fast`-Overrides auf einzelnen Tests (`if "fast" in existing: derived.discard("slow")`), ohne dass `conftest.py` geändert werden muss!
  - `src_files` wird weiterhin von `../../../../../../tests/test_styleguide.py` genutzt und bleibt unverändert.
- **`.github/workflows/ci.yml:110–113`:** Führt nacheinander `pytest -m "not slow" -q` (Fast-Profil) und `pytest -m slow -q` (Slow-Profil) auf Ubuntu/macOS/Windows × Python 3.13/3.14 aus — ohne `MYPYPATH`-Umgebungsvariable.

---

## 3. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

| Bewertungskriterium | Option A: Minimal-Migration (nur `../../../../../../src`, ohne `SourceLinter` / Adapter-Fix) | Option B (**Empfohlen**): Ausgewogenes Eigen-Dogfooding + `re.escape`-Adapter-Fix | Option C: Voll-Rollout auf alle `131` Testdateien & Null-Toleranz in `../../../../../../src` |
| :--- | :--- | :--- | :--- |
| **`AstLinter` auf `../../../../../../src/qb_cubie`** | Ja, aber `[RISIKO]` schließt `pyvenv.py` ohne `re.escape` still aus (oder Workaround `keep_default_excludes=False`) | Ja, inklusive 3-Zeilen-`re.escape`-Fix in `mypy.py`/`pylint.py` $\to$ `pyvenv.py` voll abgedeckt | Ja |
| **Gestufter `../../../../../../tests`-Scope (`E8`/`H-G2`)** | Nein (`../../../../../../tests` bleibt weiter `0` Dateien) — verfehlt `RUN-7.md` Ziel 3 | Ja: alle 5 `tests/test_*.py` via `AstLinter` (`Ruff`, `Pylint`, `MyPy` + `--warn-unused-ignores`) | Alle 131 Testdateien (`33.109` LOC) sofort — verletzt `RUN-7.md` Out-of-Scope |
| **`SourceLinter`/`NoInlineSuppressionRule`** | Nein — verfehlt `RUN-7.md` Ziel 3 | Ja, zweistufig: strikt (`0`) auf `tests/test_*.py` + Blanket-/Pylint-/Pyright-Guard (`0`) auf `../../../../../../src/qb_cubie` | Pauschales Verbot auf `../../../../../../src` bricht an 19 legitimen `cloudpickle`/`loky`/`BLE001`-Stellen |
| **Laufzeit-Delta (Fast / Slow)** | `+0,00 s` / `+0 s` | **`+0,04 s`** Fast (`@pytest.mark.fast` `SourceLinter`) / **`+~7–8 s`** Slow (`~15–16 s` gesamt) | `[RISIKO]` `>+40–80 s` Slow-Regression + massiver Typisierungsaufwand |
| **`PM1`-Konformität & Wartbarkeit** | Mittel (Workaround nötig) | **Hoch** (`0` `PM1`-Verstöße, `0` `GREEN_AUDIT`, 100 % echte API-Nutzung) | Niedrig (Scope-Explosion) |

**Bewertung:** **Option B** erfüllt alle vier Ziele aus `RUN-7.md` punktgenau, behebt den real entdeckten `pyvenv.py`-Exclude-Bug an der Wurzel und bleibt bei `+0,04 s` (Fast) bzw. `+~7–8 s` (Slow) deutlich im Zeitbudget.

---

## 4. Falsifizierbare Kernhypothesen (`H1`–`H4`)

### `H1` — `AstLinter`-Dogfooding mit `--warn-unused-ignores` & `mypy_path`-Isolation
- **Beobachteter Ist-Befund:** `tests/test_lint.py:11–70` umgeht `qb_cubie.AstLinter` über rohes `subprocess.run`, setzt kein `--warn-unused-ignores` und scheitert ohne gesetztes `MYPYPATH=src` an `qb_cubie`-Importen in `tests/test_*.py`.
- **Hypothese & Ziel-Skizze (`Soll`):** Wenn `../../../../../../tests/test_lint.py` die drei Backends über `qb_cubie.AstLinter` mit `Ruff(select=("E4", "E7", "E9", "F"), isolated=True)`, `Pylint(disable=("all",), extra_args=(..., "--enable=unreachable", ...))` und `MyPy(warn_unreachable=True, check_untyped_defs=True, config_file=<mypy.ini mit mypy_path>, extra_args=("--warn-unused-ignores", "--show-column-numbers", "--no-pretty", f"--cache-dir=..."))` orchestriert (plus einem kombinierten Multi-Backend-`AstLinter(ruff, pylint, mypy)`-Check), werden alle 5 verifizierten toten `# type: ignore`-Kommentare ohne `MYPYPATH`-Umgebungsvariable zuverlässig erkannt.
- **Gegenhypothese / Risiko:** `MyPy._parse_stdout` könnte bei ungewöhnlichen `mypy`-Hinweisen (`note:` oder Plattformpfaden mit Windows-Laufwerksbuchstaben `C:\...`) scheitern, oder `mypy_path` im `config_file` könnte unter abweichendem `cwd` relativ falsch auflösen.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `pytest -o addopts= tests/test_lint.py` mit entferntem `MYPYPATH` aus `os.environ` in `PHASE_RED` nicht exakt die 3 `unused-ignore`-Diagnosen in `codecs.py:169, 178, 204` meldet oder in `PHASE_GREEN` nicht mit `0` Diagnosen besteht. *(Gegenmaßnahme: `mypy_path` immer als absoluter POSIX-Pfad `(PROJECT_ROOT / "src").as_posix()` schreiben.)*

### `H2` — `re.escape(excl)` eliminiert stillen *Vacuous Pass* auf `pyvenv.py`
- **Beobachteter Ist-Befund:** `MyPy._build_command` (`mypy.py:87`) und `Pylint._build_command` (`pylint.py:58`) betten `excl` unescaped in Regex-Muster ein, wodurch `DEFAULT_EXCLUDES` (`.venv`) `../../../../../../src/qb_cubie/core/arenas/pyvenv.py` still aus der Analyse ausschließt.
- **Hypothese & Ziel-Skizze (`Soll`):** Durch `re.escape(excl)` in `mypy.py:87` (`f"(?i){re.escape(excl)}"`) und `pylint.py:58` (`f".*{re.escape(excl)}.*"`) prüfen `AstLinter(MyPy(...))` und `AstLinter(Pylint(...))` Dateien wie `pyvenv.py` und `digit.py` vollständig, schließen aber `../../../../../../.venv` und `.git/` weiterhin zuverlässig aus — bei `0` Brüchen in `test_mypy_options.py`, `test_pylint_options.py` und `test_mypy.py`.
- **Gegenhypothese / Risiko:** Ein bestehender Consumer oder Test könnte absichtlich eine rohe Regex wie `excludes=["foo.*bar"]` übergeben haben und sich auf unescapte Regex-Auswertung verlassen.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn irgendein bestehender Test unter `../../../../../../tests/tests_core/tests_linters` nach dem `re.escape`-Fix rot wird oder eine defekte `pkg/pyvenv.py` / `pkg/digit.py` neben `pkg/.venv/ignored.py` von `AstLinter(MyPy(...))` bzw. `AstLinter(Pylint(...))` nicht exakt die Fehler aus `pyvenv.py` & `digit.py` (und `0` Fehler aus `.venv/`) meldet.

### `H3` — Zweistufige `SourceLinter`/`NoInlineSuppressionRule`-Policy ohne Fehlalarme
- **Beobachteter Ist-Befund:** `tests/test_*.py` hat nach Bereinigung der 2 toten `# type: ignore[arg-type]` exakt `0` Inline-Suppressions; `../../../../../../src/qb_cubie` hat 19 qualifizierte, technisch begründete Suppressions (`cloudpickle`/`loky`/`BLE001`/`S102`/`B010`/`F403`), aber `0` Blanket-Suppressions (`# type: ignore` ohne `[code]`, `# noqa` ohne `: CODE`) und `0` `pylint: disable`/`pyright: ignore`.
- **Hypothese & Ziel-Skizze (`Soll`):** `AstLinter(SourceLinter([NoInlineSuppressionRule()]))` auf `tests/test_*.py` und `AstLinter(SourceLinter([NoInlineSuppressionRule(patterns=SRC_FORBIDDEN_SUPPRESSIONS)]))` auf `../../../../../../src/qb_cubie` erzwingen strikte Suppression-Hygiene (inkl. sofortiger Erkennung neuer Blanket-Suppressions oder neuer Suppressions in Top-Level-Tests) in `< 0,05 s` ohne Fehlalarme.
- **Gegenhypothese / Risiko:** Ein zulässiger Kommentar wie `# type: ignore[import-untyped]  # reason` oder `# noqa: BLE001 -- reason` könnte fälschlich vom Blanket-Regex getroffen werden, oder ein `# type: ignore  # reason` (ohne `[code]`) könnte durchrutschen.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn der Blanket-Regex auch nur eine der 19 qualifizierten `../../../../../../src`-Suppressions fälschlich meldet ODER einen synthetischen Probe-String mit `# type: ignore`, `# type: ignore # lazy`, `# noqa`, `# pylint: disable=unreachable` bzw. `# pyright: ignore` nicht als `META-NO-INLINE-SUPPRESSION` abfängt. *(Verifiziert: `r"\btype\s*:\s*ignore\s*(?:$|#)"` und `r"\bnoqa\s*(?:$|#)"` trennen `# type: ignore[code]` / `# noqa: CODE` sauber von Blanket-Suppressions mit oder ohne Folgekommentar!)*

### `H4` — Laufzeit- & `PM1`-Stabilität
- **Beobachteter Ist-Befund:** Die Baseline von `../../../../../../tests/test_lint.py` liegt bei `7,92 s` (`slow`-Profil), der Prototyp auf `src/qb_cubie` + `5` Top-Level-Tests bei `~13,5 s` (+ ~2 s für Regressions-/Clean-Proben $\approx 15–16\text{ s}$); `SourceLinter` benötigt `0,041 s`.
- **Hypothese & Ziel-Skizze (`Soll`):** Im Fast-Profil (`pytest -m "not slow"`) wächst die Laufzeit um maximal `+0,05 s` (durch `@pytest.mark.fast` auf den stdlib-`SourceLinter`-Checks), im Slow-Profil um `+~8 s` (`\ll +60\text{ s}`), und `PHASE_GREEN` macht die komplette Suite bei **`0` Änderungen in `../../../../../../tests`** grün.
- **Gegenhypothese / Risiko:** Auf langsameren Windows-/macOS-CI-Runnern könnten 5 einzelne `Pylint`-Subprozesse über `tests/test_*.py` merklich länger dauern als auf Linux (`6,15 s`).
- **Objektives Falsifikationskriterium:** Widerlegt, wenn das Fast-Profil um `> +5 s` (geschweige denn `> +60 s`) wächst, `../../../../../../tests/test_lint.py` lokal über `30 s` liegt oder `PHASE_GREEN` irgendeinen Edit in `tests/**/*.py` erfordert.

---

## 5. Vier-Säulen-Meta-QA (vor dem Test-Freeze)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)
- **Geprüft:** Keine Überschneidung mit stillschweigendem Wegfall:
  1. `AstLinter` (`Ruff`, `Pylint`, `MyPy`) prüft Syntax, Importe, Typen, Reachability und tote `# type: ignore[...]` (`unused-ignore`).
  2. `SourceLinter([NoInlineSuppressionRule()])` prüft die davon orthogonale Policy gegen das Hinzufügen *neuer* Inline-Suppressions in `tests/test_*.py` (unabhängig davon, ob sie typmäßig „benutzt“ wären!) sowie gegen unqualifizierte Blanket-Suppressions / `pylint: disable` / `pyright: ignore` in `../../../../../../src/qb_cubie`.
  3. Clean-Proben (`test_linter_accepts_clean_source`) und Regressions-Proben (`test_linter_detects_regressions` mit `F821`, `W0101`, `unreachable`, `unused-ignore`, `META-NO-INLINE-SUPPRESSION`) werden getrennt ausgeführt — die positive Probe subsumiert niemals die negative Kalibrierung.

### Säule 2 — Prädikatenlogische Tautologien
- **Geprüft:** Keine `or`-Bedingungen in Abnahme-Assertions. Jeder Repo-Scan fordert strikt `assert diagnostics == []` (mit formatierter Ausgabe aller `LinterDiagnostic`-Felder `linter_name`, `file_path`, `line`, `rule_id`, `message` im Fehlerfall). Jede Regressions-Probe fordert konkret `expected_rule_id in {d.rule_id for d in diagnostics}` **und** `len(diagnostics) >= 1` sowie bei den `pyvenv.py`-Sonden explizit den Dateinamen `"pyvenv.py"` in den Funden und `"ignored.py"` nicht in den Funden.

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)
- **Entdeckter realer *Vacuous Pass* vorab neutralisiert:** Ohne `re.escape(excl)` in `MyPy`/`Pylint` wäre `../../../../../../src/qb_cubie/core/arenas/pyvenv.py` bei jedem `AstLinter`-Lauf still aus der Prüfmenge verschwunden (reiner *Vacuous Pass* auf dem wichtigsten Arena-Modul!).
- **Verpflichtende Nicht-Leerheits- & Kalibrierungs-Guards in `../../../../../../tests/test_lint.py`:**
  1. `top_level_test_files` prüft explizit `assert files` und `{"test_lint.py", "test_doc_frame.py", "test_doc_ensurance.py"}.issubset({p.name for p in files})`.
  2. `SRC_ROOT` prüft explizit `(SRC_ROOT / "core" / "arenas" / "pyvenv.py").is_file()`.
  3. `test_linter_detects_regressions` kalibriert **alle 4** Fehlerklassen (`Ruff/F821`, `Pylint/W0101`, `MyPy/unreachable`, `MyPy/unused-ignore`) sowie die `SourceLinter`-Regeln (strikt & Blanket-Guard) gegen realen Probe-Code.
  4. `test_ast_linter_checks_pyvenv_named_module_while_excluding_venv` (oder in `test_mypy_options.py` & `test_pylint_options.py`) verifiziert direkt an einer temporären `pkg/pyvenv.py` + `pkg/.venv/ignored.py`, dass `pyvenv.py` tatsächlich getroffen und `../../../../../../.venv` tatsächlich ausgeschlossen wird.

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-R7-01`–`M-R7-09`)

| ID | Mutant / plausibler Defekt | Betroffener Pfad | Deterministisch fehlschlagender Pflicht-Test (`PHASE_RED`) |
| :-: | :--- | :--- | :--- |
| **`M-R7-01`** | Tote `# type: ignore[import-untyped]` in `codecs.py:169, 178, 204` verbleiben | `../../../../../../src/qb_cubie/core/arenas/codecs.py` | `tests/test_lint.py::test_src_lint[mypy]` (`unused-ignore`) |
| **`M-R7-02`** | Tote `# type: ignore[arg-type]` in `../../../../../../tests/test_doc_frame.py` / `test_doc_ensurance.py` kehren zurück | `tests/test_*.py` | `tests/test_lint.py::test_top_level_tests_lint[mypy]` **und** `test_top_level_tests_have_no_inline_suppressions` |
| **`M-R7-03`** | `--warn-unused-ignores` wird versehentlich aus `MyPy(..., extra_args=...)` entfernt | `../../../../../../tests/test_lint.py` | `tests/test_lint.py::test_linter_detects_regressions[mypy-unused-ignore]` |
| **`M-R7-04`** | `MyPy._build_command` vergisst `re.escape(excl)` $\to$ `.venv` schließt `pyvenv.py` still aus | `src/qb_cubie/core/linters/mypy.py:87` | `tests/tests_core/tests_linters/test_mypy_options.py::test_mypy_escapes_default_dot_excludes_for_pyvenv_files` |
| **`M-R7-05`** | `Pylint._build_command` vergisst `re.escape(excl)` $\to$ `.venv` schließt `pyvenv.py` still aus | `src/qb_cubie/core/linters/pylint.py:58` | `tests/tests_core/tests_linters/test_pylint_options.py::test_pylint_escapes_default_dot_excludes_for_pyvenv_files` |
| **`M-R7-06`** | `MyPy` in `../../../../../../tests/test_lint.py` verlässt sich auf externes `MYPYPATH=src` statt `mypy_path` im `config_file` | `../../../../../../tests/test_lint.py` | `tests/test_lint.py::test_top_level_tests_lint[mypy]` (bei bereinigtem `MYPYPATH` via `monkeypatch.delenv("MYPYPATH", raising=False)`!) |
| **`M-R7-07`** | Neue unqualifizierte Blanket-Suppression (`# type: ignore`, `# noqa`) oder `# pylint: disable` in `../../../../../../src` | `src/qb_cubie/**/*.py` | `tests/test_lint.py::test_src_has_no_blanket_or_disallowed_suppressions` (+ Kalibrierungs-Probe) |
| **`M-R7-08`** | `AstLinter`-Multi-Backend-Orchestrierung liefert nicht die vereinigten Diagnosen von `Ruff`+`Pylint`+`MyPy` | `../../../../../../tests/test_lint.py` / `src/qb_cubie/core/linter.py` | `tests/test_lint.py::test_ast_linter_aggregates_all_configured_backends` (Probe mit `F821` + `W0101` + `unused-ignore`) |
| **`M-R7-09`** | Unreachable Code oder Ruff-Fehler (`E4/E7/E9/F`) schleicht sich in `../../../../../../src` oder `tests/test_*.py` ein | `../../../../../../src/qb_cubie`, `tests/test_*.py` | `test_src_lint[ruff|pylint|mypy]` & `test_top_level_tests_lint[ruff|pylint|mypy]` |

---

## 6. Entscheidungsmatrix (`E1`–`E5`) — *Consent-by-Exception*

Für den Folge-Run genügt **`EMPFEHLUNGEN: ALLE`** (oder gezielte Abweichung je ID):

| ID | Gestaltungsfrage | **Standard-Empfehlung** | Alternative(n) & Konsequenz bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | Umgang mit dem entdeckten `re.escape(excl)`-Bug in `MyPy` (`mypy.py:87`) & `Pylint` (`pylint.py:58`) | **Option A (Standard-Empfehlung): Direkt in `RUN-7` beheben** (`re.escape(excl)` in `mypy.py:87` & `pylint.py:58`, in `PHASE_RED` per `pyvenv.py`/`.venv`-Vertragstests in `test_mypy_options.py` & `test_pylint_options.py` abgesichert, Fix in `PHASE_GREEN`). | *Option B:* Workaround `keep_default_excludes=False` nur in `../../../../../../tests/test_lint.py` und Bug in `KNOWN_ISSUES.md` vertagen. **Risiko:** Lässt realen *Vacuous Pass* für alle Nutzer von `AstLinter` offen. |
| **`E2`** | Ziel-Architektur von `../../../../../../tests/test_lint.py` & `MYPYPATH`-Auflösung | **Option A (Standard-Empfehlung): Vollständige `AstLinter`-Migration** (`Ruff`, `Pylint`, `MyPy(..., warn_unreachable=True, check_untyped_defs=True, config_file=<mypy.ini mit mypy_path>, extra_args=("--warn-unused-ignores", ...))`) über `../../../../../../src/qb_cubie` **und** `sorted(TESTS_ROOT.glob("test_*.py"))`, `monkeypatch.delenv("MYPYPATH", raising=False)` zur Nachweisbarkeit der Unabhängigkeit, plus kombinierter `AstLinter(ruff, pylint, mypy)`-Aggregations-Probe und `0` direktem `subprocess.run`. | *Option B:* Weiterhin `MYPYPATH=src` via `monkeypatch.setenv` injizieren statt `mypy_path` im `config_file`. **Nachteil:** Verschleiert fehlende `config_file`-Autarkie. |
| **`E3`** | Zuschnitt der `SourceLinter`/`NoInlineSuppressionRule`-Prüfung | **Option A (Standard-Empfehlung): Zweistufige Policy via `AstLinter(SourceLinter([...]))`**: (1) strikt `NoInlineSuppressionRule()` auf `tests/test_*.py` (`0` Suppressions erlaubt), (2) Blanket-/Tool-Guard `NoInlineSuppressionRule(patterns=(r"\btype\s*:\s*ignore\s*(?:$\|#)", r"\bnoqa\s*(?:$\|#)", r"\bpylint\s*:\s*disable\b", r"\bpyright\s*:\s*ignore\b"))` auf `../../../../../../src/qb_cubie` (`0` Treffer), jeweils inkl. eigener Negativ-Kalibrierungsprobe. | *Option B:* `SourceLinter([NoInlineSuppressionRule()])` ausschließlich auf `tests/test_*.py`. **Nachteil:** Keine Abwehr gegen neue Blanket-`# type: ignore` oder `# pylint: disable` in `../../../../../../src`. |
| **`E4`** | `pytest`-Marker-Zuordnung & Laufzeit-Profil (`fast` vs. `slow`) | **Option A (Standard-Empfehlung):** `tests/conftest.py:26` bleibt unverändert (`test_lint.py` bleibt standardmäßig `slow`); die reinen stdlib-`SourceLinter`-Tests in `../../../../../../tests/test_lint.py` erhalten explizit `@pytest.mark.fast` (`+0,04 s` im Fast-Profil, sofortiger Schutz bei jedem lokalen `pytest`-Lauf). Die Subprozess-Linter-Tests laufen im `slow`-Profil (`~15–16 s` gesamt, `+~7–8 s` vs. Baseline). | *Option B:* Alle Tests in `../../../../../../tests/test_lint.py` geschlossen im `slow`-Profil belassen (`+0,00 s` im Fast-Profil). **Nachteil:** Neue Inline-Suppressions in `tests/test_*.py` fallen lokal erst bei `-m slow` auf. |
| **`E5`** | Umfang des `LIVING_DOCS`-Handoffs | **Option A (Standard-Empfehlung):** Synchronisation von `../../../../../dev/DEV-GUIDE_TGD-Workflow.md` (Knoten-Kommando-Matrix auf reales Lint-Gate inkl. `--warn-unused-ignores` & `tests/test_lint.py`), `docs/core/GUIDE_Linter.md` (Hinweis auf `re.escape` bei Regex-Excludes in `MyPy`/`Pylint`) sowie `CHANGELOG.md` (`[Unreleased]`). | *Option B:* Nur `DEV-GUIDE_TGD-Workflow.md` und `../../../../../../CHANGELOG.md`. **Nachteil:** `re.escape`-Verhalten der `MyPy`/`Pylint`-Excludes bliebe in `GUIDE_Linter.md` undokumentiert. |

---

## 7. `PM1`-reiner Ausführungsplan (`PHASE_RED` $\to$ `PHASE_GREEN` $\to$ `LIVING_DOCS`)

### 7.1 `PHASE_RED` — Test- & Gate-Schärfung (`Allowlist: tests/**/*.py`, `Denylist: src/, docs/`)

1. **F3-Test-Hygiene auf Top-Level-Tests:**
   - [`../../../../../../tests/test_doc_frame.py`](../../../../../../tests/test_doc_frame.py) Zeile `66`: totes `# type: ignore[arg-type]` entfernen.
   - [`../../../../../../tests/test_doc_ensurance.py`](../../../../../../tests/test_doc_ensurance.py) Zeile `39`: totes `# type: ignore[arg-type]` entfernen.
2. **Migration von [`../../../../../../tests/test_lint.py`](../../../../../../tests/test_lint.py) auf `qb_cubie.AstLinter` & `SourceLinter`:**
   - Rohes `subprocess.run` vollständig entfernen; ausschließlich öffentliche Top-Level-Exports (`from qb_cubie import AstLinter, LinterDiagnostic, MyPy, NoInlineSuppressionRule, Pylint, Ruff, SourceLinter`) verwenden.
   - Builder-Helper für isolierte `Ruff`, `Pylint` (`--rcfile=<empty>`, `--enable=unreachable`, `--reports=n`, `--score=n`, `--persistent=n`, `--jobs=1`, `monkeypatch.setenv("PYLINTHOME", ...)`) und `MyPy` (`warn_unreachable=True`, `check_untyped_defs=True`, `config_file=<mypy.ini mit mypy_path = src>`, `extra_args=("--warn-unused-ignores", "--show-column-numbers", "--no-pretty", f"--cache-dir=...")`).
   - Pflicht-Tests:
     - `test_src_lint[ruff|pylint|mypy]`: prüft `SRC_ROOT = PROJECT_ROOT / "src" / "qb_cubie"` (inkl. Nicht-Leerheits- & `pyvenv.py`-Existenz-Guard) mit `AstLinter(tool)`.
     - `test_top_level_tests_lint[ruff|pylint|mypy]`: prüft alle `sorted((PROJECT_ROOT / "tests").glob("test_*.py"))` mit `monkeypatch.delenv("MYPYPATH", raising=False)` und `AstLinter(tool)`.
     - `test_linter_detects_regressions`: kalibriert `Ruff/F821`, `Pylint/W0101`, `MyPy/unreachable` und `MyPy/unused-ignore`.
     - `test_linter_accepts_clean_source`: kalibriert sauberen Probe-Code für `Ruff`, `Pylint`, `MyPy`.
     - `test_ast_linter_aggregates_all_configured_backends`: echter kombinierter `AstLinter(ruff, pylint, mypy)`-Lauf auf einer Probe mit mehreren Defekten (`F821`, `W0101`, `unused-ignore`) $\to$ alle 3 `rule_id`s im Ergebnis.
     - `@pytest.mark.fast` `test_top_level_tests_have_no_inline_suppressions`: `AstLinter(SourceLinter([NoInlineSuppressionRule()]))` über alle `tests/test_*.py` $\to$ `[]`.
     - `@pytest.mark.fast` `test_src_has_no_blanket_or_disallowed_suppressions`: `AstLinter(SourceLinter([NoInlineSuppressionRule(patterns=SRC_FORBIDDEN_SUPPRESSIONS)]))` über `SRC_ROOT` $\to$ `[]`.
     - `@pytest.mark.fast` `test_source_linter_suppression_calibration`: verifiziert Erkennung verbotener Suppressions und Zulässigkeit qualifizierter `../../../../../../src`-Suppressions (`# type: ignore[import-untyped]`, `# noqa: BLE001 -- reason`).
3. **Adapter-Bug-Verträge (`E1`):**
   - [`../../../../../../tests/tests_core/tests_linters/test_mypy_options.py`](../../../../../../tests/tests_core/tests_linters/test_mypy_options.py): Vertragstest, dass `AstLinter(MyPy(...))` (mit `DEFAULT_EXCLUDES` inkl. `.venv`/`.git`) sowohl im CLI-Format `(?i)\.venv` / `(?i)\.git` escaped als auch real eine defekte `pkg/pyvenv.py` & `pkg/digit.py` prüft, während `pkg/.venv/ignored.py` ausgeschlossen bleibt.
   - [`../../../../../../tests/tests_core/tests_linters/test_pylint_options.py`](../../../../../../tests/tests_core/tests_linters/test_pylint_options.py): symmetrischer Vertragstest für `AstLinter(Pylint(...))` (`--ignore-paths=.*\.git.*,.*\.venv.*` + reale Prüfung von `pkg/pyvenv.py` & `pkg/digit.py` vs. Ausschluss von `pkg/.venv/ignored.py`).
4. **Erwartetes Red-Signal vor Freeze:**
   - **Deterministisch ROT:** `test_src_lint[mypy]` (`3× unused-ignore` in `codecs.py:169, 178, 204`), `test_top_level_tests_lint[mypy]` (via Import-Folge auf `codecs.py`), sowie die 2 neuen `re.escape`-Vertragstests in `test_mypy_options.py` und `test_pylint_options.py`.
   - **Deterministisch GRÜN:** `test_src_lint[ruff|pylint]`, `test_top_level_tests_lint[ruff|pylint]`, alle 3 `@pytest.mark.fast` `SourceLinter`-Tests, alle Regressions-/Clean-/Aggregations-Proben, `test_doc_frame.py`, `test_doc_ensurance.py`, sowie F3 (`ruff check` + `MYPYPATH=src mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores` auf den geänderten Testdateien ohne `codecs.py`-Follow-Fehler bzw. mit sauberem `../../../../../../tests`-Befund).

### 7.2 `PHASE_GREEN` — Minimaler Core-Fix unter Test-Freeze (`Allowlist: src/**/*.py`, `Denylist: tests/**/*.py, docs/`)

1. [`../../../../../../src/qb_cubie/core/arenas/codecs.py`](../../../../../../src/qb_cubie/core/arenas/codecs.py): Die **3** verifizierten toten `# type: ignore[import-untyped]`-Kommentare in den Zeilen **`169`** (`_serialize_payload`), **`178`** (`_register_modules`) und **`204`** (`_unregister_modules`) entfernen (Zeile **`155`** in `load` bleibt erhalten!).
2. [`../../../../../../src/qb_cubie/core/linters/mypy.py`](../../../../../../src/qb_cubie/core/linters/mypy.py): Zeile **`87`** von `cmd.extend(["--exclude", f"(?i){excl}"])` auf `cmd.extend(["--exclude", f"(?i){re.escape(excl)}"])` ändern (`re` ist bereits in Z. `5` importiert).
3. [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py): `import re` ergänzen und Zeile **`58`** von `patterns = [f".*{excl}.*" for excl in sorted(self._excludes)]` auf `patterns = [f".*{re.escape(excl)}.*" for excl in sorted(self._excludes)]` ändern.
4. **Abnahme:** `pytest -q -m "not slow"`, `pytest -q -o addopts= tests/test_lint.py`, `pytest -q tests/tests_core/tests_linters/test_mypy_options.py tests/tests_core/tests_linters/test_pylint_options.py tests/tests_core/tests_linters/test_mypy.py`, `pytest -q tests/test_styleguide.py` komplett **GRÜN** bei **`0` Diff in `tests/**/*.py`** und **`0` Diff in `../../../../..`** (`PM1 = 0`, `PM3 = 0`, `0` `GREEN_AUDIT`!).

### 7.3 `LIVING_DOCS`-Handoff (`Allowlist: docs/**/*.md, CHANGELOG.md`, `Denylist: src/, tests/`)

| Zieldatei | Exakte Stelle | Erforderliche Synchronisation |
| :--- | :--- | :--- |
| [`../../../../../dev/DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) | Abschnitt 1, Tabelle Z. `43–44` (`PHASE_RED` & `PHASE_GREEN`) sowie Z. `55` (F3) | Statische Prüfer auf das reale Lint-Gate angleichen: `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores ...` sowie Verweis auf `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py` (statt nur manuellem `ruff`/`pylint`/`mypy` ohne `--warn-unused-ignores`). |
| [`../../../../../core/GUIDE_Linter.md`](../../../../../core/GUIDE_Linter.md) | Abschnitte `Pylint` (Z. `140`) & `MyPy` (Z. `172–177`) | Präzisieren, dass `excludes` in `MyPy` (`--exclude (?i)<escaped>`) und `Pylint` (`--ignore-paths=.*<escaped>.*`) automatisch per `re.escape` vor Regex-Kollisionen (wie `.venv` vs. `pyvenv.py`) geschützt werden. |
| [`../../../../../../CHANGELOG.md`](../../../../../../CHANGELOG.md) | `## [Unreleased]` (`Changed` / `Fixed` / `Documentation`) | `RUN-7` (`E8` / `M4` / `H-G2`) knapp dokumentieren: `../../../../../../tests/test_lint.py`-Eigen-Dogfooding auf `AstLinter` + `--warn-unused-ignores` + `tests/test_*.py` + `SourceLinter`, Bereinigung der 5 toten `# type: ignore`-Zeilen, `re.escape(excl)`-Fix in `MyPy`/`Pylint`. |
| [`../../../../../GUIDE_Quality-Assurance.md`](../../../../../GUIDE_Quality-Assurance.md) | *(Prüfung abgeschlossen)* | Kein Widerspruch festgestellt — `0` Änderungsbedarf. |

---

## 8. Verifikationstabelle (`HYPOTHESIS`-Abnahme)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight (`PM5`)** | `git status --short && git log -n 1 --oneline` | `HEAD = f7441c2a` (`RUN-6`); nur erwartete Laufartefakte unter `` |
| **Ist-Vermessung Linter & Laufzeiten** | Read-only-Proben (`mypy`, `ruff`, `pylint`, `AstLinter`, `SourceLinter`, `pytest -o addopts= tests/test_lint.py --durations=0`) | `5` tote `# type: ignore` verifiziert (`codecs.py:169,178,204`, `test_doc_ensurance.py:39`, `test_doc_frame.py:66`); `re.escape`-Bug auf `pyvenv.py` live reproduziert; Baseline `7,92 s` |
| **DocFrame-Sync (2× idempotent)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-7.md` | 1. & 2. Lauf: `Updated 0 file(s); all frames up to date.` (Exit `0`) |
| **DocFrame-Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-7.md --format text` | `OK` (Exit `0`, `0` Diagnosen) |
| **DocEnsurance-Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-7.md --format text` | `OK` (Exit `0`, `0` Diagnosen) |
| **Schreibgrenze** | `git status --short` | Ausschließlich `` neu + unveränderte Run-Artefakte; `0` Diff in `../../../../../../src`, `tests/`, `scripts/`, produktiven `docs/` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verwandte Referenzen (`RUN-7`):**
- [RUN-7 Ticket](RUN-7.md)
- [Knoten-Handbuch `NODE_HYPOTHESIS`](../../../../../tgd/NODE_HYPOTHESIS.md)
- [TGD-Workflow-Profil `DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- [Leitfaden für Agenten-Berichte (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md)
- [Linter-Handbuch `GUIDE_Linter.md`](../../../../../core/GUIDE_Linter.md)
<!-- /qb:frame -->
