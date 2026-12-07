<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# SERIES SUMMARY: Gutachten-Konsolidierung `E1`–`E10` (`RUN-1` – `RUN-8`, Option B)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~10:46 (CET)
- **Synthesebasis:** `RUN-004.md`, `RUN-005.md`, `SERIES.md`, `GUTACHTEN.md`, `RUN-1_SUMMARY.md`..`RUN-8_SUMMARY.md`, Git-Historie `449558f4..0e0e6bc2`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `0e0e6bc2`)
- **Git-Log:** `0e0e6bc2` ("docs(onboarding): add 5-minute quickstart, M10/TempFS/PHASE_RED patterns, DocFrame freeze and changelog sync (E9, E10)")

---

```text
Serie:         docs/misc/runs/run_004_gutachten/ (Option B — EMPFEHLUNGEN: ALLE)
Aufträge:      RUN-004.md (RUN-1..RUN-5) -> geplante Quota-Pause (4b10222d) -> RUN-005.md (RUN-6..RUN-8 + Abschluss)
Baseline/Ende: 449558f4 -> 0e0e6bc2 (26 produktive atomare Commits + 1 User-Pause-Commit; kein git push)
Gesamtstatus:  Vollständig abgeschlossen (8/8 Zyklen, 10/10 Empfehlungen E1-E10, 10/10 Matrix-Einträge M1-M10)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

Die achtstufige TGD-Konsolidierungsserie über [`RUN-004.md`](../RUN-004.md) (`RUN-1`–`RUN-5`) und die planmäßige Wiederaufnahme [`RUN-005.md`](../RUN-005.md) (`RUN-6`–`RUN-8`) hat alle zehn Empfehlungen (**`E1`–`E10`**), alle zehn Einträge der Fehler-Überlebens-Matrix (**`M1`–`M10`**) und alle priorisierten Zielhypothesen (**`H-D1`, `H-D3`, `H-D4`, `H-G1`–`H-G3`**) aus [`../../../../../../GUTACHTEN.md`](../../../../../../GUTACHTEN.md) vollständig, schreibgrenzen-rein und ohne `git push` umgesetzt:

* **Schicht 1 — Release-, Packaging- & Wheel-Reife (`RUN-1`–`RUN-3`):** CI-gegateter Release-Workflow (`BUG-011` archiviert), PEP-561 `py.typed` + Wheel-Consumer-MyPy-Check (`BUG-012` archiviert) und schlankes Core-Wheel (`{"qb_cubie"}` nach Auslagerung von `ollama_agents`/`cubie_benchmarks` nach `../../../../../../experiments`).
* **Schicht 2 — Struktur-Fundament, Isolations-Hygiene & API-Symmetrie (`RUN-4`–`RUN-6`):** `ebt.py` verhaltensneutral von `769` auf **`411` LOC** (`< 450`) gespalten, Styleguide auf `20`/`500` vereinheitlicht, zweistufiges `post.fs`-Confinement + symlink-/junction-sicheres `_cleanup.py::remove_readonly` + balancierter CommonMark-Link-Scanner (`BUG-010` archiviert), `EBT.run() -> RunTrace` + `_DEFAULT_REPORTER`, 6 neue Top-Level-Exports inkl. lazy PEP-562 `DocEnsurance`, `MSGspecCodec`/`CloudpickleCodec`-Fixes und `Pylint`-Adapter-Parität.
* **Schicht 3 — Eigen-Dogfooding, Fokus-Schutz & Onboarding (`RUN-7`–`RUN-8`):** `../../../../../../tests/test_lint.py` vollständig auf `qb_cubie.AstLinter` (`Ruff`, `Pylint`, `MyPy --warn-unused-ignores`, `@pytest.mark.fast` `SourceLinter`/`NoInlineSuppressionRule`) migriert, alle 5 toten `# type: ignore` entfernt, zwei reale Exclude-Regex-Bugs in `MyPy` (`re.escape`) und `Pylint` (`_escape_pylint_path_pattern` gegen `PureWindowsPath`) behoben sowie 5-Minuten-Einstieg, `PHASE_RED`/`TempFS`-`cwd`/`M10`-Muster, `DocFrame`-Freeze (`E9`) und finale Bug-/Changelog-Konsistenz hergestellt.

---

## 1. Gesamtüberblick & Kennzahlen (`449558f4..0e0e6bc2`)

