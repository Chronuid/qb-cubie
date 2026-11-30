<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Codex" model="GPT-6-Luna" effort="High" -->
# Empirische TGD-Fallstudien zur Version 0.1.4

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Codex
- **Modell:** GPT-6-Luna
- **Reasoning-Effort:** High
- **Laufmodus:** Begleiteter Doppel-Lauf; vom Nutzer begleitet und gesteuert, kein voll-autonomer Durchlauf.
- **Analysedatum:** 30. November 2026, 05:58 CET (04:58 UTC)
- **Synthesebasis:** `docs/misc/runs/RUN-10.md`; alle verfügbaren `RUN-1..4_SUMMARY.md`; Fall-RUNs 1, 4, 7, 8, 9; RUN-4 Analyse und CI-Data-3; RUN-1 Hypothese und Audit; RUN-8 CI-DATA-4; `ANALYSIS_TGD-EXPERIMENTS.md`; `ANALYSIS_GUTACHTEN_0.1.4.md`; Vorgänger-`GUTACHTEN.md`; `docs/GUIDE_Quick-Start-on-Windows.md`; `CI_PLATFORM_STATUS.md`; aktuelles TGD-Handbuch und Projektprofil; lokaler Git-Status, Branches, Tags, Reflogs, Logs und Diffs; RUN-7-Zielartefakte und RUN-8-Änderungscommits.
- **Stand:** qb-cubie `0.1.4`, Branch `main`, HEAD `3b07675e65b94e8539bafe636c1e016ea0740da1`; `origin/main` `340d5584`; Release-Tag `v0.1.4` `c82b7904`
- **Git-Log:** `3b07675e` — “Mutated the Prepearation of RUN-10 again.”

---

```text
Pre-Flight: `git status --short` war leer; damit lag nur das aktuelle
RUN-10-Dokument als versionierter Kontext vor. Das Analyseziel war nicht
vorhanden. `main` liegt zwei Commits vor `origin/main`; die beiden Commits
ändern ausschließlich RUN-10.md. Keine externe Recherche, keine Commits.
```
<!-- /qb:frame -->

## 1. Kurzfassung

- **[HINWEIS]** Die stärkste Fall-Evidenz betrifft dokumentierte Handoffs und prüfbare Arbeitsprodukte: RUN-1 enthält eine Kette aus sechs benannten Commits inklusive `GREEN_AUDIT`; RUN-4 protokolliert vier Tests für zuvor verschluckte Prozessdiagnostik; RUN-8 ergänzt einen fokussierten Interpreter-Regressionsfall. Git belegt Dateiänderungen und Reihenfolge, aber weder tatsächliche Agentenidentität noch Kontext-Reset.
- **[HINWEIS]** `GREEN_AUDIT` wurde in RUN-1 für zwei widersprüchliche Fixtures eingesetzt. Der Audit-Bericht und der Abschlussbericht melden unabhängige Reproduktion, `RESOLVED`, null Assertion-Edits und 54 bestandene Tests. Das ist ein gut dokumentierter Einzelfall für die Rückführung, kein allgemeiner Wirksamkeitsnachweis.
- **[ABWEICHUNG]** RUN-1 bündelte `BUG-008` (DocFrame/DocEnsurance) und `BUG-009` (CI-Routing), fachlich verschiedene Bereiche. Die spätere RUN-7-Begründung benennt die Kopplung als Reibung; beide Bereiche wurden dennoch in klar getrennten Dateien und Commits umgesetzt. Kosten oder Schaden dieser Bündelung wurden nicht gemessen.
- **[HINWEIS]** RUN-4 hielt sich an eine Ehrlichkeitsschranke: die konkrete Windows-Ursache blieb unbewiesen, daher wurden Diagnostiktests und Diagnoseausgabe verbessert statt spekulativer Produktionskorrekturen. RUN-8 nutzte spätere CI-Evidenz, um einen abgrenzbaren Interpreter-Fehler gezielt zu korrigieren. Der aktuelle Plattformstatus meldet beide Windows-Wheel-Jobs als grün; gespeicherte Rohlogs des erfolgreichen Nachlaufs fehlen in den untersuchten Artefakten.
- **[RISIKO]** RUN-7s gewünschter Leitfaden und Verlinkungen sind in `f926a9b3` umgesetzt; ein Abschlussbericht und die geforderten grünen Dokumentations-Gates sind in den verfügbaren Artefakten nicht nachgewiesen. RUN-9 hat dagegen einen vollständigen Bericht samt dokumentierten Prüfresultaten erstellt, aber dessen Verifikationsprotokoll enthält eine abweichende Prüfumgebung: zuerst ein Sandbox-Fehlschlag, danach erfolgreicher Lauf außerhalb der Sandbox.
- **[ABWEICHUNG]** Die forensische Git-Prüfung findet in `ANALYSIS_GUTACHTEN_0.1.4.md:26,51` einen Richtungsfehler: Dort steht, `main` liege zwei Commits *hinter* `v0.1.4`; in der Elternkette ist der Tag Vorfahr und die damalige Spitze zwei Commits *vor* dem Tag. Die damaligen `origin/main`- und RUN-9-HEAD-Angaben sind dagegen durch Reflog und Commit-Eltern bestätigt.

## 2. Prüfstand und Methode

