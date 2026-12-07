<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-7 Summary: Eigen-Dogfooding (`../../../../../../tests/test_lint.py` auf `AstLinter` + `--warn-unused-ignores`) (`E8`, `M4`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~10:36 (CET)
- **Synthesebasis:** `RUN-7.md`, `HYPOTHESIS_RUN-7.md`, Commits `86b2031d` (`RED`), `c768b6ef` (`GREEN`), `db8c3488` (`GREEN_AUDIT`), `eab6a190` (`LIVING_DOCS`), `62a961ee` (`E5a`-Archivierung)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `62a961ee`)
- **Git-Log:** `62a961ee` ("chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-7 (E5a)")

---

```text
Zyklus:        run_004_gutachten/RUN-7 (Schicht 3, P2 — E8 / M4 / H-G2)
Baseline/Ende: f7441c2a -> 62a961ee (5 atomare Commits, 1 GREEN_AUDIT RESOLVED + E5a-Archivierung, kein git push)
Ergebnis:      Vollständig abgeschlossen (18/18 test_lint.py in 18.38s; Fast-Profil 0.18s; 2 reale Adapter-Bugs eliminiert)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-7` hat **`E8` (`M4`, `H-G2`)** vollständig abgeschlossen — und das Eigen-Dogfooding hat über die reine Migration hinaus direkt **zwei subtile, reale Adapter-Defekte** aufgedeckt und behoben:
1. **`../../../../../../tests/test_lint.py` auf `qb_cubie.AstLinter` migriert (`0` rohes `subprocess.run`):** Prüft `../../../../../../src/qb_cubie` **und** gestuft `tests/test_*.py` via `Ruff`, `Pylint` und `MyPy(..., extra_args=["--warn-unused-ignores", ...])` (mit isolierter `mypy.ini` inkl. `mypy_path` & `--cache-dir`, unabhängig von `MYPYPATH`), ergänzt um eine zweistufige `@pytest.mark.fast`-Prüfung mit `AstLinter(SourceLinter([NoInlineSuppressionRule(...)]))` (`0` Suppressions in `tests/test_*.py`; `0` Blanket-/Pylint-/Pyright-Suppressions in `src/qb_cubie`). Laufzeit: **`18.38 s`** komplett (`+10.5 s` gegenüber `7.92 s` Baseline, weit unter `+60 s`) und **`0.18 s`** im Fast-Profil.
2. **Alle 5 verifizierten toten `# type: ignore`-Zeilen bereinigt (`M4`):** `tests/test_doc_ensurance.py:39` und `tests/test_doc_frame.py:66` (`PHASE_RED`, `F3`-Hygiene) sowie `src/qb_cubie/core/arenas/codecs.py:169, 178, 204` (`PHASE_GREEN`; aktives Ignore in Z. `155` erhalten).
3. **Echter Adapter-Bug #1 (`MyPy` & `Pylint` unescapte Regex-Excludes):** `DEFAULT_EXCLUDES = [".venv", "__pycache__", ".git"]` matchte wegen unescaptem `.` still `pyvenv.py` (`Pylint`: *Vacuous Pass*, `MyPy`: Exit `2` auf Einzeldatei) und `digit.py`. In `mypy.py:87` via `re.escape(excl)` behoben.
4. **Echter Adapter-Bug #2 via `DocEnsurance` & `GREEN_AUDIT` (`RESOLVED`):** Pylints `--ignore-paths`-Parser transformiert Patterns über `pathlib.PureWindowsPath`, was `re.escape` (`.*\.venv.*`) zerstört (bricht relative `Path(".")`-Ausschlüsse wie `GUIDE_Linter.md:75` und lässt `xvenv.py` unescaped). `pylint.py` nutzt daher Backslash-freies Zeichenklassen-Escaping (`_escape_pylint_path_pattern` $\to$ `.*[.]venv.*`). Der eingefrorene CLI-String-Test (`test_pylint_options.py:342`) wurde sauber über `tests/GREEN_AUDIT.md` eskaliert, im frischen Kontext als `RESOLVED` bestätigt (`db8c3488`) und nach grünem `LIVING_DOCS` gemäß `E5a` nach [`GREEN_AUDIT_RUN-004-RUN-7.md`](../../../GREEN_AUDIT_RUN-004-RUN-7.md) archiviert (`62a961ee`).

## Decision Record (`E10`)

