# GREEN_AUDIT — `RUN-006` / `PHASE_GREEN` (Cross-Platform `win32` MyPy Diagnostics in 4 Frozen Test Modules)

**Status: OPEN (Escalated from PHASE_GREEN)**

Gemäß [`docs/tgd/NODE_PHASE_GREEN.md`](../docs/tgd/NODE_PHASE_GREEN.md) (Ausgang B — Kontrollierte Eskalation über die optionale Rückwärtstür) wurde während `PHASE_GREEN` **keine Datei unter `src/**/*.py`, `tests/**/*.py`, `docs/**/*.md` oder Root-`*.md` verändert**.

---

## 1. Verifikation von `src/` und aller unstrittigen Gates

`src/` weist **`0` Defekte** auf; sämtliche Cross-Platform-, Lint-, Stil-, Funktional- und beobachtenden Doku-Gates außerhalb des `win32`-`tests/`-MyPy-Laufs bestehen 100 % grün:

| Gate / Kommando | Ergebnis | Bemerkung |
| :--- | :--- | :--- |
| `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py -k "not win32"` | **`24 passed, 1 deselected in 33.70s`** | Deckt u. a. `test_src_lint[ruff\|pylint\|mypy]`, `test_all_tests_lint[ruff\|pylint\|mypy]`, `test_all_tests_mypy_cross_platform[linux\|darwin]`, `test_src_has_no_inline_suppressions` und `test_all_tests_have_no_inline_suppressions` ab |
| `.venv/bin/python -m pytest -q tests/tests_core/tests_arenas/test_cross_platform_shebangs_and_typing.py` | **`9 passed in 5.79s`** | Inkl. `test_src_mypy_passes_for_all_ci_platforms` (`linux`, `darwin`, `win32`) |
| `.venv/bin/python -m pytest -q tests/test_styleguide.py` | **`13 passed in 1.39s`** | Alle aktiven Stil-Gates grün |
| `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` | **`Success: no issues found in 69 source files`** (Exit `0`) | Direkt-Prüfer `src/` ohne Fehler |
| `.venv/bin/ruff check --isolated --select=E4,E7,E9,F src/` | **`All checks passed!`** (Exit `0`) | Hinweis: Bare `.venv/bin/ruff check src/` ohne das Projekt-Linterprofil meldet 429 Default-Format/Import-Sortier-Hinweise (`I001`, `RUF022` etc., Exit `1`); bare `.venv/bin/pylint src/qb_cubie` ohne `--disable=all --enable=unreachable` bewertet `8.62/10` (Exit `30`). Im maßgeblichen Projekt-Profil (`tests/test_lint.py::test_src_lint`) bestehen `Ruff` (`E4,E7,E9,F,BLE001,S102,B010` + zentrale `LintWaiver`) und `Pylint` (`--disable=all --enable=unreachable`) mit `0` Diagnosen |
| `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | **`2866 passed, 12 skipped, 175 deselected, 6 warnings in 253.14s (0:04:13)`** | Vollständige funktionale `not slow`-Suite ohne Regression |
| `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | **`2 passed in 27.58s`** | Rein beobachtend (*Diagnose-statt-Edit-Regel*, `0` Edits in `docs/`) |

### Handoff-Backlog für `NODE_LIVING_DOCS` (`Diagnose-statt-Edit`)
- `tests/test_doc_frame.py` und `tests/test_doc_ensurance.py` laufen aktuell grün (`2 passed`).
- Inhaltlicher Nachzug für `NODE_LIVING_DOCS` nach Abschluss von `NODE_GREEN_AUDIT`:
  - `CI_PLATFORM_STATUS.md` steht inhaltlich noch auf dem `v0.1.7`-/Run-`49273649008`-Stand (`RUN-005`) und sollte um die `RUN-006`-Erkenntnisse (aufgedecktes `v0.1.8`/`windows-2022`-Step-`8`-MyPy-Problem und neues Cross-Platform-`tests/`-MyPy-Gate) sowie den jeweils aktuellen CI-Vorbehalt ergänzt werden.
  - `KNOWN_ISSUES.md` / `CHANGELOG.md` in `NODE_LIVING_DOCS` gegen den finalen `RUN-006`-Endstand abgleichen.

