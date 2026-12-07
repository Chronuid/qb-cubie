<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese & Entwurf: `RUN-6` — API-Symmetrie, Top-Level-Exports & Adapter-Glättung (`E5`, `M8`, `H-G2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~08:30 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/misc/runs/run_004_gutachten/RUN-6.md`, `GUTACHTEN.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/__init__.py`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/core/rbt.py`, `src/qb_cubie/core/reporter.py`, `src/qb_cubie/core/protocols.py`, `src/qb_cubie/core/arenas/codecs.py`, `src/qb_cubie/core/arenas/__init__.py`, `src/qb_cubie/core/arenas/pyvenv.py`, `src/qb_cubie/core/linter.py`, `src/qb_cubie/core/linters/{pylint,mypy,ruff}.py`, `src/qb_cubie/core/service_core/guards.py`, `src/qb_cubie/core/services/__init__.py`, `src/qb_cubie/core/services/doc_ensurance/`, `scripts/check_wheel.py`, `tests/test_styleguide.py`, `tests/tests_meta/{test_ebt_modularization_contract,test_pep561_packaging_contract}.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `tests/tests_core/tests_service_core/test_cli_spec_and_lazy_cli.py`, `tests/tests_core/{test_core_without_tk,tests_ebt/test_ebt_run_isolation,tests_arenas/test_ipc_codecs,tests_linters/test_pylint_analysis_integrity,tests_linters/test_mypy_options,tests_linters/test_ruff,tests_linters/test_linter_ast}.py`, `tests/wheel/{smoke_installed,tk_contract}.py`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `4b10222d`)
- **Git-Log:** `4b10222d` ("LUNCH-BREAK(Run-Interrupt-Prevention): started RUN-004. The 5h-quota-limits are approaching. We prepared RUN-005.")

---

```text
Knoten:   NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Run:      run_004_gutachten/RUN-6 (E5, M8, H-G2: API-Symmetrie, Top-Level-Exports & Adapter-Glättung)
Scope:    Ausschließlich docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-6.md (0 Diff in src/, tests/, scripts/, produktiven docs/, Root-*.md).
HEAD:     4b10222ddebd6100629584cba6b4187973c5b3a4 ("LUNCH-BREAK(Run-Interrupt-Prevention): started RUN-004. The 5h-quota-limits are approaching. We prepared RUN-005.")
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[BLOCKER-VORAB-GELÖST]` Service-Isolation beim Top-Level-Export von `DocEnsurance` (`[FAKT]`):** Ein naiver Eager-Import `from .core.services.doc_ensurance import DocEnsurance` in `../../../../../../src/qb_cubie/__init__.py` würde **5 bestehende Isolations-Gates deterministisch brechen** (`test_service_architecture_gate.py:708, 941, 1078, 1119` sowie `test_cli_spec_and_lazy_cli.py:70`), weil Python vor jedem Submodul-Import (`qb_cubie.core.service_core`, `qb_cubie.core.services.doc_frame`, `qb_cubie.cli`) zuerst `qb_cubie/__init__.py` ausführt. **Lösung (`E2`):** `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder` regulär (eager, bereits über bestehende Core-Imports geladen und Tk-frei) exportieren und **`DocEnsurance` strikt lazy über PEP-562 `__getattr__` + `if TYPE_CHECKING:`** bereitstellen (analog zu `src/qb_cubie/core/__init__.py:33–34, 80–84` und `src/qb_cubie/core/services/__init__.py:6–50, 218–225`). `DocFrame` bleibt gemäß `E9` explizit ausgeschlossen.
2. **`[BLOCKER-VORAB-GELÖST]` `FORBIDDEN_RUN6_EXPORTS` in `test_pep561_packaging_contract.py` & `../../../../../../scripts/check_wheel.py`-Allowlist (`PM1`-Schutz, `[FAKT]`):** `tests/tests_meta/test_pep561_packaging_contract.py:35–37, 426` enthält einen temporären `RUN-1`-Scope-Guard (`FORBIDDEN_RUN6_EXPORTS = frozenset({"RBT", "HeadlessReviewer", "HumanReviewer", "RunTrace", "ArenaBuilder", "DocEnsurance"})`), der `scripts/check_wheel.py::REQUIRED_PUBLIC_BASE_EXPORTS` bislang explizit gegen diese 6 Symbole sperrt. **Lösung (`E3`):** `PHASE_RED` migriert diese Meta-Prüfung (Datei ist bereits 100 % F3-sauber: `0` Ruff-/MyPy-Fehler) von `FORBIDDEN_RUN6_EXPORTS` auf die positive `RUN-6`-Anforderung (`RUN6_REQUIRED_EXPORTS` + Negativ-Guard gegen `DocFrame` + Consumer-MyPy-Snippet inkl. `trace: RunTrace = case.run()`); `PHASE_GREEN` erhält die explizit freigegebene Allowlist **`src/**/*.py` + `../../../../../../scripts/check_wheel.py`** (`0` Edits in `tests/**/*.py`, `PM1 = 0`).
3. **`EBT.run() -> RunTrace` & `_DEFAULT_REPORTER` (`[FAKT]`):** `ebt.py:77` deklariert `RunTrace | None`, obwohl `_evaluate_run()` (Z. `304–309`) `self.run_trace` stets setzt und `_report()` (Z. `198–199`) bei `None` sofort `TypeError("STATE-GUARD: ...")` wirft; zudem nutzt `EBT.__init__` (Z. `57`) ein inline instanziiertes `reporter = PytestReporter()`. Durch `_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()` und `def _report(self) -> RunTrace` / `def run(self) -> RunTrace: ... return self._report()` erreicht `ebt.py` exakte Symmetrie zu `rbt.py:22, 48, 63–70, 92–101` — bei ~`411/450` LOC (`EBT_LINE_BUDGET`) und `0` `--warn-unreachable`-Kollisionen in `../../../../../../src`.
4. **Codecs (`M8`) & `Pylint`-Adapter (`E5`, `[FAKT]`):**
   - **Codecs (`codecs.py`):** Live-Probe bestätigt `len(MSGspecCodec._serialization_error(...).args) == 2` (verirrtes Komma Z. `83`) sowie fehlende schließende Klammer `PyVenv(codec=qb_cubie.CloudpickleCodec()` (Z. `88`) und `cant` / überzählige `)` (Z. `89`). Für `CloudpickleCodec(isolation=...)` belegt die Repo-Vollinventur **`0` Aufrufer** mit `isolation=` (alle `20+` Aufrufer nutzen `CloudpickleCodec()`); **Standard-Empfehlung (`E4`)** ist die saubere Entfernung von `isolation` und `_apply_dependency_isolation` (pre-1.0, konsistent mit `PickleCodec()`/`MSGspecCodec()`, eliminiert die tautologische Schein-Invariante aus `GUTACHTEN.md:236`; `DeprecationWarning`-Alternative ist als Fallback dokumentiert). Die 3 toten `# type: ignore[import-untyped]`-Zeilen (`codecs.py:173, 184, 210`) bleiben bewusst für `RUN-7` (`M4`) unberührt.
   - **`Pylint`-Adapter (`pylint.py`):** Angleichung an die SSOT-Guards aus `linter.py` & `service_core/guards.py` (`_validate_executable`, `validate_str_sequence` auf `excludes` & `register_excludes`, `_validate_non_empty_str_sequence` auf `disable` & neues keyword-only `extra_args`), deterministische Sortierung in `--ignore-paths` (`sorted(self._excludes)`) und Anhängen von `extra_args` nach `--disable`/`--ignore-paths` (ermöglicht direkt `Pylint(disable=["all"], extra_args=["--enable=unreachable"])` für `RUN-7`).

---

## 1. Decision Record (`E10` / `H-D3`)

- **Warum `DocEnsurance` zwingend per PEP-562 `__getattr__` statt Eager-Import in `../../../../../../src/qb_cubie/__init__.py`?** Alle vier Service-Isolations-Proben in `test_service_architecture_gate.py` sowie die Lazy-CLI-Probe in `test_cli_spec_and_lazy_cli.py` blockieren `qb_cubie.core.services` bzw. `qb_cubie.core.services.doc_ensurance` per `sys.meta_path`, bevor sie `qb_cubie.core.service_core`, `doc_frame` oder `qb_cubie.cli` laden. Da Python beim Submodul-Import immer `qb_cubie/__init__.py` ausführt, bewahrt nur PEP-562 `__getattr__` + `if TYPE_CHECKING:` sowohl `from qb_cubie import DocEnsurance` (Laufzeit & PEP-561-Consumer-MyPy) als auch die strikte Service-Isolation (`0` Service-Module in `sys.modules` nach reinem `import qb_cubie`).
- **Warum `test_pep561_packaging_contract.py` in `PHASE_RED` migrieren und `../../../../../../scripts/check_wheel.py` für `PHASE_GREEN` freigeben?** `test_pep561_packaging_contract.py:426` enthält den expliziten `RUN-1`-Guard `forbids_run6_exports_scope_leak` gegen dieselben 6 Symbole. Ohne Vorab-Migration in `PHASE_RED` müsste `PHASE_GREEN` eine Testdatei ändern (`PM1`-Verstoß!). Durch die saubere Phasentrennung (`PHASE_RED`: `tests/**/*.py` inkl. Migration des `RUN-1`-Guards; `PHASE_GREEN`: `src/**/*.py` + `../../../../../../scripts/check_wheel.py`) bleibt `PHASE_GREEN` unter striktem Test-Freeze (`0` Diff in `tests/`).
- **Warum für `CloudpickleCodec(isolation=...)` die Entfernung (Option A) statt `DeprecationWarning` (Option B) empfehlen?** `qb-cubie` befindet sich im pre-1.0-Stand (`v0.1.5`), alle `20+` Aufrufer im Repo verwenden bereits parameterloses `CloudpickleCodec()`, und `GUIDE_Contract-Semantics.md:212` wies `isolation=1` bereits explizit als wirkungslosen Platzhalter aus. Die Entfernung beseitigt die API-Schein-Invariante strukturell (`CloudpickleCodec(isolation=1)` wirft deterministisch `TypeError`), stellt 0-Argument-Parität zu `PickleCodec()` und `MSGspecCodec()` her und vermeidet eine zweite spätere Bereinigungsrunde. (Option B bleibt als klar dokumentierte Fallback-Alternative in `E4` auswählbar.)
- **Warum `disable` in `Pylint.__init__` mit `_validate_non_empty_str_sequence` mit-härten?** Das aktuelle `pylint.py:21` akzeptiert ungeschützt `Pylint(disable="C0114")` und baut daraus still `--disable=C,0,1,1,4` — exakt denselben Bare-String-Bug wie `excludes=".venv"` (`{'.', 'v', 'e', 'n'}`). Die Härtung mit `_validate_non_empty_str_sequence(disable, "disable")` schließt diese Lücke symmetrisch zu `Ruff(select=..., ignore=...)` bei 100 % Abwärtskompatibilität für `None`, `[]` und `list[str]`/`Sequence[str]`.
- **Warum die 3 toten `# type: ignore[import-untyped]` in `codecs.py:173, 184, 210` in `RUN-6` *nicht* mitlöschen?** `RUN-7` (`M4`) führt `MyPy(..., extra_args=["--warn-unused-ignores"])` als eigenes Gate ein; das bewusste Belassen dieser 3 Zeilen verhindert ein Scope-Leak zwischen `RUN-6` und `RUN-7` und erhält die reale Red-Phase-Kalibrierung für `RUN-7`.

