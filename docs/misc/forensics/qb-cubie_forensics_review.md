<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Hydrogen" effort="High" -->
# Review & Korrekturbericht: Nachprüfung von `qb-cubie_forensics.md` (`RUN-003`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Hydrogen
- **Reasoning-Effort:** High
- **Analysedatum:** 4. Dezember 2026, ~02:45 (CET)
- **Synthesebasis:** `docs/misc/runs/RUN-003.md`, `docs/misc/runs/RUN-002.md`, `docs/misc/forensics/qb-cubie_forensics.md`, lokale Git-Historie (`git log`, `git show`, Commits `C-001`–`C-350` bis `b324e809`)
- **Stand:** qb-cubie (`v0.1.5+`, Branch `main`, Commit `b324e809`)
- **Git-Log:** `b324e809` ("docs(runs): archive RUN-002 and forensics")

---

Auftrag: `RUN-003` (`docs/misc/runs/RUN-003.md`) — Gezielte Nachprüfung des Human-Review-Befunds zu `C-250` (`4c949c34`) und den `... * ...`-Arbeitsmodus-Commits in [`qb-cubie_forensics.md`](./qb-cubie_forensics.md), Aufspüren strukturell ähnlicher Fehlinterpretationen sowie Dokumentation methodischer Korrekturen.
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **Bestätigung des Human-Review-Befunds (`C-250` / `4c949c34`):** `[FAKT]` Die Prüfung gegen die reale Git-Historie bestätigt den Befund aus `RUN-003` vollständig. `... thinking about BUG-004 ...` ist kein formales Ticket-Label, sondern ein Arbeitsmodus-Marker für die gedankliche Vorbereitungsphase (`ANALYSIS`/`HYPOTHESIS`). Inhaltlich motivierte die Beschäftigung mit `BUG-004` (und künftigen Services wie einem späteren Link-Healer/`DocSync`) die Entkopplung eines domänenneutralen `service_core` (`GEMINI-1.md`, `GEMINI-2.md`, `ANALYSIS.md` +297, `HYPOTHESIS.md` +455). Die 1-Zeilen-Änderung in `src/qb_cubie/core/services/doc_frame/presets.py:80` (`> [!Note]` $\to$ `> [!NOTE]`) glich die kanonische GitHub-Alert-Syntax an die neu angelegten `GEMINI-1/2.md`-Header an. Die Formulierung in `qb-cubie_forensics.md` (`„schmuggelte eine 1-Zeilen-Änderung“`, `„Bemerkenswerte Diskrepanz“`) verfehlt diese semantische Rolle.
2. **Systematische `... * ...`-Fehlbehandlung:** `[FAKT]` Alle **9** Commits mit dem Muster `... * ...` in der 350-Commit-Historie (`C-230`, `C-231`, `C-250`, `C-258`, `C-259`, `C-260`, `C-261`, `C-264`, `C-265`) markieren Denk-, Analyse-, Hypothesen- oder Guide-Reifungsphasen. Auch bei `C-230` (`30590e83`) bewertete das Ledger den Titel wörtlich und monierte begleitende Aufräum- und Doku-Schritte als Abweichung.
3. **Weitere gefundene Ungereimtheiten (`R-01` bis `R-07`):** Neben den `... * ...`-Commits wurden ein **harter Chronologie- und Faktenfehler unter `[FAKT]`** (`C-034` vs. `C-036` in `Style-Guide.md`), zwei wörtliche Keyword-/Subject-Kurzschlüsse (`C-022` *„async-ready-preps“*, `C-154` *„Fixed some Edge-Cases“*), Überdramatisierungen einer „glitchy“ gewachsenen Git-Historie (`C-163`–`C-171`, `C-187`/`C-188`, `C-324`, `C-327`, `C-333`) sowie eine **systemische Vermischung von `[FAKT]` und wertender `[REKONSTRUKTION]`** identifiziert.
4. **Epistemischer Status:** Gemäß `RUN-003` wird das Ledger [`qb-cubie_forensics.md`](./qb-cubie_forensics.md) vorerst nicht flächendeckend neu erstellt, sondern als **probabilistische Arbeitshypothese** behandelt und durch die vorliegende Korrektur- und Methoden-Matrix für `RUN-FORENSICS-B/C/D` präzisiert.

---

## 1. Methodische Ursachenanalyse: Warum `RUN-FORENSICS-A` zu oberflächlichen Heuristiken neigte

Die in `qb-cubie_forensics.md` beobachteten Fehleinschätzungen sind keine zufälligen Einzelfehler, sondern erklären sich aus vier methodischen Rahmenbedingungen von `RUN-FORENSICS-A`:

1. **Fehlende deterministische Verifikationssysteme (`[FAKT]`):**
   Für ein 3.052 Zeilen starkes Ledger über 350 Commits existiert derzeit kein deterministischer Prüf-Harness, der narrative Aussagen, kausale Zuschreibungen und zeitliche Bezüge gegen `git show`-Hunks verifiziert. Widersprüche zwischen Detail-Abschnitten und Konsolidierungsthesen (z. B. `C-234` als `[LÜCKE]` in Zeile 2109 vs. `[FAKT]` *„versehentlich“* in Zeile 1810, oder `C-034` vs. `C-036`) fallen ohne automatische Cross-Checks nicht auf.
