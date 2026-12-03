<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Review-Based Testing

![Cubie](../../.assets/cubie-logo-written.png)

RBT orchestriert Beurteilungen anhand einer Prüfregel. Es ist für manuelle Abnahmen oder eigene automatisierte Reviewer nutzbar. Es führt das Target nicht aus und liefert keinen formalen Korrektheits- oder Sicherheitsnachweis. Die [Semantikreferenz](../../core/GUIDE_Contract-Semantics.md) definiert die Grenzen; vollständige Beispiele stehen im [RBT-Nutzungshandbuch](../../core/GUIDE_RBT-Usage-Pattern.md).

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

`from qb_cubie.core.rbt import RBT` ist der vorhandene Import. Die Klasse `RBT` wird nicht als `qb_cubie.RBT` exportiert; die zugehörigen Daten-, Protokoll- und Reporter-Symbole `ReviewTrace`, `ReviewTraceReporter`, `JsonReporter`, `PytestReporter` und `TagMetadata` sind hingegen öffentlich über `qb_cubie` und `qb_cubie.core` re-exportiert.

## Ablauf

`RBT.run() -> ReviewTrace` führt eine feste vierstufige Pipeline aus:

1. `_start_run()` erzeugt eine neue eindeutige Lauf-ID (`cubie_review_<uuid4.hex>`), setzt alle transienten Laufattribute (`_target_string`, `_result`, `review_trace`, `_duration`) auf `None` zurück und startet die Zeitmessung (`time.perf_counter()`). Bricht der Lauf in einer nachfolgenden Phase vor dem Reporting ab, bleibt `rbt.review_trace` zuverlässig `None`.
2. `_arrange()` validiert und normalisiert `RBT.tags` (`TagMetadata`) erneut per `STATE-GUARD` und wandelt `target` über `_evaluate()` in eine Bezeichnung um. Strings und `None` bleiben erhalten; andere Objekte werden über `__name__` oder `str()` bezeichnet.
3. `_review()` ruft `reviewer.review(target=..., check=...)` synchron auf. Der Reviewer beschafft selbst Quellen und Kontext und liefert `ReviewData`. Direkt danach berechnet `run()` `self._duration = time.perf_counter() - started`.
4. `_report()` prüft, ob ein Ergebnis vorliegt (sonst `RuntimeError`), wendet über `_resolve_result_tags()` den Reviewer-Vorrang an (`ReviewData.tags` bleibt bei `is not None` erhalten und wird erneut validiert; nur bei `None` wird eine flache Kopie von `RBT.tags` eingesetzt), assembliert über `_build_trace()` ein `ReviewTrace` und speichert es **vor** dem Reporter-Aufruf in `self.review_trace`. Anschließend delegiert `_dispatch_report()` das Ergebnis an den konfigurierten Reporter und gibt das `ReviewTrace` zurück.

### Dual-Dispatch & Reporter-Parität

`_dispatch_report(result, trace)` unterstützt zwei Reporter-Verträge rückwärtskompatibel nebeneinander:

- **`reporter is None`:** Kein Reporter-Aufruf; der Review läuft vollständig durch und `RBT.run()` gibt das `ReviewTrace` still zurück.
- **`isinstance(reporter, ReviewTraceReporter)` (Opt-in):** `_require_trace_opt_in()` erzwingt strikt `reporter.accepts_review_trace is True` (jeder andere Wert — auch `False` oder `1` — löst `TypeError("STATE-GUARD: ...")` aus) und übergibt anschließend das vollständige `ReviewTrace` an `reporter.report(trace)`.
- **Standard-`Reporter[ReviewData]` (inkl. `PytestReporter` und bestehende eigene Reporter):** Erhält weiterhin `ReviewData`, sodass bestehende Integrationen unverändert bleiben.

`JsonReporter(path)` deklariert `accepts_review_trace = True`, empfängt in `RBT(..., reporter=JsonReporter(path))` direkt das `ReviewTrace` und persistiert es (wie auch alleinstehende `ReviewData`, `RunTrace` und `ServiceReportProtocol`) atomar als `schema_version: 1`-JSON (`kind: "review"`), ohne eine fachliche Assertion auszulösen. `PytestReporter.report(...)` akzeptiert neben `ReviewData` auch direkt ein `ReviewTrace` (für verzögertes Reporting nach `JsonReporter` oder `reporter=None`) und formatiert in beiden Fällen denselben Fehlerbericht (inkl. `Tags: k1=v1, k2=v2` bzw. `Tags: a, b` für nichtleere Tags).

Ohne Target wird `None` übergeben. Der Reviewer kann dies nach einer eigenen Konvention als Projektauftrag interpretieren; RBT untersucht nicht automatisch das Repository. Auch ein Pfad als Target wird nicht automatisch gelesen.

## Verträge

`ReviewData` ist eine veränderliche Dataclass mit `passed: bool`, `report: dict` (standardmäßig leer) und `tags: TagMetadata = None` (`Mapping[str, Any] | Sequence[str] | None`). `__post_init__()` validiert und normalisiert `tags` als flache Kopie (`None`, `dict[str, Any]` oder `list[str]`) per `STATE-GUARD` (`TypeError` bei ungültigen Typen wie `str`, `bytes`, `range`, `set` oder Nicht-String-Schlüsseln/-Elementen). Das offene `report`-Dictionary kann Kriterien, Begründungen und Metadaten enthalten.

`ReviewTrace` ist eine veränderliche Dataclass in `qb_cubie.core.protocols` (re-exportiert als `qb_cubie.ReviewTrace`) mit `run_id: str`, `check: str`, `target: Optional[str]`, `reviewer_name: str`, `passed: bool`, `report: Dict[str, Any] = {}`, `tags: TagMetadata = None` und `duration: Optional[float] = None`. `__post_init__()` validiert sämtliche Felder per `STATE-GUARD` und legt flache Kopien für `report` und `tags` an, sodass Top-Level-Mutationen zwischen `RBT`, `ReviewData` und `ReviewTrace` isoliert bleiben. Ein `ReviewTrace` dokumentiert einen abgeschlossenen Review-Lauf, stellt aber keinen formalen Korrektheits- oder Sicherheitsbeweis dar.

Das `Reviewer`-Protokoll aus `qb_cubie.core.protocols` verlangt `review(target: str | None, check: str) -> ReviewData`. Es beschreibt eine Schnittstelle, keinen fertigen LLM-Adapter und keine Validierung der fachlichen Qualität einer Entscheidung.

Standard ist `HeadlessReviewer()`: Ohne vorgegebene Antwort fragt er am Terminal interaktiv nach Entscheidung und Bericht. pytest benötigt dafür `-s`. `HumanReviewer` ist die ausdrücklich wählbare Tkinter-GUI. Automatisierte Läufe benötigen einen nichtinteraktiven Reviewer; eine vorgegebene Antwort in `HeadlessReviewer` prüft selbst keine Anforderung.

Reviewer- und Reporter-Exceptions propagieren. `RBT.run()` gibt nach regulärem Abschluss das erzeugte `ReviewTrace` zurück (und hinterlegt es vor dem Reporter-Dispatch in `self.review_trace`, sodass es auch nach einer `PytestReporter`-`AssertionError` auslesbar bleibt). Mit `reporter=None` findet der Review weiterhin statt, aber keine Reporter-Assertion.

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
