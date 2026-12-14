<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Analyse: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 14. Dezember 2026, ~05:18 (CET)
- **Synthesebasis:** `docs/misc/runs/WORKSPACE-004/RUN-004-1_ANALYSIS.md`, `docs/misc/runs/RUN-004.md`, `src/qb_cubie/core/linters/mypy.py`, `src/qb_cubie/core/linters/pylint.py`, `src/qb_cubie/core/linters/ruff.py`, `src/qb_cubie/core/linters/waivers.py`, `src/qb_cubie/core/linter.py`, `tests/tests_core/tests_linters/test_mypy*.py`, `tests/tests_core/tests_linters/test_linter_excludes.py`, `pyproject.toml`, installierte Pakete (`.venv`: `mypy 2.4.1`, `pylint 4.1.3`, `ruff 0.17.4`) sowie lokaler `pytest`-Baseline-Lauf
- **Stand:** qb-cubie (`v0.1.6`, Branch `main`, Commit `e9ffc25b`)
- **Git-Log:** `e9ffc25b` ("Tried to create an inspect-ci script to work around an observed 'silent exit with no output'-defect from  in .")

---

```text
Knoten:   NODE_ANALYSIS (rein lesende Ist-Vermessung; 0 Änderungen an src/, tests/ und produktiven docs/)
Zyklus:   RUN-004-1 — Defekt A (MyPy Cross-Drive-Crash auf Windows)
Auftrag:  Evidenzbasierte Ursachenanalyse, Beantwortung der 3 Leitfragen inkl. Geschwister-Linter-Check (E3)
          und Konflikt-Inventar am bestehenden Prüfsystem.
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[BLOCKER]` `[FAKT]` Exakte Crash-Kette in `mypy 2.4.1` bestätigt:** `MyPy._execute_subprocess` (`src/qb_cubie/core/linters/mypy.py:132-139`) ruft `subprocess.run` ohne `cwd` auf, während `AstLinter` die `DEFAULT_EXCLUDES` (`.venv`, `__pycache__`, `.git`) als `--exclude`-Flags einspeist (`mypy.py:85-87`). In `mypy 2.4.1` ruft `mypy/find_sources.py:121` → `mypy/modulefinder.py:682` (`matches_exclude`) ungeprüft `os.path.relpath(subpath)` gegen `os.getcwd()` auf (anders als `mypy/fscache.py:121-125`, das Laufwerkswechsel per `os.path.splitdrive` abfängt). Auf `windows-2022` (`cwd` auf `D:\a\qb-cubie\qb-cubie`, `tmp_path` auf `C:\Users\runneradmin\...`) wirft `ntpath.relpath` `ValueError: path is on mount 'C:', start on mount 'D:'` → Exit-Code `2` → `RuntimeError` in `mypy.py:145`.
2. **`[RISIKO]` `[FAKT]` Unbedingtes `cwd`-Setzen für alle `Path`-Ziele hat fünf belegte Seiteneffekte:** Empirisch an `.venv` (`mypy 2.4.1`) und am Codebestand gemessen, würde ein pauschales `cwd = target` / `target.parent` (a) relative `--config-file`-Pfade brechen, (b) relative Pfade in opaken `extra_args` umlenken, (c) MyPys `pyproject.toml`-Auto-Discovery (`mypy/config_parser.py:285-314`) verändern, (d) `LinterDiagnostic.file_path` von absolut auf relativ kürzen (`mypy/errors.py:543-548`) und damit `waivers.py:198-213` stören sowie (e) bestehende `subprocess.run`-Mocks in `test_mypy_options.py:41-54` und `test_mypy_analysis_integrity.py:22-26` (kein `cwd`-Parameter) brechen.
3. **`[HYPOTHESE]` Minimal-invasiver Lösungsraum für `NODE_HYPOTHESIS`:** `cwd` nur bei echtem **Laufwerkswechsel** (`splitdrive(abs_target) != splitdrive(cwd)`, case-insensitiv) auf das existierende Zielverzeichnis (`target` bei Verzeichnis, `target.parent` bei Datei, `None` falls nicht existent) umschalten; dabei relative `config_file`-Pfade vorab absolutieren und die `file_path`-Auflösung (z. B. `--show-absolute-path` im Cross-Drive-Fall) gegen `waivers.py` absichern.
4. **`[HINWEIS]` `[FAKT]` Geschwister-Adapter (`E3`) frei von analogem Cross-Drive-Risiko:** Weder `Pylint` (`4.1.3`, `expand_modules.py` ohne `os.path.relpath`, Regex-Match direkt auf Pfadstrings) noch `Ruff` (`0.17.4`, natives Rust-Binary mit `--extend-exclude`) noch `CstLinter`/`SourceLinter` (`crawl_files` relativ zu `root`) zeigen ein Cross-Drive-`relpath`-Risiko. Alle drei liefen in CI Run `48002644099` auf `windows-2022` gegen `tmp_path` (`C:`) grün durch (`test_linter_excludes.py`). **Keine Scope-Ausweitung nötig.**
5. **`[HINWEIS]` `[FAKT]` Deterministische Testbarkeit auf Linux + ehrliche Evidenzlücke:** Durch einen injizierbaren/pure Drive-Vergleich (nutzbar mit `ntpath.splitdrive` aus der Python-Stdlib auch unter Linux) lässt sich der gesamte Cross-Drive-Vertrag deterministisch auf Linux testen; die native `windows-2022`-Ausführung (inkl. Step `8` `slow`) bleibt bis zum Maintainer-Push als explizite **Evidenzlücke** ausgewiesen.

