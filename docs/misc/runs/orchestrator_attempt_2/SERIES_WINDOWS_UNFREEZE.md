# SERIES: Windows-Freeze-Aufarbeitung (`RUN-2a` .. `RUN-2c` + `RUN-2z`)

- **Ablage:** `docs/misc/runs/orchestrator_attempt_2/`
- **Ausgangs-Commit (`HEAD`):** `e90e1715` (`RUN-2 (ANALYSIS): Windows freeze drift analysis and SRP cycle plan`)
- **Basis-Analyse:** [ANALYSIS_WINDOWS_UNFREEZE.md](./ANALYSIS_WINDOWS_UNFREEZE.md)
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-2<k>` wird vor Start von `RUN-2<k+1>` bis `LIVING_DOCS` abgeschlossen)*

## 1. Schnitt-Begründung (SRP / Schichten)
- Gemäß `DEV-GUIDE_Run-Documents.md` §2 werden die in `ANALYSIS_WINDOWS_UNFREEZE.md` lokalisierten Fehler-Cluster strikt nach unabhängigen Ursachen und Subsystemen getrennt:
  1. **`RUN-2a` (Cluster A):** `!r`-Pfad-Escaping in `src/qb_cubie/core/arenas/hydration.py` (46 historische Repo-Fehler).
  2. **`RUN-2b` (Cluster C):** Drei isolierte Arena-/Relocation- & `spawn`-Einzelbefunde (`_relocation.py`, `test_ci_platform_stage1.py`, `test_ci_platform_stage2.py`, `test_arena_requirements.py`).
  3. **`RUN-2c` (Cluster D + Cluster B Doku-Sync):** Test-Diagnostik-Härtung in `tests/wheel/ollama_agents_installed.py` (ohne spekulative `experiments/`-Edits) und ehrliche Aktualisierung von `CI_PLATFORM_STATUS.md` inkl. Vermerk, dass Cluster B in `v0.1.3` (`Service-Core`) bereits behoben ist.
  4. **`RUN-2z` (Wartend / Out-of-Scope für lokalen Linux-Host):** Re-Enablement von `windows-2022` in `.github/workflows/ci.yml` nach menschlichem Review und `git push`.

## 2. Zyklus-Fahrplan
| Run | Scope / Schicht | Abhängigkeit | Status | Commit |
| :--- | :--- | :--- | :--- | :--- |
| [`RUN-2a.md`](./RUN-2a.md) | Cluster A (`hydration.py` `!r`-Escaping) | `HEAD` `e90e1715` | `Abgeschlossen` | `45a6b1e3` |
| [`RUN-2b.md`](./RUN-2b.md) | Cluster C (`_relocation.py` `\\?\`, `_invoke_cowsay`, `pyvenv.cfg`-Regex) | Stabilisierter Abschluss von `RUN-2a` | `Abgeschlossen` | `360bd49b` |
| [`RUN-2c.md`](./RUN-2c.md) | Cluster D (Diagnostik-Härtung `tests/wheel/ollama_agents_installed.py`) + Cluster B Doku-Sync | Stabilisierter Abschluss von `RUN-2b` | `Abgeschlossen` | `05796940` |
| [`RUN-2z_CI_REENABLE.md`](./RUN-2z_CI_REENABLE.md) | Re-Enablement `windows-2022` in `.github/workflows/ci.yml` + finale CI-Matrix-Doku | Menschliches Review & `git push` von `RUN-2a..2c` | `Wartend (Klasse 2)` | — |

## 3. Gemeinsame Leitplanken
- **Klasse-2-Regel:** Wartende Folge-Runs (`RUN-2b.md`, `RUN-2c.md`, `RUN-2z_CI_REENABLE.md`, `SERIES_WINDOWS_UNFREEZE.md`) bleiben während der aktiven Zyklen unversioniert und werden **niemals** in den Commit eines vorherigen Zyklus aufgenommen (`git add <allowlist>` statt `git add -A`).
- **Triage:** Vor jedem Zyklus `git status --short` gemäß [3-Klassen-Modell](../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen.
- **Hard Out-of-Scope:** `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py` (`M12`), sowie `BUG-004` und `BUG-010` in `KNOWN_ISSUES.md` bleiben unangetastet.
