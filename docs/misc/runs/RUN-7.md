# RUN-7: Dev-Guide für `RUN`-Dokumente sowie iterative & geschichtete TGD-Zyklen (`NODE_LIVING_DOCS`)

- **Knoten-Handbuch:** [NODE_LIVING_DOCS.md](../../tgd/NODE_LIVING_DOCS.md) *(eigenständiger Dokumentations-Auftrag; `0` Änderungen an `src/` und `tests/`)*
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `tgd-run-guide-and-cycles` *(Ablage: `docs/misc/runs/RUN-7.md`)*
- **Ausgangs-Commit (`HEAD -> main`):** `abdf41cc` *(document BUG-010 from RUN-1_SUMMARY.md)*
- **Ziel-Artefakte:**
  - Neu: `docs/dev/DEV-GUIDE_Run-Documents.md` (`CUBIE_DOC_FRAME_1`)
  - Aktualisiert: `docs/GUIDE_TGD.md`, `docs/tgd/README.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md` (SSOT-Abgleich ohne Doppelpflege) sowie angrenzende Indizes (`docs/dev/README.md`, `docs/README.md`, ggf. `docs/misc/runs/README.md`)
- **Herkunft:** `Mensch (:3) + Gemini-App (Neon, High)`

## 1. Ziel (Scope dieses Schritts)
1. Verfasse den neuen Entwickler-Leitfaden **`docs/dev/DEV-GUIDE_Run-Documents.md`** (`CUBIE_DOC_FRAME_1`), der beschreibt, wie Menschen, Einzel-Agenten und Orchestratoren operative, kontext- und quota-schonende **`RUN`-Dokumente** strukturieren, schneiden und nutzen.
2. Webe die Empfehlungen für **iterative TGD-Zyklen** (entkoppelte Einzel-Zyklen nach Single-Responsibility-Prinzip) und **geschichtete TGD-Zyklen** (mehrstufige Wellen auf stabilisierten Baselines) nahtlos in [`docs/GUIDE_TGD.md`](../../GUIDE_TGD.md) und [`docs/tgd/README.md`](../../tgd/README.md) ein — symmetrisch für Einsteiger, Experten und KI-Agenten.
3. Halte den Dokumentationsbestand per SSOT-Prinzip widerspruchsfrei (keine Doppelpflege zu Abschnitt 2 in `DEV-GUIDE_TGD-Workflow.md`) und schließe mit grünem, idempotentem `DocFrame`- und `DocEnsurance`-Nachweis ab.

## 2. Kontext-Delta
- Der Praxistest [`orchestrator_attempt_2/RUN-1_SUMMARY.md`](./orchestrator_attempt_2/RUN-1_SUMMARY.md) zeigte, dass voll-autonome TGD-Läufe technisch zuverlässig funktionieren (inkl. `NODE_GREEN_AUDIT`), aber zwei strukturelle Reibungspunkte offenbarten:
  1. **Scope-Vermischung:** Fachlich unabhängige Bugs (`BUG-008` in `DocFrame` und `BUG-009` in CI) liefen in einem gemeinsamen Zyklus, was Fehler-/Audit-Radius, Kontextgröße und Diffs unnötig koppelte.
  2. **Hoher Token-/Quota-Verbrauch in der Orchestrierung:** Breite Referenzlisten ohne Pflicht-/Optional-Trennung und tiefes Vorab-Einlesen im Planungs-Kontext verleiten Agenten zum „Herumschlendern“ in der Dokumentation und zu doppeltem Einlesen zwischen Orchestrator und Subagenten.
- Ein dedizierter Leitfaden für `RUN`-Dokumente soll künftig ermöglichen, dass sowohl Menschen als auch AGY-Agenten/Orchestratoren Aufgaben sauber in atomare, operationsfähige `RUN`-Tickets zerlegen.

## 3. Inhaltliche Leitlinien & gewünschte Richtung (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` — es gelten alle Schreibgrenzen und Abnahmekriterien aus [`NODE_LIVING_DOCS.md`](../../tgd/NODE_LIVING_DOCS.md) (`src/ = 0`, `tests/ = 0`).

