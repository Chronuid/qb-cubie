<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# DEV-GUIDE: TGD-Workflow-Profil für `qb-cubie`

![Cubie](../.assets/cubie-logo-written.png)

Technisches Projekt-Profil zur Anwendung der flexiblen TGD-Knoten-Handbücher (`docs/tgd/`) im `qb-cubie`-Repository: Knoten-Kommando-Matrix, aktive Stil-Gates, plattformunabhängiges Minimal-Run-Format (`RUN-*.md`), 3-Zustands-Artefakt-Lebenszyklus und Prozess-Mutanten-Mapping (`PM1`–`PM8`).

---

> [!NOTE]  
> qb-cubie anerkennt explizit unsere **erkenntnistheoretischen Grenzen** im Sinne von Karl Poppers kritischem Rationalismus. Jede Aussage über ein System (und damit auch jeder Testfall als formalisierte Soll-Spezifikation) ist grundsätzlich **fehlbar** (*Fallibilismus*).  
>
> **Ein Test ist kein unfehlbares Dogma, sondern eine vorläufig bewährte Falsifikationshypothese.**  
> *Wenn du dein ganzes Leben lang nur weiße Schwäne gesehen hast …  
> ... heißt das dann, dass es keine schwarzen Schwäne gibt?*  
> **Code, Tests und Dokumentation von Cubie befinden sich in aktiver Weiterentwicklung.**

---

[README](../../README.md) • [QA-Handbuch](../GUIDE_Quality-Assurance.md) • [DocEnsurance](../services/GUIDE_DocEnsurance.md)  

</div>
<!-- /qb:frame -->

Dieses Dokument ist die zentrale Single Source of Truth (SSOT) für sämtliche `qb-cubie`-spezifischen Pfade, CLI-Befehle, Gates und Ablagekonventionen im TGD-Prozess. Die universellen, projekt- und plattformunabhängigen Knoten-Handbücher liegen in [`docs/tgd/`](../tgd/README.md); die epistemologische Einführung steht im [TGD-Handbuch](../GUIDE_TGD.md). Die Knoten sind dabei kein starr verdrahteter Ablauf, sondern flexibel kombinierbare Arbeitsbausteine — insbesondere `ANALYSIS` und `HYPOTHESIS` können an beliebigen Stellen zugeschaltet werden.

---

## 1. Knoten-Kommando-Matrix (`docs/tgd/` $\leftrightarrow$ `qb-cubie`)

**Pflicht-Pre-Flight vor jedem Knoten** (3-Klassen-Triage gemäß [`docs/tgd/README.md`](../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell)):

```bash
git status --short && git log -n 1 --oneline
```