1. **`PM1`-reiner Schnitt für `M4` (`PHASE_RED` vs. `PHASE_GREEN`):** Die 2 toten `# type: ignore` unter `../../../../../../tests` (`test_doc_frame.py`, `test_doc_ensurance.py`) wurden als `F3`-Test-Hygiene in `PHASE_RED` bereinigt; die 3 toten `# type: ignore` unter `src/` (`codecs.py`) lieferten das deterministische Red-Signal für `PHASE_GREEN`.
2. **Backslash-freies Zeichenklassen-Escaping in `Pylint` (`_escape_pylint_path_pattern`):** Schützt `--ignore-paths` zuverlässig gegen Pylints `PureWindowsPath`-Umschreibung auf relativen (`Path(".")`) wie absoluten Pfaden (`pyvenv.py`, `xvenv.py`, `xgit.py`, `digit.py` geprüft; `../../../../../../.venv`, `.git/` ausgeschlossen).
3. **`MYPYPATH`-Unabhängigkeit via isolierter `mypy.ini`:** `../../../../../../tests/test_lint.py` setzt `mypy_path = <PROJECT_ROOT/src>` direkt in der temporären `mypy.ini` und beweist per `monkeypatch.delenv("MYPYPATH", raising=False)` die Umgebungslosigkeit.
4. **Gestufte `SourceLinter`-Policy & Laufzeit-Budget (`H-G2`):** `tests/conftest.py:26` belässt `test_lint.py` standardmäßig `slow`; nur die stdlib-`SourceLinter`-Checks tragen `@pytest.mark.fast` (`0.18 s` im Fast-Profil).
5. **Disziplinierte `GREEN_AUDIT`- & `E5a`-Prozessführung (`PM1`, `PM2`, `E5a`):** Kein stilles Test-Hacking in `PHASE_GREEN`; unabhängige `AUDIT-REPRO`-Bestätigung im frischen Kontext (`db8c3488`), strikte `LIVING_DOCS`-Schreibgrenze (`eab6a190`, `tests/ = 0`), anschließende `E5a`-Archivierung (`62a961ee`).

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `86b2031d` | `test(lint): dogfood AstLinter in test_lint, clean test ignores and add regex-escape contracts (E8)` | `../../../../../../tests/test_lint.py`, `tests/test_doc_frame.py`, `tests/test_doc_ensurance.py`, `test_mypy_options.py`, `test_pylint_options.py` (`5` Dateien) |
| `PHASE_GREEN` | `c768b6ef` | `fix(lint): remove dead codecs type ignores and escape MyPy/Pylint exclude regexes (E8)` | `../../../../../../src/qb_cubie/core/arenas/codecs.py`, `mypy.py`, `pylint.py` + `tests/GREEN_AUDIT.md` (`4` Dateien; `tests/**/*.py = 0`) |
| `GREEN_AUDIT` | `db8c3488` | `test(audit): resolve RUN-7 GREEN_AUDIT for backslash-free Pylint --ignore-paths escaping (E8)` | `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py` (+ neuer `Path(".")`/`xvenv.py`-Test), `tests/GREEN_AUDIT.md` (`Status: RESOLVED`) |
| `LIVING_DOCS` | `eab6a190` | `docs(lint): align TGD lint gate commands and document MyPy/Pylint exclude escaping (E8)` | `DEV-GUIDE_TGD-Workflow.md`, `Style-Guide.md`, `GUIDE_Linter.md`, `DEV-GUIDE_2-5_Linter.md`, `../../../../../../CHANGELOG.md` (`5` Dateien; `tests/ = 0`) |
| `E5a`-Hygiene | `62a961ee` | `chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-7 (E5a)` | `tests/GREEN_AUDIT.md` $\to$ `../../../GREEN_AUDIT_RUN-004-RUN-7.md` (`R100`) |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-7.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` Differenzsignal & F3 | `pytest -o addopts= tests/test_lint.py`, `test_{mypy,pylint}_options.py`, `ruff`, `mypy` | `test_lint.py`: `3 failed, 15 passed`; Optionen: `4 failed, 78 passed`; `ruff`/`mypy` auf 5 Testdateien: `0` Fehler |
| `PHASE_GREEN` + `GREEN_AUDIT` `test_lint.py` | `pytest -q -o addopts= tests/test_lint.py` & `pytest -q tests/test_lint.py` | Voll: **`18 passed in 18.38s`**; Fast: **`3 passed, 15 deselected in 0.18s`** |
| `GREEN_AUDIT` Linter-Suiten | `pytest -q tests/tests_core/tests_linters/` | **`536 passed in 15.73s`** (`83 passed` in `test_{mypy,pylint}_options.py`) |
| `PHASE_GREEN` Stil-, Meta- & Service-Gates | `pytest -q test_styleguide.py test_ebt_modularization_contract.py test_service_architecture_gate.py` | **`97 passed in 5.00s`** |
| `PHASE_GREEN` MyPy (`--warn-unused-ignores`) | `MYPYPATH=src mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` | **`Success: no issues found in 68 source files`** |
| `PHASE_GREEN` Voll-Suite | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | **`2799 passed, 12 skipped, 108 deselected`** |
| `LIVING_DOCS` Doku-Gates | `docframe update` (2×), `docframe check`, `docensurance check`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | Alle 5 Dateien `OK`, **`2 passed in 24.01s`** |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-7.md](RUN-7.md) • [HYPOTHESIS_RUN-7.md](HYPOTHESIS_RUN-7.md) • [GREEN_AUDIT-Archiv (`E5a`)](../../../GREEN_AUDIT_RUN-004-RUN-7.md) • [Nächster Zyklus (`RUN-8.md`)](RUN-8.md)
<!-- /qb:frame -->
