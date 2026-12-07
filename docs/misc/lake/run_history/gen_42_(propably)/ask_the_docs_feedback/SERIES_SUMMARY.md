# SERIES SUMMARY: `ask-the-docs`-Praxis-Optimierungen für `qb-cubie` (`RUN-1` – `RUN-5`)

- **Ursprungsauftrag:** [RUN-001.md](../RUN-001.md) *(5 priorisierte Praxis-Vektoren aus `ask-the-docs` gegen `qb-cubie` v0.1.4)*
- **Serien-Fahrplan:** [SERIES.md](SERIES.md)
- **Baseline → Endstand:** `cd676375` *(Basis nach `a6fb1ab8` + `RUN-001.md`)* → **`7361cbd8`** *(13 atomare lokale Commits, kein `git push`)*
- **Gesamtstatus:** **Vollständig abgeschlossen** — alle 5 SRP-Zyklen (`RUN-1` bis `RUN-5`) über **17 frische Subagenten-Knoten** (`4 × HYPOTHESIS`, `4 × PHASE_RED`, `4 × PHASE_GREEN`, `5 × LIVING_DOCS`), **`0` `GREEN_AUDIT`-Eskalationen**, **`0` Schreibgrenzen-Verletzungen**

---

## 1. Gesamtüberblick & Kennzahlen (`cd676375..7361cbd8`)

Ausgangspunkt war das konsolidierte Real-World-Feedback in [`RUN-001.md`](../RUN-001.md), das fünf fachlich getrennte Reibungspunkte beim Aufbau einer 4-Layer-Drittprojekt-Test-Suite dokumentierte. Statt eines Monolith-Laufs wurde der Auftrag nach SRP und geschichteten Abhängigkeiten in fünf sequenzielle TGD-Zyklen geschnitten: erst das Typ-Fundament (`RUN-1`), dann Linter- und Reporter-Parität (`RUN-2`, `RUN-3`), schließlich die exportierbaren Meta-Gate-Regeln (`RUN-4`) und das 2D-Suite-Layering im QA-Handbuch (`RUN-5`).

| Kennzahl | Ergebnis |
| :--- | :--- |
| **Gesamt-Diff (`cd676375..7361cbd8`)** | `32` Dateien, `+7805 / -182` Zeilen |
| **`../../../../../../src` (Produktivcode)** | `16` Dateien (`7` neu), `+1777 / -123` Zeilen, **`0` neue Runtime-Dependencies** |
| **`../../../../../../tests` (Vertragssuiten)** | `7` Dateien (`6` neu), `+5427 / -1` Zeilen (`+546` Netto-Vertragstests; Suite-Wachstum auf **`2634 passed`**) |
| **`../../../../..` (Lebende Handbücher)** | `9` Handbücher synchronisiert, `+601 / -58` Zeilen, inkl. **9 neuer `DocEnsurance`-verifizierter Beispiele** |
| **Lokale Commits** | `13` streng nach Knoten getrennte Commits (`4 × test`, `4 × feat`, `5 × docs`) |
| **Statische & Stil-Gates am Endstand** | `mypy --warn-unreachable` (`63` Dateien, `0` Fehler), `test_lint.py` (`9 passed`), `test_styleguide.py` (`13 passed`), `test_doc_frame.py` + `test_doc_ensurance.py` (`2 passed`) |
| **Rücksprünge (`NODE_GREEN_AUDIT`)** | **`0`** — jeder einzelne `PHASE_GREEN`-Lauf schloss im ersten Anlauf regulär grün ab |

---

## 2. Nachvollziehbarer Verlauf aller fünf Zyklen (`RUN-1` – `RUN-5`)

