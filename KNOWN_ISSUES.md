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

### [BUG-004] `DocFrame.update()` aktualisiert keine verstreuten relativen Links außerhalb generierter Router-/Footer-Blöcke bei Doku-Umbauten

- **Status:** Offen *(bewusst eingefroren im Rahmen des `DocFrame`-Fokus-Schutzes `E9`)*
- **Schweregrad:** Mittel
- **Bereich:** `src/qb_cubie/core/services/doc_frame/doc_frame.py` (`DocFrame.update`, `_render_file_frames`) & `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py` (`DocFrameBrokenRoute`)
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
.venv/bin/python -c "from qb_cubie.core.services import DocFrame; DocFrame.update()"
```
3. Ergebnis: Footer-Routen werden aktualisiert, alle relativen Fließtext- und Intro-Links auf `GUIDE_Linter.md` in anderen Dokumenten sowie ausgehende relative Links in der verschobenen Datei zeigen weiterhin auf den alten, nun ungültigen Pfad.

**Workaround:**  
Nach dem Verschieben von Dokumenten alle verstreuten Links im Repository per Suche/Skript manuell umschreiben und anschließend `DocFrame.update()` sowie einen eigenen Broken-Link-Check über den Dokumentkörper ausführen.

**Hinweise / Ursache:**  
`DocFrame._render_file_frames()` fasst per Design ausschließlich `<!-- qb:frame ... -->`-Spans an und lässt `HeaderContentSlot`-Fließtext sowie den Dokumentkörper unangetastet; `DocFrameBrokenRoute` prüft zudem nur Links innerhalb von `FrameSpan.inner_content`. Da `DocumentCatalog` in Pass 1 bereits alle Markdown-Dateien im Repository kennt, ließe sich ein optionaler Link-Healer (z. B. auf Basis eindeutiger Basenames oder eines expliziten Rename-Mappings) technisch in Pass 2 integrieren.

**Freeze-Hinweis (`E9` — Fokus-Schutz):**  
`DocFrame` bleibt bis auf Weiteres bewusst als **interner/experimenteller Prototyp eingefroren** (kein `DocSync`-Ausbau im Core, kein Top-Level-Export in `qb_cubie.__init__`, `ask-the-docs` bleibt lose gekoppelt — siehe [`GUIDE_DocFrame.md`](./docs/services/GUIDE_DocFrame.md)). `BUG-004` wird daher nicht still geschlossen, sondern transparent als offene Einschränkung weitergeführt.

---

### [BUG-013] `DocFrame` (`DirectiveSpanScanner`) bricht bei ASCII-`->` (bzw. `>`) in gequoteten Tag-Attributen mit `DOCFRAME-MISSING` ab

- **Status:** Offen *(bewusst eingefroren im Rahmen des `DocFrame`-Fokus-Schutzes `E9`)*
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/core/service_core/markdown.py` (`DirectiveSpanScanner.__init__`, `_open_re`) & `src/qb_cubie/core/services/doc_frame/`
- **Umgebung / Version:** `v0.1.6` / Commit `afd365cc`, Python `3.13`, Linux (plattformunabhängig)

**Ist-Verhalten:**  
Enthält ein gequoteter Attributwert in einem `<!-- qb:frame ... -->`-Öffnungs-Tag ein ASCII-`->` (oder beliebiges `>`), z. B. `model="A -> B"` oder `effort="High -> Medium"` in einem `CUBIE_DOC_FRAME_2`-`head`-Tag, erkennt `DirectiveSpanScanner` das Öffnungs-Tag nicht als vollständig und meldet die Zeile als ungeschlossen. `DocFrame.check()` bricht dadurch fälschlich mit `DOCFRAME-MISSING: Unclosed qb:frame comment block in document.` ab — obwohl [`DEV-GUIDE_Agent-Reports.md`](./docs/dev/DEV-GUIDE_Agent-Reports.md) (§2) genau diese Pfeil-Schreibweise für Modell- bzw. Effort-Ketten empfiehlt.

