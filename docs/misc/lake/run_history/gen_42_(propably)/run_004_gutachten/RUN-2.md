# RUN-2: PEP-561-Marker `py.typed` & Consumer-Smoke-Check (`E3`, `M2`, `BUG-012`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-2` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-2.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-1` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:** Leere PEP-561-Markerdatei `../../../../../../src/qb_cubie/py.typed` anlegen und `"qb_cubie" = ["py.typed"]` in `pyproject.toml` ergänzen; `scripts/check_wheel.py` um einen externen Konsumenten-Smoke-Check im frischen Venv erweitern, der (a) Existenz von `qb_cubie/py.typed` im gebauten Wheel, (b) `mypy --config-file /dev/null -c "import qb_cubie"` (Exit `0`) und (c) öffentliche Basis-Exports verifiziert; deterministische Vertragstests in `tests/`; `KNOWN_ISSUES.md` / `SOLVED_ISSUES.md` in `LIVING_DOCS` synchronisieren.
- **Out-of-Scope:** Keine Auslagerung von `ollama_agents`/`cubie_benchmarks` (`RUN-3`), keine neuen Top-Level-Exports (`RUN-6`), keine Änderungen an Laufzeitlogik in `../../../../../../src/qb_cubie/core`.
- **Produktive Allowlist (`PHASE_GREEN`):** `../../../../../../src/qb_cubie/py.typed`, `pyproject.toml`, `scripts/check_wheel.py` (sowie ggf. `tests/wheel/smoke_installed.py` nur falls Teil des Wheel-Smoke-Harness — durch `HYPOTHESIS` zu klären; `tests/ = 0` für reguläre Test-Dateien in `PHASE_GREEN`).
- **API-/Stopp-Regel:** Keine ungeplanten öffentlichen API-Erweiterungen; bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Laut [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`M2`, `E3`, `H-D4`) und [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md) (`BUG-012`) scheitert Drittprojekt-`mypy` an `[import-untyped]`, weil `../../../../../../src/qb_cubie/py.typed` fehlt und `include-package-data = false` in `pyproject.toml` aktiv ist.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `build(...)`/`fix(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-2.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-2.md` und `RUN-2_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [pyproject.toml](../../../../../../pyproject.toml) — `package-data` & Packaging-Konfiguration
- [scripts/check_wheel.py](../../../../../../scripts/check_wheel.py) — Wheel-Build- & Venv-Smoke-Check
- [KNOWN_ISSUES.md](../../../../../../KNOWN_ISSUES.md) — Detail-Eintrag zu `BUG-012`

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [tests/wheel/smoke_installed.py](../../../../../../tests/wheel/smoke_installed.py) — bestehender installierter Smoke-Test
