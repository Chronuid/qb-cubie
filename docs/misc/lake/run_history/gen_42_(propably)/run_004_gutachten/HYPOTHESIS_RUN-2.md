<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese: PEP-561-Marker `py.typed` & Consumer-Smoke-Check (`RUN-2` — `E3`, `M2`, `H-D4`, `BUG-012`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~05:05 (CET)
- **Synthesebasis:** `RUN-2.md`, `docs/misc/runs/RUN-004.md`, `pyproject.toml`, `MANIFEST.in`, `src/qb_cubie/__init__.py`, `scripts/check_wheel.py`, `tests/wheel/smoke_installed.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `KNOWN_ISSUES.md`, `GUTACHTEN.md`, `tests/conftest.py`, `tests/test_lint.py`, `tests/test_styleguide.py`, `tests/tests_core/tests_arenas/test_ci_platform_stage1.py`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `b8080a83`)
- **Git-Log:** `b8080a83` ("docs(release): close BUG-011 and document CI-gated release workflow")

---

```text
Knoten:       NODE_HYPOTHESIS (Modus A: Pre-Red-Entwurf)
Run / Zyklus: run_004_gutachten/RUN-2 (PEP-561-Marker py.typed & Consumer-Smoke-Check: E3, M2, H-D4, BUG-012)
Scope:        Rein dokumentarischer Entwurf (0 Änderungen an src/, tests/, pyproject.toml, scripts/, .github/, produktiven docs/)
Pre-Flight:   Working Tree sauber bzgl. produktiver Pfade (HEAD b8080a83; nur Klasse-1/2-Laufartefakte unter docs/misc/runs/)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary) & Decision Record (`E10`)

- **Ist-Befund (`[FAKT]`):**
  1. In `../../../../../../src/qb_cubie` existiert keine PEP-561-Markerdatei `py.typed` (nur `__init__.py`, `__main__.py`, `cli.py`, `core/`). In [`pyproject.toml`](../../../../pyproject.toml) ist `[tool.setuptools] include-package-data = false` aktiv, und `[tool.setuptools.package-data]` listet bislang ausschließlich `"cubie_benchmarks" = ["data/**/*"]`. Ein empirisch gebauter Wheel-Abzug (`uv build --wheel --offline`) enthält `517` Einträge, davon `0` Treffer für `py.typed` (`BUG-012`, `M2`).
  2. In einem isolierten Consumer-Venv (ohne `py.typed`) scheitert `mypy` mit minimaler Standard-Konfiguration deterministisch mit Exit `1`: `error: Skipping analyzing "qb_cubie": module is installed, but missing library stubs or py.typed marker [import-untyped]`.
  3. **Empirisch verifizierte Plattform-Kante (`[FAKT]`):** [`../../../../../../scripts/check_wheel.py`](../../../../../../scripts/check_wheel.py) läuft in [`../../../../../../.github/workflows/ci.yml`](../../../../../../.github/workflows/ci.yml) auf `ubuntu-24.04`, `macos-15` **und** `windows-2022`. Auf Windows existiert `/dev/null` nicht; `mypy --config-file <nicht-existent>` bricht hart mit Exit `2` ab (`Cannot find config file`), und selbst unter Linux erzeugt `--config-file /dev/null` die Stderr-Warnung `/dev/null: No [mypy] section in config file`. Eine im isolierten Temp-`root` erzeugte minimale Konfigurationsdatei `consumer_mypy.ini` mit exakt `[mypy]\n` liefert dagegen auf allen drei Betriebssystemen identische strenge PEP-561-Semantik (`follow_untyped_imports = False`) bei Exit `0` und leerem `stderr` (analog zu [`../../../../../../tests/test_lint.py`](../../../../../../tests/test_lint.py)).
  4. **Empirische sdist-$\to$-Wheel-Prüfung (`[FAKT]`):** Trotz `include-package-data = false` und vorhandener [`MANIFEST.in`](../../../../../../MANIFEST.in) nimmt `setuptools` bei `[tool.setuptools.package-data] "qb_cubie" = ["py.typed"]` eine 0-Byte-Datei `../../../../../../src/qb_cubie/py.typed` sowohl ins `.tar.gz`-sdist als auch in das aus dem sdist gebaute `.whl` (`qb_cubie/py.typed`, `0` Bytes) auf. [`MANIFEST.in`](../../../../MANIFEST.in) muss nicht geändert werden.
- **Standard-Empfehlung:** **Option B** — Anlage der leeren 0-Byte-Datei `../../../../../../src/qb_cubie/py.typed`, Eintrag `"qb_cubie" = ["py.typed"]` unter `[tool.setuptools.package-data]` (plus PyPI-Trove-Classifier `"Typing :: Typed"`), Integration von drei modularen, unit-testbaren Verifikationsfunktionen direkt in [`scripts/check_wheel.py`](../../../../scripts/check_wheel.py) (Fail-Fast-`zipfile`-Check, Core-Basis-Export-Check und Consumer-`mypy`-Check im bestehenden `[linters]`-Profil inkl. `[assignment]`-Gegenprobe), **`0` Änderungen an [`tests/wheel/smoke_installed.py`](../../../../tests/wheel/smoke_installed.py)** (strikte `PM1`-Wahrung in `PHASE_GREEN`) sowie ein schneller, 100 % offline-fähiger Vertragstest [`tests/tests_meta/test_pep561_packaging_contract.py`](../../../../tests/tests_meta/) (`fast`, < 3 s) in `PHASE_RED`.

### Decision Record (`E10` — 7 Zeilen)

1. **Gewählt (Option B):** `../../../../../../src/qb_cubie/py.typed` (0 Bytes) + `[tool.setuptools.package-data] "qb_cubie" = ["py.typed"]` + modulare Consumer-Checks direkt in `scripts/check_wheel.py`, weil alle drei Prüfschichten (Wheel-ZIP, Basis-Exports, Consumer-`mypy`) ohne zweites Venv, ohne zusätzliche Netzwerk-Downloads und mit `0` Diff in `tests/` während `PHASE_GREEN` (`PM1`) abgesichert werden.
2. **Verworfen (Option A — nur Datei/TOML ohne Consumer-`mypy`):** Scheitert an `H-D4`/`M2` (Subsumtionsfehler: Dateipräsenz im ZIP beweist keine fehlerfreie PEP-561-Typauflösung in externen Projekten).
3. **Verworfen (Option C — separates Venv + Umbau `../../../../../../tests/wheel/smoke_installed.py` + `uv build` in `pytest`):** Verdoppelt Installationszeit in der 6-fach CI-Matrix, kollidiert mit `PM1` (und fehlender `pytest`-Discovery für `smoke_installed.py`), und birgt ein Offline-Build-Risiko im CI-`tests`-Job (`setuptools` fehlt in `[dependency-groups] dev`).
4. **Windows-/POSIX-Parität (`E2`):** `consumer_mypy.ini` (`[mypy]\n`) im isolierten Venv-`root` statt hartcodiertem `--config-file /dev/null` verhindert den CI-`windows-2022`-Exit-2-Crash und beseitigt POSIX-`stderr`-Warnungen bei identischer strenger Standard-Semantik.
5. **Anti-Vacuous-Pass (`E3`/`E4`):** Der Consumer-`mypy`-Check kombiniert `import qb_cubie` (`rc=0`), Basis-Export-Nutzung (`rc=0`) und eine Negativ-Gegenprobe (`bad: int = EBT(...)` $\to$ `rc=1` mit `[assignment]`); die Basis-Exports prüfen eine explizite Mindestmenge per `issubset` (vorwärtskompatibel zu `RUN-6`, ohne neue Exports vorwegzunehmen).
6. **Offline-Testbarkeit (`E6`):** `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` prüft `src/qb_cubie/py.typed`, `pyproject.toml` (`tomllib`), synthetische `.whl`-ZIPs und eine reale Offline-Consumer-`mypy`-Probe im piplosen Temp-Venv (`~1–2 s`, `fast`-Profil, kein `uv build`).

