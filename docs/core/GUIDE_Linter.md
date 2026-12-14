<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Linter

![Cubie](../.assets/cubie-logo-written.png)

Das Linter-Modul orchestriert die statische Code-Analyse innerhalb des Cubie-Ökosystems. Es abstrahiert die Komplexität externer CLI-Tools (wie Pylint) und nativer Python-Syntaxbäume (CST) hinter einer einheitlichen, protokollbasierten Schnittstelle, um Diagnosen verschiedener Werkzeuge einheitlich auszuwerten. Die Analyse bietet keine OS-Sicherheitsgrenze und keinen allgemeinen Korrektheitsnachweis. Bekannte Einschränkungen beschreibt die [Vertragssemantik](GUIDE_Contract-Semantics.md).

Die Analysewerkzeuge sind optional: `python -m pip install 'qb-cubie[linters]'` installiert LibCST, MyPy und Pylint. Der optionale `Ruff`-Adapter ist bewusst **nicht** im Extra `qb-cubie[linters]` enthalten und wird bei Bedarf separat installiert (z. B. `uv add ruff` oder `uv pip install ruff`). `SourceLinter` und die vier Built-in Meta-Gate-Regeln arbeiten rein auf Basis der Python-Standardbibliothek (`tokenize`/`ast`) — ganz ohne `libcst` oder das Extra `qb-cubie[linters]`. Der Paketimport funktioniert auch ohne installierte Linter; beim Aufruf eines fehlenden Werkzeugs erscheint ein gezielter Installationshinweis. Eigene ausführbare Dateien lassen sich über `QB_CUBIE_MYPY_PATH`, `QB_CUBIE_PYLINT_PATH` und `QB_CUBIE_RUFF_PATH` angeben. Für die Repository-Entwicklung installiert `uv sync --locked --group dev` alle Werkzeuge (inklusive Ruff) aus der Lockdatei.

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

Dieses Dokument erklärt die typischen Usage-Pattern, zeigt auf, wie das Framework mit Dateisystemen und LLM-Outputs interagiert, und bietet einen Deep-Dive in die Entwicklung eigener Code-Style-Regeln.

---

## 1. Klassische AST-Analyse mit Pylint

Die klassische Code-Analyse basiert auf Subprozessen. In Cubie fungiert der `AstLinter` hierbei als intelligenter "Stateful Orchestrator", der die Lebenszyklen der angehängten Linter-Backends (wie `Pylint`) steuert.

### 1.1 Basis-Nutzung und Auto-Discovery

Das API-Interface agiert agnostisch und akzeptiert nahtlos Objekte vom Typ `Union[str, Path]`. Wird der `.check()`-Methode kein explizites Ziel übergeben (Zero-Config Execution), fällt der Orchestrator automatisch auf das aktuelle Arbeitsverzeichnis (`Path.cwd()`) zurück.

```python
from pathlib import Path
from qb_cubie import AstLinter, Pylint

Path("src").mkdir(exist_ok=True)
Path("src/main.py").write_text('"""Demo module."""\n', encoding="utf-8")

# 1. Analyse eines gesamten Repositories (Auto-Discovery)
linter = AstLinter(Pylint())
diagnostics = linter.check()

# 2. Gezielte Analyse einer einzelnen Datei
diagnostics_file = linter.check(Path("src/main.py"))
print(len(diagnostics), len(diagnostics_file))
```

<details>
<summary>Ergebnis</summary>

```text
0 0
```
</details>

### 1.2 Analyseumfang und Ausschlüsse

Ausschlussmuster begrenzen den Analyseumfang, aber keine Zugriffsrechte. Sowohl `AstLinter(*linters, excludes=None, keep_default_excludes=True)` als auch `CstLinter(rules, excludes=None, *, keep_default_excludes=True)` schützen standardmäßig die Standard-Ausschlüsse `DEFAULT_EXCLUDES = [".venv", "__pycache__", ".git"]` — **unabhängig davon, ob im Zielverzeichnis eine `pyproject.toml` liegt**:

* **Standard (`keep_default_excludes=True`):** `DEFAULT_EXCLUDES` bleiben automatisch aktiv. Zusätzlich übergebene `excludes` (im Konstruktor oder über `register_excludes(...)`) wirken **additiv** und ergänzen den Schutz um projektspezifische Ordner oder Teilpfade.
* **Explizites Opt-out (`keep_default_excludes=False`):** Schaltet die automatische Injektion von `DEFAULT_EXCLUDES` deterministisch ab, sodass ausschließlich explizit konfigurierte `excludes` (bzw. native Backend-Konfigurationen) gelten.
* **`STATE-GUARD`:** `keep_default_excludes` muss strikt vom Typ `bool` sein (`TypeError` bei `int` oder `None`); `excludes` verlangt eine String-Sequenz (`Sequence[str]`), sodass ein einzelner String wie `excludes="build"` sofort mit `TypeError("STATE-GUARD: ...")` abgewiesen wird.

Pylints `--ignore-paths`, MyPys `--exclude` und Ruffs `--extend-exclude` sind reine Dateifilter und keine OS-Sicherheitsgrenze. Damit Regex-Metazeichen in `excludes` (insbesondere der Punkt in `.venv` oder `.git`) nicht versehentlich reguläre Python-Dateien wie `pyvenv.py`, `xvenv.py` oder `digit.py` als Wildcard ausschließen, schützt `MyPy` Muster über `re.escape(excl)` und `Pylint` Backslash-frei per Zeichenklassen-Escaping (`_escape_pylint_path_pattern`, siehe Abschnitte 1.4 und 1.5).

