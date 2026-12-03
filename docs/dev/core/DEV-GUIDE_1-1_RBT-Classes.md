<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# RBT-Klassen

![Cubie](../../.assets/cubie-logo-written.png)

Die [RBT-Übersicht](DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md) beschreibt Ablauf und Aussagegrenzen. Die folgenden Klassen gehören zu `qb_cubie.core.rbt`, die Daten- und Schnittstellenverträge zu `qb_cubie.core.protocols`.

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

## RBT

`RBT(check: str, target: Optional[Any] = None, reviewer: Optional[Reviewer] = None, tags: TagMetadata = None, reporter: Reporter[ReviewData] | ReviewTraceReporter | None = _DEFAULT_REPORTER)` speichert den Prüfauftrag. `reviewer=None` wählt `HeadlessReviewer()`. Der Standardreporter ist `PytestReporter` (`_DEFAULT_REPORTER`); ein explizites `reporter=None` deaktiviert ihn. Das öffentliche Attribut `review_trace: Optional[ReviewTrace]` startet mit `None`.

`run() -> ReviewTrace` führt `_start_run()`, `_arrange()`, `_review()`, die Laufzeitberechnung (`self._duration = time.perf_counter() - started`) und `_report()` aus:

- `_start_run()` vergibt eine neue Lauf-ID über `_new_run_id()` (`f"cubie_review_{uuid.uuid4().hex}"`), setzt die internen und öffentlichen Laufattribute (`_target_string`, `_result`, `review_trace`, `_duration`) auf `None` zurück und liefert den Startzeitstempel (`time.perf_counter()`).
- `_arrange()` validiert und normalisiert `self.tags` erneut über `validate_tags(..., "RBT.tags")` und bildet über `_evaluate()` die Zielbezeichnung, ohne das Objekt aufzurufen. Es gibt keine automatische Datei- oder Quellenbeschaffung.
- `_review()` delegiert an `self.reviewer.review(target=self._target_string, check=self.check)` und speichert das `ReviewData` in `_result`.
- `_report()` prüft, dass `_result` nicht `None` ist (sonst `RuntimeError`), löst über `_resolve_result_tags()` die Tags mit Reviewer-Vorrang auf, erzeugt über `_build_trace()` ein `ReviewTrace` (`reviewer_name=type(self.reviewer).__name__`), weist es **vor** dem Reporter-Aufruf an `self.review_trace` zu, delegiert an `_dispatch_report(self._result, trace)` und gibt `trace` zurück.

`tags` nutzt den zentralen Typ-Alias `TagMetadata = Mapping[str, Any] | Sequence[str] | None` (Standard `None`, öffentlich re-exportiert als `qb_cubie.TagMetadata`). Sowohl `__init__()` als auch `_arrange()` prüfen `tags` per `STATE-GUARD` (`validate_tags`) und normalisieren flach auf `None`, `dict[str, Any]` oder `list[str]`; ausgeschlossene Sequenzen (`str`, `bytes`, `bytearray`, `memoryview`, `range`), `set` oder Nicht-String-Schlüssel/-Elemente lösen `TypeError("STATE-GUARD: ...")` aus. In `_resolve_result_tags()` gilt Reviewer-Vorrang: Hat der Reviewer `ReviewData.tags` ungleich `None` geliefert, werden diese erneut per `validate_tags(..., "ReviewData.tags")` validiert; nur bei `ReviewData.tags is None` und gesetztem `self.tags` wird eine flache Kopie von `RBT.tags` nach `result.tags` propagiert. Die Klasse setzt damit keine pytest-Marken.

`_dispatch_report()` unterscheidet über `isinstance(reporter, ReviewTraceReporter)`: Bei Opt-in-Reportern prüft `_require_trace_opt_in()` strikt `reporter.accepts_review_trace is True` (sonst `TypeError("STATE-GUARD: ReviewTraceReporter.accepts_review_trace must be True; ...")`) und ruft `reporter.report(trace)` auf; alle anderen Reporter (`Reporter[ReviewData]`, inklusive `PytestReporter`) erhalten weiterhin `reporter.report(result)`. Assertion und JSON-Serialisierung bleiben damit vollständig von der RBT-Engine entkoppelt.

## ReviewData, ReviewTrace und Protokolle

### `ReviewData` und `Reviewer`

`ReviewData(passed, report={...}, tags=None)` enthält eine boolesche Entscheidung, ein offenes Dictionary und optionale `tags: TagMetadata = None`. In `__post_init__()` validiert und normalisiert `ReviewData` das Feld `tags` per `validate_tags(self.tags, "ReviewData.tags")` (`STATE-GUARD` mit `TypeError` bei ungültigen Typen, Schlüsseln oder Elementen). Es ist eine veränderliche Dataclass, kein Beweisobjekt. `Reviewer.review(target: str | None, check: str) -> ReviewData` ist der gemeinsame Vertrag.

