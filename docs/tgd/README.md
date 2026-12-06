<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# TGD-Knoten-Handbücher (Modularer Rollen-Baukasten)

![Cubie](../.assets/cubie-logo-written.png)

Universelle, projekt- und plattformunabhängige Handbuch-Reihe für die sechs flexiblen Knoten des Test-Guided Development (TGD) – symmetrisch aufgebaut für Einsteiger, Experten, Menschen und beliebige KI-Agenten.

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

## 1. Warum TGD als modularer Knoten-Baukasten?

Das [TGD-Einstiegshandbuch](../GUIDE_TGD.md) erklärt das **Warum** von Test-Guided Development (Karl Poppers Fallibilismus, Bauprüfer-Analogie, die symmetrischen Querschnitts-Schienen und die kontrollierte Rückwärtstür). Die sechs Knoten-Handbücher in diesem Ordner liefern das dazugehörige **Wie**: keinen starr verdrahteten Ablauf, sondern einen **modularen Baukasten aus klar getrennten Rollen**, die du je nach Aufgabe und Komplexität frei kombinierst.

* **Einfach erklärt (für Einsteiger):** Wie auf einer gut organisierten Baustelle trennt der Baukasten drei Bereiche: **In der Mitte** legt die Prüferin zuerst die Checkliste fest (**`NODE_PHASE_RED`**), dann baut der Handwerker danach (**`NODE_PHASE_GREEN`**) — mit offizieller Rückwärtstür (**`NODE_GREEN_AUDIT`**) bei fehlerhafter Checkliste. **Links** helfen zwei Rollen auf Abruf beim Nachmessen (**`NODE_ANALYSIS`**) und Durchdenken (**`NODE_HYPOTHESIS`**); **rechts** führt **`NODE_LIVING_DOCS`** laufende Protokolle und bringt am Ende alle offiziellen Pläne auf den echten Endstand.
* **Für Experten & KI-Agenten (Hoare-Verträge & plattformunabhängige Übergaben):** Jeder Knoten definiert einen in sich geschlossenen Hoare-Vertrag $\{P\}\ S\ \{Q\}$ mit klaren Vorbedingungen ($P$), harter Schreibgrenze (Allowlist/Denylist), überprüfbaren Meta-QA-Heuristiken, Kantenfall-Regeln und objektiven Abnahmekriterien ($Q$). Weil jeder Knoten nur gegen explizite Artefakte arbeitet und keinerlei Werkzeug- oder Plattform-Sondersyntax voraussetzt, können Menschen und beliebige externe Agenten nahtlos zusammenarbeiten — mit frischem Kontext pro Rollenwechsel gegen *Confirmation Bias*.

> [!NOTE]
> **Situative Skalierung statt starrem Pflichtprogramm:** Für kleine, klar umrissene Aufgaben genügt der schlanke TGD-Kern (`NODE_PHASE_RED` $\to$ `NODE_PHASE_GREEN` $\to$ `NODE_LIVING_DOCS`). Erst bei hoher Komplexität, unklaren Abhängigkeiten oder mehrschrittiger Agenten-Orchestrierung schaltest du `NODE_ANALYSIS` und `NODE_HYPOTHESIS` genau dort dazu, wo sie echten Hebel liefern. `NODE_GREEN_AUDIT` wird nur im Eskalationsfall gebraucht.

---

## 2. Knoten-Topologie (Symmetrischer Kern & zwei Querschnitts-Schienen)

Der TGD-Baukasten gruppiert die sechs Knoten symmetrisch um den **TGD-Kern** (`NODE_PHASE_RED`, `NODE_PHASE_GREEN`, `NODE_GREEN_AUDIT`), flankiert von zwei Querschnitts-Schienen, die bei Bedarf mit jedem Knoten zusammenspielen:

