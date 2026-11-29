<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="High" -->
# Hypothesen & Meta-QA: `BUG-008` (`DocFrame`/`DocEnsurance`) & `BUG-009` (CI Doku-Gate)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** High
- **Analysedatum:** 29. November 2026, ~01:05 (CET)
- **Synthesebasis:** `KNOWN_ISSUES.md`, `docs/misc/runs/orchestrator_attempt_2/RUN-1.md`, `src/qb_cubie/core/services/doc_frame/{presets.py,doc_frame.py,doc_frame_rules.py,rule_profiles.py,_catalog_scanner.py,protocols.py}`, `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py`, `src/qb_cubie/core/service_core/rules.py`, `.github/workflows/{ci.yml,release.yml,benchmarks.yml}`, `scripts/{check_wheel.py,provision_test_arenas.py}`, `tests/{test_doc_frame.py,test_doc_ensurance.py,test_styleguide.py,tests_core/tests_services/test_service_architecture_gate.py,tests_core/tests_service_core/test_rules_and_docframe.py}`
- **Stand:** qb-cubie (`v0.1.3`, Branch `main`, Commit `27e9ee00`)
- **Git-Log:** `27e9ee00` ("Tried to prepare orchestrator_attempt_2/RUN-1.md")

---

```text
TGD-Rolle: NODE_HYPOTHESIS (Modus A — Pre-Red-Entwurf & Meta-QA)
Zyklus: orchestrator_attempt_2
Pre-Flight:
  $ git status --short && git log -n 1 --oneline
  27e9ee00 (HEAD -> main) Tried to prepare orchestrator_attempt_2/RUN-1.md
  (Arbeitsverzeichnis sauber — 0 fremde Änderungen, Klasse 3 frei)
```
<!-- /qb:frame -->

## 1. Kurzfassung (Executive Summary)

