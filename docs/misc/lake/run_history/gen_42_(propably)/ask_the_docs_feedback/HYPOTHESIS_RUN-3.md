<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothesen: `RUN-3` — `RBT`-Rückgabewert (`ReviewTrace`) & `JsonReporter`-Parität

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 03. Dezember 2026, ~02:15 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/dev/Style-Guide.md`, `docs/misc/runs/ask_the_docs_feedback/RUN-3.md`, `docs/misc/runs/RUN-001.md`, `src/qb_cubie/core/rbt.py`, `src/qb_cubie/core/protocols.py`, `src/qb_cubie/core/reporter.py`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/core/_execution.py`, `src/qb_cubie/core/service_core/reporting.py`, `src/qb_cubie/core/__init__.py`, `src/qb_cubie/__init__.py`, `tests/tests_core/test_tags_contract.py`, `tests/tests_core/test_rbt_reporter.py`, `tests/tests_core/test_headless_reviewer.py`, `tests/tests_core/test_human_reviewer_fresh_decision.py`, `tests/tests_core/test_rbt_demo.py`, `tests/tests_core/test_offline_core.py`, `tests/tests_core/tests_ebt/test_ebt_persistent_reports.py`, `tests/tests_core/tests_service_core/test_reporting.py`, `tests/test_styleguide.py`, `docs/core/GUIDE_RBT-Usage-Pattern.md`, `docs/dev/core/DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md`, `docs/dev/core/DEV-GUIDE_1-1_RBT-Classes.md`, `docs/core/GUIDE_Contract-Semantics.md`, `docs/services/GUIDE_Service-Core.md`, `docs/GUIDE_Quality-Assurance.md`
- **Stand:** qb-cubie (`v0.1.4`, Branch `main`, Commit `d8253f19`)
- **Git-Log:** `d8253f19` ("docs(linters): sync MyPy options, default excludes, and Ruff adapter guides (RUN-2)")

---

