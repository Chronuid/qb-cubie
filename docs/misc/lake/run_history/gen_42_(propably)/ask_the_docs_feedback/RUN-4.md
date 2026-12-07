# RUN-4: Vektor 2 — Exportierbare Built-in Meta-Gate-Regeln (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `ANALYSIS` -> `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `ask_the_docs_feedback/RUN-4` *(Ablage: `docs/misc/runs/ask_the_docs_feedback/RUN-4.md`)*
- **Ausgangs-Commit (`HEAD`):** `3a3a6c3d` *(stabilisierter Abschluss von [`RUN-2.md`](RUN-2.md) & [`RUN-3.md`](RUN-3.md))*
- **Herkunft:** Orchestrator (Zerlegung aus [RUN-001.md](../RUN-001.md), Vektor 2)

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  - Wiederverwendbare, selbst-getestete Meta-Gate-Regeln als öffentliche Bausteine (z. B. unter `qb_cubie.core.linters.rules` oder schlankem Meta-Gates-Modul):
    - `NoInlineSuppressionRule(patterns=...)`
    - `NoCrossProductRule` (`META-EBT-CROSS-PRODUCT` inkl. `tags["meta:cross-product-reason"]`)
    - `NoLonelyNegationRule` (`META-EBT-LONELY-NEGATION`)
    - `TagContractRule(required_keys=..., allowed_values=..., path_to_origin=...)`
- **Out-of-Scope:**
  - Umbau der eigenen `../../../../../../tests/tests_meta` nur sofern in `HYPOTHESIS` explizit empfohlen; 2D-Suite-Layering-Doku (`RUN-5`).
- **API-/Stopp-Regel:** Neue öffentliche Exporte und Modul-Platzierung werden vor `PHASE_RED` explizit in `HYPOTHESIS` (Entscheidungsmatrix) geklärt.

## 2. Kontext-Delta
- Aus [RUN-001.md](../RUN-001.md) (Vektor 2): Drittprojekte wie `ask-the-docs` müssen aktuell ~500 Zeilen fehleranfällige Meta-Gate-AST-Logik manuell nachbauen.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Frischer Subagent pro Knoten; lokale Zwischen-Commits (`kein git push`); niemals `docs/misc/runs/*` mitcommitten.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für standardmäßig markierte `HYPOTHESIS`-Empfehlungen (vom Nutzer freigegeben).
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; `RUN-4_SUMMARY.md` im Lauf-Ordner ablegen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [RUN-001.md](../RUN-001.md) — Vektor 2
- [linter.py](../../../../../../src/qb_cubie/core/linter.py) — Regel-Protokolle (`AstRule` / `CstRule`)

### Nur bei Bedarf (`On-Demand`)
- [test_gate_1.py](../../../../../../tests/tests_meta/test_gate_1.py) — interne Gate-Referenz
- [test_gate_2.py](../../../../../../tests/tests_meta/test_gate_2.py) — interne Gate-Referenz
- [test_gate_3.py](../../../../../../tests/tests_meta/test_gate_3.py) — interne Gate-Referenz
