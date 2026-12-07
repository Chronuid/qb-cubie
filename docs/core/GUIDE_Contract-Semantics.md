<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Verbindliche Vertragssemantik

![Cubie](../.assets/cubie-logo-written.png)

Diese Referenz beschreibt die vorhandene Implementierung von Cubie 0.1.6, abgeglichen mit `src/qb_cubie/core/ebt.py`, `protocols.py`, `rbt.py` und den Arenen. Sie unterscheidet die Auswertungsregel von bekannten Fehlern und berücksichtigt die Produktivkorrekturen zu Abschnitt 9.1.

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

## Begriffe und Felder

| Begriff / API | Bedeutung im vorhandenen Code |
| --- | --- |
| EBT-Vertrag | Endliche Menge konkreter Ausführungen mit quantifizierten Eingängen (`pre_quantor`, Standard `"all"`) und gemeinsamen Zielmustern (`post_quantor`, Standard `"exists"`). Kein Korrektheitsbeweis. |
| `WorldState` | Veränderliche Dataclass mit `args`, `kwargs`, `arena`, `fs`, `returns`, `expect` (strikt `bool`), `raises`, `exception`. Kein allgemein bewiesenes Zustandsprädikat und keine eingefrorene Momentaufnahme. |
| `pre` | Ein `WorldState`, eine nichtleere Liste davon, `None` (wird zu `[WorldState()]`) oder ein Quantor-Dictionary `{"quantor": "all" \| "exists", "states": ...}` (Standard-Quantor: `"all"`). Für jeden Eintrag wird das Target einmal aufgerufen. `[]`, unbekannte Wrapper-Schlüssel/-Quantoren oder `pre[i].expect=False` führen zu `ValueError("STATE-GUARD: ...")`; ungültige Typen und Listeneinträge zu `TypeError("STATE-GUARD: ...")`. |
| `post` | Ein `WorldState`, eine nichtleere Liste gemeinsamer Zielmuster, `None` (wird zu `[WorldState()]`) oder `{"quantor": "all" \| "exists", "states": ...}` (Standard-Quantor: `"exists"`). Es gibt keine Inferenz von `post=42` zu `WorldState(returns=42)`. |
| `args` | `None` ergibt keine Positionsargumente. Listen und Tupel werden in Positionsargumente entpackt; andere Objekte werden als ein Argument übergeben. `args=[1, 2]` ruft `f(1, 2)` auf; `args=([1, 2],)` ruft `f([1, 2])` auf; `args=(None,)` ruft `f(None)` auf. |
| `kwargs` | Ein Dictionary mit Schlüsselwortargumenten; `None` wird zu `{}`. Andere Werte führen zu `TypeError`. |
| `post.returns` | Erwarteter Rückgabewert oder Muster. Ausgelassen oder `qb_cubie.UNSPECIFIED` bedeutet „nicht prüfen“; explizites `None` erwartet den Wert `None`. |
| `post.expect=True` | Gefordertes/erlaubtes Zielmuster (`sat(p, q) = match(p, q)`). Alle in diesem Zustand aktivierten Prüfungen müssen passen. `expect` muss strikt `bool` (`True`/`False`) sein (`TypeError("STATE-GUARD: ...")` bei `None`, `int`, etc.). |
| `post.expect=False` | Verbotenes Zielmuster (`sat(p, q) = not match(p, q)`). **Ausschließlich unter `post={"quantor": "all", ...}` zulässig**; unter `post_quantor="exists"` (implizit oder explizit) sowie in `pre` wird `expect=False` vor der Target-Ausführung mit `ValueError("STATE-GUARD: ...")` abgewiesen. |
| `EBT(expect=False)` | Negiert das nach `pre_quantor` und `post_quantor` fertig aggregierte Gesamtergebnis aller Eingangsschritte (`expect` strikt `bool`, sonst `TypeError("STATE-GUARD: ...")`). Erwartet weder eine Exception noch das Scheitern jedes einzelnen Schritts. |
| `EBT.arena` | Ausführbare Arena oder `None`. Ohne Arena wird das Callable direkt im aufrufenden Prozess ausgeführt. Es wird keine Arena automatisch aus `fs` abgeleitet. |
| `pre.arena` | Ein Objekt mit `setup` überschreibt die globale Arena. Ein String dient bei aktiver `PyVenv` als Pfad zur Basisumgebung; er erzeugt selbst keine Arena. |
| `post.arena` | Ein String oder ein Objekt mit `env_path` liefert den Vergleichspfad für den Arena-Dateiabgleich. Andere Objekte liefern keine solche Vergleichsvorlage. |
| `fs` | Dictionary `{Zielpfad: Hostquelle}` oder Sammlung von Hostpfaden (`set`, `list`, `tuple`), die EBT nach Basename zu einem Dictionary normalisiert. Einzelne Pfadstrings werden nicht unterstützt. Die Normalisierung verändert den übergebenen `WorldState`. |
| `pre.fs` | Kopiervorlage für die explizit gewählte Arena. Quellen dürfen Dateien oder Verzeichnisse sein. |
| `post.fs` | Vergleichsvorlage für die angegebenen relativen Pfade (auf den Workspace eingegrenzt via `STATE-GUARD` / `ValueError`) oder Prädikate, die einen `pathlib.Path` erhalten. Leeres `fs` aktiviert keine Prüfung auf einen leeren Workspace. |
| `target` | Ohne Arena und in `TempFS` ein Callable. `PyVenv` unterstützt zusätzlich String-Referenzen; ihre Auflösung übernimmt der Codec. Ein Aufruf wie `target=my_func()` führt die Funktion schon beim Aufbau des Tests aus. |
| `post.raises` | `ExceptionExpectation(exception_type, match=None)` fordert einen Target-Fehler des Typs oder einer Unterklasse mit optionalem Meldungsregex. Darf im selben Zustand nicht mit `returns` kombiniert werden. |
| `outcome.exception` | Beobachtete Target-Exception oder `None`. Bei einer Exception ist `outcome.returns is UNSPECIFIED`. PyVenv liefert eine beschreibende `RemoteException`. |
| Exceptions | Ohne `post.raises` propagieren Target-Fehler weiterhin; `expect=False` fängt sie nicht ab. Mit Ausnahmevertrag werden normale Rückgabe, Typ und Meldung verglichen. Infrastrukturfehler bleiben Ausführungsabbrüche. |
| `stdout` / `stderr` | Keine `WorldState`-Felder und keine EBT-Rückgabemuster. `returns` bezeichnet ausschließlich den Python-Rückgabewert. |
| Reporter | Standardmäßig nutzt `EBT` den modulweiten Default-Reporter `_DEFAULT_REPORTER` (`PytestReporter()`, symmetrisch zu `RBT`), der das Ergebnis per Assertion auswertet. `reporter=None` unterdrückt diese Assertion; Target-, Aufbau- und Vergleichsfehler können weiterhin Exceptions auslösen. |
| `JsonReporter(path)` | Schreibt einen abgeschlossenen EBT-Lauf (`RunTrace`), ein RBT-Ergebnis (`ReviewTrace` oder alleinstehendes `ReviewData` mit `kind: "review"`) oder ein `ServiceReportProtocol` atomar als versioniertes UTF-8-JSON (`schema_version: 1`), auch bei `evaluation=False`/`passed=False`; erhebt selbst keine fachliche Assertion. Deklariert `accepts_review_trace = True` (`ReviewTraceReporter`). Validierungs- und Schreibfehler propagieren vor dem Überschreiben. |
| Traces | Unabhängige Momentaufnahmen für Vergleiche (`EvaluationTrace`), EBT-Gesamtergebnisse (`RunTrace` mit `evaluation: bool = False`, öffentlich exportiert als `qb_cubie.RunTrace`) und RBT-Läufe (`ReviewTrace`). `EBT.run()` liefert bei regulärem Abschluss direkt ein typisiertes `RunTrace` (`-> RunTrace`, symmetrisch zu `RBT.run() -> ReviewTrace`). Die Dataclasses bleiben durch den Empfänger veränderbar. Workspace-Pfade können nach dem Aufräumen nicht mehr existieren. |
| `tags` / `TagMetadata` | Einheitlicher Metadaten-Typ `TagMetadata = Mapping[str, Any] \| Sequence[str] \| None` (öffentlich exportiert als `qb_cubie.TagMetadata`, Standard `None`) für `EBT`, `RBT`, `ReviewData` und `ReviewTrace`. `validate_tags()` normalisiert flach auf `None`, `dict[str, Any]` oder `list[str]` und weist ungültige Typen (`str`, `bytes`, `bytearray`, `memoryview`, `range`, `set`, etc.) sowie Nicht-String-Schlüssel/-Elemente per `TypeError("STATE-GUARD: ...")` ab. Erzeugt keine pytest-Marken. |
| RBT | Synchrone Übergabe von Zielbezeichnung und Prüfregel an `reviewer.review(...)`; keine automatische Target-Ausführung, Quellenbeschaffung oder Beweisführung. `RBT.run()` liefert ein typisiertes `ReviewTrace` und speichert es vor dem Reporter-Dispatch in `rbt.review_trace`. In `_report()` gilt Reviewer-Vorrang für `tags`; `ReviewTraceReporter` mit `accepts_review_trace is True` erhalten `ReviewTrace`, Standard-`Reporter[ReviewData]` weiterhin `ReviewData`. `PytestReporter` akzeptiert sowohl `ReviewData` als auch `ReviewTrace` und formatiert nichtleere Tags im Fehlerbericht. |

