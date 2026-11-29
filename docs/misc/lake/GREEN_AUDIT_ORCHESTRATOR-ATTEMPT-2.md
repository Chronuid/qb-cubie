# GREEN_AUDIT — `orchestrator_attempt_2` / `PHASE_GREEN` (`BUG-008` & `BUG-009`)

Gemäß [`docs/tgd/NODE_PHASE_GREEN.md`](../docs/tgd/NODE_PHASE_GREEN.md) (Ausgang B — Kontrollierte Eskalation über die optionale Rückwärtstür) wurde während `PHASE_GREEN` **keine Datei unter `tests/**/*.py` und keine Dokumentationsdatei unter `docs/` oder Root-`*.md` verändert**.

Nach Abschluss der Implementierung für `BUG-008` und `BUG-009` laufen sämtliche Bestands-, `BUG-009`- (`31 passed`), Styleguide- (`13 passed`), Linter- (`ruff`, `pylint`, `mypy`), Architektur-Gate- und Living-Documentation-Prüfungen (`tests/test_doc_frame.py`, `tests/test_doc_ensurance.py`: `2 passed`) sowie `52/54` Verträge in `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` grün (`2067 passed, 12 skipped, 102 deselected` bei `--ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`).

Die verbleibenden **2 Fehlschläge** gehen jeweils auf nachweisbare Widersprüche zwischen Test-Fixture/Eingabe und bestehenden vertraglichen Spezifikationen in `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` zurück.

---

## Befund 1: Überschattetes Tag-Attribut `model="Neon"` bei `missing_provenance`-Injektion

### Betroffene Fundstelle (`tests/` — in `PHASE_GREEN` eingefroren)
- **Fixture:** `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py:136-144` (`_seed_preset_doc`, Zweig `CUBIE_DOC_FRAME_2`)
- **Fehlschlagender Test:** `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py:729-758` (`test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass[footless-f2-missing-prov]`, Zeilen `738-739`)

### Reproduzierbarer Fehlerbeleg
```text
FAILED tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py::test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass[footless-f2-missing-prov]
AssertionError: EBT-Assert failed for step 'cubie_run_bug008_m7_anti_vacuous_missing_provenance_...':
  - Returns: Expected {'passed': False, 'diagnostics': [('REPORT.md', 'DOCFRAME-PROVENANCE-INCOMPLETE', 'error'), ('REPORT.md', 'DOCFRAME-FOOT-LINKS', 'warning')]}
             | Actual {'passed': False, 'diagnostics': [('REPORT.md', 'DOCFRAME-OUTDATED', 'error'), ('REPORT.md', 'DOCFRAME-FOOT-LINKS', 'warning')]} (Mismatch)
```

### Gegenüberstellung mit den geltenden Verträgen
1. `_seed_preset_doc` schreibt in `REPORT.md` das `head`-Tag mit expliziten Attribut-Overrides:
   `<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="CLI" model="Neon" effort="High" -->` (`:138`).
2. Bei `fault_kind == "missing_provenance"` entfernt der Test ausschließlich den Wert aus der gerenderten Aufzählungszeile (`text.replace("- **Modell:** Neon", "- **Modell:** ")`, `:739`), belässt jedoch `model="Neon"` unverändert im HTML-Kommentar-Tag.
3. Gemäß dem vertraglich festgeschriebenen Attribut-Override-Verhalten von `ProvenanceBlock` (`src/qb_cubie/core/services/doc_frame/frame_blocks.py:400-431`) und `_find_incomplete_provenance` (`src/qb_cubie/core/services/doc_frame/doc_frame_rules.py:62-69`, vgl. auch die bestehende Referenz-Fixture `_write_incomplete_provenance_doc` ohne Tag-Attribute in `tests/tests_core/tests_services/tests_doc_frame/test_docframe_rules_and_guards.py:94-102`) gilt `overrides.get("Modell", existing.get("Modell", ""))`: Da `model="Neon"` weiterhin am Tag gesetzt ist, ist die Provenance **vollständig**, und die geleerte Bullet-Zeile weicht vom Soll-Rendering ab (`DOCFRAME-OUTDATED`).
4. Eine Änderung in `src/` (Ignorieren von `overrides` in `_find_incomplete_provenance`) würde das dokumentierte `env=`/`model=`/`effort=`-Override-Feature brechen.

### Lösungsoptionen (ohne Aufweichung von `src/`)
1. **Option A (Empfohlen — Minimal-Invasiv, `0` Assertion-Edits):** Bei `fault_kind == "missing_provenance"` in `test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass` zusätzlich ` model="Neon"` aus dem `head`-Tag entfernen (`text = text.replace(' model="Neon"', "").replace("- **Modell:** Neon", "- **Modell:** ")`). Damit prüft der Test exakt `DOCFRAME-PROVENANCE-INCOMPLETE` auf einem fußlosen `FRAME_2`-Dokument bei zu 100 % unveränderten Assertions.
2. **Option B:** `expected_diags` für `missing_provenance` auf `DOCFRAME-OUTDATED` umstellen (nicht empfohlen, da dann kein `DOCFRAME-PROVENANCE-INCOMPLETE`-Testfall in M7 verbleibt).

