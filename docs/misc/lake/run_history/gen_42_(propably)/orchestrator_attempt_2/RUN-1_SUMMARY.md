<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# RUN-1 Abschlussbericht: `BUG-008` & `BUG-009` (`orchestrator_attempt_2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Durchführungsdatum:** 29. November 2026, ~01:38 (CET)
- **Synthesebasis:** `docs/misc/runs/orchestrator_attempt_2/RUN-1.md`, `docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md`, `docs/misc/lake/GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md`, `src/qb_cubie/core/services/doc_frame/*`, `../../../../../../src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py`, `scripts/classify_ci_changes.py`, `.github/workflows/ci.yml`, `tests/test_doc_frame.py`, `tests/test_doc_ensurance.py`, `tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py`, `tests/tests_meta/test_ci_workflow_docs_gate.py`
- **Stand:** qb-cubie (`v0.1.3`, Branch `main`, Commit `153dddd4`)
- **Git-Log:** `153dddd4` ("chore(tgd): archive resolved GREEN_AUDIT per E5a single-active-signal hygiene")

---

```text
TGD-Zyklus: orchestrator_attempt_2 / RUN-1 (voll-autonomer Praxistest)
Knoten-Kette: NODE_HYPOTHESIS -> NODE_PHASE_RED -> NODE_PHASE_GREEN -> NODE_GREEN_AUDIT (RESOLVED) -> NODE_LIVING_DOCS -> E5a-Hygiene -> Abschluss
Ausgangs-Commit vor RUN-1: 27e9ee00 ("Tried to prepare orchestrator_attempt_2/RUN-1.md")
Kein git push, kein Release-Tagging.
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

Der voll-autonome TGD-Praxistest (`RUN-1.md`) hat sowohl **`BUG-008`** (`DocFrame` & `DocEnsurance`) als auch **`BUG-009`** (schlankes CI-Doku-Gate in `../../../../../../.github/workflows/ci.yml`) über strikt getrennte Rollenwechsel im frischen Subagenten-Kontext abgeschlossen (`BUG-004` und `windows-2022` blieben vollständig unangetastet):

1. **`BUG-008` behoben (`../../../../../../src/qb_cubie/core/services/doc_frame` & `doc_ensurance/`):**
   * `FramePattern.optional_foot: bool = False` (mit `STATE-GUARD`) unterscheidet nun strikte Handbuch-Rahmen (`CUBIE_DOC_FRAME_1`: `False`) von optionalen Rahmen (`CUBIE_DOC_FRAME_2`, `CUBIE_DOC_FRAME_3`: `True`).
   * `zone="foot"` unterstützt `mode="auto"|"manual"` (`VALID_FOOT_MODES`, `validate_foot_mode`, `STATE-GUARD` gegen ungültige Modi und gegen `mode="manual"` auf strikten Presets); kuratierte `FRAME_2`/`FRAME_3`-Footer ohne Auto-Signatur (`(<div align="center">` / `<center>`) + `cubie-small.png`) bleiben bei `DocFrame.update()` byte-identisch erhalten, während defekte Links darin weiterhin `DOCFRAME-BROKEN-ROUTE` (`error`) auslösen.
   * `DocFrameMissing(require_foot: bool | None = None)` erlaubt das Weglassen von `zone="foot"` bei `optional_foot=True`, `DocFrameOutdated` prüft fußlose `FRAME_2`/`FRAME_3`-Dokumente weiterhin auf veraltete `head`-/`router`-Zonen (Anti-*Vacuous-Pass*) und entkoppelt `allow_empty_foot=True` sowohl über `optional_foot` als auch automatisch in `FrameRuleProfile`s mit `DocFrameFootLinks(severity="warning")`.
   * `DocFrame.check(..., rules=...)` und `DocEnsurance(..., rules=...)` akzeptieren `DocFrameRuleSet`, `DocRuleSet`, einzelne Regeln und Linter nun direkt ohne 1-Tupel-Wrapper (bei Erhalt von `DocEnsurance(rules=())` und strikten `TypeError`/`ValueError`-`STATE-GUARD`s).
2. **`BUG-009` behoben (`../../../../../../scripts/classify_ci_changes.py` & `.github/workflows/ci.yml`):**
   * Neuer Zero-Dependency-Stdlib-Klassifikator [`../../../../../../scripts/classify_ci_changes.py`](../../../../../../scripts/classify_ci_changes.py) trennt reine Doku-Änderungen (`docs/**`, Root-`*.md`, `../../../../../../tests/README.md`) mit striktem Fail-Safe-Fallback auf `run_full_matrix=true` (bei leeren Listen, `workflow_dispatch`, Zero-SHA oder fehlgeschlagenem Git-Diff).
   * `../../../../../../.github/workflows/ci.yml` führt einen schlanken `changes`-Job (`fetch-depth: 0`, `${{ github.* }}` strikt über `env:`) und einen schnellen `docs`-Job (`ubuntu-24.04`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`) ein; `wheel` und `tests` laufen nur noch bei `run_full_matrix == 'true'`.
3. **Echte Bewährungsprobe der TGD-Rückwärtstür (`NODE_GREEN_AUDIT`):**
   * `NODE_PHASE_GREEN` stieß bei `52/54` grünen `BUG-008`-Verträgen auf 2 Widersprüche in `test_bug_008_foot_and_ruleset.py` (ein überschattetes `model="Neon"`-Tag-Attribut und ein `warning`-Only-Snippet bei `CUBIE_DOC_RULES`) und eskalierte sauber über `tests/GREEN_AUDIT.md` ohne Test- oder Doku-Edits.
   * Ein frischer `NODE_GREEN_AUDIT`-Kontext bestätigte beide Befunde (`Status: RESOLVED`) und behob die Fixtures mit **`0` Assertion-Edits** (`54 passed`); nach grünem `NODE_LIVING_DOCS` wurde `tests/GREEN_AUDIT.md` gemäß `E5a` nach [`docs/misc/lake/GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md`](../../lake/GREEN_AUDIT_ORCHESTRATOR-ATTEMPT-2.md) archiviert.

---

## 2. Commit-Kette dieses Laufs (`HEAD` auf `main`, ungepusht)

| Commit | Knoten / Schritt | Inhalt |
| :--- | :--- | :--- |
| `27e9ee00` | Ausgangs-Stand | `Tried to prepare orchestrator_attempt_2/RUN-1.md` |
| `1b59eaf3` | `NODE_HYPOTHESIS` | `docs(tgd): add HYPOTHESIS report for BUG-008 and BUG-009` |
| `1a873162` | `NODE_PHASE_RED` | `test(tgd): freeze PHASE_RED contracts for BUG-008 and BUG-009` |
| `3f8c697e` | `NODE_PHASE_GREEN` | `fix(docframe,ci): implement BUG-008/009 and escalate 2 test fixtures to GREEN_AUDIT` |
| `d053f52c` | `NODE_GREEN_AUDIT` | `test(audit): resolve BUG-008 fixture contradictions in GREEN_AUDIT (0 assertion edits)` |
| `ec0fe98a` | `NODE_LIVING_DOCS` | `docs(living-docs): synchronize guides and bug tracking for BUG-008 and BUG-009` |
| `153dddd4` | Abschluss-Hygiene (`E5a`) | `chore(tgd): archive resolved GREEN_AUDIT per E5a single-active-signal hygiene` |

---

## 3. Verifikationstabelle (Endstand nach Abschluss aller Knoten)

| Prüfschritt | Kommando | Beobachtetes Ergebnis |
| :--- | :--- | :--- |
| **Gesamte Standard-Testsuite (inkl. Doku-, Stil-, Architektur- & CI-Gates)** | `.venv/bin/python -m pytest -q` | Exit `0` — **`2071 passed, 12 skipped, 102 deselected, 6 warnings in 278.84s`** |
| **Doku-Gates (`DocFrame` & `DocEnsurance`)** | `.venv/bin/python -m pytest -v -rs tests/test_doc_frame.py tests/test_doc_ensurance.py` | Exit `0` — **`2 passed in 20.26s`** (`0` Warnungen) |
| **Idempotenter `DocFrame`-Sync (`DOC_EXCLUDES`)** | `.venv/bin/python -c "from qb_cubie.core.services import DocFrame; from tests.test_doc_ensurance import DOC_EXCLUDES; ..."` | Exit `0` — Lauf 1 & Lauf 2: `updated: 0 ()` |
| **`ruff` (neue/geänderte Tests & CI-Skript)** | `.venv/bin/ruff check tests/test_doc_frame.py tests/test_doc_ensurance.py tests/tests_core/tests_services/tests_doc_frame/test_bug_008_foot_and_ruleset.py tests/tests_meta/test_ci_workflow_docs_gate.py scripts/classify_ci_changes.py` | Exit `0` — **`All checks passed!`** |
| **`ruff` (`test_lint.py`-Profil auf `../../../../../../src` & Skript)** | `.venv/bin/ruff check --isolated --select=E4,E7,E9,F src/ scripts/classify_ci_changes.py` | Exit `0` — **`All checks passed!`** |
| **`mypy` (strenger Unreachable-Lauf)** | `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs src/qb_cubie scripts/classify_ci_changes.py` | Exit `0` — **`Success: no issues found in 57 source files`** |
| **`pylint` (`unreachable`-Check)** | `.venv/bin/pylint --disable=all --enable=unreachable src/qb_cubie scripts/classify_ci_changes.py` | Exit `0` — **`Your code has been rated at 10.00/10`** |

---

## 4. Rückmeldung zum Praxistest (TGD-Baukasten & Orchestrierung)

### 4.1 Was sehr gut gegriffen hat
1. **Echter Kontext-Reset pro Knotenwechsel:** Die Übergabe rein über `HYPOTHESIS_BUG-008_BUG-009.md`, eingefrorene Tests, `tests/GREEN_AUDIT.md` und die harte Schreibgrenzen-Prüfung per Commit zwischen den Knoten verhinderte *Confirmation Bias* und Test-Aufweichungen konsequent.
2. **Kontrollierte Rückwärtstür (`NODE_GREEN_AUDIT`):** Die Eskalationsregel in `NODE_PHASE_GREEN` plus unabhängige Falsifikation mit dem Prinzip *0 Assertion-Edits bevorzugen* hat exakt so funktioniert wie entworfen — beide Fehler lagen nachweislich im Testaufbau (`test_bug_008_foot_and_ruleset.py`), und die Produktiv-Assertions blieben unangetastet.
3. ***Consent-by-Exception* (`EMPFEHLUNGEN: ALLE`):** Die `E1..E7`-Entscheidungsmatrix in `NODE_HYPOTHESIS` machte die Übergabe an `NODE_PHASE_RED` und `NODE_PHASE_GREEN` ohne künstliche Zwischenfragen eindeutig und zügig ausführbar.
4. **Gate-Kollisionsprobe vor `PHASE_RED`:** Das frühzeitige Prüfen von `FUNCTION_LIMIT = 12`, `SERVICE_MODULE_LINE_LIMIT = 500`, Service-Isolation und fehlendem `PyYAML` verhinderte späte Überraschungen in `PHASE_GREEN`.

### 4.2 Beobachtete Reibungspunkte & Verbesserungs-Hinweise
1. **CLI-`docframe update` vs. `DOC_EXCLUDES`:** Ein nackter Aufruf von `qb-cubie docframe update` ohne `--exclude`-Argumente scannt auch in `DOC_EXCLUDES` ausgenommene Bereiche (`../../..`, `docs/misc/runs/`, `experiments/`, `docs/feature-drafts/`). In `NODE_LIVING_DOCS` musste daher auf den Python-Einzeiler mit `tests.test_doc_ensurance.DOC_EXCLUDES` ausgewichen werden. Zudem bricht `_LINK_TARGET_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")` in `doc_frame_rules.py` bei Archivdateien mit Klammern im Dateinamen (beobachtet bei `docs/misc/lake/SOLVED_ISSUES.md` wegen `deep-research-report(1).md`).
2. **`ruff`-Profil-Unterschied (`DEV-GUIDE_TGD-Workflow.md` vs. `../../../../../../tests/test_lint.py`):** Im Workflow-Profil steht `.venv/bin/ruff check src/`, während `../../../../../../tests/test_lint.py` `--isolated --no-cache --select=E4,E7,E9,F` prüft. Auf unkonfiguriertem `ruff check src/` existieren vorbestehende `I001`/`RUF022`/`PLC0414`-Hinweise — eine explizite Angabe des Projekt-`ruff`-Profils in `pyproject.toml` oder im Dev-Guide würde diese Unschärfe beseitigen.
3. **`# type: ignore[arg-type]` bei Signatur-Erweiterungen in `PHASE_RED`:** Wenn `PHASE_RED` (Regel `F3`) bereits `mypy` gegen neue Signaturen (hier `rules=REPO_DOCFRAME_RULES`) prüft, während `../../../../../../src` noch eingefroren ist, sind temporäre `# type: ignore[arg-type]`-Kommentare nötig, solange `src/` die alte Typannotation trägt.
4. **Abwesenheit von `PyYAML` im Dev-Environment:** Ohne `PyYAML` lassen sich YAML-Workflows (`../../../../../../.github/workflows/ci.yml`) in Meta-Tests nur über einen eigenen Stdlib-Scanner prüfen. Falls künftig mehr GitHub-Actions-Tests hinzukommen, könnte `PyYAML` als optionale Dev-Abhängigkeit erwogen werden.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../../../GUIDE_Quantifiers.md)  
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

[↦ | Hypothesen & Meta-QA: `BUG-008` (`DocFrame`/`DocEnsurance`) & `BUG-009` (CI Doku-Gate) | ↤](./HYPOTHESIS_BUG-008_BUG-009.md)  
[↦ | RUN-1: BUG-008 & BUG-009 — Voll-autonomer TGD-Durchlauf (`orchestrator_attempt_2`) | ↤](./RUN-1.md)  
[↦ | RUN-1 Abschlussbericht: `BUG-008` & `BUG-009` (`orchestrator_attempt_2`) | ↤](./RUN-1_SUMMARY.md)  

</div>
<!-- /qb:frame -->