---

## 1. Scope & Pre-Flight-Befund (`[FAKT]`)

- **Scope:** Rein lesende Bestandsaufnahme für `RUN-004-1` (`NODE_ANALYSIS`). Es wurden **0** Dateien unter `src/`, `tests/` oder produktiven `docs/` verändert.
- **Pre-Flight (`git status --short && git log -n 1 --oneline`):**
  - `HEAD`: `e9ffc25b` auf Branch `main` (`qb-cubie v0.1.6` gemäß `pyproject.toml:7`).
  - Untracked Dateien: ausschließlich `docs/misc/runs/RUN-004.md` und `docs/misc/runs/WORKSPACE-004/` (Klasse 1/2, keine Klasse-3-Altlasten).
- **Lokale Test-Baseline (Linux, Python `3.13.12`):**
  - `tests/tests_core/tests_linters/test_mypy.py`, `test_mypy_options.py`, `test_mypy_analysis_integrity.py`, `test_mypy_process_status.py` → **`93 passed, 3 deselected in 4.06s`** (die 3 abgewählten Tests sind `slow`-markiert).

---

## 2. Ist-Vermessung der Fehlerursache (`[FAKT]`)

### 2.1 Betroffener Code-Pfad in `qb-cubie`

| Komponente | Fundstelle | Beobachtetes Ist-Verhalten (`[FAKT]`) |
| :--- | :--- | :--- |
| `DEFAULT_EXCLUDES` | `src/qb_cubie/core/linter.py:149` | `DEFAULT_EXCLUDES: Final = [".venv", "__pycache__", ".git"]` |
| Exclude-Propagation | `src/qb_cubie/core/linter.py:279-283` | `AstLinter._propagate_excludes()` registriert `DEFAULT_EXCLUDES` auf allen orchestrierten Lintern bei `keep_default_excludes=True`. |
| CLI-Bau `MyPy` | `src/qb_cubie/core/linters/mypy.py:81-89` | Hängt bei `self._excludes` und `isinstance(target, Path)` für jeden sortierten Eintrag `["--exclude", f"(?i){re.escape(excl)}"]` an. |
| Optionen `MyPy` | `src/qb_cubie/core/linters/mypy.py:91-102` | Übergibt `--config-file` mit unverändertem `self._config_file` (`str(value)` aus `_validate_config_file`, `:19-27`). |
| Subprozess-Aufruf | `src/qb_cubie/core/linters/mypy.py:132-139` | `MyPy._execute_subprocess` ruft `subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace")` **ohne `cwd`** auf. |
| Exit-Code-Guard | `src/qb_cubie/core/linters/mypy.py:141-145` | Akzeptiert nur `0` oder `1`; Exit-Code `2` wirft `RuntimeError: Linter 'Mypy' failed with exit code 2: Invalid process status.`. |
| Auslösender Test | `tests/tests_core/tests_linters/test_mypy_options.py:526-551` | `test_mypy_escapes_default_dot_excludes_for_pyvenv_files` ruft `AstLinter(MyPy(warn_unreachable=True, extra_args=(f"--cache-dir={tmp_path / 'mypy-cache'}",))).check(pkg)` direkt im Pytest-Prozess gegen `pkg = tmp_path / "pkg"` auf. |

