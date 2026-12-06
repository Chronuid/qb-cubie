# GREEN_AUDIT — `run_004_gutachten/RUN-7` / `PHASE_GREEN` (`E8`, `M4`, `H-G2`: Eigen-Dogfooding & Regex-Escape-Fix)

Gemäß [`docs/tgd/NODE_PHASE_GREEN.md`](../docs/tgd/NODE_PHASE_GREEN.md) (Ausgang B — Kontrollierte Eskalation über die optionale Rückwärtstür) wurde während `PHASE_GREEN` **keine Datei unter `tests/**/*.py`, `docs/**/*.md`, Root-`*.md`, `pyproject.toml` oder `scripts/` verändert**.

Nach Umsetzung aller 3 freigegebenen Zieldateien (`src/qb_cubie/core/arenas/codecs.py`, `src/qb_cubie/core/linters/mypy.py`, `src/qb_cubie/core/linters/pylint.py`) laufen sämtliche unstrittigen Gates 100 % grün:
- **`tests/test_lint.py` (Slow + Fast):** `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py` $\to$ **`18 passed in 18.32s`**
- **`tests/test_lint.py` (Fast-Profil):** `.venv/bin/python -m pytest -q tests/test_lint.py` $\to$ **`3 passed, 15 deselected in 0.18s`**
- **Linter-Suiten gesamt (`tests/tests_core/tests_linters/`):** **`534 passed, 1 failed in 15.29s`** — einziger Fehlschlag ist `test_pylint_options.py::test_pylint_command_escapes_regex_metacharacters_in_excludes` (`test_mypy_options.py` + `test_pylint_options.py`: `81 passed, 1 failed in 4.76s`; funktionaler Test `test_pylint_escapes_default_dot_excludes_for_pyvenv_files` ist **`PASSED`**).
- **Weitere `Pylint`-Suiten (`test_doc_linter_feedback.py`, `test_offline_core.py`):** **`33 passed in 11.53s`**
- **Aktive Stil- & Architektur-Gates (`test_styleguide.py`, `tests/tests_meta/test_ebt_modularization_contract.py`, `test_service_architecture_gate.py`):** **`97 passed in 5.00s`**
- **Statische Prüfer:**
  - `.venv/bin/ruff check --isolated --select=E4,E7,E9,F src/` $\to$ **`All checks passed!`**
  - `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` $\to$ **`Success: no issues found in 68 source files`**
  - `.venv/bin/pylint --disable=all --enable=unreachable --reports=n --score=n --persistent=n --jobs=1 src/qb_cubie` $\to$ Exit `0` (`0` Diagnosen)
- **Beobachtender Doku-Check (`Diagnose-statt-Edit`, `0` Edits in `docs/`):** `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` $\to$ **`2 passed in 24.34s`**
- **Vollständige funktionale Suite (vor dem finalen `pylint.py`-Wechsel von `re.escape` auf Character-Class-Escaping):** `2799 passed, 12 skipped, 108 deselected`; alle `Pylint`-relevanten Suiten wurden danach gezielt erneut komplett verifiziert (`534/535`, `18/18`, `33/33`, `2/2`).

---

## Befund 1: Backslash-Escaping (`re.escape`) in Pylints `--ignore-paths` wird durch `PureWindowsPath` zerstört (`M-R7-05` vs. `GUIDE_Linter.md:75`)

### Betroffene Fundstelle (`tests/` — in `PHASE_GREEN` eingefroren)
- **Fehlschlagender Test:** `tests/tests_core/tests_linters/test_pylint_options.py:324-345` (`test_pylint_command_escapes_regex_metacharacters_in_excludes`), speziell Zeile **`342`**:
  ```python
  r"--ignore-paths=.*\.git.*,.*\.venv.*,.*__pycache__.*",
  ```
- **Begleitender Befund (Unterdeckung im funktionalen Schwester-Test):** `tests/tests_core/tests_linters/test_pylint_options.py:348-386` (`test_pylint_escapes_default_dot_excludes_for_pyvenv_files`) prüft ausschließlich ein absolutes Verzeichnis `pkg` (`tmp_path / "pkg"`) und 2-Zeichen-Präfixe (`pyvenv.py`, `digit.py`), wodurch sowohl der Ausfall bei relativem `Path(".")` als auch der verbleibende *Vacuous Pass* bei 1-Zeichen-Präfixen (`xvenv.py`, `xgit.py`) unentdeckt blieben.

### Reproduzierbare Fehlerbelege

