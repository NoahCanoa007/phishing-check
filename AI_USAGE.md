# Protokoll der KI-Nutzung

Dieses Projekt entsteht für Jugend forscht 2027. Gemäß dem KI-Leitbild der Stiftung Jugend forscht dokumentiere ich hier, welche KI-Tools ich wofür genutzt habe und was meine Eigenleistung ist.

**Genutzte Tools:** Claude (Anthropic), u. a. Claude Code; ChatGPT (OpenAI) für Ideenfindung, Erklärungen und Hilfe beim Code.

**Wer die Regeln schreibt:** Die erste Fassung der Regel für Zeitdruck (Signal 1) habe ich selbst geschrieben, mit KI-Hilfe. Die Korrekturen daran schreibt seit dem 28.12.2026 Claude Code, ebenso das Zählen und die Funktionen für Precision, Recall und F1. Den Code der Regeln für die Signale 2–6 schreibt seit dem 27.12.2026 Claude Code. Wie diese Regeln arbeiten, habe ich selbst entschieden und die Begründungen selbst formuliert (`ENTSCHEIDUNGEN.md`, 2026-12-27). Die Fragen dazu und viele Antwortmöglichkeiten hat Claude vorgeschlagen. Einzelne Details hat Claude ergänzt und ich habe sie bestätigt. Seit dem 28.12.2026 hat ChatGPT einen Teil meiner Begründungen sprachlich überarbeitet, ohne den Inhalt zu ändern. Was die KI bei den anderen Teilen gemacht hat, steht im jeweiligen Eintrag.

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

---

## 2026-12-01 – 5-Stufen-Plan, Zeitplan, Beleg-Prüfer

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 2 h Projektarbeit; zusätzlich ca. 6 h CS50x Week 6 (Vorlesung, Shorts, Problem Set mit Verstehen und Notizen)

**Was die KI gemacht hat:**
- Browser-Chat: 5-Stufen-Plan (Links, Dateien, .eml, Web-App) mit mir ausgearbeitet; Begründung für „Zitat nur aus Leerzeichen = kein Beleg“ mit formuliert
- Browser-Chat: Zeitplan, CLAUDE.md-Ergänzungen und Antworten an Claude Code mit mir besprochen und Formulierungen vorgeschlagen; bei der Übung evidence.py Schritt für Schritt angeleitet (den Code habe ich selbst geschrieben).
- Claude Code: auf das Zeitrisiko der Erweiterung hingewiesen, 5-Stufen-Plan wörtlich in `ENTSCHEIDUNGEN.md` eingetragen (nur Überschriften-Ebenen angepasst)
- Claude Code: Gerüst für den Beleg-Prüfer angelegt (leere Funktion, 2 Starttests, `pyproject.toml`), auf den Sonderfall „leeres Zitat ist immer enthalten“ hingewiesen, 3 Tests für Leerraum geschrieben
- Claude Code: Zeitplan-Vorschlag mit Arbeitstagen und Realitätscheck für Dezember (ca. 25–28 h verfügbar vs. 28–37 h benötigt), Vorschlag für `CLAUDE.md`; beides nach meiner Freigabe eingetragen

**Meine Eigenleistung:**
- Entscheidung für die Erweiterung in 5 Stufen mit Kontrollpunkten (22.12., 03.01.) und 4 Bedingungen für Stufe 4/5
- `beleg_vorhanden` selbst geschrieben (`in`, frühes `return False`, Leerraum mit `" ".join(text.split())` vereinheitlicht) und 2 Tests selbst geschrieben
- Entschieden: Groß-/Kleinschreibung zählt (wörtliches Zitat), Zitat nur aus Leerzeichen = kein Beleg; Problem mit Zeilenumbrüchen/doppelten Leerzeichen selbst erkannt
- Zeitplan geändert: Stufe 2/3 erst nach Kontrollpunkt 22.12., 4.–8.1. nur Schreiben, `/jury-check` ab 11.1.; Aufteilung Entwicklung/Test mit festem Seed festgelegt. Text zum Dezember-Zeitplan von mir, auf Grundlage der Besprechung im Browser-Chat
- `CLAUDE.md`-Vorschlag ergänzt (Warnsignal-Definitionen und Labeln als Eigenleistung, Regel zur Testmenge)
- CS50x Week 6 (Lecture + Problem Set)

