# RUN-004-1: `MyPy` Cross-Drive-Fix (`PHASE_GREEN`)

- **Knoten-Handbuch:** [NODE_PHASE_GREEN.md](../../../tgd/NODE_PHASE_GREEN.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-1` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-1_PHASE_GREEN.md`)*
- **Ausgangs-Commit (`HEAD`):** `cd15e7a1` *("test(mypy): add cross-drive cwd contract tests (RUN-004-1)")*
- **Ziel-Artefakt(e):** `src/qb_cubie/core/linters/mypy.py`
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Minimal-invasive Umsetzung von Modell B (`H1`–`H7` aus `HYPOTHESIS_1.md`) in `src/qb_cubie/core/linters/mypy.py` unter striktem Test-Freeze (`tests/**/*.py = 0`, `docs/**/*.md = 0`), sodass alle neuen Cross-Drive-Vertragstests (`test_mypy_cross_drive.py`) sowie die gesamte Test-, Lint- und Styleguide-Suite grün laufen.
2. Nachweis aller `PHASE_GREEN`-Abnahme-Gates inkl. beobachtendem Doku-Check (`PM3`, ohne `docs/` anzufassen) und Abschluss über genau einen lokalen Commit (`fix(mypy): set target working directory on cross-drive paths (RUN-004-1)`).

## 2. Kontext-Delta
- `PHASE_RED` (`cd15e7a1`) hat `tests/tests_core/tests_linters/test_mypy_cross_drive.py` eingefroren (`5 failed, 6 passed` gegen aktuellen `src/`-Stand; alle 5 Cross-Drive-Verträge `M1`, `M2`, `M7`, `M8`, `M10` sind deterministisch rot).
- Umzusetzen gemäß `HYPOTHESIS_1.md` (Modell B):
  - `_is_cross_drive(target)`: `os.path.splitdrive(os.fspath(target))` vor `abspath` (leerer Drive = Same-Drive) case-insensitiv gegen `os.path.splitdrive(os.getcwd())`.
  - `_resolve_subprocess_cwd(target)`: bei Cross-Drive `target` (Dir), `target.parent` (File/existierendes Parent) oder `None` (nicht existent oder `str`).
  - Nur bei `cwd is not None`: `self._config_file` per `os.path.abspath` absolutieren, `--show-absolute-path` anhängen und `cwd=cwd` an `subprocess.run` übergeben.
  - Bei `cwd is None`: `cwd`-Kwarg weglassen (100 % kompatibel mit strikten `subprocess.run`-Mocks).
- Stil-Grenzen (`Style-Guide.md`): `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, einzeilige englische Docstrings, `0` Inline-Suppressions.

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`, `H1`–`H7`)
- **Schreibgrenze:** Allowlist ausschließlich `src/qb_cubie/core/linters/mypy.py` (sowie im unbehebbaren Eskalationsfall exklusiv `tests/GREEN_AUDIT.md`); Denylist `tests/**/*.py = 0`, `docs/**/*.md = 0` (`PM1`, `PM3`).
- **Pflicht-Gates vor Commit:**
  1. Funktionale Tests & Meta-Gates:
     `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`
  2. Internes Lint- & Styleguide-Gate:
     `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py`
  3. **Beobachtender Doku-Check** (`PM3`, `docs/` NICHT bearbeiten!):
     `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`
  4. Schreibgrenze: `git diff --name-only` (`tests/**/*.py = 0`, `docs/ = 0`).
- **Git-Disziplin:** Genau 1 lokaler Commit (`fix(mypy): set target working directory on cross-drive paths (RUN-004-1)`). **NIEMALS** `git add -A` oder `git add .` — ausschließlich `git add src/qb_cubie/core/linters/mypy.py`! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_PHASE_GREEN.md](../../../tgd/NODE_PHASE_GREEN.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `PHASE_GREEN`-Gates, `PM1`, `PM3`, `PM8`
- [HYPOTHESIS_1.md](./HYPOTHESIS_1.md) — Modell B, `H1`–`H7`
- [Style-Guide.md](../../../dev/Style-Guide.md) — `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, Docstrings

### Nur bei Bedarf (`On-Demand`)
- [mypy.py](../../../../../src/qb_cubie/core/linters/mypy.py) — Zieldatei
- [test_mypy_cross_drive.py](../../../../../tests/tests_core/tests_linters/test_mypy_cross_drive.py) — eingefrorene Verträge (nur lesend!)
