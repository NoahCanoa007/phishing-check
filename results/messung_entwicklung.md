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
