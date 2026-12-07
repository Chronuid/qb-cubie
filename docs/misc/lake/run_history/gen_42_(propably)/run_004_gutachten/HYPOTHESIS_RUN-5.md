<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese & Entwurf: `RUN-5` — Isolations-Hygiene-Kanten & `BUG-010` (`E6`, `M5`, `M6`, `M9`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~06:30 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/misc/runs/RUN-004.md`, `docs/misc/runs/run_004_gutachten/RUN-5.md`, `GUTACHTEN.md`, `KNOWN_ISSUES.md`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/core/_ebt_evaluation.py`, `src/qb_cubie/core/_ebt_validation.py`, `src/qb_cubie/core/multiprocessors.py`, `src/qb_cubie/core/arenas/hydration.py`, `src/qb_cubie/core/arenas/tempfs.py`, `src/qb_cubie/core/arenas/pyvenv.py`, `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py`, `src/qb_cubie/core/service_core/markdown.py`, `scripts/provision_test_arenas.py`, `tests/test_styleguide.py`, `tests/tests_meta/test_ebt_modularization_contract.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `tests/tests_core/tests_arenas/{test_ebt_hydration_boundaries,test_ci_platform_stage1,test_pyvenv_workspace_isolation}.py`, `tests/tests_core/tests_ebt/{test_ebt_fs,test_ebt_fs_collisions,test_ebt_state_validation}.py`, `tests/tests_core/tests_service_core/test_rules_and_docframe.py`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `dfb524c2`)
- **Git-Log:** `dfb524c2` ("docs(styleguide): resolve 500-vs-777 contradiction and document ebt submodules (E7)")

---

```text
Knoten:   NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Run:      run_004_gutachten/RUN-5 (E6, M5, M6, M9 / BUG-010: Isolations-Hygiene-Kanten & Klammer-Parsing)
Scope:    Ausschließlich docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-5.md (0 Diff in src/, tests/, produktive docs/, Root-*.md).
HEAD:     dfb524c2ce6a24cc14f88719cad4361df02e77b9 ("docs(styleguide): resolve 500-vs-777 contradiction and document ebt submodules (E7)")
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`M5` (`post.fs`-Confinement — zweistufige Härtung ohne Bestandsregression, `[FAKT]`):** In `src/qb_cubie/core/_ebt_evaluation.py:125–136` verknüpft `evaluate_fs()` ungeschützt `actual = Path(outcome_fs) / relative`. Eine Vollinventur aller `fs={...}`-Deklarationen in `../../../../../../tests` bestätigt: Bestehende Tests nutzen ausschließlich valide relative Schlüssel (inkl. `"."` für den Vollvergleich), niemals `""`, `..`-Ausbrüche oder absolute Pfade. Die empfohlene Härtung kombiniert **lexikalischen Fail-Fast** in `EBT._arrange()` (`_normalized_states()`, bricht vor `arena.setup()` und Target-Ausführung ab, bewahrt `state.fs` unverändert) mit **Defense-in-Depth + Symlink-/Junction-Confinement** in `_ebt_evaluation.evaluate_fs()` (prüft lexikalisch noch *vor* `if not outcome_fs:` und verfolgt Symlinks/Junctions schrittweise ohne den an Callables übergebenen `actual`-Pfad aufzulösen). `EBT` fängt `ValueError` aus `_evaluate_step` in keinem Pfad ab (`_process_single_task` räumt die Arena auf und wirft erneut; `MultiprocessManager` transportiert `ValueError` unverändert; `expect=False` invertiert Konfigurationsfehler nicht).
2. **`M6` (`_remove_readonly` — zwei reale Fehler empirisch nachgewiesen, `[FAKT]`):** Eine Live-Probe gegen `qb_cubie.core.arenas.tempfs._remove_readonly` belegt nicht nur eine theoretische Kante, sondern zwei harte Defekte unter POSIX: (a) Ein Symlink in einem `0o555`-Ordner auf eine `0o444`-Host-Datei führt wegen `os.lstat(link).st_mode == 0o120777` zu `os.chmod(link, 0o777)` und mutiert die schreibgeschützte Host-Datei auf **`0o777`**; (b) ein toter (*dangling*) Symlink im `0o555`-Ordner lässt `shutil.rmtree` mit `OSError [Errno 39] Directory not empty` abstürzen und leakt das Workspace-Verzeichnis. Zusätzlich löst Python 3.13 `_rmtree_safe_fd` bei `0o000`-Verzeichnissen `onexc(os.open, path, PermissionError)` aus, woran `func(path)` mit `TypeError` scheitert. Empfohlene Lösung: Gemeinsamer privater SSOT-Helper `src/qb_cubie/core/arenas/_cleanup.py::remove_readonly` (re-exportiert als `_remove_readonly` in `tempfs.py` & `pyvenv.py`), der `stat.S_ISLNK` und `os.path.isjunction` auf Eintrag *und* Parent-Ordner schützt.
3. **`M9` (`BUG-010` — zustandsbasierter CommonMark-naher Link-Scanner, `[FAKT]`):** `doc_frame_rules.py` liegt bereits bei `402/500` LOC (`SERVICE_MODULE_LINE_LIMIT = 500`) und nutzt zwei fragile Zeichenklassen-Regexes (`_LINK_TARGET_RE` und `_STANDARD_MD_LINK_RE`). Ein direkter Ausbau in `doc_frame_rules.py` (~100 LOC) würde gefährlich an die `500`-Zeilen-Grenze stoßen. Empfohlene Lösung: Privates, zustandsloses Pure-Domain-Modul `../../../../../../src/qb_cubie/core/services/doc_frame/_markdown_links.py` (~105 LOC, `0` neue öffentliche API-Symbole), das Code-Fences (`FenceTracker`) und Inline-Code-Spans überspringt, beliebig tief balancierte Klammern (`./report(1).md`, `./a(b(c)).md`), escapte Klammern (`\(`, `\)`), Winkelklammern (`<./report (1).md>`), optionale Titel (`"..."`, `'...'`, `(...)`) und `#anchor`/`?query` exakt parst sowie **unbalancierte/ungeschlossene Links** (`[Broken](./report(1.md)`) weiterhin deterministisch als `DOCFRAME-BROKEN-ROUTE` meldet.
4. **F3-Gate-Kollision in Bestandstests vorab entdeckt (`[BLOCKER]` vermieden):** Die Vorab-Messung zeigt vorbestehende Lint-/Typ-Altlasten in `../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py` (`3` Ruff- + `9` MyPy-Fehler) sowie `tests/tests_core/tests_service_core/test_rules_and_docframe.py` (`1` Ruff-Fehler, bereits `890` LOC). Drei **frische, F3-saubere Testdateien** (`test_ebt_post_fs_confinement.py`, `test_arena_readonly_symlink_cleanup.py`, `test_bug_010_balanced_links.py`) vermeiden jede Altlast-Kollision und erlauben die optimale Abwicklung von `RUN-5` als **ein** sauberer, orthogonaler TGD-Zyklus.

---

## 1. Decision Record (`E10` / `H-D3`)

- **Warum ein geschlossener TGD-Zyklus (`RUN-5`) statt Split in `5a` + `5b`?** Alle drei Härtungen (`M5`, `M6`, `M9`) berühren vollständig disjunkte Produktionsmodule (`core/_ebt_evaluation.py`+`ebt.py`, `core/arenas/{_cleanup,tempfs,pyvenv}.py`, `core/services/doc_frame/{_markdown_links,doc_frame_rules}.py`) und drei getrennte Testdateien mit eigenem Pytest-Marker (`ebt`, `arena`, `services`). Der Gesamtumfang (~190 Netto-LOC) bleibt kompakt, reviewsicher und spart doppelten Prozess-Overhead ohne Risiko für Test-Interferenzen.
- **Warum `M5` zweistufig (Fail-Fast in `EBT._arrange()` + Defense-in-Depth & Symlink-Walk in `_ebt_evaluation.evaluate_fs()`)?** Lexikalische Ausbrüche (`../escape.txt`, `/etc/hosts`, `C:\...`, `""`, `\x00`) dürfen weder die Arena aufbauen noch ein Target mit Seiteneffekten ausführen — exakt konsistent zu `test_ebt_fs_collisions.py` und `test_ebt_state_validation.py`. Laufzeit-Symlink-/Junction-Ausbrüche entstehen jedoch erst durch das Target und können nur in `evaluate_fs()` gegen das reale `outcome_fs` geprüft werden; außerdem bleiben direkte Aufrufe von `EBT._evaluate_fs(...)` ohne `_arrange()` abgesichert.
- **Warum für `M6` ein privates SSOT-Modul `../../../../../../src/qb_cubie/core/arenas/_cleanup.py` statt doppelter Inline-Edits?** `tempfs.py` und `pyvenv.py` duplizierten bisher dieselben 9 fehlerhaften Zeilen inkl. `import stat`; `pyvenv.py` stand bereits bei `456/500` LOC. Das gemeinsame Modul `_cleanup.py` (~24 LOC) eliminiert Drift-Risiken dauerhaft, senkt `pyvenv.py` auf ~`447` LOC (`+53` LOC Puffer) und bewahrt per `from ._cleanup import remove_readonly as _remove_readonly` 100 % Abwärtskompatibilität für interne Imports. `scripts/provision_test_arenas.py:35` bleibt gemäß `PHASE_GREEN`-Allowlist (`src/**/*.py`) bewusst unberührt und wird als `[HINWEIS]` dokumentiert.
- **Warum für `M9` ein privates Modul `doc_frame/_markdown_links.py` statt Inline-Ausbau in `doc_frame_rules.py` oder Promotion nach `service_core/markdown.py`?** Inline-Ausbau würde `doc_frame_rules.py` (`402` LOC) auf ~`497/500` LOC pressen; eine Promotion nach `service_core/markdown.py` würde entgegen `RUN-5.md:16` eine ungeplante öffentliche API-Erweiterung schaffen und `DocFrame` (`E9`-Freeze) überfrachten. `_markdown_links.py` folgt exakt dem bestehenden Muster `_catalog_scanner.py`, hält `doc_frame_rules.py` bei ~`400` LOC und speist sowohl `_find_broken_link_in_content` als auch `_has_markdown_links`.
- **Warum drei neue Testdateien statt Anhängen an bestehende Dateien?** `test_ci_platform_stage1.py` (`3` Ruff-, `9` MyPy-Altlasten) und `test_rules_and_docframe.py` (`1` Ruff-Altlast, `890` LOC) würden F3 (`ruff check` + `MYPYPATH=src mypy` auf geänderten Tests) blockieren. Drei dedizierte Vertragsdateien sind von Beginn an 100 % F3-sauber und analog zu `test_ebt_fs_collisions.py` und `test_bug_008_foot_and_ruleset.py` geschnitten.

---

## 2. Empirische Bestandsaufnahme (`[FAKT]`)

### 2.1 Betroffene Produktionsmodule & aktive Stil-/Architektur-Budgets

| Bereich | Datei | Aktuelle LOC | Harte Grenze | Puffer | Maßgebliche Gates |
| :--- | :--- | :-: | :-: | :-: | :--- |
| **`M5`** | [`../../../../../../src/qb_cubie/core/_ebt_evaluation.py`](../../../../../../src/qb_cubie/core/_ebt_evaluation.py) | `269` | `500` | `+231` | `test_styleguide.py` (`FUNCTION_LIMIT = 20`, einzeilige Docstrings), `test_ebt_modularization_contract.py` (DAG-Azyklizität, keine Rückimporte auf `ebt`) |
| **`M5`** | [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py) | `403` | `450` (`EBT_LINE_BUDGET`) / `500` | `+47` / `+97` | `test_ebt_modularization_contract.py:28` (`EBT_LINE_BUDGET = 450`), `test_styleguide.py` |
| **`M6`** | [`../../../../../../src/qb_cubie/core/arenas/tempfs.py`](../../../../../../src/qb_cubie/core/arenas/tempfs.py) | `172` | `500` | `+328` | `test_styleguide.py` |
| **`M6`** | [`../../../../../../src/qb_cubie/core/arenas/pyvenv.py`](../../../../../../src/qb_cubie/core/arenas/pyvenv.py) | `456` | `500` | `+44` | `test_styleguide.py` |
| **`M9`** | [`../../../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py`](../../../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py) | `402` | `500` (`SERVICE_MODULE_LINE_LIMIT`) | `+98` | `test_styleguide.py`, `test_service_architecture_gate.py` (Pure-Domain-I/O-Verbot, strikte Service-Isolation, `<= 500` LOC) |

### 2.2 Verifizierte Ist-Befunde je Härtung

1. **Ist-Befund `M5` (`post.fs`-Auswertung & Exception-Verhalten in `EBT`):**
   - `src/qb_cubie/core/_ebt_evaluation.py:125–136`: `evaluate_fs` prüft `if not outcome_fs: return {"error": "Outcome FS is missing."}` und bildet anschließend ungeprüft `actual = Path(outcome_fs) / relative`.
   - `src/qb_cubie/core/_ebt_evaluation.py:139–146`: `filesystem_entry` fängt `Exception` ausschließlich um `expected(actual)` ab; Ausnahmen aus `evaluate_fs` selbst werden **nicht** gefangen.
   - `src/qb_cubie/core/ebt.py:241–253`: `_process_single_task` fängt `BaseException`, ruft `EBT._cleanup_arena(arena, error)` auf und wirft (`raise`) die Original-Exception unverändert weiter.
   - `src/qb_cubie/core/ebt.py:211–238` & `multiprocessors.py:54–58`: Sowohl im Singleprocess-Pfad als auch im Multiprocess-Pfad (`_TaskFailure`-Transport) propagiert ein `ValueError` direkt aus `EBT.run()`. `self.run_trace` bleibt `None` (zurückgesetzt in `_start_run`), und `_report()` / `expect=False` werden niemals erreicht.
   - `src/qb_cubie/core/ebt.py:153–179`: `_arrange()` berechnet alle normalisierten FS-Mappings in `_normalized_states()` *bevor* irgendein `state.fs` überschrieben wird (bewahrt deklarative Originalwerte bei Fehler, vgl. `test_ebt_fs_collisions.py:140–151`).
   - **Bestandstest-Audit (`git grep "fs={" tests/`):** `130+` Treffer ausgewertet. Erlaubte Schlüssel im Bestand umfassen `"."`, `"out"`, `"out/report.csv"`, `".venv"`, `".venv/user.txt"`, `"nested/input.txt"`, `"empty_dir/"`. **Kein einziger** Bestandstest verwendet `""`, `..`-Ausbrüche, absolute Pfade oder NUL-Bytes in `post.fs`.
   - **Plattform-Probe (`Path` vs. `PureWindowsPath` unter Linux Python 3.13):** `Path(r"C:\Windows\win.ini").anchor` ist unter Linux `""`, während `PureWindowsPath(s).anchor` portabel `C:\`, `C:`, `\\server\share\`, `\` und `/` erkennt — ohne False Positive bei `"foo:bar.txt"` (`anchor == ""`). Analog erkennt `PureWindowsPath(r"nested\..\..\escape.txt").parts` die Backslash-Traversal-Segmente plattformunabhängig.

2. **Ist-Befund `M6` (`_remove_readonly` Symlink-Mutation & Dangling-Crash):**
   - `src/qb_cubie/core/arenas/tempfs.py:21–29` und `src/qb_cubie/core/arenas/pyvenv.py:50–58` enthalten nahezu identischen Code mit `os.chmod(path, stat.S_IMODE(os.lstat(path).st_mode) | stat.S_IWUSR)`.
   - **Live-Reproduktion auf `HEAD` (`dfb524c2`, Linux / Python 3.13):**
     - Read-only-Ordner (`0o555`) + Symlink auf schreibgeschützte Host-Datei (`0o444`): `shutil.rmtree(ws, onexc=tempfs._remove_readonly)` setzt den Host-Dateimodus von **`0o444` auf `0o777`**!
     - Read-only-Ordner (`0o555`) + toter Symlink (*dangling*): `shutil.rmtree(ws, onexc=tempfs._remove_readonly)` bricht mit **`OSError: [Errno 39] Directory not empty`** ab und hinterlässt das ungelöschte Verzeichnis.
     - Unlesbarer Ordner (`0o000`) mit Symlink: Python 3.13 `shutil._rmtree_safe_fd` ruft `onexc(os.open, path, PermissionError)` auf; `func(path)` bricht mit `TypeError: open() missing required argument 'flags' (pos 2)` ab.
   - **`[HINWEIS]` (Out-of-Scope-Fund):** `scripts/provision_test_arenas.py:35–42` enthält eine dritte Kopie desselben `_remove_readonly`. Gemäß `DEV-GUIDE_TGD-Workflow.md` (`PHASE_GREEN`-Allowlist: `src/**/*.py`) und `RUN-5.md:13` bleibt `../../../../../../scripts` in `RUN-5` unberührt und wird im Abschlussbericht als optionaler Follow-up vermerkt.

3. **Ist-Befund `M9` (`BUG-010` in `doc_frame_rules.py`):**
   - `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py:20–21`:
     - `_LINK_TARGET_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")` (genutzt in `_find_broken_link_in_content`, Z. 108–116),
     - `_STANDARD_MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\([^)]+\)")` (genutzt in `_has_markdown_links`, Z. 354–356).
   - **Aufrufer-Inventur (`git grep`):** Kein Test importiert `_LINK_TARGET_RE`, `_STANDARD_MD_LINK_RE`, `_find_broken_link_in_content` oder `_has_markdown_links` direkt.
   - **Repo-Scan aller `qb:frame`-Spans:** `0` ungeschlossene `](`-Konstrukte in realen Frame-Zonen im Repository; gleichzeitig zeigen reale Treffer außerhalb von Frames (`DEV-GUIDE_DocEnsurance.md`, `DEV-GUIDE_DocFrame.md`), dass Inline-Code-Spans und Code-Fences explizit übersprungen werden müssen, um False Positives in `HeaderContentSlot` / `PromptSlot` auszuschließen.
   - **Hinweis zu `KNOWN_ISSUES.md:45`:** `docs/misc/lake/deep-research-report(1).md` wurde historisch in `C-333` bereinigt; der Bug selbst ist im Code (`doc_frame_rules.py:20`) weiterhin 100 % aktiv und wird in `PHASE_RED` deterministisch in isolierten `tmp_path`-Workspaces reproduziert.

4. **Ist-Befund F3-Baseline bestehender Testdateien (`[BLOCKER]` vorab umgangen):**
   - `../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py` (`595` LOC): `ruff check` meldet `3` Fehler (`I001`, `SIM117`, `UP012`); `MYPYPATH=src mypy` meldet `9` Fehler.
   - `../../../../../../tests/tests_core/tests_service_core/test_rules_and_docframe.py` (`890` LOC): `ruff check` meldet `1` Fehler (`I001`).
   - Konsequenz: Alle neuen `RUN-5`-Vertragstests werden in drei **neue, F3-saubere Dateien** geschrieben.

---

## 3. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

### 3.1 Zyklus-Zuschnitt (`RUN-5`)

| Kriterium | **Option A (Standard-Empfehlung):** Ein sauberer Zyklus (`RUN-5`) mit 3 orthogonalen Testdateien | **Option B:** Split in `RUN-5a` (Core-Hygiene `M5`+`M6`) und `RUN-5b` (`BUG-010` `M9`) | **Option C:** Drei getrennte Mini-Zyklen (`5a`, `5b`, `5c`) |
| :--- | :--- | :--- | :--- |
| **Produktiver Umfang** | ~`190` Netto-LOC über 7 disjunkte Dateien | ~`85` LOC (`5a`) + ~`105` LOC (`5b`) | Je ~`30–105` LOC |
| **Überlappung / Konfliktrisiko** | **`0` überlappende Module**, `0` geteilte Fixtures, unabhängige Pytest-Marker (`ebt`, `arena`, `services`) | `0` Überlappung | `0` Überlappung |
| **Prozess- & Commit-Aufwand** | **Optimal:** 1× `PHASE_RED`, 1× `PHASE_GREEN`, 1× `LIVING_DOCS` | 2× vollständiger TGD-Durchlauf + doppelte Summaries | 3× Overhead ohne technischen Gewinn |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Bei unerwartetem `GREEN_AUDIT` in einem Teilbereich verzögert sich der Gesamt-Commit bis zur Klärung. Durch strikt getrennte Testdateien und Vorab-Meta-QA minimiert. | `[RISIKO]` Unnötige Serien-Fragmentierung (`SERIES.md`, `RUN-5a`/`5b`-Verwaltung). | `[RISIKO]` Stark erhöhter Orchestrierungs-Overhead. |

### 3.2 `M5` (`post.fs`-Confinement)

| Kriterium | **Option A:** Nur `evaluate_fs` (Runtime-Prüfung nach `if not outcome_fs`) | **Option B (Standard-Empfehlung):** Zweistufig — lexikalischer Fail-Fast in `EBT._arrange()` + Defense-in-Depth & Symlink-/Junction-Walk in `_ebt_evaluation.evaluate_fs()` | **Option C:** Zentralisierung in `hydration.py` + rekursiver Symlink-Audit in `collect_topology()` |
| :--- | :--- | :--- | :--- |
| **Fail-Fast vor Target-Run** | Nein: Target läuft erst, danach bricht `post.fs` ab; bei `outcome_fs=None` schlägt Confinement gar nicht zu (`[RISIKO]`). | **Ja:** Lexikalische Ausbrüche scheitern vor `arena.setup()` und Target-Run (auch ohne Arena und bei `expect=False`); `state.fs` bleibt unmutiert. | Ja, zieht aber zusätzliche Kopplung zwischen `_ebt_evaluation` und `arenas/hydration.py` ein. |
| **Laufzeit-Symlink-Schutz** | Nur wenn zusätzlich implementiert. | **Ja:** Schrittweiser Symlink-/Junction-Walk in `evaluate_fs()` (inkl. Schleifen-Guard `> 40`), ohne `actual` für erlaubte interne Symlinks vor Callable-Aufruf umzuschreiben. | Ja, verändert jedoch die bestehende `collect_topology`-Semantik außerhalb des `RUN-5`-Scopes. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` `EBT(target=fn, post=WorldState(fs={"../escape.txt": ref}), expect=False)` ohne Arena würde fälschlich GRÜN werden! | `[RISIKO]` Kleine Duplikation der Walk-Idee gegenüber `hydration.py` (~45 LOC), dafür `0` Kopplung zu `arenas/` und 100 % DAG-rein. | `[RISIKO]` Scope-Creep auf `collect_topology`; Gefahr ungewollter Nebenwirkungen bei Bestandstests mit internen Symlinks. |

### 3.3 `M6` (`_remove_readonly` Symlink-Sicherheit)

| Kriterium | **Option A:** Zwei symmetrische Inline-Fixes direkt in `tempfs.py` & `pyvenv.py` | **Option B (Standard-Empfehlung):** Gemeinsamer privater SSOT-Helper `src/qb_cubie/core/arenas/_cleanup.py::remove_readonly`, als `_remove_readonly` re-exportiert | **Option C:** Helper in `hydration.py` + Mitnahme von `../../../../../../scripts/provision_test_arenas.py` |
| :--- | :--- | :--- | :--- |
| **LOC-Bilanz (`MODULE_LIMIT = 500`)** | `pyvenv.py`: `456 -> ~463` LOC (`+37` Puffer); `tempfs.py`: `172 -> ~179` LOC | **`pyvenv.py`: `456 -> ~447` LOC (`+53` Puffer); `tempfs.py`: `172 -> ~163` LOC; `_cleanup.py`: ~`24` LOC** | `hydration.py`: `154 -> ~176` LOC; verletzt in `PHASE_GREEN` die `src/**/*.py`-Allowlist (`../../../../../../scripts`). |
| **DRY / Drift-Schutz** | `[RISIKO]` Duplizierte Sicherheitslogik kann erneut auseinanderlaufen. | **SSOT:** Identische Logik für `TempFS` und `PyVenv`, bestehende Symbole `tempfs._remove_readonly` und `pyvenv._remove_readonly` bleiben erhalten. | Vermischt Hydrierung (`setup`) und Bereinigung (`teardown`) gegen SRP. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Wartungsdrift zwischen `tempfs.py` und `pyvenv.py`. | `[RISIKO]` Ein neues privates Modul im `arenas`-Paket (analog zu `_process.py`, `_relocation.py`, `_requirements.py`; voll kompatibel). | `[RISIKO]` Allowlist-Verletzung in `PHASE_GREEN` durch `../../../../../../scripts`. |

### 3.4 `M9` (`BUG-010` balanciertes Klammer-Parsing)

| Kriterium | **Option A:** Erweiterter Regex mit 1-stufiger Klammergruppe in `doc_frame_rules.py` | **Option B (Standard-Empfehlung):** Pure-Domain-Scanner in privatem Modul `../../../../../../src/qb_cubie/core/services/doc_frame/_markdown_links.py` | **Option C:** Neue öffentliche API `extract_markdown_links` in `service_core/markdown.py` |
| :--- | :--- | :--- | :--- |
| **Tiefe & Features** | Scheitert an `./a(b(c)).md`, Titeln mit Klammern, Winkelklammern und Code-Spans. | **Vollständig:** Beliebige Klammertiefe, `<...>`, Titel (`"`, `'`, `()`), `\(`, `\)`, `#`/`?`, Code-Fences & Inline-Code-Spans, plus Erkennung unbalancierter Links. | Technisch identisch zu Option B, erweitert jedoch `service_core`-API. |
| **Gate-Kompatibilität** | `doc_frame_rules.py` bleibt klein, aber fragile Regex-Kante (`ReDoS`/Grenzfälle). | **`doc_frame_rules.py` bleibt ~`400/500` LOC**, `_markdown_links.py` ~`105/500` LOC, jede Funktion `<= 18` Body-Zeilen, `0` neue öffentliche API-Symbole. | `[RISIKO]` Verletzt `RUN-5.md:16` (*„Keine ungeplanten öffentlichen API-Erweiterungen“*) und `E9` (`DocFrame`-Freeze). |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Verschachtelte Klammern `a(b(c)).md` & Titel bleiben kaputt. | `[RISIKO]` Sorgfalt bei ungeschlossenen Backticks (dürfen Restzeile nicht verschlucken) und verschachtelten Labels `[![img](a.png)](b.md)` — beides explizit spezifiziert und getestet. | `[RISIKO]` Scope-Überschreitung auf `service_core`. |

---

## 4. Falsifizierbare Kernhypothesen & Detail-Spezifikationen (`H1`–`H4`)

### H1 (`M5`): Zweistufiges `post.fs`-Pfad-Confinement (`_ebt_evaluation.py` & `ebt.py`)

- **Beobachteter Ist-Befund (`[FAKT]`):** `evaluate_fs()` (`src/qb_cubie/core/_ebt_evaluation.py:131–133`) wertet `actual = Path(outcome_fs) / relative` ohne jede Pfadprüfung aus. `post=WorldState(fs={"../escape.txt": ref})` oder `{"/etc/hosts": ref}` liest/vergleicht Dateien außerhalb von `outcome_fs`.
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. **Exakte Validierungsregeln für jeden `post.fs`-Schlüssel (`validate_fs_key(relative, field="post.fs") -> str` in `_ebt_evaluation.py`):**
     - **Typprüfung:** Muss `isinstance(relative, (str, os.PathLike))` erfüllen; `os.fspath(relative)` darf kein `bytes` sein. Sonst `ValueError(f"STATE-GUARD: Invalid {field} path {relative!r}: expected a relative path string.")`.
     - **Leerstring & NUL-Byte:** `raw == ""` oder `"\x00" in raw` $\to$ `ValueError(f"STATE-GUARD: Invalid {field} path {raw!r}: ...")`. *(Hinweis: `"."` und `"./sub/file.txt"` sind weiterhin ausdrücklich erlaubt!)*
     - **Anchor-/Drive-/UNC-Ablehnung (plattformübergreifend):** Wenn `Path(raw).anchor` **oder** `PureWindowsPath(raw).anchor` nicht leer ist (deckt `/abs`, `\abs`, `C:\...`, `C:rel`, `\\server\share\...` auf POSIX *und* Windows ab; lässt `"foo:bar.txt"` zu) $\to$ `ValueError(f"STATE-GUARD: Invalid {field} path '{raw}': expected a relative filesystem path.")`.
     - **Lexikalische Traversal-Prüfung (POSIX + Backslash):** Für beide Part-Zerlegungen (`Path(raw).parts` und `PureWindowsPath(raw).parts`) wird die relative Tiefe ab `0` gezählt (`depth -= 1` bei `".."`, sonst `depth += 1` außer `"."`). Fällt `depth < 0` (z. B. `".."`, `"../escape.txt"`, `"nested/../../escape.txt"`, `r"nested\..\..\escape.txt"`), wird sofort `ValueError(f"STATE-GUARD: Invalid {field} path '{raw}': path escapes workspace.")` geworfen. *(In-Workspace-Auflösungen wie `"a/b/../c.txt"` erreichen `depth >= 0` und durchlaufen anschließend die Laufzeit-Symlink-Prüfung.)*
  2. **Laufzeit-Confinement (`_confine_fs_path(root: Path, relative: Any) -> Path` in `_ebt_evaluation.py`):**
     - Führt zunächst `raw = validate_fs_key(relative, "post.fs")` aus.
     - Läuft schrittweise über `pending = deque(Path(raw).parts)` ab `current = root.resolve()`:
       - Bei `".."`: `candidate = current.parent`; sofort `candidate.is_relative_to(root_resolved)` prüfen.
       - Bei regulärem Segment: `candidate = current / part`; sofort `candidate.is_relative_to(root_resolved)` prüfen.
       - Bei `candidate.is_symlink()`: Schleifen-Zähler `followed += 1` (`> 40` $\to$ `ValueError("STATE-GUARD: ... symlink loop or excessive link depth ...")`), `link = candidate.readlink()`; falls `link.anchor`: muss absolut **und** `link.is_relative_to(root_resolved)` sein (sonst `ValueError("STATE-GUARD: ... symlink escapes workspace ...")`), sonst relative Teile an `pending` voranstellen.
       - Bei `candidate.is_junction()` (Windows): `resolved = candidate.resolve()`, muss `is_relative_to(root_resolved)` sein (sonst `ValueError("STATE-GUARD: ... junction escapes workspace ...")`).
     - **Wichtige Semantik-Erhaltung:** Nach erfolgreichem Walk gibt `_confine_fs_path` **`Path(outcome_fs) / raw`** zurück (nicht das dereferenzierte Symlink-Ziel!), sodass erlaubte interne Symlinks wie `post.fs = {"alias.txt": lambda p: p.is_symlink()}` ihre Symlink-Identität für Callable-Prädikate behalten.
  3. **Einbindung & Ausnahmefluss in `EBT` (`ebt.py` & `_ebt_evaluation.py`):**
     - **Stufe 1 (Fail-Fast in `EBT._arrange()` -> `_normalized_states()`):** Für jedes normalisierte `post[i].fs` wird `validate_fs_key(key, f"post[{i}].fs")` ausgeführt, *bevor* `state.fs = fs` zugewiesen und *bevor* `arena.setup()` oder das Target gestartet wird. Bei Fehler bleiben `state.fs` unverändert, `case.run_trace is None`, das Target unaufgerufen und das Tempdir leer.
     - **Stufe 2 (Defense-in-Depth in `_ebt_evaluation.evaluate_fs()`):** Validiert **alle** Schlüssel aus `expected_fs` lexikalisch *vor* `if not outcome_fs: return {"error": "Outcome FS is missing."}` (damit auch direkte `EBT._evaluate_fs({"../escape.txt": ...}, None, {""})`-Aufrufe nicht still ein Diff-Dict zurückgeben). Bei vorhandenem `outcome_fs` ruft `evaluate_fs` für jeden Eintrag `actual = _confine_fs_path(root, relative)` auf, *bevor* `filesystem_entry(actual, expected, fs_ignores)` gestartet wird.
     - **Ausnahme-Propagation:** `EBT` fängt `ValueError` aus `_arrange()` oder `_evaluate_step()` nirgends ab. Bei Laufzeit-Symlink-Ausbruch räumt `_process_single_task` die Arena über `_cleanup_arena` sauber ab und re-raised `ValueError`; `MultiprocessManager` transportiert `ValueError` via `_TaskFailure` zurück; `expect=False` invertiert den Konfigurations-/Guard-Fehler niemals.

```text
Ziel-Skizze (nicht ausführbar — _ebt_evaluation.py):
  validate_fs_key(relative, field="post.fs") -> str          (~16 Body-Zeilen)
  _check_lexical_depth(parts, raw, field) -> None            (~9 Body-Zeilen)
  _confine_fs_path(root: Path, relative: Any) -> Path        (~15 Body-Zeilen)
  _follow_confined_link(candidate, root, pending, ...)       (~14 Body-Zeilen)
  evaluate_fs(expected_fs, outcome_fs, fs_ignores):
      1. for relative in expected_fs: validate_fs_key(relative, "post.fs")
      2. if not outcome_fs: return {"error": "Outcome FS is missing."}
      3. root = Path(outcome_fs).resolve()
      4. for relative, expected in expected_fs.items():
             actual = _confine_fs_path(root, relative)
             diff = filesystem_entry(actual, expected, fs_ignores) ...
```

- **Gegenhypothese / Risiko (`[RISIKO]`):**
  1. Ein bestehender Test könnte `post.fs` mit einem Pfad aufrufen, der unter `PureWindowsPath` fälschlich als Anchor gewertet wird (z. B. ein Dateiname mit führendem `\` unter Linux). *Gegenmaßnahme:* Alle 130+ `fs={`-Treffer in `../../../../../../tests` geprüft (`0` Kollisionen); `"foo:bar.txt"` bleibt erlaubt (`PureWindowsPath("foo:bar.txt").anchor == ""`).
  2. Wenn ein Target einen relativen Symlink erzeugt, der über `..` nur innerhalb von `outcome_fs` zeigt (z. B. `sub/link -> ../target.txt`), muss der schrittweise Walk `current` korrekt auf `sub` setzen und darf `../target.txt` nicht als Ausbruch fehlklassifizieren.
- **Objektives Falsifikationskriterium:** Die Hypothese gilt als widerlegt, wenn (a) ein Ausbruchsschlüssel (`../escape.txt`, `nested/../../escape.txt`, `r"nested\..\..\escape.txt"`, `/abs`, `C:\...`, `C:rel`, `\\srv\share\f`, `""`, `"a\x00b"`, Symlink-Escape, Dangling-Symlink-Escape, Symlink-Loop) kein `ValueError` mit `"STATE-GUARD:"` und dem auslösenden Schlüssel wirft, (b) `expect=False` oder `multiprocessing=True` den Fehler verschluckt, (c) ein lexikalischer Ausbruch das Target überhaupt ausführt, oder (d) ein regulärer Bestands-`post.fs`-Test (inkl. `"."`, `"a/b/../c.txt"`, interner Symlink `lambda p: p.is_symlink()`) bricht.

---

### H2 (`M6`): Symlink- & Junction-sicheres `_remove_readonly` (`_cleanup.py`, `tempfs.py`, `pyvenv.py`)

- **Beobachteter Ist-Befund (`[FAKT]`):** Sowohl `tempfs.py:21–29` als auch `pyvenv.py:50–58` rufen `os.chmod(path, stat.S_IMODE(os.lstat(path).st_mode) | stat.S_IWUSR)` ohne Symlink-Prüfung auf. Auf POSIX verwandelt dies eine `0o444`-Host-Datei über einen Symlink im `0o555`-Ordner in `0o777` und bricht bei toten Symlinks mit `OSError [Errno 39]` ab.
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. Neues privates SSOT-Modul `../../../../../../src/qb_cubie/core/arenas/_cleanup.py` (~24 LOC, 100 % Stdlib `os`, `shutil`, `stat`, `typing`):

```text
Ziel-Skizze (nicht ausführbar — src/qb_cubie/core/arenas/_cleanup.py):
  """Safe read-only cleanup helpers for arena workspace teardown."""

  def _unlock_entry(path: str, *, dir_bits: int, file_bits: int) -> int:
      """Return lstat mode and add owner permissions unless path is a symlink or junction."""
      mode = os.lstat(path).st_mode
      if not stat.S_ISLNK(mode) and not os.path.isjunction(path):
          extra = dir_bits if stat.S_ISDIR(mode) else file_bits
          os.chmod(path, stat.S_IMODE(mode) | extra)
      return mode

  def remove_readonly(func: Any, path: str, exc: BaseException) -> None:
      """Clear read-only bits on non-symlink entries and parents during tree removal."""
      if not isinstance(exc, PermissionError):
          raise exc
      mode = _unlock_entry(
          path,
          dir_bits=stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR,
          file_bits=stat.S_IWUSR,
      )
      parent = os.path.dirname(path)
      if func in (os.unlink, os.rmdir) and parent:
          _unlock_entry(
              parent,
              dir_bits=stat.S_IWUSR | stat.S_IXUSR,
              file_bits=stat.S_IWUSR,
          )
      if func is os.open and stat.S_ISDIR(mode):
          shutil.rmtree(path, onexc=remove_readonly)
          return
      func(path)
```

  2. In `../../../../../../src/qb_cubie/core/arenas/tempfs.py` und `src/qb_cubie/core/arenas/pyvenv.py`:
     - Lokale `_remove_readonly`-Definition und nun ungenutztes `import stat` entfernen.
     - `from ._cleanup import remove_readonly as _remove_readonly` einbinden (erhält `tempfs._remove_readonly` und `pyvenv._remove_readonly` identisch für alle direkten Aufrufer).
  3. **Plattformverhalten (POSIX & Windows):**
     - **POSIX:** Bei Datei-Symlink, Ordner-Symlink oder Dangling-Symlink in einem `0o555`-Ordner ist `stat.S_ISLNK(mode) == True` $\to$ **kein** `os.chmod(path, ...)` (Host-Ziel bleibt unverändert `0o444`/`0o555`; toter Symlink löst kein `FileNotFoundError` aus). Nur `parent` (`locked_dir`) erhält `S_IWUSR | S_IXUSR`, anschließend entfernt `os.unlink(path)` den Symlink. Bei einem `0o000`-Ordner mit Symlink erkennt `func is os.open and stat.S_ISDIR(mode)` den Spezialfall aus Python 3.13 `_rmtree_safe_fd`, entsperrt nur den Ordner auf `rwx` und delegiert sauber an `shutil.rmtree(path, onexc=remove_readonly)`.
     - **Windows:** `stat.S_ISLNK(mode)` schützt Symlinks, `os.path.isjunction(path)` schützt Windows-Junctions vor `os.chmod`-Verfolgung; reguläre Read-only-Dateien (`0o444` / `FILE_ATTRIBUTE_READONLY`) erhalten weiterhin `S_IWUSR` und werden sauber gelöscht.
     - **Fehler-Propagation:** Jede Nicht-`PermissionError`-Exception (z. B. `FileNotFoundError`, `RuntimeError`) wird unverändert neu geworfen.
- **Gegenhypothese / Risiko (`[RISIKO]`):**
  1. Ein direkter Unit-Test oder Plattform-Lauf könnte `os.chmod` per `monkeypatch` auf `tempfs.os.chmod` patchen wollen. *Gegenmaßnahme:* Alle Tests prüfen entweder beobachtbare OS-Dateimodi (primär) oder `os.chmod` global (nicht modul-privat auf `tempfs.os`).
  2. Auf Windows ohne Developer Mode schlägt `Path.symlink_to` mit `OSError` fehl; POSIX-spezifische `chmod(0o555)`-Tests müssen auf Windows sauber übersprungen bzw. zusätzlich durch plattformunabhängige direkte `_remove_readonly`-Vertragstests (mit simuliertem `lstat`/`isjunction` und `chmod`-Spion) abgesichert werden.
- **Objektives Falsifikationskriterium:** Die Hypothese gilt als widerlegt, wenn beim `TempFS.teardown()` oder `PyVenv.teardown()` (a) die Berechtigungen einer schreibgeschützten Host-Datei (`0o444`) oder eines Host-Ordners (`0o555`), auf die ein Symlink im `0o555`-Workspace-Ordner zeigt, verändert werden, (b) das Entfernen eines toten Symlinks oder `0o000`-Ordners fehlschlägt oder Workspace-Reste zurücklässt, (c) reguläre Read-only-Dateien (`0o444`) nicht mehr gelöscht werden, oder (d) Nicht-`PermissionError`-Ausnahmen verschluckt werden.

---

### H3 (`M9` / `BUG-010`): Balancierter Markdown-Link-Scanner (`_markdown_links.py` & `doc_frame_rules.py`)

- **Beobachteter Ist-Befund (`[FAKT]`):** `_LINK_TARGET_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")` in `doc_frame_rules.py:20` bricht am ersten `)` ab (`./report(1).md` $\to$ `./report(1`), trennt optionale Link-Titel (`"title"`) nicht ab und ignoriert Code-Fences sowie Inline-Code-Spans nicht. `_STANDARD_MD_LINK_RE` in Z. 21 teilt dieselbe Regex-Schwäche.
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. Neues privates Pure-Domain-Modul `../../../../../../src/qb_cubie/core/services/doc_frame/_markdown_links.py` (~`105` LOC, `0` I/O, importiert ausschließlich `FenceTracker` aus `...service_core.markdown`):
     - Datenstruktur `@dataclass(frozen=True) class MarkdownLink`: `is_image: bool`, `label: str`, `target: str`, `closed: bool`.
     - **Schritt 1 — Code-Fences ausblenden (`_strip_code_fences(content: str) -> str`):** Nutzt `FenceTracker` aus `service_core/markdown.py`, um Zeilen innerhalb von ` ``` ` / ` ~~~ `-Blöcken (z. B. `PromptSlot` in `CUBIE_DOC_FRAME_2`) vor dem Inline-Scan herauszufiltern.
     - **Schritt 2 — Inline-Scanner (`iter_markdown_links(content: str) -> Iterator[MarkdownLink]`):**
       - Überspringt Escape-Sequenzen (`\x` rückt um `2` vor, sodass `\[` oder `\!` keinen Link öffnet).
       - Überspringt **Inline-Code-Spans** nach CommonMark §6.1: Zählt öffnende Backtick-Länge `n`; sucht nächste exakte `n`-Backtick-Sequenz. **Wichtig:** Findet sich kein schließender `n`-Backtick-Run, werden die `n` Backticks als Literal übersprungen (`pos += n`), ohne den Rest der Zeile zu verschlucken!
       - Bei `[` (mit `is_image = pos > 0 and text[pos - 1] == "!"` ohne vorangehendes ungerades `\`):
         - `_find_closing_bracket(text, pos)` sucht das balancierte `]` (berücksichtigt `\\`, verschachtelte `[...]` sowie Inline-Code-Spans im Label).
         - Folgt unmittelbar `(`, ruft der Scanner `_parse_link_tail(text, close_bracket + 1)` auf:
           - Überspringt optionalen führenden Whitespace (inkl. höchstens eines Zeilenumbruchs innerhalb von `(...)`).
           - **Winkelklammern `<...>` (`_parse_angle_dest`):** Liest bis zum unescapten `>` (erlaubt Leerzeichen und beliebige Klammern, verbietet rohes `<` und Zeilenumbruch; unescapet `\(` / `\)` / `\>` / `\<`). Fehlt `>` bis Zeilenende/EOF $\to$ liefert `closed=False` mit rohem Ziel-Token (ohne `<`).
           - **Standard-Ziel ohne `<...>` (`_parse_balanced_dest`):** Liest Ziel-Zeichen mit Klammerzähler `depth = 0`:
             - `\` + Folgezeichen: Escape-Paar verbrauchen; `\(` / `\)` zu `(` / `)` entescapen, ohne `depth` zu verändern.
             - `(` $\to$ `depth += 1`, Zeichen anhängen.
             - `)` $\to$ bei `depth == 0`: Ziel-Ende & Link geschlossen! Bei `depth > 0`: `depth -= 1`, Zeichen anhängen.
             - Whitespace: bei `depth == 0`: Ziel-Ende (danach folgt optionaler Titel + `)`). Bei `depth > 0`: **unbalancierte Klammer** (z. B. `[Broken](./report(1.md)` oder `[Broken](./report(1.md "t")` ohne schließendes `)`) $\to$ prüft bis Zeilenende auf fehlende Schließung und meldet `closed=False` mit dem abgeschnittenen/rohen Ziel!
             - EOF / Zeilenende bei `depth > 0`: **unbalancierte Klammer** $\to$ `closed=False` mit dem gesammelten rohen Ziel!
           - **Optionaler Titel & Abschluss (`_consume_title_and_close`):** Nach dem Ziel überspringt der Scanner Whitespace und — sofern vor `)` vorhanden — genau einen gültigen Titel in `"..."`, `'...'` oder `(...)` (mit Escape-Unterstützung `\"`, `\'`, `\)`) plus optionalen Whitespace. Folgt danach `)` $\to$ `closed=True`. Folgt kein gültiger Abschluss bis Zeilenende/EOF (z. B. ungeschlossener Titel oder fehlendes `)` nach Ziel) $\to$ `closed=False` mit dem erfassten Ziel.
         - **Verschachtelte Links im Label:** Enthält `label` selbst `[` (z. B. `[![Logo](.assets/cubie(1).png)](./report(1).md)`), werden zusätzlich rekursiv alle Links aus `label` geliefert, sodass sowohl das innere Bild als auch das äußere Linkziel geprüft werden.
  2. **Einbindung in `../../../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py`:**
     - Entfernt `_LINK_TARGET_RE` und `_STANDARD_MD_LINK_RE`; importiert `iter_markdown_links` aus `._markdown_links`.
     - `_find_broken_link_in_content(file_path, content, workspace)`:
       - Für jedes `link` aus `iter_markdown_links(content)`:
         - `clean = link.target.split("#", 1)[0].split("?", 1)[0].strip()`
         - Wenn `not clean or clean.startswith(("http://", "https://", "mailto:"))`: `continue`
         - Wenn `not link.closed`: `return clean` *(unbalancierte/ungeschlossene lokale Links werden deterministisch als `DOCFRAME-BROKEN-ROUTE` gemeldet!)*
         - Wenn `not workspace.has_path((file_path.resolve().parent / clean).resolve())`: `return clean`
     - `_has_markdown_links(content)`:
       - `return any(not link.is_image and bool(link.label.strip()) and bool(link.target.strip()) and link.closed for link in iter_markdown_links(content))`
       - Vorteil: Ein kaputter/ungeschlossener Link `[Broken](./report(1.md)` oder ein Code-Span `` `[Fake](./x.md)` `` täuscht `DocFrameFootLinks` nicht länger eine gültige Linkliste vor!

```text
Ziel-Skizze (nicht ausführbar — Beispiele der Extraktion durch iter_markdown_links):
  [Report](./report(1).md)                       -> target="./report(1).md",       closed=True
  [Nested](./a(b(c)).md#sec(2)?v=(1))            -> target="./a(b(c)).md#sec(2)?v=(1)", closed=True -> clean="./a(b(c)).md"
  [Escaped](./report\(1\).md)                    -> target="./report(1).md",       closed=True
  [Titled](./report(1).md "Doc (v1)")            -> target="./report(1).md",       closed=True
  [Angled](<./report (1).md> "Title")            -> target="./report (1).md",      closed=True
  [Broken1](./report(1.md)                       -> target="./report(1.md",        closed=False -> DOCFRAME-BROKEN-ROUTE
  [Broken2](./report1).md)                       -> target="./report1",            closed=True  -> has_path False -> DOCFRAME-BROKEN-ROUTE
  [Broken3](<./report (1).md)                    -> target="./report (1).md",      closed=False -> DOCFRAME-BROKEN-ROUTE
  `[Code](./missing(1).md)`                      -> (übersprungen, 0 Links)
  ```text\n[Fence](./missing(1).md)\n```         -> (übersprungen, 0 Links)
  [Wiki](https://en.wikipedia.org/wiki/A_(b))    -> target="https://...",          closed=True  -> extern, übersprungen
  [![Img](.assets/a(1).png)](./report(1).md)     -> (1) is_image=True ".assets/a(1).png", (2) is_image=False "./report(1).md"
```

- **Gegenhypothese / Risiko (`[RISIKO]`):**
  1. **Unbalancierte Klammern in einem existierenden Dokument im Repo:** Bereits empirisch über alle `.md`-Dateien gescannt (`0` Treffer in `qb:frame`-Spans).
  2. **Ungeschlossene Backticks vor echtem Link:** Ein einzelner literaler `` ` `` im Fließtext (z. B. `` Hinweis ` siehe [Kaputt](./missing.md) ``) könnte bei naivem Code-Span-Skip den Rest des Blocks verschlucken. *Gegenmaßnahme:* Expliziter CommonMark-§6.1-Vertrag (kein schließender Match $\to$ Backticks als Literal behandeln) plus eigener Testfall (`M-H12`).
  3. **`DocFrameOutdated`-Kaskade:** Da `DocFrameOutdated` über `_cached_broken_route` unterdrückt wird, sobald `DocFrameBrokenRoute` einen Fehler meldet, verhindert das korrekte Erkennen von `./report(1).md` sowohl falsche `DOCFRAME-BROKEN-ROUTE`-Fehler als auch falsche Unterdrückung echter `DOCFRAME-OUTDATED`-Fehler!
- **Objektives Falsifikationskriterium:** Die Hypothese gilt als widerlegt, wenn (a) ein existierendes Ziel mit balancierten Klammern (`./report(1).md`, `./a(b(c)).md`, `<./report (1).md>`, optionalem Titel oder `#anchor`) fälschlich `DOCFRAME-BROKEN-ROUTE` auslöst, (b) ein fehlendes Ziel (`./missing(1).md`) oder ein unbalancierter Link (`[Broken](./report(1.md)`, `[Broken](./report1).md)`, `[Broken](<./report (1).md)`) *nicht* gemeldet wird, (c) ein Link in einem Inline-Code-Span oder Code-Fence ein False Positive erzeugt, (d) ein einzelner literaler Backtick einen nachfolgenden kaputten Link maskiert, oder (e) `test_doc_frame.py` / `test_service_architecture_gate.py` / `test_styleguide.py` fehlschlagen.

---

### H4 (Zyklus- & Gate-Verträglichkeit): Ein sauberer Zyklus (`RUN-5`) mit 3 F3-sauberen Testdateien

- **Beobachteter Ist-Befund (`[FAKT]`):** Alle drei Härtungen liegen in getrennten Paketen (`core`, `core/arenas`, `core/services/doc_frame`), haben `0` gemeinsame Produktionsdateien und `0` gemeinsame Test-Fixtures. Bestehende Sammeldateien (`test_ci_platform_stage1.py`, `test_rules_and_docframe.py`) tragen vorbestehende Ruff-/MyPy-Altlasten.
- **Hypothese & Ziel-Skizze (`Soll`):** Drei neue, dedizierte Testdateien in `PHASE_RED` und vier fokussierte Produktionsänderungen (`_ebt_evaluation.py`+`ebt.py`, `_cleanup.py`+`tempfs.py`+`pyvenv.py`, `_markdown_links.py`+`doc_frame_rules.py`) in `PHASE_GREEN` erreichen in einem einzigen Zyklus `0` `GREEN_AUDIT`-Eskalationen und `100 %` grüne Qualitäts-Gates.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Eine übersehene Stil- oder Architektur-Gate-Grenze (`FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, `EBT_LINE_BUDGET = 450`, `SERVICE_MODULE_LINE_LIMIT = 500`, einzeilige Docstrings, `PURE_IO_RULE_ID`).
- **Objektives Falsifikationskriterium:** Jeder Fehlschlag in `../../../../../../tests/test_styleguide.py`, `tests/tests_meta/test_ebt_modularization_contract.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `ruff`, `pylint` oder `mypy --warn-unreachable` widerlegt die Gate-Verträglichkeit.

---

## 5. Vier-Säulen-Meta-QA (vor `PHASE_RED`-Freeze)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **`M5` (`post.fs`):** Ein reiner Positivtest („reguläres `post.fs={'out.txt': ref}` besteht“) subsumiert niemals das Verbot („`../escape.txt` und Symlink-Ausbruch werden abgelehnt“); umgekehrt darf kein reiner Negativtest allein stehen, sonst könnte ein zu strenger Guard (z. B. Ablehnung von `"."` oder `"a/b/../c.txt"` oder internen Symlinks) unbemerkt durchrutschen. Daher sind Positiv-Kontrollfälle (`"."`, `"nested/out.txt"`, `"a/b/../c.txt"`, interner Symlink inkl. `lambda p: p.is_symlink()`, fehlende aber erlaubte Datei als Diff statt `ValueError`) explizit neben jedem Ausbruchs-Negativfall vorgeschrieben.
- **`M6` (`_remove_readonly`):** Ein Test „Workspace ist nach `teardown()` weg“ subsumiert **nicht** „Host-Dateimodus blieb `0o444`“ — wie unsere Live-Reproduktion bewies, löschte der alte Code den Workspace erfolgreich und eskalierte *trotzdem* die Host-Datei auf `0o777`! Deshalb prüft der Test **beides**: `not workspace.exists()` **und** `stat.S_IMODE(os.lstat(host_file).st_mode) == 0o444` (plus Gegenprobe für reguläre `0o444`-Datei im selben `0o555`-Ordner).
- **`M9` (`BUG-010`):** Ein Test „`./report(1).md` liefert `0` Diagnosen“ subsumiert nicht „`./missing(1).md` liefert exakt `'./missing(1).md'`“ (ein kaputter Parser, der einfach `[]` zurückgibt, bestünde den Positivtest!). Daher wird jede Syntaxvariante (balanciert, tief verschachtelt, `<...>`, Titel, Fragment, verschachteltes Bild-Label) als **Paar** (*existierendes Ziel $\to$ `passed=True`* **und** *fehlendes Ziel $\to$ `DOCFRAME-BROKEN-ROUTE` mit exakt ungekürztem Zielpfad*) getestet.

### Säule 2 — Prädikatenlogische Tautologien

- **Verbotene Muster in `PHASE_RED`:**
  - Keine ODER-Assertions wie `assert diag.rule_id == "DOCFRAME-BROKEN-ROUTE" or not report.passed` (tautologisch gegenüber `DOCFRAME-OUTDATED`). Stattdessen exakte Liste `[d.rule_id for d in report.diagnostics] == ["DOCFRAME-BROKEN-ROUTE"]` **und** exakter Nachweis des vollständigen Zielpfads `f"'{expected_target}'"` in `d.message`.
  - Bei `M5` kein bloßes `with pytest.raises(Exception):` (würde `FileNotFoundError` oder `AssertionError` akzeptieren). Zwingend `with pytest.raises(ValueError, match="STATE-GUARD:") as caught:` **und** Nachweis, dass der auslösende Schlüssel in `str(caught.value)` erscheint **und** (bei lexikalischen Ausbrüchen) `not marker.exists()` sowie `arena.workspace_path is None`.
  - Bei `M6` kein `assert mode != 0o777` (würde `0o644` durchgehen lassen). Zwingend exakte Gleichheit `stat.S_IMODE(os.lstat(host_file).st_mode) == 0o444` (bzw. `0o555` für Host-Ordner) sowie Verifikation des unveränderten Dateiinhalts.

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **`M5` (Arena-Cleanup & `expect=False`):** Bei `test_ebt_post_fs_confinement.py` wird für `TempFS` und `PyVenv` verifiziert, dass vor dem Test die Zieldatei außerhalb des Workspaces *tatsächlich existiert und denselben Inhalt wie die Referenz hat*! Wäre die Datei außerhalb nicht vorhanden, könnte eine nicht-eingegrenzte Auswertung zufällig scheitern; wenn sie aber **exakt übereinstimmt**, liefert der ungeschützte Bestandscode fälschlich **`evaluation=True`** (garantiert deterministisches ROT in `PHASE_RED`!).
- **`M6` (POSIX-Berechtigungs-Precondition):** Falls `os.geteuid() == 0` (Root-Container ignoriert `0o555`-Verzeichnissperren), würde `os.unlink` gar keinen `PermissionError` werfen und `_remove_readonly` bliebe unaufgerufen (*Vacuous Pass*)! Deshalb:
  1. End-to-End-`TempFS`/`PyVenv`-POSIX-Tests prüfen explizit `os.name == "posix"` und `os.geteuid() != 0` (`pytest.skip` nur bei echtem Root/Nicht-POSIX), **und**
  2. Plattformunabhängige direkte Unit-Vertragstests rufen `tempfs._remove_readonly` und `pyvenv._remove_readonly` direkt mit `PermissionError` und einem `os.chmod`-Spion auf — so läuft der Schutzvertrag auch unter Windows und in Root-Containern niemals vakant leer!
- **`M9` (`DocFrame`-Fixture-Hygiene F1):** Die `BUG-010`-Fixtures verwenden `CUBIE_DOC_FRAME_2` (mit gültigen Pflicht-Provenance-Attributen `env`, `model`, `effort` und optionalem `foot`) bzw. eine vollständig gesyncte `CUBIE_DOC_FRAME_1`-Referenz nach `_seed_synced_docframe_workspace`, prüfen explizit `report.files_checked >= 1` und stellen vor dem Test sicher, dass die Testdatei `report(1).md` real existiert (positiver Pass) bzw. nicht existiert (negativer Fail).

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-H1`–`M-H12`)

**Ziel-Testdateien in `PHASE_RED` (alle 3 neu, 100 % F3-sauber):**
1. **`../../../../../../tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`** (`pytestmark = pytest.mark.ebt`)
2. **`../../../../../../tests/tests_core/tests_arenas/test_arena_readonly_symlink_cleanup.py`** (`pytestmark = pytest.mark.arena`)
3. **`../../../../../../tests/tests_core/tests_services/tests_doc_frame/test_bug_010_balanced_links.py`** (`pytestmark = pytest.mark.services`)

| ID | Kernfehler / Mutant | Pflicht-Testdatei & Testfunktion (`PHASE_RED`) | Erwartetes `PHASE_RED`-Signal |
| :-: | :--- | :--- | :--- |
| **`M-H1`** | `post.fs` erlaubt lexikalischen Traversal-Ausbruch (`../escape.txt`, `..`, `nested/../../escape.txt`, `r"nested\..\..\escape.txt"`) auf reale Host-Datei | `test_ebt_post_fs_confinement.py::test_post_fs_rejects_traversal_and_absolute_keys_fail_fast` | **ROT:** `EBT.run()` liefert `evaluation=True` (bzw. kein `ValueError("STATE-GUARD:")`) und führt Target aus |
| **`M-H2`** | `post.fs` erlaubt absolute Pfade, Windows-Laufwerke/UNC (`/abs`, `C:\...`, `C:rel`, `\\srv\share\f`, `\abs`), Leerstring `""`, NUL-Byte `"\x00"` oder Nicht-Str-Key | `test_ebt_post_fs_confinement.py::test_post_fs_rejects_invalid_and_cross_platform_anchored_keys` | **ROT:** Kein `ValueError("STATE-GUARD:")` (oder falscher Fehler ohne `STATE-GUARD:`) |
| **`M-H3`** | `expect=False`, `multiprocessing=True` oder `arena=None` (`outcome_fs=None`) verschluckt/invertiert `post.fs`-Ausbruch oder mutiert `state.fs` vor Fehler | `test_ebt_post_fs_confinement.py::test_post_fs_escape_not_inverted_by_expect_false_mp_or_missing_arena` | **ROT:** `expect=False` bei `outcome_fs=None` besteht fälschlich; kein `ValueError("STATE-GUARD:")` |
| **`M-H4`** | Target legt Symlink (oder Dangling-Symlink oder Symlink-Loop oder `alias -> ..` + `alias/../outside`) im Workspace an; `evaluate_fs` folgt auf Host-Datei | `test_ebt_post_fs_confinement.py::test_post_fs_rejects_runtime_symlink_escapes_and_loops` | **ROT:** `EBT.run()` liest Host-Datei über Symlink (`evaluation=True` statt `ValueError("STATE-GUARD:")`) |
| **`M-H5`** | Zu strenger `post.fs`-Guard bricht erlaubte Pfade (`"."`, `"nested/out.txt"`, `"a/b/../c.txt"`, erlaubter interner Symlink inkl. `lambda p: p.is_symlink()`, fehlende aber legale Datei als Diff) | `test_ebt_post_fs_confinement.py::test_post_fs_allows_confined_paths_and_internal_symlinks` | **GRÜN** (Bestands-Kontrolle gegen Über-Restriktion; muss vor & nach Fix grün bleiben) |
| **`M-H6`** | `TempFS.teardown()` / `PyVenv.teardown()` mutiert `0o444`-Host-Datei (oder `0o555`-Host-Ordner) über Symlink in `0o555`-Workspace-Ordner via `os.chmod` | `test_arena_readonly_symlink_cleanup.py::test_arena_teardown_preserves_host_permissions_behind_symlinks` | **ROT:** Host-Datei wird auf `0o777` eskaliert (`0o777 != 0o444`) |
| **`M-H7`** | Toter (*dangling*) Symlink im `0o555`-Ordner oder Symlink im `0o000`-Ordner lässt `teardown()` abstürzen und leakt Workspace | `test_arena_readonly_symlink_cleanup.py::test_arena_teardown_cleans_dangling_symlink_and_unreadable_dir` | **ROT:** `OSError [Errno 39] Directory not empty` bzw. `TypeError: open() missing required argument 'flags'` |
| **`M-H8`** | Plattformunabhängige Verletzung: `_remove_readonly` ruft `os.chmod` auf Symlink/Junction oder auf Symlink-Parent auf, oder schluckt Nicht-`PermissionError` | `test_arena_readonly_symlink_cleanup.py::test_remove_readonly_skips_chmod_on_links_and_junctions_directly` | **ROT:** `chmod`-Spion erfasst illegalen `os.chmod`-Aufruf auf dem Symlink |
| **`M-H9`** | `DocFrameBrokenRoute` schneidet balancierte Klammern ab (`./report(1).md`, `./a(b(c)).md`, `\(1\)`, `<./report (1).md>`, optionaler Titel `"..."`/`'...'`/`(...)`, `#anchor`) inkl. `DocFrame.update()` $\to$ `DocFrame.check()`-Roundtrip | `test_bug_010_balanced_links.py::test_docframe_broken_route_accepts_balanced_parens_angles_titles_and_fragments` | **ROT:** Fälschlich `DOCFRAME-BROKEN-ROUTE` mit abgeschnittenem `'./report(1'` bzw. ungetrenntem Titel |
| **`M-H10`** | `DocFrameBrokenRoute` verliert Fehlererkennung bei *fehlenden* Zielen mit Klammern (`./missing(1).md`) oder bei *unbalancierten* Links (`[B](./report(1.md)`, `[B](./report1).md)`, `[B](<./report (1).md)`) | `test_bug_010_balanced_links.py::test_docframe_broken_route_flags_missing_paren_targets_and_unbalanced_links` | **ROT:** Fehlender Link `./missing(1).md` wird abgeschnitten als `'./missing(1'` gemeldet (statt vollständig `'./missing(1).md'`) |
| **`M-H11`** | False Positives bei Links in Inline-Code-Spans (`` `[x](./missing(1).md)` ``), Code-Fences (`PromptSlot`), externen URLs mit Klammern (`https://.../A_(b)`), Ankern (`#sec(1)`) oder regulärem Folgetext (`[A](./a.md) (Hinweis)`) | `test_bug_010_balanced_links.py::test_docframe_ignores_code_spans_fences_external_and_prose_parens` | **ROT:** Inline-Code-Span & Code-Fence lösen fälschlich `DOCFRAME-BROKEN-ROUTE` aus |
| **`M-H12`** | Ungeschlossener einzelner Backtick maskiert folgenden kaputten Link, verschachteltes Bild-Label `[![img](.assets/missing(1).png)](./ok.md)` wird übersehen, oder `DocFrameFootLinks` akzeptiert ungeschlossenen/Code-Span-Link | `test_bug_010_balanced_links.py::test_unmatched_backtick_nested_image_and_foot_links_parity` | **ROT:** Code-Span-Link täuscht `DocFrameFootLinks`; inneres kaputtes Bild mit Klammer wird abgeschnitten/verfehlt |

---

## 6. Gate-Kollisions- & Generalisierungsprobe

| Aktives Gate | Prüfpunkt für `RUN-5` | Ergebnis der Vorab-Probe |
| :--- | :--- | :--- |
| **`../../../../../../tests/test_styleguide.py`** (`MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20`, 1-Zeilen-Docstrings) | `_ebt_evaluation.py` (~`320` LOC), `ebt.py` (~`407` LOC), `_cleanup.py` (~`24` LOC), `tempfs.py` (~`163` LOC), `pyvenv.py` (~`447` LOC), `_markdown_links.py` (~`105` LOC), `doc_frame_rules.py` (~`400` LOC). Alle neuen/geänderten Funktionen `<= 18` Body-Zeilen, strikt einzeilige Docstrings. | **Kollisionsfrei** |
| **`../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`** (`EBT_LINE_BUDGET = 450`, DAG-Azyklizität, keine internen Exporte) | `ebt.py` bleibt bei ~`407 < 450` LOC; `_ebt_evaluation.py` importiert weder `ebt` noch `arenas`; keine neuen Exporte in `qb_cubie.__all__` oder `qb_cubie.core.__all__`. | **Kollisionsfrei** |
| **`../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py`** (`SERVICE_MODULE_LINE_LIMIT = 500`, `PURE_IO_RULE_ID`, Isolation) | `_markdown_links.py` ist reines Pure-Domain-Modul unter `core/services/doc_frame/` (`<= 120` LOC, `0` I/O-Aufrufe, importiert nur `FenceTracker` aus `...service_core.markdown`). | **Kollisionsfrei** |
| **F3 (`ruff check` & `MYPYPATH=src mypy` auf neuen Tests)** | Drei frische Testdateien statt Anhängen an `test_ci_platform_stage1.py` / `test_rules_and_docframe.py`; vollständige Typannotationen, sortierte Imports, `0` Altlasten. | **Kollisionsfrei** |
| **Multi-Platform-Mypy (`linux`, `darwin`, `win32`)** | `os.path.isjunction` ist seit Python 3.12 plattformübergreifend in `typeshed`; `os.geteuid()` in Tests nur hinter `if os.name == "posix":` bzw. `getattr(os, "geteuid", lambda: 1)()` verwenden, damit Windows-MyPy sauber bleibt! | **Kollisionsfrei (bei `getattr`-Guard in Tests)** |
| **Generalisierungsprobe** | (1) `validate_fs_key` / `_confine_fs_path` gelten einheitlich für `TempFS`, `PyVenv`, direkte `EBT._evaluate_fs`-Aufrufe, Single- & Multiprocess; (2) `_cleanup.remove_readonly` sichert beide Core-Arenen identisch; (3) `iter_markdown_links` bedient sowohl `DocFrameBrokenRoute` als auch `DocFrameFootLinks` / `DocFrameOutdated`. | **Bestanden** |

---

## 7. Entscheidungsmatrix (`E1`–`E7`) — *Consent-by-Exception*

Für den Folge-Knoten genügt **`EMPFEHLUNGEN: ALLE`** (gemäß [`RUN-5.md:24`](RUN-5.md#L24)) plus eventuelle explizite Abweichungen:

| ID | Gestaltungsfrage | **Standard-Empfehlung (`EMPFEHLUNGEN: ALLE`)** | Alternative(n) & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Zyklus-Zuschnitt für `RUN-5`** | **Ein sauberer TGD-Zyklus** (`HYPOTHESIS` $\to$ `PHASE_RED` $\to$ `PHASE_GREEN` $\to$ `LIVING_DOCS`) mit 3 orthogonalen Testdateien. | *Split in `5a` (`M5`+`M6`) und `5b` (`M9`):* Verdoppelt Commit- und Review-Aufwand ohne technischen Nutzen, da 0 gemeinsame Produktionsdateien bestehen. |
| **`E2`** | **Validierungszeitpunkt für `M5` (`post.fs`)** | **Zweistufig:** Lexikalischer Fail-Fast in `EBT._arrange()` (`_normalized_states()`, vor `arena.setup()` & Target-Run) **plus** Defense-in-Depth (lexikalisch vor `if not outcome_fs:` + Laufzeit-Symlink-/Junction-Walk) in `_ebt_evaluation.evaluate_fs()`. | *Nur `evaluate_fs()`:* Target mit Seiteneffekten liefe trotz ungültigem `post.fs` erst an, und `outcome_fs=None` mit `expect=False` würde Konfigurationsfehler nicht abfangen. |
| **`E3`** | **Erlaubte vs. verbotene `post.fs`-Schlüsselformen** | Erlaubt: `"."`, relative Pfade, `"a/b/../c.txt"` (sofern im Workspace bleibend), interne Symlinks (ohne Auflösung des übergebenen `actual`-Pfads). Verboten mit `ValueError("STATE-GUARD: ...")`: Nicht-Str/`bytes`, `""`, `\x00`, POSIX-/Windows-/Drive-/UNC-Anchors (`/`, `\`, `C:\`, `C:`, `\\srv\share`), POSIX-/Backslash-Traversals (`..`, `../x`, `a\..\..\x`), Laufzeit-Symlink-/Junction-Ausbrüche & Symlink-Loops (`> 40`). | *Strikte Ablehnung jedes `..`-Segments (auch `"a/b/../c.txt"`):* Etwas simpler, aber unnötig asymmetrisch zur `pre.fs`-Hydrierung (`hydration.py`), die interne `..`-Normalisierungen zulässt. |
| **`E4`** | **Struktur von `M6` (`_remove_readonly`)** | **Gemeinsames privates SSOT-Modul `src/qb_cubie/core/arenas/_cleanup.py::remove_readonly`**, als `_remove_readonly` in `tempfs.py` und `pyvenv.py` importiert; schützt `stat.S_ISLNK` **und** `os.path.isjunction` auf Eintrag & Parent sowie `os.open` bei `0o000`-Ordnern. | *Zwei symmetrische Inline-Fixes in `tempfs.py` & `pyvenv.py`:* Vermeidet eine neue Datei, behält aber Duplikation bei und verkleinert das Restbudget von `pyvenv.py` (`456 -> ~463` LOC). |
| **`E5`** | **Behandlung von `scripts/provision_test_arenas.py:35`** | **In `RUN-5` unverändert lassen** (strikt innerhalb der `PHASE_GREEN`-Allowlist `src/**/*.py` und `RUN-5.md:13`), als `[HINWEIS]` im Abschlussbericht dokumentieren. | *Mitfixen in `RUN-5`:* Würde außerhalb von `../../../../../../src` in `scripts/` schreiben und die Schreibgrenze von `NODE_PHASE_GREEN` aufweiten. |
| **`E6`** | **Architektur & Ungeschlossene-Link-Semantik für `M9` (`BUG-010`)** | **Privates Pure-Domain-Modul `../../../../../../src/qb_cubie/core/services/doc_frame/_markdown_links.py`** (~`105` LOC, `0` neue öffentliche API-Symbole), genutzt von `_find_broken_link_in_content` **und** `_has_markdown_links`; unbalancierte/ungeschlossene lokale Links (`[B](./report(1.md)`) erzeugen `closed=False` $\to$ `DOCFRAME-BROKEN-ROUTE` (und zählen nicht als gültige `DocFrameFootLinks`). | *(a) Inline in `doc_frame_rules.py`:* Stößt an `500`-LOC-Limit. *(b) Ungeschlossene Links still ignorieren:* Regression gegenüber bisheriger Fehlererkennung bei Tippfehlern in Frame-Links. |
| **`E7`** | **Ziel-Testdateien in `PHASE_RED`** | **Drei neue, F3-saubere Vertragsdateien:** `../../../../../../tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`, `tests/tests_core/tests_arenas/test_arena_readonly_symlink_cleanup.py`, `tests/tests_core/tests_services/tests_doc_frame/test_bug_010_balanced_links.py`. | *Anhängen an `test_ci_platform_stage1.py` / `test_rules_and_docframe.py`:* Kollidiert mit `4` vorbestehenden Ruff- und `9` MyPy-Altlasten im F3-Gate. |

---

## 8. Übergabe-Hinweise für `PHASE_RED`, `PHASE_GREEN` & `LIVING_DOCS`

1. **`PHASE_RED` (Allowlist: ausschließlich `tests/**/*.py`):**
   - Lege die 3 neuen Testdateien (`E7`) an und decke sämtliche Mutanten **`M-H1`–`M-H12`** ab.
   - Verwende für `M-H6`/`M-H7` unter POSIX `getattr(os, "geteuid", lambda: 1)() == 0` als Root-Skip-Guard (Multi-Platform-Mypy-sauber) und ergänze direkte plattformunabhängige `_remove_readonly`-Spion-Tests (`M-H8`), damit Windows/Root-Umgebungen keine *Vacuous Passes* erzeugen.
   - Verifiziere deterministisch ROT auf den neuen Fehlerverträgen (`M-H1`–`M-H4`, `M-H6`–`M-H12`), GRÜN auf den Kontrolltests (`M-H5` & Bestand), sowie `0` Fehler in `.venv/bin/ruff check <neue_tests>` und `MYPYPATH=src .venv/bin/mypy <neue_tests>`.
2. **`PHASE_GREEN` (Allowlist: ausschließlich `src/**/*.py`):**
   - Implementiere `M5` (`_ebt_evaluation.py`, `ebt.py`), `M6` (`_cleanup.py`, `tempfs.py`, `pyvenv.py`) und `M9` (`_markdown_links.py`, `doc_frame_rules.py`) gemäß `H1`–`H3`.
   - Prüfe am Ende alle Pflicht-Gates: funktionale Suite, `../../../../../../tests/test_styleguide.py`, `tests/tests_meta/test_ebt_modularization_contract.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `ruff check src/`, `pylint src/qb_cubie`, `MYPYPATH=src mypy --warn-unreachable src/qb_cubie` (sowie beobachtend `test_doc_frame.py` & `test_doc_ensurance.py` ohne `docs/`-Edits).
3. **`LIVING_DOCS` (Allowlist: `docs/**/*.md`, `../../../../../../KNOWN_ISSUES.md`, `CHANGELOG.md`):**
   - Entferne `[BUG-010]` aus `../../../../../../KNOWN_ISSUES.md` und archiviere den Fix in `docs/misc/lake/SOLVED_ISSUES.md` (inkl. `docframe update`/`check` auf `SOLVED_ISSUES.md` als realem Nachweis).
   - Ergänze `[Unreleased]` in `../../../../../../CHANGELOG.md` um `M5`, `M6`, `M9` (`BUG-010`) und dokumentiere `post.fs`-Confinement knapp in `docs/core/GUIDE_Contract-Semantics.md`.

---

## 9. Verifikationstabelle (Knoten `NODE_HYPOTHESIS`)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight-Triage** | `git status --short && git log -n 2 --oneline` | `HEAD = dfb524c2`, nur Klasse-1/2-Run-Artefakte (`../../../../runs`) untracked; `0` Altlasten |
| **Bestands- & Plattform-Proben** | `git grep` auf `fs={`, `evaluate_fs`, `_remove_readonly`, `_LINK_TARGET_RE`, `DocFrameBrokenRoute`; Python-Proben für `PureWindowsPath`, `shutil.rmtree(onexc=_remove_readonly)` und repo-weiten Frame-Span-Scan | `M5` (`0` Kollisionen mit Bestand), `M6` (`0o444 -> 0o777` + Dangling-Crash `Errno 39` + `0o000`-`os.open` live reproduziert), `M9` (`0` ungeschlossene Frame-Links im Repo) |
| **F3-Vorab-Messung Alt-Tests** | `.venv/bin/ruff check` & `MYPYPATH=src .venv/bin/mypy` auf `test_ci_platform_stage1.py` & `test_rules_and_docframe.py` | `4` Ruff-Fehler, `9` MyPy-Fehler in Alt-Dateien $\to$ `E7` (3 frische Testdateien) begründet |
| **`DocFrame`-Sync (2× idempotent)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-5.md` | Lauf 1 & Lauf 2 verifiziert (`Updated 0 file(s)` im 2. Lauf) |
| **`DocFrame`-Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-5.md --format text` | Exit `0` (`0` Diagnosen) |
| **`DocEnsurance`-Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-5.md --format text` | Exit `0` (`0` Diagnosen) |
| **Schreibgrenzen-Nachweis** | `git status --short` | Ausschließlich `` neu; `0` Änderungen an `../../../../../../src`, `tests/`, produktiven `docs/`, Root-`*.md` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[Auftrag `RUN-5.md`](RUN-5.md) • [Serien-Auftrag `RUN-004.md`](../RUN-004.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [Knoten `NODE_HYPOTHESIS`](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [Bekannte Bugs (`../../../../../../KNOWN_ISSUES.md`)](../../../../../../KNOWN_ISSUES.md)
<!-- /qb:frame -->