| Knoten & Handbuch | Allowlist (`qb-cubie`) | Denylist (`0` Diff) | Verbindliche Abnahmekommandos ($Q$) |
| :--- | :--- | :--- | :--- |
| **`ANALYSIS`**<br/>[`NODE_ANALYSIS.md`](../tgd/NODE_ANALYSIS.md) | Designierter Bericht `ANALYSIS*.md` (`CUBIE_DOC_FRAME_2`) | `src/`, `tests/`, bestehende `docs/GUIDE_*.md` & `docs/dev/` | `qb-cubie docframe update <bericht>` (2×, 2. Lauf: `Updated 0 file(s)`), `qb-cubie docframe check <bericht> --format text`, `qb-cubie docensurance check <bericht> --format text`, `git status -s` |
| **`HYPOTHESIS`**<br/>[`NODE_HYPOTHESIS.md`](../tgd/NODE_HYPOTHESIS.md) | Designierter Bericht `HYPOTHESIS*.md` (`CUBIE_DOC_FRAME_2`) | `src/`, `tests/`, bestehende Produkt-Handbücher | Wie `ANALYSIS` auf `<bericht>` + `E1..En`-Entscheidungsmatrix mit eindeutig markierten Standard-Empfehlungen (bzw. Post-Red-Härtungsliste) |
| **`PHASE_RED`**<br/>[`NODE_PHASE_RED.md`](../tgd/NODE_PHASE_RED.md) | Ausschließlich `tests/**/*.py` | `src/`, `docs/` | 1. Bestand grün: `.venv/bin/python -m pytest -q <bestand>`<br/>2. Neue Verträge deterministisch rot: `.venv/bin/python -m pytest -q <neue_tests>`<br/>3. Statische Test-Hygiene (F3): `.venv/bin/ruff check <geänderte_tests>` und `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores <geänderte_tests>` *(zusätzlich greift `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py`: striktes `NoInlineSuppressionRule`-Totalverbot über ganz `tests/` exkl. `.arenas/` sowie `AstLinter` mit erweitertem `Ruff`-Profil `E4, E7, E9, F, BLE001, S102, B010`, `Pylint` und `MyPy --warn-unused-ignores` + `[tool.mypy.overrides]` aus `pyproject.toml` für Top-Level-Tests `tests/test_*.py`)*<br/>4. Schreibgrenze: `git diff --name-only` (`src=0`, `docs=0`) |
| **`PHASE_GREEN`**<br/>[`NODE_PHASE_GREEN.md`](../tgd/NODE_PHASE_GREEN.md) | `src/**/*.py` (+ im Eskalationsfall exklusiv `tests/GREEN_AUDIT.md`) | `tests/**/*.py`, `docs/**/*.md` *(Diagnose-statt-Edit-Regel!)* | 1. Funktionale Tests & Meta-Gates: `.venv/bin/python -m pytest -q --ignore=tests/test_doc_frame.py --ignore=tests/test_doc_ensurance.py`<br/>2. Internes Lint-Gate (Dogfooding via `qb_cubie.AstLinter` — erweitertes `Ruff`-Profil `E4, E7, E9, F, BLE001, S102, B010` mit zentralen symbolbezogenen `LintWaiver`s `SRC_RUFF_WAIVER_SPECS` in `tests/test_lint.py`, `Pylint`, `MyPy` mit `--warn-unused-ignores` + zentralen `[tool.mypy.overrides]` aus `pyproject.toml`, striktes `SourceLinter`/`NoInlineSuppressionRule`-Totalverbot über `src/qb_cubie/` **und** ganz `tests/` exkl. `.arenas/`): `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py`; ergänzende Direkt-Prüfer: `.venv/bin/ruff check src/`, `.venv/bin/pylint src/qb_cubie`, `MYPYPATH=src .venv/bin/mypy --warn-unreachable --check-untyped-defs --warn-unused-ignores src/qb_cubie`<br/>3. Aktive Stil-Gates: `.venv/bin/python -m pytest -q tests/test_styleguide.py`<br/>4. **Beobachtender Doku-Check** (*Diagnose-statt-Edit-Regel*): `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` *(Doku-Diagnosen nur als Handoff-Backlog protokollieren, `docs/` nicht anfassen!)*<br/>5. Schreibgrenze: `git diff --name-only` (`tests/**/*.py=0`, `docs=0`) |
| **`GREEN_AUDIT`**<br/>[`NODE_GREEN_AUDIT.md`](../tgd/NODE_GREEN_AUDIT.md) | Betroffene `tests/**/*.py` *(nur bei `CONFIRMED`)* + Abschluss-Sektion in `tests/GREEN_AUDIT.md` | `src/`, `docs/` *(bei `REFUTED`: auch `tests/**/*.py` = 0!)* | 1. `AUDIT-REPRO`: Betroffene Tests (+ ggf. Subprozess-Isolations-Probe mit `sys.meta_path`-Blocker) ohne Edits reproduzieren<br/>2. `AUDIT-FIX` *(nur bei `CONFIRMED`, 0 Assertion-Edits bevorzugen)*: `.venv/bin/python -m pytest -q <betroffene_tests>` (Zielsignal: `PASSED`) + `.venv/bin/ruff check <tests>` + `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores <tests>`<br/>3. `AUDIT-CLOSE`: `Status: RESOLVED` ($\to$ `LIVING_DOCS`) oder `Status: REFUTED` ($\to$ `PHASE_GREEN`) in `tests/GREEN_AUDIT.md` + `git diff --name-only` (`src=0`, `docs=0`) |
| **`LIVING_DOCS`**<br/>[`NODE_LIVING_DOCS.md`](../tgd/NODE_LIVING_DOCS.md) | Ausschließlich `docs/**/*.md`, `README.md`, `KNOWN_ISSUES.md`, `CHANGELOG.md` | **Ausnahmefrei** `src/` und `tests/` *(inkl. `tests/GREEN_AUDIT.md`, Beschluss E5a)* | 1. Sync je Zielpfad/Ordner (2×, 2. Lauf idempotent `Updated 0 file(s)`): `qb-cubie docframe update <pfad>`<br/>2. Gezielte Service-CLI-Checks: `qb-cubie docframe check <pfad> --format text` & `qb-cubie docensurance check <pfad> --format text`<br/>3. Vollständige Doku-Gates: `.venv/bin/python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`<br/>4. Schreibgrenze: `git status -s` (`src=0`, `tests=0`) |