---

## 2. Empirische Bestandsaufnahme (`[FAKT]`)

### 2.1 Betroffene Produktions- & Skript-Dateien sowie aktive Budgets

| Bereich | Datei | Ist-LOC | Ziel-LOC (Schätzung) | Harte Grenze | Restpuffer | Maßgebliche Gates |
| :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **EBT** | [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py) | `408` | ~`411` | `450` (`EBT_LINE_BUDGET`) / `500` | ~`+39` / `+89` | `test_ebt_modularization_contract.py`, `test_styleguide.py` (`FUNCTION_LIMIT = 20`) |
| **Exports** | [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py) | `81` | ~`104` | `500` | ~`+396` | `test_styleguide.py`, `test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py`, `test_pep561_packaging_contract.py`, `test_core_without_tk.py` |
| **Core-Symmetrie** | [`../../../../../../src/qb_cubie/core/__init__.py`](../../../../../../src/qb_cubie/core/__init__.py) | `84` | ~`96` | `500` | ~`+404` | `test_styleguide.py`, `test_ebt_modularization_contract.py` |
| **Codecs** | [`../../../../../../src/qb_cubie/core/arenas/codecs.py`](../../../../../../src/qb_cubie/core/arenas/codecs.py) | `352` | ~`342` | `500` | ~`+158` | `test_styleguide.py`, `test_ipc_codecs.py`, `test_security_arena_codec.py`, `test_pyvenv_workspace_isolation.py` |
| **Linter** | [`../../../../../../src/qb_cubie/core/linters/pylint.py`](../../../../../../src/qb_cubie/core/linters/pylint.py) | `107` | ~`122` | `500` | ~`+378` | `test_styleguide.py`, `test_pylint_analysis_integrity.py`, `test_linter.py`, `test_linter_ast.py`, `test_linter_excludes.py` |
| **Wheel-Check** | [`../../../../../../scripts/check_wheel.py`](../../../../../../scripts/check_wheel.py) | `444` | ~`465` | stdlib-only | — | `test_pep561_packaging_contract.py`, `test_wheel_slimming_contract.py` |

### 2.2 Verifizierte Ist-Befunde je Arbeitspaket

#### Paket 1 — `EBT.run() -> RunTrace` & `_DEFAULT_REPORTER` (`../../../../../../src/qb_cubie/core/ebt.py`)

- **`ebt.py:57`:** `reporter: Reporter[RunTrace] | None = PytestReporter(),` — Inline-Konstruktoraufruf im Default-Parameter (asymmetric zu `rbt.py:22, 48` `_DEFAULT_REPORTER = PytestReporter()` und `doc_ensurance.py:65, 140` `_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()`).
- **`reporter.py:46–68`:** `PytestReporter` hält ausschließlich `self.verbosity = 1` und `self.max_diff_items = 5` und mutiert in `report()` keinen Instanzzustand (erzeugt pro Fehlerfall ein frisches frozen `ReportContext`). Ein Modul-Singleton `_DEFAULT_REPORTER` ist daher zustandslos-sicher und verhält sich laufzeitidentisch zum bisherigen Default-Objekt (das Python ohnehin einmalig zur Klassendefinitionszeit auswertete).
- **`ebt.py:73, 77–85, 194–201, 304–309`:**
  - `self.run_trace: RunTrace | None = None` wird in `__init__` und `_initialize_results()` (Z. `144`) auf `None` gesetzt (erforderlich für abgebrochene Läufe, vgl. `test_ebt_run_isolation.py:156–169`).
  - `_evaluate_run()` (Z. `304–309`) weist `self.run_trace = RunTrace(...)` bedingungslos zu.
  - `_report()` (Z. `194–201`) prüft `if not self.run_trace: raise TypeError("STATE-GUARD: No run_trace found.")` und ruft dann `if self.reporter: self.reporter.report(self.run_trace)` auf; der Rückgabewert ist bislang `None`.
  - `run()` (Z. `77–85`) ruft `self._report()` auf und gibt `self.run_trace` (Typ `RunTrace | None`) zurück — dadurch muss jeder typisierte Aufrufer (`mypy`) unnötig `assert trace is not None` schreiben.
- **`rbt.py:63–70, 92–101` (Referenzmuster):** `RBT.run(self) -> ReviewTrace` delegiert `return self._report()`, und `RBT._report(self) -> ReviewTrace` speichert `self.review_trace = trace`, ruft `_dispatch_report` auf und gibt das lokale `trace` (`ReviewTrace`) zurück.
- **Aufrufer-Inventur in `../../../../../../src/qb_cubie` (`git grep`):** `0` Aufrufer von `EBT(...).run()` innerhalb von `../../../../../../src/qb_cubie` $\implies$ `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie` erzeugt `0` Unreachable-Fehler. Bestehende Tests mit `assert result is not None` bleiben laufzeit- und `mypy`-kompatibel (Standard-`mypy` ohne `--warn-unreachable`).

#### Paket 2 — Top-Level-Exports (`../../../../../../src/qb_cubie/__init__.py` & `scripts/check_wheel.py`)

- **Exakte Herkunft der 6 Zielsymbole (`[FAKT]`):**
  1. `RBT` $\leftarrow$ `src/qb_cubie/core/rbt.py:39` *(Modul `rbt` wird bereits in `__init__.py:18` eager importiert)*
  2. `HeadlessReviewer` $\leftarrow$ `src/qb_cubie/core/rbt.py:162` *(dto., stdlib-only)*
  3. `HumanReviewer` $\leftarrow$ `src/qb_cubie/core/rbt.py:192` *(dto., lädt `tkinter` erst lazy in `_load_tk()`, Z. `25–33`; `test_core_without_tk.py` bleibt 100 % grün)*
  4. `RunTrace` $\leftarrow$ `src/qb_cubie/core/protocols.py:287` *(Modul `protocols` wird bereits in `__init__.py:22–30` eager importiert)*
  5. `ArenaBuilder` $\leftarrow$ `src/qb_cubie/core/arenas/pyvenv.py:389` *(Modul `pyvenv` wird bereits in `__init__.py:20` eager importiert)*
  6. `DocEnsurance` $\leftarrow$ `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:131` *(re-exportiert in `core/services/doc_ensurance/__init__.py:5`; `doc_ensurance` importiert ausschließlich Core-/Stdlib-Module, keine optionalen `[linters]`-Pakete und kein `doc_frame`!)*
- **`[BLOCKER]` Service-Isolations- & Lazy-CLI-Gates gegen Eager-Import von `DocEnsurance`:**
  - `tests/tests_core/tests_services/test_service_architecture_gate.py:708` (`test_service_imports_in_isolation_with_siblings_blocked("doc_frame")`) blockiert `qb_cubie.core.services.doc_ensurance` via `sys.meta_path` und importiert `qb_cubie.core.services.doc_frame`.
  - `test_service_architecture_gate.py:941` (`test_service_core_imports_in_isolation_with_services_blocked`) und Z. `1078` (`test_service_core_cycle_2_imports_in_isolation_with_services_blocked`) blockieren `qb_cubie.core.services` und importieren `qb_cubie.core.service_core.*`.
  - `test_service_architecture_gate.py:1119` (`test_service_core_domain_neutral_modules_do_not_import_markdown`) blockiert `qb_cubie.core.service_core.markdown` (das von `doc_ensurance/_markdown_scanner.py:8` importiert wird!).
  - `tests/tests_core/tests_service_core/test_cli_spec_and_lazy_cli.py:70` (`_run_subprocess_with_blocked_modules`) blockiert `qb_cubie.core.services` beim Import von `qb_cubie.cli`.
  - **Konsequenz:** Nur PEP-562 `__getattr__` + `if TYPE_CHECKING:` in `../../../../../../src/qb_cubie/__init__.py` hält alle 5 Gates grün und bewahrt gleichzeitig `from qb_cubie import DocEnsurance`, `hasattr(qb_cubie, "DocEnsurance")` sowie PEP-561-Consumer-MyPy.
- **`[BLOCKER]` Bestehender `RUN-1`-Scope-Guard in `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`:**
  - Zeilen `35–37`: `FORBIDDEN_RUN6_EXPORTS = frozenset({"RBT", "HeadlessReviewer", "HumanReviewer", "RunTrace", "ArenaBuilder", "DocEnsurance"})`
  - Zeile `426`: `"forbids_run6_exports_scope_leak": required_set.isdisjoint(FORBIDDEN_RUN6_EXPORTS)`
  - F3-Baseline auf `test_pep561_packaging_contract.py` direkt gemessen: `.venv/bin/ruff check` $\to$ `All checks passed!`, `MYPYPATH=src .venv/bin/mypy` $\to$ `Success: no issues found in 1 source file`. Die Datei ist ohne Altlasten direkt in `PHASE_RED` aktualisierbar.
- **`scripts/check_wheel.py:24–78, 230–265, 324–383`:**
  - `REQUIRED_PUBLIC_BASE_EXPORTS` (Z. `24–55`) listet aktuell 30 Symbole (ohne die 6 `RUN-6`-Symbole).
  - `_CONSUMER_EXPORTS_SNIPPET` (Z. `57–72`) prüft bislang nur `AstLinter`, `CstLinter`, `EBT`, `MyPy`, `Pylint`, `PyVenv`, `Ruff`, `TempFS`, `WorldState` (und noch nicht `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`, `DocEnsurance` oder `trace: RunTrace = case.run()`).
  - `build_public_exports_probe` (Z. `230–247`) prüft `name in set(qb_cubie.__all__)` **und** `hasattr(qb_cubie, name)` — beides funktioniert nahtlos mit PEP-562 `__getattr__`!

#### Paket 3 — Codecs (`../../../../../../src/qb_cubie/core/arenas/codecs.py` — `M8`)

