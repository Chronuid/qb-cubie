<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothesen: `RUN-2` — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 03. Dezember 2026, ~01:35 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/dev/Style-Guide.md`, `docs/misc/runs/ask_the_docs_feedback/RUN-2.md`, `docs/misc/runs/RUN-001.md`, `src/qb_cubie/core/linter.py`, `src/qb_cubie/core/linters/__init__.py`, `src/qb_cubie/core/linters/mypy.py`, `src/qb_cubie/core/linters/pylint.py`, `src/qb_cubie/core/__init__.py`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/service_core/workspace.py`, `src/qb_cubie/core/service_core/guards.py`, `pyproject.toml`, `tests/test_lint.py`, `tests/test_styleguide.py`, `tests/tests_core/tests_linters/*`, `tests/tests_meta/test_gate_1.py`, `tests/tests_meta/test_gate_2.py`, `tests/tests_meta/test_gate_3.py`, `tests/wheel/smoke_installed.py`, `docs/core/GUIDE_Linter.md`, `docs/dev/core/DEV-GUIDE_2-5_Linter.md`, `docs/core/GUIDE_Contract-Semantics.md`, `docs/GUIDE_Quality-Assurance.md`
- **Stand:** qb-cubie (`v0.1.4`, Branch `main`, Commit `659341b3`)
- **Git-Log:** `659341b3` ("docs(tags): sync TagMetadata, STATE-GUARD, and RBT reporting guides (RUN-1)")

---