### 3.1 Ziel-Struktur für `docs/dev/DEV-GUIDE_Run-Documents.md`
Der neue Dev-Guide soll praxisnah, kompakt und direkt als Arbeitsanleitung für Ticket-Autoren und Orchestratoren nutzbar sein:
1. **Zweck & Grundprinzip („Steuerungs-Delta statt Roman“):**
   - Was ein `RUN`-Dokument ist (leichtgewichtiger, werkzeugneutraler Laufzeit-Auftrag unter `docs/misc/runs/`), und was es **nicht** ist (kein Ersatz für `NODE_*`-Handbücher, kein detaillierter Implementierungsplan und kein Duplikat der Projekt-Vorgeschichte).
   - Klare Trennung von **Was & Warum** (Ticket) vs. **Wie** (TGD-Knoten im frischen Kontext).
2. **Ticket-Zuschnitt nach SRP (Single Responsibility) — Iterative & geschichtete Zyklen:**
   - **Daumenregel „Ein kohärenter Scope = ein `RUN`-Zyklus“:** Nicht-verwandte Bugs oder Features nicht in einem Zyklus mischen, sondern als **iterative TGD-Zyklen** (`RUN-1`, `RUN-2`, ...) nacheinander abarbeiten.
   - **Warum sequenziell statt blind parallel im selben Working Tree:** Verweis auf die 3-Klassen-Pre-Flight-Triage (`docs/tgd/README.md` §4.1) — gleichzeitige schreibende Agenten im selben Arbeitsverzeichnis triggern Klasse-3-Stopps und kontaminieren die `git diff`-Schreibgrenzen (Parallelität erfordert strikte Workspace-/Branch-Isolation).
   - **Geschichtete TGD-Zyklen (Wellen / Schichten):** Bei größeren, mehrstufigen Vorhaben (z. B. neues Subsystem oder Plattform-Portierung) Schichten explizit schneiden — erst Fundament-Zyklus vollständig bis `LIVING_DOCS` stabilisieren, dann Folge-Zyklus auf der verifizierten Baseline aufsetzen.
   - **Orchestrierungs-Muster „Ticket-Zerlegung“:** Ein Orchestrator darf eine breite Aufgabe gezielt zuerst in mehrere fokussierte `RUN`-Dokumente im gemeinsamen Ordner (`docs/misc/runs/<initiative>/RUN-1.md`, `RUN-2.md`, ...) schneiden, statt alles in einen Monolith-Durchlauf zu pressen.
3. **Kontext- & Quota-Ökonomie (Fokus schärfen statt herumschlendern):**
   - **Zweistufige Referenzliste im `RUN`-Dokument:** Strikt trennen zwischen **Pflicht-Eingaben (`Must-Read`)** — maximal eine kleine, für den aktuellen Schritt unmittelbar nötige Auswahl — und **On-Demand-Routing (`Nur bei Bedarf`)** über die `README.md`-Indizes.
   - **Anti-Doppel-Lese-Regel für Orchestratoren:** Im Planungs-/Ticket-Schritt nur so viel lesen wie für Scope-Zuschnitt und Pfad-Identifikation nötig; Tiefenanalyse erst im zuständigen Subagenten-Knoten (`ANALYSIS`, `HYPOTHESIS`, `PHASE_RED`).
   - **Situative Skalierung:** Nicht jeder Auftrag braucht alle sechs Knoten — reine Doku-Aufträge starten direkt in `NODE_LIVING_DOCS`, kleine klar umrissene Fixes direkt im TGD-Kern (`PHASE_RED -> PHASE_GREEN -> LIVING_DOCS`).
   - **Scope- & API-Schranke bei `Consent-by-Exception`:** Klare Nutzung von `EMPFEHLUNGEN: ALLE` plus explizite Leitplanken (`Out-of-Scope`, Commit-/Push-Policy, ggf. Stopp-Regel bei ungeplanten öffentlichen API-Erweiterungen).
4. **Anatomie & drei kompakte Kopiervorlagen (in nicht-ausführbaren Fences):**
   - **Typ A — Einzel-Knoten-Run** (gezielter Einzelschritt mit genau einem `NODE_*.md` im Kopf).
   - **Typ B — Voll-autonomer Einzel-Zyklus-Run** (End-to-End für *einen* kohärenten Scope inkl. Zwischen-Commit- und Stopp-Regeln).
   - **Typ C — Zerlegungs-/Serien-Run** (leichter Rahmen für eine iterative oder geschichtete `RUN-1..N`-Serie).
