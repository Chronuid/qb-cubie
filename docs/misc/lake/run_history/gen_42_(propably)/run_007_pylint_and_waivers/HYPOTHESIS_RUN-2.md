<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese (`RUN-2`): Zentrale symbolbezogene Lint-Waivers & striktes Inline-Suppression-Verbot in `../../../../../../src` & `tests/`

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 06. Dezember 2026, ~13:50 (UTC)
- **Modus:** Modus A — Pre-Red-Entwurf (`NODE_HYPOTHESIS`, vor `PHASE_RED`)
- **Synthesebasis:** `RUN-2.md`, `tests/test_lint.py`, `tests/test_styleguide.py`, `tests/tests_meta/test_public_exports_contract.py`, `src/qb_cubie/core/linter.py`, `src/qb_cubie/core/linters/{__init__,mypy,pylint,ruff}.py`, `src/qb_cubie/core/linters/rules/suppression.py`, `pyproject.toml`, empirische Läufe von `NoInlineSuppressionRule`, `ruff check --ignore-noqa` & `mypy --warn-unused-ignores`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `f4c2caf1`)
- **Git-Log:** `f4c2caf1` ("docs(linter): document Pylint dot-path normalization under PYTHONPATH")

---

```text
Knoten: HYPOTHESIS (Modus A — Pre-Red-Entwurf) für RUN-2
Scope: Rein lesende Vermessung und falsifizierbarer Entwurf für V1–V3 & LIVING_DOCS.
Schreibgrenze: Ausschließlich docs/misc/runs/run_007_pylint_and_waivers/HYPOTHESIS_RUN-2.md
(0 Änderungen an src/, tests/, pyproject.toml und produktiven docs/).
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

Die empirische Bestandsaufnahme auf Basis von Commit `f4c2caf1` bestätigt exakt **19** Inline-Suppressions in `../../../../../../src/qb_cubie` und **19** Inline-Suppressions in `tests/` (exkl. `tests/.arenas/`) — deckt jedoch **vier kritische Fakten** auf, die ohne Vorab-Messung in `PHASE_RED` oder `PHASE_GREEN` zu unerwarteten Gate-Brüchen geführt hätten:

1. **Zwei bisher unkommentierte `BLE001`-Stellen in `../../../../../../src/qb_cubie` (`[RISIKO]` $\to$ aufgelöst):** Ein realer Lauf von `ruff check --isolated --ignore-noqa --select E4,E7,E9,F,BLE001,S102,B010 src/qb_cubie` liefert **15** statt 13 Treffer: Zusätzlich zu den 12 bisher mit `# noqa` versehenen semantischen Stellen (`10× BLE001`, `1× S102`, `1× B010`) und `1× F403` (`docframe.py:3`) existieren zwei legitime `except Exception`-Grenzen ohne bisherigen `# noqa`-Kommentar in `src/qb_cubie/core/_ebt_evaluation.py:229` (`filesystem_entry`) und `src/qb_cubie/core/ebt.py:295` (`EBT._cleanup_arena`). Nach struktureller Beseitigung von `F403` (`docframe.py:3`) decken exakt **13** zentrale, symbolbezogene `LintWaiver`-Einträge alle **14** legitimen Ruff-Treffer ab (`_TaskFailure.__reduce__` bündelt 2 `BLE001`-Stellen in derselben Methode).
2. **13 tote `unused-ignore`-Altlasten & `I001`-Importblock in `../../../../../../tests` (`[FAKT]`):** Alle **13** `# type: ignore[arg-type]`-Kommentare in `../../../../../../tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` werden von `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores` bereits heute als tote `unused-ignore`-Fehler gemeldet und lassen sich ersatzlos löschen; Zeile 215 (`getattr(pattern, "optional_foot") # noqa: B009`) wird direkt `pattern.optional_foot`. Alle übrigen 5 `tests/`-Suppressions lassen sich sauber ohne jede Inline-Suppression und ohne `pyproject.toml`-Vorlauf in `PHASE_RED` beseitigen (inkl. `I001`-Importsortierung in `test_doc_rule_edge_cases.py` für Ruff `0.17.4` `F3`).
3. **Relative `mypy_path`-CWD-Falle & `../../../../../../pyproject.toml`-SSOT (`[BLOCKER]` $\to$ aufgelöst):** `tests/test_lint.py::_build_mypy` übergibt `--config-file <tmp_path>/mypy.ini`, weshalb MyPy eine bloße `[tool.mypy]`-Konfiguration in `../../../../../../pyproject.toml` im Test-Gate ignorieren würde. Umgekehrt löst MyPy relatives `mypy_path = "src"` in `pyproject.toml` relativ zum *CWD* (nicht zur Datei) auf. Lösung (`E5`): `pyproject.toml` deklariert `[tool.mypy]` + `[[tool.mypy.overrides]]` für `cloudpickle` und `loky` als SSOT (erfordert explizite Freigabe von `pyproject.toml` in der `PHASE_GREEN`-Allowlist); `_build_mypy` liest die Overrides per Stdlib-`tomllib` aus `pyproject.toml` ein und kombiniert sie mit absolutem `mypy_path = PROJECT_ROOT / "src"`.
4. **Styleguide-Limit auf `../../../../../../src/qb_cubie/core/linter.py` (`[RISIKO]` $\to$ aufgelöst):** `linter.py` umfasst bereits **425** von maximal **500** erlaubten Modulzeilen (`../../../../../../tests/test_styleguide.py`: `MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20`). Deshalb wird die First-Class-Waiver-Engine (`V1`) als rein Stdlib-basiertes Geschwistermodul `src/qb_cubie/core/linters/waivers.py` gebaut, schlank in `AstLinter` integriert (`~445` LOC in `linter.py`) und abwärtskompatibel sowie export-symmetrisch re-exportiert.

---

## 2. Empirische Bestandsaufnahme (`Ist`)

Alle Messungen erfolgten rein lesend auf Commit `f4c2caf1` (`git status --short` zeigte ausschließlich `?? docs/misc/runs/run_007_pylint_and_waivers/`).

### 2.1 Vollständige Inventur `../../../../../../src/qb_cubie` (19 Inline-Suppressions + 2 neu entdeckte `BLE001`-Stellen)

