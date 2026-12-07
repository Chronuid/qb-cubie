# RUN-5: Isolations-Hygiene-Kanten & `BUG-010` (`E6`, `M5`, `M6`, `M9`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-5` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-5.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-4` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:** Minimal-invasive Härtung dreier verifizierter Hygiene-/Parsing-Kanten:
  1. **`M5` (`post.fs`-Confinement):** Pfad-Confinement (`ValueError` mit `STATE-GUARD`) für `post.fs`-Keys in der `EBT`-Dateisystem-Auswertung (`../escape.txt`, Traversals & absolute Pfade ablehnen, symmetrisch zur `pre.fs`-Hydrierung).
  2. **`M6` (`_remove_readonly` Symlink-Sicherheit):** In `tempfs.py` und `pyvenv.py` Symlinks beim Entschärfen von Read-only-Berechtigungen nicht über `os.chmod` auf das Host-Ziel verfolgen (POSIX-Vertragstest ohne Host-`chmod`-Mutation).
  3. **`M9` (`BUG-010` Klammer-Parsing):** Balanciertes Klammer-Parsing für Markdown-Link-Ziele in `doc_frame_rules.py` (z. B. `./report(1).md`), sodass `DocFrameBrokenRoute` Dateinamen mit Klammern korrekt erkennt.
- **Out-of-Scope:** Kein `DocFrame`/`DocSync`-Ausbau und kein `BUG-004`-Umbau (`E9`); keine `EBT.run()`-Signaturänderung (`RUN-6`); keine Änderung am Threat-Model von `TempFS`/`PyVenv`.
- **API-/Stopp-Regel:** Keine ungeplanten öffentlichen API-Erweiterungen; bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Nach der `ebt.py`-Modularisierung in `RUN-4` besteht wieder komfortabler Spielraum unter `MODULE_LIMIT`. Alle drei Befunde (`M5`, `M6`, `M9` / `BUG-010`) sind in [GUTACHTEN.md](../../../../../../GUTACHTEN.md) zeilengenau verifiziert.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `fix(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-5.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-5.md` und `RUN-5_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [src/qb_cubie/core/ebt.py](../../../../../../src/qb_cubie/core/ebt.py) *(samt in `RUN-4` entstandenen Submodulen)* — `post.fs`-Auswertung (`M5`)
- [src/qb_cubie/core/arenas/tempfs.py](../../../../../../src/qb_cubie/core/arenas/tempfs.py) & [src/qb_cubie/core/arenas/pyvenv.py](../../../../../../src/qb_cubie/core/arenas/pyvenv.py) — `_remove_readonly` (`M6`)
- [src/qb_cubie/core/services/doc_frame/doc_frame_rules.py](../../../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py) — `DocFrameBrokenRoute` (`M9` / `BUG-010`)
- [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md) — Detail-Eintrag zu `BUG-010`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [src/qb_cubie/core/arenas/hydration.py](../../../../../../src/qb_cubie/core/arenas/hydration.py) — bestehende Pfad-Confinement-Helfer als Referenz
