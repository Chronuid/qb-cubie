<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-5 Summary: Isolations-Hygiene-Kanten & `BUG-010` (`E6`, `M5`, `M6`, `M9`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~06:57 (CET)
- **Synthesebasis:** `RUN-5.md`, `HYPOTHESIS_RUN-5.md`, Commits `c1ee309b` (`RED`), `40fe1724` (`GREEN`), `d2449dd3` (`LIVING_DOCS`)
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `d2449dd3`)
- **Git-Log:** `d2449dd3` ("docs(hygiene): close BUG-010 and document post.fs confinement and symlink cleanup (E6)")

---

```text
Zyklus:        run_004_gutachten/RUN-5 (Schicht 2, P1 — E6 / M5 / M6 / M9 / BUG-010)
Baseline/Ende: dfb524c2 -> d2449dd3 (3 atomare Commits, 0 GREEN_AUDIT, kein git push)
Ergebnis:      Vollständig abgeschlossen (73/73 neue Tests, 2740 passed in Gesamtsuite)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

`RUN-5` hat **`E6` (`M5`, `M6`, `M9` / `BUG-010`)** vollständig und ohne `GREEN_AUDIT` abgeschlossen:
1. **`M5` (`post.fs`-Confinement):** Zweistufiger `STATE-GUARD` (`ValueError`) in `EBT._arrange()`/`_normalized_states()` (lexikalischer Fail-Fast vor `arena.setup()`) und `_ebt_evaluation.evaluate_fs()` (lexikalisch + Laufzeit-Symlink-/Junction-Walk inkl. Loop-Limit `> 40`), bei vollem Erhalt erlaubter relativer Pfade und interner Symlinks.
2. **`M6` (Symlink-sicheres `_remove_readonly`):** Gemeinsamer SSOT-Helper `src/qb_cubie/core/arenas/_cleanup.py::remove_readonly` (re-exportiert als `_remove_readonly` in `tempfs.py` und `pyvenv.py`), der `os.chmod` auf Symlinks/Junctions (Eintrag & Parent) verhindert und Python-3.13-`0o000`-Ordner (`os.open`/`scandir`/`listdir`) fehlerfrei aufräumt.
3. **`M9` (`BUG-010`):** Neues Pure-Domain-Modul `../../../../../../src/qb_cubie/core/services/doc_frame/_markdown_links.py` mit balanciertem CommonMark-nahem Inline-Link-Scanner (Code-Fences, Inline-Code-Spans, verschachtelte/escapte Klammern, Winkelklammern, Titel, `#anchor`/`?query`, verschachtelte Bild-Labels und Erkennung unbalancierter Links) in `doc_frame_rules.py`; `[BUG-010]` nach `docs/misc/lake/SOLVED_ISSUES.md` archiviert.

## Decision Record (`E10`)

1. **Ein kohärenter Zyklus mit 3 orthogonalen Testsuiten (`E1`/`E7`):** Drei neue F3-saubere Testdateien ohne Kollision mit vorbestehenden Altlasten in älteren Testmodulen; `0` überlappende Produktionsmodule.
2. **Zweistufiges `post.fs`-Confinement (`E2`/`E3`):** Lexikalischer Fail-Fast vor Arena-Setup schützt Host-Dateien frühzeitig; Defense-in-Depth in `evaluate_fs` fängt zusätzlich Laufzeit-Symlink-/Junction-Ausbrüche ab, ohne interne Symlinks für Callables vorab zu dereferenzieren.
3. **Gemeinsamer `_cleanup.py`-SSOT (`E4`):** Beseitigt Code-Duplikation zwischen `tempfs.py` und `pyvenv.py`, verhindert POSIX-`0o777`-Rechteeskalation hinter Symlinks und behebt Python-3.13-`0o000`-Teardown-Crashes (`scripts/provision_test_arenas.py:35` blieb gemäß Allowlist unberührt — als Follow-up vermerkt).
4. **Pure-Domain-Scanner `_markdown_links.py` (`E6`):** Hält `doc_frame_rules.py` unter `SERVICE_MODULE_LINE_LIMIT = 500` (`405` LOC) mit `0` I/O und `0` neuen öffentlichen API-Symbolen.
5. **Sauberer Pausen-Anker vor `RUN-6`:** `RUN-5` schließt als kompletter, durchgetesteter TGD-Zyklus (`d2449dd3`) ab und bildet den deterministischen Wiederaufnahmepunkt für [`RUN-005.md`](../RUN-005.md) (Run-Interrupt-Prevention vor der 5h-Quota-Grenze).

## Atomare Commit-Chronologie

| Knoten | Commit | Message | Betroffene Dateien |
| :--- | :--- | :--- | :--- |
| `PHASE_RED` | `c1ee309b` | `test(hygiene): add post.fs confinement, symlink cleanup and BUG-010 link parser contract tests` | `3` neue Testdateien unter `tests/tests_core/{tests_ebt,tests_arenas,tests_services/tests_doc_frame}/` |
| `PHASE_GREEN` | `40fe1724` | `fix(hygiene): confine post.fs keys, avoid symlink chmod and fix BUG-010 link parsing (E6)` | `7` Dateien unter `../../../../../../src/qb_cubie` (inkl. `_cleanup.py` & `_markdown_links.py`, `+366/-37`) |
| `LIVING_DOCS` | `d2449dd3` | `docs(hygiene): close BUG-010 and document post.fs confinement and symlink cleanup (E6)` | `../../../../../../KNOWN_ISSUES.md`, `docs/misc/lake/SOLVED_ISSUES.md`, `docs/core/GUIDE_Contract-Semantics.md`, `CHANGELOG.md` |

## Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| `HYPOTHESIS_RUN-5.md` CLI-Checks | `docframe update` (2×), `docframe check`, `docensurance check` | Idempotent (`Updated 0 file(s)`), `OK`, `OK` |
| `PHASE_RED` neue Verträge | `pytest -q` auf die 3 neuen Suiten | `64 failed, 9 passed` (alle Defekt-Verträge rot, Kalibrierung grün) |
| `PHASE_GREEN` neue Verträge | `pytest -q` auf die 3 neuen Suiten | `73 passed` (`0 failed`) |
| `PHASE_GREEN` Meta-, Service- & Stil-Gates | `pytest -q test_ebt_modularization_contract.py test_service_architecture_gate.py test_styleguide.py` | `97 passed` (`ebt.py = 408 < 450`, alle `<= 500`) |
| `PHASE_GREEN` MyPy & Lint | `mypy --warn-unreachable --check-untyped-defs src/qb_cubie` & `pytest -m "" tests/test_lint.py` | `68 source files, 0 issues`, `9 passed` |
| `PHASE_GREEN` Voll-Suite | `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py` | `2740 passed, 12 skipped, 102 deselected` |
| `LIVING_DOCS` Doku-Gates | `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` | `2 passed in 23.32s` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Dokumente:**  
[SERIES.md](SERIES.md) • [RUN-5.md](RUN-5.md) • [HYPOTHESIS_RUN-5.md](HYPOTHESIS_RUN-5.md) • [Wiederaufnahme (`RUN-005.md`)](../RUN-005.md) • [SOLVED_ISSUES.md](../../../SOLVED_ISSUES.md)
<!-- /qb:frame -->