```python
from pathlib import Path
from qb_cubie import AstLinter, Pylint

Path("pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
Path(".venv").mkdir(exist_ok=True)
Path(".venv/ignored.py").write_text("import os\n", encoding="utf-8")
Path("app.py").write_text("VALUE = 1\n", encoding="utf-8")

protected = AstLinter(Pylint(disable=["C0114"])).check(Path("."))
unfiltered = AstLinter(
    Pylint(disable=["C0114"]),
    keep_default_excludes=False,
).check(Path("."))
print(len(protected), [d.rule_id for d in unfiltered])
```

<details>
<summary>Ergebnis</summary>

```text
0 ['W0611']
```
</details>

Eine leere Diagnoseliste beschreibt ausschließlich den gewählten Analyseumfang.
Alle drei CLI-Adapter prüfen Prozessstatus und Ausgabe, bevor sie Diagnosen liefern:

- **MyPy** akzeptiert Exitcode `0` und `1`. Bei `1` muss mindestens eine Fehlerdiagnose (`severity == "error"`) erkannt werden. Jede nichtleere Ausgabezeile muss dem Diagnoseformat entsprechen; unverstandene Zeilen führen auch bei teilweise erkannten Diagnosen zum Fehler. Unix-, UNC- und Windows-Laufwerkspfade werden mit optionaler Spaltennummer unterstützt.
- **Pylint** akzeptiert Exitcode `0` sowie Kombinationen der Diagnosebits `1`, `2`, `4`, `8` und `16`. Signalabbrüche, Usage-Bit `32` und unbekannte Statusbits werden abgelehnt, auch bei bereits ausgegebenen Teilbefunden. Die Ausgabe muss eine JSON-Liste strukturierter Diagnosen sein. Nur bei Exitcode `0` ist eine leere Liste zulässig; leere oder beschädigte Ausgabe ist kein Analyseergebnis.
- **Ruff** läuft mit `--output-format=json --no-cache` und akzeptiert ausschließlich Exitcode `0` (sauber) und `1` (Diagnosen). Konfigurations- oder Aufruffehler (Exitcode `2`) sowie Signalabbrüche werden abgewiesen. Die Ausgabe muss eine valide JSON-Liste vollständiger Diagnoseobjekte sein; bei Exitcode `1` darf die Liste nicht leer sein.

Verletzungen dieser Verträge lösen einen `RuntimeError` mit Exitcode, Befehl,
stdout und stderr aus. Der Fehler propagiert auch durch `AstLinter` und EBT;
`expect=False` wandelt ihn nicht in einen Erfolg um.

### 1.3 Analyse von In-Memory Strings (LLM-Outputs)

Unstrukturierte Agenten-Ausgaben oder generierter Code aus dem Arbeitsspeicher können direkt als String übergeben werden. In-Memory-Strings werden dynamisch über `stdin` an die CLI-Tools geroutet.

```python
from qb_cubie import AstLinter, Pylint

llm_code = "def foo():\n    pass\n"

# Analyse rein im RAM, ohne Festplatten-I/O
diagnostics = AstLinter(Pylint()).check(llm_code)
print([d.rule_id for d in diagnostics])
```

<details>
<summary>Ergebnis</summary>

```text
['C0114', 'C0116', 'C0104']
```
</details>

### 1.4 Konfiguration, `extra_args` und `STATE-GUARD`s mit `Pylint`

Oft ist es nötig, kontextbezogen Regeln abzuschalten (z. B. die Docstring-Pflicht in simplen Test-Skripten) oder gezielte Pylint-Flags nachzusteuern. Der `Pylint`-Adapter (`Pylint(executable=None, excludes=None, disable=None, *, extra_args=None)`) bietet dafür vollständige Konfigurations- und `STATE-GUARD`-Parität zu `MyPy` und `Ruff`:

| Option | Typ & Default | Wirkung im Pylint-Aufruf |
| :--- | :--- | :--- |
| `executable` | `str \| Sequence[str] \| None = None` | Eigener Befehl (unveränderlich kopiert); sonst `QB_CUBIE_PYLINT_PATH`, `PATH` oder `python -m pylint`. |
| `excludes` | `Sequence[str] \| None = None` | Wird bei `Path`-Zielen deterministisch sortiert (`sorted(self._excludes)`) und über `_escape_pylint_path_pattern` Backslash-frei per Zeichenklassen-Escaping (z. B. `.*[.]venv.*`) als `--ignore-paths=...` übergeben; auch über `register_excludes(excludes: Sequence[str])` ergänzbar. |
| `disable` | `Sequence[str] \| None = None` | Fügt `--disable=<regeln>` hinzu. |
| `extra_args` | `Sequence[str] \| None = None` | Hängt zusätzliche CLI-Flags **am Ende** (nach `--disable` und `--ignore-paths`, vor dem Target) an (Keyword-only), sodass gezielte Überschreibungen wie `Pylint(disable=["all"], extra_args=["--enable=unreachable"])` möglich bleiben. |

