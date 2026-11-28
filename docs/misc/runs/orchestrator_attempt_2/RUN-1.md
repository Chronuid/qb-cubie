# RUN-1: BUG-008 & BUG-009 — Voll-autonomer TGD-Durchlauf (`orchestrator_attempt_2`)

- **Modus:** Voll-autonomer TGD-Durchlauf im AGY-Orchestrator-Modus (Praxistest des Zusammenspiels aus modularem TGD-Baukasten und Orchestrierung)
- **Knoten-Handbücher:**  
 [TGD-Baukasten (`docs/tgd/README.md`)](../../../tgd/README.md) · situativ  
 [NODE_ANALYSIS](../../../tgd/NODE_ANALYSIS.md),  
 [NODE_HYPOTHESIS](../../../tgd/NODE_HYPOTHESIS.md),  
 [NODE_PHASE_RED](../../../tgd/NODE_PHASE_RED.md),  
 [NODE_PHASE_GREEN](../../../tgd/NODE_PHASE_GREEN.md),  
 [NODE_GREEN_AUDIT](../../../tgd/NODE_GREEN_AUDIT.md),  
 [NODE_LIVING_DOCS](../../../tgd/NODE_LIVING_DOCS.md)  
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-1.md`)*
- **Ausgangs-Commit (`HEAD -> main, origin/main`):** `0b9227fc` (Tried RUN-006. New GPT-Review in 'GUTACHTEN.md')
- **Ziel-Artefakte:** `src/`, `tests/`, `.github/workflows/ci.yml`, betroffene Dokumentation (`docs/`, `KNOWN_ISSUES.md`, `CHANGELOG.md`, `docs/misc/lake/SOLVED_ISSUES.md`) sowie Lauf-Zwischenberichte unter `docs/misc/runs/orchestrator_attempt_2/` — jeweils strikt innerhalb der Schreibgrenzen des aktiven TGD-Knotens
- **Herkunft:** `Mensch (<3) + Gemini-App (Neon, high)`

## 1. Ziel (Was das hier ist & Scope)
Dieser Durchlauf ist ein **kontrollierter Praxistest**, um zu beobachten, wie die neuen modularen TGD-Knoten-Spezifikationen (`docs/tgd/`) mit dem neuen AGY-Orchestrator-Modus im voll-autonomen Betrieb harmonieren.

Fachlicher Scope sind die beiden klar abgegrenzten offenen Bugs aus [`KNOWN_ISSUES.md`](../../../../KNOWN_ISSUES.md):
1. **`BUG-008` (`DocFrame` & `DocEnsurance`):** `foot`-Zone-Kopplung bei `CUBIE_DOC_FRAME_2`/`CUBIE_DOC_FRAME_3`, unerwünschtes Überschreiben kuratierter Footer durch `DocFrame.update()` sowie direkte Akzeptanz einzelner `DocFrameRuleSet`-/`DocRuleSet`-Instanzen (ohne 1-Tupel-Zwang) in `DocFrame.check()` und `DocEnsurance`.
2. **`BUG-009` (GitHub Actions CI):** Schlanker Doku-Gate-Lauf in `.github/workflows/ci.yml` bei reinen Dokumentations-Änderungen statt vollständigem Multi-OS-Matrix-Durchlauf.

**Bewusst Out-of-Scope:**
- **`BUG-004`** (reserviert für einen späteren `DocSync`-Service).
- **Windows-CI (`windows-2022`):** Bleibt für ein separates, isoliertes Experiment ausgeklammert.

## 2. Kontext-Delta
- Die universellen TGD-Knoten-Handbücher (`docs/tgd/NODE_*.md`) und das `qb-cubie`-Projekt-Profil (`DEV-GUIDE_TGD-Workflow.md`) sind aktiv etabliert.
- `docs/misc/runs/orchestrator_attempt_2/` dient als dedizierter, über `DOC_EXCLUDES` von den globalen Doku-Gates entkoppelter Lauf-Ordner für sämtliche Steuer-, Analyse-, Hypothesen- und Abschluss-Artefakte dieses Experiments.
- Aktueller Arbeitsverzeichnis- und `HEAD`-Stand sowie die konkreten Implementierungsdetails in `src/`, `tests/` und `.github/workflows/ci.yml` werden vom Orchestrator im Pre-Flight direkt am realen Bestand verifiziert.

## 3. Freigabe & Leitlinien (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` — sämtliche Knoten-Verträge ($P$/$Q$), Schreibgrenzen, Pre-Flight-Triage (3-Klassen-Modell), Qualitäts-Gates und Prozess-Mutanten-Regeln (`PM1`–`PM8`) aus [`docs/tgd/README.md`](../../../tgd/README.md) und [`DEV-GUIDE_TGD-Workflow.md`](../../../dev/DEV-GUIDE_TGD-Workflow.md) gelten verbindlich.
- **Orchestrierungs-Freiheit:** Der Orchestrator entscheidet eigenständig über den Zuschnitt und die Reihenfolge im TGD-Baukasten (z. B. ob `BUG-008` und `BUG-009` getrennt oder gemeinsam orchestriert werden und wo situativ `NODE_ANALYSIS` oder `NODE_HYPOTHESIS` sinnvoll sind). Entscheidend ist die disziplinierte Einhaltung der jeweiligen Rollenwechsel (frischer Kontext), der Freeze- und Diagnose-statt-Edit-Regeln sowie eine saubere Synchronisation der Dokumentation (`NODE_LIVING_DOCS`) am Ende.
- **Leitplanken / Ausnahmen:**
  - Sämtliche Berichte und Lauf-Notizen im Ordner `docs/misc/runs/orchestrator_attempt_2/` ablegen (bei `ANALYSIS*`/`HYPOTHESIS*` gemäß `CUBIE_DOC_FRAME_2`).
  - Kein eigenmächtiges `git push` (und kein Release-Tagging); am Ende einen sauber verifizierten Stand samt knapper Abschlussübersicht (inkl. kurzer Rückmeldung, wo die TGD-Spezifikation in der Orchestrierung gut griff oder Reibung erzeugte) für das menschliche Review hinterlassen.
  - Eigenständige Zwischen-Commits sind kostenlos und erwünscht.

