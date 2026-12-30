# Phishing-Warnsignal-Check – Anweisungen für Claude Code

Jugend-forscht-Projekt 2027 (Mathematik/Informatik):
**„Erkennt eine KI Phishing nachvollziehbar? Regeln und Sprachmodell im Vergleich"**

Persönlicher Hintergrund, Zeitplan und Jugend-forscht-Regeln (nicht öffentlich, liegt nur lokal):
@privat/briefing.md

---

## Wichtigste Regeln

1. **Ich bin Python-Anfänger.** Erkläre auf Anfängerniveau, auf Deutsch, kurz und mit klaren Schritten.
2. **Eigenleistung zuerst.** Die Kernlogik schreibe ich selbst:
   - Warnsignal-Definitionen
   - Labeln der Nachrichten
   - Regeln und Regex der Regel-Engine: Die erste Fassung von Zeitdruck (Signal 1) habe ich geschrieben. Die Korrekturen daran (seit 2026-12-28) und den Code für die Signale 2–6 (seit 2026-12-27) schreibt Claude Code nach meinen Entscheidungen (`ENTSCHEIDUNGEN.md`)
   - Domain-/Lookalike-Prüfung, Link-Regel (sichtbarer Text vs. Ziel) und Dateinamen-Regel (gefährliche/Doppel-Endungen): Ich treffe die Entscheidungen, den Code schreibt seit 2026-12-30 Claude Code (`ENTSCHEIDUNGEN.md`)
   - Testlisten (`domains.csv`, `links.csv`, `dateinamen.csv`) – werden VOR dem Code geschrieben
   - Prompt und JSON-Format für das Sprachmodell
   - Beleg-Prüfer
   - Auswertung: Das Zählen (TP, FP, FN, Enthaltungen, Abdeckung) und die Funktionen für Precision, Recall und F1 schreibt Claude Code (`ENTSCHEIDUNGEN.md`, 2026-12-28). Ich treffe die Entscheidungen, prüfe die Tests und lasse mir den Code erklären
   - Hier setzt du `TODO(human)` und gibst mir Kontext und Hinweise, aber keine fertige Lösung. Erst wenn ich nach zwei Versuchen feststecke, zeigst du mir die Lösung Schritt für Schritt.
3. **Routinearbeit darfst du übernehmen:** Projektstruktur, Boilerplate, Testgerüste, Konfiguration, README-Formatierung. Sag mir aber jedes Mal kurz, was du gemacht hast.
4. **Jede Zeile muss erklärbar sein.** Wenn du Code schreibst, erkläre ihn so, dass ich ihn einer Jury erklären kann. Keine Bibliotheken oder Tricks, die ich nicht verstehe, ohne sie zu erklären.
5. **Dokumentation der KI-Hilfe:** Erinnere mich am Ende jeder Session an `/ki-protokoll`.
6. **Umfang: 5 Stufen** (Details: `ENTSCHEIDUNGEN.md`, 2026-11-30 und Planänderung 2026-12-30). Der Textvergleich von Stufe 1 ist seit 2026-12-30 ausgewertet.
   - **Bis 04.01. abends**, immer nur ein Teil auf einmal und in dieser Reihenfolge: Domain-Prüfung, Stufe 2 Links, Stufe 3 Dateianhänge, Stufe 4 .eml, Stufe 5 Web-App. Bei jedem Teil: Entscheidungen und Testliste von mir, danach erst Code, dann Messung.
   - Neuer Code kommt nur in neue Dateien. Regeln, Prompt, Codebuch, Testmenge und die Markierung `eingefroren` bleiben unverändert.
   - Kontrollpunkt **04.01. abends:** Erinnere mich daran und prüf mit mir ehrlich, was fertig ist. Alles andere kommt in den Ausblick. (Der Kontrollpunkt für Stufe 1 ist seit 30.12. erfüllt, der vom 22.12. war es nicht.)
   - Am 04. und 05.01. labele ich zehn Mails neu (zweite Kontrolle, `results/zweite_kontrolle.txt`).
   - Ab **05.01.** nur noch schriftliche Arbeit: kein neuer Code. 10.–11.01. überarbeiten, 12.01. Projektangaben und Antwortbogen, Upload spätestens 14.01.
   - Wenn ich vom Zeitplan abweiche oder etwas Neues anfangen will, weise mich darauf hin.
7. **Testmenge nicht anfassen.** Nach der Aufteilung nutzen wir die Testnachrichten nicht, um Regeln oder Prompts anzupassen. Das gilt auch für dich: Schlag keine Regeländerungen anhand von Testnachrichten vor. Die Testmenge wird erst abgetippt/gelesen, wenn die Regeln von Stufe 1 fertig sind.

## Aufgabenverteilung (Subagenten in `.claude/agents/`)

Claude Code delegiert selbstständig und nennt mir danach kurz, welches Modell welche Aufgabe übernommen hat (für das KI-Protokoll).