> [!NOTE]
> **CLI-Aufruf im lokalen `.venv`:** Falls `qb-cubie` nicht direkt im `PATH` liegt, entspricht `.venv/bin/python -m qb_cubie <subcommand>` exakt dem installierten `qb-cubie <subcommand>` (Exit-Codes: `0` = OK, `1` = Prüffehlschlag, `2` = `STATE-GUARD`/I/O-Fehler).

### `qb-cubie`-spezifische Fixture-Hygiene in `PHASE_RED` (Konkretisierung von F1–F3)

* **F1 (`DocFrame`-Preset-Parität):** Vor dem Bau neuer Workspace-Fixtures die Referenz-Fixture `_seed_synced_docframe_workspace` in `tests/tests_core/tests_service_core/test_rules_and_docframe.py` prüfen. Nutzt eine Fixture `CUBIE_DOC_FRAME_1`, rendert `HEADER_QUICK_NAV` statische Links auf `GUIDE_Quality-Assurance.md` und `GUIDE_DocEnsurance.md` — diese Zieldateien müssen im Test-Workspace existieren, oder es wird bewusst das selbstgenügsame Preset `CUBIE_DOC_FRAME_2` genutzt. Gegen Bestandscode (`DocFrame.update()` / `DocFrame.check()`) vor dem Freeze einmal trockenlaufen lassen.
* **F2 (SSOT-Konstanten-Import gegen `BUG-007`):** Normtexte, Exclude-Listen und Preset-IDs direkt importieren — z. B. `EPISTEMIC_NOTICE_TEXT` aus `qb_cubie.core.services.doc_frame.presets` oder `DOC_EXCLUDES` aus `tests.test_doc_ensurance` — statt mehrzeilige Prosa in Tests zu duplizieren.
* **F3 (Statische Test-Hygiene):** `.venv/bin/ruff check` und `MYPYPATH=src .venv/bin/mypy --warn-unused-ignores` zwingend vor dem Freeze-Commit auf allen neuen/geänderten Testdateien ausführen. Darüber hinaus erzwingt `.venv/bin/python -m pytest -q -o addopts= tests/test_lint.py` das strikte Inline-Suppression-Totalverbot (`SourceLinter`/`NoInlineSuppressionRule`) über `src/qb_cubie/` **und** ganz `tests/` (exkl. `.arenas/`) sowie das `AstLinter`-Profil (`Ruff` mit `E4, E7, E9, F, BLE001, S102, B010` + zentralen `SRC_RUFF_WAIVER_SPECS`, `Pylint`, `MyPy --warn-unused-ignores` + `[tool.mypy.overrides]` aus `pyproject.toml`) für `src/qb_cubie/` und Top-Level-Tests `tests/test_*.py`.

### `PHASE_RED`-Importmuster für noch nicht existierende `src/`-Symbole (`F3`-kompatibel ohne `# type: ignore`)

Werden in `PHASE_RED` Verträge für neue Module, Klassen oder Parameter geschrieben, die erst in `PHASE_GREEN` unter `src/` entstehen, führt ein statischer Top-Level-Import (`from qb_cubie.core.new_mod import NewSymbol`) in eine Doppel-Falle: Entweder bricht `pytest` schon bei der Collection mit `ImportError` ab, oder es werden `# type: ignore[import-not-found]` / `# type: ignore[attr-defined]` gesetzt, die gegen `NoInlineSuppressionRule` verstoßen und nach `PHASE_GREEN` unter `mypy --warn-unused-ignores` als tote Suppressions brechen.