5. **Qualitäts-Checkliste & Anti-Patterns (`PM5`/`PM7`-Bezug):**
   - Pre-Flight-Konsistenz (`Knoten-Handbuch` ↔ `## 1. Ziel`), kein doppelter `Auftrag`-Fußblock, werkzeugneutrale relative Standard-Markdown-Links, `DOC_EXCLUDES`-Entkopplung und 3-Zustands-Lebenszyklus.

### 3.2 Einwebung in `docs/GUIDE_TGD.md`, `docs/tgd/README.md` & SSOT-Abgleich
- **`docs/GUIDE_TGD.md`:** Neuen kompakten Abschnitt (oder Unterabschnitt in Abschnitt 3/4) zu **iterativen und geschichteten TGD-Zyklen** ergänzen — inklusive anschaulicher Baustellen-Analogie für Einsteiger (erst Raum A fertig abnehmen, dann Raum B; bzw. erst Rohbau/Fundament abnehmen, dann Innenausbau) und prägnanter Einordnung für Experten (Fehler-/Audit-Radius, Pre-Flight-Triage, Kontext-/Quota-Hygiene) samt Link auf `DEV-GUIDE_Run-Documents.md`.
- **`docs/tgd/README.md`:** In der Topologie / den gemeinsamen Invarianten (Abschnitt 4) die Zyklus-Zuschnitt-Regel (SRP pro Zyklus, iterative vs. geschichtete Zyklen, Sequenzialität im selben Working Tree, zweistufige Referenz-Disziplin) knapp verankern und auf `DEV-GUIDE_Run-Documents.md` verlinken.
- **`docs/dev/DEV-GUIDE_TGD-Workflow.md`:** Abschnitt 2 (`Plattformunabhängiges Minimal-Run-Dokument`) schlank gegen den neuen `DEV-GUIDE_Run-Documents.md` als SSOT abgleichen, sodass keine zwei divergierenden Vorlagen gepflegt werden müssen (Projekt-Spezifika wie `DOC_EXCLUDES`, `PM1`–`PM8` und die Kommando-Matrix bleiben dort).
- **Nachbarschafts- & Index-Check:** Betroffene Übersichten (`docs/dev/README.md`, `docs/README.md`, ggf. `docs/misc/runs/README.md`) prüfen und sauber verlinken.

### 3.3 Technische Leitplanken für diesen Lauf
- **Schreibgrenze:** `src/ = 0`, `tests/ = 0`.
- **Idempotenter `DocFrame`-Sync (`DOC_EXCLUDES`-Hinweis aus `RUN-1_SUMMARY.md`):** Für den repo-weiten Sync gezielt die betroffenen Ordner/Dateien synchronisieren bzw. `DOC_EXCLUDES` beachten, damit `docs/misc/lake/` und `docs/misc/runs/` nicht ungefragt überschrieben werden; abschließend zwingend `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` grün nachweisen.
- **Git-Disziplin:** Lokaler Commit am Ende ist erwünscht, **kein** `git push`.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read` für diesen Lauf)
- [NODE_LIVING_DOCS.md](../../tgd/NODE_LIVING_DOCS.md) — verbindlicher Knoten-Vertrag & Abnahmekriterien
- [docs/GUIDE_TGD.md](../../GUIDE_TGD.md) — TGD-Haupt-Handbuch (Ziel für Einwebung)
- [docs/tgd/README.md](../../tgd/README.md) — TGD-Knoten-Übersicht & gemeinsame Invarianten (Ziel für Einwebung)
- [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md) — aktueller Abschnitt 2 (SSOT-Abgleich) & `qb-cubie`-Doku-Gates

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [DEV-GUIDE_DocFrame-Conventions.md](../../dev/DEV-GUIDE_DocFrame-Conventions.md) — nur falls Rahmen-Attribute für `CUBIE_DOC_FRAME_1` nachgeschlagen werden müssen
- [DEV-GUIDE_Agent-Reports.md](../../dev/DEV-GUIDE_Agent-Reports.md) — nur zur sauberen Abgrenzung zwischen `RUN`-Dokument und `CUBIE_DOC_FRAME_2`-Bericht
- [orchestrator_attempt_2/RUN-1_SUMMARY.md](./orchestrator_attempt_2/RUN-1_SUMMARY.md) — Erfahrungsbasis für Abschnitt 4 (Reibungspunkte & `DOC_EXCLUDES`-Hinweis)
- [docs/dev/README.md](../../dev/README.md) & [docs/README.md](../../README.md) — nur für abschließenden Index-/Link-Abgleich