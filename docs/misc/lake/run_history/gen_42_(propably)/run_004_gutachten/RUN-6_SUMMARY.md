<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-6 Summary: API-Symmetrie, Top-Level-Exports & Adapter-Glättung (`E5`, `M8`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~10:00 (CET)
- **Synthesebasis:** `RUN-6.md`, `HYPOTHESIS_RUN-6.md`, Commits `dc18537b` (`RED`), `a8eca586` (`GREEN`), `f7441c2a` (`LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `f7441c2a`)
- **Git-Log:** `f7441c2a` ("docs(api): document RUN-6 top-level exports, EBT.run symmetry, codecs and Pylint adapter (E5)")

---

```text
Zyklus:        run_004_gutachten/RUN-6 (Schicht 2, P1 — E5 / M8 / H-G2)
Baseline/Ende: 4b10222d -> f7441c2a (3 atomare Commits, 0 GREEN_AUDIT, kein git push)
Ergebnis:      Vollständig abgeschlossen (60/60 neue/migrierte Verträge, 2792 passed in Gesamtsuite)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-6` hat **`E5` (`M8`, `H-G2`)** vollständig, verhaltenssauber und ohne `GREEN_AUDIT` abgeschlossen:
1. **`EBT.run() -> RunTrace` & Default-Reporter (`ebt.py`, `protocols.py`):** Modul-Singleton `_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()` ersetzt das veränderliche Default-Argument in `EBT.__init__`; `EBT._report()` und `EBT.run()` geben garantiert `RunTrace` (mit `RunTrace.evaluation: bool = False`) zurück (`ebt.py = 411 < 450` LOC).
2. **Top-Level-Exports (`__init__.py`, `core/__init__.py`, `../../../../../../scripts/check_wheel.py`):** `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder` eager exportiert; **`DocEnsurance` strikt lazy via PEP-562 `__getattr__` + `if TYPE_CHECKING:`** bereitgestellt, sodass alle 5 Service-Isolations-Gates (`test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py`) ohne Import-Leak grün bleiben. `DocFrame` bleibt gemäß `E9` ausgeschlossen.
3. **Codecs (`codecs.py`):** `MSGspecCodec._serialization_error` liefert einen sauberen 1-String-`TypeError` (`len(exc.args) == 1`) mit korrigiertem `PyVenv(codec=qb_cubie.CloudpickleCodec())`-Hinweis; der wirkungslose No-op `CloudpickleCodec(isolation=...)` / `_apply_dependency_isolation()` wurde entfernt. Die 3 toten `# type: ignore[import-untyped]` blieben bewusst als Red-Signal für `RUN-7` (`M4`) erhalten.
4. **`Pylint`-Adapter (`pylint.py`):** Auf volle `MyPy`/`Ruff`-SSOT-Parität gehoben (`_validate_executable`, `validate_str_sequence` auf `excludes` & `register_excludes`, `_validate_non_empty_str_sequence` auf `disable` & keyword-only `extra_args`, deterministisch sortierte `--ignore-paths`, `list(self._executable)`).
5. **`LIVING_DOCS`:** `../../../../../../README.md` (`Ruff`-Installationshinweis & Top-Level-`RBT`), `CHANGELOG.md` sowie 8 Core-/Service-/Dev-Guides gegen den realen Code synchronisiert.

## Decision Record (`E10`)

1. **Lazy PEP-562-Export für `DocEnsurance` (`E2`):** Verhindert, dass ein bloßes `import qb_cubie` das `services`-Paket lädt und 5 bestehende Service-Isolations-Gates bricht, während `from qb_cubie import DocEnsurance` und Consumer-`mypy` voll funktionieren.
2. **Migration des `RUN-1`-Guards in `PHASE_RED` (`E3`):** `test_pep561_packaging_contract.py` wurde bereits in `PHASE_RED` auf `RUN6_REQUIRED_EXPORTS` + `FORBIDDEN_DOCFRAME_EXPORTS` umgestellt; `PHASE_GREEN` erhielt eine explizite Allowlist für `src/**/*.py` + `../../../../../../scripts/check_wheel.py` (`0` Edits in `tests/`, `PM1 = 0`).
3. **Entfernung von `CloudpickleCodec(isolation=...)` (`E4` Option A):** `0` Aufrufer mit `isolation=` im Repository (pre-1.0); vollständige Beseitigung der irreführenden Schein-Invariante statt Altlast-Wrapper.
4. **`RunTrace.evaluation: bool = False` (`H1`/`M-P6`):** Schärft `RunTrace.evaluation` symmetrisch zu `EvaluationTrace.evaluation` und `ReviewTrace.passed`, sodass Consumer-Code (`_ok: bool = trace.evaluation`) ohne `None`-Guard typgeprüft kompiliert.
5. **Saubere Abgrenzung zu `RUN-7` (`E5`):** Die 3 verifizierten toten `# type: ignore[import-untyped]` in `codecs.py` (`169, 178, 204`) wurden bewusst erst für das Eigen-Dogfooding (`RUN-7`, `M4`) unberührt belassen.

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `dc18537b` | `test(api): add RUN-6 API symmetry, top-level exports, codecs and pylint contracts (E5)` | `test_pep561_packaging_contract.py` (migriert) + 4 neue F3-saubere Vertragssuiten (`test_ebt_api_symmetry.py`, `test_public_exports_contract.py`, `test_codecs_contracts.py`, `test_pylint_options.py`) |
| `PHASE_GREEN` | `a8eca586` | `feat(api): align EBT.run, top-level exports, codecs and Pylint adapter (E5)` | `6` Dateien unter `../../../../../../src/qb_cubie` (`__init__.py`, `core/__init__.py`, `ebt.py`, `protocols.py`, `codecs.py`, `pylint.py`) + `scripts/check_wheel.py` |
| `LIVING_DOCS` | `f7441c2a` | `docs(api): document RUN-6 top-level exports, EBT.run symmetry, codecs and Pylint adapter (E5)` | `../../../../../../README.md`, `CHANGELOG.md`, `GUIDE_Linter.md`, `GUIDE_Arena-Management.md`, `GUIDE_Contract-Semantics.md`, `GUIDE_RBT-Usage-Pattern.md`, `GUIDE_DocEnsurance.md`, `DEV-GUIDE_2-1`/`2-3`/`2-5` (`10` Dateien) |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-6.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue/migrierte Verträge & F3 | `pytest -q` (5 Dateien), `ruff check`, `mypy` | `52 failed, 8 passed`; `ruff`: `OK`, `mypy`: `0 issues` (ohne `# type: ignore`) |
| `PHASE_GREEN` neue/migrierte Verträge | `pytest -q` auf die 5 Suiten | `60 passed in 9.89s` (`0 failed`) |
| `PHASE_GREEN` Meta-, Service-, Tk- & Stil-Gates | `pytest -q` (`test_styleguide.py`, `ebt_modularization`, `service_architecture`, `lazy_cli`, `core_without_tk`) | `121 passed in 9.06s` (`ebt.py = 411 < 450`, alle `<= 500`) |
| `PHASE_GREEN` MyPy & Lint | `mypy --warn-unreachable src/qb_cubie` & `pytest -m "" tests/test_lint.py` | `68 source files, 0 issues`; `9 passed in 8.36s` |
| `PHASE_GREEN` Voll-Suite | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2792 passed, 12 skipped, 102 deselected` |
| `LIVING_DOCS` Doku-Gates | `docframe update` (2×), `docframe check`, `docensurance check`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | Alle 10 Dateien `OK`, `2 passed in 23.92s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-6.md](RUN-6.md) • [HYPOTHESIS_RUN-6.md](HYPOTHESIS_RUN-6.md) • [Nächster Zyklus (`RUN-7.md`)](RUN-7.md) • [Wiederaufnahme (`RUN-005.md`)](../RUN-005.md)
<!-- /qb:frame -->