Statt `# type: ignore` werden noch nicht existierende Symbole in `PHASE_RED` sauber über eine kleine dynamische Loader-Hilfsfunktion mit **`importlib.import_module` + `getattr` / `inspect.signature`** (oder bei Paketierungs-/Lazy-Import-Verträgen über eine isolierte **Subprozess-Probe** `subprocess.run([sys.executable, "-c", ...])`) aufgelöst:

```python
import importlib
import inspect
from typing import Any


def _load_symbol(module_name: str, symbol_name: str) -> Any:
    module = importlib.import_module(module_name)
    if not hasattr(module, symbol_name):
        raise AssertionError(f"Expected symbol '{symbol_name}' in '{module_name}'.")
    return getattr(module, symbol_name)


ebt_cls = _load_symbol("qb_cubie", "EBT")
params = tuple(inspect.signature(ebt_cls.__init__).parameters)
try:
    _load_symbol("qb_cubie", "NotYetImplementedSymbol")
except AssertionError as exc:
    print(f"Found EBT (params={len(params)}) | RED-Signal: {exc}")
```

<details>
<summary>Ergebnis</summary>

```text
Found EBT (params=12) | RED-Signal: Expected symbol 'NotYetImplementedSymbol' in 'qb_cubie'.
```
</details>

* **Wirkung in `PHASE_RED`:** `pytest` sammelt alle Testfälle sauber ein, `ruff check` und `mypy --warn-unused-ignores` bestehen ohne eine einzige Inline-Suppression, und jeder Vertrag scheitert deterministisch zur Laufzeit mit einem klaren `AssertionError` / `ModuleNotFoundError`.
* **Wirkung in `PHASE_GREEN`:** Sobald `src/` das Symbol bzw. die Signatur bereitstellt, läuft derselbe Test ohne Anpassung und ohne zurückbleibende tote `# type: ignore`-Kommentare grün.

### Neue zentrale `LintWaiver` in `PHASE_GREEN` (Eskalation über `NODE_GREEN_AUDIT`)

