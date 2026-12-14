<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothese & Design: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 14. Dezember 2026, ~05:25 (CET)
- **Synthesebasis:** `docs/misc/runs/WORKSPACE-004/RUN-004-1_HYPOTHESIS.md`, `docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `src/qb_cubie/core/linters/mypy.py`, `src/qb_cubie/core/linters/waivers.py`, `tests/tests_core/tests_linters/test_mypy_options.py`, lokaler `.venv`-Check (`mypy 2.4.1`, `ntpath.splitdrive`)
- **Stand:** qb-cubie (`v0.1.6`, Branch `main`, Commit `e9ffc25b`)
- **Git-Log:** `e9ffc25b` ("Tried to create an inspect-ci script to work around an observed 'silent exit with no output'-defect from  in .")

---

```text
Knoten:   NODE_HYPOTHESIS — Modus A (Pre-Red-Entwurf; 0 Änderungen an src/, tests/ und produktiven docs/)
Zyklus:   RUN-004-1 — Defekt A (MyPy Cross-Drive-Crash auf Windows)
Auftrag:  Konkurrierende Design-Modelle, falsifizierbare Hypothesen, Vier-Säulen-Meta-QA inkl.
          Edge-Case-/Mutanten-Matrix, PHASE_RED-Testvertrag, PHASE_GREEN-Skizze und
          Entscheidungsmatrix H1–H7 (Consent-by-Exception, EMPFEHLUNGEN: ALLE).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[ENTSCHEIDUNG]` Ausgewähltes Design — Modell B (Cross-Drive-only `cwd`-Switch + `config_file`-Absolutierung + `--show-absolute-path`):** `MyPy` schaltet `cwd` ausschließlich dann auf das existierende Zielverzeichnis um, wenn `os.path.splitdrive(os.fspath(target))` ein nicht-leeres Laufwerk/UNC-Share liefert, das sich case-insensitiv von `os.path.splitdrive(os.getcwd())` unterscheidet. Bei aktivem `cwd`-Wechsel werden relative `config_file`-Pfade vorab per `os.path.abspath` absolutiert und `--show-absolute-path` ergänzt.
2. **`[FAKT]` Null Seiteneffekte auf POSIX & Windows Same-Drive:** Bei identischem Laufwerk (inkl. Case-Differenz `c:` vs. `C:`), relativem Ziel oder POSIX (`""`) bleibt `cwd = None`, der `cwd`-Keyword-Parameter wird **nicht** an `subprocess.run` übergeben, und die CLI-Argumente bleiben byte-identisch. Alle 93 bestehenden `test_mypy*.py`-Tests und beide Mock-Fixtures (`simulated_mypy_process`, `process_result`) bleiben unangetastet.
3. **`[FAKT]` Keine API-Änderung, keine neuen Dependencies, Style-Guide-konform:** Öffentliche Signaturen von `MyPy` bleiben unverändert; `src/qb_cubie/core/linters/mypy.py` wächst von `153` auf ca. `185` Zeilen (`MODULE_LIMIT = 500`), jede neue/geänderte Funktion bleibt `<= 15` Zeilen (`FUNCTION_LIMIT = 20`), einzeilige englische Docstrings, `0` Inline-Suppressions.
4. **`[HYPOTHESE]` Zweistufiger deterministischer Linux-Vertrag für `PHASE_RED`:** Eine neue, dedizierte Testdatei `tests/tests_core/tests_linters/test_mypy_cross_drive.py` (entlastet `test_mypy_options.py`, `551` Zeilen) deckt alle 11 Mutanten (`M1–M11`) deterministisch über (a) `ntpath.splitdrive`-Mock-Vertragstests und (b) einen realen `mypy`-Subprozess-End-to-End-Test (inkl. relativem `config_file`, `DEFAULT_EXCLUDES` und `waivers.py`) ab.
5. **`[HINWEIS]` Entscheidungsmatrix `H1–H7` vollständig für `EMPFEHLUNGEN: ALLE`:** Alle sieben Design-Weichenstellungen tragen eindeutig markierte Standard-Empfehlungen (`Consent-by-Exception`). Die native `windows-2022`-Ausführung (inkl. Step `8` `slow`) bleibt bis zum Maintainer-Push als explizite Evidenzlücke ausgewiesen.

---

## 1. Pre-Flight & Scope (`[FAKT]`)

- **Modus:** **Modus A — Pre-Red-Entwurf** gemäß [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md).
- **Pre-Flight (`git status --short && git log -n 1 --oneline`):** `HEAD = e9ffc25b` auf Branch `main`; untracked ausschließlich `docs/misc/runs/RUN-004.md` und `docs/misc/runs/WORKSPACE-004/` (Klasse 1/2, `0` Klasse-3-Altlasten).
- **Invarianz-Leitplanken:** `0` Änderungen an `src/`, `tests/` oder produktiven `docs/`; keine öffentliche API-Änderung an `MyPy`; keine neuen externen Abhängigkeiten; Geschwister-Linter (`Pylint`, `Ruff`, `CstLinter`, `SourceLinter`) gemäß [ANALYSIS_1.md](./ANALYSIS_1.md) (`E3`) außer Scope.

---

## 2. Konkurrierende Design-Modelle (A vs. B vs. C)

| Kriterium | Modell A: Always-`cwd` für alle `Path`-Ziele | **Modell B (Empfohlen): Cross-Drive-only `cwd` + `config_file`-Absolutierung + `--show-absolute-path`** | Modell C: Cross-Drive-only `cwd` + Parser-seitige Pfadauflösung |
| :--- | :--- | :--- | :--- |
| **Mechanismus** | Setzt `cwd = target` / `target.parent` für jeden `Path`-Aufruf auf allen Plattformen. | Prüft `splitdrive(target)` gegen `splitdrive(cwd)` (case-insensitiv). Nur bei Mismatch: `cwd` setzen, `config_file` absolutieren, `--show-absolute-path` anhängen. | Wie Modell B bei `cwd` und `config_file`, aber ohne `--show-absolute-path`; stattdessen löst `_parse_stdout` / `_diagnostic` relative Diagnosepfade gegen `cwd` auf. |
| **Behebt Windows-Cross-Drive-Crash (`mypy 2.4.1`)** | Ja | **Ja** | Ja |
| **Same-Drive & POSIX Seiteneffekte (`pyproject.toml`, `extra_args`)** | `[BLOCKER]` Verändert `pyproject.toml`-Discovery und lenkt relative `extra_args` auf allen Plattformen um. | **`0` Seiteneffekte** (auf POSIX & Same-Drive byte-identisch zum Ist-Stand). | `0` Seiteneffekte auf POSIX & Same-Drive. |
| **Bestehende `subprocess.run`-Mocks (`test_mypy_options.py`, `test_mypy_analysis_integrity.py`)** | `[BLOCKER]` Bricht beide Fixtures (kein `cwd`-Kwarg). | **Vollständig bewahrt** (`cwd`-Kwarg wird bei `cwd is None` weggelassen). | Vollständig bewahrt. |
| **`LinterDiagnostic.file_path` & `waivers.py`-Kompatibilität** | `[RISIKO]` Kürzt Diagnosepfade auf relativ → bricht `waivers.py:198-213` ohne Gegenmaßnahme. | **Vollständig konsistent** (`--show-absolute-path` empirisch an `mypy 2.4.1` verifiziert; gilt auch für transitive Importe außerhalb `cwd`). | `[RISIKO]` Fragiler bei `<string>`-Pfaden, `../`-Importen oder Windows-Laufwerks-Normalisierung; koppelt Parser an `cwd`. |
| **Komplexität & `Style-Guide.md` (`FUNCTION_LIMIT = 20`)** | Gering, aber hoher Reparaturbedarf an Tests & Seiteneffekten. | **Minimal & sauber getrennt** (`_parse_stdout` und `_diagnostic` bleiben unverändert; alle Funktionen `<= 15` Zeilen). | Höher (`cwd` muss durch `check` → `_parse_stdout` → `_diagnostic` gefädelt werden). |
| **Bewertung** | **Verworfen** | **Ausgewählt (Standard-Empfehlung)** | **Verworfen (unnötige Parser-Kopplung)** |

### Verifizierungsbeleg zu Modell B (`[FAKT]`)

Ein direkter Messlauf gegen `.venv/bin/python -m mypy` (`2.4.1`) bestätigte:
1. `ntpath.splitdrive("C:/pkg")` → `('C:', '/pkg')`, `ntpath.splitdrive("c:/pkg")` → `('c:', '/pkg')`, `ntpath.splitdrive(r"\\server\share\pkg")` → `('\\\\server\\share', '\\pkg')`, `ntpath.splitdrive("rel/pkg")` → `('', 'rel/pkg')`.
2. `mypy --show-error-codes --no-error-summary --show-absolute-path --show-absolute-path <pkg>` mit `cwd=<pkg>` akzeptiert auch doppeltes `--show-absolute-path` idempotent (Exit-Code `1`) und liefert absolute Diagnosepfade (`/tmp/.../pkg/bad.py:1: error: ... [assignment]`).

---

## 3. Falsifizierbare Kernhypothesen

### Kernhypothese KH-1: Cross-Drive-Erkennung ohne `abspath`-Verfälschung

- **Beobachteter Ist-Befund (`[FAKT]`):** `mypy/modulefinder.py:682` (`matches_exclude`) wirft `ValueError` in `ntpath.relpath(subpath)`, sobald `subpath` auf einem anderen Laufwerk als `os.getcwd()` liegt. Pfade ohne explizites Laufwerk (relative Windows-Pfade wie `Path("src")`, laufwerksfreie Root-Pfade `\src`, sowie alle POSIX-Pfade) liegen stets auf dem aktuellen Laufwerk.
- **Hypothese & Ziel-Skizze (`Soll`):** Wenn `_is_cross_drive(target)` zuerst `target_drive, _ = os.path.splitdrive(os.fspath(target))` prüft, bei `not target_drive` sofort `False` zurückgibt und andernfalls `target_drive.casefold() != cwd_drive.casefold()` gegen `os.path.splitdrive(os.getcwd())` vergleicht, erkennt es exakt alle Cross-Drive- und UNC-Fälle (`C:` vs. `D:`, `\\server\share` vs. `C:`), ohne relative Pfade oder POSIX-Pfade falsch positiv auszulösen — und bleibt unter Linux mit `ntpath.splitdrive` deterministisch prüfbar.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein Symlink auf Windows, der von Laufwerk `D:` auf `C:` verweist, könnte vor `resolve()` als `D:` erscheinen; allerdings übergibt `MyPy` den unaufgelösten `str(target)`-Pfad an `mypy`, sodass `mypy` selbst ebenfalls `D:` sieht und `relpath` dort nicht crasht.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn ein Vertragstest zeigt, dass (a) `C:/pkg` ab `D:\repo` kein `cwd` erhält, (b) `c:/pkg` ab `C:\repo` oder `rel/pkg` ab `D:\repo` fälschlich ein `cwd` erhält, oder (c) `\\server\share\pkg` ab `C:\repo` nicht als Cross-Drive erkannt wird.

### Kernhypothese KH-2: Sichere Ziel-`cwd`-Auflösung & Bewahrung bestehender Mocks

- **Beobachteter Ist-Befund (`[FAKT]`):** `subprocess.run(..., cwd=nonexistent)` wirft `FileNotFoundError` vor Prozessstart; bestehende Test-Mocks (`test_mypy_options.py:41-54`, `test_mypy_analysis_integrity.py:22-26`) akzeptieren kein `cwd`-Keyword-Argument.
- **Hypothese & Ziel-Skizze (`Soll`):** `_resolve_subprocess_cwd(target)` liefert bei Cross-Drive `target` (falls `target.is_dir()`), `target.parent` (falls `target.parent.is_dir()`), sonst `None`; für `str`-Ziele stets `None`. `_execute_subprocess` übergibt `cwd=cwd` nur, wenn `cwd is not None`.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Bei nicht-existentem Cross-Drive-Ziel und nicht-existentem Parent bleibt `cwd = None`. Da MyPy in diesem Fall bereits beim Existenzcheck (`can't read file`) mit Exit-Code `2` abbricht und `find_sources_in_dir` nie erreicht, entsteht kein `relpath`-Crash, sondern der erwartete `RuntimeError` statt `FileNotFoundError`.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn (a) bei nicht-existentem Cross-Drive-Pfad + nicht-existentem Parent `FileNotFoundError` statt `RuntimeError`/Mock-Ausführung entsteht, oder (b) ein bestehender Test in `test_mypy*.py` mit `TypeError: run() got an unexpected keyword argument 'cwd'` scheitert.

