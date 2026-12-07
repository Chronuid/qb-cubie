# RUN-1 Summary: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags`

- **Serie:** [`SERIES.md`](SERIES.md)
- **Ausgangs-Commit (`HEAD`):** `a6fb1ab8`
- **Abschluss-Commit (`HEAD`):** `659341b3` *(lokal, kein `git push`)*
- **Ergebnis:** Vollständig abgeschlossen (`HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS`, ohne `GREEN_AUDIT`)

## 1. Knoten-Protokoll & lokale Commits
| Knoten | Commit / Artefakt | Schreibgrenze | Kern-Ergebnis |
| :--- | :--- | :--- | :--- |
| **`NODE_HYPOTHESIS`** | [`HYPOTHESIS_RUN-1.md`](HYPOTHESIS_RUN-1.md) | `src=0`, `tests=0`, produktive `docs=0` | Entscheidungsmatrix `E1`–`E6` + Mutanten-Matrix `M1`–`M10`; `docframe`/`docensurance` grün (`Exit 0`). |
| **`NODE_PHASE_RED`** | `ba610da0` (`../../../../../../tests/tests_core/test_tags_contract.py`) | `src=0`, `docs=0` | `65 failed, 7 passed` (RED-Verträge für `M1`–`M10`), Bestand + Meta-Gates `222 passed`, `ruff` & `mypy` grün. |
| **`NODE_PHASE_GREEN`** | `e0bd7d4d` (`6` Dateien unter `../../../../../../src/qb_cubie`) | `tests=0`, `docs=0` | `test_tags_contract.py`: `72 passed`; Suite ohne Doku-Gates: `2160 passed, 12 skipped`; `mypy --warn-unreachable`: `0` Fehler; `test_lint.py`: `9 passed`; `test_styleguide.py`: `13 passed` (`ebt.py = 769 <= 777`). |
| **`NODE_LIVING_DOCS`** | `659341b3` (`5` Handbücher unter `../../../../..`) | `src=0`, `tests=0` | 5 Handbücher gegen `e0bd7d4d` synchronisiert (inkl. ausführbarem `DocEnsurance`-Beispiel); `docframe update` (idempotent), `docframe check`, `docensurance check` & `pytest tests/test_doc_frame.py tests/test_doc_ensurance.py` (`2 passed`) grün. |

## 2. Inhaltliches Ergebnis ($Q_{\text{Soll}}$ erreicht)
- **Einheitlicher Tag-Typ (`E1`):** `TagMetadata: TypeAlias = Mapping[str, Any] | Sequence[str] | None` zentral in `../../../../../../src/qb_cubie/core/protocols.py` definiert, über `qb_cubie.core` und `qb_cubie` öffentlich re-exportiert und einheitlich in `EBT`, `RBT` und `ReviewData` verankert.
- **Einheitlicher `STATE-GUARD` & Kopie-Normalisierung (`E2`, `E3`):** `validate_tags(value: Any, field: str)` schließt `str`, `bytes`, `bytearray`, `memoryview`, `range`, `set`, `frozenset`, Skalare, Generatoren, Nicht-`str`-Keys und Nicht-`str`-Elemente mit `TypeError("STATE-GUARD: ...")` aus und normalisiert symmetrisch per flacher Kopie (`None -> None`, `Mapping -> dict`, `Sequence -> list`) in `__init__`, `ReviewData.__post_init__` und `_arrange()`. Der `RBT`-Bug `self.tags = tags or []` ist behoben.
- **`RBT`-Reporting (`E4`):** `ReviewData.tags` (Default `None`), identitätserhaltende Propagation in `RBT._report()` mit Reviewer-Vorrang und `PytestReporter`-Ausgabe (`Tags: k1=v1, k2=v2` bzw. `Tags: a, b`, Auslassen bei `None`/`{}`/`[]`). `RBT.run()` bleibt `None` (`RUN-3`-Grenze eingehalten).
- **Lebende Dokumentation (`E6`):** `GUIDE_Contract-Semantics.md`, `GUIDE_RBT-Usage-Pattern.md`, `DEV-GUIDE_1-1_RBT-Classes.md`, `DEV-GUIDE_2-1_EBT-Class.md` und `DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md` auf den realen Stand synchronisiert.

## 3. Nächster Schritt in der Serie
- [`RUN-2.md`](RUN-2.md) (Vektor 3: Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität) ist bereit auf Basis von `HEAD` `659341b3`.
- Hinweis für `RUN-4` (Vektor 2): `tests/tests_meta/test_gate_3.py:162` erwähnt im Meldungstext noch ein `set`-Literal als Tag-Beispiel — im Rahmen der Meta-Gate-Regeln in `RUN-4` mit abgleichen.