---

## 2. Reproduzierter RED-Vertragsfehlschlag & betroffene Testdateien

Kommando:
```bash
.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py -k "test_all_tests_mypy_cross_platform and win32"
```

Exakte Ausgabe (`Exit-Code 1`):
```text
F                                                                        [100%]
=================================== FAILURES ===================================
__________________ test_all_tests_mypy_cross_platform[win32] ___________________

platform = 'win32'
tmp_path = PosixPath('/tmp/pytest-of-symphonie/pytest-61/test_all_tests_mypy_cross_plat0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x70ab4ba3cfc0>

    @pytest.mark.parametrize("platform", ("linux", "darwin", "win32"))
    def test_all_tests_mypy_cross_platform(
        platform: str,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Run MyPy across tests/ for all CI target platforms with identical flags and excludes."""
        _assert_tests_root_non_empty()
        assert ALL_TESTS_EXCLUDES == (".arenas", "tests/fixtures/bad_code.py")
        monkeypatch.delenv("MYPYPATH", raising=False)
        linter = AstLinter(_build_mypy(tmp_path, platform=platform), excludes=ALL_TESTS_EXCLUDES)
        diagnostics = linter.check(TESTS_ROOT)
>       assert diagnostics == [], _format_diagnostics(diagnostics)
E       AssertionError: Found 6 diagnostic(s):
E         [Mypy] tests/tests_core/tests_arenas/test_ebt_resource_limits.py:91:42 attr-defined: Module has no attribute "SIGKILL"; maybe "SIGILL"?
E         [Mypy] tests/tests_core/tests_arenas/test_ebt_resource_limits.py:95:13 attr-defined: Module has no attribute "killpg"
E         [Mypy] tests/tests_core/tests_arenas/test_ebt_resource_limits.py:95:36 attr-defined: Module has no attribute "SIGKILL"; maybe "SIGILL"?
E         [Mypy] tests/tests_user_workflows/test_quality_gate.py:63:22 attr-defined: Module has no attribute "SIGKILL"; maybe "SIGILL"?
E         [Mypy] tests/tests_core/tests_linters/test_linter_cst.py:125:5 attr-defined: Module has no attribute "mkfifo"
E         [Mypy] tests/tests_core/tests_linters/test_meta_gate_rules.py:194:5 attr-defined: Module has no attribute "mkfifo"
E       assert [LinterDiagno...estions=None)] == []
E         
E         Left contains 6 more items, first extra item: LinterDiagnostic(file_path='tests/tests_core/tests_arenas/test_ebt_resource_limits.py', linter_name='Mypy', rule_id='a...e='Module has no attribute "SIGKILL"; maybe "SIGILL"?', severity='error', node_type='', node_name='', suggestions=None)
E         Use -v to get more diff

tests/test_lint.py:320: AssertionError
=========================== short test summary info ============================
FAILED tests/test_lint.py::test_all_tests_mypy_cross_platform[win32] - Assert...
1 failed, 24 deselected in 4.31s
```

### Exakte Fundstellen in den 4 eingefrorenen Testmodulen

Alle `6` Diagnosen liegen ausschließlich innerhalb von `tests/` in `4` während `PHASE_GREEN` eingefrorenen Testdateien (`0` Diagnosen in `src/`):

1. **`tests/tests_core/tests_arenas/test_ebt_resource_limits.py`** (`3` Diagnosen):
   - Modul-Guard (`22-24`): `pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Independent process-tree watchdog uses /proc")`
   - Funktion `_probe(directory, config, *, watchdog=15)` (`47-98`), `finally:`-Cleanup:
     - Zeile `91:42`: `os.kill(identity[0], signal.SIGKILL)` (`attr-defined`: `SIGKILL`)
     - Zeile `95:13`: `os.killpg(process.pid, signal.SIGKILL)` (`attr-defined`: `killpg`)
     - Zeile `95:36`: `os.killpg(process.pid, signal.SIGKILL)` (`attr-defined`: `SIGKILL`)