Die Fallstudien sind getrennte Untersuchungseinheiten. **Ist** bezeichnet hier direkt sichtbare Dateien, Diffs, Commit-Verläufe oder in Artefakten protokollierte Prüfergebnisse. **Hypothese** bezeichnet eine plausible Prozesswirkung. **Evidenzlücke** bezeichnet fehlende Daten. Abschlussberichte und CI-Statusdateien sind selbst Repository-Artefakte; für externe Läufe ohne Rohlogs sind ihre Angaben als dokumentierte Ergebnisse, nicht als unabhängig erneut beobachtete Ausführung, behandelt.

Vor Beginn war `git status --short` leer. `docs/tgd/README.md` §4.1 beschreibt Klasse 1 als aktuelles RUN-Dokument, Klasse 2 als getrennt zu haltendes Folge-RUN und Klasse 3 als fremde Altlast mit Stopp-Reaktion. In diesem Pre-Flight gab es keine lokalen Abweichungen einzuordnen. Das Analyseziel `docs/misc/lake/ANALYSIS_TGD-CASE-STUDIES_0.1.4.md` existierte nicht.

Lokal sichtbare Referenzen: `main` bei `3b07675e`, `origin/main` bei `340d5584`, `experimental` und `origin/experimental` bei `c27a2f9f`, Tag `v0.1.4` bei `c82b7904`. `pyproject.toml:7` meldet Version `0.1.4`. `git rev-list --count c82b7904..HEAD` ergibt fünf Commits nach dem Release-Tag; `origin/main` liegt drei Commits nach dem Tag und `main` zwei Commits vor `origin/main`. RUN-10-Vorbereitung erfolgte in `fc1ea443` und `3b07675e`; beide enthalten nur Änderungen an `RUN-10.md`. Dies sind lokale Clone-/Ref-Befunde, kein frischer Serverabgleich. Der lokale Reflog protokolliert ein `origin/main`-Update auf `340d5584` um 22:34 CET; auch das belegt nur den Zustand dieses Klons.

Es erfolgte keine externe Recherche und keine vollständige Testausführung. Die Verifikation am Ende dieses Berichts umfasst nur die vorgesehenen DocFrame- und DocEnsurance-Dokumentprüfungen. Die Commit-Reihenfolge unterstützt eine Rekonstruktion der dokumentierten Arbeitsprodukte, beweist jedoch keine Identität, tatsächliche Gesprächswechsel oder Kausalität.

## 3. Historischer Entwicklungskontext

`ANALYSIS_TGD-EXPERIMENTS.md` §§2–3 zeichnet frühe Zyklen von informellen Analysen und Hypothesen (`GEMINI-*`) hin zu expliziten Red-/Green-/Audit-/Living-Docs-Rollen nach. Die Tabelle in §2.1 dokumentiert konkrete Abweichungen: vorab bereitgelegte Folgeartefakte in früheren Commits, eine nicht erkannte lokale `presets.py`-Änderung, die in Green zu breiten DocFrame-Folgeänderungen führte, und Scope-/Phasenunklarheit beim Audit-Rücksprung. Dies sind historische Rekonstruktionen in einem Analysebericht; sie sind nicht nachträglich als Regelbefolgung zu behandeln.

RUN-1 fügte eine ausgearbeitete Audit-Rückführung hinzu. RUN-7 entstand anschließend als Antwort auf zwei dort benannte Reibungspunkte: gemeinsamer Lauf für unabhängige Bugs und breite Referenzlisten mit doppeltem Lesen. Der neue RUN-Leitfaden operationalisiert Must-Read/On-Demand, knappe Steuerungsdeltas, Einzel-Scope-Zyklen und Schichtung. Die zusätzlichen Abschlussberichte RUN-2 und RUN-3 protokollieren später jeweils mehrere SRP-Teilzyklen: RUN-2a..2c mit je einem Produktivmodul je Green-Schritt; RUN-3a..3e für fünf Fehlercluster, darunter Test-only- und Diagnose-Schritte. Beide Berichte nennen ausstehende externe Windows-CI-Punkte. Das sind weitere dokumentierte Beispiele für Schichtung und ehrliche Plattformgrenzen; als Abschlussberichte wurden sie nicht in die Fünf-Fall-Vergleichsmatrix aufgenommen. RUN-4 und RUN-8 zeigen anschließend engere Diagnose- beziehungsweise Fix-Aufträge. Diese Reihenfolge belegt die Dokumentationsentwicklung und Beispiele der Nutzung; sie belegt nicht, dass allein die neue Konvention die späteren Abläufe verursacht hat.

## 4. Fallstudie A — Voll-autonomer Orchestrierungszyklus

### 4.1 Auftrag, Ausgangsstand und Knotenabfolge

`orchestrator_attempt_2/RUN-1.md` §§1–3 (Ausgangsstand `27e9ee00`) bündelt `BUG-008` (DocFrame/DocEnsurance) und `BUG-009` (CI-Doku-Gate); `BUG-004` und Windows-CI waren ausdrücklich out of scope. `RUN-1_SUMMARY.md:17,43-51` protokolliert die Kette:

| Knoten / Schritt | Commit | Direkt belegbarer Inhalt |
|---|---|---|
| HYPOTHESIS | `1b59eaf3` | Hypothese und Entscheidungsartefakt für beide Bugs |
| PHASE_RED | `1a873162` | eingefrorene Tests für beide Bugs |
| PHASE_GREEN | `3f8c697e` | Implementierung; Eskalation zweier Fixture-Widersprüche |
| GREEN_AUDIT | `d053f52c` | Fixture-Korrektur laut Commit; keine Assertion-Edits im Committext |
| LIVING_DOCS | `ec0fe98a` | Guides und Bug-Tracking abgeglichen |
| E5a-Hygiene | `153dddd4` | Audit-Datei nach `RESOLVED` archiviert |

