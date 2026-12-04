<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Bekannte Fehler und Einschränkungen (`KNOWN_ISSUES.md`)

![Cubie](./docs/.assets/cubie-logo-written.png)

Zentrale Übersicht über offene Bugs und bekannte Einschränkungen in `qb-cubie`.  
Hinweise zum Eintragen und Pflegen neuer Bugs stehen im [DEV-GUIDE: Bugs dokumentieren](./docs/dev/DEV-GUIDE_Write-down-the-bugs.md); behobene Bugs werden im [Archiv behobener Bugs](./docs/misc/lake/SOLVED_ISSUES.md) bzw. im [CHANGELOG](./CHANGELOG.md) geführt.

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

## Offene Bugs

### [BUG-012] Paket `qb_cubie` liefert keine PEP-561-Markerdatei `py.typed` aus

- **Status:** Offen
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/py.typed` & `pyproject.toml` (`[tool.setuptools.package-data]`)
- **Umgebung / Version:** `v0.1.5`, Python `>=3.13`, MyPy (plattformunabhängig)

**Ist-Verhalten:**  
Das installierte Paket `qb_cubie` enthält keine leere `py.typed`-Markerdatei gemäß PEP 561. Typprüfer wie `mypy` behandeln `qb_cubie` in Drittprojekten daher als ungetyptes Drittpaket (`import-untyped`), sofern dort nicht explizit `follow_untyped_imports = true` (oder `ignore_missing_imports = true`) konfiguriert wird.

**Soll-Verhalten:**  
`src/qb_cubie/py.typed` existiert als leere Markerdatei und wird über `[tool.setuptools.package-data]` (`"qb_cubie" = ["py.typed"]`) im gebauten Wheel und sdist ausgeliefert, sodass Drittprojekte ohne Zusatzkonfiguration volle MyPy-Typprüfung erhalten.

**Reproduktion:**  
In einem externen Projekt mit installiertem `qb-cubie` (`v0.1.5`) und Standard-MyPy-Konfiguration (ohne `follow_untyped_imports = true`):
```bash
mypy -c "import qb_cubie"
```
$\to$ Meldet `error: Skipping analyzing "qb_cubie": module is installed, but missing library stubs or py.typed marker  [import-untyped]`.

**Workaround:**  
In der MyPy-Konfiguration des Drittprojekts `follow_untyped_imports = true` setzen.

**Hinweise / Ursache:**  
In `src/qb_cubie/` fehlt die Datei `py.typed`, und in `pyproject.toml` ist `[tool.setuptools] include-package-data = false` gesetzt, während `[tool.setuptools.package-data]` bislang nur `"cubie_benchmarks" = ["data/**/*"]` aufführt.

---

### [BUG-011] Release- und PyPI-Publikations-Workflow läuft bei Tag-Push parallel zur CI-Matrix ohne auf alle Checks zu warten

- **Status:** Offen
- **Schweregrad:** Hoch
- **Bereich:** `.github/workflows/release.yml` & `.github/workflows/ci.yml`
- **Umgebung / Version:** `v0.1.5` / Commit `76129529`, GitHub Actions

**Ist-Verhalten:**  
Beim Push eines Release-Tags (`v*`) starten `.github/workflows/release.yml` (`on: push: tags: ['v*']`) und `.github/workflows/ci.yml` (`on: push:`) unabhängig und parallel. Der Job `release` in `release.yml` baut sdist/wheel, führt lediglich `python scripts/check_wheel.py dist` auf `ubuntu-latest` aus und erstellt direkt das GitHub Release; unmittelbar danach (`needs: release`) veröffentlicht `pypi-publish` das Paket auf PyPI. Weder `release` noch `pypi-publish` wartet auf den Abschluss der CI-Matrix (`docs`, `wheel` und `tests` über `ubuntu-24.04`, `macos-15`, `windows-2022` und Python `3.13`/`3.14` in `ci.yml`). Dadurch können ein GitHub Release und ein PyPI-Upload erfolgen, bevor alle CI-Checks durchgelaufen sind – und auch dann, wenn die CI-Matrix später fehlschlägt.

**Soll-Verhalten:**  
Release-Erstellung und PyPI-Publikation dürfen erst starten, wenn alle erforderlichen CI-Checks (insbesondere die vollständige OS-/Python-Matrix aus `.github/workflows/ci.yml` bzw. ein vorgeschalteter Gate-/Workflow-Check für den getaggten Commit) erfolgreich abgeschlossen sind.

**Reproduktion:**  
1. Einen Release-Tag `v*` auf einen Commit pushen (`git push origin v0.1.5`).
2. In GitHub Actions beobachten, dass `Release and Publish to PyPI` (`release.yml`) und `CI` (`ci.yml`) gleichzeitig starten und `pypi-publish` bereits abschließt, während die `Repository`-/`Wheel`-Matrix-Jobs in `ci.yml` noch laufen.

**Workaround:**  
Vor dem Setzen und Pushen des `v*`-Tags warten, bis der `CI`-Workflow auf dem Ziel-Commit vollständig grün ist, oder den Release-Workflow manuell erst nach erfolgreichem CI-Lauf über `workflow_dispatch` anstoßen (und bei Bedarf `publish_pypi` zunächst deaktivieren).

**Hinweise / Ursache:**  
`.github/workflows/release.yml` besitzt keine Abhängigkeit auf `.github/workflows/ci.yml` (weder via `workflow_call` / eingebetteter Test-Matrix noch über eine GitHub-Actions-API-/Status-Prüfung auf den getaggten `GITHUB_SHA` oder ein Environment mit Deployment Protection Rules).

---

### [BUG-010] `DocFrameBrokenRoute` (`_LINK_TARGET_RE`) schneidet Markdown-Linkziele bei Dateinamen mit Klammern ab

- **Status:** Offen
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py` (`_LINK_TARGET_RE`, `_find_broken_link_in_content`)
- **Umgebung / Version:** `v0.1.3` / Commit `cd8893aa`, Python `3.13`, Linux (plattformunabhängig)

