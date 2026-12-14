<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon (Orchestrator) + 2x Research-Subagent (Gemini 4 Neon)" effort="High" -->
# Kritisches Gutachten & Synthese-Hypothese: `qb-cubie` ↔ `ask-the-docs` (`RUN-002`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon (Orchestrator) + 2x Research-Subagent (Gemini 4 Neon)
- **Reasoning-Effort:** High
- **Analysedatum:** 4. Dezember 2026, ~05:20 (CET)
- **Synthesebasis:** `RUN-002.md`, `cross_repo_correlation.md` (`RUN-001`), `docs/misc/forensics/qb-cubie_forensics_review.md` (`R-01`–`R-07`), `KNOWN_ISSUES.md`, `README.md`, `pyproject.toml`, `.github/workflows/{ci,release}.yml`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/{DEV-GUIDE_Agent-Reports,DEV-GUIDE_TGD-Workflow,Style-Guide}.md`, `experiments/testguided-study/g4da_paper_submission_qb_cubie_and_floor_effect_analysis.md`, Primärquellen-Stichproben in `./cubie/src/`, `./cubie/tests/`, `./ask-the-docs/` sowie zwei unabhängige Subagenten-Gegenprüfungen (*Code & API Advocatus Diaboli*, *Idea & Methodology Skeptic*)
- **Stand:** `qb-cubie` (`v0.1.5+`, Branch `main`, Commit `5826731a`, 352 Commits) ↔ `ask-the-docs` (`v0.1.0`, Branch `master`, Commit `00f220a4`, 13 Commits)
- **Git-Log:** `5826731a` ("docs(runs): archive RUN-003 and forensics review") | `00f220a` ("Tried to run RUN-009 | ( ^◡^)")

---

```text
Auftrag: RUN-002 (Stufe D — NODE_HYPOTHESIS: Synthese, kritische Begutachtung & falsifizierbare Empfehlungen)
Modus:   Situative Synthese-HYPOTHESIS (Modus A / strategisch-technische Weichenstellung) + situatives NODE_ANALYSIS (rein lesend)
Scope:   Exklusive Erstellung von ./cubie/GUTACHTEN.md; 0 Änderungen an src/, tests/, bestehenden docs/, KNOWN_ISSUES.md, README.md oder ./ask-the-docs/.
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **Die Grundidee trägt — aber an einer anderen Stelle als oft intuitiv vermutet:** `[FAKT]` / `[REKONSTRUKTION]` Der stärkste Alleinstellungs-Hebel von `qb-cubie` liegt derzeit nicht im bloßen Ersatz einfacher `assert`-Zeilen (wo `EBT` spürbaren Boilerplate-Aufwand erzeugt), sondern in der **geschichteten Verifikations-Orchestrierung**: isolierte Datei- und Venv-Arenen (`TempFS`/`PyVenv`), einheitliche Linter-/Meta-Gate-Bausteine (`AstLinter`, `SourceLinter`, 4 Built-in-Regeln), verifizierbare Spuren (`RunTrace`/`ReviewTrace`/`JsonReporter`), ausführbare Dokumentation (`DocEnsurance`) sowie der **TGD-Kern** (Test-Freeze + kontrollierte Rückwärtstür `GREEN_AUDIT` im frischen Kontext). Empirisch gilt wissenschaftliche Bescheidenheit: Die `gemma4:12b`-A/B-Studie zeigte einen Floor-Effekt (3/42 Lösungen, 90,5 % EBT-Nichtnutzung), und der erfolgreiche Einsatz in `ask-the-docs` (191/191 automatisierte Tests grün) besitzt keine `pytest`-Kontrollgruppe — ein isolierter Kausalbeweis für `EBT` über TGD + statische Gates hinaus steht noch aus.
2. **Die technische Umsetzung ist im Kern außergewöhnlich sauber, hat aber drei echte Produktions-Schwachstellen:** `[FAKT]` `src/qb_cubie` (63 Dateien, 12.095 LOC, 914 Funktionen) ist streng typisiert, mit 2.750 Tests (33.109 LOC realer Testcode) abgesichert und überstand den ersten Fremdprojekt-Stresstest (`ask-the-docs`) ohne einen einzigen Laufzeitbug im `EBT`/`TempFS`-Kern. Zugleich überleben trotz 100 % grüner CI handfeste Mängel: **(a) Packaging & Release** (`BUG-011` ungegateter PyPI-Upload parallel zur CI-Matrix; `BUG-012` fehlendes `py.typed`; Experimentierpakete `ollama_agents` und `cubie_benchmarks` + `cubie-bench` landen entgegen der `README`-Abgrenzung ungeprüft im Wheel; `ruff` fehlt in `[linters]`); **(b) Eigen-vs.-Fremd-Gate-Schere** (`tests/test_lint.py` dogfooded `AstLinter` nicht, prüft keine `tests/` und übersieht 5 tote `# type: ignore`-Kommentare); **(c) Struktur- und Detail-Schulden** (`ebt.py` bei 769/777 Zeilen, Micro-Splitting durch die 12-Zeilen-Regel, `EBT.run() -> RunTrace | None`, `CloudpickleCodec(isolation=1)` No-op, fehlendes `post.fs`-Confinement und `os.chmod`-Symlink-Kante in `_remove_readonly`).
3. **Empfohlener Weg (`Option B` — Ausgewogene Produkt-, Kern- & Drittprojekt-Konsolidierung):** Statt neue Feature-Schichten oder schwerere Prozessbürokratie aufzubauen, liefern die nächsten fokussierten Arbeitssitzungen den höchsten Hebel durch **Schärfung und Entschlackung**: zuerst Release-/Packaging-Sicherheit (`BUG-011`, `BUG-012`, Wheel-Bereinigung), dann gezieltes Eigen-Dogfooding, API-Symmetrie (`EBT.run()`, Top-Level-Exports, `ebt.py`-Modularisierung) und schlanke `ask-the-docs`-/`Verifiability`-Hygiene (`E1`–`E10` für *Consent-by-Exception*).

---

## 1. Epistemische Leitplanken, Korrektur-Baseline & Grenzen dieses Gutachtens

Dieses Gutachten folgt streng Karl Poppers Fallibilismus und der epistemischen Trennung aus `RUN-002.md`:

* **`[FAKT]`** — Direkt durch eigene Primärquellen-Stichproben (Dateien, Zeilennummern, `git`-Ausgaben, live ausgeführte Prüfkommandos) oder verifizierte Befunde der Korrektur- und Korrelations-Artefakte belegt.
* **`[REKONSTRUKTION]`** — Nachvollziehbare Kausal- oder Wirkungsableitung aus mehreren harten Indizien, ohne direkte Session-Telemetrie.
* **`[LÜCKE]`** — Aus Repository-Bestand und Stichproben nicht entscheidbar; wird ausdrücklich offen ausgewiesen statt narrativ überspielt.

### 1.1 Verbindlich übernommene Korrektur-Baseline (`R-01`–`R-07`, `X-01`, `X-02`)

Alle Korrekturen aus [`qb-cubie_forensics_review.md`](./docs/misc/forensics/qb-cubie_forensics_review.md) und `../cross_repo_correlation.md` sind für dieses Gutachten bindend:

* **`[FAKT]` `C-250` (`4c949c34`) als Architektur-Anker, nicht als Anomalie (`RUN-003` / `R-07`):** Das Subject `... thinking about BUG-004 ...` markiert einen Arbeitsmodus im vorgelagerten Konzeptionsdialog (*Gemini-App ↔ AGY CLI*), aus dem die Extraktion des domänenneutralen `service_core` hervorging; die 1-Zeilen-Änderung in `presets.py:80` (`> [!Note]` → `> [!NOTE]`) glich die GitHub-Alert-Syntax an. Keine „eingeschmuggelte“ Code-Änderung.
* **`[FAKT]` Korrekturen `R-01`–`R-07`:** Kein Rückgriff auf die Chronologie-Inversion `C-034`/`C-036` (`R-01`), keine wörtliche Keyword-Falle bei `C-022` *async-ready-preps* (`R-02`) oder `C-154` *Edge-Cases* (`R-03`), Anerkennung von `C-187`/`C-188` als bewusstem `DOCFRAME-OUTDATED`-Funktionstest (`R-04`), Einordnung von `C-333` als regulärer `lake`-Hygiene und informeller Maintainer-Subjects ohne „Conventional-Commit-Bias“ (`R-05`), sachliche Einordnung von `C-324`/`C-327` (`R-06`) sowie konsequente Trennung von Beobachtungsfakten und Werturteilen (`R-07`).
* **`[FAKT]` Cross-Repo-Korrekturen `X-01` und `X-02`:** Die ~60-Stunden-Lücke vor `qb-cubie` `C-335` bestand aus **`59h 03m 09s` Commit-Stille in beiden Repos** gefolgt von einem **`63m 48s`-Sprint** (`ask-the-docs` `C-01`–`C-07`, `X-01`); nicht `ask-the-docs` `C-08`, sondern `C-07` (`00:42:53`) löste `qb-cubie` `C-335` (`00:44:52`, `+1m 59s`) aus, und `qb-cubie RUN-1` (`C-336`–`C-338`) lief **nachweislich parallel** zu `ask-the-docs` `C-08` (`X-02`).

### 1.2 Explizite Grenzen unserer eigenen Begutachtung (`[LÜCKE]`)

Um Scheingenauigkeit zu vermeiden, benennen wir offen, was dieses Gutachten **nicht** gemessen oder bewiesen hat:

1. **`[LÜCKE]` ~90 % verlorene AGY-Session-Telemetrie:** Vorgelagerte Entwurfsdialoge (`Gemini-App`), nicht eingecheckte Brain-Transferdateien (`CONTEXT_TRANSFER_v0.1.5_ask-the-docs.md`, `TGD_AND_GREEN_AUDIT_CONTEXT_TRANSFER.md`), Roh-Subagenten-Logs, Token-Kosten und die Intra-Commit-Phasenreinheit in `ask-the-docs` `C-10`–`C-12` sind unwiederbringlich außerhalb von Git.
2. **`[LÜCKE]` Plattform-Laufzeitprüfung:** Unsere eigenen Live-Checks liefen auf Linux (`Python 3.13`/`3.14` lokal in `.venv`); macOS (`macos-15`) und Windows (`windows-2022`) wurden ausschließlich über [`CI_PLATFORM_STATUS.md`](./CI_PLATFORM_STATUS.md), `.github/workflows/ci.yml` und Quellcode-Stichproben (`tempfs.py`, `pyvenv.py`, `check_wheel.py`) beurteilt.
3. **`[LÜCKE]` Stichproben-Tiefe:** Von 63 Modulen unter `src/qb_cubie/` und 131 realen Testdateien unter `tests/` wurden die architekturtragenden Schlüsselmodule und repräsentative Test-Suiten direkt gelesen, nicht jede einzelne der 33.109 Testzeilen. Zudem wurde aus Zeit- und Read-only-Gründen kein vollständiger Lauf der 102 `slow`-Tests oder ein frischer PyPI-Wheel-Build ausgeführt.
4. **`[LÜCKE]` Keine externe Nutzerstudie:** Alle Praxiserfahrungen stammen vom Projektautor (mit KI-Orchestrierung) sowie der `gemma4:12b`-Studie; ein unbegleiteter Onboarding-Test durch externe Python-Entwickler existiert noch nicht.

---

## 2. Schwerpunkt 1: Die grundlegende Idee (Tragfähigkeit, Originalität & Grenzen)

### 2.1 Kernphilosophie: Hoare-Tripel als Analogie & Poppers Fallibilismus

`[FAKT]` Die konzeptionelle Stärke von `qb-cubie` beginnt mit einer bemerkenswerten epistemischen Ehrlichkeit im eigenen Code und Handbuch: `EBT` trägt in `src/qb_cubie/core/ebt.py:84` den Docstring *"Runs concrete examples against result patterns; the Hoare triple is a structural analogy, not a proof."* Das ist wichtig und verdient Respekt: Ein `WorldState`-Paar $\{P\}\,S\,\{Q\}$ ist kein formaler Hoare-Kalkül über alle möglichen Eingaben, sondern eine **strukturierte Falsifikationshypothese** über endliche Beispielzustände (Eingaben, Rückgaben, Exceptions, Dateisystem-Topologie, Venv-Zustand).

In Verbindung mit **Test-Guided Development (TGD)** (`docs/GUIDE_TGD.md`, `docs/tgd/README.md`) entsteht ein kohärenter Grundgedanke: Wenn sowohl Produktivcode als auch Tests grundsätzlich fehlbar sind (*Fallibilismus*), braucht KI-gestützte Entwicklung **zwei scheinbar gegensätzliche Mechanismen gleichzeitig** — einen harten **Test-Freeze** in `PHASE_GREEN` gegen stilles *Test-Hacking* (`PM1`), **und** eine formalisierte, im frischen Kontext geprüfte **Rückwärtstür** (`NODE_GREEN_AUDIT`), damit echte Spezifikations- oder Fixture-Fehler sauber korrigiert werden können, statt den Agenten in Workarounds zu treiben.

**Kritische Einordnung:** Diese Prozess-Idee (TGD mit `GREEN_AUDIT` und Kontext-Reset gegen *Confirmation Bias*) ist originell, praxiserprobt (`ask-the-docs` `C-10` und `C-12`) und adressiert ein reales Kernproblem heutiger Agenten-Workflows. Gleichzeitig ist sie **logisch von der Python-Bibliothek `qb-cubie` trennbar**: Man kann TGD samt `NODE_GREEN_AUDIT` fast vollständig auch mit plain `pytest`, `ruff` und `mypy` betreiben — und umgekehrt erzwingt `EBT` allein kein TGD.

### 2.2 Nüchterne Abgrenzung: `qb-cubie` vs. `pytest`, `Hypothesis` & Standard-Werkzeuge

| Dimension | Klassischer Stack (`pytest`, `Hypothesis`, `ruff`/`mypy`, `doctest`/`sybil`) | `qb-cubie` (`EBT`, `RBT`, `Arenas`, `Linters`, `Services`, `TGD`) | Nüchterne Abgrenzung (Mehrwert vs. Grenze) |
| :--- | :--- | :--- | :--- |
| **Einfache Funktions-Unit-Tests** | `assert fn(x) == y` + `@pytest.mark.parametrize` (2–5 Zeilen) | `EBT(target=..., pre=WorldState(...), post=WorldState(...), tags={...}).run()` | **Grenze von `EBT`:** Keine paarweise `pre[i] -> post[i]`-Zuordnung (`GUIDE_Contract-Semantics.md:84`), daher bleibt `@pytest.mark.parametrize` ohnehin nötig. In `ask-the-docs/tests/tests_core/tests_elements/test_ask_service.py:67–89` werden einfache 2-Assert-Prüfungen in lokale Adapterfunktionen (`_ask_ordered`) + `EBT(...)` gehüllt → **4.864 LOC Tests für 1.073 LOC `src/` (4,5 : 1)**. |
| **Eingaberaum & Randfall-Suche** | `Hypothesis` generiert hunderte Eingaben und schrumpft Gegenbeispiele (*Shrinking*) | `EBT` prüft ausschließlich manuell benannte Punktbeispiele | **Kein Ersatz für PBT:** `qb-cubie` ersetzt `Hypothesis` nicht (und nutzt es selbst in `pyproject.toml:45` für die eigene Suite). `EBT` ist komplementär als expliziter Akzeptanz- und Audit-Vertrag. |
| **Datei- & Umgebungs-Isolation** | `pytest` `tmp_path` + `monkeypatch` + handgeschriebene `subprocess`-/`venv`-Fixtures | `TempFS` (Kindprozess, Host-`cwd` unangetastet, Timeout/Output-Budget, rekursive FS-Diffs) & `PyVenv` (geklontes Venv + Codec + `decontams`) | **Klarer Mehrwert:** Wo echte Kindprozess-, `cwd`- oder Paket-Isolation samt deklarativem Verzeichnis-Diff gebraucht wird, spart `TempFS`/`PyVenv` erheblichen, fehleranfälligen Infrastruktur-Code. Bei reinen Unit-Tests mit `tmp_path` (wie in `ask-the-docs/tests/.../test_markdown_docstore.py`, wo Dateien erst in `tmp_path` erstellt und dann erneut in `TempFS` kopiert werden) kippt es allerdings in Redundanz. |
| **Statische Analyse & Meta-Gates** | CLI-Aufrufe `ruff`, `mypy`, `pylint` in `Makefile`/CI | Einheitliches `Linter`-Protokoll (`AstLinter`, `CstLinter`, `SourceLinter`) + 4 stdlib-only Meta-Gate-Regeln (`NoInlineSuppression`, `NoCrossProduct`, `NoLonelyNegation`, `TagContract`) | **Echter Mehrwert für Agenten-Repos:** Die 4 Built-in-Regeln + `SourceLinter` senkten den Eigenbau-Meta-Code in `ask-the-docs` `C-09` netto um **-414 Zeilen** (`[FAKT]`) und fangen spezifische KI-Ausweichmuster (Inline-Suppressions, leere Negationen, Kreuzprodukt-Fallen) ab. |
| **Audit-Spuren & maschinenlesbare Reports** | `pytest` JUnit/JSON-Plugins, aber ohne einheitliches Pre/Post/Diff-Vertragsschema | `RunTrace`, `ReviewTrace`, `JsonReporter` (`schema_version=1`), strukturierte `TagMetadata` | **Starker Nischen-Mehrwert:** Besonders wertvoll für Agenten-Pipelines, automatisierte QA-Auswertungen und Nachvollziehbarkeit. |
| **Semantische Reviews (`RBT`)** | Manuelle Code-Reviews / PR-Checklisten / externe LLM-Skripte | `RBT` + `HeadlessReviewer` + `HumanReviewer` (`tkinter`) + `ReviewTrace` — **ohne** eingebauten LLM-Adapter (`README.md:171`) | **Dünner Protokoll-Wrapper:** `RBT` (`rbt.py:39–157`, ~120 LOC Plumbing) ist sauber entworfen, aber ohne echten LLM-Adapter droht Scheingenauigkeit: In `ask-the-docs/tests/_reviewers.py:9–40` prüft `StructuredAgentReviewer` unter dem Etikett `agent_review` faktisch nur `re.findall(r"\`([^\`]+)\`", check)` (Backtick-Substrings) und Traceback-Abwesenheit — ein verkappter `assert marker in text`, kein semantisches Review. |
| **Lebende Dokumentation (`DocEnsurance` & `DocFrame`)** | `pytest --doctest-modules`, `sybil`, `mdformat`, Link-Checker | `DocEnsurance` (Markdown-Codeblöcke isoliert in `TempFS` gegen `<details>`-Ausgaben) + `DocFrame` (Banner/Footer/Provenance/Router-Engine, „Prototyp“) | **Zweigeteiltes Bild:** `DocEnsurance` hat echte thematische Nähe zur Test-Engine und bewährte sich offline in `ask-the-docs` `C-11`/`C-12` (9 ausgeführte Blöcke). **`DocFrame`** hingegen (2.142 LOC in 11 Dateien unter `core/services/doc_frame/`, inkl. hartcodierter deutscher Cubie-Strings in `frame_blocks.py:25–30`) ist ein projektspezifischer Dokumentations-Generator, kein Test-Framework-Kern — hier liegt spürbarer **Scope-Creep**. |

### 2.3 Epistemische Ehrlichkeit: Die empirische Evidenzlücke

`[FAKT]` Ein besonders respektabler Zug des Projekts ist die eigene A/B-Studie unter [`experiments/testguided-study/g4da_paper_submission_qb_cubie_and_floor_effect_analysis.md`](./experiments/testguided-study/g4da_paper_submission_qb_cubie_and_floor_effect_analysis.md) (`gemma4:12b`, 59 Läufe: 42 Single-Agent `v1`–`v5`, 17 Multi-Agent `v6`–`v9`):

* In `v1`–`v5` lösten nur **3 von 42 Läufen (7,1 %)** die privaten SWE-bench-Aufgaben (`2× pytest`, `1× qb-cubie`), und in **19 von 21 Cubie-Läufen (90,5 %)** nutzte das Modell `EBT` schlicht gar nicht — unter kognitiver Last dominierte das im Pre-Training gelernte `pytest`-Prior (*H2: Pre-Training Prior Dominance*), verstärkt durch Reasoning-Token-Starvation (87,3 % Output-Tokens in `v5`) und verschmutzte Repo-Baselines.
* In `v6`–`v9` lösten **0 von 17 Läufen (0,0 %)** die Aufgabe; in `v9` (1.184 Modellaufrufe, 974 Duplikate) verließ der Agent die Analysephase nie, sodass die `qb-cubie`-Anleitung gar nicht erst injiziert wurde.