```text
commit d8253f19188069b89e1465f3e6cecb34394ae671 (HEAD -> main)
Author: Chronuid <Dominickwirzba@gmail.com>
Date:   Thu Dec 3 02:01:57 2026 +0100

    docs(linters): sync MyPy options, default excludes, and Ruff adapter guides (RUN-2)

Knoten-Modus:  Modus A — Pre-Red-Entwurf (NODE_HYPOTHESIS vor NODE_PHASE_RED)
Run-Auftrag:   docs/misc/runs/ask_the_docs_feedback/RUN-3.md (Vektor 4 aus RUN-001.md)
Schreibgrenze: Ausschließlich docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-3.md
               (0 Änderungen an src/, tests/ und produktiven docs/).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

**Scope & Modus:** Rein konzeptioneller **Modus-A-Entwurf (`Pre-Red`)** gemäß [`NODE_HYPOTHESIS.md`](../../../../../tgd/NODE_HYPOTHESIS.md) für [`RUN-3.md`](RUN-3.md) (Vektor 4: `RBT`-Rückgabewert & `JsonReporter`-Parität). Produktivcode (`../../../../../../src`), Test-Suite (`tests/`) und bestehende Handbücher blieben unverändert (`0` Diff).

**Fünf Kernbefunde & Standard-Empfehlungen (`EMPFEHLUNGEN: ALLE`):**

1. **`[ABWEICHUNG]` Fehlende Trace- & Persistenz-Parität zwischen `EBT` und `RBT`:** `EBT.run()` liefert ein typisiertes `RunTrace` (`ebt.run_trace`), das direkt oder verzögert über `JsonReporter` als atomares `schema_version: 1`-JSON persistiert werden kann. `RBT.run()` (`rbt.py:50`) liefert dagegen weiterhin `None`, besitzt kein öffentliches `review_trace`-Attribut, und `JsonReporter.report()` (`reporter.py:291-300`) weist jedes RBT-Ergebnis mit `TypeError` ab. *Empirischer Befund:* `ConsoleReporter` und `CompositeReporter` existieren im Bestand nicht (`reporter.py` enthält ausschließlich `PytestReporter` und `JsonReporter`).
2. **`[BLOCKER-PRÄVENTION]` Bestehende Identitäts- & Gleichheitsverträge erzwingen saubere Trennung zwischen `ReviewData` und `ReviewTrace`:** Sechs aktive Bestandsprüfungen in `test_rbt_reporter.py` (`Z. 54, 78, 134`), `test_headless_reviewer.py` (`Z. 206, 223, 227`), `test_human_reviewer_fresh_decision.py` (`Z. 131, 138`) und `test_tags_contract.py` (`Z. 694, 709, 711, 747`) prüfen strikt `reporter.results[0] is result`, `rbt._result is result` sowie `ReviewData`-Gleichheit. Eine Erweiterung von `ReviewData` um Audit-Felder oder ein pauschaler Wechsel des an Legacy-Reporter übergebenen Objekts würde diese Verträge brechen.
3. **Empfohlenes Makro-Konzept (Konzept B — `ReviewTrace` + explizites `ReviewTraceReporter`-Opt-in):**
   - Neue Dataclass **`ReviewTrace`** (`run_id`, `check`, `target`, `reviewer_name`, `passed`, `report`, `tags`, `duration`) + `@runtime_checkable` Protokoll **`ReviewTraceReporter`** (`@property def accepts_review_trace(self) -> bool` + `report(self, trace: ReviewTrace, /)`) als SSOT in `../../../../../../src/qb_cubie/core/protocols.py` (Re-Export von `ReviewTrace` und `ReviewTraceReporter` in `qb_cubie.core` und `qb_cubie`).
   - `RBT.run() -> ReviewTrace` pflegt `self.review_trace: Optional[ReviewTrace]` (analog zu `EBT.run_trace`), liefert den typisierten `ReviewTrace` zurück, erhält `self._result` (`ReviewData`) identisch und leitet im `_report()`-Dispatch an `ReviewTraceReporter` (`accepts_review_trace is True`, inkl. `JsonReporter`) den vollständigen `ReviewTrace` weiter, an bestehende `Reporter[ReviewData]` (inkl. `PytestReporter` & Custom-Reporter) hingegen weiterhin das unveränderte `ReviewData`-Objekt. `PytestReporter.report(...)` akzeptiert zusätzlich `ReviewTrace` direkt für verzögerte CI-Assertions.
   - `JsonReporter` setzt `accepts_review_trace: ClassVar[bool] = True` und persistiert sowohl `ReviewTrace` als auch standalone `ReviewData` atomar (`atomic_write_text`) im stabilen `schema_version: 1`-Format mit Diskriminator `"kind": "review"` und JSON-sicherer `_data(...)`-Serialisierung für `tags` und `report` — bei 100 % unveränderten Schemata für `RunTrace` und `ServiceReportProtocol`.
4. **Exakte Bestands-Inventur zu `RBT.run() is None` (`E4`):** Einzige Stelle im gesamten Repository ist die in `RUN-1` bewusst als Platzhalter angelegte Schranke `test_m10_rbt_run_returns_none_scope_boundary` in `tests/tests_core/test_tags_contract.py:922-947`. Alle übrigen RBT-, Reporter-, EBT- und Service-Tests bleiben zu 100 % unverändert grün.
5. **`Style-Guide`- & `MyPy`-Sicherheit (`E5`):** Alle Zielmodule haben ausreichend Zeilenbudget (`protocols.py` `389/777`, `rbt.py` `197/777`, `reporter.py` `429/777`); kritische Engpässe liegen ausschließlich bei der `FUNCTION_LIMIT = 12`-Grenze (`RBT._report` `9/12`, `PytestReporter.report` `11/12`, `JsonReporter.report` `8/12`) und bei `mypy --warn-unreachable`. Beide werden durch vorgeplante Hilfsfunktionen (`<= 10` Body-Zeilen) und `Any`-Guard-Parameter vollständig entschärft.

---

## 1. Empirische Ist-Vermessung ($Q_{\text{Ist}}$ vs. $Q_{\text{Soll}}$)

### 1.1 Vermessener Ist-Zustand im Quellcode ($Q_{\text{Ist}}$)

| Datei & Symbol | Zeilen / Funktionsbudget | Realer Ist-Befund ($Q_{\text{Ist}}$) | Befund-Typ |
| :--- | :--- | :--- | :--- |
| [`../../../../../../src/qb_cubie/core/rbt.py`](../../../../../../src/qb_cubie/core/rbt.py#L29-L88) (`RBT`) | `197` Zeilen (`580` frei bis `777`); `__init__`: `7/12`, `run`: `4/12`, `_arrange`: `2/12`, `_review`: `1/12`, `_report`: `9/12`; Max: `_build_widgets` `10/12` | `RBT.__init__(check: str, target: Optional[Any] = None, reviewer: Optional[Reviewer] = None, tags: TagMetadata = None, reporter: Reporter[ReviewData] \| None = _DEFAULT_REPORTER)`. `RBT.run() -> None` ruft `_arrange()`, `_review()`, `_report()` ohne Laufzeitmessung, ohne `run_id`, ohne `review_trace` und ohne Rückgabewert. `_report()` validiert/propagiert `tags` (Reviewer-Vorrang) und ruft `self.reporter.report(self._result)` auf. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/protocols.py`](../../../../../../src/qb_cubie/core/protocols.py#L55-L71) (`ReviewData`, `Reviewer`) | `389` Zeilen (`388` frei bis `777`, `111` bis `500`); Max: `validate_tags` `10/12` | `@dataclass class ReviewData(passed: bool, report: Dict[str, Any] = field(default_factory=dict), tags: TagMetadata = None)` mit `__post_init__` (`validate_tags`). Kein `ReviewTrace` und kein `ReviewTraceReporter`-Protokoll vorhanden. `RunTrace` (`Z. 220-231`) definiert das EBT-Pendant (`run_id`, `target`, `expect`, `arena`, `traces`, `evaluation`, `duration`, `pre_quantor`, `post_quantor`). `Reporter[ResultT]` (`Z. 259-264`) ist generisches Protokoll mit positional-only `report(self, trace: ResultT, /) -> None`. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/reporter.py`](../../../../../../src/qb_cubie/core/reporter.py#L38-L112) (`PytestReporter`) | `429` Zeilen (`348` frei bis `777`, `71` bis `500`); `report`: `11/12`, `_generate_review_report`: `6/12`; Max: `_format_trace_details` / `_section_details` `12/12` | `report(self, trace: RunTrace \| ReviewData \| ServiceReportProtocol) -> None`. Verzweigt nur auf `isinstance(trace, ReviewData)` $\to$ `_generate_review_report(trace)` (`--- Report ---`, optional `Tags: ...`, `- k: v`), sonst `not isinstance(trace, RunTrace)` $\to$ Service-Pfad (`diagnostics`), sonst `RunTrace`. Würde ein `ReviewTrace` im Bestand fälschlich in den `ServiceReportProtocol`-Pfad leiten (`AttributeError: diagnostics`). | `[ABWEICHUNG]` / `[RISIKO]` |
| [`../../../../../../src/qb_cubie/core/reporter.py`](../../../../../../src/qb_cubie/core/reporter.py#L281-L429) (`JsonReporter`) | `report`: `8/12`, `_document`: `7/12`, `_write`: `1/12`, `_data`: `10/12`, `_data_content`: `5/12` | Einziger weiterer Reporter in `reporter.py` (**kein** `ConsoleReporter` und **kein** `CompositeReporter` vorhanden). `report(self, trace: RunTrace \| ServiceReportProtocol, /) -> None` wirft für `ReviewData` und jedes RBT-Objekt `TypeError("JsonReporter requires a RunTrace or ServiceReportProtocol.")`. Schreibt atomar via `atomic_write_text(self.path, payload, encoding="utf-8", newline="\n")` mit `json.dumps(document, ensure_ascii=True, allow_nan=False, indent=2) + "\n"`. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py#L114-L128) (`EBT.run`, `run_trace`) | `769` Zeilen (`8` frei bis `777`) | Referenz-Muster: `self.run_trace: RunTrace \| None = None` wird in `_start_run()` vor jedem Lauf zurückgesetzt (`_run_id = f"cubie_run_{self.custom_id}_{uuid.uuid4().hex}"`, `time.perf_counter()`), in `_evaluate_run()` vor dem Reporter-Aufruf erzeugt (bleibt auch nach `AssertionError` inspizierbar) und von `run()` zurückgegeben. In `RUN-3` bleibt `ebt.py` unverändert. | `[BELEG]` |
| [`../../../../../../src/qb_cubie/core/service_core/reporting.py`](../../../../../../src/qb_cubie/core/service_core/reporting.py#L14-L80) (`ServiceReport`, `report_to_dict`) | `86` Zeilen | Referenz für `STATE-GUARD`s (`type(passed) is not bool` $\to$ `TypeError`, `validate_non_empty_str`) und `schema_version: 1`-JSON (`service`, `target`, `passed`, `files_checked`, `changed_files`, `diagnostics`, `metadata`). Bleibt unverändert. | `[BELEG]` |
| [`../../../../../../src/qb_cubie/core/__init__.py`](../../../../../../src/qb_cubie/core/__init__.py#L1-L62) & [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py#L1-L59) | `62` / `59` Zeilen | Re-exportieren `TagMetadata`, `JsonReporter`, `PytestReporter`, `WorldState`, `UNSPECIFIED`, `ExceptionExpectation`, `EBT`, `rbt`, `protocols`, `reporter`. Noch kein `ReviewTrace` oder `ReviewTraceReporter`. | `[HINWEIS]` |

### 1.2 Vollständige Test-Inventur zu `RBT`, `ReviewData` und `JsonReporter`

| Testdatei & Stelle | Geprüfter Vertrag im Bestand | Auswirkung in `RUN-3` |
| :--- | :--- | :--- |
| [`../../../../../../tests/tests_core/test_tags_contract.py`](../../../../../../tests/tests_core/test_tags_contract.py#L922-L947) (`test_m10_rbt_run_returns_none_scope_boundary`) | **Einziger Test im gesamten Repository**, der `assert run_fn() is None` auf `RBT.run()` prüft (expliziter `RUN-1`-Platzhalter: *"M10: RUN-3 scope guard"*). | **Muss in `NODE_PHASE_RED` abgelöst werden** (`E4`). |
| [`../../../../../../tests/tests_core/test_tags_contract.py`](../../../../../../tests/tests_core/test_tags_contract.py#L545-L920) (`M6`, `M8`, `M9`) | Prüft `reporter.results[0] is result`, `rbt._result is result`, `reporter.results[0] == ReviewData(True, {"text": "Clean"})`, Reviewer-Vorrang für `tags`, exakte `PytestReporter`-Ausgabe (`--- Report ---` + `Tags: ...`) inkl. `python -O`. | Bleibt **100 % unverändert grün** (durch `E1` + `E2`). |
| [`../../../../../../tests/tests_core/test_rbt_reporter.py`](../../../../../../tests/tests_core/test_rbt_reporter.py#L43-L291) | Prüft `rbt._result is result`, `reporter.results[0] is result` (`RecordingReporter`), `received[0] is result` (`FailingReporter`), `RuntimeError("...review phase yielded no result")` bei fehlendem Review-Ergebnis sowie `python -O/-OO`. | Bleibt **100 % unverändert grün** (durch `E2`). |
| [`../../../../../../tests/tests_core/test_headless_reviewer.py`](../../../../../../tests/tests_core/test_headless_reviewer.py#L199-L228) | Prüft `test._result == ReviewData(True)` sowie `results == [ReviewData(passed=answer)]` und `results[0] is test._result` bei `RecordingReporter`. | Bleibt **100 % unverändert grün** (durch `E1` + `E2`). |
| [`../../../../../../tests/tests_core/test_human_reviewer_fresh_decision.py`](../../../../../../tests/tests_core/test_human_reviewer_fresh_decision.py#L122-L139) | Prüft `first == ReviewData(True, {"text": "Approved version one"})` und `case._result == ReviewData(False)` über wiederholte Läufe. | Bleibt **100 % unverändert grün** (durch `E1`). |
| [`../../../../../../tests/tests_core/test_offline_core.py`](../../../../../../tests/tests_core/test_offline_core.py#L232-L250), [`test_rbt_demo.py`](../../../../../../tests/tests_core/test_rbt_demo.py#L1-L8), [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py#L60-L72), [`../../../../../../tests/wheel/tk_contract.py`](../../../../../../tests/wheel/tk_contract.py#L50-L53) | Rufen `RBT(...).run()` auf, ignorieren Rückgabewert oder prüfen `received[0].report` / `review._result == ReviewData(decision)`. | Bleiben **100 % unverändert grün**. |
| [`../../../../../../tests/tests_core/tests_ebt/test_ebt_persistent_reports.py`](../../../../../../tests/tests_core/tests_ebt/test_ebt_persistent_reports.py#L1-L235) | Referenzvertrag für `JsonReporter` mit `RunTrace`: `schema_version == 1`, verzögertes Reporting, `python -I`-Subprozess-Lesbarkeit, Zyklen/Objekte, atomarer Ersatz (`os.replace`), Multi-Run-Stabilität. | Bleibt **100 % unverändert grün** (Vertragsvorlage für `M7`–`M10`). |
| [`../../../../../../tests/tests_core/tests_service_core/test_reporting.py`](../../../../../../tests/tests_core/tests_service_core/test_reporting.py#L258-L331) | Prüft `JsonReporter` für `ServiceReport`, `DocReport`, `DocFrameReport` (`schema_version == 1`) und `TypeError` bei unbekannten Objekten (`123`, `object()`). | Bleibt **100 % unverändert grün**. |

### 1.3 Baseline-Prüfung (lesend verifiziert)

- `git status --short`: ausschließlich `?? docs/misc/runs/ask_the_docs_feedback/` (Klasse-1/2-Laufartefakte; `../../../../../../src`, `tests/`, produktive `docs/` sauber mit `0` Diff).
- `git log -n 1 --oneline`: `d8253f19 (HEAD -> main) docs(linters): sync MyPy options, default excludes, and Ruff adapter guides (RUN-2)`.
- `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie`: `Success: no issues found in 57 source files` (Exit-Code `0`).

### 1.4 Soll-Zustand ($Q_{\text{Soll}}$) und Scope-Schranke

- **In-Scope (`RUN-3`):**
  1. Typisierte Dataclass `ReviewTrace` + Protokoll `ReviewTraceReporter` in `../../../../../../src/qb_cubie/core/protocols.py` (öffentlich re-exportiert in `qb_cubie.core` und `qb_cubie`).
  2. `RBT.run() -> ReviewTrace` mit `rbt.review_trace: Optional[ReviewTrace]`, Laufzeitmessung, eindeutiger `run_id`, voller Rückwärtskompatibilität für `Reporter[ReviewData]` und vollem Trace-Dispatch für `ReviewTraceReporter` (`JsonReporter` & eigene Trace-Reporter).
  3. `PytestReporter.report(...)` unterstützt zusätzlich direkt übergebene `ReviewTrace`-Objekte (inkl. `python -O`-Resilienz).
  4. `JsonReporter` unterstützt neben `RunTrace` und `ServiceReportProtocol` auch `ReviewTrace` und standalone `ReviewData` als atomares `schema_version: 1`-JSON (`kind: "review"`) mit JSON-sicherer Serialisierung beliebiger `report`-/`tags`-Werte und `STATE-GUARD`s.
  5. Vollständige Verträglichkeit mit `test_styleguide.py`, `test_lint.py` (`ruff`, `pylint`, `mypy --warn-unreachable`) sowie anschließender Doku-Sync in `NODE_LIVING_DOCS`.
- **Out-of-Scope:** `RBT.tags`-Basis-Harmonisierung (`RUN-1`, abgeschlossen), Linter-Adapter (`RUN-2`, abgeschlossen), Built-in Meta-Gate-Regeln (`RUN-4`), 2D-Suite-Layering-Doku in `GUIDE_Quality-Assurance.md` (`RUN-5`), neue Reporter-Klassen (`ConsoleReporter`/`CompositeReporter`), Änderungen am `Reviewer.review(...)`-Protokoll oder an `RunTrace`/`ServiceReportProtocol`-JSON-Schemas.

---

## 2. Konkurrierende Makro-Konzepte (A vs. B vs. C)

| Dimension | Konzept A: Minimal-Eingriff (`ReviewData` direkt) | **Konzept B: Ausgewogene System-Lösung (`ReviewTrace` + `ReviewTraceReporter`, EMPFOHLEN)** | Konzept C: Harter Umbruch (`ReviewTrace` für alle Reporter) |
| :--- | :--- | :--- | :--- |
| **Rückgabewert `RBT.run()`** | Gibt `self._result` (`ReviewData`) zurück | Gibt dediziertes **`ReviewTrace`** (`run_id`, `check`, `target`, `reviewer_name`, `passed`, `report`, `tags`, `duration`) zurück + `rbt.review_trace` | Gibt `ReviewTrace` zurück + `rbt.review_trace` |
| **Audit-Kontext (`target`, `check`, `reviewer_name`)** | `[RISIKO]` Fehlt komplett bei verzögertem `JsonReporter(path).report(result)` — oder muss auf `ReviewData` mutiert werden, was `ReviewData`-Gleichheit in 3 Bestands-Testdateien bricht! | Vollständig und unveränderlich gegen `RBT`-Folgeläufe isoliert in `ReviewTrace` gekapselt; `ReviewData` bleibt reiner `Reviewer`-Vertrag | Vollständig in `ReviewTrace` |
| **Rückwärtskompatibilität bestehender `Reporter[ReviewData]`** | 100 % erhalten | **100 % erhalten:** `Reporter[ReviewData]` erhält weiterhin `self._result` per Identität; `ReviewTraceReporter` (`accepts_review_trace = True`, inkl. `JsonReporter`) erhält `self.review_trace` | `[BLOCKER]` Bricht 6 bestehende Identitäts-/Gleichheitstests (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_tags_contract.py` `M6`/`M8`) und alle externen `Reporter[ReviewData]` |
| **Statische Typsicherheit (`MyPy`)** | Schwach (kein `target`/`check`/`reviewer_name` auf Rückgabewert) | **Stark:** `RBT.run() -> ReviewTrace` (ohne `None`); `reporter: Reporter[ReviewData] \| ReviewTraceReporter \| None` fängt vergessenes Opt-in bereits statisch per `[arg-type]` ab | Gut, aber nur unter Breaking Change aller Custom-Reporter |
| **`JsonReporter`-Parität** | Unvollständig (`target`, `check`, `reviewer_name`, `run_id`, `duration` fehlen in JSON-Audit-Dateien) | **Vollständig:** `RBT(..., reporter=JsonReporter(path)).run()`, verzögertes `JsonReporter(path).report(trace)` UND defensives `JsonReporter(path).report(review_data)` schreiben konsistentes `schema_version: 1` (`kind: "review"`) | Vollständig, aber ohne Legacy-`ReviewData`-Brücke |
| **Urteil** | Verworfen (verfehlt Audit-Kontext-Anforderung aus `RUN-3` oder bricht `ReviewData`-Gleichheit) | **Standard-Empfehlung** | Verworfen (unverhältnismäßiger Breaking Change an bestehenden Reporter-Verträgen) |

---

## 3. Falsifizierbare Kernhypothesen (`H1`–`H5`)

### Hypothese H1 — Dedizierte `ReviewTrace`-Dataclass mit `STATE-GUARD`s und öffentlichen Re-Exporten

- **Beobachteter Ist-Befund:** `ReviewData` (`protocols.py:56-64`) enthält nur `passed`, `report` und `tags` und wird in mehreren Bestandstests per direkter Dataclass-Gleichheit (`ReviewData(True, {"text": ...})`) geprüft. Für revisionsfähige `RBT`-Traces fehlen `run_id`, `check`, `target`, `reviewer_name` und `duration`.
- **Hypothese & Ziel-Skizze (`Soll`):** In `../../../../../../src/qb_cubie/core/protocols.py` wird `ReviewTrace` als eigene Dataclass definiert und identisch in `qb_cubie.core` sowie `qb_cubie` (`__all__`) re-exportiert:
  ```text
  @dataclass
  class ReviewTrace:
      """Encapsulates the complete context and outcome of a single RBT run."""

      run_id: str
      check: str
      target: Optional[str]
      reviewer_name: str
      passed: bool
      report: Dict[str, Any] = field(default_factory=dict)
      tags: TagMetadata = None
      duration: Optional[float] = None
  ```
  `__post_init__` validiert über kleine Hilfsfunktionen (`<= 12` Body-Zeilen, Parameter `Any` gegen `--warn-unreachable`):
  ```text
  STATE-GUARDs auf ReviewTrace.__post_init__:
    - run_id:        non-empty str (nicht-str -> TypeError, blank -> ValueError)
    - check:         str (nicht-str -> TypeError; leerer String bleibt wie bisher zulässig)
    - target:        str | None (sonst TypeError)
    - reviewer_name: non-empty str (nicht-str -> TypeError, blank -> ValueError)
    - passed:        strikt bool via `type(value) is bool` (int/None/str -> TypeError)
    - report:        Mapping -> flache dict-Kopie `dict(value)` (sonst TypeError)
    - tags:          validate_tags(self.tags, "ReviewTrace.tags") -> dict | list | None
    - duration:      None oder endlicher float/int >= 0 ohne bool
                     (bool/nicht-Zahl -> TypeError; < 0 oder NaN/inf -> ValueError)
  ```
- **Gegenhypothese / Risiko:** (a) Eine zu strenge Validierung (z. B. `check` non-empty oder `deepcopy(report)`) könnte legitime Aufrufe wie `RBT(check="")` oder Reviewer mit nicht-tiefkopierbaren Objekten in `report` überraschend abbrechen; (b) `isinstance(duration, (int, float))` ohne expliziten `bool`-Ausschluss würde `duration=True` durchlassen.
- **Objektives Falsifikationskriterium:** H1 ist widerlegt, wenn (1) `ReviewTrace` nicht identisch aus `qb_cubie.core.protocols`, `qb_cubie.core` und `qb_cubie` importierbar und in `__all__` gelistet ist, (2) irgendein ungültiger Feldtyp/-wert aus der Guard-Tabelle keinen `TypeError`/`ValueError` mit Präfix `STATE-GUARD:` auslöst, (3) gültige Kantenfälle (`check=""`, `target=None`, `duration=0.0`, `tags={}`, `report={}`) abgewiesen werden, oder (4) `mypy --warn-unreachable src/qb_cubie` eine Diagnose meldet.

### Hypothese H2 — `RBT.run() -> ReviewTrace` & `rbt.review_trace` mit `EBT`-Parität beim Lebenszyklus

- **Beobachteter Ist-Befund:** `RBT.run()` (`rbt.py:50-55`) gibt `None` zurück, setzt vor einem erneuten Lauf `self._result` nicht zurück und misst keine Laufzeit. Bei `EBT` setzt `_start_run()` alle Laufergebnisse vorab zurück, vergibt eine frische `run_id`, misst `time.perf_counter()`, speichert `self.run_trace` vor `self.reporter.report(...)` (sodass es auch nach einer `PytestReporter`-`AssertionError` inspizierbar bleibt) und gibt den Trace zurück.
- **Hypothese & Ziel-Skizze (`Soll`):**
  ```text
  RBT.__init__(..., reporter: Reporter[ReviewData] | ReviewTraceReporter | None = _DEFAULT_REPORTER):
    - setzt self.review_trace: Optional[ReviewTrace] = None
    - setzt self._run_id: Optional[str] = None
    - setzt self._duration: Optional[float] = None

  RBT.run(self) -> ReviewTrace:
    1. started = self._start_run()   # neue run_id "cubie_review_<uuid4.hex>",
                                     # Reset: _target_string=None, _result=None,
                                     #        review_trace=None, _duration=None
    2. self._arrange()               # revalidiert tags, berechnet _target_string
    3. self._review()                # ruft reviewer.review(target=_target_string, check=check)
    4. self._duration = time.perf_counter() - started
    5. return self._report()         # validiert/propagiert tags auf _result (Reviewer-Vorrang),
                                     # baut self.review_trace = ReviewTrace(...) mit flachen Kopien
                                     # von report/tags, ruft _dispatch_report(...), liefert review_trace
  ```
  Direkte Aufrufe von `rbt._report()` ohne vorheriges `_review()` werfen weiterhin unverändert `RuntimeError("RBT Pipeline Error: The review phase yielded no result.")`. Bei direkter Pipeline-Steuerung (`_arrange()`, `_review()`, `_report()`) ohne `_start_run()` erzeugt `_build_trace()` defensiv eine frische `run_id`.
- **Gegenhypothese / Risiko:** (a) Bleibt `self.review_trace` bei einem fehlgeschlagenen zweiten Lauf (z. B. ungültige mutierte `tags` in `_arrange()` oder Reviewer-Exception) auf dem alten Stand von Lauf 1, erhalten Verbraucher einen veralteten Trace; (b) wird `self.review_trace` erst *nach* `self.reporter.report(...)` gesetzt, ist es nach einer `PytestReporter`-`AssertionError` leer; (c) fehlen flache Kopien für `report`/`tags` im `ReviewTrace`, verfälschen spätere Mutationen an `rbt.tags` oder `rbt._result.report` den historischen Trace.
- **Objektives Falsifikationskriterium:** H2 ist widerlegt, wenn (1) `RBT.run()` für `HeadlessReviewer`, `HumanReviewer` oder Custom-Reviewer `None` oder nicht `rbt.review_trace` zurückgibt, (2) `target` (`None`, `str`, Callable, Objekt), `reviewer_name` (`type(self.reviewer).__name__`), `passed`, `report`, `tags` (inkl. Reviewer-Vorrang), `duration >= 0` oder eindeutige `run_id`s pro Lauf abweichen, (3) `rbt.review_trace` nach einem Fehler vor dem Reporting nicht `None` ist, (4) `rbt.review_trace` nach einer `PytestReporter`-`AssertionError` `None` ist, oder (5) spätere Mutationen an `rbt.tags` / `rbt._result.report` einen zuvor zurückgegebenen `ReviewTrace` verändern.

### Hypothese H3 — Rückwärtskompatibler Dual-Dispatch über `ReviewTraceReporter` & `PytestReporter`-Support

- **Beobachteter Ist-Befund:** Bestehende RBT-Reporter-Verträge (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_tags_contract.py`) verlangen, dass Custom-`Reporter[ReviewData]` das originale `ReviewData`-Objekt per Identität (`reporter.results[0] is result`) erhalten. Gleichzeitig benötigt `JsonReporter` (und künftige Audit-Reporter) beim direkten Einsatz `RBT(..., reporter=JsonReporter(path)).run()` den vollen `ReviewTrace` inkl. `run_id`, `target`, `check`, `reviewer_name`, `duration`. Darüber hinaus muss `PytestReporter().report(trace)` direkt mit einem von `RBT.run()` zurückgegebenen `ReviewTrace` funktionieren (verzögerte CI-Assertion nach `JsonReporter` oder `reporter=None`).
- **Hypothese & Ziel-Skizze (`Soll`):**
  ```text
  # In src/qb_cubie/core/protocols.py (öffentlich re-exportiert in core & top-level):
  @runtime_checkable
  class ReviewTraceReporter(Protocol):
      """Contract for reporters opting in to receive full ReviewTrace records from RBT."""

      @property
      def accepts_review_trace(self) -> bool: ...

      def report(self, trace: ReviewTrace, /) -> None: ...
  ```
  - **In `RBT._dispatch_report(result, trace)`:**
    - `self.reporter is None` $\to$ no-op.
    - `isinstance(self.reporter, ReviewTraceReporter)`: prüft `flag: Any = self.reporter.accepts_review_trace`. Nur bei `flag is True` wird `self.reporter.report(trace)` aufgerufen; jeder andere Wert (`False`, `1`, `"yes"`) löst `TypeError("STATE-GUARD: ReviewTraceReporter.accepts_review_trace must be True; ...")` aus.
    - Alle anderen `Reporter[ReviewData]` (einschließlich `PytestReporter`, `RecordingReporter`, `FailingReporter` und bestehender Nutzer-Reporter ohne `accepts_review_trace`) erhalten exakt `self._result` (`ReviewData`) per Identität.
  - **In `PytestReporter` (`reporter.py`):**
    - `report(self, trace: RunTrace | ReviewData | ReviewTrace | ServiceReportProtocol) -> None` prüft `if isinstance(trace, (ReviewData, ReviewTrace)):` und ruft `_fail_if(not trace.passed, self._generate_review_report(trace))` auf (exakt identische `--- Report ---`-/`Tags:`-Ausgabe und `python -O`-Resilienz, unverändert `11/12` Body-Zeilen).
- **Gegenhypothese / Risiko:** (a) Deklariert ein Nutzer einen eigenen Trace-Reporter `def report(self, trace: ReviewTrace) -> None:` ohne `accepts_review_trace = True`, muss `MyPy` dies statisch als `[arg-type]` melden statt stillschweigend `ReviewData` zu übergeben; (b) `PytestReporter` darf `ReviewTrace` niemals in den `ServiceReportProtocol`-Zweig fallen lassen.
- **Objektives Falsifikationskriterium:** H3 ist widerlegt, wenn (1) ein bestehender `Reporter[ReviewData]`-Test bricht oder nicht mehr `result is rbt._result` erhält, (2) `JsonReporter` oder ein Custom-`ReviewTraceReporter` bei `RBT(..., reporter=...).run()` nicht `rbt.review_trace` erhält, (3) ein Objekt mit `accepts_review_trace = False` oder `"yes"` keinen `STATE-GUARD` `TypeError` auslöst, (4) `MyPy` einen Reporter mit `report(self, trace: ReviewTrace)` ohne `accepts_review_trace` fälschlich akzeptiert, oder (5) `PytestReporter().report(review_trace)` unter normalem Python oder `python -O` falsch reagiert.

### Hypothese H4 — `JsonReporter`-Parität (`schema_version: 1`, `kind: "review"`, `_data`-Serialisierung & Atomarität)

- **Beobachteter Ist-Befund:** `JsonReporter` (`reporter.py:281-429`) persistiert `RunTrace` und `ServiceReportProtocol` atomar über `atomic_write_text` als UTF-8-JSON (`ensure_ascii=True, allow_nan=False, indent=2`, abschließendes `"\n"`). Für `ReviewTrace` und `ReviewData` fehlt bislang jede Unterstützung.
- **Hypothese & Ziel-Skizze (`Soll`):** `JsonReporter` deklariert `accepts_review_trace: ClassVar[bool] = True` und erweitert `report(self, trace: RunTrace | ReviewTrace | ReviewData | ServiceReportProtocol, /) -> None` über `_build_document(self, trace: Any) -> dict` (Immun gegen `mypy --warn-unreachable` und innerhalb `FUNCTION_LIMIT = 12`):
  ```text
  # Ziel-JSON für ReviewTrace (und standalone ReviewData mit Kontextfeldern = null):
  {
    "schema_version": 1,
    "kind": "review",
    "run_id": "cubie_review_<hex>" | null,
    "target": "<target-str>" | null,
    "check": "<check-str>" | null,
    "reviewer_name": "<ClassName>" | null,
    "passed": true | false,
    "duration": 0.00042 | null,
    "tags": {"origin": "user"} | ["ui"] | null,
    "report": {"text": "Looks good"}
  }
  ```
  - **JSON-Sicherheit:** `tags` und `report` werden über das bestehende `JsonReporter._data(...)` serialisiert: JSON-native Typen (`str`, `int`, `bool`, endlicher `float`, `None`, `dict[str, ...]`, `list`) bleiben direkt menschen- und maschinenlesbar; nicht-JSON-native Blätter (`Path`, `NaN`, `inf`, `set`, `tuple`, `Exception`, beliebige Objekte, kaputte `__repr__`) und Referenzzyklen werden deterministisch in `{"kind": "value"|"description"|"cycle", ...}` überführt, sodass `allow_nan=False` nie unkontrolliert scheitert.
  - **`STATE-GUARD` vor dem Schreiben:** Vor dem Serialisieren prüft `_validated_review_fields(trace: Any)` strikt `type(trace.passed) is bool`, `isinstance(trace.report, Mapping)`, `validate_tags(trace.tags, ...)` sowie endliche nicht-negative `duration` (falls vorhanden) — ungültige oder nachträglich manipulierte Objekte werfen `TypeError`/`ValueError` (`STATE-GUARD:`), ohne eine Datei anzulegen oder zu überschreiben.
  - **Atomarität & Nicht-Assertion:** `JsonReporter` wirft bei `passed=False` **keinen** `AssertionError`, schreibt atomar über `atomic_write_text` (erhält Bestandsdateien bei fehlgeschlagenem `os.replace`, hinterlässt keine Temp-Dateien, propagiert `OSError`) und verändert die bestehenden `schema_version: 1`-Formate von `RunTrace` und `ServiceReportProtocol` um kein einziges Byte.
- **Gegenhypothese / Risiko:** (a) Eine Nutzung von `_value(...)` statt `_data(...)` würde `report` und `tags` in tief verschachtelte `{"kind": "value", "type": "builtins.str", "value": ...}`-Hüllen verpacken und die Praxis-Auswertung (`doc["tags"]["origin"]`, `doc["report"]["text"]`) unergonomisch machen; (b) würde `isinstance(trace, ServiceReportProtocol)` vor `(ReviewTrace, ReviewData)` geprüft, könnte eine Unterklasse mit zufälligem `diagnostics`-Attribut falsch geroutet werden; (c) unvalidierte manipulierte `ReviewData` könnten invalides JSON oder eine beschädigte Zieldatei erzeugen.
- **Objektives Falsifikationskriterium:** H4 ist widerlegt, wenn (1) `RBT(..., reporter=JsonReporter(path)).run()` oder verzögertes `JsonReporter(path).report(trace)` nicht exakt das `schema_version: 1` / `kind: "review"`-Schema erzeugt (inkl. `passed=False` ohne Assertion), (2) eine isolierte `python -I`-Subprozess-Leseprobe ohne `qb_cubie` fehlschlägt, (3) `ReviewData` standalone oder komplexe Werte (`Path`, `NaN`, `inf`, `set`, Zyklus, kaputtes `__repr__`) in `report`/`tags` fehlschlagen, (4) ungültige Objekte (`123`, `object()`, manipulierte `ReviewData`) keine `TypeError`/`ValueError` werfen oder dennoch eine Datei schreiben, (5) atomares Ersetzen bei `os.replace`-Fehler die Bestandsdatei beschädigt oder Temp-Dateien hinterlässt, oder (6) bestehende `RunTrace`-/`ServiceReportProtocol`-Tests eine Abweichung zeigen.

### Hypothese H5 — Ablösung der `RUN-1`-Schranke `M10`, Stil-Gate-Einhaltung & `LIVING_DOCS`-Parität

- **Beobachteter Ist-Befund:** `tests/tests_core/test_tags_contract.py:922-947` enthält `test_m10_rbt_run_returns_none_scope_boundary` als einzige Bestandsprüfung auf `RBT.run() is None`. Drei Funktionen in den Zielmodulen stehen nahe `FUNCTION_LIMIT = 12`: `RBT._report` (`9/12`), `PytestReporter.report` (`11/12`), `JsonReporter.report` (`8/12`). Vier produktive Handbücher dokumentieren noch den Altstand (`RBT.run()` liefert `None`, `JsonReporter` nur für `RunTrace`/`ServiceReportProtocol`).
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. In `NODE_PHASE_RED` wird `test_m10_rbt_run_returns_none_scope_boundary` aus `../../../../../../tests/tests_core/test_tags_contract.py` sauber entfernt (inkl. Aktualisierung von Zeile 13 im Modul-Docstring als Verweis auf die Ablösung in `RUN-3`), sodass der Bestand (`test_tags_contract.py`) in `PHASE_RED` **100 % grün** bleibt, während die neue Vertragsdatei `tests/tests_core/test_rbt_review_trace_and_json.py` alle neuen `RUN-3`-Verträge (`M1`–`M10`) **deterministisch rot** gegen `d8253f19` abbildet.
  2. In `NODE_PHASE_GREEN` bleiben alle geänderten Module unter `../../../../../../src` strikt innerhalb `MODULE_LIMIT = 777` (und sogar unter dem `500`-Zeilen-Zielwert: `protocols.py` ~`450`, `rbt.py` ~`235`, `reporter.py` ~`470`), jede Funktion strikt `<= 12` Body-Zeilen, jeder Docstring exakt einzeilig, und `ruff`, `pylint` sowie `mypy --warn-unreachable --check-untyped-defs` laufen mit `0` Diagnosen.
  3. In `NODE_LIVING_DOCS` werden genau die vier fachlich betroffenen Handbücher (`GUIDE_RBT-Usage-Pattern.md`, `DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md`, `DEV-GUIDE_1-1_RBT-Classes.md`, `GUIDE_Contract-Semantics.md`) synchronisiert und per `DocFrame` & `DocEnsurance` verifiziert.
- **Gegenhypothese / Risiko:** Würde `M10` in `test_tags_contract.py` stehen bleiben, bliebe `PHASE_GREEN` trotz korrekter Implementierung zwingend rot; würde `M10` direkt in `test_tags_contract.py` auf `ReviewTrace` umgeschrieben, vermischte sich Bestands- und Neu-Rot-Signal in `PHASE_RED`.
- **Objektives Falsifikationskriterium:** H5 ist widerlegt, wenn in `PHASE_RED` der Bestand nicht sauber grün ist oder die neue Suite nicht deterministisch rot ausfällt, oder wenn in `PHASE_GREEN` eines der Gates `test_styleguide.py`, `test_lint.py` oder `mypy --warn-unreachable src/qb_cubie` scheitert.

---

## 4. Vier-Säulen-Meta-QA & Gate-Kollisionsprobe

### 4.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Prüfung:** Im Testaufbau darf ein positiver Erfolgsfall (`passed=True` mit `JsonReporter` oder `ReviewTrace`) niemals implizit annehmen, dass Fehlschläge (`passed=False`), Legacy-Identität (`reporter.results[0] is result`), `STATE-GUARD`s (`accepts_review_trace=False`, `passed=1`, `duration=-1`) oder atomare Fehlerbehandlung automatisch mitgetestet sind.
- **Absicherung:** Jeder negative Vertrag bekommt einen eigenständigen, direkt falsifizierbaren Prüffall: (a) `passed=False` wird separat mit `JsonReporter` (kein `AssertionError`, `"passed": false` im JSON) und `PytestReporter` (`AssertionError` + `rbt.review_trace.passed is False`) geprüft; (b) `M5` testet positiv (`ReviewTraceReporter` erhält `ReviewTrace`) und negativ (`RecordingReporter` erhält `ReviewData` per Identität; `accepts_review_trace=False` wirft `TypeError`) getrennt; (c) `M1` trennt explizit `MyPy`-Positiv- und Negativprobe.

### 4.2 Säule 2 — Prädikatenlogische Tautologien

- **Prüfung:** Keine `assert x or y`- oder `EBT(post=[WorldState(returns=dict), WorldState(returns=None)])`-ODER-Konstruktionen, die Fehler verschleiern könnten. Insbesondere prüft `M7` nicht bloß `"passed" in doc`, sondern exakte Typ- und Wertgleichheit (`doc["passed"] is False`, `doc["schema_version"] == 1`, `doc["kind"] == "review"`), damit `0` vs. `False` oder `1` vs. `True` niemals als tautologisches Match durchrutschen.
- **Absicherung:** Bei `EBT`-basierten Kontrakten mit Verboten wird ausschließlich `post={"quantor": "all", "states": [positiv, negativ]}` genutzt; bei direkten `pytest`-Kontrakten werden exakte Typchecks (`type(...) is ...`, `is True`, `is False`, `is None`) und strikte Schlüsselmengen-Vergleiche eingesetzt.

### 4.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Prüfung:** Drei typische *Vacuous-Pass*-Fallen werden gezielt verhindert:
  1. *Stiller `MyPy`-Fehlschlag:* Die `MyPy`-Negativprobe in `M1` prüft nicht bloß `proc.returncode != 0`, sondern verifiziert zeilenexakt jedes erwartete `[arg-type]` (analog zu `test_tags_contract.py:308-320`), damit kein Syntax- oder Importfehler den Test scheinbar grün macht.
  2. *Ungeprüfte `python -I`-Leseprobe:* `M7` vergleicht den aus dem Subprozess zurückgegebenen `stdout`-Wert (z. B. `run_id`, `reviewer_name`, `passed`) aktiv gegen den erwarteten `ReviewTrace`, statt nur `returncode == 0` zu prüfen.
  3. *Leerer Dateisystem-Zustand nach `STATE-GUARD`:* `M8` prüft zusätzlich `assert not out_path.exists()`, nachdem `JsonReporter.report(invalid)` einen `TypeError`/`ValueError` geworfen hat, und `M9` prüft die exakte Dateiliste im Zielverzeichnis (`["report.json"]`), damit keine verwaisten Temp-Dateien übersehen werden.

### 4.4 Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M1`–`M10`)

Bauvorlage für `NODE_PHASE_RED` (neue Vertragsdatei: `../../../../../../tests/tests_core/test_rbt_review_trace_and_json.py`, zusätzlich Ablösung von `M10` in `tests/tests_core/test_tags_contract.py`):

| ID | Plausibler Kernfehler / Mutant | Pflicht-Prüfkriterium (Testvertrag in `PHASE_RED`) | Status vor `PHASE_GREEN` |
| :-: | :--- | :--- | :--- |
| **M1** | `ReviewTrace` oder `ReviewTraceReporter` fehlt, nicht in `qb_cubie.core`/`qb_cubie` (`__all__`) exportiert, oder `MyPy`-Signatur auf `RBT` fehlerhaft (Rückgabetyp `None`/Optional oder Akzeptanz von Trace-Reportern ohne `accepts_review_trace`) | Export- & `__all__`-Identitätstest (`protocols`, `core`, top-level) + `MyPy`-Positivprobe (`PytestReporter`, `JsonReporter`, `Reporter[ReviewData]`, Custom-`ReviewTraceReporter`, `trace: ReviewTrace = rbt.run()`) + zeilenexakte `MyPy`-Negativprobe (`[arg-type]` für Trace-Reporter ohne `accepts_review_trace`) | **ROT** (`AttributeError` + `MyPy`) |
| **M2** | Fehlende oder lückenhafte `STATE-GUARD`s in `ReviewTrace.__post_init__` (`passed=1`/`None`, `tags="str"`/`{1: "a"}`, `report="bad"`/`None`, `run_id=""`/`123`, `reviewer_name="  "`, `check=123`, `target=42`, `duration=-0.1`/`True`/`NaN`/`inf`) | Parametrisierte `TypeError`-/`ValueError`-Tests mit `STATE-GUARD:`-Präfix für alle Felder + Positiv-Gegenprobe mit validen Kantenwerten (`check=""`, `target=None`, `duration=0.0`, `tags={}`, `report={}`) | **ROT** (`ReviewTrace` fehlt) |
| **M3** | `RBT.run()` liefert `None`, befüllt `rbt.review_trace` nicht oder berechnet `target`, `reviewer_name`, `passed`, `report`, `tags` (inkl. Reviewer-Vorrang), `duration` oder `run_id` falsch | `RBT.run()` über `HeadlessReviewer`, `HumanReviewer` (Mock-Tk) & Custom-Reviewer mit verschiedenen `target`-Typen (`None`, `str`, Funktion, `Path`) und `tags` (RBT-Tags vs. Reviewer-Vorrang); prüft `trace is rbt.review_trace`, alle Felder, `duration >= 0.0` und `t1.run_id != t2.run_id` | **ROT** (`trace is None`) |
| **M4** | Lebenszyklus- oder Isolationsdefekt: stales `rbt.review_trace` nach Fehler in `_arrange()`/`_review()`/`None`-Result; fehlendes `rbt.review_trace` nach `PytestReporter`-`AssertionError`; Aliasing zwischen `rbt.tags`/`rbt._result.report` und `trace` | (a) Zweiter Lauf mit ungültigen `tags`, Reviewer-Exception oder `None`-Ergebnis $\to$ `rbt.review_trace is None`; (b) fehlgeschlagener `PytestReporter`-Lauf wirft `AssertionError` und hinterlässt `rbt.review_trace.passed is False`; (c) Mutation an `rbt.tags` und `rbt._result.report` lässt `trace.tags` und `trace.report` unverändert | **ROT** (`rbt.review_trace` fehlt) |
| **M5** | Dispatch- oder Rückwärtskompatibilitätsbruch in `RBT._report()`: Legacy-`Reporter[ReviewData]` erhält kein identisches `ReviewData`, `ReviewTraceReporter` erhält nur `ReviewData`, oder `accepts_review_trace=False`/`"yes"` wird nicht abgewiesen | Kombinierter Dispatch-Test: (a) `RecordingReporter` ohne `accepts_review_trace` erhält `result is rbt._result` (`ReviewData`); (b) Custom-`ReviewTraceReporter` (`accepts_review_trace = True`) erhält `trace is rbt.review_trace` (`ReviewTrace`); (c) Reporter mit `accepts_review_trace = False` / `"yes"` / `1` wirft `TypeError("STATE-GUARD: ...")` ohne `report()`-Aufruf | **ROT** (fehlender `ReviewTraceReporter`-Dispatch) |
| **M6** | `PytestReporter.report(ReviewTrace)` fehlt, routet `ReviewTrace` fälschlich in den `ServiceReportProtocol`-Zweig, verliert `Tags:`-Ausgabe oder versagt unter `python -O` | Direkte & verzögerte `PytestReporter().report(trace)`-Tests für `passed=True` (kein Fehler) und `passed=False` (byte-exakte `AssertionError`-Meldung `--- Report ---` mit Mapping-/Sequence-`Tags:` und ohne `Tags:` bei `None`/`{}`/`[]`) sowie Subprozess-Probe mit `python -O` | **ROT** (`AttributeError: diagnostics`) |
| **M7** | `JsonReporter` unterstützt `RBT(..., reporter=JsonReporter(path)).run()` oder verzögertes `JsonReporter(path).report(trace)` nicht im `schema_version: 1` / `kind: "review"`-Format (inkl. `passed=False` ohne Assertion) | Prüft pass & fail, Mapping-/Sequence-/`None`-Tags, `target=None` vs. `str`/Callable, direkter & verzögerter `JsonReporter`, exakte Schlüsselmengen- & Typgleichheit sowie isoliertes Lesen im `python -I`-Subprozess ohne `qb_cubie` | **ROT** (`TypeError` in `JsonReporter`) |
| **M8** | `JsonReporter` scheitert bei standalone `ReviewData`, bei nicht-JSON-nativen Werten (`Path`, `NaN`, `inf`, `set`, Zyklus, kaputtes `__repr__`) oder akzeptiert manipulierte ungültige Review-Objekte | (a) `JsonReporter(path).report(ReviewData(...))` schreibt konsistentes `schema_version: 1` / `kind: "review"` (`run_id`/`target`/`check`/`reviewer_name`/`duration` = `None`); (b) `Path`, `NaN`, `inf`, `set`, Zyklus und kaputtes `__repr__` in `report`/`tags` erzeugen valides `allow_nan=False`-JSON; (c) manipulierte `ReviewData`/`ReviewTrace` (`passed="yes"`, `tags=123`, `report="bad"`) und unbekannte Objekte (`123`, `object()`) werfen `TypeError`/`ValueError` ohne Datei anzulegen | **ROT** (`TypeError` in `JsonReporter`) |
| **M9** | Atomaritäts-, Fehlerpropagations- oder Multi-Run-Defekt bei `RBT`-`JsonReporter` (korrupte Bestandsdatei oder Temp-Leaks bei `os.replace`-Fehler, verschluckter `OSError`, Überschreiben vorheriger Datei) | (a) Monkeypatch auf `os.replace` bewahrt Bestandsdatei byte-identisch mit exakt `["report.json"]` im Ordner; (b) Verzeichnis als Zielpfad $\to$ `OSError`; (c) zwei `rbt.run()`-Läufe auf `first.json` / `second.json` bewahren `first.json` unverändert mit unterschiedlichen `run_id`s | **ROT** (`TypeError` in `JsonReporter`) |
| **M10** | Regression in bestehenden `RunTrace`-/`ServiceReportProtocol`-JSON-Formaten, in bestehenden RBT-Tests oder Verletzung von `Style-Guide` (`<= 777` / `<= 12` / Einzeiler-Docstrings) / `mypy --warn-unreachable` | Vollständige Regressionstests (`test_ebt_persistent_reports.py`, `test_reporting.py`, `test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`, `test_tags_contract.py`, `test_styleguide.py`, `test_lint.py`) + expliziter Schema-Stabilitätstest für `RunTrace`- und `ServiceReport`-Top-Level-Keys | **GRÜN** im Bestand / schützt `PHASE_GREEN` |

### 4.5 Gate-Kollisions- & Generalisierungsprobe

- **`../../../../../../tests/test_styleguide.py` (`MODULE_LIMIT = 777`, `FUNCTION_LIMIT = 12`, einzeilige Docstrings):**
  - `protocols.py` (`389` $\to$ ~`450` Zeilen), `rbt.py` (`197` $\to$ ~`235` Zeilen), `reporter.py` (`429` $\to$ ~`470` Zeilen) bleiben alle deutlich unter `777` (und sogar unter dem `500`-Zeilen-Zielrichtwert).
  - Die drei engen Funktionen (`RBT._report` `9/12`, `PytestReporter.report` `11/12`, `JsonReporter.report` `8/12`) werden gezielt zerlegt bzw. minimalistisch gehalten: `PytestReporter.report` bleibt `11/12` (`isinstance(trace, (ReviewData, ReviewTrace))`), `RBT._report` sinkt auf `5/12` durch `_resolve_result_tags`, `_build_trace` und `_dispatch_report` (alle `<= 10/12`), `JsonReporter.report` sinkt auf `3/12` durch `_build_document`, `_review_document` und `_validated_review_fields` (alle `<= 10/12`).
- **`../../../../../../tests/test_lint.py` (`ruff`, `pylint --enable=unreachable`, `mypy --warn-unreachable --check-untyped-defs`):**
  - Alle `STATE-GUARD`-Helfer und `_build_document` nehmen `Any` entgegen, sodass `mypy --warn-unreachable` keinen Defensivzweig als unerreichbar einstuft.
  - Die Kombination `@runtime_checkable class ReviewTraceReporter(Protocol)` mit `@property def accepts_review_trace(self) -> bool: ...` wurde direkt gegen Python 3.13 und `mypy 2.4.1 --warn-unreachable --check-untyped-defs` verifiziert: `0` Diagnosen für `JsonReporter`, Klassen-/Instanzattribut-Opt-in und Legacy-`Reporter[ReviewData]`, exaktes `[arg-type]` bei vergessenem `accepts_review_trace`.
- **Service-Architektur- & Import-Isolationsprobe:** `rbt.py` importiert **nicht** `JsonReporter`; es hängt nur von `protocols.py` (`ReviewTrace`, `ReviewTraceReporter`) und `PytestReporter` ab (unveränderter Importgraph, kein neuer Zirkelbezug, kein Tk-Import beim Kernimport).
- **Generalisierungsprobe (zweiter Anwendungsfall):** Neben `JsonReporter` erlaubt `ReviewTraceReporter` jedem Drittprojekt (z. B. `ask-the-docs`), eigene Audit-Sinks (SQLite, Markdown-Audit-Log, Multi-Sink-Composite-Reporter) mit vollem `ReviewTrace`-Kontext direkt in `RBT(..., reporter=...)` einzuhängen, ohne `qb_cubie` zu patchen oder bestehende `Reporter[ReviewData]`-Adapter umzubauen.

---

## 5. Entscheidungsmatrix (`E1`–`E6`) für *Consent-by-Exception*

Für den Folge-Knoten (`NODE_PHASE_RED` $\to$ `NODE_PHASE_GREEN` $\to$ `NODE_LIVING_DOCS`) genügt die Freigabe **`EMPFEHLUNGEN: ALLE`** (bereits in [`RUN-3.md`](RUN-3.md) erteilt).

| ID | Entscheidungsfrage | **Standard-Empfehlung (bei `EMPFEHLUNGEN: ALLE`)** | Alternative(n) & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **E1** | **Typ, Struktur & Exporte des `RBT.run()`-Rückgabewerts** | **Dedizierte Dataclass `ReviewTrace`** in `../../../../../../src/qb_cubie/core/protocols.py` mit Feldern `run_id: str`, `check: str`, `target: Optional[str]`, `reviewer_name: str`, `passed: bool`, `report: Dict[str, Any] = field(default_factory=dict)`, `tags: TagMetadata = None`, `duration: Optional[float] = None` inkl. `STATE-GUARD`-`__post_init__` und flachen Kopien für `report`/`tags`. `RBT.run() -> ReviewTrace` (nicht-`None`) + `rbt.review_trace: Optional[ReviewTrace]` (analog `ebt.run_trace`). Öffentlicher Re-Export von **`ReviewTrace`** (und **`ReviewTraceReporter`**) in `qb_cubie.core.protocols`, `qb_cubie.core` (`__all__`) und `qb_cubie` (`__all__`). `ReviewData` bleibt unverändert. | *Alternative A:* `RBT.run() -> ReviewData` direkt. *Auswirkung:* Verzögertes `JsonReporter(path).report(result)` verliert `target`, `check`, `reviewer_name`, `run_id`, `duration`.<br/>*Alternative B:* Audit-Felder direkt auf `ReviewData` ergänzen. *Auswirkung:* Bricht bestehende Dataclass-Gleichheit (`test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`, `test_tags_contract.py`). |
| **E2** | **`RBT._report()`- & Reporter-Vertrag** | **Explizites `@runtime_checkable` Opt-in-Protokoll `ReviewTraceReporter`** (`@property def accepts_review_trace(self) -> bool` + `report(self, trace: ReviewTrace, /) -> None`). `RBT.__init__` akzeptiert `reporter: Reporter[ReviewData] \| ReviewTraceReporter \| None = _DEFAULT_REPORTER`. `RBT._dispatch_report()` übergibt `self.review_trace` an `ReviewTraceReporter` mit `accepts_review_trace is True` (mit `STATE-GUARD` `TypeError` bei anderem Wert), und weiterhin exakt `self._result` (`ReviewData` per Identität) an alle bestehenden `Reporter[ReviewData]` (inkl. `PytestReporter`). `PytestReporter.report(...)` akzeptiert zusätzlich direkt übergebene `ReviewTrace`-Objekte (`isinstance(trace, (ReviewData, ReviewTrace))`) für verzögerte CI-Assertions. | *Alternative A:* Pauschaler Wechsel auf `self.reporter.report(self.review_trace)` für alle Reporter. *Auswirkung:* Breaking Change — bricht 6 aktive Bestandstests und externe `Reporter[ReviewData]`.<br/>*Alternative B:* Hardcoded `isinstance(self.reporter, JsonReporter)` in `rbt.py`. *Auswirkung:* Koppelt `rbt.py` an `JsonReporter` und sperrt eigene Trace-Reporter aus. |
| **E3** | **`JsonReporter` `schema_version: 1`-Schema, Serialisierung & Atomarität** | **`JsonReporter` setzt `accepts_review_trace: ClassVar[bool] = True`** und unterstützt `RunTrace \| ReviewTrace \| ReviewData \| ServiceReportProtocol` (Dispatch über `_build_document(self, trace: Any)` mit Prüfung `(ReviewTrace, ReviewData)` vor `ServiceReportProtocol`). Einheitliches **`schema_version: 1`**-Format mit **`"kind": "review"`** und den Schlüsseln `run_id`, `target`, `check`, `reviewer_name`, `passed`, `duration`, `tags`, `report` (bei standalone `ReviewData` sind die fünf Laufkontext-Felder `null`). `tags` und `report` werden über `JsonReporter._data(...)` JSON-sicher (inkl. `Path`, `NaN`/`inf`, `set`, Zyklen, kaputtes `__repr__`) und dennoch direkt lesbar serialisiert; `STATE-GUARD`s prüfen `passed`/`report`/`tags`/`duration` vor dem atomaren Schreiben (`atomic_write_text`). Keine Assertion bei `passed=False`; `RunTrace`- und `ServiceReportProtocol`-Schemas bleiben 100 % unverändert. | *Alternative A:* `JsonReporter._value(...)` für `report`/`tags` nutzen. *Auswirkung:* Verpackt jeden String/Wert in `{"kind": "value", "type": ..., "value": ...}` und erschwert CI-Auswertung erheblich.<br/>*Alternative B:* Kein standalone `ReviewData`-Support in `JsonReporter`. *Auswirkung:* Direkte Weiterleitung von `ReviewData` scheitert trotz trivialer Schema-Kompatibilität. |
| **E4** | **Umgang mit bestehenden `RBT.run() is None`-Tests** | **Saubere Ablösung von `test_m10_rbt_run_returns_none_scope_boundary`** in `../../../../../../tests/tests_core/test_tags_contract.py` (`Z. 922-947` + Aktualisierung von Docstring-Zeile `13`) direkt in `NODE_PHASE_RED`; neue vollständige `RUN-3`-Vertragssuite in **`tests/tests_core/test_rbt_review_trace_and_json.py`** (`M1`–`M10`). Alle anderen Bestandsdateien (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`, `test_offline_core.py`, `test_ebt_persistent_reports.py`, `test_reporting.py`) bleiben unverändert. | *Alternative:* `test_m10_rbt_run_returns_none_scope_boundary` in-place in `test_tags_contract.py` auf `ReviewTrace` umschreiben. *Auswirkung:* Vermischt `<bestand>` (muss in `PHASE_RED` grün sein) mit `<neue_tests>` (muss rot sein). |
| **E5** | **`Style-Guide`- & Architektur-Sicherung** | **Strikte Einhaltung aller Stil- und Lint-Gates ohne Ausnahmen:** Modulgrößen `<= 777` (Ziel `<= 500`: `protocols.py` ~`450`, `rbt.py` ~`235`, `reporter.py` ~`470`), Funktionskörper `<= 12` durch dedizierte Private-Helper (`_start_run`, `_resolve_result_tags`, `_build_trace`, `_dispatch_report` in `rbt.py`; `_build_document`, `_review_document`, `_validated_review_fields` in `reporter.py`; kleine Guard-Helper in `protocols.py`), einzeilige Docstrings, `Any`-Guard-Parameter gegen `mypy --warn-unreachable --check-untyped-defs`, keine Import-Zyklen und kein neuer Tk-Import. | *Alternative:* Logik inline in `RBT._report()` und `JsonReporter.report()` ergänzen. *Auswirkung:* Bricht sofort `tests/test_styleguide.py::test_function_size` (`> 12` Body-Zeilen) und riskiert `mypy --warn-unreachable`-Fehler. |
| **E6** | **`NODE_LIVING_DOCS`-Ziele** | **Gezielter Sync genau der vier betroffenen Produkt-Handbücher:** (1) [`../../../../../core/GUIDE_RBT-Usage-Pattern.md`](../../../../../core/GUIDE_RBT-Usage-Pattern.md) (inkl. `DocEnsurance`-verifizierter Beispiele für `ReviewTrace`, `RBT.run()` & `JsonReporter`), (2) [`../../../../../dev/core/DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md`](../../../../../dev/core/DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md), (3) [`../../../../../dev/core/DEV-GUIDE_1-1_RBT-Classes.md`](../../../../../dev/core/DEV-GUIDE_1-1_RBT-Classes.md), (4) [`../../../../../core/GUIDE_Contract-Semantics.md`](../../../../../core/GUIDE_Contract-Semantics.md) (`JsonReporter` & `RBT`-Einträge). `GUIDE_Service-Core.md` (unverändertes Service-Schema) und `GUIDE_Quality-Assurance.md` (`RUN-5`) bleiben unberührt. | *Alternative:* Nur `GUIDE_RBT-Usage-Pattern.md` aktualisieren. *Auswirkung:* Hinterlässt widersprüchliche Alt-Aussagen (`RBT.run()` gibt `None` zurück; `JsonReporter` nur für EBT/Services) in den Dev-Guides und der Vertragssemantik. |

---

## 6. Verifikation & Schreibgrenzen-Nachweis

| Prüfschritt | Kommando | Erwartetes Ergebnis ($Q$) |
| :--- | :--- | :--- |
| **1. Rahmen-Sync (Idempotenz)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-3.md` (2×) | 2. Lauf meldet `Updated 0 file(s)` (Exit-Code `0`) |
| **2. Rahmen-Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-3.md --format text` | `OK` / `0` Fehler & Warnungen (Exit-Code `0`) |
| **3. Doku-Verifikation** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-3.md --format text` | `OK` / `0` Diagnosen (Exit-Code `0`) |
| **4. Schreibgrenze** | `git status -s` | Ausschließlich `` (`0` Diff in `src/`, `tests/`, produktiven `docs/`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../../../../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../../../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../../../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../../../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../../../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../../../../README.md)  
[↦ | Core-Dokumentation | ↤](../../../../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../../../../dev/README.md)  
[↦ | Core-Internals | ↤](../../../../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../../../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../../../../feature-drafts/virtualization/README.md)  

[↦ | Hypothesen: `RUN-1` — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` | ↤](HYPOTHESIS_RUN-1.md)  
[↦ | Hypothesen: `RUN-2` — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität | ↤](HYPOTHESIS_RUN-2.md)  
[↦ | Hypothesen: `RUN-3` — `RBT`-Rückgabewert (`ReviewTrace`) & `JsonReporter`-Parität | ↤](./HYPOTHESIS_RUN-3.md)  
[↦ | RUN-1: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` (Voll-autonomer TGD-Zyklus) | ↤](RUN-1.md)  
[↦ | RUN-1 Summary: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` | ↤](RUN-1_SUMMARY.md)  
[↦ | RUN-2: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-2.md)  
[↦ | RUN-2 Summary: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität | ↤](RUN-2_SUMMARY.md)  
[↦ | RUN-3: Vektor 4 — `RBT`-Rückgabewert & `JsonReporter`-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-3.md)  
[↦ | RUN-4: Vektor 2 — Exportierbare Built-in Meta-Gate-Regeln (Voll-autonomer TGD-Zyklus) | ↤](RUN-4.md)  
[↦ | RUN-5: Vektor 5 — 2D-Suite-Layering in `GUIDE_Quality-Assurance.md` (`NODE_LIVING_DOCS`) | ↤](RUN-5.md)  
[↦ | SERIES: `ask-the-docs`-Praxis-Optimierungen für `qb-cubie` (`RUN-1` .. `RUN-5`) | ↤](SERIES.md)  

</div>
<!-- /qb:frame -->