### Kernhypothese KH-3: `config_file`-Absolutierung & `waivers.py`-Pfadtreue im Cross-Drive-Fall

- **Beobachteter Ist-Befund (`[FAKT]`):** Bei gesetztem `cwd` schlägt ein relatives `--config-file mypy.ini` fehl (`Can't read file`), und MyPy kürzt `LinterDiagnostic.file_path` auf relative Pfade (`bad.py`), die `waivers.py:198-213` (`_resolve_diagnostic_path`) nicht gegen ein abweichendes Subprozess-`cwd` auflösen kann.
- **Hypothese & Ziel-Skizze (`Soll`):** Sobald `cwd is not None`, absolutiert `_option_flags(cwd=cwd)` ein gesetztes `self._config_file` per `os.path.abspath(self._config_file)`, und `_build_command(target, cwd=cwd)` ergänzt `--show-absolute-path`. Dadurch lädt MyPy die ursprüngliche Konfigurationsdatei vom Aufrufer-Laufwerk und emittiert absolute `file_path`-Werte, die `waivers.py` fehlerfrei auf die Quelldatei abbildet.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Relative Pfade innerhalb opaker `extra_args` (z. B. `--cache-dir=.mypy_cache`) werden bei aktivem `cwd`-Wechsel relativ zum Zielverzeichnis interpretiert. Ein heuristisches Umschreiben beliebiger `extra_args`-Tokens wäre jedoch fehleranfällig (Wert-Flags vs. boolesche Flags, `=` vs. separates Token) und wird bewusst vermieden.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn im realen Linux-End-to-End-Test mit aktivem `cwd`-Wechsel (a) MyPy ein relatives `config_file` im Aufruferverzeichnis nicht findet, (b) `LinterDiagnostic.file_path` relativ statt absolut ist, oder (c) ein `WaiverRegistry`-Matching über `waivers.py` die Diagnose verfehlt.

