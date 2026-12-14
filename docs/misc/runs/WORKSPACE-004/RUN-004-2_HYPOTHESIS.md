# RUN-004-2: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`HYPOTHESIS`)

- **Knoten-Handbuch:** [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `RUN-004-2` *(Ablage: `docs/misc/runs/WORKSPACE-004/RUN-004-2_HYPOTHESIS.md`)*
- **Ausgangs-Commit (`HEAD`):** `9aa66ef9` *("docs: sync linter documentation for RUN-004-1")*
- **Ziel-Artefakt(e):** `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md` (`CUBIE_DOC_FRAME_2`)
- **Herkunft:** Orchestrator (`RUN-004.md`)

## 1. Ziel (Scope dieses Schritts)
1. Erstellung des falsifizierbaren Design- & Meta-QA-Berichts `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md` (`CUBIE_DOC_FRAME_2`) auf Basis von `ANALYSIS_2.md` für beide identifizierten Defekte:
   - Direkter CI-Auslöser in `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50` (`Path("sub/back.txt").symlink_to("../target.txt")` mit POSIX-`/` auf Windows NTFS → plattformnatives `Path("..") / "target.txt"`).
   - Latenter Produkt-Defekt in `src/qb_cubie/core/_ebt_evaluation.py:185-190` (`_follow_confined_link` strippt `\\?\` / `\\?\UNC\`-Präfixe von `readlink()` nicht, wodurch legitime absolute interne Symlinks auf Windows fälschlich an `is_relative_to(root)` scheitern).
2. Nachweis der 100%-Erhaltung aller Sicherheits-Invarianten (`M-H1`..`M-H5`), Entwurf deterministischer Linux-Vertragstests (`PHASE_RED`) und minimal-invasiver `src/`-Umsetzung (`PHASE_GREEN`, `Style-Guide.md` `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, `0` Inline-Suppressions) sowie Entscheidungsmatrix (`H1..Hn`) mit Standard-Empfehlungen.

## 2. Kontext-Delta
- `ANALYSIS_2.md` hat beide Seiten sauber getrennt (`[FAKT]`):
  - **Test-Fixture (`test_ebt_post_fs_confinement.py:50`):** `sub/back.txt` ist der auslösende `post_fs`-Schlüssel (`Path not found. Arena: False, Host: True` wegen literalem `/` im NTFS-Reparse-Point).
  - **Produkt-Code (`_ebt_evaluation.py:185-190`):** `_follow_confined_link` ruft `candidate.readlink()` ohne Bereinigung von Windows-Extended-Length-Präfixen (`\\?\` / `\\?\UNC\`) auf. Referenz-Pattern existiert bereits im Repo in `src/qb_cubie/core/arenas/_relocation.py:49-56` (`_readlink_target`).
  - **Out-of-Scope-Cross-Reference:** `src/qb_cubie/core/arenas/hydration.py:117` bleibt außerhalb des `RUN-004-2`-Scopes (kann ggf. als separater Befund/Hinweis dokumentiert werden).

## 3. Leitplanken & Freigabe (`Consent-by-Exception`)
- **Basis:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7` aus `RUN-004.md`)
- **Schreibgrenze:** Allowlist ausschließlich `docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md`; Denylist `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0`.
- **Berichts-Hygiene:** `CUBIE_DOC_FRAME_2`-Format gemäß `DEV-GUIDE_Agent-Reports.md`. Kein ASCII-`->` in gequoteten `qb:frame`-Attributen (`BUG-013`, stattdessen `→`). Abnahme-Gates auf `HYPOTHESIS_2.md`:
  - `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md` (2×, 2. Lauf `Updated 0 file(s)`)
  - `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md --format text`
  - `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md --format text`
- **Git-Disziplin:** Kein `git commit`, kein `git add`, kein `git push` (Klasse-2-Artefakt).

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md) — verbindlicher Knoten-Vertrag
- [ANALYSIS_2.md](./ANALYSIS_2.md) — verifizierte Bestandsaufnahme für `RUN-004-2`
- [DEV-GUIDE_Agent-Reports.md](../../../dev/DEV-GUIDE_Agent-Reports.md) — `CUBIE_DOC_FRAME_2`-Berichtsformat

### Nur bei Bedarf (`On-Demand`)
- [_ebt_evaluation.py](../../../../../src/qb_cubie/core/_ebt_evaluation.py) — punktuelle Verifikation von Zeilen/Limits
- [_relocation.py](../../../../../src/qb_cubie/core/arenas/_relocation.py) — bestehendes `_readlink_target`-Referenzmuster
- [Style-Guide.md](../../../dev/Style-Guide.md) — `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`
