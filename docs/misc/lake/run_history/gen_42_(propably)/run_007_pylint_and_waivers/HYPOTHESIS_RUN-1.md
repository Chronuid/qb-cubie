<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothesen (`RUN-1`): `Pylint`-Pfadauflösung unter `PYTHONPATH` (IDE-vs.-CLI-Parität)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~13:35 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/misc/runs/run_007_pylint_and_waivers/RUN-1.md`, `src/qb_cubie/core/linters/pylint.py`, `src/qb_cubie/core/linters/mypy.py`, `src/qb_cubie/core/linters/ruff.py`, `src/qb_cubie/core/linter.py`, `tests/tests_core/tests_linters/test_pylint_options.py`, `tests/tests_core/tests_linters/test_pylint_analysis_integrity.py`, `tests/tests_core/tests_linters/test_linter_ast.py`, `tests/tests_core/tests_linters/test_linter_excludes.py`, `tests/test_styleguide.py`, `tests/test_lint.py`, `docs/core/GUIDE_Linter.md`, `KNOWN_ISSUES.md`, `pylint 4.1.3` (`pylint/lint/expand_modules.py`) & `astroid` (`astroid/modutils.py`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `d1ab4ac7`)
- **Git-Log:** `d1ab4ac7` ("docs(runs): add RUN-007 for Pylint IDE parity and central lint waivers")

---

```text
Modus:      Modus A — Pre-Red-Entwurf (Stützrad 2: NODE_HYPOTHESIS.md)
Run / Ziel: run_007_pylint_and_waivers/RUN-1 (Pylint IDE-vs.-CLI-Pfadparität unter PYTHONPATH)
Scope:      Rein lesende Ursachenanalyse + falsifizierbarer Lösungsentwurf ausschließlich in
            docs/misc/runs/run_007_pylint_and_waivers/HYPOTHESIS_RUN-1.md
            (0 Änderungen in src/, tests/ und versionierten docs/).
Pre-Flight: git status --short -> ausschließlich ?? docs/misc/runs/run_007_pylint_and_waivers/
            (Klasse 2), 0 Klasse-3-Altlasten; HEAD = d1ab4ac7.
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

**Scope:** Modus A (*Pre-Red-Entwurf* gemäß [`NODE_HYPOTHESIS.md`](../../../../../tgd/NODE_HYPOTHESIS.md)) für [`RUN-1.md`](RUN-1.md). Alle Beobachtungen wurden auf `HEAD = d1ab4ac7` mit `pylint 4.1.3` direkt am Bestand und über isolierte Subprozess-Proben verifiziert; `../../../../../../src`, `tests/` und versionierte `docs/` blieben unverändert (`0` Diff).

**Kernbefunde & Empfehlungen:**

1. **Verifizierter Root Cause (`[FAKT]`):** Beide IDE-Fehler (`test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` und `docs/core/GUIDE_Linter.md:75`) wurden 1:1 mit absolutem `PYTHONPATH="$PWD/tests"` reproduziert. Ursache ist ein Zusammenspiel aus `Pylint._execute_subprocess()` (`cmd.append(str(target))`) und `pylint/lint/expand_modules.py:86-154`: Endet der übergebene Pfad auf `.` oder `..`, zerlegt Pylint `modname` in leere Segmente `["", ""]` bzw. `["", "", ""]`. `astroid.modutils.file_info_from_modpath(...)` findet daraufhin jede beliebige `__init__.py` direkt auf `PYTHONPATH`/`sys.path` (z. B. PyCharm `helpers/pycharm/__init__.py` oder `../../../../../../tests/__init__.py`), stuft das Arbeitsverzeichnis fälschlich als Nicht-Namespace-Paket ein und bricht mit `F0010` (`Unable to load file __init__.py`) ab.
2. **Bevorzugtes Makro-Konzept (`Konzept A`, Beschlüsse `E1`–`E3`):** Gezielte lexikalische Normalisierung ausschließlich für Dot-Segment-Ziele (`target.name in ("", "..")`) mittels `os.path.abspath(target)` über einen reinen Hilfsfunktionseinzeiler `_normalize_pylint_target(target: Path) -> str` in [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py).
3. **Warum `Path.absolute()`, `Path.resolve()` und `PYTHONPATH`-Bereinigung ausscheiden (`[FAKT]` / `[BLOCKER]`):**
   - `Path.absolute()` kollabiert `..` nicht (`Path("..").absolute()` endet weiterhin auf `..`).
   - `Path.resolve()` löst Symlinks auf und **bricht empirisch nachgewiesen** sowohl `--ignore-paths` auf Symlink-Ordnern (`.venv -> my_real_code`: `0` $\to$ `3` Befunde!) als auch `LinterDiagnostic.file_path` für Symlink-Dateien (`linked.py` $\to$ `/tmp/.../external_dir/ext.py`).
   - Eine Manipulation von `PYTHONPATH` via `subprocess.run(..., env=...)` kollidiert hart (`TypeError`) mit den bestehenden Mock-Signaturen in `test_pylint_options.py:42` und `test_pylint_analysis_integrity.py:28` und bricht bei vollständigem Entfernen legitime `PYTHONPATH`-Imports (`E0401`).
4. **Entscheidungsreife Übergabe (`E1`–`E5`):** Alle fünf offenen Fragen tragen eindeutig markierte Standard-Empfehlungen für `EMPFEHLUNGEN: ALLE` inkl. Vier-Säulen-Meta-QA, 7-Mutanten-Matrix (`M-R1-01`–`M-R1-07`), konkreten `PHASE_RED`-Testverträgen und minimalem `PHASE_GREEN`-Umsetzungsschnitt (~6 Zeilen in `pylint.py`).

---

## 1. Empirische Reproduktion & Ursachenanalyse (`U0`)

### 1.1 1:1-Reproduktion beider Fehler auf `HEAD` (`d1ab4ac7`)

