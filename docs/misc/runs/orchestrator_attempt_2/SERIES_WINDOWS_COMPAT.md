# SERIES: Windows-2022-Kompatibilität abschließen (`RUN-3a` .. `RUN-3e`)

- **Ablage:** `docs/misc/runs/orchestrator_attempt_2/`
- **Ausgangs-Commit (`HEAD`):** `67295ba8` (`docs(runs): add RUN-3 analysis for Windows-2022 compatibility`)
- **Modus:** Sequenziell im selben Working Tree *(jeder `RUN-3x` wird vor Start von `RUN-3(x+1)` vollständig abgeschlossen)*

## 1. Schnitt-Begründung (SRP / Schichten)
- `CI-Data-2` (`windows-2022` Python 3.13 & 3.14) zeigt fünf disjunkte Befund-Cluster über vier Subsysteme (`service_core`, `arenas`, `wheel`, `meta`-CI-Gate).
- Durch die Zerlegung in fünf fokussierte `Typ B`-Zyklen (`RUN-3a`..`RUN-3e`) bleibt jeder Diff minimal, Schreibgrenzen (`tests/` vs. `src/` vs. `docs/`) werden strikt geschützt und die abschließende `M12`-CI-Matrix-Synchronisierung (`RUN-3e`) erfolgt erst nach Behebung aller lokal verifizierbaren Schichten.

## 2. Zyklus-Fahrplan
| Run | Scope / Schicht | Abhängigkeit | Status |
| :--- | :--- | :--- | :--- |
| [`RUN-3a.md`](./RUN-3a.md) | Cluster 1: `InMemoryWorkspaceView._normalize_query()` (`service_core`) | Abschluss `NODE_ANALYSIS` (`67295ba8`) | `Abgeschlossen` (`f3aced5e`) |
| [`RUN-3b.md`](./RUN-3b.md) | Cluster 2: Symlink-Relokation & Win32-`\\?\`-Testvertrag (`arenas`) | Stabilisierter Abschluss von `RUN-3a` | `Abgeschlossen` (`3da114ab`) |
| [`RUN-3c.md`](./RUN-3c.md) | Cluster 3: Backslash-Escape-Test (`test_ebt_hydration_boundaries.py`) | Stabilisierter Abschluss von `RUN-3b` | `Abgeschlossen` (`34438d44`) |
| [`RUN-3d.md`](./RUN-3d.md) | Cluster 4: `Wheel / developer_agent` Diagnostik-Härtung (`reason` & `stderr.log`) | Stabilisierter Abschluss von `RUN-3c` | `Abgeschlossen` (`640e4674`) |
| [`RUN-3e.md`](./RUN-3e.md) | Cluster 5: `M12` 3-OS-Matrix, `.github/workflows/ci.yml`-Kommentare & `CI_PLATFORM_STATUS.md` | Stabilisierter Abschluss von `RUN-3d` | `Abgeschlossen` (`61e4c05b`, `ed35970f`) |

## 3. Gemeinsame Leitplanken
- **Klasse-2-Regel (`PM5`):** Wartende Folge-Runs (`RUN-3b.md`, ...) und `SERIES_WINDOWS_COMPAT.md` bleiben während `RUN-3a`..`RUN-3e` unversioniert und werden niemals in Teil-Commits aufgenommen (`git add <allowlist>`).
- **Triage & Out-of-Scope:** Vor jedem Zyklus `git status --short` gemäß [3-Klassen-Modell](../../../tgd/README.md#41-pre-flight-triage-des-arbeitsverzeichnisses-3-klassen-modell) prüfen. `BUG-004`, `BUG-010` (`KNOWN_ISSUES.md`) sowie die aktive `windows-2022`-Matrix in `.github/workflows/ci.yml` bleiben unangetastet.
