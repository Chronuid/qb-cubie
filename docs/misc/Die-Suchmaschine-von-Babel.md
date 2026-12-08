<!-- qb:frame id="CUBIE_DOC_FRAME_1" zone="head" banner="cubie-logo-written.png" -->
<div align="center">

# Die Suchmaschine von Babel: eine Metapher

![Cubie](../.assets/cubie-logo-written.png)

**Status: konzeptioneller Essay.** Cubie enthält weder eine Suchmaschine für Programme noch einen Codegenerator. Den implementierten Vertrag beschreibt die [Semantikreferenz](../core/GUIDE_Contract-Semantics.md).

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

Die Bibliothek von Babel ist ein Bild für die Vielzahl möglicher Texte. Übertragen auf Software kann man sich alle Zeichenketten `Σ*` vorstellen, darunter auch syntaktisch gültige Programme. Tests ähneln in dieser Metapher einer Anfrage: Sie formulieren Kriterien, anhand derer ein konkret vorgelegtes Programm geprüft werden kann.

Cubie enumeriert diese Zeichenketten nicht und berechnet keine Treffermenge. Es führt die angegebenen Targets für konkrete Eingänge aus oder übergibt Kriterien an einen Reviewer. Ein erfolgreicher Lauf dokumentiert nur das beobachtete Verhalten unter diesen Bedingungen.

## Eine Anfrage schärfen

Der Fall `2 → 4` passt sowohl zu einer Verdopplung als auch zur konstanten Rückgabe `4`. Ein getrennt geprüfter Fall `3 → 6` widerlegt die konstante Funktion. Auch danach können Programme beide Fälle erfüllen und bei anderen Eingaben falsch liegen. Zusätzliche Beispiele schließen bestimmte bekannte Fehler aus, erzwingen aber keine bestimmte Abstraktion.

Der frühere Ausdruck „orthogonale Datenpunkte“ war als Bild für vielfältige Beispiele gemeint. Ohne ein definiertes Merkmalsmodell und einen Nachweis unabhängiger Dimensionen liegt keine mathematische Orthogonalität vor. Randfälle und unterschiedliche Anforderungen sind die treffenderen Begriffe.

## Weitere Kriterien

Linter und Reviews können zusätzliche Anforderungen prüfen. Ihr Bestehen macht aus der beobachteten Auswahl keine Menge bewiesener Lösungen. Ein Review hängt vom verfügbaren Material und vom Reviewer ab; ein Linter von Regeln, Konfiguration und Analysegrenzen. Auch die Testdaten und der Prüfkern können Fehler enthalten.

Die Metapher motiviert sorgfältige Spezifikation. Sie verspricht keine vollständige Suche, universelle Korrektheit oder Garantie, dass fehlerhafter Code die Prüfungen nicht bestehen kann.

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
[↦ | Entwicklerdokumentation | ↤](../dev/README.md)  
[↦ | Core-Internals | ↤](../dev/core/README.md)  
[↦ | Feature-Drafts: Virtualisierung | ↤](../feature-drafts/virtualization/README.md)  

[↦ | Clean-Code Pragmatismus | ↤](./Clean-Code-Pragmatism.md)  
[↦ | Die Suchmaschine von Babel: eine Metapher | ↤](./Die-Suchmaschine-von-Babel.md)  
[↦ | Erweitertes Property-Based Testing: konzeptionelle Einordnung | ↤](./Erweitertes-PBT.md)  
[↦ | FP-OOP-Isomorphismus | ↤](./FP-OOP-Isomorphismus.md)  
[↦ | Lektionen aus der Testsuite-Reparatur (`RUN-001`) | ↤](./LESSONS_Test-Suite-Repair.md)  

</div>
<!-- /qb:frame -->
