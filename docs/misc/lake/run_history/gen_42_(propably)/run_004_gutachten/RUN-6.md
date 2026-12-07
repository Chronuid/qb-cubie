# RUN-6: API-Symmetrie, Top-Level-Exports & Adapter-Glättung (`E5`, `M8`, `H-G2`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-6` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-6.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-5` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:** Gezielte API-, Export- und Adapter-Glättung gemäß `E5`:
  1. **`EBT.run() -> RunTrace`:** Rückgabetyp auf `RunTrace` (nicht `RunTrace | None`, symmetrisch zu `RBT.run() -> ReviewTrace`) schärfen und veränderliches Default-Objekt `reporter = PytestReporter()` in `EBT.__init__` durch einen Modul-Singleton-Default-Reporter ersetzen (analog `rbt.py`).
  2. **Top-Level-Exports (`../../../../../../src/qb_cubie/__init__.py`):** `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`, `DocEnsurance` ergänzen (samt Consumer-Export-Check in `../../../../../../tests` bzw. `scripts/check_wheel.py`).
  3. **Codecs (`../../../../../../src/qb_cubie/core/arenas/codecs.py`):** `MSGspecCodec._serialization_error`-Typo (2-Tupel-Exception-Argument + fehlende schließende Klammer) beheben; wirkungslosen `CloudpickleCodec(isolation=...)`-No-op sauber bereinigen (DeprecationWarning oder Entfernung — per `HYPOTHESIS` abwägen).
  4. **`Pylint`-Adapter (`../../../../../../src/qb_cubie/core/linters/pylint.py`):** An die `v0.1.5`-Standards von `MyPy`/`Ruff` angleichen (`STATE-GUARD`-Validierungen auf `executable`/`excludes`, `extra_args`).
  5. **`LIVING_DOCS`:** `Ruff`-Installationshinweis in `../../../../../../README.md` ergänzen sowie betroffene Core-/Linter-/Arena-Handbücher synchronisieren.
- **Out-of-Scope:** Keine Umstellung von `../../../../../../tests/test_lint.py` (`RUN-7`); kein `DocFrame`-Top-Level-Export (`DocFrame` bleibt intern/experimentell gemäß `E9`); keine neuen Runtime-Abhängigkeiten (`ruff` bleibt optional außerhalb des Core-Wheels).
- **API-/Stopp-Regel:** Die genannten Top-Level-Exports und Signaturschärfungen sind über `E5` explizit freigegeben; darüber hinaus keine ungeplanten öffentlichen API-Erweiterungen. Bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Nach `RUN-4` (`ebt.py`-Split) und `RUN-5` (`post.fs`-Confinement) ist der Kern bereit für die API-Symmetrie-Runde (`E5`, `M8`). Die sechs Einzelpunkte liegen klar umgrenzt in `ebt.py`, `__init__.py`, `codecs.py` und `pylint.py`.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `feat(...)`/`fix(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-6.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-6.md` und `RUN-6_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [src/qb_cubie/__init__.py](../../../../../../src/qb_cubie/__init__.py) — Top-Level-Exports
- [src/qb_cubie/core/ebt.py](../../../../../../src/qb_cubie/core/ebt.py) & [src/qb_cubie/core/rbt.py](../../../../../../src/qb_cubie/core/rbt.py) — `EBT.run()` vs. `RBT.run()` & Default-Reporter
- [src/qb_cubie/core/arenas/codecs.py](../../../../../../src/qb_cubie/core/arenas/codecs.py) — `MSGspecCodec` & `CloudpickleCodec` (`M8`)
- [src/qb_cubie/core/linters/pylint.py](../../../../../../src/qb_cubie/core/linters/pylint.py) — `Pylint`-Adapter

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [src/qb_cubie/core/linters/mypy.py](../../../../../../src/qb_cubie/core/linters/mypy.py) & [src/qb_cubie/core/linters/ruff.py](../../../../../../src/qb_cubie/core/linters/ruff.py) — Referenz-`STATE-GUARD`s & `extra_args`
- [scripts/check_wheel.py](../../../../../../scripts/check_wheel.py) & [README.md](../../../../../../README.md) — Consumer-Exports & `Ruff`-Hinweis