---

## 1. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

| Kriterium | Option A: Minimal-Eingriff (nur `py.typed` + `package-data`, kein Consumer-`mypy`) | **Option B (Empfohlen): `py.typed` + modulare Consumer-Checks direkt in `../../../../../../scripts/check_wheel.py` + Offline-Vertragstest** | Option C: Separates Consumer-Venv + Umbau `../../../../../../tests/wheel/smoke_installed.py` + `uv build` in `pytest` |
| :--- | :--- | :--- | :--- |
| **Mechanismus** | `../../../../../../src/qb_cubie/py.typed` + `package-data`; `check_wheel.py` bleibt unverändert oder prüft nur `zipfile`. | `py.typed` + `package-data`; `check_wheel.py` erhält 3 exportierte Hilfsfunktionen (ZIP-Check vor Venv, Core-Export-Check, Consumer-`mypy` im bestehenden `[linters]`-Profil). `smoke_installed.py` bleibt unverändert. | `check_wheel.py` erstellt ein zweites Venv nur für `mypy`; `smoke_installed.py` erhält PEP-561-Tests; `../../../../../../tests` baut per `uv build` ein echtes Wheel. |
| **Deckt `M2` / `H-D4` vollständig ab?** | `[BLOCKER]` Nein — nur statische Dateipräsenz, kein echtes externes `mypy`-Orakel. | **Ja (vollständig):** ZIP-Inhalt + Core-Exports + echtes Consumer-`mypy` inkl. Negativ-Gegenprobe (`[assignment]`). | Ja, aber redundant über zwei Dateien verteilt. |
| **CI-Laufzeit & Matrix-Robustheit (Linux/macOS/Windows)** | Minimal, aber blind gegen Typ-Regressionen. | **Optimal:** +~2 s im bestehenden `[linters]`-Venv; `consumer_mypy.ini` läuft sauber auf allen 3 OS. | `[RISIKO]` Zweites Venv + erneutes `pip install` auf 6 Matrix-Jobs (+30–90 s/Job); `uv build` im `tests`-Job ohne `setuptools` riskant. |
| **`PM1`-Konformität (`tests/ = 0` in `PHASE_GREEN`)** | Wahrbar. | **100 % strikt gewahrt:** `../../../../../../tests/wheel/smoke_installed.py` bleibt unberührt (`0` Diff unter `tests/` in `PHASE_GREEN`). | `[RISIKO]` Edits an `../../../../../../tests/wheel/smoke_installed.py` verletzen `PM1` in Green oder sind in `PHASE_RED` nicht per `pytest -q` ausführbar. |
| **Offline-Determinismus in `PHASE_RED`** | Hoch (nur Dateisystem/TOML). | **Hoch (< 3 s):** Dateisystem + `tomllib` + synthetische `.whl`-ZIPs + piploses Temp-Venv (`sys.executable -m mypy --python-executable`). | `[BLOCKER]` `uv build` benötigt im CI-`tests`-Job Netzwerk für `setuptools>=77`. |
| **Vorwärtskompatibilität (`RUN-3` & `RUN-6`)** | Neutral. | **Sehr hoch:** `verify_wheel_typing_marker` passt direkt neben den `RUN-3`-Manifest-Check; `issubset`-Export-Check bricht `RUN-6` nicht. | Mittel (höhere Kopplung an `smoke_installed.py`). |

---

## 2. Falsifizierbare Kernhypothesen (`H1`–`H5`)

### `H1` — PEP-561-Auslieferung trotz `include-package-data = false` und vorhandener `MANIFEST.in`

- **Beobachteter Ist-Befund (`[FAKT]`):** `../../../../../../src/qb_cubie/py.typed` fehlt vollständig. [`pyproject.toml`](../../../../pyproject.toml) setzt `[tool.setuptools] include-package-data = false` (Zeile 54) und listet unter `[tool.setuptools.package-data]` (Zeilen 66–67) lediglich `"cubie_benchmarks" = ["data/**/*"]`. Im empirischen Offline-Build (`uv build --wheel --offline`) fehlen `py.typed`-Einträge im erzeugten `qb_cubie-0.1.5-py3-none-any.whl` komplett (`0` von `517` Einträgen).
- **Hypothese & Ziel-Skizze (`Soll`):** Eine leere 0-Byte-Datei `../../../../../../src/qb_cubie/py.typed` in Verbindung mit `"qb_cubie" = ["py.typed"]` unter `[tool.setuptools.package-data]` (bei unverändertem `include-package-data = false` und unveränderter [`MANIFEST.in`](../../../../MANIFEST.in)) bewirkt im realen CI-Build (`uv build --python python`: erst `.tar.gz`-sdist, dann `.whl` aus dem sdist), dass `qb_cubie/py.typed` exakt als 0-Byte-Datei im gebauten Wheel landet.
- **Gegenhypothese / Risiko (`[RISIKO]`):** (a) Nicht-leerer Inhalt in `py.typed` (z. B. `partial\n` oder versehentlicher Kommentar) würde PEP-561-Typprüfung abschwächen oder ungültig machen; (b) ein Tippfehler im Paket-Key (`"qb-cubie"` statt `"qb_cubie"`) würde still ignoriert, ohne dass `setuptools` den Build abbricht; (c) eine `src`-Verzeichnis-Prüfung (`test_styleguide.py` / `test_lint.py`) könnte theoretisch an Nicht-`.py`-Dateien scheitern (bereits empirisch widerlegt: `tests/conftest.py:105` filtert strikt `name.endswith(".py")`).
- **Objektives Falsifikationskriterium:** Widerlegt, wenn (a) `../../../../../../src/qb_cubie/py.typed` nicht als reguläre 0-Byte-Datei existiert, (b) `tomllib.loads(pyproject.toml)["tool"]["setuptools"]["package-data"]["qb_cubie"]` nicht `"py.typed"` enthält, oder (c) `verify_wheel_typing_marker(wheel)` im real gebauten Wheel `qb_cubie/py.typed` nicht mit `len(data) == 0` vorfindet.