```text
commit 659341b3f0e471b394e59e14bf30cfa02d4ccba2 (HEAD -> main)
Author: Chronuid <Dominickwirzba@gmail.com>
Date:   Thu Dec 3 01:14:46 2026 +0100

    docs(tags): sync TagMetadata, STATE-GUARD, and RBT reporting guides (RUN-1)

Knoten-Modus: Modus A — Pre-Red-Entwurf (NODE_HYPOTHESIS vor NODE_PHASE_RED)
Run-Auftrag:  docs/misc/runs/ask_the_docs_feedback/RUN-2.md (Vektor 3 aus RUN-001.md)
Schreibgrenze: Ausschließlich docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-2.md
               (0 Änderungen an src/, tests/ und produktiven docs/).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

**Scope & Modus:** Rein konzeptioneller **Modus-A-Entwurf (`Pre-Red`)** gemäß [`NODE_HYPOTHESIS.md`](../../../../../tgd/NODE_HYPOTHESIS.md) für [`RUN-2.md`](RUN-2.md) (Vektor 3: Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität). Produktivcode (`src/`), Tests (`tests/`), `pyproject.toml` und bestehende Handbücher blieben vollständig unverändert (`0` Diff).

**Fünf Kernbefunde & Standard-Empfehlungen (`EMPFEHLUNGEN: ALLE`):**

1. **`[ABWEICHUNG]` `MyPy`-Adapter ist blind für untypisierte `../../../../../../tests`-Funktionen und toten Code:** `MyPy.__init__` (`mypy.py:18-22`) akzeptiert aktuell nur `executable` und `excludes`. Eine empirische Probe mit `MyPy().check("def test_sample():\n    return 1\n    x: int = \"bad\"\n")` liefert `[]`. **Standard-Empfehlung (`E1`):** Rückwärtskompatible Erweiterung um `strict: bool = False`, `warn_unreachable: bool = False`, `check_untyped_defs: bool = False`, `config_file: Optional[Union[str, Path]] = None` und `extra_args: Optional[Sequence[str]] = None` samt strikten `STATE-GUARD`s; `MyPy()` ohne Optionen erzeugt exakt dasselbe CLI-Kommando wie bisher.
2. **`[ABWEICHUNG]` `AstLinter` und `CstLinter` verlieren bzw. fehlen Standard-Excludes bei `../../../../../../pyproject.toml`:** Empirische Probe in einem Zielordner mit minimaler `../../../../../../pyproject.toml` (`[project]\nname="demo"\n`) und `.venv/bad.py`: `AstLinter._has_native_config()` schaltet `DEFAULT_EXCLUDES` ab, sodass `AstLinter(CstLinter(...))` (`1` Fund) und `AstLinter(Pylint())` (`2` Funde) sofort `.venv/bad.py` scannen. Zudem startet `CstLinter` standalone mit leerem `_excludes`-Set. **Standard-Empfehlung (`E2`):** `keep_default_excludes: bool = True` als Default (plus optionales additives `excludes` und `STATE-GUARD` gegen bare `str`) konsistent in `AstLinter` und `CstLinter`; `keep_default_excludes=False` wirkt als eindeutiger Opt-out unabhängig von `pyproject.toml`.
3. **`[ARCHITEKTUR-ENTSCHEIDUNG]` Optionaler `Ruff`-Adapter schlägt Built-in-`CstRule`s eindeutig (`E3`):** Ein offizieller `Ruff`-Adapter (`../../../../../../src/qb_cubie/core/linters/ruff.py`) über `--output-format=json` und `--no-cache` schließt die PyCharm-Paritätslücke (`F401`, `F821`, `E4/E7/E9`, `I`, `UP`, `SIM`, `B`, `PT`) um Größenordnungen schneller als `Pylint`, vermeidet Scope-Kollisionen mit `RUN-4` (Meta-Gate-Regeln), erfordert **keine** neue Pflicht-Runtime-Dependency und **keine** Änderung an `pyproject.toml` (`ruff==0.17.4` liegt bereits in `dev`; Lazy-Resolution über `QB_CUBIE_RUFF_PATH` / `shutil.which` / `find_spec`).
4. **`[BLOCKER-PRÄVENTION]` Stil-Gate-Reserve & Hilfsfunktions-Schnitt (`E4`):** `linter.py` (`272` Zeilen, max. `11` Body-Zeilen) und `mypy.py` (`97` Zeilen, max. `10` Body-Zeilen) liegen komfortabel unter `MODULE_LIMIT = 777` (Ziel `500`), stehen bei einzelnen Methoden (`AstLinter.__init__` = `8`, `MyPy.check` = `10`, `CstLinter._analyze_source` = `11`) aber nahe `FUNCTION_LIMIT = 12`. Validierungs- und Flag-Helfer müssen von Anfang an als kleine reine Worker-Funktionen ($\le 10$ Zeilen, einzeilige Docstrings) geschnitten werden.
5. **`[HINWEIS]` Exakter `LIVING_DOCS`-Abgleich ohne `RUN-5`-Vorgriff (`E5`):** Neben `../../../../../core/GUIDE_Linter.md` und `docs/dev/core/DEV-GUIDE_2-5_Linter.md` trägt auch `docs/core/GUIDE_Contract-Semantics.md` (Zeile `322`) den künftig überholten Hinweis zur `pyproject.toml`-Auslassung von `DEFAULT_EXCLUDES` und muss in `NODE_LIVING_DOCS` mitgezogen werden. `docs/GUIDE_Quality-Assurance.md` erhält nur die knappe `Ruff`-Nennung in den Linter-Aufzählungen (kein Vorgriff auf das 2D-Suite-Layering aus `RUN-5`).

---

## 1. Empirische Ist-Vermessung ($Q_{\text{Ist}}$ vs. $Q_{\text{Soll}}$)

### 1.1 Vermessener Ist-Zustand im Quellcode ($Q_{\text{Ist}}$)

| Datei & Symbol | Größe (`MODULE_LIMIT = 777`, `FUNCTION_LIMIT = 12`) | Realer Ist-Befund ($Q_{\text{Ist}}$) | Befund-Typ |
| :--- | :--- | :--- | :--- |
| [`../../../../../../src/qb_cubie/core/linter.py`](../../../../../../src/qb_cubie/core/linter.py#L82-L142) (`DEFAULT_EXCLUDES`, `AstLinter`) | `272` Zeilen gesamt, `25` Funktionen, max. `11` Body-Zeilen (`AstLinter.__init__`: `8`, `_propagate_excludes`: `3`) | `AstLinter.__init__(*linters)` kennt weder `keep_default_excludes` noch `excludes`. `_propagate_excludes()` prüft `if not self._has_native_config(target):` (`Z. 123`) — existiert eine beliebige `../../../../../../pyproject.toml` (auch ohne `[tool.pylint]`/`[tool.mypy]`), werden `DEFAULT_EXCLUDES = [".venv", "__pycache__", ".git"]` komplett übersprungen. `register_excludes()` prüft Typen nicht (ein bloßer `str` wie `".venv"` würde zeichenweise iteriert). | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/linter.py`](../../../../../../src/qb_cubie/core/linter.py#L200-L247) (`CstLinter`) | `CstLinter.__init__`: `6` Body-Zeilen; `_analyze_source`: `11` Body-Zeilen | `self._excludes = set(excludes) if excludes else set()` (`Z. 209`): Im Standalone-Betrieb ist das Ausschlussset anfangs leer (anders als `DocEnsurance`/`DocFrame`, die über `service_core.workspace.normalize_excludes` standardmäßig `DEFAULT_EXCLUDES` anwenden). Im Verbund mit `AstLinter` verliert `CstLinter` bei `../../../../../../pyproject.toml` ebenfalls `DEFAULT_EXCLUDES`. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/linter.py`](../../../../../../src/qb_cubie/core/linter.py#L26-L45) (`_ensure_installed`, `_installation_hint`) | `_ensure_installed`: `9` Body-Zeilen; `_installation_hint`: `1` Body-Zeile | Sucht zuerst `os.getenv(env_var)`, dann `shutil.which(tool_name)`, dann `importlib.util.find_spec(tool_name)`. `_installation_hint()` verweist pauschal auf `qb-cubie[linters]` — für ein optionales Werkzeug wie `ruff`, das nicht im Extra `[linters]` steht, wäre dieser Hinweis ungenau. | `[HINWEIS]` |
| [`../../../../../../src/qb_cubie/core/linters/mypy.py`](../../../../../../src/qb_cubie/core/linters/mypy.py#L8-L97) (`MyPy`) | `97` Zeilen gesamt, `11` Funktionen, max. `10` Body-Zeilen (`check`: `10`, `_parse_stdout`: `9`, `_build_command`: `6`) | `__init__(self, executable=None, excludes=None)` bietet keine Optionen für `strict`, `warn_unreachable`, `check_untyped_defs`, `config_file` oder `extra_args`. `_build_command()` setzt hart `["--show-error-codes", "--no-error-summary"]` und iteriert `self._excludes` unsortiert über ein `set`. Exit-Code-Guard (`0`/`1`) und Regex-Integritätsprüfung sind bereits hart abgesichert. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py#L10-L107) (`Pylint`) | `107` Zeilen gesamt, `12` Funktionen, max. `8` Body-Zeilen | Referenz-Adapter mit `disable: Optional[List[str]] = None`, `-f json`, Bitmasken-Guard (`0` oder Bits `1..16`) und strikter JSON-Strukturvalidierung (`_parse_json`, `_read_analysis`). | `[BELEG]` |
| [`../../../../../../src/qb_cubie/core/linters/__init__.py`](../../../../../../src/qb_cubie/core/linters/__init__.py#L1-L7) | `7` Zeilen, `0` Funktionen | Enthält bislang nur den Modul-Docstring und Kommentare, aber **keine** Re-Exporte (`MyPy`, `Pylint`, `Ruff`) und kein `__all__`. | `[HINWEIS]` |
| [`../../../../../../src/qb_cubie/core/__init__.py`](../../../../../../src/qb_cubie/core/__init__.py#L1-L60) & [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py#L1-L57) | `60` / `57` Zeilen | Re-exportieren `Linter`, `LinterDiagnostic`, `AstLinter`, `CstRule`, `CstLinter`, `Pylint`, `MyPy` (kein `Ruff`). | `[HINWEIS]` |
| [`../../../../../../pyproject.toml`](../../../../../../pyproject.toml#L21-L85) | `85` Zeilen | `dependencies`: 4 Kernpakete; `optional-dependencies.linters`: `libcst`, `mypy`, `pylint`; `dependency-groups.dev`: enthält bereits `ruff==0.17.4`; Pytest-Marker `linter` (`Z. 78`) nennt bereits `(Ruff, Pylint, MyPy, LibCST)`. | `[BELEG]` |
| [`../../../../../../tests/test_lint.py`](../../../../../../tests/test_lint.py#L11-L23) & [`../../../../../../tests/test_styleguide.py`](../../../../../../tests/test_styleguide.py#L9-L55) | `70` / `94` Zeilen | Prüfen `../../../../../../src` aktiv gegen `ruff` (`--isolated --no-cache --select=E4,E7,E9,F`), `pylint` (`--enable=unreachable`), `mypy` (`--warn-unreachable --check-untyped-defs`) sowie `MODULE_LIMIT = 777`, `FUNCTION_LIMIT = 12` und einzeilige Docstrings. | `[BELEG]` |
| [`../../../../../../tests/tests_core/tests_linters/test_mypy_analysis_integrity.py`](../../../../../../tests/tests_core/tests_linters/test_mypy_analysis_integrity.py#L48-L53) & [`test_mypy_process_status.py`](../../../../../../tests/tests_core/tests_linters/test_mypy_process_status.py#L40-L54) | `112` / `141` Zeilen | Verankern den exakten Default-Befehl von `MyPy(executable="mypy-test-double")`: `["mypy-test-double", "--show-error-codes", "--no-error-summary", ...]` — jedes neue Flag darf nur **Opt-in** erscheinen! | `[RISIKO]` |
| [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py#L40-L42) | `194` Zeilen | Prüft `all(hasattr(qb_cubie, name) for name in qb_cubie.__all__)`, importiert sämtliche Submodule via `pkgutil.walk_packages` und prüft im `core`-Wheel-Profil, dass `libcst`, `mypy` und `pylint` nicht installiert sind. | `[BELEG]` |

### 1.2 Empirische Ist-Proben & Baseline (lesend verifiziert)

1. **Pre-Flight (`git status --short && git log -n 1 --oneline`):** Ausschließlich `?? docs/misc/runs/ask_the_docs_feedback/` (Klasse-1/2-Laufartefakte), `HEAD` auf `659341b3`, `0` Diff in `../../../../../../src`, `tests/` und produktiven `docs/`.
2. **Baseline-Tests (`.venv/bin/python -m pytest -q tests/test_styleguide.py tests/test_lint.py tests/tests_core/tests_linters/test_mypy_analysis_integrity.py tests/tests_core/tests_linters/test_mypy_process_status.py tests/tests_core/tests_linters/test_pylint_analysis_integrity.py tests/tests_core/tests_linters/test_linter_cst.py`):** `111 passed, 9 deselected in 1.90s`.
3. **Empirische Probe `MyPy` auf untypisierter Test-Funktion:** `MyPy().check("def test_sample():\n    return 1\n    x: int = \"bad\"\n")` liefert `[]`. Mit `--warn-unreachable --check-untyped-defs` meldet `mypy 2.4.1` deterministisch `<string>:3: error: Statement is unreachable  [unreachable]` (Exit `1`), und `MyPy._MYPY_REGEX` parst diese Zeile (sowie Spaltennummern und `note:`-Zeilen) bereits verlustfrei.
4. **Empirische Probe `AstLinter` mit `../../../../../../pyproject.toml`:** In einem temporären Projektordner mit minimaler `../../../../../../pyproject.toml` (`[project]\nname="demo"\n`) und `.venv/bad.py` liefert `AstLinter(CstLinter([DummyRule()])).check(root)` **`1` Diagnose** und `AstLinter(Pylint()).check(root)` **`2` Diagnosen** aus `.venv/bad.py`.
5. **Empirische Probe `ruff 0.17.4` CLI & JSON-Schema:**
   - Clean (`x = 1\n` via `stdin` mit `-`): Exit `0`, Stdout `[]`.
   - Fund (`import os\nx = 1\n` via `-`): Exit `1`, Stdout JSON-Liste mit `code` (`"F401"`), `name` (`"unused-import"`), `filename` (`"-"` ohne CWD-Leak!), `location: {"row": 1, "column": 8}`, `message`, `severity` (`"error"`), `fix` (`{"message": ...}`).
   - Syntaxfehler (`def broken(:\n`): Exit `1`, Stdout JSON-Liste mit `code: "invalid-syntax"`, `name: "invalid-syntax"`, `location`, `message`.
   - Ungültiges Flag (`--invalid-flag-xyz`): Exit `2`, Fehlermeldung auf `stderr`, leeres `stdout`.
   - Verzeichnis mit `../../../../../../pyproject.toml` + `.venv/bad.py` + `custom_dir/bad2.py`: `--extend-exclude .venv --extend-exclude custom_dir` (mit und ohne `--isolated`) liefert Exit `0`, Stdout `[]`.

### 1.3 Soll-Zustand ($Q_{\text{Soll}}$) und Scope-Schranken

- **In-Scope (`RUN-2`):**
  1. Konfigurierbare `MyPy`-Optionen (`strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`, `extra_args`) + `STATE-GUARD`s + 100 % Rückwärtskompatibilität von `MyPy()`.
  2. Verlässlicher `DEFAULT_EXCLUDES`-Schutz trotz `../../../../../../pyproject.toml` via `keep_default_excludes: bool = True` (plus optionales additives `excludes` & `STATE-GUARD`s) in `AstLinter` und `CstLinter`.
  3. Optionaler `Ruff`-Adapter (`../../../../../../src/qb_cubie/core/linters/ruff.py`) mit JSON-Parsing, Exit-Code-/Integritäts-Guard, `STATE-GUARD`s und Re-Exporten ohne Änderung an `pyproject.toml`.
  4. Nachfolgende Synchronisation der direkt betroffenen Handbücher in `NODE_LIVING_DOCS`.
- **Strikt Out-of-Scope:** `RBT.run()`-Rückgabewert & `JsonReporter` (`RUN-3`), wiederverwendbare Built-in Meta-Gate-Regeln (`RUN-4`), 2D-Suite-Layering-Kapitel in `../../../../../GUIDE_Quality-Assurance.md` (`RUN-5`), Änderungen an `pyproject.toml` oder `uv.lock`.

---

## 2. Konkurrierende Makro-Konzepte (A vs. B vs. C)

| Dimension | Konzept A: Minimal-Eingriff | **Konzept B: Ausgewogene System-Lösung (EMPFOHLEN)** | Konzept C: Vollausbau inkl. CST-Regeln & Extra-Umbau |
| :--- | :--- | :--- | :--- |
| **`MyPy`-Adapter** | Nur `extra_args: Optional[Sequence[str]] = None` | Benannte Erstklass-Optionen (`strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`, `extra_args`) + `STATE-GUARD`s | Wie B + eigene Profile/Presets (z. B. `MyPy.for_tests()`) |
| **Exclude-Schutz** | Nur `AstLinter(..., keep_default_excludes=True)` | Symmetrisches `keep_default_excludes: bool = True` + `STATE-GUARD` in `AstLinter` (inkl. optionalem `excludes`) und `CstLinter` | Wie B + TOML-Parser für `[tool.mypy]`/`[tool.pylint]` |
| **IDE-Parität (`../../../../../../tests`)** | Kein `Ruff`, keine neuen `CstRule`s (nur `Pylint` + `MyPy`) | **Optionaler `Ruff`-Adapter** (`../../../../../../src/qb_cubie/core/linters/ruff.py`, JSON, kein neues Pflichtpaket, `pyproject.toml` unverändert) | `Ruff`-Adapter + Built-in-`CstRule`s (`NoRedundantParenthesesRule` etc.) + `ruff` im Extra `[linters]` |
| **Stärken** | Geringster Code-Umfang | Schließt die gesamte PyCharm-Lücke (`F401`, `F821`, `unreachable`, `UP`/`SIM`/`PT`) in Millisekunden; voll kompatibel mit `PHASE_GREEN`-Allowlist (`src/**/*.py`) & `smoke_installed.py`; saubere Trennung zu `RUN-4` | Maximale Feature-Breite in einem Zug |
| **Bruchstellen (`[RISIKO]`)** | `[RISIKO]` Ungenutzte/fehlende Imports in `../../../../../../tests` bleiben langsam auf `Pylint` angewiesen; rohe CLI-Strings (`extra_args=["--warn-unreachable"]`) sind fehleranfälliger als typisierte Flags; `CstLinter` bleibt inkonsistent zu `AstLinter` & `DocEnsurance`. | `[RISIKO]` Erfordert disziplinierte `FUNCTION_LIMIT`-Zerlegung in `mypy.py`/`linter.py`/`ruff.py` und sauberes Trennen des Installationshinweises (`ruff` nicht im `[linters]`-Extra). Beide Risiken sind vollständig beherrschbar. | `[RISIKO]` Verletzung der `PHASE_GREEN`-Allowlist (`../../../../../../pyproject.toml`), Wheel-/Lockfile-Risiko, Scope-Kollision mit `RUN-4` (`qb_cubie.core.linters.rules`), hohe False-Positive-Last selbstgebauter CST-Klammerregeln. |

---

## 3. Falsifizierbare Kernhypothesen (`H1`–`H5`)

### H1: Konfigurierbarer `MyPy`-Adapter mit striktem `STATE-GUARD` und exakter Rückwärtskompatibilität

- **Beobachteter Ist-Befund:** `MyPy.__init__` (`src/qb_cubie/core/linters/mypy.py:18-22`) akzeptiert nur `executable` und `excludes`; `MyPy().check(...)` übersieht untypisierte `test_*`-Funktionen und `unreachable`-Statements (`[]`). Gleichzeitig verlangen `test_mypy_analysis_integrity.py:52` und `test_mypy_process_status.py:51-53` für `MyPy(executable="mypy-test-double")` exakt den Befehlspräfix `["mypy-test-double", "--show-error-codes", "--no-error-summary", ...]`.
- **Hypothese & Ziel-Skizze (`Soll`):** Wenn `MyPy.__init__` um die optionalen Opt-in-Parameter `strict`, `warn_unreachable`, `check_untyped_defs`, `config_file` und `extra_args` erweitert wird, alle Argumente über strikte `STATE-GUARD`s validiert und die Flags in deterministischer Reihenfolge vor `-c <code_str>` bzw. `<target_path>` eingebaut werden, dann deckt `MyPy` auch untypisierte `../../../../../../tests`-Funktionen und toten Code deterministisch ab, ohne irgendeinen bestehenden `MyPy()`-Aufruf zu brechen.

```text
class MyPy:
    def __init__(
        self,
        executable: Optional[Union[str, Sequence[str]]] = None,
        excludes: Optional[Sequence[str]] = None,
        *,
        strict: bool = False,
        warn_unreachable: bool = False,
        check_untyped_defs: bool = False,
        config_file: Optional[Union[str, Path]] = None,
        extra_args: Optional[Sequence[str]] = None,
    ) -> None: ...

CLI-Flag-Reihenfolge in _build_command(target):
1. exe_cmd
2. ["--show-error-codes", "--no-error-summary"]
3. ["--strict"]               (wenn strict is True)
4. ["--warn-unreachable"]     (wenn warn_unreachable is True)
5. ["--check-untyped-defs"]   (wenn check_untyped_defs is True)
6. ["--config-file", str(config_file)]  (wenn config_file is not None)
7. ["--exclude", f"(?i){excl}"] für excl in sorted(self._excludes)  (nur bei isinstance(target, Path))
8. list(self._extra_args)     (exakte Benutzer-Reihenfolge)
9. In _execute_subprocess: ["-c", target] oder [str(target)]

STATE-GUARDs in __init__ / register_excludes:
- strict, warn_unreachable, check_untyped_defs: strikt `type(v) is bool` -> sonst TypeError("STATE-GUARD: ...")
- config_file: None | Path | non-blank str -> falscher Typ: TypeError("STATE-GUARD: ..."), leer/blank: ValueError("STATE-GUARD: ...")
- extra_args / excludes: Sequence[str] (kein bare str/bytes/dict/non-str) -> TypeError("STATE-GUARD: ..."); leere/blanke Tokens in extra_args -> ValueError("STATE-GUARD: ...")
```

- **Gegenhypothese / Risiko:** (a) Keyword-only (`*`) könnte hypothetische positionale Aufrufe ab dem 3. Argument abweisen — existiert im Bestand jedoch nicht, da `MyPy.__init__` bisher nur 2 Parameter (`executable`, `excludes`) hatte; (b) Benutzer könnten über `extra_args=["--pretty"]` mehrzeilige Caret-Ausgaben erzeugen, die `_MYPY_REGEX` ablehnt (fail-closed `RuntimeError("...Unrecognized analysis output")` statt stillen Datenverlusts).
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, sobald (1) `MyPy(executable="mypy-test-double")` einen anderen Befehl als `["mypy-test-double", "--show-error-codes", "--no-error-summary", ...]` baut, (2) `MyPy(warn_unreachable=True, check_untyped_defs=True)` eine untypisierte Funktion mit totem Code mit `[]` durchlässt, (3) ein ungültiger Optionstyp (`strict=1`, `extra_args="--strict"`, `config_file=""`) ohne `STATE-GUARD`-Exception akzeptiert wird oder (4) ein ungültiges Flag in `extra_args` (Exit `2`) statt `RuntimeError` als `[]` zurückkehrt.

---

### H2: Verlässlicher `DEFAULT_EXCLUDES`-Schutz trotz `../../../../../../pyproject.toml` in `AstLinter` und `CstLinter`

- **Beobachteter Ist-Befund:** `AstLinter._propagate_excludes()` (`linter.py:121-125`) injiziert `DEFAULT_EXCLUDES` nur, wenn `_has_native_config(target)` `False` liefert. Sobald eine beliebige `../../../../../../pyproject.toml` existiert, scannen `AstLinter(Pylint())` und `AstLinter(CstLinter(...))` ungehindert `.venv/` und `__pycache__/`. Zudem startet `CstLinter` standalone mit leerem `_excludes`-Set (`linter.py:209`).
- **Hypothese & Ziel-Skizze (`Soll`):** Wenn `AstLinter` und `CstLinter` beide den Keyword-Parameter `keep_default_excludes: bool = True` erhalten (und `AstLinter` zusätzlich optionales additives `excludes: Optional[Sequence[str]] = None`), bleiben `.venv`, `__pycache__` und `.git` im Default-Betrieb **auch bei vorhandener `../../../../../../pyproject.toml`** zuverlässig ausgeschlossen, additiv kombinierbar mit benutzerdefinierten `excludes` und klar abschaltbar über `keep_default_excludes=False`.

```text
class AstLinter:
    def __init__(
        self,
        *linters: Union[Linter, List[Linter], type],
        excludes: Optional[Sequence[str]] = None,
        keep_default_excludes: bool = True,
    ) -> None: ...

Semantik:
- keep_default_excludes=True  (Default): _propagate_excludes() registriert IMMER DEFAULT_EXCLUDES
  auf allen orchestrierten Lintern — unabhängig davon, ob eine pyproject.toml existiert —
  plus etwaige über AstLinter(..., excludes=...) hinterlegte Muster.
- keep_default_excludes=False (Opt-out): AstLinter injiziert KEINE DEFAULT_EXCLUDES
  (weder mit noch ohne pyproject.toml); nur explizite excludes / register_excludes / native Tool-Konfig gelten.
- register_excludes(excludes): validiert via validate_str_sequence(..., allow_none=False)
  und propagiert an alle Backends.

class CstLinter:
    def __init__(
        self,
        rules: List[CstRule],
        excludes: Optional[Sequence[str]] = None,
        *,
        keep_default_excludes: bool = True,
    ) -> None: ...

Semantik:
- Nutzt service_core.workspace.normalize_excludes(
      excludes, base=DEFAULT_EXCLUDES if keep_default_excludes else ()
  ) nach striktem bool-Guard auf keep_default_excludes.
- register_excludes(excludes): validiert via validate_str_sequence(..., allow_none=False)
  und ergänzt self._excludes additiv.
```

- **Gegenhypothese / Risiko:** (a) Bestehende Tests könnten indirekt erwarten, dass `AstLinter(MyPy())` bei String-Targets keine `--exclude`-Flags sendet — bleibt garantiert, weil `MyPy._build_command` `--exclude` ohnehin nur bei `isinstance(target, Path)` anhängt (`mypy.py:46`). (b) Ein bestehender Test könnte erwarten, dass `CstLinter(rules)` ohne `excludes` eine Datei in `../../../../../../.venv` scannt — laut vollständiger Inspektion von `tests/` existiert kein solcher Test (`test_linter_cst.py:145` schließt `.venv` explizit aus; `test_gate_1/2/3.py` schließen `.venv`, `__pycache__`, `.git` explizit aus). (c) `_has_native_config` wird überflüssig und sauber entfernt (kein einziges Modul oder Test ruft es direkt auf).
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, sobald (1) `AstLinter(Pylint())`, `AstLinter(CstLinter(...))` oder `AstLinter(Ruff())` in einem Verzeichnis mit `../../../../../../pyproject.toml` fehlerhaften Code in `.venv/` oder `__pycache__/` meldet, (2) derselbe Aufruf mit `keep_default_excludes=False` `.venv/bad.py` dennoch ignoriert, (3) `CstLinter(rules)` standalone `.venv/bad.py` scannt oder (4) `keep_default_excludes="yes"` bzw. `excludes=".venv"` keinen `STATE-GUARD`-`TypeError` wirft.

---

### H3: Optionaler `Ruff`-Adapter mit JSON-Integrität, Prozess-Guard und Null-Pflicht-Dependency

- **Beobachteter Ist-Befund:** `../../../../../../src/qb_cubie/core/linters` enthält bisher nur `mypy.py` und `pylint.py`, obwohl `pyproject.toml` bereits `ruff==0.17.4` in `dev` führt und `tests/test_lint.py` Ruff als primären Schnellprüfer einsetzt. Für `tests/`-Scopes fehlt ein offizieller, schneller `Linter`-Adapter für `F401`/`F821`/`E`/`I`/`UP`/`SIM`/`PT`.
- **Hypothese & Ziel-Skizze (`Soll`):** Ein schlanker, zum `Linter`-Protokoll konformer Adapter `Ruff` in `../../../../../../src/qb_cubie/core/linters/ruff.py` (re-exportiert in `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie`) schließt die IDE-Paritätslücke mit Sub-100ms-Latenz, fail-closed Prozess-/JSON-Vertrag und vollständig optionaler Tool-Auflösung ohne Änderung an `pyproject.toml`.

```text
class Ruff:
    def __init__(
        self,
        executable: Optional[Union[str, Sequence[str]]] = None,
        excludes: Optional[Sequence[str]] = None,
        *,
        select: Optional[Sequence[str]] = None,
        ignore: Optional[Sequence[str]] = None,
        isolated: bool = False,
        extra_args: Optional[Sequence[str]] = None,
    ) -> None: ...

Kommando-Aufbau:
1. exe_cmd = self._resolve_executable()  # explizit oder _ensure_installed("ruff", "QB_CUBIE_RUFF_PATH", in_linters_extra=False)
2. ["check", "--output-format=json", "--no-cache"]
3. ["--isolated"]                          (wenn isolated is True)
4. [f"--select={','.join(self._select)}"]  (wenn select nicht leer)
5. [f"--ignore={','.join(self._ignore)}"]  (wenn ignore nicht leer)
6. ["--extend-exclude", excl] für excl in sorted(self._excludes)  (nur bei isinstance(target, Path))
7. list(self._extra_args)
8. In _execute_subprocess:
   - str target:  cmd + ["-"] mit input=target
   - Path target: cmd + [str(target)]

Integritäts- & Exit-Code-Vertrag:
- Akzeptiert ausschließlich Exit-Code 0 (clean) oder 1 (Diagnosen gefunden).
- Exit-Code 2 (Usage-/Config-Fehler), negative Signale (-9, -15) oder andere Codes (127)
  -> RuntimeError("Linter 'Ruff' failed with exit code <rc>: Invalid process status...")
  (auch bei teilweiser JSON-Ausgabe und auch unter EBT(expect=False)!).
- Stdout MUSS eine gültige JSON-Liste strukturierter Objekte mit
  filename (str), message (str), location ({row: int, column: int}, keine bools)
  und nicht-leerem str in code oder name sein -> sonst RuntimeError("...Invalid JSON analysis").
- Exit-Code 1 mit leerer Liste [] -> RuntimeError("...Diagnostic status without diagnostics").

Mapping -> LinterDiagnostic:
- file_path  = item["filename"]
- linter_name = "Ruff"
- rule_id    = item.get("code") or item.get("name")
- line       = item["location"]["row"]
- column     = item["location"]["column"]
- message    = item["message"]
- severity   = item.get("severity") or "error"
- node_name  = item.get("name") or ""
- suggestions = item["fix"]["message"] (falls fix ein dict mit nicht-leerem str-Feld "message" ist, sonst None)
```

- **Gegenhypothese / Risiko:** (a) Ältere Ruff-Versionen (< 0.14) könnten bei Syntaxfehlern `code: null` oder kein `severity`-Feld liefern — durch Fallback `rule_id = item.get("code") or item.get("name")` und `severity = item.get("severity") or "error"` abgefangen. (b) Wenn `Ruff` auf einen fehlenden Pfad oder ein ungültiges Flag trifft, liefert Ruff Exit `2` — der Exit-Code-Guard wirft deterministisch `RuntimeError`. (c) Wenn `ruff` im `core`-Wheel-Profil nicht installiert ist, darf `import qb_cubie` / `import qb_cubie.core.linters.ruff` niemals scheitern — durch Lazy-Resolution in `_resolve_executable()` garantiert (`smoke_installed.py` bleibt grün). (d) Im `_installation_hint` darf für `ruff` nicht fälschlich behauptet werden, `qb-cubie[linters]` installiere `ruff` — über `in_linters_extra: bool = True` in `_ensure_installed` sauber getrennt.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, sobald (1) `import qb_cubie.core.linters.ruff` ohne installiertes `ruff` fehlschlägt, (2) `AstLinter(Ruff(isolated=True, select=["F401", "F821"])).check("import os\nprint(missing)\n")` nicht beide Codes `F401` und `F821` meldet, (3) Exit-Code `2`, `-9`, leeres Stdout `""`, `"[]"` bei Exit `1` oder `"[{}]"` nicht deterministisch zu `RuntimeError` führt oder (4) `qb_cubie.Ruff` / `qb_cubie.core.Ruff` / `qb_cubie.core.linters.Ruff` nicht identisch auf die Klasse auflösen.

---

### H4: Stil-Gate-, Typprüfungs- & Meta-Gate-Kompatibilität (`Style-Guide`, `test_lint.py`, `../../../../../../tests/tests_meta`)

- **Beobachteter Ist-Befund:** `../../../../../../tests/test_styleguide.py` erzwingt auf ganz `src/` hart `MODULE_LIMIT = 777` (Ziel `500`), `FUNCTION_LIMIT = 12` und einzeilige Docstrings. `tests/test_lint.py` prüft `src/` mit `ruff` (`E4,E7,E9,F`), `pylint` (`unreachable`) und `mypy` (`--warn-unreachable --check-untyped-defs`). `tests/tests_meta/test_gate_1..3.py` prüfen `src/` und `tests/` auf kanonische `qb_cubie`-Imports, Kreuzprodukte und einsame Negationen.
- **Hypothese & Ziel-Skizze (`Soll`):** Durch kleine, reine Validierungs- und Flag-Helfer (`_validate_bool`, `_validate_non_empty_str_sequence`, `_validate_executable`, `_collect_linters`, `_option_flags`, `_parse_item`) bleibt jede geänderte oder neue Funktion $\le 10$ Body-Zeilen, jede geänderte/neue Datei $\le 320$ Zeilen, jeder Docstring exakt einzeilig und jeder `STATE-GUARD` typkompatibel mit `mypy --warn-unreachable` (Parameter als `Any` an den Guard-Hilfsfunktionen, analog zu `service_core/guards.py` und `protocols.validate_bool_expect`).
- **Gegenhypothese / Risiko:** `mypy --warn-unreachable` markiert einen `isinstance(..., bool)`-Zweig als `[unreachable]`, wenn der statische Parametertyp bereits `bool` ist und die Typprüfung inline in `__init__` steht! **Prävention:** Guard-Aufrufe immer über typisierte Hilfsfunktionen mit `value: Any`-Signatur (`_validate_bool(strict, "strict")`) auslagern — exakt wie bereits bewährt in `qb_cubie.core.protocols.validate_bool_expect`!
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, sobald `../../../../../../tests/test_styleguide.py`, `tests/test_lint.py` (`ruff`, `pylint`, `mypy --warn-unreachable --check-untyped-defs`) oder `tests/tests_meta/test_gate_1..3.py` auch nur eine einzige Verletzung melden.

---

### H5: Präzise `NODE_LIVING_DOCS`-Synchronisation ohne Scope-Drift nach `RUN-5`

- **Beobachteter Ist-Befund:** Drei bestehende Handbücher dokumentieren explizit den alten `../../../../../../pyproject.toml`-Mangel bzw. das frühere Linter-Portfolio: `docs/core/GUIDE_Linter.md:10,67-78`, `docs/dev/core/DEV-GUIDE_2-5_Linter.md:53-75,89-91` und `docs/core/GUIDE_Contract-Semantics.md:322`. Zusätzlich listet `docs/GUIDE_Quality-Assurance.md:10,42` die verfügbaren Linter-Klassen auf.
- **Hypothese & Ziel-Skizze (`Soll`):** In `NODE_LIVING_DOCS` werden genau diese vier Dateien gegen den finalen Code aus `../../../../../../src` synchronisiert (inkl. ausführbarer `DocEnsurance`-Beispiele für `MyPy(warn_unreachable=True, check_untyped_defs=True)`, `AstLinter(..., keep_default_excludes=True)` und `Ruff(...)` in `GUIDE_Linter.md`), ohne das 2D-Suite-Layering aus `RUN-5` vorwegzunehmen.
- **Gegenhypothese / Risiko:** Ein `DocEnsurance`-Beispiel für `Ruff` in `GUIDE_Linter.md` könnte in einer Umgebung ohne `ruff` scheitern — im Repository-CI und lokalen `.venv` ist `ruff==0.17.4` fest in `dev` gepinnt, genau wie in `../../../../../../tests/test_lint.py` bereits vorausgesetzt.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, sobald `../../../../../../tests/test_doc_frame.py` oder `tests/test_doc_ensurance.py` nach `NODE_LIVING_DOCS` fehlschlägt oder noch veraltete Aussagen über fehlende `DEFAULT_EXCLUDES` bei `pyproject.toml` in den Handbüchern verbleiben.

---

## 4. Vier-Säulen-Meta-QA (Prüfsystem-Härtung vor `NODE_PHASE_RED`)

### 4.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Fallstrick 1 (`DEFAULT_EXCLUDES` ohne Positivkontrolle):** Ein Test, der nur prüft `AstLinter(Pylint()).check(root) == []` in einem Ordner mit `../../../../../../pyproject.toml` und `.venv/bad.py`, wäre subsumiert durch einen defekten Linter, der *gar nichts* mehr scannt! **Abhilfe in `PHASE_RED`:** Immer eine Positivkontrolle (fehlerhafte Datei `src/bad.py` neben `.venv/bad.py` und `pyproject.toml` liefert exakt die Diagnose aus `src/bad.py` und keine aus `.venv/`) **und** den Opt-out-Gegenbeleg (`keep_default_excludes=False` findet `.venv/bad.py`) kombinieren.
- **Fallstrick 2 (`MyPy`-Optionen nur über Kommandozeilen-Spy):** Ein reiner Spy-Test auf `cmd` prüft nur Flag-Strings, nicht aber, ob echtes `mypy 2.4.1` diese Flags ohne Exit `2` akzeptiert und ob `_MYPY_REGEX` das Ausgabeformat von `--strict` / `--warn-unreachable` parst. **Abhilfe in `PHASE_RED`:** Kombination aus (a) schnellen Command- & Process-Status-Tests mit `subprocess.run`-Spy **und** (b) echten End-to-End-Proben gegen `.venv`'s `mypy` und `ruff`!
- **Fallstrick 3 (`Ruff` `select` vs. `ignore`):** Ein Test nur mit `select=["F401"]` prüft `ignore` nicht. **Abhilfe:** Getrennte Kontrakte für `select` (blendet andere Regeln aus), `ignore` (unterdrückt spezifische Regel bei ansonsten aktiver Gruppe) und `isolated=True` (ignoriert lokale `../../../../../../pyproject.toml`-Ruff-Regeln).

### 4.2 Säule 2 — Prädikatenlogische Tautologien

- **Verbotene Muster in `PHASE_RED`:** Keine tautologischen Rückgabe-Prädikate wie `lambda diags: isinstance(diags, list)` oder `lambda diags: len(diags) >= 0` oder Disjunktionen wie `d.rule_id == "F401" or d.severity == "error"`.
- **Pflicht-Kalibrierung:** Jede positive Diagnose-Assertion prüft konjunktiv (`and`) mindestens `linter_name`, exakte `rule_id`, `line`, `severity` und (bei Datei-Targets) den erwarteten Dateipfad bzw. die exakte Anzahl der erwarteten Diagnosen. Bei `STATE-GUARD`-Tests immer `ExceptionExpectation(TypeError | ValueError, match=r"STATE-GUARD:")` statt unspezifischem `pytest.raises(Exception)`.

### 4.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Gefahr 1 (`MyPy` untypisierte Funktion ohne `check_untyped_defs`):** `MyPy(warn_unreachable=True).check("def f():\n    return 1\n    x = 2\n")` liefert `[]`, weil `mypy` untypisierte Funktionskörper ohne `--check-untyped-defs` gar nicht betritt! In `PHASE_RED` muss daher explizit (a) `warn_unreachable=True` an einer *typisierten* Funktion (`def f() -> int:`) **und** (b) `warn_unreachable=True, check_untyped_defs=True` an einer *untypisierten* Test-Funktion (`def test_f():`) geprüft werden.
- **Gefahr 2 (`Meta-Gate 3` — einsame Negationen):** Kein `EBT` darf ein `post={"quantor": "all", "states": [WorldState(..., expect=False)]}` ohne positives Soll-Ziel enthalten (`../../../../../../tests/tests_meta/test_gate_3.py`).
- **Gefahr 3 (`Meta-Gate 2` — Kreuzprodukte):** Keine Mehrfach-`pre`- + Mehrfach-`post`-Listen in einem `EBT`; stattdessen konsequent `@pytest.mark.parametrize` mit Einzelpaaren nutzen (`../../../../../../tests/tests_meta/test_gate_2.py`).
- **Gefahr 4 (`Ruff`-Test ohne echte Verzeichnis-Prüfung):** Ein Exclude-Test auf String-Targets wäre leerlaufend (Excludes greifen nur auf `Path`-Targets). Exclude-Tests müssen immer echte Verzeichnisse mit `Path`-Targets in `tmp_path` nutzen.

### 4.4 Säule 4 — Falsifizierbare Fehler- & Mutanten-Überlebens-Matrix (`M1`–`M16`)

Diese Matrix dient als direkte Bauvorlage für `NODE_PHASE_RED`. Jeder Mutant muss von dem benannten Pflicht-Test deterministisch abgefangen (rot gefärbt) werden:

| ID | Plausibler Defekt / Mutant im Zielcode | Abfangender Pflicht-Test in `NODE_PHASE_RED` | Erwartetes Rotsignal bei aktivem Mutanten |
| :-: | :--- | :--- | :--- |
| **M1** | `MyPy()` Default-Konstruktor hängt ungewollt neue Flags (`--strict`, `--warn-unreachable`, `--check-untyped-defs`, `--config-file`) an. | Bestehende `test_mypy_analysis_integrity.py` & `test_mypy_process_status.py` + dedizierter Default-Kommando-Vertrag. | Exakter `calls == [["mypy-test-double", "--show-error-codes", "--no-error-summary", ...]]`-Vergleich schlägt fehl. |
| **M2** | `MyPy(warn_unreachable=True, check_untyped_defs=True)` vergisst eines der beiden Flags oder hängt sie hinter `-c`/Target an. | Echter `MyPy`-Lauf auf untypisierter `def test_dead(): return 1; x = 2` + Command-Spy-Test. | Liefert `[]` statt `rule_id == "unreachable"` oder MyPy bricht mit Exit `2` ab. |
| **M3** | `MyPy(strict=True)`, `config_file=...` oder `extra_args=[...]` fehlt im Befehl, wird überschrieben oder zerstört die Reihenfolge. | Parametrisierter Command-Spy-Test für Einzeloptionen & Kombination + echter `strict=True`-Lauf (`no-untyped-def`). | CLI-Argumentliste verfehlt Soll-Sequenz oder `strict=True` meldet `[]` auf untypisierter Funktion. |
| **M4** | `MyPy` `STATE-GUARD` akzeptiert ungültige Typen/Werte (`strict=1`, `warn_unreachable="true"`, `check_untyped_defs=None`, `config_file=""`, `config_file=123`, `extra_args="--strict"`, `extra_args=[""]`, `excludes=".venv"`). | Parametrisierter `STATE-GUARD`-Vertrag mit `ExceptionExpectation(TypeError/ValueError, match=r"STATE-GUARD:")`. | Konstruktor/Methode wirft keine oder die falsche Exception ohne `STATE-GUARD:`. |
| **M5** | `MyPy` mit ungültigem `extra_args`-Flag oder fehlendem `config_file` (Exit `2`) oder mehrzeiliger Ausgabe verschluckt Fehler als `[]`. | Process-Status- & Real-Subprocess-Test (`extra_args=["--definitely-unknown-flag"]` $\to$ `RuntimeError`). | Kein `RuntimeError` oder `case.run_trace` nicht `None`. |
| **M6** | `AstLinter` überspringt `DEFAULT_EXCLUDES` (`.venv`, `__pycache__`, `.git`), sobald `../../../../../../pyproject.toml` im Zielordner liegt. | Verzeichnis-Fixture mit `../../../../../../pyproject.toml` + `.venv/bad.py` + `__pycache__/bad.py` + `src/bad.py` gegen `AstLinter(Pylint())`, `AstLinter(CstLinter(...))`, `AstLinter(Ruff(isolated=True))` + Positivkontrolle auf `src/bad.py`. | Diagnosen aus `../../../../../../.venv` oder `__pycache__/` tauchen im Ergebnis auf (oder `src/bad.py` fehlt). |
| **M7** | `AstLinter(..., keep_default_excludes=False)` injiziert `DEFAULT_EXCLUDES` trotzdem (oder prüft weiter `_has_native_config`). | Verzeichnis-Fixture *ohne* `../../../../../../pyproject.toml` mit `.venv/bad.py` gegen `AstLinter(CstLinter([rule], keep_default_excludes=False), keep_default_excludes=False)` und `AstLinter(Pylint(), keep_default_excludes=False)`. | `.venv/bad.py` wird fälschlich ignoriert (`[]`) statt gemeldet. |
| **M8** | `AstLinter(..., excludes=["custom"])` oder `register_excludes(...)` überschreibt `DEFAULT_EXCLUDES`, akzeptiert bare `str` oder non-bool `keep_default_excludes`. | Additivitäts-Test (`.venv` + `custom` beide ausgeschlossen, `src/bad.py` gemeldet) + `STATE-GUARD`-Tests (`keep_default_excludes=1`, `excludes="custom"`, `register_excludes(".venv")`). | Entweder `.venv` oder `custom` wird gescannt, oder fehlender `TypeError("STATE-GUARD: ...")`. |
| **M9** | `CstLinter(rules)` standalone scannt `.venv`/`__pycache__` im Default (`keep_default_excludes=True`), oder ignoriert `.venv` trotz `keep_default_excludes=False`, oder akzeptiert bare `str` in `excludes`. | Standalone-`CstLinter`-Tests in `tmp_path` für Default (`keep_default_excludes=True`), Opt-out (`keep_default_excludes=False`), Additivität (`excludes=["extra"]`) und `STATE-GUARD`s. | Falsche Treffermenge oder fehlende `STATE-GUARD`-Exception. |
| **M10** | `Ruff` fehlt in `qb_cubie`, `qb_cubie.core` oder `qb_cubie.core.linters` (`__all__`), oder der Modulimport schlägt ohne installiertes `ruff` fehl. | Export-Identitätstest (`qb_cubie.Ruff is qb_cubie.core.Ruff is qb_cubie.core.linters.Ruff`) + Missing-Binary-Test (`monkeypatch` auf `shutil.which`/`find_spec`/Env-Var $\to$ `RuntimeError` mit `QB_CUBIE_RUFF_PATH` und ohne falschen `qb-cubie[linters]`-Hinweis). | `ImportError`/`AttributeError`, Export-Mismatch oder falscher Installationshinweis. |
| **M11** | `Ruff.check` erkennt `F401`/`F821` auf In-Memory-Strings oder Dateien nicht, oder befüllt `LinterDiagnostic` falsch (`linter_name`, `rule_id`, `line`, `column`, `message`, `severity`, `suggestions`). | Echte `Ruff(isolated=True, select=["F401", "F821"])`-Verträge auf In-Memory-String (`"import os\nprint(missing)\n"`) und Datei (`tmp_path`), plus Clean-Probe (`[]`) und Syntaxfehler-Probe (`invalid-syntax`). | Fehlende Codes, falsche Koordinaten/Felder oder Absturz auf Syntaxfehler. |
| **M12** | `Ruff` ignoriert `select`, `ignore`, `isolated`, `extra_args` oder `--extend-exclude` (bei Verzeichnissen mit `../../../../../../pyproject.toml`). | Command-Spy-Tests für alle Flags + echte `Ruff`-Tests (z. B. `ignore=["F401"]` unterdrückt `F401`, lässt `F821` durch; Verzeichnis-Exclude überspringt `.venv` & `custom`). | Falsches CLI-Kommando, ungefilterte Regel oder gescanntes Exclude-Verzeichnis. |
| **M13** | `Ruff` behandelt Exit-Code `2`, `-9`, `-15` oder `127` (auch bei Teil-JSON oder unter `EBT(..., expect=False)`) als reguläres Ergebnis statt Tool-Fehler. | Parametrisierte Process-Status-Tests (`returncode in [-9, -15, 2, 127]`, silent/stderr/empty-json/partial-json, inkl. `expect=False` und echtem Python-Subprozess `SystemExit(2)`). | Kein `RuntimeError`, Reporter wird ausgelöst oder `case.run_trace` ist nicht `None`. |
| **M14** | `Ruff` akzeptiert leeres Stdout `""` (bei Exit `0`/`1`), `"[]"` bei Exit `1`, kaputtes JSON (`"[broken"`, `"{}"`, `"null"`) oder unvollständige Objekte (`[{}]`, fehlendes `location.row`/`column`, `bool` als Zeile) stillschweigend. | Parametrisierte JSON-Integritätstests analog zu `test_pylint_analysis_integrity.py`. | Kein `RuntimeError` mit `Ruff` und `Invalid JSON analysis` bzw. `Diagnostic status without diagnostics`. |
| **M15** | `Ruff` `STATE-GUARD` akzeptiert `isolated=1`, `select="F401"`, `ignore="E501"`, `extra_args="--isolated"`, `excludes=".venv"`, `select=[""]`, `executable=[]` oder `register_excludes(".venv")`. | Parametrisierter `STATE-GUARD`-Vertrag für Konstruktor und `register_excludes`. | Keine `TypeError`/`ValueError` mit `STATE-GUARD:`. |
| **M16** | Stil-, Typ- oder Meta-Gate-Regression in `../../../../../../src` oder `tests/` (`FUNCTION_LIMIT > 12`, mehrzeiliger Docstring, `mypy --warn-unreachable`, `src.qb_cubie`-Import, Kreuzprodukt, einsame Negation). | Bestehende Gates `../../../../../../tests/test_styleguide.py`, `tests/test_lint.py`, `tests/tests_meta/test_gate_1..3.py`. | Deterministischer Gate-Fehlschlag mit Datei- und Zeilenangabe. |

---

## 5. Entscheidungsmatrix (`E1`–`E5`) für *Consent-by-Exception*

Für den Folge-Knoten (`NODE_PHASE_RED`) genügt **`EMPFEHLUNGEN: ALLE`** (bereits in [`RUN-2.md`](RUN-2.md) freigegeben), sofern keine ausdrückliche Abweichung benannt wird:

| ID | Entscheidungsfrage | Geprüfte Optionen | **Standard-Empfehlung (`EMPFEHLUNGEN: ALLE`)** | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- | :--- |
| **E1** | **`MyPy`-Adapter-Optionen** | **A:** Nur `extra_args`<br/>**B:** Benannte Opt-in-Flags (`strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`) + `extra_args` + `STATE-GUARD`s<br/>**C:** Neue Default-Flags an `MyPy()` | **Option B (Standard-Empfehlung):** Keyword-only Opt-in-Optionen `strict=False`, `warn_unreachable=False`, `check_untyped_defs=False`, `config_file=None`, `extra_args=None` + strikte `STATE-GUARD`s; `MyPy()` bleibt zu 100 % rückwärtskompatibel. | Option A verschlechtert Ergonomie & Typprüfung; Option C bricht bestehende Integritätstests (`test_mypy_analysis_integrity.py:52`, `test_mypy_process_status.py:51`). |
| **E2** | **`AstLinter`- & `CstLinter`-Exclude-Schutz trotz `../../../../../../pyproject.toml`** | **A:** Nur `AstLinter` mit Legacy-Fallback auf `_has_native_config` bei `False`<br/>**B:** Symmetrisches `keep_default_excludes: bool = True` in `AstLinter` (inkl. optionalem `excludes`) & `CstLinter`, eindeutiges Opt-out bei `False`, `STATE-GUARD` gegen bare `str`<br/>**C:** TOML-Inhalts-Parsing für `[tool.*]` | **Option B (Standard-Empfehlung):** `keep_default_excludes: bool = True` schützt `DEFAULT_EXCLUDES` unabhängig von `../../../../../../pyproject.toml`; `keep_default_excludes=False` schaltet Auto-Injektion deterministisch ab; `CstLinter` nutzt `service_core.workspace.normalize_excludes`. | Option A erzeugt überraschendes Verhalten bei `keep_default_excludes=False` ohne `../../../../../../pyproject.toml` und lässt `CstLinter` ungeschützt; Option C erhöht Komplexität unnötig. |
| **E3** | **Optionaler `Ruff`-Adapter vs. Built-in-`CstRule`s** | **A:** Offizieller optionaler `Ruff`-Adapter (`../../../../../../src/qb_cubie/core/linters/ruff.py`, JSON, Exit-/Integritäts-Guard, Re-Exporte, `pyproject.toml` unverändert)<br/>**B:** Nur Built-in-`CstRule`s (`NoUnusedImportRule`, `NoRedundantParenthesesRule`)<br/>**C:** Kombination aus `Ruff` + Built-in-`CstRule`s + `pyproject.toml[linters]` | **Option A (Standard-Empfehlung):** `Ruff`-Adapter (`select`, `ignore`, `isolated`, `extra_args`, `excludes`, `QB_CUBIE_RUFF_PATH`, `in_linters_extra=False` im Hint) mit Re-Export in `qb_cubie.core.linters`, `qb_cubie.core`, `qb_cubie` ohne neue Pflicht-Dependency und ohne `../../../../../../pyproject.toml`-Diff. | Option B schließt die IDE-Lücke nur bruchstückhaft und erzeugt False Positives; Option C kollidiert mit `RUN-4` und der `PHASE_GREEN`-Allowlist (`src/**/*.py`). |
| **E4** | **`Style-Guide`- & Architektur-Sicherung** | **A:** Inline-Implementierung in bestehenden `__init__`/`_build_command`-Methoden<br/>**B:** Pure Worker-Helfer (`_validate_bool`, `_validate_non_empty_str_sequence`, `_option_flags`, `_parse_item`) mit `value: Any`-Signaturen für `mypy --warn-unreachable` | **Option B (Standard-Empfehlung):** Konsequenter Worker-Zuschnitt ($\le 10$ Body-Zeilen pro Funktion, einzeilige Docstrings, Module $\le 320$ Zeilen, keine `unreachable`-Kollisionen) + volle Einhaltung von `test_styleguide.py`, `test_lint.py` und `test_gate_1..3.py`. | Option A sprengt `FUNCTION_LIMIT = 12` in `AstLinter.__init__` / `MyPy._build_command` und erzeugt `mypy --warn-unreachable`-Warnungen an `bool`-Guards. |
| **E5** | **`NODE_LIVING_DOCS`-Ziele** | **A:** Nur `GUIDE_Linter.md` + `DEV-GUIDE_2-5_Linter.md`<br/>**B:** `GUIDE_Linter.md`, `DEV-GUIDE_2-5_Linter.md`, `GUIDE_Contract-Semantics.md` (Z. `322`) + minimale `Ruff`-Nennung in `GUIDE_Quality-Assurance.md` (Z. `10`, `42`)<br/>**C:** Zusätzlich 2D-Suite-Layering vorziehen | **Option B (Standard-Empfehlung):** Behebt jede direkt betroffene veraltete Aussage (inkl. `GUIDE_Contract-Semantics.md:322`), ergänzt `DocEnsurance`-verifizierte Beispiele für `MyPy`-Optionen, `keep_default_excludes` und `Ruff`, ohne `RUN-5` vorzugreifen. | Option A hinterlässt eine faktisch falsche Aussage in `GUIDE_Contract-Semantics.md:322`; Option C verletzt die Scope-Schranke zu `RUN-5`. |

---

## 6. Gate-Kollisionsprobe & Übergabe-Bauplan für `NODE_PHASE_RED`

### 6.1 Gate-Kollisions- & Generalisierungsprobe

- **`../../../../../../tests/wheel/smoke_installed.py`:** `Ruff` importiert keine Drittpakete auf Modulebene (`json`, `subprocess`, `pathlib`, `typing`). Damit besteht `pkgutil.walk_packages` im `core`-Wheel-Profil ebenso wie `all(hasattr(qb_cubie, name) for name in qb_cubie.__all__)`. Da `../../../../../../pyproject.toml` unverändert bleibt, bricht auch `test_linter_runtime_dependencies()` nicht.
- **`tests/tests_core/tests_linters/test_mypy_*.py`:** Alle bestehenden `MyPy()`-Tests behalten ihre exakten CLI-Kommandos; `AstLinter(MyPy())` auf String-Targets sendet weiterhin keine `--exclude`-Flags (`isinstance(target, Path)`-Bedingung bleibt erhalten).
- **`../../../../../../tests/tests_core/tests_services/tests_doc_ensurance`:** `DocEnsurance` nutzt `AstLinter(MyPy())` und `Pylint()` auf In-Memory-Strings — `Ruff(isolated=True)` folgt exakt demselben `Linter`-Protokoll und lässt sich generalisiert ebenfalls in `AstLinter` und `DocEnsurance` einsetzen (Generalisierungsprobe bestanden).
- **`tests/tests_meta/test_gate_1..3.py`:** Alle neuen Tests in `NODE_PHASE_RED` müssen kanonisch aus `qb_cubie` importieren, Einzelpaare via `@pytest.mark.parametrize` statt Kreuzprodukten nutzen und auf einsame Negationen verzichten.

### 6.2 Empfohlener Dateizuschnitt für `NODE_PHASE_RED` (`../../../../../../tests`-Allowlist)

1. `../../../../../../tests/tests_core/tests_linters/test_mypy_options.py` *(neu)*: Deckt Mutanten **`M1`–`M5`** ab (Default-Rückwärtskompatibilität, `strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`, `extra_args`, `STATE-GUARD`s, Exit-`2`-Integrität, echte `mypy`-End-to-End-Proben).
2. `../../../../../../tests/tests_core/tests_linters/test_linter_excludes.py` *(neu)*: Deckt Mutanten **`M6`–`M9`** ab (`AstLinter` mit `pyproject.toml` + `.venv`/`__pycache__` + Positivkontrolle, `keep_default_excludes=False`, additives `excludes`/`register_excludes`, `CstLinter` standalone Default & Opt-out, `STATE-GUARD`s).
3. `../../../../../../tests/tests_core/tests_linters/test_ruff.py` *(neu)*: Deckt Mutanten **`M10`–`M15`** ab (Re-Exporte & Missing-Binary-Hint, In-Memory & Datei-Funde `F401`/`F821`/`invalid-syntax`, `select`/`ignore`/`isolated`/`extra_args`/`--extend-exclude`, Prozess-Status-Guard `[-9, -15, 2, 127]` inkl. `EBT(expect=False)` & realem Subprozess, JSON-Integritäts-Guard, `STATE-GUARD`s).
4. Hygiene-Pflicht (`F3` vor Freeze): `.venv/bin/ruff check <neue_tests>`, `MYPYPATH=src .venv/bin/mypy <neue_tests>` und Bestand grün (`.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_mypy_analysis_integrity.py tests/tests_core/tests_linters/test_mypy_process_status.py tests/tests_core/tests_linters/test_pylint_analysis_integrity.py tests/tests_core/tests_linters/test_linter_cst.py tests/tests_meta/test_gate_1.py tests/tests_meta/test_gate_2.py tests/tests_meta/test_gate_3.py`).

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../../../../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../../../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../../../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../../../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../../../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../../../../README.md)  
[↦ | Core-Dokumentation | ↤](../../../../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../../../../dev/README.md)  
[↦ | Core-Internals | ↤](../../../../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../../../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../../../../feature-drafts/virtualization/README.md)  

[↦ | Hypothesen: `RUN-1` — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` | ↤](HYPOTHESIS_RUN-1.md)  
[↦ | Hypothesen: `RUN-2` — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität | ↤](./HYPOTHESIS_RUN-2.md)  
[↦ | RUN-1: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` (Voll-autonomer TGD-Zyklus) | ↤](RUN-1.md)  
[↦ | RUN-1 Summary: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` | ↤](RUN-1_SUMMARY.md)  
[↦ | RUN-2: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-2.md)  
[↦ | RUN-3: Vektor 4 — `RBT`-Rückgabewert & `JsonReporter`-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-3.md)  
[↦ | RUN-4: Vektor 2 — Exportierbare Built-in Meta-Gate-Regeln (Voll-autonomer TGD-Zyklus) | ↤](RUN-4.md)  
[↦ | RUN-5: Vektor 5 — 2D-Suite-Layering in `GUIDE_Quality-Assurance.md` (`NODE_LIVING_DOCS`) | ↤](RUN-5.md)  
[↦ | SERIES: `ask-the-docs`-Praxis-Optimierungen für `qb-cubie` (`RUN-1` .. `RUN-5`) | ↤](SERIES.md)  

</div>
<!-- /qb:frame -->