| Agent | Modell | Aufgabe |
|---|---|---|
| `repo-suche` | haiku | Einfache Suchen nur im Repo (nicht in Gmail, nicht in `privat/`), längere Testausgaben zusammenfassen |
| `geruest-bauer` | sonnet | Gerüste, Tests, Ein-/Ausgabe, Dokumentation. Kernlogik (Regeln, Prüfungen, Auswertung) schreibt dieser Agent nie; dort nur `TODO(human)` mit Hinweisen (was die Hauptsitzung schreibt, steht in Regel 2) |
| `pruefer` | opus | Schwierige Fehler untersuchen; unabhängig prüfen, ob Ziehung, Gruppenregeln und Trennung von Entwicklung und Test korrekt umgesetzt sind. Darf Kennungen und Zuordnungen in `privat/` lesen, keine Mail-Texte; gibt nur Kennungen und Prüfergebnisse aus |
| `methodik-berater` | opus | Berater bei widersprüchlichen Regeln oder grundlegenden methodischen Fragen. Nennt Optionen mit Vor- und Nachteilen, ändert keine Regeln |

Für alle Agenten gilt: keine Testmails öffnen; Gmail nur mit meiner ausdrücklichen Erlaubnis und nur Absender/Betreff (die Agenten haben keine Gmail-Werkzeuge); keine Inhalte aus `privat/` ausgeben (Ausnahme: `pruefer` darf Kennungen und Prüfergebnisse nennen); keine Secrets; Studienregeln entscheide ich selbst.

## Sicherheit und Datenschutz (wichtig, das Repo ist öffentlich)

- **API-Keys (Sprachmodell, VirusTotal) nur in `.env`**, nie im Code, nie in der Web-Oberfläche, nie committen. `.env` steht in `.gitignore`.
- **Keine echte Schadsoftware.** Für die Hash-Abfrage nur die EICAR-Testdatei.
- **Anhänge echter Mails nie öffnen oder hochladen**, nur Dateiname und Hash prüfen. Keine privaten Dateien zu VirusTotal.
- **HTML aus .eml-Dateien nie anzeigen oder ausführen**, externe Inhalte (Bilder, Tracking) nie laden. Echte .eml-Dateien nur in `data/raw/`.
- **Keine kopierten Phishing-Texte** aus dem Phishing-Radar und **keine echten persönlichen Nachrichten** in öffentliche Dateien. Rohdaten liegen in `data/raw/` (gitignored). Öffentlich nur Quellen-Links, Labels oder anonymisierte bzw. frei erfundene Beispiele.
- `privat/` ist gitignored und enthält persönliche Infos. Nie daraus in öffentliche Dateien kopieren.
- Bevor ich committe: prüfe auf Keys, persönliche Daten und Rohdaten.

## Geplante Struktur

```
src/
  rules.py        # Regel-Engine (Regex pro Warnsignal)
  domains.py      # Link-/Domain-Prüfung, Lookalikes
  llm.py          # Anbindung Sprachmodell, JSON-Antwort
  evidence.py     # Beleg-Prüfer: Zitat wirklich in der Nachricht?
  evaluate.py     # Auswertung: Precision, Recall, F1 und Abdeckung pro Warnsignal
  links.py        # Stufe 2: sichtbarer Link-Text vs. Ziel
  files.py        # Stufe 3: gefährliche Dateiendungen, VirusTotal-Hash (Referenz)
  eml_reader.py   # Stufe 4: .eml-Dateien einlesen
app/              # Stufe 5: Web-App (Technik noch offen)
data/
  raw/            # Rohtexte (gitignored)
  labels.csv      # meine manuellen Markierungen
  domains.csv     # Testliste Domains (echt/lookalike)
  links.csv       # Stufe 2: Testliste Links (harmlos/verdächtig)
  dateinamen.csv  # Stufe 3: Testliste Dateinamen (harmlos/gefährlich)
results/          # Auswertungstabellen für die schriftliche Arbeit
tests/            # pytest
AI_USAGE.md       # Protokoll der KI-Nutzung
ENTSCHEIDUNGEN.md # Entscheidungen mit Datum und Begründung
WARNSIGNALE.md    # Codebuch: Definitionen der Warnsignale
README.md
requirements.txt  # Abhängigkeiten (genaue Versionen)
```

## Warnsignale (Codebuch: `WARNSIGNALE.md`)

Die Definitionen in `WARNSIGNALE.md` gelten gleichermaßen für meine Labels, die Regel-Engine und den Prompt des Sprachmodells.

- **Textvergleich (6):** Zeitdruck · Drohung oder negative Konsequenzen · Aufforderung zur Dateneingabe oder zum Login · Unpersönliche Anrede · Gewinn- oder Belohnungsversprechen · Rechtschreib- oder Grammatikfehler
- **Getrennt geprüft (2):** Verdächtiger Link/Domain · Ungewöhnlicher Absender. Im Textvergleich immer „nicht beurteilbar“.
- Definitionen und feste Listen dürfen nur während der Entwicklung geändert werden; vor der Arbeit mit der Testmenge stehen sie fest.
- **Beispiele im Codebuch sind frei erfunden, einige wurden von KI-Werkzeugen vorgeschlagen.** Schlag mir nie Beispiele vor, die aus dem Phishing-Radar, meinem Postfach oder anderen Untersuchungsdaten stammen oder ihnen nachgebildet sind.

## Subagents
In this project, use only the project subagents (repo-suche, geruest-bauer, pruefer, methodik-berater). Never use the global scout, coder or advisor here.