**Ist-Verhalten:**  
`_LINK_TARGET_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")` in `doc_frame_rules.py` beendet die Erfassung des Linkziels am ersten `)`-Zeichen. Enthält ein referenzierter Dateiname runde Klammern (z. B. `./deep-research-report(1).md`), wird das Ziel zu `./deep-research-report(1` abgeschnitten und fälschlich als `DOCFRAME-BROKEN-ROUTE` gemeldet.

**Soll-Verhalten:**  
Balancierte runde Klammern innerhalb von Markdown-Linkzielen (z. B. `file(1).md`) werden vollständig erfasst und gegen `WorkspaceView.has_path(...)` geprüft, ohne am inneren `)` abzubrechen.

**Reproduktion:**  
```bash
.venv/bin/python -m qb_cubie docframe check docs/misc/lake/SOLVED_ISSUES.md --format text
```
$\to$ Meldet `[DOCFRAME-BROKEN-ROUTE] ...SOLVED_ISSUES.md:133: Broken route or asset reference in frame (foot): './deep-research-report(1' not found.`

**Workaround:**  
Betroffene Archiv-Ordner über `DOC_EXCLUDES` ausschließen oder Dateinamen ohne Klammern verwenden.

**Hinweise / Ursache:**  
Der einfache Zeichenklassen-Regex `([^)]+)` in `doc_frame_rules.py:20` unterstützt keine verschachtelten/balancierten Klammern in Linkzielen.

---

### [BUG-004] `DocFrame.update()` aktualisiert keine verstreuten relativen Links außerhalb generierter Router-/Footer-Blöcke bei Doku-Umbauten