2. **Unsichtbarkeit des vorgelagerten Dialogs (`Gemini-App ↔ AGY CLI`) (`[FAKT]` / `[REKONSTRUKTION]`):**
   Architektur-, Anforderungs- und Konzeptionsentscheidungen entstehen vorab im Dialog über die Gemini-App, bevor AGY-Agenten die Ergebnisse im Repository umsetzen. In Git landen dadurch nur punktuelle Manifestationen (Aufträge wie `GEMINI*.md`/`RUN-*.md`, `ANALYSIS*.md`, `HYPOTHESIS*.md`), die später häufig nach `docs/misc/lake/` verschoben und per `Cleaned up some outdated docs.` wieder aus dem sichtbaren Arbeitsbaum entfernt wurden. Wer den Commit-Graphen isoliert ohne dieses Zweischritt-Modell liest, verwechselt Arbeitsmodus-Notizen mit formalen Ticket-Spezifikationen.
3. **Literalismus & „Conventional-Commit-Bias“ (`[REKONSTRUKTION]`):**
   `RUN-FORENSICS-A` wendet implizit die Erwartungshaltung streng atomarer Conventional Commits an (Commit-Subject = vollständige Inhaltsbeschreibung; genannte Bezeichner müssen wörtlich im Diff vorkommen). Dabei belegt das Repository selbst in `C-163`–`C-170` (`klarstellung-commit-historie.md`), dass der Maintainer ~95 % der Commits manuell (inkl. `Pfeiltaste-Hoch`-Wiederholungen und informellem „Message-Board“-Stil) abgegeben hat, während formale `chore:`/`feat:`-Subjects überwiegend von eng begleiteten KI-Agenten stammten.
4. **Inflationäre Verwendung des `[FAKT]`-Labels (`[FAKT]`):**
   `RUN-002.md` §2.2 definiert `[FAKT]` strikt als *„Direkt durch Commit-Hash, Zeitstempel, Diff-Hunk oder Dateiinhalt belegt“*. In `qb-cubie_forensics.md` wird `[FAKT]` jedoch routinemäßig ganzen Sätzen vorangestellt, die neben harten Diff-Daten **kausale Unterstellungen oder Werturteile** enthalten (*„schmuggelte“*, *„tarnt“*, *„verschleiert“*, *„verschweigt“*, *„versehentlich“*, *„eigenmächtig“*, *„radikaler Kahlschlag“*).

---

## 2. Detailprüfung des Human-Review-Befunds (`C-250` & `... * ...`-Commits)

### 2.1 Fallstudie `C-250` (`4c949c34`): `... thinking about BUG-004 ...`

* **Aussagen in `qb-cubie_forensics.md`:**
  * Zeile 2128 (`Batch 5` §2): `[FAKT] Obwohl der Commit-Titel von C-250 (4c949c34) ... thinking about BUG-004 ... lautet, erwähnen weder GEMINI-1.md, GEMINI-2.md, ANALYSIS.md noch HYPOTHESIS.md den BUG-004 (0 Treffer); stattdessen konzipierte Gemini 4 Neon (Effort: High) das domänenneutrale service_core-Fundament in zwei Zyklen, während nebenbei presets.py um eine Zeile (> [!Note] -> > [!NOTE]) geändert wurde.`
  * Zeile 2230 (`Delta [C-250]`): `[FAKT] Bemerkenswerte Diskrepanz zwischen Commit-Message und Inhalt: Trotz Subject ... thinking about BUG-004 ... enthalten weder GEMINI-1/2.md noch ANALYSIS.md oder HYPOTHESIS.md eine einzige Erwähnung von BUG-004 (0 Treffer); stattdessen motiviert der gedankliche Ausgangspunkt (BUG-004 / geplante weitere Services) die Entkopplung eines domänenneutralen service_core, während die nicht im Subject genannte presets.py-Mutation eine stille Code-Änderung im Analyse-Commit darstellt.`
  * Zeile 2385 (`Batch 5` §4): `[LÜCKE] (3) Bei C-250 (4c949c34) bleibt die kausale Brücke vom Subject ... thinking about BUG-004 ... zu dem vollständig BUG-004-freien Service-Core-Entwurf und der stillen presets.py-Änderung nur aus dem Kontext rekonstruierbar.`
  * Zeile 2981 (`A2.3`, unter *Doku-Vorgriffe, stille Rücknahmen & reale Bug-Prognosen*): `[FAKT] C-250 (4c949c34) trägt das Subject ... thinking about BUG-004 ..., enthält aber 0 Erwähnungen von BUG-004 und schmuggelte eine 1-Zeilen-Änderung in presets.py (> [!Note] -> > [!NOTE]), die in C-252 eine 41-Dateien-DocFrame-Kaskade auslöste.`

