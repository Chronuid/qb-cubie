<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Codex" model="GPT-6 (Luna-Variante nicht technisch verifizierbar)" effort="unbekannt" -->
# Repository-Analyse als Grundlage für das Gutachten 0.1.4

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Codex
- **Modell:** GPT-6 (Luna-Variante nicht technisch verifizierbar)
- **Reasoning-Effort:** unbekannt
- **Analysedatum:** 29. November 2026, 22:19 (CET; Systemzeit 21:19 UTC)
- **Synthesebasis:** `RUN-9.md`; `GUTACHTEN.md`; `CHANGELOG.md`; `pyproject.toml`; TGD-Handbücher und Projektprofil; DocFrame-/DocEnsurance-Module und gezielte Tests; `.github/workflows/ci.yml`, `scripts/classify_ci_changes.py`, `CI_PLATFORM_STATUS.md`; Git-Tags, Branches, Status und Diffs `v0.1.3..v0.1.4`, `v0.1.4..HEAD`, `265bded5..HEAD`. Genaue Prüfläufe sind in Abschnitt 6 festgehalten.
- **Stand:** qb-cubie (`0.1.4`, Branch `main`, HEAD `bf5f45d913c7c316dc6598878f852517df735938`; Release-Tag `v0.1.4` bei `c82b7904dd734b716eb19952a0efbf1e6b87f5d4`)
- **Git-Log:** `bf5f45d9` ("Tried to prepare RUN-9.", 2026-11-29 22:17:27 +0100)

---