**Soll-Verhalten:**  
`DirectiveSpanScanner` parst gequotete Attributwerte (`"..."` / `'...'`) kontextsensitiv bis zum schließenden `-->`, sodass Zeichen wie `->` innerhalb von Anführungszeichen das Öffnungs-Tag nicht vorzeitig abbrechen.

**Reproduktion:**  
```bash
.venv/bin/python -c 'from qb_cubie.core.service_core.markdown import DirectiveSpanScanner; doc = "<!-- qb:frame id=\"CUBIE_DOC_FRAME_2\" zone=\"head\" env=\"CLI\" model=\"A -> B\" effort=\"High\" -->\n# T\n<!-- /qb:frame -->\n"; print(DirectiveSpanScanner("frame").scan(doc))'
```
Ergebnis: `([], [1])` (`0` geschlossene Spans, Zeile `1` als ungeschlossen gemeldet).

**Workaround:**  
In gequoteten `qb:frame`-Attributen statt ASCII-`->` den Unicode-Pfeil `→` verwenden (z. B. `model="A → B"`).

**Hinweise / Ursache:**  
In `src/qb_cubie/core/service_core/markdown.py` nutzt `DirectiveSpanScanner.__init__` das Regex `self._open_re = re.compile(rf"^<!--\s*qb:{escaped}(?=\s|-->)([^>]*)-->$")`. Die Zeichenklasse `[^>]*` schließt jedes `>` auch innerhalb gequoteter Attributwerte aus; die Zeile fällt anschließend in `self._incomplete_re` und wird zu `state.unclosed` hinzugefügt.

**Freeze-Hinweis (`E9` — Fokus-Schutz):**  
`DocFrame` bleibt gemäß `E9` als interner/experimenteller Prototyp eingefroren (siehe [`GUIDE_DocFrame.md`](./docs/services/GUIDE_DocFrame.md)). Der Beifang wird daher unter `src/ = 0` transparent dokumentiert und per Unicode-Workaround (`→`) umgangen.

---

### [BUG-014] Redundante `Status`-Spalte in `RUN`-Orchestrierungs-Fahrplänen veraltet gegenüber `WORKSPACE-*/STATUS.md`

- **Status:** Offen
- **Schweregrad:** Niedrig
- **Bereich:** `docs/misc/runs/RUN-001.md` (§4 Orchestrierungs-Fahrplan) / `docs/dev/DEV-GUIDE_Run-Documents.md`
- **Umgebung / Version:** `v0.1.6`, Doku-Prozess (`RUN`-Dokumente)

**Ist-Verhalten:**  
In [`docs/misc/runs/RUN-001.md`](./docs/misc/runs/RUN-001.md) führt Abschnitt `4. Orchestrierungs-Fahrplan (Serie docs/misc/runs/WORKSPACE-001/)` in der Planungs-Tabelle eine eigene Spalte `Status` (`Bereit (Next)`, `Wartend`), die beim Abarbeiten der Serie nicht aktualisiert wurde, da der Live-Fortschritt stattdessen in `docs/misc/runs/WORKSPACE-001/STATUS.md` gepflegt wird. Dadurch zeigt das `RUN`-Dokument einen veralteten, irreführenden Zustand.

**Soll-Verhalten:**  
Planungs-Tabellen in `RUN`-Orchestrierungs-Fahrplänen sollten künftig **keine** eigene `Status`-Spalte enthalten, sondern stattdessen explizit auf die `STATUS.md` im zugehörigen Workspace (z. B. `docs/misc/runs/WORKSPACE-001/STATUS.md`) als Single Source of Truth verweisen.

**Reproduktion:**  
1. [`docs/misc/runs/RUN-001.md`](./docs/misc/runs/RUN-001.md) (Abschnitt `4. Orchestrierungs-Fahrplan`) öffnen.
2. Die Spalte `Status` in der Tabelle mit dem tatsächlichen Stand der Serie in `WORKSPACE-001/STATUS.md` vergleichen.

**Workaround:**  
Für den aktuellen Ausführungsstand ausschließlich `STATUS.md` im jeweiligen Workspace konsultieren und die `Status`-Spalte in `RUN-001.md` ignorieren.