Die Summary meldet für den ersten Green-Schritt 52/54 bestandene BUG-008-Verträge, zwei Widersprüche in `test_bug_008_foot_and_ruleset.py`, danach `RESOLVED`, null Assertion-Edits und 54 bestandene Tests (`RUN-1_SUMMARY.md:35-37`). Sie protokolliert ferner die abschließende Suite mit 2071 passed, 12 skipped, 102 deselected und 6 warnings (`:55-68`). Diese Prüfergebnisse sind im Abschlussbericht dokumentiert; die Ausführung wurde in dieser Analyse nicht wiederholt.

### 4.2 Übergaben, Grenzen und Audit

**Ist:** Die Handoff-Artefakte waren Hypothese, eingefrorene Tests, `tests/GREEN_AUDIT.md` und das archivierte Auditprotokoll (`RUN-1_SUMMARY.md:72-75`; `GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md`, Abschnitte „Audit-Reproduktion“ und „Verdict“). Der Audit-Eingang benennt als Widersprüche ein überschattetes `model="Neon"`-Attribut und ein `warning`-only-Fragment bei `CUBIE_DOC_RULES`. Der Statuswechsel von 52/54 zu 54/54 wird sowohl im Report als auch in den Commit-Nachrichten gestützt. Die commitweise Aufteilung machte den Änderungsumfang nach Knoten sichtbar.

**Grenze:** Die Behauptung frischer Agentenkontexte stammt aus der RUN-/Abschlussdokumentation. Git-Historie kann nicht zeigen, wer welche Änderung in welchem Kontext verfasst hat. Die Commits belegen Null Netto-Assertion-Änderungen im Audit-Diff, nicht zwingend alle nicht committeten Zwischenversuche.

**Scope-Kombination:** Der RUN nahm zwei unterschiedliche Änderungsbereiche in denselben Makrozyklus auf. Als Vorteil sind gemeinsamer Start-/Abschlussaufwand und ein übergreifender Orchestrierungstest plausibel; als Nachteil steigen Kontext-, Review- und Audit-Radius. Die Diffs zeigen dennoch getrennte Test- und Produktionsbereiche: DocFrame/DocEnsurance versus `scripts/classify_ci_changes.py` und `.github/workflows/ci.yml`. RUN-7 §2 bezeichnet diese Mischung später als strukturelle Reibung und empfiehlt SRP-Zyklen. Kein Artefakt misst, ob der kombinierte Lauf mehr Defekte oder Verzögerung verursachte. Daher: dokumentierte Abweichung vom späteren Zuschnittsprinzip, nicht nachträglicher Beweis eines Fehlers.

**Reibung:** `RUN-1_SUMMARY.md:78-82` hält DocFrame-CLI-Sync über `DOC_EXCLUDES`, Markdown-Link-Parsing bei Klammern in Dateinamen, Unterschiede zwischen dokumentiertem und Test-ruff-Profil sowie ein fehlendes PyYAML fest. Dies sind konkrete Beobachtungen und Folgeaufwände, keine allgemeinen Aussagen zur TGD-Effizienz.

## 5. Fallstudie B — Diagnose- und Verifikationszyklus unter Windows

`RUN-4.md` und `ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md` untersuchten bei Ausgangscommit `37854bd9` einen fehlenden `pytest.xml`-Bericht im Wheel-Job `windows-2022`. Die Analyse unterschied belegte Fehlerstelle und plausible Interpreter-Drift: derselbe CI-Lauf bestand einen Smoke-Test, während ein Study-Test nach `archive_adapters` fehlschlug; die Analyse fand ein Umschreiben von `sys.executable` auf `python.exe`, konnte Windows-`venvlauncher.exe`-Verhalten aber nicht unter Linux falsifizieren (`ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md` §§1–2). Der eigentliche Windows-Root-Cause blieb daher offen.

**Ist:** Gemäß RUN-4-Zusammenfassung (`RUN-4_SUMMARY.md:12-17`) wurden vier Linux-deterministische Tests für fehlende und ungültige XML-Berichte angelegt (Commit `73ca475e`, zunächst vier Fehler), anschließend begrenzte Prozessdiagnostik mit Exit-Code, Kommando sowie den letzten 1000 Zeichen von `stderr`/`stdout` implementiert (Commit `2a59c86e`). Der Code-/Testscope lag in den Experiment-Paketen; `src/qb_cubie/` und `scripts/check_wheel.py` blieben unverändert. `CI_PLATFORM_STATUS.md` wurde in `0b0c7542` um den offenen Windows-Actions-Vorbehalt ergänzt.

**Bewertung des Verzichts:** Keine ungeprüfte Reparatur an `_adapters.py` oder Wheel-Skript vorzunehmen war angemessen zur vorhandenen Evidenz: Der Fehler trat auf einer Plattform auf, deren Prozessauflösung lokal nicht reproduzierbar war. Der Zyklus verbesserte zunächst Beobachtbarkeit und Regressionstests. Die Summary meldet 2087 passed, 12 skipped, 102 deselected; der ausstehende GitHub-Actions-Lauf wird ausdrücklich nicht als bestätigt ausgegeben (`RUN-4_SUMMARY.md:29-38`). Dies stützt die Qualität einer konkreten Zurückhaltung, beweist jedoch keine generelle Überlegenheit dieses Prozessmusters.

## 6. Fallstudie C — Entwicklung der RUN-Dokument-Konventionen

