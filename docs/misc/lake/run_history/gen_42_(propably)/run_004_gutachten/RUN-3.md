# RUN-3: Wheel-Entschlackung (`E4`, `M3`, `H-G1`) (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `run_004_gutachten/RUN-3` *(Ablage: `docs/misc/runs/run_004_gutachten/RUN-3.md`)*
- **Ausgangs-Commit (`HEAD`):** *Stabilisierter Abschluss von `RUN-2` (vor Start per `git log -n 1` prüfen)*
- **Herkunft:** Orchestrator (Gemini 4 Neon, High) gemäß [RUN-004.md](../RUN-004.md)

## 1. Ziel & Scope-Schranke
- **In-Scope:** `ollama_agents`, `cubie_benchmarks` (samt `data/**/*`) und den CLI-Einstiegspunkt `cubie-bench` aus dem Haupt-`../../../../../../pyproject.toml` in ein eigenes lokales Paket unter `experiments/` ausgliedern, sodass das Core-Wheel ausschließlich `qb_cubie` liefert; `scripts/check_wheel.py` um einen strikten `zipfile`-Wheel-Manifest-Check erweitern (Top-Level-Pakete `== {"qb_cubie"}`, kein `cubie-bench`-Einstiegspunkt im Core-Wheel); ggf. betroffene CI-/Workflow-Checks sowie `README.md` / Benchmark-Doku in `LIVING_DOCS` synchronisieren.
- **Out-of-Scope:** Keine fachliche Änderung oder Löschung der Benchmark-/Experimentier-Logik; keine Änderungen an `../../../../../../src/qb_cubie`; kein Eingriff in `Ruff` (`RUN-6`).
- **Produktive Allowlist (`PHASE_GREEN`):** `../../../../../../pyproject.toml`, `scripts/check_wheel.py`, `experiments/**` (neues lokales Paket-Setup / saubere Auslagerung), ggf. `.github/workflows/ci.yml` / `.github/workflows/release.yml` (falls Benchmark-Extras dort referenziert werden).
- **API-/Stopp-Regel:** `qb_cubie`-Core-API bleibt unverändert; geplante Packaging-Migration für `ollama_agents`/`cubie_benchmarks`/`cubie-bench` ist über `E4` explizit freigegeben. Bei Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- Laut [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`M3`, `E4`, `H-G1`) bündelt `../../../../../../pyproject.toml` bislang `ollama_agents`, `cubie_benchmarks` (samt `data/**/*`) und `cubie-bench` direkt ins PyPI-Haupt-Wheel entgegen der eigenen Abgrenzung in `README.md`. `RUN-2` hat `scripts/check_wheel.py` bereits um `py.typed` und Consumer-`mypy` gehärtet.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Lokale, schreibgrenzen-reine Commits pro Knoten (`test(...)`, `build(...)`/`refactor(...)`, `docs(...)`); kein `git push`.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für eindeutig markierte Standard-Empfehlungen in `HYPOTHESIS_RUN-3.md`.
- **Abschluss-Hygiene:** `HYPOTHESIS_RUN-3.md` und `RUN-3_SUMMARY.md` im `CUBIE_DOC_FRAME_2`-Standard ablegen und einzeln gegen `docframe check` & `docensurance check` verifizieren.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [pyproject.toml](../../../../../../pyproject.toml) — aktuelle Paketierung, `packages.find`, `package-data`, `[project.scripts]` & Extras
- [scripts/check_wheel.py](../../../../../../scripts/check_wheel.py) — Wheel-Check-Skript

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [DEV-GUIDE_Agent-Reports.md](../../../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Standard
- [README.md](../../../../../../README.md) — Abgrenzung Core vs. Benchmarks (für `LIVING_DOCS`)
- [.github/workflows/ci.yml](../../../../../../.github/workflows/ci.yml) — Prüfung auf Referenzen zu `benchmarks`/`cubie-bench`
