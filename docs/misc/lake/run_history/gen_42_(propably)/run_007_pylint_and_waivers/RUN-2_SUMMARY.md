<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Abschlussbericht `RUN-2`: Zentrale symbolbezogene `LintWaiver` & striktes Inline-Suppression-Verbot

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Durchführungsdatum:** 6. Dezember 2026, ~14:50 (CET)
- **Synthesebasis:** `RUN-2.md`, `docs/misc/runs/run_007_pylint_and_waivers/HYPOTHESIS_RUN-2.md`, `docs/misc/runs/RUN-008.md`, `src/qb_cubie/core/linters/waivers.py`, `src/qb_cubie/core/linter.py`, `tests/test_lint.py`, `tests/tests_core/tests_linters/test_lint_waivers.py`, `docs/core/GUIDE_Linter.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `12a0d915`)
- **Git-Log:** `12a0d915` ("docs(linter): document central LintWaiver API and strict suppression gates")

---

```text
Zyklus:        run_007_pylint_and_waivers/RUN-2 (Ausgangs-HEAD: f4c2caf1 -> Abschluss-HEAD: 12a0d915)
Knoten-Kette:  HYPOTHESIS -> PHASE_RED (62d7e305) -> PHASE_GREEN (4200517b) -> LIVING_DOCS (12a0d915)
Fortsetzung:   Kontrollierte Interrupt-Prevention während PHASE_GREEN (RUN-007 -> RUN-008), nahtlos abgeschlossen
Eskalationen:  Keine (0 GREEN_AUDIT-Vorfälle)
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

1. **First-Class `LintWaiver`-API (`V1`):** Das neue, rein Stdlib-basierte Modul `../../../../../../src/qb_cubie/core/linters/waivers.py` implementiert `LintWaiver`, `STALE_WAIVER_RULE_ID = "CUBIE-WAIVER-STALE"`, die exakte AST-Symbol-Auflösung (`func`, `Class.method`, `outer.inner`, `symbol=None` streng auf Modulebene, fail-closed bei Syntaxfehlern), `STATE-GUARD`-Validierung inklusive Duplikat-Schutz sowie deterministische Stale-Waiver-Diagnosen (`severity="error"`). `AstLinter.__init__` wurde vollständig abwärtskompatibel um die keyword-only Parameter `waivers`, `check_stale_waivers` und `waiver_base_dir` erweitert; `LintWaiver` und `STALE_WAIVER_RULE_ID` sind symmetrisch über alle öffentlichen Ebenen re-exportiert.
2. **Erweitertes Ruff-Profil & 13 zentrale `../../../../../../src`-Waivers (`V2`):** `tests/test_lint.py::_build_ruff()` prüft jetzt zusätzlich `BLE001`, `S102` und `B010`. Genau **13** zentrale, symbolbezogene `LintWaiver` (`SRC_RUFF_WAIVER_SPECS`, mit `tool="Ruff"` und `waiver_base_dir=PROJECT_ROOT`) decken alle **14** legitimen Treffer ab (inkl. Mehrfachtreffer in `_TaskFailure.__reduce__` sowie die in `HYPOTHESIS` entdeckten Stellen `filesystem_entry` und `EBT._cleanup_arena`), abgesichert durch Kalibrierungstests gegen Nachbar-Leaks und Stale-Waivers.
3. **Striktes Inline-Suppression-Totalverbot & strukturelle Bereinigung (`V3`):** Alle **19** Inline-Suppressions in `../../../../../../src/qb_cubie` und alle **19** Inline-Suppressions in `tests/` (exkl. `.arenas/`) wurden vollständig entfernt. `docframe.py` nutzt explizite Re-Exports plus literales `__all__` (kein `F403`), `service_core/rules.py` nutzt den Sentinel `_UnsetReporterType` (kein `# type: ignore[return-value]`), und `pyproject.toml` deklariert `[tool.mypy]` + `[[tool.mypy.overrides]]` für `cloudpickle` und `loky` als SSOT (via `tomllib` in `_build_mypy` übernommen). `NoInlineSuppressionRule()` greift ohne Waivers über ganz `src/qb_cubie/` und ganz `tests/` (exkl. `.arenas/`).
4. **Synchronisierte lebende Dokumentation (`LIVING_DOCS`):** `../../../../../core/GUIDE_Linter.md` dokumentiert die `LintWaiver`-API inkl. ausführbarem `DocEnsurance`-Beispiel (`PYTHONPATH="$PWD/tests"`-paritätisch); `docs/dev/DEV-GUIDE_TGD-Workflow.md` reflektiert die verschärften Lint-Gates und den `NODE_GREEN_AUDIT`-Eskalationspfad für neue zentrale Waivers unter `PHASE_GREEN`-Test-Freeze.

