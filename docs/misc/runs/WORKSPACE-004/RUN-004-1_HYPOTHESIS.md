# RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`HYPOTHESIS`)

- **Knoten-Handbuch:** [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-1` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-1_HYPOTHESIS.md`)*
- **Ausgangs-Commit (`HEAD`):** `e9ffc25b` *("Tried to create an inspect-ci script...")*
- **Ziel-Artefakt(e):** `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md` (`CUBIE_DOC_FRAME_2`)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Erstellung des falsifizierbaren Design- & Meta-QA-Berichts `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md` (`CUBIE_DOC_FRAME_2`) auf Basis von `ANALYSIS_1.md` für den Windows-Cross-Drive-Crash in `src/qb_cubie/core/linters/mypy.py`.
2. Vergleich konkurrierender Lösungsmodelle (insb. Cross-Drive-only `cwd`-Switch vs. Always-`cwd`, Umgang mit relativem `config_file`, `LinterDiagnostic.file_path` / `waivers.py`-Kompatibilität sowie deterministische Linux-Vertragstests), Erstellung einer Mutanten-/Kantenfall-Matrix sowie einer eindeutigen Entscheidungsmatrix mit Standard-Empfehlungen (`Consent-by-Exception`).

## 2. Kontext-Delta
- `ANALYSIS_1.md` hat bestätigt (`[FAKT]`):
  - Die Ursache ist strikt auf `MyPy` (`src/qb_cubie/core/linters/mypy.py`) isoliert; `Pylint`, `Ruff`, `CstLinter` und `SourceLinter` sind nicht betroffen (`E3` geklärt, keine Scope-Ausweitung nötig).
  - Ein pauschales Setzen von `cwd` auf jedem Plattform-/Same-Drive-Aufruf hätte 5 nachgewiesene Seiteneffekte (relatives `--config-file`, relative Pfade in `extra_args`, `pyproject.toml`-Auto-Discovery, relative `LinterDiagnostic.file_path` vs. `waivers.py`, bestehende `subprocess.run`-Mocks ohne `cwd`-Kwarg).
  - Ein gezielter Cross-Drive-`cwd`-Wechsel (`splitdrive`-Vergleich case-insensitive) vermeidet alle Same-Drive-/POSIX-Seiteneffekte; offen zu entscheiden ist insb. das genaue Design von (a) Cross-Drive-Erkennung & Ziel-`cwd`-Auflösung (Dir/File/Non-existent/`str`), (b) Absolutierung von relativem `config_file` bei aktivem `cwd`-Wechsel, (c) Bewahrung korrekter `LinterDiagnostic.file_path`-Auflösung bei Cross-Drive (`--show-absolute-path` vs. Pfadauflösung gegen `cwd` im Parser) und (d) Einhaltung von `Style-Guide.md` (`FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, `0` Inline-Suppressions) ohne öffentliche API-Änderung.

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7` aus `RUN-004.md`)
- **Schreibgrenze:** Allowlist ausschließlich `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md`; Denylist `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0`.
- **Berichts-Hygiene:** `CUBIE_DOC_FRAME_2`-Format gemäß `DEV-GUIDE_Agent-Reports.md`. Kein ASCII-`->` in gequoteten `qb:frame`-Attributen (`BUG-013`, stattdessen `→`). Abnahme-Gates auf `HYPOTHESIS_1.md`:
  - `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md` (2×, 2. Lauf `Updated 0 file(s)`)
  - `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md --format text`
  - `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_1.md --format text`
- **Git-Disziplin:** Kein `git commit`, kein `git add`, kein `git push` (Klasse-2-Artefakt).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md) — verbindlicher Knoten-Vertrag
- [ANALYSIS_1.md](./ANALYSIS_1.md) — verifizierte Bestandsaufnahme für `RUN-004-1`
- [DEV-GUIDE_Agent-Reports.md](../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Berichtsformat

### Nur bei Bedarf (`On-Demand` — nicht pauschal voll einlesen)
- [mypy.py](../../../../../src/qb_cubie/core/linters/mypy.py) — punktuelle Verifikation von Zeilen/Signaturen
- [Style-Guide.md](../../../dev/Style-Guide.md) — `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`