---

## 4. Vier-Säulen-Meta-QA (vor Test-Freeze in `PHASE_RED`)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Geprüftes Risiko:** Würde ein Test nur prüfen `assert call.cwd == pkg`, dann wäre `cwd is not None` implizit subsumiert — aber umgekehrt darf der Same-Drive-Test nicht nur `assert call.cwd is None` prüfen, wenn der Mock `cwd=None` still akzeptiert!
- **Abwehr im Vertrag:** Der Same-Drive-/POSIX-/`str`-Test nutzt einen **strikten Spy**, der `cwd` **nicht** in seiner Signatur (oder explizit `assert "cwd" not in kwargs`) akzeptiert. So wird das Verbot *„`cwd`-Kwarg darf bei `cwd is None` gar nicht übergeben werden“* eigenständig geprüft und nicht durch `cwd=None` verwässert.

### Säule 2 — Prädikatenlogische Tautologien

- **Geprüftes Risiko:** Assertions wie `assert diag.file_path.endswith("bad.py")` oder `assert Path(diag.file_path).name == "bad.py"` wären sowohl für relative (`bad.py`) als auch für absolute (`/tmp/.../pkg/bad.py`) Pfade wahr — blind gegen das Fehlen von `--show-absolute-path`!
- **Abwehr im Vertrag:** Der End-to-End-Test erzwingt positiv `assert Path(diag.file_path).is_absolute()` **und** `assert Path(diag.file_path).resolve() == (pkg / "bad.py").resolve()` (Konjunktion statt schwacher Suffix-Prüfung).

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Geprüftes Risiko:** (a) Ein realer `mypy`-Test mit leerem `diagnostics`-Ergebnis würde `all(Path(d.file_path).is_absolute() for d in diagnostics)` vakuös erfüllen (`all([]) == True`). (b) Ein Test ohne gesetztes `warn_unreachable = true` im relativen `config_file` würde nicht beweisen, dass die Konfigurationsdatei tatsächlich geladen wurde.
- **Abwehr im Vertrag:** Der reale `mypy`-Test legt eine Datei mit gezieltem `unreachable`-Befund an, aktiviert `warn_unreachable = true` **ausschließlich** über das relative `config_file` im Aufruferverzeichnis (nicht über `MyPy(warn_unreachable=True)`), und prüft `assert len(diagnostics) == 1` sowie `assert diagnostics[0].rule_id == "unreachable"` bevor Pfad- und Waiver-Checks laufen.

