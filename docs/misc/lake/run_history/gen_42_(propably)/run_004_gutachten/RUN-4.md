# RUN-4: `ebt.py`-Modularisierung & Styleguide-Pragmatismus (`E7`, `M7`, `H-G2`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-4` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-4.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-3` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  1. `../../../../../../src/qb_cubie/core/ebt.py` (aktuell `769/777` LOC) **verhaltensneutral** in 2–3 kohärente interne Submodule spalten, sodass `ebt.py` unter `< 450` LOC liegt und alle bestehenden öffentlichen/internen Import- und Verhaltensverträge stabil bleiben.
  2. Das Funktionsgrößen-Limit in `../../../../../../tests/test_styleguide.py` pragmatisch kalibrieren (15–20 LOC gemäß `E7`) und das Dateigrößen-Limit sauber festziehen (`MODULE_LIMIT` konsistent mit `Style-Guide.md`).
  3. Den 500-vs.-777-Widerspruch in `../../../../../dev/Style-Guide.md` (und `DEV-GUIDE_TGD-Workflow.md` `PM8`-Referenz) in `LIVING_DOCS` auflösen.
- **Out-of-Scope:** Keine funktionalen Änderungen an `EBT` (`post.fs`-Confinement folgt in `RUN-5`, `EBT.run() -> RunTrace` folgt in `RUN-6`); kein allgemeines Refactoring anderer Module wie `pyvenv.py` oder `reporter.py`.
- **API-/Stopp-Regel:** Strikt verhaltensneutrales Refactoring (keine neuen öffentlichen API-Symbole außerhalb privater `_*.py`-Helfermodule); bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Laut [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`M7`, `E7`) steht `../../../../../../src/qb_cubie/core/ebt.py` bei `769/777` LOC (`8` Zeilen Restpuffer), was `RUN-5` und `RUN-6` unmittelbar blockieren würde. Gleichzeitig widerspricht `docs/dev/Style-Guide.md` (Zeile 32 vs. Zeile 76) sich selbst beim Dateigrößen-Limit, und `FUNCTION_LIMIT = 12` erzwingt künstliches Micro-Splitting.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `refactor(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-4.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-4.md` und `RUN-4_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `PM8`
- [src/qb_cubie/core/ebt.py](../../../../../../src/qb_cubie/core/ebt.py) — aufzuspaltendes Kernmodul (`769` LOC)
- [tests/test_styleguide.py](../../../../../../tests/test_styleguide.py) — aktive `FUNCTION_LIMIT`- / `MODULE_LIMIT`-Gates
- [docs/dev/Style-Guide.md](../../../../../dev/Style-Guide.md) — 500-vs.-777-Widerspruch & Funktionsgrößen-Regel

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [tests/tests_core/](../../../../../../tests/tests_core) — bestehende `EBT`-Tests (zur Verifikation von Kompatibilität interner Imports/Attribute)
