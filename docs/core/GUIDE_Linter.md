<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Linter

![Cubie](../.assets/cubie-logo-written.png)

Das Linter-Modul orchestriert die statische Code-Analyse innerhalb des Cubie-Ökosystems. Es abstrahiert die Komplexität externer CLI-Tools (wie Pylint) und nativer Python-Syntaxbäume (CST) hinter einer einheitlichen, protokollbasierten Schnittstelle, um Diagnosen verschiedener Werkzeuge einheitlich auszuwerten. Die Analyse bietet keine OS-Sicherheitsgrenze und keinen allgemeinen Korrektheitsnachweis. Bekannte Einschränkungen beschreibt die [Vertragssemantik](GUIDE_Contract-Semantics.md).

Die Analysewerkzeuge sind optional: `python -m pip install 'qb-cubie[linters]'` installiert LibCST, MyPy und Pylint. Der optionale `Ruff`-Adapter ist bewusst **nicht** im Extra `qb-cubie[linters]` enthalten und wird bei Bedarf separat installiert (z. B. `uv add ruff` oder `uv pip install ruff`). Der Paketimport funktioniert auch ohne installierte Linter; beim Aufruf eines fehlenden Werkzeugs erscheint ein gezielter Installationshinweis. Eigene ausführbare Dateien lassen sich über `QB_CUBIE_MYPY_PATH`, `QB_CUBIE_PYLINT_PATH` und `QB_CUBIE_RUFF_PATH` angeben. Für die Repository-Entwicklung installiert `uv sync --locked --group dev` alle Werkzeuge (inklusive Ruff) aus der Lockdatei.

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

Pylints `--ignore-paths`, MyPys `--exclude` und Ruffs `--extend-exclude` sind reine Dateifilter und keine OS-Sicherheitsgrenze.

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

### 1.4 Rule-Management: Regeln deaktivieren

Oft ist es nötig, kontextbezogen Regeln abzuschalten (z. B. die Docstring-Pflicht in simplen Test-Skripten). Der `Pylint`-Worker nimmt hierfür eine `disable`-Liste im Konstruktor entgegen, was sich nahtlos in die entsprechenden CLI-Flags übersetzt.

```python
from qb_cubie import AstLinter, Pylint

# Schaltet C0114 (Missing module docstring) und C0116 (Missing function docstring) ab
relaxed_pylint = Pylint(disable=["C0114", "C0116"])
diagnostics = AstLinter(relaxed_pylint).check("X_VAL = 1\n")
print(diagnostics)
```

<details>
<summary>Ergebnis</summary>

```text
[]
```
</details>

### 1.5 Typprüfung und Dead-Code-Erkennung mit `MyPy`

Der `MyPy`-Adapter bietet neben `executable` und `excludes` gezielte Keyword-Optionen für typische Strenge- und IDE-Paritätsprüfungen (z. B. unerreichbarer Code in `tests/`-Scopes):

| Option | Typ & Default | Wirkung im MyPy-Aufruf |
| :--- | :--- | :--- |
| `strict` | `bool = False` | Fügt `--strict` hinzu. |
| `warn_unreachable` | `bool = False` | Fügt `--warn-unreachable` hinzu (erkennt unerreichbare Zweige). |
| `check_untyped_defs` | `bool = False` | Fügt `--check-untyped-defs` hinzu (prüft auch untypisierte Funktionsrümpfe). |
| `config_file` | `str \| Path \| None = None` | Fügt `--config-file <pfad>` hinzu. |
| `extra_args` | `Sequence[str] \| None = None` | Hängt zusätzliche CLI-Flags **am Ende** (nach Standard-Flags und `--exclude`) an, sodass gezielte Überschreibungen möglich bleiben. |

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
