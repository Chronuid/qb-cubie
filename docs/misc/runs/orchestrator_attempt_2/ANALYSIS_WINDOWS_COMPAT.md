<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Analyse: Windows-2022-Kompatibilität (`CI-Data-2` Cluster 1–5 & SRP-Schnitt)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 29. November 2026, ~05:03 (CET)
- **Synthesebasis:** `docs/misc/runs/orchestrator_attempt_2/RUN-3.md`, `CI_PLATFORM_STATUS.md`, `docs/misc/lake/CI-Data-2-Repository_windows-2022_Python_3.13.md`, `docs/misc/lake/CI-Data-2-Wheel_windows-2022_Python_3.13.md`, `src/qb_cubie/core/service_core/workspace.py`, `src/qb_cubie/core/arenas/_relocation.py`, `src/qb_cubie/core/arenas/hydration.py`, `tests/test_doc_ensurance.py`, `tests/tests_core/tests_arenas/test_ci_platform_stage1.py`, `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py`, `tests/wheel/ollama_agents_installed.py`, `experiments/benchmarks/cubie_benchmarks/execution/_episode.py`, `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py`
- **Stand:** qb-cubie (`v0.1.3`, Branch `experimental`, Commit `9acb3e37`)
- **Git-Log:** `9acb3e37` ("Tried to prepare orchestrator_attempt_2/RUN-3.md")

---

```text
Scope: Rein lesende Ist-Vermessung (NODE_ANALYSIS) für orchestrator_attempt_2/RUN-3.
Schreibgrenze: Exklusiv docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_COMPAT.md (0 Diff in src/, tests/, docs/GUIDE_*, docs/dev/, CI_PLATFORM_STATUS.md, .github/workflows/ci.yml, KNOWN_ISSUES.md).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **[ABWEICHUNG] Cluster 1 (`InMemoryWorkspaceView`) ist ein echter Produktions-Bug in `src/`:** In `src/qb_cubie/core/service_core/workspace.py:74` prüft `InMemoryWorkspaceView._normalize_query()` nur `if candidate.is_absolute():`. Auf Windows hat ein laufwerksloser Root-Pfad wie `Path("/virtual_repo/docs/.assets/cubie-small.png")` (`PureWindowsPath`) `is_absolute() == False`, aber `anchor == "\\"` — weshalb `_strip_root()` umgangen wird und `view.has_path(...)` `False` liefert. `GUIDE_Service-Core.md:238` ist korrekt und bleibt unverändert.
2. **[ABWEICHUNG] Cluster 2 (`_relocation`-Symlink-Tests) & Cluster 3 (`hydration`-Backslash-Test) sind reine Test-Portabilitätsfehler in `tests/` (`0` Änderungen in `src/`):**
   - `test_ci_platform_stage1.py:164` ruft rohes `os.readlink(script_link)` statt `_relocation._readlink_target(script_link)` auf (`\\?\`-Präfix auf Windows).
   - `test_ci_platform_stage1.py:196,200` prependet `\\?\` im Monkeypatch blind auf ein unter Windows bereits `\\?\`-präfigiertes `os.readlink()` (Doppel-Präfix `\\?\...`) und prüft erneut über rohes `original_readlink`.
   - `test_ebt_hydration_boundaries.py:403` nutzt `r"nested\sub/../../outside"`, was auf POSIX 1 Verzeichnis + 2 `..` (Ausbruch), auf Windows aber 2 Verzeichnisse + 2 `..` (innerhalb des Workspace!) ergibt.
3. **[RISIKO / EVIDENZLÜCKE] Cluster 4 (`Wheel / windows-2022`: `developer_agent` `infrastructure_error`, `error=None`):** Die Ursache für `error=None` ist exakt belegt: `_failure(status, reason)` in `experiments/benchmarks/cubie_benchmarks/execution/_episode.py:105-108` speichert den Fehlergrund unter `"reason"`, während `_assert_stage_completed()` in `tests/wheel/ollama_agents_installed.py:195` nur `run.get("error")` ausliest. Die eigentliche Windows-Laufzeitursache des `developer_agent`-Abbruchs ist lokal unter Linux **nicht** ohne spekulatives Raten belegbar (Evidenzlücke) und erfordert gemäß Ehrlichkeits-Schranke zunächst Diagnostik-Härtung (`reason` + `transport/stderr.log`) statt blinder Code-Änderungen.
4. **[BLOCKER] Cluster 5 (`M12`-Gate & Status-Sync):** `.github/workflows/ci.yml:66,92` führt bereits die 3-OS-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022`), enthält aber noch veraltete Einfrierungs-Kommentare (`docs/CI_PLATFORM_STATUS.md`). `tests/tests_meta/test_ci_workflow_docs_gate.py:523-525` (`M12`) schlägt aktuell auf allen Plattformen fehl (`1 failed, 145 passed` im betroffenen Baseline-Lauf) und muss als **abschließende Schicht** auf die 3-OS-Matrix synchronisiert werden — inklusive ehrlichem Vermerk in `CI_PLATFORM_STATUS.md` zur noch ausstehenden GitHub-Actions-Verifikation (insbesondere `-m slow` und `Wheel` auf `windows-2022`).

