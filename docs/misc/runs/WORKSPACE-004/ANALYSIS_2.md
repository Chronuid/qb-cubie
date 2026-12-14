<!-- qb:frame id="CUBIE_DOC_FRAME_2" zone="head" env="Antigravity-CLI" model="Gemini 4 Neon" effort="Medium" -->
# Analyse: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`RUN-004-2`)

**Dokument-Informationen & Herkunft:**
- **Plattform / Umgebung:** Antigravity-CLI
- **Modell:** Gemini 4 Neon
- **Reasoning-Effort:** Medium
- **Analysedatum:** 14. Dezember 2026, ~05:40 (CET)
- **Synthesebasis:** `docs/misc/runs/WORKSPACE-004/RUN-004-2_ANALYSIS.md`, `docs/misc/runs/RUN-004.md`, `docs/tgd/NODE_ANALYSIS.md`, `docs/dev/DEV-GUIDE_Agent-Reports.md`, `src/qb_cubie/core/_ebt_evaluation.py`, `src/qb_cubie/core/arenas/tempfs.py`, `src/qb_cubie/core/arenas/_relocation.py`, `src/qb_cubie/core/arenas/hydration.py`, `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py`, `pyproject.toml`, CI-Logs aus Run `48002644099` (Jobs `147261313671` & `147261313704`, Step `7`), lokale `pytest`-Baseline (`.venv`, Python `3.13.12`) sowie `PureWindowsPath`- & `pathlib.Path.symlink_to`-Inspektion
- **Stand:** qb-cubie (`v0.1.6`, Branch `main`, Commit `9aa66ef9`)
- **Git-Log:** `9aa66ef9` ("docs: sync linter documentation for RUN-004-1")

---

```text
Knoten:   NODE_ANALYSIS (rein lesende Ist-Vermessung; 0 Änderungen an src/, tests/ und produktiven docs/)
Zyklus:   RUN-004-2 — Defekt B (EBT post.fs-Confinement & Windows-Symlink-/Pfad-Evaluation)
Auftrag:  Evidenzbasierte Ursachenanalyse, Beantwortung der 3 Leitfragen (E4),
          saubere Trennung zwischen src/-Defekt(en) und Test-Fixture-Defekt(en)
          sowie deterministische Falsifikationsstrategie unter Linux ohne Abschwächung von M-H1..M-H5.
```
<!-- /qb:frame -->

## Kurzfassung (Executive Summary)