### Zyklus 1 (`RUN-1` — Vektor 1): `RBT.tags` Typ-Harmonisierung mit `EBT.tags`
- **Detail-Berichte:** [RUN-1.md](RUN-1.md) · [HYPOTHESIS_RUN-1.md](HYPOTHESIS_RUN-1.md) · [RUN-1_SUMMARY.md](RUN-1_SUMMARY.md)
- **Commits:** `ba610da0` (`RED`) → `e0bd7d4d` (`GREEN`) → `659341b3` (`LIVING_DOCS`)
- **Problem:** `EBT` unterstützte strukturierte Tag-Dictionaries (`dict[str, Any]`), während `RBT.tags` noch auf `list[str] | None` verengt war und intern per `tags or []` sowohl `None` als auch `{}` still in `[]` verwandelte.
- **Lösung:**
  - Zentraler SSOT-Typ-Alias `TagMetadata: TypeAlias = Mapping[str, Any] | Sequence[str] | None` in `../../../../../../src/qb_cubie/core/protocols.py` (öffentlich re-exportiert über `qb_cubie.core` & `qb_cubie`) für `EBT`, `RBT` und `ReviewData`.
  - Einheitlicher `STATE-GUARD` `validate_tags(value: Any, field: str)` (`TypeError("STATE-GUARD: ...")` gegen `str`, `bytes`, `bytearray`, `memoryview`, `range`, `set`, `frozenset`, Skalare, Generatoren, Nicht-`str`-Keys/-Items) mit symmetrischer flacher Kopie (`None` / `dict` / `list`) in `__init__`, `ReviewData.__post_init__` und `_arrange()`.
  - `RBT._report()` propagiert `self.tags` identitätserhaltend auf `ReviewData.tags` (mit Reviewer-Vorrang); `PytestReporter` rendert nicht-leere Tags unter `--- Report ---` (`Tags: k1=v1, k2=v2` bzw. `Tags: a, b`).
  - `ebt.py` wurde dabei von exakt `777/777` Zeilen (`MODULE_LIMIT`) auf `769` Zeilen entlastet.
- **Verifikation:** `test_tags_contract.py` (`65 failed, 7 passed` → `72 passed`; Suite `2160 passed`), `5` Handbücher synchronisiert.

### Zyklus 2 (`RUN-2` — Vektor 3): Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität
- **Detail-Berichte:** [RUN-2.md](RUN-2.md) · [HYPOTHESIS_RUN-2.md](HYPOTHESIS_RUN-2.md) · [RUN-2_SUMMARY.md](RUN-2_SUMMARY.md)
- **Commits:** `aec0d031` (`RED`) → `4f535371` (`GREEN`) → `d8253f19` (`LIVING_DOCS`)
- **Problem:** `MyPy()` ließ sich nicht konfigurieren (`warn_unreachable` / `check_untyped_defs` fehlten für untypisierte Testfunktionen); `AstLinter` schaltete `DEFAULT_EXCLUDES` bei jeder beliebigen `../../../../../../pyproject.toml` ab (sodass `.venv` mitgescannt wurde); für schnelle IDE-Parität fehlte ein offizieller `Ruff`-Adapter.
- **Lösung:**
  - `MyPy` erhielt rückwärtskompatible Opt-in-Optionen (`strict`, `warn_unreachable`, `check_untyped_defs`, `config_file`, `extra_args`) mit strikten `STATE-GUARD`s und deterministischer Flag-Reihenfolge (`MyPy()`-Default-CLI bleibt byte-identisch).
  - `AstLinter` und `CstLinter` erhielten symmetrisches `keep_default_excludes: bool = True` + additives `excludes` (`DEFAULT_EXCLUDES` bleiben auch bei vorhandener `../../../../../../pyproject.toml` aktiv; explizites Opt-out über `keep_default_excludes=False`).
  - Neuer optionaler `Ruff`-Adapter (`../../../../../../src/qb_cubie/core/linters/ruff.py`, `--output-format=json --no-cache`, `select`, `ignore`, `isolated`, `extra_args`, `excludes`, `QB_CUBIE_RUFF_PATH`, `in_linters_extra=False`, fail-closed Exit-Code-Guard `0`/`1` & JSON-Integritäts-Guard), öffentlich re-exportiert ohne neue Pflicht-Dependency.
