<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# CI Plattform- und Kompatibilitätsstatus

![Cubie](./docs/.assets/cubie-logo-written.png)

Dieses Dokument erfasst den aktuellen Plattformsupport in der Continuous Integration (GitHub Actions) von `qb-cubie` ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)).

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

## 1. Übersicht der CI-Matrix

| Plattform / Runner | Python 3.13 | Python 3.14 | Status | Scope |
| :--- | :---: | :---: | :--- | :--- |
| **Linux** (`ubuntu-24.04`) | ✅ Besteht | ✅ Besteht | **Tier 1 (Aktiv)** | `Wheel` + vollständige `Repository`-Testsuite (`not slow` + `slow` inkl. `/proc`-Watchdog & `SIGKILL`-Crash-Check) + provisionierte Test-Arenen |
| **macOS** (`macos-15`) | ✅ Besteht | ✅ Besteht | **Tier 1 (CI grün, unter Vorbehalt)** | `Wheel` + vollständige `Repository`-Testsuite (`not slow` & `slow`; `/proc`-Watchdog Linux-only, POSIX-Prozessgruppen über `test_process_limits.py` & `test_cross_platform_isolation_and_limits.py` geprüft); eigenständiger Test durch den Projektverantwortlichen mangels macOS-System nicht möglich |
| **Windows** (`windows-2022`) | ✅ Besteht | ✅ Besteht | **Tier 1 (CI grün, unter Vorbehalt)** | `Wheel` + vollständige `Repository`-Testsuite (`not slow` & `slow`) + provisionierte Test-Arenen; verifiziert in `v0.1.9` (`2706b79a`, Release Run `49306102769`, 14. Dez. 2026); eigenständiger Test durch den Projektverantwortlichen auf Windows steht noch aus |

> [!IMPORTANT]
> **Aktueller CI-Stand & Ehrlichkeits-Vorbehalt (`windows-2022` & `macos-15`):**
> - **Verifizierter Remote-CI-Stand (`v0.1.9`, Commit `2706b79a`, Release Run `49306102769` & CI Run `49306102607`, 14. Dez. 2026):** Alle `16` Jobs von `Release and Publish to PyPI` sind grün: `Classify Changes` ✅, `Documentation Gates` ✅, alle `6` `Wheel`-Jobs (`ubuntu-24.04`, `macos-15`, `windows-2022` für Python `3.13` & `3.14`) ✅, alle `6` `Repository`-Jobs (`Run fast repository tests` + `Run slow repository tests` auf allen drei Plattformen für Python `3.13` & `3.14`) ✅, `Build, verify, and create GitHub release` ✅ (`v0.1.9` mit `qb_cubie-0.1.9-py3-none-any.whl` und `qb_cubie-0.1.9.tar.gz`) sowie `Upload release to PyPI` ✅. Damit ist auch der `RUN-006`-Fix (Cross-Platform-MyPy-Gate und Laufzeit-Capability-Auflösung für POSIX-Attribute) auf `windows-2022` inklusive Step `8` (`Run slow repository tests`) in der Remote-CI bestätigt.
> - **Plattform-Vorbehalt:** Der Support für `macos-15` (mangels eigenem macOS-System) und `windows-2022` (eigenständiger Praxistest steht noch aus) steht weiterhin unter dem Vorbehalt, dass der Projektverantwortliche diese Plattformen nicht bzw. noch nicht selbst lokal testen konnte.

> [!NOTE]
> **Docs-Only-Routing in [`.github/workflows/ci.yml`](.github/workflows/ci.yml):** Der vorgeschaltete Job `changes` ([`scripts/classify_ci_changes.py`](scripts/classify_ci_changes.py)) prüft geänderte Pfade via `git diff -z --name-only`: Betreffen alle Änderungen ausschließlich Dokumentation (`docs/**`, Root-`*.md`, `tests/README.md`), läuft ausschließlich der schlanke Job `docs` (`Documentation Gates` auf `ubuntu-24.04` / Python `3.13` mit `tests/test_doc_frame.py` und `tests/test_doc_ensurance.py`) statt der vollständigen `Wheel`- und `Repository`-Matrix; bei unklarem/leerem Diff oder `workflow_dispatch` fällt das Routing sicher auf die vollständige Matrix zurück.

---

