<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Arena-Management

![Cubie](../.assets/cubie-logo-written.png)

Arenen trennen die EBT-Orchestrierung von Aufbau und Ausführung einer Testumgebung. `TempFS` und `PyVenv` verwenden temporäre Arbeitsverzeichnisse und Kindprozesse. **Beide besitzen die Rechte des aufrufenden Benutzers und bilden keine OS-Sicherheitsgrenze.** Sie sind für vertrauenswürdigen Code vorgesehen. Die [Semantikreferenz](GUIDE_Contract-Semantics.md) definiert den Vertrag und seine Grenzen.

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

## TempFS: temporärer Datei-Workspace

`TempFS()` kopiert die in `pre.fs` gemappten Quellen in einen temporären Ordner und startet das Callable mit dem Host-Interpreter. Dessen installierte Pakete stehen weiterhin zur Verfügung. Der Arbeitsordner des Elternprozesses bleibt unverändert. Eine virtuelle Umgebung wird nicht kopiert.

Targets, Argumente, Rückgaben und übertragene Exceptions müssen mit Cloudpickle serialisierbar sein. Änderungen an übergebenen Python-Objekten und globalen Variablen werden nicht zurückgespiegelt. Die Ergebnisse sind deserialisierte Objekte mit eigener Identität. Für direkte Ausführung im aufrufenden Prozess kann EBT ohne Arena genutzt werden.

EBT prüft den Workspace vor dem Aufräumen. IPC-Dateien liegen außerhalb dieses Workspace. Ein vollständiges Dateibeispiel steht im [EBT-Nutzungshandbuch](GUIDE_EBT-Usage-Pattern.md). Jede gleichzeitig aktive Arena benötigt eine eigene Instanz.

Target-Exceptions werden mit einem Hinweis auf den Kindprozess-Traceback weitergegeben. Beendet sich der Kindprozess ohne vollständiges Ergebnis, meldet TempFS einen `RuntimeError`. EBT versucht auch bei Ausnahmen aufzuräumen. Das beseitigt den temporären Workspace, aber keine Seiteneffekte außerhalb dieses Verzeichnisses.

### `cwd`-Semantik: Kindprozess-Workspace vs. unverändertes Host-`cwd` in `post`-Prädikaten

> [!IMPORTANT]
> **Häufige Mentales-Modell-Falle (`TempFS`):** `TempFS` setzt ausschließlich das Arbeitsverzeichnis des **Kindprozesses** auf `workspace_path` (`cwd=self.workspace_path`). Das Arbeitsverzeichnis des aufrufenden **Host-/Elternprozesses** (`Path.cwd()`) wird niemals geändert — und **alle `post`-Prädikate sowie Host-seitigen Nachprüfungen laufen im Elternprozess**.

* **Im Target (Kindprozess):** Relative Pfade wie `Path("report.txt")` zeigen in den isolierten `TempFS`-Workspace.
* **In `post.returns`-Prädikaten oder nach `.run()` (Elternprozess):** Ein relatives `Path("report.txt")` sucht im **unveränderten Host-`cwd`**, nicht im temporären Workspace — es schlägt dort fehl oder liest versehentlich eine Host-Datei.
* **Korrektes Muster (`post.fs`):** Dateiprüfungen gehören deklarativ in **`post.fs`** mit relativem Workspace-Schlüssel (z. B. `post=WorldState(fs={"report.txt": lambda p: ...})`). `EBT` löst jeden Schlüssel pfad-eingegrenzt auf `workspace_path / key` auf und übergibt dem Prädikat den echten Workspace-`Path`, **bevor** `teardown()` den Ordner entfernt.

Das folgende ausführbare Beispiel zeigt, dass das Target in einem abweichenden Kindprozess-`cwd` schreibt, das Host-`cwd` frei von `report.txt` bleibt und `post.fs` die erzeugte Datei im Workspace prüft:

```python
from pathlib import Path
from qb_cubie import EBT, TempFS, WorldState

host_cwd = Path.cwd().resolve()


def write_in_arena() -> bool:
    Path("report.txt").write_text("arena-ok", encoding="utf-8")
    return Path.cwd().resolve() != host_cwd


trace = EBT(
    target=write_in_arena,
    arena=TempFS(),
    post=WorldState(
        returns=True,
        fs={"report.txt": lambda p: p.read_text(encoding="utf-8") == "arena-ok"},
    ),
).run()
print(f"passed={trace.evaluation} | host_has_report={Path('report.txt').exists()}")
```

