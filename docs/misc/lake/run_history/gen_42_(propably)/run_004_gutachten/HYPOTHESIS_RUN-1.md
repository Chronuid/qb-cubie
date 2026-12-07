<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothese: Release-CI-Gating (`RUN-1` — `E2`, `M1`, `BUG-011`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 6. Dezember 2026, ~04:45 (CET)
- **Synthesebasis:** `RUN-1.md`, `docs/misc/runs/RUN-004.md`, `.github/workflows/release.yml`, `.github/workflows/ci.yml`, `scripts/classify_ci_changes.py`, `tests/tests_meta/test_ci_workflow_docs_gate.py`, `KNOWN_ISSUES.md`, `GUTACHTEN.md`, `pyproject.toml`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_TGD-Workflow.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `docs/dev/DEV-GUIDE_Release-Preparation.md`
- **Stand:** qb-cubie (`v0.1.5`, Branch `main`, Commit `449558f4`)
- **Git-Log:** `449558f4` ("Tried to get a new AGY-'GUTACHTEN.md' | ᕕ (ᐛ) ᕗ |")

---

```text
Knoten:       NODE_HYPOTHESIS (Modus A: Pre-Red-Entwurf)
Run / Zyklus: run_004_gutachten/RUN-1 (Release-CI-Gating: E2, M1, BUG-011)
Scope:        Rein dokumentarischer Entwurf (0 Änderungen an src/, tests/, .github/, scripts/, produktiven docs/)
Pre-Flight:   Working Tree sauber bzgl. produktiver Pfade (nur Klasse-1/2-Laufartefakte unter docs/misc/runs/)
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary) & Decision Record (`E10`)

- **Ist-Befund (`[FAKT]`):** Beim Push eines Release-Tags (`v*`) laufen [`../../../../../../.github/workflows/release.yml`](../../../../../../.github/workflows/release.yml) und [`../../../../../../.github/workflows/ci.yml`](../../../../../../.github/workflows/ci.yml) parallel ohne Abhängigkeit. `release.yml` publiziert nach alleinigem `../../../../../../scripts/check_wheel.py` auf `ubuntu-latest` sofort das GitHub-Release und das PyPI-Paket, ohne die 6-fach OS-/Python-Matrix (`ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13`/`3.14`) und das `docs`-Gate abzuwarten (`BUG-011`, `M1`).
- **Empirische Randbedingungen (`[FAKT]`):**
  1. Weder `pyyaml` noch `ruamel.yaml` ist im `.venv` installiert (`msgspec.yaml.decode` wirft `ImportError`), und `../../../../../../pyproject.toml` ist in `RUN-1` Out-of-Scope. Vertragstests müssen daher **100 % Stdlib-basiert** parsen (analog zu [`test_ci_workflow_docs_gate.py`](../../../../tests/tests_meta/test_ci_workflow_docs_gate.py), aktuell `31 passed`).
  2. In GitHub Actions übernimmt `github.event_name` innerhalb eines per `workflow_call` aufgerufenen Workflows den **Caller-Event-Namen** (`push` bzw. `workflow_dispatch`), **nicht** `'workflow_call'`. Ein Check auf `github.event_name == 'workflow_call'` wäre produktiv unwirksam.
  3. Ein `on.push`-Block mit alleinigem `tags-ignore:` (ohne `branches:`) deaktiviert in GitHub Actions sämtliche Branch-Pushes.
- **Standard-Empfehlung:** **Option B** — native Kopplung über lokales `uses: ./.github/workflows/ci.yml` (`workflow_call`) mit explizitem Boolean-Input `force_full_ci` (`default: true`, explizit übergeben via `with: force_full_ci: true`), `on.push.branches: ['**']` in `ci.yml` zur Tag-Deduplizierung, harter Kette `ci` $\to$ `release` (`needs: ci`) $\to$ `pypi-publish` (`needs: [ci, release]`), **`0` Änderungen an `../../../../../../scripts/classify_ci_changes.py`** und dediziertem Stdlib-Vertragstest `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py`.

### Decision Record (`E10` — 8 Zeilen)

1. **Gewählt:** Natives `workflow_call` (`uses: ./.github/workflows/ci.yml`) statt Check-Run-Polling (`gh api`), da GitHub Actions den vollständigen Abschluss aller Matrix- und `docs`-Jobs auf exakt demselben `GITHUB_SHA` ohne Race-Conditions, ohne Runner-Warteschleifen und ohne hartcodierte Job-Namen erzwingt.
2. **Verworfen (Option A — API-Polling):** Anfällig für Start-Race-Conditions, Name-Drift bei Python-/Runner-Upgrades, `workflow_dispatch`-Deadlocks und Docs-only-Matrix-Lücken; benötigt zusätzliche `checks: read`-Rechte.
3. **Verworfen (Option C — Split-Workflow + UI-Environment):** Externe Repo-Settings sind im Git-Repo nicht testbar; ein Zerlegen von `ci.yml` würde die bestehenden 31 Strukturtests in `test_ci_workflow_docs_gate.py` brechen.
4. **Input statt `event_name`:** Weil `github.event_name` im Reusable-Workflow dem Caller-Event (`push`/`workflow_dispatch`) entspricht, erzwingt `inputs.force_full_ci == true` deterministisch alle 13 CI-Jobs (`docs` + 6× `wheel` + 6× `tests`) ohne Eingriff in `../../../../../../scripts/classify_ci_changes.py` (dessen `exclusive_invariant` intakt bleibt).
5. **Tag-Deduplizierung:** `on.push.branches: ['**']` in `ci.yml` erhält alle Branch-Pushes und verhindert doppelte CI-Matrix-Läufe bei `v*`-Tags.
6. **Teststrategie:** `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` nutzt kommentar- und einrückungssensitives Stdlib-YAML-Parsing (ohne `PyYAML`) samt Parser-Mutanten-Selbsttests.

---

## 1. Konkurrierende Makro-Konzepte (Option A vs. Option B vs. Option C)

| Kriterium | Option A: Check-Run-Polling (`gh api` in `release.yml`) | **Option B (Empfohlen): Natives `workflow_call` + `force_full_ci` + Branch-Filter** | Option C: Split `_ci-core.yml` + Tag-Preflight + GitHub Environment |
| :--- | :--- | :--- | :--- |
| **Mechanismus** | `ci.yml` bleibt unverändert; Vorab-Step in `release` pollt `/commits/$GITHUB_SHA/check-runs`. | `ci.yml` bietet `workflow_call` (`inputs.force_full_ci`) und beschränkt `push` auf `branches: ['**']`; `release.yml` ruft `./.github/workflows/ci.yml` als vorgeschalteten Job `ci`. | Extraktion von `_ci-core.yml`, zusätzlicher `verify-tag`-Job vor `ci`, manuelle Freigabe per GitHub Environment `pypi`. |
| **Determinismus auf `GITHUB_SHA`** | `[RISIKO]` Race-Condition beim Start, bis Matrix-Jobs sichtbar sind. | **Exakt garantiert** durch GitHub Actions (lokaler Pfad `./.github/workflows/ci.yml` läuft zwingend auf `GITHUB_SHA`). | Exakt für Code, aber Environment-Regeln liegen außerhalb von Git. |
| **6-fach Matrix + `docs` immer aktiv?** | `[RISIKO]` Bricht bei Docs-only-Tag oder `workflow_dispatch` ohne Vorlauf. | **Ja (13/13 Jobs):** `inputs.force_full_ci == true` aktiviert `docs`, `wheel` (6×) und `tests` (6×) unabhängig vom Diff. | Ja, aber höherer Wartungsaufwand durch doppelte Workflow-Dateien. |
| **Doppelte CI-Läufe auf `v*`-Tags?** | Ja (wenn `ci.yml` auf `push` reagiert) plus bis zu 45 min Idle-Polling-Runner. | **Nein** auf `v*`-Tags (`on.push.branches: ['**']` schließt Tag-Pushes aus). | Nein auf `v*`-Tags. |
| **Kompatibilität mit `test_ci_workflow_docs_gate.py`** | Hoch (`ci.yml` unverändert). | **100 % grün** (alle 31 Bestandstests und `classify_ci_changes.py` unverändert). | `[BLOCKER]` Bricht Bestandstests, die `changes`/`docs`/`wheel`/`tests` direkt in `ci.yml` prüfen. |
| **Least-Privilege-Rechte** | `[RISIKO]` Benötigt zusätzlich `checks: read` / `actions: read`. | **Minimal:** `ci` (`contents: read`), `release` (`contents: write`), `pypi-publish` (`id-token: write`). | Minimal im Repo, aber UI-Admin-Abhängigkeit. |
| **Testbarkeit in `PHASE_RED`** | `[RISIKO]` Polling-Logik nur über API-Mocks prüfbar. | **Hoch:** DAG, Trigger, Inputs, Conditions, Rechte und Parser-Mutanten vollständig statisch falsifizierbar. | `[RISIKO]` UI-Environment-Regeln lokal nicht prüfbar. |

---

## 2. Falsifizierbare Kernhypothesen (`H1`–`H4`)

### `H1` — Harte DAG-Kopplung in `../../../../../../.github/workflows/release.yml`

- **Beobachteter Ist-Befund (`[FAKT]`):** `.github/workflows/release.yml:18–152` definiert nur zwei Jobs: `release` (ohne `needs:`) und `pypi-publish` (`needs: release`). Es existiert kein Aufruf von `../../../../../../.github/workflows/ci.yml`.
- **Hypothese & Ziel-Skizze (`Soll`):** Ein vorgeschalteter Job `ci` (`uses: ./.github/workflows/ci.yml`, `with: force_full_ci: true`, `permissions: contents: read`) mit `needs: ci` auf `release` und `needs: [ci, release]` auf `pypi-publish` (ohne `always()`/`failure()` in `if:`) verhindert sowohl GitHub-Release-Erstellung als auch PyPI-Upload, sobald ein beliebiger CI-Job fehlschlägt oder abgebrochen wird.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein `if:`-Ausdruck mit `always()` oder `failure()` auf `release`/`pypi-publish` oder ein fehlender Eintrag in `needs:` würde das Gate unterlaufen; ebenso würde ein festes `@main`-Ref statt `./.github/workflows/ci.yml` einen falschen Workflow-Stand ausführen.
- **Objektives Falsifikationskriterium:** Der Vertragstest in `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` widerlegt `H1`, sobald (a) kein Job in `release.yml` exakt `uses: ./.github/workflows/ci.yml` deklariert, (b) `release` nicht `ci` in `needs` führt, (c) `pypi-publish` nicht `{ci, release}` in `needs` führt, oder (d) `release`/`pypi-publish` `always()`/`failure()` im Job-`if:` verwendet.

### `H2` — Bedingungslose 6×-Matrix + `docs` bei `workflow_call` ohne `BUG-009`-Regression

- **Beobachteter Ist-Befund (`[FAKT]`):** In `.github/workflows/ci.yml:36–104` hängt `docs` ausschließlich an `needs.changes.outputs.run_docs_gate == 'true'`, während `wheel` und `tests` an `needs.changes.outputs.run_full_matrix == 'true'` hängen. `scripts/classify_ci_changes.py:42–56` erzwingt strikte gegenseitige Exklusivität (`run_docs_gate == docs_only` und `run_full_matrix == not docs_only`), was in `tests/tests_meta/test_ci_workflow_docs_gate.py:46` hart geprüft wird. Bei einem Tag-Push (`before = 0*40`) liefert `classify_ci_changes.py` daher `run_docs_gate=false, run_full_matrix=true` — der `docs`-Job wird übersprungen! Und bei einem re-tagged Docs-Commit könnten `wheel` und `tests` übersprungen werden.
- **Hypothese & Ziel-Skizze (`Soll`):** Durch `on.workflow_call.inputs.force_full_ci` (`type: boolean`, `required: false`, `default: true`) in `ci.yml` und die Erweiterung der drei Job-Bedingungen zu `inputs.force_full_ci == true || needs.changes.outputs.<flag> == 'true'` laufen bei `workflow_call` stets alle 13 Jobs (`docs` + 6× `wheel` + 6× `tests`), während bei direktem `push`/`pull_request`/`workflow_dispatch` `inputs.force_full_ci` leer (`null` $\to$ `false`) bleibt und das `BUG-009`-Docs-Only-Routing unverändert funktioniert — bei **`0` Änderungen an `../../../../../../scripts/classify_ci_changes.py`**.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Würde `ci.yml` stattdessen `github.event_name == 'workflow_call'` prüfen, bliebe der Ausdruck bei einem Tag-Push (`push`) oder manuellen Release (`workflow_dispatch`) fälschlich `false`. Würde `classify_ci_changes.py` auf `run_docs_gate=True, run_full_matrix=True` geändert, brächen die bestehenden Tests in `test_ci_workflow_docs_gate.py`.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn (a) eines der drei Jobs `docs`/`wheel`/`tests` `inputs.force_full_ci == true` auslässt oder `github.event_name == 'workflow_call'` nutzt, (b) `release.yml` nicht `force_full_ci: true` per `with:` übergibt, oder (c) einer der 31 Bestandstests in `../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py` fehlschlägt.

### `H3` — Vermeidung doppelter CI-Läufe auf `v*`-Tags bei vollem Branch-Schutz

- **Beobachteter Ist-Befund (`[FAKT]`):** `.github/workflows/ci.yml:3–6` deklariert `on: push:` ohne Filter; jeder Tag-Push `v*` startet daher sowohl `CI` als auch `Release and Publish to PyPI`.
- **Hypothese & Ziel-Skizze (`Soll`):** Das Einschränken von `on.push` in `ci.yml` auf `branches: ['**']` (ohne `tags:`/`tags-ignore:`) bewahrt CI auf sämtlichen Branches (inkl. verschachtelter Namen wie `feat/x`) und verhindert den doppelten Standalone-CI-Lauf auf `v*`-Tags, da `release.yml` die vollständige CI über `workflow_call` ausführt.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein bloßes `tags-ignore: ['v*']` ohne `branches:` würde alle Branch-Pushes abschalten (`[BLOCKER]`). Ein fehlendes `'**'` (z. B. nur `['main']`) würde `experimental` und Feature-Branches von CI ausschließen.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn `on.push` in `ci.yml` leer bleibt (Duplikat-Risiko auf Tags), `tags-ignore` ohne `branches` setzt, oder `branches` nicht `'**'` abdeckt.

### `H4` — Kommentar- und einrückungssensitiver Stdlib-Vertragstest (ohne `PyYAML`)

- **Beobachteter Ist-Befund (`[FAKT]`):** Im `.venv` fehlt `pyyaml` (`importlib.util.find_spec('yaml') is None`). Ein naiver Substring-Test (`"needs: ci" in text`) ließe sich durch Kommentare (`# needs: ci`) oder Einträge in einem falschen Job täuschen.
- **Hypothese & Ziel-Skizze (`Soll`):** Ein dedizierter Stdlib-Strukturparser in `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py`, der unquotierte YAML-Kommentare entfernt, Top-Level-Sektionen (`on:`, `permissions:`, `jobs:`) und Job-Level-Felder strikt über Einrückungstiefe trennt und sich durch eigene synthetische Mutanten-Selbsttests verifiziert, erkennt jeden relevanten Workflow-Defekt deterministisch ohne externe Abhängigkeit.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Abweichende YAML-Formatierung (z. B. Block-Liste `needs:\n      - ci\n      - release` statt Inline-Liste `needs: [ci, release]` oder einfache/doppelte Anführungszeichen bei `'**'`) könnte einen zu starren Parser zu False-Positives oder False-Negatives verleiten.
- **Objektives Falsifikationskriterium:** Widerlegt, wenn synthetische Gegenbeispiele (auskommentierte Direktiven, falsche Job-Zuordnung, Block- vs. Inline-Listen, fehlende Jobs) nicht exakt wie spezifiziert klassifiziert werden.

---

## 3. Konkrete Architektur-Spezifikation (`../../../../../../.github/workflows/ci.yml` & `release.yml`)

### 3.1 Job-Topologie & Rechtegrenzen

```mermaid
flowchart LR
    T1["Tag-Push v* / workflow_dispatch"] --> R_CI["release.yml :: ci (workflow_call, force_full_ci=true, contents:read)"]
    R_CI --> C_CHG["ci.yml :: changes"]
    C_CHG --> C_DOC["ci.yml :: docs (ubuntu-24.04)"]
    C_CHG --> C_WHL["ci.yml :: wheel (3 OS x Py 3.13/3.14 = 6 Jobs)"]
    C_CHG --> C_TST["ci.yml :: tests (3 OS x Py 3.13/3.14 = 6 Jobs)"]
    C_DOC --> R_REL["release.yml :: release (needs: ci, contents:write)"]
    C_WHL --> R_REL
    C_TST --> R_REL
    R_REL --> R_PYPI["release.yml :: pypi-publish (needs: [ci, release], id-token:write)"]
    R_CI --> R_PYPI
```

| Workflow / Job | `permissions` | `needs` | Zweck / Sicherheitsgrenze |
| :--- | :--- | :--- | :--- |
| `ci.yml` (Top-Level) | `contents: read` | — | Reiner Lesezugriff für alle CI-Jobs |
| `release.yml` (Top-Level) | `contents: read` | — | Minimale Basisrechte |
| `release.yml :: ci` | `contents: read` | — | Ruft `./.github/workflows/ci.yml` mit `force_full_ci: true` auf; kein Schreib-/OIDC-Recht |
| `release.yml :: release` | `contents: write` | `ci` | Tag-Prüfung, `uv build`, `check_wheel.py`, GitHub-Release & Artifact-Upload |
| `release.yml :: pypi-publish` | `id-token: write` | `[ci, release]` | PyPI Trusted Publishing (mit `if: ${{ github.event_name != 'workflow_dispatch' || inputs.publish_pypi }}`) |

### 3.2 Ziel-Struktur `../../../../../../.github/workflows/ci.yml` (relevante Blöcke)

Trigger- und Input-Definition in `../../../../../../.github/workflows/ci.yml`:

```yaml
on:
  push:
    branches:
      - '**' # Release tags (v*) run CI via release.yml (workflow_call) to avoid duplicate runs.
  pull_request:
  workflow_dispatch:
  workflow_call:
    inputs:
      force_full_ci:
        description: 'Force full 6-job OS/Python matrix and docs gate regardless of diff'
        required: false
        type: boolean
        default: true
```

Job-Bedingungen in `../../../../../../.github/workflows/ci.yml` (`changes` bleibt unverändert):

```yaml
  docs:
    name: Documentation Gates
    needs: changes
    if: inputs.force_full_ci == true || needs.changes.outputs.run_docs_gate == 'true'
  wheel:
    name: Wheel / ${{ matrix.os }} / Python ${{ matrix.python }}
    needs: changes
    if: inputs.force_full_ci == true || needs.changes.outputs.run_full_matrix == 'true'
  tests:
    name: Repository / ${{ matrix.os }} / Python ${{ matrix.python }}
    needs: changes
    if: inputs.force_full_ci == true || needs.changes.outputs.run_full_matrix == 'true'
```

### 3.3 Ziel-Struktur `../../../../../../.github/workflows/release.yml` (Job-Kette)

```yaml
jobs:
  ci:
    name: Full CI Gate (Matrix & Docs)
    uses: ./.github/workflows/ci.yml
    with:
      force_full_ci: true
    permissions:
      contents: read

  release:
    name: Build, verify, and create GitHub release
    needs: ci
    runs-on: ubuntu-latest
    permissions:
      contents: write
    # ... bestehende steps (Tag-Check, uv build, check_wheel.py, gh release, upload-artifact) unverändert

  pypi-publish:
    name: Upload release to PyPI
    needs: [ci, release]
    if: ${{ github.event_name != 'workflow_dispatch' || inputs.publish_pypi }}
    runs-on: ubuntu-latest
    permissions:
      id-token: write
```

### 3.4 Ereignis- & `classify_ci_changes.py`-Verhaltensmatrix (`0` Diff am Skript)

| Auslöser | Ausgeführter Workflow | `inputs.force_full_ci` | `classify_ci_changes.py`-Output (`docs_gate` / `full_matrix`) | Effektive aktive Jobs |
| :--- | :--- | :---: | :---: | :--- |
| Branch-Push (nur Docs) | `ci.yml` | `null` (`false`) | `true` / `false` | `changes`, `docs` (`BUG-009`-Fast-Path erhalten) |
| Branch-Push (Code/Mix) | `ci.yml` | `null` (`false`) | `false` / `true` | `changes`, 6× `wheel`, 6× `tests` |
| Pull Request (nur Docs) | `ci.yml` | `null` (`false`) | `true` / `false` | `changes`, `docs` |
| Pull Request (Code/Mix) | `ci.yml` | `null` (`false`) | `false` / `true` | `changes`, 6× `wheel`, 6× `tests` |
| Tag-Push `v*` (neu) | `release.yml` $\to$ `ci.yml` | `true` | `false` / `true` (`before = 0*40`) | `changes`, **`docs`**, **6× `wheel`**, **6× `tests`** $\to$ `release` $\to$ `pypi-publish` |
| Tag-Push `v*` (Re-Tag, nur `.md`-Diff) | `release.yml` $\to$ `ci.yml` | `true` | `true` / `false` | `changes`, **`docs`**, **6× `wheel`**, **6× `tests`** $\to$ `release` $\to$ `pypi-publish` |
| `workflow_dispatch` auf `release.yml` | `release.yml` $\to$ `ci.yml` | `true` | `false` / `true` | Alle 13 CI-Jobs $\to$ `release` $\to$ `pypi-publish` (falls `publish_pypi=true`) |
| `git push --atomic origin main vX.Y.Z` | `ci.yml` (`main`) + `release.yml` (`vX.Y.Z`) | `null` bzw. `true` | Event-spezifisch | Genau 1 Branch-CI auf `main` + 1 gegatete Release-Pipeline auf `vX.Y.Z` (kein doppelter Tag-CI-Lauf) |

### 3.5 Gate-Kollisionsprobe gegen Bestandstests

Alle 31 bestehenden Tests in [`../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py`](../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py) wurden zeilengenau gegen die obige Spezifikation geprüft:
- `test_ebt_m9_*`, `test_ebt_m10_*`, `test_ebt_m11_*`: Prüfen `../../../../../../scripts/classify_ci_changes.py` (`exclusive_invariant`). Da das Skript unverändert bleibt (`0` Diff), bleiben alle 28 Klassifikations-Tests grün.
- `test_ebt_m12_ci_workflow_changes_job_contract`: `changes`-Job bleibt unverändert; alle `run:`-Blöcke bleiben frei von `${{`.
- `test_ebt_m12_ci_workflow_docs_job_contract`: Prüft per Substring `"needs.changes.outputs.run_docs_gate == 'true'" in docs` (Zeile 487) — bleibt mit `if: inputs.force_full_ci == true || needs.changes.outputs.run_docs_gate == 'true'` exakt erfüllt.
- `test_ebt_m12_ci_workflow_full_matrix_gating_permissions_and_runners`: Prüft per Substring `"needs.changes.outputs.run_full_matrix == 'true'"` in `wheel`/`tests` (Zeilen 520, 522) sowie die 3-OS-Matrix und `permissions: contents: read` — vollständig kompatibel.

---

## 4. Vier-Säulen-Meta-QA & Vertragstest-Spezifikation (`PHASE_RED`)

### 4.1 Säulen 1–3 (Subsumtion, Tautologien, *Vacuous Passes*)

| Meta-QA-Säule | Identifizierte potenzielle Schwachstelle | Konkrete Härtung im Vertragstest |
| :--- | :--- | :--- |
| **Säule 1: Subsumtion** ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$) | Ein reiner Nachweis `needs: ci` auf `release` schließt weder `if: always()` (Gate-Bypass) noch überhöhte Rechte (`contents: write`/`id-token: write` auf `jobs.ci`) noch Inline-`${{` in `run:` aus. | Eigenständige, nicht subsumierte Negativ-Assertions für (a) Verbot von `always()`/`failure()` in `release`/`pypi-publish`, (b) strikte `permissions`-Grenzen je Job, (c) Verbot von `github.event_name == 'workflow_call'` in `ci.yml`, (d) Verbot von `${{` in `run:`-Blöcken in `release.yml`. |
| **Säule 2: Tautologien** | Eine lose ODER-Prüfung (`"workflow_call" in ci or "needs: ci" in rel`) oder bloßer Substring `"force_full_ci" in ci` wäre blind, wenn das Input zwar deklariert, aber in einem Job (`docs`/`wheel`/`tests`) oder im Caller (`with:`) vergessen wird. | Strikt konjunktive Prüfung aller 4 Stellen getrennt: (1) Deklaration unter `on.workflow_call.inputs.force_full_ci` (`type: boolean`, `default: true`), (2) aktive `if:`-Klausel in `docs`, `wheel` UND `tests`, (3) `uses: ./.github/workflows/ci.yml` + `with: force_full_ci: true` im `release.yml`-Gate-Job, (4) `needs:`-Kette auf `release` UND `pypi-publish`. |
| **Säule 3: *Vacuous Passes*** (`0pos/Kneg`) | Leere Job-Listen (`all(...)` über leeres Iterable), auskommentierte Zeilen (`# needs: ci`) oder falsch eingerückte Keys könnten still grün durchlaufen. | Pflicht-Kardinalitätsprüfung (`len(jobs) >= 3` in `release.yml`, exakte Pflicht-Job-IDs in `ci.yml`), Vorab-Kommentar-Stripping (`_strip_yaml_comment`), strikt einrückungssensitives Job-Field-Parsing **plus** explizite synthetische Parser-Mutanten-Selbsttests, die belegen, dass auskommentierte oder fehlplatzierte Keys tatsächlich abgelehnt werden. |

