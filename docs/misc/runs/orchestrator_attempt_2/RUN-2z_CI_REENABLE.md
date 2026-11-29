# RUN-2z: Re-Enablement `windows-2022` in GitHub Actions (Wartendes Folge-Ticket / Klasse 2)

- **Status:** `Wartend (Klasse 2)` — erst nach menschlichem Review, `git push` und realem `windows-2022`-CI-Lauf auszuführen.
- **Abhängigkeit:** Stabilisierter Abschluss von `RUN-2a`, `RUN-2b` und `RUN-2c`.

## 1. Ziel (nach menschlichem Review / `git push`)
1. `windows-2022` in `.github/workflows/ci.yml` für die Jobs `wheel` und `tests` wieder aktivieren (`os: [ubuntu-24.04, macos-15, windows-2022]`).
2. Den `windows-2022`-Lauf auf GitHub Actions beobachten:
   - Falls `Wheel / windows-2022` weiterhin an `test_installed_two_plus_five_study_preserves_all_attempts_and_external_evidence` scheitert, liefert die in `RUN-2c` gehärtete Diagnostik erstmals `stage`, `status` und `error` für ein gezieltes Folge-Ticket.
3. Nach grünem `windows-2022`-CI-Lauf `CI_PLATFORM_STATUS.md` per `NODE_LIVING_DOCS` auf **Tier 1 (Aktiv)** aktualisieren (inkl. `test_ci_workflow_docs_gate.py`).
