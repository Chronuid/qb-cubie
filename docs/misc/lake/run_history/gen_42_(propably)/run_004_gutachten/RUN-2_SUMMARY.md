<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-2 Summary: PEP-561-Marker `py.typed` & Consumer-Smoke-Check (`E3`, `M2`, `H-D4`, `BUG-012`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~05:26 (CET)
- **Synthesebasis:** `RUN-2.md`, `HYPOTHESIS_RUN-2.md`, Commits `ab5e2de0` (`RED`), `92223afa` (`GREEN`), `3d8d842e` (`LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `3d8d842e`)
- **Git-Log:** `3d8d842e` ("docs(packaging): close BUG-012 and document PEP-561 wheel smoke checks")

---

```text
Zyklus:        run_004_gutachten/RUN-2 (Schicht 1, P0 — E3 / M2 / H-D4 / BUG-012)
Baseline/Ende: b8080a83 -> 3d8d842e (3 atomare Commits, 0 GREEN_AUDIT, kein git push)
Ergebnis:      Vollständig abgeschlossen (alle Gates + Offline-Wheel-Build grün)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-2` hat **`BUG-012` (`M2` / `E3` / `H-D4`)** vollständig geschlossen: `../../../../../../src/qb_cubie/py.typed` (0 Bytes) wird über `"qb_cubie" = ["py.typed"]` in `pyproject.toml` (plus Classifier `"Typing :: Typed"`) ins Core-Wheel aufgenommen, und `scripts/check_wheel.py` verifiziert sowohl die leere Markerdatei im ZIP (`verify_wheel_typing_marker`), die 30 öffentlichen Basis-Exports (`verify_installed_public_exports`) als auch plattformübergreifendes externes `mypy` ohne `follow_untyped_imports` inkl. `[assignment]`-Gegenprobe (`verify_consumer_mypy`). Alle drei Schreibknoten liefen ohne `GREEN_AUDIT` sauber grün (`2651 passed`).

## Decision Record (`E10`)

1. **Temporäre `consumer_mypy.ini` statt `--config-file /dev/null` (`E2`):** `/dev/null` scheitert auf `windows-2022` mit Exit `2`; `[mypy]\n` in einer isolierten Datei liefert identische strenge PEP-561-Semantik auf Linux, macOS und Windows.
2. **Wiederverwendung des `[linters]`-Venvs in `check_wheel.py` (`E3`):** Vermeidet ein zusätzliches Venv und Extra-Downloads; `verify_consumer_mypy` filtert `MYPY*`-Umgebungsvariablen und prüft zusätzlich `bad: int = case` (`[assignment]`) gegen *Vacuous Passes*.
3. **Vorwärtskompatible Basis-Export-Menge (`E4`):** `REQUIRED_PUBLIC_BASE_EXPORTS` (30 Symbole aus aktuellem `__all__`) per `issubset` geprüft — nimmt `RUN-6`-Exports nicht vorweg und bricht nicht bei späteren Erweiterungen.
4. **`../../../../../../tests/wheel/smoke_installed.py` unangetastet (`E5`):** Alle Consumer-Checks laufen direkt in `../../../../../../scripts/check_wheel.py`, wodurch `PM1` (`tests/**/*.py = 0` in `PHASE_GREEN`) strikt erhalten blieb.
5. **100 % offline `PHASE_RED`-Suite (`E6`):** `test_pep561_packaging_contract.py` läuft in `< 2 s` komplett ohne Netzwerkbau, ergänzt durch einen realen `uv build --offline`-Check in `PHASE_GREEN`.

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `ab5e2de0` | `test(packaging): add PEP-561 py.typed and wheel consumer smoke contract tests (BUG-012)` | `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` (`+780`) |
| `PHASE_GREEN` | `92223afa` | `build(packaging): add PEP-561 py.typed marker and wheel consumer smoke checks (BUG-012)` | `../../../../../../src/qb_cubie/py.typed`, `pyproject.toml`, `scripts/check_wheel.py` (`+234`) |
| `LIVING_DOCS` | `3d8d842e` | `docs(packaging): close BUG-012 and document PEP-561 wheel smoke checks` | `../../../../../../KNOWN_ISSUES.md`, `docs/misc/lake/SOLVED_ISSUES.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md` |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-2.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue Verträge | `.venv/bin/python -m pytest -q tests/tests_meta/test_pep561_packaging_contract.py` | `7 failed, 1 passed in 1.91s` (`M-P1`..`M-P7` rot, Kalibrierung grün) |
| `PHASE_RED` F3 Hygiene | `ruff check` & `MYPYPATH=src mypy` auf neuer Testdatei | `All checks passed!`, `0 issues` |
| `PHASE_GREEN` Gezielte Verträge | `pytest -q tests/tests_meta/test_pep561_packaging_contract.py tests/tests_core/tests_arenas/test_ci_platform_stage1.py` | `29 passed in 9.94s` |
| `PHASE_GREEN` Offline-Wheel-Probe | `uv build --offline` + `verify_wheel_typing_marker(...)` | `REAL_WHEEL_OK: qb_cubie-0.1.5-py3-none-any.whl` |
| `PHASE_GREEN` Voll-Suite & Stil | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2651 passed, 12 skipped, 102 deselected` |
| `LIVING_DOCS` Doku-Gates | `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | `2 passed in 23.46s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-2.md](RUN-2.md) • [HYPOTHESIS_RUN-2.md](HYPOTHESIS_RUN-2.md) • [DEV-GUIDE_Release-Preparation.md](../../../../../dev/DEV-GUIDE_Release-Preparation.md) • [SOLVED_ISSUES.md](../../../SOLVED_ISSUES.md)
<!-- /qb:frame -->