| # | Datei & Zeile | Umschließendes AST-Symbol | Aktueller Ist-Befund | Ziel-Strategie (`RUN-2`) |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `src/qb_cubie/core/_execution.py:26` | `CaptureTarget.__call__` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 2 | `src/qb_cubie/core/arenas/_tempfs_runner.py:23` | `_prepare_transport` | `# type: ignore[import-untyped]` (`cloudpickle`) | Zentrales `[tool.mypy.overrides]` in `../../../../../../pyproject.toml` |
| 3 | `src/qb_cubie/core/arenas/_tempfs_runner.py:33` | `_call_target` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 4 | `src/qb_cubie/core/arenas/_tempfs_runner.py:40` | `_serialize_result` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 5 | `src/qb_cubie/core/arenas/codecs.py:155` | `CloudpickleCodec.load` | `# type: ignore[import-untyped]` (`cloudpickle`) | Zentrales `[tool.mypy.overrides]` in `../../../../../../pyproject.toml` |
| 6 | `src/qb_cubie/core/arenas/tempfs.py:12` | `<module>` | `# type: ignore[import-untyped]` (`cloudpickle`) | Zentrales `[tool.mypy.overrides]` in `../../../../../../pyproject.toml` |
| 7 | `src/qb_cubie/core/multiprocessors.py:10` | `<module>` | `# type: ignore[import-untyped]` (`cloudpickle`) | Zentrales `[tool.mypy.overrides]` in `../../../../../../pyproject.toml` |
| 8 | `src/qb_cubie/core/multiprocessors.py:15` | `<module>` | `# type: ignore[import-untyped]` (`loky`) | Zentrales `[tool.mypy.overrides]` in `../../../../../../pyproject.toml` |
| 9 | `src/qb_cubie/core/multiprocessors.py:33` | `_TaskFailure.__reduce__` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, gemeinsam mit #10) |
| 10 | `src/qb_cubie/core/multiprocessors.py:37` | `_TaskFailure.__reduce__` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, gemeinsam mit #9) |
| 11 | `src/qb_cubie/core/multiprocessors.py:49` | `_restore_task_failure` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 12 | `src/qb_cubie/core/multiprocessors.py:424` | `MultiprocessRunner._run` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 13 | `src/qb_cubie/core/multiprocessors.py:465` | `MultiprocessRunner._cleanup` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 14 | `src/qb_cubie/core/reporter.py:397` | `JsonReporter._description` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 15 | `src/qb_cubie/core/service_core/rules.py:250` | `FileCheckRunner._resolve_reporter` | `# type: ignore[return-value]` | **Strukturell eliminiert:** `_UnsetReporterType` Sentinel + `isinstance` |
| 16 | `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:102` | `_execute_single_step` | `# noqa: S102` (`exec(...)`) | Zentraler `LintWaiver` (`S102`, `tool="Ruff"`) |
| 17 | `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:103` | `_execute_single_step` | `# noqa: BLE001` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) |
| 18 | `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:262` | `DocEnsurance._configure_arena` | `# noqa: B010` (`setattr(arena, "timeout", ...)`) | Zentraler `LintWaiver` (`B010`, `tool="Ruff"`) |
| 19 | `src/qb_cubie/core/services/docframe.py:3` | `<module>` | `# noqa: F403` (`from .doc_frame import *`) | **Strukturell eliminiert:** explizite Re-Exports + literales `__all__` (70 Symbole) |
| **+1** | `src/qb_cubie/core/_ebt_evaluation.py:229` | `filesystem_entry` | *(neu unter `BLE001`)* `except Exception as error:` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) — User-Prädikat-Grenze |
| **+2** | `src/qb_cubie/core/ebt.py:295` | `EBT._cleanup_arena` | *(neu unter `BLE001`)* `except Exception as cleanup_error:` | Zentraler `LintWaiver` (`BLE001`, `tool="Ruff"`) — Teardown-`add_note`-Schutz |

*Zusatzbefund `DocEnsurance._configure_arena` (`B010`):* `Arena` in `src/qb_cubie/core/protocols.py:218` deklariert bewusst kein `timeout`-Attribut (optionale Laufzeit-Erweiterung konkreter Arenen wie `TempFS`/`PyVenv`). Eine direkte Zuweisung `arena.timeout = timeout` würde MyPy `[attr-defined]` auslösen; `isinstance`-Narrowing auf ein Teilprotokoll würde benutzerdefinierte Arenen ohne initiales `timeout`-Attribut im Laufzeitverhalten verändern. Der zentrale `B010`-Waiver auf `DocEnsurance._configure_arena` bewahrt das exakte Verhalten und validiert zugleich `B010` im Dogfooding (`V2`).

### 2.2 Vollständige Inventur `../../../../../../tests` exkl. `.arenas/` (19 Inline-Suppressions in 5 Dateien)

| Datei | Zeilen & Anzahl | Befund (`Ist`) | Suppression-freie Lösung in `PHASE_RED` |
| :--- | :--- | :--- | :--- |
| `../../../../../../tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` | Z. 215 (`1× # noqa: B009`) | `getattr(pattern, "optional_foot")` (Relikt vor Implementierung von `optional_foot`) | Direktzugriff `return pattern.optional_foot` |
| `../../../../../../tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` | Z. 269, 342, 384, 415, 454, 461, 550, 558, 610, 673, 756, 815, 854 (`13× # type: ignore[arg-type]`) | Alle **13** sind durch `mypy --warn-unused-ignores` bestätigte tote `unused-ignore`-Kommentare | Ersatzlos entfernen |
| `../../../../../../tests/tests_core/tests_services/tests_doc_frame/test_docframe_rules_and_guards.py` | Z. 136 (`# type: ignore[arg-type]`), Z. 138 (`# type: ignore[list-item]`) | Absichtlich ungültige Typen `12345` und `["not_a_pattern"]` für `STATE-GUARD`-Tests | Lokale typisierte `Any`-Variablen (`invalid_target: Any = 12345`, `invalid_pattern: Any = ["not_a_pattern"]`); `Any` ist bereits importiert |
| `../../../../../../tests/tests_core/tests_arenas/test_ebt_hydration_boundaries.py` | Z. 16 (`# type: ignore[import-untyped]`) | `import cloudpickle` nur verwendet für `Path(cloudpickle.__file__).parent` in Z. 28 | Stdlib `importlib.util.find_spec("cloudpickle")` + `assert spec is not None and spec.origin is not None` + `Path(spec.origin).parent` (100 % typisiert bereits in `PHASE_RED` ohne `../../../../../../pyproject.toml`-Änderung!) |
| `../../../../../../tests/tests_core/tests_arenas/resource_cases/runner.py` | Z. 105 (`# noqa: BLE001`) | `except BaseException as error:` im isolierten Oracle-Runner | `# noqa: BLE001 -` entfernen, reinen Erklärungskommentar behalten (`# Report every remote failure to the independent oracle`) |
| `../../../../../../tests/tests_core/tests_services/tests_doc_ensurance/test_doc_rule_edge_cases.py` | Z. 305 (`# noqa: BLE001`) + Z. 3–22 (`I001`) | `except BaseException as exc:` in `_capture_base_exception`; Standard-Ruff `0.17.4` meldet zusätzlich `I001` im Importblock | `# noqa: BLE001` durch normalen Kommentar ersetzen + Importblock (Z. 3–22) sortieren, damit `F3` (`.venv/bin/ruff check <geänderte_tests>`) sauber mit `0` Diagnosen besteht |

*Verifikation der Top-Level-Tests:* `.venv/bin/ruff check --no-fix --isolated --ignore-noqa --select E4,E7,E9,F,BLE001,S102,B010 tests/test_*.py` liefert `All checks passed!` (`0` Diagnosen). Das bestehende Gate `pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py` läuft grün (`31 passed`).

### 2.3 Relevante Struktur-, Stil- und API-Gates (`Ist`)

- **`../../../../../../tests/test_styleguide.py`:** `MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20` (physische Codezeilen im Rumpf ohne Signatur/Docstring/Kommentare), streng einzeilige Docstrings für Module, Klassen und Funktionen unter `../../../../../../src`.
  - `../../../../../../src/qb_cubie/core/linter.py`: **425** Zeilen (nur noch 75 Zeilen Puffer).
  - `../../../../../../src/qb_cubie/core/service_core/rules.py`: **287** Zeilen.
  - `../../../../../../src/qb_cubie/core/services/docframe.py`: **11** Zeilen (nach expliziten 70 Re-Exports ~160 Zeilen, 0 Funktionen).
