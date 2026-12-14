# RUN-004-2: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`ANALYSIS`)

- **Knoten-Handbuch:** [NODE_ANALYSIS.md](../../../tgd/NODE_ANALYSIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-2` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-2_ANALYSIS.md`)*
- **Ausgangs-Commit (`HEAD`):** `9aa66ef9` *("docs: sync linter documentation for RUN-004-1")*
- **Ziel-Artefakt(e):** `docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md` (`CUBIE_DOC_FRAME_2`)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Evidenzbasierte Tiefenanalyse von Defekt B (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py::test_post_fs_allows_confined_paths_and_internal_symlinks` scheitert auf `windows-2022` Python `3.13`/`3.14` an Zeile `434` mit `assert ok_result.evaluation is True` → `False` und `RunTrace`-Auszug `...rena: False, Host: True'}}}`) und Erstellung des `CUBIE_DOC_FRAME_2`-Analyseberichts `docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md`.
2. Vollständige, evidenzbasierte Beantwortung der drei Leitfragen aus `RUN-004.md` §2.3 für `RUN-004-2` (`E4`) ohne Vorfestlegung zwischen `src/`-Bug und Test-Fixture-Bug und ohne jede Abschwächung von `M-H1`..`M-H5`.

## 2. Kontext-Delta
- In CI Run `48002644099` (Jobs `147261313671`, `147261313704`, `windows-2022` Python `3.13`/`3.14`) schlägt `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py::test_post_fs_allows_confined_paths_and_internal_symlinks` (`:434`) fehl:
  - `AssertionError: assert False is True` auf `ok_result.evaluation`.
  - Gekürzter `RunTrace`-Ausschnitt im Log: `...rena: False, Host: True'}}}` (entspricht `src/qb_cubie/core/_ebt_evaluation.py:237`: `Path not found. Arena: False, Host: True`).
  - Bei Bedarf darf lesend `./scripts/inspect_ci.py log --run 48002644099 --job 147261313671 --step 7 --grep "test_post_fs_allows_confined_paths_and_internal_symlinks" --context 25` genutzt werden, um den vollen Fehlerkontext einzusehen.
- Drei verpflichtende Leitfragen (`E4`):
  1. Welcher konkrete Schlüssel in `post_fs` (`"."`, `"nested/out.txt"`, `"a/b/../c.txt"`, `"alias.txt"`, `"sub/back.txt"`) löst `Path not found. Arena: False, Host: True` auf Windows aus?
  2. Ist der Auslöser (a) die Windows-NTFS-Symlink-Semantik bei `Path("sub/back.txt").symlink_to("../target.txt")` (POSIX-`/` statt `os.sep` in NTFS-Reparse-Point-Zielen), (b) `_confine_fs_path` / `_follow_confined_link` / `outcome_root / raw` (`a/b/../c.txt` oder `\\?\`-Präfix bei `readlink()`/`resolve()` auf Windows), oder (c) das Zusammenspiel aus beidem?
  3. Klare Trennung zwischen Produkt-Fix (`src/qb_cubie/core/_ebt_evaluation.py`) und ggf. plattformkorrekter Test-Fixture (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`) — und wie lassen sich der/die Defekt(e) lokal unter Linux deterministisch falsifizieren, ohne `M-H1`..`M-H5` abzuschwächen?

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7` aus `RUN-004.md`)
- **Schreibgrenze:** Allowlist ausschließlich `docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md`; Denylist `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0`.
- **Berichts-Hygiene:** `CUBIE_DOC_FRAME_2`-Format gemäß `DEV-GUIDE_Agent-Reports.md`. Kein ASCII-`->` in gequoteten `qb:frame`-Attributen (`BUG-013`, stattdessen `→`). Abnahme-Gates auf `ANALYSIS_2.md`:
  - `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md` (2×, 2. Lauf `Updated 0 file(s)`)
  - `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md --format text`
  - `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md --format text`
- **Git-Disziplin:** Kein `git commit`, kein `git add`, kein `git push` (Klasse-2-Artefakt).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_ANALYSIS.md](../../../tgd/NODE_ANALYSIS.md) — verbindlicher Knoten-Vertrag
- [DEV-GUIDE_Agent-Reports.md](../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Berichtsformat
- [_ebt_evaluation.py](../../../../../src/qb_cubie/core/_ebt_evaluation.py) — Produkt-Implementierung der `post.fs`-Confinement-Evaluation
- [test_ebt_post_fs_confinement.py](../../../../../tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py) — betroffene Test-Suite (`M-H1`..`M-H5`)

### Nur bei Bedarf (`On-Demand`)
- [scripts/inspect_ci.py](../../../../../scripts/inspect_ci.py) — read-only CI-Log-Drill-Down für Run `48002644099`
- [RUN-004.md](../RUN-004.md) — Master-Kontext
