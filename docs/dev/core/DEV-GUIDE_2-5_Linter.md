<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# `Linter`

![Cubie](../../.assets/cubie-logo-written.png)

Diese Entwicklerreferenz beschreibt Aufbau und Schnittstellen der Linter-Integration.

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

Das Linter-Modul orchestriert die statische Code-Analyse innerhalb des Cubie-Ökosystems. Es abstrahiert die Komplexität externer CLI-Tools (AST) und nativer Python-Syntaxbäume (CST) hinter einer einheitlichen, protokollbasierten Schnittstelle, um Diagnosen verschiedener Werkzeuge einheitlich auszuwerten. Die Analyse bietet keine OS-Sicherheitsgrenze und keinen allgemeinen Korrektheitsnachweis. Bekannte Einschränkungen beschreibt die [Vertragssemantik](../../core/GUIDE_Contract-Semantics.md).

---

## 1. Kern-Datenstrukturen und Verträge

Um die unterschiedlichen Ausgaben und Architekturen diverser Analyse-Tools (von JSON-CLI-Outputs bis hin zu in-memory Syntaxbaum-Besuchen) zu vereinheitlichen, nutzt das Modul standardisierte Verträge und Datentransferobjekte (DTOs).

### 1.1 `LinterDiagnostic` (Das DTO)
Diese `dataclass` ist das universelle Trägerobjekt für alle Linter-Meldungen im System. Unabhängig davon, ob ein Fehler durch einen Regex-Match in Pylint oder durch einen falschen Knoten im CST-Baum ausgelöst wurde – das Resultat wird immer in diese Struktur übersetzt.
* **Geografische Ortung:** `file_path`, `line`, `column` ermöglichen die exakte Lokalisierung im Dateisystem der Arena.
* **Fehler-Metadaten:** `linter_name`, `rule_id`, `message` und `severity` standardisieren die Ausgabe.
* **Topologische Kartographie (AST/CST):** Die Felder `node_type` (z. B. `FunctionDef`) und `node_name` (z. B. `Calculate_Things`) erlauben eine semantische Einordnung des Fehlers, was besonders für automatisierte Refactorings und Agenten wertvoll ist.

### 1.2 `Linter` (Das Protocol)
Das `typing.Protocol` definiert den strikten Ausführungsvertrag (Dependency Inversion) für alle Linter-Backends. Es ersetzt statische Profile durch dynamische, zustandsbehaftete Worker-Klassen. 
* **`name` (Property):** Der Anzeigename des Linters.
* **`register_excludes(excludes: List[str])`:** Eine dynamische Registry-Methode, die es dem Orchestrator erlaubt, dem Linter nachträglich ignorierte Verzeichnisse (z. B. `.venv`) aufzuzwingen, bevor die Analyse startet.
* **`check(target: Union[str, Path]) -> List[LinterDiagnostic]`:** Die ausführende Kernfunktion, die Code-Strings oder Dateipfade analysiert und die normierten Diagnosen zurückgibt.

---

## 2. Die AST-Ebene (Prozessbasierte Analyse)

Die AST-Ebene befasst sich mit klassischen Linter-Tools, die als eigenständige Subprozesse (`subprocess`) auf dem Betriebssystem ausgeführt werden.