### Säule 4 — Edge-Case- & Mutanten-Überlebens-Matrix (`M1–M11`)

| Mutant-ID | Defekt / Kantenfall | Erwartetes Soll-Verhalten | Tötender Pflicht-Test in `PHASE_RED` |
| :--- | :--- | :--- | :--- |
| **`M1`** | Cross-Drive Verzeichnis-Ziel (`C:/pkg` ab `D:\repo`) ohne `cwd`-Wechsel | `subprocess.run` erhält `cwd == target` | `test_cross_drive_directory_target_sets_cwd_to_target` |
| **`M2`** | Cross-Drive Datei-Ziel (`C:/pkg/bad.py` ab `D:\repo`) setzt `cwd=target` (Datei!) statt `target.parent` | `subprocess.run` erhält `cwd == target.parent` | `test_cross_drive_file_target_sets_cwd_to_parent` |
| **`M3`** | Cross-Drive nicht-existentes Ziel & nicht-existentes Parent (`C:/missing/bad.py`) setzt `cwd` → `FileNotFoundError` | `cwd`-Kwarg wird **nicht** übergeben (kein `FileNotFoundError`) | `test_cross_drive_nonexistent_target_and_parent_omits_cwd` |
| **`M4`** | Case-sensitiver Drive-Vergleich (`c:/pkg` ab `C:\repo` oder `d:/pkg` ab `D:\repo`) löst fälschlich `cwd`-Wechsel aus | `cwd`-Kwarg wird **nicht** übergeben, kein `--show-absolute-path` | `test_same_drive_case_insensitive_windows_omits_cwd` |
| **`M5`** | POSIX Same-Drive (`/tmp/.../pkg` ab `/...`, `"" == ""`) setzt `cwd` | `cwd`-Kwarg wird **nicht** übergeben, CLI unverändert | `test_posix_same_drive_omits_cwd_and_preserves_command` |
| **`M6`** | `str`-Ziel (`-c`) löst `cwd`-Wechsel oder `--show-absolute-path` aus | `cwd`-Kwarg wird **nicht** übergeben, `-c` ohne `--show-absolute-path` | `test_inline_string_target_never_sets_cwd` |
| **`M7`** | Relatives `config_file` wird bei Cross-Drive-`cwd`-Wechsel nicht absolutiert (oder bei Same-Drive fälschlich verändert) | Bei Cross-Drive: `--config-file <abs_path>`; bei Same-Drive: unveränderter relativer String | `test_cross_drive_absolutizes_relative_config_file_only_on_switch` |
| **`M8`** | Fehlende `--show-absolute-path`-Ergänzung im Cross-Drive-Fall → relative `file_path` bricht `waivers.py` | `--show-absolute-path` nur bei `cwd is not None`; realer `mypy`-Lauf liefert absoluten `file_path`, und `waivers.py` löst ihn exakt auf | `test_cross_drive_real_mypy_loads_relative_config_and_resolves_waivers` |
| **`M9`** | `subprocess.run(..., cwd=None)` statt Auslassen des Kwargs bricht bestehende Mocks | Bestehende `simulated_mypy_process` & `process_result` Mocks (ohne `cwd`-Param) laufen ohne Änderung grün | `test_same_drive_does_not_pass_cwd_kwarg_to_strict_mock` + bestehende `test_mypy*.py` (`93 passed`) |
| **`M10`** | UNC-Share (`\\server\share\pkg` ab `C:\repo`) wird nicht als Cross-Drive erkannt | `splitdrive` liefert `\\server\share != c:` → Cross-Drive erkannt | `test_unc_share_target_detected_as_cross_drive` |
| **`M11`** | Relatives Windows-Ziel (`src/pkg` ab `D:\repo`) wird fälschlich als Cross-Drive gewertet (`"" != "d:"`) | Leerer `target_drive` → stets Same-Drive (`cwd` ausgelassen) | `test_relative_windows_target_treated_as_same_drive` |

