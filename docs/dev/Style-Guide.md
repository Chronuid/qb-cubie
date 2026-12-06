<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Styleguide

![Cubie](../.assets/cubie-logo-written.png)

Dieser Styleguide beschreibt Konventionen für die Entwicklung und Strukturierung des Cubie-Codes.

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

Um einen einheitlichen, testbaren und pflegbaren Code im gesamten Projekt zu haben, gelten folgende Styleguide-Richtlinien: 

### Automatisierte Prüfung

`tests/test_styleguide.py` prüft sämtliche Python-Dateien unter `src/` aktiv auf maximal
500 physische Modulzeilen (`MODULE_LIMIT = 500`), maximal 20 Codezeilen pro Funktionskörper (`FUNCTION_LIMIT = 20`) und einzeilige
Docstring-Beschreibungen. Signaturen, der eigene Docstring, Leerzeilen und Kommentare
zählen nicht zum Funktionskörper; mehrzeilige Ausdrücke und verschachtelte Definitionen
zählen mit. Bei Docstrings wird der mit `ast.get_docstring` bereinigte Text geprüft;
Anführungszeichen auf eigenen Zeilen sind erlaubt. Fehlende Docstrings sind kein Verstoß.
Caches und mit `pyvenv.cfg` erkennbare virtuelle Umgebungen werden nicht untersucht.

`tests/test_lint.py` orchestriert per Eigen-Dogfooding über `qb_cubie.AstLinter` die Backends Ruff (`E4`, `E7`, `E9`, `F`), Pylint (`unreachable`) und Mypy (Typfehler sowie `--warn-unreachable --check-untyped-defs --warn-unused-ignores`) über `src/qb_cubie` und alle Top-Level-Tests `tests/test_*.py` (unabhängig von `MYPYPATH`) — ergänzt um die zweistufige `@pytest.mark.fast`-Policy via `SourceLinter`/`NoInlineSuppressionRule`. Die Werkzeuge laufen mit dem pytest-Interpreter und isolierter Konfiguration. Fehlende Werkzeuge und Prozessfehler lassen die Tests fehlschlagen. Die in der Entwicklungsgruppe bereits enthaltenen Abhängigkeiten genügen; Arena-Basen werden für diese Tests nicht benötigt.

```bash
uv sync --locked --group dev
```

```bash
.venv/bin/python -m pytest -q -o addopts= tests/test_styleguide.py tests/test_lint.py
```

Die `@pytest.mark.fast`-Prüfungen (`SourceLinter` sowie `tests/test_styleguide.py`) laufen bereits im Standard-`pytest`-Profil (`-m 'not slow'`), die Subprozess-Linter-Tests in `tests/test_lint.py` zusätzlich im `slow`-Profil der Repository-CI (bzw. lokal über `-o addopts=`). Bestehende Verstöße bleiben fehlgeschlagene Tests mit Fundstellen; es gibt keine Bestandsausnahmen. Gegenproben prüfen die Zeilenzählung sowie saubere und fehlerhafte Eingaben für jedes Lint-Werkzeug.

Englische Sprache, prägnante Namen, genau ein beschreibender Satz, narrative
Lesbarkeit und die Trennung von Worker-Logik und Zustandssteuerung benötigen
zusätzlich ein inhaltliches Review; die automatisierten Prüfungen decken diese
semantischen Anforderungen nicht ab.

### Englisch
Um die Kommentare, Docstrings und Bezeichnungen im Code direkt einheitlich für alle ohne Umwege lesbar zu machen, gilt es diese in der englischen Sprache zu verfassen.

### Kurze, prägnante und eindeutige Methoden- und Variablen-Namen
Bezeichner für Funktionen und Variablen sind auf das Wesentliche zu reduzieren. Sie bestehen idealerweise aus einem einzelnen, aussagekräftigen Wort. Der tiefere Bedeutungskontext ergibt sich implizit aus der umgebenden Klasse oder dem Modul. Zu lange, mit Underscores verkettete Beschreibungen (Bandwurmnamen) sind zu vermeiden. Zusätzlicher Kontext gehört in den Docstring oder in Inline-Kommentare.

### Docstring-Beschreibungen als Einzeiler
Docstrings bestehen aus exakt einem Satz und erklären ausschließlich das Was, niemals das Wie. Die korrekte Bedienung einer Funktion muss zwingend aus ihrem Interface und ihrer Signatur hervorgehen, anstatt im Docstring erklärt zu werden. Lässt sich eine Funktion nicht in einem einzigen, simplen Satz beschreiben, ist das ein starkes Indiz für eine zu hohe Komplexität. In diesem Fall ist die Funktion in eine Kompositionsfunktion und kleinere Hilfsfunktionen zu zerlegen.
 
### Richtwert 7–15 Zeilen pro Funktion (Hartes Gate: 20 Zeilen)
Als Richtwert für gut lesbare, fokussierte Funktionen gelten 7 bis 15 Codezeilen pro Funktionskörper (Signaturen, Docstrings, Leerzeilen und Kommentare zählen nicht mit). Das pragmatische harte Gate in `tests/test_styleguide.py` liegt bei `FUNCTION_LIMIT = 20` Codezeilen, um künstliches Micro-Splitting (z. B. bei mehrzeiligen `STATE-GUARD`-Fehlermeldungen oder Guard-Clauses) zu vermeiden, echte Monolith-Funktionen aber zuverlässig zu stoppen. Werden interne Logikzweige (Schleifen, komplexe Bedingungen) größer, sind sie als eigenständige Blöcke in separate Hilfsfunktionen auszulagern, während die Hauptfunktion als reine Kompositionsfunktion orchestriert.