```mermaid
flowchart TB
    TopBus["Dokumentations- & Berichts-Schiene<br/>(bei Bedarf in jedem Knoten)"]
    BotBus["Stützräder-Schiene<br/>(bei Bedarf in jedem Knoten)"]

    subgraph Stuetz["Optionale Stützräder"]
        direction TB
        A["NODE_ANALYSIS"]
        H["NODE_HYPOTHESIS"]
    end

    subgraph Kern["TGD-Kern"]
        direction LR
        Red["NODE_PHASE_RED<br/>Prüfkriterien schärfen & einfrieren"] --> Green["NODE_PHASE_GREEN<br/>Umsetzung unter Freeze"]
        Red <-.->|"Prüf-Reparatur"| Audit["NODE_GREEN_AUDIT<br/>Rückwärtstür"]
        Audit <-.->|"Widerspruch /<br/>REFUTED"| Green
    end

    subgraph Living["NODE_LIVING_DOCS"]
        direction TB
        Docs["Handbücher, Berichte &<br/>Beispiele synchronisieren"]
    end

    TopBus <-.->|"bei Bedarf"| Stuetz
    TopBus <-.->|"bei Bedarf<br/>(Red · Audit · Green)"| Kern
    TopBus === Living

    Stuetz === BotBus
    Kern <-.->|"bei Bedarf<br/>(Red · Audit · Green)"| BotBus
    Living <-.->|"bei Bedarf"| BotBus
```

* **Untere Schiene (`Optionale Stützräder`):** `NODE_ANALYSIS` und `NODE_HYPOTHESIS` sind frei positionierbar — etwa vor `NODE_PHASE_RED` (Ist-Vermessung & Entwurf), direkt nach einem ersten Prüfentwurf (*Post-Red-Kritik*), beim Isolieren unerwarteter Fehlschläge in `NODE_PHASE_GREEN`, als Falsifikations-Disziplin innerhalb von `NODE_GREEN_AUDIT` oder vor größeren Umbauten in `NODE_LIVING_DOCS`.
* **Obere Schiene (`Dokumentations- & Berichts-Schiene`):** In jedem Knoten greifen wir auf Dokumentation zurück und erzeugen bzw. aktualisieren Berichte oder Protokolle (`ANALYSIS*`, `HYPOTHESIS*`, `GREEN_AUDIT`, Run-Notizen). Die **produktiven Handbücher** bleiben in allen anderen Knoten dennoch streng geschützt und werden gebündelt in der Rolle **`NODE_LIVING_DOCS`** gegen den realen Stand synchronisiert.

---

## 3. Die sechs Knoten-Handbücher im Überblick

Jedes Knoten-Handbuch ist so aufgebaut, dass **Einsteiger** (anschauliche Erklärung), **Experten** (epistemologische & methodische Einordnung) und **KI-Agenten** (kompakter Steckbrief, harte Schreibgrenzen, objektive Abnahmekriterien) denselben Text ohne Doppelpflege nutzen können:

<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="router" mode="table" dir="." recursive="false" -->
| Dokument | Inhalt und Geltung |
| :--- | :--- |
| [Knoten: ANALYSIS (Bestandsaufnahme & Ist-Vermessung)](./NODE_ANALYSIS.md) | Rein lesende Bestandsaufnahme (optionales Stützrad 1, in jedem Knoten zuschaltbar): Vermisst den realen Ist-Zustand ($Q_{\text{Ist}}$) gegen das fachliche Ziel ($Q_{\text{Soll}}$) mit überprüfbaren Belegen, ohne Umsetzung, Prüfsystem oder produktive Handbücher zu verändern. |
| [Knoten: HYPOTHESIS (Falsifizierbares Design & Meta-QA)](./NODE_HYPOTHESIS.md) | Falsifizierbarer Entwurf und Meta-QA-Prüfung (optionales Stützrad 2, in jedem Knoten zuschaltbar): Entwickelt konkurrierende Lösungsmodelle, Fehler-/Mutanten-Matrizen und entscheidungsreife Beschlüsse mit Standard-Empfehlungen (Consent-by-Exception) — vor dem Prüfaufbau, zur Prüfkritik oder bei komplexen Weichenstellungen. |
| [Knoten: PHASE_RED (Testaufbau, Gate-Kalibrierung & Test-Freeze)](./NODE_PHASE_RED.md) | Erster Kernknoten von TGD: Übersetzt bestätigte Anforderungen und Fehler-Hypothesen in scharfe, reproduzierbar fehlschlagende Prüfkriterien (z. B. Tests), kalibriert Qualitäts-Wächter und friert das Prüfsystem vor der Umsetzung ein. |
| [Knoten: PHASE_GREEN (Implementierung unter Test-Freeze)](./NODE_PHASE_GREEN.md) | Zweiter Kernknoten von TGD: Setzt die Lösung im Arbeitsergebnis (z. B. Quellcode) unter striktem Freeze des Prüfsystems um und nutzt nur im Ausnahmefall eines unbehebbaren Prüf-Widerspruchs die optionale Rückwärtstür (`NODE_GREEN_AUDIT`). |
| [Knoten: GREEN_AUDIT (Kontrollierter Rücksprung aus Phase Green)](./NODE_GREEN_AUDIT.md) | Optionale Rückwärtstür aus Phase Green (unabhängige Prüf-Reparatur-Rolle): Prüft ein gemeldetes Audit-Protokoll nach einem Kontext-Reset als widerlegbare Hypothese (`AUDIT-REPRO -> AUDIT-VERDICT -> AUDIT-FIX -> AUDIT-CLOSE`) mit eindeutigem Ausgang `RESOLVED` oder `REFUTED`. |
| [Knoten: LIVING_DOCS (Dokumentations-Synchronisation & Hygiene)](./NODE_LIVING_DOCS.md) | Dritter Kernknoten und durchgehende Dokumentations-Ebene von TGD: Synchronisiert produktive Handbücher, ausführbare Beispiele und Übersichten streng nach dem Prinzip *Arbeitsergebnis als Wahrheitsquelle* (*Code as Source of Truth*), verifiziert alle Doku-Gates und schließt den Zyklus sauber ab. |
<!-- /qb:frame -->

