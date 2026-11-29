<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# `DocEnsurance`

![Cubie](../../.assets/cubie-logo-written.png)

Das `doc_ensurance`-Paket bildet die Verifikations-Engine für ausführbare Dokumentation innerhalb von `qb_cubie.core.services`. Es überträgt das formallogische Hoare-Tripel $\{P\}\ S\ \{Q\}$ aus der `EBT`-Architektur auf Markdown-Dokumente und sichert Code-Beispiele dreistufig ab: **strukturell** (Nachbarschafts-Muster rund um Code-Anker), **statisch-didaktisch** (Pluggable Check-Regeln & Linter-Adapter) und **funktional** (isolierte oder zustandsgeteilte Ausführung in einer `Arena`).

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](../../../README.md) • [QA-Handbuch](../../GUIDE_Quality-Assurance.md) • [DocEnsurance](../../services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->

---

---

## Paket-Topologie & Architektur-Überblick

Um das Modul-Limit des Cubie-Styleguides ($\le 500$ Zeilen pro Service-Datei, $\le 12$ Codezeilen pro Funktionskörper) und Meta-Gate 4 (`adapters.py`/`cli.py` als kanonische Shell-Module) strikt einzuhalten und gleichzeitig eine offene Erweiterbarkeit nach dem **Open-Closed-Prinzip** zu gewährleisten, ist `src/qb_cubie/core/services/doc_ensurance/` in spezialisierte Module unterteilt und delegiert domänenneutrale Infrastruktur an [`qb_cubie.core.service_core`](../../services/GUIDE_Service-Core.md):

| Modul | Architektonische Rolle | Kern-Komponenten |
| :--- | :--- | :--- |
| **`protocols.py`** | Unveränderliche Daten-Container (DTOs), Re-Exports promovierter Core-Primitiven (`VALID_SEVERITIES`, `validate_severity`, `ServiceReportProtocol` aus `qb_cubie.core.protocols`) und Protokoll-Verträge | `MdBlock`, `ExtractedExample`, `ExampleSession`, `DocDiagnostic`, `SessionTrace`, `DocReport` (mit `.service == "doc_ensurance"`), `DocBlockProtocol`, `DocRuleProtocol`, `DocPatternProtocol`, `DocScopeProtocol`, `ServiceReportProtocol` |
| **`_markdown_scanner.py`** | Zustandslose Tokenisierungs-Engine (Ebene 0, gestützt auf `service_core.markdown`: `FenceTracker`, `extract_fence_prefix`, `is_closing_fence`, `is_horizontal_rule`) | `_MarkdownScanner` (zeilenbasierter Zustandsautomat: Markdown-Text $\to$ `list[MdBlock]` inkl. `kind="hr"`) |
| **`adapters.py`** | Imperative I/O-Shell (ersetzt Legacy-`_source_loader.py`), die Pfad-Heuristik, CLI-Zielauflösung, Verzeichnis-Crawling und Excludes an `qb_cubie.core.service_core.workspace` delegiert | `resolve_cli_target_path`, `resolve_sources`, `looks_like_path`, `crawl_directory`, `is_excluded`, `load_path_sources` |
| **`cli.py` & `__main__.py`** | Lazy CLI-Adapter nach `service_core.cli_spec.ServiceCommandProtocol` (`qb-cubie docensurance check`) | `DocEnsuranceCommand`, `COMMAND`, Module-Entrypoint `python -m qb_cubie.core.services.doc_ensurance` |
| **`doc_patterns.py`** | Atomare Struktur-Matcher (Ebene 1, gestützt auf `service_core.markdown`: `parse_kv_attrs`, `extract_fence_prefix`, `is_closing_fence`), Basis-Regeln (Ebene 2), Anker-Scanner (Ebene 3) & Session-Scoping (Ebene 4) | `Explanation`, `CodeSnippet`, `CollapsibleResult`, `ExplanationRule`, `CodeRule`, `OutputRule`, `DocLinterRule`, `MissingOutputRule`, `OutputMatchRule`, `ExamplePattern`, `TaggedScope`, `CUBIE_DOC_STYLE`, `DEFAULT_DOC_RULES` |
| **`doc_rules.py`** | Didaktische Standard-Prüfregeln & Regelset-Wrapper (Ebene 2) | `NoOutput`, `HighComplexity`, `LargeOutput`, `RawTraceback`, `DocRuleSet`, `CUBIE_DOC_RULES` |
| **`doc_ensurance.py`** | Stateful Orchestrator (Ebene 5, gestützt auf `service_core.{guards, workspace, rules}`) & IPC-sicherer Arena-Worker | `DocEnsurance`, `_execute_session_payload`, `_execute_single_step`, `_classify_step_exception` |

---

## Konstruktor-API & Konfiguration (Quick-Lookup)

Die Klasse `DocEnsurance` fungiert als zentraler **Stateful Orchestrator**. Ihr Konstruktor validiert alle Konfigurationsparameter sofort über explizite `STATE-GUARD`s, bevor die Pipeline überhaupt gestartet wird:

* **`target`** (`str | Path | None`, Default: `None`): Bestimmt den Scan-Raum. `None` löst automatisch das Projekt-Root ab `pyproject.toml` (Fallback: `Path.cwd()`) auf. Akzeptiert außerdem Verzeichnis- oder Dateipfade sowie mehrzeilige (oder einzeilige) In-Memory-Markdown-Strings.
* **`pattern`** (`DocPatternProtocol | None`, Default: `CUBIE_DOC_STYLE`): Das strukturelle Sequenz-Muster, das Markdown-Blöcke in ausführbare `ExtractedExample`-Objekte und strukturelle `DocDiagnostic`s (`DOC-PRE`, `DOC-POST`) überführt.
* **`scope`** (`DocScopeProtocol | None`, Default: `TaggedScope()`): Die Gruppierungs-Strategie, die extrahierte Beispiele in isolierte oder geteilte `ExampleSession`-Einheiten bündelt.
* **`arena`** (`Arena | None`, Default: `TempFS(timeout=10.0)`): Die physische Ausführungsumgebung (`TempFS` oder `PyVenv`). Jede `ExampleSession` durchläuft einen eigenen `setup(pre_state)` $\to$ `execute(...)` $\to$ `teardown()`-Zyklus.
* **`reporter`** (`Reporter[DocReport] | None`, Default: `PytestReporter()`): Konsument des finalen `DocReport`. `None` aktiviert den geräuschlosen Headless-Modus für programmatische Analysen und Meta-Tests.
* **`pre_state`** (`WorldState | None`, Default: `WorldState()`): Ausgangszustand (insb. `WorldState(fs={...})`), der vor jeder Session frisch in den Arena-Workspace hydratisiert wird.
* **`excludes`** (`Sequence[str] | None`, Default: `None`): Zusätzliche Datei-, Ordner- oder Teilpfad-Ausschlüsse, die mit `DEFAULT_EXCLUDES` (`.venv`, `.git`, `__pycache__` etc.) vereinigt werden.
* **`rules`** (`DocEnsuranceRulesArg | None`, Default: `None`): Optionale Einzelinstanz (`DocRuleSet`, `DocRuleProtocol`, `WorkspaceCheckRuleProtocol`, `FileCheckProtocol`, Linter) oder Sequenz zusätzlicher bzw. überschreibender Prüfregeln und Linter-Backends.
* **`timeout`** (`float | None`, Keyword-only, Default: `10.0`): Maximale Laufzeit (TTL in Sekunden) pro Arena-Session auf POSIX-Systemen.

### Konfigurations-Invariante für Arena-Timeouts (`_configure_arena`)

Übergibt der Aufrufer keine eigene Arena (`arena=None`), instanziiert `DocEnsurance` automatisch `TempFS(timeout=self.timeout)`. Wird hingegen eine bereits instanziierte Arena übergeben, gilt eine strikte **Spezifitäts-Rangfolge**:
* Besitzt die übergebene Arena noch kein eigenes Limit (`getattr(arena, "timeout", None) is None`), injiziert `DocEnsurance` sein `self.timeout` auf die Arena-Instanz.
* Wurde die Arena bereits explizit mit einem Timeout konfiguriert (z. B. `TempFS(timeout=0.5)`), bleibt dieses spezifische Arena-Limit unangetastet und hat Vorrang vor dem Service-Default.

---

## 1. Kern-Datenstrukturen (DTOs) & Protokoll-Verträge (`protocols.py`)

Sämtliche Datenstrukturen in `protocols.py` sind als unveränderliche `@dataclass(frozen=True)`-Records entworfen. Dadurch können Zwischenstände gefahrlos zwischen Scanner, Regel-Engine, Arena-Boundary und Reporter weitergereicht werden, ohne dass nachgelagerte Stufen historische Diagnosen oder Extrakte mutieren.

### 1.1 Die Daten-Pipeline (Vom Roh-Block zum Report)

1. **`MdBlock(kind, content, line, meta="")`**
   Das atomare Ausgabe-Token des `_MarkdownScanner`.
   * `kind`: Einer der sechs kanonischen Block-Typen `"heading"`, `"paragraph"`, `"list"`, `"code"`, `"details"` oder `"hr"` (CommonMark-Trennlinien wie `---`, `***`, `___`).
   * `content`: Der normalisierte Text- oder Code-Inhalt des Blocks.
   * `line`: 1-basierte Startzeile des Blocks im ursprünglichen Markdown-Dokument.
   * `meta`: Kontextabhängige Metadaten – bei `"code"` der Info-String hinter dem öffnenden Fence (z. B. `"python session=alpha raises=ValueError"`), bei `"details"` der bereinigte Text des `<summary>`-Tags.

2. **`ExtractedExample(file_path, line, code, expected_output, explanation, session_id, expected_raises)`**
   Repräsentiert einen durch das `DocPatternProtocol` erkannten Anker-Block samt seinen aufgelösten Nachbarn ($P$ und $Q$) sowie den geparsten Fence-Tags:
   * `explanation`: Extrahierter Text des Pre-Blocks (oder `None`, falls kein Pre-Block vorhanden war).
   * `expected_output`: Extrahierter Soll-Output des Post-Blocks (oder `None`, falls der Post-Block fehlte).
   * `session_id`: Wert eines `session=<id>`-Tags oder `None` für isolierte Einzel-Snippets.
   * `expected_raises`: Wert eines `raises=<Exception>`-Tags oder `None` für reguläre Ausführung.

3. **`ExampleSession(session_id, steps)`**
   Bündelt ein Tupel zusammengehöriger `ExtractedExample`-Schritte (`steps: tuple[ExtractedExample, ...]`) unter einer eindeutigen `session_id` (z. B. `"docs/guide.md::session:alpha"` oder `"docs/guide.md::isolated:0"`). Eine `ExampleSession` entspricht exakt einem physischen Arena-Lauf.

4. **`DocDiagnostic(file_path, rule_id, line, message, session_id=None, severity="error")`**
   Das universelle Diagnose-DTO für Strukturbrüche, Regelverstöße, Linter-Befunde und Laufzeitfehler. Ein `__post_init__`-Hook erzwingt über `validate_severity(self.severity)`, dass ausschließlich `"error"` oder `"warning"` (`VALID_SEVERITIES`) instanziiert werden können.

5. **`SessionTrace(session_id, actual_outputs, passed)` & `DocReport(target, passed, sessions, diagnostics)`**
   `SessionTrace` protokolliert die real beobachteten Ausgaben (`actual_outputs: tuple[str, ...]`) pro Schritt sowie den Booleschen Gesamtstatus einer Session. `DocReport` exponiert zusätzlich die Property `service -> "doc_ensurance"`, bündelt alle `SessionTrace`s und Diagnosen (`diagnostics: tuple[DiagnosticProtocol, ...]`, sodass sowohl `DocDiagnostic` als auch domänenneutrale Core-`Diagnostic`-Records aus `FileCheckProtocol`-Regeln einheitlich getragen werden) und implementiert das in `qb_cubie.core.protocols` definierte `ServiceReportProtocol`, über das `PytestReporter`, `JsonReporter` und `cli_spec.render_command_result` beliebige Cubie-Services auswerten.

---

## 2. Ebene 0: Der Markdown-Zustandsautomat (`_MarkdownScanner`)

Anstatt schwere externe Markdown-AST-Bibliotheken einzubinden (die HTML-Blöcke, GitHub-Alerts oder verschachtelte Code-Fences oft unterschiedlich interpretieren), nutzt `DocEnsurance` in `_markdown_scanner.py` eine deterministische, zeilenbasierte State-Machine (`_MarkdownScanner`), die ihre Lexer-Primitiven (`FenceTracker`, `extract_fence_prefix`, `is_closing_fence`, `is_horizontal_rule`) aus der optionalen Subschicht `qb_cubie.core.service_core.markdown` bezieht.

### 2.1 Absatz-Klassifikation, Trennlinien & Nachbarschafts-Schutz (`_consume_text_line`)

Für die strukturelle Prüfung (`DOC-PRE`) ist entscheidend, dass nur echter erklärender Fließtext als `MdBlock(kind="paragraph")` emittiert wird, während Trennlinien, Aufzählungen, Tabellen oder Zitate niemals versehentlich als gültige `Explanation` durchgehen:

* **Horizontale Trennlinien (`is_horizontal_rule` $\to$ `_emit_horizontal_rule`):** CommonMark-Trennlinien (`---`, `***`, `___` mit optionalem Whitespace) werden explizit über `service_core.markdown.is_horizontal_rule` erkannt, flushen offene Absätze, setzen `in_list` zurück und erzeugen `MdBlock(kind="hr", ...)` — sie werden also niemals fälschlich als `Explanation`-Absatz klassifiziert.
* **Nicht-Absatz-Erkennung (`_NON_PARA_RE`):** Zeilen, die mit Aufzählungszeichen (`- `, `* `, `+ `), Nummerierungen (`1. `, `1) `), Blockquotes (`>`) oder Tabellen-Pipes (`|...|`) beginnen, werden als Nicht-Absatz markiert, flushen einen eventuell offenen Absatz-Puffer und werden als `MdBlock(kind="list", ...)` abgelegt.
* **Mehrzeilige Listen-Fortsetzungen (`self.in_list`):** Befindet sich der Scanner in einer Liste (`in_list = True`) und ist die Folgezeile eingerückt (`line != line.lstrip(" \t")`), gilt sie weiterhin als Teil des Listenpunkts und nicht als neuer Paragraph. Erst eine Leerzeile, eine Trennlinie, eine Überschrift (`#`), ein Code-Fence oder ein Spezialblock setzt `in_list` zurück.
* **GitHub-Alerts als valide Erklärungen (`_consume_alert`):** Während klassische Zitate (`> Text`) keine `Explanation` darstellen, werden GitHub-spezifische Hinweisblöcke (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`) über `_ALERT_RE` abgefangen. Ihr Textkörper wird von führenden `>`-Zeichen befreit und bewusst als `MdBlock(kind="paragraph")` emittiert, damit ein Warn- oder Hinweisblock unmittelbar vor einem Code-Beispiel als Erklärung dienen kann.
* **Transparenz von HTML-Kommentaren (`_consume_html_comment`):** Ein- und mehrzeilige Kommentare (`<!-- ... -->`) flushen zwar den aktuellen Absatz, emittieren selbst aber **keinen** `MdBlock`. Ein unsichtbarer Kommentar zwischen Erklärung und Code-Block unterbricht somit nicht die direkte Block-Nachbarschaft.

### 2.2 Code-Fence-Isolation & Selektives Dedenting (`_consume_code_fence`)

Beim Einlesen eines Code-Blocks (` ``` ` oder `~~~`) löst der Scanner zwei klassische Dokumentations-Fallstricke:

1. **Dynamische Fence-Länge (`service_core.markdown.extract_fence_prefix` & `is_closing_fence`):**
   Ein öffnender Fence wird erst durch eine Zeile geschlossen, die mindestens genauso viele identische Fence-Zeichen (` ``` ` vs. ```` ```` ```` bzw. `~~~`) enthält und danach keine weiteren Zeichen besitzt. Dadurch können Entwickler in Dokumentationen 4-Backtick-Blöcke (```` ````markdown ````) verwenden, um 3-Backtick-Python-Beispiele darzustellen, ohne dass diese inneren Blöcke jemals als ausführbare Anker geparst werden.
2. **Schutz von Multiline-Strings bei eingerückten Fences (`_strip_fence_indent`):**
   Ist ein Code-Block im Markdown eingerückt (z. B. um 4 Leerzeichen unter einem Listenpunkt), würde ein pauschales `textwrap.dedent()` auf dem gesamten Code scheitern, sobald das Python-Snippet einen un-eingerückten Multiline-String (`'''zeile1\nzeile2'''`) enthält. Deshalb zieht `_strip_fence_indent` bei eingerückten Fences (`indent > 0`) zeilenweise maximal `indent` führende Leerzeichen ab und nutzt `textwrap.dedent` nur dann, wenn der öffnende Fence selbst auf Spalte 0 stand (`indent == 0`).

### 2.3 Fence-sicheres `<details>`-Parsing (`_consume_details`)

Ein `<details>`-Ergebnisblock kann im erwarteten Konsolen-Output selbst HTML-Fragmente wie `<summary>Inner</summary>` oder `</details>` enthalten (etwa wenn ein Beispiel HTML-Text auf `stdout` ausgibt).

* **Fence-Tracking in `_find_details_end` und `_partition_details_lines`:**
  Beide Methoden instanziieren `service_core.markdown.FenceTracker` und verfolgen den Code-Fence-Zustand *innerhalb* des `<details>`-Blocks (`fences.feed(line)`). Solange ein innerer Code-Fence aktiv ist (`is_fenced = True`), werden `<summary>`- und `</details>`-Tags komplett ignoriert.
* **Schutz gegen ungeschlossene `<details>`-Blöcke:**
  Vergisst ein Autor das schließende `</details>`-Tag, sucht `_find_details_end` nur bis zum nächsten öffnenden `<details` (auf äußerer Ebene). Trifft es vorher auf kein `</details>`, gibt es `None` zurück, und `_consume_details` stuft die `<details>`-Zeile als normalen Absatz zurück. Dadurch schlägt zwar das fehlerhafte erste Beispiel sauber mit `DOC-POST` fehl, verschluckt aber niemals nachfolgende Code-Beispiele im selben Dokument.

Das folgende ausführbare Beispiel demonstriert, wie `_MarkdownScanner` einen Markdown-String mit HTML-Kommentar, 4-Backtick-Block und `<details>`-Container in flache `MdBlock`-Objekte zerlegt:

```python
from qb_cubie.core.services.doc_ensurance import _MarkdownScanner

fence = "```"
raw_md = (
    "Einleitender Absatz vor einem unsichtbaren HTML-Kommentar.\n\n"
    "<!-- interner Kommentar -->\n\n"
    f"{fence}python session=s1\n"
    "print('hello')\n"
    f"{fence}\n\n"
    f"<details>\n<summary>Ergebnis</summary>\n\n{fence}text\nhello\n{fence}\n</details>"
)

blocks = _MarkdownScanner(raw_md).parse()
print([(b.kind, b.line, b.meta) for b in blocks])
```

<details>
<summary>Ergebnis</summary>

```text
[('paragraph', 1, ''), ('code', 5, 'python session=s1'), ('details', 9, 'Ergebnis')]
```
</details>

---

## 3. Ebene 1, 3 & 4: Die „Lego-Blöcke“ (`doc_patterns.py`)

Die strukturelle Erkennung folgt dem Baukasten-Prinzip: Atomare Block-Matcher (`DocBlockProtocol`) werden in einem Sequenz-Muster (`DocPatternProtocol`) um einen Anker gruppiert und anschließend über eine Scope-Strategie (`DocScopeProtocol`) in Arena-Sessions überführt.

### 3.1 Atomare Block-Protokolle (`DocBlockProtocol` – Ebene 1)

Jeder Baustein implementiert das `DocBlockProtocol`:

```text
class DocBlockProtocol(Protocol):
    @property
    def role(self) -> str: ...
    @property
    def severity(self) -> str: ...
    @property
    def rules(self) -> Sequence[DocRuleProtocol]: ...
    def matches(self, block: MdBlock) -> bool: ...
    def extract(self, block: MdBlock) -> str: ...
```

Die drei mitgelieferten Standard-Bausteine in `doc_patterns.py` decken den `CUBIE_DOC_STYLE` ab:

1. **`Explanation(min_chars=20, role="explanation", severity="error", rules=())`**
   Prüft `block.kind == "paragraph" and len(block.content.strip()) >= self.min_chars` und gibt den bereinigten Absatztext zurück.
2. **`CodeSnippet(lang="python", role="target", severity="error", rules=())`**
   Zerlegt `block.meta` über `re.split(r"[\s,]+", block.meta.strip())` und prüft, ob das erste Token exakt `self.lang` entspricht (sodass fremde Blöcke wie `python3`, `py` oder `bash` ignoriert werden). Über `CodeSnippet.parse_tags(meta)` delegiert die Tag-Extraktion an `service_core.markdown.parse_kv_attrs(meta, mode="unquoted_whitelist", allowed_keys=("session", "raises"))`. Durch die Wortgrenze `\b` lösen Attribute wie `my_session=alpha` oder `no_raises=ValueError` keine Fehl-Extraktion aus.
3. **`CollapsibleResult(summary=None, role="result", severity="error", rules=())`**
   Prüft `block.kind == "details"` sowie optional `self.summary in block.meta`. Beim Extrahieren (`extract`) nutzt `_is_wrapped_fence` die gemeinsamen Funktionen `extract_fence_prefix` und `is_closing_fence` aus `service_core.markdown`, um genau dann die erste und letzte Zeile zu entfernen, wenn der gesamte Inhalt von einem einzigen passenden Code-Fence umschlossen ist (ohne dass derselbe Fence zwischendurch geschlossen und neu geöffnet wird). Dabei wird nur `strip("\r\n")` statt `.strip()` verwendet, damit signifikante führende Leerzeichen in mehrzeiligen Konsolenausgaben erhalten bleiben.

### 3.2 Der Anker-Scanner (`ExamplePattern` – Ebene 3)

`ExamplePattern(anchor, pre=(), post=(), name="example-pattern")` iteriert über den `MdBlock`-Strom. Immer wenn `self.anchor.matches(block)` an Index `idx` zutrifft, prüft `_inspect_anchor` die unmittelbare Nachbarschaft:

* **Rückwärts-Prüfung (`_check_pre`):**
  Iteriert mit `enumerate(reversed(self.pre), start=1)` rückwärts vom Anker (`target_idx = idx - offset`). Liegt `target_idx < 0` oder schlägt `rule.matches(blocks[target_idx])` fehl, wird eine Diagnose `DOC-PRE` mit der `severity` des jeweiligen Pre-Bausteins auf der Zeile des Anker-Blocks emittiert.
* **Der `_fallback_explanation`-Mechanismus:**
  Schlägt ein `Explanation`-Baustein lediglich wegen unterschrittener `min_chars` fehl (z. B. `"kurz."` bei `Explanation(min_chars=20, severity="warning")`), ist an `target_idx` dennoch ein realer `MdBlock(kind="paragraph")` vorhanden. `_fallback_explanation` extrahiert diesen Text trotzdem in `ExtractedExample.explanation`, damit nachgelagerte inhaltliche `ExplanationRule`s (wie Großschreibungs- oder TODO-Prüfungen) nicht blind übersprungen werden.
* **Vorwärts-Prüfung (`_check_post`):**
  Iteriert mit `enumerate(self.post, start=1)` vorwärts (`target_idx = idx + offset`). Fehlt ein geforderter Post-Block, entsteht eine Diagnose `DOC-POST` mit `rule.severity` und `expected_output` bleibt `None`.

### 3.3 Session-Topologie (`TaggedScope` – Ebene 4)

`TaggedScope.group(examples)` gruppiert die Liste aller `ExtractedExample`-Objekte unter Beibehaltung ihrer Deklarationsreihenfolge in ein geordnetes Dictionary:
* Besitzt ein Beispiel eine `session_id` (aus `session=<id>`), lautet der Bucket-Schlüssel `f"{ex.file_path}::session:{ex.session_id}"`.
* Besitzt es keine `session_id`, erhält es den eindeutigen Schlüssel `f"{ex.file_path}::isolated:{idx}"`.

Durch den Datei-Präfix `{ex.file_path}::` sind gleichnamige Sessions (z. B. `session=demo`) über verschiedene Markdown-Dateien hinweg physisch voneinander getrennt.

---

## 4. Ebene 2: Regel-System, Coercion & Linter-Merging (`doc_patterns.py` & `doc_rules.py`)

Inhaltliche und statische Prüfungen sind vollständig über das `@runtime_checkable` `DocRuleProtocol` entkoppelt:

```text
@runtime_checkable
class DocRuleProtocol(Protocol):
    @property
    def rule_id(self) -> str: ...
    @property
    def severity(self) -> str | None: ...
    def check(
        self, example: ExtractedExample, actual_output: str | None = None
    ) -> Sequence[DocDiagnostic]: ...
```

### 4.1 Die Regel-Bausteine (`DEFAULT_DOC_RULES` & `CUBIE_DOC_RULES`)

* **Generische Prädikat-Adapter (`doc_patterns.py`):**
  * `ExplanationRule(rule_id, message, check_fn: Callable[[str], bool], severity="error")`: Prüft `example.explanation` (sofern nicht `None`).
  * `CodeRule(rule_id, message, check_fn: Callable[[str], bool], severity="error")`: Prüft `example.code`.
  * `OutputRule(rule_id, message, check_fn: Callable[[str | None, str | None], bool], severity="error")`: Prüft `(example.expected_output, actual_output)`, sobald das Snippet tatsächlich in der Arena gelaufen ist (`actual_output is not None`).
* **Basis-Ausgaberegeln (`DEFAULT_DOC_RULES` in `doc_patterns.py`):**
  * `MissingOutputRule` (`DOC-OUT-MISSING`, Default: `"warning"`): Feuert, wenn `actual_output is not None`, `expected_output is not None`, aber `expected_output.strip() == ""`.
  * `OutputMatchRule` (`DOC-OUT`, Default: `"error"`): Feuert, wenn ein nicht-leerer `expected_output` vom beobachteten `actual_output` abweicht.
* **Didaktische Standardregeln (`CUBIE_DOC_RULES` in `doc_rules.py`):**
  * `NoOutput` (`DOC-NO-OUTPUT`, Default: `"warning"`): Ersetzt `DOC-OUT-MISSING` durch eine kontextsensitive Diagnose. Hat das Snippet `stdout` produziert, der Ergebnisblock ist aber leer, zeigt die Meldung den beobachteten Output an; blieb das Snippet stumm (`actual_output == ""`), empfiehlt die Meldung `print(result)` oder die Verkettung über `session=<id>`.
  * `HighComplexity` (`DOC-HIGH-COMPLEXITY`, Default: `max_lines=30`, `"error"`): Begrenzt die Zeilenzahl einzelner Snippets und verweist auf `session=<id>` sowie `pre_state=WorldState(fs=...)`.
  * `LargeOutput` (`DOC-LARGE-OUTPUT`, Default: `max_lines=25`, `"warning"`): Warnt vor unleserlichen Konsolen-Dumps.
  * `RawTraceback` (`DOC-RAW-TRACEBACK`, Default: `"warning"`): Erkennt `"Traceback (most recent call last):"` im Ergebnisblock und empfiehlt `raises=<Exception>`.

### 4.2 Regel-Normalisierung (`_coerce_rule`) und Registry-Logik (`RuleRegistry`)

`DocEnsurance` delegiert die Regel-Verwaltung an **`qb_cubie.core.service_core.rules.RuleRegistry`** (mit eigener `coerce`-Funktion und `CstLinter`-`merge`-Hook) und führt Regeln aus drei Quellen zusammen:
1. **`DEFAULT_DOC_RULES`** (`DOC-OUT-MISSING` + `DOC-OUT`). Übergibt der Nutzer explizit eine leere Sequenz `rules=()`, wird `DOC-OUT-MISSING` abgewählt und nur `OutputMatchRule` (`DOC-OUT`) als Minimal-Default behalten.
2. **Block-gebundene Regeln (`_extract_pattern_rules`):** Alle in `pattern.pre`, `pattern.anchor` und `pattern.post` hinterlegten `.rules`.
3. **Explizite Service-Regeln:** Über `DocEnsurance(rules=...)` oder `service.register_rule(*rules)` übergebene Einträge; `_normalize_custom_rules()` akzeptiert über `_is_single_rule_candidate()` auch einzelne `DocRuleSet`-, Regel- oder Linter-Instanzen direkt ohne 1-Tupel-Wrapper und weist skalare Fehltypen (`str`, `bytes`, `bool`, `int`) per `STATE-GUARD` ab.

Dabei gelten drei zentrale Invarianten:
* **0-Arg-Klassen-, `WorkspaceCheckRuleProtocol`- / `FileCheckProtocol`- & Linter-Coercion (`_coerce_rule`):** Wird eine Klasse übergeben (`isinstance(item, type)`), instanziiert `_coerce_rule` diese parameterlos (`item()`). Erfüllt das Objekt danach `DocRuleProtocol`, `WorkspaceCheckRuleProtocol` oder `FileCheckProtocol`, wird es direkt genutzt; besitzt es `.check` und `.name` (das `Linter`-Protokoll), wird es automatisch in `DocLinterRule(linter=instance)` gewrappt. Alles andere löst sofort einen `TypeError("STATE-GUARD: ...")` aus.
* **Deterministischer Override & `DOC-NO-OUTPUT`-Vorrang:** Regeln mit identischer `rule_id` überschreiben bestehende Einträge in der `RuleRegistry`. Sobald `DOC-NO-OUTPUT` (`NoOutput`) in der Registry aktiv ist, wird `DOC-OUT-MISSING` (`MissingOutputRule`) automatisch per `registry.remove("DOC-OUT-MISSING")` entfernt, damit leere Ergebnisblöcke niemals doppelt gemeldet werden.
* **Verlustfreies Linter-Merging (`_merge_rules` & `_merge_linter_rules`):** Da `DocLinterRule` seine `rule_id` als `f"DOC-LINT:{self.linter.name}"` bildet, greift bei `rule_id`-Kollisionen der an `RuleRegistry` übergebene `merge`-Hook:
  * Handelt es sich bei beiden um `CstLinter` mit identischer `severity`, werden ihre `.rules` und `_excludes` über `_merge_linter_rules` zu einem einzigen kombinierten `CstLinter` verschmolzen.
  * Können zwei Linter mit derselben `rule_id` nicht verschmolzen werden (z. B. unterschiedliche `severity`), allokiert `RuleRegistry._unique_slot` einen eindeutigen Slot-Schlüssel `f"{rule_id}#{idx}"`, sodass beide Linter aktiv bleiben.

Das folgende Beispiel zeigt, wie `DocEnsurance` zwei separate `CstLinter`-Instanzen sowie `NoOutput` in der internen Regel-Registry zusammenführt und `DOC-OUT-MISSING` automatisch ablöst:

```python
import libcst as cst
from qb_cubie import CstLinter, CstRule
from qb_cubie.core.services import DocEnsurance, NoOutput


class RuleA(CstRule):
    pass


class RuleB(CstRule):
    pass


service = DocEnsurance(
    rules=[CstLinter(rules=[RuleA()]), CstLinter(rules=[RuleB()]), NoOutput],
    reporter=None,
)
cst_rule = next(r for r in service.rules if r.rule_id == "DOC-LINT:CST-Linter")
print(f"Rules: {[r.rule_id for r in service.rules]} | Merged CST rules: {len(cst_rule.linter.rules)}")
```

<details>
<summary>Ergebnis</summary>

```text
Rules: ['DOC-OUT', 'DOC-LINT:CST-Linter', 'DOC-NO-OUTPUT'] | Merged CST rules: 2
```
</details>

---

## 5. Ebene 5: Der Orchestrator & die Ausführungs-Pipeline (`doc_ensurance.py`)

Der Aufruf `service.run()` durchläuft analog zu `EBT` drei strikt getrennte Makro-Phasen: `_arrange()`, `_validate()` und `_report()`.

### 5.1 Phase 1: `_arrange()` – Ziel-Auflösung, Ausschlüsse & asymmetrische Vorfilterung

1. **Pfad-Heuristik & CLI-Zielauflösung (`adapters.py`: `resolve_sources`, `looks_like_path`, `resolve_cli_target_path`):**
   Wird `target` programmatisch als `str` übergeben, entscheidet `looks_like_path(target)` (aus `service_core.workspace`), ob es sich um einen Dateisystempfad oder einen In-Memory-Markdown-String handelt:
   * Enthält der String Zeilenumbrüche (`\n`), beginnt er mit typischen Markdown-Präfixen (`#`, `` ` ``, `~`, `<`, `>`, `-`, `*`, `+`, `!`, `[`, `|`) oder enthält er Markdown-Links (`](`, `://`), wird er sofort als `("IN_MEMORY", target)` behandelt.
   * Existiert der Pfad im Dateisystem oder endet er auf `.md` / `.markdown`, gilt er als Dateipfad (sodass ein Tippfehler wie `"docs/missing_guide.md"` garantiert einen `FileNotFoundError`-`STATE-GUARD` wirft).
   * Einzeilige Strings ohne Leerzeichen gelten als Pfad, sobald sie Pfad- oder Dateizeichen (`/`, `\`, `.`, `_`, `-`) enthalten (z. B. `"docs_typo"` $\to$ `FileNotFoundError`, aber `"Hello"` $\to$ `IN_MEMORY`). Enthält der String Leerzeichen, gilt er nur dann als Pfad, wenn das erste Wort einen Pfadtrenner (`/` oder `\`) besitzt und der String nicht mit Satzzeichen (`.`, `!`, `?`) endet (sodass Fließtext wie `"Read/write operations in Python."` als `IN_MEMORY` erkannt wird).
   * Im CLI-Einstiegspunkt (`cli.py`: `qb-cubie docensurance check [target] [--exclude ...] [--format text|json]`) erzwingt `adapters.resolve_cli_target_path(target)` stets einen existierenden Dateisystempfad (kein In-Memory-Fallback), sodass fehlerhafte Pfade sauber auf Exit-Code `2` (`EXIT_ERROR`) abgebildet werden.

2. **Elternpfad- und Basename-sichere Excludes (`adapters.py`: `crawl_directory` & `is_excluded`):**
   Beim rekursiven Scannen eines Verzeichnisses (`resolved.rglob("*.md")`) wird jeder Pfad zunächst via `path.relative_to(resolved)` relativ zum Scan-Root normalisiert:
   * Dadurch können Ordnernamen *oberhalb* des Scan-Roots (etwa wenn das Projekt selbst in einem Ordner `/tmp/experiments/subproject` liegt und `excludes=("experiments",)` aktiv ist) niemals zu Fehl-Ausschlüssen führen.
   * In `is_excluded` wird ein führendes `{root_name}/` über `stripped.removeprefix(f"{root_name}/")` abgetrennt, damit `DocEnsurance(target="docs", excludes=("docs/drafts",))` und `excludes=("drafts",)` identisch funktionieren.
   * Enthält das Exclude-Muster einen Schrägstrich (`/`), prüft `is_excluded` exakt auf `rel_posix == norm` oder `rel_posix.startswith(f"{norm}/")`; nur reine Segmentnamen ohne `/` werden gegen `rel_path.parts` geprüft. So schließt `excludes=("docs/guide.md",)` zwar `docs/guide.md` aus, lässt aber `docs/tutorials/guide.md` unangetastet.

3. **Domänenneutrale Datei-Regeln (`_run_file_rules` via `service_core.rules.execute_file_checks`):**
   Zu Beginn von `_scan_all_sources()` sammelt `_run_file_rules()` alle registrierten `WorkspaceCheckRuleProtocol`- und Legacy-`FileCheckProtocol`-Regeln und delegiert sie an `qb_cubie.core.service_core.rules.execute_file_checks` (sofern keine reine `IN_MEMORY`-Quelle vorliegt). Pro eindeutigem `rule.context_key` wird der Workspace-Kontext genau einmal erstellt, und `WorkspaceCheckRuleProtocol`-Regeln profitieren automatisch vom per-Datei-`FileContextCache` sowie von `depends_on` — vollständig entkoppelt von Geschwister-Services.

4. **Asymmetrische Vorfilterung bei Strukturfehlern (`_partition_executable` vs. `_has_structural_errors`):**
   Nachdem `self.pattern.scan(...)` alle Beispiele und Strukturdiagnosen (`DOC-PRE`, `DOC-POST`) einer Datei geliefert hat, unterscheidet `_partition_executable` zwischen isolierten Snippets und getaggten Session-Schritten:
   * **Ungetaggte Snippets (`session_id is None`)** mit einem strukturellen `"error"` (`DOC-PRE` oder `DOC-POST`) werden **nicht** in die Arena geschickt (spart Prozess-Overhead), durchlaufen aber sofort alle statischen Regeln via `self._run_step_rules(ex, None, None)`. Haben die Strukturdiagnosen hingegen nur `severity="warning"`, wird das Snippet regulär ausgeführt.
   * **Getaggte Session-Schritte (`session_id is not None`)** werden **trotz** eines `DOC-PRE`- oder `DOC-POST`-Fehlers in die `executable`-Liste übernommen und in der Arena ausgeführt. *Architektonischer Grund:* Würde Schritt 1 einer `session=alpha` wegen einer zu kurzen Erklärung vor der Arena-Ausführung verworfen, fehlten allen nachfolgenden Schritten derselben Session die dort definierten Variablen und Dateien, was eine Kaskade künstlicher `NameError`-Diagnosen (`DOC-EXEC`) auslösen würde. Damit die Session trotz Ausführung nicht als bestanden gilt, prüft `_evaluate_outcomes` am Ende über `_has_structural_errors(session)`, ob für einen der Schritte bereits ein struktureller `"error"` vorlag, und setzt `SessionTrace.passed = False`.

### 5.2 Phase 2: `_validate()` – IPC-Worker & Cross-Step Session-Linting

#### Der IPC-sichere Arena-Worker (`_execute_session_payload`)

Damit jede `ExampleSession` sowohl im Host-basierten `TempFS` als auch über Subprozess-Codecs (`MSGspecCodec`, `PickleCodec`, `CloudpickleCodec`) in `PyVenv` ohne Serialisierungsprobleme läuft, ist der Arena-Worker als reine Top-Level-Funktion implementiert, die ausschließlich primitive Dictionaries (`list[dict[str, Any]]`) konsumiert und zurückgibt:

* **Geteilter Session-Namensraum:** `_execute_session_payload` legt einmalig `shared_globals = {"__name__": "__main__"}` an und reicht dieses Dictionary schrittweise durch `_execute_single_step` weiter. Alle Schritte derselben Session teilen sich somit Variablen, Funktionen, Klassen, Imports und das Arbeitsverzeichnis (`CWD`) der Arena.
* **Zeileninvariante Kompilierung & `stdout`-Isolation:** Jeder Schritt wird via `compile(step["code"], "<doc>", "exec")` kompiliert und unter `contextlib.redirect_stdout(buffer)` ausgeführt. Der feste Dateiname `"<doc>"` garantiert, dass `SyntaxError`-Meldungen (`SyntaxError: invalid syntax (<doc>, line 1)`) unabhängig von der Markdown-Zeilenposition reproduzierbar bleiben. Ausgaben auf `sys.stderr` werden nicht in den Ergebnis-Buffer umgeleitet.
* **`BaseException`-Abfang & MRO-Abgleich (`_classify_step_exception`):**
  Der Worker fängt `BaseException` ab (sodass selbst `sys.exit()` / `SystemExit` oder `KeyboardInterrupt` den Test-Runner nicht abbrechen). Für den abgefangenen Fehler wird die Menge aller einfachen und vollqualifizierten Klassennamen entlang der Method Resolution Order (`type(error).__mro__`) gebildet:
  * Stimmt `expected_raises` mit einem Namen in `mro_names` überein (z. B. `raises=LookupError` bei geworfenem `KeyError` oder `raises=builtins.ValueError`), liefert der Schritt `{"status": "OK", "output": f"{type(error).__name__}: {error}".strip()}`. Etwaiger `stdout`, der vor der Exception im selben Schritt ausgegeben wurde, wird verworfen, und die Session läuft im nächsten Schritt normal weiter.
  * Wurde eine andere Exception geworfen oder blieb eine deklarierte `expected_raises`-Exception aus (`_finalize_normal_step`), liefert der Worker den Status `"DOC-RAISE"`.
  * Trat ohne `expected_raises` eine Exception auf, liefert der Worker `"DOC-EXEC"` mit leerem `output`.

#### Cross-Step Session-Linting (`_run_session_linters` & `_lint_joined_steps`)

Wird ein statischer Linter (wie `MyPy` oder `CstLinter`) über `DocLinterRule` eingebunden, entsteht bei mehrstufigen Sessions (`len(session.steps) > 1`) eine besondere Herausforderung: Schritt 1 definiert `x: int = 41`, und Schritt 2 führt `print(x + 1)` aus. Würde `MyPy` jeden Schritt isoliert prüfen, würde Schritt 2 mit `Name "x" is not defined` fehlschlagen.

`DocEnsurance` löst dieses Problem in `_evaluate_outcomes` zweistufig:
1. Besitzt eine Session mehr als einen Schritt (`include_linters = len(session.steps) <= 1`), werden während der Einzel-Schritt-Prüfung (`_check_step_outcome`) nur die regulären `DocRuleProtocol`-Regeln ausgeführt, während alle `DocLinterRule`-Instanzen zunächst zurückgestellt werden.
2. Anschließend ruft `_evaluate_outcomes` einmalig `_run_session_linters(session)` auf:
   * Schritte mit `expected_raises == "SyntaxError"` werden abgetrennt und einzeln gelintet, damit absichtlich fehlerhafte Syntax-Beispiele nicht den gemeinsamen Syntaxbaum der gesamten Session unparsbar machen.
   * Alle übrigen validen Schritte der Session werden in `_lint_joined_steps` mit `"\n"` zu einem einzigen zusammenhängenden Quellcode-Dokument verbunden und gemeinsam an `r.linter.check(joined)` übergeben.
   * Über `_step_line_ranges` (1-basierte inklusive Zeilen-Intervalle `(start, end, step)`) ermittelt `_map_session_diag` für jeden Linter-Befund den zugehörigen `ExtractedExample`-Schritt, rechnet die Zeilennummer relativ zum Schritt-Anfang um (`diag.line - start + 1`) und addiert sie über `rule._map_diagnostic` exakt auf die Markdown-Startzeile dieses Schritts auf.

### 5.3 Phase 3: `_report()` – Konsolidierung & Reporter-Vertrag

`_report()` bündelt alle `SessionTrace`s und `DocDiagnostic`s in einem unveränderlichen `DocReport`. Dabei gilt:
* `report.passed` ist genau dann `True`, wenn keine einzige Diagnose `severity == "error"` besitzt (`not self._has_errors(self._diagnostics)`).
* Ist ein Reporter konfiguriert (Standard: `PytestReporter()`), wird `self.reporter.report(report)` aufgerufen. `PytestReporter` gibt zunächst für jede Diagnose mit `severity == "warning"` eine standardisierte `UserWarning` aus, formatiert Fehlerzeilen über `service_core.reporting.format_diagnostic_line` (inkl. `session_id`/Kontext) und löst nur bei `report.passed is False` einen `AssertionError` aus. Alternativ persistiert `JsonReporter(path)` den `DocReport` atomar im `schema_version: 1`-Format.

---

## 6. Entwickler-Rezepte: Eigene Erweiterungen bauen (DI-Guide)

Dank der strikten Protokoll-Trennung lassen sich neue Struktur-Bausteine, Prüfregeln, Sequenz-Muster und Scoping-Strategien ohne Änderung am `DocEnsurance`-Kern implementieren und per Dependency Injection übergeben.

### 6.1 Eigenen Struktur-Baustein (`DocBlockProtocol`) implementieren

Um einen neuen Markdown-Blocktyp strukturell zu verlangen (z. B. eine Pflicht-Überschrift `### Beispiel:` unmittelbar vor der Erklärung), genügt eine Klasse mit den Attributen `role`, `severity`, `rules` sowie den Methoden `matches(block)` und `extract(block)`:

```python
from dataclasses import dataclass
from qb_cubie.core.services import (
    CodeSnippet, CollapsibleResult, DocRuleProtocol, ExamplePattern, Explanation, MdBlock,
)


@dataclass(frozen=True)
class ExampleHeading:
    prefix: str = "### Beispiel:"
    role: str = "example-heading"
    severity: str = "error"
    rules: tuple[DocRuleProtocol, ...] = ()

    def matches(self, block: MdBlock) -> bool:
        return block.kind == "heading" and block.content.startswith(self.prefix)

    def extract(self, block: MdBlock) -> str:
        return block.content.removeprefix(self.prefix).strip()


pattern = ExamplePattern(
    name="headed-cubie-style",
    pre=(ExampleHeading(), Explanation(min_chars=15)),
    anchor=CodeSnippet(lang="python"),
    post=(CollapsibleResult(),),
)
print(f"Pattern: {pattern.name} | Pre-Roles: {[b.role for b in pattern.pre]}")
```

<details>
<summary>Ergebnis</summary>

```text
Pattern: headed-cubie-style | Pre-Roles: ['example-heading', 'explanation']
```
</details>

### 6.2 Eigene Prüfregel (`DocRuleProtocol`) mit State-Guard implementieren

Reichen die generischen Prädikat-Wrapper (`ExplanationRule`, `CodeRule`, `OutputRule`) nicht aus – etwa weil eine Regel gleichzeitig den Quellcode, die Erklärung und den Laufzeit-Output korrelieren soll –, implementiert man das `DocRuleProtocol` direkt als `@dataclass(frozen=True)` und sichert die Severity im `__post_init__` über `validate_severity` ab:

```python
from dataclasses import dataclass
from qb_cubie.core.services import DocDiagnostic, DocEnsurance, ExtractedExample, validate_severity


@dataclass(frozen=True)
class RequirePrintMatchRule:
    rule_id: str = "DOC-CUSTOM-PRINT"
    severity: str = "warning"

    def __post_init__(self) -> None:
        validate_severity(self.severity)

    def check(
        self, example: ExtractedExample, actual_output: str | None = None
    ) -> list[DocDiagnostic]:
        if actual_output and "print(" not in example.code:
            msg = "Output without explicit print() call."
            return [DocDiagnostic(example.file_path, self.rule_id, example.line, msg, example.session_id, self.severity)]
        return []


service = DocEnsurance(rules=[RequirePrintMatchRule], reporter=None)
print([r.rule_id for r in service.rules])
```

<details>
<summary>Ergebnis</summary>

```text
['DOC-OUT-MISSING', 'DOC-OUT', 'DOC-CUSTOM-PRINT']
```
</details>

### 6.3 Eigene Session-Topologie (`DocScopeProtocol`) injizieren

Möchte ein Projekt beispielsweise, dass *alle* Code-Blöcke einer Markdown-Datei automatisch (auch ohne explizites `session=<id>`-Tag) von oben nach unten in einer einzigen gemeinsamen Datei-Session ablaufen, lässt sich ein eigener `FileGlobalScope` in fünf Zeilen definieren und über `scope=...` injizieren:

```python
from collections.abc import Sequence
from qb_cubie.core.services import DocEnsurance, ExampleSession, ExtractedExample


class FileGlobalScope:
    """Groups all extracted examples of a file into a single shared session."""

    def group(self, examples: Sequence[ExtractedExample]) -> list[ExampleSession]:
        buckets: dict[str, list[ExtractedExample]] = {}
        for ex in examples:
            buckets.setdefault(f"{ex.file_path}::file_global", []).append(ex)
        return [ExampleSession(session_id=k, steps=tuple(v)) for k, v in buckets.items()]


fence = "```"
doc = (
    "Erster Block definiert x ohne explizites Session-Tag.\n\n"
    f"{fence}python\nx = 21\nprint(x)\n{fence}\n\n"
    f"<details><summary>Ergebnis</summary>\n\n{fence}text\n21\n{fence}\n</details>\n\n"
    "Zweiter Block greift dank FileGlobalScope direkt auf x zu.\n\n"
    f"{fence}python\nprint(x * 2)\n{fence}\n\n"
    f"<details><summary>Ergebnis</summary>\n\n{fence}text\n42\n{fence}\n</details>"
)
report = DocEnsurance(target=doc, scope=FileGlobalScope(), reporter=None).run()
print(f"passed={report.passed} | sessions={len(report.sessions)} | outputs={report.sessions[0].actual_outputs}")
```

<details>
<summary>Ergebnis</summary>

```text
passed=True | sessions=1 | outputs=('21', '42')
```
</details>

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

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
[↦ | Entwicklerdokumentation | ↤](../README.md)  
[↦ | Core-Internals | ↤](../core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../feature-drafts/virtualization/README.md)  

[↦ | `DocEnsurance` | ↤](./DEV-GUIDE_DocEnsurance.md)  
[↦ | `DocFrame` (Prototyp) | ↤](./DEV-GUIDE_DocFrame.md)  

</div>
<!-- /qb:frame -->
