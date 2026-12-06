<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Archiv behobener Bugs (`SOLVED_ISSUES.md`)

![Cubie](../../.assets/cubie-logo-written.png)

Separates Archiv für behobene Bugs aus [`KNOWN_ISSUES.md`](../../../KNOWN_ISSUES.md), bevor bzw. neben ihrer Übernahme in das [`CHANGELOG.md`](../../../CHANGELOG.md).  
Details zum Ablauf stehen im [DEV-GUIDE: Bugs dokumentieren](../../dev/DEV-GUIDE_Write-down-the-bugs.md).

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](../../../README.md) • [QA-Handbuch](../../GUIDE_Quality-Assurance.md) • [DocEnsurance](../../services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->

## Zweck

Dieses Dokument entlastet [`KNOWN_ISSUES.md`](../../../KNOWN_ISSUES.md), indem behobene Bugs mit ihrer Lösung, dem Fix-Commit bzw. der Zielversion getrennt von den offenen Fehlern dokumentiert werden.

Sobald ein Bug-Fix vollständig in einem veröffentlichten Release im [`CHANGELOG.md`](../../../CHANGELOG.md) aufgegangen ist, kann der zugehörige Archiveintrag hier bereinigt werden.

---

## Archivierte Bug-Fixes

### [BUG-010] `DocFrameBrokenRoute` (`_LINK_TARGET_RE`) schneidet Markdown-Linkziele bei Dateinamen mit Klammern ab

- **Status:** Behoben *(Unreleased / nach `v0.1.5` — Zyklus `run_004_gutachten/RUN-5`, Test-Commit `c1ee309b`, Fix-Commit `40fe1724`)*
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/core/services/doc_frame/_markdown_links.py`, `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py`, `tests/tests_core/tests_services/tests_doc_frame/test_bug_010_balanced_links.py`

**Ursache & Lösung:**  
- **Zustandsbasierter Pure-Domain-Link-Scanner (`src/qb_cubie/core/services/doc_frame/_markdown_links.py`, `40fe1724`):** Ersetzt die beiden Zeichenklassen-Regexes `_LINK_TARGET_RE` und `_STANDARD_MD_LINK_RE` durch `MarkdownLink(is_image, label, target, closed)` und `iter_markdown_links()`. Der Scanner filtert Fenced Code Blocks über `FenceTracker`, überspringt Escape-Sequenzen sowie CommonMark-Inline-Code-Spans (inkl. literaler Behandlung ungeschlossener Backtick-Runs), parst beliebig tief balancierte Klammern (`./report(1).md`, `./a(b(c)).md`), escapte Klammern (`\(`, `\)`), Winkelklammern (`<./report (1).md>`), optionale Link-Titel (`"..."`, `'...'`, `(...)`) sowie verschachtelte Bild-Labels und markiert unbalancierte bzw. ungeschlossene Links explizit mit `closed=False`.
- **Integration in `DocFrameBrokenRoute` & `DocFrameFootLinks` (`src/qb_cubie/core/services/doc_frame/doc_frame_rules.py`, `40fe1724`):** `_find_broken_link_in_content()` trennt weiterhin `#anchor`- und `?query`-Anteile ab, überspringt externe Schemata (`http://`, `https://`, `mailto:`), meldet ungeschlossene lokale Links (`not link.closed`) deterministisch als `DOCFRAME-BROKEN-ROUTE` und prüft vollständige lokale Pfade gegen `workspace.has_path(...)`. `_has_markdown_links()` verlangt geschlossene Nicht-Bild-Links mit nichtleerem Label und Ziel, sodass Code-Spans oder ungeschlossene Links `DocFrameFootLinks` nicht mehr täuschen.
- **Vertragstests (`tests/tests_core/tests_services/tests_doc_frame/test_bug_010_balanced_links.py`, `c1ee309b`):** Prüfen balancierte/verschachtelte Klammern, Winkelklammern, optionale Titel, `#anchor`/`?query`-Fragmente, `DocFrame.update()` $\to$ `DocFrame.check()`-Roundtrips, fehlende geklammerte Ziele und unbalancierte Links, Ignorieren von Code-Spans/Code-Fences/externen URLs, ungeschlossene Backticks, verschachtelte Bild-Labels sowie `DocFrameFootLinks`-Parität.

---

### [BUG-012] Paket `qb_cubie` liefert keine PEP-561-Markerdatei `py.typed` aus

- **Status:** Behoben *(Unreleased / nach `v0.1.5` — Zyklus `run_004_gutachten/RUN-2`, Test-Commit `ab5e2de0`, Fix-Commit `92223afa`)*
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/py.typed`, `pyproject.toml`, `scripts/check_wheel.py`, `tests/tests_meta/test_pep561_packaging_contract.py`

**Ursache & Lösung:**  
- **PEP-561-Marker & Paket-Konfiguration (`src/qb_cubie/py.typed`, `pyproject.toml`, `92223afa`):** Die leere 0-Byte-Markerdatei `src/qb_cubie/py.typed` wurde angelegt. In `pyproject.toml` deklariert `[tool.setuptools.package-data]` nun `"qb_cubie" = ["py.typed"]` (bei unverändertem `include-package-data = false` und erhaltenem `"cubie_benchmarks" = ["data/**/*"]`), sodass der Marker sowohl im sdist als auch im Wheel (`qb_cubie/py.typed`) ausgeliefert wird; zusätzlich wurde der PyPI-Trove-Classifier `"Typing :: Typed"` unter `[project].classifiers` ergänzt.
- **Fail-Fast-Wheel-Marker-, Export- & Consumer-MyPy-Checks (`scripts/check_wheel.py`, `92223afa`):**
  - `verify_wheel_typing_marker()` prüft noch vor der Venv-Erstellung per `zipfile`, dass `qb_cubie/py.typed` im gebauten Wheel als leere 0-Byte-Datei enthalten ist.
  - `verify_installed_public_exports()` (via `build_public_exports_probe()`) verifiziert im isolierten Core-Venv, dass alle 30 Basis-Symbole aus `REQUIRED_PUBLIC_BASE_EXPORTS` in `qb_cubie.__all__` geführt, als Attribute auflösbar und in einem minimalen `EBT`-Lauf nutzbar sind.
  - `verify_consumer_mypy()` (via `build_consumer_mypy_command()`) prüft im bestehenden `[linters]`-Profil mit einer temporären, plattformübergreifenden `consumer_mypy.ini` (`[mypy]\n`, `--no-incremental`, ohne `MYPY*`-Env-Lecks) drei Fälle: `import qb_cubie` (`rc == 0`, kein `[import-untyped]`, leeres `stderr`), typisierte Nutzung öffentlicher Basis-Exports (`rc == 0`) sowie eine Negativ-Gegenprobe `bad: int = case` (`rc == 1` mit `[assignment]` und ohne `[import-untyped]`).
- **Offline-Vertragstests (`tests/tests_meta/test_pep561_packaging_contract.py`, `ab5e2de0`):** Acht `EBT`-/`meta`-Tests (`M-P1`–`M-P7` plus Negativ-Kalibrierung ohne `py.typed`) sichern Marker-Datei, `pyproject.toml`, synthetische Wheel-ZIP-Prüfungen, Basis-Export-Vertrag, plattformübergreifende `mypy`-Kommandos, `main()`-Verdrahtung und eine reale Offline-Consumer-`mypy`-Probe im piplosen Temp-Venv ab.

---

### [BUG-011] Release- und PyPI-Publikations-Workflow läuft bei Tag-Push parallel zur CI-Matrix ohne auf alle Checks zu warten

- **Status:** Behoben *(Unreleased / nach `v0.1.5` — Zyklus `run_004_gutachten/RUN-1`, Test-Commit `5505580b`, Fix-Commit `76926e4b`)*
- **Schweregrad:** Hoch
- **Bereich:** `.github/workflows/release.yml`, `.github/workflows/ci.yml`, `tests/tests_meta/test_release_workflow_ci_gate.py`

**Ursache & Lösung:**  
- **Natives `workflow_call`-Gating in `.github/workflows/ci.yml` (`76926e4b`):** `ci.yml` ergänzt `on.workflow_call.inputs.force_full_ci` (`type: boolean`, `required: false`, `default: true`) und erweitert die Job-Bedingungen von `docs`, `wheel` und `tests` auf `inputs.force_full_ci == true || needs.changes.outputs.<flag> == 'true'`. Im Release-Fall laufen dadurch stets alle 13 CI-Jobs (`docs` + 6× `wheel` + 6× `tests` über `ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13`/`3.14`), während direkte Branch-Pushes und Pull Requests unverändert das `BUG-009`-Docs-Only-Routing über `scripts/classify_ci_changes.py` nutzen.
- **Tag-Deduplizierung ohne Branch-Ausschluss (`.github/workflows/ci.yml`):** `on.push` ist auf `branches: ['**']` begrenzt, sodass sämtliche Branch-Pushes weiterhin CI auslösen, `v*`-Tags jedoch nicht mehr parallel doppelt in `ci.yml` und `release.yml` laufen.
- **Harte 3-Job-Kette mit Least-Privilege in `.github/workflows/release.yml` (`76926e4b`):** Der vorgeschaltete Job `ci` (`Full CI Gate (Matrix & Docs)`, `uses: ./.github/workflows/ci.yml`, `with: force_full_ci: true`, `permissions: contents: read`) schaltet sich vor `release` (`needs: ci`, `permissions: contents: write`) und `pypi-publish` (`needs: [ci, release]`, `permissions: id-token: write`, weiterhin mit `if: ${{ github.event_name != 'workflow_dispatch' || inputs.publish_pypi }}`).
- **Stdlib-Vertragstests (`tests/tests_meta/test_release_workflow_ci_gate.py`, `5505580b`):** Neun `EBT`-/`meta`-Verträge (`M-R1`–`M-R9`) mit kommentar- und einrückungssensitivem Stdlib-YAML-Parser sichern DAG-Kette, `workflow_call`/`force_full_ci`-Vertrag, Tag-Deduplizierung, Least-Privilege-Rechte, `${{`-Hygiene in `run:`-Blöcken sowie Parser-Mutanten-Selbsttests dauerhaft ab.

---

### [BUG-008] `DocFrame`: `foot`-Zone-Kopplung, `update()`-Überschreibung kuratierter Footer & 1-Tupel-Regelübergabe

- **Status:** Behoben *(Unreleased / nach `v0.1.3` — Zyklus `orchestrator_attempt_2`, Fix-Commit `3f8c697e`)*
- **Schweregrad:** Mittel
- **Bereich:** `src/qb_cubie/core/services/doc_frame/{__init__.py,protocols.py,_catalog_scanner.py,presets.py,doc_frame.py,doc_frame_rules.py,rule_profiles.py}`, `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py`, `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py`

**Ursache & Lösung:**  
- **Optionale `foot`-Zonen & Erhalt kuratierter Footer (`protocols.py`, `_catalog_scanner.py`, `presets.py`, `doc_frame.py`):**
  - `FramePattern` ergänzt `optional_foot: bool = False` (`False` für `CUBIE_DOC_FRAME_1`, `True` für `CUBIE_DOC_FRAME_2` und `CUBIE_DOC_FRAME_3`).
  - `protocols.py` ergänzt `VALID_FOOT_MODES = ("auto", "manual")` und `validate_foot_mode()`; `_catalog_scanner.py` (`_validate_frame_attrs`) validiert `mode` bei `zone="foot"` sofort via `STATE-GUARD`.
  - `presets.py` ergänzt `has_auto_footer_signature()`, `validate_foot_span_mode()` (verbietet `mode="manual"` auf strikten Presets wie `CUBIE_DOC_FRAME_1`), `should_preserve_foot_span()` und integriert die Prüfung in `FramePattern.render_zone()`. `DocFrame._render_single_span()` bewahrt bei `optional_foot=True`-Presets sowohl `mode="manual"` als auch nicht-leere kuratierte Footer ohne Auto-Footer-Signatur (`cubie-small.png` im `<div align="center">`/`<center>`-Wrapper), während `mode="auto"` das Standard-Footer-Rendering erzwingt.
- **Entkoppelte `foot`-Prüfregeln & automatische Profil-Entspannung (`doc_frame_rules.py`, `rule_profiles.py`):**
  - `DocFrameMissing` ergänzt `require_foot: bool | None = None`; `_requires_foot_zone()` verlangt `zone="foot"` nur bei `require_foot=True` oder bei Presets mit `optional_foot=False`.
  - `DocFrameOutdated._should_skip_span()` toleriert linkfreie `foot`-Zonen bei `self.allow_empty_foot or pat.optional_foot` (außer bei `mode="auto"`).
  - `rule_profiles.py` (`_bind_profile_rule` / `_run_scoped_rules`) entspannt `DocFrameOutdated.allow_empty_foot` automatisch auf `True`, sobald im Profil `DocFrameFootLinks(severity="warning")` aktiv ist; `CUBIE_DOCFRAME_RULE_SET` benötigt für `CUBIE_DOC_FRAME_2` und `CUBIE_DOC_FRAME_3` kein explizites `allow_empty_foot=True` mehr.
- **Einzelinstanz-Normalisierung für `rules=` (`doc_frame.py`, `doc_ensurance.py`):**
  - `DocFrame.check(..., rules: DocFrameRulesArg | None = None)` normalisiert über `_normalize_check_rules()` einzelne Instanzen (`DocFrameRuleSet`, `FrameRuleProfile`, `WorkspaceCheckRuleProtocol`, `FileCheckProtocol`) zu `(rules,)` und weist leere Sequenzen sowie ungültige Skalar-/Fehltypen per `STATE-GUARD` ab.
  - `DocEnsurance(..., rules: DocEnsuranceRulesArg | None = None)` normalisiert über `_normalize_custom_rules()` und `_is_single_rule_candidate()` einzelne `DocRuleSet`-, Regel- und Linter-Instanzen direkt zu `(custom,)`, während `rules=()` weiterhin `DOC-OUT-MISSING` abwählt.

---

### [BUG-009] GitHub Actions CI-Matrix läuft bei reinen Dokumentations-Änderungen vollständig durch

- **Status:** Behoben *(Unreleased / nach `v0.1.3` — Zyklus `orchestrator_attempt_2`, Fix-Commit `3f8c697e`)*
- **Schweregrad:** Niedrig
- **Bereich:** `scripts/classify_ci_changes.py`, `.github/workflows/ci.yml`, `tests/tests_meta/test_ci_workflow_docs_gate.py`

**Ursache & Lösung:**  
- **Fail-sichere Pfad-Klassifizierung (`scripts/classify_ci_changes.py`):** Implementiert `ChangeDecision(docs_only, run_docs_gate, run_full_matrix, reason)`, `is_docs_only_path()` (erlaubt strikt `docs/<...>`, Root-`*.md` und `tests/README.md`, weist Traversal und nicht-dokumentarische Pfade ab), `classify_paths()`, `resolve_changed_paths()` (für `push` und `pull_request`/`pull_request_target` via `git diff -z --name-only`) und `write_github_output()`. Bei leerem Diff, nicht auflösbarer Git-Historie (z. B. `GITHUB_BEFORE_SHA` mit Null-SHA) oder `workflow_dispatch` greift als Fail-Safe immer `run_full_matrix=True`.
- **Zweistufiges Workflow-Routing (`.github/workflows/ci.yml`):** Der neue Job `changes` (`Classify Changes`, `fetch-depth: 0`) steuert über seine Outputs den schlanken Job `docs` (`Documentation Gates` auf `ubuntu-24.04` / Python `3.13` mit `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` bei `run_docs_gate == 'true'`) sowie die vollständigen Jobs `wheel` und `tests` (`if: needs.changes.outputs.run_full_matrix == 'true'`).

---

### [BUG-006] `tests/test_styleguide.py::test_function_size` unterstützt keine `# noqa`-Ausnahmekommentare mit Begründung

- **Status:** Geschlossen *(Won't Fix / By Design in `v0.1.3`)*
- **Schweregrad:** Niedrig
- **Bereich:** `tests/test_styleguide.py` (`test_function_size`)

**Begründung & Abschluss:**  
- Inline-`# noqa`-Ausnahmekommentare im Produktivcode sind unerwünscht; etwaige Ausnahmen sollen – falls jemals nötig – zentral über das Interface der Test-Suite (`tests/test_styleguide.py`) verwaltet werden.
- Das 12-Zeilen-Funktionslimit (`FUNCTION_LIMIT = 12`) ist seit `RUN-2` (`348b8ed0`) wieder regulär aktiv, und alle betroffenen Funktionen unter `src/qb_cubie/` wurden per SRP-Refactoring sauber auf $\le 12$ Body-Zeilen aufgeteilt.

---

### [BUG-005] `CUBIE_DOC_FRAME_3`-Routing-Dokumente (`README.md`) erzwingen eine redundante `foot`-Zone

- **Status:** Geschlossen *(Won't Fix / toleriert ab `v0.1.3`)*
- **Schweregrad:** Niedrig
- **Bereich:** `src/qb_cubie/core/services/doc_frame/presets.py` (`CUBIE_DOC_FRAME_3`), `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py` (`_has_missing_zones`)

**Begründung & Abschluss:**  
- Der Schweregrad ist niedrig und die vorhandenen Workarounds (Mitführen der `zone="foot"`-Tags bzw. die in `RUN-3` eingeführte Warnstufe `DocFrameFootLinks(severity="warning")` mit `DocFrameOutdated(allow_empty_foot=True)`) sind für den produktiven Betrieb ausreichend.

---

### [BUG-003] `CstLinter.check()` gibt für nicht existierende Pfade stumm `[]` zurück

- **Status:** Behoben *(Unreleased / nach `v0.1.0`)*
- **Schweregrad:** Mittel
- **Bereich:** `src/qb_cubie/core/linter.py` (`CstLinter.check`, `CstLinter._check_path`, `CstLinter._check_directory`), `tests/tests_core/tests_linters/test_linter_cst.py`

**Ursache & Lösung:**  
- **Explizite `Path`-Validierung mit `STATE-GUARD` (`linter.py`):** `CstLinter.check()` delegiert `Path`-Ziele an `CstLinter._check_path()`. Nicht existierende Pfade (inkl. defekter Symlinks) werden mit `FileNotFoundError("STATE-GUARD: Target path does not exist: ...")` abgewiesen; existierende, aber ungeeignete Pfade (weder Datei noch Verzeichnis, z. B. FIFO/Socket) werden mit `ValueError("STATE-GUARD: Target path is neither a file nor a directory: ...")` abgewiesen. Verzeichnis-Iterationen (inkl. leerer Verzeichnisse ohne `.py`-Dateien) wurden in `_check_directory()` ausgelagert.
- **Äquivalenzklassen- & Invarianz-Verträge (`test_linter_cst.py`):** Abgesichert durch `EBT`-Verträge für fehlende Dateien, fehlende Verzeichnisse, defekte Symlinks (`FileNotFoundError`), ungeeignete `Path`-Ziele via `os.mkfifo` (`ValueError`) sowie Positiv-Kontrollen für reguläre Dateien, leere Verzeichnisse und `excludes`-Verzeichnisse.

---

### [BUG-002] `PytestReporter` verliert Assertions unter optimiertem Python (`python -O`)

- **Status:** Behoben *(Unreleased / nach `v0.1.0`)*
- **Schweregrad:** Hoch
- **Bereich:** `src/qb_cubie/core/reporter.py` (`PytestReporter.report`, `PytestReporter._fail_if`), `tests/tests_core/test_rbt_reporter.py`

**Ursache & Lösung:**  
- **Explizite `AssertionError`-Auslösung statt `assert`-Anweisungen (`reporter.py`):** `PytestReporter.report()` ersetzte die drei unter `python -O` / `-OO` (`__debug__ == False`) entfallenden `assert`-Statements für `ReviewData` (RBT), `ServiceReportProtocol` (`DocEnsurance` / Services) und `RunTrace` (EBT) durch explizite `raise AssertionError(...)`-Aufrufe (bzw. den `__tracebackhide__`-geschützten Helper `PytestReporter._fail_if()`).
- **Subprozess-Regressionstests unter `python -O` & `-OO` (`test_rbt_reporter.py`):** Acht parametrisierte `EBT`-Verträge (`test_pytest_reporter_enforces_assertions_under_python_optimize`) prüfen EBT-Positive/Negative-Fehlschläge, RBT-Fehlschläge, Service-Fehlschläge sowie Positiv- und Warning-Durchläufe in einem echten `python -O`- bzw. `python -OO`-Kindprozess.

---

### [BUG-007] `DocFrame.update()` überschreibt den Hinweis zur erkenntnistheoretischen Grenze

- **Status:** Behoben *(Unreleased / nach `v0.1.0`)*
- **Schweregrad:** Hoch
- **Bereich:** `src/qb_cubie/core/services/doc_frame/{presets.py,frame_blocks.py,doc_frame.py}`, `tests/test_doc_ensurance.py`, `tests/test_doc_frame.py`, `tests/tests_core/tests_services/tests_doc_frame/`

**Ursache & Lösung:**  
- **Zentrale Preset- & Anker-Definition (`presets.py`):** Neues Modul `src/qb_cubie/core/services/doc_frame/presets.py` als zentrale Single Source of Truth für `EPISTEMIC_NOTICE_TEXT`, `EPISTEMIC_NOTICE` (`StaticBlock`), `STD_HEAD_BLOCKS`, `STD_FOOTER_BLOCKS` und `CUBIE_DOC_FRAME_1..3` eingeführt (vollständig re-exportiert über `doc_frame.py` und `qb_cubie.core.services`).
- **Verlustfreier `DisclaimerSlot` & Divider-Deduplizierung (`frame_blocks.py`):** `DisclaimerSlot.render()` bewahrt nun alle dokument-spezifischen Zwischensegmente `segments[1:-1]` (statt nur `segments[1]`), filtert den erkenntnistheoretischen Ankertext heraus (um Duplikate bei 3-Segment-Bestandsdokumenten zu verhindern), und `CenterWrap.render()` dedupliziert aufeinanderfolgende `---`-Trenner.
- **Aktive Prüfung & SRP-Aufteilung der Test-Module:** Da `EPISTEMIC_NOTICE` fester Bestandteil von `STD_HEAD_BLOCKS` ist, wird ein fehlender oder veränderter Hinweis durch `CUBIE_DOCFRAME_RULES` (`DOCFRAME-OUTDATED`) aktiv abgefangen. Die Repository-weiten Dokumentations-Tests wurden aus `tests/test_styleguide.py` in zwei eigenständige Module `tests/test_doc_ensurance.py` und `tests/test_doc_frame.py` (ohne `@pytest.mark.skip`) ausgelagert.

---

*(Weitere historische Bug-Fixes – z. B. `[BUG-001]` – sind bereits in veröffentlichten Releases im [`CHANGELOG.md`](../../../CHANGELOG.md) aufgegangen.)*

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../README.md)  
[↦ | Core-Dokumentation | ↤](../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../dev/README.md)  
[↦ | Core-Internals | ↤](../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../feature-drafts/virtualization/README.md)  

[↦ | Analyse: Möglichkeiten zum Bau eines Analyse-Werkzeugs für EBT-Case-Coverage auf Quellcode-Objekten | ↤](./ANALYSIS_COVERAGE_OPTIONS.md)  
[↦ | GREEN_AUDIT — `run_004_gutachten/RUN-3` / `PHASE_GREEN` (`E4`, `M3`, `H-G1`: Wheel-Entschlackung) | ↤](./GREEN_AUDIT_RUN-004-RUN-3.md)  
[↦ | Hypothesen: Modulare TGD-Knoten-Handbücher (`docs/tgd/`) & Minimal-Orchestrierung | ↤](./HYPOTHESIS_TGD-NODES.md)  
[↦ | Archiv behobener Bugs (`SOLVED_ISSUES.md`) | ↤](./SOLVED_ISSUES.md)  

</div>
<!-- /qb:frame -->
