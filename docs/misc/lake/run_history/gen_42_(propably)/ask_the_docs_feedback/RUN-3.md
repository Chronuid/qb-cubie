# RUN-3: Vektor 4 — `RBT`-Rückgabewert & `JsonReporter`-Parität (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `ask_the_docs_feedback/RUN-3` *(Ablage: `docs/misc/runs/ask_the_docs_feedback/RUN-3.md`)*
- **Ausgangs-Commit (`HEAD`):** `d8253f19` *(stabilisierter Abschluss von [`RUN-1.md`](RUN-1.md) & [`RUN-2.md`](RUN-2.md))*
- **Herkunft:** Orchestrator (Zerlegung aus [RUN-001.md](../RUN-001.md), Vektor 4)

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  - `RBT.run()` liefert ein typisiertes `ReviewTrace` (oder `ReviewData` inkl. `target`, `check`, `tags`, `reviewer_name`) statt `None`.
  - `JsonReporter` unterstützt neben `RunTrace` und `ServiceReportProtocol` auch `RBT`-Ergebnisse als atomares `schema_version: 1`-Audit-Artefakt.
- **Out-of-Scope:**
  - `RBT.tags`-Basis-Harmonisierung (bereits in `RUN-1`), Linter-Adapter (`RUN-2`), Meta-Gate-Regeln (`RUN-4`), 2D-Suite-Layering-Doku (`RUN-5`).
- **API-/Stopp-Regel:** Bestehende `RBT.run()`-Aufrufer, die den Rückgabewert ignorieren, bleiben unverändert funktionsfähig; `schema_version: 1`-Kompatibilität für `RunTrace` und `ServiceReportProtocol` darf nicht brechen.

## 2. Kontext-Delta
- Aus [RUN-001.md](../RUN-001.md) (Vektor 4): `HumanReviewer`- und `StructuredAgentReviewer`-Ergebnisse lassen sich aktuell nicht über `RBT.run()` als typisiertes Trace zurückgeben oder über `JsonReporter` analog zu `EBT`-`RunTrace`s persistieren.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Frischer Subagent pro Knoten; lokale Zwischen-Commits (`kein git push`); niemals `docs/misc/runs/*` mitcommitten.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für standardmäßig markierte `HYPOTHESIS`-Empfehlungen (vom Nutzer freigegeben).
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; `RUN-3_SUMMARY.md` im Lauf-Ordner ablegen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [RUN-001.md](../RUN-001.md) — Vektor 4
- [rbt.py](../../../../../../src/qb_cubie/core/rbt.py) — `RBT.run()` & `ReviewData`
- [reporter.py](../../../../../../src/qb_cubie/core/reporter.py) — `JsonReporter` & Reporter-Protokolle

### Nur bei Bedarf (`On-Demand`)
- [GUIDE_RBT-Usage-Pattern.md](../../../../../core/GUIDE_RBT-Usage-Pattern.md) — Anwender-Handbuch
- [DEV-GUIDE_1-1_RBT-Classes.md](../../../../../dev/core/DEV-GUIDE_1-1_RBT-Classes.md) — RBT-Internals
