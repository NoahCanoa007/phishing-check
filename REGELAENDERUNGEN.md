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
| 2026-12-23 | 1 Zeitdruck | Sieben feste Wendungen für kurze Fristen ergänzt: „noch heute“, „bis morgen“, „bis heute Abend“, „spätestens heute“, „spätestens morgen“, „im Laufe des heutigen Tages“ und „im Laufe des morgigen Tages“. „Bis Mitternacht“ und „heute noch“ wurden bewusst weggelassen, um Fehlalarme zu vermeiden. | Codebuch („noch heute“, „bis morgen“) und eigene Entscheidung (die fünf weiteren Wendungen beschreiben ebenfalls Fristen von höchstens 48 Stunden) |
| 2026-12-25 | 1 Zeitdruck | Treffer mit „nicht“ direkt davor wird übersprungen und danach weitergesucht. Mehrere Leerzeichen und Zeilenumbrüche nach „nicht“ werden ebenfalls berücksichtigt. | Codebuch (Verneinung) und eigene Entscheidung, weil Leerzeichen und Zeilenumbrüche die Bedeutung der Verneinung nicht verändern. |
| 2026-12-25 | 1 Zeitdruck | „dringend“ wird übersprungen, wenn „empfehle“, „empfehlen“ oder „empfiehlt“ direkt davor steht; danach wird weitergesucht. Gilt nur für „dringend“. Noch offen: Wörter dazwischen („empfehlen Ihnen dringend“) und „dringend empfehlen“. | Codebuch („dringend empfehlen“); nur für „dringend“: eigene Entscheidung, weil „dringend“ hier die Empfehlung verstärkt, während „sofort“ einen konkreten zeitlichen Handlungsdruck ausdrückt. |
| 2026-12-26 | 1 Zeitdruck | „dringend“ wird auch übersprungen, wenn zwischen „empfehle“, „empfehlen“ oder „empfiehlt“ und „dringend“ höchstens zwei Wörter aus der Liste „ihnen“, „dir“, „euch“, „wir“, „ich“ stehen. Noch offen: „dringend empfehlen“. | Codebuch („dringend empfehlen“); feste Liste: eigene Entscheidung, weil sie die Regel nachvollziehbarer macht und das Risiko verringert, echten Zeitdruck zu übersehen. |
| 2026-12-26 | 1 Zeitdruck | „dringend“ wird auch übersprungen, wenn direkt dahinter „empfehlen“, „empfohlen“ oder „zu empfehlen“ steht; danach wird weitergesucht. | Codebuch („dringend empfehlen“); Auswahl der drei Formen: eigene Entscheidung, weil „dringend“ hier die Stärke der Empfehlung ausdrückt und keine zeitliche Eile voraussetzt. |