- **`MSGspecCodec._serialization_error` (`codecs.py:80–90`):**
  - **Live-Reproduktion auf `HEAD` (`4b10222d`):**
    ```text
    len(err.args): 2
    err.args[0]: '**It is strongly recommended to use stateless static methods or classmethods.**\nInstance rehydration via IPC is experimental and may fail for complex objects.\n\n'
    err.args[1]: "IPC Serialization Error: Encoding objects of type object is unsupported\n...\n> `PyVenv(codec=qb_cubie.CloudpickleCodec()`\n> Note: CloudpickleCodec cant isolate the host dependencies from the arena yet.)"
    ```
  - **Drei konkrete Defekte:** (1) Verirrtes Komma am Ende von Z. `83` $\to$ 2-Tupel in `TypeError.args` und rohes Tuple-`repr` in `str(err)`; (2) fehlende schließende Klammer in `` `PyVenv(codec=qb_cubie.CloudpickleCodec()` `` (Z. `88`); (3) Tippfehler `cant` und fehlplatzierte schließende Klammer `yet.)` in Z. `89`.
- **`CloudpickleCodec(isolation=...)` (`codecs.py:134–142, 172–181, 215–217`):**
  - `__init__(self, isolation: int = 1)` setzt lediglich `self.isolation = isolation`; `_serialize_payload` ruft bei `self.isolation >= 1` `_apply_dependency_isolation()` auf, dessen gesamter Rumpf `pass` ist (Z. `215–217`).
  - **Repo-weite Aufrufer-Inventur (`git grep "CloudpickleCodec("` über `../../../../../../src`, `tests/`, `docs/`, `scripts/`, `experiments/`):** `20+` Aufrufe, **alle 100 % parameterlos (`CloudpickleCodec()`)**, **`0` Aufrufe** mit `isolation=` und **`0` Zugriffe** auf `.isolation`.
  - Einzige Erwähnungen von `CloudpickleCodec(isolation=1)` in produktiven Dokumenten: `docs/core/GUIDE_Arena-Management.md:129` und `docs/core/GUIDE_Contract-Semantics.md:212` (jeweils als Warnhinweis auf den leeren Platzhalter).
- **Tote `# type: ignore[import-untyped]` in `codecs.py` (`[HINWEIS]` / `RUN-7`-Grenze):**
  - Gemessen mit `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores src/qb_cubie/core/arenas/codecs.py`: `codecs.py:160` (`load`) unterdrückt `[import-untyped]` für das gesamte Modul; die 3 Wiederholungen in Z. `173` (`_serialize_payload`), Z. `184` (`_register_modules`) und Z. `210` (`_unregister_modules`) sind `unused-ignore`. Diese gehören gezielt zu `RUN-7` (`M4`) und werden in `RUN-6` bewusst nicht entfernt, damit `RUN-7` ein echtes Red-Signal auf `codecs.py` behält.

#### Paket 4 — `Pylint`-Adapter (`../../../../../../src/qb_cubie/core/linters/pylint.py`)

- **Exakter Paritätsvergleich gegen `MyPy` (`mypy.py`) & `Ruff` (`ruff.py`):**

| Merkmal | `MyPy` (`mypy.py`) | `Ruff` (`ruff.py`) | `Pylint` Ist (`pylint.py`) | `Pylint` Soll (`RUN-6`) |
| :--- | :--- | :--- | :--- | :--- |
| **`executable` Guard** | `_validate_executable(executable)` $\to$ `Optional[tuple[str, ...]]` (`linter.py:66`) | Identisch | Ungeschützt (`self._executable = executable`, Z. `19`); `_resolve_executable` gibt mutierbare Original-Liste zurück (Z. `82`) | `_validate_executable(executable)` + `list(self._executable)` in `_resolve_executable` |
| **`excludes` in `__init__`** | `set(validate_str_sequence(excludes, "excludes", allow_none=True))` (`mypy.py:52`) | Identisch (`ruff.py:35`) | `set(excludes) if excludes else set()` (Z. `20`) — zerlegt bare `str` still in Zeichen! | `set(validate_str_sequence(excludes, "excludes", allow_none=True))` |
| **`register_excludes`** | `Sequence[str]` + `validate_str_sequence(..., allow_none=False)` (`mypy.py:64–66`) | Identisch (`ruff.py:46–48`) | `List[str]` ohne Guard (`self._excludes.update(excludes)`, Z. `28–30`) | `Sequence[str]` + `validate_str_sequence(excludes, "excludes", allow_none=False)` |
| **`disable`** | — | `select`/`ignore`: `_validate_non_empty_str_sequence` (`ruff.py:36–37`) | `disable if disable else []` (Z. `21`) — zerlegt bare `str` still in `--disable=C,0,1,1,4`! | `_validate_non_empty_str_sequence(disable, "disable")` $\to$ `tuple[str, ...]` |
| **`extra_args`** | Keyword-only `extra_args: Optional[Sequence[str]] = None`, validiert via `_validate_non_empty_str_sequence`, am Ende vor Target angehängt (`mypy.py:49, 57, 88`) | Identisch (`ruff.py:32, 39, 64`) | **Fehlt vollständig** | Keyword-only `extra_args: Optional[Sequence[str]] = None`, validiert via `_validate_non_empty_str_sequence`, am Ende von `_build_command` angehängt |
| **`--ignore-paths` Reihenfolge** | `sorted(self._excludes)` (`mypy.py:86`) | `sorted(self._excludes)` (`ruff.py:62`) | Unsortiertes Set (`pylint.py:46`) | `sorted(self._excludes)` (deterministische CLI-Argumente) |

- **Live-CLI-Verifikation (real `pylint 4.1.3`):** `pylint -f json --disable=C0114,C0116 --enable=unreachable --from-stdin mock_module` liefert Exit `4` und strukturiertes JSON mit `W0101` (`unreachable`) — bestätigt, dass `extra_args` am Ende von `_build_command` (nach `--disable` und `--ignore-paths`, vor `--from-stdin mock_module` bzw. `str(target)`) Überschreibungen wie `--disable=all` + `extra_args=["--enable=unreachable"]` (direkter Bedarf in `RUN-7`!) sauber trägt.
- **Abwärtskompatibilität bestehender Tests (`[FAKT]`):** Alle bestehenden `Pylint`-Aufrufe (`Pylint()`, `Pylint(excludes=["custom_dir"])`, `Pylint(disable=["C0114", "C0103"])`, `Pylint(executable=[sys.executable, "-m", "pylint"])`, `Pylint(executable="/absoluter/fake/pfad/zu/ruff_nirvana")`, `Pylint(executable="pylint-test-double")`) bestehen alle neuen Guards unverändert (`fake_path` ist ein nicht-leerer String und wirft beim Aufruf weiterhin `FileNotFoundError` in `test_linter_ast.py:94`).

---

## 3. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

### 3.1 Top-Level-Export von `DocEnsurance` (`E2`)

| Kriterium | **Option A (Standard-Empfehlung):** 5 Core-Symbole eager + `DocEnsurance` lazy via PEP-562 `__getattr__` + `if TYPE_CHECKING:` | **Option B:** Alle 6 Symbole eager in `../../../../../../src/qb_cubie/__init__.py` importieren | **Option C:** `DocEnsurance` vom Top-Level-Export ausnehmen (nur 5 Core-Symbole) |
| :--- | :--- | :--- | :--- |
| **Funktionalität & PEP-561** | `from qb_cubie import DocEnsurance`, `hasattr(qb_cubie, "DocEnsurance")`, `DocEnsurance in qb_cubie.__all__` und externes Consumer-`mypy` funktionieren zu 100 %. | Funktional identisch bei uneingeschränktem Import. | Verletzt `RUN-6.md:13` und `E5` (`GUTACHTEN.md:292`). |
| **Service-Isolation & Lazy-CLI** | **100 % gewahrt:** `import qb_cubie` lädt `0` Module aus `qb_cubie.core.services.*` und `0` `markdown.py`; alle 5 Isolations-Gates bleiben grün. | **`[BLOCKER]`** Bricht 5 bestehende Isolations-Gates (`test_service_architecture_gate.py` & `test_cli_spec_and_lazy_cli.py`) sofort! | Gewahrt, aber Ziel verfehlt. |
| **Wartbarkeit & Idiomatik** | Nutzt exakt das im Repo bereits etablierte PEP-562-Muster (`core/__init__.py:80–84`, `services/__init__.py:218–225`). | Zerstört die `C-250`–`C-256`-Service-Isolation. | Lässt Fremdprojekte weiter auf `qb_cubie.core.services` zugreifen. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Werkzeuge, die `__init__.py` nur statisch ohne `__all__`/`TYPE_CHECKING` parsen, könnten `__getattr__` übersehen; `mypy`, `pyright`, `importlib`, `hasattr` und `check_wheel.py` unterstützen PEP-562 vollständig. | `[RISIKO]` Vollständiger Verlust der Service-Entkopplung. | `[RISIKO]` Abweichung vom beschlossenen `E5`-Vertrag. |

### 3.2 Umgang mit `CloudpickleCodec(isolation=...)` (`E4`)

| Kriterium | **Option A (Standard-Empfehlung):** Saubere Entfernung von `isolation` und `_apply_dependency_isolation` | **Option B (Fallback-Alternative):** `DeprecationWarning` nur bei expliziter Übergabe von `isolation` (Sentinel-Default) | **Option C:** `isolation` behalten & per `STATE-GUARD` (`0 \| 1`) validieren |
| :--- | :--- | :--- | :--- |
| **Beseitigung der Schein-Invariante (`M8`)** | **Vollständig:** `CloudpickleCodec(isolation=1)` scheitert fail-fast mit `TypeError`; kein irreführender Parameter mehr in der Signatur. | Nur halbherzig: Parameter existiert weiter als No-op; Python unterdrückt `DeprecationWarning` außerhalb von `pytest`/`-W` standardmäßig. | **Verfehlt `M8`:** Validiert eine Option ohne jede Wirkung (bewahrt Tautologie aus `GUTACHTEN.md:236`). |
| **API-Symmetrie & Code-Komplexität** | **Optimal:** `PickleCodec()`, `MSGspecCodec()` und `CloudpickleCodec()` sind einheitlich 0-Argument-Codecs; `codecs.py` schrumpft um ~`10` LOC. | Behält `__init__`, Sentinel-Konstante und Warnlogik in `codecs.py` + erfordert zweiten Entfernungszyklus. | Unnötige Komplexität für toten Code. |
| **Kompatibilität** | `0` Aufrufer im Repo betroffen (`20+` nutzen `CloudpickleCodec()`). Im pre-1.0-Stand (`v0.1.5`) sauber über `../../../../../../CHANGELOG.md` dokumentiert. | Bewahrt weiche Abwärtskompatibilität für hypothetische externe `v0.1.5`-Aufrufer mit `CloudpickleCodec(isolation=1)`. | Keine Breaking Change, aber dauerhafte Irreführung. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Ein hypothetisches externes Skript auf `v0.1.5`, das trotz Doku-Warnung explizit `isolation=1` übergab, erhält `TypeError` und muss das wirkungslose Argument streichen. | `[RISIKO]` Zombie-Parameter überlebt in Signatur und Doku; Warnung kann außerhalb von `pytest` unbemerkt bleiben. | `[RISIKO]` Täuscht Sicherheit/Isolation vor, die nicht existiert. |

### 3.3 `Pylint`-Adapter-Härtung (`E6`)

| Kriterium | **Option A (Standard-Empfehlung):** Volle `MyPy`/`Ruff`-SSOT-Parität (`executable`, `excludes`, `register_excludes`, `disable`, keyword-only `extra_args`, `sorted(excludes)`) | **Option B:** Minimal-Guard nur auf `executable`, `excludes` und `extra_args` (ohne `disable`-Guard und ohne `sorted`) | **Option C:** Abstrakte gemeinsame Basisklasse `_SubprocessLinterBase` für `MyPy`/`Ruff`/`Pylint` |
| :--- | :--- | :--- | :--- |
| **Konsistenz & Fehlervermeidung** | Schließt alle Bare-String- und Empty-Token-Fallen inkl. `Pylint(disable="C0114")` und liefert deterministisches `--ignore-paths`; 100 % abwärtskompatibel. | Lässt `Pylint(disable="C0114")` still zu `--disable=C,0,1,1,4` zerfallen und behält nicht-deterministische Set-Reihenfolge. | Überzieht den Scope (`mypy.py` & `ruff.py` müssten angefasst werden, entgegen `RUN-6.md:15`). |
| **Umfang & Risiko** | Kompakt (~`+15` LOC in `pylint.py`, ~`122/500` LOC), `0` Änderungen an `mypy.py`/`ruff.py`/`linter.py`. | Minimal kleiner (~`+10` LOC), aber merkliche Rest-Asymmetrie. | Großer Umbau über 4 Dateien ohne unmittelbaren Nutzen. |
| **Zentrale Bruchstelle (`[RISIKO]`)** | `[RISIKO]` Hypothetischer Aufrufer mit `Pylint(disable=[""])` oder `Pylint(disable="C0114")` wird nun fail-fast abgewiesen — exakt gewünschtes `STATE-GUARD`-Verhalten. | `[RISIKO]` Verdeckter Bare-String-Bug bei `disable` überlebt. | `[RISIKO]` Regressionsrisiko in bereits gehärteten `MyPy`/`Ruff`-Adaptern. |

---

## 4. Falsifizierbare Kernhypothesen (`H1`–`H4`)

### `H1` — `EBT.run() -> RunTrace` & `_DEFAULT_REPORTER` (Symmetrie zu `RBT`)

- **(a) Beobachteter Ist-Befund (`[FAKT]`):** `src/qb_cubie/core/ebt.py:57` verwendet `reporter = PytestReporter()` als Inline-Default; `EBT.run()` (Z. `77–85`) ist als `-> RunTrace | None` typisiert, obwohl `_evaluate_run()` (Z. `304–309`) `self.run_trace` stets setzt und `_report()` (Z. `198–199`) bei `None` sofort `TypeError("STATE-GUARD: No run_trace found.")` wirft.
- **(b) Hypothese & Soll-Skizze:** Wird `_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()` auf Modulebene in `ebt.py` definiert, in `EBT.__init__` als Default gebunden und `EBT._report(self) -> RunTrace` / `EBT.run(self) -> RunTrace` (analog `rbt.py:63–70, 92–101`) umgestellt:
  ```text
  _DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()

  def run(self) -> RunTrace:
      """Execute a fresh run and return a detached historical snapshot."""
      __tracebackhide__ = True
      started = self._start_run()
      self._arrange()
      self._validate()
      self._run_duration = time.perf_counter() - started
      return self._report()

  def _report(self) -> RunTrace:
      """Evaluate the run, dispatch the trace to the reporter, and return it."""
      __tracebackhide__ = True
      self._evaluate_run()
      if self.run_trace is None:
          raise TypeError("STATE-GUARD: No run_trace found.")
      trace = self.run_trace
      if self.reporter:
          self.reporter.report(trace)
      return trace
  ```
  so liefert `EBT.run()` sowohl statisch (`mypy` intern & extern über PEP-561) als auch zur Laufzeit garantiert ein nicht-`None` `RunTrace`, bewahrt `self.run_trace is None` bei Abbrüchen und bleibt innerhalb `EBT_LINE_BUDGET < 450`.
- **(c) Gegenhypothese / Risiko:** (1) `mypy --warn-unreachable` könnte `if self.run_trace is None:` fälschlich als unerreichbar melden; (2) ein eigener Reporter könnte `self.run_trace` während `report()` überschreiben; (3) geteilter `_DEFAULT_REPORTER` könnte Zustand zwischen EBT-Läufen leaken. (Entkräftung: `self.run_trace` ist `RunTrace | None` und wird durch `_evaluate_run()` interprozedural nicht eingeengt; lokales `trace` schützt gegen Reporter-Mutation; `PytestReporter.report()` ist zustandslos.)
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn (i) `typing.get_type_hints(EBT.run)["return"] is not RunTrace`, (ii) Consumer-`mypy` `trace: RunTrace = EBT(...).run(); ok: bool = trace.evaluation` ohne `None`-Guard abweist, (iii) `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie` einen Fehler meldet, (iv) `inspect.signature(EBT.__init__).parameters["reporter"].default is not ebt._DEFAULT_REPORTER`, oder (v) `ebt.py` `>= 450` LOC erreicht.

### `H2` — Top-Level-Exports inkl. lazy `DocEnsurance` & Consumer-Contract (`check_wheel.py`)

- **(a) Beobachteter Ist-Befund (`[FAKT]`):** `../../../../../../src/qb_cubie/__init__.py` und `scripts/check_wheel.py::REQUIRED_PUBLIC_BASE_EXPORTS` fehlen `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`, `DocEnsurance`. Zugleich erzwingen 5 Isolations-Gates, dass ein Import von `qb_cubie` (bzw. `qb_cubie.core.service_core` / `doc_frame` / `cli`) keine Service-Module unter `qb_cubie.core.services.*` lädt.
- **(b) Hypothese & Soll-Skizze:** Exportiert `../../../../../../src/qb_cubie/__init__.py` die 5 Core-Symbole (`RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`) direkt aus bestehenden Core-Imports sowie `DocEnsurance` über `if TYPE_CHECKING:` + PEP-562 `__getattr__`:
  ```text
  if TYPE_CHECKING:
      from .core.services.doc_ensurance import DocEnsurance as DocEnsurance

  def __getattr__(name: str) -> Any:
      """Lazily resolve top-level service exports without loading services on core import."""
      if name == "DocEnsurance":
          return getattr(import_module(".core.services.doc_ensurance", __name__), "DocEnsurance")
      raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
  ```
  (plus symmetrische Aufnahme der 5 Core-Symbole in `../../../../../../src/qb_cubie/core/__init__.py` sowie Ergänzung der 6 Symbole in `scripts/check_wheel.py::REQUIRED_PUBLIC_BASE_EXPORTS` & `_CONSUMER_EXPORTS_SNIPPET`), so sind alle 6 Symbole top-level importier- und typprüfbar, ohne `qb_cubie.core.services` beim Basisimport, ohne `doc_frame` beim `DocEnsurance`-Import und ohne `tkinter` beim Core-Import zu laden. `DocFrame` bleibt nicht in `qb_cubie.__all__` und nicht auf `qb_cubie` auflösbar.
- **(c) Gegenhypothese / Risiko:** (1) `from qb_cubie import DocEnsurance` könnte `qb_cubie.core.services.doc_frame` mitziehen; (2) `import qb_cubie` könnte versehentlich `qb_cubie.core.services` laden und einen der 5 Isolations-Tests brechen; (3) `hasattr(qb_cubie, "DocEnsurance")` in `check_wheel.py` könnte im Core-Wheel ohne `[linters]` scheitern; (4) `test_core_without_tk.py` könnte durch `HumanReviewer`-Export scheitern.
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn (i) im frischen Subprozess `import qb_cubie` irgendein `qb_cubie.core.services*`-Modul in `sys.modules` hinterlässt, (ii) `from qb_cubie import DocEnsurance` mit blockiertem `qb_cubie.core.services.doc_frame` scheitert, (iii) einer der 5 Tests in `test_service_architecture_gate.py` / `test_cli_spec_and_lazy_cli.py` oder `test_core_without_tk.py` fehlschlägt, (iv) `DocFrame` in `qb_cubie.__all__` oder `hasattr(qb_cubie, "DocFrame")` wahr ist, oder (v) offline Consumer-`mypy` (`test_ebt_mp6_offline_consumer_mypy_accepts_installed_qb_cubie`) mit allen 6 neuen Exports scheitert.

### `H3` — Codec-Bereinigung (`MSGspecCodec._serialization_error` & `CloudpickleCodec` `M8`)

- **(a) Beobachteter Ist-Befund (`[FAKT]`):** `MSGspecCodec._serialization_error` (`codecs.py:80–90`) übergibt 2 Strings (`len(exc.args) == 2`) mit fehlerhaftem Codebeispiel `PyVenv(codec=qb_cubie.CloudpickleCodec()` und Typo `cant ... yet.)`. `CloudpickleCodec` (`codecs.py:138–141, 175–176, 215–217`) trägt einen wirkungslosen Parameter `isolation: int = 1` samt leerem `_apply_dependency_isolation()`.
- **(b) Hypothese & Soll-Skizze:** Wird `_serialization_error` zu einem einzelnen sauber formatierten String zusammengezogen (mit balanciertem `` `PyVenv(codec=qb_cubie.CloudpickleCodec())` `` und korrektem Text) und `isolation` + `_apply_dependency_isolation` aus `CloudpickleCodec` entfernt:
  ```text
  @staticmethod
  def _serialization_error(error: TypeError) -> TypeError:
      return TypeError(
          "**It is strongly recommended to use stateless static methods or classmethods.**\n"
          "Instance rehydration via IPC is experimental and may fail for complex objects.\n\n"
          f"IPC Serialization Error: {error}\n\n"
          "By default, the MSGspecCodec supports only primitive data types.\n"
          "Since the payload contains complex objects (e.g., in the target instance's __dict__ or as an argument),\n"
          "**simplify the payload** or explicitly assign a more capable codec to the arena for complex support:\n"
          "> `PyVenv(codec=qb_cubie.CloudpickleCodec())`\n"
          "> Note: CloudpickleCodec cannot isolate host dependencies from the arena yet."
      )
  ```
  so liefern Fehler in `MSGspecCodec.dump()` eine lesbare 1-Argument-`TypeError`-Meldung mit syntaktisch gültigem Hinweis, `CloudpickleCodec()` funktioniert unverändert für alle bestehenden IPC-/Arena-Tests, und `CloudpickleCodec(isolation=1)` wird deterministisch per `TypeError` abgewiesen.
- **(c) Gegenhypothese / Risiko:** (1) Bestehender Test oder Code könnte auf `exc.args` als 2-Tupel oder auf `CloudpickleCodec().isolation` zugreifen (durch Repo-Vollinventur bereits auf `0` Treffer geprüft); (2) das Entfernen von `__init__` könnte das Pickling von `CloudpickleCodec()` in `EBT(..., multiprocessing=True)` verändern (standardmäßig ist eine parameterlose Klasse ohne `__init__` sogar noch trivialer picklbar als mit `__dict__`).
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn (i) `MSGspecCodec.dump()` bei nicht-serialisierbarem Objekt `len(exc.args) != 1` oder ein unausbalanciertes `PyVenv(codec=qb_cubie.CloudpickleCodec()` liefert, (ii) `CloudpickleCodec(isolation=1)` oder `CloudpickleCodec(0)` still ohne `TypeError` akzeptiert wird, (iii) `hasattr(CloudpickleCodec(), "isolation")` oder `hasattr(CloudpickleCodec, "_apply_dependency_isolation")` wahr bleibt, oder (iv) ein bestehender Test in `../../../../../../tests/tests_core/tests_arenas` regrediert.

### `H4` — `Pylint`-Adapter-Parität zu `MyPy` & `Ruff`

- **(a) Beobachteter Ist-Befund (`[FAKT]`):** `src/qb_cubie/core/linters/pylint.py:13–48, 79–85` hat keine `STATE-GUARD`-Validierung für `executable`, `excludes`, `register_excludes` und `disable`, unterstützt kein `extra_args` und gibt `--ignore-paths` in nicht-deterministischer Set-Reihenfolge aus.
- **(b) Hypothese & Soll-Skizze:** Wird `Pylint` an die SSOT-Helfer aus `..linter` und `..service_core.guards` angeschlossen:
  ```text
  def __init__(
      self,
      executable: Optional[Union[str, Sequence[str]]] = None,
      excludes: Optional[Sequence[str]] = None,
      disable: Optional[Sequence[str]] = None,
      *,
      extra_args: Optional[Sequence[str]] = None,
  ) -> None:
      self._executable = _validate_executable(executable)
      self._excludes = set(validate_str_sequence(excludes, "excludes", allow_none=True))
      self._disable = _validate_non_empty_str_sequence(disable, "disable")
      self._extra_args = _validate_non_empty_str_sequence(extra_args, "extra_args")
  ```
  mit `register_excludes(self, excludes: Sequence[str]) -> None:` (`validate_str_sequence(excludes, "excludes", allow_none=False)`), deterministischem `[f".*{excl}.*" for excl in sorted(self._excludes)]`, `cmd.extend(self._extra_args)` am Ende von `_build_command()` und `list(self._executable)` in `_resolve_executable()`, so erreicht `Pylint` vollständige Konfigurations-, Guard- und `Linter`-Protokoll-Parität zu `MyPy` und `Ruff`.
- **(c) Gegenhypothese / Risiko:** (1) `AstLinter` könnte `register_excludes(list[str])` aufrufen und auf Typkonflikt mit `Sequence[str]` laufen (nein: `Sequence[str]` ist kontravariant breiter als `list[str]`, identisch zu `MyPy`/`Ruff`); (2) ein bestehender Test könnte `Pylint(disable=...)` oder `Pylint(excludes=...)` mit einem Generator oder String aufrufen (Inventur ergab ausschließlich `list[str]` oder `None`); (3) `extra_args` könnte das JSON-Format brechen, falls Nutzer `-f text` übergeben — das existierende `_read_analysis()` fängt ungültiges JSON bereits fail-closed als `RuntimeError("... Invalid JSON analysis")` ab!
- **(d) Objektives Falsifikationskriterium:** Widerlegt, wenn (i) ungültige `executable` (`""`, `"   "`, `[]`, `[""]`, `123`, `[123]`), `excludes` (`".venv"`, `b".venv"`, `{".venv": True}`, `[123]`), `register_excludes` (`".venv"`, `None`, `[123]`), `disable` (`"C0114"`, `[""]`, `[123]`) oder `extra_args` (`"--enable=unreachable"`, `[""]`, `["   "]`, `[123]`) nicht deterministisch `TypeError`/`ValueError` mit `"STATE-GUARD:"` auslösen, (ii) `extra_args` im realen `pylint`-Lauf (z. B. `disable=["all"], extra_args=["--enable=unreachable"]`) `W0101` nicht meldet oder an falscher Position nach dem Target landet, oder (iii) ein bestehender Test in `../../../../../../tests/tests_core/tests_linters` fehlschlägt.

---

## 5. Vier-Säulen-Meta-QA (vor dem Test-Freeze in `PHASE_RED`)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Top-Level-Exports & Isolation:** Ein positiver Test `from qb_cubie import DocEnsurance` prüft **nicht**, dass `import qb_cubie` allein `qb_cubie.core.services` *unloaded* lässt — im Gegenteil würde derselbe Prozess nach `from qb_cubie import DocEnsurance` das Modul bereits in `sys.modules` führen! Deshalb müssen positive Import-Auflösung und negative Lazy-Isolation in **getrennten frischen Subprozessen** geprüft werden (1. Subprozess: nur `import qb_cubie` + `assert` auf Abwesenheit von `qb_cubie.core.services*`; 2. Subprozess: `doc_frame` blockiert + `from qb_cubie import DocEnsurance`; 3. Negativ-Test: `DocFrame` nicht in `qb_cubie.__all__` und `getattr(qb_cubie, "DocFrame")` wirft `AttributeError`).
- **`EBT.run()`-Typisierung:** Ein reiner Laufzeit-Test `isinstance(EBT(...).run(), RunTrace)` wäre bereits auf dem alten Code **grün** (`RunTrace` ist schon immer der Laufzeitwert!). Die positive Typ-Aussage erfordert sowohl `typing.get_type_hints(EBT.run)["return"] is RunTrace` als auch einen echten `mypy`-Consumer-Check (`trace: RunTrace = case.run(); ok: bool = trace.evaluation`) ohne `None`-Narrowing.
- **`MSGspecCodec._serialization_error`:** Nur `pytest.raises(TypeError)` subsumiert **nicht** `len(exc.args) == 1` oder balancierte Klammern — der neue Test muss explizit `len(exc.args) == 1`, `str(exc) == exc.args[0]`, `not str(exc).startswith("('")` sowie den korrigierten Snippet-String `` `PyVenv(codec=qb_cubie.CloudpickleCodec())` `` prüfen.

### Säule 2 — Prädikatenlogische Tautologien

- **Tautologie-Beseitigung in `M8`:** Der bisherige Zustand `CloudpickleCodec(isolation=1)` erzeugte eine API-Tautologie (`isolation=0` und `isolation=1` waren ununterscheidbar). Der neue Test prüft keine tautologische ODER-Bedingung, sondern strikt: `CloudpickleCodec()` gelingt (`returns` Instanz) **und** `CloudpickleCodec(isolation=1)` / `CloudpickleCodec(0)` wirft `TypeError` **und** weder `.isolation` noch `._apply_dependency_isolation` existieren.
- **Kein ODER-Verwaschen bei `Pylint`-`STATE-GUARD`s:** Jeder ungültige Eingabetyp prüft exakt den erwarteten Exception-Typ (`TypeError` vs. `ValueError`, niemals `(TypeError, ValueError)`) mit `match=r"STATE-GUARD:"` — exakt wie `test_mypy_options.py:368–445` und `test_ruff.py:613–692`.
- **Unbekanntes Attribut bei PEP-562 `__getattr__`:** Ein fehlerhaftes `__getattr__`, das still `None` zurückgäbe, darf nicht durch ein weiches `assert not ...` durchrutschen; es wird explizit `with pytest.raises(AttributeError)` auf `qb_cubie.DocFrame` und `qb_cubie.__nonexistent_run6_symbol__` geprüft.

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Real-Subprozess-Probe für `Pylint(extra_args=...)`:** Ein reiner Mock auf `subprocess.run` könnte zwar die Flag-Reihenfolge prüfen, aber eine inkompatible Flag-Position gegenüber realem `pylint` übersehen. Deshalb kombiniert `PHASE_RED` deterministische Mock-Tests (exakte `cmd`-Liste inkl. sortierter `--ignore-paths`, `str`- und `Path`-Target, Mutabilitätsschutz auf übergebener `executable`-Liste) **plus** mindestens einen echten `pylint`-Subprozess-Test (`Pylint(disable=["all"], extra_args=["--enable=unreachable"])` auf Code mit unerreichbarem Zweig $\to$ exakt `W0101` + Gegenprobe mit ungültigem `extra_args=["--definitely-unknown-pylint-flag"]` $\to$ `RuntimeError`).
- **`PHASE_RED`-Kompatibilität für `mypy` (F3):** Neue Aufrufe wie `Pylint(extra_args=...)` oder `from qb_cubie import RBT, DocEnsurance` würden in `PHASE_RED` (bevor `../../../../../../src` geändert ist) bei direktem statischem Import/Aufruf das F3-Gate (`MYPYPATH=src mypy <neue_tests>`) zum Scheitern bringen! **Verbindliches F3-Muster aus `test_mypy_options.py:20–23` & `test_ruff.py`:** Dynamischer Factory-Helper `_build_pylint(*args: Any, **kwargs: Any) -> Any` bzw. `getattr(qb_cubie, name)` in `PHASE_RED`-Unit-Tests, während der echte statische `mypy`-Vertrag für `from qb_cubie import ...` und `trace: RunTrace = case.run()` über `_CONSUMER_POSITIVE_SNIPPET` in `test_pep561_packaging_contract.py` als String an den isolierten Offline-Consumer-`mypy` übergeben wird (bleibt in `PHASE_RED` F3-sauber und schlägt erst im Testlauf deterministisch ROT fehl!).

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-R6-1`–`M-R6-14`)

| ID | Plausibler Defekt / Mutant | Betroffene Datei | Pflicht-Prüfkriterium in `PHASE_RED` (deterministisch **ROT** vor `PHASE_GREEN`) |
| :-: | :--- | :--- | :--- |
| **`M-R6-1`** | `EBT.run()` bleibt als `RunTrace \| None` annotiert | `../../../../../../src/qb_cubie/core/ebt.py` | `get_type_hints(EBT.run)["return"] is RunTrace` + Offline-Consumer-MyPy mit `trace: RunTrace = case.run(); ok: bool = trace.evaluation` |
| **`M-R6-2`** | `EBT.__init__` nutzt weiter inline `PytestReporter()` statt Modul-Singleton `_DEFAULT_REPORTER` | `../../../../../../src/qb_cubie/core/ebt.py` | `hasattr(ebt_mod, "_DEFAULT_REPORTER")`, `isinstance(ebt_mod._DEFAULT_REPORTER, PytestReporter)`, `inspect.signature(EBT.__init__).parameters["reporter"].default is ebt_mod._DEFAULT_REPORTER`, zwei `EBT`-Instanzen teilen denselben Default-Reporter (analog `rbt._DEFAULT_REPORTER`) |
| **`M-R6-3`** | `EBT._report()` gibt `None` zurück oder bricht bei Reporter-Mutation von `self.run_trace` | `../../../../../../src/qb_cubie/core/ebt.py` | Direkter Vertrag: `EBT.run()` liefert das erzeugte `RunTrace` selbst dann als nicht-`None`, wenn ein Custom-Reporter `case.run_trace = None` setzt; bei Abbruch vor `_report()` bleibt `case.run_trace is None` |
| **`M-R6-4`** | Eines der 6 neuen Symbole fehlt in `qb_cubie.__all__` oder ist nicht auf `qb_cubie` auflösbar | `../../../../../../src/qb_cubie/__init__.py` | Identitätsprüfung aller 6 Symbole gegen ihre Quellmodule (`qb_cubie.RBT is rbt.RBT`, …, `qb_cubie.DocEnsurance is doc_ensurance.DocEnsurance`) + `__all__`-Vollständigkeit + `core/__init__.py`-Symmetrie der 5 Core-Symbole |
| **`M-R6-5`** | `DocEnsurance` wird eager in `qb_cubie/__init__.py` importiert und verletzt Service-Isolation | `../../../../../../src/qb_cubie/__init__.py` | Frischer Subprozess `import qb_cubie` $\implies$ `0` `qb_cubie.core.services*`-Module in `sys.modules`; zweiter Subprozess mit blockiertem `doc_frame` $\implies$ `from qb_cubie import DocEnsurance` gelingt ohne `doc_frame`-Leak |
| **`M-R6-6`** | `DocFrame` rutscht versehentlich in `qb_cubie.__all__` oder `__getattr__` (`E9`-Verletzung) | `../../../../../../src/qb_cubie/__init__.py`, `scripts/check_wheel.py` | `"DocFrame" not in qb_cubie.__all__`, `"DocFrame" not in REQUIRED_PUBLIC_BASE_EXPORTS`, `getattr(qb_cubie, "DocFrame")` wirft `AttributeError` |
| **`M-R6-7`** | `../../../../../../scripts/check_wheel.py` (`REQUIRED_PUBLIC_BASE_EXPORTS` & `_CONSUMER_EXPORTS_SNIPPET`) wird nicht aktualisiert | `../../../../../../scripts/check_wheel.py` | Aktualisiertes `test_ebt_mp4_public_base_exports_contract_matches_current_init` prüft alle 6 `RUN-6`-Symbole in `REQUIRED_PUBLIC_BASE_EXPORTS` + `test_ebt_mp6_offline_consumer_mypy_accepts_installed_qb_cubie` prüft Consumer-MyPy-Auflösung aller 6 Symbole & `EBT.run() -> RunTrace` |
| **`M-R6-8`** | `MSGspecCodec._serialization_error` behält 2-Tupel-Argument oder fehlende `)` | `../../../../../../src/qb_cubie/core/arenas/codecs.py` | Unit- & `MSGspecCodec.dump()`-Vertrag: `len(exc.args) == 1`, `str(exc) == exc.args[0]`, `not str(exc).startswith("('")`, enthält `` `PyVenv(codec=qb_cubie.CloudpickleCodec())` `` und Original-Fehlermeldung |
| **`M-R6-9`** | `CloudpickleCodec(isolation=...)` oder `_apply_dependency_isolation` verbleibt als No-op | `../../../../../../src/qb_cubie/core/arenas/codecs.py` | `CloudpickleCodec()` gelingt; `CloudpickleCodec(isolation=1)` & `CloudpickleCodec(0)` werfen `TypeError`; `"isolation" not in inspect.signature(CloudpickleCodec).parameters`; `not hasattr(CloudpickleCodec, "_apply_dependency_isolation")` |
| **`M-R6-10`** | `Pylint.__init__` akzeptiert ungültige `executable` (`""`, `"   "`, `[]`, `[""]`, `123`, `[123]`) oder teilt mutierbare Liste | `../../../../../../src/qb_cubie/core/linters/pylint.py` | Parametrisierter `STATE-GUARD`-Test (`TypeError`/`ValueError`, `match=r"STATE-GUARD:"`) + Mutabilitäts-Test: `exe = ["pylint-a"]; p = Pylint(executable=exe); exe.append("--bad")` verändert `_resolve_executable()` nicht |
| **`M-R6-11`** | `Pylint.__init__` oder `register_excludes` akzeptiert bare `str`/`bytes`/`dict`/Nicht-Str-Elemente | `../../../../../../src/qb_cubie/core/linters/pylint.py` | Parametrisierte `STATE-GUARD`-Tests (`TypeError`, `match=r"STATE-GUARD:"`) für `excludes=` und `register_excludes(...)` analog `test_mypy_options.py:387–445` |
| **`M-R6-12`** | `Pylint.__init__` akzeptiert ungültige `disable` oder `extra_args` (bare `str`, `""`, `"   "`, Nicht-Str) | `../../../../../../src/qb_cubie/core/linters/pylint.py` | Parametrisierte `STATE-GUARD`-Tests (`TypeError`/`ValueError`, `match=r"STATE-GUARD:"`) für `disable=` und `extra_args=` |
| **`M-R6-13`** | `Pylint` hängt `extra_args` nicht oder an falscher Position an, oder sortiert `--ignore-paths` nicht | `../../../../../../src/qb_cubie/core/linters/pylint.py` | Mock-Subprozess-Test (exakte `cmd`-Liste für `str` & `Path`: `[-f, json, --disable=..., --ignore-paths=.*a_dir.*,.*z_dir.*, *extra_args, target]`) + Real-`pylint`-Subprozess (`disable=["all"], extra_args=["--enable=unreachable"]` meldet `W0101`) |
| **`M-R6-14`** | `Pylint` mit ungültigem CLI-Flag in `extra_args` schluckt Fehler oder veröffentlicht leere Diagnosen | `../../../../../../src/qb_cubie/core/linters/pylint.py` | Real-`pylint`-Subprozess mit `extra_args=["--definitely-unknown-pylint-flag"]` wirft `RuntimeError` (Exit `32`, `run_trace is None`) |

---

## 6. Gate-Kollisions- & Generalisierungsprobe

| Aktives Gate | Prüfpunkt für `RUN-6` | Ergebnis der Vorab-Probe |
| :--- | :--- | :--- |
| **`../../../../../../tests/test_styleguide.py`** (`MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20`, 1-Zeilen-Docstrings) | `ebt.py` (~`411` LOC), `__init__.py` (~`104` LOC), `core/__init__.py` (~`96` LOC), `codecs.py` (~`342` LOC), `pylint.py` (~`122` LOC). Alle neuen/geänderten Funktionen liegen deutlich `<= 15` Body-Zeilen; alle Docstrings einzeilig. | **Kollisionsfrei** |
| **`../../../../../../tests/tests_meta/test_ebt_modularization_contract.py`** (`EBT_LINE_BUDGET = 450`, DAG, Legacy-Star-Import, keine internen Exporte) | `ebt.py` ~`411 < 450` LOC (`+39` Puffer); `_DEFAULT_REPORTER` beginnt mit `_` (leakt weder in `__all__` noch in `from ebt import *`); keine privaten `_ebt*`-Symbole in `__all__`. | **Kollisionsfrei** |
| **`../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py`** & **`test_cli_spec_and_lazy_cli.py`** (5 Isolations-Proben) | `DocEnsurance` in `../../../../../../src/qb_cubie/__init__.py` ausschließlich lazy über PEP-562 `__getattr__` + `if TYPE_CHECKING:`; `import qb_cubie` lädt `0` Service-Module; `from qb_cubie import DocEnsurance` lädt nur `doc_ensurance`, nicht `doc_frame`. | **Kollisionsfrei (nach `E2`)** |
| **`../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`** (`M-P4` & `M-P6`) | `FORBIDDEN_RUN6_EXPORTS` (Z. `35–37, 426`) wird in `PHASE_RED` auf `RUN6_REQUIRED_EXPORTS` + `FORBIDDEN_DOCFRAME_EXPORTS` migriert; `_CONSUMER_POSITIVE_SNIPPET` prüft die 6 neuen Exports + `EBT.run() -> RunTrace`. Datei ist bereits F3-sauber (`0` Ruff/MyPy-Altlasten). | **Kollisionsfrei (nach `E3`)** |
| **`../../../../../../tests/tests_core/test_core_without_tk.py`** & **`../../../../../../tests/wheel/smoke_installed.py`** | `HumanReviewer` importiert `tkinter` erst lazy bei `.review()`; `DocEnsurance` nutzt ausschließlich Core-/Stdlib-Abhängigkeiten; `smoke_installed.py:54` (`all(hasattr(qb_cubie, name) for name in qb_cubie.__all__)`) besteht im Core-Wheel ohne `[linters]` und ohne `tk`. | **Kollisionsfrei** |
| **`MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie`** & **`ruff check src/`** & **`pylint src/qb_cubie`** | `0` `EBT.run()`-Aufrufer in `../../../../../../src/qb_cubie`; `self.run_trace: RunTrace | None` bleibt im `_report()`-Guard erreichbar; `pylint.py` nutzt `Sequence[str]` (kontravariant zum `Linter`-Protokoll `list[str]`); `_DEFAULT_REPORTER` eliminiert B008. | **Kollisionsfrei** |
| **Generalisierungsprobe** | (1) PEP-562-Lazy-Export-Muster in `__init__.py` skaliert für künftige Service-Exports ohne `service_core`-Kopplung; (2) `Pylint(disable=["all"], extra_args=["--enable=unreachable"])` bedient unmittelbar das `RUN-7`-Dogfooding in `../../../../../../tests/test_lint.py`; (3) `EBT.run() -> RunTrace` entspricht 1:1 `RBT.run() -> ReviewTrace`. | **Bestanden** |

---

## 7. Entscheidungsmatrix (`E1`–`E8`) — *Consent-by-Exception*

Für den Folge-Knoten genügt **`EMPFEHLUNGEN: ALLE`** (gemäß [`RUN-6.md:26`](RUN-6.md#L26)) plus eventuelle explizite Abweichungen:

| ID | Gestaltungsfrage | **Standard-Empfehlung (`EMPFEHLUNGEN: ALLE`)** | Alternative(n) & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **`EBT.run()`-Signatur & Default-Reporter (`ebt.py`)** | **`_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()`** auf Modulebene + `EBT.__init__(..., reporter: Reporter[RunTrace] \| None = _DEFAULT_REPORTER)` + `EBT._report(self) -> RunTrace` + `EBT.run(self) -> RunTrace` (gibt lokales `trace` zurück; `self.run_trace` bleibt `RunTrace \| None` für Abbrüche). | *Nur `run()`-Signatur ändern ohne `_report()`-Rückgabe:* Erfordert doppelten `None`-Check in `run()` oder unsicheren `cast` und verliert Schutz gegen Reporter-Mutation. |
| **`E2`** | **Top-Level-Exports & Service-Isolation (`__init__.py` & `core/__init__.py`)** | **`../../../../../../src/qb_cubie/__init__.py`:** `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder` eager + **`DocEnsurance` strikt lazy via PEP-562 `__getattr__` + `if TYPE_CHECKING:`** (alle 6 in `__all__`; `DocFrame` explizit **nicht** exportiert). **`../../../../../../src/qb_cubie/core/__init__.py`:** Die 5 Core-Symbole symmetrisch ergänzen (`DocEnsurance` verbleibt dort über lazy `core.services`). | *(a) Eager-Import von `DocEnsurance`:* Bricht 5 Isolations-Gates (`[BLOCKER]`). *(b) `core/__init__.py` unverändert lassen:* Lässt `qb_cubie.core` leicht asymmetrisch zu `qb_cubie`, ohne funktionale Regression. |
| **`E3`** | **`../../../../../../scripts/check_wheel.py` & `test_pep561_packaging_contract.py` (`PM1`-Vermeidung)** | **`PHASE_RED`:** `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` migriert `FORBIDDEN_RUN6_EXPORTS` $\to$ `RUN6_REQUIRED_EXPORTS` + `FORBIDDEN_DOCFRAME_EXPORTS` und erweitert `_CONSUMER_POSITIVE_SNIPPET` (6 neue Exports + `trace: RunTrace = case.run()`). **`PHASE_GREEN`-Allowlist:** explizit **`src/**/*.py` + `scripts/check_wheel.py`** (`REQUIRED_PUBLIC_BASE_EXPORTS` & `_CONSUMER_EXPORTS_SNIPPET` aktualisieren; **`0` Edits in `tests/`**!). | *`../../../../../../scripts/check_wheel.py` nicht in `RUN-6` aktualisieren:* `M-P4` prüft neue Top-Level-Exports im Wheel nicht und verletzt `RUN-6.md:13`. |
| **`E4`** | **`CloudpickleCodec(isolation=...)`-Bereinigung (`codecs.py`, `M8`)** | **Option A — Saubere Entfernung:** `__init__(self, isolation: int = 1)` und `_apply_dependency_isolation()` vollständig entfernen (`CloudpickleCodec()` ist parameterlos wie `PickleCodec()` & `MSGspecCodec()`, `CloudpickleCodec(isolation=1)` wirft `TypeError`). | *Option B (`DeprecationWarning` bei expliziter Übergabe via Sentinel-Default):* Bewahrt weiche Rückwärtskompatibilität für hypothetische externe `v0.1.5`-Aufrufer, behält aber Zombie-Parameter bis zur späteren Entfernung. |
| **`E5`** | **`MSGspecCodec._serialization_error` & tote `# type: ignore`-Grenze (`codecs.py`)** | **1-String-`TypeError`-Fix** (`len(exc.args) == 1`, korrigiertes `` `PyVenv(codec=qb_cubie.CloudpickleCodec())` ``, korrigierter Text `cannot isolate host dependencies ...`). Die 3 toten `# type: ignore[import-untyped]` (`codecs.py:173, 184, 210`) bleiben **bewusst für `RUN-7` (`M4`) unberührt**. | *Die 3 `# type: ignore` schon in `RUN-6` löschen:* Nimmt `RUN-7` (`M4`) drei reale Red-Phase-Ziele weg und vermischt `RUN-6` mit `RUN-7`. |
| **`E6`** | **`Pylint`-Adapter-Härtung (`pylint.py`)** | **Volle `MyPy`/`Ruff`-SSOT-Parität:** `_validate_executable`, `validate_str_sequence` auf `excludes` & `register_excludes(Sequence[str])`, `_validate_non_empty_str_sequence` auf `disable` & neues keyword-only `extra_args`, `sorted(self._excludes)` in `--ignore-paths`, `extra_args` am Ende von `_build_command`, `list(self._executable)` in `_resolve_executable`. | *`disable` unvalidiert lassen:* Lässt `Pylint(disable="C0114")` weiter still zu `--disable=C,0,1,1,4` zerfallen. |
| **`E7`** | **Test-Zuschnitt in `PHASE_RED` (F3-sauber)** | **1 bestehende Meta-Datei aktualisieren** (`../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`, bereits F3-sauber) **+ 4 frische, fokussierte Vertragsdateien anlegen:** `tests/tests_core/tests_ebt/test_ebt_api_symmetry.py`, `tests/tests_meta/test_public_exports_contract.py`, `tests/tests_core/tests_arenas/test_codecs_contracts.py`, `tests/tests_core/tests_linters/test_pylint_options.py`. | *Tests an ältere Dateien (`test_ipc_codecs.py`, `test_linter_ast.py`) anhängen:* Riskiert F3-Kollisionen mit Alt-Testcode ohne fachlichen Gewinn. |
| **`E8`** | **`LIVING_DOCS`-Handoff-Umfang** | Synchronisation von **`../../../../../../README.md`** (`Ruff`-Installationshinweis + Top-Level-`RBT`-Import), **`../../../../../../CHANGELOG.md`** (`[Unreleased]`), **`../../../../../core/GUIDE_Linter.md`** (`Pylint`-Optionen/`extra_args`/`STATE-GUARD`s), **`../../../../../core/GUIDE_Arena-Management.md`** (`ArenaBuilder`-Top-Level-Import + bereinigter `CloudpickleCodec`-Abschnitt), **`../../../../../core/GUIDE_Contract-Semantics.md`** (`EBT.run() -> RunTrace` + `CloudpickleCodec`-Abschnitt) sowie optional Top-Level-Import-Hinweis in `GUIDE_RBT-Usage-Pattern.md` & `GUIDE_DocEnsurance.md`. | *Nur `../../../../../../README.md` + `CHANGELOG.md`:* Würde in `GUIDE_Arena-Management.md:73, 129` und `GUIDE_Contract-Semantics.md:212` nachweislich veraltete Hinweise (`CloudpickleCodec(isolation=1)` und alter `ArenaBuilder`-Importpfad) stehen lassen (`PM4`-Risiko!). |