## Endliche Auswertungsregel

Seien `P` die nichtleere Liste der deklarierten Eingänge (`pre` mit `pre_quantor` $\in \{\text{"all"}, \text{"exists"}\}$, Standard `"all"`) und `Q` die nichtleere Liste der Zielmuster (`post` mit `post_quantor` $\in \{\text{"all"}, \text{"exists"}\}$, Standard `"exists"`). `match(p, q)` (`EvaluationTrace.evaluation`) bedeutet: Das bei der Ausführung von `p` beobachtete Ergebnis erfüllt alle in `q` aktivierten Vergleiche (`diffs is None`).

Vor der Ausführung stellt der `STATE-GUARD` sicher, dass alle `expect`-Flags strikt vom Typ `bool` sind (`TypeError`), für alle $p \in P$ stets `p.expect is True` gilt (`ValueError`) und unter `post_quantor == "exists"` für alle $q \in Q$ ebenfalls `q.expect is True` gilt (`ValueError`).

Für jeden Eingang $p \in P$ und jedes Zielmuster $q \in Q$ gilt:

```text
sat(p, q)     = match(p, q),       falls q.expect is True
                NICHT match(p, q), falls q.expect is False  (nur unter post_quantor="all" zulässig)

schritt_ok(p) = mindestens ein q aus Q erfüllt sat(p, q), falls post_quantor == "exists"
                alle q aus Q erfüllen sat(p, q),          falls post_quantor == "all"

lauf_ok       = alle schritt_ok(p) für p aus P,           falls pre_quantor == "all"
                mindestens ein schritt_ok(p) für p aus P, falls pre_quantor == "exists"

evaluation    = lauf_ok, falls EBT.expect is True, sonst NICHT lauf_ok
```