### `H2` — Plattformübergreifender Consumer-`mypy`-Check im isolierten `[linters]`-Venv

- **Beobachteter Ist-Befund (`[FAKT]`):** [`../../../../../../scripts/check_wheel.py`](../../../../../../scripts/check_wheel.py) baut in `main()` genau ein isoliertes Venv außerhalb von `PROJECT_ROOT` und durchläuft sequenziell die Profile `"core"`, `"linters"` und `"benchmarks"`. Im `"linters"`-Durchlauf (Zeile 99) wird `f"{wheels[0]}[linters]"` installiert, wodurch exakt das im Wheel deklarierte `mypy>=2.4.1,<3` im isolierten Venv zur Verfügung steht — ohne Host-`PATH`-Leck (`build_wheel_environment` isoliert `PATH`, strippt `PYTHON*`/`PYTEST*`/`QB_CUBIE_*`/`CUBIE_*` und ruft Python mit `-I` auf). Ein harter Aufruf von `--config-file /dev/null` erzeugt unter Linux eine `stderr`-Warnung (`No [mypy] section in config file`) und schlägt auf `windows-2022` mangels `/dev/null` mit Exit `2` fehl.
- **Hypothese & Ziel-Skizze (`Soll`):** Eine neue, modular exportierte Funktion `verify_consumer_mypy(...)` in `../../../../../../scripts/check_wheel.py`, aufgerufen im `"linters"`-Profil nach `pip check`, schreibt eine minimale leere Konfigurationsdatei `consumer_mypy.ini` (`"[mypy]\n"`) in `root` (außerhalb des Checkouts) und führt im isolierten Venv drei Prüfungen gegen das installierte Wheel aus:
  1. `import qb_cubie` $\to$ Exit `0`, kein `[import-untyped]`;
  2. `from qb_cubie import ...` (aktuelle öffentliche Basis-Exports + typisierte `WorldState`/`EBT`-Konstruktion) $\to$ Exit `0`;
  3. Negativ-Gegenprobe `bad: int = EBT(...)` $\to$ Exit `1` mit `[assignment]` (und nicht `[import-untyped]`).
- **Gegenhypothese / Risiko (`[RISIKO]`):** Würde `mypy` aus Versehen die Repository-Konfiguration oder ein implizites `follow_untyped_imports = true` / `ignore_missing_imports = true` erben, könnte der Positiv-Check trotz fehlendem `py.typed` grün bleiben (*Vacuous Pass*). Zudem könnten fehlende Typ-Stubs transitiver Abhängigkeiten im installierten Wheel unerwartete Fehler werfen (bereits empirisch in Probe 2, 3 und 5 mit `rc=0` — sogar unter `--strict` — vorab geprüft; im realen Wheel-Lauf zusätzlich verifiziert).
- **Objektives Falsifikationskriterium:** Widerlegt, wenn (a) der Check gegen ein installiertes `qb_cubie` **ohne** `py.typed` nicht mit `[import-untyped]` (`rc != 0`) fehlschlägt, (b) der Check **mit** `py.typed` nicht `rc == 0` liefert, (c) die Negativ-Gegenprobe `bad: int = EBT(...)` nicht `rc == 1` mit `[assignment]` liefert, oder (d) `build_consumer_mypy_command` ein hartcodiertes `"/dev/null"` statt einer echten Config-Datei verwendet.

### `H3` — Explizite Mindestmenge öffentlicher Basis-Exports im installierten Wheel (ohne `RUN-6`-Vorgriff)

- **Beobachteter Ist-Befund (`[FAKT]`):** [`../../../../../../src/qb_cubie/__init__.py`](../../../../../../src/qb_cubie/__init__.py) exportiert aktuell `36` Symbole in `__all__` (u. a. `EBT`, `WorldState`, `UNSPECIFIED`, `ExceptionExpectation`, `TagMetadata`, `ReviewTrace`, `ReviewTraceReporter`, `JsonReporter`, `PytestReporter`, `RemoteException`, `PickleCodec`, `CloudpickleCodec`, `MSGspecCodec`, `TempFS`, `PyVenv`, `DeviceResources`, `ebt`, `multiprocessors`, `protocols`, `rbt`, `reporter`, `Linter`, `LinterDiagnostic`, `AstLinter`, `SourceRule`, `SourceLinter`, `CstRule`, `CstLinter`, `Pylint`, `MyPy`, `Ruff`, `NoInlineSuppressionRule`, `NoCrossProductRule`, `NoLonelyNegationRule`, `TagContractRule`). [`../../../../../../scripts/check_wheel.py`](../../../../../../scripts/check_wheel.py) prüft im Core-Only-Check (Zeilen 91–95) bislang nur `qb_cubie.EBT` und `qb_cubie.WorldState`, während [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py) (Zeile 40) nur selbstreferenziell `all(hasattr(qb_cubie, name) for name in qb_cubie.__all__)` prüft. Neue Top-Level-Exports wie `RBT`, `HeadlessReviewer`, `HumanReviewer`, `RunTrace`, `ArenaBuilder` und `DocEnsurance` gehören laut [`RUN-2.md`](RUN-2.md) und [`RUN-004.md`](../RUN-004.md) strikt erst zu `RUN-6`.
- **Hypothese & Ziel-Skizze (`Soll`):** Eine Konstante `REQUIRED_PUBLIC_BASE_EXPORTS: tuple[str, ...]` in `../../../../../../scripts/check_wheel.py` (eine kohärente, vollständig aus dem aktuellen `qb_cubie.__init__.__all__` abgeleitete Kern-Menge) und eine Hilfsfunktion `verify_installed_public_exports(...)` stellen im Core-Only-Venv sicher, dass `set(REQUIRED_PUBLIC_BASE_EXPORTS).issubset(qb_cubie.__all__)` **und** alle diese Symbole als Attribute auf `qb_cubie` auflösbar sind.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Eine exakte Gleichheitsprüfung `set(qb_cubie.__all__) == set(REQUIRED_PUBLIC_BASE_EXPORTS)` würde den späteren `RUN-6`-Zyklus beim Ergänzen neuer Top-Level-Exports unnötig brechen. Umgekehrt würde das Vorwegnehmen eines `RUN-6`-Symbols (`RBT`, `RunTrace`, …) bereits `RUN-2` rot brechen und die Scope-Schranke verletzen.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn (a) `REQUIRED_PUBLIC_BASE_EXPORTS` ein Symbol enthält, das heute nicht in `qb_cubie.__init__.__all__` steht, (b) ein Basis-Symbol wie `EBT`, `WorldState`, `TempFS`, `PyVenv`, `AstLinter`, `MyPy` oder `Ruff` fehlt, oder (c) das Entfernen eines Pflicht-Exports aus `__all__` nicht deterministisch abgefangen wird.