| Kennzahl | Ergebnis (`[FAKT]`) |
| :--- | :--- |
| **Gesamt-Diff (`449558f4..0e0e6bc2`)** | `84` Dateien, `+9996 / -868` Zeilen *(inkl. User-Pause-Commit `4b10222d` für `../../../../runs`)* |
| **Produktiver Diff (ohne `../../../../runs`)** | **`63` Dateien, `+7587 / -868` Zeilen** |
| — davon `../../../../../../src` | `16` Dateien, `+956 / -512` Zeilen (**`0` neue Runtime-Dependencies**; `ebt.py`: `769` $\to$ **`411` LOC**) |
| — davon `../../../../../../tests` | `19` Dateien, `+5530 / -71` Zeilen (Gesamtsuite: `2634` $\to$ **`2799+ passed`**) |
| — davon `../../../../..` (ohne `runs/`) | `17` Dateien, `+507 / -92` Zeilen |
| — davon Root-Doku, CI, Packaging, `../../../../../../scripts`, `experiments/` | `11` Dateien, `+594 / -193` Zeilen |
| **Lokale Commits auf `main`** | **`26` produktive atomare Commits** (`7× test`, `7× feat/fix/build/refactor/ci`, `2× GREEN_AUDIT`, `8× docs`, `2× E5a-Archivierung`) + `1` User-Checkpoint (`4b10222d`); **kein `git push`** |
| **Geschlossene vs. offene Bugs** | **3 geschlossen & archiviert:** `BUG-010`, `BUG-011`, `BUG-012` (`../../../SOLVED_ISSUES.md`); **1 bewusst offen:** `BUG-004` (`E9`-Freeze) |
| **`GREEN_AUDIT` & `E5a`** | **`2`** (`RUN-3` & `RUN-7`), beide im frischen Kontext `RESOLVED` & nach `E5a` nach `../../..` archiviert (`tests/GREEN_AUDIT.md` nicht vorhanden) |
| **Endstand-Gates (`HEAD 0e0e6bc2`)** | `pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py tests/test_doc_frame.py tests/test_doc_ensurance.py`: **`33 passed in 47.10s`** |

---

## 2. Abdeckungsmatrix: `E1`–`E10` & `M1`–`M10`

| ID | Thema aus `../../../../../../GUTACHTEN.md` | Zyklus | Status & zentraler Beleg |
| :-: | :--- | :-: | :--- |
| **`E1`** | Sequenzielle Schichten-Orchestrierung (Option B) | `RUN-1`–`RUN-8` | **Umgesetzt** — 8 SRP-Zyklen mit geplanter Quota-Pause (`RUN-005.md`) & frischen Knoten-Kontexten |
| **`E2` / `M1`** | Release-CI-Gating (`BUG-011`) | `RUN-1` | **Umgesetzt** — `release.yml` via `workflow_call` (`force_full_ci: true`) an 13 CI-Jobs gekoppelt (`76926e4b`) |
| **`E3` / `M2` / `H-D4`** | PEP-561 `py.typed` & Consumer-Smoke-Check (`BUG-012`) | `RUN-2` | **Umgesetzt** — `../../../../../../src/qb_cubie/py.typed`, `scripts/check_wheel.py` (`verify_wheel_typing_marker`, `verify_consumer_mypy`) (`92223afa`) |
| **`E4` / `M3` / `H-G1`** | Wheel-Entschlackung (`ollama_agents`/`cubie_benchmarks`) | `RUN-3` | **Umgesetzt** — nach `../../../../../../experiments/pyproject.toml` ausgelagert; `verify_wheel_manifest` erzwingt `{"qb_cubie"}` (`b009acb5`) |
| **`E5` / `M8`** | API-Symmetrie, Top-Level-Exports, Codecs & `Pylint`-Parität | `RUN-6` | **Umgesetzt** — `EBT.run() -> RunTrace`, `_DEFAULT_REPORTER`, 6 Top-Level-Exports (lazy `DocEnsurance`), `MSGspecCodec`/`CloudpickleCodec`-Fixes, `Pylint`-Guards (`a8eca586`) |
| **`E6` / `M5` / `M6` / `M9`** | `post.fs`-Confinement, `_remove_readonly`, `BUG-010` | `RUN-5` | **Umgesetzt** — 2-stufiges `post.fs`-Confinement, `_cleanup.py::remove_readonly`, `_markdown_links.py` (`40fe1724`) |
| **`E7` / `M7`** | `ebt.py`-Modularisierung (`< 450` LOC) & Styleguide `20`/`500` | `RUN-4` | **Umgesetzt** — `_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py`; `ebt.py = 411` LOC; `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500` (`22ed309b`) |
| **`E8` / `M4` / `H-G2`** | Eigen-Dogfooding (`test_lint.py` + `--warn-unused-ignores`) | `RUN-7` | **Umgesetzt** — `AstLinter` (`Ruff`/`Pylint`/`MyPy`) + `SourceLinter` auf `../../../../../../src` & `tests/test_*.py`, 5 tote `# type: ignore` bereinigt + `MyPy`/`Pylint`-Exclude-Regex-Fixes (`c768b6ef`) |
| **`E9`** | Fokus-Schutz & `DocFrame`-Freeze (`BUG-004` offen) | `RUN-6`, `RUN-8` | **Umgesetzt** — `DocFrame` nicht top-level exportiert, Freeze in `GUIDE_DocFrame.md` & `../../../../../../KNOWN_ISSUES.md` verankert, kein `DocSync`/Core-Umbau (`0e0e6bc2`) |
| **`E10` / `M10` / `H-D1` / `H-D3` / `H-G3`** | 5-Min-Einstieg, Positionierung, `M10`/`TempFS`/`PHASE_RED`-Muster & Verifiability | `RUN-1`–`RUN-8` | **Umgesetzt** — atomare Knoten-Commits, Decision-Records, `../../../../../../README.md`-Quickstart & nüchterne Positionierung, `M10`-`CAUTION`, `TempFS`-`cwd` & `PHASE_RED`-Importmuster (`0e0e6bc2`) |

