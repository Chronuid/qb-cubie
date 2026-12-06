<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# DEV-GUIDE: Release-Vorbereitung und sauberer Release

![Cubie](../.assets/cubie-logo-written.png)

Dieser Leitfaden beschreibt den verbindlichen Ablauf vom Branch-Abgleich bis zum automatisierten GitHub- und PyPI-Release von `qb-cubie`.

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

## 1. Überblick über die Release-Architektur

Das Release-Verfahren von `qb-cubie` ist so aufgebaut, dass Paketmetadaten, Lockfile, Dokumentation, Git-Tag und veröffentlichte Artefakte exakt zusammenpassen:

* **Single Source of Truth:** Die aktive Paketversion steht in [`pyproject.toml`](../../pyproject.toml) unter `[project].version`.
* **CI-gegatete 3-Job-Pipeline (`ci` $\to$ `release` $\to$ `pypi-publish`):** Der Workflow [`.github/workflows/release.yml`](../../.github/workflows/release.yml) reagiert auf Tags der Form `v*` (oder manuell via `workflow_dispatch`) und startet stets zuerst den Gate-Job **`ci`** (`Full CI Gate (Matrix & Docs)`, `permissions: contents: read`), der [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) lokal per `workflow_call` mit `force_full_ci: true` auf exakt demselben Commit (`GITHUB_SHA`) aufruft. Dadurch laufen unabhängig vom Diff sämtliche 13 CI-Jobs durch (`docs` auf `ubuntu-24.04` / Python `3.13` sowie je 6× `wheel` und 6× `tests` über `ubuntu-24.04`, `macos-15`, `windows-2022` × Python `3.13`/`3.14`). Da `ci.yml` unter `on.push` auf `branches: ['**']` filtert, behalten alle Branch-Pushes reguläre CI, ohne dass `v*`-Tags doppelte parallele CI-Läufe auslösen.
* **Tag-Prüfung & Release-Notes aus dem Changelog:** Erst nach vollständig grünem `ci`-Gate startet **`release`** (`needs: ci`, `permissions: contents: write`), bricht ab, falls ein gepushtes Tag nicht exakt `v<version>` entspricht, und extrahiert den Abschnitt `## [<version>]` aus [`CHANGELOG.md`](../../CHANGELOG.md) bis zur nächsten `## [`-Überschrift (inkl. automatischem Compare-Link zum vorherigen `v*`-Tag).
* **Sauberes Build-Gate & Trusted Publishing:** Im `release`-Job baut die CI sdist und Wheel mit `uv build --python python`, prüft das Wheel über [`scripts/check_wheel.py`](../../scripts/check_wheel.py) in einer isolierten Umgebung außerhalb des Checkouts, erstellt bzw. aktualisiert das GitHub-Release und lädt das Artefakt `release-distributions` hoch. Erst danach übernimmt **`pypi-publish`** (`needs: [ci, release]`, `permissions: id-token: write`) den Upload über `pypa/gh-action-pypi-publish@release/v1` (Trusted Publishing).

---

## 2. Phase 1: Lokale Branches prüfen und sauber mergen

Bevor eine Version angehoben wird, müssen Arbeitsverzeichnis und lokale Branches in einem eindeutigen Zustand sein. Typischerweise findet Entwicklung auf `experimental` (oder einem Feature-Branch) statt, während Releases auf `main` landen.

### 2.1 Unterschiede zwischen lokalen Branches sichtbar machen

Zuerst den Zustand von Arbeitsverzeichnis, Branches und abweichenden Commits prüfen:

```bash
git status
```

```bash
git branch -vv
```

```bash
git log --oneline --decorate --graph -n 20 main experimental
```

Um einseitige Commits in beide Richtungen gezielt aufzulisten:

Commits, die auf `experimental` liegen, aber noch nicht in `main` enthalten sind:

```bash
git log --oneline experimental ^main
```

Commits, die auf `main` liegen, aber auf `experimental` fehlen:

```bash
git log --oneline main ^experimental
```

### 2.2 Typische Merge-Szenarien sauber auflösen

* **Fall A – Entwicklung auf `experimental` soll in `main` integriert werden:**
  Auf `main` wechseln, aktuellen Remote-Stand prüfen und `experimental` mit einem expliziten Merge-Commit (`--no-ff`) übernehmen, damit die Release-Historie nachvollziehbar bleibt:

  ```bash
  git switch main
  ```

  ```bash
  git pull --ff-only origin main
  ```

  ```bash
  git merge --no-ff experimental -m "Merge branch 'experimental' for vX.Y.Z"
  ```