---

## 2. Decision Record (`E1`–`E7`, Freigabe `EMPFEHLUNGEN: ALLE`)

| ID | Entscheidung | Begründung |
| :-: | :--- | :--- |
| **`E1`** | Eigenes Stdlib-Modul `core/linters/waivers.py` + symmetrische Re-Exports | Hält `core/linter.py` deutlich unter `MODULE_LIMIT = 500`, wahrt `test_public_exports_contract.py` und vermeidet `libcst`/Service-Leaks. |
| **`E2`** | Exaktes AST-Symbol-Matching, `symbol=None` nur Modulebene, strenge `CUBIE-WAIVER-STALE`-Prüfung & Duplikat-Guard | Verhindert Nachbar-Leaks auf Klassen-/Dateiebene und *Vacuous Passes* bei vertippten Pfaden oder umbenannten Symbolen. |
| **`E3`** | Ruff `select=("E4","E7","E9","F","BLE001","S102","B010")` + exakt 13 zentrale `LintWaiver`s | Deckt alle 14 empirisch belegten legitimen Treffer in `../../../../../../src/qb_cubie` exakt ab und kalibriert `BLE001`/`S102`/`B010` aktiv gegen Regressionen. |
| **`E4`** | Strukturelle Beseitigung von `docframe.py:3` (`F403`) & `service_core/rules.py:250` (`type: ignore[return-value]`) | Vermeidet unnötige Waivers durch explizite Re-Exports (`__all__`) bzw. `_UnsetReporterType`-Sentinel mit `isinstance`-Narrowing. |
| **`E5`** | `[tool.mypy]` + `[[tool.mypy.overrides]]` (`cloudpickle`, `loky`) in `../../../../../../pyproject.toml` als SSOT + `tomllib` in `_build_mypy` | Garantiert grüne Direkt-CLI (`mypy src/qb_cubie`) sowie CWD-unabhängige Testläufe (explizit freigegebene `../../../../../../pyproject.toml`-Allowlist in `PHASE_GREEN`). |
| **`E6`** | Totalverbot über `../../../../../../src/qb_cubie` + ganz `tests/` (exkl. `.arenas/`) + Bereinigung aller 19 `tests/`-Suppressions in `PHASE_RED` | Sichert 0 Inline-Suppressions im gesamten Code- und Testbestand; `_load_symbol` hält `PHASE_RED` `mypy --warn-unused-ignores`-sauber. |
| **`E7`** | Synchronisation von `../../../../../core/GUIDE_Linter.md` und `docs/dev/DEV-GUIDE_TGD-Workflow.md` | Verankert `LintWaiver`-Nutzung mit ausführbarem `DocEnsurance`-Beispiel sowie den `GREEN_AUDIT`-Waiver-Prozess. |

---

## 3. Commit- & Schreibgrenzen-Nachweis (`H-D1`)

