# RUN-7: Eigen-Dogfooding (`../../../../../../tests/test_lint.py` auf `AstLinter` + `--warn-unused-ignores`) (`E8`, `M4`, `H-G2`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-7` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-7.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-6` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  1. `../../../../../../tests/test_lint.py` von rohem `subprocess.run` auf `qb_cubie.AstLinter` (`Ruff`, `MyPy(..., extra_args=["--warn-unused-ignores"])`, `Pylint`) umstellen.
  2. Die verifizierten toten `# type: ignore`-Kommentare bereinigen (insb. `../../../../../../src/qb_cubie/core/arenas/codecs.py`, `tests/test_doc_frame.py`, `tests/test_doc_ensurance.py` — Ist-Stand nach `RUN-6` in `HYPOTHESIS` vermessen).
  3. Gestufte Ausweitung auf `../../../../../../tests` (beginnend mit `tests/test_*.py` + pragmatische `SourceLinter`-/`NoInlineSuppressionRule`-Prüfung) ohne >+60 s Laufzeit-Regression im Fast-Profil.
  4. In `LIVING_DOCS` die Knoten-Kommando-Matrix in `DEV-GUIDE_TGD-Workflow.md` auf das reale Lint-Gate angleichen.
- **Out-of-Scope:** Kein erzwungenes Nach-Typisieren aller 33.000 LOC Legacy-Tests in einem Schritt (bewusst gestuftes Rollout gemäß `E8`/`H-G2`); keine neuen Linter-Features im Core (es sei denn, `HYPOTHESIS` deckt einen konkreten kleinen Adapter-Bug auf — dann explizit begründen).
- **API-/Stopp-Regel:** Keine ungeplanten öffentlichen API-Erweiterungen; bei Klasse-3-Altlasten vorab stoppen. `HYPOTHESIS` plant den `PHASE_RED`/`PHASE_GREEN`-Schnitt so, dass `../../../../../../src`-Bereinigungen sauber in `PHASE_GREEN` und `tests/`-Gate-Schärfungen sauber in `PHASE_RED` liegen (0 `PM1`-Verstöße).

## 2. Kontext-Delta
- Laut [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`M4`, `E8`, `H-G2`) umging `../../../../../../tests/test_lint.py` bislang `qb_cubie.AstLinter`, prüfte `tests/` nicht und übersah 5 tote `# type: ignore`-Kommentare. Nach `RUN-6` sind `Pylint`, `MyPy` und `Ruff` auf einheitlichem Guard-/`extra_args`-Niveau.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `fix(...)`/`refactor(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-7.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-7.md` und `RUN-7_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [tests/test_lint.py](../../../../../../tests/test_lint.py) — aktuelles internes Lint-Gate
- [src/qb_cubie/core/arenas/codecs.py](../../../../../../src/qb_cubie/core/arenas/codecs.py) — vermutete tote `# type: ignore`-Zeilen
- [tests/test_doc_frame.py](../../../../../../tests/test_doc_frame.py) & [tests/test_doc_ensurance.py](../../../../../../tests/test_doc_ensurance.py) — tote `# type: ignore`-Zeilen in Top-Level-Tests

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [tests/conftest.py](../../../../../../tests/conftest.py) — bestehende Scan-Scope-Fixtures (`../../../../../../src`)