**Einfach zusammengefasst (für Einsteiger & Alltag):**
* **Im Standardfall (`pre="all"`, `post="exists"`):** Für **jede** Eingabe in `pre` (UND) muss **mindestens ein** Zielmuster in `post` (ODER) passen.
* **Bei `post={"quantor": "all", "states": [...]}`:** Für die Eingabe müssen **alle** Einträge in `post` gleichzeitig erfüllt sein (UND) – alle positiven Muster (`expect=True`) müssen zutreffen und kein verbotenes Muster (`expect=False`) darf zutreffen.
* **Warnung vor einsamer Negation (*Vacuous Pass*):** Besteht `post` unter `post_quantor == "all"` ausschließlich aus negativen Zielmustern (`expect=False`), schließt der Vertrag nur diese benannten Muster aus; jede andere Rückgabe (wie `None`) erfüllt dann `all(not match(p, q))` trivial. Verbote sollten daher stets mit mindestens einem positiven Zielmuster (`expect=True`) im selben `"quantor": "all"`-Vertrag kombiniert werden.

Jeder Eingang wird gegen dieselbe gesamte Zielmenge verglichen. `pre=[1, 2]` und `post=[2, 4]` sind hier nur Kurznotation für die Mengenidee, **keine gültige API-Schreibweise**: Tatsächlich werden `WorldState`-Objekte benötigt. Auch mit diesen Objekten würde eine gemeinsame Zielmenge `{2, 4}` unter `post_quantor="exists"` eine vertauschte Zuordnung akzeptieren. Für `f(1)=2` und `f(2)=4` sind getrennte Verträge nötig.

Die Quantoren beziehen sich nur auf die endlichen Listen und die jeweils beobachteten Ausführungen (für eine direkt an `evaluate_step_logic([], post_quantor)` übergebene leere Trace-Liste liefert `"exists"` gemäß `any([])` den Wert `False` und `"all"` gemäß `all([])` den Wert `True`; `EBT` selbst lehnt leere Zustandslisten vorab per `ValueError` ab). Bei nichtdeterministischen Targets belegt ein Match weder alle möglichen Ausgaben noch deren Häufigkeit. Die Auswertungsregel ist kein Beweiskalkül und misst keine Testabdeckung.

## Rückgabevergleich

`WorldState()` lässt den Rückgabewert offen, `WorldState(returns=None)` fordert dagegen `None`.
Wer bisher `returns=None` zum Überspringen der Prüfung verwendet hat, muss das Argument weglassen oder `UNSPECIFIED` aus `qb_cubie` importieren und setzen.
Der Sentinel deaktiviert nur als oberster `returns`-Wert die Prüfung; er ist kein rekursives Wildcard-Muster.

Die Reihenfolge der Mustererkennung ist relevant:

| Muster in `returns` | Vergleich |
| --- | --- |
| Ausgelassen / oberstes `qb_cubie.UNSPECIFIED` | Deaktiviert die Rückgabeprüfung. |
| `None` | Erwartet den Rückgabewert `None`. |
| `typing.Any` | Akzeptiert jeden Wert. Ein Dictionary-Schlüssel muss trotzdem vorhanden sein. |
| Union (`Union[...]` oder `A \| B`) | Mindestens eine Alternative muss passen. Enthaltenes `None` wird rekursiv als Wert verglichen. |
| Klasse / Typ | `isinstance(actual, expected)`, einschließlich der Python-Unterklassenbeziehungen. |
| `re.Pattern` | `pattern.match(str(actual))`; `actual=None` passt nicht. Kein implizites `fullmatch`: für ein vollständiges Format ein Ende wie `$` angeben. |
| Callable | Wahrheitswert von `predicate(actual)`. `TypeError`, `ValueError`, `AttributeError`, `KeyError`, `IndexError` zählen als Mismatch; andere Exceptions propagieren. |
| Dictionary | Exakt gleiche Schlüsselmenge, danach rekursiver Vergleich der Werte. |
| Liste / Tupel | Gleiche Länge und rekursiver Vergleich nach Position. Listen und Tupel sind dabei austauschbar. |
| Sonstiger Wert | Python-Gleichheit (`==`), kein strikter Typvergleich. |

Ein `EvaluationTrace.evaluation` beschreibt den rohen Match auch für ein verbotenes Muster. Erst die Aggregation berücksichtigt `post.expect`.

## Ausnahmeverträge

`WorldState(raises=ExceptionExpectation(ValueError, match=r"^invalid order: \d+$"))`
verlangt eine geworfene `ValueError` oder Unterklasse. Das optionale Stringmuster
verwendet `re.search` auf `str(exception)`; Traceback-Notizen gehören nicht zur
verglichenen Meldung. Typ und Meldung müssen gemeinsam passen. Ein zurückgegebenes
Exception-Objekt ist weiterhin eine normale Rückgabe.

`raises` verlangt eine Unterklasse von `Exception`, keine Instanz und kein
`BaseException`. Ungültige Typen, Regex und gleichzeitig spezifizierte
`returns`/`raises` führen vor Target-Ausführung zu `TypeError` oder `ValueError`.
EBT validiert die veränderlichen Zustände vor jedem Lauf erneut.

Für „Rückgabe oder Exception“ werden zwei positive Post-Zustände angegeben.
Ein Post-Zustand ohne `raises` passt ausschließlich zu normaler Beendigung,
auch wenn `returns` ausgelassen ist. `raises` und `fs` im selben Zustand müssen
beide passen. Nach einer erfassten Exception wird der FS-Zustand vor dem
Aufräumen verglichen. Negative Ausnahmezustände verwenden dieselbe Match- und
Aggregationsregel wie negative Rückgabezustände.

Die Erfassung umschließt nur den eigentlichen Target-Aufruf. Import-/Auflösungs-,
Transport-, Arena-, Vergleichs- und Aufräumfehler erfüllen keinen Ausnahmevertrag.
`KeyboardInterrupt` und `SystemExit` werden nicht erfasst; in PyVenv bleiben
Prozessabbrüche wie bisher Arena-Systemfehler.

