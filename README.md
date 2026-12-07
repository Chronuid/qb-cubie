<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-banner.png" -->
<div align="center">

# qb-cubie: Quality-Bench

![Cubie](./docs/.assets/cubie-banner.png)

**`qb-cubie` bietet einfache Teststrukturen und Datei-Workflows auf Basis von pytest.**  
Ein strukturiertes Vertrags-, Isolations-, Meta-Gate- und Living-Docs-Toolkit für Python.  

Liefert deklarative Verhaltensverträge (`EBT`),  
isolierte Datei- und Venv-Arenen (`TempFS`, `PyVenv`),  
einheitliche Linter-/Meta-Gates (`AstLinter`, `SourceLinter`),  
Absicherung für Code-Beispiele in den Docs (`DocEnsurance`),  
strukturierte Reviews (`RBT`), TGD und Kekse.


**Dieses Projekt ist experimentell und in einer frühen Entwicklungs-Phase.**  

[♬ | ~5 min Audio-Explainer: qb-cubie in a nutshell | ♬](https://drive.google.com/file/d/1bWMdaL7GuwzV5O6MR5-r2H_4JzhN4ZgE/view?usp=sharing) 

<details>
<summary>Transkript</summary>

Welcome to your quality engineering workbench! `qb-cubie`.

If you write Python for a living, care about software quality, or spend your days pairing with AI coding agents, you know that quiet sense of relief when a test suite finishes, and every single check turns green. It feels good. You ship, you move on, and you trust the signal. Until, every now and then, you discover that the green checkmark was only telling part of the story.

Now, if you already rely on `pytest`, your first instinct is completely fair: why bring another tool onto the bench?

Let us be honest right from the start.

If you are writing quick unit tests with one to three lines of `assert` statements, stick to pure `pytest`. It is faster, shorter, and carries far less ceremony than an `EBT` contract. We do that too. `qb-cubie` is not here to replace `pytest`, but to assist with specific challenges and to provide thinking structures.

We start at the code level with Example-Based Testing, or `EBT`. Instead of writing repetitive setup loops, manually wiring temporary folders, and chaining fragile `assert` statements, an `EBT` contract separates your test into three clear, declarative parts:
- A function you want to target!
- A starting world state called `pre`!
- And a resulting world state called `post`!

If you enjoy computer science, you will recognize the shape of a classic Hoare triple—precondition, execution, postcondition. In `qb-cubie`, it is used as a practical structural analogy! You declare the inputs in `pre`, point to your target function, and specify the expected return in `post`.

That declarative contract really comes alive when you pair it with an execution arena. `qb-cubie` gives you two main arenas: `TempFS` and `PyVenv`. When you attach `TempFS` to a contract, `qb-cubie` spawns a fresh child process inside a temporary directory, copies in only the files declared in your `pre` state, runs your function, compares the generated files against your `post` state, and finally cleans the whole workspace up. Only the temporary directory in the arena gets touched. And when you need even more, `PyVenv` provisions a dedicated virtual environment for the run. Still, it is worth being completely transparent about the boundary here: both arenas run with the operating system permissions of the calling user. Our current arenas give you rock-solid hygiene isolation for trusted code, not a hardened security sandbox for running untrusted or malicious scripts yet.

Beyond `EBT` contracts, the real backbone of `qb-cubie` is how it connects multiple layers together. On the static side, `AstLinter` orchestrates Ruff, MyPy, and Pylint behind one unified protocol, and it can even inspect raw code strings directly in memory before an AI agent writes a single file to disk. Cubie also provides built-in meta-gates as well as building blocks for meta-gates to deterministically write and enforce rules and laws.

Then there is `DocEnsurance`—with an E—for your documentation. It extracts Python blocks straight from your Markdown files, runs them inside an arena, and checks whether their actual outputs match what your guide promises.

Of course, great tools only go as far as they are utilized, and their impact is only as deep as the workflow around them integrates them. That is where `qb-cubie`'s optional methodology, Test-Guided Development, or `TGD`, steps in. Its core idea comes straight from Karl Popper's fallibilism: a test is never an infallible dogma but a provisionally accepted falsification hypothesis. Quality Assurance makes mistakes too. Because both production code and tests are fallible, `TGD` treats the development process pragmatically as a modular toolkit of operational roles, rather than a rigid assembly line. You can use and adapt it exactly as the specific situation requires.

At the heart of `TGD` sits a three-node core: Phase Red, Phase Green, and Green Audit. In Phase Red, you sharpen your requirements into failing contracts and freeze the test files. In Phase Green, you implement the solution while the test suite stays strictly off-limits. And if something uncovers a contradiction in a test, you do not quietly fudge the assertion—you escalate cleanly through Green Audit, a controlled backdoor.

Flanking that core on demand are two optional support nodes: Analysis and Hypothesis—Analysis to measure the current system, and Hypothesis to formalize the ideas. Running across every node and perfecting the cycle is Living Docs, documenting the facts and keeping them up to date. Because each node is self-contained and tool-agnostic, you can use them as modular blocks just as you need them.

And you never have to adopt everything at once. Every technical module works independently: with or without `TGD`, without or with `EBT`, and so on—just as you desire.

To try it today, just run `uv pip install qb-cubie`, pick a single blind spot and cover it with `EBT`—or maybe run `DocEnsurance` on your README, alongside all of your docs. Use good old `pytest` and give your workbench the extra pair of eyes it deserves when the stakes get higher.

</details>

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](./README.md) • [QA-Handbuch](./docs/GUIDE_Quality-Assurance.md) • [DocEnsurance](./docs/services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->




## Installation

```bash
uv pip install qb-cubie
```


Voraussetzung ist Python ≥ 3.13. Der öffentliche Distributionsname lautet `qb-cubie`, der Python-Importname `qb_cubie` (ältere Importe aus `cubie` müssen auf `qb_cubie` umgestellt werden). Alle Bausteine lassen sich einzeln in bestehenden `pytest`-Projekten einsetzen — **ohne** einen TGD-Prozess oder `DocFrame` übernehmen zu müssen.


Für Windows-Systeme steht zusätzlich der [Quick-Start unter Windows](./docs/GUIDE_Quick-Start-on-Windows.md) bereit – mit Schritt-für-Schritt-Anleitung für `winget` und `uv`, PyCharm-Einrichtung, PowerShell-Troubleshooting sowie Hinweisen zu Windows-Internals und Cubie-Arenen.

---


## Einstieg

### 1. Minimal-Beispiel für das Struktur-Verständnis

Ein einfacher `EBT`-Vertrag verknüpft Ziel-Funktion (`target`), Eingaben (`pre`) und erwarteten Rückgabewert (`post`):

```python
from qb_cubie import EBT, WorldState


def your_function(input_a, input_b):
    result = input_a * (100 + input_b) // 100
    return result


def test_your_function():
    result = EBT(
        target=your_function,
        pre=WorldState(args=(100, 19)),
        post=WorldState(returns=119),
    ).run()
    return result.evaluation


if __name__ == "__main__":
    print(test_your_function())
```

<details>
<summary>Ergebnis</summary>

```text
True
```
</details>

### 2. Isolierter Datei-Vertrag (`EBT` + `TempFS`)

`TempFS` führt das Target in einem frischen Kindprozess mit temporärem Arbeitsverzeichnis aus, lässt das Host-`cwd` unberührt und prüft erzeugte Dateien vor dem Aufräumen über `post.fs`:

```python
from pathlib import Path
from qb_cubie import EBT, TempFS, WorldState


def write_summary(name: str) -> str:
    Path("summary.txt").write_text(f"ok:{name}", encoding="utf-8")
    return f"ok:{name}"


trace = EBT(
    target=write_summary,
    arena=TempFS(timeout=5),
    pre=WorldState(args="cubie"),
    post=WorldState(
        returns="ok:cubie",
        fs={"summary.txt": lambda p: p.read_text(encoding="utf-8") == "ok:cubie"},
    ),
).run()


print(f"Bestanden: {trace.evaluation} | Host-System verunreinigt: {Path('summary.txt').exists()}")
```

<details>
<summary>Ergebnis</summary>

```text
Bestanden: True | Host-System verunreinigt: False
```
</details>

### 3. Sofortiges Meta-Gate mit der Standardbibliothek (`AstLinter` + `SourceLinter`)

Ohne zusätzliche Linter-Abhängigkeiten (`libcst` nicht nötig) prüft `SourceLinter` mit den eingebauten Regeln z. B. auf stille Inline-Suppressions (`NoInlineSuppressionRule`):

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from qb_cubie import AstLinter, NoInlineSuppressionRule, SourceLinter

gate = AstLinter(SourceLinter([NoInlineSuppressionRule()]))
with TemporaryDirectory() as tmp:
    sample = Path(tmp) / "example.py"
    sample.write_text("x: int = 'bad'  # type: ignore\n", encoding="utf-8")
    print([(Path(d.file_path).name, d.rule_id) for d in gate.check(sample)])
```

<details>
<summary>Ergebnis</summary>

```text
[('example.py', 'META-NO-INLINE-SUPPRESSION')]
```
</details>

**Weiterführend nach Bedarf:**  
* [EBT-Nutzungsmuster](./docs/core/GUIDE_EBT-Usage-Pattern.md) • [Arena-Management](./docs/core/GUIDE_Arena-Management.md) • [Linter & Meta-Gates](./docs/core/GUIDE_Linter.md)  
* [DocEnsurance](./docs/services/GUIDE_DocEnsurance.md) *(lazy über `from qb_cubie import DocEnsurance`)* 
* optionaler Prozess-Leitfaden: [Test-Guided Development (TGD)](./docs/GUIDE_TGD.md).

---

## Positionierung: Wofür `qb-cubie` stark ist — und wann `pytest` pur genügt

`qb-cubie` versteht sich sachlich als **strukturiertes Vertrags-, Isolations-, Meta-Gate- und Living-Docs-Toolkit** und **nicht** als pauschaler Ersatz für klassische `pytest`-Assertions. Solange keine kontrollierte A/B-Studie mit identischem Prozess-Rahmen eine isolierte Überlegenheit reiner `EBT`-Verträge gegenüber idiomatischem `pytest` belegt, gilt eine nüchterne Aufgabenteilung:

| Anwendungsfall | Empfohlenes Werkzeug | Einordnung |
| :--- | :--- | :--- |
| **Datei- & Umgebungs-Isolation** (`cwd`, Kindprozess, Timeouts, geklonte Venvs, FS-Diffs) | `EBT` + `TempFS` / `PyVenv` | Spart fehleranfällige manuelle `subprocess`-/Cleanup-Fixtures; Host-`cwd` bleibt unverändert. |
| **Statische Analyse & Test-Meta-Gates** (Inline-Suppressions, Kreuzprodukte, Tag-Verträge) | `AstLinter` + `SourceLinter` / `Ruff` / `MyPy` / `Pylint` | Einheitliche Diagnosen für `src/` und `tests/`; die 4 Built-in-Regeln laufen ohne Extra-Dependencies. |
| **Maschinenlesbare Prüf- & Audit-Spuren** | `RunTrace`, `ReviewTrace` | Versioniertes JSON-Schema (`schema_version: 1`) für automatisierte QA- und Agenten-Pipelines. |
| **Ausführbare Markdown-Dokumentation** | `DocEnsurance` (`from qb_cubie import DocEnsurance`) | Führt Code-Beispiele isoliert in `TempFS` aus und prüft ihre `<details>`-Ausgaben gegen Drift. |
| **Einfache Funktions-Unit-Tests** (1–3 `assert`-Zeilen) | **`pytest` pur** (+ `@pytest.mark.parametrize`) | `EBT` erzeugt hier unnötigen Boilerplate und bietet keine paarweise `pre[i] -> post[i]`-Zuordnung. |

---

## Kernbausteine im Überblick

### Example-Based Testing (`EBT`)

`WorldState` beschreibt Eingaben (`pre`) und erwartete Rückgaben, Exceptions oder Dateizustände (`post`). Standardmäßig wirkt `pre` als Allquantor (`"all"`) und `post` als Existenzquantor (`"exists"`); neben festen Werten lassen sich Typen, Unions, Regex-Muster und Prädikate prüfen.

→ Details & Quantoren-Semantik: [Contract-Semantics](./docs/core/GUIDE_Contract-Semantics.md) • [EBT-Nutzungsmuster](./docs/core/GUIDE_EBT-Usage-Pattern.md)

### Datei-Workflows & Arenen (`TempFS`, `PyVenv`)

Für `fs`-Prüfungen kapseln `TempFS` (temporäres Verzeichnis) und `PyVenv` (kopierte virtuelle Umgebung) den Lauf in einem Kindprozess mit den Rechten des aufrufenden Benutzers (keine OS-Sandbox für nicht vertrauenswürdigen Code).

→ Details & Pfadgrenzen: [Arena-Management](./docs/core/GUIDE_Arena-Management.md)

### Review-Based Testing (`RBT`)

`RBT` verbindet formale Testläufe mit menschlichen (`HumanReviewer`) oder automatisierten Prüfschritten (`HeadlessReviewer`):

```python
from qb_cubie import HeadlessReviewer, RBT


review = RBT(
    target="auth_module.py",
    check="Werden Passwörter im Klartext geloggt?",
    reviewer=HeadlessReviewer(answer=True),
).run()


print(f"{review.target}: {review.passed}")
```

<details>
<summary>Ergebnis</summary>

```text
auth_module.py: True
```
</details>

Ohne expliziten `reviewer` fragt `HeadlessReviewer` interaktiv am Terminal nach (`pytest -s`).

---

## Installation von Extras, Lizenz & Status


* qb-cubie steht unter der [MIT-Lizenz](./LICENSE), Copyright © 2026 Dominick Wirzba. Lizenztext, SPDX-Kennung `MIT` und Autor werden in Quelldistribution und Wheel mitgeliefert.

* Die Analysewerkzeuge LibCST, MyPy und Pylint sind über das Extra `linters` erhältlich. Für eine lokale Installation mit diesen Werkzeugen:
    ```bash
    .venv/bin/python -m pip install -e '.[linters]' pytest
    ```

* Der optionale `Ruff`-Adapter (`from qb_cubie import Ruff`) ist bewusst **nicht** im Core-Wheel oder im Extra `linters` enthalten und wird bei Bedarf separat installiert (z. B. `pip install ruff`, `uv pip install ruff` oder `uv add ruff`; siehe [Linter-Handbuch](./docs/core/GUIDE_Linter.md)).

* Der Laufzeitkern benötigt `cloudpickle` für TempFS und Serialisierung, `msgspec` für den Standardcodec von PyVenv, `loky` für parallele Auswertungen mit dynamischen Prädikaten und `packaging` für Anforderungsprüfungen.  
Pytest wird vom aufrufenden Testprojekt bereitgestellt; der Paketimport und direkte `.run()`-Aufrufe benötigen es nicht.


---

## Bekannte Fehler und Einschränkungen

Offene Bugs, dokumentierte Einschränkungen sowie plattformspezifische Hinweise (einschließlich des aktuellen Windows-CI-Status) werden zentral in [`KNOWN_ISSUES.md`](./KNOWN_ISSUES.md) gepflegt. Hinweise zum Erfassen neuer Bugs stehen im [DEV-GUIDE: Bugs dokumentieren](./docs/dev/DEV-GUIDE_Write-down-the-bugs.md).

Für den historischen Prüfstand siehe außerdem [CI_PLATFORM_STATUS.md](./CI_PLATFORM_STATUS.md).

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](./docs/.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](./docs/GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](./docs/GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](./docs/GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](./docs/GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](./docs/GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](./docs/GUIDE_TGD.md)  

[↦ | Service-Core | ↤](./docs/services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](./docs/services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](./docs/services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](./docs/README.md)  
[↦ | Core-Dokumentation | ↤](./docs/core/README.md)  
[↦ | Entwicklerdokumentation | ↤](./docs/dev/README.md)  
[↦ | Core-Internals | ↤](./docs/dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](./docs/misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](./docs/feature-drafts/virtualization/README.md)  

</div>
<!-- /qb:frame -->
