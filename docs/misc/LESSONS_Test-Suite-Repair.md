<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Lektionen aus der Testsuite-Reparatur (`RUN-001`)

![Cubie](../.assets/cubie-logo-written.png)

Theoretische und praxisnahe QA-Lektionen aus der systematischen Reparatur der `qb-cubie`-Testsuite (`1f7c90ac` → `afd365cc`, `src/ = 0`): elf wiederkehrende Fehlermuster (`P1`–`P11`), ihre vermuteten Ursachen, verifizierte Reparaturen mit ausführbaren `DocEnsurance`-Beispielen sowie eine Checkliste für Menschen und KI-Agenten.

---

> [!NOTE]  
> **Geltung & Einordnung:** Dieses Dokument destilliert reale Befunde und Reparaturen der abgeschlossenen Serie `RUN-001` (`qb-cubie v0.1.6`, Commits `ab802bdb` bis `afd365cc`, strikt unter `src/ = 0`). Alle eingebetteten Python-Beispiele werden laufend über [`DocEnsurance`](../services/GUIDE_DocEnsurance.md) ausgeführt und verifiziert; die Kennzahlen dokumentieren die gemessenen Vorher-/Nachher-Werte dieses Reparatur-Durchlaufs.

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

## 1. Kurzfassung & Reparatur-Bilanz (`1f7c90ac` → `afd365cc`)

Eine Testsuite wächst selten wie aus dem Lehrbuch. Über mehrere Entwicklungs- und Experiment-Sprints sammelten sich in `qb-cubie` genau jene subtilen Erosionsmuster an, die in fast jedem realen Python-Projekt entstehen — besonders dann, wenn Menschen und KI-Agenten unter Zeitdruck schnell neue Verträge nachlegen: veraltete Marker-Pfade, stumm geschaltete Reporter, halboffene Linter-Gates, vergessene Übergangs-Helfer aus früheren `PHASE_RED`-Zyklen, Herkunftsnamen statt Fachbegriffen und überinstrumentierte Mini-Tests.

Statt diese Defekte still in einzelnen Commits verschwinden zu lassen, wurde die gesamte Suite (`142` Ausgangsdateien, `2985` Tests) unter einer bewussten Schranke — **`src/ = 0`** (Produktionscode eingefroren) — in fünf fokussierten Zyklen (`RUN-001-1` bis `RUN-001-4`) systematisch repariert und in elf übertragbare Muster (`P1`–`P11`) überführt. Das Ziel dieses Dokuments ist doppelt: **Menschen** sollen auf einen Blick erkennen, *warum* bestimmte Testmuster scheitern; **KI-Agenten** sollen klare, mechanisch prüfbare Leitplanken erhalten, um dieselben Fehler beim Schreiben neuer Tests nicht zu wiederholen.

### Reparatur-Scorecard der Serie

| Zyklus & Commit | Schwerpunkte (`P1`–`P11`) | Kern-Befund (Vorher) | Verifiziertes Ergebnis (Nachher) | `src/` |
| :--- | :--- | :--- | :--- | :-: |
| **`RUN-001-1`** (`ab802bdb`) | `P2`, `P11`-Laufzeit | `conftest.py` prüfte nur `split("/", 1)[0]` & alte Flachpfade → `-m multiprocess = 0`, `-m reviewer = 0`, `60` schwere Tests im Fast-Default (`327.65s`) | Pfadsegment-Matching (`rel_path.parts[:-1]`), `test_marker_topology_contract.py` (`6` Tests); alle `12` Marker `> 0`; Fast-Default `279.50s` (**-48.15s / -14.7 %**) | `0` |
| **`RUN-001-2`** (`c3a99955`) | `P1`, lokale `P10`-Bereinigung | `13` Stellen (`97` parametrisierte Läufe) mit verworfenem `EBT(..., reporter=None).run()` + zu weiche RBT-Offline-Prüfung | Default-`PytestReporter` für `9` Linter-Probes, `-60` Zeilen Boilerplate via `_assert_isolated_import_probe`; Mutationsproben `100 %` `FAILED_RED`; AST-Scan = `0` | `0` |
| **`RUN-001-3a`** (`6585eadd`) | `P3a`, `P4`, `P5`, `P6`, `P11` | `test_lint.py` nur Top-Level; Ruff-Profil `109` Befunde (`16` Dateien), Default `77`; `9× ISC004`; `8× _load_symbol`, `47× import_module`; `AstLinter`-Shadow | Ruff-Profil `0`, Default `0`, Pylint `0` (`10.00/10`), `SourceLinter` `0`; `_load_symbol` `0`, `import_module` `47 → 15`; `StatefulProbe`; `tests/**` im Ruff/Pylint-Gate | `0` |
| **`RUN-001-3b`** (`543cbe7b`) | `P3b`, `P11`-Typing | `323` MyPy-Fehler in `53` Testdateien; kein MyPy-Gate auf `tests/**` | **`0` MyPy-Fehler über alle `143` Testdateien** bei **`0` Inline-Suppressions**; vereinheitlichtes `test_all_tests_lint[ruff\|pylint\|mypy]` (`4.04s`) | `0` |
| **`RUN-001-4`** (`afd365cc`) | `P7`, `P8`, `P9`, `P10` | `9` Herkunftsdateien + `92` opake Funktionsnamen; `5` Experiment-Refs in `tests_core/tests_arenas/`; `17` Alt-Berichte in `tests/`; `39× EBT(target=lambda ...)` | `9` Domänen-Renames (`git mv`) + `92` sprechende Namen; Experiment-Tests entkoppelt (`tests_meta/`); `17` Alt-Artefakte in `docs/misc/lake/legacy_test_reports/`; `9` Zeremonie-Inversionen vereinfacht (`30` echte `EBT`-Tests erhalten) | `0` |

---

## 2. Die elf Muster (`P1`–`P11`)