| Prüffall | Kommando | Beobachtetes Ist-Ergebnis (`[FAKT]`) |
| :--- | :--- | :--- |
| **Kontrolle (relatives `PYTHONPATH=tests`)** | `PYTHONPATH=tests .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py -k test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` | `1 passed` — **wichtige Falle für `PHASE_RED`:** Weil Test und `DocEnsurance` via `chdir` in ein temporäres Arbeitsverzeichnis wechseln, zeigt ein *relatives* `PYTHONPATH=tests` ins Leere und erzeugt einen *Vacuous Pass*! |
| **Repro 1 (`pytest`, absolutes `PYTHONPATH`)** | `PYTHONPATH="$PWD/tests" .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py -k test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` | `FAILED` — `AssertionError: assert {'__init__.py'} == {'pyvenv.py', 'xgit.py', 'xvenv.py'}` (`F0010` auf `__init__.py` beim ersten Schleifenziel `Path(".")`) |
| **Repro 2 (`DocEnsurance`, absolutes `PYTHONPATH`)** | `PYTHONPATH="$PWD/tests" .venv/bin/python -m qb_cubie docensurance check docs/core/GUIDE_Linter.md --format text` | Exit `1` — `[DOC-OUT] .../docs/core/GUIDE_Linter.md:75: Output mismatch: expected "0 ['W0611']", got "1 ['F0010']".` |

### 1.2 Zeilenexakte Ursachenkette in `pylint 4.1.3` / `astroid` (`[FAKT]`)

In [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py) übergibt `Pylint._execute_subprocess()` (`L105-L112`) jedes `Path`-Ziel roh als `str(target)` an `pylint`. In `pylint/lint/expand_modules.py` (`L85-L155`) läuft daraufhin folgende Kette ab:

1. **Basename-Fallback (`L86`, `L101-L112`):** Für ein existierendes Verzeichnis ohne `__init__.py` (wie `workspace` beim Ziel `Path(".")`, `Path("..")`, `Path("sub/..")` oder sogar beim absoluten Pfad `Path("/abs/sub/..")`) wirft `modutils.modpath_from_file(something, ...)` einen `ImportError`. Pylint fällt auf `modname = os.path.splitext(os.path.basename(something))[0]` zurück (`"."` bzw. `".."`) und setzt `filepath = os.path.normpath(os.path.join(something, "__init__.py"))` (z. B. `"__init__.py"` oder `"../__init__.py"` — eine Datei, die im Zielverzeichnis **nicht existiert**).
2. **Leere Modul-Segmente (`L126-L130`):** `modparts = (modname or something).split(".")` ergibt `["", ""]` für `"."` bzw. `["", "", ""]` für `".."`. Pylint ruft anschließend `modutils.file_info_from_modpath(modparts, path=[".", module_package_path, *sys.path])` auf.
3. **Fehl-Match gegen `PYTHONPATH` (`L135-L147`):** `astroid.modutils._spec_from_modpath` prüft für jeden Eintrag in `path`, ob `<entry>/__init__.py` existiert. Enthält `PYTHONPATH` (oder `sys.path`) irgendein Verzeichnis mit eigener `__init__.py` (etwa PyCharms `helpers/pycharm/__init__.py` oder `$PWD/tests/__init__.py`), liefert Astroid ein reguläres `ModuleSpec` statt eines `ImportError`:
   - `is_namespace` wird fälschlich `False` (statt `True` im `except ImportError`-Pfad `L133`), `is_directory` wird `False`.
   - Pylint registriert das nicht-existente `filepath = "__init__.py"` als explizites Argument (`isarg = True`).
   - `modutils.get_module_files(..., list_all=False)` liefert für ein Verzeichnis ohne eigene `__init__.py` keine Untermodule.
   - Beim Parsen von `"__init__.py"` bricht Pylint mit genau einem fatalen Befund **`F0010`** (`parse-error`: `Unable to load file __init__.py`) ab.

### 1.3 Empirische Randfall-Vermessung (Subprozess-Proben mit `pylint 4.1.3`)

Alle kritischen Pfad- und Symlink-Konstellationen wurden direkt gegen `pylint 4.1.3` mit vergiftetem `PYTHONPATH` (`poison_pkg/__init__.py` + `poison_pkg/json_like/__init__.py`) sowie optionalem legitimem `PYTHONPATH` (`legit_src/mylib/helper.py`) vermessen:

| Probe | Eingabe / Konstellation | Roh (`str(target)`) | `os.path.abspath(target)` | `target.resolve()` | Bewertung |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P1** | `Path(".")` in `ws` mit `.venv/bad.py` & `a.py` | `F0010` (`__init__.py`) | `W0101` (`path: "a.py"`), `.venv` ignoriert | `W0101` (`path: "a.py"`), `.venv` ignoriert | `abspath` behebt `F0010` und bewahrt relative Ausgabe `a.py`. |
| **P2** | `Path("..")` aus `ws/sub` | `F0010` (`../__init__.py`) | `W0101` (`path: "/.../ws/a.py"`) | `W0101` (`path: "/.../ws/a.py"`) | `Path.absolute()` scheitert (`".../sub/.."` behält `..`); `abspath` kollabiert sauber. |
| **P3** | `Path("sub/..")` & absolutes `Path("/.../ws/sub/..")` | `F0010` (`__init__.py`) | `W0101` (`path: "a.py"`) | `W0101` (`path: "a.py"`) | **Wichtiger Befund:** Auch ein *absoluter* Pfad mit Endsegment `..` löst `F0010` aus! |
| **P4** | Relatives `Path("project")` (wie `test_linter_ast.py:228`) | `E0001` (`path: "project/src/bad_cache.py"`) | `E0001` (`path: "project/src/bad_cache.py"`) | `E0001` (`path: "project/src/bad_cache.py"`) | Bleibt unter Konzept A sogar unverändert als `"project"` im CLI-Aufruf. |
| **P5** | Symlink-Verzeichnis `.venv -> my_real_code` mit `--ignore-paths=.*[.]venv.*` | `[]` (ignoriert) | `[]` (ignoriert) | **3 Befunde** (`my_real_code/a.py` — **Exclude umgangen!**) | **Falsifiziert `Path.resolve()`!** |
| **P6** | Symlink-Datei `linked.py -> external_dir/ext.py` | `path: "linked.py"` | `path: "linked.py"` | `path: "/.../external_dir/ext.py"` (**Pfad umgeschrieben!**) | **Falsifiziert `Path.resolve()`!** |
| **P7** | Symlink-Pfad `sym_nested/..` (`sym_nested -> ext_parent/nested`) | `F0010` (`__init__.py`) | lexikalisch `ws` (`a.py`) | physisch `ext_parent` (`ext_top.py`) | Bekannter POSIX-Unterschied zwischen lexikalischem `abspath` und physischem `resolve`. |
| **P8** | Nicht-existentes `Path("missing/sub.py")` | `F0001` (`path: "missing/sub.py"`) | `F0001` (`path: "missing/sub.py"`) | `F0001` (`path: "missing/sub.py"`) | Bleibt unter Konzept A unverändert als `"missing/sub.py"`. |
| **P9** | Leeres Verzeichnis `empty_ws` mit `Path(".")` | `F0010` (`__init__.py`) | `[]` (Exit `0`) | `[]` (Exit `0`) | `abspath` stellt sauberes `[]` wieder her. |
| **P10** | Legitimes `PYTHONPATH=legit_src` + `poison_pkg`, `from mylib.helper import VALUE` | `F0010` (mit `poison`), `E0401` (bei gelöschtem `PYTHONPATH`) | `W0101`, **kein `E0401`** | `W0101`, **kein `E0401`** | `PYTHONPATH` bleibt intakt; Imports werden weiter aufgelöst. |
| **P11** | Verzeichnis ohne `__init__.py`, dessen eigener Name einem Paket auf `PYTHONPATH`/Stdlib gleicht (`email/`, `json_like/`) | `F0010` (`email/__init__.py`) | `F0010` (`/.../email/__init__.py`) | `F0010` (`/.../email/__init__.py`) | **Upstream-Pylint-Grenze:** Tritt unabhängig von Dot-Pfaden auf (siehe `H4` & `E5`). |
| **P12** | `Path("../sibling")` & `Path(".other")` (ohne Namenskollision auf `PYTHONPATH`) | `W0101` (grün) | `W0101` (grün) | `W0101` (grün) | Nicht-Dot-Endsegmente sind nicht von der `["", ""]`-Falle betroffen. |

