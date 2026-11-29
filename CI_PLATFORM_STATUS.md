<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# CI Plattform- und Kompatibilitätsstatus

![Cubie](./docs/.assets/cubie-logo-written.png)

Dieses Dokument erfasst den aktuellen Plattformsupport in der Continuous Integration (GitHub Actions) von `qb-cubie` sowie den Verifikationsstatus von `windows-2022` nach der Reaktivierung in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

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
| **macOS** (`macos-15`) | ✅ Besteht | ✅ Besteht | **Tier 1 (Aktiv)** | `Wheel` + vollständige `Repository`-Testsuite (`not slow` + `slow`; `/proc`-Watchdog Linux-only, POSIX-Prozessgruppen über `test_process_limits.py` & `test_ci_platform_stage1.py` geprüft) |
| **Windows** (`windows-2022`) | ⏳ Ausstehend (`Wheel`) | ⏳ Ausstehend (`Wheel`) | **Aktiv in `ci.yml` (`Repository` grün, `Wheel` ausstehend)** | `Repository` (`not slow` & `slow`) auf Python `3.13` & `3.14` grün; `Wheel` in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) nach `RUN-8`-Fix (`602ff9af`) für bare Interpreter-Namen in gefrorenen Adaptern noch auf abschließende GitHub-Actions-Bestätigung wartend |

> [!NOTE]
> **Docs-Only-Routing in [`.github/workflows/ci.yml`](.github/workflows/ci.yml):** Der vorgeschaltete Job `changes` ([`scripts/classify_ci_changes.py`](scripts/classify_ci_changes.py)) prüft geänderte Pfade via `git diff -z --name-only`: Betreffen alle Änderungen ausschließlich Dokumentation (`docs/**`, Root-`*.md`, `tests/README.md`), läuft ausschließlich der schlanke Job `docs` (`Documentation Gates` auf `ubuntu-24.04` / Python `3.13` mit `tests/test_doc_frame.py` und `tests/test_doc_ensurance.py`) statt der vollständigen `Wheel`- und `Repository`-Matrix; bei unklarem/leerem Diff oder `workflow_dispatch` fällt das Routing sicher auf die vollständige Matrix zurück.

---

## 2. Reaktivierung & offene GitHub-Actions-Verifikation (`windows-2022`)

**Linux (`ubuntu-24.04`)** und **macOS (`macos-15`)** sind über Python 3.13 und Python 3.14 in beiden CI-Jobs (`Wheel` und `Repository`) als **Tier 1** aktiv (alle 4 `Wheel`-Jobs und 4 `Repository`-Jobs sind grün).

In [`.github/workflows/ci.yml`](.github/workflows/ci.yml) ist **`windows-2022`** für beide Jobs (`wheel` und `tests`) wieder aktiv (`os: [ubuntu-24.04, macos-15, windows-2022]`), und das `M12`-CI-Matrix-Gate in [`tests/tests_meta/test_ci_workflow_docs_gate.py`](tests/tests_meta/test_ci_workflow_docs_gate.py) (`61e4c05b`) ist auf diese 3-OS-Matrix ausgerichtet.

Nach `RUN-3`, `RUN-4` und `RUN-8` stellt sich der GitHub-Actions-Stand auf `experimental` wie folgt dar:

- **Bestätigt grün auf GitHub Actions (`Repository` & `Wheel` für Linux/macOS):**
  - ✅ **Alle 6 `Repository`-Jobs** (`ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13` & `3.14`, jeweils `not slow` & `slow`) sind grün — inklusive der `RUN-3`-Fixes für Cluster 1 ([`workspace.py`](src/qb_cubie/core/service_core/workspace.py), `f3aced5e`), Cluster 2 ([`test_ci_platform_stage1.py`](tests/tests_core/tests_arenas/test_ci_platform_stage1.py), `3da114ab`) und Cluster 3 ([`test_ebt_hydration_boundaries.py`](tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py), `34438d44`).
  - ✅ **`Wheel / ubuntu-24.04`** und **`Wheel / macos-15`** (jeweils Python `3.13` & `3.14`) sind grün.