### 4.2 Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M-R1`–`M-R9`, abgeleitet aus `M1`)

| Mutant-ID | Defekt / Fehlerhypothese im Workflow | Deterministisch roter Vertragstest in `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` | Status in `PHASE_RED` (auf Ist-Stand) |
| :-: | :--- | :--- | :---: |
| **`M-R1`** | `release`-Job in `release.yml` läuft ohne vorgeschalteten `ci`-Gate-Job (`BUG-011` Ist-Zustand) | `test_ebt_mr1_release_job_depends_on_local_ci_workflow_call` | **ROT** |
| **`M-R2`** | `pypi-publish` hängt nicht an `{ci, release}` oder hebelt `needs:` per `always()`/`failure()` aus | `test_ebt_mr2_pypi_publish_requires_ci_and_release_without_bypass` | **ROT** |
| **`M-R3`** | Caller pinnt externes `@main`-Ref statt lokalem `./.github/workflows/ci.yml` auf `GITHUB_SHA` | `test_ebt_mr1_release_job_depends_on_local_ci_workflow_call` (exaktes `uses == "./.github/workflows/ci.yml"`) | **ROT** |
| **`M-R4`** | `ci.yml` fehlt `on.workflow_call` mit `force_full_ci` (`type: boolean`, `default: true`) oder `release.yml` übergibt `with: force_full_ci: true` nicht | `test_ebt_mr4_ci_workflow_call_and_force_full_ci_contract` | **ROT** |
| **`M-R5`** | `docs`, `wheel` oder `tests` erzwingt bei `inputs.force_full_ci == true` keinen Lauf oder prüft fälschlich `github.event_name == 'workflow_call'` | `test_ebt_mr5_ci_matrix_and_docs_never_skipped_on_force_full_ci` | **ROT** |
| **`M-R6`** | `ci.yml` triggert doppelt auf `v*`-Tags (leeres `on: push:`) oder deaktiviert Branch-Pushes (`tags-ignore` ohne `branches`) | `test_ebt_mr6_ci_push_trigger_avoids_duplicate_tag_runs_without_branch_blackout` | **ROT** |
| **`M-R7`** | Privilegien-Eskalation (`jobs.ci` erhält `contents: write`/`id-token: write`) oder Inline-`${{` in `release.yml`-`run:`-Blöcken | `test_ebt_mr7_release_permissions_least_privilege_and_run_hygiene` | **ROT** (da `jobs.ci` fehlt) |
| **`M-R8`** | `../../../../../../scripts/classify_ci_changes.py` bricht fail-safe bei `GITHUB_EVENT_NAME=workflow_call` oder `test_ci_workflow_docs_gate.py` regrediert | `test_ebt_mr8_classifier_fail_safe_on_workflow_call_event` + Bestandssuite `test_ci_workflow_docs_gate.py` | **GRÜN** (Bestands-Regressionsanker) |
| **`M-R9`** | Kommentar- oder Falsch-Job-Täuschung (`# needs: ci`, `needs: ci` in `steps`/`run:`) | `test_ebt_mr9_yaml_contract_parser_rejects_commented_and_misplaced_directives` (synthetische Negativ-Proben) | **GRÜN** (Parser-Kalibrierung) |

