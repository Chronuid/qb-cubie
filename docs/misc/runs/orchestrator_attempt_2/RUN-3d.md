# RUN-3d: Cluster 4 — `Wheel / windows-2022` `reason`-Diagnostik-Härtung (`ollama_agents_installed.py`)

- **Knoten-Kette:** `PHASE_RED` -> `PHASE_GREEN` (bzw. Test-Härtung & Unit-Test-Absicherung in `tests/`; `0` spekulative `experiments/`-Edits)
- **TGD-Übersicht:** [docs/tgd/README.md](../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `orchestrator_attempt_2/RUN-3d` *(Ablage: `docs/misc/runs/orchestrator_attempt_2/RUN-3d.md`)*
- **Ausgangs-Commit (`HEAD`):** Abschluss-Commit von `RUN-3c`
- **Herkunft:** `AGY Orchestrator (Gemini 4 Neon, Medium)`

## 1. Ziel & Scope-Schranke
- **In-Scope:** Härtung von `_assert_stage_completed()` in `tests/wheel/ollama_agents_installed.py`, sodass bei nicht-abgeschlossenen Runs (`status != 'completed'`) neben `error` auch `reason`, `process_reason`, fehlgeschlagene `phases`-Details sowie (falls vorhanden) ein begrenzter Auszug aus `episodes/*/transport/stderr.log` ausgegeben werden; plus deterministischer Linux-Unit-Test für diese Diagnostik-Extraktion.
- **Out-of-Scope:** **Ehrlichkeits-Schranke:** Keine spekulativen Änderungen an `experiments/ollama-agents/` oder `experiments/benchmarks/`, solange die Windows-Ursache lokal nicht belegbar ist. Keine Änderungen an `src/` oder `docs/`.
- **API-/Stopp-Regel:** Bei unerwarteten `experiments/`-Konflikten oder Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- `ANALYSIS_WINDOWS_COMPAT.md` (Entscheidung `E4`): `_failure(status, reason)` in `experiments/benchmarks/cubie_benchmarks/execution/_episode.py:105-108` speichert den Fehlergrund unter `"reason"`, während `_assert_stage_completed()` bisher nur `run.get("error")` las (`error=None`).

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** `PHASE_RED` (Unit-Test) und Diagnostik-Härtung laufen sauber im frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale Commits mit explizitem `git add <allowlist>` (`src/=0`, `docs/=0`, kein `git push`).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E4` Standard-Empfehlung).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Fixture-Hygiene (`F3`)
- [ANALYSIS_WINDOWS_COMPAT.md](./ANALYSIS_WINDOWS_COMPAT.md) — Abschnitt Cluster 4 & `E4`
- [ollama_agents_installed.py](../../../../tests/wheel/ollama_agents_installed.py) — `_assert_stage_completed()`
- [check_wheel.py](../../../../scripts/check_wheel.py) — Wheel-Test-Ausführung & Scope

### Nur bei Bedarf (`On-Demand`)
- [_episode.py](../../../../experiments/benchmarks/cubie_benchmarks/execution/_episode.py) — `_failure(status, reason)` (nur lesend)