**Wissenschaftlich bescheidene Einordnung:** Das Paper diagnostiziert diesen Floor-Effekt vorbildlich ehrlich und übertreibt die eigenen Ergebnisse an keiner Stelle. Umgekehrt gilt aber dieselbe Strenge für den späteren Erfolg in `ask-the-docs` (`C-01`–`C-12`): Dort arbeiteten starke Frontier-Agenten an einer kompakten Greenfield-Codebasis (1.073 LOC) mit 3 gezielten Entwickler-Eingriffen und **ohne `pytest`-Kontrollgruppe**. Daraus folgt nüchtern:

> **Vorläufiges Ideen-Urteil:** Die *Orchestrierungs- und Qualitätsidee* (TGD-Freeze + `GREEN_AUDIT` + unterdrückungsfreie Meta-Gates + `DocEnsurance` + `TempFS`/`PyVenv`) hat ihre Praxistauglichkeit im Solo-Dev-/Frontier-Agenten-Betrieb klar demonstriert. Die stärkere These, dass deklarative `EBT`-Verträge als allgemeiner Ersatz für reguläre `pytest`-Assertions die Coding-Agenten-Qualität kausal steigern, ist hingegen **weder widerlegt noch bewiesen** — sie bleibt eine offene Forschungs- und Praxishypothese (`H-G3`).

### 2.4 TGD-Baukasten: Tragfähigkeit vs. Dokumentations- & Zeremonie-Last

`[FAKT]` In `./cubie/docs/` liegen aktuell **89 Markdown-Dateien mit 20.088 Zeilen** gegenüber **12.095 Zeilen `src/qb_cubie/`** (Verhältnis ~1,66 : 1); hinzu kommen 13.802 Zeilen Markdown unter `experiments/`. Das TGD-Handbuchsystem umfasst `GUIDE_TGD.md`, `docs/tgd/README.md`, 6 Knoten-Handbücher (`NODE_*.md`), das Projekt-Profil `DEV-GUIDE_TGD-Workflow.md`, Prozess-Mutanten `PM1`–`PM8`, 3-Klassen-Pre-Flight-Triage, 3-Zustands-Lebenszyklus und `CUBIE_DOC_FRAME_1..3`.

**Kritisch-konstruktive Bilanz:**
* **Was wirklich glänzt:** Die klare Rollentrennung (`RED` / `GREEN` / `GREEN_AUDIT` / `LIVING_DOCS`), das *Consent-by-Exception*-Muster (`E1..En` + `EMPFEHLUNGEN: ALLE`), der Kontext-Reset vor `GREEN_AUDIT` und die harte Schreibgrenzen-Verifikation. Das ist gedanklich erstklassig und löst echte Fehlermuster großer Sprachmodelle.
* **Wo Überformalisierung droht:** Für fremde Einsteiger wirkt der Einstieg über einen 20.000-Zeilen-Dokumentationsapparat, ein wiederkehrendes Popper-Mantra in jedem Dateikopf und 2D-Suite-Layering mit `tests/tests_tests/` schnell einschüchternd. Auch in `ask-the-docs` (`C-12`) zeigte sich, dass der volle 6-Knoten-Prozess im Einzelentwickler-Alltag manuell über mehrere Eingriffe nachgesteuert werden musste und am Ende in Sammel-Commits zusammenfiel. **Die Stärke von TGD liegt in seinem schlanken 3-Schritt-Kern, nicht in maximaler Dokumentations-Zeremonie.**

---

## 3. Schwerpunkt 2: Die technische Umsetzung

### 3.1 Code-Architektur, Größenordnung & Nebenwirkungen der 12-Zeilen-Regel

`[FAKT]` Eigene Vermessung beider Repositories zum Prüfzeitpunkt:

| Kennzahl (`[FAKT]`, ohne `.venv`/`__pycache__`/`.git`) | `qb-cubie` (`./cubie`) | `ask-the-docs` (`./ask-the-docs`) |
| :--- | ---: | ---: |
| Produktionscode (`src/`) | 63 Dateien · **12.095 LOC** · 914 Funktionen (Ø 13,2 Brutto-LOC/Fkt.) | 11 Dateien · **1.073 LOC** |
| Echter Testcode (`tests/`, ohne `tests/.arenas/`) | 131 Dateien · **33.109 LOC** · 2.750 gesammelte Tests (2.648 fast / 102 slow) | 51 Dateien · **4.864 LOC** · 191 aktive + 6 Review-Tests |
| Provisionierte Arena-Venvs in `tests/.arenas/` | 866 `.py`-Dateien (263.722 LOC — Laufzeit-Fixtures, kein eigener Testcode) | — |
| Dokumentation (`docs/*.md`) | 89 Dateien · **20.088 LOC** | 13 Dateien · **2.255 LOC** |
| Experimente (`experiments/`) | 338 `.py` (32.891 LOC) · 204 `.md` (13.802 LOC) | — |
| Suppressions in `src/` | 9× `# type: ignore` (davon 3 ungenutzt), 13× `# noqa: BLE001` (begründet) | 0 (`NoInlineSuppressionRule` aktiv auf `src/` & `tests/`) |

Die Aufteilung von `src/qb_cubie/core/` (`arenas`: 2.310 LOC, `linters`: 1.408 LOC, `service_core`: 1.219 LOC, `services`: 3.960 LOC — davon allein `doc_frame`: 2.142 LOC — sowie Kernmodule `ebt.py`, `rbt.py`, `protocols.py`, `reporter.py`, `multiprocessors.py`, `linter.py`) zeigt eine saubere Schichtentrennung, insbesondere die erfolgreiche Extraktion von `service_core` (`C-250`–`C-256`) und den abhängigkeitsfreien `SourceLinter` (`C-346`).

Dennoch offenbaren Primärquellen-Stichproben und der Advocatus-Diaboli-Check **vier konkrete technische Spannungen**:

1. **`[FAKT]` Künstliche Fragmentierung durch die starre 12-Zeilen-/777-Zeilen-Regel (`tests/test_styleguide.py:9–10`):**
   * `src/qb_cubie/core/ebt.py` steht bei **769 von 777 erlaubten Zeilen** (nur 8 Zeilen Restpuffer bis zum Gate-Bruch!) — während [`docs/dev/Style-Guide.md`](./docs/dev/Style-Guide.md) sich selbst widerspricht (Zeile 32: 777 Limit / 500 Richtwert; Zeile 76: *"Das harte Limit für Dateigrößen liegt bei 500 Zeilen"*).
   * Die harte 12-Zeilen-Grenze pro Funktionskörper erzwingt an mehreren Stellen **künstliches Micro-Splitting** ohne echte Abstraktionsgrenze: z. B. `ebt.py:542–560` (`_compare` / `_compare_value`), `ebt.py:610–631` (`_validate_wrapper_keys` / `_check_wrapper_key_bounds`), `ebt.py:284–323` (dreifach zersplitterter Task-Ablauf), `pyvenv.py:61–75` (Hilfsklasse `_ArenaState` existiert faktisch nur, um `PyVenv.__init__` unter 12 Zeilen zu drücken) sowie `reporter.py:400–479` (7 Mini-Methoden für JSON-Serialisierung). Gleichzeitig umgehen die ~110 Zeilen dreifach duplizierter Runner-Templates in `codecs.py:240–352` das Limit einfach dadurch, dass sie String-Literale statt AST-Funktionen sind (und entziehen sich damit auch `mypy`, `ruff` und `pylint`!).
2. **`[FAKT]` Echte Typ-, Export- und API-Unrundheiten:**
   * **`EBT.run() -> RunTrace | None`** (`ebt.py:119`): Obwohl `_evaluate_run()` stets `self.run_trace = RunTrace(...)` setzt (`ebt.py:342`) und `_report()` bei fehlendem Trace `TypeError` wirft (`ebt.py:236–237`), deklariert die Signatur `RunTrace | None` — asymmetrisch zu `RBT.run() -> ReviewTrace` (`rbt.py:63`). Zudem verwendet `EBT.__init__` ein veränderliches Default-Objekt `reporter = PytestReporter()` (`ebt.py:98`) statt eines Modul-Singletons wie in `rbt.py:22`.
   * **Asymmetrische Top-Level-Exports (`src/qb_cubie/__init__.py:18–81`):** `EBT`, `ReviewTrace` und `ReviewTraceReporter` sind direkt auf `qb_cubie` exportiert, **`RBT`, `HumanReviewer`, `HeadlessReviewer`, `RunTrace`, `ArenaBuilder` und `DocEnsurance` hingegen nicht**. `ask-the-docs` musste deshalb an mehreren Stellen auf interne Modulpfade (`qb_cubie.core.rbt`, `qb_cubie.core.services.doc_ensurance`) zugreifen.
   * **Unvollständige/uneinheitliche Adapter:** `CloudpickleCodec(isolation=1)` (`codecs.py:138–141, 175–176, 215–217`) akzeptiert ein öffentliches Argument `isolation`, das intern lediglich ein `pass`-No-op aufruft. `MSGspecCodec._serialization_error` (`codecs.py:81–90`) enthält ein verirrtes Komma nach dem zweiten String (erzeugt eine 2-Tupel-Exception-Argumentliste) sowie eine fehlende schließende Klammer (`CloudpickleCodec()`). Der `Pylint`-Adapter (`src/qb_cubie/core/linters/pylint.py:13–22`) hinkt den in `v0.1.5` gehärteten Geschwistern `MyPy` und `Ruff` hinterher (keine `STATE-GUARD`-Validierung auf `executable`/`excludes`, kein `extra_args`).
3. **`[FAKT]` Eigen-vs.-Fremd-Gate-Schere (fehlendes Dogfooding in `tests/test_lint.py`):**
   * `qb-cubie` empfiehlt Drittprojekten `AstLinter(Pylint(), MyPy(...), Ruff())`, `SourceLinter` und `NoInlineSuppressionRule` über `src/` **und** `tests/` — aber das eigene `tests/test_lint.py:11–70` ruft stattdessen rohes `subprocess.run` auf, prüft **ausschließlich `src/`** (mit Pylint nur `--enable=unreachable`, Zeile 16) und lässt die eigene `NoInlineSuppressionRule` komplett aus.
   * Direkt verifizierte Konsequenz: `MYPYPATH=src .venv/bin/python -m mypy --warn-unused-ignores ... tests/test_doc_frame.py tests/test_doc_ensurance.py` meldet **5 tote `# type: ignore`-Kommentare** (`src/qb_cubie/core/arenas/codecs.py:173, 184, 210`, `tests/test_doc_ensurance.py:39`, `tests/test_doc_frame.py:66`), die im heutigen CI-Lauf völlig unbemerkt bleiben.
