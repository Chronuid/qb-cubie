# SERIES: `ask-the-docs`-Praxis-Optimierungen für `qb-cubie` (`RUN-1` .. `RUN-5`)

- **Ablage:** `docs/misc/runs/ask_the_docs_feedback/`
- **Gesamt-Summary & Retrospektive:** [SERIES_SUMMARY.md](./SERIES_SUMMARY.md)
- **Ursprungs-Feedback:** [RUN-001.md](../RUN-001.md)
- **Ausgangs-Commit (`HEAD`):** `a6fb1ab8` *("Resetted the inspector docs")*
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-k` wird vor Start von `RUN-(k+1)` bis `LIVING_DOCS` abgeschlossen)*

## 1. Schnitt-Begründung (SRP / Schichten)
- [RUN-001.md](../RUN-001.md) bündelt fünf fachlich unabhängige Optimierungs-Vektoren (API-Typ-Bug, Linter-Konfiguration, Reporter-Protokoll, exportierbare Meta-Gates und QA-Handbuch).
- Gemäß SRP und geschichteter Umsetzung (Abschnitt 3 von [RUN-001.md](../RUN-001.md)) wird jeder Vektor als eigener, sauber prüfbarer TGD-Zyklus geschnitten:
  1. **Schicht 1 (`v0.1.5` — sofort wirksamer Typ-Fix):** `RUN-1` harmonisiert `RBT.tags` mit `EBT.tags` (Fundament auch für `RUN-3`).
  2. **Schicht 2 (`v0.1.5` / `v0.1.6` — Linter- & Reporter-Parität):** `RUN-2` (Linter-Ergonomie) und `RUN-3` (`RBT.run()`-Rückgabewert & `JsonReporter`-Parität auf Basis von `RUN-1`).
  3. **Schicht 3 (`v0.2.0` — Multiplikator & Doku):** `RUN-4` (Built-in Meta-Gate-Regeln) und `RUN-5` (reiner `LIVING_DOCS`-Lauf für das 2D-Suite-Layering im QA-Handbuch).

## 2. Zyklus-Fahrplan
| Run | Vektor & Scope / Schicht | Abhängigkeit | Status |
| :--- | :--- | :--- | :--- |
| [`RUN-1.md`](./RUN-1.md) | **Vektor 1 (`v0.1.5`):** `RBT.tags` Typ-Harmonisierung mit `EBT.tags` + `STATE-GUARD` + Doku | Ausgangs-`HEAD` (`a6fb1ab8`) | `Abgeschlossen` (`659341b3`, [Summary](./RUN-1_SUMMARY.md)) |
| [`RUN-2.md`](./RUN-2.md) | **Vektor 3 (`v0.1.5`/`v0.1.6`):** Linter-Ergonomie (`MyPy`-Optionen, `AstLinter`-Excludes, optionaler `Ruff`-Adapter/`CstRule`s) | Stabilisierter Abschluss von `RUN-1` (`659341b3`) | `Abgeschlossen` (`d8253f19`, [Summary](./RUN-2_SUMMARY.md)) |
| [`RUN-3.md`](./RUN-3.md) | **Vektor 4 (`v0.1.5`/`v0.1.6`):** `RBT.run()`-Rückgabewert (`ReviewTrace`/`ReviewData`) & `JsonReporter`-Parität | Stabilisierter Abschluss von `RUN-1` & `RUN-2` (`d8253f19`) | `Abgeschlossen` (`3a3a6c3d`, [Summary](./RUN-3_SUMMARY.md)) |
| [`RUN-4.md`](./RUN-4.md) | **Vektor 2 (`v0.2.0`):** Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte | Stabilisierter Abschluss von `RUN-2` & `RUN-3` (`3a3a6c3d`) | `Abgeschlossen` (`ad982b66`, [Summary](./RUN-4_SUMMARY.md)) |
| [`RUN-5.md`](./RUN-5.md) | **Vektor 5 (`v0.2.0`):** `GUIDE_Quality-Assurance.md` um das 2D-Suite-Layering ergänzen (`NODE_LIVING_DOCS`) | Stabilisierter Abschluss von `RUN-4` (`ad982b66`) | `Abgeschlossen` (`7361cbd8`, [Summary](./RUN-5_SUMMARY.md)) |

## 3. Gemeinsame Leitplanken
- **Klasse-2-Regel:** Wartende Folge-Runs (`RUN-2.md`..`RUN-5.md`) sowie [RUN-001.md](../RUN-001.md) bleiben unversioniert und werden niemals in den Commit eines laufenden Zyklus aufgenommen.
- **Triage:** Vor jedem Zyklus `git status --short` gemäß [3-Klassen-Modell](../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen.
- **Git-Disziplin:** Lokale Zwischen-Commits je abgeschlossenem TGD-Knoten, kein `git push`.