---

## 3. Zyklus-Verlauf (`RUN-1` – `RUN-8`)

| Zyklus | Schicht & Mapping | End-Commit | Kern-Ergebnis | Berichte |
| :-: | :--- | :--- | :--- | :--- |
| **`RUN-1`** | Schicht 1 (P0): `E2`, `M1` (`BUG-011`) | `b8080a83` | `release.yml` an `ci.yml` (`workflow_call`) gekoppelt; `BUG-011` archiviert (`0` Audits) | [Ticket](RUN-1.md) · [Hypothese](HYPOTHESIS_RUN-1.md) · [Summary](RUN-1_SUMMARY.md) |
| **`RUN-2`** | Schicht 1 (P0): `E3`, `M2`, `H-D4` (`BUG-012`) | `3d8d842e` | `py.typed` + Consumer-`mypy`- & Export-Verifikation in `check_wheel.py`; `BUG-012` archiviert (`0` Audits) | [Ticket](RUN-2.md) · [Hypothese](HYPOTHESIS_RUN-2.md) · [Summary](RUN-2_SUMMARY.md) |
| **`RUN-3`** | Schicht 1 (P1): `E4`, `M3`, `H-G1` | `d32097c6` | `../../../../../../experiments/pyproject.toml` + `verify_wheel_manifest` (`{"qb_cubie"}`); `1` `GREEN_AUDIT` `RESOLVED` + `E5a`-Archivierung | [Ticket](RUN-3.md) · [Hypothese](HYPOTHESIS_RUN-3.md) · [Summary](RUN-3_SUMMARY.md) |
| **`RUN-4`** | Schicht 2 (P1/P2): `E7`, `M7`, `H-G2` | `dfb524c2` | `ebt.py` (`769` $\to$ `403` LOC) in 3 Submodule gespalten; Styleguide `20`/`500` vereinheitlicht (`0` Audits) | [Ticket](RUN-4.md) · [Hypothese](HYPOTHESIS_RUN-4.md) · [Summary](RUN-4_SUMMARY.md) |
| **`RUN-5`** | Schicht 2 (P1): `E6`, `M5`, `M6`, `M9` (`BUG-010`) | `d2449dd3` | 2-stufiges `post.fs`-Confinement, `_cleanup.py::remove_readonly`, `_markdown_links.py`; `BUG-010` archiviert (`0` Audits) | [Ticket](RUN-5.md) · [Hypothese](HYPOTHESIS_RUN-5.md) · [Summary](RUN-5_SUMMARY.md) |
| **`RUN-6`** | Schicht 2 (P1): `E5`, `M8`, `H-G2` | `f7441c2a` | `EBT.run() -> RunTrace`, 6 Top-Level-Exports (lazy `DocEnsurance`), `MSGspecCodec`/`CloudpickleCodec`, `Pylint`-Parität (`0` Audits) | [Ticket](RUN-6.md) · [Hypothese](HYPOTHESIS_RUN-6.md) · [Summary](RUN-6_SUMMARY.md) |
| **`RUN-7`** | Schicht 3 (P2): `E8`, `M4`, `H-G2` | `62a961ee` | `../../../../../../tests/test_lint.py` auf `AstLinter` + `SourceLinter` (`18.38 s` / `0.18 s` Fast), 5 tote Ignores entfernt, `MyPy`/`Pylint`-Exclude-Regex-Fixes; `1` `GREEN_AUDIT` `RESOLVED` + `E5a` | [Ticket](RUN-7.md) · [Hypothese](HYPOTHESIS_RUN-7.md) · [Summary](RUN-7_SUMMARY.md) |
| **`RUN-8`** | Schicht 3 (P2): `E9`, `E10`, `M10`, `H-D1/3`, `H-G3` | `0e0e6bc2` | Direkter `NODE_LIVING_DOCS`: 5-Min-Einstieg, Positionierung, `PHASE_RED`/`TempFS`/`M10`-Muster, `DocFrame`-Freeze, finaler Bug-/Changelog-Sync (`src=0`, `tests=0`) | [Ticket](RUN-8.md) · [Summary](RUN-8_SUMMARY.md) |