- **Verifikation:** `3` neue Testdateien (`146 failed` → `tests_linters/`: `262 passed`; Suite `2306 passed`), `4` Handbücher inkl. 3 ausführbarer Beispiele synchronisiert.

### Zyklus 3 (`RUN-3` — Vektor 4): `RBT`-Rückgabewert & `JsonReporter`-Parität
- **Detail-Berichte:** [RUN-3.md](RUN-3.md) · [HYPOTHESIS_RUN-3.md](HYPOTHESIS_RUN-3.md) · [RUN-3_SUMMARY.md](RUN-3_SUMMARY.md)
- **Commits:** `e8e777c5` (`RED`) → `b3a813ee` (`GREEN`) → `3a3a6c3d` (`LIVING_DOCS`)
- **Problem:** `RBT.run()` gab `None` zurück, und `JsonReporter` unterstützte keine `RBT`-Review-Ergebnisse als `schema_version: 1`-Audit-Artefakte.
- **Lösung:**
  - Neue Dataclass `ReviewTrace` (`run_id`, `check`, `target`, `reviewer_name`, `passed`, `report`, `tags`, `duration` mit `STATE-GUARD`s und flacher Kopie-Isolation) in `protocols.py`; `RBT.run() -> ReviewTrace` und `rbt.review_trace` (Reset bei Laufbeginn, befüllt vor Reporter-Aufruf).
  - Rückwärtskompatibler Dual-Dispatch über `@runtime_checkable` `ReviewTraceReporter` (`accepts_review_trace: bool` + `report(trace)`): bestehende `Reporter[ReviewData]` erhalten unverändert das identische `ReviewData`-Objekt, während Opt-in-Reporter das volle `ReviewTrace` erhalten. `PytestReporter.report()` akzeptiert `ReviewTrace` zusätzlich direkt.
  - `JsonReporter` setzt `accepts_review_trace = True` und persistiert `ReviewTrace` sowie alleinstehendes `ReviewData` atomar als `schema_version: 1` / `kind: "review"` (mit JSON-sicherer `_data()`-Serialisierung und Pre-Write-`STATE-GUARD`s), ohne die bestehenden `RunTrace`- und `ServiceReportProtocol`-Schemas anzutasten.
  - Die temporäre `RUN-1`-Scope-Schranke `test_m10_rbt_run_returns_none_scope_boundary` in `test_tags_contract.py` wurde sauber in `PHASE_RED` abgelöst.
- **Verifikation:** `test_rbt_review_trace_and_json.py` (`98 failed` → `243 passed` in gezielter RBT-/JSON-Suite; Gesamtsuite `2401 passed`), `4` Handbücher inkl. 2 ausführbarer Beispiele synchronisiert.