---

## Befund 2: `CUBIE_DOC_RULES` enthält für `_EMPTY_OUT_CODE_DOC` ausschließlich `warning`-Diagnosen (`passed=True` erwartet vs. `False` geprüft)

### Betroffene Fundstelle (`tests/` — in `PHASE_GREEN` eingefroren)
- **Kandidaten-Factory:** `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py:969-980` (`_build_doc_ensurance_candidate`, Zweig `"doc_ruleset"`, `:971-972`)
- **Fehlschlagender Test:** `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py:993-1036` (`test_ebt_m8_doc_ensurance_single_instance_rules_parity[doc-ruleset]`, `:1026-1034`)

### Reproduzierbarer Fehlerbeleg
```text
FAILED tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py::test_ebt_m8_doc_ensurance_single_instance_rules_parity[doc-ruleset]
AssertionError: EBT-Assert failed for step 'cubie_run_bug008_m8_docensurance_single_doc_ruleset_...':
  - Returns: Expected {'rule_ids_match': True, 'passed_match': True, 'passed': False, 'diags_match': True, 'has_expected_diag': True}
             | Actual {'rule_ids_match': True, 'passed_match': True, 'passed': True, 'diags_match': True, 'has_expected_diag': True} (Mismatch)
```

### Gegenüberstellung mit den geltenden Verträgen
1. Für `kind == "doc_ruleset"` erzeugt `_build_doc_ensurance_candidate` `DocRuleSet(rules=CUBIE_DOC_RULES)` (`:972`) und prüft `_EMPTY_OUT_CODE_DOC` (ein 1-zeiliger Snippet `value = 21 * 2` mit leerem `<details>`-Block).
2. `CUBIE_DOC_RULES` (`src/qb_cubie/core/services/doc_ensurance/doc_rules.py:202-207`) konfiguriert `NoOutput(severity="warning")`, `HighComplexity(max_lines=30, severity="error")`, `LargeOutput(max_lines=25, severity="warning")` und `RawTraceback(severity="warning")`.
3. Sowohl `DocEnsurance(..., rules=rule)` als auch `DocEnsurance(..., rules=(rule,))` liefern **identische** `rule_ids` (`rule_ids_match=True`), **identische** Diagnosen (`DOC-NO-OUTPUT`, `severity="warning"`, `diags_match=True`, `has_expected_diag=True`) und **identisches** `passed=True` (`passed_match=True`), da `DocReport.passed` laut Vertrag (`src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:313,322-324`) nur bei `severity == "error"` auf `False` wechselt.
4. Eine Änderung von `NoOutput.severity` in `CUBIE_DOC_RULES` oder des `passed`-Vertrags in `DocEnsurance` würde sämtliche Bestandsverträge für `warning`-Diagnosen (inkl. `tests/test_doc_ensurance.py`) brechen.

### Lösungsoptionen (ohne Aufweichung von `src/`)
1. **Option A (Empfohlen — Minimal-Invasiv, `0` Assertion-Edits):** In `_build_doc_ensurance_candidate("doc_ruleset")` `DocRuleSet(rules=(NoOutput(severity="error"), HighComplexity(max_lines=30, severity="error")))` verwenden (oder in `run_parity` für `"doc_ruleset"` ein Snippet mit `> 30` Zeilen gegen `CUBIE_DOC_RULES` schreiben). Dadurch schlägt die enthaltene `error`-Regel deterministisch an, `passed` wird `False`, und `WorldState(returns={..., "passed": False, ...})` bleibt zu 100 % unverändert.
2. **Option B:** `passed` für `"doc_ruleset"` in `test_ebt_m8_doc_ensurance_single_instance_rules_parity` auf `True` parametrisieren (entspricht ebenfalls dem `CUBIE_DOC_RULES`-Vertrag, ändert aber den erwarteten Return-Wert im Test).

---

## Audit-Abschluss (`NODE_GREEN_AUDIT` — `orchestrator_attempt_2`)

**Status: RESOLVED**

- **Ausgangs-Commit (`HEAD`):** `3f8c697e` (`fix(docframe,ci): implement BUG-008/009 and escalate 2 test fixtures to GREEN_AUDIT`)
- **Pre-Flight-Triage:** Sauberes Arbeitsverzeichnis (`git status --short` leer, keine Klasse-3-Altlasten).

### 1. Eigenständiger Reproduktions- & Falsifikationsbeleg (`AUDIT-REPRO` & `AUDIT-VERDICT`)
1. **Unabhängige Reproduktion (`0` Edits):**
   - `.venv/bin/python -m pytest -q tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` lieferte reproduzierbar `2 failed, 52 passed in 15.76s` für exakt die beiden protokollierten Tests:
     - `test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass[footless-f2-missing-prov]` (`DOCFRAME-OUTDATED` statt `DOCFRAME-PROVENANCE-INCOMPLETE`)
     - `test_ebt_m8_doc_ensurance_single_instance_rules_parity[doc-ruleset]` (`passed: True` statt `passed: False`)