2. **`tests/tests_user_workflows/test_quality_gate.py`** (`1` Diagnose):
   - Funktion `test_silent_tool_crash_never_becomes_a_clean_gate` (`47-73`):
     - Laufzeit-Skip (`49-50`): `if exit_kind == "sigkill" and os.name != "posix": pytest.skip("POSIX signal termination is tested on POSIX only")`
     - Zeile `63:22`: `expected_code = -signal.SIGKILL if exit_kind == "sigkill" else int(exit_kind.split('-')[1])` (`attr-defined`: `SIGKILL`)
3. **`tests/tests_core/tests_linters/test_linter_cst.py`** (`1` Diagnose):
   - Funktion `test_cstlinter_rejects_unsuitable_path` (`121-130`):
     - Dekorator (`121`): `@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX mkfifo required")`
     - Zeile `125:5`: `os.mkfifo(fifo_path)` (`attr-defined`: `mkfifo`)
4. **`tests/tests_core/tests_linters/test_meta_gate_rules.py`** (`1` Diagnose):
   - Funktion `test_source_linter_rejects_unsuitable_path` (`190-197`):
     - Dekorator (`190`): `@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX mkfifo required")`
     - Zeile `194:5`: `os.mkfifo(fifo_path)` (`attr-defined`: `mkfifo`)

---

## 3. Sachliche Gegenüberstellung mit den geltenden Verträgen

1. **`tests/test_lint.py` (`test_all_tests_mypy_cross_platform` & `NoInlineSuppressionRule`):**
   - `tests/test_lint.py:238-243,308-320` erzwingt `MyPy(warn_unreachable=True, check_untyped_defs=True, extra_args=("--warn-unused-ignores", ..., "--platform", platform))` mit `ALL_TESTS_EXCLUDES = (".arenas", "tests/fixtures/bad_code.py")` über `("linux", "darwin", "win32")`.
   - `tests/test_lint.py:508-513` verbietet über `NoInlineSuppressionRule` sämtliche Inline-Suppressions (`# type: ignore[...]`, `# noqa`, `# pylint: disable`, `# pyright: ignore`) über ganz `tests/` (exkl. `.arenas`).
   - Pytest-Skip-Guards (`pytestmark = skipif(...)`, `@pytest.mark.skipif(not hasattr(os, "mkfifo"), ...)`, `if exit_kind == "sigkill" and os.name != "posix": pytest.skip(...)`) schützen die Ausführung zur Laufzeit, schränken aber den statischen Typeshed-Kontext für `signal` und `os` unter `--platform win32` nicht ein. Durch `check_untyped_defs=True` prüft MyPy auch untypisierte Testfunktionen wie `_probe` und `test_silent_tool_crash_never_becomes_a_clean_gate`.
2. **`src/`-Vertrag und Parität (`src/qb_cubie/core/arenas/_process.py`):**
   - `src/` erfüllt bereits alle Multi-Plattform-MyPy-Verträge (`test_src_mypy_passes_for_all_ci_platforms` `3 passed`; `src/qb_cubie/core/arenas/_process.py:154,159` löst `SIGKILL` und `os.killpg` dynamisch per `getattr` auf). Keine produktive Codeänderung in `src/` kann die `6` `attr-defined`-Diagnosen in den `4` Testmodulen beheben.
3. **`docs/GUIDE_Quality-Assurance.md` (§2, §3, §6) & `docs/GUIDE_TGD.md` (§1):**
   - Unter `PHASE_GREEN`-Test-Freeze (`PM1`) sind Änderungen an `tests/**/*.py` strikt untersagt. Ein Editieren der `4` Testmodule in `PHASE_GREEN` oder ein Aufweichen von `tests/test_lint.py` würde den TGD-Vertrag verletzen. Die vorgesehene Reaktion ist die kontrollierte Eskalation an `NODE_GREEN_AUDIT` über `tests/GREEN_AUDIT.md`.