#### Beleg A — Empirischer Nachweis, dass `re.escape` (`.*\.venv.*`) in Pylint nachweislich defekt ist
Pylints interner `--ignore-paths`-Parser (`pylint.config.argument._regexp_paths_csv_transfomer`) leitet jedes CSV-Pattern durch `pathlib.PureWindowsPath`:
```python
def _regexp_paths_csv_transfomer(value: str) -> Sequence[Pattern[str]]:
    patterns: list[Pattern[str]] = []
    for pattern in _csv_transformer(value):
        patterns.append(
            _regex_transformer(
                str(pathlib.PureWindowsPath(pattern)).replace("\\", "\\\\")
                + "|"
                + pathlib.PureWindowsPath(pattern).as_posix()
            )
        )
    return patterns
```

Da `PureWindowsPath` jeden Backslash `\` aus `re.escape(".venv")` (`\.venv`) als **Windows-Pfadtrenner** interpretiert, verwandelt Pylint `r".*\.venv.*"` intern in:
```text
.*\\.venv.*|.*/.venv.*
```

Dies führt zu **zwei realen Defekten**:
1. **Regression auf relativem `Path(".")` (bricht `tests/test_doc_ensurance.py`):** Bei `AstLinter(Pylint(disable=["C0114"])).check(Path("."))` aus `docs/core/GUIDE_Linter.md:75-90` lautet der Pylint-Dateipfad `.venv/ignored.py` (ohne führendes `/` oder `\`). `.*\\.venv.*|.*/.venv.*` liefert `False` $\to$ `.venv/ignored.py` wird **nicht mehr ausgeschlossen**:
   ```text
   FAILED tests/test_doc_ensurance.py::test_docs_code_examples
   - [DOC-OUT] /home/symphonie/PycharmProjects/cubie/docs/core/GUIDE_Linter.md:75:
     Output mismatch: expected "0 ['W0611']", got "1 ['W0611']".
   ```
2. **Fortbestehender *Vacuous Pass* bei 1-Zeichen-Präfixen (POSIX & Windows):** Da der Punkt in `/.venv` bzw. `\\.venv` nach der `PureWindowsPath`-Zerlegung wieder **unescaped** ist, matcht `.*\\.venv.*|.*/.venv.*` weiterhin `/tmp/pkg/xvenv.py` (`True`) und `C:\proj\xvenv.py` (`True`) und schließt diese Dateien still aus.

*(Gegenprobe `MyPy`: `MyPy` nutzt kein `PureWindowsPath`-Rewriting; `MyPy` mit `re.escape(excl)` (`--exclude (?i)\.venv`) besteht sowohl auf absolutem `pkg` als auch auf relativem `Path(".")` fehlerfrei.)*

#### Beleg B — Verifikation des korrigierten `Pylint`-Adapters (`_escape_pylint_path_pattern`) & verbleibender einzelner Testfehlschlag
In `src/qb_cubie/core/linters/pylint.py` maskiert `_escape_pylint_path_pattern` Regex-Metazeichen (`".+*?(){}|$"`) Backslash-frei über Zeichenklassen (`[.]`, `[+]`, ...), sodass Pylint `--ignore-paths=.*[.]git.*,.*[.]venv.*,.*__pycache__.*` erhält:
- Pylint kompiliert `.*[.]venv.*|.*[.]venv.*`:
  - `.venv/ignored.py` $\to$ `True` (ausgeschlossen)
  - `/tmp/pkg/.venv/ignored.py` $\to$ `True` (ausgeschlossen)
  - `C:\proj\.venv\ignored.py` $\to$ `True` (ausgeschlossen)
  - `/tmp/pkg/xvenv.py` & `C:\proj\xvenv.py` $\to$ `False` (geprüft)
  - `/tmp/pkg/pyvenv.py` & `pyvenv.py` $\to$ `False` (geprüft)
- Live-Probe über `AstLinter(Pylint(...))` auf relativem `Path(".")` und absolutem `Path(d)` mit `.venv/ignored.py`, `.git/ignored.py`, `pyvenv.py`, `xvenv.py`, `digit.py`, `xgit.py`:
  ```text
  REL: ['digit.py', 'pyvenv.py', 'xgit.py', 'xvenv.py']
  ABS: ['digit.py', 'pyvenv.py', 'xgit.py', 'xvenv.py']
  ```
- `tests/test_doc_frame.py` + `tests/test_doc_ensurance.py` (inkl. `docs/core/GUIDE_Linter.md:75`): **`2 passed in 24.34s`**!
- Verbleibender einziger Fehlschlag in `tests/tests_core/tests_linters/test_pylint_options.py:337`:
  ```bash
  .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py
  ```
  ```text
  FAILED tests/tests_core/tests_linters/test_pylint_options.py::test_pylint_command_escapes_regex_metacharacters_in_excludes
  At index 0 diff:
    ['pylint-test-double', '-f', 'json', '--ignore-paths=.*[.]git.*,.*[.]venv.*,.*__pycache__.*', '.../pkg']
  !=
    ['pylint-test-double', '-f', 'json', '--ignore-paths=.*\\.git.*,.*\\.venv.*,.*__pycache__.*', '.../pkg']
  ```

### Sachliche Gegenüberstellung mit den geltenden Verträgen
1. **`docs/core/GUIDE_Linter.md:67-98` & `tests/test_doc_ensurance.py`:** Dokumentiert und verifiziert als verbindlichen Produkt-Vertrag, dass `AstLinter(Pylint(...)).check(Path("."))` `.venv/ignored.py` automatisch über `DEFAULT_EXCLUDES` ausschließt (`0 ['W0611']`).
2. **`HYPOTHESIS_RUN-7.md` (`H2`, `E1`, `M-R7-05`):** Fachliches Ziel von `M-R7-05` ist es, Regex-Metazeichen in `Pylint`-`excludes` (insbesondere `.` in `.venv`/`.git`) so zu maskieren, dass `.venv/` und `.git/` zuverlässig ausgeschlossen werden, ohne reguläre Python-Module (`pyvenv.py`, `digit.py`, `xvenv.py`) still auszuschließen — bei voller Kompatibilität zu `test_pylint_options.py:240` (`--ignore-paths=.*a_dir.*,.*m_dir.*,.*z_dir.*`). Die ursprüngliche Hypothese `re.escape(excl)` war für `MyPy` zutreffend, übersah aber Pylints `PureWindowsPath`-Transformation in `_regexp_paths_csv_transfomer`.
3. **Unlösbarer Widerspruch unter `PHASE_GREEN`-Freeze:** Es existiert keine Implementierung von `Pylint._build_command`, die gleichzeitig (a) exakt `r"--ignore-paths=.*\.git.*,.*\.venv.*,.*__pycache__.*"` an Pylint übergibt (`test_pylint_options.py:342`) **und** (b) `.venv/ignored.py` bei relativem `Path(".")` ausschließt (`GUIDE_Linter.md:75` / `tests/test_doc_ensurance.py`) sowie `xvenv.py` prüft. Gemäß `NODE_PHASE_GREEN.md` (§5, Diagnose-statt-Edit-Regel & Eskalation) wurde der reale Defekt in `src/qb_cubie/core/linters/pylint.py` behoben und die falsche Backslash-CLI-Assertion im eingefrorenen Test sauber eskaliert.

### Lösungsoptionen (ohne Aufweichung von `src/qb_cubie/core/linters/pylint.py`)
1. **Option A (Empfohlen — Minimal-Invasiv):** In `tests/tests_core/tests_linters/test_pylint_options.py:342` die erwartete CLI-Option auf die Pylint-kompatible, Backslash-freie Zeichenklassen-Maskierung aktualisieren:
   ```python
   "--ignore-paths=.*[.]git.*,.*[.]venv.*,.*__pycache__.*",
   ```
   Optional kann der bestehende funktionale Test `test_pylint_escapes_default_dot_excludes_for_pyvenv_files` (Z. `348-386`) um eine relative `Path(".")`-Prüfung und `xvenv.py` ergänzt werden, damit eine versehentliche Rückkehr zu `re.escape` künftig nicht nur über die CLI-Assertion, sondern auch funktional sofort rot wird. `test_pylint_options.py:240` bleibt unverändert.
2. **Option B (Semantische Verifikation des erzeugten `--ignore-paths`-Werts):** In `test_pylint_command_escapes_regex_metacharacters_in_excludes` das erzeugte `--ignore-paths=`-Argument aus `calls[0][3]` extrahieren, Backslash-Freiheit (`"\\" not in arg`) sowie das reale Match-Verhalten über `pylint.config.argument._regexp_paths_csv_transfomer` gegen `.venv/ignored.py`, `/tmp/pkg/.venv/ignored.py`, `/tmp/pkg/xvenv.py`, `/tmp/pkg/pyvenv.py`, `digit.py` prüfen. Noch robuster gegen alternative Backslash-freie Regex-Darstellungen, aber etwas breitere Änderung an der Test-Assertion als Option A.
