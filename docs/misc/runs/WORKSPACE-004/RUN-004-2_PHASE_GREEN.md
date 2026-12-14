# RUN-004-2: `EBT` `post.fs`-Confinement Windows-Fix (`PHASE_GREEN`)

- **Knoten-Handbuch:** [NODE_PHASE_GREEN.md](../../../tgd/NODE_PHASE_GREEN.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-2` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-2_PHASE_GREEN.md`)*
- **Ausgangs-Commit (`HEAD`):** `4263dbd8` *("test(ebt): add Windows post.fs confinement contract tests (RUN-004-2)")*
- **Ziel-Artefakt(e):** `src/qb_cubie/core/_ebt_evaluation.py`
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Minimal-invasive Umsetzung von Modell B (`H1`–`H3` aus `HYPOTHESIS_2.md`) in `src/qb_cubie/core/_ebt_evaluation.py` unter striktem Test-Freeze (`tests/**/*.py = 0`, `docs/**/*.md = 0`), sodass alle `9` neuen Windows-Confinement-Verträge sowie die gesamte Test-, Lint- und Styleguide-Suite grün laufen und alle `M-H1`..`M-H5`-Sicherheits-Invarianten unverändert gewahrt bleiben.
2. Nachweis aller `PHASE_GREEN`-Abnahme-Gates inkl. beobachtendem Doku-Check (`PM3`, ohne `docs/` anzufassen) und Abschluss über genau einen lokalen Commit (`fix(ebt): strip Windows extended-length prefixes in post.fs confinement (RUN-004-2)`).

## 2. Kontext-Delta
- `PHASE_RED` (`4263dbd8`) hat die Verträge in `test_ebt_post_fs_confinement.py` und `test_ebt_post_fs_confinement_windows.py` eingefroren (`9 failed, 42 passed` — alle 9 `\\?\`/`\\?\UNC\`-Verträge deterministisch rot, alle 33 Bestandstests + 9 `M-H4`-Negativkontrollen grün).
- Umzusetzen gemäß `HYPOTHESIS_2.md` (Modell B):
  - Typparametrisierter Helper `_strip_extended_length_prefix(path: _PathT) -> _PathT` (`_PathT = TypeVar("_PathT", bound=PurePath)`), der `\\?\UNC\` (case-insensitiv) und `\\?\` über `type(path)(...)` **nur dann** entfernt, wenn `stripped.is_absolute()` gilt (schützt gegen `\\?\Volume{...}`, `\\?\relative\...`, `\\?\C:rel` und lässt alle `PosixPath`-Pfade unangetastet).
  - Symmetrische Anwendung in `_follow_confined_link` und `_resolve_confined_junction`.
- Stil-Grenzen (`Style-Guide.md`): `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, einzeilige englische Docstrings, `0` Inline-Suppressions. `src/qb_cubie/core/arenas/hydration.py` bleibt strikt außer Scope (`H6`).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`, `H1`–`H7`)
- **Schreibgrenze:** Allowlist ausschließlich `src/qb_cubie/core/_ebt_evaluation.py` (sowie im unbehebbaren Eskalationsfall exklusiv `tests/GREEN_AUDIT.md`); Denylist `tests/**/*.py = 0`, `docs/**/*.md = 0` (`PM1`, `PM3`).
- **Pflicht-Gates vor Commit:**
  1. Funktionale Tests & Meta-Gates:
     `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`
  2. Internes Lint- & Styleguide-Gate:
     `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py`
  3. **Beobachtender Doku-Check** (`PM3`, `docs/` NICHT bearbeiten!):
     `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`
  4. Schreibgrenze: `git diff --name-only` (`tests/**/*.py = 0`, `docs/ = 0`).
- **Git-Disziplin:** Genau 1 lokaler Commit (`fix(ebt): strip Windows extended-length prefixes in post.fs confinement (RUN-004-2)`). **NIEMALS** `git add -A` oder `git add .` — ausschließlich `git add src/qb_cubie/core/_ebt_evaluation.py`! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_PHASE_GREEN.md](../../../tgd/NODE_PHASE_GREEN.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `PHASE_GREEN`-Gates, `PM1`, `PM3`, `PM8`
- [HYPOTHESIS_2.md](./HYPOTHESIS_2.md) — Modell B, `H1`–`H3`
- [Style-Guide.md](../../../dev/Style-Guide.md) — `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, Docstrings

### Nur bei Bedarf (`On-Demand`)
- [_ebt_evaluation.py](../../../../../src/qb_cubie/core/_ebt_evaluation.py) — Zieldatei
- [test_ebt_post_fs_confinement_windows.py](../../../../../tests/tests_core/tests_ebt/test_ebt_post_fs_confinement_windows.py) — eingefrorene Verträge (nur lesend!)