---

## 1. Detail-Analyse der fünf Befund-Cluster (`Ist` vs. `Hypothese` vs. `Evidenzlücke`)

### Cluster 1 — `DocEnsurance` / `InMemoryWorkspaceView` (`1` Repo-Fehler auf `windows-2022`)

- **Ist (belegt):**
  - `docs/services/GUIDE_Service-Core.md:242-254` konstruiert `InMemoryWorkspaceView(root=Path("/virtual_repo"), paths=("docs/GUIDE_Alpha.md", "docs/.assets/cubie-small.png"))` und prüft als 4. Check `view.has_path("/virtual_repo/docs/.assets/cubie-small.png")`.
  - Auf `windows-2022` (Python 3.13 & 3.14) meldet `tests/test_doc_ensurance.py::test_docs_code_examples`: `expected 'WorkspaceView-Checks: (True, True, True, True, False)', got 'WorkspaceView-Checks: (True, True, True, False, False)'` (`CI-Data-2-Repository_windows-2022_Python_3.13.md:47`).
  - Lokale Gegenprobe unter Linux mit `pathlib.PureWindowsPath`:
    - `PureWindowsPath('/virtual_repo/docs/.assets/cubie-small.png').is_absolute()` $\to$ `False` (kein Laufwerksbuchstabe/UNC-Share, aber `anchor == '\\'`).
    - `PureWindowsPath('/virtual_repo/docs/.assets/cubie-small.png').relative_to(PureWindowsPath('/virtual_repo'))` $\to$ `PureWindowsPath('docs/.assets/cubie-small.png')` (funktioniert fehlerfrei!).
  - In `src/qb_cubie/core/service_core/workspace.py:71-82` (`InMemoryWorkspaceView._normalize_query`) verzweigt Zeile 74 auf `if candidate.is_absolute():`. Bei `False` fällt die Methode in `else: raw = str(rel_or_abs).replace("\\", "/")` (Zeile 80) und erzeugt `norm = "virtual_repo/docs/.assets/cubie-small.png"`, was nicht in `self._known` liegt.
- **Soll & Falsifikation unter Linux:**
  - Fix ausschließlich in `src/qb_cubie/core/service_core/workspace.py:74` (`if candidate.is_absolute() or candidate.anchor:` — optional zusätzlich Absicherung gegen `candidate.drive` ohne `anchor`). Damit wird auch für laufwerkslose verankerte Pfade (`/virtual_repo/...`) `_strip_root(candidate)` aufgerufen.
  - Deterministische Linux-Falsifikation in `tests/tests_core/tests_service_core/test_workspace.py`: `monkeypatch.setattr(ws, "Path", PureWindowsPath)` auf dem `InMemoryWorkspaceView`-Szenario mit `root=PureWindowsPath("/virtual_repo")` und `has_path("/virtual_repo/docs/.assets/cubie-small.png")` (rot vor Fix, grün nach Fix).
  - `docs/services/GUIDE_Service-Core.md` bleibt unverändert (`0` Diff).