Jedes Muster folgt demselben Vierklang: **Befund** (gemessene Realität), **Vermutete Intention** (konstruktive Rekonstruktion ohne Schuldzuweisung), **Reparatur** (konkrete Maßnahme mit Verifikationssignal) und **Lektion** (dauerhafte QA-Regel). Die Muster sind in drei thematische Blöcke gegliedert: **Schärfe & Topologie** (`P1`–`P2`), **Statische Hygiene & Symbole** (`P3`–`P6`, `P11`) sowie **Lesbarkeit, Grenzen & Pragmatismus** (`P7`–`P10`).

---

### Block A — Test-Schärfe & Topologie (Blocker)

#### `P1`: Verworfener Trace / Vacuous Pass (`EBT(..., reporter=None).run()`)

* **Befund (`c3a99955`):** In exakt `13` Stellen (`97` parametrisierte Läufe) — verteilt auf die damaligen `test_gate_1..3.py` (je `2×`) und `test_service_architecture_gate.py` (`7×`) — wurde `EBT(..., reporter=None).run()` aufgerufen, ohne den zurückgegebenen `RunTrace` bzw. `trace.evaluation` zu prüfen. Zusätzlich prüfte `test_offline_core.py:248` im RBT-Offline-Fall nicht explizit `review.passed is False` und `review.report`. Ein instrumentierter Live-Probe zeigte zwar `SILENT_FAILURES = 0` auf dem Bestandscode, doch gezielte Mutationsproben bewiesen das eigentliche Risiko: Alle `9` Linter-Kalibrierungs-Probes blieben selbst bei invertierten Eingaben lautlos grün (`SILENT_PASS`).
* **Vermutete Intention:** `reporter=None` unterdrückt Reporter-Ausgaben oder ermöglicht die manuelle Inspektion von `trace`. Wer gewohnt ist, dass `EBT(...).run()` bei einem Vertragsbruch automatisch einen `AssertionError` wirft, übersieht leicht, dass genau diese Assertion im Standard-`PytestReporter` lebt — schaltet man ihn ab, liefert `.run()` still ein `RunTrace(evaluation=False)` zurück.
* **Reparatur:** Die `9` Linter-Probes nutzen wieder den Default-`PytestReporter`; die `4` Subprozess-Isolations-Probes wurden zu einem direkten Hilfsvertrag `_assert_isolated_import_probe(...)` konsolidiert (`-60` Zeilen Boilerplate, zugleich `P10`); `test_offline_core.py:248` prüft nun explizit `review.passed is False and review.report == {"text": "offline"}`. Jede Mutationsprobe schlug anschließend deterministisch rot (`FAILED_RED`) an; ein suite-weiter AST-Scan über alle `143` Testdateien meldet `0` verworfene `EBT/RBT(..., reporter=None).run()`-Aufrufe.

Das folgende ausführbare Beispiel zeigt den Unterschied direkt an einem absichtlich gebrochenen Vertrag: Mit `reporter=None` läuft `.run()` ohne Exception durch (`evaluation=False`), während der Default-`PytestReporter` sofort einen `AssertionError` auslöst:

```python
from qb_cubie import EBT, WorldState

broken_target = lambda value: ["BOGUS"]

silent_trace = EBT(
    target=broken_target,
    pre=WorldState(args=("x",)),
    post=WorldState(returns=[]),
    reporter=None,
).run()

try:
    EBT(
        target=broken_target,
        pre=WorldState(args=("x",)),
        post=WorldState(returns=[]),
    ).run()
    default_failed = False
except AssertionError:
    default_failed = True

print(f"reporter=None -> evaluation={silent_trace.evaluation} (keine Exception)")
print(f"PytestReporter -> AssertionError={default_failed}")
```

<details>
<summary>Ergebnis</summary>

```text
reporter=None -> evaluation=False (keine Exception)
PytestReporter -> AssertionError=True
```
</details>

* **Lektion:** Ein Test, der nicht rot werden kann, prüft nichts (Fallibilismus — siehe [Qualitätssicherung mit Cubie](../GUIDE_Quality-Assurance.md)). Deaktiviere den `PytestReporter` nur, wenn du den zurückgegebenen `RunTrace` oder `DocReport` unmittelbar danach explizit per `assert` prüfst — und verifiziere scharfe Meta-Gates mindestens einmal über eine gezielte Mutationsprobe (`RED → GREEN`).

---

#### `P2`: Topologie-Drift der Auto-Marker (`tests/conftest.py`)

* **Befund (`ab802bdb`):** `tests/conftest.py` vergab Subsystem- und `slow`-Marker noch nach einer frühen Flachstruktur: Es wertete nur das erste Pfadsegment (`rel.split("/", 1)[0]`) aus, erwartete Singular-Ordnernamen (`tests_arena`, `tests_linter`) und listete veraltete Flachpfade in `FILE_MARKERS`. Nach dem Umzug in geschachtelte `tests/tests_core/tests_*`-Ordner liefen `-m multiprocess` (`0` Tests) und `-m reviewer` (`0` Tests) völlig leer; `ebt` (`36`), `arena` (`28`) und `linter` (`120`) erfassten nur Bruchteile ihrer Teilbäume, während `60` schwere Tests unmarkiert im schnellen Default-Profil (`327.65s`) mitliefen.
* **Vermutete Intention:** Auto-Tagging in `conftest.py` spart manuelle `@pytest.mark.*`-Dekoratoren in dutzenden Dateien. Beim späteren Restrukturieren der Unterordner blieb die bestehende Suite komplett grün — niemand bemerkte, dass sich die Zuordnung im Hintergrund entkoppelt hatte.
* **Reparatur:** Umstellung auf Pfadsegment-Matching über alle Verzeichnisebenen (`rel_path.parts[:-1]`), Aktualisierung von `FILE_MARKERS` auf die realen Pfade, Zuordnung von `tests_service_core` und `tests_cli` sowie ein neuer Meta-Kontrolltest ([`tests/tests_meta/test_marker_topology_contract.py`](../../tests/tests_meta/test_marker_topology_contract.py), `6` Tests, `RED → GREEN`), der sicherstellt, dass jedes `Makefile`-Marker-Profil `> 0` Tests sammelt und jeder Eintrag in `FILE_MARKERS` existiert. Ergebnis: Alle `12` Marker sammeln `> 0` Tests (`multiprocess 0 → 299`, `reviewer 0 → 224`, `ebt 36 → 757`, `arena 28 → 424`, `linter 120 → 617`, `services 288 → 395`, `workflows 123 → 129`, `meta 277 → 321`, `hypothesis 5 → 7`), und der Fast-Default sank von `327.65s` auf `279.50s` (**-48.15s / -14.7 %**).

