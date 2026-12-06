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

Das Linter-Modul orchestriert die statische Code-Analyse innerhalb des Cubie-Ökosystems. Es abstrahiert die Komplexität externer CLI-Tools (AST), nativer Python-Syntaxbäume (CST) und abhängigkeitsfreier Stdlib-Quelltextregeln (`SourceLinter`) hinter einer einheitlichen, protokollbasierten Schnittstelle, um Diagnosen verschiedener Werkzeuge einheitlich auszuwerten. Die Analyse bietet keine OS-Sicherheitsgrenze und keinen allgemeinen Korrektheitsnachweis. Bekannte Einschränkungen beschreibt die [Vertragssemantik](../../core/GUIDE_Contract-Semantics.md).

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
Implementiert das `Linter`-Protokoll in `src/qb_cubie/core/linters/pylint.py` (`QB_CUBIE_PYLINT_PATH`, enthalten im Extra `qb-cubie[linters]`) mit dem Konstruktor `Pylint(executable=None, excludes=None, disable=None, *, extra_args=None)` in voller Konfigurations- und Guard-Parität zu `MyPy` und `Ruff`.
* **`STATE-GUARD`-Validierung:** `executable` (`_validate_executable`, unveränderlich gespeichert und in `_resolve_executable()` defensiv als neue `list` zurückgegeben), `excludes` & `register_excludes(excludes: Sequence[str])` (`validate_str_sequence`), sowie `disable` und das keyword-only `extra_args` (`_validate_non_empty_str_sequence`) werden fail-fast gegen bare Strings, Leer-/Whitespace-Einträge und ungültige Typen geprüft.
* **Kanonische CLI-Flag-Komposition (`_build_command`):** `[*executable, "-f", "json"]`, gefolgt von optionalem `--disable=<regeln>`, bei `Path`-Zielen deterministisch sortiertem `--ignore-paths=.*<escaped>.*,...` (`sorted(self._excludes)`) und abschließend `extra_args` (vor `--from-stdin mock_module` bzw. `<pfad>`). Dabei maskiert `_escape_pylint_path_pattern()` Regex-Metazeichen (`_PYLINT_REGEX_META = frozenset(".+*?(){}|$")`) **Backslash-frei per Zeichenklassen-Escaping** (z. B. `.venv` → `.*[.]venv.*`), weil Pylints `--ignore-paths`-Parser Muster intern über `PureWindowsPath` transformiert und Backslashes aus `re.escape` sonst relative Pfade (`Path(".")`) sowie 1-Zeichen-Präfixe (`xvenv.py`) brechen würden. Ausschlüsse filtern nur den Analyseumfang und entziehen dem Linter-Prozess keine OS-Rechte.
* **Silent Failure Prevention:** `_guard_process_success()` akzeptiert ausschließlich Exitcode `0` oder Kombinationen der Diagnosebits `1..16` (Bitmaske `~31` und negative Exitcodes lösen `RuntimeError` aus); `_read_analysis()` verlangt valides JSON-Diagnose-Schema und bei Exitcode `!= 0` mindestens eine Diagnose.

