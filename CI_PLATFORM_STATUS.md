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
| **Windows** (`windows-2022`) | ✅ Besteht | ✅ Besteht | **Tier 1 (CI grün, unter Vorbehalt)** | `Wheel` + vollständige `Repository`-Testsuite (`not slow` & `slow`) auf Python `3.13` & `3.14` in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) grün; eigenständiger Test durch den Projektverantwortlichen auf Windows steht noch aus |

> [!IMPORTANT]
> **Vorbehalt für `macos-15` und `windows-2022`:** Die gesamte CI-Test-Matrix (`Wheel` und `Repository` über `ubuntu-24.04`, `macos-15` und `windows-2022` auf Python `3.13` & `3.14`) ist in GitHub Actions grün. Der Support für `macos-15` (mangels eigenem macOS-System) und `windows-2022` (eigenständiger Praxistest steht noch aus) steht jedoch jeweils unter dem Vorbehalt, dass der Projektverantwortliche diese Plattformen nicht bzw. noch nicht selbst lokal testen konnte.

> [!NOTE]
> **Docs-Only-Routing in [`.github/workflows/ci.yml`](.github/workflows/ci.yml):** Der vorgeschaltete Job `changes` ([`scripts/classify_ci_changes.py`](scripts/classify_ci_changes.py)) prüft geänderte Pfade via `git diff -z --name-only`: Betreffen alle Änderungen ausschließlich Dokumentation (`docs/**`, Root-`*.md`, `tests/README.md`), läuft ausschließlich der schlanke Job `docs` (`Documentation Gates` auf `ubuntu-24.04` / Python `3.13` mit `tests/test_doc_frame.py` und `tests/test_doc_ensurance.py`) statt der vollständigen `Wheel`- und `Repository`-Matrix; bei unklarem/leerem Diff oder `workflow_dispatch` fällt das Routing sicher auf die vollständige Matrix zurück.

## 2. Agentische CI-Log-Einsicht (`scripts/inspect_ci.py`)

Für die lokale und agentische Triage von GitHub-Actions-Läufen steht das reine Stdlib-Skript [`scripts/inspect_ci.py`](scripts/inspect_ci.py) bereit. Es nutzt ausschließlich `gh api` (insbesondere `repos/{owner}/{repo}/actions/jobs/{job_id}/logs`) und umgeht damit den `gh run view --log`-Defekt in `gh 2.45.0` (stilles Exit `0` bei `0` Bytes Ausgabe durch das flache Job-Log-ZIP-Layout von GitHub Actions). Rohlogs werden standardmäßig normalisiert (UTF-8-BOM, `CRLF`, ANSI und Timestamps entfernt), über Matrix-Jobs hinweg dedupliziert und strikt auf ein Ausgabe-Budget (`--max-lines 120`, `--max-chars 16000`) begrenzt.

```bash
# Letzte Workflow-Runs auflisten
.venv/bin/python scripts/inspect_ci.py runs --limit 5

# Kompakte Job-Matrix eines Runs (Default: neuester Run; optional --failed-run)
.venv/bin/python scripts/inspect_ci.py summary --run <RUN_ID>

# Dedupliziertes Fehler-Digest der fehlgeschlagenen Jobs (Default: neuester fehlgeschlagener Run)
.venv/bin/python scripts/inspect_ci.py failures --run <RUN_ID>
.venv/bin/python scripts/inspect_ci.py failures --run <RUN_ID> --format json --no-dedup

# Gezielter Einzeljob-Drill-Down per Job-ID oder Namens-Substring
.venv/bin/python scripts/inspect_ci.py log --run <RUN_ID> --job "windows-2022 / Python 3.14" --step 7 --grep "FAILED " --context 2
```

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