---

## 8. Übergabe-Hinweise für `PHASE_RED`, `PHASE_GREEN` & `LIVING_DOCS`

### 8.1 `PHASE_RED` (Allowlist: ausschließlich `tests/**/*.py`)

1. **Bestehende Meta-Datei aktualisieren (bereits 100 % F3-sauber):**
   - [`../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`](../../../../../../tests/tests_meta/test_pep561_packaging_contract.py):
     - Ersetze `FORBIDDEN_RUN6_EXPORTS` (Z. `35–37`) und `"forbids_run6_exports_scope_leak"` (Z. `426`) durch `RUN6_REQUIRED_EXPORTS = frozenset({"RBT", "HeadlessReviewer", "HumanReviewer", "RunTrace", "ArenaBuilder", "DocEnsurance"})` (Prüfung `RUN6_REQUIRED_EXPORTS.issubset(required_set)`) und `FORBIDDEN_DOCFRAME_EXPORTS = frozenset({"DocFrame"})` (Prüfung `required_set.isdisjoint(FORBIDDEN_DOCFRAME_EXPORTS)`).
     - Erweitere `_CONSUMER_POSITIVE_SNIPPET` (Z. `49–65`) um `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`, `DocEnsurance` sowie `trace: RunTrace = case.run(); _ok: bool = trace.evaluation`.