### `H4` — Strikte `PM1`-Wahrung durch Verzicht auf Änderungen an `../../../../../../tests/wheel/smoke_installed.py`

- **Beobachteter Ist-Befund (`[FAKT]`):** [`../../../../../../tests/wheel/smoke_installed.py`](../../../../../../tests/wheel/smoke_installed.py) liegt unter `../../../../../../tests` und vermeidet gemäß eigenem Docstring (Zeilen 3–4) bewusst die normale Repository-`pytest`-Discovery. Gleichzeitig verbietet Prozess-Mutant `PM1` in [`DEV-GUIDE_TGD-Workflow.md`](../../../dev/DEV-GUIDE_TGD-Workflow.md) jede Änderung an `tests/**/*.py` während `PHASE_GREEN` (`git diff --name-only` muss `0` Dateien unter `tests/**/*.py` ausweisen).
- **Hypothese & Ziel-Skizze (`Soll`):** Da `../../../../../../scripts/check_wheel.py` die komplette Wheel-Verifikation orchestriert und sowohl den `zipfile`-Check, den Core-Export-Check als auch den `[linters]`-Consumer-`mypy`-Check direkt in eigenständigen, von `main()` aufgerufenen Funktionen ausführen kann, bleibt `tests/wheel/smoke_installed.py` unverändert (`0` Diff in `tests/` in `PHASE_GREEN`).
- **Gegenhypothese / Risiko (`[RISIKO]`):** Falls `../../../../../../scripts/check_wheel.py` die neuen Funktionen zwar definiert, aber in `main()` vergisst aufzurufen, wären Unit-Tests auf den Einzelfunktionen grün, während CI keinen echten Wheel-Check ausführt.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `main()` in `../../../../../../scripts/check_wheel.py` eine der drei Funktionen (`verify_wheel_typing_marker`, `verify_installed_public_exports`, `verify_consumer_mypy`) nicht verbindlich aufruft (abgesichert durch dedizierten Wiring-Vertragstest `M-P7`) oder wenn `PHASE_GREEN` irgendeine Datei unter `tests/` modifiziert.

### `H5` — Schnelle, 100 % offline-fähige `PHASE_RED`-Vertragstests ohne `setuptools`-Build-Abhängigkeit

- **Beobachteter Ist-Befund (`[FAKT]`):** Im lokalen `.venv` (und im CI-`tests`-Job nach `uv sync --locked --group dev`) ist `setuptools` nicht installiert (`PackageNotFoundError: setuptools`), `mypy==2.4.1` hingegen schon. Das Standard-Testprofil (`pytest -m 'not slow'`) soll schnell und ohne Netzwerk laufen. Empirisch dauert eine vollständige Offline-PEP-561-`mypy`-Probe im piplosen Temp-Venv (`venv.EnvBuilder(with_pip=False, symlinks=os.name != "nt")` + Kopie von `../../../../../../src/qb_cubie` in dessen `sysconfig.get_path('purelib')` + `sys.executable -m mypy --config-file <empty_mypy.ini> --python-executable <vpy> --no-incremental --cache-dir <tmp>`) exakt `0.54 s` (ohne `py.typed`, `rc=1` `[import-untyped]`) bzw. `0.99 s` (mit `py.typed`, `rc=0`).
- **Hypothese & Ziel-Skizze (`Soll`):** Eine einzige neue Meta-Testdatei `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` (`pytestmark = pytest.mark.meta`, automatisch `fast` durch [`tests/conftest.py`](../../../../tests/conftest.py)) deckt alle Mutanten `M-P1` bis `M-P7` in `< 3 s` Laufzeit 100 % offline und plattformunabhängig ab — inklusive der realen End-to-End-`mypy`-Consumer-Probe gegen `src/qb_cubie` im isolierten piplosen Venv.
- **Gegenhypothese / Risiko (`[RISIKO]`):** (a) Auf Windows liegt der Venv-Interpreter unter `Scripts/python.exe` statt `bin/python` und `symlinks` muss `os.name != "nt"` sein; (b) ohne `--cache-dir <tmp>` und `--no-incremental` könnte `mypy` veraltete Cache-Einträge aus `.mypy_cache` im Repo-Root lesen; (c) ohne `cwd=tmp_path` könnte `mypy` `../../../../../../src/qb_cubie` im Arbeitsverzeichnis statt im isolierten Venv-`site-packages` finden!
- **Objektives Falsifikationskriterium:** Widerlegt, wenn die Testdatei in `PHASE_RED` nicht deterministisch rot schlägt (insbesondere `M-P1`, `M-P2`, `M-P3`, `M-P4`, `M-P5`, `M-P6`, `M-P7`), Netzwerk benötigt, `cwd=PROJECT_ROOT` an `mypy` übergibt oder das Fast-Laufzeitbudget deutlich überschreitet.

---

## 3. Konkrete Architektur- & Schnittstellen-Spezifikation

### 3.1 Paketierungs-Änderungen (`../../../../../../src/qb_cubie/py.typed` & `pyproject.toml`)

1. **`../../../../../../src/qb_cubie/py.typed`:** Neu anlegen als exakt **0 Byte** große, reguläre Datei (`b""`), gemäß PEP 561 für vollständig typisierte Distributionen.
2. **`../../../../../../pyproject.toml`:**
   - `[tool.setuptools]` bleibt unverändert bei `include-package-data = false`.
   - `[tool.setuptools.package-data]` wird um `"qb_cubie" = ["py.typed"]` ergänzt (bestehender Eintrag `"cubie_benchmarks" = ["data/**/*"]` bleibt bis `RUN-3` unangetastet):

```toml
[tool.setuptools.package-data]
"qb_cubie" = ["py.typed"]
"cubie_benchmarks" = ["data/**/*"]
```

   - `[project].classifiers` wird gemäß Standard-Empfehlung `E7` um `"Typing :: Typed"` ergänzt:

```toml
classifiers = [
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Operating System :: OS Independent",
    "Topic :: Software Development :: Testing",
    "Typing :: Typed",
]
```

3. **`MANIFEST.in`:** Bleibt unverändert (`0` Diff).

### 3.2 Ablauf- & Funktions-Design in `../../../../../../scripts/check_wheel.py`

