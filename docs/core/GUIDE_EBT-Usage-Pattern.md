<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# EBT-Nutzungsmuster

![Cubie](../.assets/cubie-logo-written.png)

Die Beispiele zeigen die vorhandene API. Die [zentrale Semantikreferenz](GUIDE_Contract-Semantics.md) definiert alle Felder, Vergleichsregeln und bekannten Fehler. Verwende explizite, nichtleere Verträge. Eine EBT-Instanz kann nacheinander mehrfach ausgeführt werden; jeder Lauf erzeugt eine eigene Ergebnis-Momentaufnahme. Die folgenden Python-Blöcke sind vollständige pytest-Beispiele.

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

## Konkrete Ein-/Ausgabepaare

Zusammengehörige Wertepaare werden durch getrennte Verträge geprüft. `pytest.mark.parametrize` erzeugt dafür einen eigenen Testfall pro Paar:

```python
import pytest
from qb_cubie import EBT, WorldState


def double(value):
    return value * 2


@pytest.mark.parametrize("value, expected", [(1, 2), (2, 4), (-1, -2)])
def test_double(value, expected):
    EBT(
        target=double,
        pre=WorldState(args=value),
        post=WorldState(returns=expected),
    ).run()


if __name__ == "__main__":
    for val, exp in [(1, 2), (2, 4), (-1, -2)]:
        test_double(val, exp)
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

`args=[1, 2]` bedeutet zwei Positionsargumente. Eine Liste als einzelnes Argument wird mit `args=([1, 2],)` übergeben. `kwargs={"value": 1}` übergibt ein Schlüsselwortargument. `target=double` übergibt die Funktion; `target=double(...)` würde sie bereits vor dem Testlauf ausführen.

## Mehrere Eingänge, ein gemeinsames Muster

Mehrere Eingänge in `pre` prüfen gemeinsam dasselbe erwartete Muster in `post` (hier im ersten Schritt der Session `ebt_normalize`):

```python session=ebt_normalize
from qb_cubie import EBT, WorldState


def normalize(text):
    return text.strip().lower()


def test_normalize():
    EBT(
        target=normalize,
        pre=[
            WorldState(args=" TEXT "),
            WorldState(args="text"),
            WorldState(args="TeXt"),
        ],
        post=WorldState(returns="text"),
    ).run()


if __name__ == "__main__":
    test_normalize()
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Jeder dieser drei Eingänge wird einmal ausgeführt. Ohne Arena laufen die Aufrufe im aufrufenden Prozess und teilen dessen Zustand. Diese Liste begründet keine Aussage über alle anderen Strings.

## Parallelität begrenzen

Mit `multiprocessing=True` und `max_workers` wird die Anzahl paralleler Worker für dieselbe `normalize`-Funktion aus Schritt 1 begrenzt:

```python session=ebt_normalize
def test_normalize_parallel():
    EBT(
        target=normalize,
        pre=[WorldState(args=text) for text in [" TEXT ", "text", "TeXt"]],
        post=WorldState(returns=lambda value: value == "text"),
        multiprocessing=True,
        max_workers=2,
    ).run()


if __name__ == "__main__":
    test_normalize_parallel()
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Pickle und Loky verwenden hier höchstens zwei Worker, zusätzlich begrenzt durch die gemeldeten CPUs und die Anzahl der Eingänge. Ohne `max_workers` oder mit `None` gelten nur CPU- und Aufgabengrenze. `max_workers` muss eine positive Ganzzahl sein; `True` und `False` sind nicht zulässig. Bei unbekannter CPU-Zahl wird ein Worker verwendet. Ein Worker führt die Aufgaben weiterhin im Kindprozess aus. Die Grenze gilt je EBT-Instanz; bei pytest-xdist können mehrere solcher Pools gleichzeitig laufen. Bei `multiprocessing=False` wird kein Pool angelegt.

Target-Ausnahmen werden ohne Backendwechsel weitergegeben. Nur geeignete
Infrastrukturfehler erlauben einen Fallback auf ein weiteres geeignetes Backend.
Dabei kann die **gesamte Eingangsliste erneut laufen**, einschließlich bereits
ausgeführter Aufgaben. Die Warnung weist auf mögliche doppelte Seiteneffekte hin;
Datei-, Netzwerk- und Datenbankoperationen werden nicht zurückgerollt. Das
Workerlimit gilt auch im Ersatzbackend. Fehler beim Aufräumen oder bei der
Konfiguration lösen keine Wiederholung aus. Die genaue Fehlerklassifikation und
den Vertrag für eigene Backends beschreibt das
[Multiprocessing-Handbuch](../dev/core/DEV-GUIDE_2-4_Multiprocessors.md#fehlerherkunft-und-wiederholungssemantik).

## Erlaubte Alternativen und verbotene Ergebnisse

Für mehrere erlaubte Ergebnis-Alternativen (wie `"OK"` **oder** `"WARN"`) nutzt `post` standardmäßig den reinen Existenzquantor (`"exists"`, ODER-Verknüpfung). Soll dagegen ein positives Zielmuster mit einem expliziten Verbot (`WorldState(..., expect=False)`) kombiniert werden, müssen beide Bedingungen gleichzeitig gelten und werden deshalb in `post={"quantor": "all", "states": [...]}` (Allquantor, UND-Verknüpfung) gebündelt:

```python
from qb_cubie import EBT, WorldState


