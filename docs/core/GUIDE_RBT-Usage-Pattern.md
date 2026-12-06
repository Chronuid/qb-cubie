<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# RBT-Nutzungsmuster

![Cubie](../.assets/cubie-logo-written.png)

RBT delegiert eine sprachlich formulierte Prüfregel an einen Reviewer und übergibt dessen `ReviewData` an einen Reporter. Eine Entscheidung bleibt eine Beurteilung unter den jeweiligen Bedingungen. Die [Semantikreferenz](GUIDE_Contract-Semantics.md) grenzt sie von Ausführung und Beweis ab.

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

## Interaktives Review

Das Standardbeispiel nutzt die direkten Top-Level-Exports (`from qb_cubie import RBT, HeadlessReviewer, HumanReviewer`; der bisherige Pfad `qb_cubie.core.rbt` bleibt kompatibel) und delegiert eine manuelle Prüfregel interaktiv an das Terminal:

```python
from qb_cubie import HeadlessReviewer, RBT


def test_logging_review():
    RBT(
        target="auth_module.py",
        check="Öffne die Datei und prüfe, ob Passwörter im Klartext geloggt werden.",
    ).run()


demo = RBT(
    target="auth_module.py",
    check="Öffne die Datei und prüfe, ob Passwörter im Klartext geloggt werden.",
    reviewer=HeadlessReviewer(answer=True),
)
demo.run()
print(f"Target: {demo.target} | Reviewer: {type(demo.reviewer).__name__}")
```

<details>
<summary>Ergebnis</summary>

```text
Target: auth_module.py | Reviewer: HeadlessReviewer
```
</details>

Dieser Test benötigt die benannte Datei als Prüfmaterial und eine Person, die sie selbst öffnet. Starte ihn mit `pytest -s`, damit der Standardreviewer `HeadlessReviewer()` Terminaleingaben lesen kann. Ohne vorgegebene Antwort fragt dieser synchron nach `y/n` und einem optionalen Bericht. Für eine GUI kann `HumanReviewer` (`from qb_cubie import HumanReviewer`) ausdrücklich injiziert werden.

`HumanReviewer` beginnt jeden Aufruf ohne Entscheidung und mit leerem Bericht.
Schließen des Fensters ohne Pass-/Fail-Klick ergibt
`ReviewData(passed=False, report={})`. Auch bei Wiederverwendung werden eine
vorherige Freigabe und ein alter Bericht nicht übernommen.

Kernimport, EBT und `HeadlessReviewer` benötigen kein Tk. `HumanReviewer` lädt `tkinter` erst beim Start der GUI. Fehlt `tkinter` oder dessen native Tk-Erweiterung, meldet dieser Aufruf einen `RuntimeError` mit Installationshinweis, beispielsweise auf `python3-tk` unter Linux. Eine verfügbare grafische Umgebung wird zusätzlich benötigt.

Ein String-Target wird unverändert weitergereicht; andere Objekte werden über `__name__` beziehungsweise `str()` bezeichnet. RBT ruft das Target nicht auf, importiert keine Zielmodule und lädt keinen Quelltext. Ohne Target erhält der Reviewer `None`; eine automatische Untersuchung des gesamten Projekts findet nicht statt.

## Eigene automatisierte Reviewer

Dieses vollständige Beispiel prüft eine bewusst eng begrenzte Dateiregel. Es zeigt die Schnittstelle, kein allgemeines Qualitätsurteil:

```python
from pathlib import Path
from qb_cubie import RBT
from qb_cubie.core.protocols import ReviewData


class NonEmptyFileReviewer:
    def review(self, target: str | None, check: str) -> ReviewData:
        path = Path(target) if target is not None else None
        passed = path is not None and path.is_file() and path.stat().st_size > 0
        return ReviewData(passed=passed, report={"criterion": check, "target": target})


def test_nonempty_document(tmp_path):
    document = tmp_path / "document.md"
    document.write_text("Ein Beispiel", encoding="utf-8")
    RBT(
        target=str(document),
        check="Die benannte Datei existiert und ist nicht leer.",
        reviewer=NonEmptyFileReviewer(),
    ).run()


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp_dir:
        test_nonempty_document(Path(tmp_dir))
    print("OK")
```

<details>
<summary>Ergebnis</summary>

```text
OK
```
</details>

Ein LLM-Reviewer wäre ebenfalls eine eigene Implementierung dieses Protokolls. Quellenübergabe, Modellaufruf, Modellversion, Wiederholungen und Bewertungsnachweise muss dieser Adapter selbst regeln. Eine Klasse `AgentReviewer` wird nicht mitgeliefert.

`HeadlessReviewer(answer=True)` beziehungsweise `answer=False` liefert eine vorgegebene Entscheidung für technische Integrationen. Dabei wird keine fachliche Prüfung durchgeführt. CI benötigt einen ausdrücklich ausgewählten Reviewer ohne interaktive Eingabe.

### Abgrenzung: `RBT` / `agent_review` vs. `EBT` & Linter (`M10`)

