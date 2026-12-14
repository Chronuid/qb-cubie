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
| **Windows** (`windows-2022`) | ⚠️ Teilweise (`Wheel` ✅ / `Repository` ❌) | ⚠️ Teilweise (`Wheel` ✅ / `Repository` ❌) | **Tier 1 (Test-Regressionen lokal behoben, CI-Bestätigung ausstehend)** | Letzter verifizierter CI-Lauf (Run `49273649008` / `0929e7e1` / `v0.1.7`): alle `Wheel`-Jobs ✅, `Repository` ❌ in Step `7` (`21 failed, 1693 passed` + `INTERNALERROR` in `test_mypy_cross_drive.py` durch `ntpath.splitdrive`-Rekursion & `C:`/`D:`-`tmp_path`-Mocks in `test_mypy_analysis_integrity.py`/`test_mypy_cross_drive.py`; Restlauf inkl. Step `8` `slow` abgebrochen/geskippt); Test-Fixes (`test_mypy_cross_drive.py`, `test_mypy_analysis_integrity.py`, `test_mypy_options.py`, `test_ci_inspect.py`) lokal unter Linux inkl. `C:`/`D:`-Simulation behoben, finale `windows-2022`-CI-Bestätigung nach Maintainer-Push ausstehend; eigenständiger Test durch den Projektverantwortlichen auf Windows steht zudem noch aus |

> [!IMPORTANT]
> **Aktueller CI-Stand & Ehrlichkeits-Vorbehalt (`windows-2022` & `macos-15`):**
> - **Verifizierter Remote-CI-Stand (Run `49273649008`, Commit `0929e7e1`, `v0.1.7`, 14. Dez. 2026):** `ubuntu-24.04` (`3.13`/`3.14`) ✅, `macos-15` (`3.13`/`3.14`) ✅, `Documentation Gates` ✅ und alle `6` `Wheel`-Jobs (inkl. `windows-2022` `3.13`/`3.14`) ✅. Die Jobs `Repository / windows-2022 / Python 3.13` & `3.14` passierten `test_ebt_post_fs_confinement*` (`RUN-004-2`), scheiterten aber in Step `7` (`Run fast repository tests`: `21 failed, 1693 passed, 24 skipped, 172 deselected`) mit `12` Fehlern in `test_mypy_analysis_integrity.py` (`tmp_path` auf `C:` vs. Repo-`cwd` auf `D:` löste Cross-Drive-`cwd` gegen strengen `subprocess.run`-Mock aus) sowie `9` Fehlern + `INTERNALERROR` (`RecursionError`) in `test_mypy_cross_drive.py` (`os.path` ist unter Windows `ntpath`, sodass `monkeypatch.setattr(os.path, "splitdrive", ...)` rekursiv auf `ntpath.splitdrive` lief; M5/M9 ebenfalls ohne `chdir(tmp_path)`). Durch den `INTERNALERROR`-Abbruch wurden die restlichen Fast-Tests (u. a. `test_mypy_options.py`, `test_ci_inspect.py`), Step `8` (`Run slow repository tests`) sowie die Release-/PyPI-Jobs übersprungen.
> - **Lokaler Fix-Stand (`RUN-005`):** Alle identifizierten Windows-Testfallen wurden lokal unter Linux behoben (`tests/tests_core/tests_linters/test_mypy_cross_drive.py` nutzt nun einen modul-lokalen `_OsProxy` ohne globale `ntpath`-Mutation, `_ORIG_NT_SPLITDRIVE` ohne Rekursion sowie `chdir(tmp_path)`/`posixpath.splitdrive` in M5/M9 + Regressionsschutz M12; `test_mypy_analysis_integrity.py` und die `4` `tmp_path`-Mock-Tests in `test_mypy_options.py` setzen `monkeypatch.chdir(tmp_path)`; `tests/tests_meta/test_ci_inspect.py::test_s14_direct_script_executability` ruft unter non-POSIX über `sys.executable` auf) und gegen eine deterministische `C:`/`D:`-Cross-Drive-Simulation verifiziert. **`windows-2022` gilt jedoch ausdrücklich noch nicht wieder als CI-grün**, bis ein Maintainer-Push die vollständige GitHub-Actions-Matrix auf `windows-2022` (einschließlich des unerreichten Step-`7`-Rests und Step `8` `Run slow repository tests`) bestätigt.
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