**Backslash-freies Regex-Escaping für `excludes`:** Pylints `--ignore-paths`-Parser transformiert Muster intern über `PureWindowsPath`. Backslashes aus `re.escape` (wie `\.venv`) würden dort als Pfadtrenner gedeutet und sowohl Ausschlüsse auf relativen Pfaden (`Path(".")` mit `.venv/ignored.py`) als auch 1-Zeichen-Präfixe (wie `xvenv.py` oder `xgit.py`) brechen. Der Adapter maskiert Regex-Metazeichen (`.+*?(){}|$`) daher über `_escape_pylint_path_pattern` Backslash-frei als Zeichenklassen (z. B. `.*[.]venv.*`, `.*[.]git.*`), sodass `.venv/` und `.git/` auf relativen wie absoluten Pfaden zuverlässig ausgeschlossen bleiben, während Module wie `pyvenv.py`, `xvenv.py` oder `digit.py` vollständig geprüft werden.

**Lexikalische Dot-Pfad-Normalisierung (`PYTHONPATH`- & IDE-/CLI-Parität):** Endet ein `Path`-Ziel auf einem Punkt-Segment (`target.name in ("", "..")`, etwa `Path(".")`, `Path("./")`, `Path("..")`, `Path("sub/..")` oder absolute Pfade mit abschließendem `..`), normalisiert der Adapter das Ziel vor dem Subprozess-Aufruf über `_normalize_pylint_target` lexikalisch mit `os.path.abspath(target)`. Damit löst Pylint Dot-Ziele auch dann nicht fälschlich über `sys.path`/`PYTHONPATH` (z. B. gesetzte IDE- oder Test-Pfade mit eigener `__init__.py`) als `F0010` (`__init__.py`) auf. Reguläre relative Nicht-Dot-Pfade bleiben unverändert, Symlinks werden bewusst **nicht** per `Path.resolve()` aufgelöst (Symlink-Excludes und relative `file_path`-Werte bleiben intakt) und `PYTHONPATH` bleibt für legitime Projekt-Imports unberührt. *Upstream-Grenze:* Analysiert Pylint direkt ein Verzeichnis ohne eigene `__init__.py`, dessen Verzeichnisname exakt einem Modul oder Paket auf `sys.path`/`PYTHONPATH` entspricht (z. B. `email/`), kann Pylints eigener Modul-Resolver unabhängig von Dot-Pfaden weiterhin mit `F0010` reagieren.

**`STATE-GUARD`-Validierung:** `executable` lehnt leere/Whitespace-Strings, leere Sequenzen, leere Einträge und Nicht-String-Typen ab (`TypeError`/`ValueError` mit `STATE-GUARD:`) und schützt übergebene Sequenzen gegen nachträgliche Mutation. `excludes` und `register_excludes(...)` verlangen eine `Sequence[str]` (bare Strings wie `excludes=".venv"`, `bytes`, `dict` oder Nicht-String-Elemente lösen `TypeError("STATE-GUARD: ...")` aus). `disable` und `extra_args` verlangen Sequenzen nichtleerer Strings (bare Strings wie `disable="C0114"` $\to$ `TypeError`, leere/Whitespace-Einträge $\to$ `ValueError`).

```python
from qb_cubie import AstLinter, Pylint

# Schaltet C0114 (Missing module docstring) und C0116 (Missing function docstring) ab
relaxed_pylint = Pylint(disable=["C0114", "C0116"])
diagnostics = AstLinter(relaxed_pylint).check("X_VAL = 1\n")

# Gezielte Überschreibung via keyword-only extra_args (z. B. nur unreachable prüfen)
focused_pylint = Pylint(disable=["all"], extra_args=["--enable=unreachable"])
unreachable_diags = AstLinter(focused_pylint).check("def f():\n    return 1\n    return 2\n")
print(diagnostics, [d.rule_id for d in unreachable_diags])
```

<details>
<summary>Ergebnis</summary>

```text
[] ['W0101']
```
</details>

### 1.5 Typprüfung und Dead-Code-Erkennung mit `MyPy`

Der `MyPy`-Adapter bietet neben `executable` und `excludes` gezielte Keyword-Optionen für typische Strenge- und IDE-Paritätsprüfungen (z. B. unerreichbarer Code in `tests/`-Scopes):

| Option | Typ & Default | Wirkung im MyPy-Aufruf |
| :--- | :--- | :--- |
| `excludes` | `Sequence[str] \| None = None` | Wird bei `Path`-Zielen sortiert und über `re.escape(excl)` geschützt als `--exclude (?i)<escaped>` (z. B. `(?i)\.venv`) übergeben; auch über `register_excludes(excludes: Sequence[str])` ergänzbar. |
| `strict` | `bool = False` | Fügt `--strict` hinzu. |
| `warn_unreachable` | `bool = False` | Fügt `--warn-unreachable` hinzu (erkennt unerreichbare Zweige). |
| `check_untyped_defs` | `bool = False` | Fügt `--check-untyped-defs` hinzu (prüft auch untypisierte Funktionsrümpfe). |
| `config_file` | `str \| Path \| None = None` | Fügt `--config-file <pfad>` hinzu (wird bei Cross-Drive-`cwd`-Wechsel automatisch per `os.path.abspath` absolutiert). |
| `extra_args` | `Sequence[str] \| None = None` | Hängt zusätzliche CLI-Flags **am Ende** (nach Standard-Flags und `--exclude`) an, sodass gezielte Überschreibungen möglich bleiben. |