---

## 4. Vollständige Commit-Chronologie (`449558f4..0e0e6bc2`)

| # | Commit | Zyklus & Knoten | Zusammenfassung |
| :-: | :--- | :--- | :--- |
| 1 | `5505580b` | `RUN-1` · `PHASE_RED` | `test(ci): add release workflow CI-matrix gating contract tests (BUG-011)` |
| 2 | `76926e4b` | `RUN-1` · `PHASE_GREEN` | `ci(release): gate release and PyPI publish behind full CI workflow_call (BUG-011)` |
| 3 | `b8080a83` | `RUN-1` · `LIVING_DOCS` | `docs(release): close BUG-011 and document CI-gated release workflow` |
| 4 | `ab5e2de0` | `RUN-2` · `PHASE_RED` | `test(packaging): add PEP-561 py.typed and wheel consumer smoke contract tests (BUG-012)` |
| 5 | `92223afa` | `RUN-2` · `PHASE_GREEN` | `build(packaging): add PEP-561 py.typed marker and wheel consumer smoke checks (BUG-012)` |
| 6 | `3d8d842e` | `RUN-2` · `LIVING_DOCS` | `docs(packaging): close BUG-012 and document PEP-561 wheel smoke checks` |
| 7 | `2cda0698` | `RUN-3` · `PHASE_RED` | `test(packaging): add core wheel slimming contract tests and decouple experiment test imports` |
| 8 | `b009acb5` | `RUN-3` · `PHASE_GREEN` | `build(packaging): extract ollama_agents and cubie_benchmarks into experiments package (E4)` |
| 9 | `17159ca2` | `RUN-3` · `GREEN_AUDIT` | `test(audit): resolve M-W6 substring contradiction in wheel slimming contract` |
| 10 | `a5d860dc` | `RUN-3` · `LIVING_DOCS` | `docs(packaging): document core-only wheel and local experiments package (E4)` |
| 11 | `d32097c6` | `RUN-3` · `E5a`-Hygiene | `chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)` |
| 12 | `6387f936` | `RUN-4` · `PHASE_RED` | `test(styleguide): calibrate limits to 20/500 and add ebt modularization contract tests (E7)` |
| 13 | `22ed309b` | `RUN-4` · `PHASE_GREEN` | `refactor(ebt): modularize ebt.py into snapshot, validation and evaluation submodules (E7)` |
| 14 | `dfb524c2` | `RUN-4` · `LIVING_DOCS` | `docs(styleguide): resolve 500-vs-777 contradiction and document ebt submodules (E7)` |
| 15 | `c1ee309b` | `RUN-5` · `PHASE_RED` | `test(hygiene): add post.fs confinement, symlink cleanup and BUG-010 link parser contract tests` |
| 16 | `40fe1724` | `RUN-5` · `PHASE_GREEN` | `fix(hygiene): confine post.fs keys, avoid symlink chmod and fix BUG-010 link parsing (E6)` |
| 17 | `d2449dd3` | `RUN-5` · `LIVING_DOCS` | `docs(hygiene): close BUG-010 and document post.fs confinement and symlink cleanup (E6)` |
| — | `4b10222d` | *User-Checkpoint* | `LUNCH-BREAK(Run-Interrupt-Prevention): started RUN-004. The 5h-quota-limits are approaching. We prepared RUN-005.` |
| 18 | `dc18537b` | `RUN-6` · `PHASE_RED` | `test(api): add RUN-6 API symmetry, top-level exports, codecs and pylint contracts (E5)` |
| 19 | `a8eca586` | `RUN-6` · `PHASE_GREEN` | `feat(api): align EBT.run, top-level exports, codecs and Pylint adapter (E5)` |
| 20 | `f7441c2a` | `RUN-6` · `LIVING_DOCS` | `docs(api): document RUN-6 top-level exports, EBT.run symmetry, codecs and Pylint adapter (E5)` |
| 21 | `86b2031d` | `RUN-7` · `PHASE_RED` | `test(lint): dogfood AstLinter in test_lint, clean test ignores and add regex-escape contracts (E8)` |
| 22 | `c768b6ef` | `RUN-7` · `PHASE_GREEN` | `fix(lint): remove dead codecs type ignores and escape MyPy/Pylint exclude regexes (E8)` |
| 23 | `db8c3488` | `RUN-7` · `GREEN_AUDIT` | `test(audit): resolve RUN-7 GREEN_AUDIT for backslash-free Pylint --ignore-paths escaping (E8)` |
| 24 | `eab6a190` | `RUN-7` · `LIVING_DOCS` | `docs(lint): align TGD lint gate commands and document MyPy/Pylint exclude escaping (E8)` |
| 25 | `62a961ee` | `RUN-7` · `E5a`-Hygiene | `chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-7 (E5a)` |
| 26 | `0e0e6bc2` | `RUN-8` · `LIVING_DOCS` | `docs(onboarding): add 5-minute quickstart, M10/TempFS/PHASE_RED patterns, DocFrame freeze and changelog sync (E9, E10)` |