2. **Vier neue, F3-saubere Vertragsdateien anlegen (decken `M-R6-1`–`M-R6-14` ab):**
   - `../../../../../../tests/tests_core/tests_ebt/test_ebt_api_symmetry.py` (`pytestmark = pytest.mark.ebt`): `M-R6-1`, `M-R6-2`, `M-R6-3` (`get_type_hints(EBT.run)`, `_DEFAULT_REPORTER`-Identität & -Singleton-Sharing, nicht-`None`-Rückgabe selbst bei Reporter-Mutation von `self.run_trace`, Abbruch-Kontrolle `run_trace is None`).
   - `../../../../../../tests/tests_meta/test_public_exports_contract.py` (`pytestmark = pytest.mark.meta`): `M-R6-4`, `M-R6-5`, `M-R6-6` (Identitätsprüfung aller 6 Top-Level-Symbole + 5 `core`-Symbole, Subprozess-Probe `import qb_cubie` ohne `qb_cubie.core.services*`-Leak, Subprozess-Probe `from qb_cubie import DocEnsurance` mit blockiertem `doc_frame`, Negativ-Probe `DocFrame` & unbekanntes Attribut $\to$ `AttributeError`).
   - `../../../../../../tests/tests_core/tests_arenas/test_codecs_contracts.py` (`pytestmark = pytest.mark.arena`): `M-R6-8`, `M-R6-9` (`MSGspecCodec._serialization_error` & realer `MSGspecCodec.dump()`-Fehler auf nicht-serialisierbarem Objekt mit `len(exc.args) == 1` und balanciertem Snippet; `CloudpickleCodec()` positiv + `CloudpickleCodec(isolation=1)`/`CloudpickleCodec(0)` $\to$ `TypeError`, keine `isolation`-Signatur/`_apply_dependency_isolation`).
   - `../../../../../../tests/tests_core/tests_linters/test_pylint_options.py` (`pytestmark = pytest.mark.linter`): `M-R6-10`, `M-R6-11`, `M-R6-12`, `M-R6-13`, `M-R6-14` (`STATE-GUARD`-Parametrisierungen für `executable`, `excludes`, `register_excludes`, `disable`, `extra_args`; Mutabilitätsschutz für `executable`-Liste; Mock-`cmd`-Reihenfolge inkl. `sorted(excludes)` & `extra_args` für `str` & `Path`; realer `pylint`-Subprozess mit `disable=["all"], extra_args=["--enable=unreachable"]` $\to$ `W0101` und unbekanntem Flag $\to$ `RuntimeError`).