- **Status:** Offen
- **Schweregrad:** Mittel
- **Bereich:** `src/qb_cubie/services/doc_frame/doc_frame.py` (`DocFrame.update`, `_render_file_frames`) & `src/qb_cubie/services/doc_frame/doc_frame_rules.py` (`DocFrameBrokenRoute`)
- **Umgebung / Version:** `v0.0.9` / Commit `561338af`, Python `3.13`, Linux (plattformunabhängig)

**Ist-Verhalten:**  
Wenn Markdown-Dokumente in einen neuen Unterordner verschoben werden (z. B. `docs/GUIDE_*.md` $\to$ `docs/core/GUIDE_*.md`), synchronisiert `DocFrame.update()` ausschließlich die automatisch generierten Navigations- und Router-Blöcke (`HEADER_QUICK_NAV`, `GUIDE_ROUTER`, `CONTEXT_ROUTER`, `AUTO_INDEX_ROUTER`). Alle übrigen relativen Markdown-Links bleiben unberührt:
1. Relative Links im Fließtext (Body) anderer Dokumente zeigen weiterhin auf den alten Pfad und brechen still (z. B. `[Vertragssemantik](GUIDE_Contract-Semantics.md)` statt `core/GUIDE_Contract-Semantics.md`).
2. Relative Links innerhalb geschützter `HeaderContentSlot`-Intros (z. B. `[Semantikreferenz](../GUIDE_Contract-Semantics.md)` in `docs/dev/*.md`) werden ebenfalls nicht angepasst – bei verschobenen Dokumenten schlägt `DocFrameBrokenRoute` fehl, während kaputte Body-Links gar nicht erst gemeldet werden.
3. Beim Umzug der fünf Core-Guides nach `docs/core/` mussten verstreute Links über 19 Dateien hinweg manuell nachgezogen werden.

**Soll-Verhalten:**  
`DocFrame.update()` löst bei Doku-Umbauten anhand des `DocumentCatalog` (eindeutige Dateinamen bzw. verschobene Ziele) veraltete relative Markdown-Links – sowohl in geschützten Head-Slots als auch im Dokumentkörper (außerhalb von Code-Fences) – automatisch auf die neuen relativen Pfade auf (inkl. Erhalt von `#anchor`-Fragmenten) oder meldet mehrdeutige/tote Links konsistent über `DocFrameBrokenRoute`.

**Reproduktion:**  
1. Beliebiges Dokument mit eingehenden Fließtext-Links in ein Unterverzeichnis verschieben (z. B. `git mv docs/GUIDE_Linter.md docs/core/GUIDE_Linter.md`).
2. `DocFrame.update()` ausführen:
```bash
.venv/bin/python -c "from qb_cubie.services import DocFrame; DocFrame.update()"
```
3. Ergebnis: Footer-Routen werden aktualisiert, alle relativen Fließtext- und Intro-Links auf `GUIDE_Linter.md` in anderen Dokumenten sowie ausgehende relative Links in der verschobenen Datei zeigen weiterhin auf den alten, nun ungültigen Pfad.

**Workaround:**  
Nach dem Verschieben von Dokumenten alle verstreuten Links im Repository per Suche/Skript manuell umschreiben und anschließend `DocFrame.update()` sowie einen eigenen Broken-Link-Check über den Dokumentkörper ausführen.

**Hinweise / Ursache:**  
`DocFrame._render_file_frames()` fasst per Design ausschließlich `<!-- qb:frame ... -->`-Spans an und lässt `HeaderContentSlot`-Fließtext sowie den Dokumentkörper unangetastet; `DocFrameBrokenRoute` prüft zudem nur Links innerhalb von `FrameSpan.inner_content`. Da `DocumentCatalog` in Pass 1 bereits alle Markdown-Dateien im Repository kennt, ließe sich ein optionaler Link-Healer (z. B. auf Basis eindeutiger Basenames oder eines expliziten Rename-Mappings) sauber in Pass 2 integrieren.

---

