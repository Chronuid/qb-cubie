# WORKSPACE-004 Status-Log

- **Master:** `docs/misc/runs/RUN-004.md`
- **Ausgangs-`HEAD`:** `e9ffc25b`
- **End-`HEAD`:** `3aefe585` (6 lokale Commits, kein `git push`)
- **Freigabe:** `EMPFEHLUNGEN: ALLE` (`E1`–`E7`)
- **Leitplanken:** Strikte Sequenzialität (`RUN-004-1` → `RUN-004-2`) ✓, frischer Subagenten-Kontext pro Knoten ✓, `1 produktiver Knoten = 1 lokaler Commit` ✓, kein `git push` ✓, `docs/misc/runs/**` strikt unstaged (Klasse 1/2) ✓, `0` Inline-Suppressions ✓, ehrlicher Windows-CI-Vorbehalt (`E5`) ✓.

## Zyklus-Übersicht

| Zyklus | Fokus | Status | Commits | Kern-Ergebnis |
| :--- | :--- | :--- | :--- | :--- |
| `RUN-004-1` | Defekt A: `MyPy` Cross-Drive-Crash auf Windows | **Done** | `cd15e7a1`, `cc288ccc`, `9aa66ef9` | Cross-Drive-only `cwd`-Wechsel + `config_file`-Absolutierung + `--show-absolute-path` in `src/qb_cubie/core/linters/mypy.py`; 11 deterministische Vertragstests (`test_mypy_cross_drive.py`); `docs/core/GUIDE_Linter.md` synchronisiert (`2847 passed`, `lint+styleguide` `35 passed`, `doc` `2 passed`). `Pylint`/`Ruff` unbetroffen (`E3`). |
| `RUN-004-2` | Defekt B: `EBT` `post.fs`-Confinement (Windows-Symlink/Pfad) | **Done** | `4263dbd8`, `8cd1ba0c`, `3aefe585` | Plattformnativer Fixture-Fix (`Path("..") / "target.txt"`) + `abs_alias.txt` (`M-H5`) + 18 `PureWindowsPath`-Vertrags-/Negativtests (`test_ebt_post_fs_confinement_windows.py`); `is_absolute()`-geschütztes `_strip_extended_length_prefix` in `src/qb_cubie/core/_ebt_evaluation.py`; `CI_PLATFORM_STATUS.md` ehrlich aktualisiert (`E5`) + `[BUG-015]` (`hydration.py`) in `KNOWN_ISSUES.md` (`2865 passed`, `lint+styleguide` `35 passed`, `doc` `2 passed`). |

## Knoten-Log