- **`../../../../../../tests/tests_meta/test_public_exports_contract.py`:** Prüft Eindeutigkeit von `qb_cubie.__all__` und `qb_cubie.core.__all__`, Symmetrie der Core-Exports sowie strikte Lazy-Isolation von `DocEnsurance` (Import von `qb_cubie` darf weder `qb_cubie.core.services`, `qb_cubie.core.service_core.markdown` noch `tkinter` laden).
- **`../../../../../../src/qb_cubie/core/linters`:** `Ruff.name == "Ruff"`, `Pylint.name == "Pylint"`, `MyPy.name == "Mypy"`, `SourceLinter.name == "Source-Linter"`, `CstLinter.name == "CST-Linter"`. Bei In-Memory-Strings liefern die Backends `file_path` als `"-"` (Ruff), `"mock_module"` (Pylint), `"<string>"` (MyPy) bzw. `"IN_MEMORY"` (SourceLinter/CstLinter).

---

## 3. Konkurrierende Makro-Konzepte (A vs. B vs. C)

| Kriterium | Konzept A: Minimal-Eingriff (`per-file-ignores` + Test-Hilfsfunktion) | Konzept B: Ausgewogene System-Lösung (`waivers.py` + `AstLinter`-Integration + `../../../../../../pyproject.toml`-SSOT) *(Empfohlen)* | Konzept C: Streng formalisierter Ausbau (externes `.cubie-waivers.toml` + CLI + Zeilen-Hashes) |
| :--- | :--- | :--- | :--- |
| **Erfüllung `V1` (First-Class-API)** | `[BLOCKER]` Verfehlt `V1`: weder wiederverwendbarer `qb_cubie`-Baustein noch symbolbezogen. | Erfüllt `V1` vollständig: `LintWaiver` + AST-Symbol-Resolver + `CUBIE-WAIVER-STALE` direkt in `AstLinter` (Stdlib-only). | Erfüllt `V1`, überzieht aber Scope um Dateiformat, Parser und CLI-Subkommandos. |
| **Schutz gegen Nachbar-Leaks** | `[RISIKO]` Dateiebene (`per-file-ignores`) schluckt Fehler in Nachbarfunktionen desselben Moduls. | Exaktes umschließendes qualifiziertes AST-Symbol (`func`, `Class.method`, `outer.inner`); `symbol=None` strikt auf Modulebene begrenzt. | Hoch, aber Zeilen-Hashes brechen bei harmlosen Formatierungen (`[RISIKO]` Wartungs-Churn). |
| **Stale-Waiver-Sicherheit** | `[RISIKO]` Keine deterministische Stale-Prüfung. | Deterministische `CUBIE-WAIVER-STALE`-Diagnose (`severity="error"`) analog `--warn-unused-ignores`, nativ `EBT`-kompatibel. | Vorhanden, aber entkoppelt von `AstLinter`-Laufzeitdiagnosen. |
| **Styleguide & Isolation** | Unkritisch für `../../../../../../src`, verschiebt Komplexität ungetestet in `tests/`. | `waivers.py` (~180–220 LOC) + `linter.py` (~445 LOC < 500), reine Stdlib (`ast`/`pathlib`), 0 `libcst`/Service-Leaks. | `[RISIKO]` Hohe Modul- und Test-Komplexität; Gefahr von Scope-Drift außerhalb `RUN-2`. |
| **Abwärtskompatibilität** | Trivial. | 100 % abwärtskompatibel: rein additive keyword-only Parameter an `AstLinter.__init__` (`waivers=None`, `check_stale_waivers=True`, `waiver_base_dir=None`). | Zusätzliche Config-Discovery birgt Seiteneffekt-Risiken bei bestehenden `AstLinter()`-Aufrufen. |

**Bewertung:** **Konzept B** ist das einzige Modell, das `V1`–`V3` vollständig, minimal-invasiv, styleguide-konform und abwärtskompatibel erfüllt.

---

## 4. Falsifizierbare Kernhypothesen (`H1`–`H5`) & Soll-Entwurf

### `H1` — First-Class `LintWaiver`-API & exakte AST-Symbol-Auflösung (`V1`)

- **Beobachteter Ist-Befund:** `AstLinter` (`src/qb_cubie/core/linter.py:219`) aggregiert `LinterDiagnostic`-Objekte ohne Filter- oder Waiver-Mechanismus; `linter.py` hat 425 Zeilen.
- **Hypothese & Ziel-Skizze (`Soll`):** Ein neues, rein Stdlib-basiertes Geschwistermodul `../../../../../../src/qb_cubie/core/linters/waivers.py` definiert `LintWaiver`, `STALE_WAIVER_RULE_ID = "CUBIE-WAIVER-STALE"` und die Auswertungsfunktion `apply_waivers(...)`:

```text
@dataclasses.dataclass(frozen=True)
class LintWaiver:
    """Declarative symbol- or module-scoped waiver for a specific linter diagnostic."""

    path: str
    rule_id: str
    reason: str
    symbol: Optional[str] = None
    tool: Optional[str] = None
```

  - **`STATE-GUARD`-Validierung in `LintWaiver.__post_init__`:**
    - `path`: akzeptiert `str | Path` (normalisiert intern über POSIX-Trenner `\` $\to$ `/`, entfernt führendes ``, speichert `str` via `object.__setattr__`); lehnt leere/Whitespace-Strings, Glob-Zeichen (`*`, `?`, `[`, `]`), abschließenden `/` sowie andere Typen ab (`TypeError`/`ValueError("STATE-GUARD: ...")`).
    - `rule_id`, `reason`: je nicht-leerer `str` (`validate_non_empty_str`).
    - `symbol`: `None` oder nicht-leerer `str`, dessen `.`-getrennte Segmente sämtlich valide Python-Identifier sind (`all(part.isidentifier() for part in symbol.split("."))`).
    - `tool`: `None` oder nicht-leerer `str` (Vergleich gegen `diag.linter_name` case-insensitiv per `.casefold()`).
  - **Exakte AST-Symbol-Auflösung (`resolve_enclosing_symbol(source, line)`):**
    - Traversiert `ast.parse(source)` über alle `ast.FunctionDef`, `ast.AsyncFunctionDef` und `ast.ClassDef`.
    - Span eines Knotens: `start = min([node.lineno, *(d.lineno for d in node.decorator_list)])` bis `end = node.end_lineno`.
    - Liefert für eine 1-basierte Zeile die tiefste umschließende qualifizierte Kette als `".".join(chain)` bzw. `None` für reine Modulebene (`chain == ()`).
    - Matching ist **exakt**:
      - `waiver.symbol is None` matcht ausschließlich Modulebene (`resolved is None`) — niemals Funktionen oder Methoden.
      - `waiver.symbol == "Class.method"` matcht exakt `Class.method` — weder `Class.other` noch `Class`-Körper.
      - `waiver.symbol == "outer.inner"` matcht exakt `outer.inner` — nicht den Rest von `outer`.
    - **Fail-Closed bei Syntaxfehlern / fehlender Quelle:** Scheitert `ast.parse(...)` (z. B. `E999`) oder existiert die Datei nicht lesbar auf Platte, liefert der Resolver einen Sentinel (`_UNPARSEABLE`), der weder `symbol=None` noch benannte Symbole matcht.
  - **Integration in `AstLinter` (`../../../../../../src/qb_cubie/core/linter.py`):**

```text
class AstLinter:
    def __init__(
        self,
        *linters: Union[Linter, List[Linter], type],
        excludes: Optional[Sequence[str]] = None,
        keep_default_excludes: bool = True,
        waivers: Optional[Sequence[LintWaiver]] = None,
        check_stale_waivers: bool = True,
        waiver_base_dir: Optional[Union[str, Path]] = None,
    ) -> None: ...
```

    - `waivers`: `None` oder `Sequence[LintWaiver]` (keine bare `str`/`bytes`, jedes Element `isinstance(..., LintWaiver)`). Duplikate auf dem normalisierten Schlüssel `(canonical_path, rule_id, symbol, tool_casefold)` werden sofort mit `ValueError("STATE-GUARD: Duplicate LintWaiver ...")` abgelehnt.
    - `check_stale_waivers`: strikt `bool` (`_validate_bool`).
    - `waiver_base_dir`: `None`, `Path` oder nicht-leerer `str`.
    - **Re-Exports:** `LintWaiver` und `STALE_WAIVER_RULE_ID` werden symmetrisch exportiert in `qb_cubie.core.linters.waivers`, `qb_cubie.core.linters`, `qb_cubie.core.linter`, `qb_cubie.core` und `qb_cubie` (`__all__`).
- **Gegenhypothese / Risiko (`[RISIKO]`):** Abweichende Pfad-Darstellungen zwischen Backends (absolut vs. relativ, macOS `/var` vs. `/private/var`, Windows-Backslashes/Laufwerks-Casing) oder In-Memory-Pseudo-Pfade (`"-"`, `"<string>"`, `"mock_module"`, `"IN_MEMORY"`) könnten dazu führen, dass gültige Waivers nicht matchen oder versehentlich falsche Dateien matchen.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn ein Vertragstest in `../../../../../../tests/tests_core/tests_linters/test_lint_waivers.py` für `Ruff`, `Pylint`, `MyPy` oder `SourceLinter` auf relativen/absoluten Pfaden, Backslash-Pfaden oder `IN_MEMORY`-Strings eine legitime Diagnose nicht unterdrückt oder eine Diagnose einer Nachbarfunktion / anderen Regel fälschlich unterdrückt.

### `H2` — Deterministische Stale-Waiver-Prüfung (`CUBIE-WAIVER-STALE`) & Mehrfachtreffer-Semantik (`V1`)

- **Beobachteter Ist-Befund:** Ohne Stale-Prüfung veralten zentrale Ausnahmen unbemerkt, sobald Code refaktoriert, umbenannt oder bereinigt wird; gleichzeitig enthält `_TaskFailure.__reduce__` in `multiprocessors.py` zwei `BLE001`-Treffer (Z. 33 & Z. 37) innerhalb desselben Symbols.
- **Hypothese & Ziel-Skizze (`Soll`):**
  - Während `AstLinter.check(target)` zählt `apply_waivers(...)` für jeden konfigurierten `LintWaiver`, ob er mindestens eine Diagnose unterdrückt hat (`matched_count >= 1`).
  - **Mehrfachtreffer im selben Symbol:** Ein einzelner `LintWaiver` darf mehrere Diagnosen derselben `(path, rule_id, symbol, tool)`-Kombination abdecken (z. B. `_TaskFailure.__reduce__` Z. 33 & Z. 37) ohne fehlerhafte Mehrfach-Deklaration.
  - **Stale-Diagnose (`check_stale_waivers=True`, Default):** Jeder `LintWaiver` mit `matched_count == 0` — einschließlich vertippter Pfade, gelöschter Dateien, umbenannter Symbole, falscher `rule_id` oder unpassendem `tool` — erzeugt eine reguläre `LinterDiagnostic`:

```text
LinterDiagnostic(
    file_path=waiver.path,
    linter_name="AstLinter",
    rule_id="CUBIE-WAIVER-STALE",
    line=1,
    column=0,
    message=f"Stale LintWaiver matched no diagnostic: rule_id={waiver.rule_id!r}, symbol={waiver.symbol or '<module>'!r} (reason: {waiver.reason})",
    severity="error",
    node_type="WAIVER",
    node_name=waiver.symbol or "<module>",
)
```

  - Bei `check_stale_waivers=False` werden ungenutzte Waivers bewusst nicht als Diagnose gemeldet (Opt-out für partielle Einzeldatei-Läufe).
  - Durch die Rückgabe als reguläre `LinterDiagnostic` schlägt sowohl `assert diagnostics == []` als auch `EBT(target=linter.check, ..., post=WorldState(returns=[])).run()` deterministisch fehl.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Würden Waivers außerhalb des Ziel-Pfads stillschweigend übersprungen, entstünde ein klassischer *Vacuous Pass* bei Pfad-Tippfehlern (z. B. vergessenes `../../../../../../src`-Präfix). Umgekehrt muss `test_src_lint(tool)` für `tool="pylint"` und `tool="mypy"` gezielt `waivers=()` statt `SRC_RUFF_WAIVERS` übergeben, damit die Ruff-Waivers nicht in reinen Pylint-/MyPy-Einzelläufen als stale gemeldet werden.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn ein ungenutzter, umbenannter, pfad-vertippter oder duplizierter `LintWaiver` bei `check_stale_waivers=True` keine `CUBIE-WAIVER-STALE`-Diagnose bzw. keinen `STATE-GUARD`-`ValueError` auslöst, oder wenn zwei `BLE001`-Treffer in derselben Methode nicht sauber durch einen einzelnen `LintWaiver` abgedeckt werden.

### `H3` — Erweitertes Ruff-Profil & 13 zentrale `../../../../../../src`-Waivers (`V2`)

- **Beobachteter Ist-Befund:** `tests/test_lint.py::_build_ruff()` prüft aktuell nur `select=("E4", "E7", "E9", "F")`. Unter `--select E4,E7,E9,F,BLE001,S102,B010 --ignore-noqa` treten in `../../../../../../src/qb_cubie` genau 15 Treffer auf (1× `F403` eliminierbar + 14 berechtigte Treffer über 13 Symbole).
- **Hypothese & Ziel-Skizze (`Soll`):**
  - `_build_ruff()` aktiviert `Ruff(select=("E4", "E7", "E9", "F", "BLE001", "S102", "B010"), isolated=True)`.
  - `../../../../../../tests/test_lint.py` deklariert exakt **13** zentrale `LintWaiver`-Einträge (`SRC_RUFF_WAIVER_SPECS`, mit `tool="Ruff"` und `waiver_base_dir=PROJECT_ROOT`):
    1. `../../../../../../src/qb_cubie/core/_ebt_evaluation.py` | `BLE001` | `filesystem_entry`
    2. `../../../../../../src/qb_cubie/core/_execution.py` | `BLE001` | `CaptureTarget.__call__`
    3. `../../../../../../src/qb_cubie/core/arenas/_tempfs_runner.py` | `BLE001` | `_call_target`
    4. `../../../../../../src/qb_cubie/core/arenas/_tempfs_runner.py` | `BLE001` | `_serialize_result`
    5. `../../../../../../src/qb_cubie/core/ebt.py` | `BLE001` | `EBT._cleanup_arena`
    6. `../../../../../../src/qb_cubie/core/multiprocessors.py` | `BLE001` | `_TaskFailure.__reduce__` *(deckt Z. 33 & Z. 37)*
    7. `../../../../../../src/qb_cubie/core/multiprocessors.py` | `BLE001` | `_restore_task_failure`
    8. `../../../../../../src/qb_cubie/core/multiprocessors.py` | `BLE001` | `MultiprocessRunner._run`
    9. `../../../../../../src/qb_cubie/core/multiprocessors.py` | `BLE001` | `MultiprocessRunner._cleanup`
    10. `../../../../../../src/qb_cubie/core/reporter.py` | `BLE001` | `JsonReporter._description`
    11. `../../../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py` | `S102` | `_execute_single_step`
    12. `../../../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py` | `BLE001` | `_execute_single_step`
    13. `../../../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py` | `B010` | `DocEnsurance._configure_arena`
  - Kalibrierung in `../../../../../../tests/test_lint.py`: `test_linter_detects_regressions` wird um synthetische Fehlerproben für `BLE001`, `S102` und `B010` erweitert; ein neuer Kalibrierungstest prüft (a) Ziel-Symbol + Regel wird unterdrückt, (b) Nachbarfunktion im selben Modul schlägt weiterhin fehl, (c) ungenutzter Waiver löst `CUBIE-WAIVER-STALE` aus.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Falls durch spätere Edits in `PHASE_GREEN` eine weitere `BLE001`/`S102`/`B010`-Stelle entsteht oder eine der 13 Stellen versehentlich wegfällt, schlägt `test_src_lint[ruff]` sofort deterministisch fehl (`BLE001` bzw. `CUBIE-WAIVER-STALE`).
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn `pytest -q -o addopts= tests/test_lint.py` nach `PHASE_GREEN` bei 0 Inline-Suppressions in `../../../../../../src` noch Ruff-Diagnosen oder `CUBIE-WAIVER-STALE`-Meldungen erzeugt, oder wenn eine synthetische `BLE001`/`S102`/`B010`-Probe im Nachbarsymbol unentdeckt bleibt.

### `H4` — Striktes Inline-Suppression-Totalverbot, strukturelle Bereinigungen & `../../../../../../pyproject.toml`-MyPy-SSOT (`V3`)

- **Beobachteter Ist-Befund:** `NoInlineSuppressionRule()` lief bisher nur auf `tests/test_*.py`; `../../../../../../src/qb_cubie` erlaubte code-spezifische `# noqa: ...` / `# type: ignore[...]`; `tests/tests_core/**` blieb ungeprüft.
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. **Strikte Gates in `../../../../../../tests/test_lint.py`:**
     - `test_src_has_no_inline_suppressions()` prüft `SRC_ROOT` mit `AstLinter(SourceLinter([NoInlineSuppressionRule()]))` (0 Waivers, Anti-Vacuous-Guard `_assert_src_root_non_empty()`).
     - `test_all_tests_have_no_inline_suppressions()` prüft ganz `TESTS_ROOT` mit `AstLinter(SourceLinter([NoInlineSuppressionRule()], excludes=[".arenas"]))` (0 Waivers, Anti-Vacuous-Guard prüft Vorhandensein von `test_lint.py` und tiefer Verschachtelung wie `tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py`).
     - `test_source_linter_suppression_calibration()` prüft das Totalverbot gegen alle 4 Muster (blanket UND code-spezifisch) sowie Positivkontrollen (regulärer Kommentar & String-Literal).
  2. **Strukturelle Bereinigungen in `PHASE_GREEN` (`../../../../../../src` + `pyproject.toml`):**
     - `../../../../../../src/qb_cubie/core/service_core/rules.py`: dedizierte Sentinel-Klasse `_UnsetReporterType` + `_UNSET_REPORTER: Final[_UnsetReporterType] = _UnsetReporterType()` + `isinstance(reporter, _UnsetReporterType)` in `_resolve_reporter` $\to$ MyPy verengt den Rückgabetyp automatisch auf `Reporter[ServiceReport] | None` ohne `# type: ignore[return-value]`.
     - `../../../../../../src/qb_cubie/core/services/docframe.py`: explizite Re-Exports aller 70 Symbole aus `.doc_frame` + literales `__all__` $\to$ beseitigt `F403` vollständig ohne Waiver und ohne Verlust an statischer Typisierung.
     - `../../../../../../pyproject.toml`: zentrale MyPy-Konfiguration als SSOT:

```toml
[tool.mypy]
mypy_path = "src"

[[tool.mypy.overrides]]
module = ["cloudpickle", "cloudpickle.*", "loky", "loky.*"]
ignore_missing_imports = true
```

     - `tests/test_lint.py::_build_mypy(tmp_path)`: liest `[[tool.mypy.overrides]]` über Stdlib-`tomllib` aus `PROJECT_ROOT / "pyproject.toml"` und generiert `tmp_path / "mypy.ini"` mit absolutem `mypy_path = (PROJECT_ROOT / "src").as_posix()` plus den `[mypy-<mod>]`-Override-Blöcken. Dadurch bleiben `test_top_level_tests_lint[mypy]` und CWD-unabhängige Läufe stabil, während ein dedizierter Vertragstest in `test_lint_waivers.py` in `PHASE_RED` deterministisch rot prüft, dass `pyproject.toml` die Overrides für `cloudpickle` und `loky` enthält.
  3. **Phasen-saubere Bereinigung aller 19 `../../../../../../tests`-Suppressions in `PHASE_RED`:** Exakt wie in Tabelle 2.2 dokumentiert.
- **Gegenhypothese / Risiko (`[RISIKO]`):**
  - **TGD-Schreibgrenze für `../../../../../../pyproject.toml`:** `DEV-GUIDE_TGD-Workflow.md` nennt für `PHASE_GREEN` standardmäßig `src/**/*.py`. Ohne explizite Freigabe von `../../../../../../pyproject.toml` (`[tool.mypy]`-Abschnitt) über `E5` droht ein vermeidbarer Schreibgrenzen-Stopp.
  - **`PHASE_RED` ohne `# type: ignore`:** Direkte Top-Level-Imports auf das noch nicht existierende Symbol `LintWaiver` würden in `PHASE_RED` entweder `ImportError` bei Collection oder `# type: ignore` provozieren. Deshalb nutzen `../../../../../../tests/test_lint.py` und `tests/tests_core/tests_linters/test_lint_waivers.py` strikt das dokumentierte `_load_symbol`-Muster (`importlib.import_module` + `getattr` mit Rückgabetyp `Any`) aus `DEV-GUIDE_TGD-Workflow.md`.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn (a) in `PHASE_RED` `.venv/bin/ruff check`, `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores` oder `test_all_tests_have_no_inline_suppressions` auf den geänderten/neuen Tests fehlschlagen, oder (b) nach `PHASE_GREEN` sowohl `pytest -q -o addopts= tests/test_lint.py` als auch `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` irgendeine Diagnose melden.

### `H5` — Abwärtskompatibilität, Styleguide- & Export-Hygiene

- **Beobachteter Ist-Befund:** Bestehende Nutzer rufen `AstLinter(Pylint())`, `AstLinter(Ruff(...), excludes=[...])` etc. ohne Waiver-Parameter auf; `../../../../../../tests/test_styleguide.py` erzwingt `MODULE_LIMIT = 500`, `FUNCTION_LIMIT = 20` und einzeilige Docstrings; `test_public_exports_contract.py` prüft lazy `DocEnsurance`.
- **Hypothese & Ziel-Skizze (`Soll`):**
  - Alle neuen `AstLinter`-Parameter sind keyword-only mit rückwärtskompatiblen Defaults (`waivers=None`, `check_stale_waivers=True`, `waiver_base_dir=None`); bei `waivers=None` entsteht null AST-Parsing-Overhead.
  - `../../../../../../src/qb_cubie/core/linters/waivers.py` bleibt rein auf der Python-Standardbibliothek (`ast`, `dataclasses`, `os`, `pathlib`, `typing`), sodass `import qb_cubie` weder `libcst`, `services`, `markdown` noch `tkinter` lädt.
  - Alle neuen/geänderten `../../../../../../src`-Dateien bleiben klar unter den Styleguide-Grenzen (`linter.py` ~445 LOC, `waivers.py` ~200 LOC, jede Funktion $\le 20$ Codezeilen, einzeilige Docstrings).
- **Gegenhypothese / Risiko (`[RISIKO]`):** Eine überlange `apply_waivers`-Funktion (>20 Zeilen) oder mehrzeilige Docstrings würden `test_styleguide.py` in `PHASE_GREEN` brechen; ein unachtsamer Import in `waivers.py` könnte `test_public_exports_contract.py` verletzen.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn `pytest -q tests/test_styleguide.py tests/tests_meta/test_public_exports_contract.py tests/tests_core/tests_linters/` nach `PHASE_GREEN` auch nur einen Fehlschlag zeigt.

---

## 5. Vier-Säulen-Meta-QA (vor dem Test-Freeze)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Geprüftes Paar 1:** *„Gültiger Waiver unterdrückt Ziel-Symbol“* vs. *„Nachbarfunktion bleibt rot“* und *„Andere Regel im selben Symbol bleibt rot“* $\to$ **Keine Subsumtion!** Eine fehlerhafte file-wide Implementierung (`waiver.path == diag.file_path`) würde den Positivtest bestehen, aber Nachbarfunktionen und andere Regeln still verschlucken. Beide Negativgrenzen erhalten eigenständige Tests (`M2`, `M3`).
- **Geprüftes Paar 2:** *„`test_src_lint[ruff]` grün“* vs. *„`test_src_has_no_inline_suppressions` grün“* $\to$ **Keine Subsumtion!** Ruff respektiert `# noqa` im Standardlauf weiterhin; erst das unabhängige `NoInlineSuppressionRule()`-Gate garantiert, dass keine lokale Inline-Suppression das zentrale Waiver-Register umgeht (`M9`).
- **Geprüftes Paar 3:** *„`test_src_lint[mypy]` grün“* vs. *„Direkt-CLI `mypy src/qb_cubie` grün“* $\to$ **Keine Subsumtion!** Ohne `../../../../../../pyproject.toml`-SSOT könnte eine rein test-lokale `mypy.ini` grün werden, während die CLI rot bleibt (`M11`).

### Säule 2 — Prädikatenlogische Tautologien

- Alle neuen Assertions prüfen strikte Gleichheit bzw. exakte Regel-IDs und Anzahlen (`assert len(diags) == 1 and diags[0].rule_id == "CUBIE-WAIVER-STALE"`) statt schwacher `or`-Verknüpfungen.
- `test_source_linter_suppression_calibration()` verifiziert sowohl alle verbotenen Muster (`len(diags) == 1`) als auch saubere Gegenproben (`diags == []`), damit kein konstant-wahrer oder konstant-falscher Scanner unentdeckt bleibt.

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

1. **Pre-Waiver-Beweis in Kalibrierungstests:** Jeder Waiver-Positivtest führt das fehlerhafte Modul zuerst **ohne** Waiver gegen `AstLinter` aus und belegt deterministisch `len(raw_diags) >= 1` mit der erwarteten `rule_id`, bevor derselbe Code **mit** `LintWaiver` geprüft wird (`[]`).
2. **Stale-Waiver-Anti-Vacuous-Guard:** Ein `LintWaiver` mit falsch geschriebenem Pfad (außerhalb `target`) darf nicht still ignoriert werden, sondern erzeugt `CUBIE-WAIVER-STALE` (`M4`).
3. **Rekursive Test-Suite-Abdeckung:** `test_all_tests_have_no_inline_suppressions()` prüft vor dem Scan explizit, dass neben `../../../../../../tests/test_lint.py` auch tief verschachtelte Dateien (`tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py`) existieren und `.arenas/` ausgeschlossen wird (`M9`, `M10`).
4. **Ruff-Regel-Kalibrierung:** `test_linter_detects_regressions` beweist aktiv, dass `BLE001`, `S102` und `B010` im konfigurierten `_build_ruff()`-Backend tatsächlich feuern (`M8`).

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M1`–`M12`)

| Mutant | Konkreter Defekt im Code oder Test | Deterministisch fehlschlagender Pflichttest |
| :-: | :--- | :--- |
| **M1** | `AstLinter(..., waivers=...)` unterdrückt eine gültig gewaiverte Diagnose nicht (z. B. Pfad-Mismatch relativ vs. absolut oder Backslash) | `test_lint_waivers.py::test_valid_symbol_waiver_suppresses_matching_diagnostic` & `test_waiver_path_normalization_and_base_dir` |
| **M2** | Waiver wirkt dateiweit statt symbolbezogen (Nachbarfunktion oder Geschwistermethode `Class.other` wird mitgeschluckt) | `test_lint_waivers.py::test_waiver_does_not_leak_to_neighbor_function_or_sibling_method` & `test_lint.py::test_waiver_calibration` |
| **M3** | Waiver schluckt andere `rule_id` im selben Symbol oder ignoriert `tool`-Filter | `test_lint_waivers.py::test_waiver_respects_rule_id_and_tool_boundaries` |
| **M4** | Ungenutzter/veralteter Waiver (bereinigter Code, umbenanntes Symbol, fehlende Datei, vertippter Pfad) bleibt unentdeckt | `test_lint_waivers.py::test_stale_waiver_emits_error_diagnostic` & `test_ebt_fails_on_stale_waiver` |
| **M5** | `symbol=None` schluckt versehentlich Funktions-/Methoden-Diagnosen statt nur Modulebene | `test_lint_waivers.py::test_module_level_waiver_does_not_suppress_function_body` |
| **M6** | Mehrfachtreffer derselben Regel in einer Funktion (wie `_TaskFailure.__reduce__`) werden nur teilweise unterdrückt oder als stale markiert | `test_lint_waivers.py::test_single_symbol_waiver_covers_multiple_hits_in_same_function` |
| **M7** | Ungültige `LintWaiver`-/`AstLinter`-Parameter (leere `reason`, Glob `*` in `path`, kaputter `symbol`-Identifier, doppelter Waiver, `int` als `check_stale_waivers`) passieren ohne `STATE-GUARD` | `test_lint_waivers.py::test_waiver_and_astlinter_state_guards` |
| **M8** | `BLE001`, `S102` oder `B010` fehlen in `_build_ruff()` | `test_lint.py::test_linter_detects_regressions[ruff-ble001|ruff-s102|ruff-b010]` |
| **M9** | Inline-Suppression (`# noqa: BLE001` oder `# type: ignore[import-untyped]`) überlebt in `../../../../../../src` oder `tests/tests_core/**` | `test_lint.py::test_src_has_no_inline_suppressions` & `test_all_tests_have_no_inline_suppressions` |
| **M10** | `.arenas/` wird beim rekursiven `../../../../../../tests`-Suppression-Scan nicht ausgeschlossen (False Positives aus virtuellen Umgebungen) | `test_lint_waivers.py::test_suppression_scan_excludes_arenas_while_checking_nested_tests` |
| **M11** | `../../../../../../pyproject.toml` deklariert keine `[tool.mypy.overrides]` für `cloudpickle`/`loky` oder `_build_mypy` ignoriert sie | `test_lint_waivers.py::test_pyproject_declares_untyped_dependency_mypy_overrides` & `test_lint.py::test_src_lint[mypy]` |
| **M12** | `LintWaiver`-Export verletzt Core-Symmetrie, zieht `libcst`/`services` eager an oder sprengt `MODULE_LIMIT`/`FUNCTION_LIMIT` | `test_lint_waivers.py::test_lint_waiver_exports_and_stdlib_isolation`, `test_public_exports_contract.py` & `test_styleguide.py` |

---

## 6. Entscheidungsmatrix (`E1`–`E7`) für *Consent-by-Exception*

Für die Übergabe an `PHASE_RED` $\to$ `PHASE_GREEN` $\to$ `LIVING_DOCS` genügt gemäß `RUN-2.md` das Signal **`EMPFEHLUNGEN: ALLE`** (plus eventuelle explizite Ausnahmen):

| ID | Gestaltungsfrage | Alternativen | Standard-Empfehlung & Begründung | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- | :--- |
| **E1** | **Modul-Zuschnitt & Export-Fläche (`V1`)** | (a) Direkt in `linter.py`<br/>(b) Neues Stdlib-Modul `core/linters/waivers.py` + symmetrische Re-Exports | **Empfehlung (Standard):** **(b)** `../../../../../../src/qb_cubie/core/linters/waivers.py` (Stdlib-only) mit `LintWaiver` & `STALE_WAIVER_RULE_ID`, integriert in `AstLinter`, re-exportiert in `core.linters.waivers`, `core.linters`, `core.linter`, `core` und `qb_cubie`. Hält `linter.py` unter `MODULE_LIMIT = 500` (~445 LOC) und wahrt Export-Symmetrie ohne `libcst`/Service-Kopplung. | Option (a) bricht voraussichtlich `tests/test_styleguide.py::test_module_size` (`linter.py` bereits 425/500 LOC). |
| **E2** | **Symbol-, Pfad- & Stale-Semantik (`V1`)** | (a) Prefix-Matching (`Class` deckt Methoden ab) & stille Ignoranz außerhalb `target`<br/>(b) Exaktes AST-Symbol-Matching, `symbol=None` nur Modulebene, strenge Stale-Prüfung (`CUBIE-WAIVER-STALE`) & Duplikat-Guard | **Empfehlung (Standard):** **(b)** Exaktes qualifiziertes AST-Symbol (`func`, `Class.method`, `outer.inner`, inkl. Dekoratoren; `symbol=None` streng Modulebene; unparsebare Dateien fail-closed), exakter kanonischer Pfadvergleich gegen `waiver_base_dir` (Default `Path.cwd()`, kein Globbing, `IN_MEMORY`-Alias), `CUBIE-WAIVER-STALE` (`severity="error"`) für jeden ungenutzten Waiver bei `check_stale_waivers=True`, plus `STATE-GUARD` bei Duplikaten. | Option (a) öffnet Nachbar-Leaks auf Klassenebene und *Vacuous Passes* bei vertippten Waiver-Pfaden. |
| **E3** | **Ruff-Profil & zentraler `../../../../../../src`-Waiver-Katalog (`V2`)** | (a) Nur 11 Waivers (ohne die 2 neuen `BLE001`-Stellen)<br/>(b) `select=("E4","E7","E9","F","BLE001","S102","B010")` + exakt 13 zentrale `LintWaiver`s | **Empfehlung (Standard):** **(b)** Exakt **13** zentrale `LintWaiver`-Einträge (für alle **14** empirisch gemessenen Ruff-Treffer inkl. `_ebt_evaluation.py:229 [filesystem_entry]` und `ebt.py:295 [EBT._cleanup_arena]`) in `../../../../../../tests/test_lint.py` mit `tool="Ruff"` und `waiver_base_dir=PROJECT_ROOT`, plus Kalibrierungstests. | Option (a) lässt `test_src_lint[ruff]` in `PHASE_GREEN` an zwei legitimen Exception-Grenzen scheitern und erzwingt unnötigen `GREEN_AUDIT`. |
| **E4** | **Beseitigung von `docframe.py:3` (`F403`) & `service_core/rules.py:250` (`type: ignore[return-value]`) (`V3`)** | (a) Über zentrale Waivers abfangen<br/>(b) Strukturell ohne Waiver eliminieren | **Empfehlung (Standard):** **(b)** Strukturelle Beseitigung ohne Waiver: explizite Re-Exports + literales `__all__` in `../../../../../../src/qb_cubie/core/services/docframe.py` (70 Symbole, ~160 LOC); dedizierte Sentinel-Klasse `_UnsetReporterType` + `isinstance`-Narrowing in `src/qb_cubie/core/service_core/rules.py`. | Option (a) bläht das Waiver-Register für vermeidbare Code-Schulden auf und verfehlt die `RUN-2.md`-Vorgabe zu `rules.py:250`. |
| **E5** | **MyPy-Overrides für `cloudpickle`/`loky` & `../../../../../../pyproject.toml`-Allowlist in `PHASE_GREEN` (`V3`)** | (a) Nur in `tests/test_lint.py::_build_mypy`<br/>(b) `../../../../../../pyproject.toml` (`[tool.mypy]` + `[[tool.mypy.overrides]]`) als SSOT + `tomllib`-Einlesen in `_build_mypy` + Freigabe von `pyproject.toml` in `PHASE_GREEN` | **Empfehlung (Standard):** **(b)** `[tool.mypy]` (`mypy_path = "src"`) und `[[tool.mypy.overrides]]` für `cloudpickle`/`loky` in `../../../../../../pyproject.toml` als SSOT; `_build_mypy` übernimmt die Overrides via `tomllib` in `tmp_path/mypy.ini` (mit absolutem `mypy_path` gegen die CWD-Falle). **Explizite Schreibgrenzen-Erweiterung für `PHASE_GREEN`:** `src/**/*.py` **und** `pyproject.toml` (ausschließlich `[tool.mypy]`-Abschnitt); `tests/` und `docs/` bleiben strikt `0` Diff. | Option (a) lässt direkte CLI-Aufrufe `MYPYPATH=src .venv/bin/mypy ... src/qb_cubie` fehlschlagen und verletzt die `PHASE_GREEN`-Abnahmekommandos aus `DEV-GUIDE_TGD-Workflow.md`. |
| **E6** | **Striktes Suppression-Verbot & `PHASE_RED`-Migration der 19 `../../../../../../tests`-Suppressions (`V3`)** | (a) Nur `tests/test_*.py` streng prüfen<br/>(b) `NoInlineSuppressionRule()` ohne Waivers über `../../../../../../src/qb_cubie` + ganz `tests/` (exkl. `.arenas`) + vollständige `PHASE_RED`-Bereinigung + `_load_symbol` | **Empfehlung (Standard):** **(b)** Totalverbot über `../../../../../../src/qb_cubie` und ganz `tests/` (exkl. `.arenas`). `PHASE_RED` bereinigt alle 19 `tests/`-Suppressions (13 tote `unused-ignore` löschen, `pattern.optional_foot` direkt lesen, `Any`-Variablen in `test_docframe_rules_and_guards.py`, `importlib.util.find_spec("cloudpickle")` in `test_ebt_hydration_boundaries.py`, reine Kommentare in `runner.py` & `test_doc_rule_edge_cases.py` inkl. `I001`-Importsortierung) und nutzt `_load_symbol` für noch nicht existierendes `LintWaiver` (0 `# type: ignore`). | Option (a) verfehlt `V3`; Verzicht auf `importlib.util.find_spec` oder `_load_symbol` bricht `F3` (`mypy --warn-unused-ignores`) bereits in `PHASE_RED`. |
| **E7** | **`LIVING_DOCS`-Umfang & `GREEN_AUDIT`-Waiver-Prozess** | (a) Nur `GUIDE_Linter.md` aktualisieren<br/>(b) `GUIDE_Linter.md` + `DEV-GUIDE_TGD-Workflow.md` synchronisieren | **Empfehlung (Standard):** **(b)** `../../../../../core/GUIDE_Linter.md` um kompakten Abschnitt zu `LintWaiver` & `CUBIE-WAIVER-STALE` (mit ausführbarem, `DocEnsurance`-verifiziertem Beispiel) ergänzen; `docs/dev/DEV-GUIDE_TGD-Workflow.md` auf das verschärfte `tests/test_lint.py`-Profil (`BLE001`/`S102`/`B010`, Totalverbot über `src/` + ganz `tests/`) aktualisieren und den knappen Ablauf ergänzen, wie `PHASE_GREEN` bei unabweisbarem neuem Waiver-Bedarf unter Test-Freeze sauber über `tests/GREEN_AUDIT.md` (`NODE_GREEN_AUDIT`) eskaliert. | Option (a) hinterlässt veraltete Gate-Beschreibungen in `DEV-GUIDE_TGD-Workflow.md` und unklare Eskalation bei künftigen Waiver-Anfragen. |

---

## 7. Phasen-Choreografie (`PHASE_RED` $\to$ `PHASE_GREEN` $\to$ `LIVING_DOCS`)

1. **`PHASE_RED` (Allowlist: `tests/**/*.py`, Denylist: `../../../../../../src`, `pyproject.toml`, `docs/`):**
   - Bereinigung aller 19 Inline-Suppressions in den 5 Testdateien (Tabelle 2.2) inkl. `I001`-Fix in `test_doc_rule_edge_cases.py`.
   - Erweiterung von `../../../../../../tests/test_lint.py`: `_build_ruff()` mit `BLE001,S102,B010`, `_build_mypy()` liest `pyproject.toml` via `tomllib`, 13 zentrale `SRC_RUFF_WAIVER_SPECS` via `_load_symbol("qb_cubie", "LintWaiver")`, verschärfte Suppression-Gates (`test_src_has_no_inline_suppressions`, `test_all_tests_have_no_inline_suppressions`), aktualisierte Kalibrierungstests.
   - Neuanlage `../../../../../../tests/tests_core/tests_linters/test_lint_waivers.py` für Mutanten `M1`–`M12` (ebenfalls via `_load_symbol`, 0 `# type: ignore`).
   - **Erwartetes Red-Signal:** `test_all_tests_have_no_inline_suppressions`, alle 5 bereinigten Bestandstest-Module, `ruff check <geänderte_tests>` und `MYPYPATH=src mypy --warn-unused-ignores <geänderte_tests>` sind **GRÜN**; `test_src_has_no_inline_suppressions`, `test_src_lint[ruff]` und `test_lint_waivers.py` sind deterministisch **ROT**.
2. **`PHASE_GREEN` (Allowlist: `src/**/*.py` + `../../../../../../pyproject.toml` `[tool.mypy]` gemäß `E5`, Denylist: `tests/**/*.py`, `docs/`):**
   - Implementierung `../../../../../../src/qb_cubie/core/linters/waivers.py` + Integration in `src/qb_cubie/core/linter.py` + Re-Exports in `linters/__init__.py`, `core/__init__.py`, `__init__.py`.
   - Strukturelle Fixes: `service_core/rules.py` (`_UnsetReporterType`), `services/docframe.py` (explizite 70 Re-Exports + `__all__`), `../../../../../../pyproject.toml` (`[tool.mypy]` + `[[tool.mypy.overrides]]`).
   - Entfernung aller 19 Inline-Suppressions in `../../../../../../src/qb_cubie` (Begründungen als normale Kommentare oder im zentralen Waiver-`reason` bewahren).
   - **Abnahme:** `pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`, `pytest -q -o addopts= tests/test_lint.py`, `pytest -q tests/test_styleguide.py`, `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie`, beobachtender Doku-Check.
3. **`LIVING_DOCS` (Allowlist: `docs/**/*.md`, Denylist: `../../../../../../src`, `tests/`, `pyproject.toml`):**
   - Synchronisation von `../../../../../core/GUIDE_Linter.md` und `docs/dev/DEV-GUIDE_TGD-Workflow.md` gemäß `E7` + `docframe update` (2×) + `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`.

---

## 8. Verifikationsprotokoll (rein lesend)

| Prüfschritt | Ausgeführtes Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight-Triage | `git status --short && git log -n 1 --oneline` | `HEAD = f4c2caf1`; nur `?? docs/misc/runs/run_007_pylint_and_waivers/` (Klasse 1) |
| Suppression-Inventur (`../../../../../../src` & `tests/`) | `SourceLinter([NoInlineSuppressionRule()], excludes=[".arenas"])` + AST-Symbol-Scan | Exakt **19** in `../../../../../../src/qb_cubie` + **19** in `tests/` (exkl. `.arenas/`) mit allen Symbolen bestätigt |
| Ruff-Baseline (`--ignore-noqa`) | `.venv/bin/ruff check --no-fix --isolated --ignore-noqa --select E4,E7,E9,F,BLE001,S102,B010 src/qb_cubie` | **15** Fehler (inkl. 2 bisher unkommentierter `BLE001`: `_ebt_evaluation.py:229`, `ebt.py:295`) |
| Top-Level-Tests Ruff (`--ignore-noqa`) | `.venv/bin/ruff check --no-fix --isolated --ignore-noqa --select E4,E7,E9,F,BLE001,S102,B010 tests/test_*.py` | `All checks passed!` (`0` Fehler) |
| MyPy auf 5 betroffenen Testdateien | `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores <5 Testdateien>` | **13** `unused-ignore`-Fehler in `test_bug_008_foot_and_ruleset.py` bestätigt |
| MyPy-Direktlauf `../../../../../../src` | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie` | `Success: no issues found in 68 source files` |
| CWD-Probe `mypy_path` in `../../../../../../pyproject.toml` | Temporäre `../../../../../../pyproject.toml`-Probe aus fremdem CWD | Relatives `mypy_path = "src"` scheitert aus fremdem CWD (`import-not-found`) $\to$ begründet `E5` |
| Bestands-Gates (`test_lint` & `test_styleguide`) | `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py tests/test_styleguide.py` | `31 passed in 22.26s` |
| Bericht-Checks (`DocFrame` & `DocEnsurance`) | `docframe update` (2×), `docframe check --format text`, `docensurance check --format text` | 2× `Updated 0 file(s); all frames up to date.`; `docframe check`: `OK`; `docensurance check`: `OK` (`0` Diagnosen) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
[RUN-2](RUN-2.md) • [Knoten: HYPOTHESIS](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Linter-Handbuch](../../../../../core/GUIDE_Linter.md)
<!-- /qb:frame -->