* **Verifizierter Befund aus der Git-Historie (`[FAKT]` & `[REKONSTRUKTION]`):**
  1. **Real-Kontext von `BUG-004` (`[FAKT]`):** Bereits in `C-217` (`79517dd1`, 20.11.2026) war `BUG-004` in `KNOWN_ISSUES.md` erfasst worden (*`DocFrame.update()` aktualisiert keine verstreuten relativen Links außerhalb generierter Router-/Footer-Blöcke*). Als Lösungsrichtung benannte `KNOWN_ISSUES.md` perspektivisch einen Link-Healer bzw. später in `C-278` (`27e9ee00`, `orchestrator_attempt_2/RUN-1.md:25`) explizit einen eigenen `DocSync`-Service.
  2. **Semantik von `C-250` (`[FAKT]` / `[REKONSTRUKTION]`):** Am 25.11.2026 (`14:39:27`) entstanden in `C-250` fünf Dateien (`+905/-1`): `docs/services/GEMINI-1.md` (+68), `GEMINI-2.md` (+84), `ANALYSIS.md` (+297), `HYPOTHESIS.md` (+455) und `presets.py` (+1/-1). Im Kontext von `GEMINI-1.md` und `GEMINI-2.md` heißt es wörtlich: *„Die beiden Services DocEnsurance und DocFrame sind historisch gewachsen. Die Topologie von DocFrame ist eine Projektion von DocEnsurance. Es besteht aktuell noch kein gemeinsamer Kern. Ich möchte gerne weitere Services ausarbeiten. Hierfür wäre es gut, einen Service-Core zu haben…“*. Das gedankliche Ausgangsthema (`... thinking about BUG-004 ...`) führte im vorgeschalteten Gemini-App-Dialog zur Erkenntnis, dass vor einem weiteren Service (wie einem Link-Healer/`DocSync` für `BUG-004`) zunächst der gemeinsame `service_core` extrahiert werden muss. Die großen Markdown-Deltas (`ANALYSIS.md`, `HYPOTHESIS.md`) wurden später in `C-262` (`e386c11e`) via `git mv` nach `docs/misc/lake/{ANALYSIS,HYPOTHESIS}_SERVICE-CORE.md` archiviert und in `C-333` (`d277bed5`, `Cleaned up some outdated docs.`) aus dem Arbeitsbaum entfernt.
  3. **Ursache der `0`-Treffer-Fehlinterpretation (`[FAKT]`):** `RUN-FORENSICS-A` prüfte mechanisch auf den Literal-String `BUG-004` im Diff von `C-250` und stufte das Fehlen dieses Strings als inhaltliche *„Diskrepanz“* ein — obwohl `... thinking about BUG-004 ...` durch das Muster `... * ...` klar als lockerer Denk-/Analyse-Marker erkennbar war.
  4. **Einordnung von `presets.py` (`> [!Note]` $\to$ `> [!NOTE]`) (`[FAKT]` / `[REKONSTRUKTION]`):** Die in `C-250` neu angelegten Auftragsdateien `docs/services/GEMINI-1.md` und `GEMINI-2.md` (sowie `GEMINI-3.md` in `C-251`) tragen in ihren `CUBIE_DOC_FRAME_1`-Headern bereits großgeschriebenes `> [!NOTE]` (kanonische GitHub-Alert-Syntax). Die 1-Zeilen-Anpassung in `src/qb_cubie/core/services/doc_frame/presets.py:80` vereinheitlicht die `EPISTEMIC_NOTICE_TEXT`-Konstante exakt auf dieses `> [!NOTE]`, ohne unmittelbar im Analyse-Commit noch einen repo-weiten `DocFrame.update()`-Lauf auszuführen (dieser folgte regulär in `C-252` `277a188d` über ~41 Dateien und zog gleichzeitig die noch auf `docs/` statt `docs/services/` zeigenden relativen Links in `GEMINI-1..3.md` gerade). Die Zuschreibung *„schmuggelte“* in `A2.3` (`:2981`) ist eine rein wertende Unterstellung, kein `[FAKT]`.

### 2.2 Gesamtschau aller `... * ...`-Commits in `qb-cubie`

`[FAKT]` Über alle 350 Commits treten exakt **neun** Commits mit dem umschließenden Marker-Muster `... * ...` auf:

| Commit | Hash | Datum | Geänderte Dateien | Commit-Subject | Einordnung im Workflow (`[FAKT]` / `[REKONSTRUKTION]`) | Bewertung in `qb-cubie_forensics.md` |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **`C-230`** | `30590e83` | `2026-11-21 07:27` | 26 (`+721/-25`) | `... thinking about options for test coverage and analysis tools ...` | `ANALYSIS_COVERAGE_OPTIONS.md` (+511) + `DEV-GUIDE_Agent-Reports.md` (+149) + `ebt.py`/`hydration.py`-Hygiene | `:2080`: Kritisiert Titel wörtlich (*„trägt den Titel ‚thinking about options‘, enthält aber gleichzeitig…“*) |
| **`C-231`** | `821f0d6d` | `2026-11-21 08:22` | 65 (`+703/-420`) | `... preparing options for test coverage and analysis tools ...` | Doku-Umbau `docs/dev/core/`, `DEV-GUIDE_Services.md`, `BUG-006`-Skip, `DocFrame.update()` | `:2082–2086`: Sachlich korrekt eingeordnet, Titel nicht problematisiert |
| **`C-250`** | `4c949c34` | `2026-11-25 14:39` | 5 (`+905/-1`) | `... thinking about BUG-004 ...` | `GEMINI-1/2.md`, `ANALYSIS.md`, `HYPOTHESIS.md` (`service_core`), `presets.py` `[!NOTE]` | `:2128, :2230, :2981`: **Fehlinterpretiert** (`0` Treffer `BUG-004`, *„schmuggelte“*) |
| **`C-258`** | `2d512e14` | `2026-11-26 16:07` | 2 (`+525/-0`) | `... Analyzed the current series of TGD experiments ...` | `GEMINI-10.md`, `ANALYSIS-POST.md` (+416) | `:2274–2278`: Sachlich korrekt |
| **`C-259`** | `3ef4581b` | `2026-11-26 17:11` | 1 (`+0/-0`) | `... thinking about the current series of TGD experiments ...` | Leere 0-Byte-Datei `GEMINI-11.md` (IDE-Staging vor Schreiben) | `:2280–2284`: Korrekt als Zwischen-Commit eingeordnet |
| **`C-260`** | `38cfce0a` | `2026-11-26 17:13` | 2 (`+583/-0`) | `... thinking about the current series of TGD experiments ...` | `GEMINI-11.md` (+134), `HYPOTHESIS-POST.md` (+449) | `:2286–2290`: Sachlich korrekt |
| **`C-261`** | `60236168` | `2026-11-26 17:51` | 19 (`+1359/-14`) | `... gave birth to a series of TGD guides ...` | Geburt `docs/tgd/NODE_*.md`, `DEV-GUIDE_TGD-Workflow.md` | `:2292–2296`: Sachlich korrekt |
| **`C-264`** | `dad64a5c` | `2026-11-28 00:28` | 3 (`+144/-116`) | `... slowly but surely - developing the series of TGD-Guides ...` | Überarbeitung `GUIDE_TGD.md`, `DEV-GUIDE_TGD-Workflow.md`, `tgd/README.md` | `:2310–2314`: Sachlich korrekt |
| **`C-265`** | `6333d85b` | `2026-11-28 01:22` | 2 (`+97/-55`) | `... slowly but surely - developing the series of TGD-Guides, part 2 ...` | Schärfung `GUIDE_TGD.md` und `tgd/README.md` | `:2316–2320`: Sachlich korrekt |

**Ergebnis:** Bei **`C-230`** wiederholt sich exakt dasselbe Muster wie bei **`C-250`**: Das Ledger erkennt in beiden Fällen den Arbeitsmodus-Marker `... thinking about ...` nicht als informelle Klammer für ein ganzes Vorbereitungs-/Analyse-Paket und behandelt beiläufig miterledigte Repo-Hygiene (`_hydration.py -> hydration.py`, `DEV-GUIDE_Agent-Reports.md`, `presets.py`) als verdächtige Subject-Diskrepanz.

---

## 3. Weitere gefundene Ungereimtheiten im Befund-Ledger (`R-01` bis `R-07`)

### `R-01` [KRITISCH / FAKTENFEHLER]: Chronologie-Inversion `C-034` vs. `C-036` unter `[FAKT]`
* **Fundstelle:** [`qb-cubie_forensics.md:809`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L809) (`Delta [C-034]`).
* **Aussage im Ledger:** *`[FAKT] Keine Doku-Anpassung; das kurzlebige self._current_*-Zustandsmuster widerspricht der bereits in C-036 in Style-Guide.md formulierten Regel "Pure Worker & Stateful Orchestrators".`*
* **Verifikation in Git (`[FAKT]`):**
  * `C-034` (`0210f689`) entstand am **`2026-09-02 11:24:28 +0200`**.
  * `C-036` (`0bea1471`) entstand **34 Stunden später** am **`2026-09-03 21:31:39 +0200`** und fügte den Abschnitt `"Pure Worker & Stateful Orchestrators"` überhaupt erst neu in `docs/dev/Style-Guide.md` (`+4/-1`) ein (was Zeile 818 des Ledgers selbst beschreibt).
* **Korrektur:** In `C-034` lag **kein** Regelverstoß gegen eine bereits existierende Styleguide-Vorschrift vor. Umgekehrt entstand die Regel in `C-036` erst *als Konsequenz* aus den Problemen von Zustandsbindung auf `self` bei Einführung von `ProcessPoolExecutor`.