4. **`[FAKT]` Hartcodierte Eigen-Annahmen in `doc_frame/`:** Der als „Prototyp“ ausgewiesene Service `doc_frame` umfasst 2.142 LOC innerhalb von `src/qb_cubie/core/services/` (fast ein Fünftel des gesamten Pakets!) und enthält fest verdrahtete deutschsprachige Cubie-Konstanten (`frame_blocks.py:25–30`: `"erkenntnistheoretischen Grenzen"`, `"Plattform / Umgebung"`), offene Bugs (`BUG-004` still brechende Body-Links, `BUG-010` Klammer-Regex in `doc_frame_rules.py:20`) und wurde im ersten Fremdprojekt `ask-the-docs` bewusst **nicht** übernommen.

### 3.2 Isolations- und Sicherheitsgrenzen (`TempFS`, `PyVenv`, Codecs)

`[FAKT]` Die Threat-Model-Kommunikation des Projekts ist vorbildlich transparent: `README.md:129–135`, `KNOWN_ISSUES.md:146`, `tempfs.py:39–40` und `pyvenv.py:78–79` stellen glasklar fest, dass `TempFS` und `PyVenv` **keine OS-Sicherheitsgrenze** sind und nur für vertrauenswürdigen Code taugen. Handwerklich stark umgesetzt sind:
* `hydration.py`: Pfad-Confinement auf den Workspace, Symlink-Tiefenbegrenzung, Junction-Behandlung und 2.-Pass-Linkprüfung;
* `_process.py`: Prozessgruppen-Isolation (`start_new_session=True`), eskalierender Shutdown (`SIGTERM` → `SIGKILL`) und kombiniertes `stdout`/`stderr`-Bytebudget;
* `_relocation.py`: fail-closed Ablehnung unbekannter binärer `.exe`-Launcher statt stillem Kaputt-Patchen.

**Verifizierte fragile Stellen innerhalb dieser (bewusst begrenzten) Hygiene-Schicht:**

1. **`[FAKT]` Fehlende Pfad-Eingrenzung in `EBT._evaluate_fs` (`ebt.py:499–501`):** Während `pre.fs` beim Hydrieren streng auf den Workspace begrenzt wird, wertet `post.fs` einfach `actual = Path(outcome_fs) / relative` aus — ein relativer Key wie `"../../etc/hosts"` oder ein absoluter Pfad bricht ohne `STATE-GUARD` aus `outcome_fs` aus.
2. **`[FAKT]` Symlink-`chmod`-Kante in `_remove_readonly` (`tempfs.py:25`, `pyvenv.py:54`):** Beide Funktionen lesen den Modus zwar sauber mit `os.lstat(path)`, rufen dann aber `os.chmod(path, ...)` auf, was auf POSIX Symlinks folgt (statt Symlinks beim Entschärfen auszulassen oder `follow_symlinks=False` zu prüfen). Bei einem Read-only-Ordner plus Symlink im Workspace könnten Host-Dateiberechtigungen berührt werden.
3. **`[FAKT]` Globaler `cloudpickle`-Zustand & CPython-Frame-Kopplung:** `CloudpickleCodec._register_modules` (`codecs.py:183–213`) mutiert den globalen `cloudpickle`-Registry-Zustand nicht thread-sicher; `phantom_hook.py:38` prüft `sys._getframe(1).f_code.co_name != "<module>"`, was an CPython-Interna hängt und bei Klassenbodies/Decorator-Factories bricht.
4. **`[FAKT]` / `[REKONSTRUKTION]` Mentales-Modell-Falle bei `TempFS`:** Die `RUN-008`-`GREEN_AUDIT`-Eskalation in `ask-the-docs` (`C-12`) zeigte, dass selbst ein korrekt funktionierendes `TempFS` (Target läuft im Kindprozess-`cwd`, Host-`cwd` bleibt unverändert) Agenten in die Irre führt, sobald `post`-Prädikate implizit annehmen, sie würden im Kindprozess-`cwd` ausgewertet.

### 3.3 Paketierung, Wheel-Scope & CI/Release-Qualität (`BUG-011`, `BUG-012`)

Hier liegen aus Gutachtersicht die **gravierendsten produktiven Qualitätsmängel** des aktuellen Stands `v0.1.5+`:

1. **`[FAKT]` `BUG-011` (Kritisch — ungegateter PyPI-Upload in `.github/workflows/release.yml`):** Bei einem Tag-Push `v*` starten `release.yml` und `ci.yml` unabhängig und parallel. `release.yml` prüft lediglich `scripts/check_wheel.py` auf `ubuntu-latest` und lädt das Paket unmittelbar auf PyPI hoch — **ohne** auf die 6-fach OS-/Python-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13`/`3.14`) in `ci.yml` zu warten. Durch `ask-the-docs/uv.lock` (`T-40` → `T-41`) ist dies extern unabhängig belegt: Das Wheel `0.1.5` war **`+3m 05s` nach dem Tag-Push** bereits auf PyPI live, während die volle Testsuite allein ~4,5–5 Minuten dauert.
2. **`[FAKT]` `BUG-012` (Fehlender PEP-561-`py.typed`-Marker):** Live im `ask-the-docs`-Venv reproduziert (`mypy --config-file /dev/null -c "import qb_cubie"` → `[import-untyped]`). Ursache: fehlende `src/qb_cubie/py.typed` plus `include-package-data = false` in `pyproject.toml:54` ohne `"qb_cubie" = ["py.typed"]` unter `[tool.setuptools.package-data]`. Zwingt jedes Drittprojekt mit strengem `mypy` zum Konfigurations-Workaround `follow_untyped_imports = true`.
3. **`[FAKT]` Wheel-Scope widerspricht eigener `README`-Abgrenzung:** Obwohl `README.md:89–90` ausdrücklich festhält, der gesamte Benchmark-Bereich gehöre *nicht* zum `qb-cubie`-Core, bündelt `pyproject.toml:35, 56–67` sowohl `ollama_agents`, `cubie_benchmarks` (samt `data/**/*`-Fixtures) als auch den CLI-Einstiegspunkt `cubie-bench` direkt ins Haupt-Wheel `qb-cubie` — und dieser mitausgelieferte Code wird durch `tests/conftest.py:100` (scannt nur `src/`) weder von `test_lint.py` noch von `test_styleguide.py` geprüft!
4. **`[FAKT]` Unvollständiges `[linters]`-Extra:** `pyproject.toml:29` liefert `libcst`, `mypy`, `pylint`, aber **kein `ruff`**, obwohl `qb_cubie.Ruff` seit `v0.1.5` regulär top-level exportiert wird (`ruff.py:92` setzt bewusst `in_linters_extra=False`, aber `README.md:76` erwähnt `Ruff` dort gar nicht). `ask-the-docs/pyproject.toml:10` musste deshalb `["qb-cubie[linters]>=0.1.5", "pytest", "ruff"]` pflegen.

### 3.4 Praxistauglichkeit im Spiegel von `ask-the-docs` & *Verifiability*-Lage

`[FAKT]` Der Cross-Repo-Durchlauf (`ask-the-docs` ↔ `qb-cubie`) liefert das bislang wertvollste Qualitätszeugnis des gesamten Projekts:
* **Härtetest bestanden:** Alle 5 im ersten Fremdprojekt entdeckten Schnittstellen-Schmerzen (`K-01`–`K-05`) wurden in `qb-cubie v0.1.5` binnen `4h 41m 47s` ohne neue Runtime-Abhängigkeiten und mit `0` Regressionen geschlossen; die Rück-Adoption in `ask-the-docs` `C-09` sparte netto **414 LOC** Eigenbau-Code, und der gesamte automatisierte Bestand von `ask-the-docs` läuft zum Prüfzeitpunkt mit **`191 passed, 6 deselected in 22.08s`** sauber grün (Anmerkung: erst ab Repo-Root `./ask-the-docs`, da `TESTS_ROOT = Path("tests")` und `README_PATH = Path("README.md")` in `ask-the-docs` `cwd`-relativ definiert sind).
* **Symmetrische offene Reibung:** In beiden Repos fehlt ein dokumentiertes TGD-Standardmuster für linter- und collection-sichere `PHASE_RED`-Imports noch nicht existierender `src/`-Symbole (in `ask-the-docs` `C-12` blieb ein `importlib`-Workaround nach `PHASE_GREEN` im Testcode liegen). Zudem fehlt bislang die eigentliche Brücke `qb-cubie ask` (`_COMMAND_SPECS` in `src/qb_cubie/cli.py:18–21` führt nur `docframe` und `docensurance`).
* ***Verifiability*-Kontrast nach ~90 % Telemetrie-Verlust:** `qb-cubie` `C-336`–`C-348` belegt, dass atomare Knoten-Commits (`test:` nur `tests/`, `feat:` nur `src/`, `docs:` nur `docs/`) Phasen-Disziplin auch ohne Session-Logs maschinell falsifizierbar erhalten (Diff-Parität exakt `32 files, +7805/-182` wie in `SERIES_SUMMARY.md`). Im Kontrast dazu kollabieren die gesquashten 5-Phasen-Commits in `ask-the-docs` `C-10`–`C-12` die gesamte Intra-Commit-Phasengeschichte (inkl. `tests/GREEN_AUDIT.md`) spurlos — dort ist Phasenreinheit nur noch Selbstbericht (`[LÜCKE]`).

---

## 4. `NODE_HYPOTHESIS`-Synthese: Strategische Optionen, Falsifizierbare Hypothesen & Vier-Säulen-Meta-QA

### 4.1 Konkurrierende Makro-Perspektiven (Option A vs. Option B vs. Option C)

Wie soll sich `qb-cubie` nach `v0.1.5` und dem `ask-the-docs`-Stresstest weiterentwickeln? Drei echte, gegeneinander stehende Strategien:

| Kriterium | **Option A:** Minimal-Härtung & Paket-Reife | **Option B (Empfohlen):** Ausgewogene Produkt-, Kern- & Drittprojekt-Konsolidierung | **Option C:** Streng formalisierter Verifiability-, Provenance- & Ökosystem-Ausbau |
| :--- | :--- | :--- | :--- |
| **Leitidee** | Nur harte Bugs (`BUG-011`, `BUG-012`, `BUG-010`) schließen und `v0.1.6` zügig releasen; Architektur, Wheel-Scope und Services unangetastet lassen. | Release-/Packaging-Sicherheit + Wheel-Entschlackung + Eigen-Dogfooding + API-Symmetrie (`EBT.run()`, Exports, `ebt.py`-Split) + gezielte Doku-Entlastung & optionale `ask-the-docs`-Brücke. | `qb-cubie` zur umfassenden Verifiability-Plattform ausbauen: deterministischer Forensik-/Audit-Harness, verpflichtende Git-Hook-Phasen-Gates, vollwertiger `DocSync`-Link-Healer (`BUG-004`), eingebaute LLM-`RBT`-Adapter und tief gekoppeltes `qb-cubie ask`. |
| **Geschätzter Aufwand (Solo-Dev + KI)** | Klein (1–2 fokussierte Sessions) | Mittel, gut in 3–4 schlanke TGD-Zyklen schneidbar | Hoch (mehrwöchiges Programm, hohe laufende Wartungslast) |
| **Hebel auf Produktqualität & Fremdnutzbarkeit** | Hoch für sofortige Typ-/Release-Sicherheit, aber lässt Wheel-Ballast, API-Asymmetrien und fehlendes Dogfooding offen. | **Maximal pro investierter Stunde:** Schließt die akuten Risiken *und* räumt die strukturellen Wachstumsbremsen weg, ohne neue Bürokratie aufzubauen. | Hohe konzeptionelle Tiefe, aber stark sinkender Grenznutzen für externe Nutzer durch wachsende Komplexität. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` `ebt.py` (769/777 LOC) bricht beim nächsten Feature das eigene Stil-Gate; Experimentiercode im Wheel verwässert die Marken- und Wartungsgrenze weiter. | `[RISIKO]` Das Herauslösen von `cubie_benchmarks`/`ollama_agents` aus dem Haupt-Wheel ist eine kleine Packaging-Migration (für eigene Benchmark-Skripte sauber über separates Paket oder lokales Editable-Extra abzufangen). | `[RISIKO]` Klassisches Über-Engineering für ein Solo-Projekt: hohe Selbstbeschäftigung mit Meta-Infrastruktur statt breiter Fremdnutzung; Wartungskosten von `DocFrame`/`DocSync` verdrängen den Test-Kern. |