* **Fall B – Es treten Merge-Konflikte auf:**
  Betroffene Dateien über `git diff --name-only --diff-filter=U` identifizieren und inhaltlich auflösen. Bei Konflikten in `uv.lock` nicht manuell editieren, sondern zuerst `pyproject.toml` bereinigen und danach das Lockfile neu erzeugen:

  ```bash
  uv lock
  ```

  ```bash
  uv sync --locked --group dev
  ```

  ```bash
  git add pyproject.toml uv.lock
  ```

  ```bash
  git commit
  ```

* **Fall C – `main` ist `experimental` voraus (z. B. nach direktem Release-Commit auf `main`):**
  Wenn zuvor direkt auf `main` committed oder gemerged wurde, `experimental` nachziehen, damit der nächste Entwicklungszyklus nicht auf einem veralteten Stand startet:

  ```bash
  git switch experimental
  ```

  ```bash
  git merge --ff-only main
  ```

  Falls `experimental` bereits eigene neue Commits hat:

  ```bash
  git merge main
  ```

  ```bash
  git switch main
  ```

* **Fall D – Abweichende Sicherungs-Branches (z. B. `backup-*`):**
  Vor dem Löschen oder Mergen alter lokaler Branches mit `git log --oneline <branch> ^main` prüfen, ob es sich um bewusste historische Snapshots handelt; diese bleiben bei Bedarf unangetastet.

### 2.3 Alte lokale Tags vorab gegen das Remote prüfen

Weicht ein bereits existierender lokaler Tag (z. B. durch Re-Tagging) vom Remote-Tag ab, führt ein pauschales `git push --tags` später zum Fehler `![rejected] ... (already exists)`. Falls lokale Alt-Tags vom Remote abweichen, lassen sie sich bei Bedarf sauber mit dem Remote-Stand überschreiben:

```bash
git ls-remote --tags origin
```

```bash
git fetch --tags --force
```

---

## 3. Phase 2: Versions-Sprung (`X.Y.Z`) und Dokumentation aktualisieren

### 3.1 Paketversion und Lockfile anheben

1. In [`pyproject.toml`](../../pyproject.toml) unter `[project]` den Wert `version = "X.Y.Z"` setzen.
2. Lockfile und lokale `.venv`-Metadaten synchronisieren:

   ```bash
   uv lock
   ```

   ```bash
   uv sync --locked --group dev
   ```

### 3.2 Aktive Versions- und Wheel-Referenzen aktualisieren

Alle Vorkommen der bisherigen Version (z. B. `0.0.4`) im Repository suchen:

```bash
git grep -n "0\.0\.4"
```

Folgende **aktiven** Referenzen werden bei einem Release auf `X.Y.Z` aktualisiert:

| Datei | Zu aktualisierende Stelle |
| :--- | :--- |
| [`experiments/pyproject.toml`](../../experiments/pyproject.toml) | Lokale Paketversion (`version = "X.Y.Z"`) und Core-Abhängigkeit (`qb-cubie>=X.Y.Z`) des separaten Pakets `qb-cubie-experiments` |
| [`docs/core/GUIDE_Contract-Semantics.md`](../core/GUIDE_Contract-Semantics.md) | Aktuell beschriebene Implementierungsversion (`Cubie X.Y.Z`) |
| [`experiments/benchmarks/cubie_benchmarks/data/GUIDE_Ollama-Agents.md`](../../experiments/benchmarks/cubie_benchmarks/data/GUIDE_Ollama-Agents.md) | Core-Wheel-Installationspfad (`qb_cubie-X.Y.Z-py3-none-any.whl`; experimentelle Pakete kommen aus `./experiments`, nicht aus einem Core-Extra) |
| [`experiments/ollama-agents/README.md`](../../experiments/ollama-agents/README.md) | Core-Wheel-Installationspfad (`qb_cubie-X.Y.Z-py3-none-any.whl`; experimentelle Pakete kommen aus `./experiments`, nicht aus einem Core-Extra) |
| [`experiments/ollama-agents/swebench/Dockerfile`](../../experiments/ollama-agents/swebench/Dockerfile) | `ARG CUBIE_WHEEL=dist/qb_cubie-X.Y.Z-py3-none-any.whl` (Core-Wheel) |

**Nicht ändern:** Historische Verweise auf frühere Stände in älteren `CHANGELOG.md`-Abschnitten, in eingefrorenen Studienartefakten (`experiments/testguided-study/`) sowie Versionspins fremder Pakete (z. B. `annotated-doc`).

### 3.3 `CHANGELOG.md` pflegen

Am Anfang von [`CHANGELOG.md`](../../CHANGELOG.md) einen neuen Abschnitt mit exaktem Datums- und Versionsformat einfügen:

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Neu
- ...

