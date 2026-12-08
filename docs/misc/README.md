<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Hintergrund und optionale Entwicklungsunterlagen

![Cubie](../.assets/cubie-logo-written.png)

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

Die Texte zu *Clean-Code-Pragmatism*, *Die Suchmaschine von Babel*,
*Erweitertes PBT* und *FP-OOP-Isomorphismus* enthalten Hintergrundüberlegungen.
Sie sind keine verbindlichen API-Verträge oder Nachweise implementierter Funktionen.
Demgegenüber dokumentieren die [Lektionen aus der Testsuite-Reparatur (`RUN-001`)](./LESSONS_Test-Suite-Repair.md) reale, `DocEnsurance`-verifizierte QA-Muster und Praxisregeln für Menschen und KI-Agenten.

<!-- qb:frame id="CUBIE_DOC_FRAME_3" zone="router" mode="table" dir="." recursive="false" -->
| Dokument | Inhalt und Geltung |
| :--- | :--- |
| [Clean-Code Pragmatismus](./Clean-Code-Pragmatism.md) | Dieser Essay diskutiert kontextabhängige Entwurfsentscheidungen und pragmatische Clean-Code-Prinzipien. |
| [Die Suchmaschine von Babel: eine Metapher](./Die-Suchmaschine-von-Babel.md) | **Status: konzeptioneller Essay.** Cubie enthält weder eine Suchmaschine für Programme noch einen Codegenerator. Den implementierten Vertrag beschreibt die [Semantikreferenz](../core/GUIDE_Contract-Semantics.md). |
| [Erweitertes Property-Based Testing: konzeptionelle Einordnung](./Erweitertes-PBT.md) | **Status: konzeptioneller Vorschlag, keine implementierte Cubie-API.** Die frühere Bezeichnung „ePBT“ fasste unterschiedliche Qualitätssicherungsverfahren zusammen. Sie bezeichnet hier keinen etablierten Beweiskalkül und keine automatisch nachgewiesenen universellen Eigenschaften. Die vorhandene Cubie-Semantik steht in der [Vertragsreferenz](../core/GUIDE_Contract-Semantics.md). |
| [FP-OOP-Isomorphismus](./FP-OOP-Isomorphismus.md) | Dieser Essay untersucht Beziehungen zwischen funktionaler und objektorientierter Programmierung. |
| [Lektionen aus der Testsuite-Reparatur (`RUN-001`)](./LESSONS_Test-Suite-Repair.md) | Theoretische und praxisnahe QA-Lektionen aus der systematischen Reparatur der `qb-cubie`-Testsuite (`1f7c90ac` → `afd365cc`, `src/ = 0`): elf wiederkehrende Fehlermuster (`P1`–`P11`), ihre vermuteten Ursachen, verifizierte Reparaturen mit ausführbaren `DocEnsurance`-Beispielen sowie eine Checkliste für Menschen und KI-Agenten. |
<!-- /qb:frame -->

Die hier verbliebenen Agenten-/Benchmark-Konzepte, Anforderungsentwürfe und
Entwicklungsprotokolle sind optionale historische Arbeitsunterlagen. Die übrige
Dokumentation setzt ihre Verfügbarkeit nicht voraus; sie können aus dem Kontext
oder Checkout entfernt werden. Relevante Informationen werden eigenständig in
den jeweiligen Bereichen geführt:

| Bereich | Eigenständige Dokumentation |
| --- | --- |
| Benchmark-Nutzung, Loadervertrag, Bewertungsgrenzen und ausstehende Nachweise | [Benchmark-Leitfaden](../feature-drafts/GUIDE_Benchmarks.md) |
| Ollama-Rollen, Kalibrierung und explorative Messung | [Ollama-Agenten](../../experiments/ollama-agents/README.md) |
| Historischer Nutzungstest eigener Developer-Aufgaben und Folgerungen | [Ollama-Nutzungsexperiment](../../experiments/ollama-user-benchmark/README.md) |
| Separate Testguided-Vergleichsstudie | [Studienprotokoll](../../experiments/testguided-study/PROTOKOLL.md) |

