<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-banner.png" -->
<div align="center">

# Quick-Start unter Windows

![Cubie](.assets/cubie-banner.png)

**Ein Handbuch für Einsteiger und Experten zur schnellen Installation, IDE-Einrichtung und ersten Verifikation von `qb-cubie` unter Windows.**

Dieser Leitfaden führt dich Schritt für Schritt durch eine saubere Installation von `qb-cubie` mithilfe des Paket- und Projektmanagers `uv`. Ziel ist ein reproduzierbares Setup ohne `PATH`-Chaos, Versionskonflikte oder verirrte `pip`-Pakete.

---

> [!WARNING]  
> **Hinweis zum Erprobungsstand (Disclaimer):**  
> Der hier beschriebene Installationsweg über `winget` und `uv` wurde vom Projekt-Verantwortlichen unter Windows erfolgreich verifiziert, **ist jedoch noch nicht umfangreich auf unterschiedlichen Windows-Konfigurationen getestet worden**.  
>
> Sollten bei dir Reibungspunkte, abweichende Pfad-Effekte oder Fehlermeldungen auftreten, **melde dich bitte direkt mit einem Issue im Repository**, damit wir diesen Leitfaden und die Windows-Unterstützung gezielt verbessern können.

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](../README.md) • [QA-Handbuch](./GUIDE_Quality-Assurance.md) • [DocEnsurance](./services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->

## 1. Der 5-Minuten-Schnellstart (Empfohlener Weg)

Unter Windows scheitert der Einstieg in Python-Projekte selten am Code selbst, sondern meist an mehreren parallel installierten Python-Versionen oder nicht aktualisierten Umgebungsvariablen (`PATH`). Mit **`uv`** umgehst du diese Stolpersteine: `uv` bringt auf Wunsch direkt eine saubere Python-Toolchain mit und kapselt dein Projekt zuverlässig in einer lokalen `.venv`.

### Schritt 1: `uv` über `winget` installieren

Öffne die **Windows PowerShell** (ein normales Benutzerfenster genügt, Administratorrechte sind in der Regel nicht nötig) und installiere `uv` über den offiziellen Windows-Paketmanager:

```powershell
winget install --id=astral-sh.uv -e
```

### Schritt 2: Terminal und IDE neu starten (Wichtig!)

Schließe nach der Installation **alle offenen PowerShell-Fenster sowie deine IDE (z. B. PyCharm)** vollständig und öffne sie neu.

> [!IMPORTANT]
> **Warum dieser Neustart Pflicht ist:** Windows aktualisiert bei der Installation den `PATH` in der Benutzer-Registry. Bereits laufende Programme (dein altes Terminal und ein geöffnetes PyCharm) behalten jedoch ihre beim Start kopierte Umgebung und erkennen den Befehl `uv` erst nach einem Neustart.

Prüfe im frisch geöffneten Terminal, ob `uv` erkannt wird:

```powershell
uv --version
```

### Schritt 3: Projektumgebung anlegen und `qb-cubie` installieren

Wechsle in der PowerShell in deinen Projektordner, erzeuge eine isolierte virtuelle Umgebung und füge `qb-cubie` hinzu:

```powershell
cd ~\PycharmProjects\dein-projekt
uv venv
uv add qb-cubie
```

*(Hinweis: Falls dein Ordner noch keine `pyproject.toml` besitzt, initialisiere das Projekt vorher kurz mit `uv init --bare` oder installiere direkt in die Umgebung mit `uv pip install qb-cubie`.)*

### Schritt 4: Rauchtest (Erster `EBT`-Vertrag)

Prüfe abschließend mit einem minimalen Vertrag, ob `qb_cubie` sauber importiert und ausgeführt wird:

```python
from qb_cubie import EBT, WorldState


def ping(msg: str) -> str:
    return f"pong: {msg}"


trace = EBT(
    target=ping,
    pre=WorldState(args="windows"),
    post=WorldState(returns="pong: windows"),
).run()

print(f"Cubie bereit: {trace.evaluation}")
```

<details>
<summary>Ergebnis</summary>

```text
Cubie bereit: True
```
</details>

**Kurz erklärt für Windows- und Python-Einsteiger:**
* **`winget`** ist der eingebaute App- und Paketmanager von Windows (ähnlich wie `apt` unter Ubuntu oder `brew` unter macOS). Mit `--id=astral-sh.uv -e` installierst du exakt das offizielle `uv`-Paket ohne Verwechslungsgefahr.
* **`.venv` (Virtuelle Umgebung)** ist ein eigener, abgeschotteter Ordner direkt in deinem Projektverzeichnis. Alles, was du dort installierst, bleibt sauber in diesem Projekt und vermischt sich nicht mit anderen Python-Installationen auf deinem Rechner.
* **`uv run ...`** (z. B. `uv run pytest` oder `uv run python mein_skript.py`) startet Befehle automatisch mit dem richtigen Python aus deiner `.venv`, selbst wenn du die Umgebung im Terminal gerade nicht manuell aktiviert hast.

---

## 2. IDE-Einrichtung: PyCharm unter Windows

Gerade wenn PyCharm schon vor längerer Zeit auf einem Windows-Rechner eingerichtet wurde, verweist die IDE oft noch auf veraltete globale Python-Pfade oder zeigt ungewohnte Standard-Layouts. So verbindest du dein Projekt sauber mit der neuen Umgebung:

1. **Interpreter verknüpfen:** Öffne in PyCharm **File | Settings | Project: `<Projektname>` | Python Interpreter**.
2. Klicke oben rechts auf **Add Interpreter | Add Local Interpreter...** (bzw. **Select Existing**).
3. Wähle den Typ **Virtualenv Environment** (oder *Custom Environment*) und navigiere zu der neu angelegten Datei im Projektordner:
   ```text
   <Projektordner>\.venv\Scripts\python.exe
   ```
4. **Integriertes Terminal aktualisieren:** Schließe bereits geöffnete Terminal-Tabs unten in PyCharm über das kleine `x`-Symbol und öffne mit `+` ein neues Terminal. Jetzt steht `(.venv)` am Zeilenanfang und `uv` ist direkt verfügbar.

---

## 3. Troubleshooting & Typische Windows-Stolpersteine

Wenn es an einer Stelle hakt, hilft dir diese Übersicht bei der schnellen Diagnose:

| Symptom / Fehlermeldung | Ursache | Schnelle Lösung |
| :--- | :--- | :--- |
| `uv : Die Benennung "uv" wurde nicht ... erkannt` (`CommandNotFoundException`) | `uv` ist noch nicht installiert oder das Terminal wurde nach `winget install` noch nicht neu gestartet. | `winget install --id=astral-sh.uv -e` ausführen und **Terminal + PyCharm komplett neu starten**. |
| `pip install qb-cubie` lief durch, aber beim Start folgt `ModuleNotFoundError: No module named 'qb_cubie'` | `pip` hat das Paket in ein anderes globales Python-Verzeichnis installiert als der Interpreter, mit dem du startest. | Statt losem `pip` konsequent `uv add qb-cubie` und `uv run pytest` (oder `.\.venv\Scripts\python.exe -m pytest`) nutzen. |
| PowerShell blockiert `.\.venv\Scripts\Activate.ps1` (`PSSecurityException` / `ExecutionPolicy`) | Windows verbietet standardmäßig das Ausführen lokaler PowerShell-Skripte. | Entweder ganz auf manuelles Aktivieren verzichten und `uv run ...` nutzen, oder einmalig `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` setzen. |
| `winget` wird auf älterem Windows 10 nicht gefunden | Der *App-Installer* aus dem Microsoft Store ist veraltet oder fehlt. | Den offiziellen Standalone-Installer nutzen: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` (danach Terminal neu starten). |

---

## 4. Für Experten: Windows-Internals & Cubie-Arenen

Wer von Linux oder macOS auf Windows wechselt, stößt bei Python-Tooling und Test-Isolation auf ein paar plattformspezifische Eigenheiten, die es gut zu kennen lohnt:

* **Umgebungs-Propagation (`WM_SETTINGCHANGE`):** Installer wie `winget` schreiben den neuen Pfad in `HKCU\Environment` und senden eine `WM_SETTINGCHANGE`-Broadcast-Nachricht. Der Windows Explorer übernimmt diese Änderung für neu gestartete Prozesse; laufende Shells (PowerShell, CMD) und IDEs (PyCharm) erben ihren Environment-Block jedoch beim Prozessstart und aktualisieren ihn nicht rückwirkend.
* **Verzeichnisstruktur von Virtual Environments:** Anders als unter POSIX-Systemen (`.venv/bin/python`) legt Python unter Windows die ausführbaren Dateien unter `.venv\Scripts\python.exe` ab. `uv run` abstrahiert diesen Unterschied plattformübergreifend weg.
* **Isolierte Arenen (`TempFS` und `PyVenv`) unter Windows:**
  * **Dateisperren (*File Locking*):** Windows sperrt geöffnete Dateien und laufende Executables strikt gegen Löschen oder Umbenennen. Achte in eigenen Tests innerhalb von `TempFS` darauf, geöffnete Datei-Handles (`with open(...)`) und Subprozesse sauber zu schließen, bevor die Arena beim Verlassen des Kontexts aufräumt.
  * **Symlinks vs. Kopien:** Ohne aktivierten *Windows-Entwicklermodus* benötigen symbolische Links unter Windows erhöhte Rechte. `uv` weicht automatisch auf Hardlinks oder schnelle Copy-on-Write-Strategien aus; falls eigene Tests in `TempFS` gezielt Symlinks anlegen, empfiehlt sich der Windows-Entwicklermodus (*Einstellungen $\to$ System $\to$ Für Entwickler*).
  * **Pfadlängen (`MAX_PATH`):** Sehr tief verschachtelte `TempFS`- oder `PyVenv`-Pfade können bei älteren Windows-APIs an die 260-Zeichen-Grenze stoßen. Halte Projektwurzeln daher möglichst kurz (z. B. `C:\dev\qb-cubie`).

---

## 5. Spickzettel: Linux/macOS vs. Windows PowerShell

| Aufgabe | Linux / macOS (`bash` / `zsh`) | Windows (`PowerShell`) |
| :--- | :--- | :--- |
| `uv` installieren | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `winget install --id=astral-sh.uv -e` |
| Umgebung anlegen | `uv venv` | `uv venv` |
| Umgebung manuell aktivieren | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| `qb-cubie` hinzufügen | `uv add qb-cubie` | `uv add qb-cubie` |
| Tests ausführen (ohne Aktivierung) | `uv run pytest` | `uv run pytest` |
| Direktpfad zum Python-Interpreter | `.venv/bin/python` | `.venv\Scripts\python.exe` |

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](./GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](./GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](./GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](./GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](./GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](./GUIDE_TGD.md)  

[↦ | Service-Core | ↤](./services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](./services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](./services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](./README.md)  
[↦ | Core-Dokumentation | ↤](./core/README.md)  
[↦ | Entwicklerdokumentation | ↤](./dev/README.md)  
[↦ | Core-Internals | ↤](./dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](./misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](./feature-drafts/virtualization/README.md)  

</div>
<!-- /qb:frame -->