### 2.3 `MyPy` (Das Typprüfungs-Backend)
Implementiert das `Linter`-Protokoll in `src/qb_cubie/core/linters/mypy.py` (`QB_CUBIE_MYPY_PATH`, enthalten im Extra `qb-cubie[linters]`) mit dem Konstruktor `MyPy(executable=None, excludes=None, *, strict=False, warn_unreachable=False, check_untyped_defs=False, config_file=None, extra_args=None)`.
* **`STATE-GUARD`-Validierung:** `executable` (`_validate_executable`), `excludes` (`validate_str_sequence`), die Bool-Flags `strict`, `warn_unreachable` und `check_untyped_defs` (`_validate_bool`, strikt `bool`), `config_file` (`_validate_config_file`: `Path`, nichtleerer `str` oder `None`) sowie `extra_args` (`_validate_non_empty_str_sequence`: Sequenz nichtleerer Strings oder `None`) werden bereits im Konstruktor validiert.
* **Kanonische CLI-Flag-Komposition (`_build_command` & `_option_flags`):** Der Aufruf wird deterministisch zusammengesetzt:
  1. `[*executable, "--show-error-codes", "--no-error-summary"]`
  2. Konfigurierte Flags in fester Reihenfolge: `--strict`, `--warn-unreachable`, `--check-untyped-defs`, `--config-file <pfad>`
  3. Bei `Path`-Zielen sortierte, über `re.escape(excl)` geschützte Ausschlüsse als `--exclude (?i)<escaped>` (z. B. `(?i)\.venv`, sodass Dateien wie `pyvenv.py` nicht ausgeschlossen werden)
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
Diese Klasse implementiert ebenfalls das `Linter`-Protokoll, operiert aber nativ im Python-Speicher (`CstLinter(rules: Sequence[Union[CstRule, SourceRule]], excludes=None, *, keep_default_excludes=True)`).
* **Erhaltener `libcst`-Guard (Core-Wheel-Vertrag):** `CstLinter.__init__` behält den Guard `if not _CST_AVAILABLE: raise RuntimeError("libcst is required to use CstLinter. Install it with: python -m pip install 'qb-cubie[linters]'")` unverändert bei. Damit bleibt der Core-Wheel-Test in `tests/wheel/smoke_installed.py` (`QB_CUBIE_WHEEL_PROFILE == "core"`) intakt; abhängigkeitsfreie Meta-Gate-Prüfungen ohne `libcst` laufen über `SourceLinter` (Abschnitt 4).
* **Symmetrischer Default-Exclude-Schutz (`service_core.workspace.normalize_excludes`):** `CstLinter` validiert `keep_default_excludes` strikt über `_validate_bool()` und initialisiert `self._excludes` über `normalize_excludes(excludes, base=DEFAULT_EXCLUDES if keep_defaults else ())`. Damit sind `.venv`, `__pycache__` und `.git` auch im Standalone-Betrieb geschützt und lassen sich über `keep_default_excludes=False` deterministisch abwählen; bare Strings in `excludes` oder `register_excludes()` werden per `STATE-GUARD` (`TypeError`) abgewiesen.
* **Integrierter Directory Crawler (`service_core.workspace.crawl_files`):** Da Syntaxbäume nur auf Dateiebene funktionieren, delegiert `CstLinter._crawl_directory` an das zentrale `crawl_files(root, pattern="*.py", excludes=self._excludes)` aus `qb_cubie.core.service_core.workspace`. Dadurch werden Ordner-Targets deterministisch sortiert in einzelne Python-Dateien aufgelöst und sowohl Segment- als auch relative Teilpfad-Excludes (z. B. `"docs/drafts"`) einheitlich ausgewertet.
* **Mischbetrieb über `CstLinter._run_rule`:** `_analyze_source(source_code, file_path, path=None)` parst zunächst `cst.parse_module(source_code)` plus `MetadataWrapper`, löst `resolved_path = path if path is not None else (None if file_path == "IN_MEMORY" else Path(file_path))` auf und delegiert jede Regel an das statische Dispatch-Helper `_run_rule(rule, source_code, file_path, path, tree, wrapper)`. Erfüllt eine Regel `isinstance(rule, SourceRule)`, wird direkt `list(rule.analyze(source_code, path))` ausgeführt; andernfalls folgen `rule.reset(file_path, tree)`, `wrapper.visit(rule)` und `list(rule.diagnostics)`.
* **SyntaxError-Grace-Fallback:** Enthält unstrukturierter In-Memory-String-Code (z. B. von LLM-Agenten) fatale Syntaxfehler, stürzt der Linter nicht ab. Er fängt den `cst.ParserSyntaxError` bereits vor `_run_rule` ab und konvertiert ihn on-the-fly in ein valides `LinterDiagnostic`-Objekt der Regel `E999` (`severity="fatal"`).

### 3.2 `CstRule` (Der zustandsbehaftete Visitor)
Die Basisklasse für alle individuellen CST-Regeln. Sie erbt von `cst.CSTVisitor` und wandert durch den generierten Syntaxbaum.
* **State-Reset (`reset()`):** Da eine Instanz einer Regel in einem großen Projekt über Hunderte von Dateien iteriert, sorgt diese Methode dafür, dass der interne `diagnostics`-Zustand zwischen den Dateien geleert und der aktuelle `file_path` injiziert wird (Verhinderung von State-Bleeding).
* **Automatisierte Metadaten-Extraktion:** Die Hilfsmethode `add_diagnostic()` nimmt den fehlerhaften `CSTNode` entgegen, extrahiert vollautomatisch über den `PositionProvider` die exakten Zeilen- und Spaltenkoordinaten und injiziert den Node-Typ (z. B. `FunctionDef`) in die finale Diagnose.