## Sammelbecken (`docs/misc/lake/`) & TGD-Lauf-Ordner (`docs/misc/runs/`)

Dokumente ohne feste Bereichszuordnung (CI-Analysen, Konzeptstudien, abgeschlossene Grundsatzberichte und das Archiv behobener Bugs) werden in [`docs/misc/lake/`](./lake/SOLVED_ISSUES.md) gesammelt, um die übrigen Ordner übersichtlich zu halten. Aktive, rahmenfreie TGD-Minimal-Tickets liegen während eines Durchlaufs im über `DOC_EXCLUDES` entkoppelten Lauf-Ordner [`docs/misc/runs/`](./runs/README.md) (siehe [`DEV-GUIDE_TGD-Workflow.md`](../dev/DEV-GUIDE_TGD-Workflow.md)).

| Dokument | Inhalt |
| :--- | :--- |
| [Archiv behobener Bugs (`SOLVED_ISSUES.md`)](./lake/SOLVED_ISSUES.md) | Separates Archiv für behobene Bugs aus [`KNOWN_ISSUES.md`](../../KNOWN_ISSUES.md). |
| [Analyse: CI-Matrix](./lake/ANALYSIS_CI_MATRIX.md) | Plattform-Matrix-Analyse (`linux`, `macos`, `windows`) und Härtungsschritte. |
| [Analyse: Coverage-Optionen](./lake/ANALYSIS_COVERAGE_OPTIONS.md) | Konzeptstudie zu Testabdeckung und statischen/dynamischen Analyse-Optionen. |
| [CI-Rohdaten (`CI-Data.md`)](./lake/CI-Data.md) | Protokollierte CI-Läufe und Plattform-Befunde. |
| [Analyse: Service-Core (`ANALYSIS_SERVICE-CORE.md`)](./lake/ANALYSIS_SERVICE-CORE.md) | Ausgangsanalyse zur Entstehung des gemeinsamen `qb_cubie.core.service_core`. |
| [Hypothesen: Service-Core (`HYPOTHESIS_SERVICE-CORE.md`)](./lake/HYPOTHESIS_SERVICE-CORE.md) | Architekturentwurf und Meta-QA-Hypothesen für `qb_cubie.core.service_core`. |
| [Analyse: TGD-Experimente (`ANALYSIS_TGD-EXPERIMENTS.md`)](./lake/ANALYSIS_TGD-EXPERIMENTS.md) | Post-Mortem-Analyse der TGD-Durchläufe als Grundlage der Knoten-Handbücher. |
| [Hypothesen: TGD-Knoten (`HYPOTHESIS_TGD-NODES.md`)](./lake/HYPOTHESIS_TGD-NODES.md) | Entwurf der sechs universellen TGD-Knoten-Handbücher und Prozess-Mutanten (`PM1`–`PM8`). |
| [Audit-Archiv: Service-Core Z2 (`GREEN_AUDIT_SERVICE-CORE-Z2.md`)](./lake/GREEN_AUDIT_SERVICE-CORE-Z2.md) | Historischer Erstbeleg eines abgeschlossenen autonomen `GREEN_AUDIT`-Laufs (`Status: RESOLVED`). |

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
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | Clean-Code Pragmatismus | ↤](./Clean-Code-Pragmatism.md)  
[↦ | Die Suchmaschine von Babel: eine Metapher | ↤](./Die-Suchmaschine-von-Babel.md)  
[↦ | Erweitertes Property-Based Testing: konzeptionelle Einordnung | ↤](./Erweitertes-PBT.md)  
[↦ | FP-OOP-Isomorphismus | ↤](./FP-OOP-Isomorphismus.md)  
[↦ | Lektionen aus der Testsuite-Reparatur (`RUN-001`) | ↤](./LESSONS_Test-Suite-Repair.md)  

</div>
<!-- /qb:frame -->