---

## 5. Gate-Kollisions- & `Style-Guide.md`-Prüfung

| Gate / Regel | Soll-Grenze | Geplanter Ist-Zustand nach `PHASE_GREEN` | Kollision? |
| :--- | :--- | :--- | :--- |
| `MODULE_LIMIT` (`src/qb_cubie/core/linters/mypy.py`) | `<= 500` Zeilen | ~`185` Zeilen (aktuell `153`) | Nein |
| `FUNCTION_LIMIT` (`mypy.py`) | `<= 20` Zeilen pro Funktion | Alle neuen/geänderten Funktionen `6–15` Zeilen | Nein |
| `MODULE_LIMIT` (`tests/.../test_mypy_options.py`) | `<= 500` Zeilen | Bereits `551` Zeilen → **nicht weiter aufblähen**, stattdessen neue Datei `test_mypy_cross_drive.py` (~`220` Zeilen) | Gelöst durch eigene Testdatei |
| Docstrings (`Style-Guide.md`) | Einzeilige englische Docstrings | Jede neue Funktion/Testfunktion erhält einzeiligen englischen Docstring | Nein |
| Inline-Suppressions | `0` (`# noqa`, `# type: ignore`, `# pylint: disable`) | `0` in `src/` und `tests/` | Nein |
| Öffentliche API & Dependencies | `0` Breaking Changes, `0` neue Pakete | Nur `import os` (Python-Stdlib); private Methoden behalten Default `cwd: Optional[Path] = None` | Nein |

---

## 6. Konkreter `PHASE_RED`-Testvertrag (deterministisch auf Linux)