3. **F3- & Red-Phase-Abnahme:**
   - Alle dynamischen Aufrufe auf noch nicht existierende Signaturen (`_build_pylint`, `getattr(qb_cubie, ...)`) so formulieren, dass `.venv/bin/ruff check <geänderte_tests>` und `MYPYPATH=src .venv/bin/mypy <geänderte_tests>` **`0` Fehler** melden.
   - Bestandstests grün, neue `RUN-6`-Verträge deterministisch **ROT**, `git diff --name-only` zeigt `src=0`, `scripts=0`, `docs=0`.

### 8.2 `PHASE_GREEN` (Allowlist: `src/**/*.py` + explizit freigegebenes `../../../../../../scripts/check_wheel.py`; `tests/**/*.py = 0`, `docs = 0`)

1. **`../../../../../../src/qb_cubie/core/ebt.py`:** `_DEFAULT_REPORTER: Final[PytestReporter] = PytestReporter()`, Default in `__init__`, `_report(self) -> RunTrace`, `run(self) -> RunTrace`. (`~411/450` LOC.)
2. **`../../../../../../src/qb_cubie/__init__.py` & `src/qb_cubie/core/__init__.py`:** 5 Core-Symbole eager exportieren (`RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder`); in `../../../../../../src/qb_cubie/__init__.py` zusätzlich `DocEnsurance` per `if TYPE_CHECKING:` + PEP-562 `__getattr__` + `__all__` (ohne `DocFrame`).
3. **`../../../../../../scripts/check_wheel.py`:** `REQUIRED_PUBLIC_BASE_EXPORTS` um die 6 Symbole erweitern; `_CONSUMER_EXPORTS_SNIPPET` um alle 6 Symbole und `trace: RunTrace = case.run()` erweitern (stdlib-only bewahren!).
4. **`../../../../../../src/qb_cubie/core/arenas/codecs.py`:** `MSGspecCodec._serialization_error` auf 1-String-Meldung mit balanciertem `` `PyVenv(codec=qb_cubie.CloudpickleCodec())` `` korrigieren; `CloudpickleCodec.__init__`, `if self.isolation >= 1:` und `_apply_dependency_isolation` entfernen; die 3 toten `# type: ignore[import-untyped]` (Z. `173, 184, 210`) unverändert für `RUN-7` belassen.
5. **`../../../../../../src/qb_cubie/core/linters/pylint.py`:** Importe aus `..linter` & `..service_core.guards`, Guards auf `executable`, `excludes`, `register_excludes`, `disable`, keyword-only `extra_args`, `sorted(self._excludes)` in `_build_command`, `cmd.extend(self._extra_args)` vor Target, `list(self._executable)` in `_resolve_executable`.
6. **Pflicht-Abnahme `PHASE_GREEN`:**
   - Funktionale Suite + Meta-Gates: `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`
   - Gezielt verifizieren: `test_styleguide.py`, `test_ebt_modularization_contract.py`, `test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py`, `test_pep561_packaging_contract.py`, `test_core_without_tk.py`
   - Statische Prüfer: `.venv/bin/ruff check src/ scripts/check_wheel.py`, `.venv/bin/pylint src/qb_cubie`, `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie`
   - Beobachtender Doku-Check (ohne `../../../../..`-Edits): `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`
   - Schreibgrenze: `git diff --name-only` enthält ausschließlich geänderte Dateien unter `../../../../../../src` + `scripts/check_wheel.py` (`tests=0`, `docs=0`).