### `R-02`: Wörtliche Keyword-Falle bei `C-022` (`async-ready-preps integrated`)
* **Fundstelle:** [`qb-cubie_forensics.md:737`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L737) (`Delta [C-022]`, `4a129d55`).
* **Aussage im Ledger:** *`[FAKT] Zwei Befunde: (1) Das Commit-Subject nennt "async-ready-preps integrated", doch in src/ebt.py gibt es keinerlei async/await-Konstrukte (lediglich die Entkopplung von _execute_step und _evaluate_step über EvaluationTrace)...`*
* **Verifikation in Git (`[FAKT]`):** `4a129d55` entfernt die mutablen Instanzattribute `self._active_pre`, `self._active_post`, `self._actual_returns` aus `EBT.__init__` und führt stattdessen pro Ausführungsschritt ein isoliertes `EvaluationTrace`-Objekt ein.
* **Korrektur:** *„async-ready-preps“* bedeutet sprachlich *Vorbereitungen zur Asynchron-Fähigkeit* (Entkopplung von Zustand und Schrittausführung), **nicht** die sofortige Einführung von `async`/`await`-Syntax. Das Fehlen von `async`/`await`-Keywords ist kein Widerspruch zum Commit-Subject.

### `R-03`: Verengung von „Edge-Cases fixed“ auf reinen Produktivcode (`C-154`)
* **Fundstelle:** [`qb-cubie_forensics.md:1584`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L1584) (`Delta [C-154]`, `bc6afb29`, Subject: `Found and Fixed some Edge-Cases through the new CUBIE_DOC_RULES.`).
* **Aussage im Ledger:** *`[FAKT] Semantische Diskrepanz im Commit-Subject: Der Text behauptet Found and Fixed some Edge-Cases, tatsächlich enthält C-154 ausschließlich Testdateien (+581/-2) und noch keinerlei Produktionscode-Fix...`*
* **Verifikation in Git (`[FAKT]`):** `bc6afb29` erweitert und präzisiert gezielt Randfälle in den Test-Spezifikationen (`test_doc_ensurance_configs.py`, `test_doc_rules.py`, `test_doc_rule_edge_cases.py`, `test_doc_ensurance_arenas.py`), gefolgt von `C-155` (`503e0f14`, Testsuite-Rework) und `C-156` (`7bc102dd`, Produktionscode-Anpassung).
* **Korrektur:** Im TGD-/Test-Workflow bezeichnet *„Fixed some Edge-Cases“* im Kontext einer Testsuite ebenso das Schließen fehlender oder fehlerhafter Test-Edge-Cases (wie das Ledger selbst über `[REKONSTRUKTION]` andeutet). Die Einstufung als `[FAKT] Semantische Diskrepanz` setzt zu starr voraus, dass ein Fix zwingend in `src/` stattfinden muss.

### `R-04`: Intentionaler CI-Test als „Release-Anomalie“ fehlklassifiziert (`C-187` / `C-188`)
* **Fundstelle:** [`qb-cubie_forensics.md:1789`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L1789) und [`A2.3` Zeile 2985](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L2985).
* **Aussage im Ledger:** Listet `C-187` (`23b083af`, `v0.0.7`) in `Batch 3` unter *„Nachweisbare CI-/Release- und Meta-QA-Defekte“* und in `A2.3` unter *„Release-, Gate- & Roadmap-Anomalien“*.
* **Verifikation in Git (`[FAKT]`):** In `C-188` (`09ef9783:docs/misc/red-is-sometimes-good.md`) schreibt der Autor ausdrücklich: *„The v0.0.7 Release is from DocFrame. I've mutated the README.md by hand. [...] Red is sometimes good.“* — und bereinigt den Link 11 Minuten später in `C-189` (`3448ddea`) per Web UI.
* **Korrektur:** Während die Entkopplung von `release.yml` und `ci.yml` (`C-147`) tatsächlich ein strukturelles CI-Defizit darstellt (`BUG-011`), war die manuelle `README.md`-Mutation in `C-187`/`C-188` ein gezielter empirischer Funktionstest des `DOCFRAME-OUTDATED`-Wächters in GitHub Actions (wie `Delta [C-188]` in Zeile 1826 selbst festhält, was `A2.3` jedoch wieder als Release-Anomalie aufführt).

### `R-05`: Überinterpretation von Web-UI-Episoden, `lake`-Bereinigungen und `Pfeiltaste-Hoch`-Commits
* **Fundstellen:**
  * [`qb-cubie_forensics.md:2982`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L2982) (`C-163`–`C-171`, *„Doku-Vorgriffe, stille Rücknahmen“*).
  * [`qb-cubie_forensics.md:2738, 2818, 2821, 3008`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L2738) (`C-333` `d277bed5`, *„radikaler Kahlschlag“* / *„Doku-Kahlschlag“*).
  * [`qb-cubie_forensics.md:1554, 1789, 2984`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L1554) (`C-149` `b7a23f84`, *„tarnt +145 Zeilen Produktivcode“*).
