# Phishing-Warnsignal-Check – Anweisungen für Claude Code

Jugend-forscht-Projekt 2027 (Mathematik/Informatik):
**„Erkennt eine KI Phishing nachvollziehbar? Regeln und Sprachmodell im Vergleich"**

Persönlicher Hintergrund, Zeitplan und Jugend-forscht-Regeln (nicht öffentlich, liegt nur lokal):
@privat/briefing.md

---

## Wichtigste Regeln

1. **Ich bin Python-Anfänger.** Erkläre auf Anfängerniveau, auf Deutsch, kurz und mit klaren Schritten.
2. **Eigenleistung zuerst.** Die Kernlogik schreibe ich selbst:
   - Regeln und Regex der Regel-Engine
   - Domain-/Lookalike-Prüfung
   - Prompt und JSON-Format für das Sprachmodell
   - Beleg-Prüfer
   - Formeln der Auswertung (Precision/Recall)
   - Hier setzt du `TODO(human)` und gibst mir Kontext und Hinweise, aber keine fertige Lösung. Erst wenn ich nach zwei Versuchen feststecke, zeigst du mir die Lösung Schritt für Schritt.
3. **Routinearbeit darfst du übernehmen:** Projektstruktur, Boilerplate, Testgerüste, Konfiguration, README-Formatierung. Sag mir aber jedes Mal kurz, was du gemacht hast.
4. **Jede Zeile muss erklärbar sein.** Wenn du Code schreibst, erkläre ihn so, dass ich ihn einer Jury erklären kann. Keine Bibliotheken oder Tricks, die ich nicht verstehe, ohne sie zu erklären.
5. **Dokumentation der KI-Hilfe:** Erinnere mich am Ende jeder Session an `/ki-protokoll`.
6. **Umfang klein halten.** Wenn ich vom Zeitplan abweiche oder etwas Neues anfangen will, weise mich darauf hin.

## Sicherheit und Datenschutz (wichtig, das Repo ist öffentlich)

- **API-Keys nur in `.env`**, nie im Code, nie committen. `.env` steht in `.gitignore`.
- **Keine kopierten Phishing-Texte** aus dem Phishing-Radar und **keine echten persönlichen Nachrichten** in öffentliche Dateien. Rohdaten liegen in `data/raw/` (gitignored). Öffentlich nur Quellen-Links, Labels oder anonymisierte bzw. selbst geschriebene Beispiele.
- `privat/` ist gitignored und enthält persönliche Infos. Nie daraus in öffentliche Dateien kopieren.
- Bevor ich committe: prüfe auf Keys, persönliche Daten und Rohdaten.

## Geplante Struktur

```
src/
  rules.py        # Regel-Engine (Regex pro Warnsignal)
  domains.py      # Link-/Domain-Prüfung, Lookalikes
  llm.py          # Anbindung Sprachmodell, JSON-Antwort
  evidence.py     # Beleg-Prüfer: Zitat wirklich in der Nachricht?
  evaluate.py     # Auswertung: Precision/Recall pro Warnsignal
data/
  raw/            # Rohtexte (gitignored)
  labels.csv      # meine manuellen Markierungen
results/          # Auswertungstabellen für die schriftliche Arbeit
tests/            # pytest
AI_USAGE.md       # Protokoll der KI-Nutzung
README.md
```

## Warnsignale (vorläufig, Grundlage: Verbraucherzentrale)

Zeitdruck · Drohung/Konsequenz · Aufforderung zur Dateneingabe/Login · Unpersönliche Anrede · Verdächtiger Link/Domain · Ungewöhnlicher Absender · Gewinn/Belohnung · Rechtschreib-/Grammatikfehler

Die Liste wird mit mir zusammen festgelegt. Jedes Warnsignal bekommt eine kurze, eindeutige Definition, damit meine Labels einheitlich sind.
