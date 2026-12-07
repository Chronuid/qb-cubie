# SERIES: Gutachten-Konsolidierung `E1`–`E10` (`RUN-1` .. `RUN-8`)

- **Ablage:** ``
- **Ursprungsauftrag:** [RUN-004.md](../RUN-004.md) *(Option B — Ausgewogene Produkt-, Kern- & Drittprojekt-Konsolidierung, `EMPFEHLUNGEN: ALLE`)*
- **Wiederaufnahme-Auftrag (nach geplanter Quota-Pause):** [RUN-005.md](../RUN-005.md) *(setzt ab `RUN-6` auf `HEAD d2449dd3` fort)*
- **Gutachten-Basis:** [GUTACHTEN.md](../../../../../../GUTACHTEN.md) (`E1`–`E10`, `M1`–`M10`, `H-D1`–`H-G3`)
- **Ausgangs-Commit (`HEAD`):** `449558f4` *("Tried to get a new AGY-'GUTACHTEN.md' | ᕕ (ᐛ) ᕗ |")* → **Pausen-Stand:** `d2449dd3` / `4b10222d` → **Abschluss-`HEAD`:** `0e0e6bc2` *(26 produktive atomare lokale Commits + 1 User-LUNCH-BREAK-Checkpoint `4b10222d`, kein `git push`; [SERIES_SUMMARY.md](SERIES_SUMMARY.md))*
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-k` wird vor Start von `RUN-(k+1)` bis `LIVING_DOCS` inkl. `RUN-k_SUMMARY.md` abgeschlossen; geplante Run-Interrupt-Prevention-Pause nach `RUN-5`)*

## 1. Schnitt-Begründung (SRP / Schichten)
- [RUN-004.md](../RUN-004.md) übersetzt alle zehn Empfehlungen `E1`–`E10` und die Fehler-Überlebens-Matrix `M1`–`M10` aus [GUTACHTEN.md](../../../../../../GUTACHTEN.md) entlang **Option B** in acht kohärente, geschichtete TGD-Zyklen:
  1. **Schicht 1 — Release-, Packaging- & Wheel-Reife (`RUN-1`–`RUN-3`):** Zuerst die P0-Release-Absicherung (`BUG-011`) und der risikofreie PEP-561-Marker (`BUG-012`) samt Consumer-Smoke-Check; danach baut die Wheel-Entschlackung (`ollama_agents`/`cubie_benchmarks` nach `../../../../../../experiments`) auf dem geschärften `scripts/check_wheel.py` auf.
  2. **Schicht 2 — Struktur-Fundament, Isolations-Hygiene & API-Symmetrie (`RUN-4`–`RUN-6`):** Die verhaltensneutrale Modularisierung von `ebt.py` (`769/777` LOC) plus Styleguide-Kalibrierung (`RUN-4`) erfolgt bewusst *vor* `RUN-5` (`post.fs`-Confinement) und `RUN-6` (`EBT.run() -> RunTrace`), um den 8-Zeilen-Stau an `MODULE_LIMIT` vorab zu beseitigen.
  3. **Schicht 3 — Eigen-Dogfooding, Fokus-Schutz & Einsteiger-Doku (`RUN-7`–`RUN-8`):** `RUN-7` stellt `../../../../../../tests/test_lint.py` nach allen Code-/Codec-Fixes auf `AstLinter` + `--warn-unused-ignores` um; `RUN-8` schließt die Serie als reiner `NODE_LIVING_DOCS`-Zyklus für 5-Minuten-Einstieg, `PHASE_RED`/`TempFS`-Muster, `M10`-Leitplanke, `DocFrame`-Freeze (`E9`) und Bug-/Changelog-Hygiene ab.

## 2. Zyklus-Fahrplan
| Run | Schicht & Mapping | Scope | Abhängigkeit | Status |
| :--- | :--- | :--- | :--- | :--- |
| [`RUN-1.md`](RUN-1.md) | **Schicht 1 (P0):** `E2`, `M1` (`BUG-011`) | Release-CI-Gating (`release.yml` $\leftrightarrow$ `ci.yml`) | Ausgangs-`HEAD` (`449558f4`) | `Abgeschlossen` (`b8080a83`, [Summary](RUN-1_SUMMARY.md)) |
| [`RUN-2.md`](RUN-2.md) | **Schicht 1 (P0):** `E3`, `M2`, `H-D4` (`BUG-012`) | PEP-561 `py.typed` & Consumer-Smoke-Check in `check_wheel.py` | Stabilisierter Abschluss von `RUN-1` (`b8080a83`) | `Abgeschlossen` (`3d8d842e`, [Summary](RUN-2_SUMMARY.md)) |
| [`RUN-3.md`](RUN-3.md) | **Schicht 1 (P1):** `E4`, `M3`, `H-G1` | Wheel-Entschlackung (`ollama_agents`/`cubie_benchmarks` $\to$ `../../../../../../experiments`) | Stabilisierter Abschluss von `RUN-2` (`3d8d842e`) | `Abgeschlossen` (`d32097c6`, [Summary](RUN-3_SUMMARY.md)) |
| [`RUN-4.md`](RUN-4.md) | **Schicht 2 (P1/P2):** `E7`, `M7`, `H-G2` | `ebt.py`-Modularisierung (<450 LOC) & Styleguide-Pragmatismus | Stabilisierter Abschluss von `RUN-3` (`d32097c6`) | `Abgeschlossen` (`dfb524c2`, [Summary](RUN-4_SUMMARY.md)) |
| [`RUN-5.md`](RUN-5.md) | **Schicht 2 (P1):** `E6`, `M5`, `M6`, `M9` (`BUG-010`) | Isolations-Hygiene (`post.fs`-Confinement, `_remove_readonly`) & `BUG-010` | Stabilisierter Abschluss von `RUN-4` (`dfb524c2`) | `Abgeschlossen` (`d2449dd3`, [Summary](RUN-5_SUMMARY.md)) |
| [`RUN-6.md`](RUN-6.md) | **Schicht 2 (P1):** `E5`, `M8`, `H-G2` | API-Symmetrie (`EBT.run()`), Top-Level-Exports, Codecs & `Pylint`-Adapter | Stabilisierter Abschluss von `RUN-5` (`d2449dd3` / `4b10222d`) | `Abgeschlossen` (`f7441c2a`, [Summary](RUN-6_SUMMARY.md)) |
| [`RUN-7.md`](RUN-7.md) | **Schicht 3 (P2):** `E8`, `M4`, `H-G2` | Eigen-Dogfooding (`../../../../../../tests/test_lint.py` auf `AstLinter` + `--warn-unused-ignores`) | Stabilisierter Abschluss von `RUN-6` (`f7441c2a`) | `Abgeschlossen` (`62a961ee`, [Summary](RUN-7_SUMMARY.md)) |
| [`RUN-8.md`](RUN-8.md) | **Schicht 3 (P2):** `E9`, `E10`, `M10`, `H-D1`, `H-D3`, `H-G3` | Einsteiger-Doku, Fokus-Schutz & Verifiability-Hygiene (`NODE_LIVING_DOCS`) | Stabilisierter Abschluss von `RUN-7` (`62a961ee`) | `Abgeschlossen` (`0e0e6bc2`, [Summary](RUN-8_SUMMARY.md)) |

## 3. Gemeinsame Leitplanken
- **Klasse-1-/Klasse-2-Regel:** `../RUN-004.md` und der gesamte Ordner `docs/misc/runs/run_004_gutachten/` bleiben unversioniert und werden niemals in produktive Knoten-Commits aufgenommen.
- **Triage (`PM5`):** Vor jedem Zyklus und jedem Knoten `git status --short && git log -n 1 --oneline` gemäß [3-Klassen-Modell](../../../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen.
- **Atomare Knoten-Commits (`E10` / `H-D1`):** Jeder schreibende Knoten endet mit genau einem lokalen, schreibgrenzen-reinen Commit (strikte Pfadauswahl via `git add <exakte_pfade>` + `git diff --cached --name-only`); **kein `git push`**, **kein Tagging**, **kein Squash über Phasengrenzen**.
- **Out-of-Scope (`E9`):** Kein `DocSync`-/`BUG-004`-Umbau im Core, kein `qb-cubie ask`, keine Änderungen in `../ask-the-docs`.
- **Berichts-Standard:** Alle `HYPOTHESIS_RUN-<k>.md`, `RUN-<k>_SUMMARY.md` und `SERIES_SUMMARY.md` folgen [`DEV-GUIDE_Agent-Reports.md`](../../../dev/DEV-GUIDE_Agent-Reports.md) (`CUBIE_DOC_FRAME_2`, Verifikationstabelle, 5–10-Zeilen-Decision-Record, Einzel-Checks via `qb-cubie docframe check` & `qb-cubie docensurance check`).
