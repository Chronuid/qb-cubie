<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# DEV-GUIDE: `RUN`-Dokumente & iterative/geschichtete TGD-Zyklen

![Cubie](../.assets/cubie-logo-written.png)

Praxisleitfaden für Menschen, Einzel-Agenten und Orchestratoren zum Schneiden, Strukturieren und Nutzen schlanker, kontext- und quota-schonender `RUN`-Dokumente sowie zur Aufteilung größerer Vorhaben in iterative und geschichtete TGD-Zyklen.

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](../../README.md) • [QA-Handbuch](../GUIDE_Quality-Assurance.md) • [DocEnsurance](../services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->

Dieses Dokument ist eine **herzliche Empfehlung** für Aufbau, Zuschnitt und Kopiervorlagen von `RUN`-Dokumenten (`RUN-*.md`). Die universellen Knoten-Verträge stehen in [`docs/tgd/`](../tgd/README.md), das `qb-cubie`-spezifische Kommando-, Gate- und Lebenszyklus-Profil in [`DEV-GUIDE_TGD-Workflow.md`](./DEV-GUIDE_TGD-Workflow.md).

---

## 1. Zweck & Grundprinzip: „Steuerungs-Delta statt Roman“

Ein **`RUN`-Dokument** ist ein leichtgewichtiger, plattform- und werkzeugneutraler Laufzeit-Auftrag (in `qb-cubie` unter `docs/misc/runs/`), der genau das **Steuerungs-Delta** für einen konkreten TGD-Schritt oder einen kohärenten Einzel-Zyklus festhält.

* **Was ein `RUN`-Dokument ist:**
  * Ein präziser Arbeitsvertrag für **Was & Warum** (Ziel-Scope, Kontext-Delta, Freigaben, Leitplanken und kuratierte Eingaben).
  * Ein reproduzierbarer Übergabe-Anker zwischen Mensch, Orchestrator und Subagenten im frischen Kontext.
* **Was ein `RUN`-Dokument *nicht* ist:**
  * **Kein Ersatz** für die [`NODE_*.md`](../tgd/README.md)-Handbücher (Prozessregeln, Hoare-Verträge und Abnahmekriterien werden referenziert, nicht kopiert).
  * **Kein detaillierter Implementierungsplan** vorab (das **Wie** erarbeiten erst die zuständigen Knoten wie `ANALYSIS`, `HYPOTHESIS`, `PHASE_RED` oder `PHASE_GREEN` im frischen Kontext).
  * **Kein Geschichtsbuch:** Bereits in Git oder Berichten dokumentierte Vorgeschichte wird verlinkt, nicht nacherzählt.

> [!TIP]
> **Trennung von Was & Warum vs. Wie:** Je knapper und schärfer das `RUN`-Dokument das *Was* und die *Leitplanken* beschreibt, desto weniger Kontext verbraucht der ausführende Agent beim Start — und desto mehr Budget bleibt für die eigentliche Analyse, Testschärfung und Implementierung.

---

## 2. Ticket-Zuschnitt nach SRP: Iterative & geschichtete TGD-Zyklen

Praxisläufe zeigen, dass ein einzelner Monolith-Run für mehrere unabhängige Themen den Fehler- und Audit-Radius, die Diff-Größe und den Kontextverbrauch unnötig aufbläht. Stattdessen gilt das **Single-Responsibility-Prinzip (SRP)** pro Zyklus.

### 2.1 Daumenregel: „Ein kohärenter Scope = ein `RUN`-Zyklus“ (Iterative Zyklen)

* **Nicht-verwandte Bugs oder Features trennen:** Haben zwei Aufgaben unterschiedliche Fehlerursachen, Test-Suites oder Subsysteme (z. B. ein Service-Bug und eine CI-Workflow-Anpassung), gehören sie in getrennte **iterative TGD-Zyklen** (`RUN-1.md`, `RUN-2.md`, ...), die nacheinander auf jeweils sauberem `HEAD` laufen.
* **Vorteil:** Jeder Zyklus besitzt einen kleinen, eindeutig prüfbaren Diff, ein klares `GREEN_AUDIT`-Signal und einen sauberen Abschluss-Commit bis `NODE_LIVING_DOCS`.

### 2.2 Warum sequenziell statt blind parallel im selben Working Tree

* **Pre-Flight-Triage beachten:** Gemäß dem [3-Klassen-Modell](../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) lösen fremde lokale Änderungen in produktiven Bereichen einen **harten Klasse-3-Stopp** aus.
* **Schreibgrenzen schützen:** Zwei gleichzeitig schreibende Agenten im selben Arbeitsverzeichnis kontaminieren gegenseitig ihre `git diff`-Schreibgrenzen (`PHASE_RED` vs. `PHASE_GREEN` vs. `LIVING_DOCS`).
* **Regel:** Im selben Working Tree laufen schreibende `RUN`-Zyklen **strikt sequenziell**. Echte Parallelität ist nur bei strikter Workspace-/Branch-Isolation (z. B. getrennte Git-Worktrees) mit anschließender sequenzieller Integration zulässig.

### 2.3 Geschichtete TGD-Zyklen (Wellen / Schichten)

Größere Vorhaben (z. B. ein neues Subsystem, eine API-Migration oder eine Plattform-Portierung) werden explizit in **Schichten (Wellen)** geschnitten:

1. **Schicht 1 (Fundament-Zyklus):** Kern-Vertrag oder Basis-Infrastruktur vollständig durch den TGD-Zyklus führen und bis `NODE_LIVING_DOCS` stabilisieren.
2. **Schicht 2..N (Aufbau-Zyklen):** Jeder Folge-Zyklus setzt auf der verifizierten, dokumentierten Baseline der vorherigen Schicht auf (`Ausgangs-Commit (HEAD)`), statt alle Schichten gleichzeitig gegen bewegliche Ziele zu bauen.

### 2.4 Orchestrierungs-Muster „Ticket-Zerlegung“

Erhält ein Orchestrator eine breite oder mehrteilige Aufgabe, darf er als **ersten Schritt** gezielt mehrere fokussierte `RUN`-Dokumente im gemeinsamen Lauf-Ordner schneiden (z. B. `docs/misc/runs/<initiative>/RUN-1.md`, `RUN-2.md`, ...), bevor der erste produktive TGD-Zyklus startet.

* **Klasse-2-Disziplin einhalten:** Vorab angelegte Folge-Tickets (`RUN-2.md`, ...) sind während `RUN-1` unversionierte **Klasse-2-Artefakte** — sie bleiben im Arbeitsverzeichnis liegen und werden **niemals** in den Commit des laufenden Zyklus aufgenommen.

---

## 3. Kontext- & Quota-Ökonomie

Um „Herumschlendern“ in der Dokumentation und doppeltes Einlesen zwischen Orchestrator und Subagenten zu vermeiden, gelten vier ökonomische Regeln:

1. **Zweistufige Referenzliste (`Must-Read` vs. `On-Demand`):**
   * **`Must-Read` (Pflicht-Eingaben):** Maximal eine kleine, unmittelbar für diesen Lauf nötige Auswahl (Knoten-Handbuch, ggf. direkt betroffener Leitfaden oder Vorgänger-Bericht).
   * **`On-Demand` (Nur bei Bedarf):** Sekundäre Konventionen, Nachbar-Handbücher oder Hintergrundberichte explizit als *„nicht pauschal voll einlesen“* markieren und auf die jeweiligen `README.md`-Indizes verweisen.
2. **Anti-Doppel-Lese-Regel für Orchestratoren:**
   * Der Orchestrator liest im Planungs- und Zuschnittsschritt nur so viel, wie für Scope-Abgrenzung, Pfad-Identifikation und Risiko-Check nötig ist.
   * Die fachliche Tiefenanalyse des Quellcodes oder der Test-Fixtures erfolgt **erst im frischen Kontext** des zuständigen Subagenten-Knotens (`ANALYSIS`, `HYPOTHESIS`, `PHASE_RED`).
3. **Situative Skalierung:**
   * Nicht jede Aufgabe braucht alle sechs TGD-Knoten.
   * **Reiner Doku-Auftrag:** Startet direkt in [`NODE_LIVING_DOCS`](../tgd/NODE_LIVING_DOCS.md) (`src/ = 0`, `tests/ = 0`).
   * **Kleiner, klar umrissener Fix:** Startet direkt im TGD-Kern (`PHASE_RED` $\to$ `PHASE_GREEN` $\to$ `LIVING_DOCS`).
   * **Unklarer Kontext / hohes Risiko:** Schaltet vorab [`NODE_ANALYSIS`](../tgd/NODE_ANALYSIS.md) und/oder [`NODE_HYPOTHESIS`](../tgd/NODE_HYPOTHESIS.md) zu.
4. **Scope- & API-Schranke bei `Consent-by-Exception`:**
   * Offene Standard-Empfehlungen aus vorgelagerten Berichten werden kompakt per **`EMPFEHLUNGEN: ALLE`** freigegeben (ggf. mit benannten Abweichungen).
   * Ergänze bei autonomen Läufen explizite Leitplanken: **`Out-of-Scope`**, **Commit-/Push-Policy** (z. B. *lokale Zwischen-Commits pro Knoten, kein `git push`*) und bei Bedarf eine **Stopp-Regel bei ungeplanten öffentlichen API-Erweiterungen**.

---

## 4. Anatomie & drei kompakte Kopiervorlagen

Alle drei Vorlagen verwenden ausschließlich relative Standard-Markdown-Links und verzichten auf doppelte Fußblöcke. Je nach Aufgabengröße wählst du Typ A, B oder C:

### Typ A — Einzel-Knoten-Run

Für einen gezielten Einzelschritt mit genau einem `NODE_*.md` im Kopf (z. B. reiner `NODE_LIVING_DOCS`-Lauf oder einzelner `PHASE_RED`-Schritt):

````markdown
# RUN-<N>: <Kurztitel> (`<NODE_ID>`)

- **Knoten-Handbuch:** [NODE_<KNOTEN>.md](../../tgd/NODE_<KNOTEN>.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `<run-id>` *(Ablage: `docs/misc/runs/<run-id>/RUN-<N>.md`)*
- **Ausgangs-Commit (`HEAD`):** `<kurzer-hash>` *("<Commit-Message>")*
- **Ziel-Artefakt(e):** `<pfad/oder/ordner>`
- **Herkunft:** `<Mensch / Agent / Modell>`

## 1. Ziel (Scope dieses Schritts)
1. <1–2 präzise Sätze, die fachlich eindeutig zum angegebenen Knoten passen.>

## 2. Kontext-Delta
- <Nur neue Fakten oder Befunde seit dem Ausgangs-Commit.>

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` *(Abweichungen: `Keine`)*
- **Schreibgrenze:** `<z. B. src/ = 0, tests/ = 0>`
- **Git-Disziplin:** `<z. B. lokaler Commit erwünscht, kein git push>`

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_<KNOTEN>.md](../../tgd/NODE_<KNOTEN>.md) — verbindlicher Knoten-Vertrag
- [<direkt-betroffene-datei>](<relativer-pfad>) — <kurzer Grund>

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [<sekundäre-referenz>](<relativer-pfad>) — nur falls <konkreter-fall>
````

### Typ B — Voll-autonomer Einzel-Zyklus-Run

Für einen End-to-End-Lauf über mehrere TGD-Knoten für **genau einen** kohärenten Scope (inkl. Zwischen-Commits pro Knoten und Eskalationsregeln):

````markdown
# RUN-<N>: <Kohärenter Einzel-Scope> (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` (optional) -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `<initiative>/RUN-<N>` *(Ablage: `docs/misc/runs/<initiative>/RUN-<N>.md`)*
- **Ausgangs-Commit (`HEAD`):** `<kurzer-hash>`
- **Herkunft:** `<Mensch / Orchestrator>`

## 1. Ziel & Scope-Schranke
- **In-Scope:** <Genau ein kohärentes Problem oder Feature.>
- **Out-of-Scope:** <Explizit ausgeschlossene Nachbar-Bugs oder Refactorings.>
- **API-/Stopp-Regel:** Bei ungeplanten öffentlichen API-Erweiterungen oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- <Relevantes Symptom, Reproduktionshinweis oder Basis-Befund.>

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach Schreibgrenzen-Check (`kein git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für standardmäßig markierte `HYPOTHESIS`-Empfehlungen.
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; `RUN-<N>_SUMMARY.md` im Lauf-Ordner ablegen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [<betroffener-code-oder-bug-eintrag>](<relativer-pfad>) — Ausgangspunkt

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [<weitere-doku>](<relativer-pfad>) — erst im zuständigen Subagenten-Knoten prüfen
````

### Typ C — Zerlegungs-/Serien-Run (Iterative oder geschichtete Serie)

Leichter Rahmen für den Einstieg in eine `RUN-1..N`-Serie, wenn ein größeres Vorhaben in Wellen oder unabhängige Einzel-Zyklen geschnitten wird:

````markdown
# SERIES: <Initiativen-Name> (`RUN-1` .. `RUN-<N>`)

- **Ablage:** `docs/misc/runs/<initiative>/`
- **Ausgangs-Commit (`HEAD`):** `<kurzer-hash>`
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-k` wird vor Start von `RUN-(k+1)` bis `LIVING_DOCS` abgeschlossen)*

## 1. Schnitt-Begründung (SRP / Schichten)
- <Warum diese Zerlegung gewählt wurde: z. B. unabhängige Scopes oder Schicht 1 Fundament vor Schicht 2 Erweiterung.>

## 2. Zyklus-Fahrplan
| Run | Scope / Schicht | Abhängigkeit | Status |
| :--- | :--- | :--- | :--- |
| [`RUN-1.md`](./RUN-1.md) | <Fundament / Scope A> | Ausgangs-`HEAD` | `Geplant` / `Aktiv` / `Abgeschlossen` |
| [`RUN-2.md`](./RUN-2.md) | <Aufbau / Scope B> | Stabilisierter Abschluss von `RUN-1` | `Wartend (Klasse 2)` |

## 3. Gemeinsame Leitplanken
- **Klasse-2-Regel:** Wartende Folge-Runs (`RUN-2.md`, ...) bleiben unversioniert und werden nicht in den Commit von `RUN-1` aufgenommen.
- **Triage:** Vor jedem Zyklus `git status --short` gemäß [3-Klassen-Modell](../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen.
````

---

## 5. Qualitäts-Checkliste & Anti-Patterns (`PM5`/`PM7`)

Vor dem Start eines `RUN`-Dokuments kurz abhaken:

* [ ] **Pre-Flight-Konsistenz (`PM7`):** Passen `Knoten-Handbuch` (im Kopf) und `## 1. Ziel` fachlich zusammen?
* [ ] **Kein doppelter `## Auftrag`-Fußblock (`PM7`):** Die maßgebliche Knoten-ID steht genau einmal im Kopfbereich.
* [ ] **Werkzeugneutralität:** Alle kanonischen Pfade verwenden relative Standard-Markdown-Links (keine `@`-Sondersyntax als Protokoll-Voraussetzung).
* [ ] **Zweistufige Referenzen:** `Must-Read` ist minimal; alles Übrige steht unter `On-Demand`.
* [ ] **Ein Scope pro Zyklus:** Keine Vermischung unabhängiger Bugs oder Features in einem Lauf.
* [ ] **Sauberer Lebenszyklus (`PM5`):** Ablage unter `docs/misc/runs/` (durch `DOC_EXCLUDES` entkoppelt); Folge-Runs (`Klasse 2`) niemals im Commit des vorherigen Schritts mitcommitten; nach Abschluss gemäß dem [3-Zustands-Lebenszyklus](./DEV-GUIDE_TGD-Workflow.md#3-ablage---3-zustands-artefakt-lebenszyklus-e2-e4-e5a) bereinigen oder archivieren.

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../README.md)  
[↦ | Core-Dokumentation | ↤](../core/README.md)  
[↦ | Core-Internals | ↤](./core/README.md)  
[↦ | Hintergrund & Essays | ↤](../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | DEV-GUIDE: Berichte, Analysen & Audits (`CUBIE_DOC_FRAME_2`) | ↤](./DEV-GUIDE_Agent-Reports.md)  
[↦ | DEV-GUIDE: `CUBIE_DOC_FRAME_*`-Konventionen für Agenten | ↤](./DEV-GUIDE_DocFrame-Conventions.md)  
[↦ | DEV-GUIDE: Next Steps – `services`-Zweig, Sprint-Aufarbeitung und Audit-Fixes | ↤](./DEV-GUIDE_Next-Steps.md)  
[↦ | DEV-GUIDE: Release-Vorbereitung und sauberer Release | ↤](./DEV-GUIDE_Release-Preparation.md)  
[↦ | DEV-GUIDE: `RUN`-Dokumente & iterative/geschichtete TGD-Zyklen | ↤](./DEV-GUIDE_Run-Documents.md)  
[↦ | DEV-GUIDE: Service-Architektur & strikte Service-Isolation | ↤](./DEV-GUIDE_Services.md)  
[↦ | DEV-GUIDE: TGD-Workflow-Profil für `qb-cubie` | ↤](./DEV-GUIDE_TGD-Workflow.md)  
[↦ | DEV-GUIDE: Bugs dokumentieren (`KNOWN_ISSUES.md`) | ↤](./DEV-GUIDE_Write-down-the-bugs.md)  
[↦ | Styleguide | ↤](./Style-Guide.md)  

</div>
<!-- /qb:frame -->