## 4. Relevante Referenzen

> **Orientierung für die Orchestrierung (Quick-Views & kontextsparendes Routing):**  
> Die `README.md`-Dateien in `docs/` und `tests/` fungieren als **Quick-Views und Routing-Indizes** – nutze sie als Einstieg, um pro TGD-Knoten gezielt nur die jeweils benötigten Handbücher in den frischen Sub-Kontext zu laden statt pauschal alles mitzugeben. Insbesondere die **Quality-Assurance-Handbücher** dienen als verbindlicher Leitfaden für `HYPOTHESIS` und `PHASE_RED` (saubere `EBT`-Verträge, Vermeidung von *Vacuous Passes*, korrekte `expect`-Flags und Quantoren), während `docs/dev/` und `tests/README.md` die konkreten Ausführungs-, Stil- und Prüf-Gates verankern.

- **Dokumentations-Navigation (Quick-Views & Routing-Indizes):**
  - [Dokumentations-Übersicht (`docs/README.md`)](../../../README.md) — zentraler Einstieg und Wegweiser über alle Doku-Bereiche
  - [TGD-Knoten-Übersicht (`docs/tgd/README.md`)](../../../tgd/README.md) — Topologie, Einzelverträge (`NODE_*`) und gemeinsame Prozess-Invarianten
  - [Entwicklerdokumentation (`docs/dev/README.md`)](../../../dev/README.md) — Routing zu Workflow-Profil, Styleguide, Service-Architektur und Berichts-Konventionen
  - [Core-Dokumentation (`docs/core/README.md`)](../../../core/README.md) — verbindliche Core-Referenzen (`Contract-Semantics`, `EBT`, `RBT`, Arenen, Linter)
  - [Testsuite-Leitfaden (`tests/README.md`)](../../../../tests/README.md) — Marker-Profile, `Makefile`-Ziele und Hypothesis-Profile
  - [Hintergrund & Archiv (`docs/misc/README.md`)](../../README.md) — Übersicht zu `runs/` (aktive Läufe) und `lake/` (Archiv, Analysen, behobene Bugs)