Das folgende Beispiel vergleicht die brüchige Flachpfad-Prüfung (`split("/", 1)[0]`) mit dem robusten Pfadsegment-Matching (`PurePosixPath.parts[:-1]`) an realen verschachtelten Testpfaden:

```python
from pathlib import PurePosixPath

DIR_MARKERS = {
    "tests_multiprocessors": "multiprocess",
    "tests_arenas": "arena",
    "tests_linters": "linter",
}
sample_paths = (
    "tests_core/tests_multiprocessors/test_mp_xdist.py",
    "tests_core/tests_arenas/test_ipc_codecs.py",
    "tests_core/tests_linters/test_mypy.py",
)

for rel in sample_paths:
    old_hit = DIR_MARKERS.get(rel.split("/", 1)[0])
    new_hits = [DIR_MARKERS[p] for p in PurePosixPath(rel).parts[:-1] if p in DIR_MARKERS]
    print(f"{PurePosixPath(rel).name}: alt={old_hit} | neu={new_hits}")
```

<details>
<summary>Ergebnis</summary>

```text
test_mp_xdist.py: alt=None | neu=['multiprocess']
test_ipc_codecs.py: alt=None | neu=['arena']
test_mypy.py: alt=None | neu=['linter']
```
</details>

* **Lektion:** Pfadbasierte Magie (Auto-Marker, Excludes, Collection-Filter) altert still, sobald Verzeichnisse umziehen. Matchings gehören auf strukturierte `Path.parts`, und jedes konfigurierte Test-Profil (siehe [`tests/README.md`](../../tests/README.md)) braucht einen kleinen Meta-Vertrag, der sofort rot wird, wenn ein Profil auf `0` Tests fällt oder auf nicht mehr existierende Pfade zeigt.

---

### Block B — Statische Hygiene, Symbole & Typ-Sicherheit

#### `P3`: Gate-Schere beim Eigen-Dogfooding (`tests/test_lint.py`)

* **Befund (`6585eadd`, `543cbe7b`):** [`tests/test_lint.py`](../../tests/test_lint.py) prüfte zwar den gesamten Produktionscode unter `src/`, aber nur Top-Level-Dateien `tests/test_*.py`. Im unbewachten Rest von `tests/**` stauten sich `109` Ruff-Befunde (`test_lint.py`-Profil in `16` Dateien) und `323` MyPy-Fehler (`53` Dateien) an. Beim Schließen der Lücke zeigte sich zudem eine plattformrelevante Tool-Falle: `Ruff` interpretiert `--extend-exclude`-Pfade mit `/` relativ zum Arbeitsverzeichnis (`PROJECT_ROOT`), nicht relativ zum Scan-Ziel (`TESTS_ROOT`), während `Pylint`-`--ignore-paths` plattformabhängige Pfadtrenner erzeugt.
* **Vermutete Intention:** Bei der Einführung der Linter-Gates war die historische Testsuite noch nicht bereinigt; der enge Scope (`tests/test_*.py`) sollte das Gate schnell aktivieren, ohne eine Großbaustelle aufzureißen. Ohne Nachfolge-Auftrag fror das Provisorium ein.
* **Reparatur:** Gestuftes Schließen in zwei sauberen Schritten statt Big-Bang:
  1. `RUN-001-3a` (`6585eadd`): Ruff (`109 → 0` im Gate-Profil, `77 → 0` im Default-Profil) und Pylint (`0`, `10.00/10`) über ganz `tests/**` mit plattformunabhängigen Ausschlüssen (`excludes=(".arenas", "tests/fixtures/bad_code.py")` plus Pylint `--ignore=bad_code.py`).
  2. `RUN-001-3b` (`543cbe7b`): MyPy (`323 → 0` Fehler über alle `143` Testdateien) bei **`0` Inline-Suppressions** (`NoInlineSuppressionRule`), einem einzelnen engen `[[tool.mypy.overrides]]`-Block in `pyproject.toml` ausschließlich für externe/optionale Pakete (`cowsay`, `cubie_benchmarks`, `ollama_agents`), und vereinheitlichtem `test_all_tests_lint[ruff|pylint|mypy]` (`MyPy` in `4.04s`, `RED → GREEN` verifiziert).

Das folgende ausführbare Beispiel zeigt live im Zusammenspiel von `SourceLinter` (`P3`) und sauberem Typing (`P11`), warum stille Inline-Suppressions (`# type: ignore`) vom Meta-Gate abgewiesen werden, während `cast(Any, ...)` für gezielte Negativtests und `assert x is not None` für `Optional`-Narrowing mit `0` Diagnosen bestehen:

```python
from pathlib import Path
from qb_cubie import AstLinter, NoInlineSuppressionRule, SourceLinter

bad_test = Path("test_suppressed.py")
bad_test.write_text("x: int = 'oops'  # type: ignore[assignment]\n", encoding="utf-8")

clean_test = Path("test_typed.py")
clean_test.write_text(
    "from typing import Any, cast\n"
    "def probe(items: list[str] | None) -> str:\n"
    "    assert items is not None\n"
    "    _invalid_input: Any = cast(Any, 123)\n"
    "    return items[0]\n",
    encoding="utf-8",
)

gate = AstLinter(SourceLinter([NoInlineSuppressionRule()]))
bad_diags = gate.check(bad_test)
clean_diags = gate.check(clean_test)
print(f"Mit # type: ignore -> {len(bad_diags)} Befund ({bad_diags[0].rule_id})")
print(f"Mit assert + cast  -> {len(clean_diags)} Befunde")
```

<details>
<summary>Ergebnis</summary>

```text
Mit # type: ignore -> 1 Befund (META-NO-INLINE-SUPPRESSION)
Mit assert + cast  -> 0 Befunde
```
</details>

* **Lektion:** Was kein Gate schützt, erodiert garantiert. Weite Eigen-Dogfooding-Gates gestuft (erst Syntax/Lint, dann Typing) auf `tests/**` aus, prüfe Exclude-Pfade immer relativ zum realen CWD und löse Typfehler in Negativtests über explizites Narrowing (`assert x is not None`) oder `cast(Any, ...)` statt über stille `# type: ignore`-Kommentare (siehe [Linter-Handbuch](../core/GUIDE_Linter.md)).

---

#### `P4`: Ungeklammerte String-Konkatenation in Collections (`ISC004`)

* **Befund (`6585eadd`, `c3a99955`):** Ruff meldete `9` Stellen mit impliziter mehrzeiliger String-Konkatenation innerhalb von Sequenzen (`7` in `test_rbt_reporter.py`, `1` in `test_reporting.py`, `1` bereits in `RUN-001-2` in `test_service_architecture_gate.py`). Die manuelle Prüfung ergab: `0` verschluckte Testfälle — alle `9` waren absichtliche mehrzeilige Code-Snippets. Trotzdem tarnt diese Schreibweise ein fehlendes Komma perfekt.
* **Vermutete Intention:** Mehrzeilige Code-Strings in Listen oder `@pytest.mark.parametrize`-Tabellen wirken ohne zusätzliche Klammern auf den ersten Blick kompakter.
* **Reparatur:** Alle `9` Stellen wurden explizit geklammert `("zeile 1\n" "zeile 2\n")`, sodass gewollte Konkatenation optisch und syntaktisch eindeutig von einem vergessenen Komma unterscheidbar bleibt.

Das folgende Beispiel illustriert die Gefahr direkt in Python: Ohne Klammern schrumpft eine dreielementige Liste bei einem einzigen vergessenen Komma lautlos auf zwei Elemente, während Klammern die Absicht eindeutig markieren:

```python
accidental_merge = [
    "case_alpha"
    "case_beta",
    "case_gamma",
]
explicit_multiline = [
    (
        "line_one\n"
        "line_two"
    ),
    "case_gamma",
]
separate_cases = ["case_alpha", "case_beta", "case_gamma"]

print(f"Fehlendes Komma: {len(accidental_merge)} Elemente -> {accidental_merge}")
print(f"Explizit geklammert: {len(explicit_multiline)} Elemente")
print(f"Sauber getrennt: {len(separate_cases)} Elemente")
```

<details>
<summary>Ergebnis</summary>

```text
Fehlendes Komma: 2 Elemente -> ['case_alphacase_beta', 'case_gamma']
Explizit geklammert: 2 Elemente
Sauber getrennt: 3 Elemente
```
</details>

* **Lektion:** Klammere gewollte mehrzeilige String-Konkatenationen innerhalb von Listen, Tupeln und Sets immer explizit `("..." "...")` — dann ist jede ungeklammerte Nachbarschaft im Review sofort als echter Komma-Bug erkennbar.

---

#### `P5`: Verwaiste `PHASE_RED`-Importkrücken (`_load_symbol` / `import_module`)

* **Befund (`6585eadd`):** Über die Testsuite verteilt fanden sich `8` lokale `_load_symbol`-Helfer und `47` `importlib.import_module`-Aufrufe — quer durch `test_lint.py`, `test_meta_gate_rules.py`, `test_lint_waivers.py`, `test_rbt_review_trace_and_json.py`, `test_tags_contract.py` und `tests_service_core/*`. Die zugehörigen Produktionssymbole existierten längst stabil.
* **Vermutete Intention:** In der TGD-`PHASE_RED` (siehe [Test-Guided Development (TGD)](../GUIDE_TGD.md)) werden Tests oft geschrieben, bevor das Zielsymbol existiert. Ein lokaler `_load_symbol()`-Helfer verhindert `ImportError` beim Sammeln der Suite, sodass der Test gezielt im Body rot schlägt. Nach erfolgreicher `PHASE_GREEN` blieb die Krücke einfach stehen — und machte die Tests für MyPy, IDE-Refactoring und „Find References“ unsichtbar.
* **Reparatur:** `_load_symbol` wurde von `8` auf `0` abgebaut und `import_module` von `47` auf `15` reduziert (`32` verwaiste Krücken über `14` Dateien durch direkte, typprüfbare Importe ersetzt). Die verbleibenden `15` Stellen sind fachlich echt dynamisch (Subprozess-Isolationsproben, zur Laufzeit erzeugte `tmp_path`-Module und Wheel-Walks) und wurden bewusst erhalten.

Das folgende Beispiel zeigt beide Wege am selben echten `qb_cubie`-Symbol: Zur Laufzeit liefern sie dasselbe Objekt, aber nur der direkte Import ist statisch typprüfbar und refactoring-sicher:

```python
import importlib
from qb_cubie import NoInlineSuppressionRule

# Verwaiste PHASE_RED-Krücke: für MyPy und IDE-Renames nur `Any`
dynamic_rule = getattr(
    importlib.import_module("qb_cubie"),
    "NoInlineSuppressionRule",
)

# Direkter Import: vollständig typgeprüft und auffindbar
direct_rule = NoInlineSuppressionRule

print(f"Identisches Symbol: {dynamic_rule is direct_rule}")
print(f"Direkt importiert:  {direct_rule.__name__}")
```

<details>
<summary>Ergebnis</summary>

```text
Identisches Symbol: True
Direkt importiert:  NoInlineSuppressionRule
```
</details>

* **Lektion:** Dynamische Import-Helfer sind ein legitimes Gerüst für die `PHASE_RED` oder für echte Lazy-Import-/Isolationsverträge — kein Dauerzustand. Sobald ein Symbol stabil im öffentlichen Vertrag lebt, gehört es in einen normalen `from ... import ...`-Header.

---

#### `P6`: Namensverschattung öffentlicher API (`class AstLinter`)

* **Befund (`6585eadd`):** In `tests/tests_core/tests_arenas/test_ipc_codecs.py:30` definierte der Test lokal eine Hilfsklasse namens `class AstLinter`, die die gleichnamige öffentliche Kernklasse `qb_cubie.AstLinter` verschattete und in Zeile `118` prompt einen MyPy-`attr-defined`-Fehler auslöste.
* **Vermutete Intention:** Für einen IPC-/Codec-Roundtrip wurde eine kleine zustandsbehaftete Testklasse benötigt. Weil in der realen Anwendung oft `AstLinter`-Instanzen serialisiert werden, bekam das Testdoppel gedankenlos denselben Namen.
* **Reparatur:** Umbenennung des lokalen Testdoppels zu `class StatefulProbe` mit klar typisierten Attributen. Der Test bleibt fachlich identisch, aber weder Leser noch Typprüfer verwechseln die Attrappe mehr mit dem echten `qb_cubie.AstLinter`.

Das folgende Beispiel macht den Shadowing-Effekt direkt sichtbar: Sobald ein Testmodul eine lokale Klasse mit dem Namen einer Kern-API deklariert, zeigen Modulherkunft und `isinstance` auf eine völlig andere Welt als erwartet:

```python
from qb_cubie import AstLinter as RealAstLinter


class AstLinter:  # Anti-Pattern: verschattet qb_cubie.AstLinter
    def __init__(self, marker: str) -> None:
        self.marker = marker


class StatefulProbe:  # Reparatur: eindeutiger Testdoppel-Name
    def __init__(self, marker: str) -> None:
        self.marker = marker


shadow = AstLinter("demo")
probe = StatefulProbe("demo")
print(f"Shadow-Modul: {type(shadow).__module__} | echtes AstLinter? {isinstance(shadow, RealAstLinter)}")
print(f"Probe-Typ:    {type(probe).__name__} | marker={probe.marker}")
```

<details>
<summary>Ergebnis</summary>

```text
Shadow-Modul: __main__ | echtes AstLinter? False
Probe-Typ:    StatefulProbe | marker=demo
```
</details>

* **Lektion:** Benenne Testdoppel nach ihrer **Testrolle** (`StatefulProbe`, `FakeReporter`, `RecordingReviewer`), niemals nach der öffentlichen Produktionsklasse, die sie imitieren.

---

#### `P11`: Veraltete Typ-/Lint-Idiome & Fast-Profil-Laufzeit

* **Befund (`ab802bdb`, `6585eadd`, `543cbe7b`):** Quer durch ältere Testmodule zeigten sich typische Prototyp-Abkürzungen:
  * **Ruff/Security:** `58× F405` & `6× F403` (Sternimporte in `test_basic_mp.py`, `test_ebt_fs.py`, `test_multiprocess.py`), `25× E701` (Einzeiler-Suites), `6× E401`, `4× E731` (zugewiesene Lambdas), `2× BLE001` (blindes `except Exception`), `1× S102` (`exec(compile(...))`), `1× S110` (`except Exception: pass`).
  * **MyPy (`323` Fehler in `53` Dateien):** `126× arg-type` (allein ~70 durch `**{field: state}`-Dict-Unpacking in `EBT(...)`), `97× index` und `45× union-attr` (ungeprüfter Zugriff auf `Optional`-Felder wie `result.traces[0]` oder `trace.diffs`), `14× import-not-found`, `10× operator`, `8× var-annotated`, `6× func-returns-value`, `6× assignment`.
  * **Laufzeit:** Durch fehlende `slow`-Marker (`P2`) liefen `60` schwere Linter-/xdist-Tests im Fast-Default (`327.65s`).
* **Vermutete Intention:** Schnelle Skript-Idiome sparen beim ersten Entwurf wenige Sekunden — `from ... import *`, `**{field: value}`, `lambda x: calls.append(x) or x` oder `exec(compile(...))` funktionieren zur Laufzeit, unterlaufen aber statische Analyse und Wartbarkeit.
* **Reparatur:** Explizite Importe statt `*`; `importlib.util.spec_from_file_location` statt `exec(compile(...))`; gezieltes `contextlib.suppress(AssertionError, OSError, RuntimeError)` statt blindem `except Exception: pass`; Entfernung eines redundanten Hypothesis-`except Exception: pytest.fail(...)`; explizite Narrowing-Guards (`assert result.traces is not None`, `assert trace.diffs is not None`); Abbau von `**{field: state}`-Unpacking zugunsten typisierter `EBT(...)`-Aufrufe; `cast(Any, ...)` ausschließlich für bewusste `STATE-GUARD`-Negativtests; kleine `def`-Helfer statt Seiteneffekt-Lambdas; fehlende Protokoll-Member auf Testdoppeln ergänzt. Kombiniert mit `P2` sank die Fast-Default-Laufzeit um **-48.15s (-14.7 %)**.
* **Lektion:** Behandle `tests/**` als vollwertigen Python-Code erster Klasse. Explizite Importe, `Optional`-Assertions (`assert x is not None`) und kleine `def`-Helfer kosten zwei Zeilen mehr, eliminieren aber hunderte Typfehler ohne eine einzige Inline-Suppression.

