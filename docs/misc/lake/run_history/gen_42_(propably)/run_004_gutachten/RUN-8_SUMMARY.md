<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-8 Summary: Einsteiger-Doku, Fokus-Schutz & Verifiability-Hygiene (`E9`, `E10`, `M10`, `H-D1`, `H-D3`, `H-G3`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~10:44 (CET)
- **Synthesebasis:** `RUN-8.md`, `GUTACHTEN.md` (`E9`, `E10`, `M10`, `H-D1`, `H-D3`, `H-G3`), Commit `0e0e6bc2` (`NODE_LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `0e0e6bc2`)
- **Git-Log:** `0e0e6bc2` ("docs(onboarding): add 5-minute quickstart, M10/TempFS/PHASE_RED patterns, DocFrame freeze and changelog sync (E9, E10)")

---

```text
Zyklus:        run_004_gutachten/RUN-8 (Schicht 3, P2 — direkter NODE_LIVING_DOCS; E9 / E10 / M10 / H-D1 / H-D3 / H-G3)
Baseline/Ende: 62a961ee -> 0e0e6bc2 (1 atomarer docs-Commit; src/ = 0, tests/ = 0; kein git push)
Ergebnis:      Vollständig abgeschlossen (alle 5 Zielpunkte umgesetzt; 8 Dateien geprüft; 2/2 Doku-Gates grün)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-8` schließt die Serie `run_004_gutachten` als reiner **`NODE_LIVING_DOCS`**-Zyklus (`src/ = 0`, `tests/ = 0`, `scripts/ = 0`) ab und konsolidiert alle fünf offenen Produkt-, Fokus- und Verifiability-Doku-Punkte (`E9`, `E10`, `M10`, `H-D1`, `H-D3`, `H-G3`):
1. **5-Minuten-Einstieg & nüchterne Positionierung (`../../../../../../README.md`, `E10`/`H-G3`):** Neuer Einstieg ohne TGD- oder `DocFrame`-Pflicht mit zwei kompakten, `DocEnsurance`-verifizierten Beispielen (`EBT` + `TempFS` + `WorldState` sowie stdlib-only `AstLinter` + `SourceLinter` + `NoInlineSuppressionRule`) und sachlicher Positionierung als Vertrags-, Isolations-, Meta-Gate- und Living-Docs-Toolkit inkl. Abgrenzung zu `pytest` pur und `Hypothesis`.
2. **`PHASE_RED`-Import-, Verifiability- & `TempFS`-`cwd`-Muster (`DEV-GUIDE_TGD-Workflow.md`, `GUIDE_Arena-Management.md`, `E10`/`H-D1`/`H-D3`):** `F3`-kompatibles `PHASE_RED`-Importmuster ohne `# type: ignore` (`importlib`/`getattr`/`inspect.signature` + Subprozess-Proben), leichtgewichtige `H-D1`/`H-D3`-Gewohnheiten (1 Knoten = 1 Commit, 5–10-Zeilen-Decision-Block) sowie reale `TempFS`-`cwd`-Semantik (Kindprozess in `workspace_path` vs. unverändertes Host-`cwd` für `post`-Prädikate; relative Dateiprüfungen deklarativ via `post.fs`).
3. **`M10`-Leitplanke (`GUIDE_Quality-Assurance.md`, `GUIDE_RBT-Usage-Pattern.md`):** Klare `CAUTION`-Regel, dass deterministische Marker-, Substring-, Regex- oder Strukturprüfungen in `EBT`/`AstLinter`/`SourceLinter` gehören und niemals als `RBT`/`agent_review` getarnt werden dürfen.
4. **`DocFrame`-Freeze-Hinweis (`GUIDE_DocFrame.md`, `../../../../../../KNOWN_ISSUES.md`, `E9`):** Transparenter Freeze-Status als interner/experimenteller Prototyp (kein `DocSync`-Ausbau im Core, kein Top-Level-Export in `qb_cubie.__init__`, `BUG-004` bewusst dokumentiert offen, `ask-the-docs` lose gekoppelt); zudem veraltete Pre-`v0.1.0`-Pfade in `BUG-004` korrigiert (`PM4`).
5. **Finaler Abgleich (`../../../../../../KNOWN_ISSUES.md`, `docs/misc/lake/SOLVED_ISSUES.md`, `CHANGELOG.md`):** Vollständige Konsistenz über `RUN-1`–`RUN-8` hergestellt (`BUG-010`/`011`/`012` archiviert, nur `BUG-004` offen; fehlende `RUN-1`/`RUN-2`- sowie neue `RUN-8`-Einträge dedupliziert in `../../../../../../CHANGELOG.md` unter `[Unreleased]` nachgezogen).

## Decision Record (`E10`)

1. **Direkter `NODE_LIVING_DOCS`-Zyklus ohne Code-Änderungen:** Alle technischen Maßnahmen (`E2`–`E8`, `M1`–`M9`) waren in `RUN-1`–`RUN-7` vollständig abgeschlossen; `RUN-8` wahrte strikt `src/ = 0`, `tests/ = 0`.
2. **Echte `DocEnsurance`-Ausführbarkeit statt Prosa-Beispiele (`PM4`):** Sowohl der neue 5-Minuten-Einstieg in `../../../../../../README.md` als auch das `PHASE_RED`-Import- und `TempFS`-`cwd`-Beispiel laufen real durch `qb-cubie docensurance check`.
3. **Bewusster Fokus-Schutz bei `BUG-004` (`E9`):** `BUG-004` blieb exakt wie beschlossen `Status: Offen` in `../../../../../../KNOWN_ISSUES.md`; lediglich veraltete Modulpfade wurden gegen den realen Codebestand korrigiert.
4. **Serienweite `../../../../../../CHANGELOG.md`-Vollständigkeit:** Beim finalen Abgleich erkannte Lücken zu `RUN-1` (`BUG-011`) und `RUN-2` (`BUG-012`) unter `## [Unreleased]` wurden sauber nachgetragen, sodass die gesamte Serie `RUN-1`–`RUN-8` lückenlos belegt ist.

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `NODE_LIVING_DOCS` | `0e0e6bc2` | `docs(onboarding): add 5-minute quickstart, M10/TempFS/PHASE_RED patterns, DocFrame freeze and changelog sync (E9, E10)` | `../../../../../../README.md`, `DEV-GUIDE_TGD-Workflow.md`, `GUIDE_Arena-Management.md`, `GUIDE_Quality-Assurance.md`, `GUIDE_RBT-Usage-Pattern.md`, `GUIDE_DocFrame.md`, `KNOWN_ISSUES.md`, `CHANGELOG.md` (`8` Dateien, `+192/-30`) |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **`DocFrame`-Sync (2×)** | `qb-cubie docframe update <pfad>` (alle 7 `DocFrame`-Dateien) | Idempotent (`Updated 0 file(s); all frames up to date.`) |
| **`DocFrame`-Check** | `qb-cubie docframe check <pfad> --format text` (7 Dateien) | Alle 7 Dateien `OK` (Exit `0`) |
| **`DocEnsurance`-Check** | `qb-cubie docensurance check <pfad> --format text` (alle 8 Dateien) | Alle 8 Dateien `OK` (Exit `0`) |
| **Vollständige Doku-Gates** | `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | **`2 passed in 25.88s`** (Exit `0`) |
| **Schreibgrenze** | `git diff --cached --name-only` & `git status --short` | `src/ = 0`, `tests/ = 0`, `scripts/ = 0`, `docs/misc/runs/**` ungestaged |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-8.md](RUN-8.md) • [Gesamt-Synthese (`SERIES_SUMMARY.md`)](SERIES_SUMMARY.md) • [Wiederaufnahme (`RUN-005.md`)](../RUN-005.md) • [GUTACHTEN.md](../../../../../../GUTACHTEN.md)
<!-- /qb:frame -->
