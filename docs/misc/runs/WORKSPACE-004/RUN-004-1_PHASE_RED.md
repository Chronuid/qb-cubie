# RUN-004-1: `MyPy` Cross-Drive-Vertragstests (`PHASE_RED`)

- **Knoten-Handbuch:** [NODE_PHASE_RED.md](../../../tgd/NODE_PHASE_RED.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-1` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-1_PHASE_RED.md`)*
- **Ausgangs-Commit (`HEAD`):** `e9ffc25b` *("Tried to create an inspect-ci script...")*
- **Ziel-Artefakt(e):** `tests/tests_core/tests_linters/test_mypy_cross_drive.py`
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Implementierung der deterministischen Cross-Drive-Vertragstests (Mutanten `M1`–`M11`, `H1`–`H7` aus `HYPOTHESIS_1.md`) in `tests/tests_core/tests_linters/test_mypy_cross_drive.py` unter strikter Schreibgrenze (`src/ = 0`, `docs/ = 0`).
2. Nachweis, dass bestehende Linter-Tests grün bleiben, neue Verträge deterministisch rot scheitern, alle statischen Hygiene-Gates (`ruff`, `mypy --warn-unused-ignores`, `tests/test_lint.py` mit `0` Inline-Suppressions) bestehen, und Einfrieren via genau einem lokalen Commit (`test(mypy): add cross-drive cwd contract tests (RUN-004-1)`).

## 2. Kontext-Delta
- `HYPOTHESIS_1.md` wählt **Modell B** (`H1`–`H7`, freigegeben über `EMPFEHLUNGEN: ALLE`):
  - Cross-Drive-only `cwd`-Switch (`splitdrive(os.fspath(target))` case-insensitive gegen `splitdrive(os.getcwd())`, Dir → `target`, File/existierendes Parent → `target.parent`, non-existent/`str` → `None`).
  - Bei `cwd is not None`: `os.path.abspath(self._config_file)` + `--show-absolute-path` + `cwd=cwd` an `subprocess.run`.
  - Bei `cwd is None`: `cwd`-Kwarg weglassen (100 % Kompatibilität mit bestehenden `subprocess.run`-Mocks).
  - Neue dedizierte Testdatei `tests/tests_core/tests_linters/test_mypy_cross_drive.py` (mit `@pytest.mark.linter` falls Projekt-Marker-Topologie das erfordert — bitte Marker-Konventionen aus `test_mypy_options.py` prüfen!).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`, `H1`–`H7`)
- **Schreibgrenze:** Allowlist ausschließlich `tests/tests_core/tests_linters/test_mypy_cross_drive.py` (und weitere `tests/**/*.py` nur falls zwingend nötig); Denylist `src/ = 0`, `docs/ = 0`.
- **Pflicht-Gates vor Commit:**
  1. Bestand grün: `.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_mypy_options.py tests/tests_core/tests_linters/test_mypy_analysis_integrity.py`
  2. Neue Verträge deterministisch rot: `.venv/bin/python -m pytest -q tests/tests_core/tests_linters/test_mypy_cross_drive.py`
  3. Statische Test-Hygiene (`F3`, `0` Inline-Suppressions):
     - `.venv/bin/ruff check tests/tests_core/tests_linters/test_mypy_cross_drive.py`
     - `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores tests/tests_core/tests_linters/test_mypy_cross_drive.py`
     - `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py`
  4. Schreibgrenze: `git diff --name-only` (`src/ = 0`, `docs/ = 0`).
- **Git-Disziplin:** Genau 1 lokaler Commit (`test(mypy): add cross-drive cwd contract tests (RUN-004-1)`). **NIEMALS** `git add -A` oder `git add .` — ausschließlich expliziten Pfad `git add tests/tests_core/tests_linters/test_mypy_cross_drive.py` stagen! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` anfassen oder stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_PHASE_RED.md](../../../tgd/NODE_PHASE_RED.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `PHASE_RED`-Gates & `F3`
- [HYPOTHESIS_1.md](./HYPOTHESIS_1.md) — Modell B, `H1`–`H7`, `M1`–`M11`

### Nur bei Bedarf (`On-Demand`)
- [test_mypy_options.py](../../../../../tests/tests_core/tests_linters/test_mypy_options.py) — Marker- & Fixture-Konventionen
- [mypy.py](../../../../../src/qb_cubie/core/linters/mypy.py) — aktuelle Signatur (`0` Edits!)