- **Diagnostiziert in `RUN-4` und behoben in `RUN-8`, abschließende Bestätigung ausstehend (`Wheel / windows-2022`, Python `3.13` & `3.14`):**
  - 🔍 **Diagnose-Befund (`RUN-4` / [`CI-DATA-4.md`](docs/misc/lake/CI-DATA-4.md)):** Die Subprozess-Diagnostik (`2a59c86e`) wies nach, dass `developer-calibration` in [`tests/wheel/ollama_agents_installed.py`](tests/wheel/ollama_agents_installed.py) (`test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence`) unter `windows-2022` das interne `pytest --junitxml=...` mit dem Basis-Interpreter (`C:\hostedtoolcache\windows\Python\3.13.17\x64\python.exe`, `No module named pytest`) statt dem aktiven Venv-Interpreter (`...\venv\Scripts\python.exe`) aufrief. Ursache: [`archive_adapters()`](experiments/benchmarks/cubie_benchmarks/measurement/_adapters.py) normalisiert `command[0]` für portabel gefrorene Bundles auf den Dateinamen (`'python.exe'`); unter Windows durchsucht `CreateProcessW` bei einem pfadlosen Executablenamen jedoch zuerst das Verzeichnis der aufrufenden Basis-Binary vor `PATH`, sodass `process.py` direkt im Basis-Python ohne `pytest` startete.
  - 🛠️ **Fix (`RUN-8`, `602ff9af`):**
    - [`experiments/benchmarks/cubie_benchmarks/execution/_process.py`](experiments/benchmarks/cubie_benchmarks/execution/_process.py) (`_command()` / `_which()` / `_execute()`) und [`experiments/benchmarks/cubie_benchmarks/adapters/_transport.py`](experiments/benchmarks/cubie_benchmarks/adapters/_transport.py) (`JsonlProcess.__init__`) lösen pfadlose Interpreter-/Executable-Namen beim Subprozess-Start gegen das aktive `sys.executable` bzw. die expliziten `PATH`-Einträge von `_environment()` auf, während gefrorene Bundle-Dateien ihren portablen Dateinamen beibehalten.
    - Abgesichert durch die deterministischen Regressionstests in [`tests/tests_meta/test_frozen_adapter_interpreter.py`](tests/tests_meta/test_frozen_adapter_interpreter.py) (`b247adb8`, `602ff9af`) sowie lokale Verifikation von `scripts/check_wheel.py` auf Linux.

> [!IMPORTANT]
> **Vorbehalt — ausstehende GitHub-Actions-Verifikation (`Wheel / windows-2022`):**
> Obwohl alle 6 `Repository`-Jobs (`ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13` & `3.14`) sowie `Wheel / ubuntu-24.04` und `Wheel / macos-15` grün sind, kann `windows-2022` noch **nicht** als vollständig verifiziertes Tier 1 geführt werden: Die finale GitHub-Actions-Bestätigung für **`Wheel / windows-2022`** (Python `3.13` & `3.14`, `scripts/check_wheel.py dist` nach dem `RUN-8`-Fix `602ff9af`) steht noch aus.

---

## 3. Behobene Ursachen in Stufe 1 (`macos-15` & `CI / Wheel / windows-2022`)

1. **macOS Symlink-Roots (`/var` $\to$ `/private/var`):**
   - [`TempFS.setup()`](src/qb_cubie/core/arenas/tempfs.py) und [`PyVenv._prepare_directories()`](src/qb_cubie/core/arenas/pyvenv.py) lösen temporäre Arbeitswurzeln nun per `.resolve()` kanonisch auf; `_relocate_link()` in [`_relocation.py`](src/qb_cubie/core/arenas/_relocation.py) gleicht Symlink-Präfixe aufgelöst ab.
   - Da macOS kein `/proc`-Dateisystem besitzt, bleiben die 38 tiefen `/proc`-Watchdog-Checks in `tests/tests_core/tests_arenas/test_ebt_resource_limits.py` ehrlich auf Linux beschränkt; POSIX-Prozessgruppen-Abbrüche werden auf macOS über `tests/tests_core/tests_arenas/test_process_limits.py` und `tests/tests_core/tests_arenas/test_ci_platform_stage1.py` verifiziert.
   - Um unter `spawn`-Multiprocessing eine sichere CI-Laufzeit einzuhalten, führt der `tests`-Job in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) zunächst `-m "not slow" -q` und anschließend sequentiell `-m slow -q` bei `timeout-minutes: 35` aus.
