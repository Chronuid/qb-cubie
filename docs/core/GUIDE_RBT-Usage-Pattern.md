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

Das Standardbeispiel delegiert eine manuelle Prüfregel interaktiv an das Terminal:

```python
from qb_cubie.core.rbt import HeadlessReviewer, RBT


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

Dieser Test benötigt die benannte Datei als Prüfmaterial und eine Person, die sie selbst öffnet. Starte ihn mit `pytest -s`, damit der Standardreviewer `HeadlessReviewer()` Terminaleingaben lesen kann. Ohne vorgegebene Antwort fragt dieser synchron nach `y/n` und einem optionalen Bericht. Für eine GUI kann `HumanReviewer` aus `qb_cubie.core.rbt` ausdrücklich injiziert werden.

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
from qb_cubie.core.protocols import ReviewData
from qb_cubie.core.rbt import RBT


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

## Reporting und Metadaten

`ReviewData` enthält `passed: bool`, ein offenes `report`-Dictionary und `tags: TagMetadata = None`. Der Standardreporter `PytestReporter` formatiert den Bericht und löst bei `passed=False` eine `AssertionError` aus. Ein anderer Reporter kann injiziert werden; `reporter=None` unterdrückt die Ausgabe und Assertion, aber nicht den Review-Aufruf oder dessen Exceptions.

`RBT(..., tags=...)` verwendet denselben Metadaten-Vertrag `TagMetadata = Mapping[str, Any] | Sequence[str] | None` wie `EBT` (öffentlich importierbar über `from qb_cubie import TagMetadata`, Standard `None`). Strukturierte Dictionaries (`dict[str, Any]` mit String-Schlüsseln) und String-Sequenzen (z. B. `list[str]` oder `tuple[str, ...]`) werden beim Aufbau und vor jedem Lauf als flache Kopie normalisiert (`dict` bzw. `list`); ungültige Typen wie einzelne Strings (`"security"`), `bytes`, `range`, `set` oder Nicht-String-Schlüssel/-Elemente werden per `TypeError("STATE-GUARD: ...")` abgewiesen.

In `RBT._report()` gilt für `ReviewData.tags` **Reviewer-Vorrang**: Liefert der Reviewer eigene `tags` (`result.tags is not None`, auch ausdrücklich `{}` oder `[]`), bleiben diese erhalten. Nur wenn `result.tags is None` ist, übernimmt RBT eine flache Kopie von `RBT.tags`. `PytestReporter` rendert nichtleere Tags im Fehlerbericht direkt nach der Kopfzeile als `Tags: k1=v1, k2=v2` (Mappings) beziehungsweise `Tags: a, b` (Sequenzen); bei `None`, `{}` oder `[]` entfällt die `Tags:`-Zeile:

```python
from qb_cubie.core.protocols import ReviewData
from qb_cubie.core.rbt import HeadlessReviewer, RBT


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

`RBT.run()` liefert derzeit `None`, nicht das `ReviewData`-Objekt. Ein eigener Reporter kann das Paket samt normalisierten `tags` zur Weiterverarbeitung entgegennehmen. `tags` speichert Metadaten und erzeugt keine pytest-Marken. Das Report-Dictionary ist kein automatisch persistierter, revisionssicherer Bewertungsnachweis.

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
