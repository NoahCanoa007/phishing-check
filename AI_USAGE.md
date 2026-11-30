# Protokoll der KI-Nutzung

Dieses Projekt entsteht für Jugend forscht 2027. Gemäß dem KI-Leitbild der Stiftung Jugend forscht dokumentiere ich hier, welche KI-Tools ich wofür genutzt habe und was meine Eigenleistung ist.

**Genutzte Tools:** Claude (Anthropic), u. a. Claude Code im Output-Stil „Learning", bei dem ich die Kernlogik selbst schreibe; ChatGPT (OpenAI) für Ideenfindung.

---

## 2026-11-29 – Phishing-Radar prüfen, Datenquelle festlegen, Git einrichten

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1,5–2 h

**Was die KI gemacht hat:**
- Browser-Chat: Projektdateien aus dem ZIP erklärt, Aufgaben Schritt für Schritt erklärt, bei `git config` angeleitet
- Browser-Chat: Text der Phishing-Radar-Seiten (aktuell + Archiv) gelesen und die Prüftabelle (20 Einträge) ausgefüllt
- Browser-Chat: Text von `ENTSCHEIDUNGEN.md` formuliert (als Notiz im claude.ai-Projekt)
- Claude Code: installierte Werkzeuge geprüft (Python, Git, VS Code), Format des Phishing-Radars untersucht
- Claude Code: Folgen der Stichprobe für das Projekt erklärt (keine Domains → Domain-Prüfung nicht mit Radar-Daten testbar), Optionen A/B/C vorgeschlagen
- Claude Code: `ENTSCHEIDUNGEN.md` und Prüftabelle als Dateien gespeichert, `git init` ausgeführt

**Meine Eigenleistung:**
- Beiträge der Verbraucherzentrale gelesen, 20 Screenshots selbst gespeichert und hochgeladen
- Entschieden: Option A (Domain-Prüfung mit eigener Domain-Liste getrennt testen, Liste vor dem Code schreiben). Grund: Spam-Ordner löscht Mails nach 30 Tagen, zu wenige eigene Mails. In `ENTSCHEIDUNGEN.md`: Entscheidung + Begründung von mir, Formulierung von der KI
- GitHub-E-Mail-Privatsphäre eingestellt, `git config` selbst ausgeführt

