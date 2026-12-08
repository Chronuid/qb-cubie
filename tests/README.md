# Testsuite-Leitfaden

Die Testsuite von `qb-cubie` nutzt **Option A (schneller Dev-Default)** kombiniert mit **benannten Profilen** über `pytest`-Marker und das [Makefile](../Makefile).

Ein einfacher `pytest`-Aufruf führt standardmäßig nur schnelle Tests (`not slow`) aus. Schwere Skalierungs-, Subprozess-, Watchdog-Timeout-, Linter-Voll- und Doku-Tests werden über explizite Profile oder in der CI zugeschaltet.

---

## Schnellstart

```bash
# 1. Entwicklungsabhängigkeiten & Arena-Basen einmalig vorbereiten
uv sync --locked --group dev
.venv/bin/python scripts/provision_test_arenas.py

# 2. Schneller Dev-Standard (ohne slow, nutzt addopts aus pyproject.toml)
.venv/bin/python -m pytest -q
# oder via Makefile:
make test          # sequentiell
make test-fast-p   # parallel via pytest-xdist (-n auto --dist loadscope)
```

---

## Profile über `make`

Alle verfügbaren Ziele lassen sich jederzeit mit `make help` anzeigen:

| Ziel | Inhalt | Typischer Einsatz |
| :--- | :--- | :--- |
| `make test` / `make test-fast` | Schnelle Tests (`not slow`) sequentiell | Standard beim Entwickeln / Debuggen |
| `make test-fast-p` | Schnelle Tests parallel (`-n auto --dist loadscope`) | Schneller Check vor Commits |
| `make test-all` | Komplette Suite inkl. `slow` & `--hypothesis-profile=ci` | Vollständiger lokaler Abnahmelauf |
| `make test-all-p` | Komplette Suite parallel (`-n auto --dist loadscope`) | Schneller Volllauf vor dem Push |
| `make test-slow` | Nur als `slow` markierte Tests | Gezieltes Nachtesten schwerer Fälle |
| `make test-lint` | Statische Analyse (`ruff`, `pylint`, `mypy`), Styleguide & Doku-Beispiele | Code-Qualität & Doku prüfen |
| `make test-lf` | Zuletzt fehlgeschlagene Tests zuerst, Abbruch beim 1. Fehler (`--lf -x`) | Schnelle Fehler-Iteration |
| `make test-ebt` | Alle Core-EBT-Tests | Arbeit an `ebt` / `WorldState` |
| `make test-arena` | Alle Arena-Tests (inkl. Resource-Limits) | Arbeit an `TempFS` / `PyVenv` / IPC |
| `make test-mp` | Alle Multiprocessing-Tests (inkl. Scaling & Hypothesis) | Arbeit an Worker-Pools / `loky` |
| `make test-linter` | Alle Linter-Integrationstests | Arbeit an `AstLinter` / `CstLinter` |
| `make test-services` | Alle Service-Tests (z. B. `DocEnsurance`) | Arbeit an Services |
| `make test-workflows` | Alle User-Workflow-Tests | Akzeptanz-/End-to-End-Verhalten |
| `make test-reviewer` | Alle RBT- & Reviewer-Tests | Arbeit an `RBT` / Reviewern |
| `make test-meta` | Repo-Meta-Verträge, Styleguide & Offline-/Tk-Checks | Struktur- & Vertragsprüfungen |

---

## Direkte `pytest`-Nutzung & Marker

Die Konfiguration liegt in [`pyproject.toml`](../pyproject.toml) (`--strict-markers -m 'not slow'`). Sobald du auf der Kommandozeile selbst `-m` angibst, ersetzt das den Default-Filter aus `addopts`:

```bash
# Volllauf (überschreibt -m 'not slow')
.venv/bin/python -m pytest -m "" -q

# Nur ein Subsystem, aber ohne slow-Tests
.venv/bin/python -m pytest -m "arena and not slow" -q

# Ein einzelnes Verzeichnis inkl. slow-Tests
.venv/bin/python -m pytest -m "" tests/tests_core/tests_linters -q

# Interaktive Tests (z. B. Reviewer) ohne Output-Capture
.venv/bin/python -m pytest -s tests/tests_core/test_headless_reviewer.py
```

### Verfügbare Marker

**Laufzeit-Dimension:**
- `fast` – schnelle Unit- und Vertragstests (Standard lokal)
- `slow` – schwere Skalierungs-, Timeout-/Watchdog-, Netzwerk-, Tool-Subprozess- oder Doku-Ausführungstests