### 2.2 Verifizierte Crash-Stelle in `mypy 2.4.1` (`.venv`)

Die direkte Inspektion der in `.venv` installierten `mypy 2.4.1`-Quellen bestätigt den CI-Traceback aus Run `48002644099` zeilengenau:

- `mypy/find_sources.py:110-126` (`SourceFinder.find_sources_in_dir`): Ruft in Zeile `121` für jeden Verzeichniseintrag `matches_exclude(subpath, self.exclude, self.fscache, self.verbosity >= 2)` auf.
- `mypy/modulefinder.py:677-684` (`matches_exclude`):
  ```text
  def matches_exclude(subpath: str, excludes: list[str], fscache: FileSystemCache, verbose: bool) -> bool:
      if not excludes:
          return False
      subpath_str = os.path.relpath(subpath).replace(os.sep, "/")
  ```
- Gegenbeleg im selben Upstream-Projekt (`mypy/fscache.py:121-127`): Dort prüft MyPy selbst explizit vor `os.path.relpath(path)`:
  ```text
  # skip if on a different drive
  current_drive, _ = os.path.splitdrive(os.getcwd())
  drive, _ = os.path.splitdrive(path)
  if drive != current_drive:
      return False
  ```
- **Warum die älteren `test_mypy.py`-Tests auf Windows nicht abstürzten (`[FAKT]`):** `test_mypy_cross_module_inference` (`test_mypy.py:50-72`) und `test_mypy_ignores_venv_directory` (`test_mypy.py:89-106`) laufen in einer `PyVenv`-Arena (`tests/.arenas/empty_venv`), die `cwd` auf das temporäre Arena-Verzeichnis (auf `C:`) setzt und relative Ziele (`Path("src")`, `Path(".")`) übergibt — Ziel und `cwd` liegen dort auf demselben Laufwerk.

---

## 3. Beantwortung der drei Leitfragen

### Leitfrage 1: `cwd`-Strategie für `Path`-Ziele und Seiteneffekt-Matrix

**Fragestellung:** *Welches `cwd` soll `MyPy._execute_subprocess` für `Path`-Ziele verwenden (Verzeichnis vs. Datei, immer vs. nur bei Laufwerkswechsel), und welche Seiteneffekte entstehen dabei auf relative `config_file`-Pfade, `extra_args` (z. B. relative `--cache-dir`), `pyproject.toml`-Auto-Discovery von MyPy sowie relative vs. absolute `LinterDiagnostic.file_path`-Ausgaben?*

#### 3.1 Ziel-Auflösung (Verzeichnis vs. Datei vs. nicht-existent)

- **Existierendes Verzeichnis (`target.is_dir()`):** `cwd = target` (bzw. `os.path.abspath(target)`).
- **Existierende Datei oder nicht-Verzeichnis mit existierendem Elternverzeichnis (`target.parent.is_dir()`):** `cwd = target.parent` (bzw. `Path(os.path.abspath(target)).parent`).
- **Weder `target` noch `target.parent` existiert:** `cwd = None` (nicht setzen!), da `subprocess.run(..., cwd=nonexistent)` sonst bereits vor dem Prozessstart einen `FileNotFoundError` wirft, statt MyPy seinen regulären Exit-Code-2-Diagnosefehler melden zu lassen. (Bei nicht-existentem Ziel erreicht MyPy `find_sources_in_dir` ohnehin nicht.)
- **`str`-Ziele (`-c`):** `cwd` bleibt immer `None`.

#### 3.2 Empirisch vermessene Seiteneffekte (`[FAKT]`)

Durch direkte Messläufe gegen `.venv/bin/python -m mypy` (`2.4.1`) sowie Code-Inspektion von `mypy/config_parser.py`, `mypy/errors.py` und `src/qb_cubie/core/linters/waivers.py` wurden folgende reale Effekte festgestellt:

| Dimension | Verhalten bei `cwd = None` (Ist) | Verhalten bei `cwd = target` / `target.parent` | Fundstelle / Beleg (`[FAKT]`) |
| :--- | :--- | :--- | :--- |
| **Relative `config_file`** | Wird relativ zum Aufrufer-`cwd` aufgelöst | **Bricht** (`Can't read file`), sofern `self._config_file` vor `cwd`-Wechsel nicht per `os.path.abspath` absolutiert wird. Explizites `--config-file <abs>` nutzt in MyPy kein `os.path.relpath` (`_parse_individual_file`). | `mypy.py:100-101`, `mypy/config_parser.py:333-343` |
| **Relative `extra_args`** | Relativ zum Aufrufer-`cwd` | **Stille Umlenkung:** `extra_args` ist eine opake Token-Sequenz (`mypy.py:57, 88`). Relative Flags wie `--cache-dir=.cache` oder `--mypy-path=src` werden relativ zum neuen `cwd` aufgelöst; absolute Werte wie `--cache-dir=C:\...\mypy-cache` bleiben intakt. | `mypy.py:57, 88`, `test_mypy_options.py:542` |
| **`pyproject.toml`-Auto-Discovery** | Sucht ab Aufrufer-`cwd` aufwärts bis `.git`/`.hg`/Root | **Verändert Discovery-Wurzel:** `_find_config_file()` startet bei `os.path.abspath(os.getcwd())`. Im Messlauf mit `root/pyproject.toml` (`warn_unreachable = true`) fand `cwd=repo` sie **nicht** (1 Fehler), während `cwd=pkg` sie **fand** (2 Fehler inkl. `unreachable`). | `mypy/config_parser.py:285-314`, Messlauf `.venv` |
| **`LinterDiagnostic.file_path` & `waivers.py`** | Bei absolutem `target` außerhalb `cwd`: **absoluter Pfad** (`/tmp/.../pkg/bad.py`) | **Kürzung auf relativen Pfad** (`bad.py:1` statt `/tmp/.../pkg/bad.py:1`), weil `Errors.simplify_path()` ohne `--show-absolute-path` das `ignore_prefix` entfernt. **Kopplungsrisiko:** `waivers.py:198-213` (`_resolve_diagnostic_path`) löst relative Diagnosepfade nur gegen `waiver_base_dir` und `Path.cwd()` auf — **nicht** gegen ein abweichendes Subprozess-`cwd`! Mit `--show-absolute-path` bleibt die Ausgabe absolut (`/tmp/.../pkg/bad.py:1`). | `mypy/errors.py:543-548`, `waivers.py:198-213`, Messlauf `.venv` |
| **Bestehende Unit-Test-Mocks** | Alle 93 Tests grün | **Bricht 2 Mock-Fixtures:** `simulated_mypy_process` (`test_mypy_options.py:41-54`) und `process_result` (`test_mypy_analysis_integrity.py:22-26`) akzeptieren kein `cwd`-Keyword-Argument in `run(...)`. | `test_mypy_options.py:41-48`, `test_mypy_analysis_integrity.py:22-26` |

#### 3.3 Vergleich der Design-Optionen (`[HYPOTHESE]` für `NODE_HYPOTHESIS`)

- **Option A — `cwd` immer für `Path`-Ziele setzen:** Verursacht alle fünf oben genannten Seiteneffekte auf sämtlichen Plattformen (inkl. Linux/macOS), bricht bestehende Mocks und verändert `pyproject.toml`-Discovery sowie `waivers.py`-Pfadauflösung für Same-Drive-Aufrufe.
- **Option B — `cwd` nur bei Laufwerkswechsel setzen (`splitdrive(abs_target).casefold() != splitdrive(cwd).casefold()`):**
  - Auf POSIX (`"" == ""`) und Windows-Same-Drive (`"c:" == "c:"`) wird `cwd` **nicht** übergeben → **0 Seiteneffekte**, **0 Regressionen** an `config_file`, `extra_args`, `pyproject.toml`, `waivers.py` und bestehenden Mock-Fixtures.
  - Bei echtem Cross-Drive-Fall (`C:` vs. `D:` oder UNC `\\server\share` vs. `C:`):
    1. `cwd` wird auf das existierende Zielverzeichnis gesetzt (`target` bei Dir, `target.parent` bei Datei, sonst `None`) → eliminiert `ntpath.relpath`-`ValueError` in `matches_exclude`.
    2. Relatives `self._config_file` wird vor dem `cwd`-Wechsel gegen das Aufrufer-`cwd` absolutiert (`os.path.abspath`), sodass `--config-file` weiter auf die Datei auf dem Ursprungslaufwerk zeigt.
    3. Zu prüfen in `NODE_HYPOTHESIS`: Ob im Cross-Drive-Fall zusätzlich `--show-absolute-path` gesetzt (oder relative Diagnose-`file_path`s beim Parsen gegen das gewählte `cwd` aufgelöst) werden sollen, um `waivers.py:198-213` auch bei Cross-Drive-Waivern konsistent zu halten.
    4. Verbleibendes Rest-`[RISIKO]` (transparent dokumentierbar): Relative Pfade innerhalb opaker `extra_args` (z. B. `--cache-dir=rel`) bei Cross-Drive-Aufrufen.