Direkte Ausführung und TempFS bewahren die transportierbare Exception-Instanz.
PyVenv überträgt mit allen drei Codecs Typnamen, Meldung und qualifizierte
Klassen-MRO als `RemoteException` (öffentlich aus `qb_cubie` importierbar).
`type_name`, `message` und `type_mro` beschreiben den entfernten Fehler; dessen
Klasse wird auf dem Host weder importiert noch instanziiert. Das Typmatching
verwendet dort die qualifizierten MRO-Namen. Dynamisch registrierte virtuelle
ABC-Unterklassen sind damit keine transportierte Unterklassenbeziehung.
Pytest-Bericht und JSON verwenden den beobachteten ursprünglichen Typnamen.

## Dateisystem und Arenen

`EvaluationTrace.diffs["fs"]` gliedert Abweichungen nach dem Zielpfad des Mappings.
Die Listen `missing`, `unexpected` und `modified` enthalten Pfade relativ zum
jeweiligen Vergleichsobjekt. Bei einer einzeln gemappten Datei bezeichnet `"."`
die Datei selbst, beispielsweise
`{"out/report.csv": {"modified": ["."]}}`. Zuvor stand hier der Basename der
Host-Referenz; Verbraucher strukturierter Einzeldatei-Diffs müssen diese Änderung
berücksichtigen. Verzeichnis-Diffs enthalten weiterhin die relativen Dateipfade.
Nicht ausführbare Vergleiche besitzen einen `error`-Eintrag mit dem Fehlergrund.

Der Pytest-Reporter führt FS-Abweichungen zu Workspace-Pfaden zusammen und zählt
gleiche Pfade innerhalb einer Kategorie nur einmal, auch bei überlappenden
Mappings. Die Pfade werden innerhalb der Kategorien sortiert. `max_diff_items`
begrenzt die ausgegebene Dateiliste; die Gesamtzahlen bleiben vollständig.
Vergleichsfehler erscheinen mit Zielpfad und Grund unabhängig von dieser Grenze
und von der Verbosity. Ein ausschließlich fehlgeschlagener Vergleich liefert
keine irreführende Zusammenfassung mit null Abweichungen. Die Formatierung greift
nicht erneut auf die Vergleichsdateien zu und funktioniert auch nach deren Löschung.

Einzelne gemappte Dateien werden byteweise verglichen. Bei gemappten Verzeichnissen vergleicht EBT rekursiv relative Datei- und Verzeichnispfade sowie Dateiinhalte, einschließlich leerer Unterverzeichnisse. Fehlende, zusätzliche und geänderte Einträge zählen als Abweichung. Ein Wechsel Datei ↔ Verzeichnis innerhalb eines gemappten Verzeichnisses am gleichen relativen Pfad wird als `modified` erfasst. Ein Typkonflikt des explizit gemappten Vergleichsobjekts selbst bleibt ein Vergleichsfehler mit `error`-Eintrag. Die Diff-Listen sind sortiert. Pfade außerhalb der angegebenen Vergleichspfade bleiben ungeprüft. `fs={".": "fixtures/post"}` vergleicht den gesamten Workspace gegen die Vorlage und arbeitet bei `TempFS` und `PyVenv` konsistent ohne Infrastruktur-Artefakte (`.venv`, IPC-Dateien oder `_cubie_phantom.py`) im Workspace.

Die Existenz eines ausdrücklich gemappten Verzeichnisses wird geprüft. Metadaten, Rechte und Symlink-Identität werden nicht verglichen; Symlinks werden entsprechend dem aufgelösten Datei-/Verzeichnistyp behandelt, unaufgelöste Links nicht erfasst. `FS_IGNORES` filtert Pfadsegmente samt Teilbaum. Beim Arena-Vergleich gelten `ARENA_IGNORES` und zusätzliche Filter für `.pyc` und `.dist-info`. Ein gleicher Dateibestand beweist weder identisches Laufzeitverhalten noch identische Abhängigkeiten.

Dateiinhalte werden bei jedem Vergleich neu in begrenzten Byteblöcken gelesen. Es gibt keinen persistenten, von Größe oder mtime abhängigen Vergleichscache. Das gilt für Einzeldateien, Verzeichnisbäume und Arena-Vergleiche. Gleichzeitig veränderte Dateien werden dadurch nicht zu einer atomaren Momentaufnahme; Referenzen müssen während des Vergleichs stabil bleiben.

Sammlungen von Hostpfaden werden nach Basename zusammengeführt. Unterschiedliche Quellen mit gleichem Basename führen vor Arena-Aufbau und Target-Ausführung zu `ValueError`. Die Meldung nennt Zustandsfeld, Index, Zielnamen und beide Quellen. Verwende für solche Fälle explizite, unterschiedliche Zielpfade, etwa `{"left/config.json": "a/config.json", "right/config.json": "b/config.json"}`. Wiederholungen desselben Pfads sind erlaubt; der Pfadvergleich erfolgt lexikalisch mit `pathlib.Path`, ohne Auflösung von Symlinks oder `..`.

Die Hydrierung von `pre.fs` begrenzt Schreibziele auf den Workspace. Absolute
Zielpfade, ausbrechende `..`-Komponenten und Symlinks oder Verzeichnis-Junctions,
die Schreibzugriffe nach außen umleiten, führen zu `ValueError`. Die Meldung nennt
das betroffene Mapping. Das gilt für EBT und direkte `arena.run()`-Aufrufe,
unabhängig von `expect=False` und `reporter=None`. Das Target startet bei einem
Hydrierungsfehler nicht; diese Aufrufe räumen den Workspace auch im Fehlerfall auf.
Bereits kopierte Workspace-Inhalte werden nicht atomar zurückgerollt.

