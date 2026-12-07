# RUN-5: Vektor 5 — 2D-Suite-Layering in `GUIDE_Quality-Assurance.md` (`NODE_LIVING_DOCS`)

- **Knoten-Handbuch:** [NODE_LIVING_DOCS.md](../../../../../tgd/NODE_LIVING_DOCS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `ask_the_docs_feedback/RUN-5` *(Ablage: `docs/misc/runs/ask_the_docs_feedback/RUN-5.md`)*
- **Ausgangs-Commit (`HEAD`):** `ad982b66` *(stabilisierter Abschluss von [`RUN-1.md`](RUN-1.md)–[`RUN-4.md`](RUN-4.md))*
- **Ziel-Artefakt(e):** `../../../../../GUIDE_Quality-Assurance.md`
- **Herkunft:** Orchestrator (Zerlegung aus [RUN-001.md](../RUN-001.md), Vektor 5)

## 1. Ziel (Scope dieses Schritts)
1. Ergänze `../../../../../GUIDE_Quality-Assurance.md` um ein kompaktes Architektur-Muster („Empfohlene Projekt-Struktur für größere Test-Suiten“) mit 2D-Suite-Layering (`tests_tests/` vs. Produktionscode-Linter-Modul, vertikale Fach-Layer mit `tests_protocols/`, `tests_elements/`, `tests_user/`, `tags`-Taxonomie und `user_review`/`agent_review`-Marker-Muster) sowie Verweis auf die in `RUN-1`..`RUN-4` realisierten Bausteine.

## 2. Kontext-Delta
- Aus [RUN-001.md](../RUN-001.md) (Vektor 5): Bewährtes Muster aus dem Real-World-Einsatz in `ask-the-docs` mit klaren Autoritätsgrenzen für Mensch und KI-Agenten.

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` *(Abweichungen: `Keine`)*
- **Schreibgrenze:** Ausnahmefrei `src/ = 0`, `tests/ = 0`
- **Git-Disziplin:** Lokaler Commit nach grünen Doku-Gates, kein `git push`

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_LIVING_DOCS.md](../../../../../tgd/NODE_LIVING_DOCS.md) — verbindlicher Knoten-Vertrag
- [GUIDE_Quality-Assurance.md](../../../../../GUIDE_Quality-Assurance.md) — Zieldokument
- [RUN-001.md](../RUN-001.md) — Vektor 5

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Doku-Gate-Kommandos