### Zyklus 4 (`RUN-4` — Vektor 2): Exportierbare Built-in Meta-Gate-Regeln für Drittprojekte
- **Detail-Berichte:** [RUN-4.md](RUN-4.md) · [HYPOTHESIS_RUN-4.md](HYPOTHESIS_RUN-4.md) · [RUN-4_SUMMARY.md](RUN-4_SUMMARY.md)
- **Commits:** `dc39073f` (`RED`) → `1d5cc3a5` (`GREEN`) → `ad982b66` (`LIVING_DOCS`)
- **Problem:** Drittprojekte mussten ~500 Zeilen fehleranfälliger Meta-Gate-AST-Logik manuell nachbauen. In der Ist-Vermessung stellte sich zudem heraus, dass `CstRule`/`CstLinter` hart von optionalem `libcst` abhängen (`../../../../../../tests/wheel/smoke_installed.py` verifiziert das Fehlen von `libcst` im Core-Wheel!).
- **Lösung:**
  - Neues stdlib-only `@runtime_checkable`-Protokoll `SourceRule` (`analyze(source, path)`) + abhängigkeitsfreier Runner `SourceLinter` in `linter.py` (inkl. `DEFAULT_EXCLUDES`, `keep_default_excludes`, `STATE-GUARD`s) sowie additive `CstLinter._run_rule`-Brücke bei unverändertem `libcst`-Guard für `smoke_installed.py`.
  - Neues Subpaket `../../../../../../src/qb_cubie/core/linters/rules` (`_ast_helpers.py`, `suppression.py`, `cross_product.py`, `lonely_negation.py`, `tag_contract.py`), öffentlich re-exportiert über `rules`, `linters`, `core` und `qb_cubie`:
    - `NoInlineSuppressionRule` (+ `DEFAULT_SUPPRESSION_PATTERNS`, tokenbasiert via `tokenize`, 0 False Positives in Strings/Docstrings).
    - `NoCrossProductRule` (`META-EBT-CROSS-PRODUCT`, Dict-Begründung `tags={"meta:cross-product-reason": "..."}`, Import-Aliase).
    - `NoLonelyNegationRule` (`META-EBT-LONELY-NEGATION`, `0pos/Kneg`-Parität, Ablehnung von `set`-Tags, Opt-in `flag_ebt_expect_false=False`).
    - `TagContractRule` (`EBT` + `RBT` inkl. positionaler `tags`-Indizes `9`/`3`, `required_keys`, `allowed_values`, `path_to_origin`, 6 trennscharfe `META-TAG-*`-IDs).
  - Bereinigung des veralteten `set`-Hints in `tests/tests_meta/test_gate_3.py:162` und Repo-Dogfooding (`NoCrossProductRule` + `NoLonelyNegationRule` auf `../../../../../../tests` → `[]`).
- **Verifikation:** `test_meta_gate_rules.py` (`233 failed` → `401 passed` inkl. `libcst`-Blockade-Subprozess & Meta-Gates; Gesamtsuite `2634 passed`), `3` Handbücher inkl. 2 ausführbarer Beispiele synchronisiert.

### Zyklus 5 (`RUN-5` — Vektor 5): 2D-Suite-Layering im QA-Handbuch
- **Detail-Berichte:** [RUN-5.md](RUN-5.md) · [RUN-5_SUMMARY.md](RUN-5_SUMMARY.md)
- **Commit:** `7361cbd8` (`NODE_LIVING_DOCS`, reiner Doku-Zyklus `src=0`, `tests=0`)
- **Lösung:** Neues Kapitel `## 4. Empfohlene Projekt-Struktur für größere Test-Suiten (2D-Suite-Layering)` in `../../../../../GUIDE_Quality-Assurance.md` (Abschnitte 4.1–4.4), das alle vier vorherigen Zyklen zu einem kohärenten Bauplan verbindet (`tests/tests_tests/` mit `SourceLinter` vs. Produktionscode-Linter-Modul, vertikale Fach-Layer, `TagMetadata`-Taxonomie, `user_review`/`agent_review`-Marker-Muster über reale `qb-cubie`-APIs, `ReviewTrace` + `JsonReporter` sowie ein real durch `DocEnsurance` verifiziertes 27-Zeilen-Praxisbeispiel).
- **Verifikation:** `docframe update` (2× idempotent), `docframe check` `OK`, `docensurance check` `OK`, `test_doc_frame.py` + `test_doc_ensurance.py`: `2 passed`.

---

## 3. Vollständige Commit-Chronologie (`cd676375..7361cbd8`)

