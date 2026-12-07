# RUN-4 Summary: Vektor 2 — Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte

- **Serie:** [`SERIES.md`](SERIES.md)
- **Ausgangs-Commit (`HEAD`):** `3a3a6c3d` *(Abschluss von `RUN-3`)*
- **Abschluss-Commit (`HEAD`):** `ad982b66` *(lokal, kein `git push`)*
- **Ergebnis:** Vollständig abgeschlossen (`HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`, ohne `GREEN_AUDIT`)

## 1. Knoten-Protokoll & lokale Commits
| Knoten | Commit / Artefakt | Schreibgrenze | Kern-Ergebnis |
| :--- | :--- | :--- | :--- |
| **`NODE_HYPOTHESIS`** | [`HYPOTHESIS_RUN-4.md`](HYPOTHESIS_RUN-4.md) | `src=0`, `tests=0`, produktive `docs=0`, `pyproject.toml=0` | Kritischer `libcst`/Core-Wheel-Befund (`smoke_installed.py`) entschärft -> stdlib-only `SourceRule` + `SourceLinter` + additive `CstLinter`-Brücke; `E1`–`E8` & `M1`–`M12`; `docframe`/`docensurance` grün (`Exit 0`). |
| **`NODE_PHASE_RED`** | `dc39073f` (`test_meta_gate_rules.py`, `test_gate_3.py`) | `src=0`, `docs=0`, `pyproject.toml=0` | `233 failed, 0 passed, 0 errors` (`M1`–`M12`), 1-Zeilen-Fix für veraltetes `set`-Literal in `test_gate_3.py:162`, Bestand + Meta-Gates `168 passed`, `ruff` & `mypy` `0` Fehler. |
| **`NODE_PHASE_GREEN`** | `1d5cc3a5` (`10` Dateien unter `../../../../../../src/qb_cubie`) | `tests=0`, `docs=0`, `pyproject.toml=0` | Gezielter Linter-/Meta-Gate-Lauf: `401 passed` (inkl. `libcst`-Blockade & Repo-Dogfooding); Gesamtsuite ohne Doku-Gates: `2634 passed, 12 skipped`; `mypy --warn-unreachable`: `0` Fehler (63 Dateien); `test_lint.py`: `9 passed`; `test_styleguide.py`: `13 passed` (alle Module `<= 425` Zeilen). |
| **`NODE_LIVING_DOCS`** | `ad982b66` (`3` Handbücher unter `../../../../..`) | `src=0`, `tests=0`, `pyproject.toml=0` | `GUIDE_Linter.md`, `DEV-GUIDE_2-5_Linter.md`, `GUIDE_Expect-Flags.md` synchronisiert (inkl. zweier ausführbarer `DocEnsurance`-Beispiele); `docframe update` (2× idempotent), `docframe check`, `docensurance check` & `pytest tests/test_doc_frame.py tests/test_doc_ensurance.py` (`2 passed`) grün. |

## 2. Inhaltliches Ergebnis ($Q_{\text{Soll}}$ erreicht)
- **Abhängigkeitsfreie Regel-Infrastruktur (`E1`):** Neues `@runtime_checkable`-Protokoll `SourceRule` (`analyze(source, path)`) und stdlib-only `Linter`-Runner `SourceLinter` in `../../../../../../src/qb_cubie/core/linter.py` (mit `DEFAULT_EXCLUDES`, `keep_default_excludes`, `STATE-GUARD`s), plus additive `CstLinter._run_rule`-Brücke bei unverändertem `libcst`-Guard für `smoke_installed.py`.
- **Vier exportierbare Built-in Meta-Gate-Regeln (`E2`–`E5`):** Neues Subpaket `../../../../../../src/qb_cubie/core/linters/rules` (ohne `libcst`-Importe), öffentlich re-exportiert über `qb_cubie.core.linters.rules`, `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie`:
  - `NoInlineSuppressionRule` (+ `DEFAULT_SUPPRESSION_PATTERNS`, tokenbasiert via `tokenize`, 0 False Positives in Strings/Docstrings, `META-NO-INLINE-SUPPRESSION`).
  - `NoCrossProductRule` (`META-EBT-CROSS-PRODUCT`, `RUN-1`-konforme Dict-Begründung `tags={"meta:cross-product-reason": "..."}`, Import-Aliase).
  - `NoLonelyNegationRule` (`META-EBT-LONELY-NEGATION`, `0pos/Kneg`-Parität, Ablehnung von `set`-Tags, Opt-in `flag_ebt_expect_false=False`).
  - `TagContractRule` (`EBT` + `RBT` inkl. positionaler `tags`-Indizes `9`/`3`, `required_keys`, `allowed_values`, `path_to_origin`, 6 trennscharfe `META-TAG-*`-IDs).
- **Dogfooding & Hygiene (`E6`):** Repo-Dogfooding (`NoCrossProductRule` + `NoLonelyNegationRule` auf `../../../../../../tests` -> `[]`) und Bereinigung des veralteten `set`-Hints in `tests/tests_meta/test_gate_3.py:162`.
- **Lebende Dokumentation (`E8`):** `GUIDE_Linter.md`, `DEV-GUIDE_2-5_Linter.md` und `GUIDE_Expect-Flags.md` synchronisiert und real durch `DocEnsurance` verifiziert.

## 3. Nächster Schritt in der Serie
- [`RUN-5.md`](RUN-5.md) (Vektor 5: 2D-Suite-Layering in `../../../../../GUIDE_Quality-Assurance.md`, reiner `NODE_LIVING_DOCS`-Lauf) ist bereit auf Basis von `HEAD` `ad982b66`.