* **Befund (`[FAKT]` / `[REKONSTRUKTION]`):**
  1. **`C-163`–`C-171` (`klarstellung-commit-historie.md`):** Die 9-Commit-Web-UI-Episode wird in `A2.3` (`:2982`) unter *„Doku-Vorgriffe, stille Rücknahmen & reale Bug-Prognosen“* eingereiht, obwohl es sich um eine redaktionelle Bearbeitung und anschließende Entfernung eines Meta-Essays zur Commit-Praxis handelte (dessen Löschmotiv `:1684` selbst als `[LÜCKE]` einstuft). Zudem zieht das Ledger aus diesem Essay nicht die naheliegende Konsequenz für seine eigene Hermeneutik: Dort erklärt der Autor explizit, dass informelle/wiederholte Subjects auf manuelle Terminal-Snapshots (`Pfeiltaste-Hoch`) und formale `chore:`-Subjects oft auf eng begleitete Agenten zurückgehen.
  2. **`C-333` (`Cleaned up some outdated docs.`):** Im Kontext der Arbeitsweise (`C-215`, `C-245`, `C-262`, `C-333`) diente `docs/misc/lake/` als Sammelbecken für temporäre `RUN`-/`ANALYSIS`-/`HYPOTHESIS`-/`CI-Data`-Dokumente. `C-333` zog erledigte bzw. überholte Arbeitsartefakte (50 Dateien) gezielt aus dem sichtbaren Arbeitsbaum, ließ aber alle 4 verdichteten Abschlussberichte (`RUN-1..4_SUMMARY.md`), `HYPOTHESIS_TGD-NODES.md`, `ANALYSIS_COVERAGE_OPTIONS.md` und `SOLVED_ISSUES.md` stehen (und alle gelöschten Dateien bleiben in Git abrufbar). Die Bewertung als *„radikaler Kahlschlag“* überzeichnet normale Workspace-Hygiene.
  3. **`C-149` (`v0.0.5`):** Dass `v0.0.5` ein Lightweight-Tag ist und Code + Tests im selben Commit bündelt, ist `[FAKT]`; die Formulierung *„tarnt“* (`:1554`, `:1789`) unterstellt eine Verschleierungsabsicht, die aus den Metadaten nicht belegbar ist.

### `R-06`: Überzogene Widerspruchs- bzw. Gate-Einstufungen in Batch 6 & 7 (`C-324`, `C-327`)
* **Fundstelle 1 (`C-327`, `265bded5`):** [`qb-cubie_forensics.md:2785`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L2785) meldet einen `[FAKT] Kleiner interner Doku-Widerspruch zum Commit-Subject`, weil `KNOWN_ISSUES.md:94` den Satz *„eigenständiger Praxistest durch den Projektverantwortlichen steht noch aus“* übernahm, während der Commit *„Tried qb-cubie in windows“* hieß.
  * **Einordnung (`[FAKT]`):** In `C-326` (`v0.1.4`) war `CI_PLATFORM_STATUS.md` aktualisiert worden, `KNOWN_ISSUES.md` aber auf dem alten „Windows-CI vorübergehend eingefroren“-Text stehen geblieben. `C-327` zog in `KNOWN_ISSUES.md` per Copy-Paste die Formel aus `CI_PLATFORM_STATUS.md` nach, während `GUIDE_Quick-Start-on-Windows.md` den Windows-Erprobungsstand (verifiziert, aber noch nicht auf unterschiedlichen Konfigurationen breit getestet) differenziert festhält. Es handelt sich um eine veraltete Copy-Paste-Übernahme aus `C-326`, nicht um einen echten Widerspruch zum Quick-Start-Praxistest.