| # | Commit | Zyklus & Knoten | Betroffener Bereich |
| :-: | :--- | :--- | :--- |
| 1 | `ba610da0` | `RUN-1` · `PHASE_RED` | `../../../../../../tests/tests_core/test_tags_contract.py` |
| 2 | `e0bd7d4d` | `RUN-1` · `PHASE_GREEN` | `6` Dateien unter `../../../../../../src/qb_cubie` |
| 3 | `659341b3` | `RUN-1` · `LIVING_DOCS` | `5` Handbücher unter `../../../../..` |
| 4 | `aec0d031` | `RUN-2` · `PHASE_RED` | `3` Dateien unter `../../../../../../tests/tests_core/tests_linters` |
| 5 | `4f535371` | `RUN-2` · `PHASE_GREEN` | `6` Dateien unter `../../../../../../src/qb_cubie` (inkl. neuem `ruff.py`) |
| 6 | `d8253f19` | `RUN-2` · `LIVING_DOCS` | `4` Handbücher unter `../../../../..` |
| 7 | `e8e777c5` | `RUN-3` · `PHASE_RED` | `test_rbt_review_trace_and_json.py` + `test_tags_contract.py` (`M10`-Ablösung) |
| 8 | `b3a813ee` | `RUN-3` · `PHASE_GREEN` | `5` Dateien unter `../../../../../../src/qb_cubie` |
| 9 | `3a3a6c3d` | `RUN-3` · `LIVING_DOCS` | `4` Handbücher unter `../../../../..` |
| 10 | `dc39073f` | `RUN-4` · `PHASE_RED` | `test_meta_gate_rules.py` + `test_gate_3.py` (Z. 162) |
| 11 | `1d5cc3a5` | `RUN-4` · `PHASE_GREEN` | `10` Dateien unter `../../../../../../src/qb_cubie` (inkl. Subpaket `rules/`) |
| 12 | `ad982b66` | `RUN-4` · `LIVING_DOCS` | `3` Handbücher unter `../../../../..` |
| 13 | `7361cbd8` | `RUN-5` · `LIVING_DOCS` | `../../../../../GUIDE_Quality-Assurance.md` |

---

## 4. Retrospektive: Was gut lief & wo es Reibungspunkte gab

### 4.1 Was außergewöhnlich gut lief
1. **Empirische `NODE_HYPOTHESIS`-Vorvermessung als „`GREEN_AUDIT`-Killer“:**
   In allen vier Code-Zyklen hat die konsequente Vorab-Vermessung im frischen `HYPOTHESIS`-Kontext kritische Fallen abgefangen, **bevor** eine einzige Zeile Test oder Code entstand:
   - `RUN-1`: Entdeckung, dass `ebt.py` bei exakt `777/777` Zeilen (`MODULE_LIMIT`) und `EBT.__init__` bei `12/12` Body-Zeilen (`FUNCTION_LIMIT`) stand.
   - `RUN-2`: Exakte Verifikation der eingefrorenen Default-`MyPy`-CLI in `test_mypy_analysis_integrity.py` & `test_mypy_process_status.py`.
   - `RUN-3`: Vorab-Prüfung der `ReviewTraceReporter`-Typisierung gegen reales `mypy 2.4.1 --warn-unreachable` sowie gezielte Inventur der `RUN-1`-`M10`-Schranke (`test_tags_contract.py`), sodass diese planmäßig in `PHASE_RED` abgelöst werden konnte statt in `PHASE_GREEN` zu knallen.
   - `RUN-4`: Aufdeckung des realen `libcst`-/`smoke_installed.py`-Vertrags im Core-Wheel — statt `CstRule` blind vorauszusetzen, entstand mit `SourceRule` + `SourceLinter` eine wesentlich sauberere, abhängigkeitsfreie Architektur.
   - **Resultat:** `0` `GREEN_AUDIT`-Rücksprünge über 4 komplexe Code-Zyklen und 546 neue Tests!
2. **SRP-Schnitt & geschichtete Zyklen (`Typ C` → `RUN-1..5`):**
   Jeder Zyklus baute auf einer stabilisierten, dokumentierten Baseline auf (`RUN-1` lieferte `TagMetadata` für `RUN-3` und `RUN-4`; `RUN-2` lieferte `keep_default_excludes` für `SourceLinter` in `RUN-4`; `RUN-5` dokumentierte reale, bereits verifizierte APIs aus `RUN-1`–`RUN-4`). Diffs, Fehlerradien und Commit-Nachrichten blieben jederzeit kompakt und glasklar reviewbar.
