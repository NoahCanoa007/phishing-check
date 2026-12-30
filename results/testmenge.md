# Hauptergebnis: Regeln und Sprachmodell an der Testmenge

**Das ist das Hauptergebnis.** Es zählen der erste Durchlauf (test1) und die 40 echten Nachrichten. Hier stehen nur Zahlen und Kennungen, keine Mailtexte und keine Zitate.

- **Ausgewertet:** 30.12.2026 um 14:55 Uhr, 50 von 50 Nachrichten, 0 nicht freigegeben
- **Modell:** `gpt-6.2-sol`, Denkaufwand mittel, prompt1
- **Eingefrorener Stand:** Commit `a4b1a87` (Markierung `eingefroren`)
- **Prüfsummen der Testmenge:** `results/testmenge_pruefsummen.json`
- **Programm:** `src/testlauf.py`
- **Bei OpenAI gelöscht:** alle drei Durchläufe am 30.12.2026, 0 Dateien übrig

| Durchlauf | Datum | Antworten in Ordnung | Kosten |
|---|---|---|---|
| test1 (Hauptergebnis) | 30.12.2026 | 50 von 50 | 0,53 $ |
| test2 | 30.12.2026 | 50 von 50 | 0,08 $ |
| test3 | 30.12.2026 | 50 von 50 | 0,53 $ |

**Abkürzungen:** Enth. = Enthaltungen, n. b. = mein Label „nicht beurteilbar“, Prec. = Precision, Abd. = Abdeckung, N/A = nicht berechenbar (das Verfahren hat das Signal nie gemeldet)

## Hauptergebnis: echte Nachrichten (40 Nachrichten)

### Regeln

| Warnsignal | TP | FP | FN | TN | Enth. | n. b. | Prec. | Recall | F1 | Abd. |
|---|---|---|---|---|---|---|---|---|---|---|
| Zeitdruck | 9 | 0 | 1 | 30 | 0 | 0 | 1,00 | 0,90 | 0,95 | 1,00 |
| Drohung | 5 | 0 | 11 | 24 | 0 | 0 | 1,00 | 0,31 | 0,48 | 1,00 |
| Dateneingabe/Login | 9 | 0 | 9 | 22 | 0 | 0 | 1,00 | 0,50 | 0,67 | 1,00 |
| Anrede | 15 | 0 | 0 | 25 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Gewinn | 0 | 0 | 2 | 38 | 0 | 0 | N/A | 0,00 | 0,00 | 1,00 |
| Rechtschreibung | 0 | 0 | 16 | 24 | 0 | 0 | N/A | 0,00 | 0,00 | 1,00 |

### Sprachmodell

| Warnsignal | TP | FP | FN | TN | Enth. | n. b. | Prec. | Recall | F1 | Abd. |
|---|---|---|---|---|---|---|---|---|---|---|
| Zeitdruck | 10 | 0 | 0 | 30 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Drohung | 16 | 1 | 0 | 23 | 0 | 0 | 0,94 | 1,00 | 0,97 | 1,00 |
| Dateneingabe/Login | 17 | 0 | 1 | 21 | 1 | 0 | 1,00 | 0,94 | 0,97 | 0,97 |
| Anrede | 15 | 0 | 0 | 25 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Gewinn | 2 | 0 | 0 | 38 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Rechtschreibung | 16 | 5 | 0 | 19 | 0 | 0 | 0,76 | 1,00 | 0,86 | 1,00 |

### Mittelwert über die Signale

| Kennzahl | Regeln | Modell | nicht dabei |
|---|---|---|---|
| Prec. | 1,00 | 0,99 | Gewinn, Rechtschreibung |
| Recall | 0,45 | 0,99 | keins |
| **F1** | **0,52** | **0,97** | keins |

**Beachten:** Gewinn kam in den 40 echten Nachrichten nur zweimal vor.

## Zusätzlich ohne K10, K16, K17, K19 und K35 (35 Nachrichten)