> [!CAUTION]
> **Kein getarntes semantisches Review:** Das obige `NonEmptyFileReviewer`-Beispiel demonstriert bewusst nur die technische `Reviewer`-Schnittstelle. Im Produktiveinsatz gehören deterministische Marker-, Substring-, Regex-, Zeilen- oder Strukturprüfungen (z. B. ob ein Ausgabetext bestimmte Backtick-Tokens enthält und keinen Traceback ausgibt) in **`EBT`** beziehungsweise in **`AstLinter` / `SourceLinter`** — **niemals** unter das Etikett `RBT` oder `@pytest.mark.agent_review`.

* **Warum diese Grenze zählt:** `RBT` validiert technisch nur `ReviewData(passed=bool)`. Ein Reviewer-Adapter, der ohne echte Urteilsprüfung nur Substrings zählt (und bei leeren Marker-Listen tautologisch `passed=True` liefert), tarnt ein einfaches `assert marker in text` als semantisches Review und erzeugt Scheinsicherheit.
* **Faustregel:** Alles, was deterministisch über Gleichheit, Regex, AST/CST oder Dateisystem-Diff entscheidbar ist $\to$ **`EBT`** / **`AstLinter`** / **`SourceLinter`**. Alles, was echtes menschliches oder modellgestütztes Urteilsvermögen erfordert (z. B. Verständlichkeit, fachliche Angemessenheit, API-Ergonomie) $\to$ **`RBT`** mit nachvollziehbarem Befund im `report`.

## Reporting und Metadaten

`ReviewData` enthält `passed: bool`, ein offenes `report`-Dictionary und `tags: TagMetadata = None`. Der Standardreporter `PytestReporter` formatiert den Bericht und löst bei `passed=False` eine `AssertionError` aus. Ein anderer Reporter kann injiziert werden; `reporter=None` unterdrückt die Ausgabe und Assertion, aber nicht den Review-Aufruf oder dessen Exceptions.

`RBT(..., tags=...)` verwendet denselben Metadaten-Vertrag `TagMetadata = Mapping[str, Any] | Sequence[str] | None` wie `EBT` (öffentlich importierbar über `from qb_cubie import TagMetadata`, Standard `None`). Strukturierte Dictionaries (`dict[str, Any]` mit String-Schlüsseln) und String-Sequenzen (z. B. `list[str]` oder `tuple[str, ...]`) werden beim Aufbau und vor jedem Lauf als flache Kopie normalisiert (`dict` bzw. `list`); ungültige Typen wie einzelne Strings (`"security"`), `bytes`, `range`, `set` oder Nicht-String-Schlüssel/-Elemente werden per `TypeError("STATE-GUARD: ...")` abgewiesen.

In `RBT._report()` gilt für `ReviewData.tags` **Reviewer-Vorrang**: Liefert der Reviewer eigene `tags` (`result.tags is not None`, auch ausdrücklich `{}` oder `[]`), bleiben diese erhalten. Nur wenn `result.tags is None` ist, übernimmt RBT eine flache Kopie von `RBT.tags`. `PytestReporter` rendert nichtleere Tags im Fehlerbericht direkt nach der Kopfzeile als `Tags: k1=v1, k2=v2` (Mappings) beziehungsweise `Tags: a, b` (Sequenzen); bei `None`, `{}` oder `[]` entfällt die `Tags:`-Zeile:

```python
from qb_cubie import HeadlessReviewer, RBT
from qb_cubie.core.protocols import ReviewData


class TaggedFailReviewer:
    def review(self, target: str | None, check: str) -> ReviewData:
        return ReviewData(passed=False, report={"reason": "Befund"}, tags={"source": "reviewer"})


cases = [
    RBT(check="Auth-Check", reviewer=HeadlessReviewer(answer=False), tags={"domain": "auth", "tier": 1}),
    RBT(check="Checkliste", reviewer=HeadlessReviewer(answer=False), tags=("security", "manual")),
    RBT(check="Reviewer-Vorrang", reviewer=TaggedFailReviewer(), tags={"source": "rbt"}),
]
for case in cases:
    try:
        case.run()
    except AssertionError as err:
        print(str(err).strip())
```

<details>
<summary>Ergebnis</summary>

```text
--- Report ---
Tags: domain=auth, tier=1
--- Report ---
Tags: security, manual
--- Report ---
Tags: source=reviewer
- reason: Befund
```
</details>

`tags` speichert Metadaten und erzeugt keine pytest-Marken. Das Report-Dictionary ist für sich allein noch kein automatisch persistierter, revisionssicherer Bewertungsnachweis — für maschinenlesbare Audit-Artefakte steht `JsonReporter` bereit.

## Rückgabewert (`ReviewTrace`), `JsonReporter` und `ReviewTraceReporter`

### `RBT.run() -> ReviewTrace` und `rbt.review_trace`

`RBT.run()` liefert nach regulärem Abschluss ein typisiertes `ReviewTrace` (öffentlich importierbar über `from qb_cubie import ReviewTrace`) und legt es zusätzlich im Attribut `rbt.review_trace` ab. Bestehende Aufrufer, die den Rückgabewert ignorieren, funktionieren unverändert weiter.

