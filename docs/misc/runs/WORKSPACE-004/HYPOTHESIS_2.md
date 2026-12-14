<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Hypothese & Design: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`RUN-004-2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 14. Dezember 2026, ~05:45 (CET)
- **Synthesebasis:** `docs/misc/runs/WORKSPACE-004/RUN-004-2_HYPOTHESIS.md`, `docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md`, `docs/tgd/NODE_HYPOTHESIS.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `src/qb_cubie/core/_ebt_evaluation.py`, `src/qb_cubie/core/arenas/_relocation.py`, `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`, empirische `PureWindowsPath`-/`PosixPath`-Kantenfallprüfung in `.venv` (Python `3.13.12`)
- **Stand:** qb-cubie (`v0.1.6`, Branch `main`, Commit `9aa66ef9`)
- **Git-Log:** `9aa66ef9` ("docs: sync linter documentation for RUN-004-1")

---

```text
Knoten:   NODE_HYPOTHESIS — Modus A (Pre-Red-Entwurf; 0 Änderungen an src/, tests/ und produktiven docs/)
Zyklus:   RUN-004-2 — Defekt B (EBT post.fs-Confinement & Windows-Symlink-/Pfad-Evaluation)
Auftrag:  Konkurrierende Design-Modelle, falsifizierbare Hypothesen, M-H1..M-H5-Sicherheitsmatrix
          (Null-Abschwächung), Vier-Säulen-Meta-QA inkl. Mutanten-Matrix, PHASE_RED- vs.
          PHASE_GREEN-Schnitt sowie Entscheidungsmatrix H1–H7 (Consent-by-Exception, EMPFEHLUNGEN: ALLE).
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[ENTSCHEIDUNG]` Ausgewähltes Design — Modell B (Zweigleisiger, minimal-invasiver Fix in `tests/` + `src/`):**
   - **Test-Fixture (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`):** `Path("sub/back.txt").symlink_to("../target.txt")` wird auf plattformnatives `Path("..") / "target.txt"` umgestellt (behebt den unmittelbaren Windows-NTFS-CI-Fehler in Run `48002644099`).
   - **Produkt-Code (`src/qb_cubie/core/_ebt_evaluation.py:178-203`):** Ein typparametrisierter, abgesicherter 10-Zeilen-Helper `_strip_extended_length_prefix(path: _PathT) -> _PathT` entfernt Windows-Extended-Length-Präfixe (`\\?\` und `\\?\UNC\`) **ausschließlich dann**, wenn der bereinigte Pfad weiterhin `is_absolute() == True` ist — und wird symmetrisch in `_follow_confined_link` und `_resolve_confined_junction` angewendet.
2. **`[FAKT]` Sicherheits-Kantenfall vorab abgefangen (`\\?\Volume{...}` & `\\?\relative\...`):** Empirische Prüfung mit `PureWindowsPath` zeigte, dass naives `raw[4:]` Pfade wie `\\?\Volume{1234}\secret.txt` oder `\\?\relative\escape.txt` ihres `anchor` berauben und fälschlich in relative Pfade verwandeln würde. Die Bedingung `return stripped if stripped.is_absolute() else path` schließt diesen Angriffsvektor **vollständig** aus und garantiert gleichzeitig `0` Änderungen an beliebigen POSIX-Pfaden.
3. **`[FAKT]` Null Abschwächung von `M-H1`..`M-H5`:** Alle bestehenden Confinement-Invarianten bleiben unverändert scharf (`M-H1`..`M-H4`); `M-H4` wird um explizite Negativ-Kontrollen (`\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\Volume{...}`, `\\?\relative\...`, `\\?\C:\ws\..\outside\secret.txt`) ergänzt, und `M-H5` um einen echten absoluten internen Symlink (`abs_alias.txt`) erweitert.
4. **`[FAKT]` Saubere Scope- & Stil-Disziplin:** `0` öffentliche API-Änderungen, `0` neue Dependencies, `src/qb_cubie/core/arenas/hydration.py:117` bleibt sauber außerhalb von `RUN-004-2`; `_ebt_evaluation.py` wächst von `353` auf ~`370` Zeilen (`MODULE_LIMIT = 500`), alle neuen/geänderten Funktionen bleiben `<= 18` Zeilen (`FUNCTION_LIMIT = 20`), einzeilige englische Docstrings, `0` Inline-Suppressions.
5. **`[HINWEIS]` Entscheidungsmatrix `H1–H7` bereit für `EMPFEHLUNGEN: ALLE`:** Alle sieben Design-Entscheidungen tragen eindeutig markierte Standard-Empfehlungen (`Consent-by-Exception`). Die reale `windows-2022`-NTFS-Verifikation (inkl. Step `8` `slow`) bleibt bis zum Maintainer-Push als explizite Evidenzlücke dokumentiert.

---

## 1. Pre-Flight & Scope (`[FAKT]`)

- **Modus:** **Modus A — Pre-Red-Entwurf** gemäß [NODE_HYPOTHESIS.md](../../../tgd/NODE_HYPOTHESIS.md).
- **Pre-Flight (`git status --short && git log -n 1 --oneline`):** `HEAD = 9aa66ef9` (*"docs: sync linter documentation for RUN-004-1"*); untracked ausschließlich `docs/misc/runs/RUN-004.md` und `docs/misc/runs/WORKSPACE-004/` (Klasse 1/2, `0` Klasse-3-Altlasten).
- **Invarianz-Leitplanken:** `0` Änderungen an `src/`, `tests/` oder produktiven `docs/` in diesem Knoten; keine öffentliche API-Änderung; keine neuen externen Abhängigkeiten; `src/qb_cubie/core/arenas/hydration.py:117` gemäß [ANALYSIS_2.md](./ANALYSIS_2.md) explizit außer Scope.

---

## 2. Konkurrierende Design-Modelle (A vs. B vs. C)

| Kriterium | Modell A: Minimal-Eingriff (nur Test-Fixture) | **Modell B (Empfohlen): Plattformnatives Fixture + abgesicherter `_strip_extended_length_prefix`-Helper in `_ebt_evaluation.py`** | Modell C: Modulübergreifender `os.readlink`-Shared-Helper (`arenas` + `core`) |
| :--- | :--- | :--- | :--- |
| **Mechanismus** | Ersetzt nur `test_ebt_post_fs_confinement.py:50` durch `Path("..") / "target.txt"`; `_ebt_evaluation.py` bleibt unverändert. | Korrigiert Fixture (`Path("..") / "target.txt"`), erweitert `M-H5` um absoluten internen Symlink und ergänzt `_strip_extended_length_prefix` (typerhaltend via `_PathT`, `is_absolute()`-geschützt) in `_ebt_evaluation.py` (symmetrisch für Link, Root und Junction). | Extrahiert eine gemeinsame Utility aus `_relocation.py` (`_readlink_target`) für `_ebt_evaluation.py`, `_relocation.py` und `hydration.py` auf Basis von `os.readlink(...)`. |
| **Behebt CI-Fehlschlag (`Run 48002644099`)** | Ja | **Ja** | Ja |
| **Behebt latenten Windows-`\\?\`-Bug in `_follow_confined_link`** | `[BLOCKER]` Nein — legitime absolute interne Symlinks auf Windows scheitern weiter an `STATE-GUARD`. | **Ja** (inkl. `\\?\C:\...`, `\\?\UNC\...` und `\\?\unc\...`). | Ja |
| **Schutz vor `\\?\Volume{...}` & `\\?\relative\...` (`M-H4`)** | N/A (unverändert). | **Vollständig geschützt** (`stripped.is_absolute()`-Guard behält `anchor` bei nicht-absoluten/Volume-GUID-Zielen). | `[RISIKO]` Übernahme von `_relocation.py` (`raw[4:]` ohne `is_absolute()`-Guard) würde `\\?\Volume{...}` fälschlich in relativen Pfad umwandeln! |
| **Deterministische Linux-Falsifikation (`PHASE_RED`)** | `[BLOCKER]` Kein echter RED-Test für `src/` unter Linux möglich. | **100 % deterministisch** via `PureWindowsPath`-Stubs (da `type(path)(...)` `PureWindowsPath` erhält). | `[BLOCKER]` `os.readlink()` erfordert echte OS-Symlinks und bricht `PureWindowsPath`-Unit-Tests auf Linux. |
| **Scope- & Architektur-Disziplin (`RUN-004-2`)** | Minimal, aber lässt bestätigten Produkt-Defekt offen. | **Exakt im Scope** (`1` Produktdatei + `1` Testdatei; `hydration.py` & `_relocation.py` unberührt). | `[ABWEICHUNG]` Scope-Creep in `arenas/_relocation.py` und `arenas/hydration.py` + neue Cross-Module-Kopplung. |
| **Bewertung** | **Verworfen (lässt Produkt-Bug offen)** | **Ausgewählt (Standard-Empfehlung)** | **Verworfen (Scope-Creep & Sicherheits-/Testbarkeits-Risiko)** |

### Empirischer Verifizierungsbeleg zu Modell B (`[FAKT]`)

Direkte Messung in `.venv` (Python `3.13.12`) mit `PureWindowsPath` und `PosixPath`:
- `PureWindowsPath(r"\\?\C:\ws\target.txt")` → `C:\ws\target.txt` (`is_absolute() == True`, `is_relative_to(C:\ws) == True`, `parts == ('target.txt',)`).
- `PureWindowsPath(r"\\?\UNC\server\share\ws\target.txt")` und `\\?\unc\...` → `\\server\share\ws\target.txt` (`is_absolute() == True`, `is_relative_to(\\server\share\ws) == True`).
- `PureWindowsPath(r"\\?\C:\outside\secret.txt")` → `C:\outside\secret.txt` (`is_relative_to(C:\ws) == False` → `STATE-GUARD`).
- `PureWindowsPath(r"\\?\UNC\evil\share\secret.txt")` → `\\evil\share\secret.txt` (`is_relative_to(\\server\share\ws) == False` → `STATE-GUARD`).
- `PureWindowsPath(r"\\?\Volume{1234}\secret.txt")` → **unverändert** (`stripped.is_absolute() == False`, behält `anchor='\\\\?\\Volume{1234}\\'` → `STATE-GUARD`).
- `PureWindowsPath(r"\\?\relative\escape.txt")` → **unverändert** (`stripped.is_absolute() == False`, behält `anchor='\\\\?\\relative\\'` → `STATE-GUARD`).
- `PureWindowsPath(r"\\?\C:relative.txt")` → **unverändert** (`stripped.is_absolute() == False`, behält `anchor='\\\\?\\C:relative.txt'` → `STATE-GUARD`).
- `PureWindowsPath(r"\\?\C:\ws\..\outside\secret.txt")` → `C:\ws\..\outside\secret.txt` liefert `parts = ('..', 'outside', 'secret.txt')`, die unmittelbar im nächsten Schritt von `_confine_fs_path` (`current = root_resolved`, `candidate = current.parent`) an `not candidate.is_relative_to(root_resolved)` mit `STATE-GUARD` scheitern.
- `PosixPath(r"\\?\C:\ws\target.txt")` und `PosixPath(r"\\?\UNC\server\share\ws\target.txt")` → **unverändert** (`stripped.is_absolute() == False` auf POSIX → null POSIX-Seiteneffekte).

---

## 3. Falsifizierbare Kernhypothesen

### Kernhypothese KH-1: Plattformnatives Symlink-Ziel im Test-Fixture behebt den Windows-CI-Fehlschlag ohne Abschwächung von `M-H5`

- **Beobachteter Ist-Befund (`[FAKT]`):** `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50` ruft `Path("sub/back.txt").symlink_to("../target.txt")` mit rohem POSIX-`/` auf. `pathlib.Path.symlink_to` reicht `str`-Ziele unverändert an `os.symlink` durch, wodurch NTFS auf `windows-2022` einen unauflösbaren Reparse-Point anlegt (`Path not found. Arena: False, Host: True`).
- **Hypothese & Ziel-Skizze (`Soll`):** Wird Zeile `50` auf `Path("sub/back.txt").symlink_to(Path("..") / "target.txt")` umgestellt, übergibt `os.fspath(...)` unter POSIX `"../target.txt"` und unter Windows `"..\\target.txt"`, sodass NTFS den internen relativen Aufwärts-Symlink regulär auflöst und `test_post_fs_allows_confined_paths_and_internal_symlinks` auf Linux **und** `windows-2022` grün durchläuft.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Falls zusätzlich ein zweiter Schlüssel in `post_fs` (z. B. `a/b/../c.txt` oder `"."`) ein Windows-spezifisches Problem hätte, würde der Test auf `windows-2022` weiterhin fehlschlagen.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn `test_post_fs_allows_confined_paths_and_internal_symlinks` auf `windows-2022` nach der Umstellung weiterhin `evaluation is False` oder `Path not found. Arena: False, Host: True` meldet.

### Kernhypothese KH-2: Abgesicherte, typparametrisierte `\\?\`-/`\\?\UNC\`-Normalisierung repariert absolute interne Windows-Symlinks und bleibt auf Linux deterministisch testbar

- **Beobachteter Ist-Befund (`[FAKT]`):** `_follow_confined_link` (`src/qb_cubie/core/_ebt_evaluation.py:185-190`) vergleicht `candidate.readlink()` direkt per `is_relative_to(root_resolved)`. Bei Windows-Extended-Length-Präfixen (`\\?\C:\...`, `\\?\UNC\...`) weicht `link.drive` von `root_resolved.drive` ab, sodass `is_relative_to` fälschlich `False` liefert.
- **Hypothese & Ziel-Skizze (`Soll`):** `_strip_extended_length_prefix(path: _PathT) -> _PathT` entfernt `\\?\UNC\` (case-insensitiv → `\\`) sowie `\\?\` (→ Reststring) über `type(path)(...)`, gibt den bereinigten Pfad aber **nur** zurück, wenn `stripped.is_absolute()` gilt. Symmetrisch angewendet auf `link` und `root_resolved` in `_follow_confined_link` (sowie `resolved` und `root_resolved` in `_resolve_confined_junction`) akzeptiert `EBT` legitime absolute interne Windows-Symlinks und bleibt auf Linux über `PureWindowsPath`-Stubs deterministisch falsifizierbar.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Ein Windows-Gerätepfad (`\\.\C:\...`), ein Volume-GUID-Pfad (`\\?\Volume{...}\...`) oder ein manipulierter `\\?\relative\...`-Eintrag könnte bei ungeschütztem Prefix-Stripping die `anchor`-Prüfung umgehen; zudem könnten `..`-Segmente innerhalb eines `\\?\C:\ws\..\outside`-Links lexikalisch durch `is_relative_to` rutschen, wenn die Segment-Schleife in `_confine_fs_path` umgangen würde.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn (a) `PureWindowsPath(r"\\?\C:\ws\target.txt")` oder `PureWindowsPath(r"\\?\UNC\server\share\ws\target.txt")` gegen `root_resolved` weiterhin `STATE-GUARD` wirft, (b) einer der Escape-Fälle (`\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\Volume{...}`, `\\?\relative\...`, `\\?\C:\ws\..\outside\secret.txt`) **kein** `ValueError("STATE-GUARD:")` wirft, oder (c) ein POSIX-Pfad verändert wird.

### Kernhypothese KH-3: `M-H5`-Erweiterung um einen realen absoluten internen Symlink schließt die Integrationslücke ohne Regression

- **Beobachteter Ist-Befund (`[FAKT]`):** `_write_confined_workspace()` testet bisher nur relative interne Symlinks (`alias.txt → target.txt`, `sub/back.txt → ../target.txt`), nicht aber einen absoluten internen Symlink innerhalb der Arena.
- **Hypothese & Ziel-Skizze (`Soll`):** Ergänzt `_write_confined_workspace()` um `Path("abs_alias.txt").symlink_to(Path("target.txt").resolve())` (samt passendem `ref_dir / "abs_alias.txt"` und `"abs_alias.txt": str(ref_dir / "target.txt")` in `post_fs`), wird der reale `os.readlink()`-Pfad für absolute interne Symlinks künftig bei jedem Linux- **und** Windows-CI-Lauf end-to-end mitgeprüft.
- **Gegenhypothese / Risiko (`[RISIKO]`):** Falls `TempFS.setup()` auf einer Plattform Symlinks im Tempdir anders auflöst (z. B. macOS `/var` → `/private/var`), könnte `Path("target.txt").resolve()` ohne kanonisches `root_resolved` divergieren. Da `evaluate_fs` (`:213`) jedoch `root_resolved = outcome_root.resolve()` verwendet, sind beide Seiten kanonisch aufgelöst.
- **Objektives Falsifikationskriterium:** Die Hypothese ist widerlegt, wenn `test_post_fs_allows_confined_paths_and_internal_symlinks` auf Linux, macOS oder Windows mit `abs_alias.txt` fälschlich `STATE-GUARD` oder einen Topologie-Diff erzeugt.

---

## 4. Sicherheits-Invarianten-Matrix (`M-H1`..`M-H5` — Nachweis: Null Abschwächung)

| Invariante | Geschützte Sicherheitsgrenze | Änderung am Schutzmechanismus | Nachweis der 100%-Erhaltung & Erweiterung in `RUN-004-2` |
| :--- | :--- | :--- | :--- |
| **`M-H1`** | Lexikalische Traversal- (`..`, `\..\`) & absolute `post.fs`-Keys scheitern Fail-Fast vor `arena.setup()` (`TempFS` & `PyVenv`). | **Keine** (`validate_fs_key` & `_check_lexical_depth` bleiben byte-identisch). | Alle bestehenden `M-H1`-Tests (`6` Fälle) bleiben unverändert und müssen weiterhin grün laufen. |
| **`M-H2`** | Leere, NUL-haltige, Nicht-`str`- und plattformübergreifend verankerte Keys (`/etc/hosts`, `C:\...`, `C:rel`, `\\server\share\...`) werfen `STATE-GUARD` (inkl. Defense-in-Depth in `evaluate_fs`). | **Keine** (`validate_fs_key` bleibt byte-identisch). | Alle bestehenden `M-H2`-Tests (`9` Fälle) bleiben unverändert und müssen weiterhin grün laufen. |
| **`M-H3`** | `expect=False`, `multiprocessing=True` und `outcome_fs=None` schlucken oder invertieren keinen `STATE-GUARD`. | **Keine** (`evaluate_fs` & `EBT`-Fehlerpropagierung bleiben unverändert). | Alle bestehenden `M-H3`-Tests (`8` Kombinationen) bleiben unverändert und müssen weiterhin grün laufen. |
| **`M-H4`** | Laufzeit-Symlink-Escapes (absolut, relativ, dangling), Junction-Escapes und Symlink-Loops (`_MAX_SYMLINK_DEPTH = 40`) werfen `STATE-GUARD` und räumen die Arena auf. | **Verschärft verifiziert (0 Lockerung):** `_strip_extended_length_prefix` normalisiert ausschließlich `\\?\<drive>:\...` und `\\?\UNC\...` bei bewahrtem `is_absolute() == True`; `is_relative_to(root)`, `..`-Segment-Schleife und `_MAX_SYMLINK_DEPTH` greifen unverändert hart. | Alle `9` bestehenden `M-H4`-Tests bleiben unverändert **plus** neue deterministische Negativ-Kontrollen in `PHASE_RED`: `\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\Volume{1234}\secret.txt`, `\\?\relative\escape.txt`, `\\?\C:relative.txt` sowie `\\?\C:\ws\..\outside\secret.txt` (müssen alle `ValueError("STATE-GUARD:")` werfen). |
| **`M-H5`** | Kalibrierungsanker: legitime relative Pfade, `.`, in-Workspace `..`, interne Symlinks (inkl. Callable-Prädikat) und fehlende confined Keys bleiben erlaubt. | **Repariert & erweitert:** Fixture nutzt plattformnatives `Path("..") / "target.txt"` statt POSIX-String `"../target.txt"`, und prüft zusätzlich einen **absoluten internen Symlink** `abs_alias.txt → Path("target.txt").resolve()`. | Testet weiterhin exakt denselben aufwärts zeigenden internen Symlink `sub/back.txt → target.txt` (inkl. `"."`-Topologie & Dateivergleich) sowie neu den absoluten internen Symlink `abs_alias.txt`. |

---

## 5. Vier-Säulen-Meta-QA (vor Test-Freeze in `PHASE_RED`)

### Säule 1 — Logische Subsumtion ($Q_{\text{pos}} \implies \neg Q_{\text{neg}}$)

- **Geprüftes Risiko:** Ein Test, der nur prüft, dass `\\?\C:\ws\target.txt` akzeptiert wird, prüft nicht eigenständig, ob ein nach dem Stripping außerhalb liegendes Ziel (`\\?\C:\outside\secret.txt`) oder ein nicht-absolutes `\\?\`-Ziel (`\\?\Volume{...}\secret.txt`) weiterhin abgelehnt wird. Umgekehrt würde ein Test, der nur `\\?\C:\ws\..\outside\secret.txt` an `_follow_confined_link` allein prüft, übersehen, dass `_follow_confined_link` `('..', 'outside', 'secret.txt')` zurückgibt und erst die Segment-Schleife in `_confine_fs_path` den Escape abfängt.
- **Abwehr im Vertrag:** Positive Akzeptanztests (`\\?\C:\ws\target.txt`, `\\?\UNC\server\share\ws\target.txt`, `\\?\unc\...`) und negative Escape-Kontrollen (`\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\Volume{...}`, `\\?\relative\...`, `\\?\C:relative.txt`) werden als getrennte, parametrisierte Assertions geführt; für `\\?\C:\ws\..\outside\secret.txt` wird zusätzlich der anschließende `candidate.is_relative_to(root_resolved)`-Ausbruch bzw. der erste `pending`-Eintrag `'..'` gegen `root_resolved.parent` verifiziert.

### Säule 2 — Prädikatenlogische Tautologien

- **Geprüftes Risiko:** Eine schwache Assertion wie `assert len(pending) > 0` oder `assert followed == 1` nach `_follow_confined_link` würde auch dann bestehen, wenn `link` fälschlich als relativer Pfad (`('C:', 'ws', 'target.txt')`) statt als `relative_to(root)` (`('target.txt',)`) eingereiht würde!
- **Abwehr im Vertrag:** Jeder positive `PureWindowsPath`-Test prüft **konjunktiv**: `assert current == root_resolved`, `assert followed == 1` **und** `assert list(pending) == ["target.txt"]` (exakte relative Zielsegmente statt bloßer Nicht-Leerheit).

### Säule 3 — *Vacuous Passes* (`0pos/Kneg`)

- **Geprüftes Risiko:** (a) Würden die neuen `PureWindowsPath`-Tests unter `@pytest.mark.skipif(os.name != "nt", ...)` stehen, liefen sie auf Linux nie und wären vor `PHASE_GREEN` vakuös grün. (b) Würde ein `M-H4`-Negativtest nur auf `Exception` statt `ValueError` mit `match="STATE-GUARD:"` prüfen, könnte auch ein `AttributeError` oder `TypeError` im Stub fälschlich als „Escape geblockt“ durchgehen!
- **Abwehr im Vertrag:** Die `PureWindowsPath`-Vertragstests laufen **ohne** Plattform-Skip auf Linux und schlagen gegen unveränderten `src/`-Stand deterministisch mit `ValueError("STATE-GUARD:")` fehl (echtes RED). Alle `M-H4`-Negativkontrollen prüfen strikt `with pytest.raises(ValueError, match="STATE-GUARD:"):` und `assert raw in str(caught.value)`.

### Säule 4 — Fehler- & Mutanten-Überlebens-Matrix (`M1–M10`)

| Mutant-ID | Defekt / Kantenfall | Erwartetes Soll-Verhalten | Tötender Pflicht-Test in `PHASE_RED` |
| :--- | :--- | :--- | :--- |
| **`M1`** | `_follow_confined_link` strippt `\\?\` nicht | `\\?\C:\ws\target.txt` gegen `C:\ws` wird akzeptiert (`pending == ["target.txt"]`) | `test_follow_confined_link_accepts_windows_extended_length_internal_targets` (`win-drive`) |
| **`M2`** | `_follow_confined_link` strippt `\\?\UNC\` nicht (oder case-sensitiv nur `\\?\UNC\`, nicht `\\?\unc\`) | `\\?\UNC\server\share\ws\target.txt` und `\\?\unc\...` gegen `\\server\share\ws` werden akzeptiert | `test_follow_confined_link_accepts_windows_extended_length_internal_targets` (`win-unc`, `win-unc-lower`) |
| **`M3`** | Symmetrie-Bug: `root_resolved` trägt `\\?\`, während `readlink()` ohne `\\?\` zurückkommt | `C:\ws\target.txt` gegen `\\?\C:\ws` wird akzeptiert und `current == root_resolved` bleibt erhalten | `test_follow_confined_link_accepts_windows_extended_length_internal_targets` (`win-root-extended`) |
| **`M4`** | Präfix-Normalisierung lockert Escape-Grenze für Laufwerks-Pfade (`\\?\C:\outside\secret.txt`) | Wirft `ValueError("STATE-GUARD:")` | `test_follow_confined_link_rejects_windows_extended_length_escapes` (`win-drive-escape`) |
| **`M5`** | Präfix-Normalisierung lockert Escape-Grenze für UNC-Pfade (`\\?\UNC\evil\share\secret.txt` / gleiches Share anderes Dir) | Wirft `ValueError("STATE-GUARD:")` | `test_follow_confined_link_rejects_windows_extended_length_escapes` (`win-unc-evil`, `win-unc-sibling`) |
| **`M6`** | Naives `raw[4:]` ohne `is_absolute()`-Guard verwandelt `\\?\Volume{1234}\secret.txt` oder `\\?\relative\escape.txt` in relativen Pfad | Bleibt ungestrippt mit `anchor` → wirft `ValueError("STATE-GUARD:")` | `test_follow_confined_link_rejects_windows_extended_length_escapes` (`win-volume-guid`, `win-relative-after-strip`, `win-drive-relative`) |
| **`M7`** | `\\?\C:\ws\..\outside\secret.txt` entkommt nach dem Stripping der Segment-Prüfung | `pending` beginnt mit `".."`, das ab `root_resolved` sofort über `root_resolved.parent` von `is_relative_to(root_resolved)` geblockt wird | `test_follow_confined_link_keeps_dotdot_segments_for_confinement_loop` |
| **`M8`** | `_resolve_confined_junction` vergleicht `\\?\`-aufgelöste Junction asymmetrisch gegen `root_resolved` | Akzeptiert interne `\\?\`-Junction und lehnt `\\?\C:\outside`-Junction mit `STATE-GUARD` ab | `test_resolve_confined_junction_normalizes_windows_extended_length_prefix` |
| **`M9`** | `test_ebt_post_fs_confinement.py:50` nutzt rohen POSIX-String `"../target.txt"` statt `Path("..") / "target.txt"` | Plattformnatives `Path("..") / "target.txt"` (auf Windows `"..\\target.txt"`, auf POSIX `"../target.txt"`) | `test_post_fs_allows_confined_paths_and_internal_symlinks` (Fixture-Fix + Windows-CI-Verifikation) |
| **`M10`** | Realer absoluter interner Symlink im Workspace (`abs_alias.txt → target.txt.resolve()`) fehlt im `M-H5`-Integrationstest | `abs_alias.txt` wird über `EBT` akzeptiert und inhaltsgleich gegen `ref_dir / "target.txt"` geprüft | `test_post_fs_allows_confined_paths_and_internal_symlinks` (`abs_alias.txt` in `post_fs` & `ref_dir`) |

---

## 6. Gate-Kollisions- & `Style-Guide.md`-Prüfung

| Gate / Regel | Soll-Grenze | Geplanter Ist-Zustand nach `PHASE_GREEN` | Kollision? |
| :--- | :--- | :--- | :--- |
| `MODULE_LIMIT` (`src/qb_cubie/core/_ebt_evaluation.py`) | `<= 500` Zeilen | ~`370` Zeilen (aktuell `353`) | Nein |
| `FUNCTION_LIMIT` (`_ebt_evaluation.py`) | `<= 20` Zeilen pro Funktion | `_strip_extended_length_prefix`: `10` Zeilen; `_follow_confined_link`: `18` Zeilen; `_resolve_confined_junction`: `7` Zeilen | Nein |
| `MODULE_LIMIT` (`tests/.../test_ebt_post_fs_confinement.py`) | `<= 500` Zeilen | Aktuell `450` Zeilen; kompakte parametrisierte Erweiterung hält die Datei bei `<= 500` Zeilen (bei Überschreitung ggf. kompakte Hilfsklasse oder Auslagerung vermeiden, indem Parametrisierung kompakt bleibt) | Nein (aktiv im Budget `<= 500` eingeplant) |
| Docstrings (`Style-Guide.md`) | Einzeilige englische Docstrings | Jede neue/geänderte Funktion erhält einen einzeiligen englischen Docstring | Nein |
| Inline-Suppressions | `0` (`# noqa`, `# type: ignore`, `# pylint: disable`) | `0` in `src/` und `tests/` (sauberes `_PathT = TypeVar("_PathT", bound=PurePath)`) | Nein |
| Öffentliche API & Dependencies | `0` Breaking Changes, `0` neue Pakete | Nur `PurePath` (aus `pathlib`) und `TypeVar` (aus `typing`) ergänzt; alle öffentlichen Signaturen unverändert | Nein |

---

## 7. Klare Trennung: `PHASE_RED` vs. `PHASE_GREEN`

### 7.1 `PHASE_RED` — Änderungen ausschließlich in `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`

1. **Plattformnativer Fixture-Fix (`:50`):**
   - `Path("sub/back.txt").symlink_to("../target.txt")` → `Path("sub/back.txt").symlink_to(Path("..") / "target.txt")`.
2. **Erweiterung von `M-H5` um absoluten internen Symlink (`_write_confined_workspace` & `test_post_fs_allows_confined_paths_and_internal_symlinks`):**
   - In `_write_confined_workspace`: `Path("abs_alias.txt").symlink_to(Path("target.txt").resolve())`.
   - In `test_post_fs_allows_confined_paths_and_internal_symlinks`: `(ref_dir / "abs_alias.txt").write_text("internal-link-payload", encoding="utf-8")` und `"abs_alias.txt": str(ref_dir / "target.txt")` in `post_fs`.
3. **Deterministische Linux-RED-Verträge für `_follow_confined_link` & `_resolve_confined_junction` (`PureWindowsPath`):**
   - Minimaler Stub `_StubWinPath` (hält `PureWindowsPath`, implementiert `readlink()` / `is_junction()` / `resolve()`).
   - **Positive RED-Fälle (`M1`, `M2`, `M3`, `M8`):**
     - `\\?\C:\ws\target.txt` gegen `C:\ws` → `pending == ["target.txt"]`, `current == root_resolved`, `followed == 1`.
     - `\\?\UNC\server\share\ws\target.txt` & `\\?\unc\server\share\ws\target.txt` gegen `\\server\share\ws` → `pending == ["target.txt"]`.
     - `C:\ws\target.txt` gegen `\\?\C:\ws` (Symmetrie) → `pending == ["target.txt"]`, `current == root_resolved`.
     - Interne Junction `\\?\C:\ws\sub` gegen `C:\ws` → wird akzeptiert.
   - **Negative `M-H4`-Sicherheitskontrollen (`M4`, `M5`, `M6`, `M7`, `M8`):**
     - `\\?\C:\outside\secret.txt` gegen `C:\ws` → `ValueError("STATE-GUARD:")`.
     - `\\?\UNC\evil\share\secret.txt` & `\\?\UNC\server\share\outside\secret.txt` gegen `\\server\share\ws` → `ValueError("STATE-GUARD:")`.
     - `\\?\Volume{1234}\secret.txt`, `\\?\relative\escape.txt`, `\\?\C:relative.txt` gegen `C:\ws` → `ValueError("STATE-GUARD:")`.
     - `\\?\C:\ws\..\outside\secret.txt` gegen `C:\ws` → `pending[0] == ".."` und `root_resolved.parent.is_relative_to(root_resolved) is False`.
     - Escape-Junction `\\?\C:\outside` gegen `C:\ws` → `ValueError("STATE-GUARD:")`.
   - **Erwartetes `PHASE_RED`-Ergebnis auf Linux:** Alle `33` bestehenden Tests (inkl. `M-H5` mit `abs_alias.txt` & `Path("..") / "target.txt"`) sowie die neuen `M-H4`-Negativkontrollen laufen grün; die neuen positiven `PureWindowsPath`-`\\?\`-/`\\?\UNC\`-Vertragstests scheitern deterministisch mit `ValueError: STATE-GUARD:` (**echtes RED**).

### 7.2 `PHASE_GREEN` — Änderungen ausschließlich in `src/qb_cubie/core/_ebt_evaluation.py` (rein dokumentarische Skizze)

Ergänzte Stdlib-Imports (`:5`, `:9`, `:16`):

```text
from pathlib import Path, PurePath, PureWindowsPath
from typing import Any, Callable, Optional, Set, TypeVar, Union, get_args, get_origin

_MAX_SYMLINK_DEPTH = 40
_PathT = TypeVar("_PathT", bound=PurePath)
```

Neuer Helper + minimal-invasive Anpassung von `_follow_confined_link` und `_resolve_confined_junction` (alle Funktionen `<= 18` Zeilen, `0` Inline-Suppressions):

```text
def _strip_extended_length_prefix(path: _PathT) -> _PathT:
    """Remove a Windows extended-length prefix when the result remains absolute."""
    raw = str(path)
    if raw[:8].upper() == "\\\\?\\UNC\\":
        stripped = type(path)("\\\\" + raw[8:])
    elif raw.startswith("\\\\?\\"):
        stripped = type(path)(raw[4:])
    else:
        return path
    return stripped if stripped.is_absolute() else path


def _follow_confined_link(
    candidate: Path, current: Path, root_resolved: Path, raw: str, pending: deque[str], followed: int,
) -> tuple[Path, int]:
    """Expand one workspace symlink into pending segments while checking confinement and loop limits."""
    followed += 1
    if followed > _MAX_SYMLINK_DEPTH:
        raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': symlink loop or excessive link depth.")
    link = _strip_extended_length_prefix(candidate.readlink())
    root = _strip_extended_length_prefix(root_resolved)
    if link.anchor:
        if not link.is_absolute() or not link.is_relative_to(root):
            raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': symlink escapes workspace.")
        current = root_resolved
        parts = link.relative_to(root).parts
    else:
        parts = link.parts
    pending.extendleft(reversed(parts))
    return current, followed


def _resolve_confined_junction(candidate: Path, root_resolved: Path, raw: str) -> Path:
    """Resolve a Windows junction and reject any target outside root_resolved."""
    resolved = _strip_extended_length_prefix(candidate.resolve() if candidate.is_junction() else candidate)
    root = _strip_extended_length_prefix(root_resolved)
    if not resolved.is_relative_to(root):
        raise ValueError(f"STATE-GUARD: Invalid post.fs path '{raw}': junction escapes workspace.")
    return root_resolved / resolved.relative_to(root)
```

---

## 8. Entscheidungsmatrix (`H1–H7`, *Consent-by-Exception*)

Freigabe-Basis im Folge-Run: **`EMPFEHLUNGEN: ALLE`** (vorab über `RUN-004.md` autorisiert, sofern keine Ausnahme erklärt wird).

| ID | Entscheidungsfrage | **Standard-Empfehlung** | Alternative & Auswirkung bei Abweichung |
| :--- | :--- | :--- | :--- |
| **`H1`** | Gesamt-Design für `RUN-004-2` | **Modell B:** Plattformnativer Fixture-Fix in `test_ebt_post_fs_confinement.py` **plus** abgesicherter `_strip_extended_length_prefix`-Helper in `_ebt_evaluation.py`. | Modell A (nur Fixture) lässt den verifizierten Windows-`\\?\`-Produkt-Bug offen; Modell C (Shared-Helper in `arenas`) erzeugt Scope-Creep in `_relocation.py` & `hydration.py` und erschwert deterministische Linux-Tests. |
| **`H2`** | Sicherheits-Guard beim Stripping von `\\?\` | `stripped if stripped.is_absolute() else path` via `type(path)(...)` (erhält `PureWindowsPath` und `Path`). | Ungeschütztes `raw[4:]` verwandelt `\\?\Volume{...}\...` und `\\?\relative\...` in relative Pfade und schwächt `M-H4`; hartkodiertes `Path(...)` bricht `PureWindowsPath`-Tests auf Linux. |
| **`H3`** | Symmetrie auf `root_resolved` & `_resolve_confined_junction` | Symmetrisches `_strip_extended_length_prefix` für `link`, `root_resolved` und `resolved` in `_follow_confined_link` **und** `_resolve_confined_junction`. | Einseitige Normalisierung nur auf `link` scheitert, sobald `root_resolved` oder `candidate.resolve()` nahe `MAX_PATH` ein `\\?\`-Präfix liefert. |
| **`H4`** | Fix-Strategie für `test_ebt_post_fs_confinement.py:50` | Direkte Umstellung auf `Path("..") / "target.txt"` ohne zusätzlichen `os.symlink`-Monkeypatch-Test (da `pathlib` `os.sep` garantiert und ein Monkeypatch-Test nur Implementierungsdetails des Fixtures dupliziert). | Zusätzlicher `os.symlink`-Spy-Test bläht `test_ebt_post_fs_confinement.py` Richtung `500`-Zeilen-Grenze auf, ohne die reale NTFS-Semantik lokal messen zu können. |
| **`H5`** | Erweiterung von `M-H5` & `M-H4`-Negativkontrollen | `M-H5` um realen absoluten internen Symlink `abs_alias.txt → Path("target.txt").resolve()` ergänzen; `M-H4` um deterministische `PureWindowsPath`-Negativkontrollen (`\\?\C:\outside\secret.txt`, `\\?\UNC\evil\share\secret.txt`, `\\?\Volume{...}`, `\\?\relative\...`, `\\?\C:\ws\..\outside\secret.txt`) ergänzen. | Weglassen von `abs_alias.txt` verzichtet auf End-to-End-Absicherung auf Windows-CI; Weglassen der `M-H4`-Negativkontrollen riskiert unbemerkte Lockerungen. |
| **`H6`** | Umgang mit `src/qb_cubie/core/arenas/hydration.py:117` | **Explizit außerhalb von `RUN-004-2`** belassen (nur als Querverweis dokumentiert; optional separates Follow-up nach `RUN-004`). | Einbeziehen in `RUN-004-2` verletzt die Scope-Abgrenzung und mischt Arena-Hydration mit `EBT` `post.fs`-Evaluation. |
| **`H7`** | Evidenzlücke `windows-2022` (NTFS & Step `8` `slow`) | Transparent als offene Plattform-Evidenzlücke bis zum Maintainer-Push in GitHub Actions führen; lokal unter Linux `100 %` über `PureWindowsPath`-Verträge + vollständige `pytest`/Quality-Gates absichern. | Keine Alternative auf einem reinen Linux-Host ohne Windows-Runner. |

---

## 9. Verifikationstabelle (ausgeführte Prüfschritte)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight Git-Status & `HEAD` | `git status --short && git log -n 1 --oneline` | `HEAD = 9aa66ef9`; nur `docs/misc/runs/` untracked (`0` Klasse-3-Dateien) |
| Empirische `PureWindowsPath`-/`PosixPath`-Kantenfallprüfung | `.venv/bin/python -c '... strip_ext ...'` (10 Windows- + 2 POSIX-Fälle) | Bestätigt `\\?\C:\...` & `\\?\UNC\...` normalisiert, `\\?\Volume{...}` / `\\?\relative\...` / `PosixPath` unverändert, `\\?\C:\ws\..\outside` über `pending[0] == '..'` geblockt |
| `DocFrame` Update (Idempotenz) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md` (2×) | 1. Lauf: `Updated 1 file(s)`, 2. Lauf: **`Updated 0 file(s); all frames up to date.`** |
| `DocFrame` Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md --format text` | **`OK`** (Exit-Code `0`) |
| `DocEnsurance` Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/HYPOTHESIS_2.md --format text` | **`OK`** (Exit-Code `0`) |
| Schreibgrenzen-Nachweis | `git status --short` | `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0` |

---

## 10. Übergabe an Folge-Knoten (`NODE_PHASE_RED`)

Empfohlener nächster Knoten: **[`NODE_PHASE_RED`](../../../tgd/NODE_PHASE_RED.md)** für `RUN-004-2` mit Freigabe **`EMPFEHLUNGEN: ALLE`** (`H1–H7`).
- **Allowlist `PHASE_RED`:** ausschließlich `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py` (Budget `<= 500` Zeilen, `0` Inline-Suppressions).
- **Denylist `PHASE_RED`:** `src/ = 0`, produktive `docs/ = 0`.

<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="foot" -->

---

---

<div align="center">

![Cubie](../../../.assets/cubie-small.png)

[↦ | Vertragsaufbau: Eindeutigkeit & Kopplung | ↤](../../../GUIDE_Contract-Design.md)  
[↦ | Erwartungssteuerung & Safety (`expect`-Flags) | ↤](../../../GUIDE_Expect-Flags.md)  
[↦ | Qualitätssicherung mit Cubie | ↤](../../../GUIDE_Quality-Assurance.md)  
[↦ | Fortgeschrittene Quantoren (`all` vs. `exists`) | ↤](../../../GUIDE_Quantifiers.md)  
[↦ | Quick-Start unter Windows | ↤](../../../GUIDE_Quick-Start-on-Windows.md)  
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

[↦ | Analyse: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`) | ↤](./ANALYSIS_1.md)  
[↦ | Analyse: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`RUN-004-2`) | ↤](./ANALYSIS_2.md)  
[↦ | Hypothese & Design: `MyPy` Cross-Drive-Crash auf Windows (`RUN-004-1`) | ↤](./HYPOTHESIS_1.md)  
[↦ | Hypothese & Design: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`RUN-004-2`) | ↤](./HYPOTHESIS_2.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`ANALYSIS`) | ↤](./RUN-004-1_ANALYSIS.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`HYPOTHESIS`) | ↤](./RUN-004-1_HYPOTHESIS.md)  
[↦ | RUN-004-1: Doku-Abgleich für `MyPy` Cross-Drive-Fix (`LIVING_DOCS`) | ↤](./RUN-004-1_LIVING_DOCS.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Fix (`PHASE_GREEN`) | ↤](./RUN-004-1_PHASE_GREEN.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Vertragstests (`PHASE_RED`) | ↤](./RUN-004-1_PHASE_RED.md)  
[↦ | RUN-004-2: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`ANALYSIS`) | ↤](./RUN-004-2_ANALYSIS.md)  
[↦ | RUN-004-2: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`HYPOTHESIS`) | ↤](./RUN-004-2_HYPOTHESIS.md)  
[↦ | WORKSPACE-004 Status-Log | ↤](./STATUS.md)  

</div>
<!-- /qb:frame -->
