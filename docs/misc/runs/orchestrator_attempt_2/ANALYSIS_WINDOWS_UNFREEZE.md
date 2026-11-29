<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini" effort="Medium" -->
# Analyse: Windows-Freeze-Aufarbeitung & Drift-Abgleich (`v0.0.10` -> `v0.1.3`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini
- **Reasoning-Effort:** Medium
- **Analysedatum:** 29. November 2026, ~02:55 (CET)
- **Synthesebasis:** `CI_PLATFORM_STATUS.md`, `docs/misc/lake/CI-Data.md`, `docs/misc/runs/orchestrator_attempt_2/RUN-2.md`, `src/qb_cubie/core/arenas/hydration.py`, `src/qb_cubie/core/arenas/_requirements.py`, `src/qb_cubie/core/arenas/_relocation.py`, `src/qb_cubie/core/service_core/workspace.py`, `experiments/ollama-agents/ollama_agents/pilot/live.py`, `tests/wheel/ollama_agents_installed.py`
- **Stand:** `qb-cubie` (`v0.1.3`, Branch `main`, Commit `3ed48058`)
- **Git-Log:** `3ed48058` ("Tried to prepare orchestrator_attempt_2/RUN-2.md")

---

```text
git status --short && git log -n 1 --oneline
3ed48058 (HEAD -> main) Tried to prepare orchestrator_attempt_2/RUN-2.md
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

Rein lesende Bestandsaufnahme (`NODE_ANALYSIS`, `0` Änderungen an `src/`, `tests/` und produktiven Handbüchern) der historischen `windows-2022`-Befunde (`b550b663` / `v0.0.10`) gegen `HEAD` (`3ed48058` / `v0.1.3`):

1. **`mypy --platform win32` ist grün:** `MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie` liefert `Success: no issues found in 56 source files` (nur 5 `[annotation-unchecked]`-Hinweise).
2. **Cluster B (6 Repo-Fehler) ist durch `Service-Core` bereits behoben:** `crawl_files()` in `src/qb_cubie/core/service_core/workspace.py` (Zeile 164) sortiert kanonisch per `.as_posix()` (case-sensitiv), sodass `README.md` auf Linux und Windows deterministisch vor `docs/...` liegt.
3. **Cluster A (46 Repo-Fehler) und Cluster C (3 Repo-Fehler) sind lokalisiert und ohne Public-API-Erweiterung lösbar:** Cluster A liegt vollständig an `!r`-Escaping von Pfad-Strings in `src/qb_cubie/core/arenas/hydration.py` (Zeilen 31–32 und 151); Cluster C umfasst drei isolierte Einzelursachen in `_requirements.py`/Test-Regex, `_relocation.py` (`_relocate_link`) und `test_ci_platform_stage2.py` (lokales Callable unter `PickleCodec`).
4. **Cluster D (`Wheel / windows-2022`, 1 Fehler) hat eine echte Evidenzlücke:** In `CI-Data.md` fehlt die Detailausgabe, welcher Run in `test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` mit welchem `status`/`error` abbrach. Ohne Windows-Runner ist die Ursache unter Linux nicht deterministisch falsifizierbar; empfohlen wird eine reine Test-Diagnostik-Härtung in `tests/wheel/ollama_agents_installed.py` (ohne spekulative Edits in `experiments/`).

---

## 1. Pre-Flight & Diagnostischer `mypy --platform win32`-Lauf

* **Ist (`git status --short`):** Sauberer Working Tree (`0` geänderte oder unversionierte Dateien vor Analyse-Start). `HEAD` steht auf `3ed48058` (`Tried to prepare orchestrator_attempt_2/RUN-2.md`).
* **Ist (`mypy --platform win32`):**
  * Kommando: `MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie`
  * Ergebnis: Exit-Code `0` — `Success: no issues found in 56 source files` (5 `[annotation-unchecked]`-Notizen in `src/qb_cubie/core/ebt.py:48-49` und `src/qb_cubie/core/linter.py:158-160`).
  * Bewertung: `[HINWEIS]` — keine statischen Win32-Typ- oder Unreachable-Regressionen in `src/qb_cubie`.

---

## 2. Drift-Abgleich & Cluster-Analyse (`b550b663` / `v0.0.10` -> `3ed48058` / `v0.1.3`)

### 2.1 Cluster A — Pfad-Escaping in Fehlertext-Assertions (46 historische Repo-Fehler)

* **Betroffene Tests:**
  * `tests/tests_core/tests_ebt/test_ebt_fs_collisions.py` (Zeile 56, 36 Fälle): `assert all(str(source) in message for source in sources)`
  * `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` (Zeile 67, 8 Fälle): `assert str(destination) in str(caught.value)`
  * `tests/tests_user_workflows/test_settings_bundle.py` (Zeile 61, 2 Fälle): `assert all(str(path) in str(error.value) for path in settings_files)`
* **Ist (`src/qb_cubie/core/arenas/hydration.py`):**
  * `_filesystem_mapping()` (Zeilen 30–33) formatiert `normalized[path.name]!r` und `str(value)!r`.
  * `_Hydrator._invalid()` (Zeile 151) formatiert `destination!r`.
  * Durch `!r` (`repr()`) wird unter Windows jeder Backslash `\` zu `\\` verdoppelt (`'C:\\\\Users\\\\...'`), während `str(source)` / `str(destination)` einfache Backslashes enthält. Alle 46 Fehler stammen aus diesen beiden Formatierungsstellen.
* **Klassifikation:** `[ABWEICHUNG]` — Fix gehört in `src/qb_cubie/core/arenas/hydration.py` (Pfad-Strings mit einfachen Anführungszeichen ohne Backslash-Verdopplung ausgeben, z. B. `'{value}'` bei `str | PathLike`, und `!r` nur für Nicht-Pfad-Objekte beibehalten). So bleiben alle 46 bestehenden Test-Assertions unverändert gültig und das Verhalten ist unter Linux mit Backslash-Strings direkt falsifizierbar.

### 2.2 Cluster B — OS-/Case-abhängige Datei- & Diagnose-Sortierung (6 historische Repo-Fehler)

* **Betroffene Tests:**
  * `tests/tests_cli/test_docframe_cli.py` (Zeilen 61, 95 — 4 Fälle)
  * `tests/tests_core/tests_services/tests_doc_frame/test_docframe_rules_and_guards.py` (Zeilen 216–220 — 1 Fall)
  * `tests/tests_core/tests_services/tests_doc_ensurance/test_doc_ensurance.py` (Zeile 595 — 1 Fall)
* **Ist (`v0.1.3` nach `Service-Core`-Umbau):**
  * In `v0.0.10` sortierten die Services mutmaßlich `Path`-Objekte direkt (`WindowsPath.__lt__` vergleicht case-insensitiv, sodass `docs` vor `README.md` landete).
  * In `v0.1.3` delegieren `DocFrame.run()`, `DocFrame.check()` (`FileCheckRunner.run()`), `build_workspace_catalog()` und `DocEnsurance.run()` (`adapters.py`) einheitlich an `crawl_files()` in `src/qb_cubie/core/service_core/workspace.py` (Zeilen 151–164).
  * `workspace.py:164` sortiert explizit über `sorted(matched, key=lambda path: path.relative_to(resolved).as_posix())`. Da `.as_posix()` ein `str` ist, gilt auf Linux und Windows identische ASCII-Ordnung (`'R'` < `'d'`).
  * `tests/tests_core/tests_service_core/test_workspace.py` (Zeile 258) prüft bereits `["README.md", "docs/a.md", "docs/b.md"]`.
* **Klassifikation:** `[HINWEIS]` — **Drift-Befund: Bereits in `v0.1.3` strukturell behoben.** Kein Eingriff in `src/` nötig.

### 2.3 Cluster C — Arena-/Relocation- & `spawn`-Einzelbefunde (3 historische Repo-Fehler)

1. **`test_probe_rejects_incomplete_venv_without_installing`** (`tests/tests_core/tests_arenas/test_arena_requirements.py:206-210`):
   * **Ist:** `_inspect_environment()` (`src/qb_cubie/core/arenas/_requirements.py:93-104`) startet `python_exe` mit `-B -c ...`. Unter Linux läuft der Symlink auf System-Python an und `_read_snapshot()` meldet `missing pyvenv.cfg`. Unter Windows bricht `Scripts/python.exe` (`venvlauncher.exe`) vor Python-Start mit `failed to locate pyvenv.cfg: The system cannot find the file specified.` ab. Der Test erzwingt jedoch `match=r"Could not inspect arena requirements.*missing pyvenv\.cfg"`.
   * **Klassifikation:** `[ABWEICHUNG]` — Test-Regex in `test_arena_requirements.py:208` auf `(?:missing|failed to locate) pyvenv\.cfg` erweitern (oder alternativ in `_requirements.py` vor Subprozessstart auf `pyvenv.cfg` prüfen).
2. **`test_relocate_link_handles_symlinked_base_prefix`** (`tests/tests_core/tests_arenas/test_ci_platform_stage1.py:146-171`):
   * **Ist:** `CI-Data.md:465` meldet `RuntimeError: Unsupported console entry point cannot be relocated safely: tool.` — diese Fehlermeldung mit `tool` stammt ausschließlich aus `_relocate_link()` (`src/qb_cubie/core/arenas/_relocation.py:49-58`), wenn `_relative_to_base(target, base)` `None` liefert und `target` nicht innerhalb `clone` liegt.
   * **Hypothese:** Auf Windows liefert `os.readlink(script)` für absolute Symlinks das Extended-Length-Präfix `\\?\` (bzw. `\\?\UNC\`), wodurch `_relative_to_base()` / `.is_relative_to()` zwischen `\\?\C:\...` und `C:\...` fehlschlägt.
   * **Klassifikation:** `[ABWEICHUNG]` — Hilfsfunktion zum Normalisieren von `\\?\`-Präfixen nach `os.readlink()` in `_relocation.py:50` ergänzen und per `monkeypatch` auf `os.readlink` unter Linux deterministisch absichern.
3. **`test_windows_native_cowsay_launcher_runs_from_clone`** (`tests/tests_core/tests_arenas/test_ci_platform_stage2.py:239-263`):
   * **Ist:** `invoke_cowsay` ist als lokale Funktion innerhalb des Tests definiert und wird an `PyVenv(..., codec=PickleCodec())` übergeben. `pickle` lehnt lokale Funktionen ab (`AttributeError: Can't get local object ...<locals>.invoke_cowsay`). Auf Linux blieb das unbemerkt wegen `@pytest.mark.skipif(os.name != "nt", ...)`.
   * **Klassifikation:** `[ABWEICHUNG]` — `invoke_cowsay` auf Modulebene (`_invoke_cowsay`) verschieben; Picklability lässt sich unter Linux direkt testen.