### 4.3 Konkrete Vertragstest-Spezifikation für `PHASE_RED`

- **Ziel-Testdatei (Allowlist `PHASE_RED`):** `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` (`pytestmark = pytest.mark.meta`).
- **Bestehende Testdateien:** `../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py` bleibt unverändert (`0` Diff) als grüne Bestands-Regression.
- **Abhängigkeiten:** Ausschließlich Python-Stdlib (`importlib.util`, `re`, `pathlib`, `typing`), `pytest` sowie `from qb_cubie import EBT, WorldState` — **keine neuen Pakete (`pyyaml` wird nicht benötigt)**.
- **Stdlib-YAML-Parser-Helfer (direkt im Modul, streng typisiert für `mypy` & `ruff` gemäß F3):**
  - `_strip_yaml_comment(line: str) -> str` (respektiert einfache/doppelte Anführungszeichen).
  - `_extract_top_section(text: str, section_name: str) -> list[str]` (Top-Level-Blöcke `on`, `permissions`, `jobs`).
  - `_extract_jobs_blocks(text: str) -> dict[str, list[str]]` (2-Space-Job-Keys unter `jobs:`, kommentarfeste Erkennung).
  - `_extract_indented_block(lines: list[str], key: str, indent: int) -> list[str]` und `_extract_scalar_field(lines: list[str], key: str, indent: int) -> str | None` (strikt auf Ziel-Einrückungsebene, ignoriert tiefere `steps:`/`run:`-Zeilen).
  - `_parse_needs_field(job_lines: list[str]) -> set[str]` (unterstützt Skalar `needs: ci`, Inline-Liste `needs: [ci, release]` und Block-Liste `needs:\n      - ci\n      - release`).
  - `_extract_run_blocks(text: str) -> list[str]` (Security-Hygiene gegen `${{` in `run:`-Skriptkörpern).
