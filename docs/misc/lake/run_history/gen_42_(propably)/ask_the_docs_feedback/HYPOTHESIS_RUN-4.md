<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothesen: `RUN-4` — Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 03. Dezember 2026, ~02:45 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/dev/Style-Guide.md`, `docs/misc/runs/ask_the_docs_feedback/RUN-4.md`, `docs/misc/runs/RUN-001.md`, `src/qb_cubie/core/linter.py`, `src/qb_cubie/core/linters/__init__.py`, `src/qb_cubie/core/linters/ruff.py`, `src/qb_cubie/core/__init__.py`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/core/rbt.py`, `src/qb_cubie/core/protocols.py`, `src/qb_cubie/core/service_core/guards.py`, `src/qb_cubie/core/service_core/workspace.py`, `src/qb_cubie/core/service_core/rules.py`, `pyproject.toml`, `tests/wheel/smoke_installed.py`, `tests/tests_meta/test_gate_1.py`, `tests/tests_meta/test_gate_2.py`, `tests/tests_meta/test_gate_3.py`, `tests/tests_core/tests_linters/test_linter_cst.py`, `tests/tests_core/tests_linters/test_linter_excludes.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `tests/test_styleguide.py`, `tests/test_lint.py`, `docs/core/GUIDE_Linter.md`, `docs/dev/core/DEV-GUIDE_2-5_Linter.md`, `docs/GUIDE_Expect-Flags.md`
- **Stand:** qb-cubie (`v0.1.4`, Branch `main`, Commit `3a3a6c3d`)
- **Git-Log:** `3a3a6c3d` ("docs(rbt): sync ReviewTrace, ReviewTraceReporter, and JsonReporter guides (RUN-3)")

---

```text
commit 3a3a6c3d26e30de36a438913c8fdae631d25fe61 (HEAD -> main)
Author: Chronuid <Dominickwirzba@gmail.com>
Date:   Thu Dec 3 02:34:47 2026 +0100

    docs(rbt): sync ReviewTrace, ReviewTraceReporter, and JsonReporter guides (RUN-3)

Knoten-Modus:  Modus A — Pre-Red-Entwurf (NODE_HYPOTHESIS vor NODE_PHASE_RED)
Run-Auftrag:   docs/misc/runs/ask_the_docs_feedback/RUN-4.md (Vektor 2 aus RUN-001.md)
Schreibgrenze: Ausschließlich docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-4.md
               (0 Änderungen an src/, tests/ und produktiven docs/).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

**Scope & Modus:** Rein konzeptioneller **Modus-A-Entwurf (`Pre-Red`)** gemäß [`NODE_HYPOTHESIS.md`](../../../../../tgd/NODE_HYPOTHESIS.md) für [`RUN-4.md`](RUN-4.md) (Vektor 2: Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte). Produktivcode (`../../../../../../src`), Tests (`tests/`), `pyproject.toml` und bestehende Handbücher blieben vollständig unverändert (`0` Diff).

**Fünf Kernbefunde & Standard-Empfehlungen (`EMPFEHLUNGEN: ALLE`):**

