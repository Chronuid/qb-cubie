<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothesen: `RUN-1` — `RBT.tags` Typ-Harmonisierung mit `EBT.tags`

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 03. Dezember 2026, ~00:50 (CET)
- **Synthesebasis:** `../../../../../tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/misc/runs/ask_the_docs_feedback/RUN-1.md`, `docs/misc/runs/ask_the_docs_feedback/RUN-3.md`, `docs/misc/runs/RUN-001.md`, `src/qb_cubie/core/rbt.py`, `src/qb_cubie/core/ebt.py`, `src/qb_cubie/core/reporter.py`, `src/qb_cubie/core/protocols.py`, `src/qb_cubie/core/__init__.py`, `src/qb_cubie/__init__.py`, `src/qb_cubie/core/service_core/guards.py`, `tests/tests_core/test_rbt_reporter.py`, `tests/tests_core/test_headless_reviewer.py`, `tests/tests_core/test_human_reviewer_fresh_decision.py`, `tests/tests_core/tests_ebt/test_ebt_typing.py`, `tests/tests_core/tests_ebt/test_ebt_state_validation.py`, `tests/tests_meta/test_gate_2.py`, `tests/tests_meta/test_gate_3.py`, `tests/test_styleguide.py`, `docs/core/GUIDE_Contract-Semantics.md`, `docs/core/GUIDE_RBT-Usage-Pattern.md`, `docs/dev/core/DEV-GUIDE_1-1_RBT-Classes.md`, `docs/dev/core/DEV-GUIDE_2-1_EBT-Class.md`
- **Stand:** qb-cubie (`v0.1.4`, Branch `main`, Commit `cd676375`)
- **Git-Log:** `cd676375` ("Tried to prepare a new RUN-001")

---