---

### Block C — Lesbarkeit, Architektur-Grenzen & Werkzeug-Pragmatismus

#### `P7`: Herkunfts- statt Domänen-Benennung

* **Befund (`afd365cc`):** `9` Testdateien trugen historische Sprint-, Stage- oder Bug-Bezeichnungen (`test_gate_1..3.py`, `test_ci_platform_stage1..3.py`, `test_random_findings.py`, `test_bug_008_*`, `test_bug_010_*`), und `92` Testfunktionen hießen undurchsichtig `test_m*`, `test_ebt_m*`, `test_ebt_mw*` oder `test_ebt_bug_007_*`. Weder ein Mensch beim Fehlschlag in der CI noch ein KI-Agent bei der Dateisuche konnte am Namen ablesen, welcher Vertrag gebrochen war.
* **Vermutete Intention:** Kurz-IDs wie `M1`, `Stage 2` oder `BUG-008` sind während eines TGD-Laufs extrem praktisch als Klammer zwischen Ticket, Hypothese und Code — sie gehören aber in den Docstring oder die Commit-Historie, nicht dauerhaft als einziger Name an die Datei.
* **Reparatur:** Alle `9` Dateien wurden per `git mv` (mit vollständigem Erhalt der Historie) auf sprechende Domänennamen überführt, `92` Funktionsnamen erhielten fachliche Namen mit bewahrter Herkunfts-ID im Docstring, und alle betroffenen Referenzen in [`docs/GUIDE_Contract-Design.md`](../GUIDE_Contract-Design.md), [`CI_PLATFORM_STATUS.md`](../../CI_PLATFORM_STATUS.md), [`tests/test_lint.py`](../../tests/test_lint.py) und `test_meta_gate_rules.py` wurden im selben Zyklus synchronisiert:

| Historischer Herkunftsname | Neuer Domänenname (`afd365cc`) |
| :--- | :--- |
| `test_gate_1.py` | `test_canonical_imports_gate.py` |
| `test_gate_2.py` | `test_cross_product_gate.py` |
| `test_gate_3.py` | `test_lonely_negation_gate.py` |
| `test_ci_platform_stage1.py` | `test_cross_platform_isolation_and_limits.py` |
| `test_ci_platform_stage2.py` | `test_windows_launcher_relocation_and_paths.py` |
| `test_ci_platform_stage3.py` | `test_cross_platform_shebangs_and_typing.py` |
| `test_random_findings.py` | `test_pyvenv_codec_decontam_enforcement.py` |
| `test_bug_008_foot_and_ruleset.py` | `test_docframe_foot_and_ruleset.py` |
| `test_bug_010_balanced_links.py` | `test_docframe_balanced_links.py` |

* **Lektion:** Dateiname und Funktionsname beschreiben das **fachliche Gesetz** (*Was bricht, wenn dieser Test rot ist?*). Ticket-, Bug- und Sprint-IDs (`BUG-008`, `M-R1`) sind wertvoller Kontext für den **Docstring**, nicht für den Bezeichner.

---

#### `P8`: Misch-Referenzen auf ausgelagerte Experiment-Pakete

* **Befund (`afd365cc`):** `5` Tests im Kern-Arena-Verzeichnis `tests/tests_core/tests_arenas/` (ursprünglich in `test_ci_platform_stage1.py` und `test_ci_platform_stage3.py`) importierten bzw. prüften direkt die ausgelagerten Experiment-Pakete `cubie_benchmarks` und `ollama_agents`.
* **Vermutete Intention:** Bei der plattformübergreifenden Härtung von Launchern und Shebangs boten sich reale Skripte aus `experiments/` als praxisnahe Prüfobjekte an; die Tests landeten schlicht in derselben Datei wie die übrigen Plattform-Tests.
* **Reparatur:** Die `5` Experiment-Verträge wurden sauber aus `tests/tests_core/tests_arenas/` herausgelöst und in ein eigenes, existenzgeschütztes Meta-Modul [`tests/tests_meta/test_experiments_cross_platform_contracts.py`](../../tests/tests_meta/test_experiments_cross_platform_contracts.py) überführt. Damit enthält `tests/tests_core/` wieder `0` Experiment-Referenzen — während der bewusst verankerte Packaging-Guard `tests/wheel/*` und `test_wheel_slimming_contract.py` vollständig geschützt blieben (siehe Abschnitt 3).
* **Lektion:** Trenne Kern-Verträge (`tests_core/`) strikt von optionalen Experiment- oder Packaging-Verträgen (`tests_meta/`, `tests/wheel/`). Vor dem Verschieben von Tests immer zuerst nach Gegen-Verträgen (`test_wheel_slimming_contract.py`) greppen.

---

#### `P9`: Test-fremde Artefakte & tote Altlasten im Testbaum