Eigene Reviewer können Quellen laden, APIs aufrufen und Metadaten erfassen. Diese Aufgaben werden nicht durch das Protokoll implementiert. Insbesondere existiert kein integrierter `AgentReviewer` mit LLM-Aufruf und Modellversionierung.

### `ReviewTrace`

`ReviewTrace` (`qb_cubie.core.protocols`, öffentlich re-exportiert als `qb_cubie.ReviewTrace` und `qb_cubie.core.ReviewTrace`) ist eine veränderliche Dataclass für den vollständigen Kontext und Ausgang eines einzelnen RBT-Laufs:

| Feld | Typ & Standard | `STATE-GUARD`-Validator in `__post_init__()` |
| :--- | :--- | :--- |
| `run_id` | `str` | `validate_non_empty_str` (`TypeError` bei Nicht-`str`, `ValueError` bei leer/Whitespace) |
| `check` | `str` | `validate_str` (`TypeError` bei Nicht-`str`; leerer String zulässig) |
| `target` | `Optional[str]` | `validate_optional_str` (`TypeError` bei Nicht-`str`/`None`) |
| `reviewer_name` | `str` | `validate_non_empty_str` (`TypeError` / `ValueError`; von `RBT` auf `type(self.reviewer).__name__` gesetzt) |
| `passed` | `bool` | `validate_bool_expect` (strikt `type(value) is bool`, sonst `TypeError`) |
| `report` | `Dict[str, Any] = field(default_factory=dict)` | `validate_review_report` (`Mapping` erforderlich, sonst `TypeError`; flache `dict`-Kopie) |
| `tags` | `TagMetadata = None` | `validate_tags` (`None`, flache `dict`- oder `list`-Kopie, sonst `TypeError`) |
| `duration` | `Optional[float] = None` | `validate_duration` (`None` oder endliches `int`/`float >= 0`, kein `bool`; `TypeError`/`ValueError`) |

Durch die flachen Kopien von `report` und `tags` isoliert `ReviewTrace` seine Top-Level-Container gegen nachträgliche Mutationen an den Ursprungsobjekten.

### `ReviewTraceReporter`

`ReviewTraceReporter` (`qb_cubie.core.protocols`, öffentlich re-exportiert als `qb_cubie.ReviewTraceReporter` und `qb_cubie.core.ReviewTraceReporter`) ist ein `@runtime_checkable`-Protokoll für Reporter, die anstelle von `ReviewData` das vollständige `ReviewTrace` direkt aus `RBT` empfangen möchten:

- `@property def accepts_review_trace(self) -> bool: ...` (zur Laufzeit von `RBT._require_trace_opt_in()` strikt auf `is True` geprüft)
- `def report(self, trace: ReviewTrace, /) -> None: ...`

`JsonReporter` implementiert dieses Protokoll über `accepts_review_trace: ClassVar[bool] = True` und persistiert `ReviewTrace` (sowie alleinstehende `ReviewData`) atomar im `schema_version: 1`-Schema (`kind: "review"`). `PytestReporter` implementiert `accepts_review_trace` bewusst nicht (erhält im direkten `RBT`-Lauf weiterhin `ReviewData`), akzeptiert `ReviewTrace` jedoch zusätzlich in `PytestReporter.report(trace)` für verzögerte Assertions.

## HeadlessReviewer

`HeadlessReviewer(answer=None)` fragt am Terminal nach `y/n` und einem optionalen Bericht. pytest muss interaktiv mit `-s` gestartet werden. Eingabefehler propagieren.

Mit `answer=True` oder `False` liefert jeder Aufruf eine neue `ReviewData` mit der vorgegebenen Entscheidung. Das eignet sich zur technischen Anbindung, ist aber keine fachliche Prüfung.

## HumanReviewer

`HumanReviewer` öffnet eine Tkinter-GUI mit Target, Prüfregel, Entscheidungsschaltflächen und Textfeld. `review()` wartet synchron auf die Interaktion und konstruiert danach `ReviewData`. Die GUI benötigt eine verfügbare grafische Umgebung und ist kein Standard für unbeaufsichtigte CI-Läufe.

`_run_gui()`, `_build_widgets()`, `_build_buttons()` und `_finalize()` kapseln Darstellung und Übernahme der Eingaben. Der Reviewer ist von pytest entkoppelt; die Assertion und Berichtsformatierung übernimmt der gewählte Reporter.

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