```text
commit cd67637545cda5360bff9748e8dbe44fef5569ed (HEAD -> main)
Author: Chronuid <Dominickwirzba@gmail.com>
Date:   Thu Dec 3 00:44:52 2026 +0100

    Tried to prepare a new RUN-001

Knoten-Modus: Modus A — Pre-Red-Entwurf (NODE_HYPOTHESIS vor NODE_PHASE_RED)
Run-Auftrag:  docs/misc/runs/ask_the_docs_feedback/RUN-1.md (Vektor 1 aus RUN-001.md)
Schreibgrenze: Ausschließlich docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-1.md
               (0 Änderungen an src/, tests/ und produktiven docs/).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

**Scope & Modus:** Rein konzeptioneller **Modus-A-Entwurf (`Pre-Red`)** gemäß [`NODE_HYPOTHESIS.md`](../../../../../tgd/NODE_HYPOTHESIS.md) für [`RUN-1.md`](RUN-1.md) (Vektor 1: `RBT.tags`-Typ-Harmonisierung mit `EBT.tags`). Produktivcode (`../../../../../../src`), Tests (`tests/`) und bestehende Handbücher blieben unverändert (`0` Diff).

**Fünf Kernbefunde & Standard-Empfehlungen (`EMPFEHLUNGEN: ALLE`):**

1. **`[ABWEICHUNG]` Dreifache Ist-Asymmetrie zwischen `EBT.tags` und `RBT.tags`:** `EBT.__init__` (`ebt.py:110,114`) hat einen untypisierten `tags=None`-Parameter ohne `STATE-GUARD` (`self.tags = tags`), während `RBT.__init__` (`rbt.py:37,44`) statisch zu eng auf `Optional[list[str]] = None` typisiert ist und über `self.tags = tags or []` sogar ein explizites leeres Dictionary `tags={}` stillschweigend in `[]` umwandelt.
2. **`[BLOCKER-PRÄVENTION]` Harte Stil-Gate-Engpässe in `../../../../../../src/qb_cubie/core/ebt.py`:** `ebt.py` steht aktuell bei exakt **`777` Zeilen** (`MODULE_LIMIT = 777` in `tests/test_styleguide.py:10`), und `EBT.__init__` steht bei exakt **`12` Body-Zeilen** (`FUNCTION_LIMIT = 12` in `tests/test_styleguide.py:9`). Die gesamte Tag-Validierung und Typ-Definition muss daher als SSOT in `../../../../../../src/qb_cubie/core/protocols.py` (`342` Zeilen) liegen; in `ebt.py` muss der Importblock (`ebt.py:17-30`) kompaktiert werden, damit `_arrange()`-Revalidierung ohne Stil-Gate-Bruch möglich bleibt.
3. **Empfohlenes Makro-Konzept (Konzept B):** Zentraler kovarianter Typ-Alias `TagMetadata: TypeAlias = Mapping[str, Any] | Sequence[str] | None` + `validate_tags(value: Any, field: str)` in `protocols.py` (Re-Export von `TagMetadata` in `qb_cubie.core` und `qb_cubie`), symmetrischer `STATE-GUARD` in `__init__` und `_arrange()` von `EBT` und `RBT`, konkrete Kopie-Normalisierung (`None -> None`, `Mapping -> dict(...)`, `Sequence -> list(...)`) sowie optionales Feld `ReviewData.tags` mit deterministischer Ausgabe in `PytestReporter._generate_review_report()`.
4. **Strikte `RUN-3`- und Rückwärtskompatibilitäts-Grenze:** `Reviewer.review(target, check) -> ReviewData`, `RBT.run() -> None`, `JsonReporter`, Objektidentität (`reporter.results[0] is result`) und `ReviewData.report` bleiben vollständig unangetastet. Bestehende `RBT`-/`EBT`-Aufrufe ohne `tags` verhalten sich zu 100 % unverändert.
5. **`[HINWEIS]` Gate-Kollisionsprobe zu `set` in `test_gate_3.py`:** `tests/tests_meta/test_gate_3.py:162` empfiehlt im CST-Diagnosetext aktuell `tags={'meta:negative-invariant'}` (Set-Literal), führt `EBT(...)` damit jedoch nicht zur Laufzeit aus. `RUN-1` bleibt vollständig grün; die Empfehlung in `NoLonelyNegationRule` ist als Folge-Abgleich für `RUN-4` vorgemerkt.

---

## 1. Empirische Ist-Vermessung ($Q_{\text{Ist}}$ vs. $Q_{\text{Soll}}$)

### 1.1 Vermessener Ist-Zustand im Quellcode ($Q_{\text{Ist}}$)

| Datei & Symbol | Zeilen / Größe | Realer Ist-Befund ($Q_{\text{Ist}}$) | Befund-Typ |
| :--- | :--- | :--- | :--- |
| [`../../../../../../src/qb_cubie/core/rbt.py`](../../../../../../src/qb_cubie/core/rbt.py#L29-L47) (`RBT.__init__`) | `192` Zeilen gesamt; `__init__`: `7` Body-Zeilen | Signatur `tags: Optional[list[str]] = None` (`Z. 37`); Zuweisung `self.tags = tags or []` (`Z. 44`). Kein `STATE-GUARD`. Falsy `tags={}` wird stillschweigend zu `[]`; `dict[str, Any]` löst Typfehler in `MyPy` und PyCharm aus. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/rbt.py`](../../../../../../src/qb_cubie/core/rbt.py#L59-L74) (`RBT._arrange`, `_review`, `_report`) | `_arrange`: `1`, `_report`: `5` Body-Zeilen | `_arrange()` prüft `self.tags` nicht. `_report()` übergibt `self._result` unverändert an `self.reporter.report(self._result)`; `self.tags` fließt nirgends in `ReviewData` oder den Reporter ein. `run()` liefert `None`. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py#L102-L124) (`EBT.__init__`) | **`777` Zeilen** (`= MODULE_LIMIT`!); `__init__`: **`12` Body-Zeilen** (`= FUNCTION_LIMIT`!) | Signatur `tags=None` (`Z. 110`, implizit `Any` — keinerlei statische Typprüfung); Zuweisung `self.tags = tags` (`Z. 114`). Kein `STATE-GUARD`, keine Kopie, `None` bleibt `None`. | `[ABWEICHUNG]` / `[RISIKO]` |
| [`../../../../../../src/qb_cubie/core/ebt.py`](../../../../../../src/qb_cubie/core/ebt.py#L205-L215) (`EBT._arrange`) | `8` Body-Zeilen | Revalidiert `max_workers`, `expect`, `pre`/`post`, `exception_contract` und `fs` vor jedem Lauf, jedoch nicht `self.tags`. | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/protocols.py`](../../../../../../src/qb_cubie/core/protocols.py#L12-L24) (`ReviewData`, `Reviewer`) | `342` Zeilen gesamt | `ReviewData(passed: bool, report: Dict[str, Any] = field(default_factory=dict))` kennt kein `tags`-Feld. `Reviewer.review(target: Optional[str], check: str) -> ReviewData` ist stabiles DI-Protokoll. | `[HINWEIS]` |
| [`../../../../../../src/qb_cubie/core/protocols.py`](../../../../../../src/qb_cubie/core/protocols.py#L131-L142) (`Quantor`, `StateInput`, `validate_bool_expect`) | `Z. 131–142` | Etabliertes SSOT-Muster für zentrale Core-Typaliase und `STATE-GUARD`-Validatoren (`value: Any, field: str` $\to$ `TypeError("STATE-GUARD: ...")`, kompatibel mit `mypy --warn-unreachable`). | `[BELEG]` |
| [`../../../../../../src/qb_cubie/core/reporter.py`](../../../../../../src/qb_cubie/core/reporter.py#L45-L87) (`PytestReporter`) | `415` Zeilen gesamt; `_generate_review_report`: `3` Body-Zeilen | Formatiert fehlgeschlagene `ReviewData` ausschließlich als `"\n--- Report ---"` + `- {key}: {value}` aus `result.report`; keinerlei Tag-Darstellung. `JsonReporter` (`Z. 267–415`) unterstützt nur `RunTrace \| ServiceReportProtocol` (Out-of-Scope: `RUN-3`). | `[ABWEICHUNG]` |
| [`../../../../../../src/qb_cubie/core/__init__.py`](../../../../../../src/qb_cubie/core/__init__.py#L1-L59) & [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py#L1-L56) | `59` / `56` Zeilen | Exportieren `WorldState`, `UNSPECIFIED`, `ExceptionExpectation`, `EBT`, `rbt`, `protocols`, `reporter`, jedoch noch keinen zentralen Tag-Typalias. | `[HINWEIS]` |
| Bestehende Tests (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`) | `291` / `228` / `139` Zeilen | Prüfen strikt `rbt._result is result` (`test_rbt_reporter.py:54`), `reporter.results[0] is result` und exakte `result.report`-Gleichheit (`Z. 78–80`), sowie `test._result == ReviewData(True)` (`test_headless_reviewer.py:208`, `test_human_reviewer_fresh_decision.py:138`). Kein einziger bestehender Test liest `rbt.tags` oder `ebt.tags`. | `[BELEG]` |
| Meta-Gate 3 ([`../../../../../../tests/tests_meta/test_gate_3.py`](../../../../../../tests/tests_meta/test_gate_3.py#L117-L165)) | `401` Zeilen | Akzeptiert statisch im CST `set`, `list`, `tuple` und `dict` für `tags` und schlägt in der Meldung (`Z. 162`) `tags={'meta:negative-invariant'}` vor, führt jedoch keinen Laufzeit-`EBT` mit `set` aus. | `[RISIKO]` |

### 1.2 Baseline-Prüfung (lesend verifiziert)

- `git status -s`: nur `?? docs/misc/runs/ask_the_docs_feedback/` (Klasse-1/2-Laufartefakte; `../../../../../../src`, `tests/`, produktive `docs/` sauber mit `0` Diff).
- `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie`: `Success: no issues found in 56 source files` (Exit-Code `0`).

### 1.3 Soll-Zustand ($Q_{\text{Soll}}$) und explizite Scope-Grenze zu `RUN-3`

- **In-Scope (`RUN-1`):**
  1. Zentraler Typ-Alias `TagMetadata` in `protocols.py` (re-exportiert in `qb_cubie.core` und `qb_cubie`), identisch genutzt in `EBT.__init__`, `RBT.__init__` und `ReviewData`.
  2. Einheitlicher `STATE-GUARD` (`validate_tags`) in `__init__` und `_arrange()` von `EBT` und `RBT` sowie `ReviewData.__post_init__` mit konsistenter Kopie-Normalisierung (`dict[str, Any] | list[str] | None`).
  3. Konsistente Propagation und deterministische Darstellung von `tags` über `ReviewData.tags` in `PytestReporter._generate_review_report()` für alle Reviewer-Pfade (`HeadlessReviewer`, `HumanReviewer`, benutzerdefinierte/Agent-Reviewer).
  4. Vollständige Verträglichkeit mit `test_styleguide.py` (`<= 777` Zeilen, `<= 12` Body-Zeilen, einzeilige Docstrings), `ruff`, `pylint` und `mypy --warn-unreachable`.
  5. Dokumentations-Abgleich in `NODE_LIVING_DOCS`.
- **Out-of-Scope (strikt geschützt für `RUN-3` / `RUN-4`):**
  - `RBT.run()` bleibt bei Rückgabewert `None` (kein `ReviewTrace`, keine Rückgabeänderung in `RUN-1`).
  - `JsonReporter` bleibt unverändert (`RunTrace | ServiceReportProtocol`).
  - `Reviewer.review(target, check) -> ReviewData` bleibt signaturstabil.
  - `RunTrace.tags` und Built-in Meta-Gate-Regeln (`RUN-4`) bleiben unberührt.

---

## 2. Konkurrierende Makro-Konzepte (A vs. B vs. C)

| Dimension | Konzept A: Minimal-Eingriff | **Konzept B: Ausgewogene System-Lösung (EMPFOHLEN)** | Konzept C: Strenger Vollausbau |
| :--- | :--- | :--- | :--- |
| **Typ-Signatur** | Nur `RBT`: `dict[str, Any] \| list[str] \| None`; `EBT` bleibt untypisiert | Zentrales `TagMetadata: TypeAlias = Mapping[str, Any] \| Sequence[str] \| None` in `protocols.py` für `EBT`, `RBT` & `ReviewData` | `MappingProxyType` / immutable `TagContainer` + `AbstractSet[str]` + `ReviewTrace` + `RunTrace.tags` |
| **Kovarianz & Ergonomie (`MyPy`/PyCharm)** | `[RISIKO]` Scheitert bei `TypedDict`, `MappingProxyType`, `tuple[str, ...]`, `Mapping[str, str]` | Akzeptiert `dict`, `TypedDict`, `Mapping`, `list`, `tuple`, `Sequence`, `None` friktionsfrei | Hoher API-Aufwand; `MappingProxyType` bricht `deepcopy`/`pickle` (`EBT` Multiprocessing!) |
| **`STATE-GUARD`** | Keiner oder nur `isinstance(tags, (dict, list))` in `RBT` | Zentrales `validate_tags(value: Any, field: str)` in `__init__`, `_arrange()` & `ReviewData.__post_init__` | Strenge Schema-/Leerstring-Prüfung bereits im Core (kollidiert mit `TagContractRule` in `RUN-4`) |
| **Normalisierung** | `self.tags = tags` ohne Kopie; Aliasing-Risiko | `None -> None`, `Mapping -> dict(v)`, `Sequence -> list(v)` (flache Kopie, `deepcopy`/JSON-kompatibel) | Unveränderliche Wrapper (`MappingProxyType` / `tuple`) brechen `rbt.tags == ["a"]` |
| **`RBT`-Reporter-Integration** | Keine (`PytestReporter` sieht `tags` nicht) | Optionales `ReviewData.tags: TagMetadata = None` + `Tags: ...`-Zeile in `PytestReporter` (nur wenn nicht leer) | Änderung von `RBT.run()` & `JsonReporter` (`[BLOCKER]`: verletzt `RUN-3`-Grenze!) |
| **`Style-Guide`-Verträglichkeit** | Einfach, löst aber Kernproblem nicht | Sauber (`protocols.py` SSOT + Import-Kompaktierung in `ebt.py` $\to$ `<= 777` Zeilen) | Hoher Umbauaufwand in `ebt.py`, `rbt.py`, `reporter.py` |
| **Urteil** | Verworfen (lässt `EBT`-Asymmetrie, `STATE-GUARD` & Reporter-Lücke offen) | **Standard-Empfehlung** | Verworfen (Scope-Bruch zu `RUN-3`/`RUN-4` & `deepcopy`-Bruch) |

---

## 3. Falsifizierbare Kernhypothesen (`H1`–`H4`)

### Hypothese H1 — Kovarianter SSOT-Typalias `TagMetadata` für `EBT`, `RBT` und `ReviewData`

- **Beobachteter Ist-Befund:** `EBT.__init__` (`ebt.py:110`) lässt `tags=None` untypisiert, während `RBT.__init__` (`rbt.py:37`) `Optional[list[str]] = None` fordert. In `ask-the-docs` führt jedes `RBT(..., tags={"origin": ..., "kind": ...})` zu `MyPy`- und PyCharm-Typfehlern.
- **Hypothese & Ziel-Skizze (`Soll`):** Ein zentraler Typ-Alias in `../../../../../../src/qb_cubie/core/protocols.py` (re-exportiert in `qb_cubie.core` und `qb_cubie`):
  ```text
  TagMetadata: TypeAlias = Mapping[str, Any] | Sequence[str] | None
  ```
  angewendet auf `EBT.__init__(..., tags: TagMetadata = None)`, `RBT.__init__(..., tags: TagMetadata = None)` und `ReviewData.tags: TagMetadata = None`, akzeptiert alle praxisrelevanten Tag-Formen (`dict[str, Any]`, `dict[str, str]`, `TypedDict`, `MappingProxyType`, `list[str]`, `tuple[str, ...]`, `None`) statisch fehlerfrei in `MyPy` und PyCharm und weist typfremde Eingaben (`int`, `set[str]`, `dict[int, str]`, `list[int]`) statisch ab.
- **Gegenhypothese / Risiko:** (a) In Python gilt `str` statisch als Subtyp von `Sequence[str]`, sodass `tags="smoke"` statisch nicht von `MyPy` abgewiesen wird; (b) wenn interne Validatoren `value: TagMetadata` statt `value: Any` deklarieren, meldet `mypy --warn-unreachable` falsche Unreachable-Diagnosen auf den `STATE-GUARD`-Zweigen.
- **Objektives Falsifikationskriterium:** H1 ist widerlegt, wenn (1) `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie` irgendeine Diagnose meldet, (2) eine statische `MyPy`-Positivprobe mit `dict[str, Any]`, `TypedDict`, `MappingProxyType`, `list[str]`, `tuple[str, ...]` und `None` auf `EBT`, `RBT` und `ReviewData` scheitert, oder (3) eine statische `MyPy`-Negativprobe mit `int`, `set[str]`, `dict[int, str]` oder `list[int]` nicht von `MyPy` beanstandet wird.

### Hypothese H2 — Einheitlicher Laufzeit-`STATE-GUARD` (`validate_tags`) in `__init__` und `_arrange()`

- **Beobachteter Ist-Befund:** Weder `EBT` noch `RBT` prüfen `tags` zur Laufzeit. `tags="smoke"` iteriert bei naiver `Sequence`-Behandlung zeichenweise (`['s', 'm', 'o', 'k', 'e']`), und nachträgliche Mutationen wie `case.tags = 123` oder `case.tags.append(42)` bleiben unentdeckt. Bestehende `STATE-GUARD`-Funktionen in `protocols.py` (`validate_bool_expect`) und `service_core/guards.py` (`validate_str_sequence`) werfen konsistent `TypeError("STATE-GUARD: ...")` bei Typverletzungen.
- **Hypothese & Ziel-Skizze (`Soll`):** Eine zentrale SSOT-Funktion `validate_tags(value: Any, field: str) -> dict[str, Any] | list[str] | None` in `../../../../../../src/qb_cubie/core/protocols.py` (aufgeteilt in Helper `<= 12` Body-Zeilen) erzwingt folgende harte Typgrenzen:
  ```text
  Erlaubt:
    - None                                              -> None
    - Mapping[str, Any] mit isinstance(key, str) ∀ key  -> dict(value)
    - Sequence[str] (ohne str, bytes, bytearray,
      memoryview, range) mit isinstance(item, str) ∀ it -> list(value)

  Verboten (stets TypeError("STATE-GUARD: ...") mit Feldname):
    - str, bytes, bytearray, memoryview, range
    - set, frozenset
    - Skalare & sonstige Typen (int, bool, float, Generator, object)
    - Mapping mit nicht-str-Key (meldet Feldname und Key-Typ)
    - Sequence mit nicht-str-Element (meldet Feldname, Index und Element-Typ)
  ```
  `validate_tags` wird sowohl in `EBT.__init__` / `RBT.__init__` / `ReviewData.__post_init__` (Fail-Fast bei Konstruktion) als auch in `EBT._arrange()` / `RBT._arrange()` (Revalidierung bei Neuzuweisung oder In-Place-Mutation **vor** Target- bzw. Reviewer-Ausführung) aufgerufen.
- **Gegenhypothese / Risiko:** (a) Ein bestehender Test im Repository übergibt `set[str]` oder einen anderen verbotenen Typ an `EBT`/`RBT` zur Laufzeit; (b) `test_gate_3.py:162` empfiehlt im Diagnosetext `tags={'meta:negative-invariant'}` — ein Nutzer, der diese Meldung wörtlich kopiert, liefe in den `STATE-GUARD`. *(Prüfbefund: Kein bestehender Laufzeit-Test übergibt ein `set`; `test_gate_3.py` arbeitet rein auf CST-Quelltext-Strings. Die Meldung wird als Folge-Abgleich für `RUN-4` vorgemerkt.)*
- **Objektives Falsifikationskriterium:** H2 ist widerlegt, wenn (1) einer der verbotenen Typen (`str`, `bytes`, `bytearray`, `memoryview`, `range(0)`, `range(2)`, `set`, `frozenset`, `int`, `bool`, Generator, `{1: "v"}`, `{None: "v"}`, `["ok", 1]`, `[None]`) ohne `TypeError` mit `STATE-GUARD:`-Präfix akzeptiert wird, (2) eine Post-Init-Mutation (`case.tags = "bad"` oder `case.tags.append(42)`) vor `run()` das Target (`EBT`) oder den Reviewer (`RBT`) ausführt, oder (3) ein bestehender Test aus der Bestandssuite wegen `validate_tags` bricht.

### Hypothese H3 — Symmetrische Kopie-Normalisierung ohne `tags or []`-Defekt

- **Beobachteter Ist-Befund:** `RBT.__init__` führt `self.tags = tags or []` (`rbt.py:44`) aus. Dadurch wird ein explizites `tags={}` stillschweigend in `[]` verwandelt (`AttributeError` bei `.get(...)`), und `RBT(check="x").tags` (`[]`) weicht semantisch von `EBT(target=f).tags` (`None`) ab.
- **Hypothese & Ziel-Skizze (`Soll`):** `validate_tags` normalisiert symmetrisch für `EBT`, `RBT` und `ReviewData`:
  - `None` $\to$ `None` (eindeutige Semantik „keine Tags gesetzt“),
  - `Mapping[str, Any]` $\to$ flache Kopie `dict(value)` (`tags={}` bleibt `{}` mit `type(...) is dict`),
  - `Sequence[str]` $\to$ flache Kopie `list(value)` (`tags=[]` bleibt `[]`, `tags=("a",)` wird zu `["a"]` mit `type(...) is list`).
  Die flache Kopie schützt `self.tags` gegen spätere äußere Container-Mutationen des Aufrufers und bleibt vollständig `deepcopy`- und `pickle`-fähig (für `EBT`-Snapshots und Multiprocessing) sowie direkt JSON-serialisierbar (Fundament für `RUN-3`).
- **Gegenhypothese / Risiko:** (a) Aufrufer könnten erwarten, dass `RBT("x").tags` ohne `tags`-Argument `[]` statt `None` ist (Repository-Scan zeigt `0` Zugriffe auf `.tags` in allen bestehenden Tests); (b) tiefe verschachtelte Werte in einem `dict`-Tag (`{"meta": [1, 2]}`) werden bei flacher Kopie nicht tief kopiert — dies ist gewollt, weil `tags` beliebige nicht-deepcopy-bare Metadatenwerte in `Mapping[str, Any]` tolerieren sollte und keine Voll-Snapshot-Semantik wie `WorldState` verspricht.
- **Objektives Falsifikationskriterium:** H3 ist widerlegt, wenn (1) `RBT("c").tags is not None` oder `EBT(f).tags is not None`, (2) `RBT("c", tags={}).tags` nicht `{}` vom Typ `dict` ist, (3) äußere Mutation eines nach Konstruktion übergebenen `dict`/`list` den gespeicherten `case.tags`-Container verändert, oder (4) `deepcopy(ebt.tags)` / `pickle.dumps(ebt.tags)` für Standard-Tag-Typen fehlschlägt.

### Hypothese H4 — `ReviewData.tags` & `PytestReporter`-Konsistenz ohne `RUN-3`-Eingriff

- **Beobachteter Ist-Befund:** `RBT._report()` (`rbt.py:67-73`) reicht `self._result` direkt an `self.reporter.report(self._result)` durch; `ReviewData` (`protocols.py:12-17`) enthält nur `passed` und `report`; `PytestReporter._generate_review_report()` (`reporter.py:82-86`) gibt ausschließlich `result.report` aus. Bestehende Tests sichern `rbt._result is result`, `reporter.results[0] is result`, unverändertes `result.report` und `ReviewData(True)`-Gleichheit bei untagged Läufen ab.
- **Hypothese & Ziel-Skizze (`Soll`):**
  1. `ReviewData` erhält das optionale dritte Feld `tags: TagMetadata = None` mit `self.tags = validate_tags(self.tags, "ReviewData.tags")` in `__post_init__`.
  2. In `RBT._report()` (nach der bestehenden `self._result is None`-Prüfung, noch **vor** dem `if self.reporter is not None:`-Zweig) gilt: Wenn `self.tags is not None` und `self._result.tags is None`, wird `self._result.tags = validate_tags(self.tags, "RBT.tags")` gesetzt. Ist `self.tags is None`, bleibt `self._result.tags` unberührt (100 % Gleichheit mit `ReviewData(passed, report)` in allen untagged Bestandstests!). Ist `self._result.tags` bereits explizit vom Reviewer gesetzt, bleibt der Reviewer-Wert erhalten (und wird via `validate_tags` validiert).
  3. `PytestReporter._generate_review_report(result: ReviewData)` ergänzt genau dann eine eigene Zeile `Tags: ...` direkt unter `--- Report ---`, wenn `result.tags` nicht `None` und nicht leer ist:
     ```text
     --- Report ---
     Tags: origin=core, kind=review
     - text: Prüfung fehlgeschlagen
     ```
     (bzw. bei `Sequence`: `Tags: smoke, manual`). Bei `tags=None`, `{}` oder `[]` bleibt die Ausgabe byte-identisch zum Bestand. Die eigene `Tags:`-Zeile kollidiert nicht mit einem möglichen `"tags"`-Schlüssel in `result.report`.
  4. Sämtliche Reviewer-Pfade (`HeadlessReviewer`, `HumanReviewer`, Custom-/Agent-Reviewer) bleiben ohne Protokolländerung kompatibel; `RBT.run()` liefert weiterhin `None` und `JsonReporter` bleibt unverändert (`RUN-3`-Grenze).
- **Gegenhypothese / Risiko:** (a) Wenn ein Test dieselbe `ReviewData`-Instanz in einem `StubReviewer` für zwei verschiedene `RBT`-Läufe mit unterschiedlichen `tags` wiederverwendet, würde das erste `RBT` `result.tags` einmalig setzen und der zweite Lauf es wegen Reviewer-Vorrang behalten; in der Praxis liefern alle konformen Reviewer pro `.review()`-Aufruf eine frische `ReviewData`-Instanz (analog `test_headless_reviewer.py:142` und `test_human_reviewer_fresh_decision.py:85`). (b) Eine Änderung der `PytestReporter`-Ausgabe für untagged Fehlschläge könnte bestehende Snapshot- oder `-O`-Tests (`test_rbt_reporter.py:186`) stören — ausgeschlossen, solange leere/`None`-Tags keine Zeile erzeugen.
- **Objektives Falsifikationskriterium:** H4 ist widerlegt, wenn (1) ein bestehender RBT-Test (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`, `test_offline_core.py`, `tk_contract.py`) bricht, (2) ein fehlgeschlagenes `RBT(..., tags={"origin": "core", "kind": "review"})` oder `RBT(..., tags=["smoke", "ui"])` im `PytestReporter`-Assertionstext keine deterministische `Tags:`-Zeile ausgibt, (3) ein fehlgeschlagenes untagged `RBT` (`tags=None`, `{}`, `[]`) eine leere `Tags:`-Zeile erzeugt, (4) `RBT` das `result.report`-Dictionary mutiert oder `result`-Objektidentität verletzt, oder (5) `RBT.run()` nicht mehr `None` liefert.

---

## 4. Vier-Säulen-Meta-QA (vor Test-Freeze in `NODE_PHASE_RED`)

### 4.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

| Prüfgegenstand | Drohende Subsumtionsfalle | Verbindliche Entkopplung für `NODE_PHASE_RED` |
| :--- | :--- | :--- |
| **`RBT(tags={})` vs. `tags or []`** | Ein Test, der nur `not rbt.tags` oder `len(rbt.tags) == 0` prüft, ist sowohl für `{}` als auch für das defekte `[]` wahr. | Positiv-Vertrag muss explizit `rbt.tags == {}` **und** `type(rbt.tags) is dict` (sowie `rbt.tags is None` bei Weglassen) prüfen. |
| **Kovarianz (`TagMetadata`) vs. `list`/`dict`** | Ein Test mit ausschließlich `dict[str, Any]`- und `list[str]`-Literalen deckt `TypedDict`, `MappingProxyType` und `tuple[str, ...]` nicht ab. | Eigene Positiv-Sonden für `TypedDict`, `MappingProxyType` und `tuple[str, ...]` im `MyPy`-Vertragstest und zur Laufzeit. |
| **`STATE-GUARD` vs. `Reviewer`-Fehler** | Wird ein defektes `tags` mit einem fehlerhaften Reviewer kombiniert, überdeckt der Reviewer-Fehler den `STATE-GUARD` (oder umgekehrt). | `STATE-GUARD`-Tests nutzen stets einen validen `Spy`-Target / `Spy`-Reviewer und prüfen sowohl `TypeError(match=r"STATE-GUARD:.*tags")` als auch `calls == 0`. |

### 4.2 Säule 2 — Prädikatenlogische Tautologien

| Verdächtiges Muster | Warum tautologisch / blind | Verbindliche Regel für `NODE_PHASE_RED` |
| :--- | :--- | :--- |
| `isinstance(rbt.tags, (dict, list)) or rbt.tags is None` | Erfüllt auch dann, wenn `tags={}` fälschlich zu `[]` oder `None` normalisiert wird. | Stets exakter Wert- **und** Typvergleich (`type(rbt.tags) is dict and rbt.tags == ...`). |
| `pytest.raises(TypeError)` ohne `match` | Fängt auch zufällige interne `TypeError` (z. B. fehlendes Argument oder `NoneType is not iterable`). | Stets `ExceptionExpectation(TypeError, match=r"STATE-GUARD:.*tags")` (bei `EBT`) bzw. `pytest.raises(TypeError, match=r"STATE-GUARD:.*tags")`. |
| `assert "origin" in str(err)` bei `report={"origin": "..."}` | Passiert auch dann, wenn `PytestReporter` `tags` ignoriert, weil der Text schon aus `result.report` stammt. | Tag-Schlüssel und -Werte in Reporter-Tests müssen disjunkt von `result.report` sein; exakte Prüfung auf `"Tags: origin=core, kind=review"`. |

### 4.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

1. **`MyPy`-Vertragstest-Kalibrierung (Positiv + Negativ):** Ein statischer `MyPy`-Test, der nur eine Positiv-Datei prüft, kann grün durchlaufen, wenn `EBT`/`RBT` versehentlich `tags: Any` behalten. Daher **muss** `NODE_PHASE_RED` beide Gegenproben im selben Testmodul prüfen:
   - *Positiv-Sonde:* `EBT`, `RBT` und `ReviewData` mit `None`, `dict[str, Any]`, `dict[str, str]`, `TypedDict`, `MappingProxyType`, `list[str]`, `tuple[str, ...]` $\to$ `MyPy` Exit-Code `0`.
   - *Negativ-Sonde:* `EBT`, `RBT` und `ReviewData` mit `int`, `set[str]`, `dict[int, str]`, `list[int]` $\to$ `MyPy` Exit-Code `!= 0` mit Diagnostik auf jeder markierten Fehlerzeile!
2. **Keine einsamen Negationen (`META-EBT-LONELY-NEGATION`):** Alle neuen `EBT`-Tests in `PHASE_RED` kombinieren positive Soll-Verträge (oder explizite `ExceptionExpectation`-Verträge mit `expect=True`) und lösen weder `META-EBT-CROSS-PRODUCT` noch `META-EBT-LONELY-NEGATION` aus.
3. **Zero-Side-Effect-Nachweis bei `STATE-GUARD`:** Jeder Post-Init-Mutations-Test (`_arrange()`) prüft aktiv ein Zähl-Flag (`executed == 0`), damit ein *Vacuous Pass* durch verspätetes Scheitern **nach** Target-/Reviewer-Aufruf ausgeschlossen ist.

### 4.4 Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M1`–`M10`)

Direkte Bauvorlage für die Testfälle in `NODE_PHASE_RED` (z. B. neues fokussiertes Modul `../../../../../../tests/tests_core/test_tags_contract.py` + gezielte Ergänzungen oder vollständig gebündelt in `test_tags_contract.py`):

| ID | Plausibler Kernfehler / Mutant in `../../../../../../src` | Deterministisch abfangender Pflicht-Test in `NODE_PHASE_RED` | Ziel-Signal in `PHASE_RED` |
| :-: | :--- | :--- | :--- |
| **M1** | `RBT.tags` bleibt `Optional[list[str]]`, `EBT.tags` bleibt `Any` oder zu eng (`dict \| list` ohne `Mapping`/`Sequence`) | Subprozess-`MyPy`-Vertragstest (Positiv-Sonde: `dict`, `TypedDict`, `MappingProxyType`, `list`, `tuple`, `None` auf `EBT`/`RBT`/`ReviewData`; Negativ-Sonde: `int`, `set[str]`, `dict[int, str]`, `list[int]` auf `EBT`/`RBT`/`ReviewData`) + Export-Test `from qb_cubie import TagMetadata` | **ROT** (`RBT` scheitert in Positiv-Sonde; `EBT` versagt in Negativ-Sonde; `ImportError` für `TagMetadata`) |
| **M2** | `str`, `bytes`, `bytearray`, `memoryview` oder `range` rutschen durch `isinstance(..., Sequence)` | Parametrisierter `STATE-GUARD`-Test für `"smoke"`, `""`, `b"smoke"`, `bytearray(b"x")`, `memoryview(b"x")`, `range(0)`, `range(2)` auf `EBT`, `RBT` und `ReviewData` $\to$ `TypeError(match=r"STATE-GUARD:.*tags")` | **ROT** (aktuell kein `TypeError`) |
| **M3** | `set`, `frozenset`, `int`, `bool`, Generator oder `object()` werden akzeptiert | Parametrisierter `STATE-GUARD`-Test für `{"a"}`, `set()`, `frozenset({"a"})`, `42`, `True`, `(x for x in ["a"])`, `object()` auf `EBT`, `RBT` und `ReviewData` $\to$ `TypeError(match=r"STATE-GUARD:.*tags")` | **ROT** (aktuell kein `TypeError`) |
| **M4** | Nicht-`str`-Schlüssel in `Mapping` oder nicht-`str`-Elemente in `Sequence` bleiben unentdeckt | Parametrisierter `STATE-GUARD`-Test für `{1: "a"}`, `{None: "a"}`, `{True: "a"}`, `["ok", 42]`, `[None]`, `("ok", ["nested"])` auf `EBT`, `RBT` und `ReviewData` $\to$ `TypeError(match=r"STATE-GUARD:.*tags")` (inkl. Index `1` bei `["ok", 42]`) | **ROT** (aktuell kein `TypeError`) |
| **M5** | `RBT` behält `self.tags = tags or []` (wandelt `None` und `{}` fälschlich in `[]`) | Symmetrie- & Normalisierungstest für `EBT` und `RBT`: `tags=None -> is None`, `tags={} -> == {}` (`type is dict`), `tags=[] -> == []` (`type is list`), `tags=("a", "b") -> == ["a", "b"]` (`type is list`), `tags=MappingProxyType({"k": 1}) -> == {"k": 1}` (`type is dict`) | **ROT** (`RBT` liefert `[]` für `None` und `{}` sowie `tuple`/`MappingProxyType` unverändert) |
| **M6** | Keine flache Kopie bei Übernahme (Caller-Aliasing mutiert `self.tags` oder `result.tags`) | Aliasing-Isolationstest: Eingangs-`dict`/`list` nach Konstruktion von `EBT`/`RBT` bzw. `rbt.tags` nach `rbt.run()` mutieren $\to$ gespeicherte `tags` und übergebene `ReviewData.tags` bleiben unverändert | **ROT** (`EBT` und `RBT` teilen Referenz) |
| **M7** | `validate_tags` läuft nur in `__init__`, nicht in `_arrange()` (Post-Init-Mutation führt Target/Reviewer aus) | Post-Init-Mutationstests auf `EBT` und `RBT` (Neuzuweisung `case.tags = "bad"` sowie In-Place `case.tags.append(99)` / `case.tags[1] = "x"`) $\to$ `run()` wirft `TypeError("STATE-GUARD: ...")` und `spy_calls == 0` | **ROT** (Target/Reviewer wird ausgeführt) |
| **M8** | `RBT` propagiert `tags` nicht an `ReviewData.tags`, mutiert `result.report`, bricht `is result` oder überschreibt explizite Reviewer-Tags | `RBT`-Propagations-Suite über `RecordingReporter`, `HeadlessReviewer(answer=...)`, `HumanReviewer` (gemocktes Tk) und Custom-Reviewer mit eigenen `ReviewData.tags`: prüft `result.tags`, unverändertes `result.report`, `reporter.results[0] is result`, Silent-Mode (`reporter=None`) und Reviewer-Vorrang | **ROT** (`ReviewData` hat kein `tags`-Feld) |
| **M9** | `PytestReporter` rendert `ReviewData.tags` bei Fehlschlag nicht (oder verschmutzt untagged Reports mit leerer `Tags:`-Zeile) | `PytestReporter`-Formatierungstests für `dict`-Tags (`Tags: origin=core, kind=review`), `list`/`tuple`-Tags (`Tags: smoke, ui`), `tags=None`/`{}`/`[]` (kein `Tags:` im Output), Kollisionsprobe `result.report={"tags": "from-report"}` sowie `python -O`-Subprozess-Probe mit getaggtem `RBT`-Fehlschlag | **ROT** (`Tags:` fehlt im Fehlerbericht) |
| **M10** | `Style-Guide`-Verletzung (`ebt.py > 777` oder `EBT.__init__ > 12`), `mypy --warn-unreachable`-Regression oder `RUN-3`-Scope-Leck (`RBT.run()` liefert nicht `None`) | Bestehende Gates `../../../../../../tests/test_styleguide.py` & `mypy --warn-unreachable src/qb_cubie` + expliziter Abgrenzungstest `assert rbt.run() is None` (mit `tags` und `reporter=None` bzw. `RecordingReporter`) | **GRÜN** im Bestand / schützt in `PHASE_GREEN` deterministisch vor Regression |

---

## 5. Gate-Kollisions- & Styleguide-Probe

1. **`tests/test_styleguide.py::test_module_size` (`MODULE_LIMIT = 777`):**
   - `../../../../../../src/qb_cubie/core/ebt.py` hat aktuell exakt **`777` Zeilen** (`0` Zeilen Puffer).
   - **Auflösung vorab:** `TagMetadata` und `validate_tags` liegen in `../../../../../../src/qb_cubie/core/protocols.py` (`342` Zeilen, `435` Zeilen Puffer). In `ebt.py` wird der 14-zeilige `from .protocols import (...)`-Block (`ebt.py:17-30`) auf `6` Zeilen kompaktiert (`+8` Zeilen Puffer), sodass Import von `TagMetadata`/`validate_tags` und der 1-Zeilen-Guard in `EBT._arrange()` `ebt.py` auf ca. **`771` Zeilen** (`<= 777`) halten.
2. **`tests/test_styleguide.py::test_function_size` (`FUNCTION_LIMIT = 12`):**
   - `EBT.__init__` hat exakt **`12` Body-Zeilen**: In-Place-Ersetzung `self.tags = tags` $\to$ `self.tags: TagMetadata = validate_tags(tags, "EBT.tags")` fügt **`0` Body-Zeilen** hinzu (`= 12`).
   - `EBT._arrange` (`8` $\to$ `9` Body-Zeilen), `RBT.__init__` (`7` $\to$ `7` Body-Zeilen), `RBT._arrange` (`1` $\to$ `2` Body-Zeilen), `RBT._report` (`5` $\to$ `7` Body-Zeilen), `PytestReporter._generate_review_report` (`3` $\to$ `6` Body-Zeilen).
   - `validate_tags` in `protocols.py` wird sauber in `validate_tags`, `_validate_tag_mapping` und `_validate_tag_sequence` (`<= 8` Body-Zeilen je Funktion) zerlegt; alle Docstrings bleiben strikt **einzeilig** (`test_docstrings`).
3. **`mypy --warn-unreachable src/qb_cubie`:**
   - `validate_tags(value: Any, field: str) -> dict[str, Any] | list[str] | None` nutzt `value: Any` (wie `validate_bool_expect`), damit kein `STATE-GUARD`-Zweig als `unreachable` gemeldet wird.
4. **Bestandstest-Kompatibilität (`test_rbt_reporter.py`, `test_headless_reviewer.py`, `test_human_reviewer_fresh_decision.py`, `../../../../../../tests/wheel/tk_contract.py`):**
   - Da `ReviewData.tags` den Standardwert `None` hat und `RBT` bei `self.tags is None` nichts an `self._result.tags` ändert, bleiben sämtliche bestehenden Gleichheits-, Identitäts- und `report`-Prüfungen zu 100 % unverändert grün.
5. **Meta-Gate-3-Hinweis (`tests/tests_meta/test_gate_3.py:162`):**
   - Kein Konflikt in `RUN-1` (rein statische CST-Tests); beim Extrahieren von `NoLonelyNegationRule` in `RUN-4` sollte die Empfehlung im Diagnosetext auf `tags=["meta:negative-invariant"]` bzw. `tags={"meta:negative-invariant": "..."}` harmonisiert werden.

---

## 6. Entscheidungsmatrix (`E1`–`E6`) für *Consent-by-Exception*

Im Folge-Run (`NODE_PHASE_RED`) genügt **`EMPFEHLUNGEN: ALLE`** (bereits in [`RUN-1.md`](RUN-1.md) freigegeben), sofern keine explizite Ausnahme gewünscht ist:

| ID | Gestaltungsfrage | **Standard-Empfehlung (verbindlich bei `EMPFEHLUNGEN: ALLE`)** | Verworfene Alternativen & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **E1** | **Einheitlicher Tag-Typ & Export-Ort** | **`TagMetadata: TypeAlias = Mapping[str, Any] \| Sequence[str] \| None`** in `../../../../../../src/qb_cubie/core/protocols.py`, re-exportiert in `qb_cubie.core.__all__` und `qb_cubie.__all__`; einheitlich als Parameter- und Attributtyp an `EBT`, `RBT` und `ReviewData`. | *Alternative:* Enges `dict[str, Any] \| list[str] \| None`. *Auswirkung:* `TypedDict`, `MappingProxyType` und `tuple[str, ...]` schlagen in `MyPy`/PyCharm fehl. |
| **E2** | **`STATE-GUARD`-Typgrenzen & Validierungszeitpunkte** | **Zentrales `validate_tags(value: Any, field: str)`** in `protocols.py`; erlaubt ausschließlich `None`, `Mapping[str, Any]` (alle Keys `str`) und `Sequence[str]` (alle Items `str`, strikter Ausschluss von `str`, `bytes`, `bytearray`, `memoryview`, `range`, `set`, `frozenset`, Skalaren, Generatoren); wirft stets **`TypeError("STATE-GUARD: ...")`**; aufgerufen in `__init__` (`EBT`, `RBT`), `ReviewData.__post_init__` **und** `_arrange()` (`EBT`, `RBT`) vor Target-/Reviewer-Aufruf. | *Alternative A:* `AbstractSet[str]` (`set`/`frozenset`) zulassen. *Auswirkung:* Ungeordnete Iteration, kein Tippfehler-Schutz bei versehentlichem `{"k", "v"}` statt `{"k": "v"}`, breitere Union.<br/>*Alternative B:* Leerstring-Keys/-Items mit `ValueError` sperren. *Auswirkung:* Vermischt strukturelle Typ-Guards mit fachlichen Taxonomie-Regeln (`RUN-4`). |
| **E3** | **Speicher- & Kopie-Normalisierung** | **Symmetrische flache Kopie:** `None -> None`, `Mapping -> dict(value)`, `Sequence -> list(value)` identisch in `EBT`, `RBT` und `ReviewData`. Beseitigt `RBT`'s `tags or []`-Bug (`tags={}` bleibt `dict`, `tags=None` bleibt `None`). | *Alternative A:* `RBT` normalisiert `None` weiter zu `[]`. *Auswirkung:* Dauerhafte Asymmetrie zu `EBT.tags is None`.<br/>*Alternative B:* `MappingProxyType`/`tuple`. *Auswirkung:* `MappingProxyType` bricht `deepcopy`/`pickle`; `tuple` bricht `rbt.tags == ["a"]`. |
| **E4** | **`RBT`-Reporter-Verarbeitung & `RUN-3`-Grenze** | **Optionales Feld `ReviewData.tags: TagMetadata = None`**; `RBT._report()` überträgt eine frische flache Kopie von `self.tags` auf `self._result.tags` nur wenn `self.tags is not None` und `self._result.tags is None` (kein Eingriff in `result.report`, kein Eingriff in `Reviewer.review(...)`, Objektidentität bleibt erhalten). `PytestReporter._generate_review_report()` rendert bei nicht-leeren `result.tags` eine eigene Zeile `Tags: k1=v1, k2=v2` (Mapping, Einfügereihenfolge) bzw. `Tags: a, b` (Sequence) unter `--- Report ---` und bleibt bei `None`/`{}`/`[]` unverändert. `RBT.run()` bleibt `None`, `JsonReporter` unverändert. | *Alternative A:* `tags` in `result.report["tags"]` injizieren. *Auswirkung:* Verschmutzt Reviewer-Nutzdaten und bricht `test_rbt_reporter.py:80`.<br/>*Alternative B:* `ReviewData` unverändert lassen. *Auswirkung:* `PytestReporter` bleibt blind für `RBT.tags` (verfehlt `RUN-1`-Ziel). |
| **E5** | **`Style-Guide`-Sicherung in `ebt.py` (`777` / `12`)** | **SSOT in `protocols.py`** (`validate_tags` in `<= 12`-Zeilen-Helpern), In-Place-Ersetzung in `EBT.__init__` (`= 12` Body-Zeilen) und Kompaktierung des `from .protocols import (...)`-Blocks (`ebt.py:17-30`), sodass `ebt.py <= 777` Zeilen bleibt. | *Alternative:* Validierungslogik direkt in `ebt.py` einbauen. *Auswirkung:* Deterministischer Fehlschlag von `../../../../../../tests/test_styleguide.py`. |
| **E6** | **Dokumentations-Ziele für `NODE_LIVING_DOCS`** | **Gezielter Abgleich von 5 Handbüchern:** `../../../../../core/GUIDE_Contract-Semantics.md`, `docs/core/GUIDE_RBT-Usage-Pattern.md` (inkl. ausführbarem `DocEnsurance`-Beispiel mit `dict`-Tags an `RBT`), `docs/dev/core/DEV-GUIDE_1-1_RBT-Classes.md`, `docs/dev/core/DEV-GUIDE_2-1_EBT-Class.md` und `docs/dev/core/DEV-GUIDE_1-0_REVIEW-BASED-TESTING.md`. | *Alternative:* Nur Anwender-Guides aktualisieren. *Auswirkung:* `DEV-GUIDE_1-1_RBT-Classes.md:33` („`tags` ist eine Liste von Metadaten“) bliebe im Widerspruch zum Code. |

---

## 7. Abnahme- & Verifikationsprotokoll ($Q$)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Baseline MyPy (lesend) | `MYPYPATH=src .venv/bin/mypy --warn-unreachable src/qb_cubie` | `Success: no issues found in 56 source files` (Exit `0`) |
| DocFrame-Sync (1. Lauf) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-1.md` | `Updated 0 file(s); all frames up to date.` (Exit `0`) |
| DocFrame-Sync (2. Lauf, Idempotenz) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-1.md` | `Updated 0 file(s); all frames up to date.` (Exit `0`) |
| DocFrame-Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-1.md --format text` | `OK (.../HYPOTHESIS_RUN-1.md)` (Exit `0`, `0` Diagnosen) |
| DocEnsurance-Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/ask_the_docs_feedback/HYPOTHESIS_RUN-1.md --format text` | `OK (.../HYPOTHESIS_RUN-1.md)` (Exit `0`, `0` Diagnosen) |
| Schreibgrenze | `git status -s` | `?? docs/misc/runs/ask_the_docs_feedback/` (`0` Diff in `../../../../../../src`, `tests/`, produktiven `docs/`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verwandte Dokumente:**
[RUN-1](RUN-1.md) • [RUN-001](../RUN-001.md) • [RUN-3 (Abgrenzung)](RUN-3.md) • [NODE_HYPOTHESIS](../../../../../tgd/NODE_HYPOTHESIS.md) • [DEV-GUIDE_TGD-Workflow](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Vertragssemantik](../../../../../core/GUIDE_Contract-Semantics.md) • [RBT-Nutzungsmuster](../../../../../core/GUIDE_RBT-Usage-Pattern.md)
<!-- /qb:frame -->