**Regex-Schutz für `excludes`:** `MyPy` schützt jedes Ausschlussmuster über `re.escape(excl)` (z. B. `--exclude (?i)\.venv` bzw. `--exclude (?i)\.git`), sodass der Punkt in `.venv`/`.git` literal gematcht wird und Dateien wie `pyvenv.py` oder `digit.py` nicht versehentlich ausgeschlossen werden.

**Windows-Cross-Drive-Schutz (`cwd`-Wechsel):** Liegt ein `Path`-Ziel auf einem anderen Laufwerk oder UNC-Share als das aktuelle Arbeitsverzeichnis (case-insensitiver Vergleich via `os.path.splitdrive` in `_is_cross_drive`), setzt `_resolve_subprocess_cwd` das Subprozess-Arbeitsverzeichnis (`cwd`) auf das Zielverzeichnis (`target`, falls Verzeichnis) bzw. dessen existierendes Elternverzeichnis (`target.parent`), damit MyPys interner `--exclude`-Matcher auf Windows nicht an laufwerksübergreifenden relativen Pfaden scheitert. Bei aktivem `cwd`-Wechsel absolutiert der Adapter `config_file` automatisch per `os.path.abspath` und ergänzt `--show-absolute-path`, sodass Diagnosepfade (`LinterDiagnostic.file_path`) auch für `LintWaiver` konsistent auflösbar bleiben. Auf POSIX, bei identischem Laufwerk, relativen Pfaden, nicht-existentem Ziel-/Elternverzeichnis sowie In-Memory-Strings (`str`) bleibt `cwd` unverändert (kein `cwd`-Argument, unveränderte CLI-Flags). *Hinweis zu `extra_args`:* Opake relative Pfade innerhalb von `extra_args` (z. B. `--cache-dir`) werden bewusst nicht heuristisch umgeschrieben und bei aktivem Cross-Drive-Wechsel relativ zum Ziel-`cwd` interpretiert; im Cross-Drive-Betrieb sollten Pfade in `extra_args` daher absolut übergeben werden.

**`STATE-GUARD`-Validierung:** Alle Bool-Optionen (`strict`, `warn_unreachable`, `check_untyped_defs`) erfordern strikt `bool` (`TypeError` bei `int` oder `None`). `config_file` akzeptiert nur nichtleere Strings, `Path` oder `None` (`ValueError` bei Leerstring, `TypeError` bei sonstigen Typen). `extra_args` verlangt eine Sequenz nichtleerer Strings (einzelne Strings lösen `TypeError`, leere/Whitespace-Einträge `ValueError` aus).

```python
from qb_cubie import AstLinter, MyPy

snippet = (
    "def calc(x: int) -> int:\n"
    "    return x + 1\n"
    "    return x + 2\n"
)
mypy = MyPy(warn_unreachable=True, check_untyped_defs=True)
diagnostics = AstLinter(mypy).check(snippet)
print([(d.rule_id, d.line) for d in diagnostics])
```

<details>
<summary>Ergebnis</summary>

```text
[('unreachable', 3)]
```
</details>

### 1.6 Optionale Stil- und Import-Prüfung mit `Ruff`

Für schnelle Stil-, Import- und Hygiene-Prüfungen (etwa ungenutzte Imports `F401`) stellt Cubie den optionalen `Ruff`-Adapter (`from qb_cubie import Ruff`) bereit. `Ruff` ist bewusst **nicht** im Extra `qb-cubie[linters]` enthalten; fehlt die Binary in `PATH` und Umgebung, nennt die Fehlermeldung `uv add ruff` / `uv pip install ruff` sowie die Umgebungsvariable `QB_CUBIE_RUFF_PATH`.

| Option | Typ & Default | Wirkung im Ruff-Aufruf |
| :--- | :--- | :--- |
| `executable` | `str \| Sequence[str] \| None = None` | Eigener Befehl; sonst `QB_CUBIE_RUFF_PATH`, `PATH` oder `python -m ruff`. |
| `excludes` | `Sequence[str] \| None = None` | Wird bei `Path`-Zielen sortiert als `--extend-exclude <muster>` übergeben. |
| `select` | `Sequence[str] \| None = None` | Fügt `--select=<regeln>` hinzu (Keyword-only). |
| `ignore` | `Sequence[str] \| None = None` | Fügt `--ignore=<regeln>` hinzu (Keyword-only). |
| `isolated` | `bool = False` | Fügt `--isolated` hinzu und ignoriert lokale `pyproject.toml`/`ruff.toml`-Dateien (Keyword-only). |
| `extra_args` | `Sequence[str] \| None = None` | Hängt weitere Ruff-CLI-Argumente am Ende an (Keyword-only). |

**`STATE-GUARD`-Validierung:** `isolated` muss strikt `bool` sein (`TypeError` bei `int` oder `None`). `select`, `ignore` und `extra_args` verlangen Sequenzen nichtleerer Strings (einzelne Strings $\to$ `TypeError`, leere/Whitespace-Einträge $\to$ `ValueError`); `excludes` lehnt bare Strings ebenfalls mit `TypeError` ab.