- **Zieldatei:** `tests/tests_core/tests_linters/test_mypy_cross_drive.py` (`0` Inline-Suppressions, `ruff`/`mypy` clean).
- **Ebene 1 — Deterministische `ntpath.splitdrive`- & Subprozess-Spy-Vertragstests (`M1–M7`, `M9–M11`):**
  - Verwendet `ntpath.splitdrive` (Stdlib, plattformunabhängig unter Linux verfügbar) per `monkeypatch.setattr("qb_cubie.core.linters.mypy.os.path.splitdrive", ntpath.splitdrive)` und `monkeypatch.setattr("qb_cubie.core.linters.mypy.os.getcwd", lambda: r"D:\a\qb-cubie\qb-cubie")`.
  - Legt in `tmp_path` reale Verzeichnisse/Dateien unter `C:/pkg/bad.py` an und wechselt per `monkeypatch.chdir(tmp_path)` hinein:
    - `Path("C:/pkg").is_dir()` ist unter Linux `True` **und** `ntpath.splitdrive("C:/pkg")` liefert `("C:", "/pkg")`!
    - `Path("C:/pkg/bad.py").is_dir()` ist `False`, `Path("C:/pkg/bad.py").parent.is_dir()` ist `True`!
    - `Path("C:/missing/bad.py").parent.is_dir()` ist `False`!
    - `Path("c:/pkg")` bei `getcwd() -> r"C:\repo"` prüft Case-Insensitivität (`M4`).
    - `Path("src/pkg")` bei `getcwd() -> r"D:\repo"` prüft relative Pfade (`M11`).
  - Für `M10` (UNC) wird `_is_cross_drive` (oder `_resolve_subprocess_cwd` mit realem Verzeichnis) gegen `r"\\server\share\pkg"` ab `r"C:\repo"` geprüft.
  - Ein strikter `subprocess.run`-Spy erfasst `(cmd, kwargs)` und verifiziert für Same-Drive/POSIX/`str`/non-existent explizit `assert "cwd" not in kwargs` (`M9`), während für Cross-Drive `assert kwargs["cwd"] == expected_cwd` und `"--show-absolute-path" in cmd` geprüft werden.
  - Hinweis zu `M7` (`config_file`-Absolutierung): Im Mock-Test mit relativem `config_file="configs/mypy.ini"` wird `os.path.abspath` (oder echtes `caller_dir` via `splitdrive`-Mapping ohne `os.getcwd`-Override) verwendet, sodass `os.path.abspath("configs/mypy.ini")` deterministisch den erwarteten absoluten Pfad liefert.
- **Ebene 2 — Realer `mypy`-Subprozess-End-to-End-Test auf Linux (`M8`, `M7`, `DEFAULT_EXCLUDES`):**
  - Erstellt in `tmp_path` zwei getrennte Teilbäume: `caller_dir` (enthält relatives `mypy.ini` mit `[mypy]\nwarn_unreachable = True`) und `target_root / "pkg"` (enthält `bad.py` mit unerreichbarem Code sowie `.venv/ignored.py` mit Typfehler).
  - `monkeypatch.chdir(caller_dir)` belässt `os.getcwd()` und `os.path.abspath("mypy.ini")` **100 % real**.
  - `monkeypatch.setattr("qb_cubie.core.linters.mypy.os.path.splitdrive", fake_splitdrive)` ordnet `str(target_root)` dem Laufwerk `"C:"` und `str(caller_dir)` dem Laufwerk `"D:"` zu.
  - Führt `AstLinter(MyPy(config_file="mypy.ini", extra_args=(f"--cache-dir={tmp_path / 'cache'}",))).check(pkg)` gegen das **echte** `mypy`-Binary aus.
  - Prüft: (1) genau 1 Diagnose `unreachable` in `pkg/bad.py` (beweist `config_file` geladen + `.venv` ausgeschlossen), (2) `Path(diag.file_path).is_absolute()` und `Path(diag.file_path).resolve() == (pkg / "bad.py").resolve()`, (3) `_resolve_diagnostic_path(diag.file_path, caller_dir)` aus `qb_cubie.core.linters.waivers` liefert den exakten kanonischen Pfad und lesbare Datei.
- **Erwartetes RED-Ergebnis:** Alle neuen Cross-Drive-Tests schlagen vor der Implementierung deterministisch fehl (`FAIL`), während alle bestehenden `test_mypy*.py`-Tests unverändert grün bleiben.

---

## 7. Konkrete `PHASE_GREEN`-Implementierungsskizze (rein dokumentarisch)

Änderungen beschränken sich ausschließlich auf `src/qb_cubie/core/linters/mypy.py` (zusätzlicher Stdlib-Import `import os`):