- **Erwartetes `PHASE_RED`-Signal:**
  1. Bestand grün: `.venv/bin/python -m pytest -q tests/tests_meta/test_ci_workflow_docs_gate.py` (`31 passed`).
  2. Neue Verträge deterministisch rot: `.venv/bin/python -m pytest -q tests/tests_meta/test_release_workflow_ci_gate.py` (`7 failed` auf `M-R1`..`M-R7`, `2 passed` auf `M-R8` & `M-R9`, Exit `1`).
  3. Statische Hygiene (F3): `.venv/bin/ruff check tests/tests_meta/test_release_workflow_ci_gate.py` und `MYPYPATH=src .venv/bin/mypy tests/tests_meta/test_release_workflow_ci_gate.py` (jeweils Exit `0`).

---

## 5. Entscheidungsmatrix (`E1`–`E6`) für *Consent-by-Exception*

Freigabe im Folge-Knoten erfolgt über **`EMPFEHLUNGEN: ALLE`** (bereits in [`RUN-1.md`](RUN-1.md) hinterlegt) plus eventuelle explizite Abweichungen:

| ID | Gestaltungsfrage | **Standard-Empfehlung** | Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | **Gating-Architektur (`release.yml` $\leftrightarrow$ `ci.yml`)** | **Option B:** Lokaler `workflow_call`-Job `ci` (`uses: ./.github/workflows/ci.yml`) in `release.yml`, `needs: ci` auf `release`, `needs: [ci, release]` auf `pypi-publish`. | Option A (API-Polling) führt Race-Conditions, Runner-Leerlauf und Name-Drift ein; Option C bricht `test_ci_workflow_docs_gate.py` und verschiebt Gates außerhalb von Git. |
| **`E2`** | **Vollständige 6×-Matrix + `docs` bei `workflow_call` & `classify_ci_changes.py`** | **`inputs.force_full_ci`** (`type: boolean`, `required: false`, `default: true`) in `ci.yml` + `inputs.force_full_ci == true \|\| ...` auf `docs`, `wheel`, `tests` + `with: force_full_ci: true` in `release.yml`; **`../../../../../../scripts/classify_ci_changes.py` bleibt unverändert (`0` Diff)**. | Prüfung von `github.event_name == 'workflow_call'` schlägt auf GitHub still fehl; Änderung an `classify_ci_changes.py` verletzt `exclusive_invariant` in `test_ci_workflow_docs_gate.py`. |
| **`E3`** | **Tag-Push-Deduplizierung in `ci.yml`** | **`on.push.branches: ['**']`** in `ci.yml` (ohne `tags:`/`tags-ignore:`). Alle Branches behalten CI; `v*`-Tags laufen genau einmal über `release.yml -> ci.yml`. | Bloßes `on: push:` verdoppelt die 6-OS-Matrix auf jedem Release-Tag; bloßes `tags-ignore:` ohne `branches:` legt sämtliche Branch-CI lahm. |
| **`E4`** | **Least-Privilege-Rechte & Job-Topologie in `release.yml`** | **3-Job-Topologie** (`ci` [`contents: read`] $\to$ `release` [`contents: write`] $\to$ `pypi-publish` [`id-token: write`]); bestehender `check_wheel.py`-Finalcheck im `release`-Job bleibt erhalten; kein separater `verify-tag`-Vorjob. | Ein zusätzlicher `verify-tag`-Job vergrößert den Umbau unnötig; fehlendes `permissions: contents: read` auf `jobs.ci` weicht Least-Privilege-Dokumentation auf. |
| **`E5`** | **Vertragstest-Pfad & YAML-Parsing (`PHASE_RED`)** | Neue Datei **`../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py`** (`pytest.mark.meta`, `EBT`/`WorldState`), 100 % Stdlib-Strukturparser (kommentar-/einrückungssensitiv + Mutanten-Selbsttests), ohne `PyYAML`; `test_ci_workflow_docs_gate.py` unverändert. | Nachinstallation von `pyyaml` würde `../../../../../../pyproject.toml`/`uv.lock` (Out-of-Scope in `RUN-1`) ändern; naive Substring-Checks riskieren *Vacuous Passes*. |
| **`E6`** | **`LIVING_DOCS`-Synchronisation nach `PHASE_GREEN`** | `BUG-011` aus [`../../../../../../KNOWN_ISSUES.md`](../../../../../../KNOWN_ISSUES.md) ins Archiv `SOLVED_ISSUES.md` überführen und [`DEV-GUIDE_Release-Preparation.md`](../../../../../dev/DEV-GUIDE_Release-Preparation.md) (Abschnitte 1 & 6) auf die 3-Job-Kette (`ci` $\to$ `release` $\to$ `pypi-publish`) aktualisieren. | Release-Handbuch und `../../../../../../KNOWN_ISSUES.md` driften gegenüber den produktiven Workflows auseinander. |