```python
from qb_cubie import AstLinter, Ruff

snippet = "import os\nVALUE = 1\n"
ruff = Ruff(select=["F401"], isolated=True)
diagnostics = AstLinter(ruff).check(snippet)
print([(d.rule_id, d.line, d.severity) for d in diagnostics])
```

<details>
<summary>Ergebnis</summary>

```text
[('F401', 1, 'error')]
```
</details>

---

## 2. Eigene Linter integrieren (Das `Linter`-Protokoll)

Möchtest du weitere CLI-Tools in Cubie integrieren, musst du lediglich das `Linter`-Protokoll implementieren. Der `AstLinter` kommuniziert ausschließlich über diesen strikten Ausführungsvertrag (Dependency Inversion).

Ein Backend muss folgende Schnittstellen bereitstellen:

1. **`name`**: Ein Property, das den Anzeigenamen liefert.


2. **`register_excludes(excludes: list[str])`**: Eine Methode, um dem Linter nachträglich ignorierte Verzeichnisse aufzuzwingen.


3. **`check(target: Union[str, Path])`**: Die exekutive Kernfunktion, die Code oder Pfade in normierte `LinterDiagnostic`-Objekte übersetzt.



---

## 3. Deep-Dive: Eigene Regeln mit `CstLinter` entwickeln

Im Gegensatz zur AST-Ebene analysiert die CST-Ebene (Concrete Syntax Tree) den Python-Code nativ im Arbeitsspeicher. Syntaxbäume von `libcst` sind verlustfrei (Full-Fidelity); sie behalten jeden Kommentar und jedes Leerzeichen bei, was chirurgische Code-Style-Prüfungen ermöglicht.

Der `CstLinter` bringt einen eigenen integrierten Directory Crawler (`_crawl_directory`) mit, der Ordner rekursiv auflöst und über `service_core.workspace.normalize_excludes` standardmäßig gegen `DEFAULT_EXCLUDES` plus optionale additive `excludes` filtert (`keep_default_excludes: bool = True`, abschaltbar via `keep_default_excludes=False`). Bei toxischen LLM-Strings stürzt er dank Grace-Fallback nicht hart ab, sondern fängt `cst.ParserSyntaxError` ab und wandelt diese on-the-fly in standardisierte `E999`-Diagnosen um.

### 3.1 Die Anatomie der `CstRule`

Jede eigene Regel erbt von der Basisklasse `CstRule` (welche selbst ein `cst.CSTVisitor` ist).
Die Basisklasse löst zwei große Probleme für den Entwickler:

* **State-Bleeding:** Die interne Methode `reset()` leert den Diagnose-Zustand zwischen Dateien.


* **Automatisierte Metadaten-Extraktion:** Die Hilfsmethode `add_diagnostic()` nimmt fehlerhafte `CSTNode`-Objekte entgegen und extrahiert über den `PositionProvider` vollautomatisch exakte Zeilen- und Spaltenkoordinaten.



### 3.2 Eine eigene CST-Regel schreiben

Hier ist ein komplettes Beispiel für eine Regel, die Type-Hints für alle Funktions-Rückgaben (außer bei `__init__`) erzwingt. Wir nutzen dafür deklaratives Pattern Matching via `libcst.matchers`, um uns endlose `if`-Verschachtelungen zu ersparen.

```python session=cst_rule
import libcst as cst
import libcst.matchers as m
from qb_cubie import CstRule, CstLinter

class RequireReturnTypeRule(CstRule):
    """
    Erzwingt Type-Hints für Rückgabewerte (außer bei __init__).
    """
    # Wird vom Framework aufgerufen, sobald eine Funktion im Baum gefunden wird
    def visit_FunctionDef(self, node: cst.FunctionDef) -> None:
        # Pattern Matching: Wir suchen exakt die Struktur m.Annotation() im returns-Feld
        has_return_type = m.matches(node, m.FunctionDef(returns=m.Annotation()))
        if not has_return_type and node.name.value != "__init__":
            self.add_diagnostic(  # Kinderleichte Fehlererfassung über die Basisklasse
                node=node,
                rule_id="CST002",
                message=f"Der Funktion '{node.name.value}' fehlt die Return-Type-Annotation.",
                severity="warning"
            )


rule = RequireReturnTypeRule()
print(f"Regel bereit: {type(rule).__name__}")
```

<details>
<summary>Ergebnis</summary>

```text
Regel bereit: RequireReturnTypeRule
```
</details>

### 3.3 Ausführung im System

Um die eigene Regel nun auf Code anzuwenden, wird die vorbereitete Instanz dem `CstLinter` übergeben:

```python session=cst_rule
bad_code = """
def helfer_funktion(x):
    pass
"""

linter = CstLinter(rules=[rule])  # Wiederverwendung der Regel-Instanz aus Schritt 3.2
diagnostics = linter.check(bad_code) # Analyse ausführen

for d in diagnostics:
    print(f"[{d.rule_id}] {d.message} (Zeile: {d.line})")
```

<details>
<summary>Ergebnis</summary>

```text
[CST002] Der Funktion 'helfer_funktion' fehlt die Return-Type-Annotation. (Zeile: 2)
```
</details>

---

## 4. Abhängigkeitsfreie Meta-Gate-Regeln mit `SourceLinter`