---

## 4. Konkrete Lösungsoptionen ohne Aufweichung

### Option 1 (Empfohlen): Capability-Auflösung via `getattr(..., None)` + Fail-Loud `RuntimeError`

- **`0` Assertion-Edits an `tests/test_lint.py::test_all_tests_mypy_cross_platform`** — das neue Cross-Platform-Gate bleibt bitidentisch unverändert.
- **Erhalt aller bestehenden Laufzeit-Checks & Plattform-Guards:** Äußere Skip-Guards (`pytestmark`, `os.name != "posix"`, `not hasattr(os, "mkfifo")`) bleiben unverändert. Fehlt eines der erwarteten POSIX-Symbole bei nicht-geskipptem Testlauf dennoch, bricht der Test laut (`raise RuntimeError(...)`) statt mit stillem `pytest.skip`, `return` oder einem `SIGTERM`-Fallback ab (Schutz gegen *Vacuous Passes* und kaputten `ignores-sigterm`-Cleanup).
- **`0` Inline-Suppressions:** Vollständig konform mit `NoInlineSuppressionRule`, `Ruff`, `Pylint` (`--enable=unreachable`) und `MyPy --warn-unreachable --check-untyped-defs --warn-unused-ignores` auf `linux`, `darwin` und `win32`.

Konkrete Umsetzung in den `4` betroffenen Testdateien:

1. **`tests/tests_core/tests_arenas/test_ebt_resource_limits.py` (`_probe`, vor `subprocess.Popen` / `try:` aufrufen, damit ein `RuntimeError` im `finally:` niemals eine primäre `try:`-Exception maskiert):**
   ```python
   sigkill = getattr(signal, "SIGKILL", None)
   killpg = getattr(os, "killpg", None)
   if sigkill is None or killpg is None:
       raise RuntimeError("signal.SIGKILL and os.killpg are required on Linux")
   ```
   Anschließend im `finally:`-Block (Zeilen `91` und `95`):
   ```python
   os.kill(identity[0], sigkill)
   ...
   killpg(process.pid, sigkill)
   ```
2. **`tests/tests_user_workflows/test_quality_gate.py` (`test_silent_tool_crash_never_becomes_a_clean_gate`, bei unverändertem `os.name != "posix"`-Skip auf Zeilen `49-50`):**
   ```python
   if exit_kind == "sigkill":
       sigkill = getattr(signal, "SIGKILL", None)
       if sigkill is None:
           raise RuntimeError("signal.SIGKILL is required on POSIX")
       expected_code = -sigkill
   else:
       expected_code = int(exit_kind.split("-")[1])
   ```
3. **`tests/tests_core/tests_linters/test_linter_cst.py` (`test_cstlinter_rejects_unsuitable_path`, bei unverändertem `@pytest.mark.skipif`):**
   ```python
   mkfifo = getattr(os, "mkfifo", None)
   if mkfifo is None:
       raise RuntimeError("os.mkfifo is required when test is not skipped")
   fifo_path = tmp_path / "named_pipe"
   mkfifo(fifo_path)
   ```
4. **`tests/tests_core/tests_linters/test_meta_gate_rules.py` (`test_source_linter_rejects_unsuitable_path`, bei unverändertem `@pytest.mark.skipif`):**
   ```python
   mkfifo = getattr(os, "mkfifo", None)
   if mkfifo is None:
       raise RuntimeError("os.mkfifo is required when test is not skipped")
   fifo_path = tmp_path / "named_pipe"
   mkfifo(fifo_path)
   ```

### Option 2 (Verworfen / Unterlegen): `sys.platform`-Verzweigungen (`if sys.platform != "win32":` / `if sys.platform == "win32": pytest.skip(...)`)