### 8.3 `LIVING_DOCS` (Allowlist: `docs/**/*.md`, `../../../../../../README.md`, `CHANGELOG.md`; `src=0`, `tests=0`, `scripts=0`)

| Zieldatei | Konkrete Aktualisierung (gegen realen Code aus `PHASE_GREEN` abgleichen — `PM4`) |
| :--- | :--- |
| [`../../../../../../README.md`](../../../../../../README.md) | Z. `76–80`: `Ruff`-Installationshinweis ergänzen (bewusst optional außerhalb `[linters]`, z. B. `uv add ruff` / `uv pip install ruff`, konsistent zu `GUIDE_Linter.md:10`). Z. `163`: `from qb_cubie import HeadlessReviewer, RBT` als kanonischen Top-Level-Import nutzen. |
| [`../../../../../../CHANGELOG.md`](../../../../../../CHANGELOG.md) | Unter `## [Unreleased]` strukturierte Einträge (`Added`/`Changed`/`Fixed`/`Removed`/`Documentation`) für `RUN-6` (`E5`, `M8`, `H-G2`): 6 Top-Level-Exports inkl. lazy `DocEnsurance`, `EBT.run() -> RunTrace` & `_DEFAULT_REPORTER`, `MSGspecCodec._serialization_error`-Fix, Entfernung des wirkungslosen `CloudpickleCodec(isolation=...)`-Parameters, `Pylint`-`STATE-GUARD`s & `extra_args`. |
| [`../../../../../core/GUIDE_Linter.md`](../../../../../core/GUIDE_Linter.md) | Abschnitt `1.4` (`Pylint`, Z. `133–153`): `extra_args` und `STATE-GUARD`-Parität (`executable`, `excludes`, `disable`, `extra_args`) symmetrisch zu Abschnitt `1.5` (`MyPy`) & `1.6` (`Ruff`) dokumentieren. |
| [`../../../../../core/GUIDE_Arena-Management.md`](../../../../../core/GUIDE_Arena-Management.md) | Z. `73, 77`: Top-Level-Import `from qb_cubie import ArenaBuilder, CloudpickleCodec` dokumentieren; Z. `129`: veralteten Hinweis auf `CloudpickleCodec(isolation=1)` aktualisieren (parameterloser Konstruktor, keine Host-Dependency-Isolation). |
| [`../../../../../core/GUIDE_Contract-Semantics.md`](../../../../../core/GUIDE_Contract-Semantics.md) | Z. `52–56`: `EBT.run() -> RunTrace` symmetrisch zu `RBT.run() -> ReviewTrace` festhalten; Z. `212`: veralteten Hinweis auf `CloudpickleCodec(isolation=1)` aktualisieren. |
| [`../../../../../core/GUIDE_RBT-Usage-Pattern.md`](../../../../../core/GUIDE_RBT-Usage-Pattern.md) & [`../../../../../services/GUIDE_DocEnsurance.md`](../../../../../services/GUIDE_DocEnsurance.md) | Optional/schlank: Einstiegs-Hinweis auf die neuen Top-Level-Exports `from qb_cubie import RBT, HeadlessReviewer, HumanReviewer` bzw. `from qb_cubie import DocEnsurance` ergänzen (bestehende Modulpfade bleiben gültig). |

