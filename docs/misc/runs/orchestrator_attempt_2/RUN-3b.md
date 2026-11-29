# RUN-3b: Cluster 2 — Symlink-Relokation & Win32-`\\?\`-Testvertrag (`arenas`)

- **Knoten-Kette:** `PHASE_RED` (reiner Test-Portabilitäts-Fix in `tests/`, `0` `src/`-Diff)
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3b` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3b.md`)*
- **Ausgangs-Commit (`HEAD`):** Abschluss-Commit von `RUN-3a`
- **Herkunft:** `AGY Orchestrator (Gemini 4 Neon, Medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Portabilitäts-Fix in `tests/tests_core/tests_arenas/test_ci_platform_stage1.py` für `test_relocate_link_handles_symlinked_base_prefix` (Verwendung von `_relocation._readlink_target(script_link)` statt rohem `os.readlink`) und `test_relocate_link_strips_win32_extended_length_prefix` (kein Doppel-`\\?\`-Präfix im Monkeypatch + `_readlink_target()`-Assertion sowie Linux-Simulation eines bereits `\\?\`-präfigierten `original_readlink`).
- **Out-of-Scope:** `0` Änderungen in `src/qb_cubie/core/arenas/_relocation.py` oder anderen Dateien.
- **API-/Stopp-Regel:** Bei Bedarf nach `src/`-Änderungen oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- `ANALYSIS_WINDOWS_COMPAT.md` (Entscheidung `E2`): Reiner Test-Portabilitätsfehler; `_relocation._readlink_target()` in `src/` ist bereits korrekt.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Ausführung in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokaler Commit mit `git add tests/tests_core/tests_arenas/test_ci_platform_stage1.py` (`src/=0`, `docs/=0`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E2` Standard-Empfehlung).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Fixture-Hygiene (`F3`)
- [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md) — Abschnitt Cluster 2 & `E2`
- [test_ci_platform_stage1.py](../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py) — betroffene Symlink-Relokationstests

### Nur bei Bedarf (`On-Demand`)
- [_relocation.py](../../../../src/qb_cubie/core/arenas/_relocation.py) — `_readlink_target()` Referenz (nur lesend)