Warum Option 2 unter `--warn-unreachable` und den bestehenden Capability-Checks deutlich unterlegen ist:
1. **`[unreachable]`-Kollision unter `--warn-unreachable`:** Ein Guard `if sys.platform == "win32": pytest.skip(...)` vor `os.mkfifo(...)` führt unter `--platform win32` sofort zu `error: Statement is unreachable [unreachable]`, weil `pytest.skip` als `NoReturn` typisiert ist.
2. **Versagen bei kombinierten Bedingungen (`test_quality_gate.py`):** Bei `if exit_kind == "sigkill" and sys.platform == "win32": pytest.skip(...)` verengt MyPy das `signal`-Modul für den nachfolgenden Ausdruck `-signal.SIGKILL` auf Zeile `63` **nicht** (`attr-defined` bleibt bestehen).
3. **Blinder Block & *Vacuous-Pass*-Risiko:** Ein vollständiger `if sys.platform != "win32": ...`-Ast deaktiviert unter `--platform win32` die Typprüfung für den gesamten eingeschlossenen Testkörper und erzeugt bei fehlendem `else: pytest.skip(...)` einen stillen *Vacuous Pass* auf Windows.
4. **Inkonsistenz zum Bestand:** Widerspricht den bestehenden Capability-Checks via `hasattr(os, "mkfifo")`, `getattr(os, "geteuid", ...)` (`test_arena_readonly_symlink_cleanup.py:27`) und `getattr` in `src/qb_cubie/core/arenas/_process.py:154,159`.

*(Hinweis: Eine dritte Umgehung über modulweite `[[tool.mypy.overrides]]` in `pyproject.toml` würde statische Typfehler wie API-Tippfehler gegen `qb_cubie`/`EBT` in allen 4 Testmodulen blind unterdrücken und kommt daher ebenfalls nicht infrage.)*

---

## 5. `NODE_GREEN_AUDIT`-Abschluss (`AUDIT-REPRO` $\to$ `AUDIT-CLOSE`)

**Status: RESOLVED**

### 5.1 `AUDIT-REPRO` (Unabhängige Reproduktion vor Edits)

- **Reproduzierter Test-Fehlschlag (`0` Edits):**
  - `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py -k "test_all_tests_mypy_cross_platform and win32"` $\to$ **`1 failed, 24 deselected in 4.11s`** (`Exit-Code 1`) mit exakt den `6` gemeldeten `[Mypy] ... attr-defined`-Diagnosen (`SIGKILL`, `killpg`, `mkfifo`) in den `4` eingefrorenen Testmodulen.
- **Unabhängige Prüfung von `src/`:**
  - `.venv/bin/python -m pytest -q tests/tests_core/tests_arenas/test_cross_platform_shebangs_and_typing.py` $\to$ **`9 passed in 5.73s`** (`src/qb_cubie/core/arenas/_process.py:154,159` löst `SIGKILL` und `os.killpg` bereits dynamisch über `getattr` auf).

### 5.2 `AUDIT-VERDICT` (`CONFIRMED`)

- **Urteil:** **`CONFIRMED`** — alle `6` Fehler liegen ausschließlich im Prüfaufbau der `4` POSIX-geguardeten Testmodule, deren Laufzeit-Guards (`pytestmark`, `os.name != "posix"`, `hasattr(os, "mkfifo")`) den statischen `typeshed`-Kontext unter `--platform win32` nicht einengen. In `src/` besteht kein Defekt.
- **Gewählte Minimal-Reparatur (Option 1):** Dynamische Capability-Auflösung via `getattr(..., None)` mit explizitem Fail-Loud `RuntimeError` bei fehlendem Symbol ausschließlich in den `4` betroffenen Testmodulen:
  1. `tests/tests_core/tests_arenas/test_ebt_resource_limits.py`: Auflösung von `sigkill = getattr(signal, "SIGKILL", None)` und `killpg = getattr(os, "killpg", None)` vor `subprocess.Popen` / `try:` mit `RuntimeError`-Guard; Aufruf über `os.kill(identity[0], sigkill)` und `killpg(process.pid, sigkill)` im `finally:`-Block.
  2. `tests/tests_user_workflows/test_quality_gate.py`: Erhalt von `if exit_kind == "sigkill" and os.name != "posix": pytest.skip(...)`, Auflösung von `sigkill = getattr(signal, "SIGKILL", None)` + `RuntimeError`-Guard und `expected_code = -int(sigkill)`.
  3. `tests/tests_core/tests_linters/test_linter_cst.py`: Erhalt von `@pytest.mark.skipif(not hasattr(os, "mkfifo"), ...)`, Auflösung von `mkfifo = getattr(os, "mkfifo", None)` + `RuntimeError`-Guard + `mkfifo(fifo_path)`.
  4. `tests/tests_core/tests_linters/test_meta_gate_rules.py`: Erhalt von `@pytest.mark.skipif(not hasattr(os, "mkfifo"), ...)`, Auflösung von `mkfifo = getattr(os, "mkfifo", None)` + `RuntimeError`-Guard + `mkfifo(fifo_path)`.