`ReviewTrace` bündelt neben Ergebnis (`passed`, `report`, `tags`) auch den Laufkontext (`run_id` im Format `cubie_review_<hex>`, `check`, `target`, `reviewer_name` als `type(reviewer).__name__` sowie `duration` in Sekunden):

- **Lebenszyklus-Reset:** Jeder `.run()`-Aufruf startet mit `_start_run()`, erzeugt eine neue `run_id` und setzt `rbt.review_trace` (samt internem Laufzustand) vor `_arrange()` und `_review()` auf `None` zurück. Scheitert der Lauf vor dem Reporting (z. B. durch einen `STATE-GUARD` oder eine Reviewer-Exception), bleibt `rbt.review_trace` auf `None` — veraltete Ergebnisse früherer Läufe werden nicht stehen gelassen. Schlägt erst der Reporter fehl (etwa `PytestReporter` mit `AssertionError` bei `passed=False`), ist `rbt.review_trace` bereits mit dem abgeschlossenen `ReviewTrace` befüllt.
- **Kopie-Isolation:** `ReviewTrace.__post_init__()` validiert alle Felder per `STATE-GUARD` und legt flache Kopien von `report` (`dict`) und `tags` (`dict` bzw. `list`) an. Nachträgliche Mutationen an `rbt.tags`, `ReviewData.report`/`tags` oder an den Top-Level-Containern eines früheren `ReviewTrace` beeinflussen sich gegenseitig nicht; wiederholte Läufe liefern jeweils unabhängige `ReviewTrace`-Instanzen.

### Persistente Berichte (`JsonReporter`) und verzögertes Reporting

`JsonReporter(path)` (importierbar über `from qb_cubie import JsonReporter`) setzt `accepts_review_trace = True` und kann sowohl **direkt** als `RBT(..., reporter=JsonReporter(path))` als auch **verzögert** über `JsonReporter(path).report(trace)` (z. B. nach `reporter=None`) eingesetzt werden. Er schreibt atomar UTF-8-JSON mit `schema_version: 1` und `kind: "review"`, erhebt bei `passed=False` selbst keine `AssertionError` und lässt sich direkt mit verzögertem `PytestReporter().report(trace)` kombinieren:

```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from qb_cubie import HeadlessReviewer, JsonReporter, PytestReporter, RBT, ReviewTrace

with TemporaryDirectory() as tmp_dir:
    report_path = Path(tmp_dir) / "review.json"
    case = RBT(
        target="auth_module.py",
        check="Keine Klartext-Passwörter im Log.",
        reviewer=HeadlessReviewer(answer=False),
        tags={"domain": "auth"},
        reporter=JsonReporter(report_path),
    )
    trace = case.run()
    assert isinstance(trace, ReviewTrace) and trace is case.review_trace
    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["run_id"] == trace.run_id and trace.duration is not None
    print(f"schema={data['schema_version']} kind={data['kind']} target={data['target']} passed={data['passed']}")
    try:
        PytestReporter().report(trace)
    except AssertionError as err:
        print(str(err).strip())
```

<details>
<summary>Ergebnis</summary>

```text
schema=1 kind=review target=auth_module.py passed=False
--- Report ---
Tags: domain=auth
```
</details>

Auch ein alleinstehendes `ReviewData` akzeptiert `JsonReporter(path).report(review_data)` (`schema_version: 1`, `kind: "review"`); die fehlenden Laufkontext-Felder (`run_id`, `target`, `check`, `reviewer_name`, `duration`) werden darin als `null` serialisiert.

### Eigene `ReviewTraceReporter` (explizites Opt-in)

Klassische Reporter (`Reporter[ReviewData]`, einschließlich `PytestReporter` im direkten `RBT`-Lauf) erhalten aus Rückwärtskompatibilität weiterhin `ReviewData`. Möchte ein eigener Reporter direkt das vollständige `ReviewTrace` empfangen, implementiert er das `@runtime_checkable`-Protokoll `ReviewTraceReporter` (`from qb_cubie import ReviewTraceReporter`) mit explizitem Opt-in `accepts_review_trace = True` (strikt boolesches `True`, sonst weist `RBT` den Reporter per `TypeError("STATE-GUARD: ...")` ab):

```python
from qb_cubie import HeadlessReviewer, RBT, ReviewTrace, ReviewTraceReporter


class AuditCollector:
    accepts_review_trace = True

    def __init__(self) -> None:
        self.traces: list[ReviewTrace] = []

    def report(self, trace: ReviewTrace) -> None:
        self.traces.append(trace)


collector = AuditCollector()
assert isinstance(collector, ReviewTraceReporter)
trace = RBT(check="Audit-Check", target="billing.py", reviewer=HeadlessReviewer(answer=True), reporter=collector).run()
print(f"collected={len(collector.traces)} reviewer={collector.traces[0].reviewer_name} same={collector.traces[0] is trace}")
```

<details>
<summary>Ergebnis</summary>

```text
collected=1 reviewer=HeadlessReviewer same=True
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
