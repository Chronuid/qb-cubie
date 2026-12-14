# RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`ANALYSIS`)

- **Knoten-Handbuch:** [NODE_ANALYSIS.md](../../../tgd/NODE_ANALYSIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-1` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-1_ANALYSIS.md`)*
- **Ausgangs-Commit (`HEAD`):** `e9ffc25b` *("Tried to create an inspect-ci script...")*
- **Ziel-Artefakt(e):** `docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md` (`CUBIE_DOC_FRAME_2`)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Evidenzbasierte Tiefenanalyse von Defekt A (`test_mypy_escapes_default_dot_excludes_for_pyvenv_files` scheitert auf `windows-2022` Python `3.13`/`3.14` mit `ntpath.relpath` `ValueError: path is on mount 'C:', start on mount 'D:'` in `mypy.modulefinder.matches_exclude`) und Erstellung des `CUBIE_DOC_FRAME_2`-Analyseberichts `docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md`.
2. Vollständige Beantwortung der drei Leitfragen aus `RUN-004.md` §2.3 für `RUN-004-1` inkl. rein lesender Risiko-Prüfung der Geschwister-Adapter (`Ruff`, `Pylint`) gemäß `E3`.

## 2. Kontext-Delta
- In CI Run `48002644099` (Jobs `147261313671`, `147261313704`, `windows-2022` Python `3.13`/`3.14`) schlägt `tests/tests_core/tests_linters/test_mypy_options.py::test_mypy_escapes_default_dot_excludes_for_pyvenv_files` (`:545`) in `src/qb_cubie/core/linters/mypy.py:145` fehl:
  - `RuntimeError: Linter 'Mypy' failed with exit code 2: Invalid process status.`
  - MyPy-Traceback: `mypy\find_sources.py:121` → `mypy\modulefinder.py:682` (`matches_exclude`) → `ntpath.relpath` → `ValueError: path is on mount 'C:', start on mount 'D:'`.
  - Ausgeführtes Kommando im CI-Log: `D:\...\mypy.EXE ... --exclude (?i)\.git --exclude (?i)\.venv --exclude (?i)__pycache__ --cache-dir=C:\...\mypy-cache C:\...\pkg`.
- Drei verpflichtende Leitfragen:
  1. Welches `cwd` soll `MyPy._execute_subprocess` für `Path`-Ziele verwenden (Verzeichnis vs. Datei, immer vs. nur bei Laufwerkswechsel), und welche Seiteneffekte entstehen dabei auf relative `config_file`-Pfade, `extra_args` (z. B. relative `--cache-dir`), `pyproject.toml`-Auto-Discovery von MyPy sowie relative vs. absolute `LinterDiagnostic.file_path`-Ausgaben?
  2. Besteht ein analoges Cross-Drive-Risiko bei `--exclude`/`--ignore-paths` in `Ruff` oder `Pylint` (nur lesend prüfen; gemäß `E3` separat bewerten statt Scope blind aufzublähen)?
  3. Wie lässt sich der Cross-Drive-Vertrag deterministisch auf Linux testen (z. B. Prüfung von `cwd`/Argumenten im Subprozess-Mock + reale `mypy`-Ausführung auf isoliertem `tmp_path` inkl. bestehender `test_mypy*.py`-Suite)?

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7` aus `RUN-004.md`)
- **Schreibgrenze:** Allowlist ausschließlich `docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md`; Denylist `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0`.
- **Berichts-Hygiene:** `CUBIE_DOC_FRAME_2`-Format gemäß `DEV-GUIDE_Agent-Reports.md`. Kein ASCII-`->` in gequoteten `qb:frame`-Attributen (`BUG-013`, stattdessen `→`). Abnahme-Gates auf `ANALYSIS_1.md`:
  - `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md` (2×, 2. Lauf `Updated 0 file(s)`)
  - `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md --format text`
  - `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/ANALYSIS_1.md --format text`
- **Git-Disziplin:** Kein `git commit`, kein `git add`, kein `git push` (Klasse-2-Artefakt).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_ANALYSIS.md](../../../tgd/NODE_ANALYSIS.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_Agent-Reports.md](../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Berichtsformat
- [mypy.py](../../../../../src/qb_cubie/core/linters/mypy.py) — Ziel-Adapter
- [test_mypy_options.py](../../../../../tests/tests_core/tests_linters/test_mypy_options.py) — betroffene Test-Suite

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- `src/qb_cubie/core/linters/` (`ruff.py`, `pylint.py`, `_base.py` etc.) — rein lesender Risiko-Check gemäß `E3`
- [RUN-004.md](../RUN-004.md) — Master-Kontext