---

## 5. `GREEN_AUDIT`- & `E5a`-Protokoll

In 8 Zyklen (7 Code-/Konfig-Zyklen + 1 Doku-Zyklus) gab es exakt **2 kontrollierte `GREEN_AUDIT`-Eskalationen**, beide ohne `PM1`-/`PM2`-/`PM3`-Verstoß im frischen Audit-Kontext als **`RESOLVED`** bestätigt und nach grünem `LIVING_DOCS` strikt gemäß **`E5a`** archiviert:

1. **`RUN-3` (`17159ca2` $\to$ `d32097c6`, [`GREEN_AUDIT_RUN-004-RUN-3.md`](../../../GREEN_AUDIT_RUN-004-RUN-3.md)):** Substring-Widerspruch in `test_wheel_slimming_contract.py::M-W6` (`"benchmarks" in "cubie_benchmarks"` in der neuen Wheel-Manifest-Prüfung); minimal-invasiv präzisiert.
2. **`RUN-7` (`db8c3488` $\to$ `62a961ee`, [`GREEN_AUDIT_RUN-004-RUN-7.md`](../../../GREEN_AUDIT_RUN-004-RUN-7.md)):** `DocEnsurance` (`GUIDE_Linter.md:75`) deckte in `PHASE_GREEN` auf, dass Pylints `--ignore-paths`-Parser Patterns durch `pathlib.PureWindowsPath` jagt und `re.escape` (`.*\.venv.*`) damit zerstört (relatives `Path(".")` bricht & `xvenv.py` bleibt unescaped). `pylint.py` nutzt daher Backslash-freies Zeichenklassen-Escaping (`_escape_pylint_path_pattern` $\to$ `.*[.]venv.*`); der eingefrorene CLI-String-Test (`test_pylint_options.py:342`) wurde nach unabhängiger `AUDIT-REPRO`-Bestätigung angepasst und um einen `Path(".")`/`xvenv.py`/`xgit.py`-Regressionstest ergänzt.

---

## 6. Serien-Decision-Record (`E10` / `H-D3`)