## Bekannte Einschränkungen / Plattform-Spezifika

Die folgenden Rahmenbedingungen sind dokumentiertes Verhalten (keine unerwarteten Bugs), aber für den produktiven Einsatz zu beachten:

- **Keine OS-Sicherheitsgrenze in Core-Arenen:** `TempFS` und `PyVenv` laufen mit Benutzerrechten des Hosts und eignen sich nur für vertrauenswürdigen Code (siehe [Arena-Management](./docs/core/GUIDE_Arena-Management.md)).
- **Plattformabdeckung & unterstützte Venv-Launcher (Linux Tier 1 aktiv; macOS & Windows CI-grün unter Vorbehalt):** Die vollständige Testsuite (`Wheel` + `Repository`) ist in [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) für Linux (`ubuntu-24.04`), macOS (`macos-15`) und Windows (`windows-2022`) aktiviert und grün (`Python 3.13` & `3.14`), inkl. Multi-Platform-Mypy (`linux`/`darwin`/`win32`) und LF-invarianter Benchmark-Templates; reine Dokumentations-Commits routet der vorgeschaltete Job `changes` ([`scripts/classify_ci_changes.py`](./scripts/classify_ci_changes.py)) direkt auf den schlanken Job `docs` (`Documentation Gates` auf `ubuntu-24.04`, Python `3.13`). Der Support für `macos-15` (eigenständiger Test mangels macOS-System nicht möglich) und `windows-2022` (eigenständiger Praxistest durch den Projektverantwortlichen steht noch aus) steht jedoch jeweils unter Vorbehalt (siehe [CI_PLATFORM_STATUS.md](CI_PLATFORM_STATUS.md)). In `PyVenv` werden neben POSIX-Shebangs/-Trampolinen (inkl. CRLF) auch Windows-`python.exe`/`pythonw.exe`-Text-Shebangs, verifizierte `uv`-PE-Ressourcen-Trampolines und `distlib`/`pip`-Wrapper kontrolliert auf den Klon angepasst; beliebige sonstige native `.exe`-Binaries sowie unbekannte `#!`-Skripte bleiben bewusst mit `RuntimeError` ausgeschlossen. Intrinsische OS-Checks (`/proc`-Watchdog auf Linux, `SIGKILL`-Crash-Check auf POSIX, nativer `cowsay.exe`-Test auf Windows) laufen plattformbezogen (siehe [CI_PLATFORM_STATUS.md](CI_PLATFORM_STATUS.md)).
- **Prädikate und externe Daten:** Erwartungsobjekte müssen tief kopierbar sein. Funktionen behalten Referenzen auf Closures, globale Variablen und externe Ressourcen; deren Zustand wird nicht eingefroren. Historische Traces archivieren keine Dateiinhalte.
- **PyVenv-Importhilfen (`decontams`):** `decontams` ersetzt nur ausdrücklich gewählte Module. Ohne installiertes `pytest` unterstützt eine begrenzte Importhilfe dessen Testdeklarationen; Laufzeitaufrufe benötigen die echte Bibliothek.
- **Grafischer Reviewer (`tkinter`):** Nur der Start der GUI benötigt `tkinter` und eine grafische Umgebung. Paketimport, EBT und Headless-RBT funktionieren ohne Tk.
- **Dateivergleich:** Inhalte werden bei jedem Vergleich blockweise neu gelesen (kein persistenter Vergleichscache); gleichzeitig laufende Schreibzugriffe ergeben jedoch keine atomare Momentaufnahme.
- **Vertragssemantik & Reporter:** Mehrere Eingänge teilen dieselbe Zielmenge (korrelierte Ein-/Ausgabepaare benötigen getrennte Verträge). `JsonReporter` persistiert Ergebnisse, wirft aber selbst keine fachliche Assertion. Details stehen in der [Semantikreferenz](./docs/core/GUIDE_Contract-Semantics.md).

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