**Geprüft / korrigiert:**
- Alle 20 Tabelleneinträge mit den Texten der Verbraucherzentrale verglichen: stimmen überein
- Fehler 1 (Claude Code): meldete zuerst, das Radar enthalte nur Zusammenfassungen ohne Originaltext (Screenshots „unklar“). Durch meine Screenshots widerlegt.
- Fehler 2 (Browser-Chat): Das Lese-Werkzeug meldete, die aktuellen Warnungen hätten keine Bilder. Claude gab das weiter, mit dem Hinweis, dass das Werkzeug Bilder übersehen kann. Nach meinen Screenshots korrigiert.
- Erkenntnis: Die Lese-Werkzeuge der KI sehen keine Bilder. Aussagen über Webseiten-Inhalte selbst im Browser prüfen.

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`, `privat/` (nicht öffentlich)

---

## 2026-11-29 – Projekt-Umzug, erster Commit und GitHub-Repo

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 0,5 h

**Was die KI gemacht hat:**
- Browser-Chat: Umzug Schritt für Schritt angeleitet (`Test-Path`, Zielordner mit `[Environment]::GetFolderPath` geprüft, `Move-Item`, `Get-ChildItem`, Ordner in VS Code vertrauen)
- Claude Code: Git-Befehle Schritt für Schritt vorgegeben und erklärt (`git status --ignored`, `git check-ignore -v`, `git add`, `git commit`)
- Claude Code: alle Dateien vor dem ersten Commit auf API-Keys, persönliche Daten und Rohdaten durchsucht (Ergebnis: sauber), Commit-E-Mail geprüft
- Claude Code: Einstellungen für das neue GitHub-Repo erklärt (ohne README/.gitignore/Lizenz, damit der Push nicht abgelehnt wird)
- Browser-Chat: Befehle für Remote und Push angeleitet (`git log --oneline` als Vorab-Check, `git remote add origin`, `git push -u origin main`) und erklärt, dass ich nur den unteren Block auf der GitHub-Seite nehmen soll
- Browser-Chat: das Anmeldefenster „Authorize Git Credential Manager" mit mir geprüft (echte github.com-Adresse, Weiterleitung an 127.0.0.1)
- Claude Code: Push nachgeprüft (Remote und Commit auf GitHub), Übergabe-Notiz für die nächste Session aktualisiert

**Meine Eigenleistung:**
- Alle Befehle selbst ausgeführt und die Ausgaben geprüft
- Bewusst entschieden, dass mein Name in den Commits öffentlich sichtbar ist
- GitHub-Repo selbst angelegt, Remote eingetragen und gepusht (mit Anleitung, siehe oben)
- Die OAuth-Freigabe selbst geprüft und bestätigt

**Geprüft / korrigiert:**
- Fehler (Claude Code): nannte die Stichproben in der Prüftabelle noch als offen, obwohl ich alle 20 Einträge schon verglichen hatte (steht im letzten Eintrag). Von mir korrigiert.

**Dateien:** `AI_USAGE.md`, `privat/` (nicht öffentlich)

---

## 2026-11-30 – Vergleichsnachrichten festgelegt, Python-Umgebung eingerichtet

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1,5 h

**Was die KI gemacht hat:**
- Browser-Chat: Gmail-Posteingang mit meiner Erlaubnis durchsucht und gezählt (nur Absender und Betreff), Optionen A/B/C für die Vergleichsnachrichten erklärt
- Claude Code: ebenfalls Optionen A/B/C mit Vor- und Nachteilen erklärt und B + A empfohlen
- Browser-Chat: Feedback zu meiner Auswahlregel gegeben (fehlende Paketdienste, keine Link-Domains in den Paaren, Labels pro Warnsignal, einheitliches Format, SPF/DKIM, einheitliche Platzhalter)
- Browser-Chat: Absatz "Bestandsaufnahme Posteingang" formuliert; der enthielt Bank und Broker, das hat Claude Code vor dem Commit als Datenschutzproblem erkannt
- Claude Code: meinen Entscheidungstext unverändert in `ENTSCHEIDUNGEN.md` eingetragen, Absatz nach meinen Vorgaben ersetzt, genaue Zählung in `privat/` gespeichert
- Browser-Chat: Schritt-für-Schritt-Anleitung für Git-Befehle, Python-Erweiterung, Execution Policy und requirements.txt
- Claude Code: Schritte für Python-Erweiterung, `.venv`, `pip install pytest` und `requirements.txt` vorgegeben und erklärt; Ergebnisse jeweils nachgeprüft (venv ignoriert, pytest-Version, Kodierung der Datei)

**Meine Eigenleistung:**
- Entscheidung B + A, Begründung, Auswahlregeln und Aufteilung Entwicklung/Test selbst geschrieben (nur Formatierung mit KI)
- Echte Python-Erweiterung anhand von Herausgeber und Häkchen von Nachahmern unterschieden
- Zwischen zwei Lösungen für die Execution Policy entschieden (RemoteSigned für CurrentUser)
- Entschieden, den Absatz allgemein zu formulieren und die Details nur in privat/ zu speichern (Ersatztext vom Browser-Chat vorgeschlagen, von mir übernommen)
- Alle Befehle selbst ausgeführt, `requirements.txt` selbst angelegt

**Geprüft / korrigiert:**
- Datenschutzproblem im öffentlichen Text vor dem Commit entfernt; Details nur in privat/

**Dateien:** `ENTSCHEIDUNGEN.md`, `requirements.txt`, `AI_USAGE.md`, `privat/` (nicht öffentlich)