| Knoten | Commit | Geänderte Datei(en) | Schreibgrenze |
| :--- | :--- | :--- | :--- |
| **`HYPOTHESIS`** | *(unversioniert)* | `HYPOTHESIS_RUN-2.md` | `src=0`, `tests=0`, tracked `docs=0` |
| **`PHASE_RED`** | `62d7e305` | 7 Dateien unter `../../../../../../tests` (`+1137/-80`, inkl. `test_lint.py` & `test_lint_waivers.py`) | `src=0`, `pyproject.toml=0`, `docs=0` |
| **`PHASE_GREEN`** | `4200517b` | 14 Dateien unter `../../../../../../src` + `pyproject.toml` (`+560/-25`, inkl. `waivers.py`) | `tests=0`, `docs=0` (`../../../../../../pyproject.toml` gemäß `E5`) |
| **`LIVING_DOCS`** | `12a0d915` | `../../../../../core/GUIDE_Linter.md` & `docs/dev/DEV-GUIDE_TGD-Workflow.md` (`+74/-3`) | `src=0`, `tests=0`, `pyproject.toml=0` |

**Besonderheit (Interrupt-Prevention):** Zwischen `RUN-007` und `RUN-008` wurde `PHASE_GREEN` kontrolliert nach Abschluss der Implementierung (vor dem Gesamtsuiten-Volllauf und Commit) angehalten, über [`RUN-008.md`](../RUN-008.md) dokumentiert und in einem frischen Subagenten-Kontext (inkl. 1-Zeilen-Umbruch in `waivers.py:148` für `10.00/10` Pylint) vollständig abgenommen und atomar in `4200517b` committet.

---

## 4. Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `PHASE_RED` neue Verträge & Test-Hygiene | `pytest` auf neue Verträge, `ruff check` & `MYPYPATH=src mypy --warn-unused-ignores` auf 7 Testdateien | 56 neue Verträge deterministisch rot; 5 bereinigte Testmodule, `ruff` & `mypy` grün |
| `PHASE_GREEN` Pylint & Ruff (`waivers.py`) | `.venv/bin/pylint src/qb_cubie/core/linters/waivers.py` & `.venv/bin/ruff check src/qb_cubie/core/linters/waivers.py` | **`10.00/10`** / **`All checks passed!`** (Exit `0`) |
| `PHASE_GREEN` Waiver- & Lint-Gate | `.venv/bin/python -m pytest -q -o addopts= tests/tests_core/tests_linters/test_lint_waivers.py tests/test_lint.py` | **`76 passed in 19.88s`** (Exit `0`) |
| `PHASE_GREEN` Styleguide & Public-Exports | `.venv/bin/python -m pytest -q tests/test_styleguide.py tests/tests_meta/test_public_exports_contract.py` | **`18 passed in 1.89s`** (Exit `0`) |
| `PHASE_GREEN` MyPy Direkt-CLI (`../../../../../../src`) | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` | **`Success: no issues found in 69 source files`** (Exit `0`) |
| `PHASE_GREEN` Gesamtsuite | `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | **`2859 passed, 12 skipped, 112 deselected in 301.66s`** (Exit `0`) |
| `PHASE_GREEN` Beobachtender Doku-Check | `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | **`2 passed in 26.56s`** (0 `../../../../..`-Edits in `PHASE_GREEN`) |
| `LIVING_DOCS` `DocFrame` (2×) & `check` | `docframe update` (2×) & `docframe check --format text` auf `GUIDE_Linter.md` & `DEV-GUIDE_TGD-Workflow.md` | Idempotent `Updated 0 file(s)` / **`OK`** (Exit `0`) |
| `LIVING_DOCS` `DocEnsurance` (CLI & IDE-Parität) | `docensurance check` (CLI & `PYTHONPATH="$PWD/tests"`) auf `GUIDE_Linter.md` & `DEV-GUIDE_TGD-Workflow.md` | **`OK`** auf allen Läufen (Exit `0`) |
| `LIVING_DOCS` Doku-Pytest-Gates | `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | **`2 passed in 29.76s`** (Exit `0`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente:**  
[SERIES.md](SERIES.md) • [SERIES_SUMMARY.md](SERIES_SUMMARY.md) • [RUN-2.md](RUN-2.md) • [HYPOTHESIS_RUN-2.md](HYPOTHESIS_RUN-2.md) • [RUN-008.md](../RUN-008.md) • [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
<!-- /qb:frame -->
