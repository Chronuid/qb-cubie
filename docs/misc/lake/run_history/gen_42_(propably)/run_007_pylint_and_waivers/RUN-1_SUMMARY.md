<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Abschlussbericht `RUN-1`: `Pylint`-Pfadauflösung unter `PYTHONPATH` (IDE-vs.-CLI-Parität)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Durchführungsdatum:** 6. Dezember 2026, ~13:48 (CET)
- **Synthesebasis:** `RUN-1.md`, `docs/misc/runs/run_007_pylint_and_waivers/HYPOTHESIS_RUN-1.md`, `src/qb_cubie/core/linters/pylint.py`, `tests/tests_core/tests_linters/test_pylint_options.py`, `docs/core/GUIDE_Linter.md`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `f4c2caf1`)
- **Git-Log:** `f4c2caf1` ("docs(linter): document Pylint dot-path normalization under PYTHONPATH")

---

```text
Zyklus:        run_007_pylint_and_waivers/RUN-1 (Ausgangs-HEAD: d1ab4ac7 -> Abschluss-HEAD: f4c2caf1)
Knoten-Kette:  HYPOTHESIS -> PHASE_RED (8f3b0544) -> PHASE_GREEN (29dc7eb7) -> LIVING_DOCS (f4c2caf1)
Eskalationen:  Keine (0 GREEN_AUDIT-Vorfälle)
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

1. **Ursache & Lösung:** `Pylint._execute_subprocess()` reichte relative Dot-Pfade (`Path(".")`, `Path("./")`, `Path("..")`, `Path("sub/..")`, sowie absolute Pfade mit `..`-Ende) unverändert an `pylint` durch, was bei einem `PYTHONPATH`-Eintrag mit eigener `__init__.py` (z. B. PyCharm-Test-Runner `helpers/pycharm` oder `../../../../../../tests`) zum fatalen `F0010`-Fehler auf `__init__.py` führte. Der reine Helfer `_normalize_pylint_target(target: Path) -> str` normalisiert nun gezielt nur Pfade mit `target.name in ("", "..")` rein lexikalisch via `os.path.abspath(target)` — ohne `PYTHONPATH` zu mutieren und ohne Symlinks aufzulösen.
2. **Vollständige IDE-vs.-CLI-Parität:** Sowohl `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py` (`44 passed`) als auch `qb-cubie docensurance check docs/core/GUIDE_Linter.md` (`OK`) laufen unter vergiftetem absolutem `PYTHONPATH="$PWD/tests"` deterministisch grün.
3. **Phasenreine, atomare Commit-Kette (`H-D1`):** Alle drei schreibenden Knoten wurden in frischen Subagenten-Kontexten ohne Schreibgrenzen-Verletzung abgeschlossen (`../../../../../../tests` -> `src/` -> `docs/`); alle Lauf-Artefakte in `docs/misc/runs/run_007_pylint_and_waivers/` blieben unversioniert.

---

## 2. Decision Record (`E1`–`E5`, Freigabe `EMPFEHLUNGEN: ALLE`)

| ID | Entscheidung | Begründung |
| :-: | :--- | :--- |
| **`E1`** | Pfad-Normalisierung in `Pylint._execute_subprocess()` statt `PYTHONPATH`-Mutation | Vermeidet `TypeError`-Kollisionen mit eingefrorenen `subprocess.run`-Mocks und bewahrt legitime `PYTHONPATH`-Imports (`E0401`). |
| **`E2`** | Rein lexikalisches `os.path.abspath(target)` statt `Path.resolve()` / `Path.absolute()` | `Path.absolute()` löst `..` nicht auf; `Path.resolve()` folgt Symlinks und bricht `--ignore-paths` auf Symlink-`.venv` sowie relative `file_path`-Werte. |
| **`E3`** | Trigger strikt auf `target.name in ("", "..")` | Erfasst exakt Dot-Segment-Enden (`Path(".")`, `Path("./")`, `Path("..")`, `Path("sub/..")`, `/abs/sub/..`) und belässt reguläre relative/absolute Pfade und fehlende Dateien (`F0001`) unverändert. |
| **`E4`** | 5 neue Regressionstests (`M-R1-01`..`M-R1-06`) in `test_pylint_options.py` | Decken CLI-Normalisierung, vergiftetes absolutes `PYTHONPATH`, legitime `PYTHONPATH`-Imports, Symlink-Excludes und `F0001`-Kontrolle ab. |
| **`E5`** | Kompakter Hinweis in `../../../../../core/GUIDE_Linter.md` (Abschnitt `1.4`) | Dokumentiert lexikalische Dot-Normalisierung und die verbleibende Upstream-Pylint-Grenze bei kollidierenden Ordnernamen (z. B. `email/`); kein neuer `../../../../../../KNOWN_ISSUES.md`-Eintrag. |

---

## 3. Commit- & Schreibgrenzen-Nachweis (`H-D1`)

| Knoten | Commit | Geänderte Datei(en) | Schreibgrenze |
| :--- | :--- | :--- | :--- |
| **`HYPOTHESIS`** | *(unversioniert)* | `HYPOTHESIS_RUN-1.md` | `src=0`, `tests=0`, tracked `docs=0` |
| **`PHASE_RED`** | `8f3b0544` | `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py` (`+232/-0`) | `src=0`, `docs=0` |
| **`PHASE_GREEN`** | `29dc7eb7` | `../../../../../../src/qb_cubie/core/linters/pylint.py` (`+9/-1`) | `tests=0`, `docs=0` |
| **`LIVING_DOCS`** | `f4c2caf1` | `../../../../../core/GUIDE_Linter.md` (`+2/-0`) | `src=0`, `tests=0` |

---

## 4. Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `PHASE_RED` Bestand | `.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py -k "not (...)"` | `39 passed` (Exit `0`) |
| `PHASE_RED` Neue Verträge | `.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py -k "(...)"` | `5 failed` deterministisch rot (Exit `1`) |
| `PHASE_RED` Statische Hygiene | `.venv/bin/ruff check ...` & `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores ...` | `All checks passed!` / `Success: no issues found` |
| `PHASE_GREEN` IDE-Parität (`pytest`) | `PYTHONPATH="$PWD/tests" .venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_pylint_options.py` | `44 passed` (Exit `0`) |
| `PHASE_GREEN` IDE-Parität (`GUIDE_Linter`) | `PYTHONPATH="$PWD/tests" .venv/bin/python -m qb_cubie docensurance check docs/core/GUIDE_Linter.md --format text` | `OK` (Exit `0`) |
| `PHASE_GREEN` Gesamtsuite | `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2805 passed, 12 skipped, 108 deselected` (Exit `0`) |
| `PHASE_GREEN` Lint- & Style-Gates | `pytest -q -o addopts= tests/test_lint.py` & `pytest -q tests/test_styleguide.py` & `mypy src/qb_cubie` | `18 passed`, `13 passed`, `Success (68 files)` |
| `LIVING_DOCS` `docframe` & `docensurance` | `docframe update` (2×), `docframe check`, `docensurance check` (CLI & `PYTHONPATH="$PWD/tests"`), `pytest tests/test_doc_frame.py tests/test_doc_ensurance.py` | Idempotent `Updated 0 file(s)`, `OK`, `2 passed` (Exit `0`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-1.md](RUN-1.md) • [HYPOTHESIS_RUN-1.md](HYPOTHESIS_RUN-1.md) • [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md)
<!-- /qb:frame -->
