<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese & Entwurf: `RUN-4` — `ebt.py`-Modularisierung & Styleguide-Pragmatismus (`E7`, `M7`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~06:05 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/dev/Style-Guide.md`, `docs/dev/core/DEV-GUIDE_2-1_EBT-Class.md`, `docs/misc/runs/run_004_gutachten/RUN-4.md`, `docs/misc/runs/run_004_gutachten/RUN-5.md`, `docs/misc/runs/run_004_gutachten/RUN-6.md`, `docs/misc/runs/RUN-004.md`, `GUTACHTEN.md`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/__init__.py`, `tests/test_styleguide.py`, `tests/test_lint.py`, `tests/conftest.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `tests/tests_core/tests_arenas/test_ci_platform_stage2.py`, `tests/tests_core/tests_multiprocessors/{test_basic_mp,test_multiprocess}.py`, `tests/tests_meta/test_gate_{1,2,3}.py`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `d32097c6`)
- **Git-Log:** `d32097c6` ("chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)")

---

```text
Knoten:   NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Run:      run_004_gutachten/RUN-4 (E7, M7, H-G2: ebt.py-Modularisierung & Styleguide-Pragmatismus)
Scope:    Ausschließlich docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-4.md (0 Diff in src/, tests/, produktive docs/, Root-*.md).
HEAD:     d32097c62b9fbfa8cf00672e0e7b7c81e720e0c8 ("chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)")
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **Empirischer Befund zur Dateigrößen-Verteilung (`[FAKT]`):** Unter `../../../../../../src` existieren exakt **63** Python-Dateien (alle unter `src/qb_cubie/`). **Genau eine einzige Datei** überschreitet `500` Zeilen: `src/qb_cubie/core/ebt.py` (**769 LOC**). Die zweitgrößte Datei im gesamten Repository ist `src/qb_cubie/core/reporter.py` mit **479 LOC** (`pyvenv.py`: 456 LOC, `doc_frame_rules.py`: 402 LOC). Zudem erzwingt `tests/tests_core/tests_services/test_service_architecture_gate.py:21` bereits `SERVICE_MODULE_LINE_LIMIT = 500`. Damit lässt sich **`MODULE_LIMIT`** in `tests/test_styleguide.py` sauber und ohne Altlasten-Bruch von **`777` auf `500`** festziehen — der 500-vs.-777-Widerspruch in `Style-Guide.md` verschwindet vollständig.
2. **Pragmatische Funktionsgrößen-Kalibrierung (`[FAKT]` / `E7`):** Alle `914` Funktionen in `../../../../../../src/qb_cubie` liegen heute zwangsweise bei `<= 12` Body-Zeilen, was nachweislich künstliches Micro-Splitting erzwingt (z. B. `_compare`/`_compare_value`, `_validate_wrapper_keys`/`_check_wrapper_key_bounds`). Die Kalibrierung von **`FUNCTION_LIMIT = 12` $\to$ `20`** (bei einem weichen Richtwert von `7–15` Zeilen im `Style-Guide.md` und selbstkalibrierter Gegenprobe `[0, FUNCTION_LIMIT, FUNCTION_LIMIT + 1]`) stoppt echte Monolithen, beseitigt den Micro-Splitting-Zwang und bleibt 100 % bestandsneutral.
3. **Verhaltensneutraler 3-Submodul-Schnitt für `ebt.py` (Standard-Empfehlung `Option B`):** `../../../../../../src/qb_cubie/core/ebt.py` (`769` LOC) wird entlang dreier realer, zyklenfreier Verantwortlichkeiten in private Submodule unter `src/qb_cubie/core/` gespalten (analog zu bestehenden `_execution.py` und `_files.py`):
   - `_ebt_snapshot.py` (~65 LOC): Proxy-sicheres historisches Deep-Copying (`_ProcessResourceReference`, `_Snapshot`, `snapshot()`),
   - `_ebt_validation.py` (~125 LOC): Pure Zustands-, Quantor-, `expect`- & Wrapper-Validierung sowie `normalize_args`/`normalize_kwargs`,
   - `_ebt_evaluation.py` (~265 LOC): Pure Vergleichs-, Diff-, FS-/Arena-Topologie- & Step-Auswertungs-Engine (saubere Heimat für `RUN-5` `post.fs`-Confinement mit ~235 LOC Puffer unter 500!),
   - `ebt.py` (**~360 LOC**, deutlich `< 450` LOC und `> 135` LOC Puffer unter `500` für `RUN-6`): `EBTContext` (nativ, 100 % Pickle-Identität), `EBT`-Orchestrierung und dünne Kompatibilitäts-Delegaten.
4. **Kritischer Kompatibilitäts-Fund vorab entschärft (`[BLOCKER]` verhindert):** Die vollständige AST-/Grep-Auditierung aller Tests deckte zwei versteckte Kompatibilitätsfallen auf, die ohne Vorsorge in `PHASE_GREEN` zu einem vermeidbaren `GREEN_AUDIT` geführt hätten:
   - `tests/tests_core/tests_arenas/test_ci_platform_stage2.py:283` ruft direkt `EBT._generate_diff(exp_missing, act_unexp)` auf.
   - Vier Legacy-Tests nutzen `from qb_cubie.core.ebt import *` (`test_ebt_fs.py`, `test_basic_mp.py`, `test_mp_graceful_degradation.py`, `test_multiprocess.py`), und `test_multiprocess.py:225,255` verlässt sich dabei transitiv auf `re`, `test_basic_mp.py:45` auf `Callable`/`Any`, sowie `test_multiprocess.py:75` auf `from qb_cubie.core.ebt import WorldState`! Durch dünne `staticmethod(...)`-Delegaten auf `EBT` sowie explizite PEP-484-Re-Exports (`import re as re`, `from typing import Callable as Callable`) in `ebt.py` bleiben sämtliche Legacy-Tests **ohne** Änderung (und ohne F3-Ruff-/MyPy-Kollision in Alt-Tests) 100 % grün.
5. **Saubere `PHASE_RED`-Abgrenzung & Vorwärts-Kompatibilität für `RUN-5`/`RUN-6`:** In `PHASE_RED` werden gezielt **5 Verträge deterministisch ROT** (`tests/test_styleguide.py::test_module_size` wegen `ebt.py` `769 > 500` sowie `M-E1`–`M-E4` in der neuen Datei `../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`), während der gesamte funktionale Bestand sowie `M-E5`–`M-E8` grün bleiben. `M-E5` friert bewusst **kein** hartkodiertes exaktes `qb_cubie.__all__`-Set ein, um die geplanten 6 Top-Level-Exports in `RUN-6` nicht zu sabotieren.

---

## 1. Decision Record (`E10` / `H-D3`)

- **Warum 3 private Submodule (`_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py`) statt 2 Submodulen oder eines `core/ebt/`-Pakets?** Alle drei extrahierten Bereiche sind vollständig zustandslose *Pure Worker* (gemäß `Style-Guide.md:117`) ohne Rückimport auf `ebt.py`. Durch die Auslagerung von `_Snapshot` (~46 LOC) entfallen zudem `copy.deepcopy`, `BaseProxy` und `types` aus `ebt.py`, sodass `ebt.py` von `769` auf ~`360` LOC sinkt (`> 135` LOC Puffer unter `500` für `RUN-6`), ohne den physischen Dateipfad `../../../../../../src/qb_cubie/core/ebt.py` aufzubrechen.
- **Warum `MODULE_LIMIT = 500` (statt `777` oder `600`)?** Empirisch liegen `62/63` Dateien in `../../../../../../src` bereits bei `<= 479` LOC (`ebt.py` ist der einzige Ausreißer), `Style-Guide.md:76` nennt `500` bereits als hartes Limit, und `test_service_architecture_gate.py:21` erzwingt ebenfalls `500`. `MODULE_LIMIT = 500` vereinheitlicht alle Gates zu einer einzigen Wahrheit und macht `test_styleguide.py::test_module_size` selbst zum scharfen `PHASE_RED`-Kontrakt für `M7`.
- **Warum `FUNCTION_LIMIT = 20` (statt `15` oder zyklomatischer Komplexität)?** `body_lines()` in `tests/test_styleguide.py:57–68` zählt physische Token-Zeilen inkl. mehrzeiliger Ausdrücke und `raise`-Texte; `15` Zeilen kippen bereits bei 3 Guard-Clauses mit `STATE-GUARD`-Fehlermeldungen. `20` liegt im `E7`-Korridor (`15–20`), eliminiert künstliches Micro-Splitting, hält den bestehenden Token-Zähler stabil und benötigt keine neuen Abhängigkeiten.
- **Warum `EBTContext` nativ in `ebt.py` belassen und Legacy-Symbole per PEP-484 re-exportieren?** `EBTContext` wird über `functools.partial` in Pickle-/Loky-Worker serialisiert (`EBTContext.__module__ == "qb_cubie.core.ebt"` bleibt erhalten). Explizite PEP-484-Re-Exports (`import re as re`, `from typing import Callable as Callable`) bewahren die transitive `from qb_cubie.core.ebt import *`-Kompatibilität für `test_multiprocess.py` und `test_basic_mp.py` (0 Ruff-`E4,E7,E9,F`-, MyPy- und Pylint-Diagnosen), ohne Alt-Tests mit 10 vorbestehenden Ruff-/4 MyPy-Altlasten anfassen zu müssen.
- **Warum `M-E5` kein exaktes `qb_cubie.__all__`-Set einfriert?** `RUN-6` erweitert `qb_cubie.__all__` planmäßig um `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder` und `DocEnsurance`. `M-E5` prüft daher die Erhaltung der Kern-Exports sowie die strikte Abwesenheit interner `_ebt_*`- und Helper-Symbole in `qb_cubie.__all__` und `qb_cubie.core.__all__`.

---

## 2. Empirische Bestandsaufnahme (`[FAKT]`)

### 2.1 Dateigrößen-Verteilung aller 63 Dateien unter `../../../../../../src`

Die Fixture `src_files` in [`../../../../../../tests/conftest.py`](../../../../../../tests/conftest.py#L96-L107) sammelt sämtliche `.py`-Dateien unter `../../../../../../src` (ohne `__pycache__` und Venvs). Aktuell sind das exakt **63 Dateien** (alle unter `src/qb_cubie/`):

| Rang | Physische LOC | Datei | Relevanz für `RUN-4`–`RUN-7` / Puffer unter `500` |
| :-: | :-: | :--- | :--- |
| **1** | **769** | [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py) | **`[BLOCKER / M7]` Einzige Datei `> 500` LOC** (`-269` über 500; nur `8` Zeilen unter `777`) $\to$ Ziel in `RUN-4`: `< 450` LOC |
| 2 | 479 | `../../../../../../src/qb_cubie/core/reporter.py` | `+21` LOC Puffer unter `500` (in `RUN-4`–`RUN-7` nicht wesentlich betroffen) |
| 3 | 470 | `../../../../../../src/qb_cubie/core/multiprocessors.py` | `+30` LOC Puffer unter `500` |
| 4 | 466 | `../../../../../../src/qb_cubie/core/protocols.py` | `+34` LOC Puffer unter `500` |
| 5 | 456 | `../../../../../../src/qb_cubie/core/arenas/pyvenv.py` | `+44` LOC Puffer unter `500` (ausreichend für `RUN-5` Symlink-Fix ~5–10 LOC) |
| 6 | 446 | `../../../../../../src/qb_cubie/core/services/doc_frame/frame_blocks.py` | `+54` LOC Puffer (zusätzlich durch `SERVICE_MODULE_LINE_LIMIT = 500` gedeckelt) |
| 7 | 445 | `../../../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py` | `+55` LOC Puffer |
| 8 | 425 | `../../../../../../src/qb_cubie/core/linter.py` | `+75` LOC Puffer |
| 9 | 402 | `../../../../../../src/qb_cubie/core/services/doc_frame/doc_frame_rules.py` | `+98` LOC Puffer (reichlich für `RUN-5` `BUG-010`) |
| 10–63 | `<= 388` | 54 weitere Dateien (u. a. `codecs.py`: 352, `rbt.py`: 266, `tempfs.py`: 172, `pylint.py`: 107, `__init__.py`: 81) | `>= 112` LOC Puffer unter `500` |

**Histogramm über alle 63 Dateien:** `> 300`: 11 Dateien · `> 400`: 9 Dateien · `> 450`: 5 Dateien · **`> 500`: 1 Datei (`ebt.py`)** · `> 777`: 0 Dateien.  
**Funktionskörper-Verteilung (`914` Funktionen/Methoden in `../../../../../../src/qb_cubie`):** Maximum aktuell `12` Body-Zeilen (`15+` Funktionen schlagen exakt an `12` an); `0` Funktionen `> 12`.

### 2.2 Verantwortlichkeits-Anatomie von `../../../../../../src/qb_cubie/core/ebt.py` (`769` LOC)

| Block | Zeilen (`[FAKT]`) | LOC | Verantwortlichkeit & zentrale Symbole | Kopplung an `self` / `EBTContext` |
| :--- | :---: | :-: | :--- | :--- |
| **1. Imports** | `1–21` | 21 | Stdlib (`dataclasses`, `uuid`, `time`, `re`, `types`, `functools`, `deepcopy`, `BaseProxy`, `Path`, `typing`), lokale Imports | Modul-Namensraum (inkl. Legacy-`import *`-Abhängigkeiten) |
| **2. Snapshot-Isolation** | `24–69` | 46 | `_ProcessResourceReference`, `_snapshot()`, `_Snapshot` (`copy`, `_collect`, `_children`) | **Keine** (`0` Bezug zu `EBT`/`EBTContext`; einzige Nutzer von `deepcopy` & `BaseProxy`) |
| **3. `EBTContext` & `EBT`-Orchestrierung** | `73–390`, `757–769` | 331 | `EBTContext`, `EBT.__init__`, `run()`, `pre`/`post`-Properties, `_configure_*`, `_start_run`, `_arrange`/`_arrange_states`/`_normalized_states`, `_validate`/`_report`, `_build_context`, `_validate_singleprocess`/`_validate_multiprocess`/`_multiprocess_results`, `_process_single_task`/`_observe_task`/`_task_traces`/`_cleanup_arena`, `_evaluate_run`, `_execute_step`/`_invoke_target`/`_apply_captured`, `_evaluate_step_logic`, `_group_traces_by_step` | **Kern-Orchestrator (`Stateful Orchestrator`)** + Worker-Lifecycle; `_normalize_kwargs` (`367–372`) ist rein zustandslos |
| **4. Auswertung, Vergleich & Topologie-Diffing** | `392–560`, `681–754` | 243 | `_evaluate_step`, `_calculate_diffs`, `_exception_diff`, `_expected_exception_diff`, `_return_diff`, `_filesystem_diff`, `_append_diff`, `_evaluate_arena`, `_arena_diff`, `_evaluate_fs`, `_filesystem_entry`, `_compare_paths`, `_evaluate_func`, `_compare`, `_compare_value`, `_is_union`, `_cmp_union`, `_cmp_regex`, `_cmp_call`, `_cmp_nest`, `_generate_diff`, `_modified_paths`, `_collect_topology` | **100 % `@staticmethod` (*Pure Worker*)**; liest aus `ctx` ausschließlich `target`, `run_id`, `fs_ignores`, `arena_ignores` |
| **5. Zustands-Validierung & Normalisierung** | `566–678` (+`367–372`) | 119 | `_parse_state_config`, `_validate_state_expects`, `_parse_quantor_wrapper`, `_validate_wrapper_keys`, `_check_wrapper_key_bounds`, `_validate_quantor`, `_validate_states`, `_normalize_fs`, `_normalize_args`, `_normalize_kwargs` | **100 % `@staticmethod` (*Pure Worker*)**; hängt nur an `protocols.{Quantor, WorldState}` und `hydration.normalize_fs` |

### 2.3 Vollständige Import- & Privatmethoden-Inventur (`../../../../../../src` & `tests/`)

Die AST- und Regex-Prüfung über alle Python-Dateien in `../../../../../../src` und `tests/` (inkl. aller `60` privaten Symbole aus `ebt.py`) lieferte folgende exakten Abhängigkeiten:

| Kategorie | Konkrete Fundstellen (`[FAKT]`) | Kompatibilitäts-Anforderung für `RUN-4` |
| :--- | :--- | :--- |
| **Direkter Privatmethoden-Aufruf** | [`tests/tests_core/tests_arenas/test_ci_platform_stage2.py:283`](../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage2.py#L283): `diff = EBT._generate_diff(exp_missing, act_unexp)` | `EBT._generate_diff` **muss** direkt auf `EBT` aufrufbar bleiben. |
| **Dokumentierte / in `RUN-5` genannte Privatmethoden** | [`../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md`](../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md#L31-L65) & [`RUN-5.md:12`](RUN-5.md): `_parse_state_config`, `_parse_quantor_wrapper`, `_validate_states`, `_validate_state_expects`, `_evaluate_step`, `_calculate_diffs`, `_compare`, `_evaluate_fs`, `_evaluate_arena`, `_compare_paths`, `_collect_topology`, `_generate_diff`, `_normalize_args`, `_normalize_kwargs`, `_normalize_fs` | Dünne Kompatibilitäts-Delegaten auf `EBT` halten Doku-, Test- und `RUN-5`-Einstiegspunkte (`EBT._evaluate_fs`) 100 % stabil. |
| **Explizite Modul-Imports** | `from qb_cubie.core.ebt import EBT` (14 Dateien), `from qb_cubie.core.ebt import WorldState` (`tests/tests_core/tests_multiprocessors/test_multiprocess.py:75`) | `EBT`, `EBTContext` und `WorldState` bleiben im Namensraum von `qb_cubie.core.ebt`. |
| **Transitive `import *`-Nutzer (`[BLOCKER]`-Fund!)** | `test_ebt_fs.py:1` (`EBT`, `WorldState`), `test_mp_graceful_degradation.py:1` (`EBT`, `WorldState`), `test_basic_mp.py:2,45` (`EBT`, `WorldState`, **`Any`**, **`Callable`**), `test_multiprocess.py:3,225,255` (`EBT`, **`re`**) | `ebt.py` behält kein einschränkendes `__all__` und re-exportiert explizit `import re as re` sowie `from typing import Callable as Callable` (PEP 484). Dadurch bleiben alle 4 Legacy-Tests unangetastet grün (0 F3-Kollision mit vorbestehenden Altlasten in `test_basic_mp.py`/`test_multiprocess.py`). |
| **`monkeypatch` auf `ebt`/`EBT`** | `0` direkte `monkeypatch.setattr`-Treffer auf `ebt.py` oder `EBT._*` | Keine versteckte Patch-Target-Abhängigkeit vorhanden. |
| **Multiprocessing-Pickling** | `ebt.py:271` (`functools.partial(self._process_single_task, ctx=self._build_context())`), `_ProcessResourceReference` im Rückgabe-Snapshot (`ebt.py:309`) | `_process_single_task` bleibt reguläre `@staticmethod def` auf `EBT`; `EBTContext` bleibt nativ in `ebt.py`; `_ProcessResourceReference` bleibt Top-Level-Dataclass (pickelbar) und über `ebt.py` re-exportiert. |

### 2.4 Styleguide-Gate- & Doku-Referenzen (`FUNCTION_LIMIT`, `MODULE_LIMIT`, `777`)

| Datei | Zeilen (`[FAKT]`) | Befund | Phase |
| :--- | :---: | :--- | :--- |
| [`../../../../../../tests/test_styleguide.py`](../../../../../../tests/test_styleguide.py) | `9–10`, `72` | `FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777`, `@pytest.mark.parametrize("size", [0, 12, 13])`. `ruff --isolated --select=E4,E7,E9,F` und `mypy` aktuell `0` Fehler; `13 passed`. | **`PHASE_RED`** |
| [`../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py`](../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py) | `21` | `SERVICE_MODULE_LINE_LIMIT: Final[int] = 500` — bereits identisch zum Zielwert `500`! | Unverändert (als Quervergleich in `M-E8`) |
| [`../../../../../dev/Style-Guide.md`](../../../../../dev/Style-Guide.md) | `31–32`, `72–76` | **Selbstwiderspruch:** Z. 32 nennt `777` (Richtwert `500`) und `12` Codezeilen; Z. 72 nennt `7–12` Zeilen; Z. 76 nennt `500` Zeilen als hartes Limit. | **`LIVING_DOCS`** |
| [`../../../../../dev/DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) | `108` (`PM8`) | Zitiert noch hart `FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777`. | **`LIVING_DOCS`** |
| [`../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md`](../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md) | `27–65` | Dokumentiert interne `EBT`-Methoden; kurzer Architektur-Hinweis auf die 3 privaten Hilfsmodule `_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py` sinnvoll. | **`LIVING_DOCS`** |
| `../../../../../../CHANGELOG.md` | `[Unreleased]` | Dokumentiert `ebt.py`-Modularisierung und kalibrierte Styleguide-Grenzen (`500`/`20`). | **`LIVING_DOCS`** |

---

## 3. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

### 3.1 Zuschnitt der `ebt.py`-Modularisierung

| Kriterium | **Option A:** 2 Submodule (`_ebt_validation.py` + `_ebt_evaluation.py`; `_Snapshot` bleibt in `ebt.py`) | **Option B (Standard-Empfehlung):** 3 kohärente private Submodule (`_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py`) | **Option C:** Umwandlung von `ebt.py` in ein Subpaket `src/qb_cubie/core/ebt/` |
| :--- | :--- | :--- | :--- |
| **Resultierende LOC in `ebt.py`** | ~`410–430` LOC (`70–90` LOC Puffer unter `500`) | **~`355–385` LOC (`115–145` LOC Puffer unter `500`, sicher `< 450`)** | ~`100` LOC `__init__.py` + ~`320` LOC `engine.py` |
| **Kohäsion & Import-Hygiene** | `ebt.py` behält `deepcopy`, `BaseProxy` und `types` nur für `_Snapshot`. | **Maximale SRP-Reinheit:** Jedes Submodul ist ein reiner, zyklenfreier *Pure Worker* ohne Rückimport auf `ebt.py`; `ebt.py` ist rein auf Orchestrierung fokussiert. | Hohe Kohäsion, aber unnötige Paket-Schachtelung für ein einzelnes Kernmodul. |
| **Pfad- & Doku-Stabilität** | Hoch (`ebt.py` bleibt Datei). | **Hoch:** `../../../../../../src/qb_cubie/core/ebt.py` bleibt am gewohnten Pfad; folgt exakt der bestehenden Konvention `core/_execution.py` & `core/_files.py`. | `[RISIKO]` Dateipfad `../../../../../../src/qb_cubie/core/ebt.py` verschwindet; bricht Pfadreferenzen in `RUN-5`, `RUN-6`, Guides und Tools. |
| **Vorbereitung `RUN-5` / `RUN-6`** | `RUN-5` sauber; `RUN-6` hat weniger Spielraum in `ebt.py`. | **Optimal:** `RUN-5` (`post.fs`) landet in `_ebt_evaluation.py` (~`235` LOC Puffer); `RUN-6` (`EBT.run()`) landet in `ebt.py` (~`135` LOC Puffer). | Überdimensioniert gegenüber `RUN-4`-Scope. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Knappes Restbudget in `ebt.py` bei künftigen Erweiterungen nach `RUN-6`. | `[RISIKO]` `_ProcessResourceReference` wandert nach `_ebt_snapshot.py` $\to$ Pickling-Pfad ändert sich von `qb_cubie.core.ebt` auf `qb_cubie.core._ebt_snapshot` (bei Top-Level-Klasse innerhalb derselben Session 100 % pickelbar, plus Re-Export in `ebt.py` für direkte Imports). | `[RISIKO]` Unnötiger Struktur-Churn entgegen minimal-invasiver `RUN-4`-Schranke. |

### 3.2 Kalibrierung von `../../../../../../tests/test_styleguide.py`

| Kriterium | **Option S-A:** `MODULE_LIMIT = 777` belassen, `FUNCTION_LIMIT = 15` | **Option S-B (Standard-Empfehlung):** `MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20` | **Option S-C:** AST-Komplexitätsmetrik (McCabe / Branch-Count) statt LOC-Limit |
| :--- | :--- | :--- | :--- |
| **Löst 500-vs.-777-Widerspruch?** | Nein (`Style-Guide.md` müsste auf `777` aufgeweicht werden, im Konflikt zu `SERVICE_MODULE_LINE_LIMIT = 500`). | **Ja, 100 % konsistent:** `test_styleguide.py`, `test_service_architecture_gate.py`, `Style-Guide.md` und `DEV-GUIDE_TGD-Workflow.md` sprechen exakt `500` LOC. | Verschiebt das Modulgrößen-Problem und bricht etablierte `body_lines`-Vertragstests. |
| **Löst Micro-Splitting (`E7`)?** | Teilweise (`15` Zeilen bleiben bei mehrzeiligen `STATE-GUARD`-Fehlermeldungen eng). | **Ja, pragmatisch:** `20` Body-Zeilen als hartes Gate (Richtwert `7–15` im Styleguide) vermeiden künstliche 2-Zeilen-Splits bei Guard-Clauses und Konstruktoren. | Erhöht Komplexität und Fehleranfälligkeit des Stil-Gates selbst (kein Mehrwert bei 63 Dateien). |
| **Bestandsverträglichkeit (`../../../../../../src`)** | 63/63 grün (auch ohne `ebt.py`-Split — schwaches RED-Signal!). | **`62/63` sofort grün; exakt `ebt.py` (`769 > 500`) in `PHASE_RED` deterministisch ROT $\to$ nach Split `63/63` GRÜN!** | Erfordert erst empirische Kalibrierung aller 914 Funktionen. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` `test_module_size` verhindert kein erneutes Anwachsen anderer Module auf 770 LOC. | `[RISIKO]` `reporter.py` (`479` LOC) hat noch `21` LOC Puffer — gewolltes Frühwarnsignal statt stiller Monolith-Bildung. | `[RISIKO]` Over-Engineering außerhalb des `RUN-4`-Scopes. |

**Standard-Wahl:** **Option B** (3 private Submodule) + **Option S-B** (`MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20`).

---

## 4. Konkretes Zieldesign (`Soll`-Spezifikation)

### 4.1 Ziel-Modulstruktur & strikt azyklischer Import-DAG (`../../../../../../src/qb_cubie/core`)

```text
src/qb_cubie/core/
├── ebt.py               (~360 LOC, hart < 450 LOC)  — EBTContext, EBT-Orchestrator, dünne Delegaten, PEP-484 Re-Exports
├── _ebt_snapshot.py     (~ 65 LOC, hart < 500 LOC)  — _ProcessResourceReference, _Snapshot, snapshot()
├── _ebt_validation.py   (~125 LOC, hart < 500 LOC)  — parse_state_config, validate_*, normalize_args/kwargs
└── _ebt_evaluation.py   (~265 LOC, hart < 500 LOC)  — evaluate_step, calculate_diffs, compare, evaluate_fs/arena, generate_diff, collect_topology

Strikter Import-DAG (0 Zyklen, 0 Rückimporte auf ebt.py):
  ebt.py ──▶ _ebt_snapshot.py    (nur stdlib: dataclasses, types, copy.deepcopy, multiprocessing.managers.BaseProxy, typing)
         ──▶ _ebt_validation.py  (nur stdlib: typing + .protocols.{Quantor, WorldState})
         ──▶ _ebt_evaluation.py  (nur stdlib: pathlib, re, time, types, typing + ._execution + ._files + .protocols)
```

### 4.2 Präzise Verantwortungs- und Symbol-Zuordnung

1. **`../../../../../../src/qb_cubie/core/_ebt_snapshot.py`** *(einzeiliger Modul-Docstring!)*:
   - `_ProcessResourceReference(resource_type: str, resource_id: str)` (`@dataclasses.dataclass(frozen=True)`)
   - `_Snapshot` (`__init__(self) -> None`, `copy(self, value: Any) -> Any`, `_collect(self, item: Any) -> None`, `_children(item: Any) -> Iterator[Any]`)
   - `snapshot(value: Any) -> Any`
   - *Re-Export in `ebt.py`:* `from ._ebt_snapshot import _ProcessResourceReference as _ProcessResourceReference, _Snapshot as _Snapshot, snapshot as _snapshot`

2. **`../../../../../../src/qb_cubie/core/_ebt_validation.py`** *(einzeiliger Modul-Docstring!)*:
   - `parse_state_config(raw_value: Any, field: str, default_quantor: Quantor) -> tuple[list[WorldState], Quantor]`
   - `validate_state_expects(states: list[WorldState], field: str, quantor: Quantor) -> None`
   - `parse_quantor_wrapper(wrapper: dict[str, Any], field: str) -> tuple[list[WorldState], Quantor]`
   - `validate_wrapper_keys(wrapper: dict[str, Any], field: str) -> None` *(darf unter `FUNCTION_LIMIT = 20` sauber mit den Bounds-Checks kombiniert bleiben oder `check_wrapper_key_bounds` als privaten Helfer führen — alle Fehlermeldungen `STATE-GUARD: ...` und Exception-Typen `TypeError`/`ValueError` bleiben zeichengenau identisch!)*
   - `validate_quantor(quantor: Any, field: str) -> Quantor`
   - `validate_states(states: Any, field: str, *, allow_none: bool = True) -> None`
   - `normalize_args(args_raw: Any) -> tuple[Any, ...]`
   - `normalize_kwargs(kwargs: Any) -> dict[str, Any]`

3. **`../../../../../../src/qb_cubie/core/_ebt_evaluation.py`** *(einzeiliger Modul-Docstring!)*:
   - **Step- & Diff-Aggregation** *(konsumiert reine Parameter statt `EBTContext`, daher `0` Import von `ebt.py`!)*:
     - `evaluate_step(pre_idx: int, t_step_start: float, pre_state: WorldState, post_state: WorldState, outcome: WorldState, *, target: Any, run_id: str, fs_ignores: Set[str], arena_ignores: Set[str]) -> EvaluationTrace`
     - `calculate_diffs(post: WorldState, outcome: WorldState, *, fs_ignores: Set[str], arena_ignores: Set[str]) -> dict[str, Any]`
     - `append_diff(diffs: dict[str, Any], key: str, val: Any) -> None`
     - `exception_diff`, `expected_exception_diff`, `return_diff`, `filesystem_diff`
   - **Arena- & Filesystem-Topologie** *(Vorbereitung für `RUN-5` `M5`)*:
     - `evaluate_arena(expected_arena: Any, outcome_arena: Optional[str], arena_ignores: Set[str]) -> Optional[dict[str, Any]]`
     - `arena_diff(host: Path, actual: Path, ignores: set[str]) -> dict[str, Any] | None`
     - `evaluate_fs(expected_fs: dict[str, Any], outcome_fs: Optional[str], fs_ignores: Set[str]) -> Optional[dict[str, Any]]` *(identische Signatur & Logik wie heute; `RUN-5` ergänzt hier das `post.fs`-Confinement ohne `ebt.py` anfassen zu müssen!)*
     - `filesystem_entry`, `compare_paths`, `generate_diff`, `modified_paths`, `collect_topology`
   - **Pattern- & Rückgabe-Vergleich**:
     - `evaluate_func`, `compare`, `compare_value`, `is_union`, `cmp_union`, `cmp_regex`, `cmp_call`, `cmp_nest`

4. **`../../../../../../src/qb_cubie/core/ebt.py`** *(Ziel: ~`360` LOC, hart `< 450` LOC)*:
   - Behält nativ: `EBTContext`, `EBT` (`__init__`, `run`, `pre`/`post`-Properties, `_configure_*`, `_initialize_results`, `_start_run`, `_arrange`, `_arrange_states`, `_normalized_states`, `_validate`, `_report`, `_build_context`, `_validate_singleprocess`, `_validate_multiprocess`, `_multiprocess_results`, `_process_single_task`, `_observe_task`, `_task_traces`, `_cleanup_arena`, `_evaluate_run`, `_execute_step`, `_invoke_target`, `_apply_captured`, `_evaluate_step_logic`, `_group_traces_by_step`, `_normalize_fs`).
   - Behält dünne Kompatibilitäts-Delegaten auf `EBT`:
     - Kontextfreie Pure-Worker per 1-Zeilen-`staticmethod(...)`-Bindung (erprobt mit `ruff`/`mypy`/`pylint` = Exit `0`): `_parse_state_config`, `_validate_state_expects`, `_parse_quantor_wrapper`, `_validate_wrapper_keys`, `_validate_quantor`, `_validate_states`, `_normalize_args`, `_normalize_kwargs`, `_append_diff`, `_exception_diff`, `_expected_exception_diff`, `_return_diff`, `_evaluate_arena`, `_evaluate_fs`, `_compare_paths`, `_evaluate_func`, `_compare`, `_generate_diff`, `_collect_topology`.
     - Kontext-Entpacker als kurze 3–6-Zeilen-`@staticmethod def`: `_evaluate_step(..., ctx: EBTContext)` und `_calculate_diffs(post, outcome, ctx: EBTContext)` (entpacken `ctx.target`, `ctx.run_id`, `ctx.fs_ignores`, `ctx.arena_ignores` in `_ebt_evaluation.*`).
   - Behält explizite PEP-484-Re-Exports (`import re as re`, `from typing import Callable as Callable`) und nutzt `WorldState` & `Any` regulär weiter — damit bleiben alle `from qb_cubie.core.ebt import *` und `from qb_cubie.core.ebt import WorldState`-Imports zu 100 % intakt.
   - **Keine Änderungen** an `../../../../../../src/qb_cubie/__init__.py` oder `src/qb_cubie/core/__init__.py` (`0` neue öffentliche API-Symbole).

### 4.3 Änderungen in `../../../../../../tests/test_styleguide.py` (`PHASE_RED`)

```text
FUNCTION_LIMIT = 20        # vormals 12 (pragmatisch kalibriert gemäß E7)
MODULE_LIMIT = 500         # vormals 777 (konsistent mit Style-Guide.md:76 & SERVICE_MODULE_LINE_LIMIT)

@pytest.mark.parametrize("kind", ["def", "async def"])
@pytest.mark.parametrize("size", [0, FUNCTION_LIMIT, FUNCTION_LIMIT + 1])
def test_body_counter(kind, size): ...
```

### 4.4 `LIVING_DOCS`-Synchronisationsplan (erst im Knoten `NODE_LIVING_DOCS`!)

- [`../../../../../dev/Style-Guide.md`](../../../../../dev/Style-Guide.md):
  - Zeile `31–32`: `maximal 500 physische Modulzeilen` (statt `777 ... (Zielrichtwert ... 500)`), `maximal 20 Codezeilen pro Funktionskörper` (statt `12`).
  - Zeile `72–76`: Abschnitt *„Maximal 7–15 Zeilen pro Funktion (Hartes Gate: 20 Zeilen)“* präzisieren (klar trennen zwischen gutem Richtwert und hartem `FUNCTION_LIMIT = 20`-Gate) und *„Maximal 300–500 Zeilen pro Modul“* konsistent auf das einheitliche harte Limit `500` stellen.
- [`../../../../../dev/DEV-GUIDE_TGD-Workflow.md`](../../../../../dev/DEV-GUIDE_TGD-Workflow.md#L108): In Zeile `108` (`PM8`) `FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777` auf `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500` aktualisieren.
- [`../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md`](../../../../../dev/core/DEV-GUIDE_2-1_EBT-Class.md): Kurzen Hinweis auf die interne Modularisierung (`_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py`) ohne funktionale Verhaltensänderung ergänzen.
- `../../../../../../CHANGELOG.md`: Eintrag im Abschnitt `[Unreleased]` ergänzen.

---

## 5. Falsifizierbare Kernhypothesen (`H1`–`H4`)

### `H1` — Verhaltensneutrale Entlastung von `ebt.py` unter `< 450` LOC
- **Beobachteter Ist-Befund (`[FAKT]`):** `../../../../../../src/qb_cubie/core/ebt.py` umfasst `769` LOC (`8` Zeilen unter `777`), mischt Orchestrierung, Snapshot-Isolation, Zustands-Validierung und Vergleichs-/Topologie-Logik.
- **Hypothese & Ziel-Skizze (`Soll`):** Durch Auslagerung der drei zustandslosen Blöcke in `_ebt_snapshot.py`, `_ebt_validation.py` und `_ebt_evaluation.py` sinkt `ebt.py` auf `< 450` LOC (~`360` LOC), während alle bestehenden EBT-, Arena-, Multiprocessing- und Meta-Tests unverändert grün durchlaufen.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Eine Auslagerung könnte durch entfernte Imports (`re`, `Callable`) Legacy-`import *`-Tests brechen, Zirkularimporte erzeugen oder Pickle-/Loky-Serialisierung (`EBTContext`, `_ProcessResourceReference`, `_process_single_task`) stören.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn nach dem Split `len(ebt.py.splitlines()) >= 450`, ein Submodul `ebt.py` importiert, ein bestehender Test (`pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`) oder `test_ebt_modularization_contract.py` fehlschlägt.

### `H2` — Einheitliches `MODULE_LIMIT = 500` ohne Altlasten-Regression
- **Beobachteter Ist-Befund (`[FAKT]`):** `62/63` Dateien unter `../../../../../../src` haben `<= 479` LOC; einzig `ebt.py` (`769`) überschreitet `500`; `test_service_architecture_gate.py:21` erzwingt bereits `500`.
- **Hypothese & Ziel-Skizze (`Soll`):** Das Festziehen von `MODULE_LIMIT = 500` in `../../../../../../tests/test_styleguide.py` schlägt in `PHASE_RED` **ausschließlich** auf `ebt.py` fehl und läuft in `PHASE_GREEN` über alle `66` Dateien unter `src/` (`63` + `3` neue Submodule) ohne Ausnahme grün.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Eine übersehene generierte oder verschachtelte Datei unter `../../../../../../src` überschreitet `500` LOC, oder eines der neuen `_ebt_*.py`-Module wächst über `500` LOC.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `pytest -q tests/test_styleguide.py::test_module_size` in `PHASE_RED` eine andere Datei als `ebt.py` meldet oder in `PHASE_GREEN` mit `Exit != 0` scheitert.

### `H3` — Pragmatisches `FUNCTION_LIMIT = 20` bewahrt Schutz gegen Monolith-Funktionen
- **Beobachteter Ist-Befund (`[FAKT]`):** `FUNCTION_LIMIT = 12` erzwingt nachweislich inhaltsleere 2- bis 6-Zeilen-Splits (`_compare`/`_compare_value`, `_validate_wrapper_keys`/`_check_wrapper_key_bounds`), während `test_body_counter` hart auf `[0, 12, 13]` parametrisiert ist.
- **Hypothese & Ziel-Skizze (`Soll`):** `FUNCTION_LIMIT = 20` mit dynamischer Gegenprobe `[0, FUNCTION_LIMIT, FUNCTION_LIMIT + 1]` akzeptiert lesbare Guard-/Dispatch-Funktionen bis 20 Body-Zeilen (inkl. 18-Zeilen-Positivprobe) und weist 21-Zeilen-Funktionen deterministisch ab.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein harter Schwellenwertvergleich könnte durch einen Off-by-one-Fehler (`>=` statt `>`) oder veraltete Testparameter (`12`/`13`) unbemerkt driften.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `len(body_lines(fn_20)) > FUNCTION_LIMIT`, `len(body_lines(fn_21)) <= FUNCTION_LIMIT` oder `FUNCTION_LIMIT != 20`.

### `H4` — Saubere Entkopplung zu `RUN-5` und `RUN-6` ohne Vorwegnahme
- **Beobachteter Ist-Befund (`[FAKT]`):** `RUN-5` härtet `post.fs` in `_evaluate_fs`; `RUN-6` schärft `EBT.run() -> RunTrace`, ersetzt den Default-Reporter-Singleton und ergänzt 6 Top-Level-Exports in `qb_cubie.__init__`.
- **Hypothese & Ziel-Skizze (`Soll`):** Der `RUN-4`-Split lässt `EBT.run()`-Signatur, Default-Reporter, `post.fs`-Verhalten und `qb_cubie.__all__` funktional 100 % unverändert, schafft aber `> 130` LOC Puffer in `ebt.py` und `> 230` LOC Puffer in `_ebt_evaluation.py` ohne Kollisions-Assertions gegen `RUN-5`/`RUN-6`.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein zu starrer Export-Snapshot (`set(qb_cubie.__all__) == ...`) oder vorweggenommene Verhaltensänderungen erzeugen Brüche im Bestand oder in `RUN-6`.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `EBT.run` seine Annotierung/Semantik ändert, `qb_cubie.__all__` gegenüber `HEAD d32097c6` abweicht oder `M-E5` geplante `RUN-6`-Exports verbietet.

---

## 6. Vier-Säulen-Meta-QA & Mutanten-Überlebens-Matrix

### 6.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)
- **Prüfung:** Ein reines `ebt.py < 450` LOC (`M-E1`) subsumiert **nicht** die Existenz sauberer Submodule (`M-E2`), die Zyklenfreiheit (`M-E3`) oder die Verhaltensparität (`M-E6`/`M-E7`) — ein Agent könnte sonst Code löschen oder nach `protocols.py` kippen. Umgekehrt subsumiert `test_module_size` (`<= 500`) nicht das strengere Zielbudget `ebt.py < 450` (`M-E1`). Daher werden Strukturbudget (`M-E1`), Submodul-Präsenz (`M-E2`), Azyklizität (`M-E3`), Funktions-Auslagerung (`M-E4`), API-Freeze (`M-E5`) und Laufzeit-Parität (`M-E6`/`M-E7`) als orthogonale Verträge geprüft.

### 6.2 Säule 2 — Prädikatenlogische Tautologien
- **Prüfung:** Keine `or`-verknüpften Ausweich-Assertions (z. B. `hasattr(EBT, "_generate_diff") or hasattr(_ebt_evaluation, "generate_diff")` wäre tautologisch schwach!). Jede Bedingung ist konjunktiv: Sowohl die Implementierung im Submodul (`M-E4`) **als auch** der kompatible Zugriff über `EBT._*` (`M-E6`) müssen gelten. Bei `M-E8` wird sowohl die Grenze `<= 20` (18- und 20-Zeilen-Positivprobe) als auch `> 20` (21-Zeilen-Negativprobe) strikt getrennt geprüft.

### 6.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)
- **Prüfung:**
  - Ein reiner Zyklen-Check (`M-E3`), der über `for p in core.glob("_ebt_*.py")` iteriert, wäre bei **0** vorhandenen Dateien (`PHASE_RED`!) ein klassischer **Vacuous Pass** (`0pos/Kneg`)! **Gegenmaßnahme:** `M-E3` verlangt explizit die nicht-leere Pflichtmenge `("_ebt_snapshot.py", "_ebt_validation.py", "_ebt_evaluation.py")` **und** prüft per AST, dass `ebt.py` alle drei tatsächlich importiert.
  - Ein bloßer Existenzcheck leerer Dateien (`touch _ebt_validation.py`) würde `M-E2` austricksen! **Gegenmaßnahme:** `M-E4` prüft per AST die definierten Funktions-/Klassensymbole in jedem der drei Submodule sowie die Abwesenheit duplizierter Komplett-Implementierungen in `ebt.py`.

### 6.4 Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-E1`–`M-E8` + `test_styleguide.py`)

Ziel-Testdateien für `PHASE_RED`:
1. **`../../../../../../tests/test_styleguide.py`** *(bestehend, Kalibrierung `FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, `test_body_counter` dynamisch)*
2. **`../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`** *(neu, automatisch `meta` + `fast` via `../../../../../../tests/conftest.py`)*

| Mutant-ID | Plausibler Defekt / Mutant im Produktivcode | Fangender Vertragstest | Erwartet in `PHASE_RED` | Erwartet in `PHASE_GREEN` |
| :-: | :--- | :--- | :-: | :-: |
| **`M-S0`** *(Gate)* | `ebt.py` oder ein anderes Modul unter `../../../../../../src` überschreitet `500` physische Zeilen (`769 > 500`). | `tests/test_styleguide.py::test_module_size` (`MODULE_LIMIT = 500`) | **RED** *(exakt `ebt.py: 769 > 500`)* | **GREEN** |
| **`M-E1`** | `ebt.py` wird nur knapp auf `480` LOC gekürzt statt unter das Zielbudget `< 450` LOC (zu wenig Puffer für `RUN-6`). | `test_ebt_me1_module_line_budget_under_450` | **RED** (`769 >= 450`) | **GREEN** (`~360 < 450`) |
| **`M-E2`** | Private Submodule `_ebt_snapshot.py`, `_ebt_validation.py`, `_ebt_evaluation.py` fehlen, sind leer oder überschreiten `500` LOC. | `test_ebt_me2_private_submodules_exist_within_budget` | **RED** *(Dateien fehlen)* | **GREEN** |
| **`M-E3`** | Ein Submodul importiert `ebt` / `qb_cubie.core.ebt` rückwärts (Zirkularimport), oder `ebt.py` bindet die 3 Submodule gar nicht ein. | `test_ebt_me3_acyclic_import_dag_no_back_imports` | **RED** *(Submodule/Imports fehlen)* | **GREEN** |
| **`M-E4`** | Leere Dummy-Submodule oder Copy-Paste-Duplikate ohne echte Auslagerung (`snapshot`/`_Snapshot`, `parse_state_config`/`normalize_args`, `evaluate_step`/`compare`/`evaluate_fs`/`generate_diff`). | `test_ebt_me4_submodules_own_core_responsibilities` | **RED** *(Symbole in Submodulen fehlen)* | **GREEN** |
| **`M-E5`** | Öffentliche API-Kontamination: `_ebt_*`-Module, `EBTContext` oder interne Helfer rutschen in `qb_cubie.__all__` / `qb_cubie.core.__all__`, oder `qb_cubie.EBT is not qb_cubie.core.ebt.EBT`. | `test_ebt_me5_public_api_remains_clean_and_run6_compatible` | **GREEN** *(Baseline-Schutz)* | **GREEN** |
| **`M-E6`** | Bruch der Rückwärtskompatibilität: `EBT._generate_diff`, `EBT._evaluate_fs`, `EBT._compare`, `EBT._parse_state_config`, `EBTContext` (inkl. Pickle & `__module__`), `_snapshot`/`_ProcessResourceReference` (inkl. Pickle) oder Legacy-`import *`-Symbole (`WorldState`, `Any`, `Callable`, `re`) gehen verloren oder weichen semantisch ab. | `test_ebt_me6_backward_compatibility_and_legacy_namespace` | **GREEN** *(Baseline-Schutz)* | **GREEN** |
| **`M-E7`** | Verhaltens-Regression beim Split: Singleprocess-, `TempFS`- (`pre.fs` + `post.fs`), `post.raises`-, Quantor-/Regex-/Union-/Callable- oder Multiprocessing-Läufe liefern abweichende `RunTrace`-/`diffs`-Ergebnisse oder verlieren Snapshot-Isolation. | `test_ebt_me7_end_to_end_behavior_and_multiprocessing_parity` | **GREEN** *(Baseline-Schutz)* | **GREEN** |
| **`M-E8`** | Stille Rückkehr zu `FUNCTION_LIMIT = 12` / `MODULE_LIMIT = 777` oder Divergenz zu `SERVICE_MODULE_LINE_LIMIT = 500`; Off-by-one im `body_lines`-Grenzverhalten (`18 <= 20`, `21 > 20`). | `test_ebt_me8_styleguide_limits_calibrated_and_consistent` | **GREEN** *(Kalibrierungs-Vertrag)* | **GREEN** |

> [!NOTE]
> **Präzise `PHASE_RED`-Übergabe-Regel (kein Fehlalarm!):** Da `tests/test_styleguide.py::test_module_size` selbst Teil der `RUN-4`-Verschärfung (`777 -> 500`) ist, sind in `PHASE_RED` deterministisch **genau 5 Tests ROT**: `tests/test_styleguide.py::test_module_size` sowie `M-E1`–`M-E4` in `../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`. Der gesamte übrige Bestand (inkl. `tests/tests_core/tests_ebt/`, `tests/tests_core/tests_multiprocessors/`, `tests/tests_core/tests_arenas/`, `tests/test_styleguide.py -k "not test_module_size"` und `M-E5`–`M-E8`) bleibt **100 % GRÜN**.

### 6.5 Gate-Kollisions- & Generalisierungsprobe

| Bestehendes Gate | Kollisionsprüfung (`[FAKT]`) | Vorsorge für `PHASE_RED` / `PHASE_GREEN` |
| :--- | :--- | :--- |
| **Meta-Gate 1** (`../../../../../../tests/tests_meta/test_gate_1.py`) | Verbietet `from src.qb_cubie...`. | Alle Imports in neuen Tests & Submodulen strikt kanonisch (`qb_cubie...` bzw. relativ `.protocols`). |
| **Meta-Gate 2** (`../../../../../../tests/tests_meta/test_gate_2.py`) | Flaggt `EBT(pre=[2+], post=[2+])` ohne `tags={"meta:cross-product-reason": ...}`. | In `M-E7` keine unbegründeten N×M-Kreuzprodukte schreiben (einzelne `pre` oder expliziter Reason-Tag). |
| **Meta-Gate 3** (`../../../../../../tests/tests_meta/test_gate_3.py`) | Flaggt einsame Negation (`post={"quantor": "all", ...}` nur mit `expect=False`). | In `M-E7` bei `post={"quantor": "all", ...}` stets mindestens einen positiven `WorldState(expect=True)` mitführen. |
| **`test_styleguide.py::test_docstrings`** | Prüft alle Module, Klassen und Funktionen unter `../../../../../../src` auf **exakt 1 Zeile** pro Docstring. | Alle drei neuen `_ebt_*.py`-Dateien nutzen strikt **einzeilige** Docstrings (kein mehrzeiliger Modul-/Funktions-Docstring!). |
| **`../../../../../../tests/test_lint.py` (`ruff`, `pylint`, `mypy`)** | Läuft mit `ruff --isolated --select=E4,E7,E9,F`, `pylint --enable=unreachable`, `mypy --warn-unreachable --check-untyped-defs`. | `_Snapshot.__init__` erhält `-> None` (beseitigt bestehende mypy-`annotation-unchecked`-Note); PEP-484-Re-Exports (`re as re`, `Callable as Callable`) & `staticmethod(...)`-Delegaten wurden vorab gegen alle 3 Tools mit Exit `0` verifiziert. |
| **`PHASE_RED` F3-Hygiene** | `ruff check` + `MYPYPATH=src mypy` auf allen geänderten Testdateien. | Legacy-Tests (`test_basic_mp.py`, `test_multiprocess.py` mit 10 Ruff-/4 MyPy-Altlasten) werden **nicht** geändert; nur `../../../../../../tests/test_styleguide.py` und die neue, streng typisierte `tests/tests_meta/test_ebt_modularization_contract.py` werden angefasst. |
| **Vorwärts-Kompatibilität `RUN-5` & `RUN-6`** | `RUN-5` ergänzt `post.fs`-Confinement in `evaluate_fs`; `RUN-6` schärft `EBT.run() -> RunTrace` & ergänzt 6 Top-Level-Exports. | `M-E6`/`M-E7` nutzen ausschließlich saubere relative `post.fs`-Keys (`"out.txt"`); `M-E5` friert kein exaktes `qb_cubie.__all__`-Set ein. |

---

## 7. Entscheidungsmatrix (`E1`–`E7`) für *Consent-by-Exception*

Im Folge-`RUN` genügt **`EMPFEHLUNGEN: ALLE`** (plus eventuelle explizite Ausnahmen):

| ID | Gestaltungsfrage | **Standard-Empfehlung** | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Modul-Zuschnitt von `../../../../../../src/qb_cubie/core/ebt.py`** | **Option B:** Verhaltensneutraler Split in **3 private Submodule** (`_ebt_snapshot.py` ~65 LOC, `_ebt_validation.py` ~125 LOC, `_ebt_evaluation.py` ~265 LOC); `ebt.py` schrumpft auf ~`360` LOC (`< 450` LOC) bei strikt azyklischem DAG (`0` Rückimporte auf `ebt.py`). | Bei 2 Submodulen bleibt `ebt.py` bei ~`420` LOC mit knapperem Puffer; ein `core/ebt/`-Subpaket bricht Dateipfad-Referenzen in `RUN-5`/`RUN-6`/Doku. |
| **`E2`** | **Verbleib von `EBTContext` & Kompatibilitäts-Delegaten** | **`EBTContext` bleibt nativ in `ebt.py`** (`__module__ == "qb_cubie.core.ebt"` für Pickle-Identität); `_ebt_evaluation.py` konsumiert `target`/`run_id`/`fs_ignores`/`arena_ignores` direkt als Pure-Worker-Parameter; `ebt.py` behält dünne `staticmethod(...)`-Delegaten (inkl. `EBT._generate_diff`, `EBT._evaluate_fs`, `EBT._compare`, `EBT._parse_state_config`) sowie 3–6-Zeilen-Wrapper für `_evaluate_step`/`_calculate_diffs`. | Wegfall von `EBT._generate_diff` bricht `test_ci_platform_stage2.py:283`; Import von `EBTContext` aus `ebt.py` in `_ebt_evaluation.py` erzeugt einen Zirkularimport. |
| **`E3`** | **Rückwärtskompatibilität für Legacy-`import *`-Tests (`re`, `Callable`, `WorldState`)** | **PEP-484-Re-Exports in `ebt.py`** (`import re as re`, `from typing import Callable as Callable`, plus regulär genutzte `WorldState`, `Any`, `EBT`, `EBTContext`, kein einschränkendes `__all__`) — bestehende Legacy-Dateien `test_basic_mp.py` und `test_multiprocess.py` bleiben unberührt. | Entfernen von `re`/`Callable` aus `ebt.py` bricht `test_multiprocess.py:225,255` (`NameError`) und `test_basic_mp.py:45`; Ändern der Alt-Tests zieht 10 Ruff-/4 MyPy-Altlasten in die F3-Prüfung. |
| **`E4`** | **Kalibrierung von `MODULE_LIMIT` in `../../../../../../tests/test_styleguide.py`** | **Option S-B:** **`MODULE_LIMIT = 500`** (von `777` auf `500`), identisch zu `Style-Guide.md:76` und `test_service_architecture_gate.py:21`. | Belassen von `777` erhält den Doku-Widerspruch und verhindert, dass `test_module_size` als echtes `PHASE_RED`-Gate gegen `M7` greift. |
| **`E5`** | **Kalibrierung von `FUNCTION_LIMIT` in `../../../../../../tests/test_styleguide.py`** | **Option S-B:** **`FUNCTION_LIMIT = 20`** (von `12` auf `20` gemäß `E7`-Korridor `15–20`) + selbstkalibrierte Gegenprobe `[0, FUNCTION_LIMIT, FUNCTION_LIMIT + 1]` in `test_body_counter`; im `Style-Guide.md` Richtwert `7–15` Zeilen vs. hartes Gate `20` Zeilen dokumentieren. | `12` erzwingt weiter künstliches Micro-Splitting; `15` kippt weiterhin bei mehrzeiligen `STATE-GUARD`-Fehlermeldungen. |
| **`E6`** | **Prüfumfang der neuen Vertrags-Suite (`PHASE_RED`)** | Neue Datei **`../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`** mit **`M-E1`–`M-E4`** (deterministisch **ROT** in `PHASE_RED` neben `test_styleguide.py::test_module_size`) und **`M-E5`–`M-E8`** (Baseline-/Paritäts-/Kalibrierungs-Schutz, **GRÜN** in `PHASE_RED` & `PHASE_GREEN`, vorwärtskompatibel zu `RUN-5` und `RUN-6`). | Ohne Anti-Dummy-Check (`M-E4`) und Azyklizitäts-Check (`M-E3`) könnten leere Stub-Dateien oder zirkuläre Imports `M-E1`/`M-E2` unterlaufen; ein starres `__all__`-Snapshot-Set würde `RUN-6` brechen. |
| **`E7`** | **Strikte Ziel-Dateiliste je TGD-Knoten** | **`PHASE_RED`:** ausschließlich `../../../../../../tests/test_styleguide.py` und `tests/tests_meta/test_ebt_modularization_contract.py`. **`PHASE_GREEN`:** ausschließlich `src/qb_cubie/core/ebt.py` und die 3 neuen privaten Module `src/qb_cubie/core/{_ebt_snapshot,_ebt_validation,_ebt_evaluation}.py` (`0` Diff in `tests/`, `docs/`, `__init__.py`). **`LIVING_DOCS`:** ausschließlich `docs/dev/Style-Guide.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/core/DEV-GUIDE_2-1_EBT-Class.md` und `CHANGELOG.md`. | Vermischung verletzt atomare Knoten-Commits (`E10`, `PM1`, `PM3`). |

---

## 8. Verifikations- & Stichproben-Tabelle

| Prüfschritt | Kommando / Primärquelle | Ergebnis (`[FAKT]`) |
| :--- | :--- | :--- |
| **Pre-Flight-Triage** | `git status --short && git log -n 3 --oneline` | `HEAD = d32097c6` (`chore(tgd): archive resolved GREEN_AUDIT for RUN-004 RUN-3 (E5a)`); nur `../../../../runs` untracked (`0` Klasse-3-Altlasten). |
| **LOC-Vermessung `../../../../../../src`** | Python-AST-/LOC-Scan über alle `.py`-Dateien unter `../../../../../../src` | Exakt `63` Dateien (`914` Funktionen, max `12` Body-Zeilen); einzige Datei `> 500` LOC ist `ebt.py` (`769` LOC); Platz 2: `reporter.py` (`479` LOC), `pyvenv.py` (`456` LOC), `doc_frame_rules.py` (`402` LOC). |
| **Import- & Privatmethoden-Audit** | AST-/Regex-Suche nach allen `60` privaten `ebt.py`-Symbolen und allen `ebt`-Imports in `../../../../../../src` & `tests/` | Direkter Privat-Aufruf: `EBT._generate_diff` (`test_ci_platform_stage2.py:283`); `0` `monkeypatch`-Treffer auf `ebt.py`; 4 `import *`-Dateien mit transitivem Bedarf an `EBT`, `WorldState`, `Any`, `Callable`, `re` identifiziert. |
| **Baseline & Linter-Proben** | `.venv/bin/python -m pytest -q tests/test_styleguide.py` · `.venv/bin/ruff check --isolated --select=E4,E7,E9,F src/ tests/test_styleguide.py` · isolierte Probe für `staticmethod(...)` & `import re as re` gegen `ruff`/`mypy`/`pylint` | `test_styleguide.py`: `13 passed in 1.40s`; isoliertes `ruff`: `All checks passed!`; `staticmethod(...)` + PEP-484-Re-Exports bestehen `ruff --isolated --select=E4,E7,E9,F`, `mypy --warn-unreachable --check-untyped-defs` und `pylint --enable=unreachable` mit Exit `0`. |
| **Gate- & Folge-Run-Abgleich** | Direktlektüre `tests/tests_core/tests_services/test_service_architecture_gate.py:21`, `tests/tests_meta/test_gate_{1,2,3}.py`, `RUN-5.md`, `RUN-6.md` | `SERVICE_MODULE_LINE_LIMIT = 500` bestätigt; Kollisionsregeln für Meta-Gates 1–3, `RUN-5` (`post.fs`) und `RUN-6` (6 neue Top-Level-Exports) abgesichert. |
| **Berichts-Abnahme (`HYPOTHESIS_RUN-4.md`)** | `.venv/bin/python -m qb_cubie docframe update` (2×), `docframe check --format text`, `docensurance check --format text`, `git status --short` | `docframe update` (2×): `Updated 0 file(s); all frames up to date.`; `docframe check`: `OK` (Exit `0`); `docensurance check`: `OK` (Exit `0`); `git status --short`: nur `../../../../runs` untracked (`0` produktive Diffs). |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[RUN-4 Ticket](RUN-4.md) • [RUN-004 Serie](../RUN-004.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [Knoten `NODE_HYPOTHESIS`](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Styleguide](../../../../../dev/Style-Guide.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [src/qb_cubie/core/ebt.py](../../../../../../src/qb_cubie/core/ebt.py) • [tests/test_styleguide.py](../../../../../../tests/test_styleguide.py)
<!-- /qb:frame -->