---

## 4. Die Source-Ebene (`SourceRule`, `SourceLinter` & `core.linters.rules`)

Für statische Prüfungen ohne externe Binaries und ohne `libcst` stellt `src/qb_cubie/core/linter.py` die Stdlib-Schicht aus `SourceRule` und `SourceLinter` bereit, ergänzt um das Subpaket `src/qb_cubie/core/linters/rules/` mit vier exportierbaren Built-in Meta-Gate-Regeln.

### 4.1 `SourceRule` & `SourceLinter` (`src/qb_cubie/core/linter.py`)
* **`SourceRule` (`@runtime_checkable Protocol`):** Definiert den zustandslosen Vertrag `analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]`. Da das Protokoll `@runtime_checkable` ist, prüfen sowohl `_validate_source_rules()` als auch `CstLinter._run_rule()` regelkonforme Objekte strukturell via `isinstance(rule, SourceRule)`.
* **`SourceLinter` (`Linter`-Protokoll, `name == "Source-Linter"`):** Konstruktor `SourceLinter(rules: Sequence[SourceRule], excludes: Optional[Sequence[str]] = None, *, keep_default_excludes: bool = True)`.
  * **Directory-Crawling & Excludes:** Identisch zu `CstLinter` über `normalize_excludes(excludes, base=DEFAULT_EXCLUDES if keep_defaults else ())` und `crawl_files(root, pattern="*.py", excludes=self._excludes)` aus `service_core.workspace`. `register_excludes(excludes)` erzwingt `validate_str_sequence(excludes, "excludes", allow_none=False)`.
  * **Konstruktor- und Laufzeit-`STATE-GUARD`s:** `_validate_source_rules()` lehnt Nicht-Sequenzen, bare `str`/`bytes` sowie Einträge ohne `SourceRule`-Protokoll mit `TypeError("STATE-GUARD: ...")` ab (leere Sequenz `[]` ist zulässig). `keep_default_excludes` wird strikt auf `bool` geprüft. `check(target)` validiert über `_validate_check_target()` ausschließlich `str` (setzt `path=None`) oder `Path` (`TypeError` bei anderen Typen); nicht existierende `Path`-Ziele lösen `FileNotFoundError("STATE-GUARD: ...")` aus, Pfade die weder Datei noch Verzeichnis sind `ValueError("STATE-GUARD: ...")`.

### 4.2 Subpaket `src/qb_cubie/core/linters/rules/` & Export-Hierarchie
Das Subpaket kapselt gemeinsame Stdlib-AST-/Guard-Bausteine und vier eigenständige Regelmodule (alle frei von Drittanbieter-Imports):
* **`_ast_helpers.py`:** Gemeinsame Hilfsfunktionen (`validate_rule_severity` gegen `VALID_SEVERITIES = ("error", "warning")`, `validate_bool_flag`, `validate_required_str_sequence`, `parse_module_or_error` mit fatalem `E999`-Fallback, `collect_import_aliases`, `resolve_call_target` für Direkt-, Alias- und Attributaufrufe, `iter_calls_in_order` nach `(lineno, col_offset)`, `extract_call_params` für Positions-, Keyword- und literale `**{...}`-Argumente sowie `is_explicitly_negative_worldstate` für `expect=False|None` an Position `5` oder Keyword `expect`).
* **Regelmodule:** `suppression.py`, `cross_product.py`, `lonely_negation.py`, `tag_contract.py` sowie `__init__.py`.
* **Export-Hierarchie (`__all__`):**
  * `qb_cubie` und `qb_cubie.core`: `SourceRule`, `SourceLinter`, `NoInlineSuppressionRule`, `NoCrossProductRule`, `NoLonelyNegationRule`, `TagContractRule`.
  * `qb_cubie.core.linters`: Submodul `rules` sowie alle vier Regelklassen.
  * `qb_cubie.core.linters.rules` (und `.suppression`): alle vier Regelklassen **plus** `DEFAULT_SUPPRESSION_PATTERNS` (bewusst nicht auf Top-Level `qb_cubie` re-exportiert).