Drittprojekte müssen Meta-Gates für Test-Hygiene (Inline-Suppressions, ungewollte Kreuzprodukte, einsame Negationen und Tag-Taxonomien) nicht mehr manuell per eigenem AST-Code nachbauen. Cubie stellt dafür das schlanke Protokoll **`SourceRule`**, den Worker **`SourceLinter`** und vier fertige Built-in Meta-Gate-Regeln direkt im Core bereit.

* **Reine Standardbibliothek (kein `libcst` nötig):** `SourceLinter` und alle vier Regeln nutzen ausschließlich `tokenize` und `ast` aus der Python-Standardbibliothek. Sie funktionieren bereits mit dem minimalen Kernpaket `qb-cubie` — ohne `qb-cubie[linters]`.
* **Einheitliches `Linter`-Protokoll:** `SourceLinter(rules, excludes=None, *, keep_default_excludes=True)` implementiert das `Linter`-Protokoll (`name == "Source-Linter"`), schützt standardmäßig `DEFAULT_EXCLUDES = [".venv", "__pycache__", ".git"]` und lässt sich direkt allein oder im Verbund über `AstLinter(SourceLinter([...]))` ausführen.
* **Eigene `SourceRule`-Regeln:** Jede Klasse mit der Methode `analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]` erfüllt das `@runtime_checkable`-Protokoll `SourceRule`.

### 4.1 Die vier Built-in Meta-Gate-Regeln

Alle vier Regeln sind direkt über `from qb_cubie import ...` (sowie `qb_cubie.core`, `qb_cubie.core.linters` und `qb_cubie.core.linters.rules`) importierbar; die Standard-Musterkonstante `DEFAULT_SUPPRESSION_PATTERNS` liegt unter `qb_cubie.core.linters.rules`:

| Regel | Kanonische `rule_id`(s) | Zweck & zentrale Parameter (Defaults) |
| :--- | :--- | :--- |
| **`NoInlineSuppressionRule`** | `META-NO-INLINE-SUPPRESSION` | Prüft ausschließlich echte Kommentar-Tokens (`tokenize.COMMENT`, keine Strings/Docstrings) gegen `patterns=None` (`DEFAULT_SUPPRESSION_PATTERNS`: `noqa`, `type: ignore`, `pylint: disable`, `pyright: ignore`), `case_sensitive=False`, `severity="error"`. |
| **`NoCrossProductRule`** | `META-EBT-CROSS-PRODUCT` | Erkennt statische $N \times M$-Kreuzprodukte ($N > 1$ `pre`-Zustände und $M > 1$ disjunktive positive `post`-Zustände; `"quantor": "all"` und negative `WorldState`-Einträge zählen nicht mit). Ausnahme per `tags={"meta:cross-product-reason": "Begründung"}` (`reason_tag_key`, `ebt_names`, `worldstate_names`). |
| **`NoLonelyNegationRule`** | `META-EBT-LONELY-NEGATION` | Erkennt `EBT`-`post`-Verträge, die ausschließlich aus negativen `WorldState`-Zuständen (`expect=False` oder `None`) bestehen (`0pos/Kneg`). Ausnahme per `tags=["meta:negative-invariant"]` oder `tags={"meta:negative-invariant": True \| "Begründung"}` (`exempt_tag`). Mit `flag_ebt_expect_false=False` (Default) bleiben Red-Phase-Gegenproben (`EBT(..., expect=False)`) erlaubt; bei Opt-in `flag_ebt_expect_false=True` werden auch untaggte `EBT(..., expect=False)` gemeldet. |
| **`TagContractRule`** | `META-TAG-MISSING`, `META-TAG-INVALID-TYPE`, `META-TAG-DYNAMIC`, `META-TAG-MISSING-KEY`, `META-TAG-INVALID-VALUE`, `META-TAG-ORIGIN-MISMATCH` | Erzwingt statische `dict`-Tags auf `targets=("EBT", "RBT")` über `required_keys`, `allowed_values` und/oder `path_to_origin` (mit `origin_key="origin"`, `severity="error"`). Mindestens eine der drei Vorgaben ist Pflicht (`STATE-GUARD`). |

> [!NOTE]
> **Fehlerbehandlung & `STATE-GUARD`s:** Syntax- oder Token-Fehler im analysierten Code erzeugen in allen vier Regeln eine fatale Fallback-Diagnose mit `rule_id="E999"` und `severity="fatal"`. Ungültige Konstruktorparameter (z. B. `severity` außerhalb von `("error", "warning")`, kaputte Regex-Muster in `NoInlineSuppressionRule`, fehlende Zielvorgaben in `TagContractRule`, Nicht-`bool` für Bool-Flags oder bare Strings statt String-Sequenzen) werden sofort mit `TypeError`/`ValueError("STATE-GUARD: ...")` abgewiesen.

### 4.2 Deklarative Drittprojekt-Nutzung mit `AstLinter(SourceLinter([...]))`

Das folgende Beispiel bündelt alle vier Built-in Meta-Gate-Regeln in einem `SourceLinter`, leitet das erwartete `origin`-Tag aus dem Dateipfad ab und prüft eine Beispiel-Testdatei über `AstLinter`:

```python
from pathlib import Path
from qb_cubie import (
    AstLinter, NoCrossProductRule, NoInlineSuppressionRule,
    NoLonelyNegationRule, SourceLinter, TagContractRule,
)

target = Path("tests/unit/test_sample.py")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(
    "from qb_cubie import EBT, WorldState\n"
    "x = 1  # noqa: E501\n"
    "EBT(target=abs, pre=[WorldState(args=1), WorldState(args=2)],\n"
    "    post=[WorldState(returns=1), WorldState(returns=2)], tags={'origin': 'integration'})\n"
    "EBT(target=abs, pre=WorldState(args=1), post=WorldState(returns=-1, expect=False))\n",
    encoding="utf-8",
)
rules = [
    NoInlineSuppressionRule(), NoCrossProductRule(), NoLonelyNegationRule(),
    TagContractRule(
        required_keys=["origin"], allowed_values={"origin": ["unit", "integration"]},
        path_to_origin=lambda p: "unit" if "unit" in p.parts else None,
    ),
]
diags = AstLinter(SourceLinter(rules)).check(target)
print([(d.rule_id, d.line) for d in diags])
```

<details>
<summary>Ergebnis</summary>

```text
[('META-NO-INLINE-SUPPRESSION', 2), ('META-EBT-CROSS-PRODUCT', 3), ('META-EBT-LONELY-NEGATION', 5), ('META-TAG-ORIGIN-MISMATCH', 3), ('META-TAG-MISSING', 5)]
```
</details>

### 4.3 Mischbetrieb mit `CstLinter`

Wenn im Projekt bereits `qb-cubie[linters]` (`libcst`) installiert ist, akzeptiert `CstLinter` neben `CstRule`-Instanzen direkt auch beliebige `SourceRule`-Regeln in derselben `rules`-Liste. Ohne `libcst` bleibt `CstLinter` bewusst gesperrt — für reine Meta-Gate-Prüfungen ohne Extra-Abhängigkeiten nutze daher immer `SourceLinter`:

```python
import libcst as cst
from qb_cubie import CstLinter, CstRule, NoInlineSuppressionRule

class NoPassRule(CstRule):
    def visit_Pass(self, node: cst.Pass) -> None:
        self.add_diagnostic(node, rule_id="CST-NO-PASS", message="Kein pass erlaubt.")

mixed = CstLinter(rules=[NoPassRule(), NoInlineSuppressionRule()])
diagnostics = mixed.check("def stub():\n    pass  # noqa\n")
print([(d.rule_id, d.line) for d in diagnostics])
```

<details>
<summary>Ergebnis</summary>

```text
[('CST-NO-PASS', 2), ('META-NO-INLINE-SUPPRESSION', 2)]
```
</details>

---

## 5. Zentrale, symbolbezogene Ausnahmen mit `LintWaiver`

Wenn Inline-Kommentare wie `# noqa`, `# type: ignore` oder `# pylint: disable` per `NoInlineSuppressionRule` verboten sind, benötigen unvermeidbare Architektur-Grenzen (z. B. `BLE001` an IPC- oder Sandbox-Grenzen, `S102` in kontrollierten `exec`-Ausführern oder `B010` bei optionalen Laufzeit-Attributen) einen nachvollziehbaren, symbolgenauen Ausnahme-Mechanismus. Cubie bietet dafür **`LintWaiver`** direkt im `AstLinter` — rein auf Basis der Python-Standardbibliothek (`ast`/`pathlib`, ohne `libcst` oder Service-Kopplung).

### 5.1 API, `STATE-GUARD`s und Public Exports

`LintWaiver` und die Regelkonstante `STALE_WAIVER_RULE_ID = "CUBIE-WAIVER-STALE"` sind symmetrisch über alle öffentlichen Ebenen importierbar: `from qb_cubie import AstLinter, LintWaiver, STALE_WAIVER_RULE_ID` (sowie aus `qb_cubie.core`, `qb_cubie.core.linter`, `qb_cubie.core.linters` und `qb_cubie.core.linters.waivers`).

| Parameter / Feld | Typ & Default | Vertrag & `STATE-GUARD`-Validierung |
| :--- | :--- | :--- |
| `LintWaiver.path` | `str` *(akzeptiert `str \| Path`)* | Konkreter Dateipfad (intern als POSIX-`/` ohne führendes `./` normalisiert) oder `IN_MEMORY` für In-Memory-Strings. Glob-Wildcards (`*`, `?`, `[`, `]`), Verzeichnispfade (abschließendes `/`, `.`) sowie leere Strings werden mit `ValueError`/`TypeError("STATE-GUARD: ...")` abgelehnt. |
| `LintWaiver.rule_id` | `str` | Nicht-leere Regel-ID der zu unterdrückenden Diagnose (z. B. `"BLE001"`, `"S102"`, `"W0101"`). |
| `LintWaiver.reason` | `str` | Pflicht-Begründung als nicht-leerer String; erscheint in Stale-Diagnosen. |
| `LintWaiver.symbol` | `str \| None = None` | Exakter, punktgetrennter Python-Bezeichner (`func`, `Class.method`, `outer.inner`) oder `None` für **ausschließlich** Modulebene. Ungültige Identifier werden abgewiesen. |
| `LintWaiver.tool` | `str \| None = None` | Optionaler Linter-Name (case-insensitiver Vergleich gegen `LinterDiagnostic.linter_name`, z. B. `"Ruff"`, `"Pylint"`, `"Mypy"`); `None` gilt für alle Backends. |
| `AstLinter(..., waivers=None)` | `Sequence[LintWaiver] \| None = None` | Keyword-only; lehnt bare Strings, Nicht-`LintWaiver`-Einträge und **Duplikate** auf dem kanonischen Schlüssel `(canonical_path, rule_id, symbol, tool_casefold)` per `STATE-GUARD` ab. Bei `None`/leer entsteht kein AST-Overhead. |
| `AstLinter(..., check_stale_waivers=True)` | `bool = True` | Keyword-only, strikt `bool`. Meldet jeden ungenutzten Waiver als `CUBIE-WAIVER-STALE` (`severity="error"`); `False` schaltet die Stale-Prüfung für partielle Einzeldatei-Läufe ab. |
| `AstLinter(..., waiver_base_dir=None)` | `str \| Path \| None = None` | Keyword-only Basisverzeichnis zum Auflösen relativer Waiver-Pfade (Fallback: `Path.cwd()`). |