## 2. Agentische CI-Log-Einsicht (`scripts/inspect_ci.py`)

Für die lokale und agentische Triage von GitHub-Actions-Läufen steht das direkt ausführbare Stdlib-Skript [`scripts/inspect_ci.py`](scripts/inspect_ci.py) bereit. Es nutzt ausschließlich `gh api` (insbesondere `repos/{owner}/{repo}/actions/jobs/{job_id}/logs`) und umgeht damit den `gh run view --log`-Defekt in `gh 2.45.0` (stilles Exit `0` bei `0` Bytes Ausgabe durch das flache Job-Log-ZIP-Layout von GitHub Actions). Rohlogs werden standardmäßig normalisiert (UTF-8-BOM, `CRLF`, ANSI und Timestamps entfernt), über Matrix-Jobs hinweg dedupliziert und strikt auf ein Ausgabe-Budget (`--max-lines 120`, `--max-chars 16000`) begrenzt.

Alle Standard-Aufrufe funktionieren ohne Pflicht-Flags auf Basis von Defaults (`latest run` bzw. neuester fehlgeschlagener Run); jedes Flag dient ausschließlich der optionalen Verfeinerung.

### Standard-Aufrufe (ohne Pflicht-Flags)

Direktaufruf (Default: `summary` auf dem neuesten Run):

```bash
./scripts/inspect_ci.py
```

Aufruf über das Projekt-`.venv` (identischer Default `summary` auf dem neuesten Run):

```bash
.venv/bin/python scripts/inspect_ci.py
```

Letzte `10` Workflow-Runs auflisten (`runs`):

```bash
./scripts/inspect_ci.py runs
```

Kompakte Job-Matrix des neuesten Runs anzeigen (`summary`):

```bash
./scripts/inspect_ci.py summary
```

Dedupliziertes Fehler-Digest des neuesten fehlgeschlagenen Runs (`failures`):

```bash
./scripts/inspect_ci.py failures
```

Log des ersten fehlgeschlagenen Jobs im neuesten Run (Fallback: erster Job bei grünem Run):

```bash
./scripts/inspect_ci.py log
```

### Optionale Verfeinerungs-Beispiele

Maschinenlesbare JSON-Ausgabe direkt über den Default-Einstieg:

```bash
./scripts/inspect_ci.py --format json
```

Job-Matrix des neuesten fehlgeschlagenen Runs über `--failed-run`:

```bash
./scripts/inspect_ci.py --failed-run
```

Fehler-Digest als JSON ohne Matrix-Deduplizierung:

```bash
./scripts/inspect_ci.py failures --format json --no-dedup
```

Gezielter Einzeljob-Drill-Down mit eindeutigem Matrix-Namen, Step-Slicing und Regex-Kontext:

```bash
./scripts/inspect_ci.py log --failed-run --job "Repository / windows-2022 / Python 3.14" --step 7 --grep "FAILED " --context 2
```

### Wichtige optionale Flags (Auszug)

| Flag | Gilt für | Zweck |
| :--- | :--- | :--- |
| `--run <id>` | `summary`, `failures`, `log` | Gezielten Workflow-Run statt `latest run` auswählen |
| `--failed-run` | Default/`summary`, `log` | Neuesten fehlgeschlagenen Run statt `latest run` wählen |
| `--job <id\|substring>` | `failures`, `log` | Job per numerischer ID (bei `log --step` direkt über `actions/jobs/{id}`) oder eindeutigem Substring wählen |
| `--step <nr\|name>` | `log` | Log auf einen einzelnen Step per Nummer oder Namens-Substring eingrenzen |
| `--grep <regex>` / `--context <n>` | `log` | Trefferzeilen per Regex inkl. `n` Kontextzeilen filtern |
| `--tail <n>` / `--head <n>` / `--lines <A:B>` | `log` | Log-Ausgabe auf End-, Anfangs- oder Zeilenbereich begrenzen |
| `--no-dedup` | `failures` | Matrix-übergreifende Fehler-Deduplizierung deaktivieren |
| `--format json` | Alle Befehle | Deterministisches JSON-Objekt statt Text ausgeben |
| `--max-lines <n>` / `--max-chars <n>` | Alle Befehle | Ausgabe-Budget anpassen (Defaults: `120` Zeilen, `16000` Zeichen) |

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