---

## 4. Gemeinsame Knoten-Invarianten (gelten in jedem Knoten)

Um Redundanz und Widersprüche zwischen den sechs Handbüchern auszuschließen, sind übergreifende Prozessregeln genau einmal hier zentral festgelegt und werden in jedem Knoten im Abschnitt *Eintritt & Pre-Flight* referenziert.

### 4.1 Pre-Flight-Triage des Arbeitsverzeichnisses (3-Klassen-Modell)

Bevor in irgendeinem Knoten die erste Änderung erfolgt, wird der Status des Arbeitsverzeichnisses (z. B. im Versionierungssystem) geprüft und jede lokale Änderung einer von drei Klassen zugeordnet:

| Klasse im Arbeitsverzeichnis | Typischer Befund | Verbindliche Reaktion |
| :--- | :--- | :--- |
| **Klasse 1: Aktuelles Run-Dokument** | Der laufende Arbeitsauftrag (`RUN`) genau dieses Schritts liegt lokal vor. | **Zulässig:** Kurz im Pre-Flight notieren und unverändert lassen. |
| **Klasse 2: Vorab angelegtes Folge-Run-Dokument** | Ein bereits entworfener Auftrag für einen *späteren* Schritt liegt unversioniert vor. | **Unberührt & getrennt lassen:** Niemals in den Abschluss-Stand des laufenden Knotens aufnehmen; kurz im Abschlussbericht vermerken. |
| **Klasse 3: Fremde Altlast in produktiven Bereichen** | Unerwartete lokale Änderungen an Quellcode, Prüfsystemen oder Handbüchern aus früherer Arbeit. | **Harter Stopp vor Arbeitsbeginn:** Nichts ändern, schmutzigen Zustand sofort an die Orchestrierung melden (Bereinigung/Sicherung vor Knotenstart) oder nur bei ausdrücklicher Freigabe als streng isolierte Baseline aus dem eigenen Diff heraushalten. |

*Hinweis zu automatisch vorgemerkten Run-Dateien:* Werden Run-Dokumente (Klasse 1/2) durch Editoren oder Werkzeuge automatisch für die nächste Übernahme im Versionierungssystem vorgemerkt, müssen sie vor der Übergabe aus der Änderungsmenge gelöst werden bzw. darf ausschließlich die explizite Knoten-Allowlist übernommen werden.

### 4.2 Rollen-, Kontext- & Run-Disziplin