`RUN-7.md` fordert einen Living-Docs-Schritt mit `src/ = 0`, `tests/ = 0`, einem neuen `DEV-GUIDE_Run-Documents.md`, Anpassungen an TGD-Übersichten und grünen, idempotenten DocFrame-/DocEnsurance-Gates. Begründung: RUN-1 hatte unabhängige Bugs gekoppelt; breite Pflichtreferenzen förderten Doppel-Lesen (`RUN-7.md:18-46`).

**Umgesetzt:** Commit `f926a9b3` änderte 13 Dokumentationsdateien: neuer Leitfaden mit 252 Zeilen, Anpassungen an `GUIDE_TGD.md`, `docs/tgd/README.md`, Projektprofil und Indizes. Commit `daef9bee` korrigierte eine weitere Leitfadenzeile. Die aktuelle `docs/dev/DEV-GUIDE_Run-Documents.md` enthält Einzel-, Vollzyklus- und Serienvorlagen sowie Must-Read/On-Demand-Disziplin; `docs/tgd/README.md` §4.2 referenziert SRP, iterative/geschichtete Zyklen und sequenzielles Arbeiten. Das entspricht dem sachlichen Kern des Auftrags.

**Nicht nachgewiesen:** Es gibt keinen RUN-7-Abschlussbericht in den verfügbaren Run-Artefakten und keinen zuordenbaren Prüfprotokoll-Commit für idempotentes Update, DocFrame-Check und DocEnsurance-Check. `f926a9b3` enthält die Guide-Änderung und mehrere Index-/Docs-Dateien, aber das allein beweist nicht, dass sämtliche Abnahmekriterien ausgeführt wurden. Ein späteres, separates Berichtsdokument (RUN-9) erwähnt die aktuellen Leitfäden, ist aber kein rückwirkender RUN-7-Abschlussnachweis.

**Ursprung der Regeln:** Die SRP-Begründung geht nachvollziehbar auf RUN-1 zurück. Die Must-Read/On-Demand-Konvention reagiert auf dokumentierte Doppel-Lese-Bedenken. Ob sie Token oder Laufzeit spart, bleibt mangels vergleichbarer Messdaten Hypothese. Die sequenzielle Workspace-Regel ist zusätzlich eine präventive Designentscheidung, gestützt auf die dokumentierte 3-Klassen-Triage, nicht auf einen in RUN-7 gemessenen Parallelitätsvorfall.

## 7. Fallstudie D — Fokussierter Windows-Wheel-Zyklus

RUN-8 knüpfte an die in RUN-4 sichtbar gewordene Interpreter-Hypothese an. Die CI-Daten in `CI-DATA-4.md` zeigten den internen Aufruf über den Basis-Python-Pfad mit `No module named pytest`; `RUN-8.md:11-17, 22-33` fokussierte genau diesen Fehler und verlangte Linux-deterministische Regression, minimale Korrektur sowie ausstehende Windows-Bestätigung.

| Schritt | Commit | Evidenz |
|---|---|---|
| PHASE_RED | `b247adb8` | Regressionstest reproduziert Interpreter-Drift in gefrorenen Developer-Adaptern |
| PHASE_GREEN | `602ff9af` | Bare `python` wird gegen aktiven Venv-Interpreter aufgelöst |
| LIVING_DOCS | `c27a2f9f` | CI-Status dokumentiert Fix und offene Windows-Wheel-Bestätigung |

Diese Kette ist in der Git-Historie vorhanden; RUN-8 selbst nennt Einzelagenten-Modus und `PHASE_RED → PHASE_GREEN → LIVING_DOCS`. Die späteren RUN-10-Anforderungen adressieren gerade die Trennung zwischen Auftrag, Umsetzung und erfolgreicher externer Ausführung. Der Fix-Commit folgt auf den Regressionstest, danach wurde der Plattformstatus aktualisiert. Das stützt Scope-Fokussierung und gezielte Regressionstests.

**Späterer Status und Verifikationsgrenze:** Bei `c27a2f9f` hielt `CI_PLATFORM_STATUS.md` die `Wheel / windows-2022`-Bestätigung für Python 3.13 und 3.14 noch ausdrücklich für ausstehend. Im Release-Commit `c82b7904` wurde dieser Detailabschnitt entfernt und die Matrixzeile durch ✅-Status für beide Windows-Versionen ersetzt; `CI_PLATFORM_STATUS.md:31-36` im aktuellen Stand sagt, Wheel- und Repository-CI seien grün. Das ist eine spätere, datierbare Repository-Aussage und stützt, dass eine Bestätigung nach RUN-8 gemeldet wurde. Die Änderung enthält weder GitHub-Run-ID noch Log-Link; die gespeicherten Rohdaten `docs/misc/lake/CI-DATA-4.md:142-155` zeigen nur den fehlgeschlagenen Vor-Fix-Lauf. Somit ist die finale Windows-Bestätigung im aktuellen Status dokumentiert, aber mit den vorliegenden Dateien nicht unabhängig nachprüfbar. Die drei RUN-8-Commits liegen in der Abstammung des Release-Tags und der aktuellen `main`-Historie; sie entstanden zuerst auf `experimental`.

## 8. Fallstudie E — Analysezyklus 0.1.4

