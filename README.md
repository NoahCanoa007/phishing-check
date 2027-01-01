# Erkennt eine KI Phishing nachvollziehbar?

**Regeln und Sprachmodell im Vergleich** – Projekt für Jugend forscht 2027 (Fachgebiet Mathematik/Informatik)

## Forschungsfrage

Erkennt ein KI-Sprachmodell Phishing-Warnsignale zuverlässiger als feste Regeln – und kann es seine Einschätzung mit echten Textstellen aus der Nachricht belegen?

Untersucht wird die Erkennung einzelner Warnsignale. Das Programm entscheidet nicht, ob eine Nachricht insgesamt Phishing ist.

## Idee

Phishing-Nachrichten werden immer schwerer zu erkennen, auch weil Betrüger selbst KI einsetzen. Dieses Projekt vergleicht zwei Ansätze an denselben Nachrichten:

1. **Regel-Engine:** feste Regeln (reguläre Ausdrücke und Wortlisten) für einzelne Warnsignale.
2. **Sprachmodell:** Ein KI-Modell bewertet dieselben Nachrichten und muss zu jedem erkannten Warnsignal eine **wörtliche Textstelle** als Beleg nennen.

Ein **Beleg-Prüfer** kontrolliert danach, ob das Zitat wörtlich in der Nachricht vorkommt. Er prüft nicht, ob es die Einschätzung inhaltlich begründet. Am Ende wird pro Warnsignal ausgewertet, wie oft beide Ansätze richtig liegen, etwas übersehen oder fälschlich anschlagen.

## Warnsignale

Grundlage ist ein eigenes Codebuch ([`WARNSIGNALE.md`](WARNSIGNALE.md)). Es gilt gleichermaßen für die manuellen Labels, die Regel-Engine und den Prompt des Sprachmodells. Im Prompt sind sechs Hinweise auf Phishing oder die Herkunft der Nachrichten neutral formuliert, damit das Modell nicht voreingenommen ist. Die Definitionen und Kriterien sind dieselben.

| Im Textvergleich | Getrennt geprüft |
|---|---|
| Zeitdruck · Drohung oder negative Konsequenzen · Aufforderung zur Dateneingabe oder zum Login · Unpersönliche Anrede · Gewinn- oder Belohnungsversprechen · Rechtschreib- oder Grammatikfehler | Verdächtiger Link/Domain · Ungewöhnlicher Absender |

## Methodik in Kürze

- **Daten:** Phishing-Nachrichten aus dem Phishing-Radar der Verbraucherzentrale, echte Vergleichsnachrichten aus einem eigenen Postfach und selbst geschriebene Vergleichspaare, die sich nur in einem Warnsignal unterscheiden.
- **Entwicklung und Test getrennt:** Die Aufteilung wird vor der Arbeit mit der Testmenge festgelegt. Bereits bekannte Nachrichten gehören nur zur Entwicklung. Testnachrichten werden nicht genutzt, um Regeln oder Prompts anzupassen.
- **Einheitliche Eingabe:** Beide Ansätze bekommen nur Betreff und Nachrichtentext, anonymisiert nach denselben Regeln.
- Alle Entscheidungen mit Datum und Begründung stehen in [`ENTSCHEIDUNGEN.md`](ENTSCHEIDUNGEN.md).

## Auswertung

Verglichen wird mit meinen eigenen Labels, für jedes Warnsignal und jedes Verfahren getrennt.

| Kennzahl | Bedeutung |
|---|---|
| Precision | Anteil der gemeldeten Warnsignale, die richtig sind |
| Recall | Anteil der vorhandenen Warnsignale, die erkannt wurden |
| **F1** (Hauptmaß) | Fasst Precision und Recall zu einer Zahl zwischen 0 und 1 zusammen: F1 = 2·TP / (2·TP + FP + FN). TP = richtig erkannt, FP = Fehlalarm, FN = übersehen |
| Enthaltungen | Das Verfahren antwortet „nicht beurteilbar“ oder das Modell liefert auch nach Wiederholung keine gültige Antwort. Sie werden getrennt gezählt. War das Signal vorhanden, gilt es als nicht erkannt. War es nicht vorhanden, ist die Enthaltung kein Fehlalarm |
| Abdeckung | Anteil der Fälle ohne Enthaltung |

Fälle, die ich selbst als „nicht beurteilbar“ gelabelt habe, zählen nicht in die Hauptauswertung. Ihre Anzahl wird genannt. Wörtlich gefundene Zitate werden getrennt gezählt und ändern nichts daran, ob ein Label als richtig gilt.

## Stand (Januar 2027)