def choose_status():
    return "OK"


def test_status():
    # 1. Standard post="exists" (ODER): Mindestens eine erlaubte Alternative passt
    EBT(
        target=choose_status,
        post=[WorldState(returns="OK"), WorldState(returns="WARN")],
    ).run()

    # 2. Explizites post="all" (UND): Muss ein String sein UND darf nicht "ERROR" sein
    EBT(
        target=choose_status,
        post={
            "quantor": "all",
            "states": [
                WorldState(returns=str),
                WorldState(returns="ERROR", expect=False),
            ],
        },
    ).run()


if __name__ == "__main__":
    test_status()
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Im Standard-Modus (`post_quantor="exists"`) sind ausschließlich positive Zielmuster (`expect=True`) zulässig; ein `WorldState(..., expect=False)` unter `post="exists"` oder in `pre` wird vor der Target-Ausführung durch einen `STATE-GUARD` (`ValueError`) abgewiesen. Unter `post={"quantor": "all", ...}` sollte jedes Verbot (`expect=False`) mit mindestens einem positiven Soll-Muster (`expect=True`) verankert werden, damit nicht beliebige falsche Typen (wie `None`) durch einen *Vacuous Pass* bestehen.

Bei mehreren `pre`- und `post`-Einträgen gilt dieselbe gesamte Zielmenge für jeden Eingang. Ein gemeinsames `post` für die Werte `2` und `4` erlaubt auch eine Vertauschung. Es entsteht keine Zuordnung nach Listenposition.

Das gleiche Prinzip kann einen beobachteten Würfelwert über `post={"quantor": "all", "states": [WorldState(returns=int), WorldState(returns=lambda v: 1 <= v <= 6)]}` (oder sechs positive Alternativen `1` bis `6` unter `post="exists"`) auf den Bereich `1` bis `6` beschränken. Eine konstante Rückgabe innerhalb dieses Bereichs besteht ebenfalls. Alle möglichen Ergebnisse, Zufälligkeit und Verteilung sind damit nicht geprüft.

`EBT(expect=False)` negiert dagegen das fertige Gesamtergebnis auf Vertragsebene (`expect` akzeptiert auf `WorldState` und `EBT` strikt nur `bool`). Es prüft keine erwartete Exception; Target-Ausnahmen propagieren weiterhin.

## Explizite Quantor-Deklaration (`all` und `exists`)

Standardmäßig verwendet `pre` den reinen Allquantor (`"all"`, alle Eingänge müssen bestehen) und `post` den reinen Existenzquantor (`"exists"`, mindestens ein Zielmuster muss zutreffen). Über ein Wrapper-Dictionary `{"quantor": "all" | "exists", "states": ...}` lässt sich diese Quantor-Semantik explizit festlegen – sowohl für eine Liste von `WorldState`-Objekten als auch für einen einzelnen `WorldState`.

Mit `post={"quantor": "all", ...}` müssen **alle** deklarierten Ziel-Bedingungen gleichzeitig erfüllt sein (UND-Verknüpfung); positive Zustände (`expect=True`) müssen zutreffen und eingestreute Verbote (`expect=False`) dürfen nicht zutreffen:

```python
from qb_cubie import EBT, WorldState


def normalize(text):
    return text.strip().lower()


trace = EBT(
    target=normalize,
    pre={"quantor": "all", "states": [WorldState(args="  Cubie  "), WorldState(args="CUBIE")]},
    post={
        "quantor": "all",
        "states": [
            WorldState(returns=str),
            WorldState(returns=lambda value: value.startswith("cu")),
            WorldState(returns=lambda value: len(value) == 5),
        ],
    },
    tags={"meta:cross-product-reason": "Prüft zwei Eingänge gegen konjunktive Post-Prädikate."},
).run()
print(f"OK | pre={trace.pre_quantor} | post={trace.post_quantor}")
```