`RUN-9.md` nennt `265bded5` als Ausgangspunkt, rein lesenden Auftrag und genau ein Analyseziel. Der Commit ist ein Nachfolger von `v0.1.4` und fügte den Windows-Schnellstart hinzu. `git diff c82b7904..265bded5` umfasst 52 Dateien mit 244 Einfügungen und einer Löschung: überwiegend DocFrame-Link-/Footer-Sync sowie die neue 190-zeilige `docs/GUIDE_Quick-Start-on-Windows.md`. Der Guide sagt im Erprobungshinweis (Zeilen 13-18), der Weg `winget`/`uv` sei vom Projektverantwortlichen auf Windows erfolgreich verifiziert, aber nicht auf vielen Konfigurationen getestet worden. Das ist eine begrenzte Selbstauskunft, kein breiter Windows-Supportnachweis.

Die lokale Folge ist `bf5f45d9` (RUN-9-Vorbereitung), `340d5584` (Analysebericht) und danach zwei RUN-10-Vorbereitungscommits. Auf dem späteren aktuellen HEAD `3b07675e` ergibt `git diff 265bded5..HEAD` genau drei neu hinzugefügte versionierte Dateien: RUN-9, dessen Analysebericht und RUN-10; die seit dem RUN-9-Ausgangspunkt untersuchten Commits ändern keinen Source-, Test- oder Workflow-Pfad. Der Zielbericht `ANALYSIS_GUTACHTEN_0.1.4.md` hat einen Provenance-Header, Methodik und Quellenbasis; §6 protokolliert Update zweimal mit `Updated 0 file(s)`, DocFrame-/DocEnsurance-Checks `OK`, gezielte Tests und Schreibgrenze.

**Konkrete Prüfergebnisse laut Bericht:** Ein erster fokussierter Testlauf schlug im `test_docs_code_examples` fehl, weil in der Sandbox kein temporäres venv unter `/home/symphonie/.cache/uv` angelegt werden konnte; der identische Wiederholungslauf außerhalb der Sandbox bestand mit 54 Tests. Die Reporttabellen trennen beides und behaupten keinen grünen ersten Lauf. Diese Transparenz ist ein brauchbares Provenance-Muster. Die Analyse selbst ist in diesem Lauf nicht wiederholt worden.

**Forensische Konsistenzprüfung des RUN-9-Berichts:** `ANALYSIS_GUTACHTEN_0.1.4.md:26,51` sagt, `main` liege zwei Commits *hinter* `v0.1.4`. Das widerspricht dem eigenen Bericht (`:17, :49`: Tag sei Vorfahr von HEAD) und ist verkehrt: Die Elternkette lautet `c82b7904 → 265bded5 → bf5f45d9`; die Spitze `bf5f45d9` lag zwei Commits *vor* dem Tag. Diese Abweichung ist durch Git-Objekte eindeutig feststellbar. Andere Snapshot-Angaben stimmen: `RUN-9.md`-Ausgang `265bded5` war damaliges `origin/main`; `bf5f45d9` fügte nur `RUN-9.md` hinzu; `340d5584` fügte allein den Analysebericht hinzu. Der Reflog notiert das anschließende lokale `origin/main`-Update auf 340.

`RUN-9.md:9` ordnet den Entwurf einer ChatGPT-Web-Konversation zu, lässt Modell und Effort aber unbekannt. Git bestätigt nur, dass der RUN-9-Entwurf als einzelnes Commit `bf5f45d9` vom Git-Autor `Chronuid` committed wurde; der folgende Analysebericht ist ein einzelnes Commit `340d5584` desselben Git-Autors. Git-Autorenschaft beweist weder die verwendete Web-App noch die Texturheberschaft. RUN-9 verlinkt kein Konversationstranskript; auch die getrackten Dateinamen enthalten keinen offensichtlichen ChatGPT-/Transkript-Artefaktpfad. Gesprächsinhalt, Entstehungszeit und Modell lassen sich deshalb aus diesem Git-Bestand nicht prüfen. Der RUN-9-Ausführungsauftrag „GPT-6-Luna / High“ ist eine Soll-Vorgabe; das Resultat setzt den Header auf GPT-6 mit nicht verifizierter Variante und `effort="unbekannt"` (`ANALYSIS_GUTACHTEN_0.1.4.md:1-8`). Das behandelt nicht verfügbare Laufzeitdaten angemessen.

**Einschränkungen:** Der Bericht sagt ausdrücklich, dass weder externe CI noch native Windows-Ausführung oder externe Recherche stattfanden. RUN-9 hat breite Anforderungen und einen 338-Zeilen-Auftrag; ob dies gegenüber einer knapperen RUN-Vorlage mehr Kontextkosten verursachte, ist nicht messbar. Die lokal verfügbaren `origin/*`-Referenzen und Reflogs belegen nicht den gegenwärtigen Serverzustand.

## 9. Vergleichende Auswertung

„Gut belegt“ bezieht sich auf Repository-Artefakte und dokumentierte Prüfergebnisse, nicht auf eine unabhängige Beobachtung der Agentenlaufzeit.

