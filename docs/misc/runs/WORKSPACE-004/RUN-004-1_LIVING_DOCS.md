# RUN-004-1: Doku-Abgleich für `MyPy` Cross-Drive-Fix (`LIVING_DOCS`)

- **Knoten-Handbuch:** [NODE_LIVING_DOCS.md](../../../tgd/NODE_LIVING_DOCS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-1` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-1_LIVING_DOCS.md`)*
- **Ausgangs-Commit (`HEAD`):** `cc288ccc` *("fix(mypy): set target working directory on cross-drive paths (RUN-004-1)")*
- **Ziel-Artefakt(e):** Produktive Dokumentation bei realem Code-Delta (`docs/core/GUIDE_Linter.md`, ggf. `KNOWN_ISSUES.md`)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Abgleich der produktiven Dokumentation gegen den realen Code-Stand von `src/qb_cubie/core/linters/mypy.py` (`Code as Source of Truth`, `PM4`) nach Abschluss von `RUN-004-1`: prüfen, ob `docs/core/GUIDE_Linter.md` (z. B. Cross-Drive-`cwd`-Verhalten & `extra_args`-Hinweis `H7`) oder `KNOWN_ISSUES.md` präzisiert werden müssen.
2. Hinweis zu `CI_PLATFORM_STATUS.md`: Die abschließende Aktualisierung des Windows-CI-Status in `CI_PLATFORM_STATUS.md` erfolgt erst nach `RUN-004-2` (wenn beide Windows-Regressionen lokal behoben sind), damit `CI_PLATFORM_STATUS.md` nicht zweimal unnötig umgeschrieben wird — es sei denn, ein sofortiger Zwischenhinweis ist aus Konsistenzgründen geboten (dabei gilt streng `E5`: Windows NIEMALS als bereits wieder CI-grün deklarieren!).
3. Vollständige Verifikation aller `LIVING_DOCS`-Gates (`docframe update` 2× idempotent, `docframe check`, `docensurance check`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`) unter strikter Schreibgrenze (`src/ = 0`, `tests/ = 0`) und ggf. 1 lokaler Commit (`docs: sync linter docs for RUN-004-1`).

## 2. Kontext-Delta
- `PHASE_GREEN` (`cc288ccc`) hat `src/qb_cubie/core/linters/mypy.py` aktualisiert:
  - Cross-Drive-only `cwd`-Wechsel (`_is_cross_drive`, `_resolve_subprocess_cwd`) für `Path`-Ziele auf fremdem Laufwerk (Dir → `target`, File/existierendes Parent → `target.parent`, non-existent/`str` → `None`).
  - Bei aktivem `cwd`-Wechsel: automatische Absolutierung von `config_file` (`os.path.abspath`) und Ergänzung von `--show-absolute-path` für `waivers.py`-Kompatibilität.
  - Same-Drive / POSIX / relative Pfade / `str`: unverändertes Verhalten (`cwd`-Kwarg weggelassen).
  - Keine Änderung an öffentlichen API-Signaturen und keine Geschwister-Linter-Lücke (`Ruff`/`Pylint`/`CstLinter`/`SourceLinter` laut `ANALYSIS_1.md` unbetroffen).
  - Rest-Vorbehalt (`H7`, `E5`): opake relative Pfade in `extra_args` werden bei Cross-Drive-Wechsel relativ zum Ziel-`cwd` interpretiert; finale native Verifikation auf `windows-2022` (inkl. Step `8` `slow`) steht erst nach Maintainer-Push aus.
- Beobachtender Doku-Check aus `PHASE_GREEN`: `tests/test_doc_frame.py` & `tests/test_doc_ensurance.py` bereits `2 passed` (`0` Diagnosen).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`)
- **Schreibgrenze:** Allowlist ausschließlich produktive Doku (`docs/**/*.md`, `README.md`, `KNOWN_ISSUES.md`, `CHANGELOG.md`, `CI_PLATFORM_STATUS.md`); Denylist ausnahmefrei `src/ = 0`, `tests/ = 0`.
- **Pflicht-Gates vor Commit:**
  1. Für jede geänderte Datei: `.venv/bin/python -m qb_cubie docframe update <pfad>` (2×, 2. Lauf `Updated 0 file(s)`), `docframe check <pfad> --format text`, `docensurance check <pfad> --format text`.
  2. Vollständige Doku-Gates: `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`.
  3. Schreibgrenze: `git status --short` (`src/ = 0`, `tests/ = 0`).
- **Git-Disziplin:** Falls produktive Doku geändert wurde, genau 1 lokaler Commit (`docs: sync linter documentation for RUN-004-1`) — ausschließlich die explizit geänderten Doku-Pfade stagen! **NIEMALS** `git add -A` oder `git add .`! Kein `git push`! Keine Dateien unter `docs/misc/runs/**` stagen!

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_LIVING_DOCS.md](../../../tgd/NODE_LIVING_DOCS.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md) — `LIVING_DOCS`-Gates & `PM4`
- [mypy.py](../../../../../src/qb_cubie/core/linters/mypy.py) — tatsächlicher Code-Stand (`Code as Source of Truth`)
- [GUIDE_Linter.md](../../../core/GUIDE_Linter.md) — Linter-Handbuch
- [KNOWN_ISSUES.md](../../../../../KNOWN_ISSUES.md) — bekannte Issues

### Nur bei Bedarf (`On-Demand`)
- [HYPOTHESIS_1.md](./HYPOTHESIS_1.md) — `H7`-Hinweis (nur als Kontext; `src/` ist Wahrheitsquelle!)
