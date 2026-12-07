<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Serien-Abschlussbericht: `run_007_pylint_and_waivers` (`RUN-1` .. `RUN-2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Durchführungsdatum:** 6. Dezember 2026, ~14:50 (CET)
- **Synthesebasis:** `../RUN-007.md`, `docs/misc/runs/RUN-008.md`, `docs/misc/runs/run_007_pylint_and_waivers/SERIES.md`, `docs/misc/runs/run_007_pylint_and_waivers/RUN-1_SUMMARY.md`, `docs/misc/runs/run_007_pylint_and_waivers/RUN-2_SUMMARY.md`, `git log --stat --oneline d1ab4ac7..12a0d915`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `12a0d915`)
- **Git-Log:** `12a0d915` ("docs(linter): document central LintWaiver API and strict suppression gates")

---

```text
Serie:         run_007_pylint_and_waivers (RUN-007 -> nahtlose Fortsetzung RUN-008)
Commit-Spanne: d1ab4ac7 -> 12a0d915 (6 atomare, phasenreine lokale Commits; kein git push)
Zyklen:        RUN-1 (Abgeschlossen: f4c2caf1) -> RUN-2 (Abgeschlossen: 12a0d915)
Eskalationen:  0 GREEN_AUDIT-Vorfälle; 1 geplanter Interrupt-Prevention-Checkpoint (RUN-007 -> RUN-008)
```
<!-- /qb:frame -->

## 1. Gesamtergebnis (Executive Summary)

Die zweischichtige TGD-Serie **`run_007_pylint_and_waivers`** (`RUN-1` + `RUN-2`) hat sämtliche Zielvorgaben aus [`RUN-007.md`](../RUN-007.md) und [`RUN-008.md`](../RUN-008.md) vollständig, verifiziert und ohne Schreibgrenzen- oder Eskalationsvorfälle abgeschlossen:

1. **Schicht 1 (`RUN-1` — Pylint IDE-vs.-CLI-Parität):** Relatives Dot-Segment-Normalisieren (`_normalize_pylint_target`) in `../../../../../../src/qb_cubie/core/linters/pylint.py` eliminiert die `F0010`-Falle bei `Path(".")` / `Path("..")` unter vergiftetem `PYTHONPATH` (z. B. PyCharm-Test-Runner oder `PYTHONPATH="$PWD/tests"`), ohne `PYTHONPATH` zu mutieren und ohne Symlinks aufzulösen.
2. **Schicht 2 (`RUN-2` — First-Class `LintWaiver` & striktes Suppression-Totalverbot `V1`–`V3`):**
   - **`V1`:** Neue, rein Stdlib-basierte Waiver-Engine (`../../../../../../src/qb_cubie/core/linters/waivers.py`) mit symbolbezogenem `LintWaiver`, exakter AST-Symbol-Auflösung, `STATE-GUARD`-Validierung und deterministischer Stale-Erkennung (`CUBIE-WAIVER-STALE`, `severity="error"`), abwärtskompatibel integriert in `AstLinter` und symmetrisch re-exportiert.
   - **`V2`:** Erweitertes Ruff-Dogfooding-Profil (`E4, E7, E9, F, BLE001, S102, B010`) in `../../../../../../tests/test_lint.py` mit genau **13** zentralen, symbolbezogenen `LintWaiver`s für die **14** legitimen `src/`-Stellen sowie aktiven Kalibrierungstests gegen Nachbar-Leaks und Stale-Waivers.
   - **`V3`:** **0** Inline-Suppressions in `../../../../../../src/qb_cubie` (19 entfernt) und **0** Inline-Suppressions in ganz `tests/` exkl. `.arenas/` (19 entfernt), durchgesetzt über `NoInlineSuppressionRule()` ohne Waivers; `docframe.py` (`F403`) und `service_core/rules.py` (`type: ignore[return-value]`) strukturell bereinigt; `[tool.mypy]` + `[[tool.mypy.overrides]]` (`cloudpickle`, `loky`) zentral in `pyproject.toml` als SSOT verankert.
3. **Lebende Dokumentation (`LIVING_DOCS`):** Sowohl `../../../../../core/GUIDE_Linter.md` (Pylint-Normalisierung + `LintWaiver`-Abschnitt mit ausführbarem `DocEnsurance`-Beispiel) als auch `docs/dev/DEV-GUIDE_TGD-Workflow.md` (verschärfte Lint-Gates + `GREEN_AUDIT`-Waiver-Prozess) sind synchronisiert und bestehen `DocFrame` sowie `DocEnsurance` (inkl. `PYTHONPATH="$PWD/tests"`).

---

## 2. Vollständige Commit-Kette (`H-D1`: 1 Knoten = 1 Commit)

| Zyklus | Knoten | Commit | Kurzfassung & Umfang | Schreibgrenze |
| :--- | :--- | :--- | :--- | :--- |
| **`RUN-1`** | `PHASE_RED` | `8f3b0544` | `test(pylint): add RED regression contracts for dot-paths under PYTHONPATH` (`1 file`, `+232/-0`) | Nur `../../../../../../tests` |
| **`RUN-1`** | `PHASE_GREEN` | `29dc7eb7` | `fix(pylint): normalize dot-segment target paths for PYTHONPATH parity` (`1 file`, `+9/-1`) | Nur `../../../../../../src` |
| **`RUN-1`** | `LIVING_DOCS` | `f4c2caf1` | `docs(linter): document Pylint dot-path normalization under PYTHONPATH` (`1 file`, `+2/-0`) | Nur `../../../../..` |
| **`RUN-2`** | `PHASE_RED` | `62d7e305` | `test(lint): add RED contracts for central LintWaiver and strict suppression ban` (`7 files`, `+1137/-80`) | Nur `../../../../../../tests` |
| **`RUN-2`** | `PHASE_GREEN` | `4200517b` | `feat(linter): add symbol-scoped LintWaiver and remove src inline suppressions` (`15 files`, `+560/-25`) | Nur `../../../../../../src` + `pyproject.toml` (`E5`) |
| **`RUN-2`** | `LIVING_DOCS` | `12a0d915` | `docs(linter): document central LintWaiver API and strict suppression gates` (`2 files`, `+74/-3`) | Nur `../../../../..` |

---

## 3. Abschließender Verifikationsstand (`HEAD = 12a0d915`)

| Qualitäts-Gate | Gemessenes Endergebnis |
| :--- | :--- |
| Funktionale Gesamtsuite (`--ignore=test_doc_frame,test_doc_ensurance`) | **`2859 passed, 12 skipped, 112 deselected`** (Exit `0`) |
| Waiver- & internes Lint-Gate (`test_lint_waivers.py` + `test_lint.py`) | **`76 passed`** (Exit `0`) |
| Styleguide & Public-Exports (`test_styleguide.py` + `test_public_exports_contract.py`) | **`18 passed`** (Exit `0`) |
| `Pylint` IDE-Parität (`PYTHONPATH="$PWD/tests"` auf `test_pylint_options.py`) | **`44 passed`** (Exit `0`) |
| `Pylint` Score neues Modul (`../../../../../../src/qb_cubie/core/linters/waivers.py`) | **`10.00/10`** (Exit `0`) |
| `MyPy` Direkt-CLI (`--warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie`) | **`Success: no issues found in 69 source files`** (Exit `0`) |
| `DocFrame` & `DocEnsurance` (`../../../../../../tests/test_doc_frame.py` + `tests/test_doc_ensurance.py`) | **`2 passed`** (Exit `0`) |
| `GUIDE_Linter.md` `DocEnsurance` unter `PYTHONPATH="$PWD/tests"` | **`OK`** (Exit `0`) |
| Klasse-2-Hygiene (`git status --short`) | Nur unversionierte Lauf-Artefakte unter `../../../../runs`; `0` uncommittete Änderungen an `src/`, `tests/`, `pyproject.toml`, `docs/core/`, `docs/dev/` |

---

## 4. Nachgelagerte Abschluss-Hygiene (Hinweis für Nutzer)

Gemäß dem 3-Zustands-Artefakt-Lebenszyklus in [`DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) bleiben `../RUN-007.md`, `docs/misc/runs/RUN-008.md` und `docs/misc/runs/run_007_pylint_and_waivers/` zunächst bewusst unversioniert liegen, damit sie geprüft und nach Abschluss entweder bereinigt oder (falls gewünscht) selektiv nach `docs/misc/lake/` archiviert werden können. Ein `git push` erfolgte gemäß Vorgabe nicht.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-1_SUMMARY.md](RUN-1_SUMMARY.md) • [RUN-2_SUMMARY.md](RUN-2_SUMMARY.md) • [RUN-007.md](../RUN-007.md) • [RUN-008.md](../RUN-008.md) • [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
<!-- /qb:frame -->
