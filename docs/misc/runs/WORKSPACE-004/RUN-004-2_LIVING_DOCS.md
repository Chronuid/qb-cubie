# RUN-004-2: Doku-Abgleich & ehrlicher `CI_PLATFORM_STATUS.md`-Sync (`LIVING_DOCS`)

- **Knoten-Handbuch:** [NODE_LIVING_DOCS.md](../../../tgd/NODE_LIVING_DOCS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-2` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-2_LIVING_DOCS.md`)*
- **Ausgangs-Commit (`HEAD`):** `8cd1ba0c` *("fix(ebt): strip Windows extended-length prefixes in post.fs confinement (RUN-004-2)")*
- **Ziel-Artefakt(e):** `CI_PLATFORM_STATUS.md`, ggf. `KNOWN_ISSUES.md` (und direkt betroffene Core-Doku nur bei realem Code-Delta)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Ehrliche Aktualisierung von `CI_PLATFORM_STATUS.md` gemäß `E5` und Ehrlichkeits-/Evidenz-Schranke ([docs/tgd/README.md](../../../tgd/README.md#44-nachvollziehbarkeit-resilienz--evidenz-schranken)): Den realen verifizierten CI-Stand (`v0.1.6` / Run `48002644099`: `windows-2022` Python `3.13` & `3.14` rot in Step `7` mit 2 Regressionen, Step `8` `slow` geskippt; Linux, macOS und alle `Wheel`-Jobs grün) sowie den lokalen Fix-Stand (`RUN-004-1` + `RUN-004-2` mit deterministischen Linux-Vertragstests lokal behoben, finale Windows-CI-Abnahme inkl. Step `8` `slow` erst nach Maintainer-Push ausstehend) transparent dokumentieren — **ohne** `windows-2022` vorab als „wieder CI-grün“ zu behaupten.
2. Prüfung von `KNOWN_ISSUES.md` (insb. ob der Out-of-Scope-Cross-Reference-Befund aus `ANALYSIS_2.md`/`HYPOTHESIS_2.md` zu `src/qb_cubie/core/arenas/hydration.py:117` — fehlendes `\\?\`-Stripping nach `readlink()` — gemäß `docs/dev/DEV-GUIDE_Write-down-the-bugs.md` aufgenommen werden sollte) sowie Abgleich gegen realen Code-Stand (`src/qb_cubie/core/_ebt_evaluation.py`, `PM4`).
3. Vollständige Verifikation aller `LIVING_DOCS`-Gates (`docframe update` 2× idempotent, `docframe check`, `docensurance check`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`) unter ausnahmefreier Schreibgrenze (`src/ = 0`, `tests/ = 0`) und genau 1 lokaler Commit (`docs: update CI platform status and known issues for RUN-004-2`).

## 2. Kontext-Delta
- Abgeschlossene produktive Commits in `RUN-004` (alle lokal, kein `git push`):
  - `RUN-004-1` (Defekt A — `MyPy` Cross-Drive): `cd15e7a1` (`test(mypy)`), `cc288ccc` (`fix(mypy)` in `src/qb_cubie/core/linters/mypy.py`), `9aa66ef9` (`docs:` in `docs/core/GUIDE_Linter.md`).
  - `RUN-004-2` (Defekt B — `EBT` `post.fs`-Confinement): `4263dbd8` (`test(ebt)` in `test_ebt_post_fs_confinement.py` + `test_ebt_post_fs_confinement_windows.py`), `8cd1ba0c` (`fix(ebt)` in `src/qb_cubie/core/_ebt_evaluation.py`: `_strip_extended_length_prefix` mit `is_absolute()`-Guard symmetrisch in `_follow_confined_link` und `_resolve_confined_junction`).
- Lokale Verifikation nach `8cd1ba0c`: `2865 passed, 12 skipped, 172 deselected`, `tests/test_lint.py tests/test_styleguide.py` `35 passed`, `tests/test_doc_frame.py tests/test_doc_ensurance.py` `2 passed` (`0` Diagnosen).
- Verifizierter Remote-CI-Stand (Run `48002644099`, `af02610b`, 14. Dez. 2026): `ubuntu-24.04` (3.13/3.14) ✅, `macos-15` (3.13/3.14) ✅, alle 6 `Wheel`-Jobs (inkl. `windows-2022` 3.13/3.14) ✅, `Repository / windows-2022 / Python 3.13 & 3.14` ❌ in Step `7` (`2 failed`, Step `8` `slow` geskippt).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`)
- **Schreibgrenze:** Allowlist ausschließlich produktive Doku (`CI_PLATFORM_STATUS.md`, `KNOWN_ISSUES.md`, `docs/**/*.md`, `README.md`, `CHANGELOG.md`); Denylist ausnahmefrei `src/ = 0`, `tests/ = 0`.
- **Pflicht-Gates vor Commit:**
  1. Für jede geänderte Doku-Datei:
     - `.venv/bin/python -m qb_cubie docframe update <pfad>` (2×, 2. Lauf `Updated 0 file(s)`)
     - `.venv/bin/python -m qb_cubie docframe check <pfad> --format text`
     - `.venv/bin/python -m qb_cubie docensurance check <pfad> --format text`
  2. Vollständige Doku-Gates: `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`.
  3. Schreibgrenze: `git status --short` (`src/ = 0`, `tests/ = 0`).
- **Git-Disziplin:** Genau 1 lokaler Commit (`docs: update CI platform status and known issues for RUN-004-2`) — ausschließlich die explizit geänderten Doku-Pfade stagen! **NIEMALS** `git add -A` oder `git add .`! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_LIVING_DOCS.md](../../../tgd/NODE_LIVING_DOCS.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `LIVING_DOCS`-Gates & `PM4`
- [CI_PLATFORM_STATUS.md](../../../../../CI_PLATFORM_STATUS.md) — Plattformstatus (aktualisieren per `E5`)
- [KNOWN_ISSUES.md](../../../../../KNOWN_ISSUES.md) — bekannte Issues
- [_ebt_evaluation.py](../../../../../src/qb_cubie/core/_ebt_evaluation.py) — tatsächlicher Code-Stand (`PM4`)

### Nur bei Bedarf (`On-Demand`)
- [DEV-GUIDE_Write-down-the-bugs.md](../../../dev/DEV-GUIDE_Write-down-the-bugs.md) — Format für `KNOWN_ISSUES.md`
- [HYPOTHESIS_2.md](./HYPOTHESIS_2.md) — Kontext zu `H6` (`hydration.py`) & `H7`