Dateiquellen dürfen absolut oder relativ zum Host-CWD angegeben werden und müssen
vertrauenswürdig sein. Als Quelle ausdrücklich angegebene Symlinks werden beim
Kopieren dereferenziert. Symlinks innerhalb kopierter Verzeichnisbäume bleiben
erhalten, sofern sie auch am Ziel innerhalb des Workspace aufgelöst werden können.
Das gilt ebenfalls für interne Links auf noch nicht existierende Dateien.
Ausbrechende oder zyklische Linkketten werden vor Target-Ausführung abgewiesen;
auch spätere Mappings dürfen frühere Links nicht nach außen umlenken. Die
Hydrierungsprüfung gilt nicht für beliebige Target-Dateizugriffe zur Laufzeit.
Die getrennt neben dem fachlichen Workspace geklonte `PyVenv`-Basis (`.venv`) bleibt
eine vertrauenswürdige Eingabe und liegt außerhalb der Hydrierungsgrenze: Ihre
Interpreter-Links werden nicht pauschal verboten, können aber durch `pre.fs` weder
erreicht noch als Schreibziele nach außen genutzt werden (fachliche `pre.fs`-Pfade wie
`".venv"` oder `".venv/..."` landen ausschließlich im Workspace).

Auch `post.fs`-Schlüssel werden zweistufig per `STATE-GUARD` (`ValueError`) auf den
Workspace eingegrenzt: Bereits in `EBT._arrange()` (`_normalized_states()`, vor
`arena.setup()`, vor Mutation von `state.fs` und vor Target-Ausführung) sowie erneut
als Defense-in-Depth in `_ebt_evaluation.evaluate_fs()` (noch vor der Prüfung auf
fehlendes `outcome_fs`) weist `validate_fs_key()` Nicht-String-/`bytes`-Pfade,
Leerstrings (`""`), NUL-Bytes (`\x00`), absolute sowie Windows-Drive- und UNC-Pfade
(`/`, `\`, `C:\...`, `C:rel`, `\\server\share\...`) und lexikalische `..`-Ausbrüche
über POSIX- wie Backslash-Trenner ab. Bei der Auswertung prüft `_confine_fs_path()`
zusätzlich schrittweise Laufzeit-Symlinks (mit Schleifen-/Tiefenlimit `40`) und
Windows-Junctions gegen den aufgelösten Workspace-Root; Ausbrüche propagieren als
`ValueError("STATE-GUARD: ...")` unabhängig von `expect=False`, `reporter=None` und
Multiprocessing (bei Laufzeitausbrüchen nach Arena-Cleanup). Erlaubte relative Pfade
innerhalb des Workspace (einschließlich `"."` und intern auflösbarer `..`-Segmente wie
`"a/b/../c.txt"`) sowie interne Symlinks bleiben zulässig; der an Prädikate übergebene
`pathlib.Path` wird nicht vorab dereferenziert, sodass Symlink-Prüfungen wie
`p.is_symlink()` erhalten bleiben.

`TempFS` und `PyVenv` erhalten Benutzerrechte, verfügbare Netzwerkzugänge und Hostzugriffsmöglichkeiten. Temporäre Arbeitsordner und virtuelle Umgebungen sind keine OS-Sicherheitsgrenzen. Auch der Codec schafft keine solche Grenze. Pickle/Cloudpickle können bei der Deserialisierung Code ausführen. `CloudpickleCodec()` ist parameterlos und bietet keine Host-Dependency-Isolation (der frühere wirkungslose Platzhalter-Parameter `isolation` wurde entfernt).

`PyVenv(decontams=[...])` ersetzt ausschließlich ausdrücklich benannte Module.
Phantom-Aufrufe, Kontextmanager und Wahrheitswertprüfungen lösen `TypeError` aus.
Installierte Abhängigkeiten werden standardmäßig unverändert importiert.
Fehlt pytest, erlaubt eine begrenzte Importhilfe `fixture`, `mark` und `param`
im Modulrumpf, damit unabhängige Targets aus Testmodulen geladen werden können.
Diese Hilfe wird vor dem Target-Aufruf aus dem Importcache entfernt; lokale
Laufzeitimports sehen wieder die tatsächlichen Abhängigkeiten. Bereits im
Testmodul gebundene Platzhalter verweigern Laufzeitaufrufe. Importhilfen sind
keine Implementierung der ersetzten Bibliothek und entziehen keine OS-Rechte.

Die Arenen sind für vertrauenswürdige Konfigurationen, Targets und Rückgaben
vorgesehen. Die Pfadprüfung schützt vor Fehlkonfigurationen beim Kopieren; sie
schützt nicht gegen konkurrierende Manipulationen des Dateisystems. Nicht
vertrauenswürdiger generierter Code benötigt eine separate Sicherheitsgrenze mit
eigenen Zugriffsrechten. MessagePack ändert diese Anforderung nicht.

Beide Arenen unterstützen unter POSIX die optionalen Limits `timeout` (Sekunden)
und `max_output_bytes` (gemeinsames stdout/stderr-Budget). Ohne explizite Limits
bleiben Laufzeit und Ausgabepufferung unbegrenzt. Überschreitungen propagieren
als `TimeoutError` beziehungsweise `RuntimeError`, auch bei `EBT(expect=False)`.
Die Überwachung beendet bei Abbruch die Prozessgruppe und räumt anschließend
Workspace und IPC-Dateien auf. Details und Plattformgrenzen stehen im
[Arena-Handbuch](GUIDE_Arena-Management.md#laufzeit-und-ausgabe-begrenzen).
`PyVenv.setup()` prüft Codec-Pakete ausschließlich lesend; fehlende Pakete müssen
vorher ausdrücklich provisioniert werden.

## Tag-Metadaten (`TagMetadata`)

`EBT.tags`, `RBT.tags`, `ReviewData.tags` und `ReviewTrace.tags` teilen den zentralen Typ-Alias `TagMetadata = Mapping[str, Any] | Sequence[str] | None` aus `qb_cubie.core.protocols` (öffentlich re-exportiert als `qb_cubie.TagMetadata` und `qb_cubie.core.TagMetadata`, Standardwert überall `None`).

Die gemeinsame Funktion `validate_tags(value, field)` erzwingt an allen vier Stellen symmetrisch denselben `STATE-GUARD` und dieselbe flache Kopie-Normalisierung:

| Eingabe | Normalisiertes Ergebnis | Regel / Fehlerfall |
| --- | --- | --- |
| `None` | `None` | Standardwert; keine Tag-Metadaten gesetzt. |
| `Mapping[str, Any]` (z. B. `dict`, `MappingProxyType`) | Flache Kopie `dict[str, Any]` | Alle Schlüssel müssen `str` sein (`isinstance(key, str)`), Werte dürfen beliebig (`Any`) sein. Nicht-String-Schlüssel lösen `TypeError("STATE-GUARD: ...")` aus. |
| `Sequence[str]` (z. B. `list[str]`, `tuple[str, ...]`) | Flache Kopie `list[str]` | Alle Elemente müssen `str` sein (`isinstance(item, str)`). Nicht-String-Elemente lösen `TypeError("STATE-GUARD: ...")` aus. |
| Ausgeschlossene Sequenzen & sonstige Typen | — | `str`, `bytes`, `bytearray`, `memoryview`, `range` sowie nicht-sequentielle/sonstige Typen wie `set`, `frozenset`, `int` oder `bool` werden mit `TypeError("STATE-GUARD: ...")` abgewiesen. |

Durch die flache Kopie isolieren `EBT`, `RBT`, `ReviewData` und `ReviewTrace` den gespeicherten Tag-Container gegen spätere äußere Mutationen am ursprünglich übergebenen `dict` oder `list`. `EBT` und `RBT` validieren `tags` sowohl in `__init__()` als auch erneut in `_arrange()` vor jedem Lauf, sodass auch nachträgliche Attribut- oder In-Place-Mutationen (`case.tags = ...`, `case.tags.append(...)`) vor der Ausführung abgefangen werden; `ReviewData` und `ReviewTrace` validieren `tags` in `__post_init__()`.

In `RBT._report()` gilt bei der Tag-Weitergabe **Reviewer-Vorrang**: Liefert der Reviewer ein `ReviewData` mit `tags is not None` (einschließlich ausdrücklich leerer `{}` oder `[]`), bleiben dessen Tags erhalten und werden erneut über `validate_tags(..., "ReviewData.tags")` geprüft. Nur bei `ReviewData.tags is None` und gesetzten `RBT.tags` übernimmt `_report()` eine flache Kopie von `RBT.tags`, bevor das `ReviewTrace` erzeugt wird. `PytestReporter` gibt nichtleere Tags aus `ReviewData` oder `ReviewTrace` im Fehlerbericht als `Tags: k1=v1, k2=v2` (für Mappings) beziehungsweise `Tags: a, b` (für Sequenzen) aus; bei `None`, `{}` oder `[]` entfällt die `Tags:`-Zeile. `tags` erzeugen weder in `EBT` noch in `RBT` automatisch pytest-Marken.

## Wiederholte Läufe und historische Ergebnisse

Jeder `.run()`-Aufruf beginnt mit einer neuen Lauf-ID, leeren Traces und Outcomes sowie zurückgesetzter Bewertung und Laufzeit. Bei regulärem Abschluss liefert `EBT.run() -> RunTrace` den abgeschlossenen `RunTrace` (mit `evaluation: bool = False` als Standardfeldtyp) direkt zurück — symmetrisch zu `RBT.run() -> ReviewTrace`. Eine Instanz kann nacheinander wiederverwendet werden. Nach einem Ausführungsabbruch vor `_report()` bleibt `run_trace` `None`; nach einer Reporter-Assertion ist das abgeschlossene, fehlgeschlagene Ergebnis in `run_trace` verfügbar.

Zustandslisten, Quantor-Wrapper, `tags` (`TagMetadata`) und `expect`-Flags (`bool`-Typ sowie das Verbot von `expect=False` in `pre` und unter `post_quantor="exists"`) werden beim Aufbau der EBT-Instanz und vor jedem Lauf in `_arrange()` geprüft. FS-Kurzformen werden vor jedem Lauf auf Namenskollisionen und `post.fs`-Schlüssel lexikalisch auf Workspace-Confinement geprüft. Damit werden auch nachträgliche In-Place-Mutationen (etwa `case.post[0].expect = False`, `case.post.append(...)` oder ungültige Einträge in `case.tags`) vor der Ausführung validiert. Bei wiederholten `.run()`-Aufrufen ohne Neuzuweisung von `case.pre` bzw. `case.post` (sowie bei In-Place-Listenmutationen) bleiben explizit deklarierte Quantoren (`pre_quantor`, `post_quantor`) erhalten; wird `case.pre` oder `case.post` hingegen ohne Quantor-Dictionary neu zugewiesen (Einzel-`WorldState`, Liste oder `None`), setzt `_arrange()` den jeweiligen Quantor auf seinen Standardwert (`pre_quantor="all"`, `post_quantor="exists"`) zurück. Konfigurationsfehler propagieren unabhängig von `expect=False` und `reporter=None`.

Die Vorzustände werden vor der Target-Ausführung erfasst. Aufgezeichnete Zustände, verschachtelte Rückgabewerte, Diffs und die Arena-Metadaten werden mittels `deepcopy` von den gelieferten Objekten getrennt. Diese Objekte müssen tief kopierbar sein; Kopierfehler werden weitergegeben. Spätere Läufe und Änderungen an den ursprünglichen Daten verändern zurückgegebene Ergebnisse nicht. Die Ergebnis-Dataclasses sind weiterhin durch den Empfänger veränderbar. Workspace-Pfade sind keine archivierten Dateiinhalte.

Die gemeinsame Zielmenge wird nach der Zustandsnormalisierung und vor dem ersten
Target-Aufruf tief kopiert. Alle Eingänge eines Laufs verwenden diesen Stand.
Vor jedem Aufruf wird daraus die Vergleichserwartung erzeugt, die auch im Trace
steht. Änderungen an den ursprünglichen Post-Zuständen während der Ausführung
ändern weder die Vergleichsmatrix noch die Erwartungen dieses Laufs.
Prädikate erhalten den originalen Rückgabewert vor dessen historischer Kopie;
Identitätsprüfungen bleiben dadurch möglich. Funktionen werden von `deepcopy`
als Referenz übernommen: Closures, globale Variablen und externe Ressourcen
werden nicht eingefroren. Benutzerdefinierte Kopierlogik und veränderliche
Prädikate müssen entsprechend kontrolliert werden.

Proxies eines `multiprocessing.Manager`, etwa Events oder Barrieren in Argumenten, werden im Trace durch unveränderliche Referenzdaten (`resource_type`, `resource_id`) ersetzt. Das Target erhält weiterhin die lebenden Proxies. Der Trace dokumentiert deren Identität, nicht den veränderlichen Zustand des entfernten Objekts, und benötigt später keine Verbindung zum Manager.

Target und Arena werden weiterhin als übergebene Instanzen ausgeführt. Ihre eigenen Seiteneffekte, externe Ressourcen und bereits mutierte Target-Argumente werden zwischen Läufen nicht zurückgesetzt. Gleichzeitige `.run()`-Aufrufe auf derselben Instanz werden nicht unterstützt.

Für `RBT.run()` gilt analoge Lauf-Isolation: `_start_run()` vergibt vor jedem Lauf eine neue Lauf-ID (`cubie_review_<hex>`) und setzt `rbt.review_trace` (samt internem Laufzustand) auf `None` zurück. Scheitert `_arrange()`, `_review()` oder die `ReviewTrace`-Konstruktion, bleibt `rbt.review_trace` auf `None`; scheitert erst der Reporter (etwa `PytestReporter` bei `passed=False`), ist `rbt.review_trace` bereits befüllt. Bei regulärem Abschluss liefert `RBT.run()` das `ReviewTrace` zurück. `ReviewTrace.__post_init__()` validiert alle acht Felder (`run_id`, `check`, `target`, `reviewer_name`, `passed`, `report`, `tags`, `duration`) per `STATE-GUARD` und legt flache Kopien von `report` und `tags` an, sodass Top-Level-Mutationen zwischen `RBT`, `ReviewData` und früheren `ReviewTrace`-Instanzen isoliert bleiben. Ein `ReviewTraceReporter` muss `accepts_review_trace` strikt als boolesches `True` deklarieren (`is True`), sonst weist `RBT` den Reporter per `TypeError("STATE-GUARD: ...")` ab.

## Persistente Berichte (`JsonReporter`)

`JsonReporter(path)` unterstützt neben abgeschlossenen EBT-Läufen (`RunTrace`) auch RBT-Ergebnisse (`ReviewTrace` und alleinstehende `ReviewData`) sowie beliebige `ServiceReportProtocol`-Berichte; alle anderen Objekttypen werden mit `TypeError` abgewiesen. Alle drei Schemata verwenden `schema_version: 1` und werden atomar über `atomic_write_text` als UTF-8-JSON (`ensure_ascii=True`, `allow_nan=False`, `indent=2`, abschließendes `\n`) geschrieben.

Für **EBT (`RunTrace`)** speichert `JsonReporter(path)` Lauf-ID, Target, Laufzeit, `expect`, `pre_quantor`, `post_quantor`, Gesamtbewertung und alle Vergleichsspuren einschließlich positiver und negativer Post-Zustände. `pre`, `post`, `outcome` und aufgezeichnete Diffs bleiben nach Teardown auswertbar. Die Ausgabe liest weder Workspace noch Referenzdateien erneut. Dateien selbst werden nicht archiviert. Ausführungsabbrüche ohne abgeschlossenen `RunTrace` erzeugen keinen Bericht.

Für **RBT (`ReviewTrace` und alleinstehendes `ReviewData`)** deklariert `JsonReporter` `accepts_review_trace = True` (direkter Einsatz in `RBT(..., reporter=JsonReporter(path))` ebenso wie verzögertes `JsonReporter(path).report(trace)`). Das erzeugte Dokument besitzt `schema_version: 1`, `kind: "review"`, die Kontextfelder `run_id`, `target`, `check`, `reviewer_name`, `duration` sowie `passed`, `tags` und `report`. Bei alleinstehendem `ReviewData` werden die fünf Kontextfelder als `null` geschrieben. Vor jeder Serialisierung und Dateimutierung prüft `JsonReporter` alle Felder erneut über die `STATE-GUARD`-Validatoren (`validate_bool_expect`, `validate_review_report`, `validate_tags` sowie bei `ReviewTrace` zusätzlich `validate_non_empty_str`, `validate_optional_str`, `validate_str` und `validate_duration`): Nachträglich ungültig mutierte Objekte schlagen mit `TypeError` oder `ValueError` fehl, bevor eine Zieldatei geschrieben oder ersetzt wird. Die Felder `tags` und `report` werden über `_data()` JSON-sicher serialisiert — JSON-Primitive (`None`, `bool`, `int`, endliche `float`, `str`), Dictionaries mit Stringschlüsseln sowie Listen/Tupel bleiben direkt lesbar, während nicht-JSON-fähige Blattwerte (wie `Path`, `Exception`, nicht endliche Floats, Mengen oder benutzerdefinierte Objekte) über `_value()` sicher beschrieben und zyklische Referenzen als `{"kind": "cycle", "type": ...}` markiert werden.

Für **Services (`ServiceReportProtocol`, z. B. `ServiceReport`, `DocReport`, `DocFrameReport`)** serialisiert `JsonReporter` den Bericht über `qb_cubie.core.service_core.reporting.report_to_dict` im `schema_version: 1`-Service-Schema (siehe [Service-Core-Handbuch](../services/GUIDE_Service-Core.md)).

Rückgaben im EBT-Schema verwenden typisierte Knoten: `kind: "unspecified"` bezeichnet den
Sentinel; `kind: "value"` enthält `type` und `value`. Dadurch bleiben `None`,
`False`, `0` und leere Container unterscheidbar. Container enthalten rekursiv
typisierte Werte. Dictionaries mit Stringschlüsseln behalten ihre Schlüssel;
andere Dictionaries werden als Liste von Schlüssel-/Wertpaaren dargestellt.
Tupel und Mengen verwenden JSON-Listen mit qualifiziertem Python-Typnamen.
Zyklen werden mit `kind: "cycle"` beschrieben. Nicht endliche Floats und sonstige
Objekte erhalten eine begrenzte Darstellung (`kind: "description"`).

Typ-, Regex- und Callable-Muster tragen `kind: "pattern"`, Typ und Beschreibung.
Prädikate werden bei der Ausgabe nicht aufgerufen. Die Daten benötigen keine
ausführbare Deserialisierung und sind kein wieder ausführbarer Testvertrag.
Diff-Kategorien und relative Pfade bleiben direkt lesbar; nicht JSON-kompatible
Diff-Werte werden ebenfalls beschrieben. Erwartete Exceptions enthalten `type`
und `match`; beobachtete Exceptions `type` und `message`.

Der Reporter erhebt keine Assertion für ein fachliches Mismatch (`evaluation=False` oder `passed=False`). CI-Verbraucher
müssen `evaluation` beziehungsweise `passed` auswerten oder anschließend `PytestReporter().report(result)`
aufrufen (unterstützt für `RunTrace`, `ReviewTrace`, `ReviewData` und `ServiceReportProtocol`). Die Ausgabe ersetzt die Zieldatei erst nach abgeschlossener Validierung und vollständigem Schreiben;
Validierungs- und Schreibfehler propagieren und eine vorhandene Datei bleibt bei fehlgeschlagener
Validierung oder Ersetzung erhalten. Das Elternverzeichnis muss existieren. Derselbe Pfad wird
überschrieben; für historische Läufe sind getrennte Pfade zu verwenden.

## Backend-Fallback und Wiederholungen

Bei Multiprocessing werden Task-Ausnahmen einschließlich Target-, Arena- und
Prüffehlern ohne Backendwechsel weitergegeben. Das gilt auch dann, wenn ihr Typ
einem Infrastrukturfehler entspricht. Konfigurationsfehler und Aufräumfehler
lösen ebenfalls keine Wiederholung aus.

Ein Fallback ist bei `OSError` oder `BrokenProcessPool` während des Poolaufbaus
sowie bei `BrokenProcessPool` oder `pickle.PicklingError` aus Mapping oder
Ergebnistransport zulässig. Der fehlgeschlagene Prozessor wird deaktiviert.
Ein weiteres geeignetes Backend führt **alle Eingänge erneut** aus; partielle
Ergebnisse werden verworfen. Die Warnung dokumentiert vollständige Wiederholung
und mögliche doppelte Seiteneffekte. Es gibt kein Rollback und keine
Exactly-once-Garantie. Bereits gestartete Tasks können vor dem Backendwechsel
noch fertiglaufen. Tatsächlicher Prozessverlust lässt seine Ursache im Target
nicht zuverlässig erkennen.

Sind alle geeigneten Backends ausgefallen, bleibt die letzte Infrastruktur-
Ausnahme als Ursache des abschließenden `RuntimeError` erhalten. Details für
eigene Mapper und die Anforderungen an den Exception-Transport stehen im
[Multiprocessing-Handbuch](../dev/core/DEV-GUIDE_2-4_Multiprocessors.md#fehlerherkunft-und-wiederholungssemantik).

## Bekannte Abweichungen und praktische Folgen

- Zusätzliche Arena-Prozesse und pytest-xdist können die Last mehrerer Pools vervielfachen; `max_workers` begrenzt nur den jeweiligen EBT-Pool.
- Eine leere Linter-Diagnoseliste beweist keine allgemeine Fehlerfreiheit. Die Adapter (`MyPy`, `Pylint`, `Ruff`) prüfen Prozessstatus und Ausgabe gemäß dem [Linter-Handbuch](GUIDE_Linter.md). `AstLinter` und `CstLinter` halten `DEFAULT_EXCLUDES` (`.venv`, `__pycache__`, `.git`) per `keep_default_excludes=True` standardmäßig auch bei vorhandener `pyproject.toml` aktiv (Opt-out über `keep_default_excludes=False`); Ausschlussmuster bleiben jedoch reine Umfangsfilter und keine OS-Sicherheitsgrenze.

Diese Einschränkungen sind offene Implementierungsbefunde. Die beschriebene Handhabung begrenzt einzelne Fehlanwendungen, macht Cubie aber nicht zu einer allgemein verlässlichen Qualitätsinstanz.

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