**Bewertung & Standard-Wahl:** **Option B** schlägt Option A (weil sie den akuten `ebt.py`-Stau, den Wheel-Ballast und die Eigen-Gate-Schere mit überschaubarem Mehraufwand dauerhaft löst) und Option C (weil sie den Kernwert von `qb-cubie` stärkt statt das Projekt unter Eigen-Infrastruktur zu begraben).

---

### 4.2 Falsifizierbare Kernhypothesen (`H-D1`–`H-D4` & Gutachten-Hypothesen `H-G1`–`H-G3`)

Jede These trennt verbindlich *(a) Ist-Befund*, *(b) Hypothese & Soll-Skizze*, *(c) Gegenhypothese / Risiko* und *(d) Objektives Falsifikationskriterium*.

#### `H-D1` (aus `RUN-001`, geprüft & geschärft): *Commit-Topologie-Bedingung für Prozess-Verifiability*
* **(a) Ist-Befund (`[FAKT]`):** `qb-cubie` `C-336`–`C-348` macht Schreibgrenzen je TGD-Knoten über 13 atomare Commits direkt per `git diff --name-only` maschinell prüfbar; in `ask-the-docs` `C-10`–`C-12` hinterließ ein dokumentierter 5-Phasen-Zyklus inkl. `tests/GREEN_AUDIT.md` in gesquashten Sammel-Commits `0` Git-Spuren.
* **(b) Hypothese & Soll-Skizze:** Ohne externe Session-Telemetrie bleibt TGD-Phasenreinheit in Git **genau dann** retrospektiv falsifizierbar, wenn jeder Knoten-Übergang auf einen eigenen schreibgrenzen-reinen Commit abgebildet wird. *Soll:* Für `qb-cubie`-Entwicklung und Referenzprojekte bleibt 1 Knoten = 1 Commit (oder ein erhaltener Commit-Graph auf einem Merge-Branch statt Squash) das Standardmuster für *Verifiability*.
* **(c) Gegenhypothese / Risiko:** Bei sehr kleinen Bugfixes erzeugt 1-Commit-pro-Knoten Git-Rauschen, das Solo-Entwickler im Alltag zum Umgehen verleitet; zudem garantiert ein reiner Commit-Diff nicht, dass der Agent den Test *vor* dem Code entworfen hat (man könnte ihn nachträglich aufteilen — *Chronologie-Spoofing*).
* **(d) Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn ein rein Git-basiertes Verfahren ohne externe Telemetrie Phasen-Isolation innerhalb gesquashter Sammel-Commits deterministisch beweist — oder wenn im praktischen Einsatz die Knoten-Commit-Disziplin nachweislich öfter abgebrochen wird als eingehalten.

#### `H-D2` (aus `RUN-001`, bestätigt): *Cross-Repo-Triangulation & externe Infrastruktur-Anker als Falsifikator*
* **(a) Ist-Befund (`[FAKT]`):** Isolierte Einzel-Repo-Forensik erzeugte trotz hoher Sorgfalt zwei harte Fehlrekonstruktionen (`X-01`: 59h Stille als `ask-the-docs`-Arbeit gedeutet; `X-02`: `C-08` statt `C-07` als Auslöser, paralleler `RUN-1` übersehen), während externe Anker (`uv.lock` PyPI-`upload-time` `+3m 05s`) unabhängig `BUG-011` bewiesen.
* **(b) Hypothese & Soll-Skizze:** Kausal- und Zeitfenster-Aussagen über Multi-Repo-Agentenläufe müssen standardmäßig über externe, manipulationsresistente Zeitanker (`uv.lock`, annotierte Tags, `Stand`-Header) und Nachbar-Repos trianguliert werden, statt einem einzelnen Repo-Narrativ zu vertrauen.
* **(c) Gegenhypothese / Risiko:** Bei Projekten ohne gekoppeltes Partner-Repo oder Lockfile stehen externe Anker oft nicht zur Verfügung; Triangulation kostet zusätzliche Analysezeit.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn eine Stichprobe künftiger Einzel-Repo-Forensiken über Multi-Repo-Sprints `0` Zeitfenster- oder Kausal-Abweichungen gegenüber Cross-Repo-Lockfile-Ankern zeigt.

#### `H-D3` (aus `RUN-001`, präzisiert): *Zweiteilung der Verifiability-Lücke (Code vs. Entscheidungs-Provenance)*
* **(a) Ist-Befund (`[FAKT]` / `[LÜCKE]`):** Trotz ~90 % Telemetrie-Verlust ließ sich die technische Ursache-Wirkungs-Kette zwischen `ask-the-docs` und `qb-cubie v0.1.5` (`K-01`–`K-06`) nahezu lückenlos aus Diffs und `RUN-001.md` belegen; offen blieben fast ausschließlich vorgelagerte Entscheidungen (`59h`-Pause, Verwerfen von `RUN-9`/`RUN-10`, Verdichtung von 3 Releases auf `v0.1.5`, nicht eingecheckte `CONTEXT_TRANSFER_*.md`).
* **(b) Hypothese & Soll-Skizze:** Die wesentliche Verifiability-Lücke liegt nicht in fehlenden Tool-Logs, sondern in ephemeren Entscheidungs- und Kontext-Transfer-Dateien außerhalb von Git. *Soll:* Ein knapper 5–10-Zeilen-Entscheidungsblock (*Decision Record*) direkt im `RUN-*.md` oder `CHANGELOG`/Commit-Body schließt >70 % dieser Lücken ohne schwere Log-Archivierung.
* **(c) Gegenhypothese / Risiko:** Zu viel Entscheidungs-Dokumentation verlangsamt den schnellen Gemini-App-Dialog und veraltet sofort wieder.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn in den nächsten 2 TGD-Zyklen mit kompaktem Decision-Block in `RUN-*.md` der Anteil unaufklärbarer Scope-Sprünge (`[LÜCKE]`) nicht messbar sinkt.

#### `H-D4` (aus `RUN-001`, bestätigt & auf `qb-cubie` zurückgespiegelt): *Drittprojekt-Nutzung als externes Falsifikations-Orakel*
* **(a) Ist-Befund (`[FAKT]`):** Trotz >2.000 grüner Eigen-Tests in `qb-cubie v0.1.4` deckte der erste echte Fremdprojekt-Einsatz (`ask-the-docs`) binnen Stunden 5 Schnittstellenlücken plus `BUG-012` (`py.typed`) und die fehlende `ruff`-Extra-Kopplung auf — maßgeblich weil `ask-the-docs` das installierte Wheel streng typprüfte und Inline-Suppressions verbot.
* **(b) Hypothese & Soll-Skizze:** Eigen-Testsuiten im Editable-Checkout sind strukturell blind für Verpackungs-, Typmarker- und Drittprojekt-Ergonomie-Defekte. *Soll:* `scripts/check_wheel.py` erhält einen kleinen **externen Konsumenten-Smoke-Check** (inkl. `mypy` ohne `follow_untyped_imports` auf `import qb_cubie` + Prüfung öffentlicher Exports).
* **(c) Gegenhypothese / Risiko:** Zusätzliche Wheel-Checks verlängern CI-Läufe um ~10–20 Sekunden und erhöhen die Pflege von `scripts/check_wheel.py`.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn ein entsprechender Consumer-Smoke-Check im Wheel-Test weder `BUG-012` noch künftige Export-/Packaging-Regressionen deterministisch rot schlägt.