3. **Frische Subagenten-Kontexte + harte Schreibgrenzen (`PM1`–`PM8`):**
   Durch den Kontext-Reset je Knoten gab es keinen *Confirmation Bias* zwischen Testautor (`PHASE_RED`), Implementierer (`PHASE_GREEN`) und Doku-Pfleger (`LIVING_DOCS`). Besonders `PM4` (*Code as Source of Truth*) zahlte sich mehrfach aus — z. B. in `RUN-5`, wo verhindert wurde, dass die in `RUN-001.md` genannte projektspezifische Klasse `StructuredAgentReviewer` fälschlich als `qb-cubie`-API dokumentiert wurde.
4. **`DocEnsurance`, `DocFrame` und `test_styleguide.py` als automatische Leitplanken:**
   Alle 9 neuen Doku-Beispiele wurden real ausgeführt (`< 30` Zeilen gegen `DOC-HIGH-COMPLEXITY`), `DocFrame`-Rahmen blieben idempotent, und die strikten Stil-Gates (`FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777`) erzwangen auf natürliche Weise kleine, leicht wartbare Module (z. B. das saubere `rules/`-Subpaket in `RUN-4`, in dem keine Datei über `275` Zeilen kam).
5. **`Consent-by-Exception` (`EMPFEHLUNGEN: ALLE`):**
   Der Workflow blieb ohne Bürokratie flüssig: Der Nutzer musste nur einmal Scope/Modus und danach jeweils den Start des nächsten Zyklus bestätigen, während alle Detailentscheidungen (`E1..En`) sauber dokumentiert und nachvollziehbar blieben.

### 4.2 Reibungspunkte & konkrete Verbesserungspotenziale für künftige TGD-Läufe
1. **Spannung in `PHASE_RED` zwischen `F3` (`mypy <neue_tests>`) und Verbot von `# type: ignore`:**
   - *Beobachtung:* In `PHASE_RED` existieren neue Klassen (`TagMetadata`, `Ruff`, `ReviewTrace`, `SourceLinter`, Built-in-Regeln) und neue Keyword-Argumente in `../../../../../../src` noch nicht. Gleichzeitig verlangt `DEV-GUIDE_TGD-Workflow.md` (`F3`), dass `MYPYPATH=src .venv/bin/mypy <neue_tests>` im Freeze grün läuft, während `tests/tests_meta/` Inline-Suppressions (`# type: ignore`) verbietet.
   - *Gelöst über Workaround:* Dynamische `importlib`-/`Any`-Helfer für Laufzeit-RED-Tests + isolierte `mypy`-Subprozess-Sonden für die statischen Typ-Verträge. Das funktionierte hervorragend (kein Collection-Abbruch, `mypy` im Freeze grün), kostete aber in jeder `PHASE_RED`-Testdatei etwas Boilerplate.
   - *Empfehlung:* Dieses Muster explizit als „F3-RED-Pattern für noch fehlende Symbole“ in `../../../../../dev/DEV-GUIDE_TGD-Workflow.md` dokumentieren, damit künftige Agenten es sofort konsistent anwenden statt zu stolpern.