<details>
<summary>Ergebnis</summary>

```text
OK | pre=all | post=all
```
</details>

Umgekehrt besteht ein Vertrag mit `pre={"quantor": "exists", ...}`, sobald **mindestens ein** Eingang die Nachbedingung erfüllt:

```python
from qb_cubie import EBT, WorldState


def check_route(route):
    return "ok" if route == "/health" else "down"


trace = EBT(
    target=check_route,
    pre={
        "quantor": "exists",
        "states": [WorldState(args="/primary"), WorldState(args="/health")],
    },
    post={"quantor": "exists", "states": WorldState(returns="ok")},
).run()
print(f"OK | pre={trace.pre_quantor} | post={trace.post_quantor}")
```

<details>
<summary>Ergebnis</summary>

```text
OK | pre=exists | post=exists
```
</details>

Das Wrapper-Dictionary akzeptiert ausschließlich die Schlüssel `"quantor"` (`"all"` oder `"exists"`) und `"states"` (ein einzelner `WorldState` oder eine nichtleere Liste von `WorldState`-Objekten). Ungültige Schlüssel, unbekannte Quantoren, leere `"states"`-Listen, nicht-boolesche `expect`-Werte (`TypeError`) sowie `WorldState(..., expect=False)` in `pre` oder unter `post="exists"` (`ValueError`) lehnt der `STATE-GUARD` vor jeder Target-Ausführung ab. Bei wiederholten `.run()`-Aufrufen auf derselben `EBT`-Instanz bleiben explizit deklarierte Quantoren erhalten, bis `case.pre` oder `case.post` ohne Dict-Wrapper neu zugewiesen wird (Reset auf `pre="all"` bzw. `post="exists"`). Die wirksamen Quantoren werden als `pre_quantor` und `post_quantor` im `RunTrace` sowie im JSON-Bericht des `JsonReporter` gespeichert.

## Rückgabemuster

Strukturierte Rückgaben lassen sich deklarativ mit regulären Ausdrücken, Typen und `None` prüfen:

```python
import re
from typing import Any
from qb_cubie import EBT, WorldState


def payload():
    return {"task_id": "REQ-1234", "duration": 0.5, "next_page": None, "metadata": {}}


EBT(
    target=payload,
    post=WorldState(returns={
        "task_id": re.compile(r"^REQ-\d{4}$"),
        "duration": float,
        "next_page": str | None,
        "metadata": Any,
    }),
).run()
print("Payload-Vertrag OK")
```

<details>
<summary>Ergebnis</summary>

```text
Payload-Vertrag OK
```
</details>

Dictionary-Schlüssel müssen exakt übereinstimmen. Reguläre Ausdrücke verwenden `match(str(actual))`, Typmuster `isinstance`. Listen und Tupel werden rekursiv nach Position verglichen und dabei als austauschbar behandelt.

Für Funktionen ohne Rückgabewert unterscheidet EBT strikt zwischen einer erwarteten `None`-Rückgabe (`returns=None`) und einer vollständig deaktivierten Rückgabeprüfung (ausgelassenes `returns` oder `returns=qb_cubie.UNSPECIFIED`):

```python
from qb_cubie import EBT, WorldState

EBT(
    target=lambda: None,
    post=WorldState(returns=None),
).run()
print("None-Vertrag OK")
```

<details>
<summary>Ergebnis</summary>

```text
None-Vertrag OK
```
</details>

Diese Post-Prädikate werden beim normalen Arena-Lauf im Elternprozess ausgewertet und erfordern für sich keinen Cloudpickle-Codec.

## Dateitransformation mit expliziter Arena

Für Datei-Workflows hydriert `TempFS()` deklarierte Quelldateien in einen isolierten Workspace und vergleicht das Ergebnis:

```python
from pathlib import Path
from qb_cubie import EBT, TempFS, WorldState


def uppercase_file():
    text = Path("input.txt").read_text(encoding="utf-8")
    Path("output.txt").write_text(text.upper(), encoding="utf-8")


def test_uppercase_file(tmp_path):
    source = tmp_path / "source.txt"
    expected = tmp_path / "expected.txt"
    source.write_text("hallo", encoding="utf-8")
    expected.write_text("HALLO", encoding="utf-8")

    EBT(
        target=uppercase_file,
        arena=TempFS(),
        pre=WorldState(fs={"input.txt": str(source)}),
        post=WorldState(fs={"output.txt": str(expected)}),
    ).run()


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp_dir:
        test_uppercase_file(Path(tmp_dir))
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Das Mapping lautet `{relativer_Zielpfad: Hostquelle}`. `pre.fs` kopiert Quellen, `post.fs` vergleicht die angegebenen Pfade. Andere Dateien im Workspace sind in diesem Beispiel nicht Teil der Erwartung. Für einen Vergleich aller Dateien kann `post.fs={".": "fixtures/post"}` mit einem vorhandenen Referenzverzeichnis verwendet werden. Leere Unterverzeichnisse werden rekursiv nicht mitverglichen.

Alternativ sind Sammlungen wie `fs={"fixtures/input.txt"}` erlaubt; sie kopieren hier nach `input.txt`. Ein einzelner String wie `fs="fixtures/input.txt"` wird nicht unterstützt. Gleichnamige Quellen können bei der Normalisierung kollidieren; verwende explizite Mappings. Absolute Zielpfade und `..` werden nicht abgefangen und können außerhalb des Workspace schreiben.

## Dateiinhalte mit einem Prädikat prüfen

Anstelle einer statischen Referenzdatei kann `post.fs` eine Prüffunktion übergeben werden:

```python
import json
from pathlib import Path
from qb_cubie import EBT, TempFS, WorldState


def create_report():
    Path("report.json").write_text(json.dumps({"duration": 0.5}), encoding="utf-8")


def valid_report(path: Path) -> bool:
    return path.is_file() and isinstance(
        json.loads(path.read_text(encoding="utf-8")).get("duration"), float
    )


def test_report():
    EBT(
        target=create_report,
        arena=TempFS(),
        post=WorldState(fs={"report.json": valid_report}),
    ).run()


if __name__ == "__main__":
    test_report()
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Das Prädikat erhält einen `Path` im noch bestehenden Workspace. Nach dem Vergleich wird die Arena aufgeräumt. `returns` prüft den Python-Rückgabewert; Konsolenausgaben sind kein `WorldState`-Feld.

## Erwartete Ausnahmen und persistente Berichte

Mit `ExceptionExpectation` und `JsonReporter` lassen sich erwartete Fehler dokumentieren und als JSON-Bericht sichern:

```python
import json
from qb_cubie import EBT, ExceptionExpectation, JsonReporter, PytestReporter, WorldState


def reject_order():
    raise ValueError("invalid order: 17")


def test_rejected_order(tmp_path):
    report_path = tmp_path / "acceptance.json"
    result = EBT(
        target=reject_order,
        post=WorldState(
            raises=ExceptionExpectation(ValueError, match=r"^invalid order: \d+$"),
        ),
        reporter=JsonReporter(report_path),
    ).run()
    PytestReporter().report(result)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["schema_version"] == 1
    assert report["evaluation"] is True


if __name__ == "__main__":
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp_dir:
        test_rejected_order(Path(tmp_dir))
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Typ und Meldung der Ausnahme müssen passen. `returns` und `raises` im selben
Post-Zustand sind ungültig; alternative normale Rückgaben und Exceptions werden
als getrennte Post-Zustände angegeben. `fs` darf mit einer Ausnahmeerwartung
kombiniert werden. Infrastrukturfehler bleiben Ausführungsabbrüche.

`JsonReporter` schreibt auch fehlgeschlagene abgeschlossene Läufe und erhebt
selbst keine Assertion. Deshalb erfolgt die pytest-Abnahme im Beispiel nach der
Persistierung. Bereits ermittelte Diffs können auch nach Arena-Teardown gespeichert
werden. Getrennte Berichtspfade bewahren unterschiedliche Läufe. Details zum
Format und zu entfernten Exceptions stehen in der
[Vertragsreferenz](GUIDE_Contract-Semantics.md).

## Virtuelle Umgebungen

Für ein vorhandenes, eigens vorbereitetes Basis-Environment kann `arena=PyVenv("tests/.arenas/qa_env")` verwendet werden. Die Umgebung muss zur Maschine passen und wird lokal provisioniert. `PyVenv` prüft die Codec-Abhängigkeiten ohne Installation; fehlende Pakete müssen vorher ausdrücklich mit dem `ArenaBuilder` installiert werden. Das [Arena-Handbuch](GUIDE_Arena-Management.md#provisionierung-der-testbasen) beschreibt den Vorbereitungsschritt für die Repository-Tests.

Eine erwartete Umgebungsänderung lässt sich über `post=WorldState(arena="tests/.arenas/expected_env")` gegen einen vorhandenen Vergleichspfad prüfen. Das ist ein gefilterter Dateivergleich, kein Beleg korrekter Paketauflösung. Näheres erläutert das [Arena-Handbuch](GUIDE_Arena-Management.md). Beide vorhandenen Arenen führen nur vertrauenswürdigen Code aus und bilden keine OS-Sicherheitsgrenze.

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