### Cluster 2 — Symlink-Relokation & Win32-`\\?\`-Testvertrag (`2` Repo-Fehler auf `windows-2022`)

- **Ist (belegt):**
  - `src/qb_cubie/core/arenas/_relocation.py:49-56` definiert `_readlink_target(script)` explizit zur Entfernung von `\\?\` und `\\?\UNC\` aus `os.readlink(script)`.
  - `tests/tests_core/tests_arenas/test_ci_platform_stage1.py:164` (`test_relocate_link_handles_symlinked_base_prefix`) umgeht `_readlink_target()` und prüft direkt `assert Path(os.readlink(script_link)).resolve() == clone_body.resolve()`. Auf Windows liefert `os.readlink(script_link)` `'\\\\?\\C:\\...'`, und `Path('\\\\?\\C:\\...').resolve()` ergibt `WindowsPath('//?/C:/...') != WindowsPath('C:/...')`.
  - `tests/tests_core/tests_arenas/test_ci_platform_stage1.py:192-200` (`test_relocate_link_strips_win32_extended_length_prefix`) monkeypatcht `_relocation.os.readlink` mit `f"\\\\?\\{original_readlink(path)}"`. Da `original_readlink(path)` auf Windows bereits `'\\\\?\\C:\\...'` zurückgibt, entsteht ein doppeltes Präfix `'\\\\?\\\\\\?\\C:\\...'`. `_readlink_target()` entfernt nur ein `\\\\?\\`, sodass `Path('\\\\?\\C:\\...')` übrig bleibt und `target.resolve().is_relative_to(clone.resolve())` (`_relocation.py:67`) `RuntimeError` wirft. Zeile 200 nutzt zudem erneut rohes `original_readlink(script_link)`.
- **Soll & Falsifikation unter Linux:**
  - Reiner Test-Portabilitätsfehler (`tests/tests_core/tests_arenas/test_ci_platform_stage1.py` only, `0` Diff in `src/`).
  - In `test_relocate_link_handles_symlinked_base_prefix`: `_relocation._readlink_target(script_link).resolve() == clone_body.resolve()` verwenden.
  - In `test_relocate_link_strips_win32_extended_length_prefix`: Im Monkeypatch ein bereits vorhandenes `\\?\` nicht verdoppeln (z. B. `raw if raw.startswith("\\\\?\\") else f"\\\\?\\{raw}"`) und in der Schluss-Assertion `_relocation._readlink_target(script_link).resolve()` (nach Wiederherstellung von `os.readlink` bzw. ohne Doppel-Präfix) prüfen.
  - Deterministische Linux-Falsifikation: In `test_relocate_link_strips_win32_extended_length_prefix` bzw. einem dedizierten Fall kann simuliert werden, dass `original_readlink` selbst bereits `\\?\` liefert.

### Cluster 3 — Backslash-Regressionstest in `test_ebt_hydration_boundaries.py` (`2` Repo-Fehler auf `windows-2022`)

- **Ist (belegt):**
  - `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py:394-406` (`test_hydration_error_preserves_backslash_destination_without_escaping`) nutzt für `destination_kind == "nested-parent"` den Pfad `r"nested\sub/../../outside"`.
  - Auf POSIX ist `\` ein reguläres Dateinamen-Zeichen (`Path(r"nested\sub/../../outside").parts == ('nested\\sub', '..', '..', 'outside')`): 1 Verzeichnis + 2 `..` $\to$ Workspace-Ausbruch (`ValueError`).
  - Auf Windows ist `\` ein Pfadtrenner (`PureWindowsPath(r"nested\sub/../../outside").parts == ('nested', 'sub', '..', '..', 'outside')`): 2 Verzeichnisse + 2 `..` $\to$ landet legal auf `root / "outside"`, weshalb `src/qb_cubie/core/arenas/hydration.py:95-108` (`_Hydrator._checked`) keinen `ValueError` auslöst (`CI-Data-2-Repository_windows-2022_Python_3.13.md:161,243`).
  - `hydration.py` verhält sich auf Windows fachlich korrekt: Relative Pfade mit `\` sind auf Windows reguläre Unterpfade und dürfen nicht pauschal verboten werden.
- **Soll:**
  - Reiner Test-Portabilitätsfehler (`tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` only, `0` Diff in `src/`).
  - Test-Eingabe auf `r"nested\sub/../../../outside"` (3 `..`-Sprünge) ändern, sodass der Pfad auf Windows (2 Ebenen + 3 `..`) **und** POSIX (1 Ebene + 3 `..`) deterministisch aus dem Workspace ausbricht und die `ValueError`-Fehlermeldung mit `'nested\sub/../../../outside'` verifiziert wird.

### Cluster 4 — `Wheel / windows-2022`: `developer_agent` `infrastructure_error` (`1` Wheel-Fehler)

- **Ist (belegt):**
  - `CI-Data-2-Wheel_windows-2022_Python_3.13.md:72`: `stage='calibration' role='developer' archive='results\\developer-calibration\\...' evidence_complete=True incomplete_runs=[{'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 1}, {'status': 'infrastructure_error', 'error': None, 'benchmark': 'developer_agent', 'repetition': 2}]`.
  - Warum `error` gleich `None` ist (exakt belegt):
    - `experiments/benchmarks/cubie_benchmarks/execution/_episode.py:105-108` (`_failure(status, reason)`) und `:121` speichern den Fehlertext unter dem Schlüssel **`"reason"`** in `result.json` / `archive['runs']`, nicht unter `"error"`.
    - `tests/wheel/ollama_agents_installed.py:191-208` (`_assert_stage_completed()`) extrahiert `'error': run.get('error')` und ignoriert `'reason'`, `'process_reason'`, `'phases'` sowie `transport/stderr.log`.
- **Evidenzlücke (ehrlich ausgewiesen):**
  - Warum genau die beiden `developer-calibration`-Attempts auf `windows-2022` in `infrastructure_error` liefen (während `reviewer-calibration` mit 4 Attempts durchlief), ist aus dem CI-Log **nicht** ablesbar, weil `reason` verschluckt wurde und keine `transport/stderr.log` / `phases`-Details im Fehler-Output stehen.
  - Mögliche Ursachen (reine **Hypothesen**, unter Linux nicht ohne Windows-CI beweisbar): Unterschiede zwischen `experiments/ollama-agents/ollama_agents/developer/tools.py:30-35` (`sys.executable, '-I', '-B', '-m', 'pytest', ...` + `env`-Kopie ohne `PATH`-Filterung) und `reviewer/tools.py:52-55`, oder Prozess-/Pfadverhalten in `JsonlProcess` / `DeveloperAdapter`.
- **Soll gemäß Ehrlichkeits-Schranke:**
  - **Kein spekulativer Fix** in `experiments/ollama-agents/` oder `experiments/benchmarks/`.
  - Stattdessen `_assert_stage_completed()` in `tests/wheel/ollama_agents_installed.py` so erweitern, dass `reason`, `process_reason`, fehlgeschlagene `phases`-Auszüge sowie (falls vorhanden) ein begrenzter Auszug aus `episodes/*/transport/stderr.log` bei `status != 'completed'` ausgegeben werden, sodass beim nächsten `windows-2022`-CI-Lauf die echte Ursache unmittelbar sichtbar wird.

### Cluster 5 — `M12` CI-Matrix-Gate & Status-Sync (`1` Repo-Fehler auf allen 3 OS)

- **Ist (belegt):**
  - `.github/workflows/ci.yml:66,92` aktiviert `os: [ubuntu-24.04, macos-15, windows-2022]` für `wheel` und `tests`, trägt aber in Zeilen 64–65 und 90–91 noch veraltete Kommentare (`windows-2022 is temporarily frozen/disabled...`, `See docs/CI_PLATFORM_STATUS.md`).
  - `tests/tests_meta/test_ci_workflow_docs_gate.py:506-542` (`test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners`) prüft weiterhin `no_active_windows_2022` und `["os: [ubuntu-24.04, macos-15]", "os: [ubuntu-24.04, macos-15]"]` — und schlägt daher lokal auf Linux sowie in `CI-Data-2` auf allen 3 OS fehl.
  - `CI_PLATFORM_STATUS.md:33,40-53` führt `windows-2022` noch als eingefroren (`⏸️ Eingefroren`) und beschreibt den historischen Stand vor `RUN-3`.
- **Soll (abschließende Schicht nach Cluster 1–4):**
  - `tests/tests_meta/test_ci_workflow_docs_gate.py` (`M12`) auf die 3-OS-Matrix `["os: [ubuntu-24.04, macos-15, windows-2022]", "os: [ubuntu-24.04, macos-15, windows-2022]"]` umstellen.
  - Veraltete Freeze-Kommentare in `.github/workflows/ci.yml` bereinigen (ohne die Matrix zu ändern).
  - `CI_PLATFORM_STATUS.md` ehrlich aktualisieren: `windows-2022` ist in `ci.yml` reaktiviert, die Befunde aus Cluster 1–3 sind lokal (inkl. Linux-Falsifikation für Windows-Pfadsemantik) behoben, Cluster 4 liefert mit `reason`-Diagnostik die fehlende `windows-2022`-Evidenz, und die vollständige GitHub-Actions-Bestätigung (inkl. `-m slow` und `Wheel` auf `windows-2022`) steht bis zum nächsten Push noch aus.

---

## 2. Entscheidungsmatrix (`E1..E5`) für `Consent-by-Exception` (`EMPFEHLUNGEN: ALLE`)

| ID | Entscheidungspunkt | Alternativen | Empfehlung (Standard) | Begründung |
| :--- | :--- | :--- | :--- | :--- |
| **E1** | **Cluster 1: Fix-Ort (`InMemoryWorkspaceView` vs. Doku)** | A) `InMemoryWorkspaceView._normalize_query()` in `workspace.py` um `candidate.anchor` erweitern<br/>B) Nur Beispiel in `GUIDE_Service-Core.md` auf relativen Pfad ändern | **A) Fix in `src/qb_cubie/core/service_core/workspace.py` (`Empfehlung (Standard)`)** | Verhindert stille Falsch-Negative für alle laufwerkslosen verankerten Pfade (`/virtual_repo/...`) auf Windows; `GUIDE_Service-Core.md` bleibt unangetastet. |
| **E2** | **Cluster 2: `_relocation`-Symlink-Tests** | A) Nur `tests/tests_core/tests_arenas/test_ci_platform_stage1.py` auf `_readlink_target()` & nicht-verdoppelnden Monkeypatch korrigieren<br/>B) Auch `_readlink_target()` in `_relocation.py` mehrfach strippen | **A) Reiner Test-Fix in `test_ci_platform_stage1.py` (`Empfehlung (Standard)`)** | Win32 `os.readlink()` liefert maximal ein `\\?\`-Präfix; `_readlink_target()` in `src/` ist bereits korrekt. |
| **E3** | **Cluster 3: `hydration`-Backslash-Test** | A) Nur Testeingabe in `test_ebt_hydration_boundaries.py:403` auf `r"nested\sub/../../../outside"` (3 `..`) erhöhen<br/>B) `\` in `hydration.py` für relative Ziele verbieten | **A) Reiner Test-Fix in `test_ebt_hydration_boundaries.py` (`Empfehlung (Standard)`)** | Auf Windows ist `\` der reguläre Pfadtrenner; ein Verbot in `hydration.py` würde valide Windows-Mappings brechen. |
| **E4** | **Cluster 4: `Wheel / developer_agent` unter `windows-2022`** | A) Diagnostik in `tests/wheel/ollama_agents_installed.py::_assert_stage_completed()` härten (`reason`, `process_reason`, `stderr.log`) und auf Windows-CI-Lauf warten<br/>B) Spekulativen Fix in `experiments/ollama-agents/` ohne Windows-Beleg versuchen | **A) Diagnostik-Härtung + ehrlicher Status (`Empfehlung (Standard)`)** | Strikte Einhaltung der Ehrlichkeits-Schranke aus `RUN-3.md`: Kein Raten bei lokaler Evidenzlücke (`error=None`). |
| **E5** | **Cluster 5: `M12`-Guard, `.github/workflows/ci.yml` & `CI_PLATFORM_STATUS.md`** | A) `M12` auf 3-OS-Matrix aktualisieren, Freeze-Kommentare in `ci.yml` bereinigen, `CI_PLATFORM_STATUS.md` mit offenem Windows-CI-Vorbehalt aktualisieren<br/>B) `windows-2022` erneut einfrieren | **A) 3-OS-Matrix im `M12`-Guard + ehrlicher Vorbehalt (`Empfehlung (Standard)`)** | Entspricht `RUN-3.md` Out-of-Scope („Kein Entfernen oder Rück-Einfrieren von `windows-2022`“). |

---

## 3. Empfohlene Knoten-Ketten (`RUN-3a` .. `RUN-3e`)

Alle Folge-Runs werden als fokussierte `Typ B`-Tickets unter `docs/misc/runs/orchestrator_attempt_2/` sequenziell abgearbeitet:

| Run | Cluster & Ziel | Empfohlene Knoten-Kette | Exakte Allowlist (pro Schicht) |
| :--- | :--- | :--- | :--- |
| **`RUN-3a`** | **Cluster 1:** `InMemoryWorkspaceView._normalize_query()` | `PHASE_RED` $\to$ `PHASE_GREEN` *(kein `HYPOTHESIS`/`LIVING_DOCS` nötig, da `GUIDE_Service-Core.md` unverändert bleibt)* | `PHASE_RED`: `tests/tests_core/tests_service_core/test_workspace.py`<br/>`PHASE_GREEN`: `src/qb_cubie/core/service_core/workspace.py` |
| **`RUN-3b`** | **Cluster 2:** Symlink-Relokation & Win32-`\\?\`-Testvertrag | `PHASE_RED` (oder direkter Test-Fix in `PHASE_RED` mit Linux-`\\?\`-Simulation) $\to$ Check *(kein `src/`-Diff)* | `tests/tests_core/tests_arenas/test_ci_platform_stage1.py` |
| **`RUN-3c`** | **Cluster 3:** Backslash-Escape-Test in `hydration_boundaries` | `PHASE_RED` / direkter Test-Fix + Verifikation *(kein `src/`-Diff)* | `tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` |
| **`RUN-3d`** | **Cluster 4:** `reason`-Diagnostik in `ollama_agents_installed.py` | `PHASE_RED` (Unit-Test für `_assert_stage_completed` mit `reason` statt `error`) $\to$ `PHASE_GREEN` (bzw. Test-Härtung in `tests/wheel/ollama_agents_installed.py`) | `tests/wheel/ollama_agents_installed.py` (ggf. + dedizierter Unit-Test in `tests/tests_meta/` oder `tests/wheel/` nach `check_wheel.py`-Scope) |
| **`RUN-3e`** | **Cluster 5:** `M12` 3-OS-Matrix, `ci.yml`-Kommentare & `CI_PLATFORM_STATUS.md` | `PHASE_RED`/`PHASE_GREEN` (`M12`-Test + `ci.yml`-Kommentare) $\to$ `LIVING_DOCS` (`CI_PLATFORM_STATUS.md` + `docframe`/`docensurance`) | Code/Test: `tests/tests_meta/test_ci_workflow_docs_gate.py`, `.github/workflows/ci.yml`<br/>`LIVING_DOCS`: `CI_PLATFORM_STATUS.md` |

> [!NOTE]
> Da `RUN-3a`..`RUN-3e` durch diese Analyse vollständig vorentschieden sind (`E1`–`E5`), entfällt in allen fünf Schichten ein separater `NODE_HYPOTHESIS`-Durchlauf.

---

## 4. Verifikationsprotokoll (`NODE_ANALYSIS`)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight Git-Status & HEAD** | `git status --short && git log -n 1 --oneline` | Sauberer Ausgangsstand auf `experimental` (`9acb3e37`) |
| **Betroffene Test-Suites (Ist-Baseline)** | `.venv/bin/python -m pytest -q tests/test_doc_ensurance.py tests/tests_core/tests_service_core/test_workspace.py tests/tests_core/tests_arenas/test_ci_platform_stage1.py tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py tests/tests_meta/test_ci_workflow_docs_gate.py` | `1 failed, 145 passed in 30.41s` (einziger Fehlschlag: `M12` in `test_ci_workflow_docs_gate.py`) |
| **Windows-Pfad-Probe (`PureWindowsPath`)** | `.venv/bin/python -c "from pathlib import PureWindowsPath; ..."` | `False False` für `.is_absolute()` auf `/virtual_repo`, `.relative_to()` liefert `docs\.assets\cubie-small.png` |
| **DocFrame Sync (2× Idempotenz)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_COMPAT.md` | Lauf 1 & Lauf 2: siehe Abschluss-Verifikation |
| **DocFrame Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_COMPAT.md --format text` | Bestanden (`0` Fehler) |
| **DocEnsurance Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/orchestrator_attempt_2/ANALYSIS_WINDOWS_COMPAT.md --format text` | Bestanden (`0` Fehler) |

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