---

## 6. Besonderheiten & Übergabehinweise für Folge-Knoten

1. **Für `PHASE_RED`:** Nur `../../../../../../tests/tests_meta/test_release_workflow_ci_gate.py` anlegen (`0` Diff in `.github/`, `src/`, `scripts/`, `docs/`, `test_ci_workflow_docs_gate.py`). Vor dem Freeze zwingend `ruff check` und `MYPYPATH=src mypy` (F3) sowie den Beleg ausführen, dass `M-R1`–`M-R7` deterministisch rot sind, während `M-R8`, `M-R9` und `test_ci_workflow_docs_gate.py` grün sind.
2. **Für `PHASE_GREEN`:** Allowlist strikt auf `../../../../../../.github/workflows/ci.yml` und `.github/workflows/release.yml` beschränken (`scripts/classify_ci_changes.py` bleibt unangetastet!). Die bestehenden Substrings `needs.changes.outputs.run_docs_gate == 'true'` und `needs.changes.outputs.run_full_matrix == 'true'` in `ci.yml` wortgetreu beibehalten, damit `test_ci_workflow_docs_gate.py` ohne Reibung grün bleibt.
3. **Für `LIVING_DOCS`:** `../../../../../../KNOWN_ISSUES.md`, `docs/misc/lake/SOLVED_ISSUES.md` und `docs/dev/DEV-GUIDE_Release-Preparation.md` auf den realen `PHASE_GREEN`-Stand abgleichen (`Code-as-Source-of-Truth`, `PM4`) und `docframe update` (2×) + `pytest tests/test_doc_frame.py tests/test_doc_ensurance.py` grün abnehmen.

