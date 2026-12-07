<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-3 Summary: Wheel-Entschlackung (`E4`, `M3`, `H-G1`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~05:57 (CET)
- **Synthesebasis:** `RUN-3.md`, `HYPOTHESIS_RUN-3.md`, Commits `2cda0698` (`RED`), `b009acb5` (`GREEN`), `17159ca2` (`GREEN_AUDIT`), `a5d860dc` (`LIVING_DOCS`), `d32097c6` (`E5a`-Archivierung)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `d32097c6`)
- **Git-Log:** `d32097c6` ("chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)")

---

```text
Zyklus:        run_004_gutachten/RUN-3 (Schicht 1, P1 — E4 / M3 / H-G1)
Baseline/Ende: 3d8d842e -> d32097c6 (5 atomare Commits, 1 GREEN_AUDIT RESOLVED + E5a archiviert, kein git push)
Ergebnis:      Vollständig abgeschlossen (alle Gates + echte Offline-Core- & Experiments-Wheels grün)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-3` hat **`E4` (`M3` / `H-G1`)** vollständig umgesetzt: `ollama_agents`, `cubie_benchmarks` (inkl. `data/**/*`), `cubie-bench` sowie die Experiment-Extras (`benchmarks`, `swebench`) wurden aus Root-`../../../../../../pyproject.toml`, `MANIFEST.in` und `uv.lock` in das eigenständige lokale Paket `experiments/pyproject.toml` (`qb-cubie-experiments`) ausgelagert. `scripts/check_wheel.py` prüft nun per `verify_wheel_manifest` fail-fast, dass das Core-Wheel exakt `{"qb_cubie"}` und ausschließlich `qb-cubie` als CLI ausliefert. Ein echter Substring-Widerspruch in `M-W6` (`"benchmarks" in "cubie_benchmarks"`) wurde über `NODE_GREEN_AUDIT` im frischen Kontext (`Status: RESOLVED`, `0` Assertion-Edits) sauber behoben und gemäß `E5a` nach `docs/misc/lake/GREEN_AUDIT_RUN-004-RUN-3.md` archiviert.

## Decision Record (`E10`)

1. **Ein lokales Paket `../../../../../../experiments/pyproject.toml` ohne `git mv` (`E1`):** Da `../../../../../../experiments/benchmarks` und `experiments/ollama-agents` bereits unter `experiments/` lagen, löst ein gemeinsames Paket deren wechselseitige Kopplung zyklenfrei ohne Pfadbrüche.
2. **Vollständige Core-Bereinigung (`E2`):** `benchmarks`- und `swebench`-Extras, `cubie-bench` sowie `ollama_agents`/`cubie_benchmarks` aus Root-`../../../../../../pyproject.toml` und `MANIFEST.in` entfernt; `uv.lock` per `uv lock --offline` synchronisiert (`pyarrow` entfernt).
3. **Fail-Fast-Manifest-Gate (`E3`):** `verify_wheel_manifest(wheel_path)` in `../../../../../../scripts/check_wheel.py` prüft `top_level == {"qb_cubie"}`, `console_scripts == {"qb-cubie"}`, `Provides-Extra` und Core-Venv-Isolation (`("core", "linters")`).
4. **Geplante Schicht-Übergangs-Entkopplung in `PHASE_RED` (`E4`):** Übergangs-Key aus `RUN-2` entfernt und zwei Meta-Tests auf `../../../../../../experiments`-Bootstrap umgestellt.
5. **Sauberer `GREEN_AUDIT` + `E5a`-Hygiene:** Unauflösbare Substring-Kollision in `M-W6` (`"benchmarks" in "cubie_benchmarks"`) ohne Test-Hacking in `PHASE_GREEN` eskaliert, im frischen Audit-Kontext per Identifier-Grenzen-Regex (`0` Assertion-Edits) gelöst und nach grünem `LIVING_DOCS` archiviert.

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `2cda0698` | `test(packaging): add core wheel slimming contract tests and decouple experiment test imports` | `5` Testdateien unter `../../../../../../tests/tests_meta` & `tests/wheel/` |
| `PHASE_GREEN` | `b009acb5` | `build(packaging): extract ollama_agents and cubie_benchmarks into experiments package (E4)` | `../../../../../../pyproject.toml`, `MANIFEST.in`, `uv.lock`, `experiments/pyproject.toml`, `scripts/check_wheel.py`, `.github/workflows/benchmarks.yml`, `tests/GREEN_AUDIT.md` |
| `GREEN_AUDIT` | `17159ca2` | `test(audit): resolve M-W6 substring contradiction in wheel slimming contract` | `../../../../../../tests/tests_meta/test_wheel_slimming_contract.py`, `tests/GREEN_AUDIT.md` |
| `LIVING_DOCS` | `a5d860dc` | `docs(packaging): document core-only wheel and local experiments package (E4)` | `../../../../../../README.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md`, `docs/feature-drafts/GUIDE_Benchmarks.md`, `CHANGELOG.md` |
| `E5a`-Hygiene | `d32097c6` | `chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)` | `tests/GREEN_AUDIT.md` → `../../../GREEN_AUDIT_RUN-004-RUN-3.md` |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-3.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue Verträge | `.venv/bin/python -m pytest -q tests/tests_meta/test_wheel_slimming_contract.py` | `7 failed, 1 passed in 0.97s` |
| `PHASE_GREEN` Offline-Wheels | `uv build --wheel --offline` (Root & `./experiments`) + `verify_wheel_manifest` | Core: `['qb_cubie', dist-info]`, Experiments: `['cubie_benchmarks', 'ollama_agents', dist-info]` |
| `PHASE_GREEN` Voll-Suite | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2658 passed, 1 failed (M-W6 -> GREEN_AUDIT)` |
| `GREEN_AUDIT` Meta- & Packaging-Gates | `pytest -q tests/tests_meta/test_wheel_slimming_contract.py ... test_gate_3.py` + `ruff`/`mypy` | `100 passed in 36.65s`, `0` Lint-/Typfehler, `11` Fault-Mutanten abgelehnt |
| `LIVING_DOCS` Doku-Gates | `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | `2 passed in 24.07s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-3.md](RUN-3.md) • [HYPOTHESIS_RUN-3.md](HYPOTHESIS_RUN-3.md) • [GREEN_AUDIT_RUN-004-RUN-3.md](../../../GREEN_AUDIT_RUN-004-RUN-3.md) • [README.md](../../../../../../README.md)
<!-- /qb:frame -->