#### `H-G1` (Neu): *Packaging-Härtung & Wheel-Entschlackung als höchster Fremdnutzbarkeits-Hebel*
* **(a) Ist-Befund (`[FAKT]`):** Das PyPI-Wheel `qb-cubie 0.1.5` enthält `BUG-011` (ungegatetes Release), `BUG-012` (kein `py.typed`), kein `ruff` in `[linters]`, aber ungeprüfte Experimentierpakete (`ollama_agents`, `cubie_benchmarks`, `cubie-bench`).
* **(b) Hypothese & Soll-Skizze:** Das Beheben von `BUG-011` + `BUG-012`, die klare Dokumentation/Auswahl für `ruff` sowie die Herauslösung von `ollama_agents`/`cubie_benchmarks` aus dem Core-Wheel (eigenes lokales Experimentierpaket unter `experiments/`) steigert die Produktionsreife und Fremdnutzbarkeit stärker als jedes neue Core-Feature.
* **(c) Gegenhypothese / Risiko:** Bestehende lokale Skripte oder Benchmark-Workflows (`cubie-bench`) erwarten das Paket im selben Editable-Install und müssten über einen Workspace-/Editable-Install (`uv pip install -e experiments/benchmarks`) umgestellt werden.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn nach dem Umbau `scripts/check_wheel.py` fehlschlägt, das Wheel weiterhin fremde Top-Level-Pakete außerhalb `qb_cubie` enthält oder `mypy --config-file /dev/null -c "import qb_cubie"` nicht mit Exit-Code `0` besteht.

#### `H-G2` (Neu): *Eigen-Dogfooding & API-Symmetrie schließen die Qualitäts-Schere*
* **(a) Ist-Befund (`[FAKT]`):** `tests/test_lint.py` umgeht `qb_cubie.AstLinter`, ignoriert `tests/`, erlaubt 5 tote `# type: ignore`-Zeilen und verdeckt API-Unrundheiten (`EBT.run() -> RunTrace | None`, fehlende Top-Level-Exports `RBT`/`RunTrace`/`ArenaBuilder`/`DocEnsurance`, `ebt.py` 769/777 LOC, `CloudpickleCodec(isolation=1)` No-op).
* **(b) Hypothese & Soll-Skizze:** Wenn `qb-cubie` seine eigenen Linter-Adapter (`AstLinter`, `SourceLinter` inkl. `--warn-unused-ignores`) auf `src/` **und** (gestuft) auf `tests/` anwendet, `EBT.run() -> RunTrace` schärft, die Kern-Exports vereinheitlicht und `ebt.py` entlang seiner natürlichen Verantwortlichkeiten (`_arrange`/`_evaluate`/`_compare`) aufteilt, werden künftige API- und Hygiene-Regressionen im eigenen Repo statt erst beim Nutzer abgefangen.
* **(c) Gegenhypothese / Risiko:** Strengere Test-Lints über 33.109 LOC Alt-Tests können zunächst viele bestehende Befunde auslösen und Arbeit blockieren, wenn sie nicht gestuft (erst neue/Kern-Tests + `test_doc_*.py`, dann schrittweise Ausweitung) eingeführt werden.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn die Einführung von `--warn-unused-ignores` und `AstLinter`-Dogfooding entweder keine der 5 verifizierten toten Suppressions findet oder die Testlaufzeit unverhältnismäßig (>+60 s im Fast-Profil) aufbläht.

#### `H-G3` (Neu): *Isolierte Wirksamkeitsprüfung von `EBT` jenseits von TGD-Freeze*
* **(a) Ist-Befund (`[FAKT]`):** Die `gemma4:12b`-Studie ergab 7,1 % Gesamtlösung (90,5 % EBT-Nichtnutzung); `ask-the-docs` war grün, aber ohne `pytest`-Kontrollgruppe.
* **(b) Hypothese & Soll-Skizze:** Solange keine kontrollierte A/B-Prüfung mit einem fähigeren Modell (z. B. ≥30B oder Frontier-Modell) bei **identischem TGD-Freeze + Linter-Set** in beiden Armen (*TGD + `pytest`* vs. *TGD + `qb-cubie`*) vorliegt, sollte `qb-cubie` seinen Nutzwert kommunikativ nicht als „überlegenen `assert`-Ersatz“, sondern ehrlich als **strukturiertes Vertrags-, Isolations-, Meta-Gate- und Living-Docs-Toolkit** positionieren.
* **(c) Gegenhypothese / Risiko:** Ein klareres, bescheideneres Framing wirkt im Wettbewerb weniger spektakulär als große Effizienz-Versprechen; eine neue A/B-Studie kostet Rechenzeit/Budget.
* **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn eine kontrollierte A/B-Studie mit identischem TGD-Freeze auf sauberen Aufgaben eine statistisch robuste Überlegenheit reiner `EBT`-Verträge gegenüber idiomatischem `pytest` (+ `parametrize`) nachweist.

---

### 4.3 Vier-Säulen-Meta-QA (auf Projekt-Prüfanspruch & Gutachten-Empfehlungen)

#### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)
* **Prüfbefund im Bestand (`[FAKT]`):** In `scripts/check_wheel.py:91–95` prüft der Core-Smoke-Test positiv `import qb_cubie` + `EBT(...).run().evaluation is True` und negativ die Abwesenheit von `('cubie', 'pytest', ..., 'ruff', 'libcst', ...)`. Das ist sauber getrennt, **aber** die Abwesenheit von Experimentierpaketen (`ollama_agents`, `cubie_benchmarks`) wird **nicht** geprüft — sie werden im Gegenteil im selben Wheel sogar aktiv mitinstalliert!
* **Prüfbefund für geplante Gates:** Ein künftiges `py.typed`-Gate muss *sowohl* positiv die Existenz von `qb_cubie/py.typed` im entpackten Wheel prüfen *als auch* funktional `mypy --config-file /dev/null -c "import qb_cubie"` — bloßes Datei-Dasein subsumiert keine fehlerfreie PEP-561-Typauflösung (z. B. bei kaputten Re-Exports).

#### Säule 2 — Prädikatenlogische Tautologien
* **Prüfbefund im Bestand (`[FAKT]`):** In `ask-the-docs/tests/_reviewers.py:17–40` erzeugt `StructuredAgentReviewer` bei einem `check`-Prompt ohne Backtick-Tokens `required_markers = []` → `missing_markers = []` → `passed` degeneriert faktisch zu *„Text nicht leer und kein Traceback“*. Das ist eine **semantische Fast-Tautologie** unter dem Etikett `agent_review`.
* **Prüfbefund in `qb-cubie`:** `CloudpickleCodec(isolation=1)` (`codecs.py:138–141, 215–217`) erzeugt eine API-Schein-Invariante: `isolation=0` und `isolation=1` sind funktional identisch (`pass`), sodass jeder Test auf „mit `isolation=1` erfolgreich“ tautologisch immer besteht, ohne Isolation zu prüfen.

#### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)
* **Prüfbefund 1 (`[FAKT]` — `cubie` Linter-Scope):** `tests/test_lint.py` prüft nur `src/` (`conftest.py:100`). Für `ollama_agents/`, `cubie_benchmarks/` (obwohl im Wheel!) sowie alle 131 Dateien unter `tests/` ist die Prüfmenge **leer (`0` Dateien)** — ein klassischer *Vacuous Pass* auf Paket-Ebene.
* **Prüfbefund 2 (`[FAKT]` — `ask-the-docs` `DocEnsurance`-Exclude):** `ask-the-docs/tests/tests_docs/test_doc_ensurance.py:15` schließt nur `("runs", "docs/runs")` aus, nicht `docs/misc/`. Dass `docs/misc/forensics/ask-the-docs_forensics.md` grün durchlief, lag allein an `0` Fenced-Codeblöcken — sobald dort ein Beispielblock auftaucht, bricht das Gate unerwartet.
* **Prüfbefund 3 (`[FAKT]` — `ci.yml` Docs-Only-Routing):** `scripts/classify_ci_changes.py:35–39` routet Änderungen an `docs/**` und Root-`*.md` sauber auf den Job `docs` (`test_doc_frame.py` + `test_doc_ensurance.py`), was für `GUTACHTEN.md` (in `DOC_EXCLUDES`) bedeutet: Ein isolierter Commit von `GUTACHTEN.md` würde im Job `docs` zwar grün laufen, aber `GUTACHTEN.md` selbst überspringen — daher führen wir im Rahmen dieses Gutachtens explizit `qb-cubie docframe check GUTACHTEN.md` und `qb-cubie docensurance check GUTACHTEN.md` als gezielte Einzelprüfung aus!

#### Säule 4 — Fehler- & Risiko-Überlebens-Matrix (`M1`–`M10`)

Welche konkreten Defekte und blinden Flecken überleben den heutigen Stand `5826731a` **trotz 100 % grüner CI** — und welches objektive Gate fängt sie künftig deterministisch ab?

