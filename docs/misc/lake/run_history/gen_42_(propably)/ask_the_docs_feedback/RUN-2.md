# RUN-2: Vektor 3 — Linter-Ergonomie für `../../../../../../tests`-Scopes & IDE-Parität (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `ANALYSIS` (optional) -> `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `ask_the_docs_feedback/RUN-2` *(Ablage: `docs/misc/runs/ask_the_docs_feedback/RUN-2.md`)*
- **Ausgangs-Commit (`HEAD`):** `659341b3` *(stabilisierter Abschluss von [`RUN-1.md`](RUN-1.md))*
- **Herkunft:** Orchestrator (Zerlegung aus [RUN-001.md](../RUN-001.md), Vektor 3)

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  - `MyPy`-Adapter konfigurierbar erweitern (`extra_args` / `strict` / `warn_unreachable` / `check_untyped_defs` analog zu `Pylint`).
  - `AstLinter`-Exclude-Schutz trotz `../../../../../../pyproject.toml` (z. B. `keep_default_excludes: bool = True`), damit `__pycache__` und `.venv` nicht stillschweigend mitgescannt werden.
  - Entscheidung und ggf. Umsetzung eines optionalen `Ruff`-Adapters bzw. schlanker Built-in-`CstRule`s in `HYPOTHESIS` sauber abwägen.
- **Out-of-Scope:**
  - `RBT`-Rückgabewert & `JsonReporter` (`RUN-3`), Built-in Meta-Gate-Regeln (`RUN-4`), 2D-Suite-Layering-Doku (`RUN-5`).
- **API-/Stopp-Regel:** Bestehende `MyPy()`- und `AstLinter(...)`-Aufrufe bleiben voll rückwärtskompatibel.

## 2. Kontext-Delta
- Aus [RUN-001.md](../RUN-001.md) (Vektor 3): Lücke zwischen PyCharm-Inspektionen in `../../../../../../tests` (unreachable code, ungenutzte Imports, redundante Klammern) und `AstLinter(MyPy())`/`Pylint()`; zudem Gefahr übersprungener `DEFAULT_EXCLUDES` bei vorhandener `pyproject.toml`.

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Frischer Subagent pro Knoten; lokale Zwischen-Commits (`kein git push`); niemals `docs/misc/runs/*` mitcommitten.
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für standardmäßig markierte `HYPOTHESIS`-Empfehlungen (vom Nutzer freigegeben).
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; `RUN-2_SUMMARY.md` im Lauf-Ordner ablegen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix & Gates
- [RUN-001.md](../RUN-001.md) — Vektor 3
- [linter.py](../../../../../../src/qb_cubie/core/linter.py) — `AstLinter`, `CstLinter`, `DEFAULT_EXCLUDES`
- [mypy.py](../../../../../../src/qb_cubie/core/linters/mypy.py) — `MyPy`-Adapter
- [pylint.py](../../../../../../src/qb_cubie/core/linters/pylint.py) — Referenz-Adapter `Pylint`

### Nur bei Bedarf (`On-Demand`)
- [GUIDE_Linter.md](../../../../../core/GUIDE_Linter.md) — Anwender-Handbuch
- [DEV-GUIDE_2-5_Linter.md](../../../../../dev/core/DEV-GUIDE_2-5_Linter.md) — Entwickler-Doku