| Baustein | Stand |
|---|---|
| Methodik, Codebuch für 6 Warnsignale | ✅ fertig, am 29.12.2026 eingefroren (Markierung `eingefroren`, Commit `a4b1a87`) |
| Beleg-Prüfer (`src/evidence.py`) mit Tests | ✅ fertig |
| Datensatz (Auswahl, Anonymisierung, Labels) | 🔄 in Arbeit (Entwicklungs- und Testmenge abgetippt und gelabelt, zweite Kontrolle von zehn Labels noch offen) |
| Regel-Engine (`src/rules.py`) | ✅ alle 6 Signale umgesetzt, Verbesserungsrunde abgeschlossen, eingefroren |
| Domain-Prüfung (`src/domains.py`) | ✅ fertig ([beide Messungen](results/domains_messung.md): F1 0,97 mit der bekannten Liste und 0,80 mit 20 neuen Domains, die beim Schreiben der Regel nicht bekannt waren) |
| Anbindung Sprachmodell (`src/llm.py`) | ✅ fertig (am 29.12.2026 mit 50 Entwicklungsmails getestet und eingefroren, Testmenge am 30.12.2026 in drei Durchläufen gesendet) |
| Auswertung (`src/evaluate.py`) | ✅ fertig ([**Hauptergebnis an der Testmenge**](results/testmenge.md): mittlerer F1-Wert Sprachmodell 0,97, Regeln 0,52, bei 40 echten Nachrichten. An der Entwicklungsmenge gemessen: [Regeln](results/messung_entwicklung.md), [Sprachmodell](results/prompt1_entwicklung.md), [Einfluss des Markers im Betreff](results/marker_messung.md)) |
| Link-Prüfung (`src/links.py`) | ✅ fertig ([Messung](results/links_messung.md): F1 0,87 mit 30 selbst erfundenen Links, die beim Schreiben der Regel nicht bekannt waren) |
| Dateinamen-Prüfung (`src/files.py`) | ✅ fertig ([Messung](results/dateinamen_messung.md): F1 0,93 mit 30 selbst erfundenen Dateinamen, die beim Schreiben der Regel nicht bekannt waren) |
| E-Mail-Dateien einlesen und prüfen (`src/eml_reader.py`, `src/mail_pruefen.py`) | ✅ fertig ([mit vier erfundenen Mails gezeigt](results/eml_beispiele.md), kein Versuch, nur Regeln, kein Gesamturteil) |
| Web-App (`app/server.py`) | ✅ läuft auf dem Laptop ([Anleitung](#web-app)), kein Versuch, nur Regeln, kein Gesamturteil |

## Starten (Windows, PowerShell)

Voraussetzung: Python 3.12

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest
```

## Web-App

Die App zeigt, welche Warnsignale die Regeln in einer E-Mail finden und an welchen Stellen. Sie benutzt nur die Regeln, nicht das Sprachmodell.

1. **Starten:** Doppelklick auf `app-starten.bat`. Nach etwa einer Sekunde öffnet sich der Browser. Falls nicht: `http://127.0.0.1:5000` eingeben.
2. **Benutzen:** eine der vier Beispiel-Mails anklicken, einen Text einfügen oder eine `.eml`-Datei auswählen.
3. **Beenden:** das schwarze Fenster schließen. Wurde die App zweimal gestartet, beide Fenster schließen.

Wenn Pakete fehlen: `.venv\Scripts\python.exe -m pip install -r requirements.txt`

Die App ist nur auf dem eigenen Rechner erreichbar. Sie speichert nichts, schickt nichts ins Internet und öffnet keine Links und Anhänge. Im Fenster steht beim Start eine Warnung von Flask („development server“). Sie bedeutet, dass dieser einfache Server nicht für das Internet gedacht ist.

## Datenschutz

Das Repository enthält **keine echten E-Mails** und keine kopierten Texte aus dem Phishing-Radar. Rohdaten und persönliche Angaben werden von Git ignoriert. An das Sprachmodell gehen nur Nachrichten, die ich einzeln auf persönliche Angaben geprüft und freigegeben habe. Die Beispiel- und Testsätze sind frei erfunden. Viele Testsätze und einige Beispiele im Codebuch stammen von KI-Werkzeugen, vor allem von Claude Code. Einen großen Teil davon habe ich geprüft, Einzelheiten stehen in [`AI_USAGE.md`](AI_USAGE.md). Die Domain- und Linklisten in `data/` enthalten auch echte Domains. Die Links selbst und alle Dateinamen sind erfunden. Auch die Beispiel-Mails in `data/eml_beispiele/` sind erfunden. API-Schlüssel stehen nur in einer lokalen `.env`-Datei.

## KI-Nutzung

Bei diesem Projekt nutze ich KI-Werkzeuge (u. a. Claude). Wofür ich sie eingesetzt habe und was meine Eigenleistung ist, dokumentiere ich laufend in [`AI_USAGE.md`](AI_USAGE.md), wie es das KI-Leitbild von Jugend forscht verlangt.