### Geändert
- ...
```

Der Release-Workflow sucht exakt nach dem Muster `^## \[X\.Y\.Z\](?:\s|$)`. Stimmt die Überschrift nicht mit `[project].version` überein, fällt GitHub auf automatisch generierte Notes zurück.

---

## 4. Phase 3: Lokale Vollprüfung und isolierter Wheel-Check

Vor dem Release-Commit müssen die vollständige Testsuite (inklusive `slow`-Tests, `DocEnsurance`, Styleguide und Lintern) sowie der isolierte Wheel-Test lokal grün sein.

### 4.1 Arena-Basen und vollständige Testsuite

```bash
.venv/bin/python scripts/provision_test_arenas.py
```

```bash
make test-all
```

`make test-all` führt `.venv/bin/python -m pytest -m "" --hypothesis-profile=ci -q` aus und deckt damit auch die in der Standard-Entwicklung übersprungenen `slow`-Tests, `tests/test_styleguide.py` (inklusive `test_module_size` und `test_function_size`), die Doku-Gates (`tests/test_doc_frame.py` und `tests/test_doc_ensurance.py`) sowie `tests/test_lint.py` (`ruff`, `pylint`, `mypy`) ab.

### 4.2 Build-Artefakte bauen und isoliert verifizieren

[`scripts/check_wheel.py`](../../scripts/check_wheel.py) erwartet **genau ein** `qb_cubie-*.whl` in `dist/`. Alte Build-Artefakte deshalb vor dem Neubau gezielt entfernen, ohne `dist/.gitignore` oder eventuelle Studien-Archive (wie `testguided-study-runs.tar.gz`) zu löschen:

```bash
rm -f dist/qb_cubie-*.whl dist/qb_cubie-*.tar.gz
```

```bash
uv build --python .venv/bin/python
```

```bash
.venv/bin/python scripts/check_wheel.py dist
```

Der Check verifiziert das gebaute Wheel mehrstufig in einer isolierten Umgebung außerhalb des Checkouts:

* **PEP-561-Marker-Check (`verify_wheel_typing_marker`):** Prüft fail-fast noch vor der Venv-Erstellung per `zipfile`, dass `qb_cubie/py.typed` als leere 0-Byte-Datei im `.whl`-Archiv enthalten ist.
* **Core-Manifest-Check (`verify_wheel_manifest`):** Prüft unmittelbar danach und ebenfalls fail-fast vor der Venv-Erstellung per Standardbibliothek (`zipfile`, `configparser`, `email`), dass das Wheel genau ein `*.dist-info`-Verzeichnis und ausschließlich das Top-Level-Paket `qb_cubie` enthält (`top_level.txt == {"qb_cubie"}`, falls vorhanden), `entry_points.txt` exakt `console_scripts == {"qb-cubie"}` deklariert (kein `cubie-bench`) und `METADATA` unter `Provides-Extra` das Extra `linters` führt, aber weder `benchmarks` noch `swebench` ausliefert.
* **Core-Profil & öffentliche Basis-Exports (`verify_installed_public_exports`):** Installiert das Wheel im frischen `venv`, führt `pip check` sowie die Core-Isolationsprüfung aus (inklusive Nachweis, dass `cubie`, `ollama_agents`, `cubie_benchmarks` sowie `cubie-bench` nicht vorhanden sind) und verifiziert gegen `REQUIRED_PUBLIC_BASE_EXPORTS`, dass alle 30 erwarteten öffentlichen Basis-Exports in `qb_cubie.__all__` geführt, als Attribute auf `qb_cubie` auflösbar und in einem minimalen `EBT`-Lauf nutzbar sind.
* **Consumer-`mypy`-Check im `[linters]`-Profil (`verify_consumer_mypy`):** Nach der Installation von `qb_cubie-*.whl[linters]` und `pip check` erzeugt der Check im temporären Arbeitsverzeichnis eine minimale, plattformübergreifende `consumer_mypy.ini` (`[mypy]`) und prüft mit isoliertem Cache (`--no-incremental`, ohne geerbte `MYPY*`-Variablen) drei Fälle: `import qb_cubie` (Exit `0`, kein `[import-untyped]`), typisierte Nutzung öffentlicher Basis-Exports (Exit `0`) sowie eine Negativ-Gegenprobe (`bad: int = case` $\to$ Exit `1` mit `[assignment]`).
* **Profil-Smoke-Suiten (`core`, `linters`):** Installiert `pytest==9.2.0` sowie das optionale Extra `linters` schrittweise nach und führt für beide Profile `smoke_installed.py` (zusammen mit `tk_contract.py`) aus. Das lokale Experimentierpaket `qb-cubie-experiments` (`experiments/pyproject.toml`) ist bewusst vom Core-Wheel-Check entkoppelt.