**Nachbar-Adapter (`Ruff`, `MyPy`, `CstLinter`, `SourceLinter`):** Weder [`ruff.py`](../../../../../../src/qb_cubie/core/linters/ruff.py) noch [`mypy.py`](../../../../../../src/qb_cubie/core/linters/mypy.py) nutzen `astroid.modutils` zur Dot-Pfad-Expansion und sind unter identischem vergiftetem `PYTHONPATH` nicht betroffen (`[FAKT]`). `CstLinter` und `SourceLinter` traversieren das Dateisystem direkt über `service_core.workspace.crawl_files`.

---

## 2. Konkurrierende Makro-Konzepte (A vs. B vs. C)

### Übersicht der Alternativen

- **Konzept A — Gezielte lexikalische Dot-Segment-Normalisierung via `os.path.abspath` *(Minimal-invasiv, Symlink- & Mock-schonend)*:**
  In `../../../../../../src/qb_cubie/core/linters/pylint.py` ergänzt ein reiner Modul-Helfer `_normalize_pylint_target(target: Path) -> str` die Zielaufbereitung in `Pylint._execute_subprocess()`:
  ```text
  def _normalize_pylint_target(target: Path) -> str:
      """Normalize dot-segment targets lexically so Pylint does not resolve them via sys.path."""
      if target.name in ("", ".."):
          return os.path.abspath(target)
      return str(target)
  ```
  Prüfung der Pfad-Abdeckung (POSIX & Windows, empirisch gegen `PurePosixPath` und `PureWindowsPath` verifiziert):
  - `Path(".")`, `Path("./")`, `Path("./.")`, `Path("")` $\to$ `name == ""` $\to$ `os.path.abspath(target)` = aktuelles Arbeitsverzeichnis.
  - `Path("..")`, `Path("../")`, `Path("../..")`, `Path("sub/..")`, `Path("/abs/sub/..")`, `PureWindowsPath("C:\\foo\\..")`, `PureWindowsPath("C:..")` $\to$ `name == ".."` $\to$ `os.path.abspath(target)` (kollabiert `..` vollständig).
  - `PureWindowsPath("C:.")` $\to$ `name == ""` $\to$ `os.path.abspath(target)`.
  - `Path("/")`, `PureWindowsPath("C:\\")` $\to$ `name == ""` $\to$ `os.path.abspath` ist ein exakter No-op (`"/"` bzw. `"C:\\"`).
  - Alle übrigen `Path`-Ziele (`Path("project")`, `Path("src/app.py")`, `Path("../sibling")`, `Path(".venv")`, `Path("linked.py")`, `Path("missing/sub.py")`) bleiben **bit-identisch** `str(target)`.

- **Konzept B — Unbedingte Pfad-Normalisierung für alle `Path`-Ziele (`B1`: `os.path.abspath` / `B2`: `Path.resolve()`):**
  - `B1` ruft für jedes `isinstance(target, Path)` immer `os.path.abspath(target)` auf. Das funktioniert für die bestehenden Tests (weil `test_pylint_options.py` bereits absolute `tmp_path`-Ziele nutzt und Pylint in `test_linter_ast.py:228` Ausgabe-Pfade relativiert), verändert aber unnötig das CLI-Argument `cmd[-1]` für alle relativen Nicht-Dot-Ziele (inkl. Fehlermeldungen `RuntimeError("Command: ...")` und künftiger Mock-Tests) — ohne einen einzigen zusätzlichen Bug gegenüber Konzept A zu beheben.
  - `B2` (`target.resolve()`) ist durch Probe **P5** (Exclude-Bypass auf Symlink-`.venv`) und **P6** (verfälschter `file_path` für Symlink-Datei) **direkt falsifiziert**.

- **Konzept C — `PYTHONPATH`-Bereinigung im Subprozess (`C1`: isoliert / `C2`: kombiniert mit A):**
  - Erstellt eine bereinigte Umgebungskopie und übergibt `env=...` an `subprocess.run(...)`.
  - **`[BLOCKER]` Direkte Gate-Kollision:** Sowohl `tests/tests_core/tests_linters/test_pylint_options.py:42` (`simulated_pylint_process`) als auch `tests/tests_core/tests_linters/test_pylint_analysis_integrity.py:28` (`process_result`) monkeypatchen `qb_cubie.core.linters.pylint.subprocess.run` mit fester Signatur `(cmd, *, input=None, text, capture_output, encoding=None, errors=None)` ohne `env`-Parameter. Jede Übergabe von `env=` sprengt sofort über 20 bestehende Tests mit `TypeError` — bei eingefrorenen `tests/**/*.py` in `PHASE_GREEN` ein harter Blocker.
  - **`[RISIKO]` Semantische Nebenwirkungen:** Vollständiges Löschen von `PYTHONPATH` erzeugt `E0401`-Importfehler (Probe **P10**); selektives Filtern von Einträgen mit Root-`__init__.py` greift nicht gegen `.pth`-Dateien/`sitecustomize` und verhindert dennoch keine Kollisionen mit Unterpaketen (wie `/repo/tests/__init__.py` bei `PYTHONPATH=/repo`).