### 4.3 Vertrags- & `rule_id`-Referenz der vier Built-in Meta-Gate-Regeln

| Regel & Signatur (Defaults) | Kanonische `rule_id`s & Semantik | `STATE-GUARD`s (Konstruktor & Laufzeit) |
| :--- | :--- | :--- |
| **`NoInlineSuppressionRule`**<br/>`(patterns=None, *, case_sensitive=False, rule_id="META-NO-INLINE-SUPPRESSION", severity="error")` | `META-NO-INLINE-SUPPRESSION` (`node_type="COMMENT"`, `node_name=<pattern>`), höchstens eine Diagnose je Kommentar-Token (erster Treffer). Default-Muster `DEFAULT_SUPPRESSION_PATTERNS`: `r"\bnoqa\b"`, `r"\btype\s*:\s*ignore\b"`, `r"\bpylint\s*:\s*disable\b"`, `r"\bpyright\s*:\s*ignore\b"`. Fallback `E999` (`fatal`) bei `tokenize.TokenError` / `IndentationError`. | `patterns` (wenn nicht `None`): nichtleere `Sequence[str]` ohne Leerstrings; ungültige Regex-Muster lösen `ValueError("STATE-GUARD: Invalid suppression pattern ...")` aus. `case_sensitive`: strikt `bool`. `rule_id`: nichtleerer `str`. `severity` $\in$ `("error", "warning")`. |
| **`NoCrossProductRule`**<br/>`(*, reason_tag_key="meta:cross-product-reason", rule_id="META-EBT-CROSS-PRODUCT", severity="error", ebt_names=None, worldstate_names=None)` | `META-EBT-CROSS-PRODUCT` (`node_type="Call"`, `node_name="<N>x<M>"`) für statische `EBT`-Aufrufe (Positionen `{2: "pre", 3: "post", 9: "tags"}`) mit `pre_n > 1` und `post_n > 1` (disjunktiv positiv; `post={"quantor": "all", ...}` zählt als `1`, negative `WorldState` zählen `0`) ohne nichtleeren String-Literal-Eintrag unter `reason_tag_key` in `tags`-Dict. Fallback `E999` (`fatal`) bei `SyntaxError`. | `reason_tag_key`, `rule_id`: nichtleere `str`. `severity` $\in$ `("error", "warning")`. `ebt_names` (Default `("EBT",)`), `worldstate_names` (Default `("WorldState",)`): bei Angabe nichtleere `Sequence[str]` ohne Leerstrings. |
| **`NoLonelyNegationRule`**<br/>`(*, exempt_tag="meta:negative-invariant", flag_ebt_expect_false=False, rule_id="META-EBT-LONELY-NEGATION", severity="error", ebt_names=None, worldstate_names=None)` | `META-EBT-LONELY-NEGATION` (`node_type="Call"`) für `EBT`-Aufrufe (Positionen `{2: "pre", 3: "post", 4: "expect", 9: "tags"}`): (1) `0pos/<K>neg` wenn alle statischen `WorldState`-Einträge in `post` explizit negativ sind (`expect=False\|None`); (2) optional `ebt-expect-false` nur bei `flag_ebt_expect_false=True` für statisches `EBT(..., expect=False)`. Ausnahme über `tags` als `list`/`tuple` mit Literal `exempt_tag` oder `dict` mit `exempt_tag: True` bzw. nichtleerem String-Literal. Fallback `E999` (`fatal`) bei `SyntaxError`. | `exempt_tag`, `rule_id`: nichtleere `str`. `flag_ebt_expect_false`: strikt `bool`. `severity` $\in$ `("error", "warning")`. `ebt_names`, `worldstate_names`: bei Angabe nichtleere `Sequence[str]` ohne Leerstrings. |
| **`TagContractRule`**<br/>`(required_keys=None, allowed_values=None, path_to_origin=None, *, origin_key="origin", targets=("EBT", "RBT"), severity="error")` | Prüft statische `tags`-Dicts auf `targets` (Positionen `{"EBT": 9, "RBT": 3}`) ohne Kaskaden-Spam über **6 kanonische `rule_id`s**:<br/>1. `META-TAG-MISSING`: `tags` fehlt oder ist `None`, obwohl `effective_required` (`required_keys` $\cup$ aktives `origin_key`) nicht leer ist.<br/>2. `META-TAG-INVALID-TYPE`: `tags` ist ein statisches Nicht-Dict-Literal (`list`, `tuple`, `set`, Konstante).<br/>3. `META-TAG-DYNAMIC`: `tags` ist dynamisch, nutzt Nicht-String-Keys / `**`-Unpacking oder ein geprüfter Wert ist kein statisches Literal.<br/>4. `META-TAG-MISSING-KEY`: Ein Schlüssel aus `effective_required` fehlt im `tags`-Dict.<br/>5. `META-TAG-INVALID-VALUE`: Geprüfter Schlüssel enthält eine Collection (`list`/`tuple`/`set`/`dict`), ein Pflichtschlüssel ist `None`/leer oder ein Wert verstößt gegen `allowed_values[key]`.<br/>6. `META-TAG-ORIGIN-MISMATCH`: Aktiver `expected_origin` weicht von `tags[origin_key]` ab.<br/>Fallback `E999` (`fatal`) bei `SyntaxError`. | **Konstruktor:** Mindestens eine von `required_keys`, `allowed_values` oder `path_to_origin` muss gesetzt/nichtleer sein (`ValueError`). `required_keys`: optionale `Sequence[str]` ohne Leerstrings (dedupliziert, Reihenfolge erhalten). `allowed_values`: optionales `Mapping[str, Sequence[str]]` mit nichtleeren Schlüsseln und nichtleeren String-Sequenzen. `path_to_origin`: `None` oder `Callable` (`TypeError`). `origin_key`: nichtleerer `str`. `targets`: nichtleere `Sequence[str]`. `severity` $\in$ `("error", "warning")`.<br/>**Laufzeit (`analyze`):** Ist `path` nicht `None`, darf `path_to_origin(path)` nur `None` oder einen nichtleeren `str` liefern (sonst `TypeError` bzw. `ValueError("STATE-GUARD: ...")`); bei `path=None` (In-Memory) wird `path_to_origin` nicht aufgerufen. |