---

## 9. Verifikationstabelle (Knoten `NODE_HYPOTHESIS`)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight-Triage (`PM5`)** | `git status --short && git log -n 1 --oneline` | Sauberer Working Tree, `HEAD = 4b10222d` |
| **Modul- & Budget-Vermessung** | `wc -l src/qb_cubie/__init__.py src/qb_cubie/core/__init__.py src/qb_cubie/core/ebt.py src/qb_cubie/core/arenas/codecs.py src/qb_cubie/core/linters/pylint.py scripts/check_wheel.py` | `__init__.py=81`, `core/__init__.py=84`, `ebt.py=408 (<450)`, `codecs.py=352`, `pylint.py=107`, `check_wheel.py=444` |
| **Live-Probe `M8` (`MSGspecCodec`)** | `.venv/bin/python -c "from qb_cubie import MSGspecCodec; ..."` | `len(err.args) == 2`, fehlende `)` auf Z. `88`, Typo `cant ... yet.)` auf Z. `89` bestätigt |
| **Aufrufer- & Gate-Audit** | `git grep` über `CloudpickleCodec(`, `isolation`, `Pylint(`, `EBT(`, `run_trace`, `FORBIDDEN_RUN6_EXPORTS` + Prüfung von `test_service_architecture_gate.py`, `test_cli_spec_and_lazy_cli.py`, `test_pep561_packaging_contract.py` | `0` `isolation=`-Aufrufer; `0` `EBT.run()`-Aufrufer in `../../../../../../src`; 5 Service-Isolations-Gates (`E2`) und `FORBIDDEN_RUN6_EXPORTS` (`E3`) vorab erkannt |
| **Real-`Pylint` `extra_args`-Probe** | `.venv/bin/python -c "... pylint -f json --disable=C0114,C0116 --enable=unreachable --from-stdin mock_module"` | Exit `4`, JSON mit `W0101` (`unreachable`) bestätigt |
| **F3-Baseline & `unused-ignore`-Check** | `.venv/bin/ruff check tests/tests_meta/test_pep561_packaging_contract.py`, `MYPYPATH=src .venv/bin/mypy tests/tests_meta/test_pep561_packaging_contract.py`, `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores ...` | `test_pep561_packaging_contract.py` 100 % F3-sauber (`0` Fehler); `codecs.py:173, 184, 210` als `RUN-7`-`unused-ignore` verifiziert |
| **`DocFrame`-Sync (2× idempotent)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-6.md` | Verifiziert (2. Lauf: `Updated 0 file(s)`) |
| **`DocFrame`-Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-6.md --format text` | Verifiziert (Exit `0`, `0` Diagnosen) |
| **`DocEnsurance`-Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-6.md --format text` | Verifiziert (Exit `0`, `0` Diagnosen) |
| **Schreibgrenzen-Nachweis** | `git status --short` | Ausschließlich `` untracked; `0` Diff in `../../../../../../src`, `tests/`, `scripts/`, produktiven `docs/`, Root-`*.md` |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[Auftrag `RUN-6.md`](RUN-6.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [Knoten `NODE_HYPOTHESIS`](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [Linter-Handbuch](../../../../../core/GUIDE_Linter.md) • [Arena-Handbuch](../../../../../core/GUIDE_Arena-Management.md)
<!-- /qb:frame -->