2. **Win32-Prozesslimits via Job Objects & Reader-Threads (`_process.py` + `_process_win32.py`):**
   - [`_process.py`](src/qb_cubie/core/arenas/_process.py) delegiert `timeout` und `max_output_bytes` unter `os.name == "nt"` an [`_process_win32.py`](src/qb_cubie/core/arenas/_process_win32.py) (Win32 Job Objects mit `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` / `TerminateJobObject`, `taskkill`-Fallback und zwei unbuffered Daemon-Reader-Threads mit gemeinsamem Byte-Budget). Damit funktionieren auch `DocEnsurance(..., timeout=...)`, `qb-cubie.exe docframe update` (nun mit explizitem `newline="\n"` in [`doc_frame.py`](src/qb_cubie/core/services/doc_frame/doc_frame.py)) und `TempFS`/`PyVenv` mit gesetzten Limits unter Windows.
3. **Subprozess-`PATH`-, Timeout- & Encoding-Härtung für `CI / Wheel`:**
   - [`scripts/check_wheel.py`](scripts/check_wheel.py) kapselt `build_wheel_environment()` ohne Rückfall auf den Host-`PATH` (`orig_path`), sodass Host-Linter das isolierte `core`-Profil nicht verunreinigen.
   - [`cubie_benchmarks/execution/_process.py`](experiments/benchmarks/cubie_benchmarks/execution/_process.py) ergänzt Windows-Systempfade, `PYTHONUTF8="1"` und `encoding="utf-8", errors="replace"`; [`ollama_agents/reviewer/tools.py`](experiments/ollama-agents/ollama_agents/reviewer/tools.py) ersetzt `os.killpg` unter Windows durch `CREATE_NEW_PROCESS_GROUP` + `taskkill`.
   - [`_relocation.py`](src/qb_cubie/core/arenas/_relocation.py) akzeptiert Windows-Interpretervarianten wie `pythonw3.13.exe`, `python3.13t.exe` und `python_d.exe` und erkennt auch `\`-Basispfade in Einstiegsskripten.

---

## 4. Behobene Ursachen in Stufe 2 (`CI / Repository / windows-2022`)

Mit Stufe 2 ist auch die vollständige Repository-Suite unter `windows-2022` in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (`timeout-minutes: 45`) freigeschaltet (Details in [`docs/misc/lake/ANALYSIS_CI_MATRIX.md`](docs/misc/lake/ANALYSIS_CI_MATRIX.md)):
1. **Sichere Windows-`.exe`-Console-Script-Relokation ([`_relocation_win32.py`](src/qb_cubie/core/arenas/_relocation_win32.py) & [`_relocation.py`](src/qb_cubie/core/arenas/_relocation.py)):**
   - Verifizierte `uv 0.11.3` PE-Ressourcen-Trampolines (`RT_RCDATA`: `UV_TRAMPOLINE_KIND == b"\x01"`, `UV_PYTHON_PATH` via `FreeLibrary` $\to$ `BeginUpdateResourceW`/`UpdateResourceW`/`EndUpdateResourceW`) und `distlib`/`pip`-ZIP-Wrapper (`MZ... + #!<base>\...\python*.exe + PK\x03\x04...`) werden kontrolliert auf den Klon angepasst; sichere relative Python-Ziele ohne `..`-Ausbruch bleiben unverändert gültig.
   - Beliebige übrige native `.exe`-Binaries oder externe Interpreterziele werden unverändert streng mit `RuntimeError("Unsupported console entry point...")` vor Target-Ausführung abgewiesen.
2. **Plattformübergreifende Diff-Pfade ([`ebt.py`](src/qb_cubie/core/ebt.py) & [`reporter.py`](src/qb_cubie/core/reporter.py)):**
   - `EBT._generate_diff()` / `_modified_paths()` geben relative Schlüssel über `.as_posix()` aus, `PytestReporter._summarize_fs_diffs()` normalisiert über `_posix_path()` auf kanonische Vorwärtsschrägstriche (`/`).