| Zyklus | Knoten | Ticket / Artefakt | Status | Commit | Ergebnis |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `RUN-004-1` | `ANALYSIS` | `RUN-004-1_ANALYSIS.md` / `ANALYSIS_1.md` | **Done** | `—` | Root Cause in `mypy.py` (`cwd=None` + `--exclude` → `ntpath.relpath` Cross-Drive-Crash); `Pylint`/`Ruff` unbetroffen (`E3`); alle Doc-Gates grün. |
| `RUN-004-1` | `HYPOTHESIS` | `RUN-004-1_HYPOTHESIS.md` / `HYPOTHESIS_1.md` | **Done** | `—` | Modell B (`H1–H7`, `M1–M11`): Cross-Drive-only `cwd`, `config_file`-Absolutierung, `--show-absolute-path`, dedizierte Testdatei `test_mypy_cross_drive.py`; Doc-Gates grün. |
| `RUN-004-1` | `PHASE_RED` | `RUN-004-1_PHASE_RED.md` | **Done** | `cd15e7a1` | `test_mypy_cross_drive.py` (`+434` Z.): `5 failed` (`M1`,`M2`,`M7`,`M8`,`M10`), `6 passed` (Regressions-Guards); Bestand `67 passed`; `ruff`/`mypy`/`test_lint.py` (`22 passed`) grün; `src=0, docs=0`. |
| `RUN-004-1` | `PHASE_GREEN` | `RUN-004-1_PHASE_GREEN.md` | **Done** | `cc288ccc` | `mypy.py` (`+40/-11`): Modell B umgesetzt; `test_mypy*.py` `104 passed`; Gesamt-Suite `2847 passed`; `test_lint.py`+`test_styleguide.py` `35 passed`; beobachtend `doc_frame`+`doc_ensurance` `2 passed`; `tests=0, docs=0`. |
| `RUN-004-1` | `LIVING_DOCS` | `RUN-004-1_LIVING_DOCS.md` | **Done** | `9aa66ef9` | `docs/core/GUIDE_Linter.md` synchronisiert (`+3/-1`, `PM4`); `docframe`+`docensurance`+`pytest` (`2 passed`) grün; `src=0, tests=0`. |
| `RUN-004-2` | `ANALYSIS` | `RUN-004-2_ANALYSIS.md` / `ANALYSIS_2.md` | **Done** | `—` | Beide Ursachen belegt: (1) Fixture `sub/back.txt` POSIX-`/` auf NTFS (`test_ebt_post_fs_confinement.py:50`), (2) Produkt-Bug `_follow_confined_link` ohne `\\?\`/`\\?\UNC\`-Strip (`_ebt_evaluation.py:185-190`); Doc-Gates grün. |
| `RUN-004-2` | `HYPOTHESIS` | `RUN-004-2_HYPOTHESIS.md` / `HYPOTHESIS_2.md` | **Done** | `—` | Modell B (`H1–H7`): Fixture-Fix `Path("..") / "target.txt"`, `abs_alias.txt` (`M-H5`), `_strip_extended_length_prefix` (`is_absolute()`-geschützt) in `_follow_confined_link` & `_resolve_confined_junction`, `M-H4`-Negativkontrollen; Doc-Gates grün. |
| `RUN-004-2` | `PHASE_RED` | `RUN-004-2_PHASE_RED.md` | **Done** | `4263dbd8` | Fixture-Fix + `abs_alias.txt` in `test_ebt_post_fs_confinement.py` (453 Z.) + `test_ebt_post_fs_confinement_windows.py` (219 Z.): `9 failed` (RED), `42 passed` (33 Bestand + 9 `M-H4`-Negativkontrollen); `ruff`/`mypy`/`test_lint.py` (`22 passed`) grün; `src=0, docs=0`. |
| `RUN-004-2` | `PHASE_GREEN` | `RUN-004-2_PHASE_GREEN.md` | **Done** | `8cd1ba0c` | `_ebt_evaluation.py` (`+23/-8`): `_strip_extended_length_prefix` symmetrisch in `_follow_confined_link` & `_resolve_confined_junction`; `51 passed` Confinement; Gesamt-Suite `2865 passed`; `test_lint.py`+`test_styleguide.py` `35 passed`; beobachtend `doc_frame`+`doc_ensurance` `2 passed`; `tests=0, docs=0`. |
| `RUN-004-2` | `LIVING_DOCS` | `RUN-004-2_LIVING_DOCS.md` | **Done** | `3aefe585` | `CI_PLATFORM_STATUS.md` ehrlich aktualisiert (`E5`, kein vorzeitiges CI-Grün) + `[BUG-015]` (`hydration.py`) in `KNOWN_ISSUES.md`; `docframe`+`docensurance`+`pytest` (`2 passed`) grün; `src=0, tests=0`. |

## Offener Windows-CI-Vorbehalt (`E5`)
- Alle Verifikationen erfolgten lokal auf Linux (`ubuntu`, Python `3.13.12`). Es wurde **kein `git push`** ausgeführt.
- Die endgültige Bestätigung auf `windows-2022` (`Python 3.13` & `3.14` — **inkl. des zuvor in allen vier Läufen geskippten Step `8` `Run slow repository tests`**) erfolgt erst nach Maintainer-Push im GitHub-Actions-Lauf und Nachprüfung via `./scripts/inspect_ci.py`.