* **Befund (`afd365cc`):** Im produktiven `tests/`-Baum lagen `17` test-fremde Berichte und Log-Dateien (`TGD_1.md`, `TESTBERICHT.md`, `FS_TESTBERICHT.md` sowie `14` Mitschnitte unter `results/*.txt`), ein leeres Verzeichnis `tests_vm_arena/`, ungenutzte Mock-Klassen (`DummyMapper`, `MockProcessor` in `test_basic_mp.py`) sowie veraltete Demo-Tests (`test_rbt_demo.py` mit bloßem `@pytest.mark.skip`, `test_ebt_demo.py`).
* **Vermutete Intention:** Während explorativer Testläufe wurden Protokolle und `pytest`-Ausgaben direkt neben dem jeweiligen Testordner abgelegt, um sie schnell zur Hand zu haben; nach Refactorings blieben ungenutzte Helfer zurück.
* **Reparatur:** Alle `17` historischen Berichte und Log-Dumps wurden verlustfrei per `git mv` nach `docs/misc/lake/legacy_test_reports/` archiviert (`docs/misc/lake` ist über `DOC_EXCLUDES` sauber vom `DocFrame`/`DocEnsurance`-Scan entkoppelt). Das leere `tests_vm_arena/` und die toten Mocks `DummyMapper`/`MockProcessor` wurden entfernt; `test_rbt_demo.py` und `test_ebt_demo.py` wurden bereinigt.
* **Lektion:** `tests/` enthält ausführbare Spezifikationen und minimale Test-Fixtures — keine Markdown-Berichte und keine Konsolen-Logs. Historische Protokolle gehören ins Archiv (`docs/misc/lake/`), nicht in die Test-Collection; ungenutzte Mocks verschwinden mit dem Refactoring, das sie überflüssig macht.

---

#### `P10`: Zeremonie-Inversion (`EBT(target=lambda: ...)` für triviale Werte-Checks)

* **Befund (`c3a99955`, `afd365cc`):** Ein AST-Scan fand `39` Stellen in `18` Dateien mit `EBT(target=lambda ...)`. Eine genaue Prüfung jeder einzelnen Stelle zeigte zwei klar trennbare Gruppen: `30` Stellen testeten tatsächlich `EBT`-Semantik, Isolation, Quantoren oder Reporter — aber `9` Stellen (in `test_default_collection_contract.py`, `test_reporting.py` und `test_rules_and_docframe.py`, zuzüglich der `4` Subprozess-Probes aus `RUN-001-2`) verpackten einen simplen `assert missing == []`-Check in einen mehrzeiligen `EBT(target=lambda: ...)`-Vertrag ohne Arena, ohne Quantor und ohne echten Trace-Mehrwert.
* **Vermutete Intention:** Übermotiviertes Dogfooding: Wer `qb-cubie` baut, neigt schnell zur Regel „jeder Test sollte ein `EBT` sein“. Doch ein Werkzeug ohne Kontext-Gewinn einzusetzen, verschleiert die eigentliche Prüfung und bläht Fehlermeldungen auf (vgl. [Clean-Code Pragmatismus](./Clean-Code-Pragmatism.md)).
* **Reparatur:** Alle `39` Stellen wurden einzeln auditiert: Die `9` reinen Zeremonie-Inversionen (plus `4` Probes aus `RUN-001-2`) wurden auf direktes, glasklares `pytest` vereinfacht; die `30` echten `EBT`-Verträge blieben unverändert bestehen.

Das folgende ausführbare Beispiel zeigt die klare Trennlinie: Ein reiner Mengen-Check braucht nur eine Zeile `assert`, während ein Dateisystem-Vertrag mit Isolation und Diff-Trace genau der Ort ist, an dem `EBT` + `TempFS` seine volle Stärke ausspielt:

```python
from pathlib import Path
from qb_cubie import EBT, TempFS, WorldState

# 1) Pragmatisches pytest pur: reiner Werte-/Mengen-Check ohne Isolation
expected_markers = {"ebt", "arena", "multiprocess"}
collected_markers = {"ebt", "arena", "multiprocess", "meta"}
missing = sorted(expected_markers - collected_markers)
assert not missing, f"Fehlende Marker: {missing}"

# 2) Echter EBT-Mehrwert: TempFS-Isolation + Dateisystem-Vertrag gegen Referenzdatei
ref = Path("expected.txt")
ref.write_text("ok", encoding="utf-8")


def write_report(name: str, text: str) -> str:
    Path(name).write_text(text, encoding="utf-8")
    return name


trace = EBT(
    target=write_report,
    pre=WorldState(args=("out.txt", "ok"), arena=TempFS()),
    post=WorldState(returns="out.txt", fs={"out.txt": ref}),
).run()

print(f"Direkt-Check missing={missing}")
print(f"EBT+TempFS evaluation={trace.evaluation} | host_leaked={Path('out.txt').exists()}")
```

<details>
<summary>Ergebnis</summary>

```text
Direkt-Check missing=[]
EBT+TempFS evaluation=True | host_leaked=False
```
</details>

* **Lektion:** Wähle das Prüfwerkzeug nach dem **fachlichen Bedarf**, nicht nach Dogma: Nutze `pytest` pur (+ `@pytest.mark.parametrize`) für direkte 1–3-Zeilen-Prüfungen und greife gezielt zu `EBT`, sobald Isolation (`TempFS`/`PyVenv`), Dateisystem-Diffs, Quantoren (`all`/`exists`), `expect`-Gegenproben oder strukturierte Traces echten Nutzen liefern.

---

## 3. Grenzen der Reparatur & korrigierte Fehlalarme

Gute Qualitätssicherung weiß genauso genau, **was sie nicht anfasst**, wie das, was sie repariert. Im Verlauf von `RUN-001` wurden vier wichtige Fehlalarme aus dem Vorlauf-Entwurf sauber korrigiert und fünf reale Beobachtungen im Produktionscode bewusst außerhalb des `src/ = 0`-Scopes dokumentiert:

### Korrigierte Audit-Fehlalarme (bewusst nicht blind „repariert“)