### 5.2 Exakte AST-Symbol-Auflösung, Pfad-Normalisierung und Stale-Prüfung

* **Exaktes qualifiziertes AST-Matching:** `AstLinter` bestimmt für jede Diagnose-Zeile über `ast.parse` die tiefste umschließende Definition (`def`, `async def`, `class` inkl. Dekoratoren) als qualifizierten Namen (`func`, `Class.method`, `outer.inner`). Ein Waiver auf `Class.method` wirkt niemals auf Geschwistermethoden oder Nachbarfunktionen; ein Waiver mit `symbol=None` greift strikt nur auf Modulebene (niemals innerhalb von Funktionen oder Methoden). Mehrere Treffer derselben Regel im selben Symbol werden durch einen einzelnen `LintWaiver` abgedeckt.
* **Fail-Closed bei Syntax- oder Lesefehlern:** Lässt sich eine Datei nicht lesen oder nicht per `ast.parse` parsen, greift kein Waiver (weder benannte Symbole noch `symbol=None`) — Diagnosen bleiben unverändert erhalten.
* **Pfad-Normalisierung & `IN_MEMORY`:** Relative Waiver-Pfade werden deterministisch gegen `waiver_base_dir` (Default: `Path.cwd()`) kanonisiert (`resolve()` + `os.path.normcase`), ohne Globbing. Backend-spezifische In-Memory-Pseudopfade (`"-"`, `"<string>"`, `"mock_module"`, `"IN_MEMORY"`) werden einheitlich auf `"IN_MEMORY"` (`IN_MEMORY_PATH`) abgebildet.
* **Deterministische Stale-Erkennung (`CUBIE-WAIVER-STALE`):** Bleibt bei `check_stale_waivers=True` ein konfigurierter `LintWaiver` ohne Treffer (z. B. nach Refactoring, Umbenennung oder Tippfehler im Pfad), erzeugt `AstLinter` eine reguläre `LinterDiagnostic` mit `rule_id="CUBIE-WAIVER-STALE"`, `linter_name="AstLinter"`, `severity="error"`, `node_type="WAIVER"` und `line=1`. Dadurch schlagen sowohl `assert diagnostics == []` als auch `EBT`-Verträge deterministisch fehl.

### 5.3 Ausführungsbeispiel: Symbol-Isolation und `CUBIE-WAIVER-STALE`

Das folgende Beispiel unterdrückt `BLE001` gezielt nur in `allowed`, meldet dieselbe Regel in der Nachbarfunktion `neighbor` weiterhin und weist den ungenutzten `S102`-Waiver als `CUBIE-WAIVER-STALE` aus:

```python
import tempfile
from pathlib import Path
from qb_cubie import AstLinter, LintWaiver, Ruff, STALE_WAIVER_RULE_ID

source = (
    "def allowed() -> int:\n    try:\n        return 1\n    except Exception:\n        return 0\n\n"
    "def neighbor() -> int:\n    try:\n        return 2\n    except Exception:\n        return 0\n"
)
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    probe = root / "app.py"
    probe.write_text(source, encoding="utf-8")
    waivers = [
        LintWaiver("app.py", "BLE001", "Boundary captures callback errors.", symbol="allowed", tool="Ruff"),
        LintWaiver("app.py", "S102", "Unused waiver triggers stale check.", symbol="allowed", tool="Ruff"),
    ]
    linter = AstLinter(
        Ruff(select=["BLE001", "S102"], isolated=True),
        waivers=waivers,
        waiver_base_dir=root,
    )
    diags = linter.check(probe)
    print([(d.rule_id, d.line, d.severity) for d in diags])
    assert STALE_WAIVER_RULE_ID in {d.rule_id for d in diags}
```

<details>
<summary>Ergebnis</summary>

```text
[('BLE001', 10, 'error'), ('CUBIE-WAIVER-STALE', 1, 'error')]
```
</details>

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
[↦ | Entwicklerdokumentation | ↤](../dev/README.md)  
[↦ | Core-Internals | ↤](../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | Arena-Management | ↤](./GUIDE_Arena-Management.md)  
[↦ | Verbindliche Vertragssemantik | ↤](./GUIDE_Contract-Semantics.md)  
[↦ | EBT-Nutzungsmuster | ↤](./GUIDE_EBT-Usage-Pattern.md)  
[↦ | Linter | ↤](./GUIDE_Linter.md)  
[↦ | RBT-Nutzungsmuster | ↤](./GUIDE_RBT-Usage-Pattern.md)  

</div>
<!-- /qb:frame -->