**Hinweise / Ursache:**  
Redundante Zustandshaltung zwischen dem statischen Planungsdokument (`RUN-*.md`) und dem dynamischen Ausführungsprotokoll (`WORKSPACE-*/STATUS.md`). Künftige `RUN`-Dokumente bzw. [`DEV-GUIDE_Run-Documents.md`](./docs/dev/DEV-GUIDE_Run-Documents.md) sollten diese Trennung verbindlich vorsehen.

---

### [BUG-015] Arena-Hydration (`hydration.py`) normalisiert unter Windows keine `\\?\`-/`\\?\UNC\`-Extended-Length-Präfixe nach `readlink()` / `resolve()`

- **Status:** Offen
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/core/arenas/hydration.py` (`_Hydrator._follow`, `_Hydrator._absolute_link`, `_Hydrator._junction`)
- **Umgebung / Version:** `v0.1.6` / Commit `8cd1ba0c`, Python `3.13` / `3.14`, Windows (NTFS)

**Ist-Verhalten:**  
In `src/qb_cubie/core/arenas/hydration.py` vergleicht `_Hydrator._follow()` (Zeile `117`, `link = candidate.readlink()`) bzw. `_Hydrator._absolute_link()` (Zeilen `126`–`129`) das gelesene Symlink-Ziel direkt per `link.is_relative_to(self.root)`. Analog vergleicht `_Hydrator._junction()` (Zeilen `131`–`134`) das Ergebnis von `candidate.resolve()` über `self._confined()` direkt gegen `self.root`. Liefert Windows (NTFS) bei `readlink()` oder `resolve()` einen Extended-Length-Pfad (`\\?\C:\...` oder `\\?\UNC\...`), während `self.root` ohne `\\?\`-Präfix vorliegt (oder umgekehrt), unterscheiden sich die Laufwerks-/Anchor-Bestandteile; `is_relative_to(self.root)` liefert fälschlich `False`, und die Hydration lehnt einen legitimen absoluten internen Symlink bzw. eine interne Junction mit `ValueError: Invalid pre.fs destination ...: symlink escapes workspace` (bzw. `junction escapes workspace`) ab.

**Soll-Verhalten:**  
`_Hydrator._follow()` / `_Hydrator._absolute_link()` und `_Hydrator._junction()` normalisieren Windows-Extended-Length-Präfixe (`\\?\` und `\\?\UNC\`) symmetrisch auf beiden Vergleichsseiten (`link`/`current` und `self.root`), **ausschließlich** wenn der bereinigte Pfad weiterhin `is_absolute() == True` ist (sodass Pfade wie `\\?\Volume{...}\...` oder `\\?\relative\...` ihren `anchor` behalten und weiter als Escape abgelehnt werden).

**Reproduktion:**  
1. Unter Windows (NTFS) einen absoluten internen Symlink (oder eine interne Junction) im `pre.fs`-Quellbaum anlegen, bei dem `Path.readlink()` bzw. `Path.resolve()` ein `\\?\`-/`\\?\UNC\`-Präfix zurückgibt, während `self.root` ohne Präfix (oder asymmetrisch mit Präfix) vorliegt.
2. Arena-Hydration über `_Hydrator` ausführen; Ergebnis: `ValueError: Invalid pre.fs destination ...: symlink escapes workspace`.

**Workaround:**  
In `pre.fs`-Fixtures unter Windows relative interne Symlinks statt absoluter Symlinks verwenden.

**Hinweise / Ursache:**  
Latenter Querverweis-Befund aus `RUN-004-2` (bewusst außerhalb des `EBT`-`post.fs`-Scopes belassen). Das identische Windows-`\\?\`-Problem wurde für `EBT` `post.fs`-Confinement in Commit `8cd1ba0c` (`src/qb_cubie/core/_ebt_evaluation.py`) über den `is_absolute()`-gesicherten Helper `_strip_extended_length_prefix()` behoben; dasselbe Muster lässt sich gezielt auf `src/qb_cubie/core/arenas/hydration.py` übertragen.

---

## Bekannte Einschränkungen / Plattform-Spezifika

Die folgenden Rahmenbedingungen sind dokumentiertes Verhalten (keine unerwarteten Bugs), aber für den produktiven Einsatz zu beachten:

- **Keine OS-Sicherheitsgrenze in Core-Arenen:** `TempFS` und `PyVenv` laufen mit Benutzerrechten des Hosts und eignen sich nur für vertrauenswürdigen Code (siehe [Arena-Management](./docs/core/GUIDE_Arena-Management.md)).
- **Plattformabdeckung & unterstützte Venv-Launcher (Linux Tier 1 aktiv; macOS CI-grün unter Vorbehalt; Windows Step `7` CI-grün, Step-`8`-Fix lokal behoben, CI-Bestätigung ausstehend):** Die vollständige Testsuite (`Wheel` + `Repository`) ist in [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) für Linux (`ubuntu-24.04`), macOS (`macos-15`) und Windows (`windows-2022`) aktiviert (`Python 3.13` & `3.14`), inkl. Multi-Platform-Mypy (`linux`/`darwin`/`win32` für `src/` und `tests/`) und LF-invarianter Benchmark-Templates; reine Dokumentations-Commits routet der vorgeschaltete Job `changes` ([`scripts/classify_ci_changes.py`](./scripts/classify_ci_changes.py)) direkt auf den schlanken Job `docs` (`Documentation Gates` auf `ubuntu-24.04`, Python `3.13`). Im letzten verifizierten CI-Lauf (`v0.1.8` / `034ffc6d`, CI Run `49288985564` & Release Run `49288984989`, 14. Dez. 2026) waren `ubuntu-24.04`, `macos-15` (Release Run `49288984989`), `Documentation Gates` sowie alle `6` `Wheel`-Jobs (inkl. `windows-2022`) grün; `Repository / windows-2022` bestand Step `7` (`Run fast repository tests`: `2845 passed, 35 skipped, 172 deselected`) vollständig (`RUN-005` bestätigt) und erreichte erstmals Step `8` (`Run slow repository tests`), wo neben `130 passed, 41 skipped` einzig `tests/test_lint.py::test_all_tests_lint[mypy]` (`1 failed`) mit `6` `attr-defined`-Diagnosen auf POSIX-exklusiven Attributen (`signal.SIGKILL` / `maybe "SIGILL"?`, `os.killpg`, `os.mkfifo`) in `test_ebt_resource_limits.py`, `test_quality_gate.py`, `test_linter_cst.py` und `test_meta_gate_rules.py` fehlschlug. Im Zuge von `RUN-006` wurde `tests/test_lint.py` (`slow`) um `test_all_tests_mypy_cross_platform` (`linux`, `darwin`, `win32`) erweitert und die `4` betroffenen Testmodule erhielten Laufzeit-`getattr(..., None)`-Capability-Auflösung mit Fail-Loud-`RuntimeError`-Guards ohne Inline-Suppressions (`tests/test_lint.py` lokal `25 passed` inkl. `win32`); die finale `windows-2022`-CI-Bestätigung inklusive Step `8` steht bis zum Maintainer-Push aus. Der Support für `macos-15` (eigenständiger Test mangels macOS-System nicht möglich) und `windows-2022` (eigenständiger Praxistest durch den Projektverantwortlichen steht noch aus) steht zudem jeweils unter Vorbehalt (siehe [CI_PLATFORM_STATUS.md](CI_PLATFORM_STATUS.md)). In `PyVenv` werden neben POSIX-Shebangs/-Trampolinen (inkl. CRLF) auch Windows-`python.exe`/`pythonw.exe`-Text-Shebangs, verifizierte `uv`-PE-Ressourcen-Trampolines und `distlib`/`pip`-Wrapper kontrolliert auf den Klon angepasst; beliebige sonstige native `.exe`-Binaries sowie unbekannte `#!`-Skripte bleiben bewusst mit `RuntimeError` ausgeschlossen. Intrinsische OS-Checks (`/proc`-Watchdog auf Linux, `SIGKILL`-Crash-Check auf POSIX, nativer `cowsay.exe`-Test auf Windows) laufen plattformbezogen (siehe [CI_PLATFORM_STATUS.md](CI_PLATFORM_STATUS.md)).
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