### 2.4 Cluster D — `Wheel / windows-2022` (1 historischer Fehler)

* **Betroffener Test:** `tests/wheel/ollama_agents_installed.py:191-221` (`test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence`, Zeile 207).
* **Ist:**
  * `CI-Data.md` (Zeilen 1–42, 68–132) belegt für Python 3.13 und 3.14 auf `windows-2022`: `test_both_installed_smoke_sets_keep_model_calls_usage_and_hash_bound_evidence` besteht, während `test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` an Zeile 207 (`assert stage['evidence_complete'] and all(run['status'] == 'completed' for run in runs)`) mit `assert (True and False)` scheitert.
  * `experiments/ollama-agents/ollama_agents/pilot/live.py` führt über `measure_smoke()` 21 Episoden (4 + 2 + 10 + 5) aus; alle 4 Stages werden archiviert (`evidence_complete == True`), aber mindestens ein `run['status']` ist ungleich `'completed'`.
* **Evidenzlücke:** `CI-Data.md` protokolliert weder welche Stage noch welcher `run['status']` / `run['error']` auf `windows-2022` auftrat. Unter Linux läuft der Test grün; eine deterministische Reproduktion oder Falsifikation der eigentlichen Laufzeitursache ist auf Linux **nicht möglich**.
* **Scope-Hinweis (`experiments/`):** Jede spätere Behebung in `experiments/ollama-agents/` oder `experiments/benchmarks/` würde Dateien unter `experiments/` außerhalb von `src/qb_cubie/` berühren und erfordert dafür eine explizite Allowlist. Ohne belastbare Windows-Diagnosedaten darf dort **nicht** spekulativ geändert werden.
* **Klassifikation:** `[RISIKO]` / `[EVD-LÜCKE]` — Empfohlen wird eine rein testseitige Diagnostik-Härtung in `tests/wheel/ollama_agents_installed.py:207`, damit ein künftiger Windows-CI-Lauf Stage, `run['status']` und `run['error']` exakt ausgibt.