1. **Frischer Kontext & Anti-Doppel-Lese-Regel:** Zwischen zwei Knoten (insbesondere vor `NODE_GREEN_AUDIT` und `NODE_LIVING_DOCS`) wird der Arbeits- bzw. Gesprächskontext geleert; alle relevanten Fakten fließen über explizite Artefakte statt implizites Erinnerungswissen. In der Orchestrierung liest die Planung nur den notwendigen Scope-Kontext — die fachliche Tiefenanalyse erfolgt erst im frischen Knoten-Kontext.
2. **Widerspruchsprüfung & *Consent-by-Exception*:**
   * Stimmen die angegebene Knoten-Rolle und das fachliche Ziel im Run-Dokument nicht überein (etwa ein Prüfaufbau-Ziel in einem Umsetzungs-Lauf), **stoppt der Knoten vor der ersten Änderung** und meldet die Inkonsistenz zurück.
   * Offene Entscheidungsfragen (`E1..En`) aus einer vorgelagerten `HYPOTHESIS`-Phase tragen dort stets eine eindeutig markierte **Standard-Empfehlung**. Im nächsten Schritt genügt daher das explizite Signal **`EMPFEHLUNGEN: ALLE`** samt eventuellen konkreten Abweichungen (*Consent-by-Exception*), statt jede Option erneut abschreiben zu müssen. Erst wenn bei offenen Alternativen weder `EMPFEHLUNGEN: ALLE` noch Einzelentscheidungen vorliegen (etwa bei einem ungebundenen, mehrdeutigen „Ok.“), wird vor Arbeitsbeginn kurz nachgefragt.
3. **Schlanke, plattformunabhängige Run-Dokumente (`RUN`):** Da alle stabilen Prozessregeln in den Knoten-Handbüchern stehen, bleibt ein Run-Dokument minimal und werkzeugneutral (Standard-Markdown-Links statt Sondersyntax) und umfasst nur das Laufzeit-Delta: Knoten-Verweis und Lauf-Kennung, 1–2 Sätze Ziel, Kontext-Delta, Freigabe (`EMPFEHLUNGEN: ALLE` plus eventuelle Abweichungen), zweistufige Referenzliste (**`Must-Read`** vs. **`On-Demand`**) sowie das Ziel-Artefakt.
4. **Zyklus-Zuschnitt nach SRP (Iterative & geschichtete Zyklen):**
   * **Ein kohärenter Scope pro Zyklus:** Fachlich unabhängige Bugs oder Features werden nicht in einem Monolith-Lauf gemischt, sondern als **iterative TGD-Zyklen** (`RUN-1`, `RUN-2`, ...) nacheinander abgeschlossen. Größere Vorhaben schneiden **geschichtete Zyklen** (erst Fundament-Schicht bis `NODE_LIVING_DOCS` stabilisieren, dann Folge-Schicht auf dem verifizierten Stand aufsetzen).
   * **Sequenzialität im selben Working Tree:** Schreibende Läufe im selben Arbeitsverzeichnis laufen streng sequenziell (andernfalls greift Klasse 3 der Pre-Flight-Triage); Parallelität setzt isolierte Workspaces/Branches voraus.
   * **Praxisleitfaden & Kopiervorlagen:** [`DEV-GUIDE: RUN-Dokumente & iterative/geschichtete TGD-Zyklen`](../dev/DEV-GUIDE_Run-Documents.md).

### 4.3 Allgemeiner 3-Zustands-Lebenszyklus temporärer Artefakte

Run-Dokumente, Analyse-/Hypothesenberichte, Ausführungsprotokolle und Audit-Dateien durchlaufen einen geordneten Lebenszyklus, damit sie während eines Durchlaufs maximale Orientierung bieten, danach aber keine dauerhaften Dateileichen in produktiven Ordnern hinterlassen:

| Artefakt-Kategorie | Zustand 1: Aktiv (während des Laufs) | Zustand 2: Nach Zyklus-Abschluss (*Archiviert* oder *Bereinigt*) | Hygiene-Invariante |
| :--- | :--- | :--- | :--- |
| **Run-Dokumente (`RUN`)** | Leichtgewichtig in einem von der Produkt-Dokumentation entkoppelten Lauf-Bereich (Dokumentrahmen rein optional). | Nach Abschluss bereinigen (die Historie des Versionierungssystems bewahrt den Verlauf) oder bei Studien gebündelt archivieren. | Folge-Runs niemals im Commit des vorherigen Knotens mitaufnehmen. |
| **Analyse- & Hypothesenberichte** | Als verbindliche Handoff-Anker des laufenden Durchlaufs (mit Herkunfts- und Verifikationsangaben). | Bei dauerhaftem Grundlagen- oder Architekturwert ins Archiv verschieben; bei reinen Detail-Sprints nach Abschluss entfernen. | Keine dauerhafte visuelle Konkurrenz zu langlebigen Anwender- und Fach-Handbüchern. |
| **Audit-Protokoll (`GREEN_AUDIT`)** | Genau eine eindeutige Audit-Datei im Prüf-Bereich (**Single-Active-Signal-Invariante**). | Bei `REFUTED` zwingend als Eingabe für `NODE_PHASE_GREEN` erhalten; nach `RESOLVED` und grünem `NODE_LIVING_DOCS` als nachgelagerte Abschluss-Hygiene archivieren oder entfernen. | **Klare Rollentrennung:** `NODE_LIVING_DOCS` behält die ausnahmefreie Schreibgrenze; das Aufräumen abgeschlossener Audit-Dateien erfolgt nachgelagert durch die Orchestrierung. |