```mermaid
flowchart TD
    S["main(wheel_dir)"] --> W1["1. Wheel eindeutig aufloesen (qb_cubie-*.whl)"]
    W1 --> W2["2. Fail-Fast ZIP-Check: verify_wheel_typing_marker(wheel)"]
    W2 --> W3["3. Frisches Venv ausserhalb PROJECT_ROOT + build_wheel_environment(...)"]
    W3 --> W4["4. Core-Profil: pip install wheel + pip check"]
    W4 --> W5["5. Core-Check + verify_installed_public_exports(...)"]
    W5 --> W6["6. pytest installieren + core smoke_installed.py"]
    W6 --> W7["7. linters-Profil: pip install wheel[linters] + pip check"]
    W7 --> W8["8. Consumer-MyPy-Check: verify_consumer_mypy(python, root, env)"]
    W8 --> W9["9. linters smoke_installed.py"]
    W9 --> W10["10. benchmarks-Profil: unveraendert"]
```

**Geplante, sauber typisierte, unit-testbare Bausteine in `../../../../../../scripts/check_wheel.py`:**

| Symbol | Verantwortung & Vertrag | Warum genau so? |
| :--- | :--- | :--- |
| `REQUIRED_PUBLIC_BASE_EXPORTS: tuple[str, ...]` | Feste Mindestmenge aktueller öffentlicher Basis-Exports aus `src/qb_cubie/__init__.py::__all__`: `("EBT", "WorldState", "UNSPECIFIED", "ExceptionExpectation", "TagMetadata", "ReviewTrace", "ReviewTraceReporter", "JsonReporter", "PytestReporter", "RemoteException", "PickleCodec", "CloudpickleCodec", "MSGspecCodec", "TempFS", "PyVenv", "DeviceResources", "Linter", "LinterDiagnostic", "AstLinter", "SourceRule", "SourceLinter", "CstRule", "CstLinter", "Pylint", "MyPy", "Ruff", "NoInlineSuppressionRule", "NoCrossProductRule", "NoLonelyNegationRule", "TagContractRule")`. | Deckt alle stabilen öffentlichen Klassen/Symbole aus `qb_cubie.__init__` ab, ohne interne Modul-Re-Exports oder künftige `RUN-6`-Exports (`RBT`, `RunTrace`, …) vorwegzunehmen. |
| `verify_wheel_typing_marker(wheel_path: Path) -> None` | Öffnet `wheel_path` per `zipfile.ZipFile`; prüft `"qb_cubie/py.typed" in zf.namelist()` **und** `zf.read("qb_cubie/py.typed") == b""`; wirft bei Verstoß `RuntimeError` mit präziser Diagnose (fehlender Eintrag vs. unerwarteter Inhalt). | Fail-Fast vor Venv-Erstellung (< 10 ms); 100 % offline mit synthetischen `.whl`-ZIPs in `pytest` prüfbar; nahtlos erweiterbar in `RUN-3`. |
| `build_public_exports_probe(exports: tuple[str, ...] = REQUIRED_PUBLIC_BASE_EXPORTS) -> str` | Erzeugt den Python-`-c`-Prüfausdruck für das installierte Core-Venv: prüft `set(exports).issubset(qb_cubie.__all__)`, `all(hasattr(qb_cubie, name) for name in exports)` und minimale `EBT`-Ausführung. | Trennt Test-Snippet sauber von Subprozess-Ausführung; verhindert `Vacuous Pass` bei schrumpfendem `__all__` und bleibt per `issubset` vorwärtskompatibel zu `RUN-6`. |
| `verify_installed_public_exports(python: Path, *, cwd: Path, env: dict[str, str], timeout: int = 300) -> None` | Führt `[str(python), "-I", "-c", build_public_exports_probe()]` aus (`check=True`). | Prüft reale Importierbarkeit im Core-Venv noch vor Installation von `pytest` oder Extras. |
| `build_consumer_mypy_command(python: Path, *, config_file: Path, cache_dir: Path, snippet: str, target_python: Path | None = None) -> list[str]` | Baut `[str(python), "-I", "-m", "mypy", "--config-file", str(config_file), "--cache-dir", str(cache_dir), "--no-incremental", ...]` (+ optional `--python-executable <target_python>`) + `["-c", snippet]`. | Keine hartcodierten `/dev/null`-Pfade; kein `follow_untyped_imports` / `ignore_missing_imports`; durch optionales `target_python` auch direkt im offline piplosen Temp-Venv wiederverwendbar. |
| `verify_consumer_mypy(python: Path, *, work_dir: Path, env: dict[str, str], target_python: Path | None = None, timeout: int = 300) -> None` | Schreibt `config_file = work_dir / "consumer_mypy.ini"` mit `"[mypy]\n"` und `cache_dir = work_dir / "mypy-consumer-cache"`. Führt drei Subprozess-Checks mit `cwd=work_dir` aus:<br/>1. **Import-Check:** `import qb_cubie` $\to$ `returncode == 0` (bei Fehler `RuntimeError` inkl. `stdout`/`stderr`).<br/>2. **Basis-Export-Typcheck:** `from qb_cubie import EBT, WorldState, TempFS, PyVenv, AstLinter, CstLinter, MyPy, Pylint, Ruff` + typisierte Konstruktion (`ws: WorldState = WorldState(args=([1, 2],), returns=3); case: EBT = EBT(target=sum, pre=ws, post=ws)`) $\to$ `returncode == 0`.<br/>3. **Negativ-Gegenprobe:** `from qb_cubie import EBT, WorldState; case = EBT(target=sum, pre=WorldState(args=([1, 2],)), post=WorldState(returns=3)); bad: int = case` $\to$ muss `returncode == 1` **und** `"[assignment]"` in `stdout` liefern (und **nicht** `"[import-untyped]"`). | Beweist end-to-end: (1) PEP-561-Marker greift ohne Zusatzkonfiguration, (2) öffentliche Basis-Exports sind typgeprüft auflösbar, (3) `mypy` löst `EBT` tatsächlich als präzisen Typ (nicht `Any`) auf. |

**Wichtige Detail-Beobachtung für `../../../../../../scripts/check_wheel.py`:**
- `build_wheel_environment(...)` bleibt in Signatur und Rückgabe **100 % unverändert**, sodass der bestehende Windows-Isolationstest in [`../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py`](../../../../../../tests/tests_core/tests_arenas/test_ci_platform_stage1.py) (Zeile 411) ungebrochen grün bleibt.
- `../../../../../../scripts/check_wheel.py` nutzt ausschließlich Python-Stdlib (neu nur `zipfile`), bleibt also konsistent zu Zeile 4 des Modul-Docstrings (*"Only the standard library is needed to run this script"*).

### 3.3 Abgrenzung der `PHASE_RED`-Testdatei & `../../../../../../tests/wheel/smoke_installed.py`

