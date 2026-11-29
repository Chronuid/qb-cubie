# RUN-9: Repository-Bestandsaufnahme als Grundlage für das neue Gutachten (`NODE_ANALYSIS`)

- **Knoten-Handbuch:** [NODE_ANALYSIS.md](../../tgd/NODE_ANALYSIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Berichts-Konventionen:** [DEV-GUIDE_Agent-Reports.md](../../dev/DEV-GUIDE_Agent-Reports.md)
- **Run / Zyklus:** `RUN-9` (Ablage: `docs/misc/runs/RUN-9.md`)
- **Ausgangs-Commit (`HEAD -> main`):** `265bded5 ` (Tried qb-cubie in windows, added a quickstart-guide for windows.)
- **Ziel-Artefakt:** `docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md`
- **Herkunft:** Mensch (:3) + ChatGPT-Web-Konversation (Modell: unbekannt, kostenlose Version | Reasoning-Effort: unbekannt, kostenlose Version).
- **Ausführungsauftrag für:** Codex / GPT-6-Luna / High (tatsächliche Laufzeit-Metadaten im Ergebnis verifizieren).

## 1. Ziel (Scope dieses Schritts)

Führe eine rein lesende, evidenzbasierte Repository-Bestandsaufnahme von `qb-cubie` durch. Ziel ist ein belastbarer technischer Analysebericht als Grundlage für ein neues `GUTACHTEN.md` zum aktuellen Entwicklungsstand (Version `0.1.4`).

Untersuche insbesondere die Weiterentwicklung des TGD-Prozessmodells, seine konkrete Umsetzung im Repository, die relevanten Qualitäts- und Dokumentationsmechanismen sowie die Veränderungen gegenüber dem letzten Gutachten vom 28. November 2026 (Version `0.1.3`).

**Wichtig: Dieser Run erstellt ausschließlich die technische Analyse und bereitet die externe Deep-Research-Untersuchung vor. Er schreibt ausdrücklich noch kein neues Gutachten und führt keine Implementierungsarbeiten durch.**

## 2. Kontext-Delta

### Ausgangspunkt

Das vorhandene [`GUTACHTEN.md`](../../../GUTACHTEN.md) bewertet den Stand vom 28. November 2026 (`0.1.3`).

Seitdem wurde `qb-cubie` zur Version `0.1.4` weiterentwickelt. Der aktuelle `CHANGELOG.md`-Eintrag vom 29. November 2026 dokumentiert unter anderem:

- Optionale und kuratierte `foot`-Zonen in `DocFrame` (`BUG-008`).
- Erweiterte Verarbeitung und Validierung von `rules=` in `DocFrame` und `DocEnsurance`.
- Direkte Übergabe einzelner Regelinstanzen.
- Zweistufiges CI-Routing mit einem gesonderten Documentation-Gates-Job (`BUG-009`).
- Reaktivierung von `windows-2022` in der CI-Testmatrix.
- Weitere Windows-Portabilitätskorrekturen im Bereich Arenas, Benchmarks und Wheel-Ausführung.

Diese Angaben sind zunächst Ausgangshinweise aus der Repository-Dokumentation. Ihre tatsächliche Umsetzung, Testabdeckung und Wirksamkeit sind anhand des lokalen Bestands zu überprüfen.

### Methodische Ausgangslage

Das neue Gutachten soll die bisherigen Erkenntnisse fortschreiben, nicht lediglich die vorherige Fassung um neue Changelog-Einträge ergänzen.

Insbesondere dürfen ältere Bewertungen und Empfehlungen nicht ungeprüft übernommen werden.

Unterscheide konsequent:

- **Ist:** Direkt belegte Eigenschaften des aktuellen Repository-Zustands.
- **Hypothese:** Erklärungsansätze, vermutete Schwächen und offene Bewertungsfragen.
- **Evidenzlücke:** Aussagen, die mit den verfügbaren Repository-Artefakten nicht ausreichend abgesichert werden können.

## 3. Untersuchungsbereiche

### 3.1 Repository-Baseline und Versionshistorie

Ermittle zunächst den tatsächlichen Ausgangsstand:

- Git-Branch, `HEAD`, Commit-Nachricht und Arbeitsbaumstatus.
- Paketversion aus `pyproject.toml`.
- Vorhandene Release-Tags und deren Zuordnung zu den Commits.
- Verhältnis zwischen lokalem Branch, vorhandenen Remote-Tracking-Referenzen und Release-Stand, soweit lokal verfügbar.
- Tatsächliche Änderungen seit `v0.1.3` beziehungsweise seit dem letzten für die Untersuchung relevanten Vorgänger-Commit.

Vergleiche insbesondere:

- `CHANGELOG.md`
- `pyproject.toml`
- `GUTACHTEN.md`
- Git-Log und relevante Commit-Diffs.

Unterscheide Release-Stand, lokalen HEAD und gegebenenfalls noch nicht veröffentlichte Änderungen.

### 3.2 TGD-Prozessmodell und Dokumentationsarchitektur

Untersuche das aktuelle TGD-Modell anhand der tatsächlichen Handbücher:

- Modularität und situative Skalierung der sechs TGD-Knoten.
- Rollenverteilung zwischen `ANALYSIS`, `HYPOTHESIS`, `PHASE_RED`, `PHASE_GREEN`, `GREEN_AUDIT` und `LIVING_DOCS`.
- Schreibgrenzen und Verantwortungsübergänge.
- Pre-Flight-Triage und das 3-Klassen-Modell.
- Kontextwechsel und explizite Artefaktübergaben.
- Iterative und geschichtete RUN-Zyklen.
- Dokumentations- und Berichts-Schiene.
- Verhältnis zwischen universellen TGD-Verträgen und dem projektspezifischen Workflow-Profil.

Unterscheide dabei zwischen:

1. Dokumentierten Prozessinvarianten.
2. Tatsächlich durch Code oder Tests unterstützten Mechanismen.
3. Menschlichen beziehungsweise agentischen Verfahrenskonventionen.
4. Nicht technisch erzwingbaren Erwartungen.

### 3.3 Umsetzung und technische Qualitätsmechanismen

Untersuche gezielt die für das Gutachten relevanten Implementierungsbereiche.

Besondere Aufmerksamkeit verdienen die Neuerungen aus `0.1.3` und `0.1.4`:

- `FramePattern` und optionale `foot`-Zonen.
- `FrameRuleProfile` und `DocFrameRuleSet`.
- `DocFrameFootLinks` und `DocFrameOutdated`.
- `DocRuleSet` und die Regelverarbeitung in `DocEnsurance`.
- Verhalten von `DocFrame.update()` bei automatischen und manuell kuratierten Fußbereichen.
- Validierung und Schutz gegen ungültige Regelkonfigurationen.
- CI-Pfadklassifizierung und das zweistufige Workflow-Routing.
- Windows-Portabilität sowie die dazugehörigen Korrekturen und Regressionstests.

Analysiere nicht nur, ob eine Funktion oder Abstraktion existiert.

Untersuche insbesondere:

- Welche konkreten Verträge implementiert sind.
- Welche Verantwortlichkeiten tatsächlich getrennt werden.
- Wo Abhängigkeiten, Kopplungen oder Sonderfälle bestehen.
- Welche Fehlerbilder durch Tests abgedeckt werden.
- Welche Integrations- und Randfälle offenbleiben.
- Ob dokumentierte Erwartungen durch die reale Implementierung gestützt werden.

Eine vollständige Neubegutachtung sämtlicher unabhängiger EBT-, RBT- und Arena-Funktionen ist nicht erforderlich. Beziehe diese Bereiche nur ein, soweit sie für das Verständnis der TGD-Umsetzung oder für konkrete Aussagen im bisherigen Gutachten relevant sind.

### 3.4 Testbasis, CI und Verifikation

Ermittle den tatsächlichen Umfang der relevanten Test- und Qualitätsmechanismen.

Prüfe insbesondere:

- Zuordnung der Tests zu den untersuchten Implementierungsverträgen.
- Relevante negative Testfälle und Mutanten-artige Gegenbeispiele.
- Wirksamkeit und Grenzen der DocFrame-/DocEnsurance-Gates.
- CI-Routing für Dokumentationsänderungen.
- Plattformstatus und tatsächliche CI-Evidenz.
- Unterschiede zwischen dokumentiertem Gate, vorhandener Testimplementierung und tatsächlich ausgeführtem Testlauf.

Führe ausschließlich geeignete, begrenzte und nicht mutierende Prüfungen durch. Eine vollständige Testsuite oder externe CI-Kampagne ist nicht Gegenstand dieses Runs.

### 3.5 Kontinuitätsprüfung des bisherigen Gutachtens

Prüfe die wesentlichen Aussagen und Empfehlungen aus `GUTACHTEN.md` erneut.

Erstelle dazu eine kompakte Vergleichsmatrix:

| Bisherige Aussage / Empfehlung | Aktuelle Evidenz | Neue Einordnung |
|---|---|---|
| Aussage aus Gutachten 0.1.3 | konkrete Fundstellen | Bestätigt / Präzisiert / Überholt / Widerlegt / Offen |

Berücksichtige insbesondere:

- Modulare und situativ skalierbare TGD-Rollen.
- Tatsächliche Wirksamkeit der Schreibgrenzen.
- Freeze-Disziplin und Audit-Rückführung.
- Qualität und Aussagekraft der bestehenden Tests.
- Reifegrad und Grenzen von DocFrame.
- Agentenübergaben und RUN-Konventionen.
- CI- und Plattformreife.
- Empfehlungen zur weiteren Formalisierung und Automatisierung.

Ältere Hypothesen dürfen nicht allein deshalb zu aktuellen Befunden erklärt werden, weil sie in einem früheren Gutachten stehen.

### 3.6 Vorbereitung der Deep-Research-Folgeuntersuchung

Erstelle einen eigenen Abschnitt **„Deep-Research-Übergabe“**.

Dieser soll die folgenden Fragen beantworten:

1. Welche technischen Tatsachen stehen nach der Repository-Analyse ausreichend fest?
2. Welche Bewertungen lassen sich allein aus dem Repository nicht abschließend beantworten?
3. Welche Aussagen des bisherigen Gutachtens benötigen eine externe fachliche Einordnung?
4. Welche präzisen Forschungsfragen sollte die nächste ChatGPT-Web-Konversation untersuchen?
5. Welche externen Standards, empirischen Studien oder wissenschaftlichen Erkenntnisse wären für die jeweiligen Fragen relevant?

Die Forschungsfragen sollen sich insbesondere auf die fachliche Einordnung des TGD-Modells, die Aussagekraft formaler Qualitätsmechanismen, die Grenzen automatisierter Tests und die Nachvollziehbarkeit agentischer Entwicklungsprozesse beziehen, soweit die Repository-Befunde hierfür konkrete Anknüpfungspunkte liefern.

**Keine externe Recherche in diesem Run.** Die unabhängige Deep-Research-Untersuchung erfolgt anschließend in einer separaten ChatGPT-Web-Konversation.

Beachte für diese spätere Untersuchung ausdrücklich:

- Externe Tatsachenbehauptungen müssen nachvollziehbar belegt werden.
- Quellenangaben müssen vollständig und tatsächlich auflösbar sein.
- Zentrale Aussagen müssen eindeutig ihren Quellen zugeordnet werden können.
- Veröffentlichungsdatum und gegebenenfalls Zugriffsdatum müssen nachvollziehbar bleiben.
- Unaufgelöste Referenzmarker ohne Quellenverzeichnis sind zu vermeiden.
- Herkunft und Synthesebasis des Deep-Research-Berichts müssen im Dokument selbst erkennbar sein.
- Externe Empfehlungen und Repository-Befunde dürfen nicht miteinander verwechselt werden.

## 4. Schreibgrenzen und Arbeitsdisziplin

**Erlaubtes Schreibziel (Allowlist):**

- Ausschließlich `docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md`.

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
- Alle vorhandenen RUN- und Archivdokumente mit Ausnahme des ausdrücklich designierten Analyseberichts.

`RUN-9.md` selbst bleibt während des gesamten Laufs unverändert.

Falls der vorgesehene Analysebericht bereits existiert, überschreibe ihn nicht stillschweigend. Melde den Konflikt und stoppe vor dem Schreiben.

**Git-Disziplin:**

- Keine Commits.
- Kein `git push`.
- Keine Tags oder Branch-Änderungen.
- Keine Installation oder Aktualisierung von Abhängigkeiten.
- Keine Code-, Test-, Workflow- oder Handbuchänderungen.
- Keine Änderungen oder Bereinigungen fremder Arbeitsverzeichnis-Artefakte.

## 5. Provenance und Anforderungen an den Analysebericht

Erstelle:

`docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md`

Verwende zwingend `CUBIE_DOC_FRAME_2` mit geschlossenem `head`-Rahmen.

Die drei Pflichtattribute `env`, `model` und `effort` müssen tatsächlich befüllt sein.

Vorgesehene Angaben:

- **Plattform / Umgebung:** Codex
- **Modell:** GPT-6-Luna, sofern dies dem tatsächlichen Ausführungsmodell entspricht.
- **Reasoning-Effort:** High, sofern dies dem tatsächlichen Ausführungsmodus entspricht.

Bei fehlender technischer Ermittelbarkeit ausdrücklich `unbekannt` eintragen. Die Auftragsvorgabe darf nicht ungeprüft als tatsächliche Provenance ausgegeben werden.

Zusätzlich gehören in den Header:

- Analysedatum mit Uhrzeit und Zeitzone.
- Konkrete Synthesebasis mit tatsächlich untersuchten Dateien, Modulen, Tests und Git-Diffs.
- Tatsächliche Paketversion, Branch und Ausgangs-Commit.
- Git-Log des Ausgangs-Commits.

### Verbindliche Berichtsstruktur

1. Kurzfassung (Executive Summary, 2–5 Kernbefunde).
2. Prüfstand und Untersuchungsumfang.
3. Repository-Baseline und Versionsentwicklung.
4. TGD-Prozessmodell, Rollen und Übergaben.
5. Implementierung und technische Qualitätsmechanismen.
6. Testbasis, CI und Verifikation.
7. Kontinuitätsprüfung des bisherigen Gutachtens.
8. Befund-Inventar mit konkreten Fundstellen.
9. Risiken und Evidenzlücken.
10. Deep-Research-Übergabe.
11. Threads of Validity / Gültigkeitsgrenzen.
12. Quellen und Provenance.

Kennzeichne Befunde mit `[BLOCKER]`, `[RISIKO]`, `[ABWEICHUNG]` oder `[HINWEIS]`, soweit zutreffend.

Verwende konkrete Dateipfade, Zeilennummern, Symbole, Commit-Hashes und tatsächliche Prüfergebnisse.

Eine nicht ausgeführte Prüfung darf niemals als bestanden dargestellt werden.

## 6. Verifikation und Abnahme

Nutze für die Berichtsprüfung die projektspezifischen Vorgaben aus `DEV-GUIDE_TGD-Workflow.md`.

Mindestens erforderlich:

**1. DocFrame-Update zweimal ausführen**

```bash
qb-cubie docframe update docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md
qb-cubie docframe update docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md
```

Der zweite Lauf muss idempotent sein (`Updated 0 file(s)`).

**2. DocFrame-Prüfung**

```bash
qb-cubie docframe check docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md --format text
```

**3. DocEnsurance-Prüfung**

```bash
qb-cubie docensurance check docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md --format text
```

**4. Gezielte Regressionstests**

Sofern das vorhandene lokale Entwicklungsumfeld dies ermöglicht:

```bash
.venv/bin/python -m pytest -q \
  tests/test_doc_frame.py \
  tests/test_doc_ensurance.py \
  tests/tests_core/tests_service_core/test_rules_and_docframe.py \
  tests/tests_meta/test_ci_workflow_docs_gate.py
```

Fehlende Voraussetzungen nicht durch Installation oder Änderung der Umgebung beheben. Nicht ausführbare Prüfungen mitsamt dem Grund dokumentieren.

**5. Schreibgrenzen prüfen**

```bash
git status --short
git diff --name-only
```

Erwartet werden ausschließlich das aktuelle RUN-Dokument und der designierte Analysebericht als Arbeitsartefakte. Es dürfen keine Änderungen an Quellcode, Prüfsystem oder bestehenden produktiven Handbüchern entstanden sein.

## 7. Abschluss und Übergabe

Der Run gilt als abgeschlossen, wenn:

- Der Analysebericht vollständig und evidenzbasiert vorliegt.
- Die Repository-Baseline und der Versionsübergang nachvollziehbar dokumentiert sind.
- Die wesentlichen Aussagen aus dem Vorgängergutachten überprüft wurden.
- `Ist`, `Hypothese` und `Evidenzlücke` klar getrennt sind.
- Die relevanten Prüfungen mit ihren tatsächlichen Ergebnissen protokolliert wurden.
- Die Deep-Research-Übergabe konkrete, entscheidungsreife Forschungsfragen enthält.
- Die Dokumentationsprüfungen erfolgreich abgeschlossen oder ehrlich als nicht ausführbar ausgewiesen wurden.
- Die Schreibgrenzen nachweislich eingehalten sind.

**Nächster Schritt außerhalb dieses Runs:**

ChatGPT-Web-Konversation mit Deep Research.

Eingabegrundlage:

- `ANALYSIS_GUTACHTEN_0.1.4.md`
- Das bisherige `GUTACHTEN.md` als historische Bewertungsgrundlage.
- Die im Analysebericht formulierte Deep-Research-Übergabe.

Der externe Forschungsbericht soll anschließend mit vollständiger Quellenliste und nachvollziehbarer Provenance vorliegen.

Erst in einem separaten Folgeauftrag darf Codex (GPT-6-Luna, Low) diesen Forschungsbericht gemeinsam mit der Repository-Analyse in das neue `GUTACHTEN.md` einarbeiten.

**Keine vorgezogene Änderung an `GUTACHTEN.md` innerhalb von RUN-9.**