### Regeln

| Warnsignal | TP | FP | FN | TN | Enth. | n. b. | Prec. | Recall | F1 | Abd. |
|---|---|---|---|---|---|---|---|---|---|---|
| Zeitdruck | 7 | 0 | 1 | 27 | 0 | 0 | 1,00 | 0,88 | 0,93 | 1,00 |
| Drohung | 5 | 0 | 11 | 19 | 0 | 0 | 1,00 | 0,31 | 0,48 | 1,00 |
| Dateneingabe/Login | 8 | 0 | 9 | 18 | 0 | 0 | 1,00 | 0,47 | 0,64 | 1,00 |
| Anrede | 14 | 0 | 0 | 21 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Gewinn | 0 | 0 | 2 | 33 | 0 | 0 | N/A | 0,00 | 0,00 | 1,00 |
| Rechtschreibung | 0 | 0 | 14 | 21 | 0 | 0 | N/A | 0,00 | 0,00 | 1,00 |

### Sprachmodell

| Warnsignal | TP | FP | FN | TN | Enth. | n. b. | Prec. | Recall | F1 | Abd. |
|---|---|---|---|---|---|---|---|---|---|---|
| Zeitdruck | 8 | 0 | 0 | 27 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Drohung | 16 | 1 | 0 | 18 | 0 | 0 | 0,94 | 1,00 | 0,97 | 1,00 |
| Dateneingabe/Login | 16 | 0 | 1 | 17 | 1 | 0 | 1,00 | 0,94 | 0,97 | 0,97 |
| Anrede | 14 | 0 | 0 | 21 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Gewinn | 2 | 0 | 0 | 33 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,00 |
| Rechtschreibung | 14 | 5 | 0 | 16 | 0 | 0 | 0,74 | 1,00 | 0,85 | 1,00 |

### Mittelwert über die Signale

| Kennzahl | Regeln | Modell | nicht dabei |
|---|---|---|---|
| Prec. | 1,00 | 0,99 | Gewinn, Rechtschreibung |
| Recall | 0,44 | 0,99 | keins |
| **F1** | **0,51** | **0,96** | keins |

## Vergleichspaare (5)

| Paar | Zielsignal | Regeln | Modell |
|---|---|---|---|
| V02 | Zeitdruck | erkannt | erkannt |
| V03 | Drohung | nicht erkannt | erkannt |
| V05 | Dateneingabe/Login | erkannt | erkannt |
| V06 | Anrede | erkannt | erkannt |
| V09 | Gewinn | nicht erkannt | erkannt |
| **Erkannt** | | **3** | **5** |

## Belege (alle Meldungen „vorhanden“)

| Verfahren | wörtlich gefundene Zitate | ohne Beleg |
|---|---|---|
| Regeln | 41 von 41 | 0 |
| Modell | 87 von 87 | 0 |

Geprüft wird nur, ob das Zitat wörtlich in der Nachricht steht, nicht ob es inhaltlich passt.

## Schwankung über 3 Durchläufe (40 echte Nachrichten)

„gleich“: Anzahl der Nachrichten, bei denen das Modell in allen drei Durchläufen dasselbe Label vergeben hat.

| Warnsignal | gleich | F1 test1 | F1 test2 | F1 test3 |
|---|---|---|---|---|
| Zeitdruck | 40 | 1,00 | 1,00 | 1,00 |
| Drohung | 39 | 0,97 | 0,97 | 1,00 |
| Dateneingabe/Login | 38 | 0,97 | 0,97 | 1,00 |
| Anrede | 39 | 1,00 | 1,00 | 0,97 |
| Gewinn | 40 | 1,00 | 1,00 | 1,00 |
| Rechtschreibung | 36 | 0,86 | 0,84 | 0,91 |

## Probleme in test1, test2 und test3 (je 50 Nachrichten)

| Verweigerung | Formatfehler | Ausfall | Enthaltung dadurch |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