<details>
<summary>Ergebnis</summary>

```text
passed=True | host_has_report=False
```
</details>

## Pfadgrenzen der Hydrierung

`TempFS` und `PyVenv` erlauben für `pre.fs` relative Ziele innerhalb des Workspace,
etwa `{"nested/input.txt": "/host/fixtures/input.txt"}`. Hostquellen dürfen absolut
oder relativ zum Host-CWD angegeben werden und werden kopiert. Absolute Ziele und
ausbrechende `..`-Pfade werden mit `ValueError` und dem betroffenen Mapping
abgewiesen. Das gilt auch für direkte `arena.run()`-Aufrufe. Bei einem Fehler
startet das Target nicht; EBT und `arena.run()` räumen den Workspace auf.

Die Prüfung erfasst auch rekursive Kopien, vorhandene Ziel-Symlinks und
Verzeichnis-Junctions sowie Links in kopierten Bäumen. Relative interne Links
bleiben erhalten, einschließlich interner Links auf noch nicht existierende
Dateien. Linkketten werden nach Abschluss aller Mappings erneut geprüft;
ausbrechende und zyklische Ketten sind ungültig. Die vertrauenswürdige PyVenv-Basis
darf weiterhin Interpreter-Links nach außen enthalten; ihr Klon (`.venv`) liegt getrennt
neben dem fachlichen `workspace_path`, sodass die `pre.fs`-Hydrierung diese Basis-Links
nicht erreichen und keine Hostdateien über sie verändern kann.

