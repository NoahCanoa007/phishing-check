# Erkennt eine KI Phishing nachvollziehbar?

**Regeln und Sprachmodell im Vergleich** – Projekt für Jugend forscht 2027 (Fachgebiet Mathematik/Informatik)

## Forschungsfrage

Erkennt ein KI-Sprachmodell Phishing-Warnsignale zuverlässiger als feste Regeln – und kann es seine Einschätzung mit echten Textstellen aus der Nachricht belegen?

## Idee

Phishing-Nachrichten werden immer schwerer zu erkennen, auch weil Betrüger selbst KI einsetzen. Dieses Projekt vergleicht zwei Ansätze an denselben Nachrichten:

1. **Regel-Engine:** feste Regeln (reguläre Ausdrücke und Wortlisten) für einzelne Warnsignale.
2. **Sprachmodell:** Ein KI-Modell bewertet dieselben Nachrichten und muss zu jedem erkannten Warnsignal eine **wörtliche Textstelle** als Beleg nennen.

Ein **Beleg-Prüfer** kontrolliert danach, ob diese Textstelle wirklich in der Nachricht steht oder vom Modell erfunden wurde. Am Ende wird pro Warnsignal ausgewertet, wie oft beide Ansätze richtig liegen, etwas übersehen oder fälschlich anschlagen (Precision und Recall).

## Warnsignale

Grundlage ist ein eigenes Codebuch ([`WARNSIGNALE.md`](WARNSIGNALE.md)). Es gilt gleichermaßen für die manuellen Labels, die Regel-Engine und den Prompt des Sprachmodells.

| Im Textvergleich | Getrennt geprüft |
|---|---|
| Zeitdruck · Drohung oder negative Konsequenzen · Aufforderung zur Dateneingabe oder zum Login · Unpersönliche Anrede · Gewinn- oder Belohnungsversprechen · Rechtschreib- oder Grammatikfehler | Verdächtiger Link/Domain · Ungewöhnlicher Absender |

## Methodik in Kürze

- **Daten:** Phishing-Nachrichten aus dem Phishing-Radar der Verbraucherzentrale, echte Vergleichsnachrichten aus einem eigenen Postfach und selbst geschriebene Vergleichspaare, die sich nur in einem Warnsignal unterscheiden.
- **Entwicklung und Test getrennt:** Die Aufteilung wird vor der Arbeit mit der Testmenge festgelegt. Bereits bekannte Nachrichten gehören nur zur Entwicklung. Testnachrichten werden nicht genutzt, um Regeln oder Prompts anzupassen.
- **Einheitliche Eingabe:** Beide Ansätze bekommen nur Betreff und Nachrichtentext, anonymisiert nach denselben Regeln.
- Alle Entscheidungen mit Datum und Begründung stehen in [`ENTSCHEIDUNGEN.md`](ENTSCHEIDUNGEN.md).

## Stand (Dezember 2026)

| Baustein | Stand |
|---|---|
| Methodik, Codebuch für 6 Warnsignale | ✅ fertig |
| Beleg-Prüfer (`src/evidence.py`) mit Tests | ✅ fertig |
| Datensatz (Auswahl, Anonymisierung, Labels) | 🔄 in Arbeit (Entwicklungsmenge gelabelt, Testmenge noch ungeöffnet) |
| Regel-Engine (`src/rules.py`) | 🔄 alle 6 Signale umgesetzt, Verbesserungsrunde abgeschlossen, noch nicht eingefroren |
| Domain-Prüfung (`src/domains.py`) | ⏳ Ausblick (Testliste `data/domains.csv` fertig) |
| Anbindung Sprachmodell (`src/llm.py`) | 🔄 in Arbeit (Programm und erster Prompt fertig, prompt1 am 29.12.2026 um 11:43 Uhr mit 50 Entwicklungsmails gesendet, noch keine Ergebnisse) |
| Auswertung (`src/evaluate.py`) | 🔄 in Arbeit (Programme fertig, Ergebnisse offen) |
| Erweiterungen: Links, Dateianhänge, E-Mail-Dateien, Web-App | ⏳ Ausblick |

## Starten (Windows, PowerShell)

Voraussetzung: Python 3.12

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest
```

## Datenschutz

Das Repository enthält **keine echten E-Mails** und keine kopierten Texte aus dem Phishing-Radar. Rohdaten und persönliche Angaben werden von Git ignoriert. An das Sprachmodell gehen nur Nachrichten, die ich einzeln auf persönliche Angaben geprüft und freigegeben habe. Alle Beispiele im Repository sind selbst geschrieben. API-Schlüssel stehen nur in einer lokalen `.env`-Datei.

## KI-Nutzung

Bei diesem Projekt nutze ich KI-Werkzeuge (u. a. Claude). Wofür ich sie eingesetzt habe und was meine Eigenleistung ist, dokumentiere ich laufend in [`AI_USAGE.md`](AI_USAGE.md), wie es das KI-Leitbild von Jugend forscht verlangt.