1. **`ISC004` war Stil, kein verschluckter Testfall:** Der erste Verdacht lautete, ungeklammerte Strings könnten Testfälle in Parametrisierungen still verschmolzen haben. Die Zeilenprüfung aller `9` Fundstellen widerlegte das (`0` verlorene Fälle); die Klammerung löste das Risiko trotzdem sauber präventiv.
2. **`tests/wheel/*` & `test_wheel_slimming_contract.py` sind geschützte Verträge:** Experiment-Referenzen im Wheel-Testbereich sind kein `P8`-Drift, sondern Teil des Packaging-Schutzvertrags (`scripts/check_wheel.py`), der sicherstellt, dass optionale Experiment-Pakete nicht ins Kern-Wheel rutschen. Sie blieben vollständig unangetastet.
3. **Keine versteckten Duplikate:** Die zunächst ähnlich wirkenden Paare `test_ebt_returns.py` vs. `test_ebt_contract_returns.py` sowie `test_doc_rules.py` / `test_doc_ensurance_rules.py` / `test_doc_rule_edge_cases.py` decken fachlich sauber getrennte Verantwortlichkeiten ab und wurden nicht künstlich zusammengelegt.
4. **Reguläre API-Attribute:** `EBT.MULTIPROCESSING` und `EBT.MULTIPROCESSORS` sind dokumentierte Klassenattribute und keine Altlasten.

### Beobachtete `src/`-Typ-Quirks (bewusst unangetastet unter `src/ = 0`)

Bei der MyPy-Vollabdeckung über `tests/**` (`RUN-001-3b`, `543cbe7b`) fielen fünf kleinere Typ-Unebenheiten in `src/` auf, die wegen der strikten `src/ = 0`-Schranke nicht still gepatcht, sondern als konkrete Follow-up-Hinweise für künftige Produktionscode-Zyklen festgehalten wurden:

| Symbol in `src/` | Beobachteter Typ-Quirk |
| :--- | :--- |
| `LintWaiver.path` | Typisiert als `str` statt `str \| Path` |
| `CodeSnippet.rules` | Akzeptiert zur Laufzeit `AstLinter`, statische Signatur ist enger gefasst |
| `DocReport.diagnostics` | `DiagnosticProtocol` deklariert `session_id` noch nicht im Protokoll |
| `RunTrace.traces` | Typisiert als `list \| None` statt garantiert `list` nach abgeschlossenem Lauf |
| `EBT._generate_diff` | Typisiert als `dict[Path, Path]` trotz unterstützter `PureWindowsPath`-Pfade |

### Beifang außerhalb des Test-Scopes (`DocFrame`)

Beim Schreiben von `CUBIE_DOC_FRAME_2`-Headern fiel ein Scanner-Quirk in `DirectiveSpanScanner` auf: ASCII-`->` innerhalb gequoteter Attribute (z. B. `model="A -> B"`) bricht das öffnende Tag-Regex `([^>]*)` und meldet fälschlich `DOCFRAME-MISSING`. Da `DocFrame` gemäß Fokus-Schutz (`E9`) eingefroren bleibt, ist dieser Befund mit Reproduktion und Unicode-Workaround (`→`) transparent als **`[BUG-013]`** in [`KNOWN_ISSUES.md`](../../KNOWN_ISSUES.md) dokumentiert.

---

## 4. Checkliste für neue Tests (Menschen & KI-Agenten)

Bevor du neue Tests in `qb-cubie` committest, prüfe kurz diese neun Punkte:

- [ ] **Falsifizierbar (`P1`):** Wirft der Test bei defektem Verhalten tatsächlich rot? Kein `EBT(..., reporter=None).run()` ohne sofortige `assert`-Auswertung auf `trace.evaluation`!
- [ ] **Marker & Profil (`P2`):** Liegt der neue Test im passenden Subsystem-Ordner, greift der richtige Auto-Marker in [`tests/conftest.py`](../../tests/conftest.py), und sind langsame/Subprozess-Tests als `slow` markiert?
- [ ] **Statische Hygiene ohne Suppression (`P3`, `P11`):** Sind `Ruff`, `Pylint`, `MyPy` und `SourceLinter` (`tests/test_lint.py`) mit **`0` Inline-Suppressions** grün? Nutze `assert x is not None` und (nur für bewusste `STATE-GUARD`-Negativtests) `cast(Any, ...)`.
- [ ] **Explizite Mehrzeiler (`P4`):** Sind absichtliche mehrzeilige Strings in Listen/Tupeln explizit geklammert `("...\n" "...")`?
- [ ] **Direkte Importe nach `PHASE_GREEN` (`P5`):** Wurden temporäre `_load_symbol`/`import_module`-Krücken durch normale Importe ersetzt (außer der Vertrag prüft selbst Lazy-Import/Isolation)?
- [ ] **Eindeutige Testdoppel (`P6`):** Verschattet keine lokale Hilfsklasse eine öffentliche `qb_cubie`-Klasse?
- [ ] **Domänen- statt Herkunftsnamen (`P7`):** Erklären Datei- und Funktionsname den fachlichen Vertrag, während Ticket-/Bug-IDs im Docstring stehen?
- [ ] **Saubere Grenzen & sauberer Baum (`P8`, `P9`):** Keine Experiment-Imports in `tests/tests_core/`, keine Berichte oder `.txt`-Logs in `tests/` (dafür gibt es `docs/misc/lake/`).
- [ ] **Werkzeug-Pragmatismus (`P10`):** Direkter 2-Zeilen-Check als `pytest` pur; `EBT` dort, wo Isolation, FS-Diffs, Quantoren oder Traces echten Wert liefern.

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
[↦ | Entwicklerdokumentation | ↤](../dev/README.md)  
[↦ | Core-Internals | ↤](../dev/core/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | Clean-Code Pragmatismus | ↤](./Clean-Code-Pragmatism.md)  
[↦ | Die Suchmaschine von Babel: eine Metapher | ↤](./Die-Suchmaschine-von-Babel.md)  
[↦ | Erweitertes Property-Based Testing: konzeptionelle Einordnung | ↤](./Erweitertes-PBT.md)  
[↦ | FP-OOP-Isomorphismus | ↤](./FP-OOP-Isomorphismus.md)  
[↦ | Lektionen aus der Testsuite-Reparatur (`RUN-001`) | ↤](./LESSONS_Test-Suite-Repair.md)  

</div>
<!-- /qb:frame -->
