# RUN-3 Abschlussbericht: Windows-2022-Kompatibilität (`CI-Data-2`-Befunde & Matrix-Vertrag)

- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3`
- **Ausgangs-Commit (`HEAD`):** `9acb3e37` *("Tried to prepare orchestrator_attempt_2/RUN-3.md")*
- **Serien-Fahrplan:** [SERIES_WINDOWS_COMPAT.md](./SERIES_WINDOWS_COMPAT.md)
- **Analyse-Bericht:** [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md)
- **Status:** Alle fünf `CI-Data-2`-Cluster (`RUN-3a`..`RUN-3e`) lokal deterministisch falsifiziert/behoben bzw. diagnostisch gehärtet und bis `LIVING_DOCS` abgeschlossen (kein `git push`).

---

## 1. Abgeschlossene SRP-Zyklen & Commits (lokal auf `experimental`, kein `git push`)

| Zyklus / Knoten | Commit | Scope & Ergebnis |
| :--- | :--- | :--- |
| **`RUN-3` (`ANALYSIS`)** | `67295ba8` | Tiefenanalyse aller 5 `CI-Data-2`-Cluster; `E1`..`E5`-Entscheidungsmatrix; SRP-Schnitt in `RUN-3a`..`RUN-3e`. |
| **`RUN-3a` (`PHASE_RED`)** | `4e5171ce` | Deterministischer Linux-Regressionstest (`test_ebt_in_memory_workspace_view_handles_windows_driveless_rooted_paths` via `PureWindowsPath`-Monkeypatch) in `../../../../../../tests/tests_core/tests_service_core/test_workspace.py`. |
| **`RUN-3a` (`PHASE_GREEN`)** | `f3aced5e` | Fix in `InMemoryWorkspaceView._normalize_query()` (`src/qb_cubie/core/service_core/workspace.py:74`: `if candidate.is_absolute() or candidate.anchor or candidate.drive:`); `GUIDE_Service-Core.md` unverändert. |
| **`RUN-3b` (`PHASE_RED` / Test-Fix)** | `3da114ab` | Win32-`\\?\`-Portabilität in `../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py` (`_relocation._readlink_target()`, nicht-verdoppelnder Monkeypatch + `already_prefixed`-Parametrisierung; `0` `src/`-Diff). |
| **`RUN-3c` (`PHASE_RED` / Test-Fix)** | `34438d44` | Backslash-Escape-Test in `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py:403` auf 3 `..`-Sprünge (`r"nested\sub/../../../outside"`) angepasst (`0` `../../../../../../src`-Diff). |
| **`RUN-3d` (`PHASE_RED`)** | `b02cb44d` | Deterministischer Unit-Test `../../../../../../tests/tests_meta/test_wheel_diagnostics.py` für `_assert_stage_completed()`-Diagnostik (`reason`, `process_reason`, `phases`, `stderr.log`). |
| **`RUN-3d` (`PHASE_GREEN`)** | `640e4674` | Diagnostik-Härtung in `tests/wheel/ollama_agents_installed.py::_assert_stage_completed()` (`_failed_phases()`, `_stderr_excerpts()`); gemäß Ehrlichkeits-Schranke `0` spekulative Änderungen an `../../../../../../experiments`. |
| **`RUN-3e` (`PHASE_GREEN` / Gate)** | `61e4c05b` | `M12`-Guard in `../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py` auf 3-OS-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022`) umgestellt; veraltete Freeze-Kommentare in `.github/workflows/ci.yml` bereinigt. |
| **`RUN-3e` (`LIVING_DOCS`)** | `ed35970f` | `../../../../../../CI_PLATFORM_STATUS.md` ehrlich aktualisiert (Cluster 1–3 lokal behoben, Cluster 4 diagnostisch gehärtet, offener GitHub-Actions-Vorbehalt explizit vermerkt). |

---

## 2. Abschließende End-to-End-Verifikation

- **Gesamt-Testsuite (`.venv/bin/python -m pytest -q`):** `2083 passed, 12 skipped, 102 deselected, 6 warnings in 285.80s` (Exit `0`; inkl. `test_doc_frame.py`, `test_doc_ensurance.py`, `test_styleguide.py` und `test_ci_workflow_docs_gate.py`).
- **`MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie`:** Exit `0` (`Success: no issues found in 56 source files`).
- **`MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie`:** Exit `0` (`Success: no issues found in 56 source files`).
- **Out-of-Scope-Integrität (`git diff 9acb3e37 -- .github/workflows/ci.yml KNOWN_ISSUES.md`):** `../../../../../../KNOWN_ISSUES.md` (`BUG-004`, `BUG-010`) hat `0` Diff; `.github/workflows/ci.yml` behält die aktive 3-OS-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022`) und bereinigt ausschließlich die beiden veralteten Freeze-Kommentarblöcke.

---

## 3. Offene Verifikationspunkte für GitHub Actions (`windows-2022`)

1. **Repository-Suite (`pytest -m "not slow" -q` & `pytest -m slow -q`):** Die reale Bestätigung aller Repo-Tests auf `windows-2022` (Python 3.13 & 3.14) — insbesondere des zuvor übersprungenen Schritts `pytest -m slow -q` — steht bis zum Push und CI-Lauf aus.
2. **Wheel-Job (`developer-calibration` `infrastructure_error`):** Beim nächsten `windows-2022`-Lauf liefert die gehärtete Diagnostik in `../../../../../../tests/wheel/ollama_agents_installed.py` (`reason`, `process_reason`, fehlgeschlagene `phases`, `transport/stderr.log`) erstmals den konkreten Fehlergrund.

---

## 4. Kurze Bewertung des AGY-Orchestrator-Modus (`DEV-GUIDE_Run-Documents.md`)

- **Effektivität der geschichteten Zerlegung (`Typ C` + `Typ B`):** Alle fünf heterogenen Cluster (`service_core`, `arenas`, `wheel`, `meta`-CI-Gate) ließen sich mit minimalen, streng getrennten Diffs abarbeiten; `GREEN_AUDIT` war in keinem Zyklus nötig.
- **Ehrlichkeits-Schranke & Kontext-Reset:** Frische Subagenten pro Knoten verhinderten Kontext-Drift, und die Ehrlichkeits-Schranke in Cluster 4 schützte zuverlässig vor spekulativen Eingriffen in `../../../../../../experiments` ohne Windows-Beleg.
- **Klasse-2-Disziplin (`PM5`):** Durch explizite `git add <allowlist>`-Übergaben blieben `SERIES_WINDOWS_COMPAT.md` und `RUN-3a.md`..`RUN-3e.md` bis zum Abschluss-Commit sauber aus den Zwischen-Commits herausgehalten.