| Dimension | A — RUN-1 | B — RUN-4 | C — RUN-7 | D — RUN-8 | E — RUN-9 |
|---|---|---|---|---|---|
| Auftragsklarheit | Zwei benannte Bugs, aber zwei Domänen | Fehlerbild und Ehrlichkeitsschranke präzise | Dokumentationsziele/Schreibgrenze klar | Ein konkreter Wheel-Fehler | Analyseumfang und Schreibziel sehr ausführlich |
| Scope-Abgrenzung | Bewusst zwei Bugs gekoppelt | Eng: Diagnostik; Root-Cause offen | Reiner Dokumentationsauftrag | Enger Interpreter-Fix | Rein lesende Repository-Analyse |
| Knotenabfolge | Alle Schritte als Commits/Artefakte berichtet | Analyse, Red, Green, Docs protokolliert | Living-Docs-Änderungen sichtbar; Abschlussprüfung offen | Red, Green, Docs durch Commits sichtbar | Analysebericht und Verifikation protokolliert |
| Artefaktübergaben | Hypothese, Tests, Audit-Protokoll | Analysebericht, Regressionstests, Statusdoku | Leitfaden/Indizes; kein Abschlussreport | CI-Daten, Regressionstest, Status | Run, Analysebericht, Quellen-/Prüftabelle |
| Kontextdisziplin | Frische Kontexte behauptet, nicht aus Git beweisbar | Rollen dokumentiert; Runtime nicht unabhängig belegt | Vorgabe im Guide | Einzelagentenauftrag | Bericht mit Synthesebasis |
| Schreibgrenzen | Commit-Diffs pro Knoten aussagekräftig | `src/` und Wheel-Skript laut Diff unverändert | Nur Doku-Dateien in Commit; keine vollständigen Prüflogs | Tests, Experiment-Code, Status im Scope | Nur Zielbericht laut Abschlussbericht |
| Audit-Verwendung | Ein `RESOLVED`-Fall, null Assertion-Edits berichtet | Kein Audit; Diagnosepfad genügte | Kein Audit erforderlich | Kein Audit berichtet | Kein Audit; Leselauf |
| Verifikation | Abschluss-Suite protokolliert | Linux-Tests protokolliert; Windows offen | Vorgesehene Gates nicht nachgewiesen | Lokale Tests; aktueller Status meldet CI grün, Rohlog fehlt | Dokument-Gates und 54 gezielte Tests protokolliert |
| Provenance | Commitfolge reichhaltig; Rollen nur selbstberichtet | Run-/Analyse-/Summary-Kette | Auftrag und Zielcommits, kein Abschlussreport | Ausgang, Fehlerlog und drei Ergebniscommits | Umfassender Header/Prüftabelle; Baseline-Richtungsfehler; ChatGPT-Web-Ursprung nicht unabhängig belegt |
| Dokumentierte Reibung | DocFrame/ruff/Abhängigkeitsthemen | Plattformreproduktion begrenzt | Kostenwirkung ungeprüft | Windows-Runner-Bestätigung nach Commit c82 berichtet, Rohlog fehlt | Sandboxlimit im ersten Testlauf |
| Evidenzqualität | Hoch für Diff/Tests; begrenzt für Kontextrollen | Hoch für Diagnoseentscheidung, begrenzt für externe Plattform | Hoch für Umsetzung, niedrig für Abnahme | Hoch für lokale Änderung, begrenzt für externe Wirkung | Gut für Analyseprovenance, keine CI-/Remote-Verifikation |

## 10. Wiederkehrende Muster und Gegenbefunde

### 10.1 Durch mehrere Fälle gestützt

- **Explizite Artefakte unterstützen nachvollziehbare Übergaben:** A nutzt Hypothese, Test-Freeze und Audit; B nutzt Analyse und Regressionstests; D nutzt CI-Fehlerdaten, Test und Statusdokument. Dass dies tatsächlich Kontextverlust reduzierte, ist nicht gemessen.
- **Fokussierte Regressionstests machen einen konkreten Fehler reproduzierbar:** B fügt vier Diagnostikfälle hinzu; D testet Interpreter-Drift; A bearbeitet zwei konkrete Fixture-Widersprüche. Drei unabhängige Fälle zeigen die Test-Artefakte, aber keine vergleichbare Defektquote.
- **Geschichtete beziehungsweise SRP-Zyklen treten wiederholt in den Zusatzberichten auf:** RUN-2_SUMMARY beschreibt drei Teilzyklen; RUN-3_SUMMARY beschreibt fünf Cluster-Zyklen. Ihre Angaben zu minimalen Diffs und Tests sind berichtete lokale Ergebnisse. Die Berichte stammen aus demselben Projekt-/Orchestrierungskontext und sind daher keine unabhängige Replikation.
- **Verifikationsstatus ist zeitgebunden und muss versioniert gelesen werden:** B und RUN-8 bei `c27a2f9f` ließen Windows-Wheel-CI offen. Release-Commit `c82b7904` aktualisierte den Plattformstatus später auf grün; zugehörige Rohlogs fehlen hier. E protokolliert getrennt den Sandboxfehler und erfolgreichen Wiederholungslauf. Statusaussagen dürfen daher nicht ohne Commit-Stand verglichen werden.
- **Prozessregeln sind teils Konventionen:** Freigaben, Kontext-Reset und Schreibrechte beruhen auf RUN-/Node-Anweisungen plus nachträglichem Diff. Git belegt Änderungen, setzt Rollenrechte aber nicht technisch durch.

### 10.2 Hypothesen, nicht etablierte Befunde

- SRP-Zyklen könnten Review- und Audit-Radius senken (C formuliert dies nach A; D ist fokussiert), doch gemessene Reviewzeit oder Rework-Vergleich fehlt.
- Must-Read/On-Demand könnte doppeltes Lesen und Kontextverbrauch reduzieren; es fehlen Token-, Laufzeit- und Vergleichsdaten.
- Frische Kontexte könnten Confirmation Bias verringern; die Protokolle dokumentieren eine Absicht, aber weder unabhängige Beobachtung noch Kontrollgruppe.
- GREEN_AUDIT kann einen Prüf-Widerspruch geordnet zurückführen; A ist ein konkreter positiver Fall. In den weiteren Fällen war kein Audit nötig, sodass Vergleich und Fehlerrate unbekannt bleiben.
- RUN-9 zeigt, dass ein eigenständiger Analysebericht samt Prüfprotokoll übergabefähig sein kann. Ob Umfang und Struktur im Folgezyklus tatsächlich weiterverwendet wurden, ist noch nicht belegt.