- **Verworfenes Nebenkonzept D (`--recursive=y` erzwingen):**
  Bricht bestehende exakte CLI-Flag-Assertions in `test_pylint_options.py:240-245,277,343` und verändert Pylints Modulbenennung in Unterordnern ohne `__init__.py` (`sub` statt `nested.sub`).

### Vergleichende Entscheidungsmatrix der Makro-Konzepte

| Kriterium | Konzept A *(Dot-Segment `abspath`)* | Konzept B1 *(immer `abspath`)* | Konzept B2 *(immer `resolve`)* | Konzept C *(`PYTHONPATH`-Filter)* |
| :--- | :---: | :---: | :---: | :---: |
| Behebt `Path(".")`, `Path("..")`, `sub/..`, `/abs/sub/..` unter `PYTHONPATH` | **Ja** | **Ja** | **Ja** | Teilweise (nicht `.pth`) |
| Bewahrt Symlink-Excludes (`P5`) & Symlink-`file_path` (`P6`) | **Ja** | **Ja** | **Nein `[BLOCKER]`** | **Ja** |
| Kompatibel mit eingefrorenen `subprocess.run`-Mocks (`PHASE_GREEN`) | **Ja (`0` Diff)** | **Ja** | **Ja** | **Nein `[BLOCKER]`** |
| Bewahrt legitime `PYTHONPATH`-Imports (`P10`, kein `E0401`) | **Ja** | **Ja** | **Ja** | Riskant / **Nein** |
| Bewahrt `cmd[-1]` für relative Nicht-Dot-Pfade (`Path("project")`, `missing/sub.py`) | **Ja** | Nein | Nein | **Ja** |
| Code-Fußabdruck (`Style-Guide`: `FUNCTION_LIMIT=20`) | ~4 Zeilen | ~1 Zeile | ~1 Zeile | ~12–20 Zeilen |
| **Gesamturteil** | **Standard-Empfehlung** | Unterlegen (unnötiger Blast-Radius) | **Verworfen (falsifiziert)** | **Verworfen (Gate-Kollision)** |

---

## 3. Falsifizierbare Arbeitshypothesen (`H1`–`H4`)

### Hypothese `H1` — Deterministische Beseitigung von `F0010` für alle Dot-Segment-Ziele
- **Beobachteter Ist-Befund:** Unter `PYTHONPATH="$PWD/tests"` liefern `Path(".")`, `Path("..")`, `Path("sub/..")` und `Path("/abs/sub/..")` mit `Pylint.check(...)` einen einzelnen fatalen Befund `F0010` (`path: "__init__.py"` bzw. `"../__init__.py"`).
- **Hypothese & Ziel-Skizze (`Soll`):** Normalisiert `Pylint._execute_subprocess()` jedes `Path`-Ziel mit `target.name in ("", "..")` lexikalisch über `os.path.abspath(target)`, verschwindet `F0010` für sämtliche relativen und absoluten Dot-Segment-Ziele vollständig; sowohl `test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` als auch `docensurance check docs/core/GUIDE_Linter.md` laufen unter vergiftetem `PYTHONPATH` identisch zu CLI-Läufen grün.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Auf Windows könnte `Path("C:.")` oder ein gemischter Pfad mit abschließendem Backslash von `target.name in ("", "..")` nicht erfasst werden, oder Pylint könnte den normalisierten Pfad im Fehlerfall anders formatieren.
- **Objektives Falsifikationskriterium:** `H1` ist widerlegt, wenn mindestens eines der Ziele `Path(".")`, `Path("./")`, `Path("..")`, `Path("sub/..")` oder `workspace / "sub" / ".."` unter absolutem vergiftetem `PYTHONPATH` (Verzeichnis mit `__init__.py`) weiterhin `F0010` liefert oder `GUIDE_Linter.md:75` unter `PYTHONPATH="$PWD/tests"` fehlschlägt.

### Hypothese `H2` — Überlegenheit von `os.path.abspath()` gegenüber `Path.absolute()` und `Path.resolve()`
- **Beobachteter Ist-Befund:** `Path("..").absolute()` behält das abschließende `..`-Segment; `Path.resolve()` umgeht `--ignore-paths` bei Symlink-`.venv` (Probe **P5**) und überschreibt `file_path` bei Symlink-Dateien (Probe **P6**).
- **Hypothese & Ziel-Skizze (`Soll`):** `os.path.abspath(target)` (angewandt ausschließlich bei `target.name in ("", "..")`) löst alle Dot-Segmente lexikalisch auf, ohne Dateisystem-Symlinks zu verfolgen oder bestehende Symlink-Excludes und `file_path`-Werte zu verändern.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Bei einem expliziten Pfad der Form `Path("sym_dir/..")`, bei dem `sym_dir` selbst ein Symlink in einen anderen Verzeichnisbaum ist, liefert lexikalisches `os.path.abspath` das übergeordnete Verzeichnis des Symlinks (statt des Symlink-Ziels, Probe **P7**).
- **Objektives Falsifikationskriterium:** `H2` ist widerlegt, wenn (a) `os.path.abspath` ein Dot-Segment (`.`, `..`) nicht eliminiert, (b) ein Symlink-`.venv` unter `--ignore-paths=.*[.]venv.*` wieder geprüft wird, oder (c) eine Symlink-Datei `linked.py` ihren relativen `file_path` verliert.

### Hypothese `H3` — Vollständige Vertragsparität für bestehende Schnittstellen, Excludes & `PYTHONPATH`-Imports
- **Beobachteter Ist-Befund:** Bestehende Tests prüfen u. a. `Path("project")` $\to$ `file_path == "project/src/bad_cache.py"` (`test_linter_ast.py:228`), `--ignore-paths` mit Einzelzeichen-Präfixen (`xvenv.py`, `xgit.py`, `pyvenv.py`), `str`-Stdin-Eingaben, `F0001` bei fehlenden Pfaden und strikte `subprocess.run`-Mock-Signaturen.
- **Hypothese & Ziel-Skizze (`Soll`):** Konzept A bewahrt alle bestehenden `LinterDiagnostic.file_path`-, Exclude-, Stdin-, Fehler- und Mock-Verträge sowie legitime `PYTHONPATH`-Imports (`E0401`-frei) ohne eine einzige Anpassung an bestehenden Tests.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Wenn `os.path.abspath(Path("."))` einen Pfad liefert, der selbst ein Exclude-Muster (z. B. ein übergeordnetes Verzeichnis namens `.venv`) im absoluten Präfix enthält, würde Pylints `--ignore-paths=.*[.]venv.*` das gesamte Projekt ignorieren!
  - **Bewertung dieses Risikos (`[RISIKO H3-1]`):** Tritt *nur* auf, wenn das getestete Projekt *innerhalb* eines Ordners liegt, der selbst `.venv`, `.git` oder `__pycache__` heißt — exakt dasselbe Verhalten, das `AstLinter(Pylint()).check()` (welches bereits heute `Path.cwd()` als absoluten Pfad übergibt!) und `linter.check(workspace)` schon jetzt zeigen. Damit entsteht **keine neue Regression**, sondern exakte Parität zwischen `check(Path("."))` und `check()` / `check(Path.cwd())`.
