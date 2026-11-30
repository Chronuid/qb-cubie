# RUN-10: Empirische TGD-Fallstudien und Prozessbewährung (v0.1.4)

- **Knoten-Handbuch:** [NODE_ANALYSIS.md](../../tgd/NODE_ANALYSIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Berichts-Konventionen:** [DEV-GUIDE_Agent-Reports.md](../../dev/DEV-GUIDE_Agent-Reports.md)
- **Run / Zyklus:** `tgd-case-studies-0.1.4` (Ablage: `docs/misc/runs/RUN-10.md`)
- **Ausgangs-Commit (`HEAD -> main`):** `340d5584` (`Tried RUN-9, new CODEX-ANALYSIS within the lake.`)
- **Ziel-Artefakt:** `docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md`
- **Herkunft:** Mensch (Rawrrr :3) + ChatGPT-Web-Konversation (Kostenlose Version - Modell: unbekannt, Reasoning-Effort: Unbekannt)
- **Ausführungsauftrag für:** Codex / GPT-6-Luna / High (tatsächliche Laufzeit-Metadaten im Ergebnis verifizieren)

---

Human Note: Hab den Auftrag nicht ganz durchgelesen, aber beim Überfliegen dachte ich mir, ich weise mal darauf hin, dass es sinnvoll wäre alle SUMMARIES zu lesen. Und generell alle Artefakte. Und wenn du irgendwas überprüfen willst, was sich GPT in der ChatGPT Web-App ausgedacht hast, müsstest du wahrscheinlich eine forensische Git-Analyse durchführen.

---

## 1. Ziel und Scope

Erstelle eine rein lesende, evidenzbasierte empirische Fallstudienanalyse der tatsächlichen TGD-Entwicklungsabläufe von `qb-cubie`.

Ziel ist es, die dokumentierten Prozessregeln und Architekturannahmen anhand ausgewählter realer Entwicklungszyklen zu untersuchen:

- Wie wurden die TGD-Knoten tatsächlich eingesetzt?
- Wie funktionierten Rollenwechsel, Kontextwechsel und Artefaktübergaben?
- Wurden die vorgesehenen Schreibgrenzen und Freeze-Regeln eingehalten?
- Welche Funktion erfüllte `GREEN_AUDIT` in tatsächlichen Konfliktfällen?
- Welche Prozessreibung, Nacharbeit oder Orchestrierungsprobleme sind dokumentiert?
- Welche Aussagen über die Wirksamkeit des TGD-Modells lassen sich aus den verfügbaren Artefakten tatsächlich ableiten?

Die Untersuchung ergänzt `ANALYSIS_GUTACHTEN_0.1.4.md`.

Sie soll ausdrücklich **keine zweite allgemeine TGD-Architekturbeschreibung** und kein neues Gesamtgutachten erstellen.

Der Schwerpunkt liegt auf empirischen Beobachtungen und nachvollziehbaren Fallstudien.

## 2. Methodische Leitlinien

### 2.1 Erkenntnisebenen

Trenne konsequent:

- **Ist:** Direkt belegte Ereignisse, Commit-Verläufe, Dateiänderungen, dokumentierte Übergaben und tatsächliche Prüfergebnisse.
- **Hypothese:** Plausible Erklärungen für beobachtete Prozesswirkungen oder wiederkehrende Reibungspunkte.
- **Gegenhypothese:** Alternative Erklärungen, die eine vorschnelle positive oder negative Bewertung verhindern.
- **Evidenzlücke:** Fehlende Informationen, die nicht aus Git-Historie, Run-Dokumenten oder Berichten rekonstruiert werden können.

Ein dokumentierter Prozessvertrag ist noch kein Beleg dafür, dass ein realer Entwicklungszyklus ihn eingehalten hat.

Eine erfolgreiche Umsetzung in einem einzelnen Zyklus ist noch kein allgemeiner Wirksamkeitsnachweis.

Commit-Reihenfolgen sind Indizien für den Arbeitsablauf, aber kein automatischer Beweis für tatsächliche Agentenidentität, Kontextwechsel oder Autorenschaft.

### 2.2 Fallstudienprinzip

Untersuche die ausgewählten Läufe jeweils als eigenständige Untersuchungseinheiten.

Versuche nicht, aus unvollständigen Aufzeichnungen eine lückenlose Geschichte zu konstruieren.

Für jede Fallstudie müssen mindestens folgende Informationen nachvollziehbar sein:

1. Ausgangsstand und Auftrag.
2. Tatsächlich dokumentierte Knotenabfolge.
3. Beteiligte Akteure, soweit belegt.
4. Übergebene Artefakte und deren Funktion.
5. Schreibgrenzen und beobachtete Änderungen.
6. Verifikation und tatsächliche Prüfergebnisse.
7. Abweichungen, Reibungspunkte und offene Fragen.
8. Grenzen der Aussagekraft.

Fehlende Informationen sind ausdrücklich als Evidenzlücken zu dokumentieren.

## 3. Untersuchungsbereiche

### 3.1 Historischer Entwicklungskontext

Nutze [`ANALYSIS_TGD-EXPERIMENTS.md`](../lake/ANALYSIS_TGD-EXPERIMENTS.md) als historische Ausgangsbasis.

Die dort untersuchte Entwicklung von v0.0.3 bis v0.1.1 soll nicht erneut vollständig analysiert werden.

Überprüfe stattdessen, welche dort erkennbaren Entwicklungsmuster für die Einordnung der späteren Fallstudien relevant sind.

Achte insbesondere auf:

- Entwicklung von informellen Test-First-Abläufen zu expliziten TGD-Knoten.
- Übergang von umfangreichen Agentenaufträgen zu schlanken RUN-Dokumenten.
- Entwicklung der `GREEN_AUDIT`-Rückwärtstür.
- Einführung expliziter Schreibgrenzen und Artefaktübergaben.
- Beobachtete Prozessreibungen und daraus entstandene strukturelle Änderungen.

Unterscheide historische Beobachtungen von nachträglich formulierten Prozessregeln.

### 3.2 Fallstudie A: Voll-autonomer Orchestrierungszyklus

**Pflichtfall:** [`orchestrator_attempt_2/RUN-1_SUMMARY.md`](./orchestrator_attempt_2/RUN-1_SUMMARY.md)

Berücksichtige dazu:

- [`RUN-1.md`](./orchestrator_attempt_2/RUN-1.md)
- [`HYPOTHESIS_BUG-008_BUG-009.md`](./orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md)
- [`GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md`](../lake/GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md)
- Relevante Git-Commits und Diffs.

Untersuche den vollständigen dokumentierten Zyklus:

`HYPOTHESIS → PHASE_RED → PHASE_GREEN → GREEN_AUDIT (RESOLVED) → LIVING_DOCS → E5a`

Besondere Untersuchungsfragen:

1. Wie wurden die einzelnen Knoten voneinander abgegrenzt?
2. Welche Rolle spielten frische Kontexte und explizite Artefaktübergaben?
3. Wie wurden die Schreibgrenzen tatsächlich kontrolliert?
4. Warum wurde `GREEN_AUDIT` ausgelöst?
5. Wie wurde der Widerspruch unabhängig reproduziert und bewertet?
6. Wurden Assertions oder eingefrorene Prüfverträge verändert?
7. Welche konkreten Nachweise existieren für den erfolgreichen Abschluss?
8. Welche Reibungspunkte wurden erst während des praktischen Ablaufs sichtbar?

**Besondere kritische Fragestellung:**

Der Zyklus behandelte `BUG-008` und `BUG-009` gemeinsam, obwohl es sich um unterschiedliche technische Bereiche handelte.

Untersuche, ob und inwiefern diese Scope-Kombination den später formulierten SRP-Grundsätzen für RUN-Zyklen widerspricht oder ob es sachliche Gründe für die gemeinsame Orchestrierung gab.

Leite daraus keine nachträgliche pauschale Bewertung ab. Stelle die tatsächlichen Vor- und Nachteile gegenüber.

### 3.3 Fallstudie B: Diagnose- und Verifikationszyklus unter Windows

**Pflichtfall:** [`orchestrator_attempt_2/RUN-4_SUMMARY.md`](./orchestrator_attempt_2/RUN-4_SUMMARY.md)

Berücksichtige dazu:

- [`RUN-4.md`](./orchestrator_attempt_2/RUN-4.md)
- [`ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md`](./orchestrator_attempt_2/ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md)
- Relevante CI-Daten und Commit-Diffs.

Untersuche insbesondere:

1. Wie wurden Diagnose und Implementierung voneinander getrennt?
2. Weshalb wurde auf spekulative Produktionscodeänderungen verzichtet?
3. Wie wurden zunächst fehlende oder unzureichende Fehlerdiagnosen reproduzierbar gemacht?
4. Welche konkreten Regressionstests wurden erstellt?
5. Wie wurde die Schreibgrenze zwischen Tests, Produktionscode und Dokumentation eingehalten?
6. Welche Aussagekraft hatten die lokalen Prüfergebnisse?
7. Welche Bestätigung blieb der externen Windows-CI vorbehalten?

Dieser Fall ist besonders relevant für die Frage, wie ein Entwicklungsprozess mit unvollständiger Plattform-Evidenz und begrenzten Möglichkeiten zur Fehlerreproduktion umgehen sollte.

Bewerte ausdrücklich auch den dokumentierten Verzicht auf eine nicht ausreichend begründete Korrektur.

### 3.4 Fallstudie C: Entwicklung der RUN-Dokument-Konventionen

**Pflichtfall:** [`RUN-7.md`](./RUN-7.md)

Untersuche die Entwicklung von `DEV-GUIDE_Run-Documents.md` und die Einbindung iterativer und geschichteter TGD-Zyklen.

Vergleiche:

- Ursprünglichen Auftrag und Ausgangsproblem.
- Die darin beschriebenen Schwierigkeiten bei Orchestrierung und Kontextverbrauch.
- Die tatsächlich entstandenen Dokumentationsänderungen.
- Die Entwicklung der Trennung zwischen Pflicht-Eingaben und On-Demand-Referenzen.
- Die Abgrenzung von RUN-Dokumenten und allgemeinen Knoten-Handbüchern.
- Die Einführung sequenzieller beziehungsweise geschichteter Entwicklungszyklen.

Prüfe anhand der Git-Historie und der aktuellen Dateien, welche Anforderungen des RUN tatsächlich umgesetzt wurden.

**Wichtig:** Das Vorhandensein eines RUN-Auftrags allein beweist keine vollständige Ausführung. Fehlende Abschluss- oder Prüfnachweise sind ausdrücklich auszuweisen.

Untersuche zudem, ob die neuen Konventionen auf reale, zuvor beobachtete Probleme zurückgehen oder ob einzelne Regeln eher vorsorgliche Designentscheidungen darstellen.

### 3.5 Fallstudie D: Fokussierter Windows-Wheel-Zyklus

**Pflichtfall:** [`RUN-8.md`](./RUN-8.md)

Untersuche den gezielten Fehlerfall, bei dem ein Benchmark-Unterprozess unter Windows den Basis-Python-Interpreter statt des aktiven Venv-Interpreters verwendete.

Prüfe:

1. Ursprüngliches Fehlerbild und Diagnosegrundlage.
2. Abgrenzung des tatsächlichen Scopes.
3. Geplante und realisierte Regressionstests.
4. Tatsächliche Änderungen in den betroffenen Dateien.
5. Verhältnis zwischen lokal nachgewiesener Korrektur und externer CI-Bestätigung.
6. Dokumentations- und Statusanpassungen.

Verknüpfe die Untersuchung mit den späteren Befunden aus `ANALYSIS_GUTACHTEN_0.1.4.md`, soweit diese denselben Fehler- und CI-Komplex betreffen.

Auch hier gilt: RUN-Auftrag, tatsächliche Implementierung und nachgewiesene erfolgreiche Ausführung müssen voneinander getrennt bleiben.

### 3.6 Fallstudie E: Analysezyklus für Version 0.1.4

**Pflichtfall:** [`RUN-9.md`](./RUN-9.md)

Berücksichtige insbesondere:

- [`ANALYSIS_GUTACHTEN_0.1.4.md`](../lake/ANALYSIS_GUTACHTEN_0.1.4.md)
- Vorgängergutachten `GUTACHTEN.md`
- Git-Historie zwischen dem im RUN genannten Ausgangsstand, Release-Tag und aktuellem HEAD.

Untersuche den Ablauf eines rein lesenden Analysezyklus:

1. Trennung von technischer Bestandsaufnahme und anschließendem Deep Research.
2. Einhaltung der Schreibgrenzen.
3. Umfang und Qualität der Provenance-Angaben.
4. Nachvollziehbarkeit der verwendeten Quellen.
5. Trennung zwischen Repository-Fakten und extern nicht verifizierten Aussagen.
6. Dokumentierte Prüfkommandos und tatsächliche Resultate.
7. Qualität der abschließenden Forschungsfragen und Übergabe an den nächsten Untersuchungsschritt.

Dieser Fall dient zugleich zur Bewertung, wie gut sich ein komplexer Analyseauftrag in einen eigenständigen, später weiterverwendbaren Bericht überführen lässt.

## 4. Vergleichende Auswertung

Erstelle nach den Einzelfallstudien eine vergleichende Auswertung.

### 4.1 Vergleichsmatrix

Verwende mindestens folgende Dimensionen:

| Dimension | Fall A | Fall B | Fall C | Fall D | Fall E |
|---|---|---|---|---|---|
| Auftragsklarheit | | | | | |
| Scope-Abgrenzung | | | | | |
| Knotenabfolge | | | | | |
| Artefaktübergaben | | | | | |
| Kontextdisziplin | | | | | |
| Schreibgrenzen | | | | | |
| Audit-Verwendung | | | | | |
| Verifikationsnachweise | | | | | |
| Provenance | | | | | |
| Dokumentierte Reibung | | | | | |
| Evidenzqualität | | | | | |

Verwende keine künstlichen Punktwerte, Ranglisten oder Prozentbewertungen, wenn dafür keine belastbare Messmethode existiert.

Kennzeichne stattdessen die Qualität der Belege und die Grenzen jeder Einschätzung.

### 4.2 Wiederkehrende Muster

Untersuche, welche der folgenden Eigenschaften durch mehrere unabhängige Fälle gestützt werden:

- Klare Scope-Abgrenzung reduziert unnötige Kopplung.
- Frische Kontexte und explizite Artefaktübergaben unterstützen die Rollentrennung.
- Schreibgrenzen lassen sich durch Git-Diffs und Prüfprotokolle nachvollziehbarer kontrollieren.
- `GREEN_AUDIT` kann als kontrollierter Rückführungsmechanismus für widersprüchliche Prüfergebnisse dienen.
- Schlanke RUN-Dokumente reduzieren redundante Kontextaufnahme.
- Iterative und geschichtete Zyklen ermöglichen eine bessere Stabilisierung größerer Vorhaben.
- Ein expliziter Verzicht auf unbelegte Änderungen kann ein Qualitätsmerkmal sein.
- Dokumentierte Prozessregeln sind nicht automatisch technisch durchsetzbare Regeln.

Jede Aussage benötigt konkrete Fallbelege.

Unterscheide zwischen:

- Einmaliger Beobachtung.
- Wiederkehrendem Muster.
- Plausibler, aber noch unbestätigter Hypothese.

### 4.3 Gegenbefunde und alternative Erklärungen

Suche gezielt nach Beobachtungen, die eine positive Interpretation des TGD-Modells relativieren könnten.

Beispiele:

- Zusätzliche Dokumentation verursacht selbst erheblichen Kontext- und Pflegeaufwand.
- Mehrere getrennte Agentenkontexte erzeugen Übergabeverluste.
- Schreibgrenzen werden dokumentiert, aber nicht technisch erzwungen.
- Ein formal abgeschlossener Zyklus kann verbleibende externe Verifikationspunkte besitzen.
- Erfolgreiche Einzelfälle sagen wenig über die Skalierbarkeit des Prozesses aus.
- Die historische Git-Historie bildet nicht alle menschlichen Eingriffe und verworfenen Zwischenversuche ab.

Ebenso sind mögliche negative Interpretationen kritisch zu prüfen. Ein zusätzlicher Prozessschritt ist nicht automatisch ineffizient, und eine nicht automatisierte Regel ist nicht automatisch nutzlos.

## 5. Empirische Grenzen und Kennzahlen

Erfasse quantitative Angaben ausschließlich dann, wenn sie direkt in den untersuchten Artefakten belegt sind.

Mögliche Kennzahlen sind:

- Anzahl dokumentierter Knoten und Übergänge.
- Anzahl der tatsächlich nachgewiesenen Zwischen-Commits.
- Anzahl dokumentierter Audit-Ereignisse und deren Ausgang.
- Tatsächlich protokollierte Testresultate.
- Dokumentierte Wiederholungen und fehlgeschlagene Prüfungen.
- Tatsächlich protokollierte Laufzeiten, sofern vorhanden.
- Umfang dokumentierter Scope- oder Schreibgrenzenverletzungen.

Folgende Aussagen dürfen nicht ohne Beleg getroffen werden:

- Durchschnittlicher Tokenverbrauch eines TGD-Zyklus.
- Tatsächliche Kostenersparnis durch Kontextwechsel.
- Allgemeine Fehlerreduktion durch TGD.
- Prozentuale Autonomie eines Agenten.
- Allgemeine Produktivitätssteigerung.
- Kausaler Zusammenhang zwischen Prozessregeln und Softwarequalität.

Nicht dokumentierte Werte sind als Evidenzlücken zu führen.

## 6. Deep-Research-Übergabe

Erstelle einen eigenständigen Abschnitt, der die empirischen Fallstudien mit den bereits in `ANALYSIS_GUTACHTEN_0.1.4.md` formulierten Forschungsfragen verbindet.

Beantworte insbesondere:

1. Welche Eigenschaften des TGD-Prozesses werden durch reale Entwicklungsabläufe mehrfach gestützt?
2. Welche Eigenschaften sind lediglich dokumentierte Designabsichten?
3. Welche Prozessprobleme wurden durch konkrete Veränderungen im Workflow adressiert?
4. Welche Prozesswirkungen sind plausibel, aber empirisch noch nicht belegt?
5. Welche Beobachtungen sollten durch externe Software-Engineering-Forschung eingeordnet werden?
6. Welche Fragen benötigen künftig eigene Messdaten statt weiterer Dokumentation?

Ergänze bei Bedarf gezielte Forschungsfragen zu:

- Wirksamkeit expliziter Rollen- und Schreibgrenzen.
- Nutzen unabhängiger Review- und Audit-Rückführungen.
- Kosten und Nutzen expliziter Agentenübergaben.
- Kontext- und Informationsverlust zwischen getrennten Agentenläufen.
- Aufwand-Nutzen-Verhältnis modularer Prozessmodelle.
- Aussagekraft historischer Git- und Provenance-Daten für agentische Entwicklungsprozesse.

Die bereits in Abschnitt 10.4 von `ANALYSIS_GUTACHTEN_0.1.4.md` enthaltenen fünf Forschungsfelder bleiben maßgeblich.

Die neue Analyse soll sie durch konkrete empirische Beobachtungen ergänzen, nicht unnötig neue Forschungsthemen erzeugen.

**Keine externe Recherche in diesem Run.** Die wissenschaftliche Einordnung erfolgt anschließend in der separaten Deep-Research-Untersuchung.

## 7. Anforderungen an den Analysebericht

Erstelle ausschließlich:

`docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md`

Der Bericht muss einen vollständigen `CUBIE_DOC_FRAME_2`-Provenance-Header enthalten.

Erforderliche Angaben:

- Plattform / Umgebung.
- Modell.
- Reasoning-Effort.
- Analysedatum.
- Synthesebasis.
- Paketversion, Branch und tatsächlicher HEAD.
- Tatsächlich untersuchte RUN-Dateien, Abschlussberichte und Commit-Referenzen.

Die Modell- und Laufzeitangaben müssen anhand der tatsächlich verfügbaren Metadaten eingetragen werden. Nicht verifizierbare Angaben sind als unbekannt zu kennzeichnen.

Empfohlene Berichtsstruktur:

1. Kurzfassung (Executive Summary).
2. Prüfstand und Methodik.
3. Historischer Entwicklungskontext.
4. Fallstudie A — Voll-autonomer Orchestrierungszyklus.
5. Fallstudie B — Diagnose- und Verifikationszyklus.
6. Fallstudie C — RUN-Dokument-Konventionen.
7. Fallstudie D — Windows-Wheel-Zyklus.
8. Fallstudie E — Analysezyklus 0.1.4.
9. Vergleichende Auswertung.
10. Wiederkehrende Muster und Gegenbefunde.
11. Risiken und Evidenzlücken.
12. Deep-Research-Übergabe.
13. Threads of Validity / Gültigkeitsgrenzen.
14. Quellen und Provenance.

Kennzeichne relevante Befunde mit `[BLOCKER]`, `[RISIKO]`, `[ABWEICHUNG]` oder `[HINWEIS]`, soweit zutreffend.

Verwende konkrete relative Dateipfade, Zeilennummern, Commit-Hashes und nachvollziehbare Belege.

Übernimm keine unbelegten Behauptungen aus älteren Analyseberichten, ohne ihre ursprüngliche Evidenz zu prüfen.

## 8. Schreibgrenzen und Arbeitsdisziplin

**Erlaubtes Schreibziel (Allowlist):**

- Ausschließlich `docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md`.

**Eingefrorene Bereiche (Denylist):**

- `src/`
- `tests/`
- `scripts/`
- `.github/workflows/`
- Bestehende produktive Handbücher unter `docs/`
- `README.md`
- `CHANGELOG.md`
- `KNOWN_ISSUES.md`
- `CI_PLATFORM_STATUS.md`
- `GUTACHTEN.md`
- `ANALYSIS_GUTACHTEN_0.1.4.md`
- `ANALYSIS_TGD-EXPERIMENTS.md`
- Alle vorhandenen RUN-, Hypothesen-, Audit- und Archivdokumente.

`RUN-10.md` selbst bleibt während des gesamten Laufs unverändert.

Falls das designierte Analyseziel bereits existiert, überschreibe es nicht stillschweigend. Melde den Konflikt und stoppe vor dem Schreiben.

**Git- und Ausführungsregeln:**

- Rein lesende Repository- und Git-Analyse.
- Keine Implementierungsarbeiten.
- Keine Test- oder Workflowänderungen.
- Keine Installation oder Aktualisierung von Abhängigkeiten.
- Keine externen Recherchen.
- Keine Commits.
- Kein `git push`.
- Keine Branch- oder Tag-Änderungen.
- Keine Bereinigung fremder Arbeitsverzeichnis-Artefakte.

Vor Beginn muss `git status --short` gemäß dem 3-Klassen-Modell aus `docs/tgd/README.md` geprüft werden.

Bei unerwarteten Klasse-3-Änderungen gilt der harte Stopp.

## 9. Verifikation und Abnahme

Für den fertigen Analysebericht sind die vorgesehenen Dokumentationsprüfungen durchzuführen.

**DocFrame-Update zweimal ausführen:**

```bash
qb-cubie docframe update docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md
qb-cubie docframe update docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md
```

Der zweite Lauf muss idempotent sein (`Updated 0 file(s)`).

**DocFrame-Prüfung:**

```bash
qb-cubie docframe check docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md --format text
```

**DocEnsurance-Prüfung:**

```bash
qb-cubie docensurance check docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md --format text
```

Fehlende Voraussetzungen dürfen nicht durch Installation oder Änderung der Entwicklungsumgebung behoben werden. Nicht ausführbare Prüfungen mitsamt dem Grund dokumentieren.

Keine vollständige Testsuite ausführen. Die Untersuchung ist rein lesend; die Verifikation betrifft das neu erstellte Berichtsartefakt.

Abschließend die Schreibgrenzen kontrollieren:

```bash
git status --short
git diff --name-only
```

Erwartet werden keine Änderungen an den eingefrorenen Bereichen.

## 10. Abschluss und Übergabe

Der Run gilt als abgeschlossen, wenn:

- Alle fünf vorgesehenen Fallstudien anhand verfügbarer Artefakte untersucht wurden.
- Der tatsächliche Status jeder Fallstudie nachvollziehbar ist.
- Dokumentierte Prozessregeln von real beobachtetem Verhalten getrennt sind.
- Wiederkehrende Muster durch mehr als einen konkreten Beleg gestützt werden.
- Gegenbefunde und alternative Erklärungen berücksichtigt sind.
- Fehlende Messwerte und Provenance-Informationen als Evidenzlücken ausgewiesen sind.
- Die vergleichende Auswertung vorliegt.
- Die Deep-Research-Übergabe konkrete, entscheidungsreife Forschungsfragen enthält.
- Der Analysebericht die vorgesehenen Dokumentationsprüfungen bestanden hat oder nicht ausführbare Prüfungen transparent protokolliert sind.
- Keine Änderungen außerhalb des erlaubten Schreibziels entstanden sind.

**Abschließende Übergabe:**

Der fertige Bericht soll zusammen mit `ANALYSIS_GUTACHTEN_0.1.4.md` und dem historischen `GUTACHTEN.md` als Grundlage für die nächste separate Deep-Research-Untersuchung dienen.

Es wird ausdrücklich noch kein neues `GUTACHTEN.md` erstellt.

Die externe Untersuchung soll danach Repository-Evidenz, empirische Fallstudien und wissenschaftliche Erkenntnisse zusammenführen, ohne eine dieser Erkenntnisebenen mit einer anderen zu verwechseln.