- **Ziel-Testdatei in `PHASE_RED`:** `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`
  - Marker: `pytestmark = pytest.mark.meta` (erhält durch `tests/conftest.py:85` automatisch `fast` — läuft also standardmäßig in `pytest -m 'not slow'` lokal und in CI!).
  - Hilfslader: `_load_check_wheel_module()` via `importlib.util.spec_from_file_location` (identisches Muster wie `tests/tests_meta/test_release_workflow_ci_gate.py:30` und `tests/tests_core/tests_arenas/test_ci_platform_stage1.py:412`).
  - **Laufzeitbudget:** `< 3 s` gesamt (`< 0.1 s` für Dateisystem-, TOML-, ZIP- und AST-Wiring-Checks + `~1.5–2.0 s` für die reale Offline-`mypy`-Consumer-Probe im piplosen Temp-Venv).
  - **Offline-Sicherheit:** `0` Netzwerkzugriffe, `0` Aufrufe von `pip` oder `uv build`.
- **`../../../../../../tests/wheel/smoke_installed.py`:** **Keine Änderungen** weder in `PHASE_RED` noch in `PHASE_GREEN` (`0` Diff). Alle neuen Wheel-Checks sitzen direkt in `../../../../../../scripts/check_wheel.py` und laufen im CI-`wheel`-Job sowie im `release`-Job deterministisch mit.

---

## 4. Vier-Säulen-Meta-QA (vor dem Test-Freeze)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Fall 1 (Dateipräsenz vs. MyPy-Auflösung):** Die Existenz von `../../../../../../src/qb_cubie/py.typed` und `"qb_cubie" = ["py.typed"]` in `pyproject.toml` subsumiert **nicht**, dass `mypy` das Paket fehlerfrei als PEP-561-typisiert auflöst (z. B. bei kaputten Re-Exports oder syntaktischen Fehlern im `__init__.py`-Graphen). Deshalb werden Dateisystem/TOML (`M-P1`, `M-P2`), Wheel-ZIP-Check (`M-P3`) und funktionale `mypy`-Ausführung (`M-P5`, `M-P6`) **getrennt** geprüft.
- **Fall 2 (`__all__`-Konsistenz vs. Basis-Export-Garantie):** `all(hasattr(qb_cubie, n) for n in qb_cubie.__all__)` in `smoke_installed.py` subsumiert **nicht**, dass die öffentlichen Basis-Exports (`EBT`, `WorldState`, `TempFS`, …) überhaupt noch in `__all__` stehen. `M-P4` prüft deshalb explizit gegen die positive Soll-Menge `REQUIRED_PUBLIC_BASE_EXPORTS`.
- **Fall 3 (Helper-Unit-Test vs. `main()`-Integration):** Grüne Unit-Tests auf `verify_wheel_typing_marker` und `verify_consumer_mypy` subsumieren **nicht**, dass `scripts/check_wheel.py::main()` sie auch wirklich aufruft. `M-P7` prüft diese Verdrahtung eigenständig.

### Säule 2 — Prädikatenlogische Tautologien