- **Objektives Falsifikationskriterium:** `H3` ist widerlegt, wenn ein einziger bestehender Test unter `../../../../../../tests/tests_core/tests_linters` oder `tests/test_lint.py` bricht oder ein legitimer `PYTHONPATH`-Import bei `check(Path("."))` einen `E0401`-Befund erzeugt.

### Hypothese `H4` — Klare Abgrenzung der verbleibenden Upstream-Pylint-Grenze
- **Beobachteter Ist-Befund:** Probe **P11** zeigt, dass Pylint `4.1.3` bei einem Verzeichnis *ohne* `__init__.py`, dessen eigener Verzeichnisname einem Paket auf `sys.path`/`PYTHONPATH` gleicht (z. B. `email/` oder `json_like/`), selbst bei absolutem Pfad weiterhin `F0010` wirft.
- **Hypothese & Ziel-Skizze (`Soll`):** Dieser seltene Namenskollisions-Randfall liegt in `pylint/lint/expand_modules.py` selbst und lässt sich ohne globale `--recursive=y`-Semantikänderung oder Eingriff in Pylints Modul-Resolver nicht sauber im Adapter wegmaskieren; er gehört transparent in [`GUIDE_Linter.md`](../../../../../core/GUIDE_Linter.md) dokumentiert (Beschluss `E5`), statt durch fragile Workarounds im Adapter verdeckt zu werden.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein temporäres Arbeitsverzeichnis in Tests oder `DocEnsurance` könnte zufällig wie ein Stdlib- oder Repo-Paket heißen (z. B. `tests` oder `json`).
- **Objektives Falsifikationskriterium:** `H4` ist widerlegt, wenn `pytest` (`tmp_path`) oder `DocEnsurance` (`TempFS`) regulär Verzeichnisnamen erzeugen, die mit `sys.path`-Paketen kollidieren und dadurch reale CI-/IDE-Fehler verursachen.

---

## 4. Vier-Säulen-Meta-QA (vor `PHASE_RED`-Freeze)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)
- Jeder neue Regressionstest trennt positive Soll-Diagnosen (exakte Menge der erwarteten Dateien und `rule_id == "W0101"`) explizit von den negativen Verbotsprüfungen (`"F0010" not in rule_ids`, `"__init__.py" not in diagnosed_files`, ausgeschlossene `.venv`- und `.git`-Dateien nicht enthalten).
- Beim Symlink-Exclude-Test (`.venv -> my_real_code`) wird eine zweite fehlerhafte Datei (`visible.py`) außerhalb von `.venv` angelegt, sodass `diagnosed_files == {"visible.py"}` positiv prüft, dass Pylint wirklich gelaufen ist, während das Verbot `"ignored_via_symlink.py" not in diagnosed_files` eigenständig gegen einen `resolve()`-Bypass schützt.

### Säule 2 — Prädikatenlogische Tautologien
- Keine `or`-Tautologien oder weichen Teilmengenprüfungen (`set.issubset` ohne Längen-/Exaktabgleich) in den neuen Verträgen.
- Alle Vergleiche nutzen exakte Gleichheit (`diagnosed_files == {...}`, `all(d.rule_id == "W0101" for d in diagnostics)`, exakte `calls`-Listen bei Mock-Tests).