- **Quality-Assurance-Handbücher (insb. für `HYPOTHESIS`, `PHASE_RED` & Meta-QA):**
  - [Qualitätssicherung mit Cubie (`GUIDE_Quality-Assurance.md`)](../../../GUIDE_Quality-Assurance.md) — Gesamtüberblick über orthogonale Prüfschichten, $Q_{\text{Ist}}$ vs. $Q_{\text{Soll}}$ und `EBT`-Grundlagen
  - [Vertragsaufbau: Eindeutigkeit & Kopplung (`GUIDE_Contract-Design.md`)](../../../GUIDE_Contract-Design.md) — eindeutige `1×1`-Verträge, `@pytest.mark.parametrize` und Vermeidung gemischter `pre`/`post`-Listen
  - [Erwartungssteuerung & Safety (`GUIDE_Expect-Flags.md`)](../../../GUIDE_Expect-Flags.md) — `expect`-Flags auf `WorldState`-/`EBT`-Ebene, `STATE-GUARD`s und Schutz vor *Vacuous Passes*
  - [Fortgeschrittene Quantoren (`GUIDE_Quantifiers.md`)](../../../GUIDE_Quantifiers.md) — Standard-Quantoren (`pre="all"`, `post="exists"`) und explizite Umschaltung via `{"quantor": ..., "states": ...}`
  - [Test-Guided Development (`GUIDE_TGD.md`)](../../../GUIDE_TGD.md) — Epistemologie (Fallibilismus), symmetrische Schienen und kontrollierte Rückwärtstür (`GREEN_AUDIT`)

- **Projekt-Workflow, Berichtsformat & Stil-Gates (`docs/dev/`):**
  - [DEV-GUIDE: TGD-Workflow-Profil (`DEV-GUIDE_TGD-Workflow.md`)](../../../dev/DEV-GUIDE_TGD-Workflow.md) — verbindliche `qb-cubie`-Kommandos, Fixture-Hygiene (`F1`–`F3`) und `PM1`–`PM8`
  - [DEV-GUIDE: Berichte, Analysen & Audits (`DEV-GUIDE_Agent-Reports.md`)](../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Provenance-Header und Berichtsstruktur
  - [Styleguide (`Style-Guide.md`)](../../../dev/Style-Guide.md) — Code- und Struktur-Regeln für `PHASE_GREEN` (`tests/test_styleguide.py`)

- **Bug-Definitionen & betroffene Service-Handbücher:**
  - [KNOWN_ISSUES.md (`BUG-008`, `BUG-009`)](../../../../KNOWN_ISSUES.md)
  - [SOLVED_ISSUES.md (u. a. historischer Bezug `BUG-005`)](../../lake/SOLVED_ISSUES.md)
  - [Service-Core (`GUIDE_Service-Core.md`)](../../../services/GUIDE_Service-Core.md)
  - [DocFrame (`GUIDE_DocFrame.md`)](../../../services/GUIDE_DocFrame.md)
  - [DocEnsurance (`GUIDE_DocEnsurance.md`)](../../../services/GUIDE_DocEnsurance.md)

- **Direkt benannte Arbeits- & Prüfbereiche:**
  - [doc_frame_rules.py](../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py)
  - [doc_frame.py](../../../../src/qb_cubie/core/services/doc_frame/doc_frame.py)
  - [doc_ensurance.py](../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py)
  - [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml)
  - [test_doc_frame.py](../../../../tests/test_doc_frame.py)
  - [test_doc_ensurance.py](../../../../tests/test_doc_ensurance.py)
  - [test_rules_and_docframe.py](../../../../tests/tests_core/tests_service_core/test_rules_and_docframe.py)