```text
Arbeitsbaum vor der Analyse sauber. Lokales origin/main zeigt auf 265bded5
("Tried qb-cubie in windows, added a quickstart-guide for windows."). HEAD
liegt darauf und enthält RUN-9.md als einzigen zusätzlichen Commit. Der
Release-Tag v0.1.4 ist Vorfahr von HEAD. Es wurde keine externe Recherche
durchgeführt.
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

- **[HINWEIS] Versionsstand:** Paket und Release-Tag stehen auf `0.1.4` (`c82b7904`); `main` liegt zwei Commits hinter dem Release-Tag und `origin/main` zeigt auf den im Auftrag genannten Commit `265bded5`. Der lokale HEAD `bf5f45d9` fügt gegenüber `origin/main` nur `RUN-9.md` hinzu. Diese Unterschiede sind für die Einordnung von Release und Arbeitsauftrag entscheidend.
- **[HINWEIS] TGD-Modell:** Sechs klar abgegrenzte, kombinierbare Knoten, 3-Klassen-Pre-Flight und temporärer 3-Zustands-Lebenszyklus sind als Handbuchverträge und Projektkommandos beschrieben. Die Schreibgrenzen sind organisatorisch konkret, werden aber außerhalb der jeweiligen Git-Diffs nicht automatisch durchgesetzt.
- **[HINWEIS] DocFrame/DocEnsurance:** `0.1.4` implementiert optionale bzw. kuratierte Fußbereiche, profilgebundene Prüfregeln und Guard-Prüfungen. Eine große Regressionstestdatei enthält gezielte Gegenbeispiele. Aussagekraft der Umsetzung wurde hier zusätzlich durch die unten protokollierten fokussierten Läufe geprüft, nicht durch die Gesamt-CI.
- **[RISIKO] CI und Plattform:** Der Pfadklassifizierer routet reine Doku-Änderungen fail-safe in einen separaten Dokumentationsjob; die vollständige Matrix ist für sonstige/unklare Änderungen vorgesehen. Lokale Dokumente berichten Windows- und macOS-CI-Erfolg, doch unabhängige lokale Windows-Erfahrung und externe Actions-Läufe sind in diesem Run nicht verifiziert.
- **[HINWEIS] Gültigkeit:** Keine externe Recherche; fachliche Bewertung des Prozessmodells bleibt Folgearbeit. Testgrün belegt nur die geprüften Fälle und Umgebung, nicht Vollständigkeit oder gelebte Agentendisziplin.

## 2. Prüfstand und Untersuchungsumfang

Dies ist eine lesende Bestandsaufnahme mit genau einem erlaubten Schreibziel: diesem Bericht. Untersucht wurden TGD-Handbuch und sechs Knotendokumente, `docs/GUIDE_TGD.md`, Projektprofil, Run-Dokument-Konventionen, Agenten-Berichtsleitfaden, Vorgängergutachten, Änderungsprotokoll und relevante Versions- und Git-Daten. Im Code lag der Fokus auf `doc_frame` und `doc_ensurance`, deren Tests, CI-Klassifizierung und Workflow. Windows-Portabilitätsänderungen wurden auf Changelog-, CI-Status-, Diff- und ausgewählte Testbelege geprüft, nicht als vollständige Plattform-Neubegutachtung.

Begriffe: **Ist** bezeichnet direkt beobachtete Repository- oder Prüfergebnisse; **Hypothese** eine plausible Deutung, die weitere Evidenz benötigt; **Evidenzlücke** eine mit den vorliegenden Artefakten nicht beantwortbare Frage. Keine Internet-/Remote-Abfrage, keine vollständige Testsuite und keine externe CI-Ausführung.

## 3. Repository-Baseline und Versionsentwicklung

### 3.1 Ist-Stand

| Merkmal | Beobachtung |
|---|---|
| Branch / HEAD | `main`, `bf5f45d913c7c316dc6598878f852517df735938`, Commit-Nachricht „Tried to prepare RUN-9.“ |
| Arbeitsbaum | Vor dem Bericht `git status --short` leer |
| Paket | `pyproject.toml:7` nennt `0.1.4` |
| Release-Tags | Tags `v0.0.1` bis `v0.1.4`; `v0.1.4` zeigt auf `c82b7904` (29.11.2026 08:35 +0100), `v0.1.3` auf `20c4b42b` (28.11.2026 06:03 +0100) |
| Lokale Referenzen | `origin/main` = `265bded5`; `origin/experimental` und lokaler Branch `experimental` = `c27a2f9f`; keine weitere Branch-Referenz enthält HEAD laut lokaler Ausgabe |
| Release-Beziehung | `v0.1.4` ist Vorfahr von HEAD. `git diff v0.1.3..v0.1.4`: 97 Dateien, ca. 7.100 Einfügungen / 391 Löschungen. `git diff 265bded5..HEAD`: nur `docs/misc/runs/RUN-9.md` |

`RUN-9.md` bezeichnet `265bded5` als Ausgangs-Commit. Dieser stimmt mit dem lokal vorhandenen `origin/main` überein, nicht mit dem aktuellen HEAD. Der Release-Tag ist lokal verfügbar, aber der Bericht kann ohne Netzwerkprüfung weder Tag-Publikation noch Remote-Zustand bestätigen. Es gibt zwischen `origin/main` und Tag `v0.1.4` mehrere Release-/Arbeitscommits; der lokale Branch `main` steht im Vergleich zum Tag hinter diesem Tag. Die Version im Quellbaum entspricht dennoch dem Release-Tag.

### 3.2 Inhaltlicher Übergang 0.1.3 → 0.1.4

`CHANGELOG.md` führt `BUG-008` (kuratierte/optionale `foot`-Zonen, Regelsets, einzelne Regelinstanzen) und `BUG-009` (CI-Pfadklassifizierung und zweistufiges Routing) auf. Im Release-Diff sind dazu Implementierung in `src/qb_cubie/core/services/doc_frame/`, `doc_ensurance/`, neuer Regressionstest `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` (1.082 Zeilen), Workflow-Änderungen und `tests/tests_meta/test_ci_workflow_docs_gate.py` (546 Zeilen) vorhanden. Zusätzlich enthält der Release-Diff Arenen-, Wheel-, Benchmark- und Interpreter-Portabilitätsänderungen, Windows-Kurzanleitung, CI-Daten sowie Dokumentations- und TGD-Erweiterungen. Das belegt Änderungen im Repository, aber keine unabhängige Nutzungserfahrung.

Der lokale Release-Tag ist nicht gleichbedeutend mit einem aktuellen Remote-Abgleich. Vorhandene `origin/*`-Referenzen sind ausschließlich der lokale Clone-Zustand.

## 4. TGD-Prozessmodell, Rollen und Übergaben

### 4.1 Dokumentierte Architektur

`docs/tgd/README.md:27-139` und `docs/GUIDE_TGD.md:27-178` beschreiben sechs Knoten: `ANALYSIS`, `HYPOTHESIS`, `PHASE_RED`, `PHASE_GREEN`, `GREEN_AUDIT`, `LIVING_DOCS`. Das Modell erlaubt situatives Zuschalten der ersten beiden und des Audits; der reguläre Kern bleibt Red → Green → Living Docs. Das ist eine dokumentierte Modularitätsregel und keine Messung, dass alle Teams oder Agenten so arbeiten.

Die Rollengrenzen sind im Projektprofil (`docs/dev/DEV-GUIDE_TGD-Workflow.md:31-49`) konkretisiert: `PHASE_RED` darf Tests ändern und friert Code/Dokumente ein; `PHASE_GREEN` darf Implementierung ändern und friert Tests/produktive Doku ein; `GREEN_AUDIT` reproduziert und klassifiziert einen strittigen Befund mit Rückweg `REFUTED` nach Green oder `RESOLVED` zu `LIVING_DOCS`. `ANALYSIS` darf nur den designierten Bericht schreiben, `LIVING_DOCS` nur Dokumentation. Diese Tabellen liefern überprüfbare Arbeitsgrenzen und Kommandos. Technisch erzwungen werden sie nicht als allgemeine Branch-/Agentenrechte: tatsächliche Einhaltung ist über Status, Diff, Review- und Laufprotokolle nachzuweisen.

### 4.2 Triage, Übergaben und Zyklen

`docs/tgd/README.md:101-139` definiert Klasse 1 (sauber), Klasse 2 (eigene, erklärte Änderungen) und Klasse 3 (fremde/ungeklärte Änderungen; Stopp), dazu Rollen-/Kontextdisziplin und temporären Lebenszyklus `ACTIVE → ARCHIVED` oder `ACTIVE → DISCARDED`. Diese Regeln sind explizit, die Klassifikation bleibt aber menschlich/agentisch.

`docs/dev/DEV-GUIDE_Run-Documents.md:48-75, 78-98` beschreibt iterative Einzel-Scope-Läufe, geschichtete Wellen, sequenzielle Übergabe im gemeinsamen Working Tree und Kontext-/Quota-Ökonomie. Run-Dateien spezifizieren Scope, Allow-/Denylisten, nächste Schritte und Artefaktstatus. `docs/dev/DEV-GUIDE_TGD-Workflow.md:59-93` verweist auf ein plattformunabhängiges Minimalformat und Ablage-/Lebenszyklusregeln. Die Dokumente belegen ein entwickeltes Übergabevokabular, nicht die Vollständigkeit realer Übergabeprotokolle.

### 4.3 Vertrag versus Mechanismus

| Kategorie | Repository-Evidenz | Reichweite |
|---|---|---|
| Dokumentierte Invariante | Eintritt, Abnahme, Schreibgrenzen, Freeze, Audit-Urteil und Lebenszyklus in Knotendokumenten | Normiert erwartetes Vorgehen |
| Technischer Mechanismus | CLI-Checks, DocFrame-/DocEnsurance-Regeln, Workflow-Klassifizierer und pytest-Meta-Tests | Erzwingt ausgewählte Datei-/Dokumentverträge, nicht die gesamte Prozessdisziplin |
| Verfahrenskonvention | RUN-Format, Provenance, Triage, Freeze-Protokoll und Kontextübergabe | Benötigt korrekte Ausführung und ehrliche Dokumentation |
| Nicht technisch gesichert | Agentenrollen/Identität, „nur diese Phase darf editieren“, Qualität externer Reviews, vollständige Artefaktübergabe | Aus dem Handbuch oder Commit-Verlauf allein nicht beweisbar |

## 5. Implementierung und technische Qualitätsmechanismen

### 5.1 DocFrame-Fußbereiche und Profile

`src/qb_cubie/core/services/doc_frame/presets.py:45-85` implementiert Modusauswertung und `FramePattern.optional_foot` (Default `False`); `CUBIE_DOC_FRAME_2/3` setzen `optional_foot=True`, Frame 1 bleibt streng (`:179-199`). `should_preserve_foot_span()` erhält bei optionalen Frames manuelle bzw. kuratierte Fußbereiche und leere Bereiche; `mode="auto"` erzwingt das Rendering. `doc_frame.py:99-124, 177-199` normalisiert direkte Regel-/Profilinstanzen und Sequenzen, synchronisiert Dateien atomar und nutzt denselben Erhaltungsentscheid beim Rendern.

`doc_frame_rules.py:183,276,360` verankert Regeln für fehlende Zonen, veraltete Auto-Zonen und `DocFrameFootLinks`. `DocFrameMissing` kann die Foot-Pflicht aus dem Pattern ableiten; `DocFrameOutdated` behandelt linkfreie optionale Füße als nicht veraltet; `DocFrameFootLinks` prüft Link-Präsenz nach konfigurierbarer Schwere. `rule_profiles.py:61-86,89-166` bindet eine geordnete Regelmenge an Pattern-IDs, validiert Profile, verteilt Prüfungen an passende Frames und passt `allow_empty_foot` an, wenn ein Profil FootLinks als Warnung konfiguriert. Das ist eine konkrete Abstraktion, aber auch eine gezielte Kopplung zwischen Profilregel und `DocFrameOutdated`-Option.

`tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` prüft unter anderem manuelle/automatische Modi, ungültigen Modus, striktes Frame 1, fehlende optionale Zonen, Fehlerlinks, leere und ungültige Profile, direkte Einzelinstanzen sowie Gegenbeispiele M1–M8. Die Testbreite ist für diesen Änderungsbereich beachtlich. Ein Testname oder Mutanten-Kommentar ist kein Nachweis einer systematischen Mutationstestkampagne; Integrationskombinationen jenseits der Fixtures bleiben möglich.

### 5.2 DocEnsurance und Regelvalidierung

`src/qb_cubie/core/services/doc_ensurance/doc_rules.py:173-195` definiert `DocRuleSet` mit validierter, nichtleerer Regelsequenz. `doc_ensurance.py:134-180` akzeptiert optionale Regeln, vereinheitlicht Standard-, Container-, Einzelregel- und Sequenzübergaben und validiert fehlerhafte Eingaben. Der Regressionstest adressiert leere Tupel und ungültige Eingaben. Diese Guard-Verträge verhindern bekannte stille Leer-Konfigurationen; sie beweisen nicht, dass jede semantisch sinnvolle benutzerdefinierte Regel ein korrektes Ergebnis liefert.

### 5.3 CI-Klassifizierung und zweistufiges Routing

`scripts/classify_ci_changes.py:29-57` erlaubt ausschließlich `docs/…`, Root-Markdown und `tests/README.md` als reine Doku-Pfade; leere, nicht auflösbare oder gemischte Änderungen führen zur Vollmatrix. `:66-119` löst Push-/PR-Pfade auf, `:122-158` schreibt Outputs. `.github/workflows/ci.yml` führt zuerst den Klassifizierer aus, dann für Doku-Änderungen den `Documentation Gates`-Job mit `tests/test_doc_frame.py` und `tests/test_doc_ensurance.py`; bei nicht reinen Doku-Änderungen laufen Wheel- und Repository-Matrizen über Ubuntu, macOS und Windows auf Python 3.13/3.14. Das Meta-Testmodul deckt Pfadklassen, Routing und Fail-safe-Fälle ab.

**[RISIKO]** Workflow-Änderungen selbst werden als nicht-Doku-Pfade klassifiziert und lösen daher die Gesamtmatrix aus; dieser Fall ist im Klassifizierer angelegt. Die tatsächliche Ausführung in GitHub Actions für den konkreten HEAD wurde hier nicht abgefragt. `CI_PLATFORM_STATUS.md:33-36` dokumentiert Windows- und macOS-Matrix als grün, nennt aber eigene manuelle Plattformtests als Vorbehalt.

### 5.4 Windows-Portabilität

Changelog und Diff führen Windows-Korrekturen für Arenen/Relokation, Prozessausführung, Wheel- und Benchmark-Skripte sowie Reaktivierung von `windows-2022` an. Es existieren Regressionstests in Arena-, Workspace-, Interpreter- und Wheel-Meta-Bereichen. Der Statusbericht behauptet CI-Ergebnisse für beide Python-Versionen. **Evidenzlücke:** In diesem Lauf wurden keine externen Actions-Logs oder nativen Windows-Läufe abgerufen; damit wird die dokumentierte CI-Aussage nicht unabhängig verifiziert.

## 6. Testbasis, CI und Verifikation

Die Tests sind nach Regelverträgen und ausgewählten Fehlkonfigurationen zugeordnet. DocFrame deckt erwartete Warnung/Fehler-Semantik, optionale/fehlende Zonen und Update-Erhalt ab; CI-Meta-Tests prüfen Pfadklassifizierung. Die lokale Verifikation dieses Analyseberichts wird nach Erstellung protokolliert:

| Prüfschritt | Kommando | Ergebnis |
|---|---|---|
| DocFrame Update 1 | `.venv/bin/qb-cubie docframe update docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md` | Exit 0; `Updated 0 file(s)` |
| DocFrame Update 2 (Idempotenz) | wie oben | Exit 0; `Updated 0 file(s)` |
| DocFrame Check | `.venv/bin/qb-cubie docframe check docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md --format text` | Exit 0; `OK` |
| DocEnsurance Check | `.venv/bin/qb-cubie docensurance check docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md --format text` | Exit 0; `OK` |
| Gezielte Regressionen, sandboxed | `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py tests/tests_core/tests_service_core/test_rules_and_docframe.py tests/tests_meta/test_ci_workflow_docs_gate.py` | 53 passed, 1 failed. `test_docs_code_examples` konnte wegen schreibgeschütztem `/home/symphonie/.cache/uv` kein temporäres venv anlegen. |
| Gezielte Regressionen, Wiederholung außerhalb Sandbox | identisches Kommando | Exit 0; 54 passed in 24.11 s |
| Schreibgrenze | `git status --short`; `git diff --name-only` | Ausschließlich neuer Analysebericht untracked; `RUN-9.md`, Code, Tests, Workflows und produktive Handbücher unverändert |

Die fokussierten Regressionen sind die im RUN vorgegebenen Prüffälle. Der erste Lauf zeigte eine Sandbox-Dateisystemgrenze, nicht einen Produktfehler; der identische Lauf außerhalb der Sandbox bestand. Eine Gesamt-Testmatrix, vollständige Windows-Kompatibilitätskampagne und externe CI wurden nicht ausgeführt. `DocFrame`-/`DocEnsurance`-Gates prüfen maschinenlesbare Verträge, nicht fachliche Vollständigkeit eines Gutachtens oder gelebte Rollenreinheit.

## 7. Kontinuitätsprüfung des bisherigen Gutachtens

Ausgang ist die im bestehenden `GUTACHTEN.md` enthaltene Fassung zum Stand 0.1.3. Bewertungen werden hier mit der aktuellen Evidenz neu eingeordnet.

| Bisherige Aussage / Empfehlung | Aktuelle Evidenz | Neue Einordnung |
|---|---|---|
| TGD ist modular und situativ skalierbar; ANALYSIS/HYPOTHESIS/AUDIT sind keine Pflichtphasen. | `docs/tgd/README.md:27-97`; `docs/GUIDE_TGD.md:83-158`; sechs Knotendokumente | **Bestätigt** als dokumentierter Prozessvertrag; praktische Nutzung nicht gemessen. |
| Schreibgrenzen sind explizit; Freeze und Audit-Rückweg sind nachvollziehbar. | Node-Steckbriefe; Workflow-Matrix `DEV-GUIDE_TGD-Workflow.md:31-49`; Green-/Audit-Ausgänge | **Präzisiert**: konkrete Allow-/Denylisten und Status-/Diff-Nachweise, aber keine allgemeine technische Rechtekontrolle. |
| Commit-Reihenfolge beweist keine Test-Freeze-Disziplin. | Git zeigt Änderungen, jedoch keine verlässliche Agenten-/Phasenprovenance | **Bestätigt**; für 0.1.4 gilt das ebenso. |
| DocFrame besitzt konkrete Profile/Regelcontainer und bleibt prototypisch. | Aktueller Code, Presets, Regelsets und viele Regressionen; `GUIDE_DocFrame.md` kennzeichnet Prototyp | **Bestätigt und erweitert** um optional-foot/Update-Semantik. Der Prototyp-Status begrenzt Reifeaussagen, negiert aber keine implementierten Verträge. |
| Tests decken ausgewählte Fehler, nicht allgemeine Mutationstest- oder Vollständigkeitsgarantie ab. | Bug-008-Mutanten-artige Gegenbeispiele, CI-Routing-Meta-Tests; hier fokussierte Läufe (Abschnitt 6) | **Präzisiert** durch tatsächlich ausgeführte lokale Befunde; keine allgemeine Mutationstestquote oder Exhaustivität. |
| RUN-/Agentenberichte sind hilfreiche Konventionen, kein universelles Prozess-Gate. | Run-Guide und Agent-Reports legen Format, Provenance und Lebenszyklus fest; automatisiert wird nur ein Teil | **Bestätigt**. RUN-9 selbst ist ausführliche Einzelzyklus-Spezifikation und kein Beleg genereller Praxis. |
| CI- und Plattformreife sind durch lokale Dokumente nicht gleichzusetzen mit unabhängigem Supportbeleg. | zweistufiges CI, Statusbericht mit Windows/macOS-Vorbehalt; lokale Actions-Logs nicht abgerufen | **Präzisiert**: Routing ist implementiert und testbar; konkrete Plattformläufe bleiben hier sekundär belegt. |
| Keine pauschale CI-/Mutationstestpflicht aus den vorliegenden Befunden ableiten. | Doku-Gate ergänzt, gezielte Tests vorhanden; Aufwand/Nutzen nicht empirisch untersucht | **Offen / weiter nicht begründet**. Externe Praxisforschung kann Kontext liefern, die Projektentscheidung erfordert eigene Kosten-/Fehlerdaten. |
| Frühere Empfehlung: Gate-Nachweise/Abschlussstatus knapp klarstellen. | RUN- und Workflow-Guides enthalten nun konkrete Prüfbefehle, Status-/Diff- und Lebenszyklusvorgaben | **Teilweise umgesetzt** als Dokumentationskonkretisierung; Wirksamkeit im realen Gebrauch nicht belegt. |

## 8. Befund-Inventar mit konkreten Fundstellen

| ID | Einstufung | Befund | Fundstellen |
|---|---|---|---|
| A1 | [HINWEIS] | Paketversion 0.1.4, Tag vor HEAD; HEAD ergänzt den Run auf `origin/main`. | `pyproject.toml:7`; `CHANGELOG.md`; Git-Log/Diffs (Abschnitt 3) |
| A2 | [HINWEIS] | Sechs TGD-Knoten, optionale Stützräder, drei Klassen Pre-Flight und temporärer 3-Zustands-Lebenszyklus sind explizit dokumentiert. | `docs/tgd/README.md:27-139`; `docs/GUIDE_TGD.md:79-178` |
| A3 | [RISIKO] | Freeze-Verträge organisatorisch stark beschrieben, aber nicht global durch GitHub Actions erzwungen. | `docs/dev/DEV-GUIDE_TGD-Workflow.md:31-49`; CI-Workflow |
| A4 | [HINWEIS] | Optionale Fußbereiche und kuratierte Updates sind durch Pattern-Option, Mode-Regeln und getrennte Prüfregeln implementiert. | `presets.py:45-85,179-199`; `doc_frame.py:177-199`; `doc_frame_rules.py:276-…` |
| A5 | [HINWEIS] | Regelprofile unterstützen direkte Einzelinstanzen und nichtleere validierte Regelcontainer. | `doc_frame.py:55-81`; `rule_profiles.py`; `doc_rules.py:173-…`; Tests M1–M8 |
| A6 | [HINWEIS] | Doku-only CI wird separat geprüft; unklare Pfade lösen fail-safe Gesamtmatrix aus. | `scripts/classify_ci_changes.py:29-57,66-158`; `.github/workflows/ci.yml`; `tests/tests_meta/test_ci_workflow_docs_gate.py` |
| A7 | [RISIKO] | Dokumentierter Plattformstatus ist keine unabhängige lokale Verifikation; native Windows-Erfahrung steht laut Status noch aus. | `CI_PLATFORM_STATUS.md:33-36` |
| A8 | [HINWEIS] | Gezielte Tests liefern aussagekräftige ausgewählte Gegenbeispiele, aber keine Abdeckungsgarantie. | `test_bug_008_foot_and_ruleset.py`; `test_ci_workflow_docs_gate.py` |

## 9. Risiken und Evidenzlücken

- **[RISIKO] Prozessdurchsetzung:** Der Vertrag setzt korrektes Handeln und aussagekräftige Status-/Diff-Protokolle voraus. Automatisierung prüft einzelne Artefakte; sie kann nicht aus Dateiinhalten allein die Integrität einer Agentenübergabe oder tatsächliche Freeze-Disziplin ableiten.
- **[EVIDENZLÜCKE] Externe CI:** Keine API-/Web-Prüfung der konkreten GitHub Actions-Runs in diesem Auftrag. Plattformstatus wird als Repository-Aussage gekennzeichnet.
- **[EVIDENZLÜCKE] TGD-Wirksamkeit:** Keine Stichprobe abgeschlossener Runs, keine Fehlerraten, Dauer- oder Nacharbeitsdaten; deshalb keine empirische Aussage zu Prozessnutzen.
- **[EVIDENZLÜCKE] Testvollständigkeit:** Kein Mutationstool-Lauf oder vollständige Kombinationstest-Analyse. Gezielte Negativfälle sind Evidenz für ausgewählte Verträge.
- **[EVIDENZLÜCKE] Remote/Release:** Lokale Tags und `origin/*`-Refs sind keine Live-Abfrage des Servers.
- **[HYPOTHESE] Kopplung der Foot-Semantik:** Das Umschalten von `DocFrameOutdated.allow_empty_foot` aufgrund einer `DocFrameFootLinks`-Warnkonfiguration ist funktional pragmatisch, koppelt Regelbedeutungen jedoch über `rule_profiles.py`. Ob eine explizitere Policy wartbarer wäre, ist durch diese Bestandsaufnahme nicht entschieden.

## 10. Deep-Research-Übergabe

### 10.1 Repository-Tatsachen, die feststehen

Sechs TGD-Rollen und ihre dokumentierten Übergänge existieren; das Projektprofil konkretisiert Pfade, Allow-/Denylisten und Gates. DocFrame/DocEnsurance implementieren konkrete Rahmen- und Regelverträge. Die Doku-CI-Klassifizierung und deren Meta-Tests sind vorhanden. Die lokalen Regressionen und Dokumentationsprüfungen dieses Runs sind in Abschnitt 6 mit tatsächlichen Ergebnissen verzeichnet. Das sind Aussagen über Artefakte und Prüfumgebung, nicht über allgemeine Softwareentwicklungswirksamkeit.

### 10.2 Bewertungen, die Repository-Artefakte allein nicht beantworten

- Ist TGD als Kombination von TDD, Audit-Rückweg und situativen Analyse-/Hypothesenknoten gegenüber etablierten Prozessmodellen fachlich eigenständig und praktikabel?
- Welche Evidenz liefern spezifische Dokumentations-/Regel-Gates für Wartbarkeit und Fehlerraten, und wie sollte ihre Aussage begrenzt werden?
- Wie viel Vertrauen rechtfertigen gezielte, mutanten-artige Tests ohne systematische Mutationstestmessung?
- Welche Prozessdaten sind nötig, um agentische Übergaben, Provenance und Freeze-Einhaltung nachvollziehbar zu beurteilen, ohne unverhältnismäßige Bürokratie zu erzeugen?

### 10.3 Aussagen des Vorgängergutachtens für externe Einordnung

Die modulare TGD-Bewertung, die Aussage „Gates belegen nur kodifizierte Prüfungen“, die Abgrenzung Dokumentationskonvention versus technische Durchsetzung sowie die skeptische Haltung gegenüber pauschaler Mutationstest-/CI-Pflicht sind interne Analysen. Externe Forschung kann Begriffe, Vergleichsmodelle und bekannte Grenzen einordnen, aber nicht die lokalen Befunde ersetzen.

### 10.4 Präzise Forschungsfragen und geeignete Quellenarten

1. **TGD-Modell:** Welche etablierten TDD-/ATDD-/Test-first-, Prozess- und Feedback-Modelle bieten einen validen Vergleich für einen modularen Ablauf mit Freeze und kontrollierter Rückwärtstür? Welche empirischen Ergebnisse gibt es zu kurzen Feedbackschleifen und optionalen Analysephasen? *Quellen:* Primärstudien und systematische Reviews in Software Engineering; etablierte TDD-Feldstudien.
2. **Formale Qualitätsmechanismen:** Was kann ein deterministisches Dokumentations-Gate über Struktur, Links, Provenance und Synchronisierung aussagen, und was nicht über inhaltliche Richtigkeit? *Quellen:* Forschung zu statischer Analyse, Spezifikationskonformität und Test-Orakel-Problem; offizielle pytest/GitHub-Actions-Dokumentation nur für konkrete Toolsemantik.
3. **Testgrenzen:** Wie korrelieren Coverage, gezielte Negativtests und Mutation Scores mit Defektentdeckung, und welche bekannten Verzerrungen/Praktikabilitätsgrenzen bestehen? *Quellen:* begutachtete empirische Mutation-Testing-Studien und Replikationen; keine Ableitung einer Pflichtquote ohne Kontext.
4. **Agentische Nachvollziehbarkeit:** Welche Provenance- und Audit-Trail-Praktiken verbessern Reproduzierbarkeit bei KI-gestützter Softwareentwicklung? Wie lässt sich Autorenschaft/Phasenbeitrag belegen, wenn Git-Commits allein keine Rollenidentität sichern? *Quellen:* empirische Studien zu AI coding assistants/agentic workflows, Software-Provenance- und Audit-Log-Forschung, gegebenenfalls offizielle Plattformdokumentation.
5. **Prozesskosten:** Welche Messgrößen (Rework, Defektentdeckung, Übergabeverlust, Review-Aufwand) erlauben einen fairen Vergleich zwischen stärker formalisierten Gates und leichteren Konventionen? *Quellen:* longitudinale Fallstudien und systematische Reviews; ausdrücklich nach Projektgröße und Reifegrad differenzieren.

Bei der Folgeuntersuchung sind externe Tatsachen mit vollständigen, auflösbaren Quellen, Veröffentlichungsdatum und eindeutiger Quellenzuordnung zu belegen. Repository-Befund, externe Erkenntnis und daraus abgeleitete Empfehlung sollen getrennt bleiben. Quellenmarker ohne vollständiges Verzeichnis sind nicht ausreichend.

## 11. Threads of Validity / Gültigkeitsgrenzen

- **Belastbar:** lokaler Branch, Commit, Tags, Paketversion, Arbeitsbaum vor Erstellung; konkrete Dateien/Symbole; Inhalt der Änderungen zwischen lokalen Referenzen; Ergebnisse der tatsächlich protokollierten lokalen Checks.
- **Eingeschränkt:** Designqualität, Testaussagekraft und Vollständigkeit beruhen auf gezielter Code-/Testlektüre und fokussierten Läufen. Das ist keine Vollprüfung aller Integrationspfade.
- **Nicht belegt:** externe CI-Ergebnisse für den aktuellen HEAD, native Windows-Ausführung, Remote-Tagstatus, gelebte TGD-Praxis und kausaler Nutzen des Prozesses.
- **Nicht Teil dieses Runs:** externe Forschung, Änderung des Gutachtens `GUTACHTEN.md`, vollständige Testsuite oder neue Implementierung.

## 12. Quellen und Provenance

**Primäre Repository-Quellen:** `docs/misc/runs/RUN-9.md`; `pyproject.toml`; `CHANGELOG.md`; `GUTACHTEN.md`; `docs/GUIDE_TGD.md`; `docs/tgd/README.md` und `NODE_ANALYSIS.md`, `NODE_HYPOTHESIS.md`, `NODE_PHASE_RED.md`, `NODE_PHASE_GREEN.md`, `NODE_GREEN_AUDIT.md`, `NODE_LIVING_DOCS.md`; `docs/dev/DEV-GUIDE_TGD-Workflow.md`; `docs/dev/DEV-GUIDE_Run-Documents.md`; `docs/dev/DEV-GUIDE_Agent-Reports.md`; `docs/services/GUIDE_DocFrame.md`; `docs/services/GUIDE_DocEnsurance.md`; `src/qb_cubie/core/services/doc_frame/{doc_frame.py,doc_frame_rules.py,presets.py,rule_profiles.py}`; `src/qb_cubie/core/services/doc_ensurance/{doc_ensurance.py,doc_rules.py}`; relevante Tests `test_bug_008_foot_and_ruleset.py`, `test_rules_and_docframe.py`, `test_doc_frame.py`, `test_doc_ensurance.py`, `test_ci_workflow_docs_gate.py`; `.github/workflows/ci.yml`; `scripts/classify_ci_changes.py`; `CI_PLATFORM_STATUS.md`.

**Git-Provenance:** lokale Ausgaben von `git status --short`, `git branch -avv`, `git tag`, `git log`, `git show` und Diffs `v0.1.3..v0.1.4`, `v0.1.4..HEAD`, `265bded5..HEAD`. Vollständiger HEAD-Commit: `bf5f45d913c7c316dc6598878f852517df735938`; Commit-Log: `bf5f45d9` — `Tried to prepare RUN-9.`

**Externe Quellen:** keine. Deep-Research-Befunde werden bewusst an eine separate Folgeuntersuchung übergeben.

**Nächster Schritt:** Separate Deep-Research-Untersuchung anhand dieses Berichts und des historischen `GUTACHTEN.md`; erst danach kann ein eigener Auftrag ein neues Gutachten ausarbeiten.
