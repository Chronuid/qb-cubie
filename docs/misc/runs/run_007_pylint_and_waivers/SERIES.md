# SERIES: Pylint IDE-Parität & zentrale Lint-Waivers (`RUN-1` .. `RUN-2`)

- **Ablage:** `docs/misc/runs/run_007_pylint_and_waivers/`
- **Übergeordneter Auftrag:** [`RUN-007.md`](../RUN-007.md)
- **Ausgangs-Commit (`HEAD`):** `d1ab4ac7` (*"docs(runs): add RUN-007 for Pylint IDE parity and central lint waivers"*)
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-k` wird vor Start von `RUN-(k+1)` vollständig bis `NODE_LIVING_DOCS` abgeschlossen)*
- **Serien-Status:** `Abgeschlossen` (`12a0d915`) — [SERIES_SUMMARY.md](./SERIES_SUMMARY.md)

## 1. Schnitt-Begründung (SRP / Schichten)

- **`RUN-1` (Schicht 1 — Fundament / isolierter Bugfix):** Behebt die reproduzierte `F0010`-Pfadauflösungs-Falle in `Pylint` bei relativen Dot-Pfaden (`Path(".")`, `Path("..")`) unter vergiftetem `PYTHONPATH` (IDE-vs.-CLI-Parität). Keine neuen Governance- oder Public-API-Entscheidungen nötig.
- **`RUN-2` (Schicht 2 — Aufbau / Governance & First-Class-Feature):** Baut auf der auch in der IDE grünen Baseline von `RUN-1` auf, führt zentrale symbol-/funktions-bezogene Lint-Waivers samt Stale-Waiver-Prüfung als First-Class-Baustein in `qb_cubie` ein (`V1`), aktiviert gezielt `BLE001`, `S102`, `B010` im Dogfooding-Gate (`V2`) und verschärft `NoInlineSuppressionRule` auf ein striktes Totalverbot in `src/` & `tests/` (`V3`).

## 2. Zyklus-Fahrplan

| Run | Scope / Schicht | Abhängigkeit | Status |
| :--- | :--- | :--- | :--- |
| [`RUN-1.md`](./RUN-1.md) | `Pylint`-Robustheit für relative Dot-Pfade unter `PYTHONPATH` (IDE-Parität) | Ausgangs-`HEAD` (`d1ab4ac7`) | `Abgeschlossen (f4c2caf1)` — [RUN-1_SUMMARY.md](./RUN-1_SUMMARY.md) |
| [`RUN-2.md`](./RUN-2.md) | Zentrale symbol-bezogene Lint-Waivers (`V1`–`V2`) & striktes Inline-Suppression-Verbot in `src/` & `tests/` (`V3`) | Stabilisierter Abschluss von `RUN-1` (`f4c2caf1`) | `Abgeschlossen (12a0d915)` — [RUN-2_SUMMARY.md](./RUN-2_SUMMARY.md) (fortgesetzt via [`RUN-008.md`](../RUN-008.md)) |

## 3. Gemeinsame Leitplanken

- **Klasse-2-Regel:** Sämtliche Dateien unter `docs/misc/runs/run_007_pylint_and_waivers/` bleiben unversioniert und werden **niemals** in produktive Commits aufgenommen.
- **Triage (`PM5`):** Vor jedem Knoten `git status --short && git log -n 1 --oneline` gemäß [3-Klassen-Modell](../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen.
- **Atomare Knoten-Commits (`H-D1`):** Jeder schreibende Knoten endet mit genau einem lokalen, schreibgrenzen-reinen Commit (`test:` nur `tests/`, `fix:`/`feat:` nur `src/`, `docs:` nur `docs/`/`*.md`) — kein Squash über Phasengrenzen, kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen aus `HYPOTHESIS_RUN-1.md` und `HYPOTHESIS_RUN-2.md` innerhalb der Leitplanken `V1`–`V3`.
- **Berichts-Standard:** `HYPOTHESIS_RUN-1.md`, `HYPOTHESIS_RUN-2.md`, `RUN-1_SUMMARY.md`, `RUN-2_SUMMARY.md` und `SERIES_SUMMARY.md` folgen [`DEV-GUIDE_Agent-Reports.md`](../../../dev/DEV-GUIDE_Agent-Reports.md) (`CUBIE_DOC_FRAME_2`, inkl. `docframe update` [2×], `docframe check` und `docensurance check`).
