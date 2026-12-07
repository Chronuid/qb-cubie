# RUN-1: `Pylint`-Pfadauflösung unter `PYTHONPATH` (IDE-vs.-CLI-Parität)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_007_pylint_and_waivers/RUN-1` *(Ablage: `docs/misc/runs/run_007_pylint_and_waivers/RUN-1.md`)*
- **Ausgangs-Commit (`HEAD`):** `d1ab4ac7`
- **Herkunft:** Orchestrator (zerlegt aus [`RUN-007.md`](../RUN-007.md))

## 1. Ziel & Scope-Schranke

- **In-Scope:**
  - Behebung des reproduzierten `F0010`-Fehlers (`Unable to load file __init__.py`) bei `Pylint.check(Path("."))` bzw. relativen Dot-Pfaden (`Path("..")`), wenn `PYTHONPATH` ein Verzeichnis mit eigener `__init__.py` enthält (z. B. PyCharm-Test-Runner `helpers/pycharm` oder `../../../../../../tests`).
  - Wahrung sämtlicher bestehender Verträge: `--ignore-paths`, Symlinks, nicht-existente Pfade, Einzelzeichen-Präfixe und erwartete Ausgabe-Pfade / Diagnostiken (inkl. `docs/core/GUIDE_Linter.md:75` und `test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes`).
  - Neue deterministische Regressionstests mit vergiftetem `PYTHONPATH` (Verzeichnis mit `__init__.py`) in `PHASE_RED` sowie Verifikation des `GUIDE_Linter.md`-Checks unter demselben `PYTHONPATH`.
- **Out-of-Scope:**
  - Keine Änderungen an `NoInlineSuppressionRule`, `../../../../../../tests/test_lint.py` oder dem Waiver-System (gehört zu `RUN-2`).
  - Keine Änderungen an `DocFrame` oder `BUG-004`.
  - Kein `git push`, kein Tagging, kein Release.
- **API-/Stopp-Regel:** Bei ungeplanten öffentlichen API-Erweiterungen oder Klasse-3-Altlasten vorab stoppen. Unbehebbare Prüf-Widersprüche in `PHASE_GREEN` strikt über `NODE_GREEN_AUDIT.md` eskalieren.

## 2. Kontext-Delta

- **Reproduzierter Root Cause (`[FAKT]` aus `RUN-007.md`):** `Pylint._execute_subprocess()` in [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py) übergibt `str(target)` unverändert an `pylint`. Bei relativen Dot-Pfaden (`Path(".")` oder `Path("..")`) löst Pylint/Astroid das Argument gegen `sys.path` auf, findet ein `__init__.py` auf `PYTHONPATH`, versucht `./__init__.py` (bzw. `../__init__.py`) im Arbeitsverzeichnis zu lesen und bricht mit einem einzigen fatalen Befund `F0010` (`parse-error`, `path: "__init__.py"`) ab.
- **Betroffene Fehler unter vergiftetem `PYTHONPATH`:**
  1. `../../../../../core/GUIDE_Linter.md` (`Output mismatch: expected "0 ['W0611']", got "1 ['F0010']"`).
  2. `tests/tests_core/tests_linters/test_pylint_options.py::test_pylint_excludes_relative_dot_dirs_and_checks_single_char_prefixes` (`assert {'__init__.py'} == {'pyvenv.py', 'xgit.py', 'xvenv.py'}`).
- **Gegenprobe:** `Ruff` und `MyPy` sind nicht betroffen; mit absolutem Pfad (`target.resolve()`) liefert `Pylint` erwartungsgemäß `{'pyvenv.py', 'xgit.py', 'xvenv.py'}` und respektiert `--ignore-paths`.

## 3. Orchestrierungs- & Git-Regeln

- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene schreibende Knoten endet mit genau einem lokalen, schreibgrenzen-reinen Commit (`test:` nur `../../../../../../tests`, `fix:` nur `src/`, `docs:` nur `docs/`/`*.md`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `HYPOTHESIS_RUN-1.md`.
- **Abschluss-Hygiene:** Alle Dateien in `` bleiben unversioniert. `HYPOTHESIS_RUN-1.md` und `RUN-1_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln prüfen (`docframe update` [2×], `docframe check`, `docensurance check`).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `PM1`–`PM8`
- [pylint.py](../../../../../../src/qb_cubie/core/linters/pylint.py) — Ziel-Adapter
- [test_pylint_options.py](../../../../../../tests/tests_core/tests_linters/test_pylint_options.py) — bestehende Pylint-Vertragstests

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md) — Linter-Handbuch (Reproduktion Zeile ~75 & ggf. `LIVING_DOCS`)
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard für `HYPOTHESIS_RUN-1.md` & `RUN-1_SUMMARY.md`