### 10.3 Gegenbefunde und alternative Erklärungen

- Die Kopplung zweier Bereiche in RUN-1 erzeugte laut RUN-7 zusätzliche Scope-Reibung; gleichzeitig blieben Implementierungsbereiche in getrennten Dateien und Commits. Ein breiter Makro-Scope führt daher nicht zwingend zu untrennbaren Diffs.
- Der umfangreiche RUN-10-Auftrag fordert alle verfügbaren Summaries und Artefakte und steht damit selbst in Spannung zur späteren „schlanker RUN“-Empfehlung. Bei retrospektiver Mehrfallanalyse kann diese Breite sachlich nötig sein; ihr Aufwand wurde nicht protokolliert.
- RUN-7 erforderte viele Dokumentationsänderungen und dokumentiert keine Abschlussgates. Mehr Prozessdokumentation kann Orientierung schaffen, erzeugt aber Pflege- und Abnahmelast.
- RUN-4s Nicht-Fix war zunächst nur Diagnosehärtung; der konkrete Fehler blieb bestehen, bis weitere Evidenz RUN-8 ermöglichte. Das ist ein notwendiger Erkenntnisschritt, aber zusätzliche Lauf- und Übergabearbeit.
- Git zeigt nur festgeschriebene Zustände. Verworfenes, uncommittetes Arbeiten, manuelle Interventionen, tatsächliche Lesemengen und Rollenidentität bleiben mögliche alternative Erklärungen.

## 11. Risiken und Evidenzlücken

- **[RISIKO] Keine Laufzeitmessdaten:** Tokenverbrauch, Kontextkosten, Übergabeverlust, Review-Aufwand, Rework und Dauer sind nicht vergleichbar dokumentiert.
- **[RISIKO] Windows-CI-Provenance:** `CI_PLATFORM_STATUS.md:33-36` meldet aktuell Windows-Wheel-/Repository-Erfolge; erfolgreiche Actions-Rohlogs oder Run-IDs sind in den untersuchten Artefakten nicht abgelegt. `CI-DATA-4.md` ist ein fehlgeschlagener Vor-Fix-Lauf.
- **[HINWEIS] RUN-7-Abnahme:** Umsetzung sichtbar, aber fehlender Abschlussbericht und fehlendes Gate-Protokoll lassen vollständige RUN-Erfüllung offen.
- **[HINWEIS] Akteurs-Provenance:** Commit-Autor, Commitfolge oder Summary-Text sind kein unabhängiger Beleg für tatsächliche Agentenidentität oder Kontext-Reset.
- **[ABWEICHUNG] RUN-9 Baseline-Topologie:** `ANALYSIS_GUTACHTEN_0.1.4.md:26,51` vertauscht „vor“ und „hinter“ für `main` gegenüber Tag `v0.1.4`; Elternkette und Commitzählung widerlegen die Formulierung.
- **[HINWEIS] ChatGPT-Web-Provenance:** RUN-9 benennt eine Web-Konversation als Herkunft, aber kein versioniertes Transkript wurde gefunden. Git kann diese Zuschreibung weder bestätigen noch widerlegen.
- **[HINWEIS] Selektionsverzerrung:** RUN-10 wählt fünf dokumentierte Fälle aus. Erfolgreiche oder gut protokollierte Fälle können gegenüber abgebrochenen und schlecht dokumentierten Läufen überrepräsentiert sein.
- **[HINWEIS] Historische Analyse:** `ANALYSIS_TGD-EXPERIMENTS.md` ist eine wertvolle Ausgangsbasis, aber ihre eigenen Rekonstruktionen wurden für diesen Bericht nicht vollständig auf jede historische Quelldatei zurückgeführt.

Nicht belegte Kennzahlen: Tokenkosten, allgemeine Fehlerreduktion, Autonomiegrad, Produktivitätsgewinn, kausaler Effekt der Schreibgrenzen oder Skalierbarkeit. Sie werden nicht geschätzt.

## 12. Deep-Research-Übergabe

Die fünf Felder aus `ANALYSIS_GUTACHTEN_0.1.4.md` §10.4 bleiben maßgeblich: TGD-Vergleich mit TDD/ATDD und Feedbackmodellen; Reichweite formaler Qualitätsgates; Verhältnis gezielter Negativtests zu Mutation Testing; Provenance agentischer Arbeit; Messung von Prozesskosten.

Empirische Anknüpfung aus diesen Fällen:

1. Welche Befunde aus TDD-/ATDD- und Prozessforschung erklären die Wirkung expliziter Phasengrenzen und eines Audit-Rücksprungs? A liefert einen dokumentierten Konfliktfall, aber keine Kontrollgruppe.
2. Was belegt ein sequenzieller Commit-/Diff-Verlauf über Freeze-Einhaltung, und welche zusätzliche Audit-Trail-Daten braucht man, um tatsächliche Rollenbeiträge und Zwischenversuche zuzuordnen?
3. Wie messen Studien Aufwand und Nutzen enger Einzel-Scope-Zyklen gegenüber einem kombinierten Zyklus? RUN-1 und RUN-2/3 bieten Fallkontraste, aber keine vergleichbaren Zeit-/Rework-Daten.
4. Welche Befunde gibt es zu Informationsverlust, Redundanz und Kosten expliziter Handoffs beziehungsweise frischer Agentenkontexte? Die Repository-Fälle belegen Artefakte, nicht verbrauchte Tokens oder verlorene Information.
5. Welche empirischen Grenzen haben deterministische Tests, wenn ein Produktionsfehler an ein plattformspezifisches Prozessmodell gebunden ist? RUN-4/8 trennen lokale Reproduktion von Windows-Bestätigung.
6. Welche Mindestangaben für Provenance und Verifikation ermöglichen spätere Replikation, ohne aus jeder Änderung einen umfangreichen Bericht zu machen? RUN-7-Abnahmelücke und RUN-9-Prüftabelle liefern konkrete Fälle.