* **Fundstelle 2 (`C-324`, `602ff9af`):** [`qb-cubie_forensics.md:2986`](file:///home/symphonie/PycharmProjects/cubie/docs/misc/forensics/qb-cubie_forensics.md#L2986) führt in `A2.3` (*„Release-, Gate- & Roadmap-Anomalien“*) an, dass `RUN-8` (`C-324`) 5 Zeilen in `test_frozen_adapter_interpreter.py` direkt in `PHASE_GREEN` ohne `GREEN_AUDIT` bearbeitet habe.
  * **Einordnung (`[FAKT]`):** Wie Zeile 2700 selbst korrekt notiert, lief `RUN-8` bewusst im schlanken Einzel-Agenten-Modus (ohne Orchestrator-Knoten-Freeze), und die Testanpassung behob eine Linux-Pfad-Portabilitätsunschärfe (`os.path.basename` $\to$ `ntpath.basename`) plus zusätzlichen Prüfpfad (`.\agent.py`), ohne Assertions aufzuweichen. Die Einreihung als *Gate-Anomalie* in `A2.3` verzerrt diesen Sachverhalt.

### `R-07`: Systemische Verletzung der `[FAKT]`/`[REKONSTRUKTION]`/`[LÜCKE]`-Trennung (inkl. `C-234`)
* **Befund (`[FAKT]`):** In mindestens zwei Dutzend Einträgen werden **Beobachtungsfakten** und **kausale/normative Interpretationen** unter demselben `[FAKT]`-Tag vermischt. Typische Signalwörter im Ledger, die keine reinen Git-Fakten sind:
  * Wertende Intentions-Verben: *„schmuggelte“* (`:2981`), *„tarnt“* (`:1554`, `:1789`), *„verschleiert“* (`:1100`, `:1280`, `:1368`), *„verdeckt“* (`:1232`, `:1322`, `:1840`), *„verschweigt“* (`:623`, `:785`, `:827`, `:1016`, `:1518`, `:1638`, `:2014`).
  * Unbelegte Fehler-/Absichtszuschreibungen unter `[FAKT]`: *„versehentlich“* (`:597`, `:652`, `:716`, `:1653`, `:1810`), *„unbeabsichtigt“* (`:2125`, `:2211`).
  * Konkretes Beispiel **`C-234` (`5c0a4907`)**: In Zeile 1810 wird das Einrahmen von `docs/GEMINI.md` per `DocFrame` als `[FAKT] versehentliches DocFrame-Einrahmen` markiert, obwohl dasselbe Ledger in Zeile 2109 die konkrete Auslöseursache explizit als `[LÜCKE]` führt (mechanisch gilt lediglich: `docs/GEMINI.md` lag in `docs/`, fehlte in `DOC_EXCLUDES` und wurde daher von `DocFrame.update()` regulär miterfasst).

---

## 4. Korrektur- & Einordnungsmatrix für `qb-cubie_forensics.md`

Die folgende Matrix dokumentiert die konkreten Korrekturen bzw. Umklassifizierungen für [`qb-cubie_forensics.md`](./qb-cubie_forensics.md), ohne das Ausgangs-Ledger rückwirkend umzuschreiben:

| Stelle in `qb-cubie_forensics.md` | Aktuelle Aussage / Markierung | Befund-ID | Korrigierte Einordnung (`[FAKT]` / `[REKONSTRUKTION]` / `[LÜCKE]`) |
| :--- | :--- | :---: | :--- |
| **Zeile 809 (`Delta [C-034]`)** | `[FAKT]` `self._current_*` widerspreche der *„bereits in C-036 in Style-Guide.md formulierten Regel“* | `R-01` | **Faktenfehler korrigieren:** `[FAKT]` `C-034` (`2026-09-02`) liegt vor `C-036` (`2026-09-03`). Die Regel `"Pure Worker & Stateful Orchestrators"` wurde erst in `C-036` eingeführt. |
| **Zeile 737 (`Delta [C-022]`)** | `[FAKT]` Diskrepanz: Subject nenne `"async-ready-preps"`, aber keine `async`/`await`-Konstrukte in `ebt.py` | `R-02` | **Widerspruch streichen:** `[FAKT]` `EvaluationTrace` und Entfernung von `self._active_*` sind strukturelle Vorbereitungen (*preps*) für Async-Fähigkeit, keine fehlgeschlagene `async`/`await`-Umsetzung. |
| **Zeile 1584 (`Delta [C-154]`)** | `[FAKT]` Semantische Diskrepanz: `"Found and Fixed some Edge-Cases"` ohne `src/`-Änderungen | `R-03` | **Präzisieren:** `[FAKT]` Reine Test-Änderung (`+581/-2`); das Beheben fehlerhafter/fehlender Randfälle in der Testsuite (vor dem `src/`-Umbau in `C-156`) ist im TGD-Kontext konsistent mit dem Subject. |
| **Zeilen 1554, 1789 (`Delta [C-149]`)** | `[FAKT]` `chore(release)` *„tarnt“* `+145` Z. Produktivcode und `+937` Z. Tests | `R-05` / `R-07` | **Entschärfen:** `[FAKT]` Bundle-Commit unter `chore(release)` + einziges Lightweight-Tag `v0.0.5`; „tarnt“ streichen. |
| **Zeile 1810 (`Batch 4` §1, `C-234`)** | `[FAKT]` *„versehentliches DocFrame-Einrahmen der temporären docs/GEMINI.md“* | `R-07` | **Label trennen:** `[FAKT]` `docs/GEMINI.md` wurde von `DocFrame` eingerahmt (nicht in `DOC_EXCLUDES`); `[LÜCKE]` ob dies unbeabsichtigt geschah (konsistent zu Zeile 2109). |
| **Zeile 2080 (`Delta [C-230]`)** | `[FAKT]` Titel *„thinking about options“* enthalte gleichzeitig `_hydration.py -> hydration.py` und neuen Dev-Guide | `... * ...` | **Arbeitsmodus einordnen:** `[REKONSTRUKTION]` `... thinking about ...` ist ein informeller Arbeitsmodus-Marker für eine breite Vorbereitungs- und Konzeptsession, kein atomarer Ticket-Titel. |
| **Zeilen 2128, 2230, 2385, 2981 (`C-250`)** | `[FAKT]` `0` Erwähnungen von `BUG-004`; *„Diskrepanz“*; *„schmuggelte eine 1-Zeilen-Änderung in presets.py“* | `RUN-003` / `R-07` | **Kernkorrektur:** `[FAKT]` `C-250` enthält `GEMINI-1/2.md`, `ANALYSIS.md`, `HYPOTHESIS.md` (`service_core`) und ändert `presets.py:80` (`> [!Note]` $\to$ `> [!NOTE]`, passend zur Alert-Syntax in `GEMINI-1/2.md`). `[REKONSTRUKTION]` `... thinking about BUG-004 ...` ist der gedankliche Ausgangspunkt (Voraussetzung `service_core` vor künftigen Services wie `BUG-004`/`DocSync`), kein Ticket-String-Versprechen; Wertung *„schmuggelte“* streichen und nicht in `A2.3` als Anomalie führen. |
| **Zeilen 1789, 2985 (`C-187`/`C-188`)** | `C-187` als Release-/Gate-Defekt bzw. Anomalie in `A2.3` | `R-04` | **Kontext ergänzen:** `[FAKT]` `C-188` (`red-is-sometimes-good.md`) belegt die manuelle Mutation als bewussten Test des `DOCFRAME-OUTDATED`-Gates in CI. |
| **Zeile 2982 (`C-163`–`C-171`)** | In `A2.3` unter *„Doku-Vorgriffe, stille Rücknahmen & reale Bug-Prognosen“* | `R-05` | **Umkategorisieren:** `[FAKT]` Kurzlebige Web-UI-Redaktion eines Meta-Essays zur Commit-Entstehung (kein technischer Doku-Vorgriff); Löschmotiv bleibt `[LÜCKE]`. |
| **Zeilen 2738, 2818, 3008 (`C-333`)** | Bezeichnung als *„radikaler Kahlschlag“* / *„Doku-Kahlschlag“* | `R-05` | **Versachlichen:** `[FAKT]` Entfernung von 50 Dateien (`docs/misc/lake/` & `docs/misc/runs/`) bei Erhalt von `RUN-1..4_SUMMARY.md`, `HYPOTHESIS_TGD-NODES.md`, `ANALYSIS_COVERAGE_OPTIONS.md` und `SOLVED_ISSUES.md`; `[REKONSTRUKTION]` reguläre Workspace-Hygiene nach `lake`-Ablage. |
| **Zeile 2785 (`C-327`)** | `[FAKT]` *„Kleiner interner Doku-Widerspruch zum Commit-Subject“* in `KNOWN_ISSUES.md:94` | `R-06` | **Präzisieren:** `[FAKT]` Copy-Paste-Übernahme des in `C-326` aktualisierten `CI_PLATFORM_STATUS.md`-Textes in die bis dahin veraltete `KNOWN_ISSUES.md`, während `GUIDE_Quick-Start-on-Windows.md` den erfolgten Test differenziert beschreibt. |
| **Zeile 2986 (`C-324` / `RUN-8`)** | `RUN-8` in `A2.3` als Kontrast/Anomalie zu `GREEN_AUDIT` | `R-06` | **Entschärfen:** `[FAKT]` Bewusster Einzel-Agenten-Modus ohne Orchestrator-Knoten-Freeze; Teständerung behob Portabilitätsbug (`ntpath.basename`) und verschärfte die Prüfung. |
| **Gesamtes Ledger (divers)** | Werturteile & Kausalannahmen unter `[FAKT]` (*„verschleiert“*, *„verschweigt“*, *„versehentlich“*) | `R-07` | **Epistemische Disziplin (`RUN-002` §2.2):** Kausale/intentionale Zuschreibungen konsequent von `[FAKT]` trennen und als `[REKONSTRUKTION]` oder `[LÜCKE]` kennzeichnen. |

---

## 5. Übergabe-Hinweise für `RUN-FORENSICS-B`, `C` und `D`

1. **`C-250` als Architektur-Anker, nicht als Anomalie weiterreichen:** Für den Cross-Repo-Abgleich mit `ask-the-docs` (`RUN-FORENSICS-C`) und die Synthese (*Verifiability*, `RUN-FORENSICS-D`) markiert `C-250` die bewusste strategische Entscheidung, vor neuen Services (u. a. zur Lösung von `BUG-004` / `DocSync`) ein domänenneutrales `service_core`-Fundament zu schaffen — kein Scheitern von Commit-Disziplin.
2. **Arbeitsmodus-Commits (`... * ...`, `Random Checkpoint`, `Cleaned up some outdated docs.`) entkoppeln:** Commit-Subjects im `qb-cubie`-Repository sind primär pragmatische Navigations- und Stimmungsmarker des menschlichen Maintainers (`C-163`–`C-170`), keine maschinellen Diff-Verträge.
3. **Verifiability-Folgerung:** Wo automatische Prüf-Harnesses fehlen (`RUN-003`), müssen `RUN-FORENSICS-B/C/D` besonders streng zwischen harten Git-Daten (`[FAKT]`), Plausibilitätsdeutungen (`[REKONSTRUKTION]`) und unbelegten Motiven (`[LÜCKE]`) unterscheiden, damit narrative Zuspitzungen nicht als gesicherte Empirie weitergetragen werden.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../README.md)  
[↦ | Core-Dokumentation | ↤](../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../dev/README.md)  
[↦ | Core-Internals | ↤](../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../feature-drafts/virtualization/README.md)  

[↦ | Forensisches Befund-Ledger: `qb-cubie` (`RUN-FORENSICS-A`, Commits `C-001` bis `C-350`) | ↤](./qb-cubie_forensics.md)  
[↦ | Review & Korrekturbericht: Nachprüfung von `qb-cubie_forensics.md` (`RUN-003`) | ↤](./qb-cubie_forensics_review.md)  

</div>
<!-- /qb:frame -->