---

### Leitfrage 2: Rein lesender Risiko-Check der Geschwister-Adapter (`E3`, `[FAKT]`)

**Fragestellung:** *Besteht ein analoges Cross-Drive-Risiko bei `--exclude`/`--ignore-paths` in `Ruff` oder `Pylint` (nur lesend prüfen; gemäß `E3` separat bewerten statt Scope blind aufzublähen)?*

| Adapter | Datei & Relevante Zeilen | Exclude-Mechanismus | Analyse-Ergebnis (`[FAKT]`) | Windows-CI-Beleg (Run `48002644099`) | Handlungsbedarf |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`Pylint`** | `src/qb_cubie/core/linters/pylint.py:23-32, 72-75, 114-120` | `--ignore-paths=.*<escaped>.*` (Regex ohne Backslashes) + `_normalize_pylint_target` | Inspektion von `pylint 4.1.3`: `pylint/lint/expand_modules.py:50-167` (`_is_ignored_file`) matcht `ignore_list_paths_re` direkt gegen den Pfadstring (`something`/`subfilepath`). **0** `os.path.relpath`-Aufrufe im produktiven Pylint-Code (nur in `pylint/testutils/`). | `test_astlinter_keeps_default_excludes_despite_pyproject_toml[pylint]` (`test_linter_excludes.py:82-136`) gegen `tmp_path` (`C:`) ab `D:` **BESTANDEN**. | **Keiner** (kein Cross-Drive-Risiko) |
| **`Ruff`** | `src/qb_cubie/core/linters/ruff.py:57-65, 95-101` | `--extend-exclude <excl>` | `ruff 0.17.4` ist ein natives Rust-Binary ohne Python-`ntpath.relpath`-Pfadauflösung. | `test_astlinter_keeps_default_excludes_despite_pyproject_toml[ruff]` (`test_linter_excludes.py:82-136`) gegen `tmp_path` (`C:`) ab `D:` **BESTANDEN**. | **Keiner** (kein Cross-Drive-Risiko) |
| **`CstLinter` / `SourceLinter`** | `src/qb_cubie/core/linter.py:195-211, 383-403` | `crawl_files(root, pattern="*.py", excludes=self._excludes)` | Traversiert relativ zu `root`, niemals `relpath` gegen `os.getcwd()`. | `test_astlinter_keeps_default_excludes_despite_pyproject_toml[cst]` **BESTANDEN**. | **Keiner** (kein Cross-Drive-Risiko) |

**Fazit zu `E3` (`[FAKT]`):** Der Defekt ist strikt auf `MyPy` (`src/qb_cubie/core/linters/mypy.py`) isoliert. Es entsteht kein Folge-Ticket für `Ruff` oder `Pylint` und keine Scope-Ausweitung.

---

### Leitfrage 3: Deterministische Teststrategie auf Linux

**Fragestellung:** *Wie lässt sich der Cross-Drive-Vertrag deterministisch auf Linux testen (z. B. Prüfung von `cwd`/Argumenten im Subprozess-Mock + reale `mypy`-Ausführung auf isoliertem `tmp_path` inkl. bestehender `test_mypy*.py`-Suite)?*

Da `os.path.splitdrive` unter POSIX stets `("", path)` liefert, lässt sich der Cross-Drive-Vertrag unter Linux deterministisch über zwei komplementäre Ebenen absichern (`[HYPOTHESE]`):