### 2.1 `AstLinter` (Der Orchestrator)
Die `AstLinter`-Klasse agiert nicht als eigentlicher Linter, sondern als "Stateful Orchestrator". Sie nimmt über ihren Konstruktor `AstLinter(*linters, excludes=None, keep_default_excludes=True)` beliebig viele `Linter`-konforme Backends (als Klassen, Listen oder Instanzen) entgegen und steuert deren Lebenszyklus.
* **Auto-Discovery:** Wird der `check()`-Methode kein spezifisches Target übergeben, fällt der `AstLinter` automatisch auf das aktuelle Arbeitsverzeichnis (`Path.cwd()`) zurück.
* **Deterministischer Default-Exclude-Schutz (`keep_default_excludes`):** Die frühere Heuristik `AstLinter._has_native_config` wurde vollständig entfernt. Stattdessen prüft `_propagate_excludes()` ausschließlich `self._keep_default_excludes`: Ist `keep_default_excludes=True` (Standard), injiziert der Orchestrator `DEFAULT_EXCLUDES` (`[".venv", "__pycache__", ".git"]`) unabhängig von einer vorhandenen `pyproject.toml` in alle registrierten Backends. Über `keep_default_excludes=False` lässt sich diese Injektion explizit abschalten; zusätzlich übergebene `excludes` (Konstruktor oder `register_excludes(...)`) wirken additiv.
* **`STATE-GUARD`s:** `keep_default_excludes` wird über `_validate_bool()` strikt auf `type(value) is bool` geprüft; `excludes` wird über `service_core.guards.validate_str_sequence()` validiert (bare `str`, `bytes` oder Nicht-String-Elemente lösen `TypeError("STATE-GUARD: ...")` aus). Ausschlussmuster bleiben reine Umfangsfilter und keine OS-Sicherheitsgrenze.
* **Aggregation:** Iteriert über alle Backends, sammelt deren Ergebnisse und führt sie zu einer einzigen, flachen Liste von `LinterDiagnostic`-Objekten zusammen.

### 2.2 `Pylint` (Das Backend)
Implementiert das `Linter`-Protokoll und startet das Pylint-CLI-Tool als Subprozess mit den Rechten des Aufrufers (`QB_CUBIE_PYLINT_PATH`, enthalten im Extra `qb-cubie[linters]`).
* **Regex-gestützte Excludes:** Registrierte Ausschlüsse werden in `--ignore-paths` übersetzt. Sie filtern den Analyseumfang, entziehen dem Linter-Prozess aber keine OS-Rechte.
* **Rule-Management:** Über den `disable`-Parameter im Konstruktor können spezifische Regeln (wie `C0114`) gezielt abgeschaltet werden.
* **Silent Failure Prevention:** Ein State-Guard überwacht den Subprozess. Stürzt Pylint ohne standardisierte Ausgabe ab, wirft der Worker eine sprechende `RuntimeError`-Exception, anstatt den Fehler zu schlucken.

### 2.3 `MyPy` (Das Typprüfungs-Backend)
Implementiert das `Linter`-Protokoll in `src/qb_cubie/core/linters/mypy.py` (`QB_CUBIE_MYPY_PATH`, enthalten im Extra `qb-cubie[linters]`) mit dem Konstruktor `MyPy(executable=None, excludes=None, *, strict=False, warn_unreachable=False, check_untyped_defs=False, config_file=None, extra_args=None)`.
* **`STATE-GUARD`-Validierung:** `executable` (`_validate_executable`), `excludes` (`validate_str_sequence`), die Bool-Flags `strict`, `warn_unreachable` und `check_untyped_defs` (`_validate_bool`, strikt `bool`), `config_file` (`_validate_config_file`: `Path`, nichtleerer `str` oder `None`) sowie `extra_args` (`_validate_non_empty_str_sequence`: Sequenz nichtleerer Strings oder `None`) werden bereits im Konstruktor validiert.
* **Kanonische CLI-Flag-Komposition (`_build_command` & `_option_flags`):** Der Aufruf wird deterministisch zusammengesetzt:
  1. `[*executable, "--show-error-codes", "--no-error-summary"]`
  2. Konfigurierte Flags in fester Reihenfolge: `--strict`, `--warn-unreachable`, `--check-untyped-defs`, `--config-file <pfad>`
  3. Bei `Path`-Zielen sortierte Ausschlüsse als `--exclude (?i)<muster>`
  4. `extra_args` am Ende (vor dem Target `-c <code_str>` bzw. `<pfad>`), damit Nutzer-Overrides Vorrang erhalten.
* **Status- und Parser-Vertrag:** Akzeptiert ausschließlich Exitcode `0` oder `1`, erzwingt für jede nichtleere Ausgabezeile einen Match gegen `_MYPY_REGEX` und verlangt bei Exitcode `1` mindestens eine Diagnose mit `severity == "error"`.

