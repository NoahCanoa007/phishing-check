# Messungen der Regeln an der Entwicklungsmenge

Hier stehen nur Zahlen, keine Mailtexte. Die Werte dienen der Entwicklung der Regeln und sind nicht das Hauptergebnis. Das Hauptergebnis kommt aus der Testmenge.

## Erste Fassung (28.12.2026)

- **Nachrichten:** alle 50 Entwicklungsmails
- **Stand der Regeln:** Commit `aa12067` (letzte Änderung an `src/rules.py`)
- **Programm:** `src/messung.py`, von mir gestartet
- **Diese Werte bleiben stehen**, auch wenn die Regeln in Phase 2 verbessert werden.

| Warnsignal | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| 1 Zeitdruck | 11 | 3 | 4 | 32 | 0,79 | 0,73 | 0,76 |
| 2 Drohung | 2 | 0 | 15 | 33 | 1,00 | 0,12 | 0,21 |
| 3 Dateneingabe oder Login | 12 | 0 | 13 | 25 | 1,00 | 0,48 | 0,65 |
| 4 Unpersönliche Anrede | 20 | 0 | 1 | 29 | 1,00 | 0,95 | 0,98 |
| 5 Gewinn oder Belohnung | 2 | 0 | 4 | 44 | 1,00 | 0,33 | 0,50 |
| 6 Rechtschreibung oder Grammatik | 2 | 0 | 20 | 28 | 1,00 | 0,09 | 0,17 |

TP = richtig gemeldet, FP = Fehlalarm, FN = übersehen, TN = richtig nicht gemeldet. Die Regeln haben sich nie enthalten, die Abdeckung ist also bei allen Signalen 1,00.

## Zweite Messung: beide Fassungen im Vergleich (28.12.2026)

- **Nachrichten:** dieselben 50 Entwicklungsmails
- **Erste Fassung:** Commit `aa12067`
- **Neue Fassung:** Commit `c3da6eb` (nach der Verbesserungsrunde)
- **Programm:** `src/vergleich.py`, von mir gestartet
- **Labels:** beide Fassungen mit denselben Labels. Vor dieser Messung wurde N19 bei Drohung auf „nicht vorhanden“ geändert. Deshalb hat die erste Fassung bei Drohung jetzt F1 = 0,22 statt 0,21.
- **Regel für die Auswahl:** Es gilt die Fassung mit dem höheren F1-Wert. Bei Gleichstand bleibt die erste Fassung (vorher festgelegt).

| Warnsignal | Ergebnis | Es gilt |
|---|---|---|
| 1 Zeitdruck | neue Fassung besser | neue Fassung |
| 2 Drohung | neue Fassung besser | neue Fassung |
| 3 Dateneingabe oder Login | neue Fassung besser | neue Fassung |
| 4 Unpersönliche Anrede | Gleichstand | erste Fassung |
| 5 Gewinn oder Belohnung | Gleichstand | erste Fassung |
| 6 Rechtschreibung oder Grammatik | neue Fassung besser | neue Fassung |

**Erste Fassung (`aa12067`), mit den Labels nach der Änderung an N19**

| Warnsignal | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| 1 Zeitdruck | 11 | 3 | 4 | 32 | 0,79 | 0,73 | 0,76 |
| 2 Drohung | 2 | 0 | 14 | 34 | 1,00 | 0,12 | 0,22 |
| 3 Dateneingabe oder Login | 12 | 0 | 13 | 25 | 1,00 | 0,48 | 0,65 |
| 4 Unpersönliche Anrede | 20 | 0 | 1 | 29 | 1,00 | 0,95 | 0,98 |
| 5 Gewinn oder Belohnung | 2 | 0 | 4 | 44 | 1,00 | 0,33 | 0,50 |
| 6 Rechtschreibung oder Grammatik | 2 | 0 | 20 | 28 | 1,00 | 0,09 | 0,17 |

**Neue Fassung (`c3da6eb`)**

| Warnsignal | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| 1 Zeitdruck | 11 | 1 | 4 | 34 | 0,92 | 0,73 | 0,81 |
| 2 Drohung | 6 | 0 | 10 | 34 | 1,00 | 0,38 | 0,55 |
| 3 Dateneingabe oder Login | 14 | 0 | 11 | 25 | 1,00 | 0,56 | 0,72 |
| 4 Unpersönliche Anrede | 20 | 0 | 1 | 29 | 1,00 | 0,95 | 0,98 |
| 5 Gewinn oder Belohnung | 2 | 0 | 4 | 44 | 1,00 | 0,33 | 0,50 |
| 6 Rechtschreibung oder Grammatik | 4 | 0 | 18 | 28 | 1,00 | 0,18 | 0,31 |

Es gab keine Enthaltungen, die Abdeckung ist überall 1,00.

| Änderung durch die neue Fassung | Kennungen |
|---|---|
| Neu erkannt, Drohung | N02, N12, N16, V04B |
| Neu erkannt, Dateneingabe oder Login | N01, N14 |
| Neu erkannt, Rechtschreibung | K28, N16 |
| Weggefallene Fehlalarme, Zeitdruck | R06, N06 |
| Neue Fehlalarme | keine |
| Nicht mehr erkannt | keine |