Da Inline-Suppressions (`# noqa`, `# type: ignore`, `# pylint: disable`, `# pyright: ignore`) durch `NoInlineSuppressionRule` in `src/qb_cubie/` und ganz `tests/` (exkl. `.arenas/`) strikt verboten sind, werden legitime Ausnahmen ausschließlich zentral über symbolbezogene `LintWaiver`s (`SRC_RUFF_WAIVER_SPECS` in `tests/test_lint.py`, siehe [Linter-Handbuch](../core/GUIDE_Linter.md#5-zentrale-symbolbezogene-ausnahmen-mit-lintwaiver)) bzw. zentrale `[[tool.mypy.overrides]]` in `pyproject.toml` gepflegt. Weil `tests/test_lint.py` während `PHASE_GREEN` unter Test-Freeze steht (`tests/**/*.py = 0` Diff), darf in `PHASE_GREEN` weder eine Inline-Suppression gesetzt noch `SRC_RUFF_WAIVER_SPECS` direkt bearbeitet werden: Ist eine neue zentrale Ausnahme strukturell unvermeidbar (z. B. echte `BLE001`-Prozess- oder Prädikat-Grenze), eskaliert `PHASE_GREEN` sauber über `tests/GREEN_AUDIT.md` (`NODE_GREEN_AUDIT`) mit konkretem `LintWaiver`-Vorschlag (`path`, `rule_id`, `symbol`, `tool`, `reason`) und Begründung; erst nach unabhängiger Bestätigung (`CONFIRMED`) ergänzt `GREEN_AUDIT` den Eintrag in `tests/test_lint.py`.

---

## 2. Plattformunabhängiges Minimal-Run-Dokument (`RUN-*.md` — SSOT-Verweis)

Arbeitsaufträge für einzelne Durchläufe heißen **`RUN-*.md`** (z. B. `RUN-01_PHASE_RED.md`) und liegen im entkoppelten Lauf-Ordner `docs/misc/runs/<run-id>/`. Da dieser Ordner über `DOC_EXCLUDES` von den globalen Doku-Gates entkoppelt ist, bleibt sämtliche Struktur in einem `RUN-*.md` bewusst **schlank und optional** — nutzbar für Menschen ebenso wie für beliebige externe Agenten ohne Plattform-Abhängigkeit.

* **Kanonische SSOT (Anatomie, SRP-Zuschnitt & Kopiervorlagen):** Aufbau, zweistufige Referenzlisten (`Must-Read` vs. `On-Demand`), Ticket-Zuschnitt (iterative & geschichtete TGD-Zyklen) sowie die drei kompakten Kopiervorlagen (**Typ A–C**) sind zentral in [`DEV-GUIDE: RUN-Dokumente & iterative/geschichtete TGD-Zyklen`](./DEV-GUIDE_Run-Documents.md) gepflegt, um Doppelpflege zu vermeiden.
* **Optionaler Provenance-Rahmen in `qb-cubie`:** Soll ein Run-Dokument formal protokolliert oder später ins Archiv (`docs/misc/lake/`) übernommen werden, kann optional der leichtgewichtige Provenance-Rahmen **`CUBIE_DOC_FRAME_2`** verwendet werden.
* **Referenzen im Körper & optionale `foot`-Zone:** Relevante Eingabe-Dateien dürfen gezielt direkt im Dokumentenkörper genannt werden. Eine optionale `foot`-Zone bündelt verwandte Referenzen als **Standard-Markdown-Links** (keine werkzeugspezifische `@`-Syntax in `DocFrame`-Zonen).

### Anti-Drift- & Freigabe-Regeln (Kurzfassung)
1. **Kein doppelter `## Auftrag`-Fußblock (`PM7`):** Die maßgebliche Knoten-ID samt Verweis auf das Knoten-Handbuch steht einmalig im Kopfbereich.
2. **Consent-by-Exception statt Bürokratie:** Offene Entscheidungspunkte (`E1..En`) aus `HYPOTHESIS` tragen dort eine eindeutig markierte Standard-Empfehlung; im Folge-Run genügt **`EMPFEHLUNGEN: ALLE`** plus eventuelle konkrete Abweichungen (ein ungebundenes `"ok."` führt im Pre-Flight zur Rückfrage).
3. **Pre-Flight-Stopp bei Widerspruch:** Widerspricht `## 1. Ziel` dem angegebenen `Knoten-Handbuch` oder fehlen bei offenen Alternativen eindeutige Freigaben, stoppt der Lauf vor der ersten Dateiänderung.
4. **Werkzeugneutralität:** Im kanonischen Format und in `DocFrame`-Zonen werden ausschließlich Standard-Markdown-Links verwendet.
5. **Leichtgewichtige *Verifiability* (`H-D1` & `H-D3`):**
   * **1 Knoten = 1 Commit (`H-D1`):** Jeder produktive Knoten-Übergang (`test:` für `PHASE_RED`, `feat:`/`fix:` für `PHASE_GREEN`, `docs:` für `LIVING_DOCS`) wird als eigener, schreibgrenzen-reiner Commit abgelegt (kein Squash über Phasengrenzen), damit Phasenreinheit auch ohne externe Session-Telemetrie per `git diff --name-only` falsifizierbar bleibt.
   * **Kompakter Entscheidungsblock (*Decision Record*, `H-D3`):** Vorgelagerte Scope-Entscheidungen, verworfene Alternativen oder Kontext-Transfers als kurzen 5–10-Zeilen-Block direkt im `RUN-*.md` oder Commit-Body festhalten statt in ephemeren Transfer-Dateien außerhalb von Git.

---

## 3. Ablage- & 3-Zustands-Artefakt-Lebenszyklus (`E2`, `E4`, `E5a`)

Die folgende Matrix bildet den universellen 3-Zustands-Lebenszyklus aus [`docs/tgd/README.md`](../tgd/README.md#43-allgemeiner-3-zustands-lebenszyklus-temporärer-artefakte) auf die konkreten Pfade und Gates von `qb-cubie` ab:

| Artefakt-Typ | Zustand 1: **Aktiv** (während des Laufs) | `DocFrame` / `DocEnsurance` | Zustand 2: **Nach Zyklus-Abschluss** | Konkrete `qb-cubie`-Hygiene-Regel |
| :--- | :--- | :--- | :--- | :--- |
| **`RUN-*.md`** *(Minimal-Runs)* | **`docs/misc/runs/<run-id>/`** | Über `docs/misc/runs` in `tests/test_doc_ensurance.py::DOC_EXCLUDES` vollständig entkoppelt (gilt per SSOT-Import auch für `tests/test_doc_frame.py`); **`CUBIE_DOC_FRAME_2` rein optional** | **Bereinigen** (löschen — Git bewahrt Historie) oder bei Studien nach `docs/misc/lake/<run-id>/` verschieben | Folge-Run `RUN-(n+1).md` niemals im Commit von Schritt `n` mitcommitten. |
| **`ANALYSIS*.md` & `HYPOTHESIS*.md`** | Im Lauf-Ordner `docs/misc/runs/<run-id>/` *(oder temporär im Zielordner `docs/<bereich>/`)* im **`CUBIE_DOC_FRAME_2`**-Format ([Leitfaden](./DEV-GUIDE_Agent-Reports.md)) | Immer explizite Einzelprüfung via `qb-cubie docframe check <pfad>` und `qb-cubie docensurance check <pfad>` (auch bei Ablage in `DOC_EXCLUDES`!) | **Archivwürdig** (Grundsatz-/Architekturwert) $\to$ verschieben nach **`docs/misc/lake/`** mit sprechendem Namen (z. B. `ANALYSIS_SERVICE-CORE.md`, `HYPOTHESIS_TGD-NODES.md`). **Reiner Bug-Sprint** $\to$ entfernen. | Keine dauerhafte Konkurrenz zu langlebigen `GUIDE_*.md`-Handbüchern in Produktordnern. |
| **`AGENT_REPORT*.md` & `TGD_*.md`** | Im Lauf-Ordner `docs/misc/runs/<run-id>/` (z. B. bei Single-Shot-TGD) | Entkoppelt (optional `CUBIE_DOC_FRAME_2`-Check) | Nach Verifikation und Übernahme relevanter Punkte in `KNOWN_ISSUES.md` / `GUIDE_*.md` **löschen** (oder bei Studien nach `docs/misc/lake/`) | Keine dauerhaften Einzelberichte im Repository-Root liegen lassen. |
| **`tests/GREEN_AUDIT.md`** | Exakt **`tests/GREEN_AUDIT.md`** (`tests` ist in `tests/test_doc_ensurance.py::DOC_EXCLUDES`) | Bewusst nicht von `DocFrame` geprüft (leichtgewichtiges Eskalationsprotokoll) | **Bei `Status: REFUTED`:** Muss als Pflicht-Eingabe für `NODE_PHASE_GREEN` bestehen bleiben (bei erneutem Audit datierten Abschnitt anhängen).<br/>**Bei `Status: RESOLVED` + grünem `NODE_LIVING_DOCS`:** Nach `docs/misc/lake/GREEN_AUDIT_<run-id>.md` archivieren (z. B. `GREEN_AUDIT_SERVICE-CORE-Z2.md`) oder entfernen. | **Single-Active-Signal-Invariante (`E5a`):** `tests/GREEN_AUDIT.md` existiert nur bei aktivem bzw. `REFUTED`-Audit; `NODE_LIVING_DOCS` behält die ausnahmefreie Schreibgrenze (`src=0`, `tests=0`) und meldet eine abgeschlossene Datei als nachgelagerte Abschluss-Hygiene. |

> [!NOTE]
> **Aktiver Betriebsstand & geplante Weiterentwicklung (`E2`, `E4`, `E5a`, `foot`-Zone):**
> * **`DOC_EXCLUDES` (`E4` — aktiv):** `docs/misc/runs` ist in `tests/test_doc_ensurance.py::DOC_EXCLUDES` eingetragen und wird über direkten SSOT-Import automatisch auch von `tests/test_doc_frame.py` übernommen.
> * **`DocFrame`-Footer (`E2` — unverändert):** `src/qb_cubie/core/services/doc_frame/presets.py` (`CONTEXT_ROUTER`) bleibt unverändert; `docs/tgd/README.md` ist direkt über [`docs/GUIDE_TGD.md`](../GUIDE_TGD.md), [`docs/README.md`](../README.md) und [`docs/dev/README.md`](./README.md) verlinkt.
> * **`Single-Active-Signal`-Hygiene (`E5a` — aktiv):** Abgeschlossene `tests/GREEN_AUDIT.md`-Protokolle werden nach grünem `NODE_LIVING_DOCS` nach `docs/misc/lake/GREEN_AUDIT_<run-id>.md` archiviert (historischer Erstbeleg: [`GREEN_AUDIT_SERVICE-CORE-Z2.md`](../misc/lake/GREEN_AUDIT_SERVICE-CORE-Z2.md)).
> * **Konfigurierbare `foot`-Zone-Prüfung & direkte Regelübergabe (`tests/test_doc_frame.py` — aktiv):** `CUBIE_DOC_FRAME_2` und `CUBIE_DOC_FRAME_3` setzen `optional_foot=True` (`mode="auto"|"manual"`), bewahren kuratierte eigene Markdown-Footer bei `DocFrame.update()` und erlauben das Auslassen der `foot`-Zone ohne `DOCFRAME-MISSING` (sofern `DocFrameMissing(require_foot=True)` nicht gesetzt ist). Über `DocFrameRuleSet`, `FrameRuleProfile` und `DocFrameFootLinks` (`DOCFRAME-FOOT-LINKS`) bleibt die Link-Liste in der `foot`-Zone für `CUBIE_DOC_FRAME_1` strikt (`severity="error"`, `mode="manual"` per `STATE-GUARD` verboten) und für `CUBIE_DOC_FRAME_2`/`CUBIE_DOC_FRAME_3` auf `severity="warning"` abgeschwächt (wobei `FrameRuleProfile` `DocFrameOutdated.allow_empty_foot=True` automatisch setzt). `DocFrame.check(rules=...)` und `DocEnsurance(rules=...)` akzeptieren `DocFrameRuleSet` bzw. `DocRuleSet` direkt als Einzelinstanz ohne 1-Tupel-Wrapper; vorhandene Links in der `foot`-Zone werden weiterhin durch `DocFrameBrokenRoute` (`error`) validiert.

---

## 4. Prozess-Mutanten-Referenz (`PM1`–`PM8`)

Alle acht in der TGD-Analyse identifizierten Prozess-Mutanten sind in `qb-cubie` exakt einem Knoten-Handbuch und einem deterministischen Prüf-Gate zugeordnet:

| ID | Prozess-Mutant (Fehlverhalten) | Abfangendes Handbuch | Konkretes `qb-cubie`-Prüf-Gate |
| :-: | :--- | :--- | :--- |
| **PM1** | **Stilles Test-Hacking in `PHASE_GREEN`** (Assertion schwächen oder `@pytest.mark.skip`) | [`NODE_PHASE_GREEN.md`](../tgd/NODE_PHASE_GREEN.md) | `git diff --name-only` weist **`0` Dateien** unter `tests/**/*.py` aus (einzige erlaubte Datei unter `tests/`: `tests/GREEN_AUDIT.md`). |
| **PM2** | **Blindes Abnicken eines `GREEN_AUDIT`** (*Confirmation Bias*, unnötige Assertion-Edits) | [`NODE_GREEN_AUDIT.md`](../tgd/NODE_GREEN_AUDIT.md) | Frischer Kontext (Kontext-Reset) + eigenständige `AUDIT-REPRO`-Reproduktion (inkl. Subprozess-`sys.meta_path`-Probe bei Isolationstests) + Minimal-Invasivität (`0` Assertion-Edits bevorzugen) + explizites Urteil `RESOLVED`/`REFUTED` in `tests/GREEN_AUDIT.md`. |
| **PM3** | **`docs/`-Schreibbruch in `PHASE_GREEN`** (Repo-weiter `docframe update`-Massendiff in Green) | [`NODE_PHASE_GREEN.md`](../tgd/NODE_PHASE_GREEN.md) | Verbindliche Diagnose-statt-Edit-Regel: `tests/test_doc_frame.py` & `tests/test_doc_ensurance.py` nur diagnostisch ausführen; `git diff --name-only` zeigt **`0` Dateien** unter `docs/`; Doku-Diagnosen nur als Handoff-Liste. |
| **PM4** | **Übernahme veralteter `HYPOTHESIS`-Signaturen in `LIVING_DOCS`** (Plan-vs.-Code-Drift) | [`NODE_LIVING_DOCS.md`](../tgd/NODE_LIVING_DOCS.md) | `Code-as-Source-of-Truth`-Abgleich gegen `src/` + reales Ausführen aller Doku-Beispiele über `qb-cubie docensurance check` / `pytest tests/test_doc_ensurance.py`. |
| **PM5** | **Unbemerkte Working-Tree-Altlast & Pre-Draft-Vermischung** (fremde Edits oder `RUN-(n+1)` im Commit) | [`docs/tgd/README.md`](../tgd/README.md) & alle `NODE_*.md` | Pflicht-Pre-Flight `git status --short` mit 3-Klassen-Triage (Hard-Stop bei Klasse 3; Klasse-2-Folge-Runs strikt unstaged) + Abschluss-Check `git status -s`. |
| **PM6** | **Unterdeckte synthetische Fixture & Prosa-Duplikat in `PHASE_RED`** (`CUBIE_DOC_FRAME_1`-Falle, `BUG-007`) | [`NODE_PHASE_RED.md`](../tgd/NODE_PHASE_RED.md) | Fixture-Hygiene **F1** (Referenz-Fixture + Preset-Dry-Run vor Freeze), **F2** (SSOT-Import `EPISTEMIC_NOTICE_TEXT`/`DOC_EXCLUDES`) und **F3** (`ruff` + `MYPYPATH=src mypy --warn-unused-ignores` vor Freeze). |
| **PM7** | **Copy-Paste-Ziel-Drift & mehrdeutige Freigabe (`Ok.`) im Run-Dokument** | [`docs/tgd/README.md`](../tgd/README.md) & alle `NODE_*.md` | Plattformunabhängiges Minimal-Run-Dokument (`RUN-*.md`) ohne doppelten `Auftrag`-Fußblock, eindeutiges `Consent-by-Exception` (`EMPFEHLUNGEN: ALLE` + explizite Abweichungen) und Pre-Flight-Konsistenzcheck `Knoten-Handbuch` $\leftrightarrow$ `## 1. Ziel`. |
| **PM8** | **Stille Stil-Drift bei Stil-Gates** (`test_function_size` / `test_module_size`) | [`NODE_PHASE_GREEN.md`](../tgd/NODE_PHASE_GREEN.md) | Regulär aktives Gate `.venv/bin/python -m pytest -q tests/test_styleguide.py` (`FUNCTION_LIMIT = 20`, `MODULE_LIMIT = 500`, einzeilige Docstrings); bei künftig pausierten Gates greift das Zwei-Stufen-Gate-Modell aus `NODE_PHASE_GREEN.md`. |

<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="foot" -->

---

---

<div align="center">

![Cubie](../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../GUIDE_Quick-Start-on-Windows.md)  
[↦ | Test-Guided Development (TGD) | ↤](../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../README.md)  
[↦ | Core-Dokumentation | ↤](../core/README.md)  
[↦ | Core-Internals | ↤](./core/README.md)  
[↦ | Hintergrund & Essays | ↤](../misc/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | DEV-GUIDE: Berichte, Analysen & Audits (`CUBIE_DOC_FRAME_2`) | ↤](./DEV-GUIDE_Agent-Reports.md)  
[↦ | DEV-GUIDE: `CUBIE_DOC_FRAME_*`-Konventionen für Agenten | ↤](./DEV-GUIDE_DocFrame-Conventions.md)  
[↦ | DEV-GUIDE: Next Steps – `services`-Zweig, Sprint-Aufarbeitung und Audit-Fixes | ↤](./DEV-GUIDE_Next-Steps.md)  
[↦ | DEV-GUIDE: Release-Vorbereitung und sauberer Release | ↤](./DEV-GUIDE_Release-Preparation.md)  
[↦ | DEV-GUIDE: `RUN`-Dokumente & iterative/geschichtete TGD-Zyklen | ↤](./DEV-GUIDE_Run-Documents.md)  
[↦ | DEV-GUIDE: Service-Architektur & strikte Service-Isolation | ↤](./DEV-GUIDE_Services.md)  
[↦ | DEV-GUIDE: TGD-Workflow-Profil für `qb-cubie` | ↤](./DEV-GUIDE_TGD-Workflow.md)  
[↦ | DEV-GUIDE: Bugs dokumentieren (`KNOWN_ISSUES.md`) | ↤](./DEV-GUIDE_Write-down-the-bugs.md)  
[↦ | Styleguide | ↤](./Style-Guide.md)  

</div>
<!-- /qb:frame -->