```text
def _is_cross_drive(target: Path) -> bool:
    """Return whether a filesystem target resides on a different drive than cwd."""
    target_drive, _ = os.path.splitdrive(os.fspath(target))
    if not target_drive:
        return False
    cwd_drive, _ = os.path.splitdrive(os.getcwd())
    return target_drive.casefold() != cwd_drive.casefold()


def _resolve_subprocess_cwd(target: Union[str, Path]) -> Optional[Path]:
    """Return an existing target directory as cwd only for cross-drive Path targets."""
    if not isinstance(target, Path) or not _is_cross_drive(target):
        return None
    if target.is_dir():
        return target
    if target.parent.is_dir():
        return target.parent
    return None
```

Anpassungen in `MyPy` (alle Methoden `<= 15` Zeilen, Defaults abwärtskompatibel):

```text
    def check(self, target: Union[str, Path]) -> List["LinterDiagnostic"]:
        """Execute Mypy on a code string or filesystem path and return diagnostics."""
        cwd = _resolve_subprocess_cwd(target)
        cmd = self._build_command(target, cwd=cwd)
        process = self._execute_subprocess(cmd, target, cwd=cwd)
        self._guard_process_success(process, cmd)
        try:
            diagnostics = self._parse_stdout(process.stdout)
        except ValueError as error:
            raise self._process_error(process, cmd, "Unrecognized analysis output") from error
        if process.returncode == 1 and not any(item.severity == "error" for item in diagnostics):
            raise self._process_error(process, cmd, "Error status without recognized error diagnostics")
        return diagnostics

    def _build_command(self, target: Union[str, Path], *, cwd: Optional[Path] = None) -> List[str]:
        """Construct the Mypy CLI command in canonical option order."""
        cmd = [*self._resolve_executable(), "--show-error-codes", "--no-error-summary"]
        cmd.extend(self._option_flags(cwd=cwd))
        if cwd is not None:
            cmd.append("--show-absolute-path")
        if self._excludes and isinstance(target, Path):
            for excl in sorted(self._excludes):
                cmd.extend(["--exclude", f"(?i){re.escape(excl)}"])
        cmd.extend(self._extra_args)
        return cmd

    def _option_flags(self, *, cwd: Optional[Path] = None) -> List[str]:
        """Build configured Mypy CLI flags in deterministic order."""
        flags: List[str] = []
        if self._strict:
            flags.append("--strict")
        if self._warn_unreachable:
            flags.append("--warn-unreachable")
        if self._check_untyped_defs:
            flags.append("--check-untyped-defs")
        if self._config_file is not None:
            config_path = os.path.abspath(self._config_file) if cwd is not None else self._config_file
            flags.extend(["--config-file", config_path])
        return flags

    @staticmethod
    def _execute_subprocess(
        cmd: List[str],
        target: Union[str, Path],
        *,
        cwd: Optional[Path] = None,
    ) -> subprocess.CompletedProcess[str]:
        """Execute the Mypy subprocess against an inline snippet or filesystem path."""
        cmd.extend(["-c", target] if isinstance(target, str) else [str(target)])
        if cwd is not None:
            return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, encoding="utf-8", errors="replace")
        return subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace")
```

---

## 8. Entscheidungsmatrix (`H1–H7`, *Consent-by-Exception*)

Freigabe-Basis im Folge-Run: **`EMPFEHLUNGEN: ALLE`** (vorab über `RUN-004.md` autorisiert, sofern keine Ausnahme erklärt wird).