### Säule 3 — Schutz gegen *Vacuous Passes* (`0pos/Kneg`)
Drei konkrete *Vacuous-Pass*-Fallen wurden empirisch identifiziert und vorab entschärft:
1. **Relatives `PYTHONPATH` nach `chdir` (empirisch beobachtet in §1.1!):** Ein relatives `PYTHONPATH=tests` wird nach `monkeypatch.chdir(workspace)` ungültig und führt zu einem trügerisch grünen Test. **Pflicht in `PHASE_RED`:** Vergiftetes Verzeichnis `poison_dir = tmp_path / "poison_pkg"` mit `poison_dir / "__init__.py"` anlegen und **absolut** als `str(poison_dir)` (bzw. `os.pathsep.join([str(poison_dir), str(legit_src)])`) in `PYTHONPATH` setzen.
2. **Leere Diagnosemenge als Schein-Erfolg:** Kein Test darf allein `diagnostics == []` als Erfolg werten, wenn Pylint wegen fehlerhafter Pfadauflösung gar keine Datei gescannt hat. Jedes Zielverzeichnis enthält mindestens eine positiv detektierbare Datei (`UNREACHABLE_SOURCE` $\to$ `W0101`).
3. **Verifizierter Rot-Zustand vor Freeze:** Jeder neue Integrationstest muss in `PHASE_RED` gegen das unveränderte `../../../../../../src/qb_cubie/core/linters/pylint.py` deterministisch mit `F0010` / `AssertionError` fehlschlagen (ausgenommen reine Schutz-Kontrollen gegen Regressionen wie `M-R1-03`/`M-R1-04`, die bereits grün sind und Mutanten in `PHASE_GREEN` sperren — im `PHASE_RED`-Protokoll sauber getrennt ausweisen!).

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-R1-01`–`M-R1-07`)

| Mutanten-ID | Kernfehler / Defekt-Hypothese | Deterministisch tötender Prüfvertrag (`PHASE_RED` / Gate) | Status auf `HEAD` (`d1ab4ac7`) |
| :--- | :--- | :--- | :--- |
| **`M-R1-01`** | `Pylint._execute_subprocess()` übergibt `str(Path("."))` unverändert $\to$ `F0010` auf `__init__.py` unter vergiftetem `PYTHONPATH` | `test_pylint_dot_target_ignores_poisoned_pythonpath_with_init` (`Path(".")`, `Path("./")`, `.venv`/`.git` + `pyvenv.py`, `xvenv.py`, `xgit.py`, absolutes `PYTHONPATH=poison_dir`) | **Deterministisch ROT (`F0010`)** |
| **`M-R1-02`** | Fix nutzt `Path.absolute()` statt `os.path.abspath()` oder behandelt nur `Path(".")`, nicht aber `Path("..")`, `Path("sub/..")` und absolutes `workspace / "sub" / ".."` | `test_pylint_parent_and_nested_dotdot_targets_ignore_poisoned_pythonpath` (prüft `Path("..")` aus `sub`, `Path("sub/..")` aus `workspace` und `(workspace / "sub" / "..")` unter vergiftetem `PYTHONPATH`) | **Deterministisch ROT (`F0010`)** |
| **`M-R1-03`** | Fix nutzt `target.resolve()` statt lexikalischem `os.path.abspath()`, wodurch Symlink-Excludes (`.venv -> real_dir`) umgangen und Symlink-`file_path` umgeschrieben werden | `test_pylint_preserves_symlink_excludes_and_file_path` (Symlink `.venv -> real_dir` bleibt unter `--ignore-paths` ausgeschlossen bei positiver Kontroll-Datei; Symlink-Datei `linked.py` behält `file_path == "linked.py"`) | **Grün (Regressions-Wächter gegen `resolve()`)** |
| **`M-R1-04`** | Fix leert oder beschneidet `PYTHONPATH` über `subprocess.run(..., env=...)` $\to$ bricht legitime `PYTHONPATH`-Imports (`E0401`) und bestehende Mocks | `test_pylint_dot_target_preserves_legitimate_pythonpath_imports` (`PYTHONPATH = poison_dir + pathsep + legit_src`, Modul importiert aus `legit_src` mit `--enable=unreachable,import-error` $\to$ `W0101`, kein `E0401`) + bestehende `simulated_pylint_process`-Mocks | **Deterministisch ROT (`F0010`)** |
| **`M-R1-05`** | Normalisierung verändert unnötig reguläre relative Nicht-Dot-Pfade (`Path("src/app.py")`, `Path("missing/sub.py")`) oder `str`-Stdin-Ziele im CLI-Aufruf | `test_pylint_command_normalizes_only_dot_segment_targets` (Mock-Vertrag über `simulated_pylint_process`: `Path(".")`, `Path("..")`, `Path("sub/..")`, `tmp_path / "sub" / ".."` $\to$ `os.path.abspath(...)`; `Path("src/app.py")`, `Path("missing/sub.py")`, `CLEAN_SOURCE` unverändert) | **Deterministisch ROT (für Dot-Ziele)** |
| **`M-R1-06`** | Normalisierung bricht `F0001`-Vertrag auf nicht-existenten Pfaden oder relative `file_path`-Erwartungen (`a.py` bei `Path(".")`) | `test_pylint_dot_target_ignores_poisoned_pythonpath_with_init` prüft zusätzlich `Path(diag.file_path).as_posix() in {"pyvenv.py", "xvenv.py", "xgit.py"}` (relativ zum `cwd`!), ergänzt um Kontrolle `Pylint.check(Path("missing_file.py"))` $\to$ `F0001` | **Deterministisch ROT (für `Path(".")`)** |
| **`M-R1-07`** | `docs/core/GUIDE_Linter.md:75` schlägt unter vergiftetem `PYTHONPATH` weiterhin fehl | Verifikations-Gate in `PHASE_GREEN` & `LIVING_DOCS`: `PYTHONPATH="$PWD/tests" .venv/bin/python -m qb_cubie docensurance check docs/core/GUIDE_Linter.md --format text` (Exit `0`, `OK`) | **Deterministisch ROT (`F0010`)** |

---

## 5. Gate-Kollisions- & Generalisierungsprobe

| Gate / Prüfbereich | Prüfung gegen Konzept A (`_normalize_pylint_target` + `os.path.abspath`) | Ergebnis |
| :--- | :--- | :--- |
| **`../../../../../../tests/test_styleguide.py`** | `pylint.py`: `125` $\to$ `~131` Zeilen (`MODULE_LIMIT = 500`); `_normalize_pylint_target`: `3` Body-Zeilen + einzeiliger Docstring; `_execute_subprocess`: `6` Body-Zeilen (`FUNCTION_LIMIT = 20`). | **Keine Kollision** |
| **`../../../../../../tests/test_lint.py`** (`Ruff`, `Pylint`, `MyPy --warn-unused-ignores`, `NoInlineSuppressionRule`) | Einziger neuer Import: `import os` (Stdlib); strikt typisiert `(target: Path) -> str`; `0` Inline-Suppressions. | **Keine Kollision** |
| **Eingefrorene `subprocess.run`-Mocks** (`test_pylint_options.py:42`, `test_pylint_analysis_integrity.py:28`) | Unveränderte `subprocess.run`-Argumente (kein `env=`), unveränderte `_build_command`-Flags, unveränderte `tmp_path`-Testziele. | **Keine Kollision** |
| **Bestehende Pfad-Verträge** (`test_linter_ast.py:228`, `test_linter_excludes.py`) | `Path("project")` bleibt `"project"` (`file_path == "project/src/bad_cache.py"`); `tmp_path` bleibt unverändert. | **Keine Kollision** |
| **Multi-Platform-CI** (`linux`, `darwin`, `win32`; Python `3.13` & `3.14`) | `os.path.abspath` & `Path.name` sind reine Stdlib ohne plattformabhängige Zweige; im Symlink-Test in `PHASE_RED` `OSError`/`NotImplementedError` beim Anlegen von Symlinks (z. B. Windows ohne Developer Mode) sauber via `pytest.skip` abfangen. | **Plattformkompatibel** |
| **Generalisierungsprobe** | Betrifft `Path(".")`, `Path("./")`, `Path("")`, `Path("..")`, `Path("../..")`, `Path("sub/..")`, `Path("/abs/sub/..")` sowie alle Aufrufer (`Pylint.check`, `AstLinter(Pylint()).check`, `DocEnsurance`-Snippets, `EBT`-Arenen) einheitlich an genau einer Stelle (`_execute_subprocess`). | **Generalisiert (SSOT)** |

---

## 6. Entscheidungsmatrix (`E1`–`E5`, *Consent-by-Exception*)

Für den Übergang in `PHASE_RED` genügt gemäß [`RUN-1.md`](RUN-1.md) die Freigabe **`EMPFEHLUNGEN: ALLE`** (optional ergänzt um explizite Abweichungen zu einzelnen IDs):

| ID | Offene Gestaltungsfrage | Optionen | Eindeutige Standard-Empfehlung & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Lösungsmechanismus** (Pfad-Normalisierung vs. `PYTHONPATH`-Filter vs. Kombination) | (a) Gezielte Pfad-Normalisierung (`Konzept A`)<br/>(b) Unbedingte Pfad-Normalisierung (`Konzept B1`/`B2`)<br/>(c) `PYTHONPATH`-Filter via `env=` (`Konzept C`) | **Empfehlung (Standard):** **(a) Konzept A — gezielte Pfad-Normalisierung in `Pylint._execute_subprocess()` ohne `env=`-Manipulation.**<br/>*Bei Abweichung zu (c):* Bestehende Mock-Fixtures in `test_pylint_options.py` & `test_pylint_analysis_integrity.py` müssten vor `PHASE_GREEN` angepasst werden, und `PYTHONPATH`-Imports bergen `E0401`-Risiko. |
| **`E2`** | **Normalisierungs-Funktion** | (a) `os.path.abspath(target)` (lexikalisch, symlink-schonend)<br/>(b) `target.resolve()` (physisch, löst Symlinks auf)<br/>(c) `target.absolute()` (kollabiert `..` nicht) | **Empfehlung (Standard):** **(a) `os.path.abspath(target)`.**<br/>*Bei Abweichung zu (b):* Verletzung der Symlink-Verträge (Probe **P5**/**P6**). *Bei Abweichung zu (c):* `Path("..")` und `Path("sub/..")` bleiben kaputt (`M-R1-02`). |
| **`E3`** | **Auslösebedingung der Normalisierung** | (a) Nur Dot-Segment-Endungen (`target.name in ("", "..")`)<br/>(b) Unbedingt für alle `Path`-Ziele | **Empfehlung (Standard):** **(a) Nur Dot-Segment-Endungen (`target.name in ("", "..")`).**<br/>*Bei Abweichung zu (b):* Reguläre relative Ziele (`Path("src/app.py")`, `Path("missing/sub.py")`) erscheinen in `cmd` und `RuntimeError`-Logs als absolute Pfade; erfordert Anpassung von `M-R1-05`. |
| **`E4`** | **Ablage & Zuschnitt der `PHASE_RED`-Tests** | (a) Erweiterung von `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py`<br/>(b) Neue separate Testdatei `test_pylint_path_resolution.py` | **Empfehlung (Standard):** **(a) Direkte Erweiterung von `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py`** (bereits `pytestmark = pytest.mark.linter`, teilt `UNREACHABLE_SOURCE`, `CLEAN_SOURCE` und `simulated_pylint_process`).<br/>*Bei Abweichung zu (b):* Duplizierung der Mock-Fixture nötig, kein fachlicher Mehrwert. |
| **`E5`** | **`LIVING_DOCS`-Umfang (`GUIDE_Linter.md` & `../../../../../../KNOWN_ISSUES.md`)** | (a) Kurzer Absatz in `../../../../../core/GUIDE_Linter.md` (Abschnitt 1.4: Dot-Pfad-Normalisierung + Hinweis auf Upstream-Pylint-Namenskollision `P11`); kein Eintrag in `KNOWN_ISSUES.md`<br/>(b) Keine Doku-Änderung<br/>(c) Zusätzlich Eintrag in `KNOWN_ISSUES.md` | **Empfehlung (Standard):** **(a) Präziser Hinweis in `../../../../../core/GUIDE_Linter.md` (Abschnitt 1.4), kein neuer Eintrag in `KNOWN_ISSUES.md`.**<br/>*Begründung:* Der Bug selbst wird behoben (kein offener Bug für `../../../../../../KNOWN_ISSUES.md`), während `GUIDE_Linter.md` bereits in Abschnitt 1.4 exakt das Pylint-Pfadverhalten (`_escape_pylint_path_pattern`) erklärt — dort fügt sich der kurze Hinweis zu `_normalize_pylint_target` und der Upstream-Grenze nahtlos ein. |

---

## 7. Konkreter Hand-off-Zuschnitt für `PHASE_RED` & `PHASE_GREEN`

### 7.1 `PHASE_RED`-Testverträge (Allowlist: ausschließlich `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py`)

Auf Basis von `EMPFEHLUNGEN: ALLE` implementiert `PHASE_RED` exakt fünf fokussierte Testfunktionen am Ende von [`../../../../../../tests/tests_core/tests_linters/test_pylint_options.py`](../../../../../../tests/tests_core/tests_linters/test_pylint_options.py) (F3-konform ohne Inline-Suppressions):

1. `test_pylint_command_normalizes_only_dot_segment_targets(simulated_pylint_process, tmp_path, monkeypatch)` *(tötet `M-R1-05`)*:
   - Wechselt via `monkeypatch.chdir(workspace)` in `workspace = tmp_path / "workspace"`.
   - Prüft über `simulated_pylint_process(0, "[]")`, dass `Path(".")`, `Path("./")`, `Path("..")`, `Path("sub/..")` und `workspace / "sub" / ".."` exakt als `os.path.abspath(target)` übergeben werden, während `Path("src/app.py")`, `Path("missing/sub.py")`, `workspace / "clean.py"` und `CLEAN_SOURCE` unverändert bleiben.
2. `test_pylint_dot_target_ignores_poisoned_pythonpath_with_init(tmp_path, monkeypatch)` *(tötet `M-R1-01`, `M-R1-06`)*:
   - Erzeugt `poison_dir = tmp_path / "poison_pkg"` mit `(poison_dir / "__init__.py").write_text("", encoding="utf-8")` und setzt `monkeypatch.setenv("PYTHONPATH", str(poison_dir))` (absoluter Pfad!) sowie `PYLINTHOME`.
   - Baut `workspace` mit `.venv/ignored.py`, `.git/ignored_git.py`, `pyvenv.py`, `xvenv.py`, `xgit.py` (`UNREACHABLE_SOURCE`) und `monkeypatch.chdir(workspace)`.
   - Prüft für `Path(".")` und `Path("./")`: `diagnosed_files == {"pyvenv.py", "xvenv.py", "xgit.py"}`, alle `rule_id == "W0101"`, kein `F0010`, kein `__init__.py`, relative `file_path`-Werte (`{Path(d.file_path).as_posix() for d in diagnostics} == {"pyvenv.py", "xvenv.py", "xgit.py"}`).
   - Ergänzt Kontrolle auf nicht-existenten Pfad `Path("missing_file.py")` $\to$ `F0001` (kein Crash, kein leeres `[]`).
3. `test_pylint_parent_and_nested_dotdot_targets_ignore_poisoned_pythonpath(tmp_path, monkeypatch)` *(tötet `M-R1-02`)*:
   - Nutzt dasselbe absolute vergiftete `PYTHONPATH` + `workspace` mit `sub/`-Unterordner, `.venv/ignored.py`, `a.py` (`UNREACHABLE_SOURCE`).
   - Prüft:
     - `Path("..")` mit `chdir(workspace / "sub")` $\to$ `{"a.py"}` (`W0101`, kein `F0010`, kein `ignored.py`).
     - `Path("sub/..")` und `workspace / "sub" / ".."` mit `chdir(workspace)` $\to$ `{"a.py"}` (`W0101`, kein `F0010`, kein `ignored.py`).
4. `test_pylint_dot_target_preserves_legitimate_pythonpath_imports(tmp_path, monkeypatch)` *(tötet `M-R1-04`)*:
   - Erzeugt `poison_dir/__init__.py` **und** `legit_src/mylib/__init__.py` + `legit_src/mylib/helper.py` (`VALUE = 1`).
   - Setzt `PYTHONPATH = os.pathsep.join([str(poison_dir), str(legit_src)])`.
   - Prüft `workspace/app.py` (`from mylib.helper import VALUE` + `UNREACHABLE_SOURCE`) über `Pylint(disable=("all",), extra_args=("--enable=unreachable,import-error", "--reports=n", "--score=n", "--persistent=n", "--jobs=1")).check(Path("."))`: genau `1` Diagnose `W0101` auf `app.py`, **kein `E0401`** und **kein `F0010`**.
5. `test_pylint_preserves_symlink_excludes_and_file_path(tmp_path, monkeypatch)` *(tötet `M-R1-03`)*:
   - Legt `real_excluded/hidden.py` (`UNREACHABLE_SOURCE`), `external/ext.py` (`UNREACHABLE_SOURCE`), `workspace/visible.py` (`UNREACHABLE_SOURCE`), Symlink `workspace/.venv -> real_excluded` und Symlink `workspace/linked.py -> external/ext.py` an (bei `OSError`/`NotImplementedError` durch fehlende Symlink-Rechte sauber `pytest.skip`).
   - Prüft mit vergiftetem `PYTHONPATH` und `chdir(workspace)`:
     - `AstLinter(Pylint(...)).check(Path(".venv"))` liefert `[]` (Symlink-Exclude nicht durch `resolve()` umgangen).
     - `AstLinter(Pylint(...)).check(Path("linked.py"))` liefert genau `W0101` mit `Path(diag.file_path).as_posix() == "linked.py"` (nicht `ext.py`).
     - Positiv-Kontrolle `AstLinter(Pylint(...)).check(Path("."))` findet `visible.py` und `linked.py`, aber **nicht** `hidden.py`.

### 7.2 `PHASE_GREEN`-Umsetzungsschnitt (Allowlist: ausschließlich `../../../../../../src/qb_cubie/core/linters/pylint.py`)

Minimaler, schreibgrenzen-reiner Eingriff in [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py):
1. `import os` ergänzen.
2. Hilfsfunktion `_normalize_pylint_target(target: Path) -> str` neben `_escape_pylint_path_pattern` einfügen (`if target.name in ("", ".."): return os.path.abspath(target)` / `return str(target)`).
3. In `Pylint._execute_subprocess()` Zeile 111 `cmd.append(str(target))` durch `cmd.append(_normalize_pylint_target(target))` ersetzen.
4. Vollständige Abnahme gemäß [`DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) **plus** expliziter IDE-Paritätsprobe unter vergiftetem `PYTHONPATH`:
   - `PYTHONPATH="$PWD/tests" .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py`
   - `PYTHONPATH="$PWD/tests" .venv/bin/python -m qb_cubie docensurance check docs/core/GUIDE_Linter.md --format text`