[↦ | Analyse: Windows-2022-Kompatibilität (`CI-Data-2` Cluster 1–5 & SRP-Schnitt) | ↤](./ANALYSIS_WINDOWS_COMPAT.md)  
[↦ | Analyse: Windows-Freeze-Aufarbeitung & Drift-Abgleich (`v0.0.10` -> `v0.1.3`) | ↤](./ANALYSIS_WINDOWS_UNFREEZE.md)  
[↦ | Hypothesen & Meta-QA: `BUG-008` (`DocFrame`/`DocEnsurance`) & `BUG-009` (CI Doku-Gate) | ↤](./HYPOTHESIS_BUG-008_BUG-009.md)  
[↦ | RUN-1: BUG-008 & BUG-009 — Voll-autonomer TGD-Durchlauf (`orchestrator_attempt_2`) | ↤](./RUN-1.md)  
[↦ | RUN-1 Abschlussbericht: `BUG-008` & `BUG-009` (`orchestrator_attempt_2`) | ↤](./RUN-1_SUMMARY.md)  
[↦ | RUN-2: Windows-Freeze-Aufarbeitung & SRP-Zyklus-Zerlegung (Voll-autonomer TGD-Praxistest) | ↤](./RUN-2.md)  
[↦ | RUN-2 Abschlussbericht: Windows-Freeze-Aufarbeitung & SRP-Zyklus-Zerlegung | ↤](./RUN-2_SUMMARY.md)  
[↦ | RUN-2a: Cluster A — Pfad-Escaping in `hydration.py` (Voll-autonomer TGD-Zyklus) | ↤](./RUN-2a.md)  
[↦ | RUN-2b: Cluster C — Arena/Relocation & `spawn`-Einzelbefunde (Voll-autonomer TGD-Zyklus) | ↤](./RUN-2b.md)  
[↦ | RUN-2c: Cluster D (Diagnostik-Härtung) & Cluster B Doku-Sync (Voll-autonomer TGD-Zyklus) | ↤](./RUN-2c.md)  
[↦ | RUN-2z: Re-Enablement `windows-2022` in GitHub Actions (Wartendes Folge-Ticket / Klasse 2) | ↤](./RUN-2z_CI_REENABLE.md)  
[↦ | RUN-3: Windows-2022-Kompatibilität abschließen (`CI-Data-2`-Befunde & Matrix-Vertrag) | ↤](./RUN-3.md)  
[↦ | SERIES: Windows-Freeze-Aufarbeitung (`RUN-2a` .. `RUN-2c` + `RUN-2z`) | ↤](./SERIES_WINDOWS_UNFREEZE.md)  

</div>
<!-- /qb:frame -->