- Alle Prädikate sind streng **konjunktiv** aufgebaut (keine `or`-Aufweichungen wie `rc == 0 or "[import-untyped]" not in stdout`, keine generischen `rc in (0, 1)`-Akzeptanzen).
- Für die Negativ-Gegenprobe gilt streng die Konjunktion: `returncode == 1` **und** `"[assignment]" in stdout` **und** `"[import-untyped]" not in stdout`.
- Für den `py.typed`-Inhalt gilt streng `size == 0` (bzw. `data == b""`), nicht bloß `path.exists()`.

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Gegenmaßnahme 1 (MyPy-`Any`-Blindheit):** Ohne Gegenprobe könnte ein falsch konfiguriertes `mypy` (z. B. mit `ignore_missing_imports = true` oder geerbter Repo-Config) `import qb_cubie` mit Exit `0` durchwinken, obwohl `qb_cubie` als `Any` behandelt wird. Sowohl `verify_consumer_mypy` als auch der Offline-Vertragstest `M-P6` prüfen daher verpflichtend (a) Ablehnung **ohne** `py.typed` (`rc == 1`, `[import-untyped]`) **und** (b) Ablehnung von `bad: int = EBT(...)` **mit** `py.typed` (`rc == 1`, `[assignment]`).
- **Gegenmaßnahme 2 (Leere Export-Liste):** `M-P4` prüft explizit `len(REQUIRED_PUBLIC_BASE_EXPORTS) >= 20` und prüft Kern-Symbole wie `{"EBT", "WorldState", "TempFS", "PyVenv", "AstLinter", "MyPy", "Pylint", "Ruff"}` direkt.
- **Gegenmaßnahme 3 (Leerer Config-Pfad / Repo-Leak):** `M-P6` führt `mypy` mit `cwd=tmp_path` (streng außerhalb von `PROJECT_ROOT`), `--cache-dir <tmp>` und `--no-incremental` gegen ein frisches piploses Temp-Venv aus; das verhindert, dass `mypy` versehentlich `../../../../../../src/qb_cubie` aus dem Checkout statt aus `site-packages` liest.

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-P1`–`M-P7` $\leftrightarrow$ `M2`)

| ID | Plausibler Kernfehler (Mutant) | Pflicht-Test in `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` | Erwarteter Status in `PHASE_RED` | Erwarteter Status in `PHASE_GREEN` |
| :-: | :--- | :--- | :---: | :---: |
| **`M-P1`** | `../../../../../../src/qb_cubie/py.typed` fehlt, ist ein Verzeichnis oder nicht leer (z. B. `partial\n` statt 0 Bytes) | `test_ebt_mp1_py_typed_marker_exists_and_is_empty` | **ROT** | **GRÜN** |
| **`M-P2`** | `../../../../../../pyproject.toml` fehlt `"qb_cubie" = ["py.typed"]` unter `[tool.setuptools.package-data]` (oder schaltet versehentlich `include-package-data` um / verliert `cubie_benchmarks` / fehlt `"Typing :: Typed"`) | `test_ebt_mp2_pyproject_declares_pep561_package_data_and_classifier` | **ROT** | **GRÜN** |
| **`M-P3`** | `../../../../../../scripts/check_wheel.py` fehlt `verify_wheel_typing_marker`, oder es akzeptiert ein `.whl` ohne `qb_cubie/py.typed` bzw. mit nicht-leerem `partial`-Marker | `test_ebt_mp3_check_wheel_zip_validator_enforces_empty_py_typed` | **ROT** | **GRÜN** |
| **`M-P4`** | `../../../../../../scripts/check_wheel.py` prüft öffentliche Basis-Exports nicht (oder nimmt unerlaubte `RUN-6`-Exports vorweg / erkennt gestrichene Exports nicht) | `test_ebt_mp4_public_base_exports_contract_matches_current_init` | **ROT** | **GRÜN** |
| **`M-P5`** | `../../../../../../scripts/check_wheel.py` nutzt hartcodiertes `/dev/null` (Windows-Crash), aktiviert `follow_untyped_imports`/`ignore_missing_imports`, oder `verify_consumer_mypy` übersieht fehlendes `py.typed` bzw. Typ-Assignment-Fehler | `test_ebt_mp5_consumer_mypy_command_is_cross_platform_and_strict` | **ROT** | **GRÜN** |
| **`M-P6`** | End-to-End-Drittprojekt-`mypy` (`M2` / `BUG-012`): reales `../../../../../../src/qb_cubie` im isolierten piplosen Consumer-Venv scheitert an `[import-untyped]`, löst öffentliche Basis-Exports nicht typisiert auf oder fängt `bad: int = EBT(...)` nicht als `[assignment]` ab | `test_ebt_mp6_offline_consumer_mypy_accepts_installed_qb_cubie` *(+ Negativ-Kontrollfall ohne `py.typed` als Kalibrierung)* | **ROT** | **GRÜN** |
| **`M-P7`** | Tote Hilfsfunktionen in `../../../../../../scripts/check_wheel.py`: `verify_wheel_typing_marker`, `verify_installed_public_exports` oder `verify_consumer_mypy` werden aus `main()` gar nicht aufgerufen | `test_ebt_mp7_check_wheel_main_wires_all_consumer_checks` | **ROT** | **GRÜN** |

---

## 5. Gate-Kollisions- & Generalisierungsprobe

| Bestehendes Gate / Nachbar-Zyklus | Geprüfte Wechselwirkung | Ergebnis |
| :--- | :--- | :--- |
| **`../../../../../../tests/test_styleguide.py`** (`FUNCTION_LIMIT = 12`, `MODULE_LIMIT = 777`, einzeilige Docstrings) | `src_files` sammelt ausschließlich `*.py` unter `../../../../../../src` (`tests/conftest.py:105`). `src/qb_cubie/py.typed` ist keine `.py`-Datei und wird sauber ignoriert. `scripts/check_wheel.py` liegt außerhalb von `src/`, wird dennoch sauber modular und mit einzeiligen Docstrings gehalten. | **Kollisionsfrei** |
| **`../../../../../../tests/test_lint.py` & `ruff`/`mypy` auf `scripts/check_wheel.py`** | Empirisch geprüft: `ruff check scripts/check_wheel.py` und `mypy scripts/check_wheel.py` sind heute grün (`0` Diagnosen). Neue Funktionen in `../../../../../../scripts/check_wheel.py` werden voll typisiert und `ruff`-konform geschrieben. | **Kollisionsfrei** |
| **`tests/tests_core/tests_arenas/test_ci_platform_stage1.py:411`** | Importiert `../../../../../../scripts/check_wheel.py` und ruft `build_wheel_environment(...)` mit benannten Keyword-Argumenten auf. Diese Funktion bleibt unangetastet. | **Kollisionsfrei** |
| **`../../../../../../.github/workflows/ci.yml` (`Wheel` 6-fach Matrix & `Repository` 6-fach Matrix)** | `Wheel`-Job führt `uv build --python python` + `python scripts/check_wheel.py dist` auf `ubuntu-24.04`, `macos-15`, `windows-2022` aus $\to$ `consumer_mypy.ini` verhindert den Windows-`/dev/null`-Crash. `Repository`-Job führt `pytest -m "not slow"` offline im `dev`-Venv (ohne `setuptools`) aus $\to$ `test_pep561_packaging_contract.py` nutzt kein `uv build` und läuft in `< 3 s`. | **Kollisionsfrei** |
| **`../../../../../../.github/workflows/release.yml` (`RUN-1`-Gate)** | `tests/tests_meta/test_release_workflow_ci_gate.py:331` prüft, dass `../../../../../../scripts/check_wheel.py` im `release`-Job aktiv bleibt; `release.yml` profitiert automatisch von den neuen Consumer-Checks ohne eigene Änderung. | **Kollisionsfrei** |
| **Folge-Zyklen `RUN-3` (Wheel-Entschlackung) & `RUN-6` (Top-Level-Exports)** | `verify_wheel_typing_marker` lässt sich in `RUN-3` direkt neben einem `verify_wheel_manifest` erweitern; `REQUIRED_PUBLIC_BASE_EXPORTS` prüft per `issubset`, sodass `RUN-6`-Erweiterungen von `qb_cubie.__all__` ohne Bruch durchlaufen. | **Vorwärtskompatibel** |
| **Prozess-Mutant `PM1` (Test-Freeze in `PHASE_GREEN`)** | `../../../../../../tests/wheel/smoke_installed.py` wird nicht bearbeitet $\to$ `PHASE_GREEN` ändert exakt `src/qb_cubie/py.typed`, `pyproject.toml`, `scripts/check_wheel.py` (`tests/ = 0`, `docs/ = 0`). | **100 % gewahrt** |
| **Fixture-Hygiene `F3` in `PHASE_RED`** | `../../../../../../tests/tests_meta/test_pep561_packaging_contract.py` wird vor dem Freeze-Commit gegen `.venv/bin/ruff check` und `MYPYPATH=src .venv/bin/mypy` geprüft. | **Eingeplant** |

---

## 6. Entscheidungsmatrix (`E1`–`E7`) für *Consent-by-Exception*

Für den Start von `PHASE_RED` und `PHASE_GREEN` genügt die kompakte Freigabe **`EMPFEHLUNGEN: ALLE`** (wie in [`RUN-2.md`](RUN-2.md) bereits erteilt), sofern keine Abweichung gewünscht ist:

| ID | Entscheidungsfrage | **Standard-Empfehlung (markiert)** | Alternativen | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- | :--- |
| **`E1`** | Makro-Architektur für `BUG-012` & Consumer-Check | **Option B:** `../../../../../../src/qb_cubie/py.typed` (0 Bytes) + `[tool.setuptools.package-data]` + modulare Consumer-Checks direkt in `scripts/check_wheel.py` + Offline-Vertragstest | Option A (ohne Consumer-`mypy`) oder Option C (zweites Venv + `smoke_installed.py`-Umbau) | Option A verletzt `H-D4`/`M2`; Option C verkompliziert CI-Laufzeit und `PM1`. |
| **`E2`** | MyPy-Konfigurations-Isolation in `../../../../../../scripts/check_wheel.py` | **Temporäre `consumer_mypy.ini` (`[mypy]\n`) im isolierten Venv-`root`** (funktional identisch zu `--config-file /dev/null`, 100 % Windows-/macOS-/Linux-kompatibel, leeres `stderr`) | Hartes `--config-file /dev/null` oder `os.devnull` | Hartes `/dev/null` bricht `Wheel / windows-2022` mit Exit `2`; `os.devnull` erzeugt `No [mypy] section`-Warnung auf `stderr`. |
| **`E3`** | Bereitstellung von `mypy` im Wheel-Check | **Bestehendes `[linters]`-Profil in `../../../../../../scripts/check_wheel.py` wiederverwenden** (installiert bereits `f"{wheels[0]}[linters]"` mit `mypy>=2.4.1,<3` im isolierten Venv außerhalb des Checkouts) | Separates zweites Consumer-Venv nur mit `wheel` + `mypy` | Verdoppelt `pip install`-Zeit in allen 6 CI-Matrix-Jobs ohne zusätzlichen Isolationsgewinn (Core-only wird bereits davor im selben Venv geprüft). |
| **`E4`** | Scope der öffentlichen Basis-Exports (`(c)`) | **Explizite Mindestmenge `REQUIRED_PUBLIC_BASE_EXPORTS`** (30 Kern-Symbole aus aktuellem `qb_cubie.__init__.__all__`, geprüft per `issubset` im Core-Venv + typisierte Nutzung ausgewählter Kernklassen im Consumer-`mypy`, **ohne** `RUN-6`-Exports) | Exakte `__all__`-Gleichheit oder nur `EBT` + `WorldState` | Exakte Gleichheit bricht `RUN-6`; bloßes `EBT`/`WorldState` verdeckt Export-Regressionen bei `TempFS`/`PyVenv`/`AstLinter`/`MyPy`. |
| **`E5`** | Umgang mit `../../../../../../tests/wheel/smoke_installed.py` (`PM1`) | **Unverändert lassen (`0` Diff in `PHASE_RED` und `PHASE_GREEN`)**, da `../../../../../../scripts/check_wheel.py` alle drei Consumer-Checks direkt ausführt | Ergänzung in `../../../../../../tests/wheel/smoke_installed.py` (müsste strikt in `PHASE_RED` erfolgen) | Änderungen in `PHASE_GREEN` verletzen `PM1`; Änderungen in `PHASE_RED` laufen nicht in regulärer `pytest`-Discovery. |
| **`E6`** | Ziel-Testdatei & Teststrategie in `PHASE_RED` | **`../../../../../../tests/tests_meta/test_pep561_packaging_contract.py`** (`pytestmark = pytest.mark.meta`, `fast`, `< 3 s`, 100 % offline inkl. piploser Temp-Venv-`mypy`-Probe; kein `uv build` in Repository-`pytest`) | Zusätzlich `@pytest.mark.slow`-Test mit `uv build --wheel` | Ein `uv build`-Test im CI-`tests`-Job riskiert Offline-Fehlschläge, da `setuptools` nicht im locked `dev`-Venv installiert ist (der echte Build läuft im CI-`wheel`-Job). |
| **`E7`** | PyPI Trove Classifier in `../../../../../../pyproject.toml` | **`"Typing :: Typed"` unter `[project].classifiers` ergänzen** (1-Zeilen-PEP-561-Standard-Metadatum) | Weglassen (nur `[tool.setuptools.package-data]` ändern) | Keine Auswirkung auf `mypy`, aber PyPI zeigt das Paket ohne den offiziellen `Typing :: Typed`-Filter an. |

---

## 7. Verifikationstabelle (Empirische Pre-Red-Messungen & Berichts-Abnahme)

| Prüfschritt | Ausgeführtes Kommando | Beobachtetes Ergebnis |
| :--- | :--- | :--- |
| **Pre-Flight (`PM5`)** | `git status --short && git log -n 2 --oneline` | `HEAD = b8080a83`; Working Tree sauber bzgl. produktiver Pfade (nur `../../../../runs` untracked). |
| **Ist-Bestand `../../../../../../src/qb_cubie`** | `ls -la src/qb_cubie/` | `py.typed` fehlt; vorhanden sind `__init__.py`, `__main__.py`, `cli.py`, `core/`. |
| **Aktueller Wheel-Inhalt** | `uv build --wheel --offline --out-dir <tmp>` + `zipfile`-Inspektion | Exit `0` (`0.84 s`); `517` Einträge, `0` Treffer für `py.typed`. |
| **Offline-PEP-561-Probe (ohne/mit `py.typed`)** | Piploses Temp-Venv + `mypy --config-file <empty_mypy.ini> --python-executable <vpy> --no-incremental` | Ohne `py.typed`: `rc=1` (`0.54 s`, `[import-untyped]`). Mit 0-Byte `py.typed`: `import qb_cubie` `rc=0` (`0.99 s`, leeres `stderr`); Public Exports `rc=0` (`1.00 s`); Negativ-Probe `bad: int = EBT(...)` `rc=1` (`0.99 s`, `[assignment]`); `--strict` `rc=0` (`1.00 s`). |
| **Windows-Kante `/dev/null` vs. `empty_mypy.ini`** | `mypy --config-file /dev/null` (Linux) & `--config-file <nicht-existent>` | `/dev/null` erzeugt `stderr: /dev/null: No [mypy] section in config file`; nicht-existente Datei bricht mit `rc=2` (`Cannot find config file`) ab $\to$ `consumer_mypy.ini` belegt als überlegen. |
| **sdist-$\to$-Wheel-Probe mit `MANIFEST.in` & `include-package-data = false`** | `uv build --offline --out-dir <tmp> <tmp_proj>` (mit `MANIFEST.in` + `[tool.setuptools.package-data] "qb_cubie" = ["py.typed"]`) | Exit `0`; `sdist` enthält `qb_cubie-0.1.5/src/qb_cubie/py.typed`; aus sdist gebautes `.whl` enthält `qb_cubie/py.typed` (`0` Bytes). |
| **Ausgangs-Hygiene `../../../../../../scripts/check_wheel.py`** | `.venv/bin/ruff check scripts/check_wheel.py && .venv/bin/mypy scripts/check_wheel.py` | Exit `0` (`All checks passed!`, `Success: no issues found in 1 source file`). |
| **DocFrame-Sync (2× idempotent)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-2.md` | Beide Läufe: `Updated 0 file(s); all frames up to date.` (sofort idempotent). |
| **DocFrame-Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-2.md --format text` | Exit `0` (`0` Fehler, `0` Warnungen). |
| **DocEnsurance-Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-2.md --format text` | Exit `0` (`0` Fehler). |
| **Schreibgrenzen-Nachweis** | `git status --short` | Ausschließlich `../../../../runs` untracked; `0` Änderungen an `src/`, `tests/`, `pyproject.toml`, `scripts/`, `.github/`, produktiven `docs/`, Root-`*.md`. |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[RUN-2 Auftrag](RUN-2.md) • [RUN-004 Serie](../RUN-004.md) • [Gutachten (`../../../../../../GUTACHTEN.md`)](../../../../../../GUTACHTEN.md) • [Bekannte Bugs (`../../../../../../KNOWN_ISSUES.md`)](../../../../../../KNOWN_ISSUES.md) • [TGD-Knoten HYPOTHESIS](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md)
<!-- /qb:frame -->