Externe Untersuchung soll Quellen mit vollständigen bibliografischen Daten und eindeutiger Zuordnung verwenden und Befunde aus Repository, Literatur und daraus abgeleiteten Empfehlungen getrennt halten. Keine externe Recherche wurde hier vorgenommen.

## 13. Threads of Validity / Gültigkeitsgrenzen

- **Gut belegt:** Dateien, commitbezogene Änderungen, lokale Branch-/Tag-Referenzen, dokumentierte Testausgaben und explizite offene Verifikationspunkte.
- **Eingeschränkt:** Ergebnisse älterer Run-Zusammenfassungen wurden nicht vollständig erneut ausgeführt; teils fehlen rohe CI-Logs in den untersuchten Berichtsketten.
- **Nicht belegt:** Reale Identität und Unabhängigkeit der Agenten, tatsächliche Kontext-Resets, nicht committete Versuche, kausale Prozesswirkung und Generalisierung auf andere Projekte.
- **Fallauswahl:** Fünf vorgegebene Läufe, keine Zufallsstichprobe und kein Vergleich gegen alternative Prozessmodelle.
- **Reproduzierbarkeit:** Externe Windows-CI und Remote-Zustand wurden nicht abgefragt; RUN-9-Tests wurden nicht wiederholt.

## 14. Quellen und Provenance

Zentrale Fallquellen (relative Pfade ab Repository-Root):

- `docs/misc/runs/RUN-10.md` §§2–10 — Untersuchungsauftrag und Grenzen.
- `docs/misc/runs/orchestrator_attempt_2/RUN-2_SUMMARY.md` §§1–4 und `RUN-3_SUMMARY.md` §§1–4 — ergänzende SRP-/Schichtungsfälle, außerhalb der Fünf-Fall-Matrix.
- `docs/misc/runs/orchestrator_attempt_2/RUN-1.md` §§1–3; `RUN-1_SUMMARY.md:17-82`; `HYPOTHESIS_BUG-008_BUG-009.md`; `docs/misc/lake/GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md` — Fall A.
- `docs/misc/runs/orchestrator_attempt_2/RUN-4.md`; `RUN-4_SUMMARY.md:6-38`; `ANALYSIS_WHEEL_WINDOWS_PYTEST_XML.md` §§1–4; `docs/misc/lake/CI-Data-3_Wheel_windows-2022_Python_3.13.md` — Fall B.
- `docs/misc/runs/RUN-7.md:1-67`; `docs/dev/DEV-GUIDE_Run-Documents.md`; `docs/GUIDE_TGD.md`; `docs/tgd/README.md` §4.2 — Fall C.
- `docs/misc/runs/RUN-8.md:1-45`; `docs/misc/lake/CI-DATA-4.md:142-155`; `CI_PLATFORM_STATUS.md:31-36`; Commits `b247adb8`, `602ff9af`, `c27a2f9f`, `c82b7904` — Fall D.
- `docs/misc/runs/RUN-9.md` §§1–7; `docs/misc/lake/ANALYSIS_GUTACHTEN_0.1.4.md` §§1–13; `GUTACHTEN.md`; `docs/GUIDE_Quick-Start-on-Windows.md:13-18`; `CI_PLATFORM_STATUS.md:31-36` — Fall E und fortgeschriebener Baseline-/Plattformstand.
- `docs/misc/lake/ANALYSIS_TGD-EXPERIMENTS.md` §§2–3 — historischer Kontext.
- `docs/tgd/README.md` §§4.1–4.3; `docs/dev/DEV-GUIDE_TGD-Workflow.md`; `pyproject.toml:7` — Prozesskonventionen und Paketversion.

Git-Belege: lokale `git status`, `git branch -avv`, `git tag`, `git log`, `git show`, `git reflog`, `git rev-list`, `git diff` und `git merge-base`. Relevante Ketten: A `27e9ee00` → `1b59eaf3` → `1a873162` → `3f8c697e` → `d053f52c` → `ec0fe98a` → `153dddd4`; B `15946529` → `73ca475e` → `2a59c86e` → `0b0c7542`; C `f926a9b3`, `daef9bee`; D `b247adb8` → `602ff9af` → `c27a2f9f` → `c82b7904`; E `c82b7904` → `265bded5` → `bf5f45d9` → `340d5584`; RUN-10-Vorbereitung `fc1ea443` → `3b07675e`. Lokaler Reflog hält `origin/main=265bded5` um 21:22, `origin/main=340d5584` um 22:34 und `main=3b07675e` um 05:41 fest (CET).

**Externe Quellen:** keine.

**Nächster Schritt:** Separate Deep-Research-Untersuchung mit diesem Bericht, `ANALYSIS_GUTACHTEN_0.1.4.md` und dem historischen `GUTACHTEN.md`. Dieses Dokument erstellt kein neues Gutachten.
