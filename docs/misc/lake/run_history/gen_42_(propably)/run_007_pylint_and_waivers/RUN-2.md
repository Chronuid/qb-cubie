# RUN-2: Zentrale Lint-Waivers & striktes Inline-Suppression-Verbot in `../../../../../../src` & `tests/`

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_007_pylint_and_waivers/RUN-2` *(Ablage: `docs/misc/runs/run_007_pylint_and_waivers/RUN-2.md`)*
- **Ausgangs-Commit (`HEAD`):** `f4c2caf1` *(Abschluss-Commit von `RUN-1`)*
- **Herkunft:** Orchestrator (zerlegt aus [`RUN-007.md`](../RUN-007.md))

## 1. Ziel & Scope-Schranke

- **In-Scope (verbindliche Leitplanken `V1`–`V3`):**
  1. **`V1` — First-Class-Baustein für zentrale, symbol-/funktions-bezogene Lint-Waivers in `qb_cubie`:** Deklarative Waiver-Spezifikation (z. B. `LintWaiver(path, rule_id, symbol=..., reason=...)` + deterministische Stale-Waiver-Prüfung analog `--warn-unused-ignores`, sodass ungenutzte/veraltete Waivers sofort fehlschlagen) als wiederverwendbarer `qb_cubie`-Baustein an `AstLinter` / `qb_cubie.core.linter` mit Abwärtskompatibilitäts-Nachweis.
  2. **`V2` — Dogfooding mit gezielt aktivierten semantischen Ruff-Regeln in `../../../../../../tests/test_lint.py`:** Aktivierung von `E4,E7,E9,F` plus **`BLE001`**, **`S102`** und **`B010`** im zentralen Ruff-Gate von `../../../../../../tests/test_lint.py` samt Kalibrierungstests (gültiger Waiver schluckt exakt Ziel-Symbol + Regel, Nachbarfunktion bleibt rot, ungenutzter Waiver fällt auf).
  3. **`V3` — Striktes Inline-Suppression-Totalverbot in `../../../../../../src` & `tests/`:** Verschärfung von `NoInlineSuppressionRule()` (`DEFAULT_SUPPRESSION_PATTERNS`) auf **`../../../../../../src/qb_cubie`** und die **gesamte Testsuite `../../../../../../tests`** (inkl. `tests/tests_core/**`, exkl. `.arenas`). Phasensaubere Bereinigung/Migration:
     - **`PHASE_RED` (`../../../../../../tests`):** Bereinigung/Migration aller **19 Inline-Suppressions in `../../../../../../tests`** (exkl. `.arenas`) sowie Implementierung der verschärften Gates und neuen Waiver-Vertragstests.
     - **`PHASE_GREEN` (`../../../../../../src`):** Implementierung des First-Class-Waiver-Systems in `../../../../../../src/qb_cubie` und Bereinigung/Migration aller **19 Inline-Suppressions in `src/qb_cubie/`** (inkl. typ-sauberer Sentinel-Lösung in `service_core/rules.py:250`, zentraler MyPy-Overrides für `cloudpickle`/`loky` und Überführung begründeter Regel-Ausnahmen in zentrale Waivers).
  4. **`LIVING_DOCS`:** Synchronisation von [`GUIDE_Linter.md`](../../../../../core/GUIDE_Linter.md) und [`DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) inkl. kurzem Ablauf-Hinweis zur Waiver-Anfrage über `GREEN_AUDIT`.
- **Out-of-Scope:**
  - Keine pauschale Einführung neuer stilistischer Ruff-Regelsets (`I001`, `RUF022`, `PLC0414`) über das gesamte Repository.
  - Kein Ausbau von `DocFrame` und keine Änderung an `BUG-004`.
  - Kein `git push`, kein Tagging, kein Release.
- **API-/Stopp-Regel:** Die neue öffentliche Waiver-API in `qb_cubie` muss vor `PHASE_RED` in `HYPOTHESIS_RUN-2.md` explizit als `E1..En`-Entscheidung mit Abwärtskompatibilitäts-Nachweis begründet werden (bei Abweichung von `V1` kurz stoppen). Unbehebbare Prüf-Widersprüche in `PHASE_GREEN` strikt über `NODE_GREEN_AUDIT.md` eskalieren (`E5a`-Hygiene beachten).

## 2. Kontext-Delta

- **Bestandsaufnahme `../../../../../../tests/test_lint.py` (`[FAKT]` aus `RUN-007.md`):**
  - `test_top_level_tests_have_no_inline_suppressions()` prüft bisher nur `tests/test_*.py` strikt (`DEFAULT_SUPPRESSION_PATTERNS`).
  - `test_src_has_no_blanket_or_disallowed_suppressions()` prüft `../../../../../../src/qb_cubie` bisher nur gegen `SRC_FORBIDDEN_SUPPRESSIONS` (code-spezifische `# noqa: ...` / `# type: ignore[...]` erlaubt).
  - `tests/tests_core/**` wird bisher nicht durch `NoInlineSuppressionRule` geprüft.
- **19 Inline-Suppressions in `../../../../../../src/qb_cubie` (8 Module):**
  - `10×` `# noqa: BLE001` (`_execution.py:26`, `reporter.py:397`, `arenas/_tempfs_runner.py:33,40`, `multiprocessors.py:33,37,49,424,465`, `services/doc_ensurance/doc_ensurance.py:103`)
  - `1×` `# noqa: S102` (`doc_ensurance.py:102`) und `1×` `# noqa: B010` (`doc_ensurance.py:262`)
  - `1×` `# noqa: F403` (`services/docframe.py:3`, `from .doc_frame import *`)
  - `5×` `# type: ignore[import-untyped]` (`codecs.py:155`, `tempfs.py:12`, `_tempfs_runner.py:23`, `multiprocessors.py:10,15` für `cloudpickle` & `loky`)
  - `1×` `# type: ignore[return-value]` (`service_core/rules.py:250`)
- **19 Inline-Suppressions in `../../../../../../tests` exkl. `tests/.arenas/` (5 Dateien):**
  - `2×` `# noqa: BLE001` (`tests_arenas/resource_cases/runner.py:105`, `tests_services/tests_doc_ensurance/test_doc_rule_edge_cases.py:305`)
  - `1×` `# noqa: B009` (`tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py:215`)
  - `1×` `# type: ignore[import-untyped]` (`tests_arenas/test_ebt_hydration_boundaries.py:16`)
  - `14×` `# type: ignore[arg-type]` und `1×` `# type: ignore[list-item]` (`test_bug_008_foot_and_ruleset.py` [13×], `test_docframe_rules_and_guards.py` [2×])

## 3. Orchestrierungs- & Git-Regeln

- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene schreibende Knoten endet mit genau einem lokalen, schreibgrenzen-reinen Commit (`test:` nur `../../../../../../tests`, `feat:` nur `src/`, `docs:` nur `docs/`/`*.md`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `HYPOTHESIS_RUN-2.md` innerhalb von `V1`–`V3`.
- **Abschluss-Hygiene:** Alle Dateien in `` bleiben unversioniert. `HYPOTHESIS_RUN-2.md` und `RUN-2_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln prüfen (`docframe update` [2×], `docframe check`, `docensurance check`).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `PM1`–`PM8`
- [test_lint.py](../../../../../../tests/test_lint.py) — bestehende Lint- und Suppression-Gates
- [suppression.py](../../../../../../src/qb_cubie/core/linters/rules/suppression.py) — `NoInlineSuppressionRule`
- [linter.py](../../../../../../src/qb_cubie/core/linter.py) — `AstLinter` & `LinterDiagnostic`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md) — Linter-Handbuch (`LIVING_DOCS`)
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [_execution.py](../../../../../../src/qb_cubie/core/_execution.py) & [rules.py](../../../../../../src/qb_cubie/core/service_core/rules.py) — Beispiele bestehender `../../../../../../src`-Suppressions
