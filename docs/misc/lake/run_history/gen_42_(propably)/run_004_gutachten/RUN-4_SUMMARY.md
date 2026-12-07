<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-4 Summary: `ebt.py`-Modularisierung & Styleguide-Pragmatismus (`E7`, `M7`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~06:24 (CET)
- **Synthesebasis:** `RUN-4.md`, `HYPOTHESIS_RUN-4.md`, Commits `6387f936` (`RED`), `22ed309b` (`GREEN`), `dfb524c2` (`LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `dfb524c2`)
- **Git-Log:** `dfb524c2` ("docs(styleguide): resolve 500-vs-777 contradiction and document ebt submodules (E7)")

---

```text
Zyklus:        run_004_gutachten/RUN-4 (Schicht 2, P1/P2 — E7 / M7 / H-G2)
Baseline/Ende: d32097c6 -> dfb524c2 (3 atomare Commits, 0 GREEN_AUDIT, kein git push)
Ergebnis:      Vollständig abgeschlossen (ebt.py 769 -> 403 LOC, Limits 20/500, 2667 passed)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-4` hat **`E7` (`M7` / `H-G2`)** vollständig und 100 % verhaltensneutral umgesetzt: `../../../../../../src/qb_cubie/core/ebt.py` wurde von `769` auf **`403` LOC** verschlankt, indem Snapshot-, Validierungs- und Auswertungslogik zyklenfrei in drei private Submodule (`_ebt_snapshot.py` 58 LOC, `_ebt_validation.py` 115 LOC, `_ebt_evaluation.py` 269 LOC) extrahiert wurden. Gleichzeitig wurde der 500-vs.-777-Widerspruch endgültig auf einheitliche **`MODULE_LIMIT = 500`** und pragmatische **`FUNCTION_LIMIT = 20`** in `tests/test_styleguide.py`, `Style-Guide.md` und `DEV-GUIDE_TGD-Workflow.md` aufgelöst (`0` `GREEN_AUDIT`, `2667 passed`).

## Decision Record (`E10`)

1. **Drei zyklenfreie Pure-Worker-Submodule (`E1`/`E2`):** `_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py` ohne Rückimport auf `ebt.py`; `EBTContext` bleibt nativ in `ebt.py` (Pickle-Identität) mit dünnen `staticmethod`-Delegaten für 100 % Rückwärtskompatibilität.
2. **PEP-484-Re-Exports für Legacy-`import *` (`E3`):** Explizite `re as re` / `Callable as Callable`-Re-Exports erhalten Alt-Tests (`test_multiprocess.py`, `test_basic_mp.py`) ohne fremde Änderungen an Alt-Testdateien.
3. **`MODULE_LIMIT = 500` statt `777` (`E4`):** Empirische Bestandsaufnahme zeigte, dass `ebt.py` die einzige Datei >500 LOC in `../../../../../../src` war (Platz 2: `reporter.py` 479 LOC); damit harmonisiert das Gate mit `SERVICE_MODULE_LINE_LIMIT = 500`.
4. **`FUNCTION_LIMIT = 20` statt `12` (`E5`):** Beseitigt erzwungenes Micro-Splitting (`Style-Guide.md`: Richtwert `7–15` LOC, hartes Gate `20` LOC).
5. **Vorbereitung für `RUN-5` & `RUN-6`:** `_ebt_evaluation.py` bietet `+231` LOC Puffer für `post.fs`-Confinement (`RUN-5`) und `ebt.py` `+97` LOC Puffer für `EBT.run() -> RunTrace` (`RUN-6`).

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `6387f936` | `test(styleguide): calibrate limits to 20/500 and add ebt modularization contract tests (E7)` | `../../../../../../tests/test_styleguide.py`, `tests/tests_meta/test_ebt_modularization_contract.py` |
| `PHASE_GREEN` | `22ed309b` | `refactor(ebt): modularize ebt.py into snapshot, validation and evaluation submodules (E7)` | `src/qb_cubie/core/{ebt,_ebt_snapshot,_ebt_validation,_ebt_evaluation}.py` |
| `LIVING_DOCS` | `dfb524c2` | `docs(styleguide): resolve 500-vs-777 contradiction and document ebt submodules (E7)` | `../../../../../dev/Style-Guide.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/core/DEV-GUIDE_2-1_EBT-Class.md`, `CHANGELOG.md` |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-4.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue/verschärfte Verträge | `pytest -q tests/test_styleguide.py -k test_module_size` & `test_ebt_modularization_contract.py` | `1 failed` (`ebt.py: 769 > 500`), `4 failed, 4 passed` |
| `PHASE_GREEN` Vertrag & Styleguide | `pytest -q tests/tests_meta/test_ebt_modularization_contract.py tests/test_styleguide.py` | `21 passed in 1.98s` |
| `PHASE_GREEN` Statische Prüfer | `mypy --warn-unreachable --check-untyped-defs src/qb_cubie` & `pytest -m "" tests/test_lint.py` | `66 source files, 0 issues`, `9 passed in 7.71s` |
| `PHASE_GREEN` Voll-Suite | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2667 passed, 12 skipped, 102 deselected` |
| `LIVING_DOCS` Doku-Gates | `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | `2 passed in 24.44s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-4.md](RUN-4.md) • [HYPOTHESIS_RUN-4.md](HYPOTHESIS_RUN-4.md) • [Style-Guide.md](../../../../../dev/Style-Guide.md) • [DEV-GUIDE_2-1_EBT-Class.md](../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md)
<!-- /qb:frame -->