---

## 3. SRP-Zyklus-Zerlegung & Knoten-Empfehlung

| Zyklus | Scope & Dateien | Benötigte Knoten | Schreib-Typ | Public API? |
| :--- | :--- | :--- | :--- | :--- |
| **`RUN-2a`** | **Cluster A:** `src/qb_cubie/core/arenas/hydration.py` + Regressionstests in `test_ebt_fs_collisions.py` & `test_ebt_hydration_boundaries.py` | `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS` *(kein `HYPOTHESIS` nötig)* | `src/` + `tests/` | **Nein** |
| **`RUN-2b`** | **Cluster C:** `_relocation.py` (`\\?\`-Normalisierung) + `test_ci_platform_stage1.py`, `test_ci_platform_stage2.py` (`_invoke_cowsay` auf Modulebene), `test_arena_requirements.py` (Windows-`pyvenv.cfg`-Regex) | `PHASE_RED` -> `PHASE_GREEN` -> `LIVING_DOCS` *(kein `HYPOTHESIS` nötig)* | `src/` + `tests/` | **Nein** |
| **`RUN-2c`** | **Cluster D (Diagnostik-Härtung) + Doku-Sync (inkl. Cluster B-Vermerk):** `tests/wheel/ollama_agents_installed.py:207` + `CI_PLATFORM_STATUS.md` | `PHASE_RED` (Test-Härtung / Verifikation) -> `LIVING_DOCS` *(Cluster B benötigt keinen Code-Fix)* | `tests/` + `docs/` | **Nein** |
| **`RUN-2z`** | **Wartendes CI-Re-Enablement:** `.github/workflows/ci.yml` (`windows-2022` aktivieren) & finale `CI_PLATFORM_STATUS.md`-Aktualisierung *(nach menschlichem Review / `git push`)* | Manuell / separates Folge-Ticket (`Klasse 2`) | `.github/` + `docs/` | **Nein** |

---

## 4. Entscheidungsmatrix (`E1..E4`)

> [!IMPORTANT]
> **Standard-Empfehlung für den Serien-Start (`Consent-by-Exception`):** `EMPFEHLUNGEN: ALLE`

| ID | Entscheidungspunkt | Optionen | Standard-Empfehlung |
| :-: | :--- | :--- | :--- |
| **E1** | **Cluster A (Behebungsort):** `!r`-Escaping in `hydration.py` bereinigen vs. alle 3 Testdateien auf `repr()` umstellen | `A`: Fix in `src/qb_cubie/core/arenas/hydration.py` + Linux-Backslash-Tests<br/>`B`: Test-Assertions in 3 Dateien lockern | **Option A (Empfohlen):** Hält Fehlermeldungen für Pfade lesbar und belässt alle 46 Testverträge unverändert. |
| **E2** | **Cluster C1 (`test_arena_requirements.py`):** Test-Regex erweitern vs. Vorab-Check in `_requirements.py` | `A`: Regex `(?:missing|failed to locate) pyvenv\.cfg` in `test_arena_requirements.py`<br/>`B`: Expliziter `pyvenv.cfg`-Dateicheck in `_requirements.py` | **Option A (Empfohlen):** Spiegelt die reale Windows-`venvlauncher.exe`-Ausgabe ohne Eingriff in Nicht-Venv-Aufrufe. |
| **E3** | **Cluster B (`DocFrame`/`DocEnsurance`):** Eigenes Code-Ticket vs. Verifikation als bereits behoben | `A`: Als in `v0.1.3` (`Service-Core`) behoben vermerken und in `RUN-2c`/`LIVING_DOCS` dokumentieren<br/>`B`: Separater Code-Zyklus | **Option A (Empfohlen):** `workspace.py:164` sortiert bereits kanonisch per `.as_posix()`. |
| **E4** | **Cluster D (`Wheel / windows-2022`):** Spekulativer `experiments/`-Fix vs. Test-Diagnostik-Härtung | `A`: Nur Diagnostik-Assertion in `tests/wheel/ollama_agents_installed.py` härten; `experiments/` unberührt lassen<br/>`B`: `experiments/`-Allowlist öffnen und blind ändern | **Option A (Empfohlen):** Verhindert spekulative Änderungen bei bestehender Evidenzlücke. |

---

## 5. Verifikationstabelle & Schreibgrenzen-Nachweis

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight Git-Stand | `git status --short && git log -n 1 --oneline` | Sauber, `HEAD = 3ed48058` |
| Statische Win32-Prüfung | `MYPYPATH=src .venv/bin/mypy --platform win32 --warn-unreachable src/qb_cubie` | Exit `0` (`Success: no issues found in 56 source files`) |
| DocFrame-Sync (Lauf 1 & 2) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_UNFREEZE.md` | Lauf 2: `Updated 0 file(s)` *(vor Commit verifiziert)* |
| DocFrame-Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_UNFREEZE.md --format text` | Bestanden (`0` Fehler) |
| DocEnsurance-Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_UNFREEZE.md --format text` | Bestanden (`0` Fehler) |
| Schreibgrenze | `git status -s` | Ausschließlich `docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_UNFREEZE.md` (`src=0`, `tests=0`, bestehende `docs/=0`) |

---

## 6. Leitfragen für die Folge-Tickets

1. **`RUN-2a`:** Reproduzieren Backslash-Pfad-Strings in `test_ebt_fs_collisions.py` und `test_ebt_hydration_boundaries.py` den `!r`-Escaping-Fehler deterministisch auf Linux?
2. **`RUN-2b`:** Deckt ein `monkeypatch` auf `os.readlink` mit `\\?\`-Präfix den Windows-Fehlerpfad in `_relocation._relocate_link()` sauber ab, und lässt sich `_invoke_cowsay` mit `PickleCodec` auf Linux verlustfrei serialisieren?
3. **`RUN-2c`:** Liefert die gehärtete Assertion in `tests/wheel/ollama_agents_installed.py:207` alle relevanten Diagnosefelder (`stage`, `evidence_complete`, `status`, `error`), ohne `experiments/` zu berühren?

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../GUIDE_Quantifiers.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../../README.md)  
[↦ | Core-Dokumentation | ↤](../../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../../dev/README.md)  
[↦ | Core-Internals | ↤](../../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../../feature-drafts/virtualization/README.md)  

[↦ | Analyse: Windows-Freeze-Aufarbeitung & Drift-Abgleich (`v0.0.10` -> `v0.1.3`) | ↤](./ANALYSIS_WINDOWS_UNFREEZE.md)  
[↦ | Hypothesen & Meta-QA: `BUG-008` (`DocFrame`/`DocEnsurance`) & `BUG-009` (CI Doku-Gate) | ↤](./HYPOTHESIS_BUG-008_BUG-009.md)  
[↦ | RUN-1: BUG-008 & BUG-009 — Voll-autonomer TGD-Durchlauf (`orchestrator_attempt_2`) | ↤](./RUN-1.md)  
[↦ | RUN-1 Abschlussbericht: `BUG-008` & `BUG-009` (`orchestrator_attempt_2`) | ↤](./RUN-1_SUMMARY.md)  
[↦ | RUN-2: Windows-Freeze-Aufarbeitung & SRP-Zyklus-Zerlegung (Voll-autonomer TGD-Praxistest) | ↤](./RUN-2.md)  

</div>
<!-- /qb:frame -->