### 4.4 Nachvollziehbarkeit, Resilienz & Evidenz-Schranken

1. **Atomare Knoten-Übergänge (*Verifiability*):** Jeder abgeschlossene produktive Knoten erzeugt genau einen eigenen, schreibgrenzen-reinen Stand (Checkpoint) im Versionierungssystem — kein Zusammenfassen über Phasengrenzen hinweg —, damit Phasenreinheit unabhängig von externen Gesprächsprotokollen prüfbar bleibt.
2. **Kompakte Entscheidungsprotokolle (*Decision Records*):** Vorgelagerte Scope-Schnitte, verworfene Alternativen und Übergabe-Entscheidungen werden knapp (wenige Zeilen) direkt im Auftrag, Bericht oder Checkpoint-Vermerk festgehalten.
3. **Geplante Zyklus-Pausen & Wiederaufnahme (*Run-Interrupt-Prevention*):** Bei absehbaren Ressourcen-, Zeit- oder Budget-Grenzen wird eine Serie gezielt an einer abgeschlossenen Zyklus-Grenze auf sauberem Ausgangsstand pausiert und über einen kompakten Fortsetzungs-Auftrag wiederaufgenommen — niemals mitten im laufenden Knoten.
4. **Ehrlichkeits- & Evidenz-Schranke:** Fehler, die in der aktuellen Arbeitsumgebung nicht reproduzierbar sind, werden diagnostisch abgesichert und mit offenem Vorbehalt dokumentiert statt spekulativ geändert. Rein probabilistische oder heuristische Analysen ohne deterministisches Prüf-Gate gelten ausdrücklich als widerlegbare Arbeitshypothesen und trennen beobachtete Fakten strikt von Deutungen.

---

## 5. Konkrete Projekt-Anbindung & Weiterführendes

Die Handbücher unter `docs/tgd/` sind bewusst **projekt-, werkzeug- und perspektivisch domänenneutral** gehalten, damit sich ihre Prinzipien ohne Plattform-Abhängigkeit auf beliebige Vorhaben übertragen lassen.

* **Konkretes Projekt-Profil für `qb-cubie`:** Sämtliche projektspezifischen Pfade, Prüfkommandos, aktive Stil-Gates, die konkrete Minimal-Run-Vorlage (`RUN-*.md`), konkrete Ablagepfade sowie das Prozess-Mutanten-Mapping (`PM1`–`PM8`) sind zentral im technischen Dev-Guide [`DEV-GUIDE: TGD-Workflow-Profil für qb-cubie`](../dev/DEV-GUIDE_TGD-Workflow.md) gebündelt.
* **Epistemologie & Einstieg in TGD:** Grundlagen, Bauprüfer-Analogie und den exemplarischen Fünf-Schritte-Überblick findest du im [TGD-Handbuch](../GUIDE_TGD.md).

<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="foot" -->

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
[↦ | Entwicklerdokumentation | ↤](../dev/README.md)  
[↦ | Core-Internals | ↤](../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | Knoten: ANALYSIS (Bestandsaufnahme & Ist-Vermessung) | ↤](./NODE_ANALYSIS.md)  
[↦ | Knoten: HYPOTHESIS (Falsifizierbares Design & Meta-QA) | ↤](./NODE_HYPOTHESIS.md)  
[↦ | Knoten: PHASE_RED (Testaufbau, Gate-Kalibrierung & Test-Freeze) | ↤](./NODE_PHASE_RED.md)  
[↦ | Knoten: PHASE_GREEN (Implementierung unter Test-Freeze) | ↤](./NODE_PHASE_GREEN.md)  
[↦ | Knoten: GREEN_AUDIT (Kontrollierter Rücksprung aus Phase Green) | ↤](./NODE_GREEN_AUDIT.md)  
[↦ | Knoten: LIVING_DOCS (Dokumentations-Synchronisation & Hygiene) | ↤](./NODE_LIVING_DOCS.md)  

</div>
<!-- /qb:frame -->