---

## 5. Design-Prinzipien

Das Linter-Modul folgt strikt den architektonischen Richtlinien des Cubie-Projekts:
1. **Dependency Inversion:** Der Orchestrator (`AstLinter`) kennt keine Subprozesse oder CLI-Flags. Er kommuniziert ausschließlich über das `Linter`-Protokoll.
2. **Pure Worker & Stateful Orchestrators:** Operative CLI-Aufrufe (Pylint) und Datei-Crawlings (`SourceLinter`, `CstLinter`) sind in spezialisierten Klassen gekapselt. Die Zustandsmutation (das Registrieren der Excludes) obliegt alleinig der übergeordneten Kompositionsfunktion des AstLinters.
3. **Narrative Programming:** Die Hauptmethoden (`check`) fungieren als reine Inhaltsverzeichnisse (Top-Down-Lesbarkeit) und delegieren die technische Komplexität an kleine, gut benannte Hilfsmethoden (`_resolve_target`, `_propagate_excludes`, `_run_rule`).
## Aussagegrenzen

Diagnosen gelten für den konfigurierten Analyseumfang und die Fähigkeiten des jeweiligen Backends. Eine leere Liste beweist keine Fehlerfreiheit. `MyPy` und `Ruff` akzeptieren nur Exitcode `0` oder `1` und lehnen unbekannte bzw. korrupte Ausgaben sowie einen Fehlerstatus ohne erkannte Diagnosen ab; `Pylint` prüft JSON-Schema und Diagnosebits analog. Die Stdlib-Regeln unter `core.linters.rules` werten ausschließlich statische Tokens und AST-Literale (inkl. `ImportFrom`-Aliases und literaler `**{...}`-Kwargs) aus — ohne Code-Ausführung und ohne Laufzeit-Typinferenz; Syntax- oder Tokenfehler münden deterministisch in `E999` (`fatal`). Absolute Windows-Pfade bleiben in Diagnosen erhalten. `DEFAULT_EXCLUDES` schützen den Analyseumfang standardmäßig (`keep_default_excludes=True`), bilden aber ebenso wenig wie ein Linter-Subprozess eine OS-Sicherheitsgrenze.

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