3. **UTF-8-Subprocess-Hygiene & Test-Portabilität:**
   - [`mypy.py`](src/qb_cubie/core/linters/mypy.py), [`pylint.py`](src/qb_cubie/core/linters/pylint.py) und [`_requirements.py`](src/qb_cubie/core/arenas/_requirements.py) lesen Subprocess-Ausgaben explizit mit `encoding="utf-8", errors="replace"`; [`pyvenv.py`](src/qb_cubie/core/arenas/pyvenv.py) decodiert `uv`-`stderr` mit `errors="replace"`; [`hydration.py`](src/qb_cubie/core/arenas/hydration.py) trimmt auch `\`; [`scripts/provision_test_arenas.py`](scripts/provision_test_arenas.py) nutzt `onexc=_remove_readonly`.
   - Verbliebene POSIX-Annahmen in Repository-Tests (`/tmp`/`touch`, `python3`/`echo`, `bin/python`, `site.getsitepackages()[0]`, `shlex.split`, `symlinks=True` und implizites Plattform-Encoding) wurden plattformneutral bereinigt; ausschließlich intrinsische OS-Spezifika (`test_ebt_resource_limits.py` `/proc`-Watchdog Linux-only, `test_quality_gate.py` `SIGKILL` POSIX-only, nativer `cowsay.exe`-Test Windows-only) behalten ehrliche Plattform-Marker.

---

## 5. Behobene Ursachen in Stufe 3 (CI-Run `44735125009` — `macos-15` & `windows-2022`)

Stufe 3 schließt die echten Matrix-Befunde aus CI-Run `44735125009` (Commit `98bf4247`) und friert sie als Plattformverträge in [`tests/tests_core/tests_arenas/test_ci_platform_stage3.py`](tests/tests_core/tests_arenas/test_ci_platform_stage3.py) ein:
1. **Multi-Platform-Mypy (`--warn-unreachable` für `linux`, `darwin`, `win32`):**
   - [`pyvenv.py`](src/qb_cubie/core/arenas/pyvenv.py) nutzt einen expliziten `else:`-Zweig in `_cache_root()` gegen `mypy --platform darwin` (`[unreachable]`).
   - [`_process.py`](src/qb_cubie/core/arenas/_process.py) greift über `getattr(signal, "SIGKILL", signal.SIGTERM)` und `getattr(os, "killpg", None)` auf POSIX-Symbole zu (`mypy --platform win32` `[attr-defined]`).
2. **Windows-Text-Shebangs & CRLF-Trampoline-Relokation ([`_relocation.py`](src/qb_cubie/core/arenas/_relocation.py)):**
   - `_python_header()` und `_shell_header()` normalisieren Backslashes, erkennen `python.exe`/`pythonw.exe` (case-insensitive) und verarbeiten CRLF-Shell-Trampolines (`\r?\n`); extensionlose unbekannte `#!`-Skripte ohne POSIX-`+x`-Bit werden deterministisch per `_unsupported(script)` abgewiesen.
3. **Benchmark-LF-Invarianz & Windows-`file://`-URLs (`experiments/benchmarks`):**
   - Alle 70 betroffenen `smoke`- und `base`-Szenario-Templates unter [`experiments/benchmarks/cubie_benchmarks/data`](experiments/benchmarks/cubie_benchmarks/data) übergeben explizites `newline="\n"` an `write_text(...)`.
   - [`cubie_benchmarks/reporting/_files.py`](experiments/benchmarks/cubie_benchmarks/reporting/_files.py) löst `file://`-Wheel-URLs über `Path(url2pathname(url.path))` statt `Path(unquote(url.path))` auf.
4. **Verbliebene Windows-Test-Altlasten (`tests`):**
   - [`test_fs_reporting.py`](tests/tests_user_workflows/test_fs_reporting.py) normiert relative Pfade via `.as_posix()`, [`test_settings_bundle.py`](tests/tests_user_workflows/test_settings_bundle.py) vergleicht Text via `.read_text(encoding="utf-8")`, und [`test_offline_core.py`](../tests/test_offline_core.py) verwendet einen Windows-`list2cmdline`-kompatiblen Tokenizer inkl. `taskkill`-Freigabe im Audit-Guard.

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](./docs/.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](./docs/GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](./docs/GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](./docs/GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](./docs/GUIDE_Quantifiers.md)  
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