Diese Kopiergrenze entzieht Targets keine Rechte. Quellen, Konfigurationen,
Basisumgebungen, Targets und IPC-Rückgaben müssen vertrauenswürdig sein. Targets
können weiterhin absolute Hostpfade, geerbte Umgebungsvariablen und Netzwerkzugänge
nutzen. Die Prüfung bietet keinen Schutz vor gleichzeitig manipulierten
Dateisystempfaden und ist keine Ausführungsumgebung für nicht vertrauenswürdigen
generierten Code. Details stehen in der
[Semantikreferenz](GUIDE_Contract-Semantics.md#dateisystem-und-arenen).

## PyVenv: kopierte virtuelle Umgebung

`PyVenv(env_path=None)` kopiert eine vorhandene virtuelle Umgebung in ein getrenntes Verzeichnis (`.venv`) neben dem fachlichen Workspace (`workspace/`) und hält IPC-Dateien sowie `_cubie_phantom.py` in einem temporären Laufzeitverzeichnis außerhalb des Workspace (analog `TempFS`), sodass vollständige Workspace-Vergleiche `fs={".": ...}` und Namenskollisionen konfliktfrei funktionieren. Das Target startet mit dem Interpreter der geklonten `.venv`. Ohne `env_path` greift `default_arena_path()`: Ist `QB_CUBIE_DEFAULT_ARENA` gesetzt, wird dieser Pfad verwendet; andernfalls zeigt der Standard auf ein interpreter-spezifisches Verzeichnis im Benutzer-Cache (z. B. `~/.cache/qb-cubie/arenas/py3.13-empty` bzw. `$XDG_CACHE_HOME`), vollständig außerhalb des Core-Pakets. Ein String in `pre.arena` überschreibt bei aktiver `PyVenv` den Basispfad. Er erzeugt selbst keine ausführbare Arena.

Die Basis muss zur Maschine und zum Interpreter passen. Basisumgebungen werden nicht versioniert und nicht im Core-Paket gehalten; auch der Standardpfad von `PyVenv()` muss vor der ersten Nutzung lokal provisioniert werden (z. B. über `ArenaBuilder().build()` oder `scripts/provision_test_arenas.py`). `setup()` prüft die Codec-Anforderungen ausschließlich lesend. Bei fehlenden oder unpassenden Paketen bricht es vor dem Kopieren mit einem Hinweis auf den `ArenaBuilder` ab. Es startet keinen Installer und verändert die Basis nicht.

Nach dem Kopieren passt `setup()` übliche Python-Einstiegsskripte an den Klon an: absolute POSIX-Python-Shebangs, `/bin/sh`-Trampoline mit `'''exec'` sowie unter Windows verifizierte `uv`-PE-Ressourcen-Trampolines (`UV_TRAMPOLINE_KIND`/`UV_PYTHON_PATH`) und `distlib`/`pip`-Wrapper (`MZ + #! + ZIP`). Damit funktionieren auch Pfade mit Leerzeichen und langen Interpreterpfaden. Die Basis bleibt unverändert. Nicht unterstützte ausführbare Skripte mit Basisreferenzen (einschließlich `\`-Pfaden) sowie alle übrigen nativen `.exe`-Launcher ohne unterstütztes `uv`-/`distlib`-Python-Format werden vor dem Target-Aufruf mit `RuntimeError` abgelehnt. Die Python-Interpreter selbst (inklusive Windows-Varianten wie `pythonw3.x.exe`, `python3.xt.exe` oder `python_d.exe`) sind von dieser `.exe`-Einschränkung ausgenommen. Absolute interne Skriptlinks (auch über aufgelöste Root-Symlinks wie `/var` $\to$ `/private/var` unter macOS) werden auf den Klon umgebogen; externe Skriptlinks sowie ausbrechende relative Trampoline-Ziele (`..`) werden abgelehnt.

Das ist eine begrenzte Unterstützung kopierter Umgebungen, keine allgemeine Relokation beliebiger Venvs. Aktivierungsskripte werden nicht für eine interaktive Shell angepasst; PyVenv setzt `PATH` und `VIRTUAL_ENV` selbst. Absolute Pfade in Paketdaten, nativen Bibliotheken oder Anwendungscode werden nicht umgeschrieben. Für nicht unterstützte Launcher eine passende Basis ohne diese Launcher provisionieren und das Modul über `sys.executable -m ...` aufrufen.

Der `ArenaBuilder` wird direkt über `from qb_cubie import ArenaBuilder` importiert (der bisherige Modulpfad `qb_cubie.core.arenas.pyvenv` bleibt kompatibel). `ArenaBuilder(path).with_packages([...]).build(codec=codec)` erzeugt beziehungsweise ergänzt eine Basis und liefert ein `PyVenv`-Objekt mit diesem Codec. Ohne Codec gilt `MSGspecCodec`. Der Builder installiert auch dessen Anforderungen. Er benötigt `uv` im `PATH` und verwendet den aufrufenden Python-Interpreter für neue Umgebungen. Provisionierung ist ein ausdrücklicher Vorbereitungsschritt und kann schreiben sowie Netzwerkzugriff benötigen.

```python
from qb_cubie import ArenaBuilder, CloudpickleCodec

# Einmaliger Installationsschritt vor den Tests:
arena = ArenaBuilder(".arenas/my_env").with_packages([
    "cloudpickle==3.1.2",
]).build(codec=CloudpickleCodec())
print(type(arena).__name__)
```

<details>
<summary>Ergebnis</summary>

```text
PyVenv
```
</details>

Bei späteren Läufen genügt `PyVenv(".arenas/my_env", codec=CloudpickleCodec())`. Ein Wechsel des Codecs kann erneute ausdrückliche Provisionierung erfordern. Auch ein Basispfad aus `pre.arena` muss bereits vollständig vorbereitet sein.

### Provisionierung der Testbasen

Nach `uv sync --locked --group dev` im Repository ausführen:

```bash
.venv/bin/python scripts/provision_test_arenas.py
```

```bash
.venv/bin/python -m pytest -q
```

Unter Windows den Projektinterpreter `.venv\Scripts\python.exe` verwenden. Das Skript erzeugt folgende ignorierten Verzeichnisse:

| Basis | Pakete zusätzlich zur Python-Standardbibliothek |
| --- | --- |
| Benutzer-Cache `qb-cubie/arenas/py<major>.<minor>-empty` (`PyVenv()`-Standard, über `QB_CUBIE_DEFAULT_ARENA` überschreibbar) | `msgspec==0.22.0`, `cloudpickle==3.1.2` |
| `tests/.arenas/empty_venv` | dieselben Codec-Pakete |
| `tests/.arenas/cowsay_env` | Codec-Pakete und `cowsay==6.1` |
| `tests/.arenas/linter_env` | Codec-Pakete und `pylint==4.1.3` samt Abhängigkeiten |

Die Codec- und Pylint-Versionen entsprechen `uv.lock`; transitive Arena-Abhängigkeiten löst `uv` während der Provisionierung auf. Das Skript darf wiederholt werden und installiert nur bei nicht erfüllten Anforderungen. Es entfernt keine zusätzlichen Pakete aus bestehenden Basen. Für einen sauberen Neuaufbau die betreffenden generierten Verzeichnisse entfernen und das Skript erneut aufrufen, insbesondere nach einem Python- oder Maschinenwechsel. Provisionierung vor parallelen Testläufen abschließen; nicht gleichzeitig auf dieselben Basen provisionieren.

Pytest ruft die Provisionierung nicht automatisch auf. Die Tests für Paketmutationen installieren beziehungsweise deinstallieren absichtlich `cowsay` **im temporären Klon** und benötigen weiterhin `uv` sowie einen passenden Paketcache oder Netzwerkzugriff. Die Offline-Regressionen in `tests/test_offline_core.py` verwenden eigene Fixtures ohne Download.

Eine Umgebungsänderung kann über `post.arena` gegen einen vorhandenen Vergleichspfad geprüft werden. Der Vergleich ignoriert unter anderem Startskripte, Caches und `.dist-info`. Ein solcher Dateiabgleich beweist keine semantische Gleichheit oder korrekte Paketauflösung.

## Codecs und Prüfprädikate

`PyVenv` nutzt standardmäßig `MSGspecCodec`. Er transportiert unterstützte Daten über MessagePack und löst Target-Referenzen über Modul und qualifizierten Namen auf. Zielmodule müssen in der Ausführungsumgebung erreichbar sein. `PickleCodec` und `CloudpickleCodec` bieten andere Serialisierungsmöglichkeiten; Cloudpickle unterstützt beispielsweise viele lokale Funktionen und komplexere Objektzustände.

Die Wahl hängt von den **übertragenen** Targets, Argumenten und Rückgaben ab. Ein Lambda in `post.returns` oder `post.fs` wird beim normalen Arena-Lauf erst im Elternprozess ausgewertet und erfordert für sich keinen Cloudpickle-Codec. Bei zusätzlichem EBT-Multiprocessing muss allerdings auch der Aufgabenkontext zwischen Workern übertragen werden.

Pickle und Cloudpickle können bei der Deserialisierung Code ausführen. MessagePack vermeidet diesen konkreten Mechanismus, entzieht dem Target aber keine Hostrechte und schützt nicht vor gefälschten Ergebnissen. `CloudpickleCodec()` ist parameterlos (wie `PickleCodec()` und `MSGspecCodec()`) und bietet keine Host-Dependency-Isolation; der frühere wirkungslose Platzhalter-Parameter `isolation` wurde entfernt.

## Laufzeit und Ausgabe begrenzen

Beide Arenen akzeptieren die optionalen Schlüsselwortargumente `timeout`
(positive, endliche Sekunden) und `max_output_bytes` (nichtnegative ganze Zahl).
`None` deaktiviert das jeweilige Limit; standardmäßig sind beide deaktiviert.
Beispielsweise führt diese Arena jeden Target-Aufruf mit höchstens fünf Sekunden
Laufzeit und zusammen 64 KiB stdout/stderr aus:

```python
from qb_cubie import EBT, TempFS, WorldState

result = EBT(
    target=lambda: "fertig",
    arena=TempFS(timeout=5, max_output_bytes=65536),
    post=WorldState(returns="fertig"),
).run()
print(result.evaluation)
```

<details>
<summary>Ergebnis</summary>

```text
True
```
</details>

Für eine vorbereitete Umgebung gilt entsprechend
`PyVenv(".arenas/my_env", timeout=5, max_output_bytes=65536)`.
Die Limits gelten auch bei direktem `arena.run(...)`. Die Frist beginnt vor dem
Start des Runner-Prozesses und umfasst dessen Ausführung und das Schreiben der
IPC-Rückgabe; Aufbau, Hydrierung, Klonen und Deserialisierung im Elternprozess
sind nicht eingeschlossen. Jeder Eingang erhält eine eigene Frist.

Das Ausgabelimit zählt rohe Bytes beider Streams gemeinsam, einschließlich
nativer Ausgabe und Ausgabe von Nachkommen mit geerbten Kanälen. Genau das
Budget ist erlaubt; `0` erlaubt nur stille Targets. Die Kanäle werden gleichzeitig
gelesen, und mit aktivem Ausgabelimit bleibt die Puffergröße proportional zum
Budget. TempFS gibt erfasste Ausgabe erst nach Prozessende weiter; PyVenv hält
sie für seine Fehlerdiagnose vor. Bei Überschreitung wird die Ausgabe verworfen
und eine kurze Fehlermeldung zurückgegeben.

Ein Timeout löst `TimeoutError` aus, eine Ausgabeüberschreitung `RuntimeError`.
Auch `EBT(expect=False)` wandelt solche Abbrüche nicht in einen Erfolg um.
Die Überwachung beendet bei Abbruch unter POSIX (Linux/macOS) die eigene Prozessgruppe mit `SIGTERM` und nach bis zu 0,2 Sekunden mit `SIGKILL`; unter Windows beendet sie den Prozessbaum über ein Win32-Job-Object (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` / `TerminateJobObject`) bzw. `taskkill /F /T /PID` als Fallback. Das gilt auch bei unterbrochener Überwachung und wenn der Runner bereits beendet ist, aber Nachkommen die Pipes offen halten. Die Arena räumt anschließend Workspace (einschließlich schreibgeschützter Dateien) und IPC-Dateien auf. Die Beendigung und das Aufräumen können zusätzlich zur Frist Zeit benötigen.

Die neuen Limits werden sowohl unter POSIX (Linux/macOS) als auch unter Windows unterstützt; ausschließlich sonstige, nicht unterstützte Plattformen lehnen gesetzte Limits vor der Ausführung mit `NotImplementedError` ab. Aufrufe ohne Limits behalten ihr bisheriges Verhalten auf allen Plattformen. Gezielt vom Job-Object bzw. aus der Prozessgruppe ausgebrochene Prozesse werden nicht erfasst. Dateiausgabe, IPC-Dateigröße und Speicher des Targets werden nicht begrenzt.

## Grenzen von Isolation und Reproduzierbarkeit

Targets können absolute Hostpfade, geerbte Umgebungsvariablen und verfügbare Netzwerkzugänge nutzen. Die `pre.fs`-Hydrierung begrenzt Schreibziele strikt auf den fachlichen Workspace (absolute Pfade und ausbrechende `..`-Pfade werden mit `ValueError` abgelehnt); laufende Targets selbst behalten jedoch die vollen Host-OS-Rechte des aufrufenden Benutzers.

`PyVenv(decontams=[...])` ersetzt ausschließlich die ausdrücklich genannten Module durch Import-Platzhalter. Deren Aufruf, Kontextmanager-Nutzung oder Wahrheitswertprüfung scheitert mit `TypeError`; relevante Prüfungen können dadurch nicht stillschweigend verschwinden. Standardmäßig werden installierte Abhängigkeiten unverändert geladen. Fehlt pytest, unterstützt eine begrenzte Hilfe `fixture`, `mark` und `param` im Modulrumpf beim Laden von Testmodulen. Sie wird vor dem Target-Aufruf aus dem Importcache entfernt; gebundene Platzhalter verweigern Laufzeitaufrufe. Für echte pytest-Aufrufe muss pytest in der Basis installiert sein. Diese Importanpassungen entziehen keine Rechte. `PATH` und `VIRTUAL_ENV` wählen eine Umgebung aus, sie erzwingen keine OS-Isolation.

Ohne explizite Limits kann ein hängendes Target den Lauf blockieren; `PyVenv`
puffert dann stdout und stderr vollständig. Zusätzliche Worker, pytest-xdist und
Arena-Unterprozesse können die Ressourcenlast vervielfachen. Der
Multiprocessing-Fallback kann Aufgaben nach Fehlern erneut ausführen und
Seiteneffekte wiederholen.

`DockerArena` und `VmArena` sind nicht implementiert und nicht Teil der öffentlichen API. Die [Virtualisierungsentwürfe](../feature-drafts/virtualization/README.md) beschreiben geplante Funktionen. Aussagen daraus gelten nicht für die vorhandenen Arenen.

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
