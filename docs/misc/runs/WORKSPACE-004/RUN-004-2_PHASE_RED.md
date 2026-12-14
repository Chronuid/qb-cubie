# RUN-004-2: `EBT` `post.fs`-Confinement Windows-Vertragstests (`PHASE_RED`)

- **Knoten-Handbuch:** [NODE_PHASE_RED.md](../../../tgd/NODE_PHASE_RED.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-2` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-2_PHASE_RED.md`)*
- **Ausgangs-Commit (`HEAD`):** `9aa66ef9` *("docs: sync linter documentation for RUN-004-1")*
- **Ziel-Artefakt(e):** `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Umsetzung der `PHASE_RED`-Testverträge aus `HYPOTHESIS_2.md` (Modell B, `H1`–`H7`) in `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py` (bei Bedarf `<= 500`-Zeilen-Budget beachten) unter strikter Schreibgrenze (`src/ = 0`, `docs/ = 0`) und 100%-Erhaltung aller Sicherheits-Invarianten `M-H1`..`M-H5`.
2. Nachweis, dass bestehende Confinement-Tests grün bleiben, die neuen `PureWindowsPath` `\\?\`/`\\?\UNC\`-Vertragstests deterministisch rot scheitern, alle statischen Hygiene-Gates (`ruff`, `mypy --warn-unused-ignores`, `tests/test_lint.py` mit `0` Inline-Suppressions) bestehen, und Einfrieren via genau einem lokalen Commit (`test(ebt): add Windows post.fs confinement contract tests (RUN-004-2)`).

## 2. Kontext-Delta
- `HYPOTHESIS_2.md` wählt **Modell B** (`H1`–`H7`, freigegeben über `EMPFEHLUNGEN: ALLE`):
  1. Plattformnativer Fixture-Fix in `_write_confined_workspace()` (`test_ebt_post_fs_confinement.py:50`): `Path("sub/back.txt").symlink_to(Path("..") / "target.txt")`.
  2. `M-H5`-Erweiterung um einen realen absoluten internen Symlink (`abs_alias.txt` → `Path("target.txt").resolve()`).
  3. Deterministische Linux-`PureWindowsPath`-Vertragstests für `_follow_confined_link` und `_resolve_confined_junction` (`\\?\C:\ws\target.txt`, `\\?\UNC\server\share\ws\target.txt`, `\\?\unc\...`, symmetrischer `\\?\`-Root, interne `\\?\`-Junction — deterministisch RED gegen Ist-Code) + `M-H4`-Negativkontrollen (`\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\UNC\server\share\outside\secret.txt`, `\\?\Volume{1234}\secret.txt`, `\\?\relative\escape.txt`, `\\?\C:relative.txt`, `\\?\C:\ws\..\outside\secret.txt`, Escape-Junction `\\?\C:\outside`).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`, `H1`–`H7`)
- **Schreibgrenze:** Allowlist ausschließlich `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py` (oder falls Zeilenbudget sonst überschritten, ergänzende Datei in `tests/tests_core/tests_ebt/`); Denylist `src/ = 0`, `docs/ = 0`.
- **Pflicht-Gates vor Commit:**
  1. Bestand grün & neue `\\?\`-Verträge deterministisch rot:
     `.venv/bin/python -m pytest -q tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`
  2. Statische Test-Hygiene (`F3`, `0` Inline-Suppressions):
     - `.venv/bin/ruff check tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`
     - `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`
     - `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py`
  3. Schreibgrenze: `git diff --name-only` (`src/ = 0`, `docs/ = 0`).
- **Git-Disziplin:** Genau 1 lokaler Commit (`test(ebt): add Windows post.fs confinement contract tests (RUN-004-2)`). **NIEMALS** `git add -A` oder `git add .` — ausschließlich explizite Test-Dateipfade stagen! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_PHASE_RED.md](../../../tgd/NODE_PHASE_RED.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `PHASE_RED`-Gates & `F3`
- [HYPOTHESIS_2.md](./HYPOTHESIS_2.md) — Modell B, `H1`–`H7`, `M-H1`..`M-H5`

### Nur bei Bedarf (`On-Demand`)
- [test_ebt_post_fs_confinement.py](../../../../../tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py) — Zieldatei
- [_ebt_evaluation.py](../../../../../src/qb_cubie/core/_ebt_evaluation.py) — aktuelle Signaturen (`0` Edits!)
