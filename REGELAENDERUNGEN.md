# Regeländerungen – Regel-Engine

Hier halte ich jede Änderung an den Regeln der Regel-Engine fest (z. B. ein neues Listenwort oder ein neues Muster), mit Datum und Anlass. So lässt sich nachvollziehen, welche Anpassungen während der Entwicklung entstanden sind.

**Regeln für diese Liste:**
- Als Anlass steht nur „Codebuch“, die Kennung einer Nachricht aus der **Entwicklungsmenge** (z. B. R01, N05 oder ein Entwicklungspaar) oder „eigene Entscheidung“ mit kurzer Begründung. Keine Textausschnitte aus Nachrichten. (ergänzt am 2026-12-23)
- Nachrichten aus der Testmenge sind nie ein Anlass (CLAUDE.md, Regel 7).
- Jede Änderung wird eingetragen, bevor sie committet wird.

| Datum | Signal | Änderung | Anlass |
|---|---|---|---|
| 2026-12-18 | 1 Zeitdruck | Listenwörter „sofort“, „umgehend“, „unverzüglich“, „dringend“, „letzte Chance“, „letzte Erinnerung“ aus dem Codebuch übernommen (Zwischenstand) | Codebuch |
| 2026-12-23 | 1 Zeitdruck | „umgehend“, „unverzüglich“ und „dringend“ werden zusätzlich mit den Endungen -e, -en, -er, -es und -em erkannt. Bei „sofort“ werden auch „sofortige“ und die entsprechenden Beugungsformen berücksichtigt, da die Bedeutung gleich bleibt. | Codebuch; „sofortige“: eigene Entscheidung (gleiche Bedeutung) |