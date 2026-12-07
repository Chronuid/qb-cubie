# RUN-2 Summary: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität

- **Serie:** [`SERIES.md`](SERIES.md)
- **Ausgangs-Commit (`HEAD`):** `659341b3` *(Abschluss von `RUN-1`)*
- **Abschluss-Commit (`HEAD`):** `d8253f19` *(lokal, kein `git push`)*
- **Ergebnis:** Vollständig abgeschlossen (`HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`, ohne `GREEN_AUDIT`)

## 1. Knoten-Protokoll & lokale Commits
| Knoten | Commit / Artefakt | Schreibgrenze | Kern-Ergebnis |
| :--- | :--- | :--- | :--- |
| **`NODE_HYPOTHESIS`** | [`HYPOTHESIS_RUN-2.md`](HYPOTHESIS_RUN-2.md) | `src=0`, `tests=0`, produktive `docs=0`, `pyproject.toml=0` | Empirische Ist-Vermessung + Entscheidungsmatrix `E1`–`E5` + Mutanten-Matrix `M1`–`M16`; `docframe`/`docensurance` grün (`Exit 0`). |
| **`NODE_PHASE_RED`** | `aec0d031` (`test_mypy_options.py`, `test_linter_excludes.py`, `test_ruff.py`) | `src=0`, `docs=0`, `pyproject.toml=0` | `146 failed, 0 passed, 0 errors` (Mutanten `M1`–`M15`), Bestand + Meta-Gates `239 passed`, `ruff` & `mypy` `0` Fehler. |
| **`NODE_PHASE_GREEN`** | `4f535371` (`6` Dateien unter `../../../../../../src/qb_cubie`) | `tests=0`, `docs=0`, `pyproject.toml=0` | `../../../../../../tests/tests_core/tests_linters`: `262 passed`; Suite ohne Doku-Gates: `2306 passed, 12 skipped`; `mypy --warn-unreachable`: `0` Fehler in 57 Dateien; `test_lint.py`: `9 passed`; `test_styleguide.py`: `13 passed`; `test_service_architecture_gate.py` + `tests/tests_meta/`: `199 passed`. |
| **`NODE_LIVING_DOCS`** | `d8253f19` (`4` Handbücher unter `../../../../..`) | `src=0`, `tests=0`, `pyproject.toml=0` | 4 Handbücher gegen `4f535371` synchronisiert (inkl. 3 neuer ausführbarer `DocEnsurance`-Beispiele); `docframe update` (2× idempotent), `docframe check`, `docensurance check` & `pytest tests/test_doc_frame.py tests/test_doc_ensurance.py` (`2 passed`) grün. |

## 2. Inhaltliches Ergebnis ($Q_{\text{Soll}}$ erreicht)
- **`MyPy`-Adapter (`E1`):** Rückwärtskompatible Opt-in-Optionen `strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`, `extra_args` samt strikten `STATE-GUARD`s und deterministischer Flag-Reihenfolge (`MyPy()`-Default-CLI bleibt 100 % unverändert).
- **Symmetrischer Exclude-Schutz (`E2`):** `keep_default_excludes: bool = True` und additives `excludes` in `AstLinter` und `CstLinter` (über `service_core.workspace.normalize_excludes`); `DEFAULT_EXCLUDES` bleiben auch bei vorhandener `../../../../../../pyproject.toml` aktiv, Opt-out explizit via `keep_default_excludes=False`, inkl. `STATE-GUARD`s gegen bare `str` und Nicht-`bool`.
- **Optionaler `Ruff`-Adapter (`E3`):** Neuer Adapter `../../../../../../src/qb_cubie/core/linters/ruff.py` (`select`, `ignore`, `isolated`, `extra_args`, `excludes`, `--output-format=json --no-cache`, Lazy-Resolution via `QB_CUBIE_RUFF_PATH` mit `in_linters_extra=False`, fail-closed Exit-Code-Guard `0`/`1` & JSON-Integritäts-Guard), öffentlich re-exportiert über `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie` ohne neue Pflicht-Dependency.
- **Lebende Dokumentation (`E5`):** `GUIDE_Linter.md`, `DEV-GUIDE_2-5_Linter.md`, `GUIDE_Contract-Semantics.md` und `GUIDE_Quality-Assurance.md` (ohne Vorgriff auf `RUN-5`) synchronisiert und über `DocEnsurance` real verifiziert.

## 3. Nächster Schritt in der Serie
- [`RUN-3.md`](RUN-3.md) (Vektor 4: `RBT.run()`-Rückgabewert & `JsonReporter`-Parität) ist bereit auf Basis von `HEAD` `d8253f19`.