Dieser Hypothesenbericht liefert den falsifizierbaren Pre-Red-Entwurf samt Vier-Säulen-Meta-QA und Gate-Kollisionsprobe für [`BUG-008`](../../../../KNOWN_ISSUES.md#bug-008-docframe-foot-zone-kopplung-update-überschreibung-kuratierter-footer--1-tupel-regelübergabe) und [`BUG-009`](../../../../KNOWN_ISSUES.md#bug-009-github-actions-ci-matrix-läuft-bei-reinen-dokumentations-änderungen-vollständig-durch) im Zyklus `orchestrator_attempt_2` (Auftrag: [`RUN-1.md`](./RUN-1.md); rein dokumentarischer Entwurf ohne Änderungen an `src/`, `tests/`, `.github/` oder `scripts/`).

* **Kernbefund `BUG-008` (vier gekoppelte Architektur-Lücken):**
  1. `FramePattern` (`presets.py`) besitzt kein `optional_foot`-Flag; alle drei Standard-Presets (`CUBIE_DOC_FRAME_1..3`) rendern `foot=STD_FOOTER_BLOCKS` identisch.
  2. `FramePattern.render_zone("foot", ctx)` und `DocFrame._render_single_span()` überschreiben kuratierte Footer in `CUBIE_DOC_FRAME_2`/`CUBIE_DOC_FRAME_3` ungeprüft mit `STD_FOOTER_BLOCKS`; ein `mode="auto"|"manual"`-Attribut existiert bislang nicht.
  3. `DocFrameMissing` (`_has_missing_zones`) verlangt `zone="foot"` ausnahmslos als `error` (und blockiert damit `DocFrameFootLinks(severity="warning")` bei fußlosen `FRAME_2`/`FRAME_3`-Dokumenten), während `DocFrameOutdated._should_skip_span` ohne explizites `allow_empty_foot=True` nur komplett linkfreie `foot`-Zonen überspringt. **Kritische *Vacuous-Pass*-Gefahr:** Würde `DocFrameMissing` fußlose `FRAME_2`/`FRAME_3`-Dokumente zulassen, während `DocFrameOutdated._check_parsed` weiterhin unparametrisiert `_has_missing_zones` aufruft, würde `DocFrameOutdated` fußlose Dokumente stillschweigend überspringen (`[]`) und veraltete `head`- oder `router`-Zonen nicht mehr melden!
  4. `DocFrame.check(..., rules=...)` delegiert unnormalisiert an `FileCheckRunner` (`RuleRegistry.register(*rules)` scheitert an nicht-iterierbarem `DocFrameRuleSet`), und `DocEnsurance._build_rules()` ruft `len(custom)` direkt auf (scheitert an `DocRuleSet` ohne `__len__` und iteriert versehentlich über `str`).
* **Kernbefund `BUG-009` (CI-Routing & Fail-Safe-Lücke):** `.github/workflows/ci.yml` besitzt weder Pfad-Klassifikation noch ein dediziertes `docs`-Gate; jeder Doku-Commit startet die vollständige 4er-Matrix (`ubuntu-24.04` & `macos-15` × Python `3.13` & `3.14` inkl. `slow`-Tests und `wheel`-Builds). Die empfohlene Lösung kombiniert einen Zero-Dependency-Python-Klassifikator [`scripts/classify_ci_changes.py`](../../../../scripts/classify_ci_changes.py) (da `PyYAML` im `.venv` nicht installiert ist und externe Marketplace-Actions vermieden werden) mit einem schlanken `changes`- und `docs`-Job in `.github/workflows/ci.yml`.
* **Entscheidungsreife:** Alle sieben Design-Weichenstellungen `E1..E7` sind mit **Standard-Empfehlungen** für *Consent-by-Exception* (`EMPFEHLUNGEN: ALLE`) und einer 12-teiligen Mutanten-Matrix (`M1..M12`) ausgearbeitet.

---

## 2. Belegte Ist-Vermessung ($Q_{\text{Ist}}$)

### 2.1 Ist-Vermessung `BUG-008` (`DocFrame` & `DocEnsurance`)

| Aspekt | Realer Bestand (Datei, Zeile, Symbol) | Beobachtetes Ist-Verhalten ($Q_{\text{Ist}}$) |
| :--- | :--- | :--- |
| **Preset-Struktur (`FramePattern`)** | `src/qb_cubie/core/services/doc_frame/presets.py:31-51` (`FramePattern`, `render_zone`), `:138-160` (`CUBIE_DOC_FRAME_1..3`) | `FramePattern` besitzt nur `id`, `head`, `foot`, `router` (kein `optional_foot: bool = False`). `render_zone("foot", ctx)` rendert stets `self.foot` (`STD_FOOTER_BLOCKS`). |
| **`DocFrame.update()`-Überschreibung** | `src/qb_cubie/core/services/doc_frame/doc_frame.py:178-189` (`_render_single_span`) | Ruft unkonditioniert `pattern.render_zone(span.zone, ctx)` (`:186`) auf und setzt `lead_nl = "\n\n"` für `zone == "foot"` (`:187`). Kuratierte Footer oder `mode="manual"`-Zonen werden überschrieben. |
| **Tag-Attribut-Validierung** | `src/qb_cubie/core/services/doc_frame/_catalog_scanner.py:19-23` (`_validate_frame_attrs`), `protocols.py:15-32` | Prüft nur nicht-leere `id` und `zone in ("head", "router", "foot")`. Kein `mode="auto"|"manual"`-Vertrag für `zone="foot"`. |
| **`DocFrameMissing` / `_has_missing_zones`** | `src/qb_cubie/core/services/doc_frame/doc_frame_rules.py:37-50` (`_has_missing_zones`), `:167-190` (`DocFrameMissing`) | Zeile `:44` prüft hart `if "head" not in zones or "foot" not in zones:`. Selbst bei `CUBIE_DOC_FRAME_2`/`3` erzeugt fehlendes `foot` immer `DOCFRAME-MISSING` (`error`), wodurch `DocFrameFootLinks._check_parsed` (`:362-363`, fehlende `foot`-Zone) im Profil-Verbund effektiv tot liegt. |
| **`DocFrameOutdated` & `CUBIE_DOCFRAME_RULE_SET`** | `doc_frame_rules.py:257-330` (`DocFrameOutdated`), `rule_profiles.py:187-218` (`CUBIE_DOCFRAME_RULE_SET`), `tests/test_doc_frame.py:19-56` | `DocFrameOutdated._check_parsed` (`:284`) bricht bei `_has_missing_zones(...)` mit `[]` ab. `_should_skip_span` (`:320`) überspringt `foot` nur bei `self.allow_empty_foot and span.zone == "foot" and not _has_markdown_links(span.inner_content)`. Daher benötigen `FRAME_2`/`FRAME_3` in `rule_profiles.py:202,212` und `tests/test_doc_frame.py:33,44` zwingend `allow_empty_foot=True`, und kuratierte Links lösen `DOCFRAME-OUTDATED` aus. |
| **`rules=`-Übergabe in `DocFrame.check()`** | `doc_frame.py:100-120` (`DocFrame.check`), `src/qb_cubie/core/service_core/rules.py:96-100,253-264` (`RuleRegistry.register`, `FileCheckRunner._coerce_runner_rules`) | `DocFrame.check(rules=REPO_DOCFRAME_RULES)` reicht `rules` unverändert an `FileCheckRunner` durch; `RuleRegistry.register(*rules)` scheitert an nicht-iterierbarem `DocFrameRuleSet` mit `TypeError` (und zerlegt bare `str` in Einzelzeichen). |
| **`rules=`-Übergabe in `DocEnsurance`** | `src/qb_cubie/core/services/doc_ensurance/doc_ensurance.py:113-171` (`__init__`, `_build_rules`, `_unpack_rule_sets`) | `_build_rules` (`:152`) wertet `len(custom) == 0` vor jeder Typprüfung aus: `DocRuleSet` scheitert ohne `__len__`, bare `str` läuft durch `len()` und wird in Zeichen zerlegt. Gleichzeitig verlangt `tests/tests_core/tests_services/tests_doc_ensurance/test_doc_rule_edge_cases.py:330-335` zwingend den Erhalt von `rules=()` (`OutputMatchRule`-Semantik). |

### 2.2 Ist-Vermessung `BUG-009` (GitHub Actions CI & Test-Umgebung)

| Aspekt | Realer Bestand (Datei, Zeile, Befund) | Beobachtetes Ist-Verhalten ($Q_{\text{Ist}}$) |
| :--- | :--- | :--- |
| **Workflow-Trigger & Rechte** | `.github/workflows/ci.yml:1-9` | Trigger `push`, `pull_request`, `workflow_dispatch`; `permissions: contents: read`. Keine Pfad-Filter, keine vorgelagerte Change-Detection. |
| **Aktive Jobs & Matrix** | `.github/workflows/ci.yml:11-62` (`wheel`, `tests`) | Beide Jobs laufen für `os: [ubuntu-24.04, macos-15]` und `python: ['3.13', '3.14']` (`windows-2022` per Kommentar `:19-21,43-45` ausgeklammert). `tests` installiert Dev-Deps, provisioniert alle Test-Arenen (`scripts/provision_test_arenas.py`) und führt `not slow` + `slow` aus. |
| **Doku-Marker in der Test-Suite** | `tests/conftest.py:28-29`, `tests/test_doc_frame.py`, `tests/test_doc_ensurance.py` | Beide Doku-Gate-Dateien sind mit `("meta", "lint", "services")` (automatisch `fast`) getaggt, nutzen `TempFS` (keine `PyVenv`-Arena-Provisionierung nötig) und decken `CUBIE_DOCFRAME_RULE_SET` sowie `REPO_DOC_RULES` mit `DOC_EXCLUDES` vollständig ab. |
| **Vorhandene CI-Skripte & Abhängigkeiten** | `scripts/check_wheel.py`, `scripts/provision_test_arenas.py`, `pyproject.toml:21-51` | Alle Hilfsskripte unter `scripts/` sind reine Stdlib-/In-Repo-Python-Skripte. **`PyYAML` ist im `.venv` nicht installiert** (`ModuleNotFoundError: No module named 'yaml'`). |

---

## 3. Konkurrierende Makro-Konzepte (A vs. B vs. C)

### 3.1 Makro-Konzepte für `BUG-008`

| Kriterium | Option A: Minimal-Eingriff (nur Regel-Workarounds) | Option B (Standard-Empfehlung): Preset-gestützte Zonen-Autonomie & Fassaden-Normalisierung | Option C: Streng formalisierter Ausbau (Globaler `service_core`-Umbau + neues `foot`-Attributmodell) |
| :--- | :--- | :--- | :--- |
| **Kernidee** | Nur `_should_skip_span` um `optional_foot` auf `frame_id`-Strings erweitern und `RuleRegistry.register` global umbauen. | `FramePattern.optional_foot`, `mode="auto"\|"manual"` auf `zone="foot"`, Signaturerkennung für `STD_FOOTER_BLOCKS`, Entkopplung in `DocFrameMissing`/`DocFrameOutdated` und lokale `rules=`-Normalisierung in `DocFrame.check()` & `DocEnsurance`. | Neues `ZonePolicy`-Objekt in `service_core`, generische `RuleContainer`-Protokolle in `service_core.rules`, erzwungene Migration aller `tests/`-Aufrufe weg von 1-Tupeln. |
| **Stärken** | Geringer Zeilenzuwachs. | Hält Domain-Logik in `doc_frame` bzw. `doc_ensurance`, wahrt `META-SERVICE-CORE-NEUTRALITY` und `META-SERVICE-DOMAIN-COUPLING`, volle Rückwärtskompatibilität (`allow_empty_foot`, `rules=()`). | Maximale Abstraktion für künftige Services. |
| **Risiken / Bruchstellen** | `[RISIKO]` String-Hardcoding auf `CUBIE_DOC_FRAME_2`/`3` bricht bei Custom-Presets; globale Änderung an `RuleRegistry` gefährdet `DocEnsurance(rules=())`-Vertrag; `DocFrame.update()` überschreibt weiterhin kuratierte Footer. | `[RISIKO]` Signaturerkennung (`<div align="center">` / `<center>` + `cubie-small.png`) erfordert bei bewusst zentrierten Eigen-Footern mit genau diesem Logo explizites `mode="manual"`. Durch `mode="manual"` sauber aufgelöst. | `[RISIKO]` Kollidiert mit `SERVICE_MODULE_LINE_LIMIT = 500` (besonders in `doc_ensurance.py` mit 422 Zeilen), verletzt potenziell `META-SERVICE-CORE-NEUTRALITY` durch Doku-Konzepte im Core und sprengt den Scope von `BUG-008`. |

### 3.2 Makro-Konzepte für `BUG-009`

| Kriterium | Option A: Workflow-`paths:` / `paths-ignore:` | Option B (Standard-Empfehlung): Stdlib-Klassifikator `scripts/classify_ci_changes.py` + `changes`/`docs`-Jobs in `ci.yml` | Option C: `dorny/paths-filter` + separater `docs.yml`-Workflow + explizite CLI-Matrix |
| :--- | :--- | :--- | :--- |
| **Kernidee** | `paths:`-Filter direkt unter `on: push` / `pull_request` in `.github/workflows/ci.yml` oder Auslagerung in zwei Workflows. | Zero-Dependency-Skript `scripts/classify_ci_changes.py` ermittelt geänderte Pfade über `git diff`, erzwingt Fail-Safe-Allowlist und steuert `docs` vs. `wheel`/`tests` über `needs: changes`. | Drittanbieter-Action `dorny/paths-filter@v3` in einem zweiten Workflow `docs.yml` mit separaten CLI-Aufrufen (`docframe check`, `docensurance check`, `pytest`). |
| **Stärken** | Keine zusätzlichen Skripte. | Zero-Dependency (kein Node/Action-Supply-Chain-Risiko), direkt per `EBT` in `pytest` lokal testbar, eindeutige gegenseitige Exklusivität (`run_docs_gate` vs. `run_full_matrix`), sichere `env:`-Übergabe ohne Shell-Injection. | Kurze YAML-Konfiguration. |
| **Risiken / Bruchstellen** | `[BLOCKER]` Bei `paths-ignore: ['docs/**']` läuft bei reinen Doku-PRs **gar kein** CI-Check (`Pending`-Falle bei Branch Protection, und `BUG-009` verlangt explizit das Doku-Gate!). Dual-Workflows mit `paths:` verpassen `workflow_dispatch`- und Misch-PR-Edge-Cases. | `[RISIKO]` Bei flachem Checkout (`fetch-depth: 1`), `workflow_dispatch` oder Zero-SHA liefert `git diff` keine verlässliche Historie. Mit `fetch-depth: 0` und explizitem Fail-Safe-Fallback auf `run_full_matrix=true` vollständig entschärft. | `[RISIKO]` Externe Marketplace-Abhängigkeit, Pfadlogik nicht lokal über `pytest` falsifizierbar, doppelte Pflege von `docs.yml` und `ci.yml` sowie fehlende `DOC_EXCLUDES` bei nackten CLI-Aufrufen. |

---

## 4. Falsifizierbare Ziel-Architektur ($Q_{\text{Soll}}$)

### 4.1 `BUG-008` — Hypothesen `H1..H4`

#### `H1`: Preset-Eigenschaft `FramePattern.optional_foot` (`presets.py`)

* **Ist-Befund:** `FramePattern` (`presets.py:31-51`) kennt kein `optional_foot`-Attribut; `CUBIE_DOC_FRAME_1..3` verhalten sich beim Fehlen oder Kuratieren von `zone="foot"` unterschiedslos.
* **Hypothese & Ziel-Skizze (`Soll`):** `FramePattern` erhält das Feld `optional_foot: bool = False`. `__post_init__` prüft mit einem `STATE-GUARD` (`if not isinstance(self.optional_foot, bool): raise TypeError("STATE-GUARD: FramePattern.optional_foot must be a bool.")`). `CUBIE_DOC_FRAME_1` setzt `optional_foot=False`, während `CUBIE_DOC_FRAME_2` und `CUBIE_DOC_FRAME_3` `optional_foot=True` setzen.
* **Gegenhypothese / Risiko:** Ein fehlender `bool`-Guard würde `optional_foot=1` oder `"false"` still akzeptieren (in Python ist `"false"` truthy!).
* **Objektives Falsifikationskriterium:** `EBT`-Verträge prüfen `CUBIE_DOC_FRAME_1.optional_foot is False`, `CUBIE_DOC_FRAME_2.optional_foot is True`, `CUBIE_DOC_FRAME_3.optional_foot is True` sowie `TypeError("STATE-GUARD: ...")` für `optional_foot=1`, `"true"` und `None`.

#### `H2`: Schutz kuratierter Footer, `mode="auto"|"manual"` & Idempotenz (`presets.py`, `doc_frame.py`, `_catalog_scanner.py`, `protocols.py`)

* **Ist-Befund:** `_validate_frame_attrs` (`_catalog_scanner.py:19-23`) validiert kein `mode`-Attribut auf `zone="foot"`, `FramePattern.render_zone("foot", ctx)` (`presets.py:46-51`) rendert stets `STD_FOOTER_BLOCKS`, und `DocFrame._render_single_span` (`doc_frame.py:178-189`) ersetzt jedes `foot`-Span mit `lead_nl = "\n\n"`.
* **Hypothese & Ziel-Skizze (`Soll`):**
  1. `protocols.py` definiert `VALID_FOOT_MODES = ("auto", "manual")` und `validate_foot_mode(mode)`. `_validate_frame_attrs` validiert bei `zone == "foot"` ein vorhandenes `mode`-Attribut über `validate_foot_mode` (ungültige Werte lösen sofort `ValueError("STATE-GUARD: ...")` aus).
  2. Eine gemeinsame Domain-Hilfsfunktion (auf `FramePattern` bzw. in `presets.py`) klassifiziert `zone="foot"` eindeutig:
     * **Striktes Preset (`optional_foot=False`, z. B. `CUBIE_DOC_FRAME_1`):** `mode="manual"` löst explizit `ValueError("STATE-GUARD: ...")` aus (Entscheidung `E2`); ohne `mode` oder mit `mode="auto"` wird immer `STD_FOOTER_BLOCKS` gerendert.
     * **Optionales Preset (`optional_foot=True`, `FRAME_2`, `FRAME_3`):**
       * `mode="manual"` bewahrt den Footer **immer** (auch wenn leer oder mit `<div align="center">` + `cubie-small.png` formatiert).
       * `mode="auto"` rendert **immer** `STD_FOOTER_BLOCKS` (überschreibt also auch kuratierte Inhalte).
       * Ohne `mode` (Default): Ist `span.inner_content.strip()` nicht leer **UND** besitzt **nicht** die Auto-Signatur (`("<div align=\"center\">" in text or "<center>" in text) and "cubie-small.png" in text`), gilt der Footer als **kuratiert** und wird bewahrt. Leere `foot`-Blöcke (`not span.inner_content.strip()`) und erkannte (auch veraltete) Standard-Footer werden weiterhin mit `STD_FOOTER_BLOCKS` gerendert/aktualisiert.
  3. **Idempotente & byte-treue Bewahrung:** `FramePattern.render_zone("foot", ctx)` gibt bei bewahrten/manuellen Footern `ctx.span.inner_content.strip()` zurück (so dass `DocFrameOutdated` beim `.strip()`-Vergleich exakt Gleichheit sieht), und `DocFrame._render_single_span()` gibt bei bewahrten/manuellen Footern `full_text[span.start_idx : span.end_idx]` unverändert zurück — damit bleiben auch leere `mode="manual"`-Blöcke oder kuratierte Footer ohne führende Leerzeile bereits beim **1. Lauf** von `DocFrame.update()` byte-identisch (`Updated 0 file(s)`).
* **Gegenhypothese / Risiko:** Würde `DocFrame._render_single_span()` für bewahrte Footer pauschal `lead_nl = "\n\n"` erzwingen, erhielte ein leerer `mode="manual"`-Footer unnötige Leerzeilen (`\n\n\n`) und ein kompakter kuratierter Footer würde beim 1. Update umformatiert.
* **Objektives Falsifikationskriterium:** `DocFrame.update()` lässt einen kuratierten `FRAME_2`/`FRAME_3`-Footer (mit und ohne führende Leerzeile) und einen leeren sowie zentrierten `mode="manual"`-Footer unverändert (Lauf 1 & 2: `updated_files == ()`), befüllt einen leeren Footer ohne `mode` mit `STD_FOOTER_BLOCKS` (Lauf 2 idempotent), aktualisiert einen veralteten `<center>...cubie-small.png...</center>`-Standard-Footer, überschreibt bei `mode="auto"` mit `STD_FOOTER_BLOCKS` und wirft `ValueError("STATE-GUARD: ...")` bei `mode="manual"` auf `CUBIE_DOC_FRAME_1` sowie bei `mode="invalid"`.

```mermaid
flowchart TD
    Start["zone='foot' auswerten"] --> ValidMode{"mode gültig?<br/>(auto | manual | fehlt)"}
    ValidMode -->|Nein| ErrMode["ValueError: STATE-GUARD"]
    ValidMode -->|Ja| Strict{"pat.optional_foot?"}
    Strict -->|False| StrictManual{"mode == 'manual'?"}
    StrictManual -->|Ja| ErrStrict["ValueError: STATE-GUARD"]
    StrictManual -->|Nein| RenderAuto["STD_FOOTER_BLOCKS rendern"]
    Strict -->|True| ExplicitMode{"mode gesetzt?"}
    ExplicitMode -->|"mode='manual'"| Preserve["Unverändert bewahren<br/>(auch leer / zentriert)"]
    ExplicitMode -->|"mode='auto'"| RenderAuto
    ExplicitMode -->|Fehlt| IsEmpty{"inner_content.strip()<br/>leer?"}
    IsEmpty -->|Ja| RenderAuto
    IsEmpty -->|Nein| AutoSig{"Signatur:<br/>(&lt;div align='center'&gt; | &lt;center&gt;)<br/>UND cubie-small.png?"}
    AutoSig -->|Ja| RenderAuto
    AutoSig -->|Nein| Preserve
```

#### `H3`: Regel-Entkopplung in `DocFrameMissing`, `DocFrameOutdated` & `DocFrameBrokenRoute` (`doc_frame_rules.py`, `rule_profiles.py`)

* **Ist-Befund:** `_has_missing_zones` (`doc_frame_rules.py:44`) erzwingt `foot` unabhängig vom Preset; `DocFrameOutdated._check_parsed` (`:284`) bricht bei fehlendem `foot` mit `[]` ab, und `DocFrameOutdated._should_skip_span` (`:320`) erfordert explizites `allow_empty_foot=True`.
* **Hypothese & Ziel-Skizze (`Soll`):**
  1. `DocFrameMissing(severity="error", require_foot: bool | None = None)` mit `STATE-GUARD` (`require_foot is not None and not isinstance(require_foot, bool)` $\to$ `TypeError`).
  2. `_has_missing_zones(spans, unclosed, patterns, *, require_foot: bool | None = None)` delegiert die `foot`-Pflicht an `_requires_foot_zone(spans, patterns, require_foot)`:
     * `require_foot is True` $\to$ `True`
     * `require_foot is False` $\to$ `False`
     * `require_foot is None` $\to$ `any(not patterns[s.frame_id].optional_foot for s in spans)`
     * `head` (und `router` bei Presets mit `pat.router`) bleiben unabhängig von `require_foot` Pflicht (`unclosed` und leere Dateien melden weiterhin `DOCFRAME-MISSING`).
  3. `DocFrameOutdated` behält `allow_empty_foot: bool = False` aus Rückwärtskompatibilität. `_check_parsed` ruft `_has_missing_zones(spans, unclosed, patterns, require_foot=None)` auf, damit fußlose `FRAME_2`/`FRAME_3`-Dokumente weiterhin `head` und `router` aktiv prüfen (**Schutz vor *Vacuous Pass***).
  4. `_should_skip_span` überspringt eine leere/linkfreie `foot`-Zone (sofern kein Upstream-Fehler vorliegt und nicht explizit `mode="auto"` gesetzt wurde), wenn `self.allow_empty_foot` **oder** `pat.optional_foot` gilt. Zusätzlich propagiert `_run_scoped_rules` (`rule_profiles.py:60-76`) bei Anwesenheit von `DocFrameFootLinks(severity="warning")` im selben `FrameRuleProfile` automatisch `allow_empty_foot=True` via `dataclasses.replace`, sodass auch benutzerdefinierte Presets ohne `optional_foot=True` in Kombination mit `DocFrameFootLinks(severity="warning")` ohne explizites `allow_empty_foot=True` funktionieren.
  5. `CUBIE_DOCFRAME_RULE_SET` (`rule_profiles.py:187-218`) nutzt in `FRAME_2` und `FRAME_3` direkt `DocFrameOutdated(severity="error")` ohne `allow_empty_foot=True`; `DocFrameBrokenRoute` prüft weiterhin alle Links in kuratierten `foot`-Zonen als `error`.
* **Gegenhypothese / Risiko:** Würde `DocFrameOutdated._check_parsed` nicht ebenfalls auf `require_foot=None` umgestellt, würden fußlose `FRAME_2`/`FRAME_3`-Dokumente komplett ungeprüft als `passed=True` durchrutschen (*Vacuous Pass*). Und würde `_should_skip_span` eine leere `foot`-Zone mit explizitem `mode="auto"` überspringen, bliebe ein vergessenes `DocFrame.update()` auf `mode="auto"` unentdeckt.
* **Objektives Falsifikationskriterium:**
  * Fußloses `FRAME_2` mit gültiger Provenance: `DocFrameMissing` meldet `[]`, `DocFrameOutdated` meldet `[]`, `CUBIE_DOCFRAME_RULE_SET` liefert `passed=True` und `[("DOCFRAME-FOOT-LINKS", "warning")]`.
  * Fußloses `FRAME_2` mit fehlender Provenance oder fußloses `FRAME_3` mit veraltetem `router`: `DocFrameOutdated` / `DocFrameProvenanceIncomplete` schlagen deterministisch mit `error` an (`passed=False`).
  * Fußloses `FRAME_1`: `DocFrameMissing` meldet weiterhin `DOCFRAME-MISSING` (`error`).
  * Kuratiertes `FRAME_2`/`FRAME_3` mit defektem lokalen Link `[Tot](./fehlt.md)` in `zone="foot"`: `DocFrameBrokenRoute` meldet `DOCFRAME-BROKEN-ROUTE` (`error`, `passed=False`).

#### `H4`: Direkte Einzelinstanz-Akzeptanz für `rules=` (`doc_frame.py`, `doc_ensurance.py`)

* **Ist-Befund:** `DocFrame.check(rules=REPO_DOCFRAME_RULES)` und `DocEnsurance(rules=REPO_DOC_RULES)` schlagen fehl, weil beide Fassaden unnormalisiert Sequenzen voraussetzen.
* **Hypothese & Ziel-Skizze (`Soll`):**
  1. `DocFrame.check(..., rules=...)` nutzt einen Helper `_normalize_check_rules(rules)`:
     * `None` $\to$ `CUBIE_DOCFRAME_RULES`
     * `isinstance(rules, (str, bytes, bool, int))` $\to$ `TypeError("STATE-GUARD: ...")`
     * Einzelinstanz (`DocFrameRuleSet`, `FrameRuleProfile`, `WorkspaceCheckRuleProtocol`, `FileCheckProtocol`) $\to$ `(rules,)`
     * Nicht-`Sequence` $\to$ `TypeError("STATE-GUARD: ...")`
     * Leere `Sequence` (`len(rules) == 0`) $\to$ `ValueError("STATE-GUARD: ...")`
     * Nicht-leere `Sequence` $\to$ Weitergabe an `FileCheckRunner`
  2. `DocEnsurance(..., rules=...)` nutzt in `_build_rules` einen Helper `_normalize_custom_rules(custom)`:
     * `None` $\to$ `None` (ergibt `DEFAULT_DOC_RULES`)
     * `isinstance(custom, (str, bytes, bool, int))` $\to$ `TypeError("STATE-GUARD: ...")`
     * Einzelinstanz (`DocRuleSet`, `DocRuleProtocol`, `WorkspaceCheckRuleProtocol`, `FileCheckProtocol` oder Linter mit `.check` und `.name`) $\to$ `(custom,)`
     * `Sequence` (inkl. explizitem `()` / `[]`) $\to$ bewahrt bei `len == 0` exakt `explicit_empty = True` (`(OutputMatchRule(severity="error"),)`), andernfalls Weitergabe an `_unpack_rule_sets`
     * Sonstige Nicht-Sequenzen (z. B. `dict`, `set`, `float`) $\to$ `TypeError("STATE-GUARD: ...")`
* **Gegenhypothese / Risiko:** Würde `DocEnsurance` pauschal `not custom` prüfen oder `rules=()` mit `ValueError` blockieren, bräche der bestehende Vertrag aus `test_doc_rule_edge_cases.py:330-335`. Würden `str`/`bytes` als `Sequence` durchlaufen, würde `DocEnsurance(rules="")` fälschlich als `rules=()` interpretiert statt einen `TypeError` zu werfen.
* **Objektives Falsifikationskriterium:**
  * `DocFrame.check(rules=REPO_DOCFRAME_RULES)` liefert identische `(passed, diagnostics)` wie `DocFrame.check(rules=(REPO_DOCFRAME_RULES,))`; analog für `FrameRuleProfile`, `DocFrameMissing()` und `FileCheckProtocol`.
  * `DocEnsurance(rules=REPO_DOC_RULES)` liefert identische `rules` und Reports wie `DocEnsurance(rules=(REPO_DOC_RULES,))`; analog für `DocRuleProtocol`, `WorkspaceCheckRuleProtocol`, `FileCheckProtocol` und `CstLinter`.
  * `DocEnsurance(rules=())` behält `rule_ids == ["DOC-OUT"]`; `DocFrame.check(rules=())` wirft `ValueError("STATE-GUARD: ...")`.
  * `rules="DOC"`, `rules=""`, `rules=b"x"`, `rules=True`, `rules=42` werfen in beiden APIs `TypeError("STATE-GUARD: ...")`.

### 4.2 `BUG-009` — Hypothesen `H5..H6`

#### `H5`: Zero-Dependency-Python-Klassifikator `scripts/classify_ci_changes.py`

* **Ist-Befund:** Unter `scripts/` existiert kein Änderungsklassifikator; `ci.yml` kennt keine Pfad-Weiche, und `PyYAML` ist im `.venv` nicht vorhanden.
* **Hypothese & Ziel-Skizze (`Soll`):**
  1. Neues Stdlib-only-Skript `scripts/classify_ci_changes.py` (kompatibel mit Python 3.13+, keine Drittpakete).
  2. **Pure Klassifikationsfunktion `classify_paths(paths: Sequence[str] | None) -> ChangeDecision`** (einzeln testbar ohne `git`-Subprozess):
     * `is_docs_only_path(raw_path: str) -> bool`: Normalisiert `\` $\to$ `/`, verwirft leere Strings, führendes `/` sowie `..`-Segmente und gibt **nur** `True` zurück für:
       1. `docs/**` (`norm.startswith("docs/") and len(norm) > 5`)
       2. Root-`*.md` ohne `/` (`"/" not in norm and norm.endswith(".md")`)
       3. Exakt `tests/README.md` (`norm == "tests/README.md"`)
     * **Fail-Safe:** Ist `paths is None` oder `len(paths) == 0` (**Schutz gegen `all([]) == True`!**) oder enthält mindestens ein Element mit `not is_docs_only_path(p)`, liefert `classify_paths` zwingend `docs_only=False, run_docs_gate=False, run_full_matrix=True`.
  3. **Git-Diff-Auflösung (`resolve_changed_paths` über `env:`):**
     * Liest ausschließlich aus Umgebungsvariablen (`GITHUB_EVENT_NAME`, `GITHUB_BASE_REF`, `GITHUB_BEFORE_SHA`, `GITHUB_SHA`, `GITHUB_OUTPUT`).
     * `workflow_dispatch` oder unbekanntes Event $\to$ `None` (**Fail-Safe Full Matrix**).
     * `push`: Ist `GITHUB_BEFORE_SHA` leer oder Null-SHA (`^0+$`) oder `git cat-file -e <before>^{commit}` schlägt fehl $\to$ `None` (**Fail-Safe**); sonst `git -c core.quotePath=false diff -z --name-only <before> <sha>`.
     * `pull_request` / `pull_request_target`: Prüft `origin/<GITHUB_BASE_REF>` (Fallback `<GITHUB_BASE_REF>`); ist keine Basis-Ref auflösbar $\to$ `None` (**Fail-Safe**); sonst `git -c core.quotePath=false diff -z --name-only <base_ref>...HEAD`.
     * Jeder `git`-Fehler (`returncode != 0`, `OSError`, Timeout) fällt auf `None` (**Fail-Safe Full Matrix**) zurück.
  4. **Ausgabe-Vertrag:** Schreibt `docs_only=true|false`, `run_docs_gate=true|false`, `run_full_matrix=true|false` in `GITHUB_OUTPUT` (falls gesetzt) und strukturiert auf `stdout`.
* **Gegenhypothese / Risiko:** Würde `git diff --name-only` ohne `-z` / `-c core.quotePath=false` aufgerufen, könnten gequotete Pfade mit Sonderzeichen falsch normalisiert werden; würde `all(is_docs_only_path(p) for p in paths)` ohne vorgelagerten Leer-Check aufgerufen, ergäbe `paths=[]` fälschlich `docs_only=True`.
* **Objektives Falsifikationskriterium:** Parametrisierte `EBT`-Verträge auf `classify_paths` und `classify_event` in `TempFS`/echtem Git-Repo weisen nach: (a) Positivfälle (`docs/GUIDE_TGD.md`, `README.md`, `KNOWN_ISSUES.md`, `tests/README.md`) $\to$ `run_docs_gate=true, run_full_matrix=false`; (b) Misch- und Code-/Infra-Fälle (`src/...`, `tests/test_doc_frame.py`, `.github/workflows/ci.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `pyproject.toml`, `uv.lock`, `scripts/classify_ci_changes.py`) $\to$ `run_full_matrix=true, run_docs_gate=false`; (c) Fail-Safe-Fälle (`[]`, `workflow_dispatch`, Zero-SHA, unbekannte Ref, fehlgeschlagenes `git diff`) $\to$ `run_full_matrix=true, run_docs_gate=false`.

#### `H6`: CI-Topologie & Sicherheits-Vertrag in `.github/workflows/ci.yml`

* **Ist-Befund:** `.github/workflows/ci.yml` startet `wheel` und `tests` bedingungslos auf `ubuntu-24.04` und `macos-15` (`3.13`, `3.14`).
* **Hypothese & Ziel-Skizze (`Soll`):**
  1. `permissions: contents: read` auf Workflow-Ebene bleibt unverändert erhalten; `windows-2022` bleibt unverändert ausgeklammert.
  2. Neuer Job `changes`:
     * `runs-on: ubuntu-24.04`, `timeout-minutes: 5`
     * `outputs`: `docs_only`, `run_docs_gate`, `run_full_matrix` (aus Step `id: classify`)
     * `actions/checkout@v4` mit `fetch-depth: 0`
     * `actions/setup-python@v5` mit `python-version: '3.13'`
     * Klassifikator-Aufruf strikt mit Übergabe aller `${{ github.* }}`-Ausdrücke über `env:` (`GITHUB_EVENT_NAME`, `GITHUB_BASE_REF`, `GITHUB_BEFORE_SHA: ${{ github.event.before }}`, `GITHUB_SHA`) an `python scripts/classify_ci_changes.py` (keine Inline-Interpolation in `run:`).
  3. Neuer Job `docs`:
     * `needs: changes`, `if: needs.changes.outputs.run_docs_gate == 'true'`
     * `runs-on: ubuntu-24.04`, `timeout-minutes: 10`
     * `actions/checkout@v4`, `actions/setup-python@v5` (`python-version: '3.13'`), `python -m pip install uv==0.11.3`, `uv sync --locked --group dev --python '3.13'`
     * Ausführen: `uv run --no-sync python -m pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py` (prüft alle Doku-Rahmen und Code-Beispiele repository-weit exakt mit `DOC_EXCLUDES`, `REPO_DOCFRAME_RULES` und `REPO_DOC_RULES`, ohne `provision_test_arenas.py`).
  4. Bestehende Jobs `wheel` und `tests`: jeweils ergänzt um `needs: changes` und `if: needs.changes.outputs.run_full_matrix == 'true'` (sonst unverändert).
* **Gegenhypothese / Risiko:** Würde `fetch-depth: 1` verwendet, fehlte beim `push`-/`pull_request`-Vergleich der `before`-Commit bzw. die Merge-Base, sodass `changes` permanent auf `run_full_matrix=true` zurückfiele. Würden `${{ github.event.pull_request.title }}` o. ä. oder `github.base_ref` direkt in `run:` interpoliert, entstünde ein Command-Injection-Vektor.
* **Objektives Falsifikationskriterium:** Ein Stdlib-Workflow-Vertragstest (ohne `PyYAML`) verifiziert in `.github/workflows/ci.yml`: Vorhandensein von `changes`, `docs`, `wheel`, `tests`, `permissions: contents: read`, `fetch-depth: 0`, `needs: changes`, `run_docs_gate == 'true'`, `run_full_matrix == 'true'`, `scripts/classify_ci_changes.py`, `tests/test_doc_frame.py tests/test_doc_ensurance.py`, Abwesenheit aktiver `windows-2022`-Runner sowie Abwesenheit von `${{` innerhalb von `run:`-Blöcken.

---

## 5. Vier-Säulen-Meta-QA & Gate-Kollisionsprobe

### 5.1 Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

| Prüfgegenstand | Drohende Subsumtion | Geplante Gegenmaßnahme in `PHASE_RED` |
| :--- | :--- | :--- |
| **`DocFrameMissing` vs. `DocFrameFootLinks`** | Ein reines `assert report.passed is True` bei fußlosem `FRAME_2` beweist weder, dass `DOCFRAME-MISSING` ausblieb, noch dass `DOCFRAME-FOOT-LINKS` (`warning`) wirklich ausgelöst wurde. | Exakte Projektion `[(Path(d.file_path).name, d.rule_id, d.severity)] == [("REPORT.md", "DOCFRAME-FOOT-LINKS", "warning")]` und separate Prüfung mit `DocFrameMissing(require_foot=True)` vs. `None`. |
| **`DocFrame.update()` Idempotenz** | Nur `second_report.updated_files == ()` zu prüfen verdeckt ein Überschreiben des kuratierten Footers im 1. Lauf. | Prüfe **sowohl** `first_report.updated_files == ()` (bei bereits aktuellem `head` + kuratiertem `foot`) als auch unveränderten Textinhalt nach Lauf 1 & Lauf 2, plus Gegenprobe mit `mode="auto"` und veraltetem Standard-Footer. |
| **Einzelinstanz-`rules=`** | Nur `DocFrame.check(rules=REPO_DOCFRAME_RULES)` auf cleanem Workspace (`passed=True`) beweist nicht, dass die Regeln überhaupt gelaufen sind! | Prüfe auf defektem Workspace mit identischem Fehlerbild (`DOCFRAME-MISSING` / `DOCFRAME-OUTDATED`) die exakte Ergebnis-Parität zur 1-Tupel-Übergabe. |
| **`classify_ci_changes.py`** | Alleiniges Prüfen von `docs_only=true` auf Doku-Pfaden fängt keine zu breite Allowlist ab. | Paarweise Positiv-/Negativ-Äquivalenzklassen (`docs/**`, Root-`*.md`, `tests/README.md` vs. `src/**`, `tests/**/*.py`, `.github/*.md`, `scripts/**`, `pyproject.toml`). |

### 5.2 Säule 2 — Prädikatenlogische Tautologien

* Alle neuen `EBT`-Verträge werden als eindeutige `1×1`-Fälle (`@pytest.mark.parametrize`, vgl. [`GUIDE_Contract-Design.md`](../../../GUIDE_Contract-Design.md)) formuliert, ohne gemischte `pre`/`post`-Listen unter `post="exists"`.
* Wo positive Soll-Ziele mit Verboten (`expect=False`) kombiniert werden, gilt strikt `post={"quantor": "all", "states": [...]}` (vgl. [`GUIDE_Expect-Flags.md`](../../../GUIDE_Expect-Flags.md)).
* In `classify_ci_changes.py` wird die Invariante `decision.run_docs_gate == decision.docs_only and decision.run_full_matrix == (not decision.docs_only)` explizit mitgeprüft, damit kein Zustand entsteht, in dem beide Gates `true` oder beide `false` sind.

### 5.3 Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

1. **Versteckter *Vacuous Pass* in `DocFrameOutdated._check_parsed`:** Ohne Weitergabe von `require_foot=None` an `_has_missing_zones` innerhalb von `DocFrameOutdated._check_parsed` würden alle fußlosen `FRAME_2`/`FRAME_3`-Dokumente still `[]` liefern und veraltete `head`-/`router`-Zonen verpassen. **Pflicht-Test:** Fußloses `FRAME_2` mit veralteter `head`-Zeile (oder `FRAME_3` mit veralteter `router`-Tabelle) muss `DOCFRAME-OUTDATED` (`error`) werfen!
2. **Python-`all([]) == True`-Falle in `classify_ci_changes.py`:** Eine leere `changed_files`-Liste darf niemals als `docs_only=true` klassifiziert werden. **Pflicht-Test:** `classify_paths([])` und `classify_paths(())` müssen `run_full_matrix=true, run_docs_gate=false` erzwingen.
3. **Leere Workspaces in `DocFrame.check` / `DocEnsurance`:** Jeder Check-Vertrag prüft explizit `files_checked >= 1` bzw. die exakte Dateianzahl.
4. **Leerer `ci.yml`-Parse-Check:** Der Workflow-Strukturtest prüft reale Job-Definitionen (`changes`, `docs`, `wheel`, `tests`) und deren `if:`/`needs:`-Bindungen, nicht bloß die Abwesenheit verbotener Muster.

### 5.4 Säule 4 — Fehler-/Mutanten-Überlebens-Matrix (`M1..M12`)

| Mutant | Defekt im Arbeitsergebnis (`src/` / `scripts/` / `.github/`) | Deterministisch scheiterndes Pflicht-Prüfkriterium (`PHASE_RED`) |
| :-: | :--- | :--- |
| **`M1`** | `FramePattern.optional_foot` fehlt oder ist auf `FRAME_2`/`3` `False` bzw. akzeptiert `int`/`str`. | Preset-Flag-Vertrag (`FRAME_1=False`, `FRAME_2=True`, `FRAME_3=True`) + `STATE-GUARD`-`TypeError`-Tests auf `FramePattern(optional_foot=...)`. |
| **`M2`** | Kuratierter `FRAME_2`/`FRAME_3`-Footer wird von `DocFrame.update()` überschrieben oder löst `DOCFRAME-OUTDATED` aus. | Kuratierter-Footer-Vertrag: `update()` belässt kuratierte Links unverändert (Lauf 1 & 2) und `check()` liefert `passed=True` ohne `DOCFRAME-OUTDATED`. |
| **`M3`** | `mode="manual"` wird bei leerem oder `<div align="center">`-Footer überschrieben, oder `mode="bogus"` wird still ignoriert. | `mode="manual"`-Bewahrung (leer & `<div align="center">` + `cubie-small.png`) + `STATE-GUARD`-`ValueError` auf `mode="invalid"`. |
| **`M4`** | `mode="manual"` auf striktem `CUBIE_DOC_FRAME_1` schützt stillschweigend oder ignoriert das Attribut ohne Fehler. | Gegenprobe `CUBIE_DOC_FRAME_1` + `zone="foot" mode="manual"` $\to$ erwartet `ValueError("STATE-GUARD: ...")`. |
| **`M5`** | Auto-Signatur (`<div align="center">`/`<center>` + `cubie-small.png`) oder leerer Default-Footer wird fälschlich als kuratiert geschützt. | Gegenprobe: leerer `FRAME_2`-Footer ohne `mode` wird befüllt; veralteter `<center>...cubie-small.png...</center>`-Footer wird aktualisiert und von `check()` als `DOCFRAME-OUTDATED` gemeldet. |
| **`M6`** | `DocFrameMissing(require_foot=None)` meldet weiterhin `DOCFRAME-MISSING` auf fußlosem `FRAME_2`/`3` oder verliert `DOCFRAME-MISSING` auf fußlosem `FRAME_1` / `router`-losem `FRAME_3`. | Parametrisierte Matrix über `FRAME_1`/`2`/`3` mit/ohne `foot` und `require_foot=None|True|False`. |
| **`M7`** | `DocFrameOutdated` überspringt fußlose `FRAME_2`/`3` komplett (*Vacuous Pass* auf `head`/`router`), scheitert ohne `allow_empty_foot=True`, oder `DocFrameBrokenRoute` ignoriert kaputte Links im kuratierten Footer. | Fußloses `FRAME_2`/`3` mit kaputtem `head`/`router` $\to$ `DOCFRAME-OUTDATED`; leerer `foot` ohne `allow_empty_foot=True` $\to$ toleriert; defekter Link im kuratierten `foot` $\to$ `DOCFRAME-BROKEN-ROUTE`. |
| **`M8`** | `DocFrame.check(rules=...)` oder `DocEnsurance(rules=...)` lehnt Einzelinstanzen ab, akzeptiert `"str"`/`b""`/`True`/`42`, erlaubt `DocFrame.check(rules=())` oder bricht `DocEnsurance(rules=())`. | Einzelinstanz-Paritäts-Matrix (alle Regel-/Set-/Protokolltypen), `DocEnsurance(rules=())`-Vertrag und `STATE-GUARD`-Tests (`TypeError` & `ValueError`). |
| **`M9`** | `classify_ci_changes.py` wertet `changed_files=[]` (`all([])`) als `docs_only=true`. | `classify_paths(())` / `classify_paths([])` $\to$ `run_full_matrix=true, run_docs_gate=false`. |
| **`M10`** | `classify_ci_changes.py` klassifiziert `tests/*.py`, `.github/PULL_REQUEST_TEMPLATE.md`, `src/**`, `scripts/**` oder `pyproject.toml` fälschlich als `docs_only`. | Parametrisierte Negativ-Pfad-Matrix gegen `is_docs_only_path` und `classify_paths`. |
| **`M11`** | `classify_ci_changes.py` stürzt ab oder routet auf `docs` bei `workflow_dispatch`, Zero-SHA (`0000...`) oder fehlender Git-Ref. | Event- & Git-Subprozess-Verträge (echtes temporäres Git-Repo) für `workflow_dispatch`, `0000...`-Push, unbekannte Ref und `pull_request`-Diff. |
| **`M12`** | `.github/workflows/ci.yml` nutzt Inline-`${{ ... }}` in `run:`, verliert `permissions: contents: read`, aktiviert `windows-2022` oder vergisst `fetch-depth: 0` / `needs: changes`. | Statischer YAML-Struktur-Vertrag auf `.github/workflows/ci.yml` (reine Stdlib, ohne `PyYAML`). |

### 5.5 Gate-Kollisionsprobe

| Aktives Projekt-Gate | Grenzwert / Vertrag | Aktuelle Messung (`wc -l`) & geplante Kollisionsvermeidung |
| :--- | :--- | :--- |
| **`tests/test_styleguide.py::test_function_size`** | `FUNCTION_LIMIT = 12` Body-Zeilen; 1-zeilige Docstrings | Alle neuen/geänderten Logikzweige (z. B. `_requires_foot_zone`, `_is_auto_footer`, `_resolve_foot_behavior`, `_normalize_check_rules`, `_normalize_custom_rules`) konsequent in kleine pure Hilfsfunktionen ($\le 12$ Zeilen, 1-zeiliger englischer Docstring) auslagern. |
| **`tests/test_styleguide.py::test_module_size`** & **`test_service_module_size_budget`** | `MODULE_LIMIT = 777`; **`SERVICE_MODULE_LINE_LIMIT = 500`** | Aktuelle Zeilenzahlen: `presets.py` (166), `doc_frame.py` (189), `doc_frame_rules.py` (381), `rule_profiles.py` (218), `_catalog_scanner.py` (134), `doc_ensurance.py` (422). Geplanter Zuwachs je Modul ca. 10–30 Zeilen $\to$ alle Module bleiben deutlich unter 500 Zeilen (`doc_frame_rules.py` $\approx 406$, `doc_ensurance.py` $\approx 437$). |
| **`META-SERVICE-ISOLATION`** | Keine Cross-Service-Imports (`doc_frame` $\leftrightarrow$ `doc_ensurance`) | `doc_frame` und `doc_ensurance` bleiben vollständig getrennt; `doc_ensurance.py` prüft `WorkspaceCheckRuleProtocol` statt `DocFrameRuleSet` zu importieren. |
| **`META-SERVICE-DOMAIN-COUPLING`** | Keine `DocFrame`-/`FramePattern`-Symbole in `doc_ensurance` | Eingehalten: `doc_ensurance.py` nennt weiterhin kein einziges `DocFrame`-Symbol. |
| **`META-SERVICE-PURE-DOMAIN-IO`** | Kein `open`/`print`/`subprocess`/`Path.exists` in Domain-Modulen | Reine Logik in `presets.py`, `doc_frame_rules.py`, `rule_profiles.py`, `_catalog_scanner.py` bleibt 100 % I/O-frei; `subprocess`/`git` in `BUG-009` lebt isoliert unter `scripts/classify_ci_changes.py`. |
| **`META-SERVICE-CORE-NEUTRALITY`** | `core/service_core` bleibt frei von Service-Domänenlogik | `core/service_core/` muss für `BUG-008` und `BUG-009` nicht verändert werden (`0` Kollisionsrisiko). |
| **Fehlende `PyYAML`-Abhängigkeit** | `import yaml` im `.venv` schlägt fehl | Weder `scripts/classify_ci_changes.py` noch die `ci.yml`-Tests verwenden `PyYAML` (reine Stdlib). |

---

## 6. Entscheidungsmatrix (`E1..E7`) für *Consent-by-Exception*

| ID | Gestaltungsfrage | Standard-Empfehlung | Alternative(n) & Auswirkung bei Abweichung |
| :-: | :--- | :--- | :--- |
| **`E1`** | Preset-Steuerung optionaler Footer (`presets.py`) | **`FramePattern.optional_foot: bool = False`** (`False` auf `FRAME_1`, `True` auf `FRAME_2`/`3`, `STATE-GUARD` gegen Nicht-`bool`) | Alternativ hardcodierte `frame_id`-Mengen in `doc_frame_rules.py` $\to$ bricht bei benutzerdefinierten Presets. |
| **`E2`** | `mode="manual"` auf strikten Presets (`optional_foot=False`, z. B. `CUBIE_DOC_FRAME_1`) | **Expliziter `ValueError("STATE-GUARD: ...")`** beim Rendern/Prüfen | Alternativ stilles Ignorieren von `mode="manual"` $\to$ widerspricht Cubies Fail-Fast-Prinzip und riskiert unerwartetes Überschreiben. |
| **`E3`** | Zusammenspiel `DocFrameMissing` / `DocFrameOutdated` / `DocFrameFootLinks` | **`DocFrameMissing(require_foot: bool \| None = None)`**; `DocFrameOutdated` prüft `_has_missing_zones(..., require_foot=None)` (Anti-*Vacuous-Pass*), toleriert leere/kuratierte `foot` bei `optional_foot=True` oder `DocFrameFootLinks(severity="warning")` im Profil automatisch, behält `allow_empty_foot=False` rückwärtskompatibel | Alternativ `allow_empty_foot=True` überall manuell beibehalten $\to$ löst `BUG-008` für kuratierte Links und Standalone-`CUBIE_DOCFRAME_RULES` nicht. |
| **`E4`** | Einzelinstanz-Akzeptanz für `rules=` (`doc_frame.py`, `doc_ensurance.py`) | **Lokale Fassaden-Normalisierung** (Einzelinstanzen direkt akzeptieren, `str`/`bytes`/`bool`/`int` mit `TypeError("STATE-GUARD: ...")` ablehnen; `DocFrame.check(rules=())` $\to$ `ValueError`; `DocEnsurance(rules=())` bewahrt `OutputMatchRule`-Semantik) | Alternativ Umbau von `RuleRegistry`/`FileCheckRunner` oder Verbot von `DocEnsurance(rules=())` $\to$ würde bestehende Core-Verträge in `test_doc_rule_edge_cases.py` brechen. |
| **`E5`** | CI-Change-Detection-Mechanismus (`BUG-009`) | **Zero-Dependency-Stdlib-Skript `scripts/classify_ci_changes.py`** (direkt lokal mit `EBT` testbar) | Alternativ `dorny/paths-filter` oder Workflow-`paths:` $\to$ externe Supply-Chain-Abhängigkeit bzw. Ausfall des `docs`-Checks bei Doku-Only-PRs. |
| **`E6`** | Fail-Safe-Pfadpolicy & GitHub-Event-Fallbacks | **Strikte Allowlist (`docs/**`, Root-`*.md`, `tests/README.md`)**; alle leeren Diffs, `workflow_dispatch`, Zero-SHA (`0000...`) und unauflösbaren Refs routen auf **`run_full_matrix=true`** | Alternativ Blacklist (`paths-ignore`) $\to$ neue Root-Konfigs oder `.github/*.md` könnten versehentlich die Testmatrix umgehen. |
| **`E7`** | Job-Topologie in `.github/workflows/ci.yml` | **`changes`-Job (`fetch-depth: 0`, `env:`-Übergabe) + `docs`-Job (`ubuntu-24.04`, Python `'3.13'`, `pytest -q tests/test_doc_frame.py tests/test_doc_ensurance.py`)**; `wheel` & `tests` über `needs: changes` + `run_full_matrix == 'true'`; `windows-2022` bleibt aus, `permissions: contents: read` bleibt | Alternativ separater Workflow `docs.yml` $\to$ Doppelpflege von Workflows und fehlende Synchronisation bei Misch-PRs. |

---

## 7. Verifikation & Schreibgrenzen-Protokoll ($Q$)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| **DocFrame Sync (Erstlauf nach Anlage)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md` | Exit `0` (`Updated 1 file(s): - docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md`, `foot`-Zone befüllt) |
| **DocFrame Sync (2× nach Final-Edit)** | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md` | Exit `0` (Lauf 1 & Lauf 2: `Updated 0 file(s); all frames up to date.`) |
| **DocFrame Check** | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md --format text` | Exit `0` (`OK (.../HYPOTHESIS_BUG-008_BUG-009.md)`) |
| **DocEnsurance Check** | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md --format text` | Exit `0` (`OK (.../HYPOTHESIS_BUG-008_BUG-009.md)`) |
| **Schreibgrenze** | `git status -s` | Exit `0` (`?? docs/misc/runs/orchestrator_attempt_2/HYPOTHESIS_BUG-008_BUG-009.md`; `0` Diffs in `src/`, `tests/`, `.github/`, `scripts/`, `docs/GUIDE_*.md` & `RUN-1.md`) |

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../GUIDE_Quantifiers.md)  
[↦ | Test-Guided Development (TGD) | ↤](../../../GUIDE_TGD.md)  

[↦ | Service-Core | ↤](../../../services/GUIDE_Service-Core.md)  
[↦ | GUIDE: `DocEnsurance` – Lebende und verifizierte Dokumentation | ↤](../../../services/GUIDE_DocEnsurance.md)  
[↦ | DocFrame (Prototyp) | ↤](../../../services/GUIDE_DocFrame.md)  

[↦ | Dokumentations-Übersicht | ↤](../../../README.md)  
[↦ | Core-Dokumentation | ↤](../../../core/README.md)  
[↦ | Entwicklerdokumentation | ↤](../../../dev/README.md)  
[↦ | Core-Internals | ↤](../../../dev/core/README.md)  
[↦ | Hintergrund & Essays | ↤](../../README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../../../feature-drafts/virtualization/README.md)  

[↦ | Hypothesen & Meta-QA: `BUG-008` (`DocFrame`/`DocEnsurance`) & `BUG-009` (CI Doku-Gate) | ↤](./HYPOTHESIS_BUG-008_BUG-009.md)  
[↦ | RUN-1: BUG-008 & BUG-009 — Voll-autonomer TGD-Durchlauf (`orchestrator_attempt_2`) | ↤](./RUN-1.md)  

</div>
<!-- /qb:frame -->