| ID | Entscheidungsfrage | **Standard-Empfehlung** | Alternative & Auswirkung bei Abweichung |
| :--- | :--- | :--- | :--- |
| **`H1`** | Grundmodell für den Windows-Cross-Drive-Fix | **Modell B:** `cwd`-Wechsel ausschließlich bei Cross-Drive-Mismatch inkl. `config_file`-Absolutierung und `--show-absolute-path`. | Modell A (Always-`cwd`) bricht 2 Mock-Fixtures und ändert `pyproject.toml`-Discovery/Pfade auf POSIX & Same-Drive; Modell C koppelt Parser an `cwd`. |
| **`H2`** | Cross-Drive-Erkennung & Ziel-`cwd`-Auflösung | `os.path.splitdrive(os.fspath(target))` vor `abspath` (leerer Drive = Same-Drive), case-insensitiver Vergleich gegen `os.getcwd()`; Dir → `target`, File/existierendes Parent → `target.parent`, sonst/`str` → `None`. | `os.path.abspath(target)` vor `splitdrive` bricht Linux-`ntpath.splitdrive`-Tests; fehlender Existenz-Check wirft `FileNotFoundError` bei nicht-existenten Pfaden. |
| **`H3`** | Umgang mit relativem `self._config_file` bei `cwd`-Wechsel | `os.path.abspath(self._config_file)` ausschließlich bei `cwd is not None`. | Ohne Absolutierung schlägt `--config-file mypy.ini` im Cross-Drive-Fall mit Exit-Code `2` fehl; unbedingte Absolutierung bricht CLI-Gleichheitstests. |
| **`H4`** | `LinterDiagnostic.file_path` & `waivers.py`-Kompatibilität | `--show-absolute-path` ausschließlich bei `cwd is not None` an `cmd` anhängen. | Ohne Flag kürzt MyPy Diagnosepfade auf relativ → `waivers.py:198-213` findet Waivers nicht; immer-Flag bricht bestehende Command-Equality-Tests. |
| **`H5`** | Abwärtskompatibilität zu bestehenden `subprocess.run`-Mocks | `cwd`-Kwarg nur übergeben, wenn `cwd is not None` (sonst weglassen). | `subprocess.run(..., cwd=None)` bricht `simulated_mypy_process` (`test_mypy_options.py:41`) und `process_result` (`test_mypy_analysis_integrity.py:22`). |
| **`H6`** | Ablageort & Struktur der `PHASE_RED`-Vertragstests | Neue dedizierte Testdatei `tests/tests_core/tests_linters/test_mypy_cross_drive.py` mit Ebene 1 (`ntpath.splitdrive` + Spy) und Ebene 2 (realer `mypy`-Subprozess + `waivers.py`). | Anhängen an `test_mypy_options.py` würde dessen `551` Zeilen (`> MODULE_LIMIT = 500`) weiter vergrößern. |
| **`H7`** | Restrisiko relativer `extra_args` & Windows-CI-Evidenzlücke | Kein fragiles Umschreiben opaker `extra_args`-Tokens; Restrisiko und ausstehende native `windows-2022`-CI-Abnahme (inkl. Step `8` `slow`) transparent dokumentieren. | Heuristisches `extra_args`-Parsing birgt hohes Risiko falscher Pfad-Umschreibung bei unbekannten MyPy-Flags. |

---

## 9. Verifikationstabelle (ausgeführte Prüfschritte)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight Git-Status & `HEAD` | `git status --short && git log -n 1 --oneline` | `HEAD = e9ffc25b`, nur `docs/misc/runs/` untracked (`0` Klasse-3-Altlasten) |
| Stdlib- & `mypy 2.4.1`-Probe | `.venv/bin/python -c "..."` (`ntpath.splitdrive`, `--show-absolute-path` mit `cwd=pkg`) | `splitdrive` bestätigt (`C:`, `c:`, `\\server\share`, `""`); `--show-absolute-path` idempotent, liefert absoluten Diagnosepfad |
| `DocFrame` Update (Idempotenz) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md` (2×) | 1. Lauf: `Updated 1 file(s)`, 2. Lauf: **`Updated 0 file(s); all frames up to date.`** |
| `DocFrame` Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md --format text` | **`OK`** (Exit-Code `0`) |
| `DocEnsurance` Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md --format text` | **`OK`** (Exit-Code `0`) |
| Schreibgrenzen-Nachweis | `git status --short` | `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0` |

---

## 10. Übergabe an Folge-Knoten (`NODE_PHASE_RED`)

Empfohlener nächster Knoten: **[`NODE_PHASE_RED`](../../../tgd/NODE_PHASE_RED.md)** für `RUN-004-1` unter **`EMPFEHLUNGEN: ALLE`** (`H1–H7`).
Aufgabe in `PHASE_RED`: Implementierung der Vertragstests in `tests/tests_core/tests_linters/test_mypy_cross_drive.py` gemäß Abschnitt 4 (`M1–M11`) und Abschnitt 6, Nachweis des deterministischen RED-Status der neuen Tests bei grüner `test_mypy*.py`-Baseline sowie `ruff`/`mypy`-Freiheit (`0` Inline-Suppressions).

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
[↦ | Hypothese & Design: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`) | ↤](./HYPOTHESIS_1.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`ANALYSIS`) | ↤](./RUN-004-1_ANALYSIS.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`HYPOTHESIS`) | ↤](./RUN-004-1_HYPOTHESIS.md)  
[↦ | WORKSPACE-004 Status-Log | ↤](./STATUS.md)  

</div>
<!-- /qb:frame -->