- **Vertragsschutz:** `0` Änderungen an `tests/test_lint.py` (`0` Assertion-Edits), `0` Inline-Suppressions, kein `SIGTERM`-Fallback und kein stilles `pytest.skip` auf Linux/POSIX.

### 5.3 Verifikationstabelle nach `AUDIT-FIX`

| Gate / Kommando | Ergebnis | Bemerkung |
| :--- | :--- | :--- |
| `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py` | **`25 passed in 36.99s`** | Alle `test_lint.py`-Prüfungen inkl. `test_all_tests_mypy_cross_platform[linux\|darwin\|win32]` |
| `.venv/bin/python -m pytest -q -o addopts= tests/tests_core/tests_arenas/test_ebt_resource_limits.py tests/tests_user_workflows/test_quality_gate.py tests/tests_core/tests_linters/test_linter_cst.py tests/tests_core/tests_linters/test_meta_gate_rules.py` | **`289 passed in 44.33s`** | Alle `4` reparierten Testmodule grün (`0` Assertion-Edits) |
| `.venv/bin/ruff check tests/tests_core/tests_arenas/test_ebt_resource_limits.py tests/tests_user_workflows/test_quality_gate.py tests/tests_core/tests_linters/test_linter_cst.py tests/tests_core/tests_linters/test_meta_gate_rules.py` | **`All checks passed!`** (Exit `0`) | Statische Ruff-Hygiene auf allen `4` Testdateien |
| `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores tests/tests_core/tests_arenas/test_ebt_resource_limits.py tests/tests_user_workflows/test_quality_gate.py tests/tests_core/tests_linters/test_linter_cst.py tests/tests_core/tests_linters/test_meta_gate_rules.py` | **`Success: no issues found in 4 source files`** (Exit `0`) | Statische MyPy-Hygiene auf allen `4` Testdateien |
| `.venv/bin/python -m pytest -q tests/test_styleguide.py` | **`13 passed in 1.34s`** | Aktive Stil-Gates grün |
| `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | **`2866 passed, 12 skipped, 175 deselected, 6 warnings in 251.45s (0:04:11)`** | Vollständige funktionale `not slow`-Suite ohne Regression |

### 5.4 Schreibgrenzen-Nachweis

- `src/` Diff: **`0` Dateien**
- `docs/` & Root-`*.md` Diff: **`0` Dateien**
- `tests/test_lint.py` Diff: **`0` Dateien** (`0` Assertion-Edits)
- Geänderte Dateien insgesamt (`5`): `tests/GREEN_AUDIT.md` sowie die `4` betroffenen Testmodule (`test_ebt_resource_limits.py`, `test_quality_gate.py`, `test_linter_cst.py`, `test_meta_gate_rules.py`).
- Übergabe: Bereit für [`NODE_LIVING_DOCS`](../docs/tgd/NODE_LIVING_DOCS.md) (inkl. nachgelagerter Archivierung von `tests/GREEN_AUDIT.md` nach Abschluss von `NODE_LIVING_DOCS`).