1. **Deterministische Contract-Tests mit `ntpath.splitdrive` (Stdlib, plattformunabhängig auf Linux verfügbar) + Subprozess-Mock:**
   - Über eine kleine, testbare Hilfsfunktion oder gezieltes Monkeypatching von `splitdrive` (`ntpath.splitdrive`), `getcwd` (`r"D:\a\qb-cubie\qb-cubie"`) und `subprocess.run` werden alle Kantenfälle geprüft:
     - Unterschiedliche Laufwerke (`C:` vs. `D:`) + Verzeichnis-Ziel → `subprocess.run` erhält `cwd=<target>`
     - Unterschiedliche Laufwerke (`C:` vs. `D:`) + Datei-Ziel → `subprocess.run` erhält `cwd=<target.parent>`
     - Unterschiedliche Laufwerke + nicht-existentes Ziel/Elternverzeichnis → `cwd` wird **nicht** gesetzt (kein `FileNotFoundError`)
     - Case-insensitiv identisches Laufwerk (`c:` vs. `C:`) sowie identisches Laufwerk (`D:` vs. `D:`) und POSIX (`""` vs. `""`) → `cwd` wird **nicht** gesetzt (Abwärtskompatibilität zu bestehenden Mocks)
     - Relatives `config_file` im Cross-Drive-Fall → wird vor dem `cwd`-Wechsel absolutiert
     - `str`-Ziel (`-c`) → `cwd` wird niemals gesetzt
2. **Reale `mypy`-Subprozess-Tests auf isoliertem `tmp_path`:**
   - Bestehender Regressionstest `test_mypy_escapes_default_dot_excludes_for_pyvenv_files` (`test_mypy_options.py:526-551`) sowie die gesamte `test_mypy*.py`-Suite (`93 passed` Baseline).
   - Zusätzlicher realer `mypy`-Test mit aktivem `cwd`-Wechsel (z. B. über ein separates `tmp_path` mit `config_file` / `AstLinter` / `DEFAULT_EXCLUDES`), um das reale Zusammenspiel von `cwd`, `--exclude` und Diagnose-Ausgabe ohne Mock zu verifizieren.

---

## 4. Konflikt-Inventar & Kopplungen (`[FAKT]`)

| Fundstelle | Art | Beschreibung |
| :--- | :--- | :--- |
| `tests/tests_core/tests_linters/test_mypy_options.py:41-54` | `[RISIKO]` Mock-Signatur | `simulated_mypy_process` definiert `run(cmd, *, text, capture_output, encoding=None, errors=None)` ohne `cwd`. Bei Option B (nur Cross-Drive) bleiben alle bestehenden Tests unberührt; neue Cross-Drive-Tests benötigen einen `cwd`-aufzeichnenden Mock. |
| `tests/tests_core/tests_linters/test_mypy_analysis_integrity.py:22-26` | `[RISIKO]` Mock-Signatur | `process_result` definiert `run(cmd, *, text, capture_output, encoding=None, errors=None)` ohne `cwd`. Gleiche Konsequenz wie oben. |
| `src/qb_cubie/core/linters/waivers.py:198-213` | `[RISIKO]` Pfad-Kopplung | `_resolve_diagnostic_path` löst relative `LinterDiagnostic.file_path`-Werte nur gegen `waiver_base_dir` und `Path.cwd()` auf. Falls `MyPy` im Cross-Drive-Fall durch geändertes `cwd` relative Pfade ausgibt, muss dies in `NODE_HYPOTHESIS` adressiert werden (z. B. `--show-absolute-path` oder Pfad-Normalisierung gegen `cwd`). |

---

## 5. Evidenzlücken (Ehrlichkeits- & Evidenz-Schranke)

- **Native Windows-Laufwerks-Reproduktion (`C:` vs. `D:`):** Der lokale Host ist Linux (`ubuntu`, Python `3.13.12`). Der reale `ntpath.relpath`-Crash und das Verhalten von `mypy.EXE` auf `windows-2022` (Python `3.13`/`3.14`) können lokal nur über `ntpath.splitdrive` und reale Linux-`mypy`-Läufe angenähert werden. Die endgültige Abnahme erfordert den GitHub-Actions-Lauf auf `windows-2022` (inkl. bisher übersprungenem Step `8` `Run slow repository tests`) nach Maintainer-Push.
- **UNC-Pfade (`\\server\share\...`) unter Windows:** `ntpath.splitdrive(r"\\server\share\pkg")` liefert `("\\server\\share", "\\pkg")` und unterscheidet sich damit korrekt von `"C:"`; reale UNC-Subprozess-`cwd`-Verhalten auf Windows sind lokal nicht ausführbar.

