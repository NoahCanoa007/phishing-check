# Auswertung von prompt1 an der Entwicklungsmenge

**Das ist nicht das Hauptergebnis.** Die Werte stammen aus der Entwicklungsmenge, an der Codebuch und Regeln entwickelt wurden. Das Hauptergebnis kommt aus der Testmenge. Hier stehen nur Zahlen und Kennungen, keine Mailtexte und keine Zitate.

**Die Werte bis zum Abschnitt „Grenzen“ gelten vor der Prüfung der fünf Abweichungen** (unten). Sie bleiben stehen. Danach habe ich zwei Labels geändert, die neuen Werte stehen im letzten Abschnitt.

- **Datum:** 29.12.2026, nach 12:11 Uhr von mir gestartet (nach meinen Festlegungen für die Prompt-Runde, `ENTSCHEIDUNGEN.md`, Commit `736399b`)
- **Nachrichten:** alle 50 Entwicklungsmails, einschließlich der selbst geschriebenen
- **Prompt:** prompt1, Commit `c897d68`, gesendet am 29.12.2026 um 11:43 Uhr
- **Modell:** `gpt-6.2-sol`, Denkaufwand mittel, ein Durchlauf
- **Regeln:** Commit `0b828de` (letzte Änderung an `src/rules.py`)
- **Programm:** `src/prompttest.py`, Commit `fdd66ea`

## Ergebnis je Warnsignal

| Warnsignal | Verfahren | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| 1 Zeitdruck | Modell | 15 | 0 | 0 | 35 | 1,00 | 1,00 | 1,00 |
| | Regeln | 11 | 1 | 4 | 34 | 0,92 | 0,73 | 0,81 |
| 2 Drohung | Modell | 16 | 3 | 0 | 31 | 0,84 | 1,00 | 0,91 |
| | Regeln | 6 | 0 | 10 | 34 | 1,00 | 0,38 | 0,55 |
| 3 Dateneingabe oder Login | Modell | 25 | 0 | 0 | 25 | 1,00 | 1,00 | 1,00 |
| | Regeln | 14 | 0 | 11 | 25 | 1,00 | 0,56 | 0,72 |
| 4 Unpersönliche Anrede | Modell | 21 | 0 | 0 | 29 | 1,00 | 1,00 | 1,00 |
| | Regeln | 20 | 0 | 1 | 29 | 1,00 | 0,95 | 0,98 |
| 5 Gewinn oder Belohnung | Modell | 6 | 0 | 0 | 44 | 1,00 | 1,00 | 1,00 |
| | Regeln | 2 | 0 | 4 | 44 | 1,00 | 0,33 | 0,50 |
| 6 Rechtschreibung oder Grammatik | Modell | 22 | 2 | 0 | 26 | 0,92 | 1,00 | 0,96 |
| | Regeln | 4 | 0 | 18 | 28 | 1,00 | 0,18 | 0,31 |

**Mittlerer F1-Wert über alle sechs Signale:** Modell 0,98, Regeln 0,64.

TP = richtig gemeldet, FP = Fehlalarm, FN = übersehen, TN = richtig nicht gemeldet. Beide Verfahren haben sich nie enthalten, die Abdeckung ist überall 1,00. Kein Label ist „nicht beurteilbar“. Precision und Recall stehen nicht in der Ausgabe des Programms, sie sind aus TP, FP und FN berechnet.

## Wo das Modell anders entscheidet als mein Label

| Warnsignal | Art | Kennungen |
|---|---|---|
| 2 Drohung | Fehlalarm | K31, N06, N07 |
| 6 Rechtschreibung oder Grammatik | Fehlalarm | N11, N17 |

Bei den anderen vier Signalen gibt es keine Abweichung. Das Modell hat kein vorhandenes Signal übersehen.

## Belege und Probleme

- **Belege des Modells:** 110 von 110 Zitaten wörtlich gefunden, keine Meldung ohne Beleg. Geprüft ist nur, ob das Zitat wörtlich vorkommt, nicht ob es inhaltlich passt.
- **Antworten:** 50 von 50 gültig. Keine Verweigerung, kein Formatfehler, kein Ausfall.
- **Längste Antwort:** 460 Tokens, das Nachdenken des Modells eingeschlossen
- **Kosten:** 0,54 US-Dollar

## Grenzen

- Codebuch und Regeln wurden mit diesen Nachrichten entwickelt. Der Prompt enthält das Codebuch. Bei unbekannten Nachrichten können beide Verfahren schlechter abschneiden.
- Es ist nur ein Durchlauf, die Antworten des Modells können schwanken.
- Manche Signale kommen selten vor, Gewinn oder Belohnung nur sechsmal.
- Die Labels stammen nur von mir.

## Zweite Auswertung nach zwei Label-Änderungen (29.12.2026)

Dieselben Antworten von prompt1, es wurde nichts neu gesendet. Auch das ist die **Entwicklungsmenge und nicht das Hauptergebnis**.

- **Geändert:** N06 und K31, beide Drohung, von „nicht vorhanden“ zu „vorhanden“ (Gründe: `ENTSCHEIDUNGEN.md`, 2026-12-29)
- **Geprüft wurden nur die fünf Fälle, in denen Modell und Label abwichen.** Beide Änderungen stimmen mit dem Modell überein. Sie verbessern den Wert des Modells und verschlechtern den der Regeln.
- **Regeln, Prompt und Programm:** unverändert

| Warnsignal | Verfahren | TP | FP | FN | TN | Precision | Recall | F1 | F1 vorher |
|---|---|---|---|---|---|---|---|---|---|
| 2 Drohung | Modell | 18 | 1 | 0 | 31 | 0,95 | 1,00 | 0,97 | 0,91 |
| | Regeln | 6 | 0 | 12 | 32 | 1,00 | 0,33 | 0,50 | 0,55 |

Bei den anderen fünf Signalen sind alle Werte gleich geblieben.

| Mittlerer F1-Wert | vorher | nachher |
|---|---|---|
| Modell | 0,98 | 0,99 |
| Regeln | 0,64 | 0,64 |

**Verbleibende Abweichungen:** N07 (Drohung), N11 und N17 (Rechtschreibung), alle drei Fehlalarme des Modells. Belege (110 von 110), Enthaltungen (keine) und Probleme (keine) sind unverändert.