1. **`[BLOCKER]` `[FAKT]` Auslösender Schlüssel im CI-Fehler (`Run 48002644099`) ist `"sub/back.txt"` (Test-Fixture-Defekt in `test_ebt_post_fs_confinement.py:50`):** In `_write_confined_workspace()` (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`) wird `Path("sub/back.txt").symlink_to("../target.txt")` mit einem rohen POSIX-String (`"/"`) aufgerufen. `pathlib.Path.symlink_to` reicht `target` unverändert an `os.symlink(target, self, target_is_directory)` durch (direkt via `inspect.getsource` verifiziert). Auf Windows schreibt `CreateSymbolicLinkW` den relativen Pfad `"../target.txt"` mit literalem `/` in den NTFS-Reparse-Point; der Windows-NT-Kernel löst relative Symlinks mit `/` nicht auf → `sub\back.txt` ist auf Windows ein defekter/dangling Symlink → `compare_paths` (`src/qb_cubie/core/_ebt_evaluation.py:236-237`) meldet `{"error": "Path not found. Arena: False, Host: True"}` am letzten `post_fs`-Schlüssel `"sub/back.txt"` (exakt passend zum Log-Ende `...rena: False, Host: True'}}})]`). Als Sekundäreffekt lässt `collect_topology` (`_ebt_evaluation.py:344-346`) den kaputten Symlink aus, sodass auch `"."` ein `{"missing": ["sub/back.txt"]}`-Diff erzeugt (im gekürzten `RunTrace` verdeckt).
2. **`[ABWEICHUNG]` `[FAKT]` Eigenständiger, latenter Windows-Produkt-Defekt in `src/qb_cubie/core/_ebt_evaluation.py:185-190` (`_follow_confined_link`):** Zwar war `_follow_confined_link` **nicht** Auslöser des konkreten CI-Fehlers (es wurde kein `ValueError("STATE-GUARD:")` geworfen), jedoch ruft Zeile `185` `link = candidate.readlink()` **ohne** Entfernung des Windows-Extended-Length-Präfixes (`\\?\` bzw. `\\?\UNC\`) auf. Empirisch mit Python `3.13` `PureWindowsPath` verifiziert: `PureWindowsPath(r"\\?\C:\Users\runneradmin\AppData\Local\Temp\ws\target.txt").is_relative_to(PureWindowsPath(r"C:\Users\runneradmin\AppData\Local\Temp\ws"))` liefert **`False`** (`drive` `'\\\\?\\C:'` ≠ `'C:'`). Legitime **absolute interne Symlinks** auf Windows werden dadurch fälschlich mit `STATE-GUARD` abgelehnt — ein Problem, das dasselbe Repo in `src/qb_cubie/core/arenas/_relocation.py:49-56` (`_readlink_target`) bereits kennt und löst.
3. **`[FAKT]` Beide Seiten haben einen klar trennbaren Defekt (`tests/` = direkter CI-Auslöser, `src/` = latenter Windows-Confinement-Bug):**
   - **Test-Fixture (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`):** `Path("sub/back.txt").symlink_to("../target.txt")` → plattformneutral `Path("..") / "target.txt"` (bzw. `Path("../target.txt")`), sodass `os.fspath(...)` auf Windows `'..\\target.txt'` und auf POSIX `'../target.txt'` liefert. `M-H5` bleibt unverändert scharf.
   - **Produkt (`src/qb_cubie/core/_ebt_evaluation.py:185-190`, optional symmetrisch `:197-202`):** Windows-Extended-Length-Präfixe (`\\?\`, `\\?\UNC\`) bei `readlink()` (und symmetrisch bei `root_resolved` / Junction-Auflösung) normalisieren, ohne Escape-Prüfungen (`M-H1`..`M-H4`) zu lockern.
4. **`[HINWEIS]` `[FAKT]` Geschwister-Fundstelle außerhalb Scope:** `src/qb_cubie/core/arenas/hydration.py:117` verwendet dasselbe `candidate.readlink()`-Muster ohne `\\?\`-Bereinigung (nur als Querverweis dokumentiert, kein Scope-Creep in `RUN-004-2`).
5. **`[HINWEIS]` `[FAKT]` Deterministische Linux-Falsifikation + ehrliche Evidenzlücke:** Der `src/`-Defekt (`\\?\` in `_follow_confined_link`) lässt sich unter Linux deterministisch via `PureWindowsPath`-Stub-Test falsifizieren (RED vor Fix, GREEN nach Fix, inkl. Escape-Negativproben `\\?\C:\outside\secret.txt` und `\\?\UNC\...`). Der Test-Fixture-Vertrag lässt sich lokal über `os.symlink`-Aufrufprüfung absichern; die reale Windows-NTFS-Reparse-Point-Auflösung auf `windows-2022` (inkl. Step `8` `slow`) bleibt bis zum Maintainer-Push als explizite **Evidenzlücke** markiert.

---

## 1. Scope & Pre-Flight-Befund (`[FAKT]`)

- **Scope:** Rein lesende Bestandsaufnahme für `RUN-004-2` (`NODE_ANALYSIS`). Es wurden **0** Dateien unter `src/`, `tests/` oder produktiven `docs/` verändert.
- **Pre-Flight (`git status --short && git log -n 1 --oneline`):**
  - `HEAD`: `9aa66ef9` (*"docs: sync linter documentation for RUN-004-1"*).
  - Ungetrackte Pfade ausschließlich Klasse 1/2 (`docs/misc/runs/RUN-004.md`, `docs/misc/runs/WORKSPACE-004/`); `0` Klasse-3-Altlasten.
- **Lokale Baseline (Linux, Python `3.13.12`):**
  - `.venv/bin/python -m pytest -v tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py` → **`33 passed in 2.96s`**.
- **Verifizierte CI-Evidenz (`Run 48002644099`, Jobs `147261313671` [`windows-2022` / Python `3.14`] & `147261313704` [`windows-2022` / Python `3.13`], Step `7`):**
  - Beide Windows-Jobs scheitern identisch an `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:434`:
    ```text
    >       assert ok_result.evaluation is True
    E       AssertionError: assert False is True
    E        +  where False = RunTrace(run_id='cubie_run_ebt_d0ba08a6922d405aa8416030cd104261', target='_write_confined_workspace', expect=True, are...rena: False, Host: True'}}})], evaluation=False, duration=0.5275853000000552, pre_quantor='all', post_quantor='exists').evaluation
    ```
  - Alle `M-H1`- bis `M-H4`-Tests in derselben Datei (`32` von `33` Tests, inkl. Windows-Symlink-Escapes, relativer Dir-Symlink `".."`, Dangling-Symlink und Symlink-Loop) liefen auf `windows-2022` **grün** durch.

---

## 2. Leitfrage 1: Welcher `post_fs`-Schlüssel löst `Path not found. Arena: False, Host: True` aus?

In `test_post_fs_allows_confined_paths_and_internal_symlinks` (`tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:417-425`) werden auf Windows exakt fünf Schlüssel in `post_fs` geprüft (`"foo:bar.txt"` ist über `if os.name != "nt":` ausgenommen):

| Reihenfolge | `post_fs`-Schlüssel | Erwartungswert (`expected`) | Evaluierungs-Pfad in `_ebt_evaluation.py` | Verhalten auf `windows-2022` (`[FAKT]` / `[HYPOTHESE]`) | Auslöser für `Arena: False, Host: True`? |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `"."` | `str(ref_dir)` | `_confine_fs_path` (`:161`: `parts=()` → `outcome_root / "."`) → `compare_paths` (`:236-241`) → `collect_topology` (`:340-353`) | `[FAKT]` Sowohl `outcome_root / "."` als auch `ref_dir` existieren als Verzeichnisse (`exists() == True`). `[HYPOTHESE]` Sekundäreffekt: `collect_topology` (`:345`: `item.is_file() or item.is_dir()`) folgt Symlinks und überspringt kaputtes `sub\back.txt`, sodass `"."` zusätzlich `{"missing": ["sub/back.txt"]}` liefert (im gekürzten `RunTrace` verdeckt). | **Nein** (beide Verzeichnisse existieren). |
| 2 | `"nested/out.txt"` | `str(ref_dir / "nested" / "out.txt")` | `_confine_fs_path` → `compare_paths` (`:242-247`) | `[FAKT]` Reguläre Datei, erzeugt via `Path("nested/out.txt").write_text(...)` (`:44`). `WindowsPath` normalisiert `/` → `\`; beide Dateien existieren und sind inhaltsgleich. | **Nein**. |
| 3 | `"a/b/../c.txt"` | `str(ref_dir / "a" / "c.txt")` | `_confine_fs_path` (`:161-175`: `("a", "b", "..", "c.txt")` → `outcome_root / raw`) → `compare_paths` (`:242-247`) | `[FAKT]` `a/b` (`:45`) und `a/c.txt` (`:46`) existieren real. `TempFS.setup` (`tempfs.py:68`) erzeugt `workspace_path` via `Path(tempfile.mkdtemp(...)).resolve()` (Standard-Win32-Pfad ohne `\\?\`). Win32 normalisiert `a\b\..\c.txt` → `a\c.txt`; `exists()` ist `True`. | **Nein**. |
| 4 | `"alias.txt"` | `_is_symlink_predicate` *(Callable)* | `_confine_fs_path` (`:171-172` → `_follow_confined_link`, Target `"target.txt"` ohne Separator) → `filesystem_entry` (`:227-230`) | `[FAKT]` `"target.txt"` enthält keinen Pfadtrenner; NTFS löst denselben Ordner regulär auf. Zudem wird ein **Callable** niemals an `compare_paths` (`:233-248`) übergeben — ein Fehlschlag könnte nur `"Callable eval failed."` oder `"Callable raised Exception: ..."` liefern. | **Ausgeschlossen** (anderer Codepfad). |
| **5** | **`"sub/back.txt"`** | **`str(ref_dir / "target.txt")`** | `_confine_fs_path` (`:171-172` → `_follow_confined_link`) → `compare_paths` (`:236-237`) | **`[FAKT]` Einziger Schlüssel, der (a) `compare_paths` durchläuft, (b) über `symlink_to("../target.txt")` (`:50`) einen POSIX-`/` in einem relativen NTFS-Symlink-Ziel ablegt und (c) als letzter Schlüssel in `post_fs` exakt das Tail-Fragment `...rena: False, Host: True'}}})]` erklärt.** | **JA — primärer Auslöser.** |

### Belegkette für `"sub/back.txt"` (`[FAKT]`)
1. `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`:
   ```text
   Path("sub/back.txt").symlink_to("../target.txt")
   ```
2. `pathlib.Path.symlink_to` (verifiziert in `.venv`, Python `3.13.12`):
   ```text
   def symlink_to(self, target, target_is_directory=False):
       os.symlink(target, self, target_is_directory)
   ```
   `target` wird **nicht** in ein `Path`-Objekt konvertiert; ein `str` (`"../target.txt"`) gelangt unverändert mit `/` an `os.symlink`.
3. Auf Windows ruft CPython `CreateSymbolicLinkW` mit dem rohen Zielstring `"../target.txt"` auf. Der Windows-NT-Kernel/NTFS-Reparse-Point-Resolver erwartet in relativen Symlink-`SubstituteName`-Einträgen zwingend Backslashes (`\`) und übersetzt `/` nicht. Der Symlink wird zwar angelegt (`is_symlink() == True`), ist für Dateioperationen (`os.stat` / `Path.exists()`) jedoch **kaputt/dangling**.
4. In `src/qb_cubie/core/_ebt_evaluation.py:160-175` läuft `_confine_fs_path` fehlerfrei durch, weil `PureWindowsPath("../target.txt").parts` in Python `('..', 'target.txt')` ergibt (`_follow_confined_link` verifiziert lexikalisch `root_resolved / "target.txt"` als confined und gibt `outcome_root / "sub/back.txt"` zurück).
5. In `src/qb_cubie/core/_ebt_evaluation.py:236-237` prüft `compare_paths`:
   ```text
   if not arena_path.exists() or not host_path.exists():
       return {"error": f"Path not found. Arena: {arena_path.exists()}, Host: {host_path.exists()}"}
   ```
   `arena_path.exists()` liefert `False` (NTFS-Auflösung des defekten Reparse-Points scheitert), `host_path.exists()` (`ref_dir / "target.txt"`) liefert `True` → `{"error": "Path not found. Arena: False, Host: True"}`.
6. Strukturabgleich mit dem CI-Log (`...rena: False, Host: True'}}})]`): Drei schließende Klammern `}}}` schließen (1) das Error-Dict, (2) `diffs["fs"]` (womit der Fehler am **letzten** Eintrag `"sub/back.txt"` steht) und (3) `diffs`, gefolgt von `)` (`EvaluationTrace`) und `]` (`traces`).

---

## 3. Leitfrage 2: Ursache (a) NTFS-Symlink-Fixture, (b) `_ebt_evaluation.py`, oder (c) beides?

**Präzise Antwort:**
- **Für den konkreten CI-Fehlschlag in Run `48002644099`:** eindeutig **(a) — Test-Fixture-Defekt** in `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`.
- **Für die Gesamtkorrektheit von `EBT` `post.fs`-Confinement unter Windows:** **(c) — es existiert zusätzlich ein unabhängiger, latenter Produkt-Defekt in `src/qb_cubie/core/_ebt_evaluation.py:185-190` (`_follow_confined_link`).**

### Detail-Audit von `src/qb_cubie/core/_ebt_evaluation.py` (`:129-249`)

| Stelle in `_ebt_evaluation.py` | Befund & Klassifikation | Verifizierter Beleg (`[FAKT]` / `[HYPOTHESE]`) |
| :--- | :--- | :--- |
| `validate_fs_key` (`:129-143`) | **Unauffällig** | Prüft sowohl `Path(raw)` als auch `PureWindowsPath(raw)` auf `anchor` und lexikalische Tiefe (`_check_lexical_depth`, `:146-155`). Alle 15 `M-H1`/`M-H2`-Fälle auf Windows grün. |
| `_confine_fs_path` (`:158-175`) | **Bewusstes Design (kein CI-Bug); 1 Randfall `[HINWEIS]`** | Gibt bewusst `outcome_root / raw` statt `current` zurück, damit Callable-Prädikate (`M-H5`, `_is_symlink_predicate`) den un-dereferenzierten Symlink-Pfad erhalten (`path.is_symlink() == True`). Bei `a/b/../c.txt` mit normalem `TempFS`-Pfad korrekt. `[HINWEIS]`: Nur falls `outcome_root` selbst ein `\\?\`-Pfad wäre, würde Win32 `..` in `outcome_root / raw` nicht normalisieren; `TempFS` erzeugt Standard-Pfade ohne `\\?\`. |
| **`_follow_confined_link` (`:178-194`)** | **`[ABWEICHUNG]` `[FAKT]` Latenter Windows-Produkt-Bug (`\\?\`-Präfix)** | Zeile `185`: `link = candidate.readlink()`. Auf Windows liefert `os.readlink()` für **absolute** Symlinks den Extended-Length-Präfix `\\?\` (z. B. `\\?\C:\Users\...\ws\target.txt`) bzw. `\\?\UNC\...`, während `root_resolved = outcome_root.resolve()` (`:213`) ohne `\\?\` vorliegt (`C:\Users\...\ws`). **Empirisch gemessen in `.venv` (Python `3.13.12`):** `PureWindowsPath(r"\\?\C:\Users\runneradmin\AppData\Local\Temp\ws\target.txt").is_relative_to(PureWindowsPath(r"C:\Users\runneradmin\AppData\Local\Temp\ws"))` ist **`False`** (`drive` `'\\\\?\\C:'` ≠ `'C:'`). Zeile `187` lehnt damit jeden legitimen **absoluten internen Symlink** auf Windows fälschlich mit `ValueError("STATE-GUARD: ... symlink escapes workspace.")` ab! |
| `_resolve_confined_junction` (`:197-202`) | **`[HINWEIS]` Symmetrie-Check** | Vergleicht `candidate.resolve().is_relative_to(root_resolved)`. Im Normalfall liefern beide `resolve()`-Aufrufe dasselbe Präfix-Format; bei Pfadlängen nahe `MAX_PATH` schützt eine symmetrische `\\?\`-Normalisierung vor Präfix-Asymmetrie. |
| `compare_paths` (`:233-248`) | **Korrektes Verhalten** | Ein tatsächlich kaputter/dangling Symlink im Arena-Workspace (auch wenn er lexikalisch confined ist) **darf** von `EBT` nicht als existierend gewertet werden; `Arena: False, Host: True` ist für einen defekten Symlink das fachlich richtige Ergebnis. |

### Interne Architektur-Konsistenz (`[FAKT]`)
Das Repository enthält bereits eine getestete Lösung für genau dasselbe Windows-`readlink()`-Präfix-Problem in `src/qb_cubie/core/arenas/_relocation.py:49-56`:
```text
def _readlink_target(script: Path) -> Path:
    """Return the symlink target with any Windows extended-length prefix removed."""
    raw = os.readlink(script)
    if raw[:8].upper() == "\\\\?\\UNC\\":
        return Path("\\\\" + raw[8:])
    if raw.startswith("\\\\?\\"):
        return Path(raw[4:])
    return Path(raw)
```
**Querverweis (`[HINWEIS]`, außerhalb Scope `RUN-004-2`):** `src/qb_cubie/core/arenas/hydration.py:117` verwendet ebenfalls `candidate.readlink()` ohne `\\?\`-Bereinigung. Dieser Befund wird hier nur als technischer Hinweis festgehalten und nicht ungefragt in den `RUN-004-2`-Scope gezogen.

---

## 4. Leitfrage 3: Trennung Produkt-Fix vs. Test-Fixture & deterministische Linux-Falsifikation

### 4.1 Saubere Trennung der Änderungen (ohne Abschwächung von `M-H1`..`M-H5`)

| Ebene | Datei & Fundstelle | Defekt (`Ist`) | Zielverhalten (`Soll`-Vorschlag für `NODE_HYPOTHESIS`) | Auswirkung auf `M-H1`..`M-H5` |
| :--- | :--- | :--- | :--- | :--- |
| **Test-Fixture** *(direkter CI-Fix)* | `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50` | `Path("sub/back.txt").symlink_to("../target.txt")` übergibt rohen POSIX-String `/` an `os.symlink`. | Plattformneutrales `Path`-Ziel: `Path("sub/back.txt").symlink_to(Path("..") / "target.txt")` (auf POSIX `"../target.txt"`, auf Windows `"..\\target.txt"`). | **Keine Abschwächung:** Testet weiterhin exakt denselben relativen, aufwärts zeigenden internen Symlink `sub/back.txt` → `target.txt` inkl. `"."`-Topologie-Diff und `"sub/back.txt"`-Inhaltsvergleich. |
| **Produkt-Code** *(latenter Windows-Bug)* | `src/qb_cubie/core/_ebt_evaluation.py:185-190` *(ggf. symmetrisch `:199`, `:213`)* | `candidate.readlink()` belässt Windows-Präfixe `\\?\` und `\\?\UNC\`, sodass `link.is_relative_to(root_resolved)` für legitime absolute interne Symlinks `False` ergibt. | Normalisierung von `\\?\UNC\...` → `\\...` und `\\?\...` → `...` auf dem gelesenen Link-Ziel (und symmetrisch bei `root_resolved` / Junction-Auflösung), bevor `is_absolute()` und `is_relative_to(root_resolved)` geprüft werden. | **Stärkt `M-H5` ohne Schwächung von `M-H1`..`M-H4`:** Interne absolute Windows-Symlinks werden akzeptiert; Escapes (`\\?\C:\outside\...`, `\\?\UNC\evil\...`, relative `..`-Escapes, Loops) bleiben hart mit `STATE-GUARD` geblockt. |

### 4.2 Deterministische Falsifikation unter Linux (`[HYPOTHESE]` → Vorlage für `NODE_HYPOTHESIS` / `PHASE_RED`)

1. **Produkt-Defekt (`_follow_confined_link` / `\\?\`-Präfix) — 100 % deterministisch auf Linux falsifizierbar:**
   - Ein isolierter Unit-Test ruft `_follow_confined_link` (oder `_confine_fs_path`) mit `PureWindowsPath`-Pfaden und einem minimalen Stub-Kandidaten (`is_symlink() -> True`, `readlink() -> PureWindowsPath(r"\\?\C:\ws\target.txt")`) gegen `root_resolved = PureWindowsPath(r"C:\ws")` auf (sowie UNC-Variante `\\?\UNC\server\share\ws\target.txt` gegen `\\server\share\ws`):
     - **Gegen Ist-Code (RED):** Wirft fälschlich `ValueError("STATE-GUARD: ... symlink escapes workspace.")`.
     - **Sicherheits-Gegenprobe (`M-H4`):** `\\?\C:\outside\secret.txt` und `\\?\UNC\evil\share\secret.txt` müssen sowohl vor als auch nach dem Fix `ValueError("STATE-GUARD:")` werfen (kein Vacuous Pass, keine Lockerung der Confinement-Grenze).
   - Zusätzlich in `test_post_fs_allows_confined_paths_and_internal_symlinks` (`M-H5`): Ein echter Laufzeit-Fall mit **absolutem internem Symlink** (z. B. `Path("abs_alias.txt").symlink_to(Path("target.txt").resolve())`) prüft den Fix zusätzlich real auf Linux **und** später in der Windows-CI-Matrix.
2. **Test-Fixture-Defekt (`test_ebt_post_fs_confinement.py:50`) — lokale Absicherung + ehrliche Evidenzlücke:**
   - Lokal unter Linux lässt sich ein gezielter Vertrags-Check auf `_write_confined_workspace` ausführen (z. B. Spy/Monkeypatch auf `os.symlink`, der sicherstellt, dass alle relativen Zielpfade mit mehreren Segmenten kein hartkodiertes `"/"` als rohen `str` übergeben bzw. als `os.PathLike` / `os.sep`-normalisiert ankommen) — **oder** der Fix wird direkt als begründete Fixture-Korrektur im TGD-Vertrag dokumentiert und durch die reale Windows-CI-Ausführung endgültig verifiziert.

---

## 5. Evidenzlücken & Risiken (`[FAKT]` vs. `[HYPOTHESE]`)

- **Evidenzlücke 1 (Host-Plattform):** Der lokale Host ist Linux (`ubuntu`, Python `3.13.12`). Die reale Windows-NTFS-Reparse-Point-Auflösung (`CreateSymbolicLinkW` + `os.stat` auf `sub\back.txt`) sowie das reale Verhalten von `os.readlink()` auf Windows-`windows-2022`-Runnern (inkl. Step `8` `Run slow repository tests`, der in Run `48002644099` wegen Step-`7`-Abbruch übersprungen wurde) können erst nach Maintainer-Push im GitHub-Actions-Lauf endgültig bestätigt werden.
- **Evidenzlücke 2 (Gekürzter CI-`RunTrace`):** Pytest kürzt die Mitte von `RunTrace` (`are...rena: False, Host: True'}}})]`). Dass `"."` zusätzlich `{"missing": ["sub/back.txt"]}` enthielt, ist daher logisch aus `collect_topology` (`:345`) hergeleitet (`[HYPOTHESE]`), aber im gekürzten Log nicht wörtlich abgedruckt; der Fehlschlag an `"sub/back.txt"` selbst ist durch den exakten Wortlaut `...rena: False, Host: True'}}})]` und Ausschluss aller übrigen vier Schlüssel belegt.
- **Risiko (`[RISIKO]`):** Eine naive String-Normalisierung von `\\?\` darf keinesfalls `\\?\C:\..\outside` oder relative/unverankerte Pfade durchwinken — nach dem Entfernen von `\\?\` / `\\?\UNC\` muss die strikte Prüfung `is_absolute()` + `is_relative_to(root_resolved)` unverändert greifen, und die extrahierten `parts` müssen weiterhin die normale Segment-Schleife (`..`-Prüfung, Symlink-Tiefenlimit `_MAX_SYMLINK_DEPTH = 40`) durchlaufen.

---

## 6. Verifikationstabelle (ausgeführte Prüfschritte)

| Prüfschritt | Kommando | Ergebnis |
| :--- | :--- | :--- |
| Pre-Flight Git-Status & `HEAD` | `git status --short && git log -n 1 --oneline` | `HEAD = 9aa66ef9`; nur `docs/misc/runs/` untracked (`0` Klasse-3-Dateien) |
| CI-Log-Inspektion (`windows-2022`, Python `3.14` & `3.13`) | `./scripts/inspect_ci.py log --run 48002644099 --job 147261313671 --step 7 --grep "assert ok_result.evaluation is True" --context 20` (analog Job `147261313704`) | Exakter `AssertionError` an `test_ebt_post_fs_confinement.py:434` mit `...rena: False, Host: True'}}})]` in beiden Jobs bestätigt |
| Lokale Test-Baseline (`M-H1`..`M-H5`) | `.venv/bin/python -m pytest -v tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py` | **`33 passed in 2.96s`** (Linux, Python `3.13.12`) |
| `Path.symlink_to`-Inspektion | `.venv/bin/python -c "import inspect, pathlib; print(inspect.getsource(pathlib.Path.symlink_to))"` | Bestätigt unveränderte Weitergabe `os.symlink(target, self, target_is_directory)` |
| `PureWindowsPath` `\\?\`-Nachweis | `.venv/bin/python -c '... PureWindowsPath(r"\\?\C:\Users\runneradmin\AppData\Local\Temp\ws\target.txt").is_relative_to(PureWindowsPath(r"C:\Users\runneradmin\AppData\Local\Temp\ws")) ...'` | **`is_absolute() == True`**, **`is_relative_to(root) == False`** (`drive` `'\\\\?\\C:'` ≠ `'C:'`) |
| Querverweis `readlink` / Confinement in `src/` | `git grep -n "readlink\|is_junction\|_confine_fs_path\|validate_fs_key" src/` | `_relocation.py:49-56` enthält bereits `_readlink_target` mit `\\?\`-Bereinigung; `_ebt_evaluation.py:185` und `hydration.py:117` nicht |
| `DocFrame` Update (Idempotenz) | `.venv/bin/python -m qb_cubie docframe update docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md` (2×) | 1. Lauf: `Updated 1 file(s)`, 2. Lauf: **`Updated 0 file(s); all frames up to date.`** |
| `DocFrame` Check | `.venv/bin/python -m qb_cubie docframe check docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md --format text` | **`OK`** (Exit-Code `0`) |
| `DocEnsurance` Check | `.venv/bin/python -m qb_cubie docensurance check docs/misc/runs/WORKSPACE-004/ANALYSIS_2.md --format text` | **`OK`** (Exit-Code `0`) |
| Schreibgrenzen-Nachweis | `git status --short` | `src/ = 0`, `tests/ = 0`, produktive `docs/ = 0` |

---

## 7. Übergabe an Folge-Knoten (`NODE_HYPOTHESIS`)

Empfohlener nächster Knoten: **[`NODE_HYPOTHESIS`](../../../tgd/NODE_HYPOTHESIS.md)** für `RUN-004-2`.

Zu treffende Design-Entscheidungen in `HYPOTHESIS_2.md`:
1. **Zweifacher, klar getrennter Fix-Scope (`tests/` + `src/`):**
   - `tests/tests_core/tests_ebt/test_ebt_post_fs_confinement.py:50`: Plattformkorrektes `Path("..") / "target.txt"` für `Path("sub/back.txt").symlink_to(...)` (löst den unmittelbaren Windows-CI-Fehlschlag ohne Abschwächung von `M-H5`).
   - `src/qb_cubie/core/_ebt_evaluation.py:185-190` *(und symmetrisch `root_resolved` / `_resolve_confined_junction`)*: Windows-Extended-Length-Präfixe (`\\?\`, `\\?\UNC\`) vor `is_relative_to(root_resolved)` normalisieren (analog zu `src/qb_cubie/core/arenas/_relocation.py:49-56`).
2. **Spezifikation der RED-Verträge (deterministisch auf Linux):**
   - Unit-Test auf `_follow_confined_link` mit `PureWindowsPath`-Stubs für `\\?\C:\...` und `\\?\UNC\...` (sowohl interne Akzeptanz als auch Escape-Zurückweisung `M-H4`).
   - Erweiterung von `M-H5` um einen absoluten internen Symlink (`Path("abs_alias.txt").symlink_to(Path("target.txt").resolve())`) sowie Nachweis der plattformneutralen Fixture-Aufrufe.
3. **Abgrenzung:** `src/qb_cubie/core/arenas/hydration.py:117` bleibt explizit außerhalb von `RUN-004-2` (optional als separates Follow-up in `KNOWN_ISSUES.md` / Backlog erwägen).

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
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`ANALYSIS`) | ↤](./RUN-004-1_ANALYSIS.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Crash auf Windows (`HYPOTHESIS`) | ↤](./RUN-004-1_HYPOTHESIS.md)  
[↦ | RUN-004-1: Doku-Abgleich für `MyPy` Cross-Drive-Fix (`LIVING_DOCS`) | ↤](./RUN-004-1_LIVING_DOCS.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Fix (`PHASE_GREEN`) | ↤](./RUN-004-1_PHASE_GREEN.md)  
[↦ | RUN-004-1: `MyPy` Cross-Drive-Vertragstests (`PHASE_RED`) | ↤](./RUN-004-1_PHASE_RED.md)  
[↦ | RUN-004-2: `EBT` `post.fs`-Confinement & Windows-Symlink-/Pfad-Evaluation (`ANALYSIS`) | ↤](./RUN-004-2_ANALYSIS.md)  
[↦ | WORKSPACE-004 Status-Log | ↤](./STATUS.md)  

</div>
<!-- /qb:frame -->
