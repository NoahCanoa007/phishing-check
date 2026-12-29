# Marker-Messung: Beeinflusst [nicht sichtbar] im Betreff das Sprachmodell?

**Das ist nicht das Hauptergebnis.** Gemessen wurde an Mails der Entwicklungsmenge. Hier stehen nur Zahlen, keine Mailtexte und keine Zitate. Ablauf und Deutung wurden vorher festgelegt (`ENTSCHEIDUNGEN.md`, 2026-12-28, „Marker im Betreff“).

- **Datum:** 29.12.2026, nach dem Einfrieren (Commit `a4b1a87`)
- **Anfragen erstellt:** marker 16:42 Uhr, kontrolle 16:43 Uhr. **Abgeholt:** gegen 17:30 Uhr
- **Mails:** 21 echte Entwicklungsmails mit sichtbarem Betreff, keine weggelassen
- **Antworten:** je Lauf 21 von 21 in Ordnung, Kosten je 0,23 $
- **Verglichen mit:** prompt1
- **Lauf marker:** Im Betreff steht [nicht sichtbar], sonst ist alles gleich
- **Lauf kontrolle:** dieselben Mails mit unverändertem Betreff
- **Programm:** `src/marker.py`
- **Bei OpenAI gelöscht:** beide Läufe am 29.12.2026, 0 Dateien übrig

## Ergebnis

| Warnsignal | marker: neu | marker: weg | marker: weg (Beleg im Betreff) | kontrolle: neu | kontrolle: weg | kontrolle: weg (Beleg im Betreff) |
|---|---|---|---|---|---|---|
| 1 Zeitdruck | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 Drohung | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 Dateneingabe oder Login | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 Unpersönliche Anrede | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 Gewinn oder Belohnung | 0 | 0 | 0 | 0 | 0 | 0 |
| 6 Rechtschreibung oder Grammatik | 0 | 0 | 1 | 0 | 0 | 0 |
| **Zusammen** | **0** | **0** | **1** | **0** | **0** | **0** |

| | marker | kontrolle |
|---|---|---|
| **Hauptzahl (neu minus weg)** | **0** | **0** |
| Fehlalarme vorher | 0 | 0 |
| Fehlalarme nachher | 0 | 0 |

„neu“: Das Signal ist jetzt „vorhanden“ und war es bei prompt1 nicht. „weg“: Es ist nicht mehr „vorhanden“, obwohl der Beleg nicht nur im Betreff stand. Stand der Beleg nur im Betreff, ist das Wegfallen ohne Betreff zu erwarten. Deshalb wird es getrennt gezählt.

## Deutung (vorher festgelegt)

Die Hauptzahl ist 0 und nicht größer als im Kontrolllauf. Die Messung zeigt also keinen Einfluss, bei dem der Marker Meldungen auslöst. Das beweist aber nicht, dass es keinen gibt.

## Grenzen (vorher festgelegt)

- Es sind wenige Mails, fast alle legitim.
- Mit dem Betreff fallen auch echte Informationen weg.
- Die Antworten des Modells schwanken auch ohne Änderung. Im Kontrolllauf gab es bei diesen Zählungen keine Schwankung, es war aber nur ein Durchlauf.

Prompt, Regeln und Labels ändern sich durch das Ergebnis nicht.