| ID | Überlebender Defekt / Blinder Fleck im Ist-Stand (`[FAKT]`) | Fundstelle | Warum heutige CI (100 % grün) ihn nicht fängt | Künftiges Pflicht-Gate (deterministisch rot bei Defekt) |
| :-: | :--- | :--- | :--- | :--- |
| **`M1`** | **Ungegateter PyPI-Upload vor CI-Abschluss (`BUG-011`)** | `.github/workflows/release.yml:19–152` | `release.yml` läuft parallel zu `ci.yml` ohne `needs:`/`workflow_call` oder Status-Check. | Release-Workflow koppelt `pypi-publish` hart an erfolgreichen Abschluss der vollständigen CI-Matrix (`workflow_call` oder GitHub-Check-Run-Gate auf `GITHUB_SHA`). |
| **`M2`** | **Drittprojekt-`mypy` scheitert an fehlendem `py.typed` (`BUG-012`)** | `pyproject.toml:54, 66–67`, `src/qb_cubie/` | Interne CI prüft `src/` lokal statt installiertes Wheel mit externem `mypy`. | `scripts/check_wheel.py` führt im frischen Venv `mypy --config-file /dev/null -c "import qb_cubie"` aus (muss Exit `0` liefern). |
| **`M3`** | **Experimentiercode landet ungeprüft im PyPI-Wheel** | `pyproject.toml:35, 56–67`, `tests/conftest.py:100` | `test_lint.py`/`test_styleguide.py` scannen nur `src/`; `check_wheel.py` testet `benchmarks` sogar als Teil desselben Wheels. | Wheel-Manifest-Check (`zipfile` in `check_wheel.py`): Top-Level-Pakete im Core-Wheel `== {"qb_cubie"}` (nach Auslagerung von `ollama_agents`/`cubie_benchmarks`). |
| **`M4`** | **Tote `# type: ignore`-Kommentare & ungelintete Tests** | `codecs.py:173,184,210`, `test_doc_frame.py:66`, `test_doc_ensurance.py:39` | `tests/test_lint.py` setzt kein `--warn-unused-ignores` und scannt `tests/` nicht. | `MyPy(..., extra_args=["--warn-unused-ignores"])` via `AstLinter` auf `src/` + schrittweise Test-Scopes. |
| **`M5`** | **`EBT._evaluate_fs` erlaubt Pfadausbruch über `post.fs`-Keys** | `src/qb_cubie/core/ebt.py:499–501` | `hydration.py` prüft nur `pre.fs`, nicht `post.fs`-Schlüssel in `_evaluate_fs`. | Neuer `PHASE_RED`-Kontrakttest: `post=WorldState(fs={"../escape.txt": ...})` muss `ValueError` (`STATE-GUARD`) werfen. |
| **`M6`** | **`_remove_readonly` ruft `os.chmod` auf POSIX-Symlinks auf** | `tempfs.py:25`, `pyvenv.py:54` | Bestehende Teardown-Tests prüfen nur reguläre Read-only-Dateien, keine Symlinks in Read-only-Ordnern. | Neuer `PHASE_RED`-Test (POSIX): Read-only-Ordner mit Symlink auf schreibgeschützte Host-Datei darf Host-Dateirechte beim `teardown()` nicht verändern. |
| **`M7`** | **`ebt.py` steht 8 Zeilen vor eigenem `MODULE_LIMIT = 777`** | `src/qb_cubie/core/ebt.py` (769 LOC), `Style-Guide.md:32 vs. 76` | 769 ≤ 777 besteht aktuell noch knapp; Stil-Doku ist widersprüchlich. | Modul-Split von `ebt.py` (<500 LOC) + Bereinigung des 500-vs.-777-Widerspruchs in `Style-Guide.md`. |
| **`M8`** | **`CloudpickleCodec(isolation=1)` No-op & `MSGspecCodec` 2-Tupel-Typo** | `src/qb_cubie/core/arenas/codecs.py:81–90, 138–141, 215–217` | Tests prüfen nur, dass `TypeError` geworfen wird, nicht `len(exc.args) == 1` oder echte Wirkung von `isolation`. | Kontrakttest für saubere 1-String-Fehlermeldung + klare Deprecation/Warnung oder Entfernung des wirkungslosen `isolation`-Parameters. |
| **`M9`** | **`DocFrameBrokenRoute` schneidet Dateinamen mit `(...)` ab (`BUG-010`)** | `doc_frame_rules.py:20` (`([^)]+)`) | Betroffener Ordner `docs/misc/lake` ist über `DOC_EXCLUDES` ausgeblendet. | Unit-Test für balancierte Klammern (`./report(1).md`) in `test_rules_and_docframe.py`. |
| **`M10`** | **Fehlende `RBT`-Semantik-Tiefe in Drittprojekten („Backtick-Tautologie“)** | `ask-the-docs/tests/_reviewers.py:17–40` | `RBT` validiert nur `ReviewData(passed=bool)` — ein Reviewer ohne echten Prüfgehalt bleibt grün. | Doku-Leitplanke in `GUIDE_Quality-Assurance.md` / `RBT`-Guide: Deterministische Marker-Checks gehören in `EBT`, nicht unter das `RBT`/`agent_review`-Label. |

---

## 5. Schwerpunkt 3: Wissenschaftlich bescheidener Bewertungs-Versuch & herzliche Empfehlungen

### 5.1 Vorläufige Einordnung des Ist-Zustands (ohne Schulnoten-Dogma)

Bewusst verzichten wir auf pseudowissenschaftliche Prozent-Scores oder Schulnoten. Auf Basis unserer verifizierten Stichproben ordnen wir den heutigen Reifegrad von `qb-cubie` (`v0.1.5+`, `5826731a`) nüchtern in fünf Teilbereichen ein:

| Teilbereich | Vorläufige Einordnung | Begründende Evidenz (`[FAKT]` / `[REKONSTRUKTION]`) |
| :--- | :--- | :--- |
| **Laufzeitkern (`EBT`, `WorldState`, `TempFS`, `PyVenv`, `RunTrace`)** | **Technisch reif & überraschend stabil (Alpha+ / frühe Beta)** | 0 Laufzeitbugs im gesamten `ask-the-docs`-Aufbau (191 grüne Tests); 2.750 eigene Tests; durchdachte Prozess-/Hydrierungs-Hygiene. Kleinere Schärfungen nötig (`EBT.run()`-Typ, `post.fs`-Confinement, `ebt.py`-Split). |
| **Statische Analyse & Meta-Gates (`AstLinter`, `SourceLinter`, 4 Built-in-Regeln)** | **Hoher Praxiswert, noch leicht uneinheitlich** | In `ask-the-docs` `C-09` sofort produktiv (-414 LOC Eigenbau-Code). Offene Kanten: `Pylint`-Adapter hinter `MyPy`/`Ruff` zurück, `ruff` außerhalb `[linters]`, fehlendes Eigen-Dogfooding in `tests/test_lint.py`. |
| **Services (`service_core`, `DocEnsurance`, `DocFrame`)** | **Geteiltes Bild (stark im Kern, Scope-Risiko bei `DocFrame`)** | `service_core` sauber entkoppelt (`C-250`–`C-256`); `DocEnsurance` praxisbewährt in `ask-the-docs`. `DocFrame` ist mit 2.142 LOC + deutschen Cubie-Konstanten + `BUG-004`/`BUG-010` ein schwerer Eigenbau-Prototyp im Core-Paket. |
| **Paketierung, Extras & Release-CI** | **Akut nachbesserungsbedürftig (Haupt-Engpass)** | `BUG-011` (ungegateter PyPI-Upload), `BUG-012` (`py.typed`), ungeprüfte Experimente (`ollama_agents`/`cubie_benchmarks`) im Wheel. |
| **Methodik (TGD), Doku & empirische Evidenz** | **Gedanklich originell & epistemisch vorbildlich ehrlich — aber im Umfang schwer** | Herausragende intellektuelle Redlichkeit (Fallibilismus, Floor-Effekt-Paper, `RUN-003`-Selbstkorrektur). Für Drittnutzer erschwert die 20.000-LOC-Doku-Masse den leichten Einstieg; ein kontrollierter A/B-Beleg für `EBT` vs. `pytest` steht aus. |

### 5.2 Ein herzliches Wort an den Entwickler

Was hier in gut drei Monaten, 352 Commits in `qb-cubie`, einer sauber dokumentierten A/B-Studie auf lokaler Consumer-Hardware und dem ersten echten Drittprojekt `ask-the-docs` entstanden ist, verdient ehrliche Anerkennung. Besonders selten — gerade im KI-Umfeld — ist die **epistemische Haltung** dieses Projekts: Nicht wegzuschauen, wenn eine 59-Läufe-Studie einen Floor-Effekt zeigt; einen Forensik-Bericht nicht schönzureden, sondern mit `RUN-003` methodisch nachzuprüfen; und die eigenen Grenzen von `TempFS`/`PyVenv` und der Windows-/macOS-CI offen auszusprechen. Diese intellektuelle Redlichkeit ist das kostbarste Fundament von `qb-cubie`.

Genau aus dieser Wertschätzung heraus lautet der wichtigste Rat für die nächsten Wochen: **Mut zur Reduktion!** Du hast bereits bewiesen, dass du komplexe Architektur- und Prozesssysteme sauber bauen kannst. Der höchste Hebel liegt jetzt nicht in der nächsten Abstraktionsschicht, im nächsten Service oder im siebten Handbuch — sondern darin, **das bereits Gebaute leichter, sicherer, schärfer und für Außenstehende in 5 Minuten greifbar zu machen.** Kleine, gezielte Aufräum- und Härtungsschritte werden die Qualität und Freude an `qb-cubie` spürbar stärker heben als jedes neue Großfeature.

### 5.3 Priorisierte Beschlusstabelle (`E1`–`E10`) für *Consent-by-Exception*

Für einen Folge-`RUN` genügt das Signal **`EMPFEHLUNGEN: ALLE`** (plus eventuelle explizite Ausnahmen wie *„außer E4: ...“*):