1. **`[BLOCKER-PRÄVENTION]` `CstRule` besitzt real KEIN `analyze(...)` und erzwingt zwingend `libcst`:** Die Inspektion von [`../../../../../../src/qb_cubie/core/linter.py`](../../../../../../src/qb_cubie/core/linter.py#L186-L317) und [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py#L109-L117) zeigt: `CstRule` erbt direkt von `libcst.CSTVisitor` (`reset` + `MetadataWrapper.visit` + `add_diagnostic`), hat **keine** `analyze(source, path)`-Methode, und sowohl `CstRule.__init__` als auch `CstLinter.__init__` werfen im `core`-Wheel-Profil ohne `libcst` explizit `RuntimeError("...qb-cubie[linters]...")` (`smoke_installed.py:113-114` prüft genau diesen Fehler!). **Standard-Empfehlung (`E1`):** Einführung des stdlib-basierten, zustandslosen Protokolls **`SourceRule`** (`analyze(source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]`) und des dependency-freien `Linter`-Runners **`SourceLinter`** in `linter.py` (voll nutzbar im Core-Install und direkt in `AstLinter`), **plus** additive Interoperabilitäts-Brücke in `CstLinter._analyze_source`, sodass alle vier Regeln auch in `CstLinter(rules=[...])` neben eigenen `CstRule`s laufen — bei `0` neuen Runtime-Dependencies und 100 % `smoke_installed.py`-Kompatibilität.
2. **`[ARCHITEKTUR]` Subpaket `../../../../../../src/qb_cubie/core/linters/rules` statt monolithischer Einzeldatei (`E1`, `E7`):** Die vier Regeln plus gemeinsame AST-Helfer umfassen zusammen ~600–750 Zeilen und würden eine Einzeldatei `rules.py` über den 500-Zeilen-Richtwert in Richtung `MODULE_LIMIT = 777` drücken. Das Subpaket `../../../../../../src/qb_cubie/core/linters/rules` (`__init__.py`, `_ast_helpers.py`, `suppression.py`, `cross_product.py`, `lonely_negation.py`, `tag_contract.py`) hält jedes Modul unter ~230 Zeilen, bietet denselben kanonischen Importpfad `qb_cubie.core.linters.rules` und re-exportiert alle vier Regeln konsistent über `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie`.
3. **`[ABWEICHUNG]` Veralteter `set`-Literal-Hinweis in `test_gate_3.py:162` und strikte `RUN-1`-`TagMetadata`-Parität (`E3`, `E4`, `E6`):** Seit `RUN-1` lehnt `validate_tags` (`protocols.py:39-50`) Python-`set`-Literale mit `TypeError("STATE-GUARD: ...")` ab. `test_gate_3.py:162` empfiehlt noch `tags={'meta:negative-invariant'}` (ein `set`!). Die neuen Built-in-Regeln **`NoCrossProductRule`** (`META-EBT-CROSS-PRODUCT`) und **`NoLonelyNegationRule`** (`META-EBT-LONELY-NEGATION`) empfehlen ausschließlich `RUN-1`-konforme Dict-/Sequenz-Syntax (`tags={'meta:cross-product-reason': '...'}`, `tags={'meta:negative-invariant': '...'}` bzw. `tags=['meta:negative-invariant']`) und lehnen `set`-Literale als ungültige Freigabe ab. Zusätzlich erhält `NoLonelyNegationRule` den Opt-in-Schalter `flag_ebt_expect_false: bool = False`, der standardmäßig 100 % Parität zu `test_gate_3.py` & `GUIDE_Expect-Flags.md` wahrt und Drittprojekten per Flag den strikten `EBT(..., expect=False)`-Guard bietet.
4. **`[SPEZIFIKATION]` Präzise Token- & Tag-Vertragsregeln (`E2`, `E5`):** **`NoInlineSuppressionRule`** nutzt ausschließlich stdlib `tokenize` (0 False Positives in Strings, Docstrings oder F-Strings; `E999`-Grace-Fallback bei `TokenError`/`IndentationError`). **`TagContractRule`** prüft `EBT` und `RBT` (inkl. positionaler `tags`-Indizes `9` bzw. `3`) statisch über stdlib `ast` mit sechs trennscharfen `rule_id`s (`META-TAG-MISSING`, `META-TAG-INVALID-TYPE`, `META-TAG-DYNAMIC`, `META-TAG-MISSING-KEY`, `META-TAG-INVALID-VALUE`, `META-TAG-ORIGIN-MISMATCH`) und strikten Konstruktor-`STATE-GUARD`s.
5. **`[HYGIENE]` Bestehende interne Gates schützen + sicheres Dogfooding (`E6`, `E8`):** Empirische Messung auf dem Bestand ergab `22` beabsichtigte Inline-Suppressions in `../../../../../../src` und `29` in `tests/` (daher **kein** Repo-weites `NoInlineSuppressionRule`-Gate auf `qb-cubie`), während alle `12` realen `meta:cross-product-reason`-Tags in `tests/tests_core/tests_ebt/` bereits `RUN-1`-konforme Dicts sind (`0` Funde für `NoCrossProductRule` und `NoLonelyNegationRule` auf `tests/`). `test_gate_1..3.py` bleiben als unabhängige LibCST-Wächter bestehen (nur gezielter Text-Fix in `test_gate_3.py:162`); die neuen Regeln werden in einer eigenen Test-Suite plus Dogfooding-Test geprüft und in `NODE_LIVING_DOCS` in `docs/core/GUIDE_Linter.md` und `docs/dev/core/DEV-GUIDE_2-5_Linter.md` synchronisiert.

---

## 1. Empirische Ist-Vermessung ($Q_{\text{Ist}}$ vs. $Q_{\text{Soll}}$)

### 1.1 Vermessener Ist-Zustand im Quellcode & in den Meta-Gates ($Q_{\text{Ist}}$)

| Datei & Symbol | Größe (`MODULE_LIMIT = 777`, `FUNCTION_LIMIT = 12`) | Realer Ist-Befund ($Q_{\text{Ist}}$) | Befund-Typ |
| :--- | :--- | :--- | :--- |
| [`../../../../../../src/qb_cubie/core/linter.py`](../../../../../../src/qb_cubie/core/linter.py#L14-L317) (`Linter`, `LinterDiagnostic`, `AstLinter`, `CstRule`, `CstLinter`, `DEFAULT_EXCLUDES`) | `317` Zeilen (`460` frei bis `777`, `183` bis `500`), `28` Funktionen; Top-5 Body-Zeilen: `_analyze_source` (`11/12`), `_ensure_installed` (`9/12`), `_collect_linters` (`9/12`), `add_diagnostic` (`9/12`), `_create_syntax_error` (`9/12`) | `Linter`-Protokoll (`name`, `register_excludes`, `check`) ist dependency-frei; `AstLinter` ebenso (`keep_default_excludes=True`). **`CstRule`** (`Z. 186-231`) erbt direkt von `libcst.CSTVisitor`, besitzt **kein** `analyze(...)` und wirft ohne `libcst` in `__init__` `RuntimeError("libcst is required...")`. **`CstLinter`** (`Z. 237-317`) wirft ohne `libcst` ebenfalls `RuntimeError`, crawlt `*.py` über `crawl_files` + `normalize_excludes` (`DEFAULT_EXCLUDES`) und wandelt `cst.ParserSyntaxError` in `E999` (`severity="fatal"`). | `[BLOCKER-PRÄVENTION]` |
| [`../../../../../../src/qb_cubie/core/linters/__init__.py`](../../../../../../src/qb_cubie/core/linters/__init__.py#L1-L11) | `11` Zeilen, `0` Funktionen | Exportiert `MyPy`, `Pylint`, `Ruff`; noch kein Submodul/`rules`-Subpaket und keine Built-in Meta-Gate-Regeln. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/__init__.py`](../../../../../../src/qb_cubie/core/__init__.py#L1-L72) & [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py#L1-L69) | `72` / `69` Zeilen (`1` / `0` Funktionen, max. `3/12`) | Exportieren `Linter`, `LinterDiagnostic`, `AstLinter`, `CstRule`, `CstLinter`, `Pylint`, `MyPy`, `Ruff`, `TagMetadata`, `ReviewTrace`, `ReviewTraceReporter`. Noch kein `SourceRule`, `SourceLinter` oder Built-in-Regel-Export. | `[HINWEIS]` |
| [`../../../../../../pyproject.toml`](../../../../../../pyproject.toml#L21-L51) & [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py#L40-L125) | `85` / `194` Zeilen | `libcst>=1.9,<2` liegt ausschließlich in `optional-dependencies.linters` (und `dev`), **nicht** in `dependencies`. `smoke_installed.py:40-42` prüft `all(hasattr(qb_cubie, name) for name in qb_cubie.__all__)` und importiert jedes Submodul via `pkgutil.walk_packages`. `smoke_installed.py:110-116` erzwingt im `core`-Wheel-Profil: `libcst` abwesend **und** `qb_cubie.CstLinter([])` wirft `RuntimeError` mit Match `qb-cubie\[linters\]`. | `[BELEG]` / `[RISIKO]` |
| [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py#L93-L102), [`rbt.py`](../../../../../../src/qb_cubie/core/rbt.py#L42-L49), [`protocols.py`](../../../../../../src/qb_cubie/core/protocols.py#L12-L50) | `769` / `266` / `466` Zeilen | Exakte positionale Indizes: `EBT.__init__`: `pre=2`, `post=3`, `expect=4`, `tags=9`; `WorldState`: `expect=5`; `RBT.__init__`: `tags=3`. `TagMetadata = Mapping[str, Any] \| Sequence[str] \| None` (`validate_tags` lehnt `set`, `str`, `bytes` per `TypeError("STATE-GUARD: ...")` ab). `VALID_SEVERITIES = ("error", "warning")` (`validate_severity`, `protocols.py:386-395`). | `[BELEG]` |
| [`../../../../../../tests/tests_meta/test_gate_1.py`](../../../../../../tests/tests_meta/test_gate_1.py#L1-L165) (`CanonicalImportRule`) | `165` Zeilen | Repo-spezifisches Meta-Gate (`META-CANONICAL-IMPORT`, `src.qb_cubie` vs. `qb_cubie`) auf LibCST-Basis. Nicht Bestandteil der generischen Drittprojekt-Regeln in `RUN-4`. | `[BELEG]` |
| [`../../../../../../tests/tests_meta/test_gate_2.py`](../../../../../../tests/tests_meta/test_gate_2.py#L1-L368) (`EbtCrossProductRule`) | `368` Zeilen (Regel + Helfer: `Z. 17-169`, `153` Zeilen) | Prüft `EBT(...)` (`pre_n > 1` und `positive_post_n > 1`, wobei `post={'quantor': 'all', ...}` als `1` zählt und `WorldState(..., expect=False/None)` nicht als positiv zählt); Freigabe nur über `tags={'meta:cross-product-reason': '<non-blank str>'}`; unterstützt positional (`2, 3, 9`), keyword, literale `**kwargs`, `qb_cubie.EBT`, Tuple/List/Dict-Wrapper. Regel lebt nur privat in `../../../../../../tests/tests_meta`. | `[ABWEICHUNG]` |
| [`../../../../../../tests/tests_meta/test_gate_3.py`](../../../../../../tests/tests_meta/test_gate_3.py#L1-L401) (`EbtLonelyNegationRule`) | `401` Zeilen (Regel + Helfer: `Z. 17-166`, `150` Zeilen) | Prüft `EBT(...)`, deren statische `post`-`WorldState`s zu 100 % `expect=False` oder `expect=None` tragen (`0pos/Kneg`); `EBT(..., post=WorldState(returns=1), expect=False)` ist bewusst sauber (`Z. 188`). **`[ABWEICHUNG]`:** Zeile `162` empfiehlt noch das seit `RUN-1` ungültige `set`-Literal `tags={'meta:negative-invariant'}` (und `Z. 119` akzeptiert noch `cst.Set` als Freigabe). | `[ABWEICHUNG]` |
| [`../../../../../../tests/tests_core/tests_linters/test_linter_cst.py`](../../../../../../tests/tests_core/tests_linters/test_linter_cst.py#L1-L160) & [`../../../../../../tests/test_styleguide.py`](../../../../../../tests/test_styleguide.py#L1-L94) | `160` / `94` Zeilen | `test_linter_cst.py` verankert `CstRule` + `CstLinter` (inkl. `FileNotFoundError`/`ValueError` `STATE-GUARD`s für Pfade). `test_styleguide.py` erzwingt aktiv `MODULE_LIMIT = 777`, `FUNCTION_LIMIT = 12` und einzeilige Docstrings auf ganz `../../../../../../src`. | `[BELEG]` |
| [`../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py`](../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py#L1-L1173) | `1173` Zeilen | Prüft strikte Isolation unter `src/qb_cubie/core/services/*`, Neutralität von `core/service_core/*` und Lazy-Import in `cli.py`. Nutzung von `service_core.guards` und `service_core.workspace` aus `core/linter.py` / `core/linters/rules/` folgt der erlaubten Einbahnstraße. | `[BELEG]` |

### 1.2 Empirische Baseline-Proben (lesend verifiziert)

1. **Pre-Flight (`git status --short && git log -n 1 --oneline`):** Ausschließlich `?? docs/misc/runs/ask_the_docs_feedback/` (Klasse-1-/Klasse-2-Laufartefakte), `HEAD` auf `3a3a6c3d`, `0` Diff in `../../../../../../src`, `tests/` und produktiven `docs/`.
2. **Bestands-Tests (`.venv/bin/python -m pytest -q tests/tests_meta/test_gate_1.py tests/tests_meta/test_gate_2.py tests/tests_meta/test_gate_3.py tests/tests_core/tests_linters/test_linter_cst.py tests/test_styleguide.py`):** `106 passed in 26.60s`.
3. **Empirische Token-Probe (`tokenize.generate_tokens` unter Python 3.13):**
   - Bei ungeschlossener Klammer mit Kommentar (`def f(\n    x  # noqa: F401\n`) liefert `tokenize` zuerst das Kommentar-Token `((2, 7), '# noqa: F401')` und wirft danach `tokenize.TokenError('unexpected EOF in multi-line statement', (2, 0))`.
   - Bei ungeschlossenem String (`x = "# noqa\n`) liefert `tokenize` `0` Kommentare und wirft `tokenize.TokenError('unterminated string literal (detected at line 1)', (1, 5))`.
   - Bei fehlerhafter Einrückung kann `tokenize` `IndentationError` werfen.
4. **Empirische Repo-Bestandsaufnahme (Inline-Suppressions & Meta-Tags):**
   - `../../../../../../src` enthält `22` und `tests/` enthält `29` beabsichtigte Inline-Suppression-Kommentare (z. B. `# type: ignore[import-untyped]` für `loky`/`cloudpickle`, `# noqa: BLE001` in Arena-/Runner-Tests).
   - Alle `12` realen Meta-Tag-Nutzungen im Repository (`test_ebt_args_normalization.py`, `test_ebt_quantors.py`, `test_ebt_run_isolation.py`) verwenden ausnahmslos das `RUN-1`-konforme Dict-Format `tags={"meta:cross-product-reason": "..."}`; kein realer Produkt-Test nutzt `set`-Tags.

### 1.3 Soll-Zustand ($Q_{\text{Soll}}$) und Scope-Schranken

- **In-Scope (`RUN-4`):**
  1. Dependency-freies Regel-Protokoll (`SourceRule`), stdlib-only Runner (`SourceLinter`, implementiert `Linter`) und abwärtskompatible `CstLinter`-Brücke in `../../../../../../src/qb_cubie/core/linter.py`.
  2. Exportierbares, selbst-getestetes Subpaket `../../../../../../src/qb_cubie/core/linters/rules` mit vier Built-in-Regeln: `NoInlineSuppressionRule`, `NoCrossProductRule`, `NoLonelyNegationRule`, `TagContractRule` (plus `DEFAULT_SUPPRESSION_PATTERNS`), konsistent re-exportiert über `qb_cubie.core.linters.rules`, `qb_cubie.core.linters`, `qb_cubie.core` und `qb_cubie`.
  3. Vollständige Verträglichkeit mit `smoke_installed.py` (Core-Wheel ohne `libcst`), `test_styleguide.py` (`FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777`, Ziel `<= 500`), `test_lint.py` (`ruff`, `pylint`, `mypy --warn-unreachable`) und `test_service_architecture_gate.py`.
  4. Minimale Korrektur des veralteten `set`-Literal-Hinweises in `tests/tests_meta/test_gate_3.py:162` ohne Schwächung bestehender Meta-Gates; Doku-Sync in `../../../../../core/GUIDE_Linter.md` und `docs/dev/core/DEV-GUIDE_2-5_Linter.md` in `NODE_LIVING_DOCS`.
- **Strikt Out-of-Scope:** Ersetzen von `tests/tests_meta/test_gate_1..3.py`, neue Runtime-Dependencies in `../../../../../../pyproject.toml`, 2D-Suite-Layering-Kapitel in `docs/GUIDE_Quality-Assurance.md` (`RUN-5`), Repo-weites Erzwingen von `NoInlineSuppressionRule` auf `qb-cubie` selbst.

---

## 2. Konkurrierende Makro-Konzepte (A vs. B vs. C)

| Dimension | Konzept A: Reine `CstRule`-Subklassen (`libcst`) | **Konzept B: Stdlib-`SourceRule` + `SourceLinter` + `CstLinter`-Brücke (EMPFOHLEN)** | Konzept C: Jede Regel als eigenes `Linter`-Backend |
| :--- | :--- | :--- | :--- |
| **Laufzeit-Abhängigkeit** | `[BLOCKER]` Harte Laufzeit-Abhängigkeit auf `libcst` (`qb-cubie[linters]`); im Core-Install sofort `RuntimeError` | **0 neue Abhängigkeiten:** Reine Python-3.13-Stdlib (`ast`, `tokenize`, `re`); 100 % lauffähig im Core-Wheel ohne `libcst` | 0 neue Abhängigkeiten (stdlib) |
| **Einbindung in `AstLinter` / `CstLinter`** | Nur über `CstLinter(rules=[...])` (erfordert `libcst`) | **Beides nahtlos:** `SourceLinter(rules=[...])` (standalone & in `AstLinter(...)`) **und** direkt mischbar in `CstLinter(rules=[CustomCstRule(), NoCrossProductRule()])` | Nur `AstLinter(Rule1(), Rule2(), ...)`; nicht in `CstLinter` nutzbar |
| **I/O- & Architektur-Hygiene** | 1× Crawl in `CstLinter`, aber zustandsbehaftete `self.diagnostics`-Mutation pro Regel | **1× Crawl in `SourceLinter`**, Regeln sind zustandslose **Pure Worker** (`analyze(source, path) -> list[LinterDiagnostic]`, Style-Guide-konform) | `[RISIKO]` **4× Dateisystem-Crawl & 4× File-Read** für dasselbe `../../../../../../tests`-Verzeichnis; vermischt I/O-State und Analyse-Logik |
| **`smoke_installed.py`-Parität** | Importierbar, aber Regeln im `core`-Profil nicht instanziierbar | **100 % grün:** `CstLinter([])` wirft im `core`-Profil weiter `RuntimeError("...qb-cubie[linters]...")`, während `SourceLinter` + alle 4 Regeln im `core`-Profil voll funktionieren | Grün, aber hohe Code-Duplikation |
| **Bruchstellen (`[RISIKO]`)** | `[BLOCKER]` Verfehlt das Ziel dependency-freier Core-Bausteine für Drittprojekte ohne `[linters]`-Extra; `NoInlineSuppressionRule` muss `tokenize` trotzdem um `CstRule` herumschleusen | `[RISIKO]` Zwei ergänzende Regel-Protokolle (`SourceRule` vs. `CstRule`) müssen in `GUIDE_Linter.md` klar erklärt werden; `CstLinter._analyze_source` (`11/12`) muss für `FUNCTION_LIMIT` zerlegt werden — beides sauber beherrschbar | `[RISIKO]` N-fache I/O-Kosten, Verletzung von SRP / *Pure Worker & Stateful Orchestrators*, keine Komposition mit eigenen `CstRule`s |
| **Urteil** | Verworfen (`libcst`-Zwang im Core) | **Standard-Empfehlung** | Verworfen (I/O-Multiplikation & SRP-Bruch) |

---

## 3. Falsifizierbare Kernhypothesen (`H1`–`H6`)

### Hypothese H1 — `SourceRule`, `SourceLinter`, `CstLinter`-Brücke & Subpaket `qb_cubie.core.linters.rules`

- **Beobachteter Ist-Befund:** `CstRule` (`linter.py:186-231`) und `CstLinter` (`linter.py:237-317`) hängen hart an `libcst` (`smoke_installed.py:113-114`), während `AstLinter`, `service_core.workspace.crawl_files` und `service_core.guards` bereits vollständig dependency-frei sind.
- **Hypothese & Ziel-Skizze (`Soll`):** In `../../../../../../src/qb_cubie/core/linter.py` werden das zustandslose Protokoll `SourceRule` und der `Linter`-konforme Runner `SourceLinter` ergänzt, `CstLinter._analyze_source` unterstützt additiv `SourceRule`-Instanzen, und die vier Built-in-Regeln liegen modular im Subpaket `src/qb_cubie/core/linters/rules/`:

```text
# src/qb_cubie/core/linter.py
@runtime_checkable
class SourceRule(Protocol):
    """Defines a dependency-free Python source rule returning structured diagnostics."""

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]:
        """Analyze Python source text with optional file path and return diagnostics."""
        ...

class SourceLinter:
    """Implements the Linter protocol for dependency-free SourceRule validation."""

    def __init__(
        self,
        rules: Sequence[SourceRule],
        excludes: Optional[Sequence[str]] = None,
        *,
        keep_default_excludes: bool = True,
    ) -> None: ...

    @property
    def name(self) -> str: ...  # "Source-Linter"
    def register_excludes(self, excludes: Sequence[str]) -> None: ...
    def check(self, target: Union[str, Path]) -> List[LinterDiagnostic]: ...

# Subpaket-Zuschnitt (alle Module <= 230 Zeilen, 0 libcst-Imports):
# src/qb_cubie/core/linters/rules/
#   __init__.py          -> DEFAULT_SUPPRESSION_PATTERNS + alle 4 Regeln (__all__)
#   _ast_helpers.py      -> reine ast-Helfer (Call-/Param-/Literal-/Alias-/E999-Bau)
#   suppression.py       -> NoInlineSuppressionRule, DEFAULT_SUPPRESSION_PATTERNS
#   cross_product.py     -> NoCrossProductRule
#   lonely_negation.py   -> NoLonelyNegationRule
#   tag_contract.py      -> TagContractRule
```

- **Gegenhypothese / Risiko:** Bei unvorsichtiger Änderung an `CstLinter.__init__` könnte der `core`-Wheel-Test `smoke_installed.py:113-114` (`CstLinter([])` muss ohne `libcst` `RuntimeError` werfen) brechen, oder ein versehentlicher `libcst`-Import in `rules/` würde Core-Nutzer blockieren.
- **Falsifikationskriterium:** Ein Subprozess mit `sys.meta_path`-Blocker gegen `libcst` importiert `qb_cubie`, `qb_cubie.core`, `qb_cubie.core.linters` und `qb_cubie.core.linters.rules`, führt `SourceLinter` mit allen 4 Regeln erfolgreich aus **und** bestätigt gleichzeitig, dass `CstLinter([])` weiterhin `RuntimeError("...qb-cubie[linters]...")` wirft.

### Hypothese H2 — Tokenbasierte Inline-Suppression-Erkennung (`NoInlineSuppressionRule`)

- **Beobachteter Ist-Befund:** Bisher existiert keine Built-in-Regel gegen Inline-Linter-Unterdrückungen; handgeschriebene Regex-Scans auf Rohtext erzeugen False Positives in Test-Strings, Docstrings und F-Strings.
- **Hypothese & Ziel-Skizze (`Soll`):** `NoInlineSuppressionRule` tokenisiert Quelltext ausschließlich mit stdlib `tokenize.generate_tokens`, prüft ausschließlich `tokenize.COMMENT`-Tokens gegen vorkompilierte Regex-Muster und meldet pro getroffenem Kommentar exakt eine Diagnose (kein Mehrfach-Spam bei überlappenden Mustern):

```text
DEFAULT_SUPPRESSION_PATTERNS: Final[tuple[str, ...]] = (
    r"\bnoqa\b",
    r"\btype\s*:\s*ignore\b",
    r"\bpylint\s*:\s*disable\b",
    r"\bpyright\s*:\s*ignore\b",
)

class NoInlineSuppressionRule:
    """Detect inline linter-suppression comments via Python's stdlib tokenizer."""

    def __init__(
        self,
        patterns: Optional[Sequence[str]] = None,
        *,
        case_sensitive: bool = False,
        rule_id: str = "META-NO-INLINE-SUPPRESSION",
        severity: str = "error",
    ) -> None: ...

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]: ...
```

- **Gegenhypothese / Risiko:** (a) Fehlende Wortgrenzen könnten reguläre Kommentare wie `# No quality issue` oder `# Check pylint docs` treffen; (b) `tokenize.TokenError` oder `IndentationError` bei unvollständiger Syntax könnten unbehandelt abstürzen; (c) benutzerdefinierte Literal-Muster wie `patterns=["# noqa", "# nosec"]` müssen gegen `tok.string` (inkl. führendem `#`) genauso zuverlässig treffen wie Regexes (`r"\bnosec\b"`).
- **Falsifikationskriterium:** String-, Docstring- und F-String-Proben mit `# noqa` / `# type: ignore` sowie harmlose Kommentare liefern `[]`; alle 4 Default-Familien (inkl. `# pylint: disable-next=...`, `# ruff: noqa: F401`, `# NOQA`) liefern exakte 1-basierte Zeilen- & 0-basierte Spaltenkoordinaten; ungeschlossene Strings liefern eine `E999`-Diagnose (`severity="fatal"`) statt einer Exception; invalide Regex-/Typ-Argumente lösen im Konstruktor `STATE-GUARD`-Fehler aus.

### Hypothese H3 — Kreuzprodukt-Erkennung mit `RUN-1`-konformer Begründung (`NoCrossProductRule`)

- **Beobachteter Ist-Befund:** `../../../../../../tests/tests_meta/test_gate_2.py` prüft `EBT`-Kreuzprodukte bereits zuverlässig via LibCST, ist aber nicht aus `qb_cubie` importierbar und erkennt keine lokalen Import-Aliase (`from qb_cubie import EBT as MyEBT`).
- **Hypothese & Ziel-Skizze (`Soll`):** `NoCrossProductRule` portiert die exakte Semantik von `test_gate_2.py` auf stdlib `ast`, ergänzt automatische Erkennung modulinterner `ImportFrom`-Aliase sowie konfigurierbare `ebt_names`/`worldstate_names` und meldet `META-EBT-CROSS-PRODUCT` mit eindeutiger Dict-Syntax (`tags={'meta:cross-product-reason': '...'}`):

```text
class NoCrossProductRule:
    """Detect unjustified NxM EBT cross-product contracts via stdlib AST analysis."""

    def __init__(
        self,
        *,
        reason_tag_key: str = "meta:cross-product-reason",
        rule_id: str = "META-EBT-CROSS-PRODUCT",
        severity: str = "error",
        ebt_names: Optional[Sequence[str]] = None,
        worldstate_names: Optional[Sequence[str]] = None,
    ) -> None: ...

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]: ...
```

- **Gegenhypothese / Risiko:** (a) Fehlinterpretation von `post={"quantor": "all", "states": [...]}` (Konjunktion, kein Kreuzprodukt!) würde bestehende Tests falsch flaggen; (b) `0 == False` in Python könnte `WorldState(returns=1, expect=0)` fälschlich als `expect=False` einstufen, wenn nicht strikt `is False` / `is None` geprüft wird; (c) `tags=["meta:cross-product-reason"]` (ohne Begründungstext) oder `tags={"meta:cross-product-reason": "   "}` dürfen nicht als Freigabe durchgehen.
- **Falsifikationskriterium:** Alle 12 Clean-Proben und 14 Fault-Proben analog zu `test_gate_2.py` plus Import-Alias (`from qb_cubie import EBT as MyEBT`), Custom-Wrapper (`ebt_names=("EBT", "AppEBT")`), `tags=["meta:cross-product-reason"]` (rejected) und Dogfooding auf `qb-cubie/tests/` (`[]`) bestehen deterministisch.

### Hypothese H4 — Einsame Negationen (`0pos/Kneg`) & optionaler `EBT(expect=False)`-Guard (`NoLonelyNegationRule`)

- **Beobachteter Ist-Befund:** `../../../../../../tests/tests_meta/test_gate_3.py` prüft `0pos/Kneg` in `post`, lässt `EBT(..., post=WorldState(returns=1), expect=False)` bewusst zu (`Z. 188`, im Einklang mit `GUIDE_Expect-Flags.md` Abschnitt 4), empfiehlt in Zeile `162` jedoch noch das seit `RUN-1` ungültige `set`-Literal `tags={'meta:negative-invariant'}`. Drittprojekte wie `ask-the-docs` wünschen zudem optional einen strikten Guard gegen ungetaggtes `EBT(..., expect=False)`.
- **Hypothese & Ziel-Skizze (`Soll`):** `NoLonelyNegationRule` prüft standardmäßig exakt `0pos/Kneg` in `post` (mit `RUN-1`-konformer Freigabe **nur** über `dict` mit `True`/nicht-leerem `str` oder `list`/`tuple` — **kein `set`-Literal!**) und bietet über `flag_ebt_expect_false: bool = False` einen expliziten Opt-in-Guard für `EBT(..., expect=False)` (bei Doppel-Negation genau 1 Diagnose `0pos/Kneg` ohne Duplikat):

```text
class NoLonelyNegationRule:
    """Detect EBT post-state contracts containing only negative WorldStates (0pos/Kneg)."""

    def __init__(
        self,
        *,
        exempt_tag: str = "meta:negative-invariant",
        flag_ebt_expect_false: bool = False,
        rule_id: str = "META-EBT-LONELY-NEGATION",
        severity: str = "error",
        ebt_names: Optional[Sequence[str]] = None,
        worldstate_names: Optional[Sequence[str]] = None,
    ) -> None: ...

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]: ...
```

- **Gegenhypothese / Risiko:** (a) Eine fragile dateiübergreifende „gibt es irgendwo im Modul einen positiven Test für dasselbe Target?“-Heuristik würde bei Lambdas, Closures, Fixtures oder Methoden-Targets massenhaft False Positives/Negatives erzeugen; (b) `WorldState(raises=ExceptionExpectation(ValueError))` darf niemals als Negation verwechselt werden (es ist ein positiver Ausnahme-Vertrag mit `expect=True`); (c) Akzeptieren von `set`-Literalen (`tags={"meta:negative-invariant"}`) würde ungültige `TagMetadata` still durchwinken, die zur Laufzeit in `EBT(...)` mit `TypeError` crashen.
- **Falsifikationskriterium:** Alle Clean-Proben (inkl. `ExceptionExpectation`, gemischtem `post={"quantor": "all", "states": [pos, neg]}`, `EBT(..., post=pos, expect=False)` im Default-Modus, dynamischem `post`/`expect`, gültigen Dict-/List-/Tuple-Tags) liefern `[]`; `tags={"meta:negative-invariant"}` (`set`-Literal!) wird bei `0pos/1neg` **abgelehnt** (Diagnose mit Dict-Empfehlung); `flag_ebt_expect_false=True` erkennt ungetaggtes `EBT(..., expect=False)` (`node_name="ebt-expect-false"`) und respektiert `exempt_tag`.

### Hypothese H5 — Konfigurierbare Tag-Vertragsprüfung für `EBT` & `RBT` (`TagContractRule`)

- **Beobachteter Ist-Befund:** Seit `RUN-1` teilen `EBT.tags` und `RBT.tags` denselben Typ `TagMetadata`, doch Drittprojekte müssen bislang eigene AST-Validatoren schreiben, um Pflicht-Schlüssel (`origin`, `kind`, `authority`, `subject`), erlaubte Enum-Werte und Pfad-zu-Origin-Zuordnungen statisch durchzusetzen.
- **Hypothese & Ziel-Skizze (`Soll`):** `TagContractRule` prüft konfigurierbare Ziel-Aufrufe (Standard `targets=("EBT", "RBT")` inkl. positionaler `tags`-Indizes `EBT: 9`, `RBT: 3`, keyword `tags=...`, literaler `**kwargs` und modulinterner Aliase) gegen `required_keys`, `allowed_values` und `path_to_origin(path)`:

```text
class TagContractRule:
    """Enforce static tag taxonomy contracts on EBT/RBT calls via stdlib AST analysis."""

    def __init__(
        self,
        required_keys: Optional[Sequence[str]] = None,
        allowed_values: Optional[Mapping[str, Sequence[str]]] = None,
        path_to_origin: Optional[Callable[[Path], Optional[str]]] = None,
        *,
        origin_key: str = "origin",
        targets: Sequence[str] = ("EBT", "RBT"),
        severity: str = "error",
    ) -> None: ...

    def analyze(self, source: str, path: Optional[Path] = None) -> List[LinterDiagnostic]: ...
```

**Kanonische `rule_id`-Taxonomie von `TagContractRule` (eindeutig, ohne Kaskaden-Spam):**

| `rule_id` | Auslösebedingung | `node_name` |
| :--- | :--- | :--- |
| `META-TAG-MISSING` | Kein `tags`-Argument (oder `tags=None`), obwohl `required_keys` oder `path_to_origin(path)` (ungleich `None`) Tags verlangen | Name des Ziel-Calls (z. B. `"EBT"`, `"RBT"`) |
| `META-TAG-INVALID-TYPE` | Statisches Nicht-Dict-Literal als `tags` (`list`, `tuple`, `set`, `str`, `int`, `bool`) | Beobachteter Typname (z. B. `"list"`, `"set"`) |
| `META-TAG-DYNAMIC` | Nicht-statischer `tags`-Ausdruck (`tags=var`, `tags=fn()`, `{**BASE, ...}`, dynamischer Key, oder dynamischer Wert für einen geprüften Key) | `"tags"` bzw. betroffener Key |
| `META-TAG-MISSING-KEY` | Pflicht-Key aus `required_keys` (oder `origin_key` bei aktivem `expected_origin`) fehlt im statischen `tags`-Dict (keine Doppelmeldung, falls `origin_key` in `required_keys` steht) | Fehlender Key |
| `META-TAG-INVALID-VALUE` | Statischer Wert eines Pflicht-Keys ist leer/blank/`None`, ODER Wert eines `allowed_values`-Keys ist kein `str` bzw. nicht in `allowed_values[key]` | Betroffener Key |
| `META-TAG-ORIGIN-MISMATCH` | Bei `path is not None` und `expected = path_to_origin(path)` (`str`): vorhandener statischer Wert von `tags[origin_key]` weicht von `expected` ab | `origin_key` (Standard `"origin"`) |

- **Gegenhypothese / Risiko:** (a) Eine leer konfigurierte `TagContractRule()` (alle drei Einschränkungen `None`/leer) wäre ein stiller *Vacuous Pass* $\to$ per `STATE-GUARD` im Konstruktor mit `ValueError` verboten; (b) `path_to_origin` darf bei In-Memory-Strings (`path is None`) nicht aufgerufen werden, und bei Rückgabe von `None` für Hilfsdateien kein falsches `META-TAG-ORIGIN-MISMATCH` werfen; (c) unbekannte Zusatz-Keys (wie `"meta:cross-product-reason"` oder `"meta:negative-invariant"`) müssen erlaubt bleiben, damit alle vier Regeln frei kombinierbar sind.
- **Falsifikationskriterium:** Alle sechs `rule_id`s werden durch dedizierte Fault-Proben auf `EBT` und `RBT` (keyword + positional) exakt ausgelöst; gültige `EBT`/`RBT`-Aufrufe inkl. Zusatz-Keys ergeben `[]`; fehlerhafte Konstruktor- und Callback-Typen lösen `STATE-GUARD` (`TypeError`/`ValueError`) aus.

### Hypothese H6 — 10–15-Zeilen-Drittprojekt-Komposition (End-to-End-Ergonomie)

- **Beobachteter Ist-Befund:** Laut [`RUN-001.md`](../RUN-001.md#L26-L36) mussten Drittprojekte wie `ask-the-docs` ~500 Zeilen handgeschriebene AST-Meta-Gate-Logik in `tests/tests_tests/` pflegen.
- **Hypothese & Ziel-Skizze (`Soll`):** Mit den vier Built-in-Regeln und `SourceLinter` reduziert sich eine vollständige mehrschichtige Meta-Gate-Prüfung auf ~12 Zeilen deklarativen Code (ohne `libcst`!):

```text
from pathlib import Path
from qb_cubie import (
    NoCrossProductRule,
    NoInlineSuppressionRule,
    NoLonelyNegationRule,
    SourceLinter,
    TagContractRule,
)

TESTS_ROOT = Path(__file__).resolve().parents[1]
ORIGIN_MAP = {"tests_core": "core", "tests_cli": "cli"}

linter = SourceLinter(
    rules=[
        NoInlineSuppressionRule(),
        NoCrossProductRule(),
        NoLonelyNegationRule(flag_ebt_expect_false=True),
        TagContractRule(
            required_keys=("origin", "kind", "authority", "subject"),
            allowed_values={"kind": ("unit", "contract", "review"), "authority": ("spec", "meta")},
            path_to_origin=lambda p: next((v for k, v in ORIGIN_MAP.items() if k in p.parts), None),
        ),
    ],
    excludes=[".arenas"],
)
diagnostics = linter.check(TESTS_ROOT)
assert diagnostics == []
```

- **Gegenhypothese / Risiko:** Wenn sich zwei Regeln gegenseitig stören (z. B. `TagContractRule` verwirft `"meta:cross-product-reason"`, oder `SourceLinter` vergisst `DEFAULT_EXCLUDES` und scannt `../../../../../../.venv`), scheitert das reale Drittprojekt-Szenario trotz grüner Einzeltests.
- **Falsifikationskriterium:** Ein End-to-End-Integrationstest in `PHASE_RED` (`M12`) legt genau diese Multi-Layer-Struktur (`tests_core/`, `tests_cli/`, `../../../../../../.venv`) in `tmp_path` an und beweist sowohl `[]` auf einer sauberen Suite (inkl. gerechtfertigtem Cross-Product + `RBT`) als auch den präzisen Fund je verletzter Regel.

---

## 4. Vier-Säulen-Meta-QA & Falsifizierbare Fehler-/Mutanten-Matrix

### 4.1 Prüfung der Säulen 1–3 (vor `NODE_PHASE_RED`)

| Meta-QA-Säule | Potenzielle Schwachstelle in `RUN-4` | Verbindliche Gegenmaßnahme für `NODE_PHASE_RED` |
| :--- | :--- | :--- |
| **Säule 1: Logische Subsumtion** ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$) | Ein Test prüft nur `len(diagnostics) == 1` ohne `rule_id`, `line`, `column`, `file_path` und `node_name`, wodurch eine falsch ausgelöste Regel (z. B. `E999` oder `META-TAG-DYNAMIC` statt `META-TAG-INVALID-TYPE`) unentdeckt bliebe. | Jede Fault-Probe prüft **alle** Kernfelder (`len(diags) == 1`, exakte `rule_id`, exakte `line`, `node_name`, `severity`, `file_path` bei Datei-Proben); jede Regel hat getrennte Clean- und Fault-Proben. |
| **Säule 2: Prädikatenlogische Tautologien** | `OR`-Prädikate wie `d.rule_id == "META-TAG-MISSING" or d.rule_id == "META-TAG-DYNAMIC"` oder `any(...)` ohne Längenprüfung würden falsche Fehlercodes oder Duplikat-Spam maskieren. | Strikt konjunktive Prädikate (`len(diags) == expected` **und** exakte Menge/Reihenfolge der `(rule_id, line, node_name)`-Tupel); Doppel-Negations-Probe prüft explizit `len(diags) == 1` (kein Duplikat). |
| **Säule 3: *Vacuous Passes* (`0pos/Kneg`)** | (a) Ein `SourceLinter`-Ordner-Test prüft `diagnostics == []` auf einem Verzeichnis, das gar keine gültigen `EBT`/`RBT`-Aufrufe oder nur ausgeschlossene Dateien enthält; (b) `TagContractRule()` ohne Einschränkungen wäre immer grün; (c) `NoInlineSuppressionRule` auf leeren Strings. | (a) Jeder Verzeichnis-/End-to-End-Test kombiniert eine saubere Positiv-Kontrolle mit gezielt platzierten Defekt-Dateien (und ausgeschlossener `.venv/bad.py`), sodass der Test nur grün wird, wenn der Crawler real gescannt hat; (b) `TagContractRule()` ohne Einschränkungen wird per `STATE-GUARD` (`ValueError`) verboten; (c) alle Tests halten Meta-Gate 2 & 3 ein (keine `0pos/Kneg`-Verträge). |

### 4.2 Säule 4: Fehler- & Mutanten-Überlebens-Matrix (`M1`–`M12`)

Jeder Mutant beschreibt einen konkreten Implementierungsdefekt und das deterministische Pflicht-Prüfkriterium, das in `NODE_PHASE_RED` fehlschlagen muss, solange der Defekt besteht:

| ID | Plausibler Defekt / Mutant | Pflicht-Prüfkriterium in `NODE_PHASE_RED` (`../../../../../../tests/tests_core/tests_linters/test_meta_gate_rules.py`) |
| :-: | :--- | :--- |
| **M1** | `SourceLinter` verliert `DEFAULT_EXCLUDES`, ignoriert `keep_default_excludes=False`, weist fehlende/ungültige Pfade oder bare `str` in `excludes`/`rules` nicht per `STATE-GUARD` ab, oder bricht ohne `libcst` ab. | Verzeichnis-Proben mit `.venv`/`__pycache__`/`.git` + `keep_default_excludes=True/False` + additive `excludes`/`register_excludes`; Pfad-Guards (`FileNotFoundError`/`ValueError`/`TypeError` mit `STATE-GUARD:`); Subprozess-Probe mit `sys.meta_path`-Blocker für `libcst`, die `SourceLinter` + alle 4 Regeln ausführt **und** bestätigt, dass `CstLinter([])` weiter `RuntimeError("...qb-cubie[linters]...")` wirft. |
| **M2** | Öffentliche Exporte fehlen in `qb_cubie.core.linters.rules`, `qb_cubie.core.linters`, `qb_cubie.core` oder `qb_cubie` (`__all__`), ODER `CstLinter` kann `SourceRule` nicht neben einer `CstRule` ausführen. | Export-Identitätsprüfung über alle 4 Paketebenen + `__all__`; Mischbetriebs-Test `CstLinter(rules=[CustomCstRule(), NoInlineSuppressionRule(), NoCrossProductRule()])` auf In-Memory-String und Disk-Datei (exakte `file_path`- & Koordinaten-Prüfung). |
| **M3** | `NoInlineSuppressionRule` matcht fälschlich Strings/Docstrings/F-Strings oder reguläre Kommentare, ODER übersieht `# noqa`, `# noqa: F401`, `# ruff: noqa`, `# type: ignore[arg-type]`, `# pylint: disable=W0101`, `# pylint: disable-next=W0101`, `# pyright: ignore[...]`, `# NOQA`. | Clean-Proben (Strings, Triple-Quoted-Docstrings, F-Strings, harmlose Kommentare `# No quality issues`, `# Check pylint docs`) $\to$ `[]`; Fault-Proben für alle Default-Muster (inkl. Case-Insensitivity & Zeilen-/Spalten-Offset) $\to$ exakt 1 `META-NO-INLINE-SUPPRESSION`-Diagnose pro Kommentar (auch bei zwei Mustern im selben Kommentar). |
| **M4** | `NoInlineSuppressionRule` weist invalide Konstruktor-Argumente (bare `str`, `[]`, `[""]`, invalider Regex `"[unclosed"`, `case_sensitive=1`, ungültige `severity`) nicht per `STATE-GUARD` ab, ODER stürzt bei `tokenize.TokenError` / `IndentationError` ab. | `STATE-GUARD`-Proben (`TypeError`/`ValueError` mit `STATE-GUARD:`) für alle ungültigen Argumente; Custom-Patterns + `case_sensitive=True`-Probe; kaputte Syntax (`x = "# noqa\n`, ungeschlossene Klammer) $\to$ deterministische `E999`-Diagnose (`severity="fatal"`, kein Crash). |
| **M5** | `NoCrossProductRule` übersieht `2x2`/`3x4` Cross-Products (List, Tuple, positional `EBT(f, None, [p1, p2], [q1, q2])`, `**kwargs`, `qb_cubie.EBT`, Import-Alias `from qb_cubie import EBT as MyEBT`, `post={"quantor": "exists", ...}`), ODER erzeugt False Positives bei `1xN`, `Nx1`, `post={"quantor": "all", ...}` oder `1pos+1neg`. | Vollständige Clean- & Fault-Matrix analog `test_gate_2.py` + Import-Alias- & `ebt_names`-Wrapper-Proben + `WorldState(returns=1, expect=0)` (kein `False`-Missverständnis!) $\to$ exakte `rule_id="META-EBT-CROSS-PRODUCT"`, `line`, `node_name="2x2"`/`"3x4"`. |
| **M6** | `NoCrossProductRule` akzeptiert leere/blanke/nicht-`str` Begründungen (`""`, `"   "`, `True`) oder Listen-Tags `tags=["meta:cross-product-reason"]` als Freigabe, ODER gibt veraltete `set`-Syntax in der Meldung aus. | Fault-Proben mit `""`, `"   "`, `True`, `tags=["meta:cross-product-reason"]`, fremdem Key; Clean-Proben mit nicht-leerem String & implizit konkateniertem String; Meldung enthält `tags={'meta:cross-product-reason': '...'}` (kein `set`-Literal!). |
| **M7** | `NoLonelyNegationRule` übersieht `0pos/Kneg` (`expect=False`, `expect=None`, positional, `**kwargs`, `post={"quantor": "all", "states": ...}`, Import-Alias), erzeugt False Positives bei `ExceptionExpectation`/gemischtem `post`/dynamischen Ausdrücken, ODER akzeptiert das `RUN-1`-ungültige `set`-Literal `tags={"meta:negative-invariant"}`. | Clean-Proben (positives `WorldState`, `ExceptionExpectation`, gemischtes `all`, dynamisches `post`/`expect`, gültige Dict-/List-/Tuple-Freigaben) $\to$ `[]`; Fault-Proben inkl. **`tags={"meta:negative-invariant"}` (`set` muss abgelehnt werden!)**, `{'meta:negative-invariant': False}`, `{'meta:negative-invariant': '   '}` $\to$ `META-EBT-LONELY-NEGATION`, `node_name="0pos/Kneg"`, Meldung empfiehlt Dict-Syntax. |
| **M8** | `NoLonelyNegationRule()` flaggt fälschlich `EBT(target=f, post=WorldState(returns=1), expect=False)` im Default-Modus, ODER `NoLonelyNegationRule(flag_ebt_expect_false=True)` übersieht ungetaggtes `EBT(..., expect=False)` bzw. erzeugt bei Doppel-Negation 2 Diagnosen. | Default-Modus: `EBT(target=f, post=WorldState(returns=1), expect=False)` $\to$ `[]`; Opt-in-Modus (`flag_ebt_expect_false=True`): ungetaggtes `EBT(..., expect=False)` (keyword, positional Index `4`, `**kwargs`) $\to$ 1 Diagnose (`node_name="ebt-expect-false"`), getaggtes `EBT(..., expect=False, tags={"meta:negative-invariant": "Red probe"})` $\to$ `[]`, Doppel-Negation (`0pos/1neg` + `expect=False`) $\to$ exakt **1** Diagnose (`0pos/1neg`). |
| **M9** | `TagContractRule` ignoriert `RBT(...)` (inkl. positional Index `3`), übersieht fehlendes `tags` (`META-TAG-MISSING`), fehlenden Pflicht-Key (`META-TAG-MISSING-KEY`), leeren/blanken Pflicht-Wert oder unzulässigen Wert (`META-TAG-INVALID-VALUE`), ODER blockiert gültige Zusatz-Keys (`"meta:cross-product-reason"`). | Clean-Proben für `EBT` & `RBT` (keyword, positional, `**kwargs`, Import-Alias, Zusatz-Keys); Fault-Proben für fehlendes `tags`/`tags=None`, fehlenden Key (in Deklarationsreihenfolge), `""`/`"   "`/`None` als Pflicht-Wert, unzulässigen `allowed_values`-Wert (String & Nicht-String). |
| **M10** | `TagContractRule` trennt falsche Literal-Typen (`META-TAG-INVALID-TYPE`) nicht sauber von dynamischen Ausdrücken (`META-TAG-DYNAMIC`), ODER handhabt `path_to_origin` falsch (Origin-Mismatch, `path=None` In-Memory, `path_to_origin(path) is None`, doppelte Meldung bei fehlendem `origin_key`, ungültige Callback-Rückgabe). | Fault-Proben: `tags=["a"]` / `tags={"a"}` / `tags="a"` $\to$ `META-TAG-INVALID-TYPE`; `tags=VAR` / `tags=build()` / `tags={**BASE, "kind": "unit"}` / `tags={"kind": var}` $\to$ `META-TAG-DYNAMIC`; Disk-Proben mit `path_to_origin`: Match $\to$ `[]`, Mismatch $\to$ `META-TAG-ORIGIN-MISMATCH`, fehlender `origin_key` $\to$ genau 1 `META-TAG-MISSING-KEY`, `path=None` und Callback-Rückgabe `None` $\to$ kein Origin-Fehler, Callback-Rückgabe `123` / `""` $\to$ `STATE-GUARD` (`TypeError`/`ValueError`). |
| **M11** | Konstruktor-`STATE-GUARD`s fehlen oder akzeptieren leere `TagContractRule()`, bare `str`, nicht-aufrufbares `path_to_origin`, ungültige `severity`, non-`bool` `flag_ebt_expect_false`, ODER eine AST-Regel crasht bei `SyntaxError` statt `E999` zu liefern. | Parametrisierte `STATE-GUARD`-Matrix über alle 4 Regeln (`TypeError`/`ValueError` mit `STATE-GUARD:`); `SyntaxError`-Probe (`def broken(:\n`) auf `NoCrossProductRule`, `NoLonelyNegationRule`, `TagContractRule` $\to$ 1 Diagnose `E999` (`severity="fatal"`). |
| **M12** | End-to-End-Drittprojekt-Setup (`tests_tests/` in 10–15 Zeilen mit `SourceLinter` & `AstLinter`) scheitert in einer Multi-Layer-Suite, ODER Dogfooding auf `qb-cubie/tests/` meldet False Positives, ODER `test_gate_3.py:162` zeigt weiter den `set`-Literal-Hinweis. | Multi-Layer-`tmp_path`-Integrationstest (`tests_core/`, `tests_cli/`, `../../../../../../.venv`) über `SourceLinter` und `AstLinter(SourceLinter(...))` (Clean-Run `[]` + gezielte Verletzungen aller 4 Regeln); Repo-Dogfooding `SourceLinter([NoCrossProductRule(), NoLonelyNegationRule()], excludes=[".arenas"]).check(PROJECT_ROOT / "tests") == []`; Überprüfung von `test_gate_3.py` (Meldung ohne `set`-Literal). |

---

## 5. Entscheidungsmatrix (`E1`–`E8`) mit Standard-Empfehlungen (*Consent-by-Exception*)

Für die nahtlose Freigabe im Folge-Knoten (`NODE_PHASE_RED`) genügt **`EMPFEHLUNGEN: ALLE`** (plus eventuelle explizite Ausnahmen):

| ID | Gestaltungsfrage | Geprüfte Optionen | **Standard-Empfehlung** | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- | :--- |
| **E1** | **Modul-Architektur, Regel-Protokoll & öffentliche Exporte** | **A:** Reine `CstRule`-Subklassen (erzwingen `libcst`)<br/>**B:** Stdlib-`SourceRule` + `SourceLinter` (`Linter`) + additive `CstLinter`-Brücke; Subpaket `../../../../../../src/qb_cubie/core/linters/rules`; Exporte in `rules`, `linters`, `core`, `qb_cubie`<br/>**C:** Jede Regel als eigenes `Linter`-Backend (4× Crawl) | **Option B (EMPFOHLEN):** `SourceRule` + `SourceLinter` + `CstLinter`-Brücke in `linter.py`; Subpaket `../../../../../../src/qb_cubie/core/linters/rules`; Exporte über alle 4 Paketebenen; 0 neue Dependencies, `smoke_installed.py` 100 % grün | Option A bricht Core-Installs ohne `libcst`; eine Einzeldatei `rules.py` überschreitet den 500-Zeilen-Richtwert; Option C vervierfacht Dateisystem-I/O |
| **E2** | **`NoInlineSuppressionRule`** | **A:** Naiver Regex-Zeilenscan auf Rohtext<br/>**B:** Stdlib-`tokenize` (`COMMENT`-Tokens), 4 Default-Regex-Patterns (`noqa`, `type: ignore`, `pylint: disable`, `pyright: ignore`), `case_sensitive=False`, 1 Diagnose/Kommentar, `E999`-Fallback bei `TokenError`/`IndentationError`, strikte `STATE-GUARD`s<br/>**C:** Nur Literal-Substring-Matching ohne Regex | **Option B (EMPFOHLEN):** Tokenbasiert über stdlib `tokenize`, vorkompilierte Regex-Patterns (kompatibel mit Literal- wie Regex-Mustern), `rule_id="META-NO-INLINE-SUPPRESSION"`, `E999`-Grace-Fallback | Option A produziert False Positives in Strings/Docstrings; Option C verpasst Varianten wie `# type:   ignore` oder `# pylint: disable-next=...` |
| **E3** | **`NoCrossProductRule`** | **A:** Minimaler `len(pre) > 1 and len(post) > 1`-Check ohne Quantor-/Negativ-Unterscheidung<br/>**B:** Exakte `test_gate_2.py`-Semantik auf stdlib `ast` (`pre_n > 1` und `positive_post_n > 1`, `post={'quantor': 'all'}` sauber, `expect=False/None` nicht positiv, Freigabe nur via nicht-leerem `str` in `tags[reason_tag_key]`), plus Import-Aliase & `ebt_names`/`worldstate_names`, Dict-Meldung<br/>**C:** Freigabe auch via bare List-Tag `tags=["meta:cross-product-reason"]` | **Option B (EMPFOHLEN):** Exakte `test_gate_2.py`-Parität auf stdlib `ast`, automatische `ImportFrom`-Aliase, konfigurierbare Namen, `rule_id="META-EBT-CROSS-PRODUCT"`, Dict-Begründung zwingend nicht-leerer `str` | Option A erzeugt False Positives auf `post={"quantor": "all", ...}` und `1pos+1neg`; Option C erlaubt begründungslose Cross-Products |
| **E4** | **`NoLonelyNegationRule`** | **A:** Nur `0pos/Kneg` inkl. `set`-Literal-Freigabe wie `test_gate_3.py`<br/>**B:** `0pos/Kneg`-Parität zu `test_gate_3.py` & `GUIDE_Expect-Flags.md` mit strikter `RUN-1`-`TagMetadata`-Freigabe (`dict` mit `True`/non-blank `str` oder `list`/`tuple`, **kein `set`**) + Opt-in-Flag `flag_ebt_expect_false: bool = False` (1 Diagnose bei Doppel-Negation)<br/>**C:** Modulweite Positiv-Gegenproben-Heuristik für `EBT(..., expect=False)` als Default | **Option B (EMPFOHLEN):** `0pos/Kneg` als Default (100 % `GUIDE_Expect-Flags.md`-konform, `set`-Literal abgelehnt, Dict-Empfehlung in Meldung) + Opt-in `flag_ebt_expect_false=False` für Drittprojekte | Option A winkt zur Laufzeit crashende `set`-Tags durch; Option C bricht `GUIDE_Expect-Flags.md` Abschnitt 4 und erzeugt fragile AST-Heuristik-Fehler |
| **E5** | **`TagContractRule`** | **A:** Nur `EBT` mit einer generischen `rule_id`<br/>**B:** `targets=("EBT", "RBT")` (inkl. positionaler `tags`-Indizes `9`/`3`, keyword, `**kwargs`, Import-Aliase), 6 trennscharfe `rule_id`s (`META-TAG-MISSING`, `-INVALID-TYPE`, `-DYNAMIC`, `-MISSING-KEY`, `-INVALID-VALUE`, `-ORIGIN-MISMATCH`), `path_to_origin` (nur bei `path is not None`, `None`-Opt-out), Zusatz-Keys erlaubt, strikte `STATE-GUARD`s inkl. Verbot leerer Regel<br/>**C:** Dynamische Ausdrücke still ignorieren | **Option B (EMPFOHLEN):** Volle `EBT`+`RBT`-Abdeckung, 6 präzise `rule_id`s, strikte statische Verifikation & `STATE-GUARD`s | Option A macht Fehlerdiagnosen unscharf und vergisst `RBT`; Option C lässt Umgehung der Tag-Taxonomie über Variablen still durch |
| **E6** | **Abgleich mit `tests/tests_meta/test_gate_1..3.py`** | **A:** `test_gate_1..3.py` gar nicht anfassen<br/>**B:** `test_gate_1.py` & `test_gate_2.py` unverändert als unabhängige LibCST-Wächter belassen; nur den `RUN-1`-widrigen `set`-Literal-Hinweis in `test_gate_3.py:162` auf Dict-Syntax korrigieren; neue Built-in-Regeln in `../../../../../../tests/tests_core/tests_linters/test_meta_gate_rules.py` testen + Repo-Dogfooding (`NoCrossProductRule`, `NoLonelyNegationRule`)<br/>**C:** `test_gate_2.py` & `test_gate_3.py` komplett ersetzen | **Option B (EMPFOHLEN):** Unabhängige interne Meta-Gates erhalten, veralteten `set`-Hinweis in `test_gate_3.py:162` minimal korrigieren, eigene neue Test-Suite + Repo-Dogfooding (ohne `NoInlineSuppressionRule` auf `qb-cubie`, da 22/29 legitime Bestands-Suppressions) | Option A hinterlässt den fehlerhaften `set`-Hinweis; Option C bricht die Red-Phase-Bestandsinvariante („Bestand grün“) |
| **E7** | **`Style-Guide`- & Architektur-Sicherung** | **A:** Nachträgliches Refactoring bei rotem `test_styleguide.py`<br/>**B:** Vorab-Zuschnitt: `CstLinter._analyze_source` (`11/12`) per `_run_rule` entlasten; jedes Submodul unter `rules/` `<= 230` Zeilen (weit unter `500` / `777`); alle Funktionen `<= 10` Body-Zeilen (`FUNCTION_LIMIT = 12`); einzeilige englische Docstrings; `Any`-Parameter in `STATE-GUARD`-Helfern gegen `mypy --warn-unreachable` | **Option B (EMPFOHLEN):** Proaktiver `Style-Guide`- & `MyPy`-konformer Zuschnitt von Beginn an; vollständige Kompatibilität mit `test_styleguide.py`, `test_lint.py` und `test_service_architecture_gate.py` | Option A führt zu unnötigen Refactoring-Schleifen und `[unreachable]`-Fehlern in `PHASE_GREEN` |
| **E8** | **`NODE_LIVING_DOCS`-Ziele** | **A:** Nur `DEV-GUIDE_2-5_Linter.md`<br/>**B:** `../../../../../core/GUIDE_Linter.md` (neues Nutzungskapitel inkl. ausführbarem `DocEnsurance`-Beispiel für `SourceLinter` + alle 4 Built-in-Regeln) und `docs/dev/core/DEV-GUIDE_2-5_Linter.md` (Architektur-Referenz `SourceRule`, `SourceLinter`, `CstLinter`-Brücke, `rules/`-Subpaket, `rule_id`s, `STATE-GUARD`s); optional kurzer Querverweis in `docs/GUIDE_Expect-Flags.md` — **kein** Vorgriff auf `RUN-5` (`GUIDE_Quality-Assurance.md`)<br/>**C:** Bereits 2D-Suite-Layering aus `RUN-5` mit einbauen | **Option B (EMPFOHLEN):** Exakter, ausführbar geprüfter Sync in `GUIDE_Linter.md` & `DEV-GUIDE_2-5_Linter.md` bei strikter Trennung zu `RUN-5` | Option A lässt Anwender ohne Praxisbeispiel; Option C verletzt die Scope-Grenze zu `RUN-5` |

---

## 6. Gate-Kollisions- & Generalisierungsprobe

1. **Stil-Gate (`../../../../../../tests/test_styleguide.py`):**
   - `../../../../../../src/qb_cubie/core/linter.py`: aktuell `317` Zeilen $\to$ Ziel `~420` Zeilen (`<= 500`, `777` Limit). `CstLinter._analyze_source` sinkt durch Auslagerung von `_run_rule` von `11/12` auf `<= 9/12` Body-Zeilen.
   - `src/qb_cubie/core/linters/rules/*.py`: `6` kleine Module à `25–230` Zeilen, jede Funktion `<= 10` Body-Zeilen, alle Docstrings exakt einzeilig auf Englisch.
2. **Statische Prüfer (`../../../../../../tests/test_lint.py`):**
   - `ruff --isolated --no-cache --select=E4,E7,E9,F`, `pylint --enable=unreachable`, `mypy --warn-unreachable --check-untyped-defs`: alle `STATE-GUARD`-Helfer nehmen `value: Any` entgegen, um `[unreachable]` bei `isinstance(...)`-Abweisungen auszuschließen; `ast.Constant`-Vergleiche verwenden strikt `is False` / `is None` / `is True` (vermeidet Python-`0 == False`-/`1 == True`-Verwechslung!).
3. **Service-Architektur-Gate (`../../../../../../tests/tests_core/tests_services/test_service_architecture_gate.py`):**
   - Keine Änderungen an `core/services/`, `core/service_core/` oder `cli.py`; Importrichtung bleibt strikt `core/linter.py` & `core/linters/rules/*` $\to$ `core/service_core.{guards,workspace}` und `core/protocols`.
4. **Distribution- & Wheel-Gate (`../../../../../../tests/wheel/smoke_installed.py`):**
   - `pkgutil.walk_packages` importiert `qb_cubie.core.linters.rules.*` ohne `libcst`; `qb_cubie.__all__` stimmt 1:1 mit allen Re-Exporten überein; `CstLinter([])` behält seinen `libcst`-`RuntimeError` im `core`-Profil.
5. **Generalisierungsprobe (zweiter Anwendungsfall neben `ask-the-docs`):**
   - Neben `ask-the-docs` (`origin`/`kind`/`authority`/`subject` + `tests_core`/`tests_cli`) lässt sich derselbe Baukasten unverändert für ein zweites Projekt (z. B. `GeMaya` oder `qb-cubie`-Service-Layer mit Custom-`targets=("EBT", "RBT", "ServiceContract")`, eigenem `origin_key="layer"`, eigenem `patterns=[r"\bnoqa\b", r"\bnosec\b"]` und Mischbetrieb mit einer eigenen `CstRule` im `CstLinter`) ohne Code-Duplikation konfigurieren.

---

## 7. Verifikation dieses Hypothesenberichts

| Prüfschritt | Kommando | Erwartetes Ergebnis ($Q$) |
| :--- | :--- | :--- |
| **DocFrame-Sync (1. & 2. Lauf)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-4.md` (2×) | 2. Lauf idempotent: `Updated 0 file(s)` |
| **DocFrame-Prüfung** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-4.md --format text` | Exit-Code `0`, `0` Diagnosen |
| **DocEnsurance-Prüfung** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-4.md --format text` | Exit-Code `0`, `0` Diagnosen |
| **Schreibgrenze** | `git status -s` | Ausschließlich `?? docs/misc/runs/ask_the_docs_feedback/` (`0` Diff in `../../../../../../src`, `tests/`, produktiven `docs/`) |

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
[↦ | Hypothesen: `RUN-3` — `RBT`-Rückgabewert (`ReviewTrace`) & `JsonReporter`-Parität | ↤](HYPOTHESIS_RUN-3.md)  
[↦ | Hypothesen: `RUN-4` — Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte | ↤](./HYPOTHESIS_RUN-4.md)  
[↦ | RUN-1: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` (Voll-autonomer TGD-Zyklus) | ↤](RUN-1.md)  
[↦ | RUN-1 Summary: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` | ↤](RUN-1_SUMMARY.md)  
[↦ | RUN-2: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-2.md)  
[↦ | RUN-2 Summary: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität | ↤](RUN-2_SUMMARY.md)  
[↦ | RUN-3: Vektor 4 — `RBT`-Rückgabewert & `JsonReporter`-Parität (Voll-autonomer TGD-Zyklus) | ↤](RUN-3.md)  
[↦ | RUN-3 Summary: Vektor 4 — `RBT`-Rückgabewert & `JsonReporter`-Parität | ↤](RUN-3_SUMMARY.md)  
[↦ | RUN-4: Vektor 2 — Exportierbare Built-in Meta-Gate-Regeln (Voll-autonomer TGD-Zyklus) | ↤](RUN-4.md)  
[↦ | RUN-5: Vektor 5 — 2D-Suite-Layering in `GUIDE_Quality-Assurance.md` (`NODE_LIVING_DOCS`) | ↤](RUN-5.md)  
[↦ | SERIES: `ask-the-docs`-Praxis-Optimierungen für `qb-cubie` (`RUN-1` .. `RUN-5`) | ↤](SERIES.md)  

</div>
<!-- /qb:frame -->