### 2.4 `Ruff` (Der optionale JSON-Adapter)
Implementiert das `Linter`-Protokoll in `src/qb_cubie/core/linters/ruff.py` als optionales, schnelles CLI-Backend für Stil-, Import- und Hygiene-Regeln mit dem Konstruktor `Ruff(executable=None, excludes=None, *, select=None, ignore=None, isolated=False, extra_args=None)`.
* **Paketierungs-Isolation & Re-Exporte:** `_resolve_executable()` ruft `_ensure_installed("ruff", "QB_CUBIE_RUFF_PATH", in_linters_extra=False)` auf. `Ruff` ist bewusst **nicht** im Extra `qb-cubie[linters]` verankert (keine neue Pflicht-Abhängigkeit); der Installationshinweis nennt stattdessen `uv add ruff` / `uv pip install ruff` sowie `QB_CUBIE_RUFF_PATH`. Die Klasse wird konsistent über `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie` (`__all__`) re-exportiert.
* **`STATE-GUARD`-Validierung:** `executable` (`_validate_executable`), `excludes` (`validate_str_sequence`), `isolated` (`_validate_bool`, strikt `bool`) sowie `select`, `ignore` und `extra_args` (`_validate_non_empty_str_sequence`) werden im Konstruktor bzw. in `register_excludes()` geprüft.
* **Kanonische CLI-Flag-Komposition (`_build_command` & `_option_flags`):**
  1. `[*executable, "check", "--output-format=json", "--no-cache"]`
  2. Konfigurierte Flags in fester Reihenfolge: `--isolated`, `--select=<liste>`, `--ignore=<liste>`
  3. Bei `Path`-Zielen sortierte Ausschlüsse als `--extend-exclude <muster>`
  4. `extra_args` gefolgt von `"-"` (via `stdin` für In-Memory-Strings) oder `<pfad>`.
* **Exit-Code-Guard & JSON-Integrität (`_guard_process_success`, `_read_analysis`, `_parse_json`):** Akzeptiert ausschließlich Exitcode `0` (sauber) und `1` (Diagnosen); Exitcode `2` (Aufruf-/Konfigurationsfehler) sowie Signalabbrüche lösen sofort `RuntimeError` aus. Der Parser verlangt eine JSON-Liste von Objekten mit String-`filename` und -`message`, strikt ganzzahligen (nicht-`bool`) `location.row`/`location.column`, mindestens einem nichtleeren `code` oder `name` (`rule_id = code or name`, `node_name = name or ""`), optionaler `severity` (Fallback `"error"`) und optionaler `fix.message` (`suggestions`). Bei Exitcode `1` ohne erkannte Diagnosen löst `_read_analysis()` ebenfalls `RuntimeError` aus.

---

## 3. Die CST-Ebene (Baumbasierte Analyse)

Im Gegensatz zur AST-Ebene analysiert die CST-Ebene (Concrete Syntax Tree) den Python-Code nicht über Subprozesse, sondern zerlegt ihn direkt im Arbeitsspeicher in verlustfreie Syntaxbäume (`libcst`). Dies ermöglicht chirurgische Prüfungen unter Beibehaltung von Kommentaren und Formatierungen.

### 3.1 `CstLinter` (Der Crawler und Parser)
Diese Klasse implementiert ebenfalls das `Linter`-Protokoll, operiert aber nativ im Python-Speicher (`CstLinter(rules, excludes=None, *, keep_default_excludes=True)`).
* **Symmetrischer Default-Exclude-Schutz (`service_core.workspace.normalize_excludes`):** `CstLinter` validiert `keep_default_excludes` strikt über `_validate_bool()` und initialisiert `self._excludes` über `normalize_excludes(excludes, base=DEFAULT_EXCLUDES if keep_defaults else ())`. Damit sind `.venv`, `__pycache__` und `.git` auch im Standalone-Betrieb geschützt und lassen sich über `keep_default_excludes=False` deterministisch abwählen; bare Strings in `excludes` oder `register_excludes()` werden per `STATE-GUARD` (`TypeError`) abgewiesen.
* **Integrierter Directory Crawler (`service_core.workspace.crawl_files`):** Da Syntaxbäume nur auf Dateiebene funktionieren, delegiert `CstLinter._crawl_directory` an das zentrale `crawl_files(root, pattern="*.py", excludes=self._excludes)` aus `qb_cubie.core.service_core.workspace`. Dadurch werden Ordner-Targets deterministisch sortiert in einzelne Python-Dateien aufgelöst und sowohl Segment- als auch relative Teilpfad-Excludes (z. B. `"docs/drafts"`) einheitlich ausgewertet.
* **SyntaxError-Grace-Fallback:** Enthält unstrukturierter In-Memory-String-Code (z. B. von LLM-Agenten) fatale Syntaxfehler, stürzt der Linter nicht ab. Er fängt den `cst.ParserSyntaxError` ab und konvertiert ihn on-the-fly in ein valides `LinterDiagnostic`-Objekt der Regel `E999`.