2. **Urteil Befund 1 — `CONFIRMED` (Fixture-Injektionsfehler, `0` Assertion-Edits):**
   - Spezifikation (`docs/services/GUIDE_DocFrame.md`, §4.2, §5.1, §7) und Implementierung (`ProvenanceBlock.render` in `src/qb_cubie/core/services/doc_frame/frame_blocks.py:400-431`, `_find_incomplete_provenance` in `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py:78-86`, sowie Vergleichs-Fixture `_write_incomplete_provenance_doc` in `tests/tests_core/tests_services/tests_doc_frame/test_docframe_rules_and_guards.py:94-102`) definieren einheitlich, dass Tag-Attribute (`env`, `model`, `effort`) beim Provenance-Merge Vorrang vor leeren Bullet-Zeilen haben.
   - Da `_seed_preset_doc` in `REPORT.md` `model="Neon"` am `head`-Tag setzt und `missing_provenance` nur `- **Modell:** Neon` geleert hat, blieb `Modell` über das Tag-Attribut vollständig und löste korrekt `DOCFRAME-OUTDATED` aus.
   - **Gewählte Reparatur (Option A, `0` Assertion-Edits):** In `test_ebt_m7_footless_docs_still_check_head_and_router_anti_vacuous_pass` wird bei `fault_kind == "missing_provenance"` zusätzlich ` model="Neon"` vom `head`-Tag entfernt (`text.replace(' model="Neon"', "").replace("- **Modell:** Neon", "- **Modell:** ")`). Alle Assertions (`expected_diags` / `WorldState`) blieben zu 100 % unverändert.
3. **Urteil Befund 2 — `CONFIRMED` (Test-Input-Widerspruch, `0` Assertion-Edits):**
   - `CUBIE_DOC_RULES` (`src/qb_cubie/core/services/doc_ensurance/doc_rules.py:202-207`) definiert `NoOutput(severity="warning")` und `HighComplexity(max_lines=30, severity="error")` (verifiziert auch über `tests/test_doc_ensurance.py:25-32`). `DocEnsurance._report` (`src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:333-346`) setzt `passed=False` ausschließlich bei mindestens einer `error`-Diagnose.
   - `_EMPTY_OUT_CODE_DOC` besitzt 1 Codezeile mit leerem Output-Block und löst unter `CUBIE_DOC_RULES` korrekt nur `DOC-NO-OUTPUT` (`warning`) bei `passed=True` aus. Eine unabhängige Probe gegen `DocEnsurance(..., rules=DocRuleSet(rules=CUBIE_DOC_RULES))` mit einem 32-zeiligen Codeblock bestätigte deterministisch `DOC-HIGH-COMPLEXITY` (`error`) und `passed=False` sowohl für Einzelinstanz als auch 1-Tupel.
   - **Gewählte Reparatur (Option A2, `0` Assertion-Edits & Erhalt von `CUBIE_DOC_RULES`):** Definition von `_HIGH_COMPLEXITY_CODE_DOC` (32 Codezeilen mit passendem Output `1`) und Verwendung dieses Inputs für `kind == "doc_ruleset"` in `test_ebt_m8_doc_ensurance_single_instance_rules_parity`. Damit bleiben sowohl `DocRuleSet(rules=CUBIE_DOC_RULES)` in `_build_doc_ensurance_candidate` als auch sämtliche Assertions (`WorldState`) zu 100 % unverändert.

### 2. Verifikationstabelle nach dem letzten Edit (`AUDIT-FIX`)

| Prüfung | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **Gezielter BUG-008-Test** | `.venv/bin/python -m pytest -q tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` | **`54 passed in 15.66s`** |
| **Abhängige Suiten & Gates** | `.venv/bin/python -m pytest -q tests/tests_core/tests_services/tests_doc_frame/ tests/test_doc_frame.py tests/test_doc_ensurance.py tests/tests_meta/test_ci_workflow_docs_gate.py tests/test_styleguide.py tests/tests_core/tests_services/test_service_architecture_gate.py` | **`206 passed in 50.60s`** |
| **Ruff (Testdatei)** | `.venv/bin/ruff check tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` | **`All checks passed!`** |
| **Mypy (Testdatei)** | `MYPYPATH=src .venv/bin/mypy tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` | **`Success: no issues found in 1 source file`** |

### 3. Schreibgrenzen-Nachweis & Lebenszyklus-Hygiene (`E5a`)
- **`git diff --name-only`:** Ausschließlich `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py` und `tests/GREEN_AUDIT.md` (`src/` = `0`, `docs/` = `0`, Root-`*.md` = `0`, `scripts/` = `0`, `.github/` = `0`).
- **Lebenszyklus (`E5a`):** `tests/GREEN_AUDIT.md` bleibt nach `Status: RESOLVED` bewusst im Repository erhalten und wird erst nach grünem Abschluss von `NODE_LIVING_DOCS` archiviert bzw. bereinigt.