---

## 8. Verifikations- & Schreibgrenzen-Protokoll (`HYPOTHESIS`)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight-Triage** | `git status --short && git log -n 1 --oneline` | `?? docs/misc/runs/run_007_pylint_and_waivers/` (`HEAD = d1ab4ac7`, `0` Klasse-3-Altlasten) |
| **Repro 1 (`pytest`)** | `PYTHONPATH="$PWD/tests" .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py -k test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` | `FAILED` (`assert {'__init__.py'} == {'pyvenv.py', 'xgit.py', 'xvenv.py'}`) — 1:1 bestätigt |
| **Repro 2 (`DocEnsurance`)** | `PYTHONPATH="$PWD/tests" .venv/bin/python -m qb_cubie docensurance check docs/core/GUIDE_Linter.md --format text` | `[DOC-OUT] .../GUIDE_Linter.md:75: expected "0 ['W0611']", got "1 ['F0010']"` — 1:1 bestätigt |
| **Randfall-Proben (`P1`–`P12`)** | Isolierte Python-Subprozess-Proben gegen `pylint 4.1.3` (`.`, `..`, `sub/..`, `/abs/sub/..`, Symlinks, fehlende Pfade, legitimes `PYTHONPATH`, `PurePosixPath`/`PureWindowsPath`) | Vollständig vermessen; `Path.resolve()`, `Path.absolute()`, `env=`-Manipulation und `--recursive=y` empirisch widerlegt bzw. abgegrenzt |
| **Berichts-Sync (`DocFrame`, 2×)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_007_pylint_and_waivers/HYPOTHESIS_RUN-1.md` | Idempotent (`Updated 0 file(s)` im 2. Lauf; nach Erstellung verifiziert) |
| **Berichts-Check (`DocFrame` & `DocEnsurance`)** | `docframe check` & `docensurance check` auf `HYPOTHESIS_RUN-1.md --format text` | `0` Fehler / `OK` (nach Erstellung verifiziert) |
| **Schreibgrenze (Denylist = `0`)** | `git status --short` | Ausschließlich unversioniertes `` (`0` Diff in `src/`, `tests/`, versionierten `docs/`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[RUN-1](RUN-1.md) • [Knoten: HYPOTHESIS](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [Linter-Handbuch](../../../../../core/GUIDE_Linter.md)
<!-- /qb:frame -->