**Geprüft / korrigiert:**
- Vorschlag von Claude Code abgelehnt, Testnachrichten schon im Dezember abzutippen: Ich hätte sie dabei gelesen (Data Leakage). Stattdessen Zeit des fertigen Beleg-Prüfers freigegeben
- Überschriften-Vorschlag korrigiert (### statt ####, damit keine Ebene übersprungen wird) und Statushaken aus `CLAUDE.md` gestrichen
- Fehler (Claude Code): ein Leerzeichen-Test war zuerst zu schwach (grün ohne passenden Code); von Claude Code selbst bemerkt und verschärft

**Dateien:** `ENTSCHEIDUNGEN.md`, `CLAUDE.md`, `src/evidence.py`, `src/__init__.py`, `tests/test_evidence.py`, `pyproject.toml`, `AI_USAGE.md`, `privat/` (nicht öffentlich)

---

## 2026-12-02 – Warnsignal-Auswahl, Definitionen Zeitdruck und Drohung

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1,5–2 h (01.12. abends und 02.12.)

**Was die KI gemacht hat:**
- Claude Code: Aufteilung 6 + 2 vorgeschlagen (Link/Domain und Absender sind im Textvergleich nicht beurteilbar), Vorlage `WARNSIGNALE.md` angelegt (allgemeine Regeln, vier Felder pro Warnsignal)
- Claude Code: Leitfragen zu beiden Definitionen gestellt und meine Entwürfe geprüft; Hinweise: Widerspruch „warum“ vs. „wenn“, „dringend empfehlen“ in echten Sicherheitsmails, unbestimmte Folgen und Risiko durch Dritte bei der Drohung
- Claude Code: meine Begründung zur Auswahl 6 + 2 wörtlich in `ENTSCHEIDUNGEN.md` eingetragen
- Browser-Chat: Leitfragen und Grenzfälle zu Zeitdruck und Drohung gestellt (u. a. Beispiele aus meiner Radar-Stichprobe), einzelne Formulierungen vorgeschlagen und meine Entscheidungen in die Vorlage eingefügt.

**Meine Eigenleistung:**
- Auswahl der 6 Warnsignale mit Begründung (Zeitdruck und Drohung getrennt, Gewinn/Belohnung trotz Seltenheit wegen möglicher Fehlalarme)
- Definition Zeitdruck: Grenze 48 Stunden, feste Wortliste (vor der Testmenge eingefroren), Abgrenzungen (z. B. „Jetzt“ allein, feste Daten, Verneinung, „Letzte Erinnerung“), eigene Beispiele
- Definition Drohung: feste Liste von Nachteilen, Regel für bereits eingetretene Nachteile, Abgrenzungen (z. B. Statusmeldungen, allgemeine Regeln, Wartung), eigene Beispiele
- Entschieden: „dringend empfehlen“ ist kein Zeitdruck; unbestimmte Folgen und Risiko durch Dritte sind keine Drohung

**Geprüft / korrigiert:**
- Hinweise von Claude Code geprüft: „warum“ → „dass“ übernommen; bei unbestimmten Folgen und Risiko durch Dritte bewusst die engere Definition gewählt (Labels reproduzierbar, Grenze in der Arbeit nennen)

**Dateien:** `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`, `privat/` (nicht öffentlich)

---

## 2026-12-02 – Codebuch fertig: Definitionen 3–6, Prüfung der Beispiele

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1,5 h

**Was die KI gemacht hat:**
- Browser-Chat: Grenzfälle zu Signal 3–6 als Fragen gestellt (bei Signal 6 nur mit erfundenen Beispielen) und meine Entscheidungen in die Vorlage eingefügt; Datei gegen Radar-Screenshots, Archiv-Betreffe und Postfach-Betreffe geprüft; Ersatzbeispiele vorgeschlagen; bei der Nachprüfung zwei weitere Stellen gefunden (Radar #3, eine Formulierung nah an Radar #4).
- Claude Code: Leitfragen zu jedem Signal gestellt und meine Entwürfe geprüft; Hinweise u. a.: fehlender Satz zum Einfrieren der Liste (Signal 3), Darstellung von Buttons beim Abtippen, Wirkung der Anonymisierung auf Signal 4, Groß-/Kleinschreibung (Signal 6)
- Claude Code: Beispiele mit meiner Radar-Prüftabelle abgeglichen und Überschneidungen gefunden (#6, #7, #11); [EMAIL]-Regel als neuen Eintrag in `ENTSCHEIDUNGEN.md` eingetragen; `CLAUDE.md` nach meiner Freigabe angepasst (Verweis auf das Codebuch, Regel „Beispiele nie aus Untersuchungsdaten“)

**Meine Eigenleistung:**
- Definitionen 3–6 entschieden und formuliert: Dateneingabe/Login, unpersönliche Anrede, Gewinn/Belohnung (Rückerstattung als eigener Fall), Rechtschreib-/Grammatikfehler (Maßstab Amtliches Regelwerk/Duden, ein Fehler reicht)
- Button-Regel (Option B: Buttons als normaler Text), Abtipp-Regel und Anonymisierung mit [EMAIL] festgelegt
- Ersatzbeispiele geprüft und drei davon durch eigene Fassungen verbessert (Passwortwechsel, Mitgliedszugang, 18-Euro-Rückerstattung); Austausch des Grammatik-Beispiels entschieden.

**Geprüft / korrigiert:**
- Beim Formulieren des Codebuchs übernahm der Browser-Chat Beispiele aus den Untersuchungsdaten. Claude Code wies auf Überschneidungen hin. Bei der anschließenden Prüfung fanden wir auch Formulierungen aus legitimen Vergleichsmails und wählten mit KI-Unterstützung neue Beispiele aus. Die betroffenen Beispiele wurden in WARNSIGNALE.md ersetzt.
- Das Beispiel „Verzögerungen bei der Bearbeitung“ (Radar #3) war schon gepusht und bleibt in der Git-Historie (Commit `8df8c42`); in der aktuellen Datei ist es ersetzt.

**Dateien:** `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `CLAUDE.md`, `AI_USAGE.md`, `privat/` (nicht öffentlich)

## 2026-12-03 – Aufteilung Entwicklung/Test, Anonymisierung, Kandidatenliste

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (mit Gmail-Verbindung)
**Dauer:** ca. 1,5 h

**Was die KI gemacht hat:**
- Claude Code hat meine Entscheidung zur Aufteilung (Option A) in Aussageform umgeschrieben und in `ENTSCHEIDUNGEN.md` eingetragen. Vorher hat es geprüft, dass Git `privat/` ignoriert.
- Der Browser-Chat hat die Tabelle der Mail-Arten aus Gmail-Suchergebnissen zusammengestellt und das Vorhandensein der reservierten Arten bestätigt.
- Der Browser-Chat hat Hinweise zu meinen Entscheidungen gegeben (Testmenge als anderer Zeitraum statt künftige Kampagnen, Sprachprüfung ohne Lesen vor der Ziehung, Anmeldecode vorsorglich reservieren, Zählung 12/28, Klärung der Zahl 45) und eine Ersatzregel vorformuliert. Den endgültigen Text für ENTSCHEIDUNGEN.md habe ich selbst geschrieben.
- Claude Code hat mit meiner Erlaubnis Gmail nur lesend nach Absendern und Betreffen durchsucht, ohne Mails zu öffnen. Es hat weitere Mail-Arten vorgeschlagen und die private Kandidatenliste angelegt.
- Claude Code hat die Lücke bei der Anzahl der Arten aufgezeigt, die Gruppierung der Bestellmails (Optionen A/B) vorgeschlagen und Entwürfe für die neuen Platzhalter in `ENTSCHEIDUNGEN.md` und `WARNSIGNALE.md` geschrieben.

**Meine Eigenleistung:**
- Option A entschieden und das Verfahren selbst formuliert: Radar-Mails aus November nur in der Entwicklung, Testmails aus dem Archiv September/Oktober, reservierte Arten, Ziehung ohne Zurücklegen mit Startwert.
- Ausschluss- und Anonymisierungsregeln festgelegt: neue Platzhalter, persönliche Vorgänge, Fremdsprachen, Ersatzregel bei Ausfall.
- Entschieden, die Bestellmails als eine Gruppe zu zählen, ähnliche Vorlagen vorsorglich zusammenzufassen und den Anmeldecode zu reservieren. Außerdem das Ziel „45 Arten inklusive Reserve“ festgelegt.
- Den Text zu Ausschlüssen und Ersatz in `ENTSCHEIDUNGEN.md` selbst geschrieben.

**Geprüft / korrigiert:**
- Die Herkunft der Gmail-Suche war falsch als ChatGPT angegeben; korrigiert: Sie lief über Claude im Browser-Chat.
- Eine geschätzte Anzahl von Newslettern ersetzt, weil sie nicht durch die gesichteten Treffer belegt war.
- Die Behauptung „gehören zur selben Bestellung“ als noch ungeprüft markieren lassen.
- Die Zahlen in der Aufteilungsregel an den zwölften reservierten Typ angepasst (elf → zwölf, neun → acht).

**Dateien:** `ENTSCHEIDUNGEN.md`, `WARNSIGNALE.md` (privat, nicht im Repo: Tabelle der Mail-Arten, Kandidatenliste)

## 2026-12-04 – README

**Tool:** Claude im Browser-Chat; Claude Code (Claude Opus 5.5), Output-Stil: Learning
**Dauer:** ca. 0,5 h

**Was die KI gemacht hat:**
- Der Browser-Chat hat den Entwurf der README geschrieben und in den Projektordner gelegt.
- Claude Code hat die README vor dem Commit auf private Daten und Radar-Texte geprüft und eine überholte Aussage zur Aufteilung gefunden.

**Meine Eigenleistung:**
- README gelesen und zur Veröffentlichung freigegeben.

**Dateien:** `README.md`, `AI_USAGE.md`

## 2026-12-05 – Vorbereitung der Ziehung: Bestellgruppe, Radar-Archiv, Sicherung

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1 h

**Was die KI gemacht hat:**
- Claude Code hat mit meiner Erlaubnis in Gmail nur Betreffe und Daten geprüft, ohne Mails zu öffnen, und bestätigt, dass die Mails einer Bestellgruppe zu einem einzigen Vorgang gehören.
- Ein Hilfsagent von Claude Code hat das Phishing-Radar-Archiv abgerufen und nur Datum und Marke zurückgegeben. Er sah wegen einer unbemerkten Kürzung nur einen Teil der Einträge. Claude Code hat daraus zunächst falsch auf ein „rollendes Archiv“ geschlossen.
- Browser-Chat: vermutet, dass das Archiv nur gekürzt gelesen wurde (statt rollend) – das hat sich bestätigt; empfohlen, den betroffenen Eintrag auszuschließen und ähnliche Mail-Arten vorsorglich zusammenzufassen; die Übertragung der Ersatzregel auf Phishing-Mails formuliert; auf den ungenauen Satz 'nicht gelesen' hingewiesen.
- Claude Code hat die vollständige Seite heruntergeladen und per Skript nur Datum und Marke der Einträge aus September und Oktober ausgelesen. Dabei wurde einmal versehentlich ein Satzanfang aus dem Kommentar der Verbraucherzentrale zu einem Eintrag sichtbar. Claude Code hat das selbst gemeldet.
- Claude Code hat die Seite ungeöffnet in den gitignorierten Rohdaten-Ordner verschoben, eine Prüfsumme berechnet, Entwürfe für `ENTSCHEIDUNGEN.md` geschrieben und die private Übergabe aktualisiert.

**Meine Eigenleistung:**
- Die Vermutung des Browser-Chats zum gekürzten Abruf an Claude Code weitergegeben und eine vollständige Prüfung verlangt.
- Entschieden: zwei ähnliche Mail-Arten vorsorglich zu einer Gruppe zusammenfassen, den betroffenen Radar-Eintrag ausschließen, Einträge ohne erkannte Marke drin lassen und die Seite ungeöffnet sichern.
- Die Ersatzregel nach dem Prinzip meiner Regel für legitime Mails (03.12.) auch für Phishing-Mails festgelegt.

**Geprüft / korrigiert:**
- Die Annahme „nur 9 Kandidaten, rollendes Archiv“ wurde nach meinem Hinweis widerlegt. Es sind 44 Einträge.
- Formulierungen im Eintrag vom 05.12. angepasst („Ausschnitt nicht gesehen, Merkmale aus der Beschreibung bekannt“; „trotzdem vorsorglich“ → „deshalb“).

**Dateien:** `ENTSCHEIDUNGEN.md` (privat, nicht im Repo: Kandidatenlisten, Übergabe, gesicherte Archivseite)

**Nachtrag zum 05.12. – Vorbereitung der Ziehung**

**Was die KI gemacht hat:**
- Browser-Chat (Claude): die Übertragung meiner Ersatzregel (vom 03.12.) auf Phishing-Mails formuliert; Hinweise zum Ablauf der Ziehung gegeben (Startwert vor der Ziehung committen, Kandidaten sortieren, Python-Version notieren, Skript vor dem Ausführen committen, Vollständigkeits-Regel für die Mail-Liste); in meiner Funktion `zufaellige_reihenfolge` nur Namen angepasst.
- Claude Code: Gerüst von `src/ziehung.py` und `tests/test_ziehung.py` angelegt, Einlesen der Kandidaten geprüft (34 legitime, 43 Phishing).

**Meine Eigenleistung:**
- Startwert 1000492 gewählt.
- Gruppen-Regel festgelegt: zufällige Auswahl innerhalb einer Art oder Gruppe.
- Mich für einen eigenen Generator pro Ziehung entschieden, mit Begründung.
- Funktion `zufaellige_reihenfolge` nach Hinweisen selbst geschrieben.

**Dateien:** `ENTSCHEIDUNGEN.md`, `src/ziehung.py`, `tests/test_ziehung.py`

## 2026-12-06 – Ziehung durchgeführt (Schritt 1 und 2)

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Claude im Browser-Chat (claude.ai)
**Dauer:** ca. 1,5 h

**Was die KI gemacht hat:**
- Claude Code: Mail-Liste für Schritt 2 per Gmail-Suche erstellt (nur Absender, Betreff, Datum und Uhrzeit, keine Mail geöffnet), Prüfsummen berechnet und geprüft, Einträge für `ENTSCHEIDUNGEN.md` entworfen.
- Browser-Chat: Einträge und Abläufe geprüft und Formulierungen vorgeschlagen; Hinweis, die Prüfsumme der Mail-Liste vor der Ziehung zu veröffentlichen.
- Claude Code hat vier Subagenten-Dateien und den Abschnitt Aufgabenverteilung in CLAUDE.md nach meinen Vorgaben geschrieben (nicht delegiert); Aufgabenverteilung, Regeln und Bash beim Prüfer habe ich festgelegt.
- Hauptsitzung (Claude Code, opus): systematischer Abgleich Entwicklung/Test, Auswahl der 12 Mails bei den reservierten Arten per Gmail-Suche (nur Absender, Betreff, Zeitpunkt), Entwürfe der Einträge.
- Prüfer-Agent (Subagent, opus): unabhängige Abschlussprüfung (7 Punkte: Prüfsummen, Skript unverändert, Nachrechnung beider Ziehungen, Trennung, Auswahl der reservierten Arten, Git-Verfolgung) – ohne Abweichung.
- Browser-Chat: Prüfkriterium und systematische Prüfung angeregt, Sensitivitätsanalyse vorgeschlagen.

**Meine Eigenleistung:**
- Beide Ziehungen selbst ausgeführt.
- Entschieden: Stichtag 03.12. für die Mail-Auswahl, Ausschluss von Glücksspiel-Quittungen, Abgrenzung der Werbe-Newsletter (Bestell-Mails gehören nicht dazu) und keine Zurechnung dieser Mails zur Bestellgruppe.
- Entschieden: Auswahlregel „älteste Mail“ mit Gleichstandsregel für die reservierten Arten, Option C (Einschränkung durch zeitnahe Mails desselben Vorgangs offen dokumentieren), Übernahme der Sensitivitätsanalyse, Aufgabenverteilung der Agenten.

**Geprüft / korrigiert:**
- Einen Rechenfehler von Claude Code bei der Newsletter-Abgrenzung korrigieren lassen (81 statt 79; im Browser-Chat bemerkt).

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`, `CLAUDE.md`, `.claude/agents/` (privat, nicht im Repo: Zuordnungen, Mail-Liste, Ersatz-Protokoll)

## 2026-12-07 bis 2026-12-10 – Abschrift, Labels und Vergleichspaare der Entwicklungsmenge

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Browser-Chat (Claude); ChatGPT (Excel-Vorlage)
**Dauer:** ca. 14 h

**Was die KI gemacht hat:**
- Claude Code: lokale Prüfskripte außerhalb des Repos (Pflichtfelder, Positivliste der Kennungen, Platzhalter, Hinweise auf private Daten, Labels/Belege mit `beleg_vorhanden`, Paarprüfung); Ausgabe nur Platz, Problemart und Zahlen, keine Inhalte
- Claude Code: Entwürfe für ENTSCHEIDUNGEN.md und WARNSIGNALE.md formuliert, Gerüst von `src/paarziehung.py` mit TODO(human) und 6 Tests mit erfundenen IDs, leeres Gerüst der Paardatei, Prüfsummen berechnet
- Claude Code: Claude Code aktualisiert, fachfremde Plugins/Skills nur in diesem Projekt abgeschaltet
- Claude Code (vermutlich frühere Sitzung oder Setup): Abschnitt „Subagents“ in `CLAUDE.md` (nur Projekt-Subagenten verwenden)
- Browser-Chat (Claude): Schritt-für-Schritt-Anleitungen fürs Abtippen und Labeln, Kurz-Checkliste zu den Signalen, Hinweise zu Platzhalter-Regeln, Positivliste, Excel-AutoKorrektur, Hinweis auf möglichen Klassen-Verrat durch [nicht sichtbar], Anleitung zu Skills/Agents/Plugins, Prüf-Hinweise zu V01/V05/V09 und zur Kernfunktion (ohne fertige Lösung)
- ChatGPT: Excel-Vorlage, ihre Formeln, Anhang-Test und Formulierung der Dezember-Anleitung

**Meine Eigenleistung:**
- 40 Mails selbst abgetippt, anonymisiert und mit dem Original abgeglichen
- Alle 240 Labels und Belege selbst vergeben. Erste Label-Fassung verworfen, alle Labels neu und selbst vergeben (236/240 stimmen mit der alten Fassung überein).
- 10 Vergleichspaare selbst geschrieben und gelabelt; Kernfunktion `paare_auslosen` selbst geschrieben
- Regeln entschieden: [LINK], [ADRESSE] auch im Impressum, [ORT], [ZEITPUNKT] (am Ende eng gefasst: nur Geburts- und Abwesenheitsdaten), fehlender Betreff, Platzbelegung und Kennungen N01–N20, Paar-IDs V01–V10, Paarplanung
- Abschnitt „Subagents“ in `CLAUDE.md` geprüft und entschieden, ihn zu behalten (nicht selbst geschrieben)

**Geprüft / korrigiert:**
- Alle Hinweise der Prüfskripte von Hand geprüft (Fehlalarme bei Namen, Telefonnummern, Datum); [ZEITPUNKT]-Regel zweimal präzisiert und 4 Ersetzungen rückgängig gemacht
- Claude-Vorschlag korrigiert: Kennungen nur gegen die Positivliste prüfen, nicht gegen das Muster [RKN]\d{2} (hätte Test-Kennungen durchgelassen)
- Fehlende Sicherung der alten Labels und versehentlich in Downloads gespeicherte Mappe entdeckt und behoben; Auto-Modus abgelehnt; Plugins nur projektweit statt global abgeschaltet

**Dateien:** `ENTSCHEIDUNGEN.md`, `WARNSIGNALE.md`, `CLAUDE.md`, `src/paarziehung.py`, `tests/test_paarziehung.py` (private Dateien in `privat/` nicht im Repo)

## 2026-12-12 – Präregistrierung und Durchführung der Paar-Ziehung

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Browser-Chat (Claude)
**Dauer:** ca. 2–3 h

**Was die KI gemacht hat:**
- Claude Code: Prüfungen vor der Ziehung: Skript seit d6a1988 unverändert, SHA-256 von Skript und Paardatei (nur „gleich“/„verschieden“), Ausgabedatei noch nicht vorhanden, Python-Version
- Claude Code: Entwürfe für Präregistrierung und Nachtrag in ENTSCHEIDUNGEN.md formuliert, SHA-256 der Ausgabedatei berechnet, zwei Commits angelegt und gepusht
- Claude Code: Startbefehl geklärt (`python -m src.paarziehung` laut Docstring; Skript hat keine Importe aus `src`)
- Claude Code: Abgleich E48:G57 (Blatt Nachrichten) mit Ziehung und Paardatei per Skript im Nur-Lese-Modus; Ausgabe nur Ergebnis, keine Inhalte
- Browser-Chat (Claude): Schritt-für-Schritt-Anleitung und Prompts für Claude Code; Optionen mit Vor- und Nachteilen zu Zusatzsatz, Abbruch-Regel und Veröffentlichung der Zuordnung; Wortlaut der Abbruch-Regel und des Satzes zu falscher Prüfsumme/unvollständiger Datei vorformuliert; Hinweis auf abweichenden Startbefehl; Zuordnung der Spalten von paare.xlsx zum Blatt Nachrichten; Hinweis auf schreibgeschütztes Öffnen

**Meine Eigenleistung:**
- Ziehung selbst und genau einmal ausgeführt (.venv aktiv, Python 3.12.10)
- Regeln entschieden: Ergebnis wird nicht verworfen oder wiederholt (Vorschlag von Claude Code); Abbruch-Regel und Regel für falsche Prüfsumme/unvollständige Datei aus vorgeschlagenen Optionen ausgewählt (Wortlaut vom Browser-Chat)
- Die 10 Entwicklungsvarianten (Platz 41–50) selbst aus paare.xlsx (schreibgeschützt geöffnet) in Entwicklung_Dezember.xlsx übertragen; Zuordnung vorher selbst mit der Paarplanung abgeglichen

**Geprüft / korrigiert:**
- Prüfsumme aus Commit bdcbdfd selbst mit der Präregistrierung verglichen; gekürzte Prüfsumme durch die vollständige ersetzen lassen
- Unterschied beim Startbefehl (Hinweis vom Browser-Chat) von Claude Code im Docstring prüfen lassen, dann python -m src.paarziehung gewählt
- Abgleich E48:G57 durch Claude Code: Prüfung meiner eigenen Übertragung, 0 Abweichungen

**Dateien:** `ENTSCHEIDUNGEN.md` (private Dateien in `privat/` nicht im Repo)

## 2026-12-13 – Labels der Entwicklungsvarianten, Domainliste und Abschlussprüfung

**Tool:** Claude Code (Claude Opus 5.5), Output-Stil: Learning; Browser-Chat (Claude Opus 5.5); ChatGPT (Codex)
**Dauer:** ca. 2,5 h

**Was die KI gemacht hat:**
- ChatGPT (Codex): vorhandene Labels und Belege aus `paare.xlsx` in das Blatt `Labels` der Hauptmappe übertragen und mit der Quelle abgeglichen; aus meinen Entscheidungen die Final-Mappe `Entwicklung_Dezember_final.xlsx` und `data/domains.csv` erstellt; Webprüfung der 15 echten Domains (13 direkt auf den offiziellen Websites, 2 anhand anderer Quellen) (Nachtrag 24.12.: Die aktuelle Mappe heißt `Entwicklung_Dezember.xlsx`. Eine Datei mit `_final` gibt es in `privat/` nicht mehr; ob sie umbenannt wurde, weiß ich nicht mehr.)
- Claude Code: Abschlussprüfung der Schritte 1–6 per Skript im Nur-Lese-Modus (Plätze/Kennungen, 30 Zellen E/F/G, 120 Label-/Belegzellen, 5 Belege wörtlich gefunden, Formeln und Formel-Cache, 30 Domains und Art der Veränderung, CSV-Bytes und 60 Felder, Git-Stand); Ausgabe ohne Inhalte
- Claude Code: fehlende Domain-Entscheidungen in `ENTSCHEIDUNGEN.md` und unversionierte CSV als offene Punkte gemeldet; Eintrag nach meinem Wortlaut eingefügt, CSV und Eintrag committet und gepusht (`7c7c1be`)
- Claude Code: `.gitattributes` (CSV immer mit LF) angelegt, Wirkung in einem frischen Checkout geprüft, committet und gepusht (`734b521`)
- Claude Code: Tag `testliste-v1` auf `7c7c1be` gesetzt und gepusht; die von mir erstellte `data/domains.csv.ots` geprüft (gestempelter Hash = CSV-Hash), committet und gepusht (`84402f2`)
- Browser-Chat: Commit-Bericht eingeordnet (ohne Repo-Zugriff, nicht selbst nachgeprüft); Behebung der CRLF-Warnung per `.gitattributes` empfohlen und die Zeile vorgegeben; darauf hingewiesen, dass die Git-Historie die Reihenfolge nicht fälschungssicher belegt; externen Zeitnachweis per OpenTimestamps und GitHub-Release vorgeschlagen

**Meine Eigenleistung:**
- Vorhandene Liste der 15 echten Domains inhaltlich geprüft und einschließlich der Subdomains bestätigt
- Lookalikes: Fragen von ChatGPT beantwortet, Änderungen vorgegeben, Vorschläge bestätigt oder korrigiert (u. a. „lerning“ → „learning“, Entscheidung für `.example`)
- Entscheidungen zur Domainliste getroffen: 15 direkte Paare, Subdomains erlaubt, UTF-8 ohne BOM, CSV vor `domains.py` einchecken
- OpenTimestamps-Stempel für `data/domains.csv` selbst über opentimestamps.org erstellt; GitHub-Release `testliste-v1` selbst angelegt

**Geprüft / korrigiert:**
- Berichtigung zum Eintrag vom 12.12.: Ich habe das von ChatGPT geschriebene Skript `uebertrage_paare.py` am 12.12. lokal ausgeführt. Das Skript hat Kennung, Betreff und Nachrichtentext der zehn Entwicklungsvarianten nach `Nachrichten!E48:G57` übertragen und alle 30 Zellen mit der Quelle abgeglichen. Der spätere Nur-Lese-Abgleich durch Claude Code war eine unabhängige Kontrolle. Am 13.12. übertrug ChatGPT die Labels und Belege in das Blatt `Labels`.
- Final-Mappe und CSV von ChatGPT unabhängig von Claude Code lokal prüfen lassen statt die Sollwerte zu übernehmen; 0 echte Abweichungen (ein gemeldeter Treffer bei `open.spoitfy.com` war ein Tippfehler im Prüfskript von Claude Code, nicht in der Mappe)
- Abweichender SHA-256 der Hauptmappe als reine Dateiabweichung eingeordnet (alle Zellen, Formeln und Cache-Werte gleich)
- Externer Zeitnachweis für `data/domains.csv` (SHA-256 `1245c66fdd1e5938bebfa8bc4578285e0a90989fc86a536fe6d6769b84b780fd`): OpenTimestamps (vorläufig, Upgrade folgt) und GitHub-Release `testliste-v1` auf `7c7c1be`

**Dateien:** `ENTSCHEIDUNGEN.md`, `data/domains.csv`, `.gitattributes`, `data/domains.csv.ots` (private Dateien in `privat/` nicht im Repo)

## 2026-12-18 – Regel-Engine: Festlegungen und Beginn der Zeitdruck-Regel

**Tool:** Claude Code (Claude Opus 5.5; Subagent `geruest-bauer`: Claude Sonnet), Output-Stil: Learning; Claude im Browser-Chat
**Dauer:** ca. 2 h

**Was die KI gemacht hat:**
- Claude Code (Opus): meine Festlegungen zur Regel-Engine als Eintrag für `ENTSCHEIDUNGEN.md` (2026-12-18) formuliert und eine Begründung vorgeschlagen; meine Kriterien für „nicht beurteilbar“ und die Wahl des Belegs (jeweils Option A) als Unterabschnitt eingefügt; auf die offenen Fragen „mehrere Belege“ und „Was zählt als Textende?“ hingewiesen; Commit-Befehle erklärt
- `geruest-bauer` (Sonnet): Gerüst `src/rules.py` angelegt (Konstanten, `zeitdruck` mit `TODO(human)`, nur Hinweise, keine Lösung) und `tests/test_rules.py` mit 33 Tests aus den Regeln und Abgrenzungen von `WARNSIGNALE.md` (erfundene Sätze und Codebuch-Beispiele, Beleg nicht wörtlich verglichen, keine Tests für „nicht beurteilbar“)
- Claude Code (Opus): Gerüst und Testsätze nachgelesen; meinen Zwischenstand getestet (21/33) und die 12 Fehler in drei Gruppen eingeordnet (Beugungen, Fristen, Abgrenzungen), mit Hinweisen statt Lösung
- Claude im Browser-Chat: auf Lücken in meinen Festlegungen hingewiesen (Felder getrennt, Zitat aus dem Original trotz IGNORECASE, Reihenfolge der Labels, mechanisches Kriterium für 'nicht beurteilbar', Präzisierung 'Aufforderung erkennbar'), Optionen zu 'nicht beurteilbar' und Belegwahl mit Empfehlung vorgeschlagen, Formulierung zum Textende vorgeschlagen, Regex (re.search, \b, IGNORECASE, group, |) Schritt für Schritt erklärt, Hinweise zur Kernlogik ohne fertige Lösung.

**Meine Eigenleistung:**
- Festlegungen zur Regel-Engine: getrennte Felder, Ausgabe (Label, Beleg), Beleg aus genau einem Feld in Originalschreibweise, Betreff [nicht sichtbar] überspringen, Reihenfolge Beleg → nicht beurteilbar → nicht vorhanden
- Mechanisches Kriterium für „nicht beurteilbar“ bei Zeitdruck (Frist-Anfang + [unleserlich]/Textende, mit Definition von „Textende“) und Wahl des Belegs bei mehreren Treffern
- Erste Kernlogik von `zeitdruck` selbst geschrieben: Feldauswahl, Regex für die Listenwörter mit Wortgrenzen und `re.IGNORECASE`, Beleg über `treffer.group()` (Commit `2ae8220`)

**Geprüft / korrigiert:**
- Entwurf des Eintrags gelesen und freigegeben; die von Claude vorgeschlagene Begründung bestätigt
- Vom Browser-Chat vorgeschlagene Präzisierung zum Textende geprüft und übernommen.

**Dateien:** `ENTSCHEIDUNGEN.md`, `src/rules.py`, `tests/test_rules.py`

## 2026-12-19 – Methodik-Review, Integritätsprüfung, Gerüste für Signale 2–6

**Tool:** Claude Code (Claude Opus 5.5; Subagenten `methodik-berater`: erst Fable, dann Opus; `pruefer`: Opus; `geruest-bauer`: Sonnet), Output-Stil: Learning; Claude im Browser-Chat
**Dauer:** ca. 1 h

**Was die KI gemacht hat:**
- Claude im Browser-Chat: Prompts für Methodik-Review, Prüfsummen-Prüfung und Gerüste formuliert; vorgeschlagen, die Methodik vor dem Einfrieren prüfen zu lassen, Fable wegen Usage-Credits durch Opus zu ersetzen und REGELAENDERUNGEN.md einzuführen (aus Schwäche 5B des Reviews); auf die ablaufende Anmeldung hingewiesen.
- `methodik-berater`: Erster Lauf mit Fable. Claude Code hatte ihn versehentlich angewiesen, eine Datei in `privat/` zu lesen, was seiner Rolle widerspricht. Ob er die Datei in privat/ vor dem Abbruch schon gelesen hatte, ist unklar. Der Lauf wurde abgebrochen, das Ergebnis nicht verwendet. Zweiter Lauf mit Opus, nur mit öffentlichen Dateien (`ENTSCHEIDUNGEN.md`, `WARNSIGNALE.md`, `README.md`, `src/`, `tests/`). Die Frage zu [nicht sichtbar] bekam er von Claude Code als Text, nur mit Zählungen. Ergebnis: Kritik der Methodik mit 5 Schwächen, jeweils mit Optionen und Empfehlung (privat gespeichert).
- `pruefer` (Opus): SHA-256-Liste für den Umzug auf den Laptop erstellt. Unabhängig geprüft: alle 9 eingefrorenen Dateien stimmen mit `ENTSCHEIDUNGEN.md` überein, nichts aus `privat/` oder `data/raw/` ist in Git (auch nicht in der Historie), alle Tests außer den 12 erwarteten roten in `test_rules.py` sind grün.
- `geruest-bauer` (Sonnet): Gerüste für 5 Signale in `src/rules.py` angelegt (`TODO(human)` mit Hinweisen, keine Regex, keine Wortlisten). Dazu 105 Tests in 5 Testdateien: Beispiele aus `WARNSIGNALE.md` und 41 markierte, selbst erfundene Sätze aus dem Umfeld Schule/Verein, keine Tests für „nicht beurteilbar“. 13 Auslegungsfragen gemeldet.
- Claude Code (Opus): Modell des `methodik-berater` in Agent-Datei und `CLAUDE.md` umgestellt. Gerüste und Tests nachgeprüft (Diff gelesen, nach Bank-/PayPal-/Shop-Formulierungen gesucht). Nachtrag zum 29.11. und `REGELAENDERUNGEN.md` formuliert, dabei die Regel „Eintrag vor dem Commit“ vorgeschlagen. Commit-Befehle erklärt.

**Meine Eigenleistung:**
- Entschieden, die Methodik prüfen zu lassen (Vorschlag Browser-Chat), mit welchen Grenzen und mit Opus statt Fable.
- Erklärung für '10/20 mit Betreff' (Vermutung des Methodik-Beraters) geprüft anhand privat/radar-check.md.
- Entschieden, REGELAENDERUNGEN.md einzuführen (Vorschlag Browser-Chat), und den Aufbau festgelegt; '19 von 20' öffentlich zu nennen und die Regel 'Eintrag vor dem Commit' zu behalten.
- Umfang der Gerüste festgelegt: nur Beispiele aus dem Codebuch oder selbst erfunden, noch keine Tests für „nicht beurteilbar“, die Kriterien lege ich pro Signal selbst fest. Die Kernlogik der Signale 2–6 schreibe ich selbst (noch offen)

**Geprüft / korrigiert:**
- Den Widerspruch zur Agent-Rolle (Zugriff auf `privat/`) hat Claude Code selbst gemeldet. Ich habe entschieden, den Lauf abzubrechen und ohne `privat/` neu zu starten
- Nachtrag und `REGELAENDERUNGEN.md` vor dem Commit gelesen und freigegeben
- Noch offen: die 105 neuen Tests (vor allem die 13 Auslegungsfragen) selbst prüfen, bevor ich die Regeln schreibe. Über die Empfehlungen aus dem Methodik-Review habe ich noch nicht entschieden

**Dateien:** `.claude/agents/methodik-berater.md`, `CLAUDE.md`, `src/rules.py`, `tests/test_drohung.py`, `tests/test_dateneingabe_login.py`, `tests/test_anrede.py`, `tests/test_gewinn.py`, `tests/test_rechtschreibung.py`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md` (private Dateien in `privat/` nicht im Repo)

## 2026-12-23 – Kontrolle nach dem Umzug, Zeitdruck-Regel erweitert

**Tool:** Claude Code (Claude Opus 5.6), Output-Stil: Learning; Browser-Chat (Claude Opus 5.5)
**Dauer:** ca. 1,5 h

**Was die KI gemacht hat:**
- Claude Code: Stand nach dem Umzug auf den Laptop nur lesend geprüft (Git, Tests, Dokumente), die 12 roten Zeitdruck-Tests in Gruppen eingeteilt, eine Reihenfolge empfohlen und Denkfragen zu Wortgrenzen und `re.search` gestellt, ohne Lösung
- Claude Code: Regex, Regeländerungen und das ganze Projekt nur lesend kontrolliert, dazu ein temporäres Prüfskript mit 25 frei erfundenen Sätzen geschrieben (nicht im Repo). Ergebnis: 16 Punkte, u. a. Fehlalarme ohne Aufforderung („ab sofort“), übersehene Formen, „nicht beurteilbar“ fehlt im Code, „sofortige“ fehlte im Codebuch, Auswertungsplan fehlt
- Browser-Chat: Schritt für Schritt erklärt, was `\b` und `?` bewirken und dass man Gruppen verschachteln kann, ohne die Lösung zu geben; gefragt, ob „sofortige“ und welche Endungen zählen sollen; bei „bis Mitternacht“ und „heute noch“ auf mögliche Fehlalarme hingewiesen
- Browser-Chat: korrigierten Code-Block zum Einfügen gegeben (meine alte Struktur mit meiner neuen Regex), weil mir beim Einfügen die Zeile `if treffer:` verloren gegangen war; bemerkt, dass ich eine Zeile zuerst in die falsche Datei eingefügt hatte, und `git restore` zum Reparieren gezeigt
- Browser-Chat: in `REGELAENDERUNGEN.md` die Formulierung für den Anlass („Codebuch; ‚sofortige‘: eigene Entscheidung“) und den Wortlaut der ergänzten Anlass-Regel vorgegeben; den Prompt für die Gesamtkontrolle geschrieben

**Meine Eigenleistung:**
- Regex-Teilstücke für Zeitdruck selbst geschrieben: gebeugte Formen, „sofortige“ und die Zeile mit den sieben festen Wendungen für kurze Fristen (Commits `d526b22`, `659bc1b`)
- Die sieben Wendungen selbst vorgeschlagen; entschieden, „sofortige“ als gleichbedeutend zu zählen und „bis Mitternacht“ und „heute noch“ wegzulassen
- Einträge in `REGELAENDERUNGEN.md` (bis auf die oben genannten Formulierungen) und die Codebuch-Zeilen zu „sofortige“ und den Fristen-Wendungen selbst formuliert (Commit `b85d2c8`)

**Geprüft / korrigiert:**
- Berichtigung zum Commit `d526b22`: Der Co-Autor-Vermerk nennt „Claude Opus 5.6“. Richtig wäre der Browser-Chat mit Claude Opus 5.5, der den Vermerk auch vorgeschlagen hat
- Codebuch und Regel angeglichen, weil „sofortige“ nur im Code stand (Hinweis von Claude Code)
- Teststand: 45 grün, 112 rot (vorher 40 und 117). Bei Zeitdruck sind noch 7 Tests rot, die übrigen 105 gehören zu den noch nicht geschriebenen Signalen 2–6
- Kontrollpunkt 22.12. nicht erfüllt (Regel-Engine unfertig), Stufe 2 und 3 deshalb auf nach dem 10.01. verschoben
- Noch offen: Fristen mit Zahlen, Abgrenzungen, „nicht beurteilbar“, Tests für die neuen Formen, Abgleich der Entwicklungslabels mit dem erweiterten Codebuch

**Dateien:** `src/rules.py`, `REGELAENDERUNGEN.md`, `WARNSIGNALE.md`

## 2026-12-24 – Zeitdruck-Labels mit dem erweiterten Codebuch abgeglichen

**Tool:** Browser-Chat (Claude Opus 5.6); ChatGPT (Codex)
**Dauer:** ca. 2 h

**Was die KI gemacht hat:**
- ChatGPT (Codex): bei der Prüfung der Zeitdruck-Labels (Entwicklungsmenge) die Suche nach vier Wendungen und den Vergleich mit dem Codebuch unterstützt; hatte dabei Zugriff auf die private Mappe
- Browser-Chat: Schritt für Schritt durch die Label-Prüfung und die Klärung des Dateinamens geführt; Formulierungen für das KI-Protokoll vorgeschlagen
- Browser-Chat: Aufbau der Tests erklärt, Gerüst für den ersten neuen Test und Namensvorschläge gegeben; auf Fehlalarme bei Fristen für den Absender hingewiesen; zwei Möglichkeiten für bekannte Grenzen (rot lassen oder `xfail`) erklärt und `xfail` empfohlen

**Meine Eigenleistung:**
- Alle vier Suchbegriffe und die betreffenden Abschriften danach selbst am Codebuch geprüft: gleiches Ergebnis, keine Labels geändert
- Sechs Tests für die neuen Zeitdruck-Formen geschrieben (den ersten mit Gerüst, die anderen ohne), alle Beispielsätze selbst erfunden
- Fehlalarm bei einer Frist für den Absender mit eigenem Satz vorhergesagt und mit einem Test nachgewiesen
- Entschieden, bekannte Grenzen mit `xfail` zu markieren, und die Begründung selbst formuliert

**Geprüft / korrigiert:**
- Nachtrag zum Dateinamen der Final-Mappe im Eintrag vom 13.12. ergänzt

**Dateien:** `AI_USAGE.md`, `.gitignore`, `tests/test_rules.py`, `ENTSCHEIDUNGEN.md`

## 2026-12-25 – Zeitdruck: Verneinung mit „nicht“

**Tool:** Browser-Chat (Claude Opus 5.6); ChatGPT
**Dauer:** ca. 1 h

**Was die KI gemacht hat:**
- Browser-Chat: `re.finditer`, `start()`, `continue` und `" ".join(….split())` an Beispielen mit anderen Wörtern erklärt, darunter eine Prüfung mit `endswith`; Gerüst für den neuen Test gegeben; Eintrag in `REGELAENDERUNGEN.md` vorformuliert
- ChatGPT: Vorschläge zum Code gemacht, u. a. eine erste Fassung der Prüfung mit der Regex `\s+$`; diese Fassung habe ich nicht behalten
- Browser-Chat: bei der Regel für „empfehlen dringend“ anhand eines anderen Beispiels erklärt, wie sich zwei Bedingungen mit `and` verbinden und mehrere Wortformen mit `endswith()` prüfen lassen
- ChatGPT: bei der Regel für „empfehlen dringend“ die beiden von mir formulierten Bedingungen zu einer vollständigen `if`-Zeile zusammengesetzt, die ich übernommen habe, und anschließend Einrückung und fehlende Codezeilen überprüft

**Meine Eigenleistung:**
- Suche auf alle Treffer umgebaut und die Prüfung auf „nicht“ nach den Hinweisen selbst geschrieben (begonnen am 24.12. abends)
- Entschieden, dass auch mehrere Leerzeichen und Zeilenumbrüche nach „nicht“ zählen, und die Begründung formuliert
- Testsatz mit Zeilenumbruch selbst erfunden
- Regel für „empfehlen dringend“ mit Hinweisen von Claude und Unterstützung von ChatGPT bei der Umsetzung der Bedingung entwickelt. Entschieden, dass sie nur für „dringend“ gilt, weil es die Empfehlung verstärkt, während „sofort“ einen zeitlichen Handlungsdruck ausdrückt

**Geprüft / korrigiert:**
- Zeitdruck-Tests: 34 grün, 6 rot, 1 bekannte Grenze (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_rules.py`, `REGELAENDERUNGEN.md`

## 2026-12-25 und 26 – Vorarbeit in der Kopie (Stufe 1 bis 5)

**Tool:** Claude Code. Hauptsitzung (Opus 5.6); Subagenten `geruest-bauer` (Sonnet 5.6), `pruefer` und `methodik-berater` (Opus 5.6); ChatGPT (Bewertung der Analyse und Entscheidungen zu Signal 2–6)
**Dauer:** ca. 2 h (meine Zeit)

**Was die KI gemacht hat (alles im Ordner `phishing-check-vorarbeit`, nichts committet):**
- Gerüste, Ein-/Ausgabe, Startprogramme und Tests: Sprachmodell-Anbindung, Anwenden, Domain-, Link- und Dateinamen-Teil (ohne die Regeln), Diagramme, E-Mail-Dateien, ein Gesamtbefehl und eine Übersicht, was noch fehlt
- **Die Auswertung mit den Formeln programmiert** (`src/evaluate.py`). Das hatte ich am 25.12. ausdrücklich erlaubt, abweichend von `CLAUDE.md`
- Excel-Export und Prüfung der Abschriften, Web-App für den Stand, VirusTotal-Abfrage (nur mit Ersatz getestet)
- Dokumente in `docs/`: Erklärungen, Arbeitsblätter, Regex-Übungen, Jury-Fragen, Materialsammlung, Vorlage für die Langfassung (Leitfragen), Zeitplan, Datenschutz-Prüfung, offene Fragen, Übernahme-Anleitung, Entwürfe für Projektdateien; dazu `BERICHT.md` und `STATUS.md`
- Web-Recherche zu Quellen und Jugend-forscht-Vorgaben
- Lückensuche im ganzen Projekt am 26.12. (18 Läufe des Subagenten `pruefer`): Ergebnis sind 15 Punkte in `docs/luecken.md`; dabei gefundene Fehler im Excel-Export hat Claude Code behoben
- Claude Code: Analyse der Signale 2–6 am 25.12.: die 105 Tests geprüft, mögliche Fehlalarme, fehlende Testfälle und Unklarheiten im Codebuch gemeldet und Vorschläge für die Regeln gemacht
- ChatGPT: mich anschließend bei der Bewertung dieser Analyse und bei den Entscheidungen dazu unterstützt
- ChatGPT: meine selbst notierten Angaben zum Aufbau der Excel-Mappe (E1–E6) sprachlich überarbeitet und geordnet. Inhalt und Festlegungen stammen von mir; die Mappe wurde dabei weder hochgeladen noch geöffnet (früherer Zugriff von Codex auf die Mappe: siehe Einträge vom 13.12. und 24.12.)

**Was ich entschieden habe:**
- Die KI darf die Auswertung mit Formeln programmieren
- Fünf Entscheidungen zur Auswertung: Umgang mit "nicht beurteilbar" im Label und bei den Verfahren, Abdeckungsrate, Nenner null, Durchschnitt (Wortlaut: `docs/entwuerfe/ENTSCHEIDUNGEN-eintrag.md`)
- Antworten E1 bis E6 zur Excel-Mappe (was der Export prüft und was nie weitergegeben wird)
- Drohung (vorläufig): Zwischen Aufforderung und Nachteil muss eine sprachliche Verknüpfung bestehen; Umsetzung steht noch aus
- Anrede (vorläufig): Es zählt nur der Nachrichtentext, nicht der Betreff; Umsetzung steht noch aus

**Meine Eigenleistung bleibt und ist noch offen:**
- Regeln in `src/rules.py`: Zeitdruck fertig machen, Signale 2 bis 6
- `pruefe_domain`, `pruefe_link`, `pruefe_dateiname`; vorher die Testlisten `links.csv` und `dateinamen.csv`
- Prompt und JSON-Format (`prompt_bauen`, `antwort_lesen`)
- Offene Fragen zur Methodik und zur Excel-Mappe, Text der Langfassung
- Ich habe den Code teilweise verstanden. Um die Formeln und den gesamten Ablauf erklären zu können, muss ich mich noch weiter einarbeiten.

**Vorweggenommen:** `src/mail_pruefen.py` enthält die KI-Funktion `domain_aus_ziel`. Sie erledigt einen Teil dessen, was ich für `pruefe_link` selbst überlegen sollte. Ob ich sie dort benutze: noch offen, Entscheidung nach eigener Prüfung der Funktion.

**Geprüft / korrigiert:**
- Unabhängige `pruefer`-Agenten haben die Teile gegengeprüft und absichtliche Fehler in Kopien eingebaut; Funde wurden behoben, nicht alle (Reste in `BERICHT.md` und `STATUS.md`)
- Mehrere Läufe brachen ab (Nutzungsgrenze, geschlossenes Fenster), zum Teil fälschlich als "completed" gemeldet; der echte Stand wurde nachgesehen und das Fehlende nachgeholt
- Teststand am 26.12., 9:40 Uhr: 798 grün, 197 rot (warten auf meine Regeln), 31 übersprungen, 1 bekannte Grenze (`xfail`)
- Endstand am 26.12.: 868 grün, 197 rot (warten auf meine Regeln), 31 übersprungen, 1 bekannte Grenze (`xfail`)
- Von mir selbst geprüft: Die Programmteile der Vorarbeit habe ich noch nicht vollständig selbst überprüft.

**Grenzen:**
- Nie mit der echten Excel-Mappe, einer echten API (Sprachmodell, VirusTotal) oder echten Mails ausprobiert; Excel selbst wurde nicht gestartet
- Grüne Tests zeigen nur, dass das Gerüst funktioniert, nichts über die Erkennung
- Quellen nur in den Kernteilen gelesen (eine nur als Zusammenfassung); vor dem Zitieren muss ich sie selbst lesen
- Bei frühen Proben wurde Python aus der `.venv` des Nachbarordners benutzt, bevor ich es erlaubt hatte (laut `BERICHT.md` nur ausgeführt, nichts geändert)

**Dateien (neu):** `src/`, `tests/`, `app/`, `tools/`, `docs/`, `app-starten.bat`, `BERICHT.md`, `STATUS.md`. Dateien, die schon in Git waren, wurden nicht geändert.

## 2026-12-26 – Zeitdruck-Regel erweitert, KI-Protokoll nachgetragen

**Tool:** Browser-Chat und Claude-Projekt (Claude Opus 5.6); ChatGPT
**Dauer:** ca. 2 h vormittags, ca. 1 h abends

**Was die KI gemacht hat:**
- Browser-Chat: Optionen mit Empfehlung gegeben, Regex-Werkzeuge an fachfremden Beispielen erklärt, Testgerüste und ein Gerüst mit Lücken für die Fristen-Regex gegeben, Tabellenzeilen für `REGELAENDERUNGEN.md` formuliert, einen Einrückungsfehler und eine fehlende Funktion gefunden
- ChatGPT: Hilfestellungen und Erklärungen gegeben (u. a. zu `frist_ist_kurz`), meine selbst geschriebenen Codeabschnitte zusammengestellt, geprüft und bei Bedarf verbessert
- Claude-Projekt (abends): Gerüst für den Test „Zeitdruck-Wort mit abgebrochener Frist“ gegeben, Schritt für Schritt durch Test, Commit und KI-Protokoll geführt; Protokolltexte vom 25. und 26.12. aus meinen Notizen und Antworten formuliert

**Meine Eigenleistung:**
- Regeln für „dringend empfehlen“, „letzte Erinnerung“, Fristen mit Zahlen und „nicht beurteilbar“ geschrieben, mit der oben genannten Unterstützung
- Alle Entscheidungen zu diesen Regeln selbst getroffen und begründet (siehe `REGELAENDERUNGEN.md`); die Grenze von 2880 Minuten selbst vorgeschlagen
- Alle Testsätze selbst erfunden, auch den Satz für den neuen Test am Abend

**Geprüft / korrigiert:**
- Zeitdruck-Tests: 45 grün, 0 rot, 3 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_rules.py`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-27 – Entscheidungen zu den Signalen 2–6, Regel für die Anrede

**Tool:** Claude Code (Claude Opus 5.6), Output-Stil: Default; Claude im Chat (claude.ai)
**Dauer:** ca. 2,5 h

**Was die KI gemacht hat:**
- Claude im Chat: die Fragen zu den Regeln gestellt und den Auftrag für Claude Code geschrieben
- Claude im Chat: die Begründung, warum Claude Code den Code schreibt, aus meinen Nachrichten zusammengestellt
- Claude im Chat: mich durch die Schritte geführt und mir bei den drei Verständnisfragen Tipps gegeben
- Claude Code: meine Antworten aus dem Fragenkatalog in `ENTSCHEIDUNGEN.md` eingetragen und auf Widersprüche geprüft
- Claude Code: vier Änderungen am Codebuch zur Anrede formuliert
- Claude Code: den Code der Regel `unpersoenliche_anrede` und die Hilfsfunktion für Umlaute geschrieben, dazu alle neuen Tests
- Claude Code: kleine Details der Regel vorgeschlagen, die ich bestätigt habe (siehe `REGELAENDERUNGEN.md`)
- Testsätze (16 neue zur Anrede): 5 unverändert aus dem Fragenkatalog, 3 aus dem Fragenkatalog von Claude Code ergänzt, 7 neu von Claude Code (einer davon aus der dritten Verständnisfrage), 1 (Nr. 13) mit einer Änderung, die Claude im Chat vorgeschlagen hat und die ich übernommen habe

**Meine Eigenleistung:**
- Entschieden, wie die Regel arbeitet, und die Gründe formuliert, auch für „Herzlich willkommen“ vor einer persönlichen Anrede
- Entschieden, dass Claude Code den Code der Signale 2–6 schreibt
- Änderungen am Codebuch und alle 15 Testsätze der Tabelle geprüft
- Drei Verständnisfragen zum Code mit Tipps in eigenen Worten beantwortet

**Geprüft / korrigiert:**
- Anrede: 30 Tests grün. Zeitdruck unverändert: 45 grün, 3 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_anrede.py`, `tests/test_hilfsfunktionen.py`, `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `CLAUDE.md`, `.claude/agents/geruest-bauer.md`, `AI_USAGE.md`

## 2026-12-27 – Regel für Gewinn, Labels zu Anrede und Gewinn geprüft

**Tool:** Claude Code (Claude Opus 5.6), Output-Stil: Default; Claude im Chat (claude.ai)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: mit kleinen lokalen Programmen in der Entwicklungsmenge nach Mails gesucht, deren Labels zu Anrede oder Gewinn betroffen sein könnten (Ausgabe nur Kennungen und Zahlen)
- Claude Code: fünf Änderungen am Codebuch zu Gewinn formuliert
- Claude Code: den Code der Regel `gewinn`, die gemeinsamen Hilfsfunktionen und alle neuen Tests geschrieben
- Claude Code: vier Wörter für die Liste der Handlungen, die Kosten-Ausnahme und kleine Details vorgeschlagen, die ich bestätigt habe (siehe `REGELAENDERUNGEN.md`)
- Claude im Chat: mich durch die Schritte geführt, die Codebuch-Änderungen und Testsätze gegengelesen und mir bei den Verständnisfragen Tipps gegeben
- Claude im Chat: die Einschränkung bei „empfehlen“ und den Testsatz mit der Gebühr vorgeschlagen; beides habe ich übernommen
- Claude im Chat: Prüffragen für die unsicheren Labels R09 und R10 gestellt
- Testsätze (18 neue zu Gewinn): 8 unverändert aus dem Fragenkatalog, 1 daraus ergänzt, 1 aus meiner Antwort W21, 7 von Claude Code, 1 (Gebühr) von Claude im Chat

**Meine Eigenleistung:**
- Entschieden, wie die Regel arbeitet, und die Gründe formuliert
- Änderungen am Codebuch und alle Testsätze geprüft
- Bemerkt, dass Test Nr. 5 den Vorrang des Betreffs gar nicht prüft, und die Änderung vorgeschlagen
- Festgelegt, dass die Kosten-Ausnahme nur gilt, wenn sich der Betrag wirklich auf die Kosten bezieht
- Labels selbst nachgesehen: sechs Mails zur Anrede und sieben zu Gewinn (R08, R09, R10, R11, K11, K27, N06). Alle Labels passen und bleiben unverändert
- Drei Verständnisfragen mit Tipps in eigenen Worten beantwortet. Bei Frage 3 lag meine Vermutung über die Regel falsch, das richtige Label habe ich aber erkannt

**Geprüft / korrigiert:**
- Fehler (Claude Code): nannte sieben Mails statt sechs, von Claude im Chat bemerkt
- Fehler (Claude Code): Die erste Fassung der Regel hing bei sehr langen Texten, vor der Übergabe gefunden und behoben
- Gewinn: 35 Tests grün

**Dateien:** `src/rules.py`, `tests/test_gewinn.py`, `tests/test_hilfsfunktionen.py`, `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-27 – Regel für Dateneingabe oder Login, Labels geprüft

**Tool:** Claude Code (Claude Opus 5.6), Output-Stil: Default; Claude im Chat (claude.ai)
**Dauer:** ca. 45 Minuten

**Was die KI gemacht hat:**
- Claude Code: 14 Änderungen am Codebuch formuliert
- Claude Code: den Code der Regel `dateneingabe_login` und alle neuen Tests geschrieben
- Claude Code: die Wörter für Veranstaltungen ausgewählt und kleine Details vorgeschlagen, die ich bestätigt habe (siehe `REGELAENDERUNGEN.md`)
- Claude Code: mit einem kleinen lokalen Programm in der Entwicklungsmenge nach Mails gesucht, deren Labels betroffen sein könnten (Ausgabe nur Kennungen und Zahlen)
- Claude im Chat: Codebuch-Änderungen und Testsätze gegengelesen, bei Nr. 3 der Codebuch-Änderungen das „z. B.“ vorgeschlagen und „Wir bitten Sie“ empfohlen
- Claude im Chat: Prüffragen zu den Labels gestellt und mir Tipps bei den Verständnisfragen gegeben, bei Frage 2 auch den Beleg
- Testsätze (17 neue zu Login): 9 aus dem Fragenkatalog ergänzt, geändert oder zusammengesetzt, 2 aus meinen Antworten (L17, L19) ergänzt, 1 aus dem Arbeitsauftrag, 5 von Claude Code (einer davon aus der dritten Verständnisfrage)

**Meine Eigenleistung:**
- Entschieden, wie die Regel arbeitet, und die Gründe formuliert, auch für Buttons am Textende
- Änderungen am Codebuch und alle 15 Testsätze der Tabelle geprüft
- Entschieden, dass „Wir bitten Sie“ ergänzt wird und „Website“ eine bekannte Grenze bleibt
- 26 Entwicklungsmails selbst nachgesehen und zwei Labels nach dem Codebuch geändert (N12, K27)
- Drei Verständnisfragen mit Tipps beantwortet

**Geprüft / korrigiert:**
- Zwei Fehler der ersten Fassung hat Claude Code mit erfundenen Probesätzen gefunden und behoben
- Login: 40 Tests grün, 1 bekannte Grenze (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_dateneingabe_login.py`, `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-27 und 28 – Regel für Drohung, Labels geprüft, Entscheidungen bis zur Abgabe

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat; ChatGPT (GPT-6.3 Astra)
**Dauer:** zusammen mit Rechtschreibung ca. 2,5 Stunden (von mir geschätzt)

**Was die KI gemacht hat:**
- Claude Code: elf Änderungen am Codebuch zu Drohung formuliert, den Code der Regel `drohung` und alle neuen Tests geschrieben, zusätzliche Probesätze geprüft
- Claude Code: eine Wortliste (Befehle ohne „-e“) und sechs kleine Details vorgeschlagen, die ich bestätigt habe (siehe `REGELAENDERUNGEN.md`)
- Claude Code: mit einem kleinen lokalen Programm in der Entwicklungsmenge nach Mails gesucht, deren Labels betroffen sein könnten (Ausgabe nur Kennungen und Zahlen)
- Claude Code: einen Katalog mit 49 Fragen und danach 17 Rückfragen gestellt, jeweils mit Empfehlungen; dazu Wortlisten, sieben Codebuch-Änderungen und 15 Testsätze zur Rechtschreibung vorgeschlagen und die neuen Einträge in `ENTSCHEIDUNGEN.md` aus meinen Antworten zusammengestellt
- Claude Code: zwei kleine lokale Programme für zwei Vergleiche (A und B) von 19 Drohungs-Labels mit ChatGPT geschrieben und mit erfundenen Daten getestet (sie liegen nur lokal)
- Claude Code: den Auftrag für Vergleich B und den Eintrag zu beiden Vergleichen in `ENTSCHEIDUNGEN.md` entworfen, ebenfalls empfohlen, in B dieselben Mails zu nehmen, und zwei Sätze zu den Einschränkungen vorgeschlagen (nichts über echte legitime Mails; am 27.12. waren auch die neun privaten Mails dabei)
- Claude Code: die Label-Wörter der Entwicklungsmappe gezählt (nur Wörter und Anzahlen, Ergebnis: keine Schreibvarianten)
- ChatGPT: am 27.12. die 28 Nachrichten zu Drohung geprüft, bevor ich sie selbst noch einmal geprüft habe. Bei N07 wich ChatGPT von meinem Label ab. Ich weiß nicht mehr genau, ob ich bei meiner ersten Prüfung schon von der Abweichung wusste. Bei der erneuten Prüfung am 28.12. wusste ich davon. Ich bin auch nicht sicher, ob ChatGPT am 27.12. meine Labels kannte. Deshalb werte ich diesen Vergleich nicht als unabhängige Prüfung
- ChatGPT (GPT-6.3 Astra, Einstellung „High“): am 28.12. in Vergleich A und B, in zwei getrennten temporären Chats, je 19 Entwicklungstexte für das Signal Drohung gelabelt. A und B stimmen bei allen 19 überein. Mit meinen Labels stimmen A und B je bei 18 von 19 überein, Abweichung nur bei N15. Die 18 von 19 gelten für meine Labels vor der Änderung an N15
- ChatGPT: meine Antworten auf den Fragenkatalog zusammengestellt und meine Begründungen stilistisch, aber nicht inhaltlich umformuliert
- Claude im Browser-Chat: Tipps zu den drei Verständnisfragen gegeben, den Ersatzsatz für Test Nr. 12 vorgeschlagen und zwei Ergänzungen der Regel empfohlen („keine Rückmeldung“, „weiterhin“)
- Claude im Browser-Chat: Empfehlungen und Hinweise zu Entscheidungen, Zeitplan und Testsätzen gegeben, die F1-Formel und Testsatz 16 zur Rechtschreibung vorgeschlagen, den Prompt für den Vergleich mit ChatGPT und den Protokolltext zu den Labels formuliert, meine Antworten auf Widersprüche geprüft und ergänzt
- Claude im Browser-Chat: mir die Möglichkeiten für Vergleich A und B erklärt und empfohlen, in B dieselben Mails zu nehmen, die privaten Mails wegzulassen und die Nummer in N14 zu ersetzen
- Claude Code: beim Eintragen des Ergebnisses drei Aussagen vorgeschlagen, die ich übernommen habe: Das Ergebnis wird nicht mit dem neuen Label neu berechnet; N15 war bei der Prüfung der 28 Mails noch unverändert geblieben; nachgeprüft habe ich nur die Abweichung, gleiche Fehler bleiben unbemerkt
- Claude im Browser-Chat: mir zu N15 drei Prüffragen gestellt und meine Begründung bestätigt
- Testsätze (17 neue zu Drohung): 3 aus dem Fragenkatalog, 6 daraus zusammengesetzt oder ergänzt, 5 von Claude Code, 1 mit Ersatzsatz von Claude im Browser-Chat, 2 von Claude Code nach meinen Ergänzungen

**Meine Eigenleistung:**
- Entschieden, wie die Regel arbeitet, auch beim auslaufenden Abo und bei Strafgebühren
- Änderungen am Codebuch und Testsätze geprüft
- 28 Entwicklungsmails selbst nachgesehen und das Label von N07 von „vorhanden“ zu „nicht vorhanden“ geändert. Anlass war die Abweichung von ChatGPT, entschieden habe ich selbst
- Drei Verständnisfragen mit Tipps beantwortet
- Über die Fragen aus dem Katalog entschieden, meist nach der Empfehlung von Claude Code
- Über Umfang, private Mails, die Nummer in N14 und die Freigabe für die Vergleiche A und B entschieden, nach den Empfehlungen von Claude; die 19 Texte selbst auf persönliche Angaben geprüft und die Nummer in N14 selbst ersetzt
- N15 nach dem Codebuch selbst noch einmal geprüft und das Label für Drohung von „nicht vorhanden“ zu „vorhanden“ geändert, mit Beleg. Anlass war die Abweichung von ChatGPT, entschieden habe ich selbst

**Geprüft / korrigiert:**
- Zwei Fehler der ersten Fassung hat Claude Code mit Tests und erfundenen Probesätzen gefunden und behoben
- Drohung: 42 Tests grün, 1 bekannte Grenze (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_drohung.py`, `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`, `CLAUDE.md`, `README.md`, `requirements.txt`, `.claude/skills/auswertung/SKILL.md`

## 2026-12-28 – Regel für Rechtschreibung und Grammatik

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat
**Dauer:** im Eintrag zu Drohung enthalten (zusammen ca. 2,5 Stunden, von mir geschätzt)

**Was die KI gemacht hat:**
- Claude Code: den Code der Regel `rechtschreibung` und alle neuen Tests geschrieben, dazu 79 erfundene Probesätze geprüft
- Claude Code: Wortlisten vorgeschlagen, die ich bestätigt habe (12 falsche Schreibweisen stammen aus meinen Antworten), und kleine Details beim Umsetzen festgelegt, von mir bestätigt (siehe `REGELAENDERUNGEN.md`)
- Claude Code: vorgeschlagen, „eben“ und „schon“ als Ausnahmen beim fehlenden Komma aufzunehmen
- Claude Code: mit einem kleinen lokalen Programm in der Entwicklungsmenge nach Mails gesucht, deren Labels von den Änderungen am Codebuch betroffen sein könnten (Ausgabe nur Kennungen und Zahlen)
- Claude im Browser-Chat: mir zu den drei Verständnisfragen Tipps gegeben
- Claude im Browser-Chat: vorgeschlagen, „eben“ und „schon“ nur direkt vor „weil“ als Ausnahme zu behandeln und „Weißt du schon ob du kommst?“ als Test aufzunehmen
- Testsätze (19 neue): 15 von Claude Code vorgeschlagen, 1 von Claude im Browser-Chat („z.B.“), 2 von Claude Code zu „eben weil“ und „schon weil“, 1 zu „schon ob“ (Satz von Claude Code, als Test von Claude im Browser-Chat vorgeschlagen)

**Meine Eigenleistung:**
- Entschieden, welche Fehler die Regel prüft und welche sie übersehen darf
- 16 Testsätze freigegeben, bevor der Code geschrieben wurde
- Drei Verständnisfragen mit Tipps beantwortet
- Die Stelle in N07 selbst nachgesehen; das Label bleibt unverändert
- Entschieden, „eben“ und „schon“ nur direkt vor „weil“ als Ausnahmen aufzunehmen; die Testsätze dazu bestätigt

**Geprüft / korrigiert:**
- Meine drei Antworten hat Claude Code mit der Regel verglichen, alle stimmen
- Rechtschreibung: 41 Tests grün, 2 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_rechtschreibung.py`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-28 – Unabhängige Prüfung der Regeln 2–6 und Fehlerbehebung

**Tool:** Claude Code (Claude Opus 5.6) mit dem Subagenten `pruefer` (Opus)
**Dauer:** weniger als 30 Minuten (von mir angegeben), nicht in den 2,5 Stunden für Drohung und Rechtschreibung enthalten; zusammen knapp 3 Stunden

**Was die KI gemacht hat:**
- `pruefer`: den Code der Signale 2–6 mit Codebuch und Entscheidungen verglichen und mit 195 erfundenen Probesätzen geprüft, ohne Maildateien zu öffnen und ohne etwas zu ändern. Ergebnis: 14 Verstöße gegen meine Entscheidungen und 14 nicht dokumentierte Fehlalarme. Die Fehler steckten in dem Code, den Claude Code geschrieben hat
- Claude Code: die Beispiele des `pruefer` nachgestellt, 33 neue Tests geschrieben (22 davon waren vor der Korrektur rot, 11 sind Gegenproben) und 13 der 14 Verstöße behoben
- Claude Code: alte und neue Fassung mit weiteren erfundenen Sätzen verglichen. Dabei fiel eine eigene Zusatzkorrektur auf, die richtige Treffer verhindert hätte; sie wurde wieder entfernt
- Claude Code: empfohlen, zuerst nur die Verstöße zu beheben und die nicht dokumentierten Fehlalarme einzeln zu entscheiden
- Claude Code und Claude im Browser-Chat: für die 14 nicht dokumentierten Fehlalarme und drei weitere Fragen empfohlen, was behoben wird und was eine bekannte Grenze bleibt
- Claude Code: die sieben ausgewählten Fälle umgesetzt, mit 16 weiteren Tests (8 vorher rot, 8 Gegenproben)
- Claude Code: darauf hingewiesen, dass „doch“ und „also“ auch nach einem Komma richtig sein können, die Ausnahme empfohlen und mit zwei Tests umgesetzt (beide vorher rot)

**Meine Eigenleistung:**
- Entschieden, dass nur die Verstöße gegen meine Entscheidungen behoben werden und dass meine Entscheidungen dabei unverändert bleiben
- Vorgegeben, dass zu jedem Fall zuerst ein roter Test geschrieben wird, ähnliche Fälle mitgeprüft werden und Claude Code nachfragt, wenn eine Korrektur mehr ändern würde
- Die ersten 33 und die 16 weiteren Tests gelesen und bestätigt
- Über alle 17 Fälle entschieden: sieben beheben, zehn bleiben als bekannte Grenze oder unverändert
- Entschieden, „doch“ und „also“ auch direkt nach einem Komma auszunehmen

**Geprüft / korrigiert:**
- Alle Tests: 311 grün, 7 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `tests/test_hilfsfunktionen.py`, `tests/test_anrede.py`, `tests/test_dateneingabe_login.py`, `tests/test_drohung.py`, `tests/test_gewinn.py`, `tests/test_rechtschreibung.py`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Festlegungen für Phase 2, erste Korrektur an Zeitdruck vorbereitet

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat
**Dauer:** ungefähr 45 Minuten, von mir geschätzt, zusammen mit den Korrekturen an Zeitdruck im nächsten Eintrag

**Was die KI gemacht hat:**
- Claude Code: den Ablauf der Verbesserungsrunde erklärt und auf zwei offene Punkte hingewiesen
- Claude Code und Claude im Browser-Chat: für beide Punkte die gewählte Möglichkeit empfohlen (nur übertragbare Fehler beheben; beide Fassungen mit denselben korrigierten Labels messen)
- Claude Code: vier Tests für die erste Korrektur an Zeitdruck geschrieben und Hinweise mit einem anderen Beispiel gegeben, den Regel-Code aber nicht geändert

**Meine Eigenleistung:**
- Beide Punkte vor der ersten Messung entschieden und begründet

**Dateien:** `tests/test_rules.py`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Zeitdruck korrigiert, „ab sofort“ im Codebuch, Kennzahlen

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat
**Dauer:** Zeitdruck ist in den ungefähr 45 Minuten des vorigen Eintrags enthalten. Für Codebuch und Kennzahlen habe ich keine Zeit angegeben

**Was die KI gemacht hat:**
- Den Code der drei Korrekturen an Zeitdruck geschrieben: Leerzeichen und Zeilenumbrüche in einer Wendung, Zahlwörter drei bis zwölf, „ab sofort“
- Die Funktionen für Precision, Recall und F1 sowie das Zählen (TP, FP, FN, Enthaltungen, „nicht beurteilbar“, Abdeckung) nach meinem Auswertungsplan vollständig geschrieben
- 35 Tests mit erfundenen Sätzen und Zahlen geschrieben (4 zu Korrektur 1, 12 zu den Zahlwörtern, 4 zu „ab sofort“, 6 zu den Kennzahlen, 9 zum Zählen)
- Claude Code und Claude im Browser-Chat: empfohlen, „ab sofort“ auch ins Codebuch aufzunehmen
- Claude Code: den Satz im Codebuch mit einem erfundenen Beispiel formuliert, nach meiner Entscheidung und meinem Grund
- Claude Code: empfohlen, auch das Zählen selbst zu schreiben, und die Anleitungen (`/auswertung`, `geruest-bauer`) an die neue Aufteilung angepasst
- Alte und neue Fassung von Zeitdruck an allen erfundenen Testsätzen verglichen

**Meine Eigenleistung:**
- Die erste Fassung von Zeitdruck geschrieben (mit KI-Hilfe, siehe frühere Einträge)
- Bei Korrektur 1 „noch heute“ selbst auf `noch\s+heute` geändert. Die Änderung war in der gespeicherten Datei nicht enthalten, deshalb hat Claude Code sie genauso noch einmal eingetragen. Den Rest hat Claude Code geschrieben
- Die drei Korrekturen und die Festlegungen zu den Kennzahlen (zum Beispiel wann F1 gleich 0 ist und wann N/A steht) vorher entschieden
- Entschieden, dass Claude Code diesen Code schreibt, um Zeit zu sparen
- „Ab sofort“ ins Codebuch aufgenommen und begründet
- Die vier Tests zu Korrektur 1 und die 22 Tests zu Zahlwörtern, „ab sofort“ und Kennzahlen geprüft und bestätigt

**Geprüft / korrigiert:**
- Alle Tests: 346 grün, 7 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `src/evaluate.py`, `tests/test_rules.py`, `tests/test_evaluate.py`, `tests/test_zaehlen.py`, `WARNSIGNALE.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `CLAUDE.md`, `.claude/skills/auswertung/SKILL.md`, `.claude/agents/geruest-bauer.md`, `AI_USAGE.md`

## 2026-12-28 – Erste Messung vorbereitet

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat
**Dauer:** ca. 45 Minuten zusammen mit dem nächsten Eintrag (seit dem Mittag, geschätzt)

**Was die KI gemacht hat:**
- Das Messprogramm für die Entwicklungsmappe und die Suche nach „ab sofort“ vollständig geschrieben. Beide geben nur Zahlen und Kennungen aus
- 7 Tests mit einer erfundenen Excel-Mappe geschrieben. Die echte Mappe wurde dabei nicht geöffnet und nichts gemessen
- Claude Code und Claude im Browser-Chat: empfohlen, dass in Phase 2 der F1-Wert über alle 50 Entwicklungsmails entscheidet

**Meine Eigenleistung:**
- Vorgegeben, was die Programme lesen und ausgeben dürfen, und dass sie nur mit erfundenen Daten getestet werden
- Vor der ersten Messung entschieden und begründet, dass der F1-Wert über alle 50 Entwicklungsmails zählt
- Die Suche nach „ab sofort“ selbst gestartet: 0 von 50 Mails, kein Label geändert

**Geprüft / korrigiert:**
- Alle Tests: 353 grün, 7 bekannte Grenzen (`xfail`)
- Die 9 Tests zum Zählen und die 7 Tests zum Messen passen, geprüft anhand der Beschreibungen

**Dateien:** `src/messung.py`, `src/suche_ab_sofort.py`, `tests/test_messung.py`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Phase 2: erste Messung und Diagnoseprogramm

**Tool:** Claude Code (Claude Opus 5.6)
**Dauer:** im vorigen Eintrag enthalten

**Was die KI gemacht hat:**
- Meine Messwerte nachgerechnet und mit Precision und Recall in `results/messung_entwicklung.md` eingetragen
- Das Diagnoseprogramm vollständig geschrieben. Es nennt für jeden falschen Fall nur Signal, Kennung und den Schritt, an dem die Regel scheitert. Bei Rechtschreibung leitet es die Fehlerart aus meinem Beleg ab, das ist nur eine Vermutung
- 45 Tests mit erfundenen Sätzen und einer erfundenen Excel-Mappe geschrieben. Die echte Mappe wurde nicht geöffnet, keine Regel wurde geändert

**Meine Eigenleistung:**
- Die erste Messung selbst gestartet und festgelegt, dass diese Werte als erste Fassung stehen bleiben
- Vorgegeben, was die Diagnose ausgeben darf und welche Schritte sie bei Drohung unterscheiden soll

**Geprüft / korrigiert:**
- Alle Tests: 398 grün, 7 bekannte Grenzen (`xfail`)
- Die 45 Tests zur Diagnose passen für die erste Fassung der Regeln

**Dateien:** `results/messung_entwicklung.md`, `src/diagnose.py`, `tests/test_diagnose.py`, `AI_USAGE.md`

## 2026-12-28 – Phase 2: Verbesserungsrunde

**Tool:** Claude Code (Claude Opus 5.6); Claude im Browser-Chat
**Dauer:** insgesamt ca. 1 Stunde 15 Minuten (ca. 45 Minuten und danach ca. 30 Minuten, geschätzt)

**Was die KI gemacht hat:**
- Claude im Browser-Chat: die Diagnose eingeordnet, aus meinen Beobachtungen allgemeine Formen gemacht und Empfehlungen gegeben, danach auch zu den offenen Fragen von Claude Code. Ein Beispielsatz von Claude im Browser-Chat war nach meiner Beschreibung einer Mail entstanden und wurde ersetzt
- Claude Code: elf Klarstellungen fürs Codebuch vorgeschlagen und eingetragen, dazu ein Suchprogramm geschrieben, das mögliche betroffene Labels nur als Kennungen nennt
- Claude Code: die Änderungen an den Regeln für Zeitdruck, Drohung, Login, Gewinn und Rechtschreibung vollständig geschrieben, die genauen Wortlisten und Ausnahmen festgelegt, die Diagnose angepasst und das Vergleichsprogramm für beide Fassungen geschrieben
- Claude Code: alle Testsätze und harmlosen Gegenproben erfunden und vor den Änderungen geschrieben. Die echte Mappe wurde nicht geöffnet und nichts gemessen

**Meine Eigenleistung:**
- Die Diagnose selbst gestartet, die Fehler angesehen und die übersehenen Fehlerarten bei der Rechtschreibung gezählt
- Entschieden, welche Formen in die Runde kommen, welche bekannte Grenzen bleiben und dass Anrede nicht geändert wird
- Die acht offenen Fragen von Claude Code beantwortet
- Die elf Klarstellungen fürs Codebuch angenommen, zwei davon geändert
- Bemerkt, dass ein Beispielsatz nicht unabhängig von einer Mail war, und einen Ersatz vorgegeben
- Das Zeitdruck-Label von R06 nach dem Codebuch geprüft (unverändert) und das Drohungs-Label von N19 geändert und begründet

**Geprüft / korrigiert:**
- Alle Tests: 573 grün, 10 bekannte Grenzen (`xfail`)
- Die neuen Testsätze passen für mich grundsätzlich. Einen Testsatz mit fehlendem Komma habe ich korrigieren lassen und eine Gegenprobe zum Namen „Max“ verlangt

**Dateien:** `src/rules.py`, `src/diagnose.py`, `src/messung.py`, `src/vergleich.py`, `src/suche_klarstellungen.py`, `tests/test_suche_klarstellungen.py`, `WARNSIGNALE.md`, `tests/test_phase2.py`, `tests/test_diagnose.py`, `tests/test_vergleich.py`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Phase 2: Ergebnis der Vergleichsmessung

**Tool:** Claude Code (Claude Opus 5.6)
**Dauer:** keine eigene Zeit angegeben

**Was die KI gemacht hat:**
- Claude Code: die gültigen Fassungen der Regeln nach meiner Festlegung zusammengesetzt (Gewinn zurück auf die erste Fassung) und die neuen bekannten Grenzen als Tests markiert
- Claude Code: das Kontrollprogramm `src/pruefe_fassung.py` mit Tests geschrieben. Die echte Mappe wurde nicht geöffnet
- Claude Code: Ergebnis und Entscheidungen dokumentiert

**Meine Eigenleistung:**
- Schon vor der ersten Messung festgelegt, welcher Wert entscheidet und was bei Gleichstand gilt
- Die Vergleichsmessung selbst gestartet
- 12 Labels am neuen Codebuch geprüft (alle unverändert)
- Entschieden, dass es keine weitere Verbesserungsrunde gibt

**Geprüft / korrigiert:**
- Alle Tests: 569 grün, 17 bekannte Grenzen (`xfail`)

**Dateien:** `src/rules.py`, `src/vergleich.py`, `src/pruefe_fassung.py`, `tests/test_phase2.py`, `tests/test_vergleich.py`, `tests/test_pruefe_fassung.py`, `results/messung_entwicklung.md`, `ENTSCHEIDUNGEN.md`, `REGELAENDERUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Sprachmodell: Entscheidungen und Programm

**Tool:** Claude Code (Claude Opus 5.6) mit dem Subagenten `web-fetch` (Dokumentation von Anthropic und OpenAI lesen)
**Dauer:** ca. 45 Minuten am Abend (von mir geschätzt)

**Was die KI gemacht hat:**
- Claude Code: Fragen mit Möglichkeiten und Empfehlungen gestellt, Preise und Speicherregeln in der Dokumentation nachgelesen und die Kosten geschätzt
- Claude Code: das Programm zum Senden, Speichern, Einlesen, zur Formatprüfung und zum Löschen vollständig geschrieben, dazu die Freigabeliste und alle Tests mit erfundenen Nachrichten
- Claude Code: Prompt und JSON-Format nur als `TODO(human)` mit Hinweisen vorbereitet
- Claude Code: danach die Wiederholung einzelner Anfragen, den mittleren F1-Wert, den Vergleich der Prompt-Fassungen, die Messung zum Marker [nicht sichtbar] und einen kompletten Probelauf mit einer Attrappe geschrieben. Den genauen Ablauf der Marker-Messung hat Claude Code ausgearbeitet
- Es wurde nichts an OpenAI gesendet

**Meine Eigenleistung:**
- Das Modell gewählt und begründet
- Entschieden, wie private Mails freigegeben werden, dass „vorhanden“ ohne Beleg zählt, was sich in der Prompt-Runde ändern darf, und die Kostenobergrenze festgelegt
- Festgelegt, wie Daten beim Anbieter gespeichert und gelöscht werden
- Entschieden: Denkaufwand, Anzahl der Durchläufe, Umgang mit Verweigerung, Formatfehler und Ausfall, Freigabe und Nachrücken der Testmails, Messung des Markers. Die Möglichkeiten hat Claude Code vorgeschlagen
- 19 Entwicklungsmails freigegeben
- Die zusammengesetzten Regeln mit `src/pruefe_fassung.py` selbst geprüft

**Geprüft / korrigiert:**
- Alle Tests: 660 grün, 17 bekannte Grenzen (`xfail`). Fünf absichtlich eingebaute Fehler wurden alle bemerkt

**Dateien:** `src/llm.py`, `src/ki_antwort.py`, `src/freigabe.py`, `src/prompt.py`, `src/wiederholung.py`, `src/prompttest.py`, `src/marker.py`, `src/attrappe.py`, `src/probelauf.py`, `src/evaluate.py`, `tests/test_llm.py`, `tests/test_wiederholung.py`, `tests/test_prompttest.py`, `tests/test_ki_antwort.py`, `tests/test_freigabe.py`, `requirements.txt`, `README.md`, `results/messung_entwicklung.md`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-28 – Prompt, Vermutung und Testlauf

**Tool:** Claude Code (Claude Opus 5.6); Claude (Aufbau und Leitfragen zum Prompt)
**Dauer:** ca. 45 Minuten (von mir geschätzt). Zusammen mit den ca. 45 Minuten im vorigen Eintrag war es nach der Verbesserungsrunde insgesamt ca. 1,5 Stunden am Abend, einschließlich Entscheidungen zum Sprachmodell, Freigabe der Mails, Prompt und Vermutung

**Was die KI gemacht hat:**
- Claude: Aufbau und Leitfragen für den Prompt
- Claude Code: meine Anweisungen wörtlich übernommen, das Codebuch und die Nachricht eingebaut und das JSON-Format technisch umgesetzt
- Claude Code: Anweisungen und Codebuch auf Widersprüche geprüft
- Claude Code: den Testlauf für die Testmenge mit Sicherungen und Auswertung geschrieben, dazu alle Tests mit erfundenen Daten. Es wurde nichts an OpenAI gesendet und die Testmappe nicht geöffnet

**Meine Eigenleistung:**
- Die Anweisungen im Prompt selbst formuliert
- Entschieden, was vom Codebuch in den Prompt kommt, dass „Phishing“ und die Kennungen nicht vorkommen und welche Felder die Antwort hat
- Meine Vermutung vor dem ersten Ergebnis aufgeschrieben
- Alle 50 Entwicklungsmails auf persönliche Angaben geprüft und freigegeben
- Den Kontrolllauf für die Marker-Messung beschlossen

**Geprüft / korrigiert:**
- Alle Tests: 685 grün, 17 bekannte Grenzen (`xfail`)
- Kompletter Probelauf mit meinem Prompt und einer Attrappe: bestanden

**Dateien:** `src/prompt.py`, `src/testmenge.py`, `src/testlauf.py`, `src/llm.py`, `src/marker.py`, `src/wiederholung.py`, `src/freigabe.py`, `src/messung.py`, `src/probelauf.py`, `tests/test_prompt.py`, `tests/test_testmenge.py`, `tests/test_llm.py`, `tests/test_wiederholung.py`, `tests/test_prompttest.py`, `results/prompt1_beispiel.txt`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-29 – Prompt neutral gemacht, prompt1 gesendet

**Tool:** Claude Code (Claude Opus 5.6); Claude (Projekt-Chat)
**Dauer:** ca. 0,5 Stunden am Vormittag

**Was die KI gemacht hat:**
- Claude (Projekt-Chat): Anleitung für das OpenAI-Konto und den Schlüssel, Prüfung vor dem Senden
- Claude (Projekt-Chat): auf verräterische Wörter im Codebuch-Teil des Prompts hingewiesen und den Auftrag an Claude Code vorformuliert
- Claude Code: sechs Stellen im Codebuch-Teil des Prompts neutral gemacht und Tests dazu geschrieben (`c897d68`). Die Stellen mit „Screenshot“ und „Stempel“ hat Claude Code beim Durchsuchen selbst gefunden

**Meine Eigenleistung:**
- Entschieden und begründet, dass die Hinweise auf Phishing und die Herkunft der Nachrichten wegkommen
- Den Techniktest mit einer erfundenen Nachricht selbst gestartet
- prompt1 mit 50 Entwicklungsmails selbst gesendet (29.12.2026, 11:43 Uhr). Ergebnisse gibt es noch nicht

**Geprüft / korrigiert:**
- Alle Tests: 688 grün, 17 bekannte Grenzen (`xfail`). Zwei absichtlich eingebaute Fehler wurden bemerkt
- Kompletter Probelauf mit einer Attrappe: bestanden

**Dateien:** `src/prompt.py`, `tests/test_prompt.py`, `results/prompt1_beispiel.txt`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-29 – README genauer gemacht

**Tool:** Claude Code (Claude Opus 5.6); ChatGPT; Claude (Projekt-Chat)
**Dauer:** ca. 30 Minuten

**Was die KI gemacht hat:**
- ChatGPT: vier Hinweise zur Genauigkeit der README gegeben (einzelne Warnsignale statt Urteil über die ganze Nachricht, Grenze des Beleg-Prüfers, Kennzahlen, Herkunft der Beispiele)
- Claude (Projekt-Chat): die vier Hinweise mit der README verglichen, den fünften Punkt zum Codebuch ergänzt und den Auftrag an Claude Code formuliert
- Claude Code: die README nach diesen fünf Punkten geändert, die Kennzahlen nach dem Auswertungsplan in `ENTSCHEIDUNGEN.md` kurz erklärt und zwei Zeilen der Tabelle „Stand“ genauer gemacht
- Claude Code: meine Angabe zur Herkunft der Beispiele mit diesem Protokoll verglichen, auf Abweichungen hingewiesen und eine genauere Fassung vorgeschlagen
- Claude Code: sechs ungenaue Stellen in vier anderen Dateien gefunden, Änderungen vorgeschlagen und nach meiner Zustimmung eingetragen

**Meine Eigenleistung:**
- Über die Änderungen entschieden
- Die Fassung zur Herkunft der Beispiele ausgewählt

**Geprüft / korrigiert:**
- Claude Code: Der Prompt ist nach der Änderung an `WARNSIGNALE.md` Zeichen für Zeichen gleich wie in Commit `c897d68`
- Alle Tests: 688 grün, 17 bekannte Grenzen (`xfail`)

**Dateien:** `README.md`, `WARNSIGNALE.md`, `CLAUDE.md`, `.claude/skills/auswertung/SKILL.md`, `.claude/skills/jury-check/SKILL.md`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-29 – prompt1 ausgewertet, Abweichungen geprüft, prompt1 bleibt

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat), ChatGPT
**Dauer:** ca. 35 Minuten (12:06 bis 12:41 Uhr)

**Was die KI gemacht hat:**
- Claude Code: die Auswertung in `src/prompttest.py` ergänzt (Zahlen der Regeln, alle Abweichungen vom Label, nicht gefundene Belege, alles nur als Zahlen und Kennungen) und Tests mit erfundenen Daten geschrieben
- Claude Code: für die Prompt-Runde zwei Regeln nach dem Vorbild von Phase 2 und die Obergrenze von 5.000 Tokens vorgeschlagen
- Claude Code: die Ordner `data` und `privat` ungelesen gesichert und Anzahl, Größe und Datum der Dateien verglichen. Geprüft, dass der Löschbefehl nur Dateien bei OpenAI löscht
- Claude Code: beide Auswertungen nachgerechnet und dokumentiert und berechnet, dass die gültige Regelfassung bei Drohung gleich bleibt
- Claude Code: bei K31 auf einen Satz im Codebuch hingewiesen, den meine erste Begründung nicht berücksichtigt hatte. Danach habe ich das Label geändert
- Claude Code: Antwortlänge und gültige Fassung in `src/prompt.py` eingetragen
- Claude (Projekt-Chat): die Auswertung erklärt, bei N06, N11 und K31 Rückfragen gestellt und Empfehlungen gegeben, zu prompt2 beide Möglichkeiten mit einer Empfehlung genannt, Aufträge an Claude Code formuliert und die Begründung zu N11 vorsichtiger formuliert
- ChatGPT: mich bei der Auslegung des Codebuchs, bei Fragen zur Rechtschreibung, beim Formulieren meiner Begründungen und bei der Entscheidung zu prompt2 unterstützt. ChatGPT stammt vom selben Anbieter wie das getestete Modell (Einschränkung in `ENTSCHEIDUNGEN.md`, „Letzte Festlegungen vor dem Einfrieren“)

**Meine Eigenleistung:**
- Die Regeln für die Prompt-Runde vor der ersten Auswertung festgelegt und begründet
- prompt1 abgeholt und beide Auswertungen selbst gestartet
- Alle fünf Abweichungen selbst am Codebuch geprüft, zwei Labels geändert (N06, K31) und drei behalten
- Alle endgültigen Entscheidungen getroffen
- Entschieden und begründet, dass es kein prompt2 gibt

**Geprüft / korrigiert:**
- Alle Tests: 691 grün, 17 bekannte Grenzen (`xfail`). Kompletter Probelauf mit einer Attrappe: bestanden
- Der Prompt ist Zeichen für Zeichen gleich wie beim Senden (Commit `c897d68`)

**Dateien:** `src/prompttest.py`, `src/prompt.py`, `src/probelauf.py`, `tests/test_prompttest.py`, `tests/test_llm.py`, `results/prompt1_entwicklung.md`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-29 – Einfrieren vorbereitet

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 30 Minuten

**Was die KI gemacht hat:**
- Claude Code: eine Liste der offenen Punkte vor dem Einfrieren erstellt und Lösungen vorgeschlagen
- Claude Code: das Programm für die leere Testmappe und die Prüfung der fertigen Mappe geschrieben (`src/testmenge.py`), dazu das Skript für die Ziehung der zweiten Kontrolle (`src/kontrollziehung.py`) und Tests mit erfundenen Daten
- Claude Code: den alten Aufgaben-Kommentar in `src/rules.py` entfernt, ohne den Code zu ändern
- Claude Code: `data` und `privat` ein zweites Mal ungelesen gesichert und Anzahl, Größe und Datum der Dateien verglichen
- Claude (Projekt-Chat): die Vorschläge zu den vier Entscheidungen erklärt, Aufträge formuliert und die Leseliste vor dem Einfrieren geordnet

**Meine Eigenleistung:**
- Alle vier Entscheidungen getroffen und die Mails für den Ausschluss bei der zweiten Kontrolle festgelegt
- Die Dateien von prompt1 bei OpenAI selbst gelöscht
- Die Einschränkung zu ChatGPT festgelegt
- Codebuch, Auswertungsplan, Marker-Ablauf und Vermutung selbst gelesen und geprüft. Keine Stelle war unklar, die Vermutung ist richtig übernommen

**Geprüft / korrigiert:**
- Alle Tests: 716 grün, 17 bekannte Grenzen (`xfail`). Kompletter Probelauf mit einer Attrappe: bestanden
- Der Prompt ist Zeichen für Zeichen gleich geblieben

**Dateien:** `src/testmenge.py`, `src/kontrollziehung.py`, `src/rules.py`, `src/messung.py`, `tests/test_testmenge.py`, `tests/test_kontrollziehung.py`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-29 – Eingefroren, zweite Kontrolle gezogen, Marker gemessen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 25 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Befehle zum Einfrieren und Veröffentlichen vorbereitet und danach geprüft, dass die Markierung auf GitHub zum richtigen Commit gehört
- Claude Code: das Ergebnis der Ziehung nachgerechnet
- Claude Code: das Ergebnis der Marker-Messung dokumentiert, mit der vorher festgelegten Deutung und den Grenzen
- Claude Code: `data` und `privat` ein drittes Mal ungelesen gesichert und Anzahl, Größe und Datum der Dateien verglichen
- Claude (Projekt-Chat): Schritte und Befehle einzeln angeleitet, die Markierung auf GitHub geprüft, das Ergebnis der Marker-Messung erklärt und Aufträge formuliert
- ChatGPT: in diesem Teil nicht benutzt
- `gpt-6.2-sol` (OpenAI): 21 Entwicklungsmails in zwei Läufen beantwortet (marker und kontrolle). Das gehört zur Untersuchung und ist keine Hilfe bei der Arbeit

**Meine Eigenleistung:**
- Einfrieren und Push selbst gestartet und bestätigt
- Die zehn Mails für die zweite Kontrolle mit dem Skript gezogen
- Beide Läufe selbst gestartet und bestätigt, abgeholt und die Auswertung gestartet
- Die Dateien beider Läufe bei OpenAI gelöscht

**Geprüft / korrigiert:**
- Alle Tests: 716 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden. Alle sieben eingefrorenen Dateien sind unverändert

**Dateien:** `results/marker_messung.md`, `results/zweite_kontrolle.txt`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-29 und 2026-12-30 – Testmenge abgetippt und gelabelt

**Tool:** Claude (Projekt-Chat), Claude Code (Claude Opus 5.6)
**Dauer:** am 29.12. ca. 4 Stunden, am 30.12. ca. 45 Minuten (Durchlesen und Vergleichen)

**Was die KI gemacht hat:**
- Claude (Projekt-Chat): das Excel-Formular und das Übertragungsprogramm `uebertragen.py` erstellt (beide nur lokal, nicht öffentlich) und die Schritte erklärt. Keine Testmails oder Labels gesehen
- Claude Code: den Befehl für die leere Testmappe aus den gelosten Kennungen vorbereitet, `data` und `privat` ungelesen gesichert und die Abweichung bei der Reihenfolge dokumentiert. Keine Testmails oder Labels gesehen

**Meine Eigenleistung:**
- Die legitimen Mails (K-Kennungen) mit den Listen auf meinem Laptop selbst im Postfach gesucht
- Alle 40 Mails selbst abgetippt und alle Labels selbst vergeben, dabei keine KI für Text oder Labels benutzt
- Jede Mail vor dem Labeln auf persönliche Angaben geprüft und im Formular freigegeben. Alle 50 Kennungen am Ende gesammelt in die Freigabeliste eingetragen (29.12., 23:53 Uhr)

**Geprüft / korrigiert:**
- Am 30.12. habe ich alles noch einmal durchgelesen und nichts geändert
- Die Labels der fünf Testpaare habe ich selbst noch einmal mit dem endgültigen Codebuch verglichen, kein Label hat sich geändert

**Dateien:** `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Testmenge gesendet und ausgewertet

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 25 Minuten, ohne die Wartezeit auf OpenAI

**Was die KI gemacht hat:**
- Claude Code: die Prüfsummen von Testmappe und Freigabeliste nachgerechnet und die Commits vor der Veröffentlichung nach persönlichen Daten durchsucht
- Claude Code: das Ergebnis in `results/testmenge.md` dokumentiert, alle Kennzahlen und Mittelwerte aus den Anzahlen nachgerechnet und das Ergebnis Satz für Satz mit meiner Vermutung verglichen, ohne weitere Deutung. Keine Testmails oder Labels gelesen
- Claude Code: die Sicherung der Antworten nach Anzahl, Größe und Prüfsummen geprüft
- Claude (Projekt-Chat): Schritte und Befehle einzeln angeleitet, die Prüfsummen auf GitHub geprüft, Ausgaben kontrolliert, das Ergebnis erklärt und Aufträge formuliert
- ChatGPT: in diesem Teil nicht benutzt
- `gpt-6.2-sol` (OpenAI): die 50 Testnachrichten in drei Durchläufen beantwortet. Das gehört zur Untersuchung und ist keine Hilfe bei der Arbeit

**Meine Eigenleistung:**
- Prüfsummen festgehalten und veröffentlicht, bevor ich test1 gesendet habe
- Push, alle drei Durchläufe und die Auswertung selbst gestartet und bestätigt
- Die Dateien aller drei Durchläufe bei OpenAI gelöscht
- `data` und `privat` gesichert
- Die Vermutung vor dem ersten Ergebnis aufgeschrieben, die weitere Deutung schreibe ich selbst

**Geprüft / korrigiert:**
- Alle Zahlen in `results/testmenge.md` stimmen mit der Ausgabe des Programms überein

**Dateien:** `results/testmenge.md`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Planänderung und Entscheidungen zur Domain-Prüfung

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten für Planänderung und Entscheidungen, ca. 5 Minuten für die Liste der bekannten Domains, ca. 15 Minuten für die zweite Testliste

**Was die KI gemacht hat:**
- Claude Code: die Vorarbeit zur Domain-Prüfung angesehen und zwölf Fragen mit Möglichkeiten, Beispielen und Empfehlungen zusammengestellt
- Claude Code: auf den Sonderfall `verwatlung.bund.de` und weitere Folgen der Entscheidungen hingewiesen
- Claude Code: die Vorlagen für die zwei Listen angelegt und das Prüfprogramm `src/domainlisten.py` mit Tests aus erfundenen Domains geschrieben. Es prüft nur Tippfehler und beurteilt keine Domain
- Claude Code: die Aufteilung der zweiten Testliste nach Arten vorgeschlagen, ohne Domains zu nennen. Die Liste selbst nicht gesehen
- Claude (Projekt-Chat): die Möglichkeiten kurz erklärt und den Empfehlungen zugestimmt

**Meine Eigenleistung:**
- Die Planänderung entschieden und begründet
- Alle zwölf Entscheidungen getroffen. Sie entsprechen den Empfehlungen
- Den Grund zu Frage 9 und die Vermutung selbst geschrieben
- Die 17 weiteren Domains in `data/bekannte_domains.csv` selbst aus dem Kopf gewählt und die Liste mit dem Programm geprüft. Die ersten 15 hat Claude Code aus `domains.csv` übernommen
- Alle 20 Domains der zweiten Testliste selbst ausgedacht, ohne KI, und die Prüfsumme festgehalten

**Geprüft / korrigiert:**
- Alle Tests: 739 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden. `privat/domains_neu.csv` wird von Git ignoriert

**Dateien:** `src/domainlisten.py`, `tests/test_domainlisten.py`, `data/bekannte_domains.csv`, `.gitattributes`, `CLAUDE.md`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-30 – Domain-Regel geschrieben und erste Messung

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Regel `src/domains.py` nach meinen Entscheidungen geschrieben und fünf offene Einzelheiten selbst festgelegt (Tabelle in `ENTSCHEIDUNGEN.md`)
- Claude Code: das Messprogramm `src/domainmessung.py` und Tests mit erfundenen Domains geschrieben. Aus der Vorarbeit stammt nur die Idee, der Regel nie das Label zu geben, der Code ist neu
- Claude Code: die erste Messung mit `domains.csv` gestartet und mit ihren Grenzen dokumentiert. Zu dem einen Fehler drei Möglichkeiten genannt und empfohlen, die Regel nicht zu ändern
- Claude Code: nach der ersten Messung nur das Messprogramm geändert (Ausgabe der zweiten Messung in `privat/`) und zwei Tests zur Prüfsumme ergänzt
- Claude (Projekt-Chat): Ergebnis und Möglichkeiten erklärt, die Empfehlung A geteilt

**Meine Eigenleistung:**
- Alle Entscheidungen, nach denen die Regel arbeitet, und beide Listen (Einträge davor)
- Entschieden und begründet, dass die Regel so bleibt und ich die Verbesserungsrunde nicht nutze
- Die fünf Einzelheiten von Claude Code geprüft und bestätigt

**Geprüft / korrigiert:**
- Alle Tests: 798 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden
- Keine Domain aus `domains.csv` steht in der Regel oder in den Tests

**Dateien:** `src/domains.py`, `src/domainmessung.py`, `tests/test_domains.py`, `tests/test_domainmessung.py`, `results/domains_messung.md`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Domain-Prüfung mit der zweiten Liste gemessen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 5 Minuten

**Was die KI gemacht hat:**
- Claude Code: die zweite Liste nach der Messung unverändert veröffentlicht und die Prüfsumme im Commit verglichen
- Claude Code: das Ergebnis dokumentiert, beide Messungen nebeneinandergestellt und mit meiner Vermutung verglichen, ohne weitere Deutung
- Claude (Projekt-Chat): das Ergebnis erklärt und Aufträge formuliert
- ChatGPT: in diesem Teil nicht benutzt

**Meine Eigenleistung:**
- Die Messung selbst gestartet, genau einmal
- Entschieden und begründet, dass die zweite Liste öffentlich wird

**Geprüft / korrigiert:**
- Die dokumentierte Ausgabe stimmt mit der gespeicherten Datei und mit `data/domains_neu.csv` überein

**Dateien:** `results/domains_messung.md`, `data/domains_neu.csv`, `.gitattributes`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Stufe 2, Links: Entscheidungen und Prüfprogramm

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Vorarbeit zu den Links angesehen und sieben Fragen mit Möglichkeiten, Beispielen und Empfehlungen zusammengestellt, dazu eine Aufteilung der Testliste nach Arten
- Claude Code: das Prüfprogramm `src/linkliste.py` mit Tests aus erfundenen Links geschrieben. Es prüft nur Tippfehler und beurteilt keinen Link
- Claude (Projekt-Chat): die Fragen kurz erklärt und den Empfehlungen zugestimmt

**Meine Eigenleistung:**
- Alle sieben Entscheidungen getroffen. Sie entsprechen den Empfehlungen
- Die Gründe zu 2 und 5 und die Vermutung geschrieben

**Geprüft / korrigiert:**
- Alle Tests: 823 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden. `privat/links.csv` wird von Git ignoriert

**Dateien:** `src/linkliste.py`, `tests/test_linkliste.py`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-30 – Stufe 2, Links: Testliste geschrieben

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Aufteilung nach Arten vorgeschlagen, die Prüfsumme eingetragen und die Liste gesichert, ohne ihren Inhalt anzusehen
- Claude (Projekt-Chat): Beispiele zu jeder Art gegeben

**Meine Eigenleistung:**
- Alle 30 Link-Paare selbst ausgedacht und markiert, ohne KI
- Die Liste mit dem Prüfprogramm kontrolliert und die Prüfsumme festgehalten, bevor es Regel-Code gab

**Geprüft / korrigiert:**
- Prüfprogramm: 30 gültige Einträge, 0 Fehler, 0 doppelt
- Original und Sicherung haben die eingetragene Prüfsumme

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md` (`privat/links.csv` ist nicht öffentlich)

## 2026-12-30 – Stufe 2, Links: Regel und Messprogramm

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)

**Was die KI gemacht hat:**
- Claude Code: die Regel `src/links.py` nach meinen Entscheidungen 1B bis 6B geschrieben, dazu Tests mit erfundenen Links
- Claude Code: das Messprogramm `src/linkmessung.py` nach dem Vorbild der Domain-Messung geschrieben, aber nicht gestartet
- Claude Code: sieben offene Einzelheiten selbst festgelegt und in `ENTSCHEIDUNGEN.md` aufgelistet

**Fehler von Claude Code:**
- Ich hatte festgelegt, dass `privat/links.csv` bis zur Messung nicht geöffnet wird. Ein Kontrollskript von Claude Code hat die Datei trotzdem vor der Messung eingelesen, noch bevor es Regel-Code gab. Es sollte zählen, ob Zeilen daraus in den Commits stehen. Es hat nur die Zahl 0 ausgegeben und keinen Inhalt angezeigt, und die Datei blieb unverändert. Claude Code hat mir das selbst gemeldet. Seitdem bleibt die Datei auch für Skripte zu

**Meine Eigenleistung:**
- Alle Entscheidungen, nach denen die Regel arbeitet, und die Testliste, beides vor dem Code

**Geprüft / korrigiert:**
- Alle Tests: 886 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden
- Eingefrorene Dateien und Domain-Regel unverändert

**Dateien:** `src/links.py`, `src/linkmessung.py`, `tests/test_links.py`, `tests/test_linkmessung.py`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Stufe 2, Links: gemessen und abgeschlossen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 15 Minuten ohne Wartezeit, zusammen mit dem Eintrag „Regel und Messprogramm“ davor

**Was die KI gemacht hat:**
- Claude Code: die Liste nach der Messung unverändert veröffentlicht und die Prüfsumme im Commit verglichen
- Claude Code: das Ergebnis je Art dokumentiert und Satz für Satz mit meiner Vermutung verglichen, ohne weitere Deutung
- Claude (Projekt-Chat): Festlegungen und Ergebnis erklärt, Aufträge formuliert
- ChatGPT: in diesem Teil nicht benutzt

**Meine Eigenleistung:**
- Die Festlegungen a bis g von Claude Code vor der Messung geprüft und angenommen
- Die Messung selbst gestartet, genau einmal
- Entschieden und begründet, dass die Liste öffentlich wird

**Geprüft / korrigiert:**
- Die gespeicherte Ausgabe passt zu `data/links.csv`, alle Zahlen wurden daraus nachgerechnet, ohne noch einmal zu messen

**Dateien:** `results/links_messung.md`, `data/links.csv`, `.gitattributes`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-30 – Stufe 3, Dateianhänge: Entscheidungen und Prüfprogramm

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Vorarbeit zu den Dateianhängen angesehen und acht Fragen mit Möglichkeiten, Beispielen und Empfehlungen zusammengestellt, dazu eine Aufteilung der Testliste nach Arten
- Claude Code: die Listen gefährlicher Endungen beim BSI und bei Microsoft nachgelesen
- Claude Code: das Prüfprogramm `src/dateiliste.py` mit Tests aus erfundenen Dateinamen geschrieben. Es prüft nur Tippfehler und beurteilt keinen Namen
- Claude (Projekt-Chat): die Fragen kurz erklärt und den Empfehlungen zugestimmt

**Meine Eigenleistung:**
- Alle acht Entscheidungen getroffen. Sie entsprechen den Empfehlungen
- Die Gründe zu 3 und 8 und die Vermutung geschrieben

**Geprüft / korrigiert:**
- Alle Tests: 910 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden. `privat/dateinamen.csv` wird von Git ignoriert

**Dateien:** `src/dateiliste.py`, `tests/test_dateiliste.py`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-31 – Stufe 3, Dateianhänge: Testliste geschrieben

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 20 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Aufteilung nach Arten vorgeschlagen und die Prüfsumme eingetragen, die Liste nicht geöffnet
- Claude (Projekt-Chat): die Aufteilung mit erfundenen Beispielen erklärt und auf die fehlenden `.xls`-Dateien hingewiesen

**Meine Eigenleistung:**
- Alle 30 Namen und Labels geschrieben
- Entschieden und begründet, dass alte Office-Dateien in der Liste fehlen
- Die Liste mit dem Prüfprogramm kontrolliert und die Prüfsumme festgehalten, bevor es Regel-Code gab

**Geprüft / korrigiert:**
- Prüfprogramm: 30 gültige Einträge, 0 Fehler, 0 doppelt

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md` (`privat/dateinamen.csv` ist nicht öffentlich)

## 2026-12-31 – Stufe 3, Dateianhänge: Regel und Messprogramm

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)

**Was die KI gemacht hat:**
- Claude Code: die Regel `src/files.py` nach meinen Entscheidungen 1A bis 8A geschrieben, dazu Tests mit erfundenen Namen
- Claude Code: das Messprogramm `src/dateimessung.py` nach dem Vorbild der Link-Messung geschrieben, aber nicht gestartet
- Claude Code: sieben offene Einzelheiten selbst festgelegt und in `ENTSCHEIDUNGEN.md` aufgelistet
- Claude (Projekt-Chat): den Auftrag formuliert

**Meine Eigenleistung:**
- Alle Entscheidungen, nach denen die Regel arbeitet, und die Testliste, beides vor dem Code

**Geprüft / korrigiert:**
- Alle Tests: 997 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden
- Eingefrorene Dateien, Domain-Regel und Link-Regel unverändert
- `privat/dateinamen.csv` wurde von Claude Code nicht geöffnet, auch nicht mit Skripten

**Dateien:** `src/files.py`, `src/dateimessung.py`, `tests/test_files.py`, `tests/test_dateimessung.py`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-31 – Stufe 3, Dateianhänge: gemessen und abgeschlossen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 3 Minuten für Festlegungen und Messung, geschätzt nach den Uhrzeiten im Projekt-Chat

**Was die KI gemacht hat:**
- Claude Code: die Liste nach der Messung unverändert veröffentlicht und die Prüfsumme im Commit verglichen
- Claude Code: das Ergebnis je Art dokumentiert und Satz für Satz mit meiner Vermutung verglichen, ohne weitere Deutung
- Claude (Projekt-Chat): Festlegungen und Ergebnis erklärt, Aufträge formuliert
- ChatGPT: in diesem Teil nicht benutzt

**Meine Eigenleistung:**
- Die Festlegungen a bis g von Claude Code vor der Messung angenommen
- Die Messung selbst gestartet, genau einmal
- Entschieden und begründet, dass die Liste öffentlich wird

**Geprüft / korrigiert:**
- Die gespeicherte Ausgabe passt zu `data/dateinamen.csv`, alle Zahlen wurden daraus nachgerechnet, ohne noch einmal zu messen

**Dateien:** `results/dateinamen_messung.md`, `data/dateinamen.csv`, `.gitattributes`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2026-12-31 – Stufe 4, E-Mail-Dateien: Entscheidungen und Vorlage

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 15 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Vorarbeit zu den E-Mail-Dateien angesehen und sieben Fragen mit Möglichkeiten, Beispielen und Empfehlungen zusammengestellt
- Claude Code: mit erfundenen Sätzen ausprobiert, wie die eingefrorenen Regeln mit echten Namen und Webadressen statt Platzhaltern umgehen
- Claude Code: eine leere Vorlage für vier Beispiel-Mails geschrieben, ohne Beispieltexte
- Claude (Projekt-Chat): die Fragen kurz erklärt und den Empfehlungen zugestimmt

**Meine Eigenleistung:**
- Alle sieben Entscheidungen getroffen. Sie entsprechen den Empfehlungen
- Die Gründe zu 4 und 5 geschrieben

**Dateien:** `data/eml_beispiele/vorlage.txt`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2026-12-31 – Stufe 4, E-Mail-Dateien: Beispiel-Mails, Einlesen und Prüfen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 60 Minuten für das Ausfüllen der Vorlage

**Was die KI gemacht hat:**
- Claude Code: das Einlesen und das Prüfen geschrieben, zum Teil nach der eigenen Vorarbeit, dazu Tests mit erfundenen Mails
- Claude Code: meine drei Mails als `.eml` verpackt, die technischen Teile und die kaputte Mail 4 gebaut, das Ergebnis mit meinen Erwartungen verglichen
- Claude Code: neun offene Einzelheiten selbst festgelegt und in `ENTSCHEIDUNGEN.md` aufgelistet
- Claude (Projekt-Chat): das Ausfüllen mit einem erfundenen Beispiel für Mail 1 erklärt, danach meine Erwartungen mit dem Codebuch verglichen, nichts geändert

**Fehler von Claude Code:**
- Beim ersten Lauf standen falsche Absender in den Beispiel-Mails, z. B. „echt“ statt der Adresse. Aufgefallen ist es, weil zwei Erwartungen nicht eintrafen. Einzelheiten in `results/eml_beispiele.md`

**Meine Eigenleistung:**
- Inhalte und Erwartungen zu den drei Mails geschrieben, vor dem Programmcode
- Alle Entscheidungen, nach denen das Programm arbeitet

**Geprüft / korrigiert:**
- Alle Tests: 1055 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden
- Regeln, eingefrorene Dateien und meine Erwartungen unverändert

**Dateien:** `src/eml_reader.py`, `src/mail_pruefen.py`, `src/eml_vergleich.py`, `tests/test_eml_reader.py`, `tests/test_mail_pruefen.py`, `tests/test_eml_vergleich.py`, `data/eml_beispiele/`, `results/eml_beispiele.md`, `.gitattributes`, `ENTSCHEIDUNGEN.md`, `README.md`, `AI_USAGE.md`

## 2027-01-01 – Stufe 5, Web-App: Entscheidungen

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 15 Minuten

**Was die KI gemacht hat:**
- Claude Code: die Vorarbeit zur Web-App angesehen und sechs Fragen mit Möglichkeiten, Beispielen und Empfehlungen zusammengestellt
- Claude (Projekt-Chat): die Fragen kurz erklärt, den Empfehlungen zugestimmt und bei Frage 4 auf die Formulierung „im Mittel“ hingewiesen

**Meine Eigenleistung:**
- Alle sechs Entscheidungen getroffen. Sie entsprechen den Empfehlungen
- Die Gründe zu 1 und 4 und den Text für die Startseite geschrieben
- Die Festlegungen a bis i von Claude Code aus Stufe 4 angenommen

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2027-01-01 – Stufe 5, Web-App: Programm

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 15 Minuten eigene Zeit für Auftrag abschicken und Bericht lesen, geschätzt nach den Uhrzeiten im Projekt-Chat

**Was die KI gemacht hat:**
- Claude Code: die ganze App geschrieben (Programm, drei Seiten, Aussehen, Startdatei), zum Teil mit Ideen aus der eigenen Vorarbeit
- Claude Code: Tests mit erfundenen Beispielen geschrieben und in Kopien geprüft, ob sie fehlende Schutzmaßnahmen bemerken
- Claude Code: die App gestartet, alle drei Seiten angesehen und sie wieder beendet
- Claude Code: elf offene Einzelheiten selbst festgelegt und in `ENTSCHEIDUNGEN.md` aufgelistet
- Claude (Projekt-Chat): den Auftrag nach meinen Entscheidungen formuliert

**Meine Eigenleistung:**
- Alle Entscheidungen und Sicherheitsvorgaben, nach denen die App gebaut ist, und der Text auf der Startseite
- Inhalte der Beispiel-Mails (Stufe 4)

**Geprüft / korrigiert:**
- Alle Tests: 1104 grün, 17 bekannte Grenzen (`xfail`). Probelauf bestanden
- Regeln, eingefrorene Dateien und das Programm aus Stufe 4 unverändert

**Dateien:** `app/`, `app-starten.bat`, `tests/test_app.py`, `requirements.txt`, `.gitattributes`, `README.md`, `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2027-01-01 – Stufe 5, Web-App: selbst ausprobiert

**Tool:** Claude Code (Claude Opus 5.6), Claude (Projekt-Chat)
**Dauer:** ca. 10 Minuten für das Ausprobieren

**Was die KI gemacht hat:**
- Claude Code: die Liste zum Ausprobieren mit den erwarteten Ergebnissen geschrieben, danach das Ergebnis und zwei Grenzen dokumentiert
- Claude (Projekt-Chat): die Liste und die Festlegungen erklärt, meine Bildschirmfotos mit den Erwartungen verglichen und erklärt, warum die App nur `.eml` annimmt

**Meine Eigenleistung:**
- Die App selbst ausprobiert, alle sechs Punkte waren wie erwartet
- Die Festlegungen a bis k angenommen und entschieden, dass die falsche Markierung als Grenze dokumentiert und nicht geändert wird

**Dateien:** `ENTSCHEIDUNGEN.md`, `AI_USAGE.md`

## 2027-01-01 – Web-App: Code durchgearbeitet

**Tool:** Claude (Projekt-Chat), ChatGPT, Claude Code (Claude Opus 5.6)
**Dauer:** ca. 15 Minuten

Ich habe `app/server.py` im Projekt-Chat in sechs Stücken durchgearbeitet: Startseite und Beispiele, eigener Text und Datei, Ergebnisseite, Markierung, Datenschutz und Fehler, Start der App.

**Was die KI gemacht hat:**
- Claude (Projekt-Chat): den Code erklärt und zu den Stücken 1 bis 5 je zwei Verständnisfragen mit Tipp gestellt, zum Schluss eine Frage wie von der Jury
- ChatGPT: mir bei den Antworten mit Schritt-für-Schritt-Erklärungen geholfen
- Claude Code: nur diesen Eintrag geschrieben

**Meine Eigenleistung:**
- Die Antworten selbst geschrieben. Alle Fragen wurden richtig beantwortet

**Meine Antwort** auf die Frage „Was passiert in deiner App, wenn ich einen Text einfüge und auf Prüfen klicke?“, wörtlich:

> Wenn ich auf „Prüfen“ klicke, werden meine Eingaben an die App auf meinem Laptop übergeben. Zuerst wird geprüft, ob ein Text vorhanden ist und die Eingaben die erlaubte Länge einhalten. Danach untersuchen meine Regeln die Nachricht auf die sechs Warnsignale und prüfen zusätzlich vorhandene Links und die Absenderdomain. Auf der Ergebnisseite werden die auffälligen Textstellen orange markiert. Die App gibt aber kein Gesamturteil darüber ab, ob die Nachricht Phishing ist.

Am Code wurde nichts geändert.

**Dateien:** `AI_USAGE.md`