### Maximal 300–500 Zeilen pro Modul (Hartes Gate: 500 Zeilen)
Die aktuelle Code-Basis ist modular aufgebaut und wächst organisch. Das einheitliche harte Limit für Dateigrößen unter `src/` liegt durchgehend bei `MODULE_LIMIT = 500` physischen Zeilen (konsistent zum Service-Architektur-Gate). Wird dieses Limit erreicht, diktiert die Logik des Codes die Aufspaltung in neue logische Sub-Module.

### Narrative Programming (Top-Down-Lesbarkeit)
Beim Lesen vom Code sollte man schnell das Wichtigste erfassen und sich leicht zurechtfinden können. Die Haupt-Funktionen einer Klasse (Services) stehen immer ganz oben in der Datei oder Klasse und agieren als Kompositionsfunktionen (das "Inhaltsverzeichnis", um den Code wie eine logische Geschichte von oben nach unten zu lesen) von Hilfs-Funktionen. 
Die detaillierten Hilfsfunktionen folgen erst darunter, sodass der Leser sich von der groben Abstraktionsebene stufenlos in die technischen Details hinabarbeiten kann.

---

## Statische und dynamische Konventionen
In Python gilt beim Thema Sichtbarkeit und Veränderbarkeit oft das Prinzip der „consenting adults“ (einverständlichen Erwachsenen). Das bedeutet: Python zwingt dich fast nie durch feste Compiler-Regeln (wie `private` oder `const` in Java oder C++), Dinge nicht zu tun. Stattdessen verlässt sich die Sprache massiv auf **Namenskonventionen** und (mittlerweile) **Type Hints**, um die Absicht des Codes zu kommunizieren.

Hier ist die Aufschlüsselung, wie deine Definitionen in der Python-Welt typischerweise umgesetzt werden:

### 1. "Statisch" (Fest, Konfiguration, Immutable)

Wenn ein Wert fest sein soll oder als globale/klassenweite Konfiguration dient, nutzt man folgende Konventionen:

* **Großschreibung (UPPER_CASE):** Laut dem Python-Standard PEP 8 werden Konstanten komplett groß und mit Unterstrichen geschrieben. Das signalisiert jedem Entwickler: *„Fass das nicht an, das ist eine feste Konfiguration.“*
* **Der `Final` Type Hint:** Seit Python 3.8 kannst du Konstanten explizit als unveränderlich markieren. Das hindert Python zwar zur Laufzeit nicht daran, den Wert zu ändern, aber dein Linter (wie mypy oder Pyright) wird meckern.
* **Klassenattribute:** Variablen, die direkt in der Klasse (außerhalb von `__init__`) definiert werden. Sie teilen sich ihren Wert über alle Instanzen hinweg.
* **Frozen Dataclasses:** Wenn du ein ganzes Konfigurationsobjekt hast, das nach der Erstellung "immutable" (unveränderlich) sein soll, nutzt man heute oft den `@dataclass(frozen=True)` Dekorator.

### 2. "Dynamisch" (Wandelbar, Zustand, Mutable)

Wenn es um den laufenden Zustand eines Objekts geht, der sich durch Methodenaufrufe ändert, gelten diese Regeln:

* **Instanzattribute (`self.variable`):** Zustand wird immer in der `__init__`-Methode an `self` gebunden. Diese Variablen gehören nur dieser einen speziellen Instanz.
* **Der "Protected" Unterstrich (`_variable`):** Wenn ein dynamischer Zustand nur für den internen Gebrauch der Klasse (und ihrer Subklassen) gedacht ist, stellst du einen einfachen Unterstrich voran. Das ist ein reines Gentlemen's Agreement: *„Du kannst diesen Wert von außen ändern, aber wenn dann etwas kaputtgeht, ist es dein Problem.“*

### **Zusammenfassend:**
Nutze `GROSSBUCHSTABEN` und `typing.Final` für Dinge, die du als "statisch" betrachtest. Nutze `self._variablenname` für internen wandelbaren Zustand und kontrolliere den Zugriff von außen.

---

### "State-Guard Pattern" (Statische Typensicherheit in Pipelines)

* **Der Kontext:** In Klassen mit strikter Pipeline-Abarbeitung werden Instanzvariablen in der `__init__` oft mit `None` vorbelegt (`Optional[...]`), da ihr echter Zustand erst in einer späteren Phase berechnet wird.
* **Das Problem:** Statische Typ-Prüfer (Linter) meckern in nachgelagerten Methoden, weil sie nicht garantieren können, dass vorherige Methoden bereits aufgerufen wurden.
* **Die Regel / Erkenntnis:** Anstatt Typisierungen aufzuweichen oder überall mit `assert` zu pfuschen, empfiehlt sich die Nutzung expliziter **State-Guards** am Methoden-Anfang (z.B. `if self._root is None: raise RuntimeError(...)`).
* **Der Mehrwert:** Es befriedigt nicht nur den Linter restlos, sondern dient gleichzeitig als harter Laufzeitschutz gegen unvollständige Pipelines (Connascence of Execution), in welcher man Erklärungen formulieren kann, welche definieren was an jenen Stellen für einen sauberen Lauf erwartet wird.

### Pure Worker & Stateful Orchestrators: 
Operative Kernfunktionen (Worker) konsumieren ihren Kontext ausschließlich über Parameter und kommunizieren Ergebnisse strikt über return. Die Mutation von Klassenattributen (Zustand) obliegt den steuernden Haupt- oder Kompositionsfunktionen, welche die Ergebnisse der Worker aggregieren. Dies ermöglicht Thread-Sicherheit und maximale Testbarkeit, während die Kohäsion der Hauptklasse und deren Funktionen gefördert wird.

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