---

## 7. Verifikationstabelle

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight & `HEAD` | `git status --short && git log -n 1 --oneline` | Sauber (nur Klasse-1/2-Laufartefakte unter `../../../../runs`); `HEAD = 449558f4` |
| Empirischer YAML-Parser-Check | `.venv/bin/python -c "import importlib.util; print(importlib.util.find_spec('yaml'), importlib.util.find_spec('ruamel'))"` | `None None` (auch `msgspec.yaml.decode` wirft `ImportError` mangels `PyYAML`) |
| Bestands-CI-Meta-Gate | `.venv/bin/python -m pytest -q tests/tests_meta/test_ci_workflow_docs_gate.py` | `31 passed in 2.48s` (Exit `0`) |
| DocFrame-Sync (Lauf 1 & 2) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-1.md` | Lauf 1 & Lauf 2: `Updated 0 file(s); all frames up to date.` (Exit `0`) |
| DocFrame-Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-1.md --format text` | `OK` (Exit `0`, `0` Diagnosen) |
| DocEnsurance-Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/run_004_gutachten/HYPOTHESIS_RUN-1.md --format text` | `OK` (Exit `0`, `0` Diagnosen) |
| Schreibgrenzen-Check | `git status --short` | `0` Änderungen in `../../../../../../src`, `tests/`, `.github/`, `scripts/`, produktiven `docs/` und Root-`*.md` (nur `?? docs/misc/runs/RUN-004.md` & `?? docs/misc/runs/run_004_gutachten/`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" mode="manual" -->
---

**Verknüpfte Referenz-Dokumente im Repository:**  
[RUN-1 (`RUN-1.md`)](RUN-1.md) • [Serien-Auftrag (`RUN-004.md`)](../RUN-004.md) • [Knoten: HYPOTHESIS](../../../../../tgd/NODE_HYPOTHESIS.md) • [TGD-Workflow-Profil](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) • [Berichts-Leitfaden (`CUBIE_DOC_FRAME_2`)](../../../../../dev/DEV-GUIDE_Agent-Reports.md) • [Release-Leitfaden](../../../../../dev/DEV-GUIDE_Release-Preparation.md) • [Release-Workflow](../../../../../../.github/workflows/release.yml) • [CI-Workflow](../../../../../../.github/workflows/ci.yml) • [CI-Change-Classifier](../../../../../../scripts/classify_ci_changes.py) • [CI-Docs-Gate-Tests](../../../../../../tests/tests_meta/test_ci_workflow_docs_gate.py) • [Bekannte Bugs (`../../../../../../KNOWN_ISSUES.md`)](../../../../../../KNOWN_ISSUES.md)
<!-- /qb:frame -->
