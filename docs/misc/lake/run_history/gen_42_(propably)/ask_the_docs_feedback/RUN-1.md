# RUN-1: Vektor 1 — `RBT.tags` Typ-Harmonisierung mit `EBT.tags` (Voll-autonomer TGD-Zyklus)

- **Knoten-Kette:** `HYPOTHESIS` -> `PHASE_RED` -> `PHASE_GREEN` -> (`GREEN_AUDIT`) -> `LIVING_DOCS`
- **TGD-Übersicht:** [docs/tgd/README.md](../../../../../tgd/README.md)
- **Projekt-Profil:** [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md)
- **Run / Zyklus:** `ask_the_docs_feedback/RUN-1` *(Ablage: `docs/misc/runs/ask_the_docs_feedback/RUN-1.md`)*
- **Ausgangs-Commit (`HEAD`):** `a6fb1ab8`
- **Herkunft:** Orchestrator (nach Freigabe durch Nutzer auf Basis von [RUN-001.md](../RUN-001.md))

## 1. Ziel & Scope-Schranke
- **In-Scope:**
  - Harmonisierung des `tags`-Typs zwischen `EBT` und `RBT` (einheitlicher Typ bzw. zentraler Typ-Alias, z. B. für `Mapping[str, Any]` / `dict[str, Any]` und `Sequence[str]` / `list[str]` oder `None`) inklusive klarem `STATE-GUARD` gegen ungültige Typen.
  - Konsistente Verarbeitung und Darstellung der `tags` im `RBT`-Reporter (und ggf. `RBT`-Protokollen/Helpern, soweit direkt betroffen).
  - Dokumentations-Abgleich in `../../../../../core/GUIDE_Contract-Semantics.md`, `docs/core/GUIDE_RBT-Usage-Pattern.md` (sowie ggf. betroffenen Dev-Guides) in `NODE_LIVING_DOCS`.
- **Out-of-Scope:**
  - Änderung des Rückgabewerts von `RBT.run()` (`ReviewTrace`/`ReviewData`) oder `JsonReporter`-Erweiterung (separater Zyklus [`RUN-3.md`](RUN-3.md)).
  - Linter-Adapter, Built-in Meta-Gate-Regeln oder 2D-Suite-Layering-Doku (`RUN-2`, `RUN-4`, `RUN-5`).
- **API-/Stopp-Regel:** Keine ungeplanten Breaking Changes an bestehenden `EBT(tags=...)`- oder `RBT(tags=[...])`-Aufrufen; bei unerwarteten Klasse-3-Altlasten vorab stoppen.

## 2. Kontext-Delta
- In `ask-the-docs` (mit `qb-cubie` v0.1.4) werden strukturierte Tag-Dictionaries (`dict[str, Any]`) einheitlich über `EBT` und `RBT` eingesetzt.
- `RBT.tags` ist aktuell enger typisiert (`list[str] | None`), sodass PyCharm und `MyPy` an jedem `RBT`-Aufruf mit strukturierter Tag-Taxonomie Typfehler melden (`Expected type 'list[str] | None', got 'dict[...]'`).

## 3. Orchestrierungs- & Git-Regeln
- **Kontext-Reset:** Jeder Knotenwechsel startet in einem frischen Subagenten-Kontext.
- **Zwischen-Commits:** Jeder abgeschlossene Knoten endet mit einem lokalen Commit nach Schreibgrenzen-Check (`kein git push`); niemals `../../../../runs`-Dateien mitcommitten (Klasse 1/2).
- **Freigabe:** `EMPFEHLUNGEN: ALLE` für standardmäßig markierte `HYPOTHESIS`-Empfehlungen.
- **Abschluss-Hygiene:** Bei `GREEN_AUDIT (RESOLVED)` nach grünem `LIVING_DOCS` gemäß `E5a` archivieren; `RUN-1_SUMMARY.md` im Lauf-Ordner ablegen.

## 4. Relevante Referenzen

### Pflicht-Eingaben (`Must-Read`)
- [DEV-GUIDE_TGD-Workflow.md](../../../../../dev/DEV-GUIDE_TGD-Workflow.md) — Knoten-Matrix, Gates & `E5a`
- [RUN-001.md](../RUN-001.md) — Ursprungsbefund (Abschnitt 2, Vektor 1)
- [rbt.py](../../../../../../src/qb_cubie/core/rbt.py) — aktueller `RBT`-Vertrag & `tags`-Typisierung
- [ebt.py](../../../../../../src/qb_cubie/core/ebt.py) — Referenz-Typisierung und `tags`-Verarbeitung in `EBT`
- [reporter.py](../../../../../../src/qb_cubie/core/reporter.py) — `RBT`-/`EBT`-Reporter-Verarbeitung

### Nur bei Bedarf (`On-Demand`)
- [docs/tgd/README.md](../../../../../tgd/README.md) — TGD-Invarianten & 3-Klassen-Triage
- [protocols.py](../../../../../../src/qb_cubie/core/protocols.py) — zentrale Typ-Protokolle / Aliase
- [test_rbt_reporter.py](../../../../../../tests/tests_core/test_rbt_reporter.py) — bestehende RBT-Reporter-Tests
- [test_ebt_typing.py](../../../../../../tests/tests_core/tests_ebt/test_ebt_typing.py) — bestehende EBT-Typing-Tests
- [GUIDE_Contract-Semantics.md](../../../../../core/GUIDE_Contract-Semantics.md) — erst in `LIVING_DOCS` prüfen
- [GUIDE_RBT-Usage-Pattern.md](../../../../../core/GUIDE_RBT-Usage-Pattern.md) — erst in `LIVING_DOCS` prüfen