---

## 6. Verifikationstabelle (ausgeführte Prüfschritte)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight Git-Status & `HEAD` | `git status --short && git log -n 1 --oneline` | `HEAD = e9ffc25b`, nur `docs/misc/runs/` untracked (`0` Klasse-3-Änderungen) |
| `mypy 2.4.1` Quell-Inspektion | `.venv/bin/python -c "..."` (`modulefinder.py`, `find_sources.py`, `fscache.py`, `config_parser.py`, `errors.py`) | `matches_exclude` (`:682`) ruft `os.path.relpath` ungeschützt auf; `fscache.py:121-125` nutzt `splitdrive`-Guard |
| `mypy 2.4.1` Live-`cwd`-Messung | `.venv/bin/python -c "..."` (6 `cwd`/Arg-Varianten inkl. `pyproject.toml` & `--show-absolute-path`) | Bestätigt: `cwd=pkg` ändert `pyproject.toml`-Discovery und kürzt `file_path` auf `bad.py`; `--show-absolute-path` erhält absolute Pfade |
| `pylint 4.1.3` & `ruff 0.17.4` Check (`E3`) | `.venv/bin/python -c "..."` (`expand_modules.py`, `relpath`-Suche, `ruff --version`) | `0` produktive `relpath`-Aufrufe in `pylint`; `ruff 0.17.4` natives Binary; beide in CI Run `48002644099` auf Windows grün |
| Lokale `mypy`-Test-Baseline | `.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_mypy.py tests/tests_core/tests_linters/test_mypy_options.py tests/tests_core/tests_linters/test_mypy_analysis_integrity.py tests/tests_core/tests_linters/test_mypy_process_status.py` | **`93 passed, 3 deselected in 4.06s`** |
| `DocFrame` Update (Idempotenz) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md` (2×) | 1. Lauf: `Updated 1 file(s)`, 2. Lauf: **`Updated 0 file(s); all frames up to date.`** |
| `DocFrame` Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md --format text` | **`OK`** (Exit-Code `0`) |
| `DocEnsurance` Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md --format text` | **`OK`** (Exit-Code `0`) |
| Schreibgrenzen-Nachweis | `git status --short` | `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0` (nur `docs/misc/runs/` untracked) |

---

## 7. Übergabe an Folge-Knoten (`NODE_HYPOTHESIS`)

Empfohlener nächster Knoten: **[`NODE_HYPOTHESIS`](../../../tgd/NODE_HYPOTHESIS.md)** für `RUN-004-1`.

Zu treffende Design-Entscheidungen in `HYPOTHESIS_1.md`:
1. Bestätigung von **Option B** (`cwd`-Umschaltung ausschließlich bei Cross-Drive-Mismatch via case-insensitivem `splitdrive`-Vergleich) inkl. exakter Fallbehandlung für Verzeichnis, Datei und nicht-existentes Ziel.
2. Festlegung der Begleitmaßnahmen im Cross-Drive-Fall: Absolutierung eines relativen `self._config_file` vor `cwd`-Wechsel sowie Entscheidung zwischen `--show-absolute-path` vs. Diagnose-Pfad-Auflösung gegen `cwd` zur Wahrung der `waivers.py`-Kompatibilität.
3. Konkrete Spezifikation der RED-Verträge (deterministische `ntpath.splitdrive`-Mock-Tests + realer `tmp_path`-`mypy`-Test) ohne Abschwächung bestehender `test_mypy*.py`-Tests.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../../README.md)  
[↦ | Core-Dokumentation | ↤](../../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../../dev/README.md)  
[↦ | Core-Internals | ↤](../../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../../feature-drafts/virtualization/README.md)  

[↦ | Analyse: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`) | ↤](./ANALYSIS_1.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`ANALYSIS`) | ↤](./RUN-004-1_ANALYSIS.md)  
[↦ | WORKSPACE-004 Status-Log | ↤](./STATUS.md)  

</div>
<!-- /qb:frame -->