---

## 5. Phase 4: Sauberer Commit, Tag und Push

### 5.1 Änderungen prüfen und committen

Alle geänderten und neu hinzugekommenen Dateien (insbesondere neue Testdateien) mit `git status` und `git diff` kontrollieren und gesammelt auf `main` committen:

```bash
git status -s
```

```bash
git add -A
```

```bash
git commit -m "chore(release): prepare vX.Y.Z"
```

### 5.2 Release-Tag anlegen und gezielt pushen

Das Tag muss exakt `vX.Y.Z` lauten (empfohlen als annotiertes Tag):

```bash
git tag -a vX.Y.Z -m "Release vX.Y.Z"
```

> **Wichtig – niemals pauschal `git push origin main --tags` verwenden:**
> `--tags` versucht, *sämtliche* lokalen Tags zum Remote zu senden. Weicht auch nur ein älteres lokales Tag (z. B. `v0.0.3`) vom Remote ab, bricht `git push` mit `error: Fehler beim Versenden einiger Referenzen` und `![rejected] ... (already exists)` ab, selbst wenn `main` und das neue Tag bereits übertragen wurden.

Stattdessen immer **gezielt und atomar** nur den Ziel-Branch und das konkrete neue Release-Tag pushen:

```bash
git push --atomic origin main vX.Y.Z
```

Mit `--atomic` wird sichergestellt, dass `main` und `vX.Y.Z` auf dem Server nur gemeinsam angenommen werden; alte Tags werden nicht angefasst.

---

## 6. Phase 5: Automatisierter Release-Ablauf und Nachlauf

1. **GitHub Actions prüfen (`ci` $\to$ `release` $\to$ `pypi-publish`):** Durch den Push von `vX.Y.Z` startet [`.github/workflows/release.yml`](../../.github/workflows/release.yml). Da [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) unter `on.push` auf `branches: ['**']` beschränkt ist, entsteht auf dem Tag kein doppelter paralleler Standalone-CI-Lauf (bei `git push --atomic origin main vX.Y.Z` läuft `ci.yml` einmal regulär für `main` und die gegatete Release-Pipeline einmal für `vX.Y.Z`):
   * Der vorgeschaltete Job **`ci`** (`Full CI Gate (Matrix & Docs)`, `permissions: contents: read`) ruft [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) lokal via `uses: ./.github/workflows/ci.yml` mit `force_full_ci: true` auf und erzwingt auf demselben `GITHUB_SHA` alle 13 CI-Jobs (`docs` + 6× `wheel` + 6× `tests` über `ubuntu-24.04`, `macos-15`, `windows-2022` und Python `3.13`/`3.14`). Bei einem Fehlschlag in einem beliebigen Job werden weder GitHub-Release noch PyPI-Upload ausgeführt.
   * Der Job **`release`** (`needs: ci`, `permissions: contents: write`) validiert das Tag gegen `pyproject.toml`, extrahiert die Notes aus `CHANGELOG.md`, baut sdist/Wheel (`uv build --python python`), führt `scripts/check_wheel.py dist` aus, erstellt bzw. aktualisiert das GitHub-Release mit angehängten `.whl`- und `.tar.gz`-Dateien und lädt das Artefakt `release-distributions` hoch.
   * Der Job **`pypi-publish`** (`needs: [ci, release]`, `permissions: id-token: write`) lädt das Artefakt `release-distributions` herunter und veröffentlicht es über `pypa/gh-action-pypi-publish@release/v1` (Trusted Publishing) auf PyPI.
2. **Manuelles Re-Release (falls nötig):** Über `workflow_dispatch` in GitHub Actions lässt sich [`.github/workflows/release.yml`](../../.github/workflows/release.yml) erneut anstoßen; auch hierbei läuft zwingend zuerst der vollständige `ci`-Gate-Job (`force_full_ci: true`). Der Schalter `publish_pypi` (`default: true`) steuert über `if: ${{ github.event_name != 'workflow_dispatch' || inputs.publish_pypi }}`, ob nach dem `release`-Job auch nach PyPI hochgeladen wird.
3. **Entwicklungs-Branch nachziehen:** Falls der Release-Commit direkt auf `main` entstanden ist, anschließend `experimental` wieder mit `main` synchronisieren:

   ```bash
   git switch experimental
   ```

   ```bash
   git merge --ff-only main
   ```

   ```bash
   git switch main
   ```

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