| ID | Gestaltungs- / Handlungspunkt | **Standard-Empfehlung** (Priorität) | Hebel & Aufwand | Folgeabschätzung bei Abweichung |
| :-: | :--- | :--- | :--- | :--- |
| **`E1`** | **Strategischer Pfad (`A` vs. `B` vs. `C`)** | **Option B (Ausgewogene Produkt-, Kern- & Drittprojekt-Konsolidierung)** in 3–4 schlanken TGD-Zyklen *(P0)* | Sehr hoch / mittel | Option A verschiebt `ebt.py`-Stau und Wheel-Ballast; Option C bindet Wochen in Meta-Infrastruktur ohne Fremdnutzer-Gewinn. |
| **`E2`** | **Release-CI-Sicherung (`BUG-011`)** | **Sofort schließen (`v0.1.6`-Blocker):** `release.yml` ruft `ci.yml` über `workflow_call` (oder wartet über verifizierten Status-Check auf alle 6 Matrix-Jobs + `docs` für `GITHUB_SHA`), bevor GitHub-Release & PyPI-Upload starten *(P0)* | Kritisch / gering (1–2 h) | Jeder künftige Tag-Push kann weiter ungeprüft kaputte Windows-/macOS- oder Repo-Änderungen live auf PyPI publizieren. |
| **`E3`** | **PEP-561-Marker (`BUG-012`) & Consumer-Smoke-Check** | **Sofort schließen (`v0.1.6`):** Leere `src/qb_cubie/py.typed` anlegen, `"qb_cubie" = ["py.typed"]` in `pyproject.toml` ergänzen und in `scripts/check_wheel.py` `mypy --config-file /dev/null -c "import qb_cubie"` prüfen *(P0)* | Sehr hoch / sehr gering (<1 h) | Drittprojekte wie `ask-the-docs` bleiben dauerhaft auf den `follow_untyped_imports = true`-Workaround angewiesen. |
| **`E4`** | **Wheel-Entschlackung (`ollama_agents` & `cubie_benchmarks`)** | **Aus dem Core-Wheel lösen:** `ollama_agents`, `cubie_benchmarks` und `cubie-bench` aus dem Haupt-`pyproject.toml` von `qb-cubie` in ein eigenes lokales Paket unter `experiments/` ausgliedern, sodass das PyPI-Wheel ausschließlich `qb_cubie` liefert *(P1)* | Hoch / mittel (2–3 h) | PyPI-Nutzer installieren weiter 448 ungeprüfte Experimentierdateien und ein fremdes CLI entgegen der eigenen `README`-Aussage. |
| **`E5`** | **API-Symmetrie, Exports & kleine Detail-Fixes** | **Gezielt glätten:** `EBT.run() -> RunTrace` (nicht `RunTrace /| None`); Top-Level-Exports um `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`, `DocEnsurance` ergänzen; `MSGspecCodec._serialization_error`-Typo/2-Tupel beheben; `CloudpickleCodec(isolation=...)` sauber als Warnung/Deprecated markieren oder entfernen; `Pylint`-Adapter an `MyPy`/`Ruff`-Guards angleichen; `Ruff`-Installationshinweis in `README.md` ergänzen *(P1)* | Hoch / gering–mittel (2–3 h) | Externe Projekte importieren weiter interne `qb_cubie.core.*`-Pfade und kämpfen mit vermeidbaren Typ- und Adapter-Asymmetrien. |
| **`E6`** | **Isolations-Hygiene-Kanten & `BUG-010`** | **Minimal-invasiv härten:** Pfad-Confinement auch auf `post.fs`-Keys in `EBT._evaluate_fs`; Symlink-sicheres `_remove_readonly` (keine `os.chmod`-Verfolgung auf Symlinks); balanciertes Klammer-Parsing in `doc_frame_rules.py:20` (`BUG-010`) *(P1)* | Mittel–hoch / gering (1–2 h) | Kleine, aber vermeidbare Hygiene-Lücken bleiben offen und untergraben das Vertrauen in die ansonsten sehr starke Arena-Technik. |
| **`E7`** | **`ebt.py`-Modularisierung & Styleguide-Pragmatismus** | **`ebt.py` (769 LOC) sauber in 2–3 Submodule spalten** (z. B. `_state_validation.py`, `_comparison.py`, `ebt.py` <450 LOC), den 500-vs.-777-Widerspruch in `Style-Guide.md` auflösen und die 12-Zeilen-Regel künftig pragmatisch auf **15–20 Zeilen** (oder Komplexitätsgrenze) prüfen statt Micro-Splitting zu erzwingen *(P2)* | Mittel–hoch / mittel (2–3 h) | Beim nächsten `EBT`-Feature bricht `ebt.py` das eigene `MODULE_LIMIT = 777`; künstliche Hilfsklassen (`_ArenaState`) häufen sich weiter. |
| **`E8`** | **Eigen-Dogfooding (`tests/test_lint.py`)** | **Stufenweise umstellen:** `tests/test_lint.py` auf `qb_cubie.AstLinter` + `--warn-unused-ignores` umstellen, die 5 toten `# type: ignore`-Kommentare entfernen und das Gate schrittweise (beginnend bei `tests/test_*.py` und neuen Testmodulen) auf `tests/` ausweiten *(P2)* | Hoch / gering–mittel (1–2 h) | `qb-cubie` wendet intern weiter schwächere Prüfungen an als es seinen eigenen Nutzern in den Handbüchern vorschreibt. |
| **`E9`** | **Umgang mit `DocFrame`, `BUG-004` & `ask-the-docs`-Brücke** | **`DocFrame` einfrieren (kein `DocSync`-Ausbau im Core) & `ask-the-docs` lose gekoppelt halten:** `DocFrame` vorerst als explizit intern/experimentell belassen (kein großes `BUG-004`/`DocSync`-Projekt im Core); eine `qb-cubie ask`-Integration nur als schlankes, optionales Plugin/Extra ohne Runtime-Kopplung anbinden — erst nach `E2`–`E5` *(P2)* | Hoch (Fokus-Schutz) / gering | Ein Ausbau von `DocFrame`/`DocSync` und fest verdrahtetem `ask` vergrößert den Wartungs-Monolithen und zieht Fokus vom Kern ab. |
| **`E10`** | **Leichtgewichtige *Verifiability* & Einsteiger-Doku** | **Drei kleine Hoch-Hebel-Gewohnheiten:** (1) 1-Knoten-=-1-Commit für TGD-Läufe (kein Squash über Phasengrenzen); (2) 5-Zeilen-Decision-Block im `RUN-*.md` statt externer `CONTEXT_TRANSFER`-Dateien; (3) ein knapper **„5-Minuten-Einstieg“** (ohne TGD-/DocFrame-Pflicht) plus dokumentiertes `PHASE_RED`-Import- & `TempFS`-`cwd`-Muster in den Arena-/TGD-Guides *(P2)* | Hoch / gering (1–2 h) | Verifiability-Lücken bei Kontext-Transfers wiederholen sich; Drittnutzer prallen weiter an 20.000 LOC Handbüchern ab. |

---

## 6. Verifikations- & Stichproben-Tabelle

Alle im Rahmen von `RUN-002` rein lesend durchgeführten Primärquellen-Checks und Prüfkommandos (inkl. der beiden unabhängigen Subagenten-Gegenprüfungen):

| Prüfschritt | Kommando / Primärquelle | Ergebnis (`[FAKT]`) |
| :--- | :--- | :--- |
| **Pre-Flight-Triage (beide Repos)** | `git -C ./cubie status -s` · `git -C ./ask-the-docs status -s` · `git log -n 3 --oneline` | Beide Working Trees sauber; `./cubie` an `5826731a` (352 Commits), `./ask-the-docs` an `00f220a` (13 Commits). |
| **Repo-Vermessung & Test-Aufschlüsselung** | Python-Skript über `./cubie` (`src/`, `tests/`, `docs/`, `experiments/`, `scripts/`) und `./ask-the-docs` | `src/qb_cubie`: 63 Dat., 12.095 LOC, 914 Fkt.; realer Testcode: 131 Dat., 33.109 LOC (`tests/.arenas`: 866 generierte `.py`-Dat. getrennt erkannt); `docs`: 89 `.md`, 20.088 LOC; `ask-the-docs`: 11 `src` (1.073 LOC), 51 `tests` (4.864 LOC). |
| **Pytest-Sammlung (`qb-cubie`)** | `cd ./cubie && .venv/bin/python -m pytest --collect-only -q` und `-m ""` | `2648/2750` Fast-Tests gesammelt (`102 deselected`), gesamt `2750` Tests. |
| **Stil-, Lint- & Doku-Gates (`qb-cubie`)** | `./cubie/.venv/bin/python -m pytest -q ./cubie/tests/test_styleguide.py ./cubie/tests/test_lint.py ./cubie/tests/test_doc_frame.py ./cubie/tests/test_doc_ensurance.py` | `15 passed, 9 deselected in 27.89s` (alle aktiven Gates grün). |
| **Live-Testsuite (`ask-the-docs`)** | `cd ./ask-the-docs && .venv/bin/python -m pytest -q tests/tests_tests tests/test_quality_linters.py tests/tests_core tests/tests_cli_building tests/tests_cli tests/tests_docs` | `191 passed, 6 deselected in 22.08s` (Hinweis: bei Aufruf außerhalb `./ask-the-docs` schlagen 18 `cwd`-relative Pfad-Tests fehl). |
| **Live-Reproduktion `BUG-012` (`py.typed`)** | `cd ./ask-the-docs && .venv/bin/python -m mypy --config-file /dev/null -c "import qb_cubie"` | Bestätigt: `error: Skipping analyzing "qb_cubie": module is installed, but missing library stubs or py.typed marker [import-untyped]`. |
| **Tote `# type: ignore`-Prüfung (`qb-cubie`)** | `cd ./cubie && MYPYPATH=src .venv/bin/python -m mypy --warn-unused-ignores --warn-unreachable --check-untyped-defs tests/test_doc_frame.py tests/test_doc_ensurance.py` | 5 ungenutzte `# type: ignore` entdeckt: `codecs.py:173, 184, 210`, `test_doc_ensurance.py:39`, `test_doc_frame.py:66`. |
| **Primärquellen-Stichproben (Code & CI)** | Direktes Lesen von `ebt.py`, `rbt.py`, `tempfs.py`, `pyvenv.py`, `codecs.py`, `phantom_hook.py`, `linter.py`, `mypy.py`, `ruff.py`, `pylint.py`, `cli.py`, `__init__.py`, `doc_frame.py`, `doc_frame_rules.py`, `frame_blocks.py`, `pyproject.toml`, `ci.yml`, `release.yml`, `check_wheel.py`, `classify_ci_changes.py`, `ask-the-docs/tests/_reviewers.py`, `test_ask_service.py`, `test_rbt_rendered_output.py`, `test_quality_linters.py`, `test_doc_ensurance.py` | Alle Architektur-, API-, Isolations-, Packaging- und `RBT`-Befunde zeilengenau verifiziert (inkl. `ebt.py` 769/777 LOC, `CloudpickleCodec(isolation=1)` No-op, `StructuredAgentReviewer` Backtick-Regex, Wheel-Scope). |
| **Unabhängige Gegenprüfung gegen *Confirmation Bias*** | 2 frische `research`-Subagenten (*Code & API Advocatus Diaboli*, *Idea & Methodology Skeptic*) | Alle Schlüsselbefunde (`post.fs`-Confinement, `_remove_readonly`-Symlink-`chmod`, `doc_frame` 2.142 LOC, `StructuredAgentReviewer`, `gemma4:12b`-Floor-Effekt) unabhängig erhoben und anschließend durch den Orchestrator gegen Primärquellen gegengeprüft. |
| **CLI- & Gate-Abschlussprüfung (`GUTACHTEN.md`)** | `cd ./cubie && .venv/bin/python -m qb_cubie docframe check GUTACHTEN.md --format text`, `docensurance check GUTACHTEN.md --format text`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`, `git status -s` | `docframe check`: `OK`; `docensurance check`: `OK`; Repo-Doku-Gates: `2 passed in 24.99s`; Schreibgrenzen: ausschließlich `?? GUTACHTEN.md` in `./cubie`, sauberer Working Tree in `./ask-the-docs`. |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[README](./README.md) • [Bekannte Bugs (`KNOWN_ISSUES.md`)](./KNOWN_ISSUES.md) • [QA-Handbuch](./docs/GUIDE_Quality-Assurance.md) • [TGD-Handbuch](./docs/GUIDE_TGD.md) • [Knoten `NODE_HYPOTHESIS`](./docs/tgd/NODE_HYPOTHESIS.md) • [Forensik-Review (`R-01`–`R-07`)](./docs/misc/forensics/qb-cubie_forensics_review.md)
<!-- /qb:frame -->