**Subsystem- & Kategorie-Dimension:**
- `ebt` (`tests/tests_core/tests_ebt/`, `tests/tests_core/test_tags_contract.py`)
- `arena` (`tests/tests_core/tests_arenas/`)
- `multiprocess` (`tests/tests_core/tests_multiprocessors/`)
- `linter` (`tests/tests_core/tests_linters/`, `tests/test_lint.py`)
- `services` (`tests/tests_core/tests_services/`, `tests/tests_core/tests_service_core/`, `tests/tests_cli/`, `tests/test_doc_ensurance.py`, `tests/test_doc_frame.py`)
- `workflows` (`tests/tests_user_workflows/`, `tests/tests_cli/`)
- `reviewer` (`tests/tests_core/test_headless_reviewer.py`, `tests/tests_core/test_human_reviewer_fresh_decision.py`, `tests/tests_core/test_rbt_reporter.py`, `tests/tests_core/test_rbt_demo.py`, `tests/tests_core/test_rbt_review_trace_and_json.py`, `tests/tests_core/test_tags_contract.py`)
- `meta` (`tests/tests_meta/` inkl. `test_marker_topology_contract.py`, `tests/tests_core/tests_services/test_service_architecture_gate.py`, `tests/test_lint.py`, `tests/test_styleguide.py`, `tests/test_doc_ensurance.py`, `tests/test_doc_frame.py`, `tests/test_default_collection_contract.py`, `tests/tests_core/test_offline_core.py`, `tests/tests_core/test_core_without_tk.py`)
- `lint` (`tests/test_lint.py`, `tests/test_styleguide.py`, `tests/test_doc_ensurance.py`, `tests/test_doc_frame.py`)
- `hypothesis` (`tests/tests_core/tests_multiprocessors/test_mp_hypothesis.py`)

---

## Automatisches Tagging & neue Tests einordnen

In [`tests/conftest.py`](./conftest.py) weist `pytest_collection_modifyitems` neuen Tests automatisch ihre Subsystem- und Standard-Geschwindigkeitsmarker anhand der Pfadsegmente (`path.parts`) und Dateipfade relativ zu `tests/` zu:

- Neue Tests unter `tests/tests_core/tests_ebt/`, `tests/tests_core/tests_arenas/`, `tests/tests_core/tests_multiprocessors/`, `tests/tests_core/tests_linters/`, `tests/tests_core/tests_services/`, `tests/tests_core/tests_service_core/`, `tests/tests_user_workflows/`, `tests/tests_cli/` und `tests/tests_meta/` erhalten ihre Subsystem-Marker automatisch.
- Schwere Module (`tests/test_lint.py`, `tests/tests_core/tests_arenas/test_ebt_resource_limits.py`, `tests/tests_core/tests_multiprocessors/test_mp_xdist.py`, `tests/tests_core/tests_linters/test_mypy.py`, `tests/tests_core/tests_linters/test_linter.py`, `tests/tests_core/tests_linters/test_linter_ast.py`, `tests/tests_user_workflows/test_pytest_process.py`, `tests/tests_user_workflows/test_quality_gate.py`) werden zentral über `FILE_MARKERS` als `slow` markiert.
- Wenn kein `slow`-Marker gesetzt ist, wird der Test automatisch mit `fast` markiert.
- Einzelne schwere Tests in einem schnellen Modul einfach direkt mit `@pytest.mark.slow` dekorieren.
- Einzelne schnelle Tests in einem als `slow` eingestuften Modul lassen sich umgekehrt mit `@pytest.mark.fast` explizit in den Dev-Default zurückholen.
- [`tests/tests_meta/test_marker_topology_contract.py`](./tests_meta/test_marker_topology_contract.py) prüft kontinuierlich, dass alle registrierten Marker und `Makefile`-Profile `> 0` Tests sammeln, alle `DIR_MARKERS`/`FILE_MARKERS`-Pfade real existieren und kein Test ohne Subsystem- oder Speed-Marker bleibt.

> **Hinweis zum Collection-Vertrag:** [`test_default_collection_contract.py`](./test_default_collection_contract.py) prüft mit `-o addopts=`, dass alle historischen Testdateien weiterhin Teil der regulären `pytest`-Collection bleiben. Deshalb erfolgt die Filterung ausschließlich über Marker und **nicht** über `norecursedirs`.

---

## Hypothesis-Profile & CI

- **Lokal (`dev`, Standard):** `max_examples=15, deadline=None`
- **CI (`ci`, automatisch bei gesetztem `CI`):** `max_examples=100, deadline=None`

Manuell umschaltbar per CLI-Flag oder Umgebungsvariable:

```bash
.venv/bin/python -m pytest -m hypothesis --hypothesis-profile=ci -q
```

In [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) läuft `pytest -m "" -q`, sodass die komplette Suite inklusive aller `slow`- und `ci`-Hypothesis-Tests ausgeführt wird.
