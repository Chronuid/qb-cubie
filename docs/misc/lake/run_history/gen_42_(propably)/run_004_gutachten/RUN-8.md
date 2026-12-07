# RUN-8: Einsteiger-Doku, Fokus-Schutz & Verifiability-Hygiene (`NODE_LIVING_DOCS`)

- **Knoten-Handbuch:** [NODE_LIVING_DOCS.md](../../../../../tgd/NODE_LIVING_DOCS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-8` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-8.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-7` (vor Start per `git log -n 1` prüfen)*
- **Ziel-Artefakt(e):** `../../../../../../README.md`, `docs/GUIDE_Quality-Assurance.md`, `docs/core/GUIDE_RBT.md` *(bzw. vorhandener RBT-Guide)*, Arena-/TGD-Guides (`docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/core/arenas/GUIDE_TempFS.md` o. ä.), `docs/services/GUIDE_DocFrame.md`, `KNOWN_ISSUES.md`, `SOLVED_ISSUES.md`, `CHANGELOG.md`
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel (Scope dieses Schritts)
1. **5-Minuten-Einstieg & nüchterne Positionierung (`E10` / `H-G3`):** Knapper Einstieg (ohne TGD-/DocFrame-Pflicht) in `../../../../../../README.md` (bzw. verlinktem Quickstart) mit sachlicher Positionierung von `qb-cubie` als strukturiertes Vertrags-, Isolations-, Meta-Gate- und Living-Docs-Toolkit (inkl. `DocEnsurance`-verifizierter Beispiele, wo sinnvoll).
2. **`PHASE_RED`-Import- & `TempFS`-`cwd`-Muster (`E10`):** Das bewährte `PHASE_RED`-Importmuster für noch nicht existierende `../../../../../../src`-Symbole (F3-kompatibel ohne `# type: ignore`) im TGD-Workflow-Guide und die `TempFS`-`cwd`-Semantik (Kindprozess-`cwd` vs. unverändertes Host-`cwd` für `post`-Prädikate) im `TempFS`-Guide dokumentieren.
3. **`M10`-Leitplanke (`RBT`/`agent_review` vs. `EBT`):** In `GUIDE_Quality-Assurance.md` (und dem `RBT`-Guide) klar festhalten, dass deterministische Marker-/Substring-Prüfungen in `EBT` gehören und nicht unter dem `RBT`/`agent_review`-Etikett als semantisches Review getarnt werden dürfen.
4. **`DocFrame`-Freeze-Hinweis (`E9`):** In `GUIDE_DocFrame.md` (und ggf. `../../../../../../KNOWN_ISSUES.md`) transparent dokumentieren, dass `DocFrame` bewusst intern/experimentell eingefroren bleibt (kein `DocSync`-Ausbau im Core; `BUG-004` bleibt dokumentiert offen; `ask-the-docs` bleibt lose gekoppelt).
5. **Finaler Abgleich (`../../../../../../KNOWN_ISSUES.md` / `SOLVED_ISSUES.md` / `CHANGELOG.md`):** Alle in `RUN-1`–`RUN-7` behobenen Bugs (`BUG-010`, `BUG-011`, `BUG-012`) sowie wesentliche Änderungen aus der Serie sauber und faktenbasiert (*Code as Source of Truth*, `PM4`) nachziehen.

## 2. Kontext-Delta
- `RUN-1` bis `RUN-7` haben alle produktiven Code-, CI-, Packaging-, Hygiene-, API- und Dogfooding-Maßnahmen (`E2`–`E8`, `M1`–`M9`) vollständig abgeschlossen. Dieser abschließende reine `NODE_LIVING_DOCS`-Zyklus schließt `E9`, `E10`, `M10` sowie die serienübergreifende Dokumentations- und Changelog-Hygiene ab.

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` *(Abweichungen: `Keine`)*
- **Schreibgrenze:** **Ausnahmefrei `src/ = 0`, `tests/ = 0`** (inkl. `tests/GREEN_AUDIT.md`, Beschluss `E5a`).
- **Git-Disziplin:** Genau ein lokaler `docs(...)`-Commit am Ende; kein `git push`.
- **Abschluss-Hygiene:** `RUN-8_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_LIVING_DOCS.md](../../../../../tgd/NODE_LIVING_DOCS.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, `DocFrame`/`DocEnsurance`-Gates & `PM4`
- [GUTACHTEN.md](../../../../../../GUTACHTEN.md) — Abschnitte `E9`, `E10`, `M10`, `H-D1`, `H-D3`, `H-G3`
- [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md), [SOLVED_ISSUES.md](../../../../SOLVED_ISSUES.md), [CHANGELOG.md](../../../../../../CHANGELOG.md) — Bug- und Release-Synchronisation

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [README.md](../../../../../../README.md) — Einstieg & Positionierung
- [docs/GUIDE_Quality-Assurance.md](../../../../../GUIDE_Quality-Assurance.md) — `M10`-Leitplanke
- [docs/services/GUIDE_DocFrame.md](../../../../../services/GUIDE_DocFrame.md) — `DocFrame`-Freeze-Hinweis (`E9`)
- [docs/core/README.md](../../../../../core/README.md) — gezielter Einstieg zu `RBT`- und `TempFS`-Handbüchern
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard für `RUN-8_SUMMARY.md`
