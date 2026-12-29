---
name: auswertung
description: Führt die Auswertung aus (Regel-Engine vs. Sprachmodell gegen meine Labels) und erstellt Tabellen mit Precision, Recall und F1 pro Warnsignal sowie die Beleg-Quote für die schriftliche Arbeit. Benutzen bei /auswertung.
---

# Auswertung

Beantwortet die Forschungsfrage: **Erkennt das Sprachmodell Warnsignale zuverlässiger als die Regeln, und belegt es seine Einschätzung mit echten Textstellen?**

## Voraussetzungen prüfen

1. Gibt es `src/evaluate.py`, `data/labels.csv` und die Ergebnisse beider Ansätze?
2. **Falls in `src/evaluate.py` noch etwas fehlt:** Du schreibst es nach meinem Auswertungsplan, mit Tests aus erfundenen Daten (`ENTSCHEIDUNGEN.md`, 2026-12-28).
   - Das gilt auch für das Zählen von TP/FP/FN und für Precision, Recall und F1.
   - Ich treffe die Entscheidungen und prüfe die Tests. Ist im Plan etwas offen, frag mich zuerst.
   - Erkläre mir den Code danach mit einem kleinen Beispiel.
3. Falls Daten fehlen: Sag mir genau, was fehlt, und brich ab.

## Ablauf

1. Auswertung ausführen (z. B. `python -m src.evaluate`).
2. **Plausibilität prüfen**, bevor du Ergebnisse zeigst:
   - Stimmt die Zahl der Nachrichten mit `labels.csv` überein?
   - Gibt es Warnsignale mit sehr wenigen Beispielen (< 5)? Dann markieren, weil das Ergebnis dort wenig aussagekräftig ist.
3. Ergebnis als Markdown in `results/auswertung_JJJJ-MM-TT.md` speichern.

## Ausgabe

**Tabelle 1: pro Warnsignal**

| Warnsignal | Anzahl (Labels) | Regeln P | Regeln R | Regeln F1 | Regeln Enthaltungen | Regeln Abdeckung | KI P | KI R | KI F1 | KI Enthaltungen | KI Abdeckung |
|---|---|---|---|---|---|---|---|---|---|---|---|

**Tabelle 2: Gesamt** für beide Ansätze: Durchschnitt über die Signale, je Kennzahl nur über Signale, bei denen beide Ansätze einen Wert haben. Ausgeschlossene Signale nennen (`ENTSCHEIDUNGEN.md`, 2026-12-28, Auswertungsplan).

**Tabelle 3: Belege des Sprachmodells**

| Kennzahl | Wert |
|---|---|
| Anteil wörtlich gefundener Zitate (von allen Meldungen „vorhanden“) | |
| Anteil nicht gefundener Zitate | |

Werte auf 2 Nachkommastellen, Prozent wo sinnvoll.

## Danach

- Fasse in **3–5 Sätzen** zusammen, was die Zahlen zeigen, ohne zu übertreiben. Nenne Grenzen (kleiner Datensatz, nur meine Labels, ein Modell).
- **Den Text für die schriftliche Arbeit schreibe ich selbst.** Du gibst nur Stichpunkte und Hinweise.
- Erinnere mich an `/ki-protokoll`.