2. **Diskrepanz zwischen `DEV-GUIDE_TGD-Workflow.md` (`ruff check src/` / `pylint src/qb_cubie`) und dem realen Repo-Lint-Gate (`../../../../../../tests/test_lint.py`):**
   - *Beobachtung:* In `DEV-GUIDE_TGD-Workflow.md` stehen für `PHASE_GREEN` noch die unkonfigurierten Aufrufe `.venv/bin/ruff check src/` und `.venv/bin/pylint src/qb_cubie`, die im Repo-Bestand Hunderte vorbestehender Stil-Hinweise (z. B. `237` globale `ruff`-Hinweise, `pylint` `8.48/10`) melden. Das echte, maßgebliche Projekt-Gate ist dagegen `../../../../../../tests/test_lint.py` (`ruff --isolated --select=E4,E7,E9,F`, `pylint --disable=all --enable=unreachable`, `mypy --warn-unreachable --check-untyped-defs`).
   - *Empfehlung:* Die Knoten-Kommando-Matrix in `../../../../../dev/DEV-GUIDE_TGD-Workflow.md` auf die realen Kommandos aus `tests/test_lint.py` angleichen, damit `PHASE_GREEN`-Subagenten keine Scheinalarme interpretieren müssen.
3. **PyCharm `git add -N` (`AM`) auf neuen `RUN`-Dokumenten:**
   - *Beobachtung:* Beim Start der Serie stand `../RUN-001.md` als `AM` im `git status` (typisches PyCharm-Intent-to-Add für neu erstellte Dateien), obwohl `git diff --cached` leer war. Ein unachtsames `git commit -a` hätte das Run-Dokument in einen produktiven Commit gezogen.
   - *Empfehlung:* Das in dieser Serie praktizierte strikte `git add <exakte_pfade>` + `git diff --cached --name-only`-Gate vor jedem Knoten-Commit als Standard-Check beibehalten.
4. **Laufzeit der vollständigen Test-Suite in jedem `PHASE_GREEN`-Knoten (~4,5–5 Minuten):**
   - *Beobachtung:* Jeder `PHASE_GREEN`-Lauf führte die gesamte Suite (`2160` bis `2634` Tests, ca. `271s`–`290s` inkl. Arena-/Subprozess-Tests) vollständig aus. Das garantiert maximale Sicherheit (0 Regressionen!), macht aber einen großen Teil der Wanduhrzeit einer 5-Zyklen-Serie aus.
   - *Bewertung:* Für autonome Zyklen absolut sinnvoll und den Preis wert; als schnelle Entwicklungsschleife innerhalb von `PHASE_GREEN` half es sehr, erst die gezielte Modul-Suite (`4s`–`30s`) grün zu bekommen und die Gesamtsuite exakt einmal als Abnahme-Gate am Ende zu fahren.
5. **Übergangs-Tests zwischen geschichteten Zyklen (`RUN-1` `M10` → `RUN-3`):**
   - *Beobachtung:* Der in `RUN-1` eingebaute Scope-Wächter (`RBT.run() is None`) schützte `RUN-1` sauber vor Scope-Drift, musste aber beim Start von `RUN-3` bewusst wieder abgelöst werden.
   - *Empfehlung:* Bei Serien-Planung solche temporären Schicht-Wächter immer direkt im `SERIES`- oder `RUN-(k+1)`-Kontext vermerken (wie hier erfolgreich geschehen), damit spätere Zyklen nicht fälschlich in einen `GREEN_AUDIT` laufen.
6. **Grenzbudget in `ebt.py` (`769/777` Zeilen):**
   - *Beobachtung:* `../../../../../../src/qb_cubie/core/ebt.py` liegt auch nach der kleinen Entlastung in `RUN-1` noch nur `8` Zeilen unter `MODULE_LIMIT = 777`. Das war kein Problem dieser Serie, ist aber ein klares Signal für künftige `EBT`-Features (vorab kleine Helper-Extraktion einplanen).

---

## 5. Übergabe-Empfehlung
- Die **13 lokalen Commits** auf `main` (`ba610da0`..`7361cbd8`) sind vollständig verifiziert und bereit für Review / `git push` / Release-Vorbereitung (`DEV-GUIDE_Release-Preparation.md`).
- Der Lauf-Ordner `` liegt sauber unversioniert im Working Tree und kann nach Sichtung gemäß 3-Zustands-Lebenszyklus entweder entfernt oder als vollständige Fallstudie nach `docs/misc/lake/` verschoben werden.