### 3.2 `CstRule` (Der zustandsbehaftete Visitor)
Die Basisklasse für alle individuellen CST-Regeln. Sie erbt von `cst.CSTVisitor` und wandert durch den generierten Syntaxbaum.
* **State-Reset (`reset()`):** Da eine Instanz einer Regel in einem großen Projekt über Hunderte von Dateien iteriert, sorgt diese Methode dafür, dass der interne `diagnostics`-Zustand zwischen den Dateien geleert und der aktuelle `file_path` injiziert wird (Verhinderung von State-Bleeding).
* **Automatisierte Metadaten-Extraktion:** Die Hilfsmethode `add_diagnostic()` nimmt den fehlerhaften `CSTNode` entgegen, extrahiert vollautomatisch über den `PositionProvider` die exakten Zeilen- und Spaltenkoordinaten und injiziert den Node-Typ (z. B. `FunctionDef`) in die finale Diagnose.

---

## 4. Design-Prinzipien

Das Linter-Modul folgt strikt den architektonischen Richtlinien des Cubie-Projekts:
1. **Dependency Inversion:** Der Orchestrator (`AstLinter`) kennt keine Subprozesse oder CLI-Flags. Er kommuniziert ausschließlich über das `Linter`-Protokoll.
2. **Pure Worker & Stateful Orchestrators:** Operative CLI-Aufrufe (Pylint) und Datei-Crawlings (CstLinter) sind in spezialisierten Klassen gekapselt. Die Zustandsmutation (das Registrieren der Excludes) obliegt alleinig der übergeordneten Kompositionsfunktion des AstLinters.
3. **Narrative Programming:** Die Hauptmethoden (`check`) fungieren als reine Inhaltsverzeichnisse (Top-Down-Lesbarkeit) und delegieren die technische Komplexität an kleine, gut benannte Hilfsmethoden (`_resolve_target`, `_propagate_excludes`).
## Aussagegrenzen

Diagnosen gelten für den konfigurierten Analyseumfang und die Fähigkeiten des jeweiligen Backends. Eine leere Liste beweist keine Fehlerfreiheit. `MyPy` und `Ruff` akzeptieren nur Exitcode `0` oder `1` und lehnen unbekannte bzw. korrupte Ausgaben sowie einen Fehlerstatus ohne erkannte Diagnosen ab; `Pylint` prüft JSON-Schema und Diagnosebits analog. Absolute Windows-Pfade bleiben in Diagnosen erhalten. `DEFAULT_EXCLUDES` schützen den Analyseumfang standardmäßig (`keep_default_excludes=True`), bilden aber ebenso wenig wie ein Linter-Subprozess eine OS-Sicherheitsgrenze.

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
[↦ | Hintergrund & Essays | ↤](../../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../feature-drafts/virtualization/README.md)  

[↦ | Review-Based Testing | ↤](./DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md)  
[↦ | RBT-Klassen | ↤](./DEV-GUIDE_1-1_RBT-Classes.md)  
[↦ | EBT: Entwicklerübersicht | ↤](./DEV-GUIDE_2-0_EXAMPLE-BASED-TESTING.md)  
[↦ | Die EBT-Klasse | ↤](./DEV-GUIDE_2-1_EBT-Class.md)  
[↦ | WorldState | ↤](./DEV-GUIDE_2-2_WorldState-Class.md)  
[↦ | Arenen und IPC-Codecs | ↤](./DEV-GUIDE_2-3_Arenas.md)  
[↦ | `Multiprocessors` | ↤](./DEV-GUIDE_2-4_Multiprocessors.md)  
[↦ | `Linter` | ↤](./DEV-GUIDE_2-5_Linter.md)  

</div>
<!-- /qb:frame -->