1. **Schichtungs-Reihenfolge zahlte sich maximal aus:** Die `ebt.py`-Modularisierung (`RUN-4`) entlastete `ebt.py` vor `post.fs`-Confinement (`RUN-5`) und `EBT.run() -> RunTrace` (`RUN-6`, Endstand `411/450` LOC); `Pylint`-Parität (`RUN-6`) schuf die Basis für das `AstLinter`-Dogfooding (`RUN-7`).
2. **PEP-562 Lazy-Export für `DocEnsurance` (`RUN-6`):** Wahrte sämtliche Service-Isolations-Gates (`test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py`), ohne auf `from qb_cubie import DocEnsurance` zu verzichten; `DocFrame` blieb gemäß `E9` ausgeschlossen.
3. **Eigen-Dogfooding (`RUN-7`) bewies seinen Wert unmittelbar:** Das Umstellen von `../../../../../../tests/test_lint.py` auf `qb_cubie.AstLinter` deckte zwei echte, zuvor unsichtbare Produkt-Defekte in `MyPy` und `Pylint` (unescapte `.venv`/`.git`-Excludes gegen `pyvenv.py` sowie Pylints `PureWindowsPath`-Transformation) auf.
4. **Geplante Run-Interrupt-Prevention (`RUN-005.md`):** Die saubere Pause nach `RUN-5` (`d2449dd3` / User-Checkpoint `4b10222d`) erlaubte eine lückenlose Wiederaufnahme von `RUN-6`–`RUN-8` ohne verlorenen Kontext oder halbfertige Knoten.
5. **Strikter Fokus-Schutz (`E9`):** Kein `DocSync`-Ausbau, kein Core-Umbau für `BUG-004`, keine neuen Runtime-Abhängigkeiten (`ruff` bleibt optional außerhalb des Core-Wheels), keine Änderungen in `../ask-the-docs`, kein `git push`.

---

## 7. Abschluss-Verifikationstabelle (`HEAD 0e0e6bc2`)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Kombinierte Qualitäts-, Stil- & Doku-Gates (`HEAD 0e0e6bc2`)** | `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py tests/test_doc_frame.py tests/test_doc_ensurance.py` | **`33 passed in 47.10s`** (`18` Lint + `13` Styleguide + `2` Doku) |
| **Funktionale Gesamtsuite (letzter Code-Stand `c768b6ef`/`db8c3488`)** | `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | **`2799 passed, 12 skipped, 108 deselected`** (`536 passed` in `tests_linters/` nach `db8c3488`) |
| **MyPy strikt inkl. `--warn-unused-ignores`** | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` | **`Success: no issues found in 68 source files`** |
| **Modularisierungs- & Service-Gates** | `test_ebt_modularization_contract.py`, `test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py` | Alle **`PASSED`** (`ebt.py = 411 < 450` LOC) |
| **`E5a` Single-Active-Signal** | Prüfung auf `tests/GREEN_AUDIT.md` | Nicht vorhanden (`RUN-3` & `RUN-7` vollständig in `../../..` archiviert) |
| **Push-/Tag-Schranke** | `git status --short` & `git log -n 1 --oneline` | `HEAD = 0e0e6bc2` (lokal auf `main`; **kein `git push`**, kein Tagging) |

---

## 8. Offene Restpunkte & Übergabe-Empfehlung

1. **`BUG-004` (`DocFrame`-Parser-Robustheit, `../../../../../../KNOWN_ISSUES.md`):** Bleibt gemäß Fokus-Schutz (`E9`) bewusst offen; veraltete Modulpfade wurden in `RUN-8` bereinigt.
2. **Optionaler Klein-Follow-up aus `RUN-5`:** `scripts/provision_test_arenas.py:35` enthält weiterhin eine separate Kopie des älteren `_remove_readonly` (lag bewusst außerhalb der `../../../../../../src`-Allowlist von `RUN-5` und wurde nicht unangefordert umgebaut).
3. **Bereit für Nutzer-Review & Release-Vorbereitung:** Alle **26 produktiven atomaren Commits** (plus `4b10222d`) auf `main` sind vollständig verifiziert und bereit für Review, `git push` sowie eine reguläre Release-Vorbereitung (`DEV-GUIDE_Release-Preparation.md`).
4. **Lauf-Artefakte (``):** Die neuen/aktualisierten Berichte aus der Wiederaufnahme (`SERIES.md`, `HYPOTHESIS_RUN-6.md`, `HYPOTHESIS_RUN-7.md`, `RUN-6_SUMMARY.md`, `RUN-7_SUMMARY.md`, `RUN-8_SUMMARY.md`, `SERIES_SUMMARY.md`) liegen sauber ungestaged im Working Tree und können nach Sichtung gemäß 3-Zustands-Lebenszyklus committet, nach `docs/misc/lake/` archiviert oder bereinigt werden.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[Ursprungsauftrag (`RUN-004.md`)](../RUN-004.md) • [Wiederaufnahme (`RUN-005.md`)](../RUN-005.md) • [Serien-Fahrplan (`SERIES.md`)](SERIES.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [SOLVED_ISSUES.md](../../../SOLVED_ISSUES.md) • [CHANGELOG.md](../../../../../../CHANGELOG.md)
<!-- /qb:frame -->
