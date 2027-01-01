# Entscheidungen – Phishing-Warnsignal-Check

## 2026-11-29 – Datenquelle und Domain-Prüfung

**Stichprobe Phishing-Radar (20 Einträge, 02.–27.11.2026):**
- 20/20 mit lesbarem Screenshot plus Zusammenfassung der Verbraucherzentrale → Wortlaut kann abgetippt werden
- 10/20 mit wörtlichem Betreff
- 0/20 mit echter Absenderadresse oder Link-Domain
- ca. 20 Einträge pro Monat → für 40–50 Phishing-Nachrichten im Archiv bis ca. September zurückgehen

**Entscheidung: Option A.** Die Domain-Prüfung bleibt im Projekt, wird aber getrennt getestet:
- Radar-Texte = Testmenge für die Text-Warnsignale (Regeln vs. Sprachmodell)
- „Verdächtiger Link“ und „Ungewöhnlicher Absender“ werden im Radar-Datensatz als *nicht beurteilbar* markiert
- Eigene Testliste `data/domains.csv` (ca. 30 Domains, Label `echt` / `lookalike`) für `domains.py`
- Domain-Liste wird **vor** dem Code geschrieben, damit die Tests nicht an den Code angepasst sind

**Begründung:**
- Radar-Daten enthalten keine Domains
- Eigene Spam-Mails (Option C) verworfen: Der Spam-Ordner löscht Mails nach 30 Tagen, es wären höchstens 20–30 Mails verfügbar; dazu kommt Aufwand für Datenschutz/Anonymisierung
- Weglassen (Option B) verworfen: Domain-Prüfung steht in der Anmeldung und ist für IT-Sicherheit relevant. B bleibt Rückfalloption, falls die Zeit im Dezember knapp wird

**Noch offen:** Woher kommen die unauffälligen Vergleichsnachrichten?

**Nachtrag 2026-12-19 – „10/20 mit wörtlichem Betreff“:** Diese Zählung bezog sich auf den ganzen Radar-Eintrag. Der Betreff stand dabei meist nur im Text der Verbraucherzentrale, nicht im Screenshot der Nachricht. Als Eingabe dient aber nur der Originaltext aus dem Screenshot, nicht die redaktionelle Beschreibung (Eintrag 2026-11-30, „Phishing-Nachrichten bestätigen“). Ist der Betreff im Screenshot nicht abgebildet, steht im Betrefffeld [nicht sichtbar]; ein Betreff aus dem Text der Verbraucherzentrale oder dem Radar-Titel wird nicht übernommen (Eintrag 2026-12-07, „Fehlender Betreff“). Deshalb haben in der Entwicklungsmenge 19 der 20 November-Mails den Betreff [nicht sichtbar], obwohl hier 10 von 20 mit wörtlichem Betreff gezählt wurden. Die Zählung vom 29.11. bleibt unverändert stehen.

## 2026-11-30 – Vergleichsnachrichten: B (eigener Posteingang) + A (selbst geschrieben)

### 1. Warum B + A?

Ich kombiniere echte E-Mails (B) mit selbst geschriebenen Testmails (A), weil ich damit zwei unterschiedliche Fragen untersuchen kann. Die echten Nachrichten zeigen, welche Warnsignale in tatsächlich versendeten Phishing-Mails und legitimen E-Mails vorkommen. Damit prüfe ich auch, ob mein Checker Merkmale wie Fristen oder dringliche Formulierungen in legitimen Nachrichten unnötig beanstandet.

Mit den selbst geschriebenen Nachrichten untersuche ich gezielt den Einfluss einzelner Warnsignale. Dafür erstelle ich zehn Vergleichspaare, deren Varianten sich möglichst nur in einem vorher festgelegten Merkmal unterscheiden, beispielsweise einer Drohung mit Kontosperrung. Ich prüfe anschließend, ob der Checker diese Veränderung erkennt. Die Varianten erhalten eine Kennzeichnung wie „Drohung vorhanden“ oder „Drohung nicht vorhanden“. Aus einem einzelnen Warnsignal leite ich kein allgemeines Phishing-Urteil ab.

Die Ergebnisse der echten Nachrichten und der künstlichen Vergleichspaare werte ich getrennt aus. Die Paare dienen als kontrollierte Funktionstests und zeigen nicht automatisch, wie zuverlässig das Programm im Alltag arbeitet.

### 2. Meine Auswahlregel

| Punkt | Meine Entscheidung |
|---|---|
| Umfang | Insgesamt 100 Nachrichten: 40 legitime E-Mails, 40 dokumentierte Phishing-Mails und 20 selbst geschriebene Nachrichten. |
| Sprache und Kategorien | Ausschließlich deutschsprachige Nachrichten aus den verfügbaren Kategorien: Banken, PayPal, andere Online-Dienste und Newsletter. Fehlende Paketdienst-Mails und die geringe Anzahl an Shop-Mails dokumentiere ich als Einschränkung. |
| Einheitliche Eingabe | Der Textprüfer erhält ausschließlich Betreff und Nachrichtentext, keine Absenderangaben oder Domains. Ich bereite beide Klassen nach denselben Regeln auf. Domainprüfungen erfolgen separat mit domains.csv. |
| Legitime Nachrichten bestätigen | Ich prüfe Herkunft und Kontext: beispielsweise einen bekannten, selbst ausgelösten Vorgang und eine Bestätigung im unabhängig geöffneten Kundenkonto. Eine passend aussehende Absenderadresse allein genügt nicht. |
| Phishing-Nachrichten bestätigen | Ich verwende dokumentierte Fälle aus dem Phishing-Radar und notiere die Quelle. Ich übernehme den verfügbaren Originaltext, nicht die redaktionelle Beschreibung oder die Expertenbewertung als Eingabe. |
| Ausschlüsse | Doppelte oder fast identische Nachrichten, Fälle mit ungeklärter Echtheit und Nachrichten mit sensiblen Informationen, die ich nicht sinnvoll anonymisieren kann. Anhänge werden nicht geöffnet. |
| Selbst geschriebene Nachrichten | Zehn Vergleichspaare mit jeweils zwei Varianten: einmal ohne und einmal mit einem gezielt ergänzten textlichen Warnsignal. Keine veränderten Linkdomains; diese werden separat geprüft. |
| Kennzeichnung | Für jedes untersuchte Warnsignal dokumentiere ich „vorhanden“, „nicht vorhanden“ oder „nicht beurteilbar“. Nicht erwähnte Merkmale in einer Quellenbewertung gelten nicht automatisch als abwesend. |

### 3. Aufteilung vor der Entwicklung

| Datenteil | Legitime Mails | Phishing-Mails | Selbst geschriebene Nachrichten | Gesamt |
|---|---|---|---|---|
| Entwicklung | 20 | 20 | 10 = 5 Paare | 50 |
| Abschließender Test | 20 | 20 | 10 = 5 Paare | 50 |

Die Zuordnung erfolgt zufällig und nachvollziehbar dokumentiert. Vergleichspaare und Nachrichten derselben erkennbaren Vorlage oder Kampagne bleiben zusammen. Falls dadurch die genaue 50/50-Aufteilung nicht möglich ist, hat die Trennung dieser Gruppen Vorrang.

Nach Festlegung der Aufteilung nutze ich die Testnachrichten nicht zur Anpassung der Regeln oder KI-Prompts. Änderungen zur Anonymisierung dokumentiere ich.

### 4. Auswahl legitimer Nachrichten

Bei Newslettern prüfe ich, ob ich den Newsletter bewusst abonniert habe und die Absender-Domain nachvollziehbar zum Anbieter gehört. Zusätzlich dokumentiere ich, soweit verfügbar, die von Gmail angezeigten Ergebnisse für SPF, DKIM und DMARC. Diese Ergebnisse unterstützen meine Einschätzung, gelten aber allein nicht als Beweis für eine legitime Nachricht. Bei automatisch ausgelösten Nachrichten prüfe ich zusätzlich, ob ich den zugehörigen Vorgang kenne. Unklare Fälle nehme ich nicht in den bewerteten Datensatz auf. Die technischen Angaben dienen nur der Überprüfung meiner Einordnung; der Textprüfer erhält weiterhin ausschließlich Betreff und Text.

### 5. Einheitliche Anonymisierung

Ich verwende in allen Nachrichten dieselben Ersetzungsregeln: Namen werden durch [NAME], persönliche Kennnummern durch [NUMMER] ersetzt. Allgemeine Anreden wie „Sehr geehrte Kundin“ bleiben erhalten. Fristen und andere für Warnsignale relevante Angaben entferne ich nicht pauschal. Änderungen dokumentiere ich. Geschwärzte Stellen in den Phishing-Screenshots ersetze ich nach denselben Regeln durch [NAME] bzw. [NUMMER]. Vom Stempel verdeckte Wörter markiere ich als [unleserlich].

### Bestandsaufnahme Posteingang (Grundlage der Entscheidung)
Mit KI-Hilfe gezählt (nur Absender und Betreff): ausreichend deutschsprachige Mails von Banken und Zahlungsdiensten (ca. 40 verschiedene Arten), keine Paketdienst-Mails, wenige Shop-Mails, viele Newsletter. Mails in anderen Sprachen werden nicht verwendet. Die genaue Zählung liegt nur lokal vor.

## 2026-11-30 – Entscheidung: Projekt in 5 Stufen

Mein Projekt soll nicht nur Text-Warnsignale prüfen, sondern auch verdächtige Links und gefährliche Dateianhänge erkennen, echte E-Mail-Dateien einlesen und eine Web-App bekommen. Damit Stufe 1 auf keinen Fall gefährdet wird, baue ich in Stufen mit festen Kontrollpunkten.

### Stufe 1 – Pflicht (bisheriger Plan, unverändert)
Regel-Engine (Text), Sprachmodell mit JSON-Antwort, Beleg-Prüfer, Domain-Prüfung mit data/domains.csv, Auswertung (Precision/Recall pro Warnsignal), Tests, README, AI_USAGE.md.

### Stufe 2 – Links (bis 10.01.)
- Eigene Regel: Sichtbarer Link-Text und tatsächliches Link-Ziel passen nicht zusammen (z. B. sichtbar "paypal.de", Ziel "paypa1-login.com"). Dazu wird die Lookalike-Prüfung aus domains.py wiederverwendet.
- Testdaten: data/links.csv mit ca. 30 selbst erstellten Paaren (sichtbarer Text, Ziel, Label harmlos/verdächtig). Die Liste schreibe ich VOR dem Code.
- Neue Datei: src/links.py

### Stufe 3 – Dateien (bis 10.01.)
- Eigene Regel: gefährliche Dateiendungen und Doppel-Endungen (z. B. "Rechnung.pdf.exe", "Foto.jpg.scr").
- Testdaten: data/dateinamen.csv mit ca. 30 selbst erstellten Dateinamen (Label harmlos/gefährlich). Die Liste schreibe ich VOR dem Code.
- Zusätzlich, nur als Referenz: Hash-Abfrage bei VirusTotal (kostenlose Public API, nur Hash, kein Datei-Upload).
- Neue Datei: src/files.py

### Stufe 4 – E-Mail-Dateien (.eml) einlesen
- Eine echte .eml-Datei wird eingelesen: Betreff, Text, Links (sichtbarer Text + Ziel) und Anhang-Namen werden herausgeholt und an Stufe 1–3 weitergegeben.
- Neue Datei: src/eml_reader.py
- Echte .eml-Dateien liegen nur in data/raw/ (gitignored), nie im Repo.

### Stufe 5 – Web-App
- Oberfläche zum Einfügen von Text oder Hochladen einer .eml-Datei, Ergebnis mit markierten Warnsignalen, Links und Anhängen.
- Für den Stand beim Regionalwettbewerb (Live-Demo); später ausbaubar fürs Handy.

### Zeitplan und Kontrollpunkte (verbindlich)

- 22.12.: Sind Regel-Engine, Tests und 50 markierte Nachrichten fertig? Wenn NEIN: Stufe 2 und 3 werden auf nach dem 10.01. verschoben.
- 03.01.: Ist die Auswertung von Stufe 1 fertig? Wenn NEIN: keine Erweiterungen mehr vor der Abgabe, alles Restliche kommt in den Ausblick der schriftlichen Arbeit.
- Stufe 4 und 5 sind für die Zeit zwischen 11.01. und 17.02. geplant (Live-Demo beim Regionalwettbewerb 18.–20.02.).
- Ich darf schon VOR dem 10.01. mit Stufe 4 und 5 anfangen, wenn ALLE diese Punkte erfüllt sind:
  1. Stufe 1–3 sind fertig und getestet (pytest läuft durch).
  2. Die Auswertung ist fertig (Tabellen in results/).
  3. Die schriftliche Arbeit ist als vollständiger erster Entwurf fertig (alle Kapitel, max. 15 Seiten).
  4. README.md und AI_USAGE.md sind aktuell.
- Wenn ich vor dem 10.01. an Stufe 4 oder 5 arbeite und dabei etwas an Stufe 1–3 oder der Arbeit auffällt, hat die Korrektur Vorrang.

### Sicherheitsregeln

- Keine echte Schadsoftware. Zum Testen der Hash-Abfrage nur die harmlose EICAR-Testdatei.
- Keine Anhänge aus echten Mails öffnen oder hochladen, nur Dateiname und Hash prüfen.
- Keine privaten Dateien zu VirusTotal hochladen.
- HTML aus .eml-Dateien wird nie angezeigt oder ausgeführt, externe Inhalte (Bilder, Tracking) werden nie geladen.
- Alle API-Schlüssel (Sprachmodell, VirusTotal) nur in .env, nie im Code, nie in der Web-Oberfläche, nie committen.

### Forschungsfrage und schriftliche Arbeit

- Die Forschungsfrage bleibt gleich (Regeln vs. Sprachmodell bei Text-Warnsignalen, Belege prüfen).
- Links und Dateien werden ein zusätzliches Kapitel ("Erweiterung: Links und Anhänge") mit eigener Messung.
- Die Erkennung schreibe ich selbst; VirusTotal dient nur als Vergleich, nicht als meine Leistung.
- Stufe 4 und 5 stehen im Ausblick, falls sie bis zur Abgabe nicht fertig sind.
- Die Anmeldung bei Jugend forscht bleibt unverändert; die Erweiterung erscheint in der Kurzfassung der Arbeit.

## 2026-12-01 – Warnsignale für den Textvergleich: 6 + 2

Ich übernehme die Aufteilung 6 + 2. Für den Vergleich zwischen Regeln und Sprachmodell nehme ich:

1. Zeitdruck
2. Drohung oder negative Konsequenzen
3. Aufforderung zur Dateneingabe oder zum Login
4. Unpersönliche Anrede
5. Gewinn- oder Belohnungsversprechen
6. Rechtschreib- oder Grammatikfehler

Begründung: Diese sechs Merkmale lassen sich anhand des Nachrichtentextes beurteilen, sodass beide Ansätze dieselben Informationen bekommen.
Verdächtige Links/Domains und ungewöhnliche Absender bleiben separate Prüfpunkte für die Erweiterungen. Im reinen Textvergleich sind sie nicht beurteilbar und werden nicht in die Kennzahlen einbezogen.
Zeitdruck und Drohung bleiben getrennt: Eine Nachricht kann eine kurze Frist nennen, ohne eine negative Konsequenz anzudrohen.
Gewinn-/Belohnungsversprechen behalte ich, obwohl es selten vorkommt, weil legitime Werbemails mit Gewinnspielen gut zeigen, ob die Ansätze Fehlalarme machen. Bei der Definition kläre ich, ob auch Rückerstattungen dazugehören.

## 2026-12-02 – Ergänzung der Anonymisierung: [EMAIL]

Ergänzung zu „5. Einheitliche Anonymisierung“ (Eintrag 2026-11-30): Jede E-Mail-Adresse wird vollständig durch [EMAIL] ersetzt, für Phishing-Mails und echte Vergleichsmails gleichermaßen.

## 2026-12-03 – Aufteilung Entwicklung/Test: bereits bekannte Mails nur in der Entwicklung

Ich entscheide mich für Option A, weil alle 20 Radar-Mails bereits bekannt sind und mehrere davon das Codebuch mitgeprägt haben.

**Phishing-Mails:** Die 20 Radar-Mails aus November gehören zur Entwicklung. Die 20 Testmails werden zufällig aus den geeigneten, bisher ungenutzten Archivmails von September und Oktober gezogen. Das weicht vom Plan vom 30.11. (zufällige Aufteilung) ab und ist damit ein rückblickender Test an Mails aus einem anderen Zeitraum. Wie gut die Regeln künftige Kampagnen erkennen, bleibt offen.

**Legitime Mails:** Zwölf Mail-Arten werden vorsorglich für die Entwicklung reserviert, weil ihre Betreffe beim Entwurf des Codebuchs besprochen wurden. Die zwölfte reservierte Art ist der Anmeldecode, der vorsorglich in die Entwicklung gelegt wurde, damit er vor der Ziehung nicht gelesen werden muss. Pro Art wird eine nachweislich legitime Mail aufgenommen. Alle zwölf Arten bleiben vom Test ausgeschlossen. Die restlichen Mail-Arten werden zufällig und ohne Zurücklegen gezogen. Sind alle zwölf reservierten Arten vertreten, gehen die ersten acht gezogenen Arten in die Entwicklung und die nächsten 20 in den Test. Fehlen reservierte Arten, wird die Entwicklung entsprechend auf 20 aufgefüllt. Auch hier wird genau eine nachweislich legitime Mail pro Art verwendet.

**Für beide Gruppen:** Identische oder nahezu identische Vorlagen bleiben in derselben Menge. Vor der Ziehung wird ein fester Startwert (Seed) festgelegt. Zufallsverfahren und Reihenfolge der Kandidaten werden festgehalten, damit sich die Auswahl wiederholen lässt. Kandidatenliste und konkrete Zuordnung liegen nur lokal (nicht öffentlich).

## 2026-12-03 – Ergänzung der Anonymisierung: weitere Platzhalter

Ergänzung zu „5. Einheitliche Anonymisierung“ (Eintrag 2026-11-30) und zu [EMAIL] (Eintrag 2026-12-02). Die Regeln gelten für Phishing-Mails und echte Vergleichsmails gleichermaßen.

- Kaufdetails: Produkt, Preis und Händler werden durch [PRODUKT], [BETRAG] und [HÄNDLER] ersetzt.
- Adressen und Kontodaten werden vollständig durch [ADRESSE] bzw. [KONTODATEN] ersetzt, auch sichtbare Endziffern.
- Namen anderer Personen werden durch [NAME] ersetzt. Private Zahlungsmitteilungen werden entfernt.
- Codes werden überall in der Mail durch [NUMMER] ersetzt. Gültigkeitsdauer und Warnhinweise bleiben erhalten.
- Bleiben sensible Angaben erkennbar oder verändert die Anonymisierung ein untersuchtes Warnsignal, wird die Mail nicht aufgenommen.

## 2026-12-03 – Ausschlüsse und Ersatz bei der Auswahl

Ausgeschlossen werden Nachrichten zu Führerschein, Studium und Bewerbung, fremdsprachige Nachrichten sowie Mails, deren sensible Angaben sich nicht entfernen lassen, ohne ein untersuchtes Warnsignal zu verändern.

Abweichend vom bisherigen Plan schätzen wir die Sprache vor der Ziehung anhand von Betreff und Absender nur vorläufig ein. Beim Übertragen prüfen wir, ob der Haupttext deutsch ist. Fällt eine ausgewählte Mail aus, rückt die nächste geeignete, noch ungenutzte Art aus der vorab festgelegten Zufallsreihenfolge in dieselbe Menge nach. Für die Entwicklung reservierte Arten bleiben vom Test ausgeschlossen. Jeden Ersatz und seinen Grund dokumentieren wir privat.

## 2026-12-05 – Phishing-Testkandidaten: Sicherung, Ausschluss, Ersatzregel

**Sicherung des Archivs:** Das Archiv des Phishing-Radars liegt vollständig auf einer einzigen Seite und reicht über September und Oktober hinaus zurück. Ein erster Abruf mit einem Web-Werkzeug hatte die Seite unbemerkt gekürzt und deshalb nur einen Teil der Einträge gezeigt. Am 05.12. wurde die vollständige Seite lokal gesichert (nicht öffentlich, mit Prüfsumme). Aus der Sicherung wurden per Skript nur Datum und Marke der Einträge ausgelesen, keine Texte.

**Ausschluss eines Kandidaten:** Beim Untersuchen des Seitenaufbaus hat Claude Code versehentlich einen Satzanfang aus dem Kommentar der Verbraucherzentrale zu einem Eintrag gesehen, der zwei Merkmale dieser Nachricht nannte. Den Ausschnitt selbst habe ich nicht gesehen; die zwei Merkmale kenne ich aber aus der Beschreibung von Claude Code. Der Eintrag wird deshalb von der Testmenge ausgeschlossen.

**Ersatzregel bei Phishing-Mails:** Stellt sich beim Abtippen heraus, dass eine Test-Mail nahezu dieselbe Vorlage wie eine Mail aus der Entwicklungsmenge nutzt, wird sie durch den nächsten geeigneten Kandidaten aus der festgelegten Zufallsreihenfolge (gleicher Startwert) ersetzt. Jeden Ersatz und seinen Grund dokumentiere ich privat.

## 2026-12-05 – Startwert und Verfahren der Ziehung

Festgelegt vor der Ziehung. Der Commit dieses Eintrags dokumentiert, dass der Startwert feststand, bevor eine Zuordnung existierte.

- **Startwert:** 1000492. Er wird nicht geändert, auch nicht, wenn das Ergebnis ungünstig erscheint.
- **Werkzeug:** Python 3.12.10, Standardmodul `random`. Das Skript `src/ziehung.py` ist öffentlich.
- **Reihenfolge der Kandidaten:** Die Kandidaten werden vor der Ziehung nach ihrer Kennung sortiert eingelesen, damit dieselbe Eingabe immer dieselbe Ausgangsreihenfolge hat.
- **Fest in der Entwicklung (nicht gezogen):** die 12 reservierten legitimen Mail-Arten und die 20 November-Mails aus dem Radar.
- **Legitime Mails:** Kandidaten sind 34 offene Mail-Arten; Gruppen zählen je als ein Kandidat. Aus ihnen wird eine zufällige Reihenfolge ohne Zurücklegen erzeugt. Die ersten 8 gehen in die Entwicklung, die nächsten 20 in den Test. Die übrigen bilden in dieser Reihenfolge die Reserve für Ersatzfälle.
- **Phishing-Mails:** Kandidaten sind die 43 Archiv-Einträge P01–P44 ohne P12 (September/Oktober). Aus ihnen wird ebenso eine zufällige Reihenfolge erzeugt. Die ersten 20 gehen in den Test, die übrigen bilden die Reserve.
- **Arten und Gruppen mit mehreren Mails:** Wird eine Art oder Gruppe gezogen, zu der mehrere Mails gehören, werden ihre Mails, die die Auswahlregeln erfüllen, nach Datum und Uhrzeit sortiert, und mit dem Startwert wird eine davon gezogen. Welche Mails zu welcher Gruppe gehören, steht vor diesem zweiten Schritt in der privaten Kandidatenliste fest. Die Liste ist vollständig: Sie enthält alle Mails der gezogenen Art bzw. Gruppe, die die Auswahlregeln erfüllen, ohne Ausnahme.
- **Ablauf:** Erst wird dieser Eintrag committet und gepusht, dann schreibe ich das Skript, dann wird das fertige Skript committet und gepusht, und erst danach wird es ausgeführt. Am Skript wird nach dem Ausführen nichts mehr geändert.
- Kandidatenlisten und Zuordnung liegen nur lokal (nicht öffentlich).

## 2026-12-06 – Ziehung Schritt 1 durchgeführt

Ich habe Schritt 1 der Ziehung (Arten/Gruppen und Phishing-Einträge) mit dem Skript aus Commit `9d1baa3` und dem Startwert 1000492 ausgeführt. Eingelesen wurden 34 legitime und 43 Phishing-Kandidaten. Die Dateien liegen nur lokal; ihre SHA-256-Prüfsummen:

| Datei | SHA-256 |
|---|---|
| Kandidatenliste legitim | `c851c40061ed3cac6290625ddaf181bd703b8c21e3536cf0f0afa269d9fa4c5c` |
| Kandidatenliste Phishing | `e03c8bc2e38c63e2c6692e49dd37a0e1d880d6c2935a3075b04a4a639a992c7c` |
| Zuordnung Schritt 1 | `b6c7f411d0f0360ce707a374c7559964fbc69be20f4fd18e29959375e3e78942` |

Diese drei Dateien werden ab jetzt nicht mehr verändert. Die Mail-Liste für Schritt 2 kommt in eine eigene Datei, Ersatzfälle werden in einem eigenen privaten Ersatz-Protokoll dokumentiert.

## 2026-12-06 – Regeln für die Mail-Auswahl (Schritt 2), festgelegt nach der Artenziehung

Diese beiden Regeln habe ich nach Schritt 1 (Artenziehung) und vor Schritt 2 (Auswahl einer Mail pro Art bzw. Gruppe) festgelegt. Sie betreffen nur, welche Mails in die Liste für Schritt 2 kommen, nicht die bereits gezogenen Arten.

- **Stichtag:** Für die Mail-Auswahl zählen nur Mails, die bis einschließlich 03.12.2026 (deutsche Zeit, MEZ) angekommen sind, also derselbe Stand wie die eingefrorene Kandidatenliste. Neue Mail-Arten nach dem 03.12. werden nicht aufgenommen. Grund: Das Postfach wächst weiter; ohne Stichtag wäre die Liste nicht wiederholbar.
- **Datenschutz:** Quittungen, bei denen schon Absender oder Betreff auf Glücksspiel schließen lassen, werden ausgeschlossen. Die betroffene Testmail bleibt ungeöffnet. Ob der Platzhalter [HÄNDLER] allein gereicht hätte, ist ungeprüft. Anlass war eine solche Quittung in einer bereits gezogenen Art; die Regel gilt aber allgemein für alle Kandidaten und ändert nichts an den gezogenen Arten.

## 2026-12-06 – Nachtrag zu Schritt 2: Abgrenzung der Werbe-Newsletter

Unter den Mails des Newsletter-Absenders einer bereits gezogenen Art (Werbe-Newsletter, Entwicklung) befinden sich drei Mails mit Bezug zu einer Bestellung: zwei Bestell-Mails und eine Nachfrage zum Einkauf. Sie gehören inhaltlich zur Gruppe „Bestellvorgang“ (G3) desselben Händlers und zählen deshalb nicht zur Art Werbe-Newsletter. Sie werden auch G3 nicht zugerechnet, weil die Gruppe in der eingefrorenen Kandidatenliste festgelegt ist. So können Angaben aus derselben Bestellung nicht über die Werbe-Newsletter in die Entwicklung gelangen, falls die Bestellgruppe später aus der Reserve in den Test nachrückt. Begrüßung und Gewinnspiel-Ankündigung bleiben als Werbung desselben Absenders in der Art. Festgelegt vor der Mail-Auswahl; die Testmails bleiben ungeöffnet.

## 2026-12-06 – Mail-Liste für Schritt 2 erstellt

Die private Mail-Liste für Schritt 2 enthält 127 Mails zu den 28 gezogenen legitimen Arten bzw. Gruppen. Stichtag und Regeln wie beschlossen (Einträge 2026-12-06: Regeln für die Mail-Auswahl, Nachtrag Abgrenzung der Werbe-Newsletter). Erfasst wurden nur Absender, Betreff, Datum und Uhrzeit; keine Mail wurde geöffnet.

Zeitpunkte stehen im Format JJJJ-MM-TT HH:MM:SS. Die Sekunden wurden ergänzt, weil bei einer Gruppe zwei Mails in derselben Minute ankamen und ihre Reihenfolge sonst nicht eindeutig gewesen wäre. Der Kommentar im Skript nennt noch HH:MM; das Skript bleibt unverändert, da es die Zeitpunkte als Text sortiert und das längere Format dieselbe Ordnung ergibt.

SHA-256 der Mail-Liste: `3ef62430cce2b74faaae5aa156716f6d937302686a554430b96f4463d6dae22b`

Die Mail-Liste wird ab jetzt nicht mehr verändert.

## 2026-12-06 – Ziehung Schritt 2 durchgeführt

Ich habe Schritt 2 der Ziehung (eine Mail pro gezogener Art bzw. Gruppe) mit dem Skript aus Commit `9d1baa3` und dem Startwert 1000492 ausgeführt, auf Grundlage der Mail-Liste mit der oben genannten Prüfsumme.

SHA-256 der Zuordnung Schritt 2: `b5b926d95983fc81e34370e2fc0a850c252e12be79ff18e4d8a3bee73a0a9c8e`

Die Datei wird ab jetzt nicht mehr verändert.

## 2026-12-06 – Auswahl der Mail bei den reservierten Arten

Für die 12 für die Entwicklung reservierten legitimen Mail-Arten wird keine Zufallsziehung durchgeführt. Stattdessen gilt eine feste, vorab festgelegte Regel:

- Für jede der 12 reservierten Arten wird die chronologisch älteste zulässige Mail aus dem Bestand zum Stichtag 03.12.2026 (deutsche Zeit, MEZ) ausgewählt.
- Die bereits festgelegten Ein- und Ausschlusskriterien gelten weiterhin.
- Bei identischem Empfangszeitpunkt (auf die Sekunde) entscheidet die kleinere Gmail-Nachrichtenkennung (als Hexadezimalzahl verglichen). Sie ist stabil und wird privat dokumentiert.
- Diese Regel wird vor der Auswahl dokumentiert und committet.
- Die eingefrorenen Listen, Zuordnungen, Prüfsummen und Skripte bleiben unverändert. Die Testmenge bleibt vollständig unberührt.
- Die konkrete Auswahl wird ausschließlich in den privaten Projektdateien dokumentiert.

Begründung: Die reservierten Arten dienen ausschließlich der Entwicklung und nicht der abschließenden Leistungsmessung. Eine deterministische, vorab festgelegte Auswahlregel verhindert eine nachträgliche subjektive Auswahl und gewährleistet die Reproduzierbarkeit ohne eine zusätzliche Zufallsziehung.

## 2026-12-06 – Mögliche vorgangsbezogene Abhängigkeiten zwischen Entwicklung und Test (methodische Einschränkung)

Die Auswahlregel für die reservierten Arten (älteste Mail) wird ohne Ausnahme angewendet. Dabei und beim Abgleich mit der Zuordnung aus Schritt 2 zeigte sich, dass einige Mails der Entwicklung zeitlich nah an Mails des Tests liegen und vermutlich zum selben Vorgang gehören. Geprüft wurde systematisch jede legitime Mail der Entwicklung gegen jede legitime Mail des Tests auf: gleicher Anbieter und gleicher oder folgender Kalendertag (MEZ); mit deutscher Ortszeit einschließlich Sommerzeit ergibt sich dasselbe Ergebnis. Grundlage waren nur Absender und Empfangszeitpunkte; keine Mail wurde geöffnet. Unterschieden wird:

- **Zeitliche Nähe:** festgestellt (anhand der Empfangszeitpunkte).
- **Gemeinsamer Vorgang:** Annahme, nicht belegt.
- **Gemeinsame Angaben im Text:** nicht geprüft und nicht prüfbar, da die Testmails ungelesen bleiben.

| Entwicklung | Test | Zeitliche Nähe (festgestellt) | Vermuteter Vorgang (Annahme) |
|---|---|---|---|
| R01, R02, R03 | K10 | gleicher Tag, ca. 2 Stunden Abstand | Kontoeröffnung bei einem Zahlungsdienst |
| R05 | K19 | gleicher Tag, ca. 15 Minuten Abstand | Einrichtung des Online-Bankings |
| R07 (schwächer) | K19 | folgender Tag | Umfrage nach der Kontoeinrichtung |
| K11, K12, K14 | K10 | gleicher Tag, ca. 1,5–2 Stunden Abstand | Kontoeröffnung bei einem Zahlungsdienst |
| K18 | K16, K17 | gleicher Tag, wenige Minuten Abstand | Neueinrichtung eines Geräts beim Online-Banking |
| K34 | K35 | folgender Tag | kein gemeinsamer Vorgang erkennbar (verschiedene Benachrichtigungsarten) |
| R11 (bedingt) | – | gleicher Tag wie die Bestellgruppe G3 | nur relevant, falls G3 aus der Reserve in den Test nachrückt |

Die Zeilen mit K11, K12, K14, K18 und K34 entstehen nicht durch die reservierten Arten, sondern durch die Zufallsziehung: Arten desselben Anbieters, die zeitnah verschickt wurden, sind unterschiedlichen Mengen zugeteilt worden. Die Regel „nahezu identische Vorlagen bleiben in derselben Menge“ erfasst nur gleiche Vorlagen, nicht verschiedene Vorlagen desselben Vorgangs.

Ob dadurch Informationen aus der Entwicklung in den Test gelangen (Data Leakage), ist weder nachgewiesen noch ausgeschlossen. Ich halte das als methodische Einschränkung für die schriftliche Arbeit fest.

**Sensitivitätsanalyse (vorab festgelegt):** Bei der Auswertung werden die Ergebnisse zusätzlich ohne die betroffenen Testmails (K10, K16, K17, K19, K35) berechnet. Beide Ergebnisse werden berichtet.

Die Auswahl der 12 Mails bei den reservierten Arten ist privat dokumentiert (SHA-256: `359d41de2247f48f0a05a82856ddbb0a91b41a1121125218df81653a4f75021f`); die Datei wird ab jetzt nicht mehr verändert.

## 2026-12-07 – Abschrift: Webadressen, Anschriften, fehlender Betreff

Ergänzung zu „5. Einheitliche Anonymisierung“ (2026-11-30) und den Ergänzungen vom 02.12. und 03.12. Gilt für Phishing-Mails und echte Vergleichsmails gleichermaßen.

- **Webadressen:** Sichtbare Webadressen in Betreff und Nachrichtentext werden durch [LINK] ersetzt, mit oder ohne Protokoll (https://, http://, www.…, beispiel.de/hilfe). Satzzeichen außerhalb der Adresse bleiben erhalten. E-Mail-Adressen werden weiterhin vollständig durch [EMAIL] ersetzt. Bei verlinkten Wörtern und Buttons wird nur die sichtbare Beschriftung übernommen.
- **Postanschriften:** Alle Postanschriften, auch Firmenanschriften im Impressum, werden durch [ADRESSE] ersetzt. Die übrige sichtbare Fußzeile bleibt erhalten. Verändert eine Ersetzung ein Warnsignal, gilt die bestehende Ausschluss- und Ersatzregel.
- **Fußzeile und Layout:** Die sichtbare Fußzeile wird vollständig übernommen (Impressum, Signatur, Abmeldehinweis) und nach denselben Regeln anonymisiert. Rein visuelle Zeilenumbrüche entfallen. Echte Absätze und erkennbare Fehler bleiben erhalten. Spalten werden von links nach rechts gelesen, jede von oben nach unten.
- **Fehlender Betreff:** Ist der Betreff im Screenshot nicht abgebildet, steht im Betrefffeld [nicht sichtbar]. Er wird nie durch den Radar-Titel ersetzt. Die Labels beschreiben die sichtbare Eingabe, die auch Regeln und Sprachmodell erhalten. Ist im sichtbaren Text kein Signal erkennbar, ist „nicht vorhanden“ zulässig. Der fehlende Betreff allein führt nicht zu „nicht beurteilbar“. Die Sonderregeln des Codebuchs gelten weiter. Fehlende Betreffe und abgeschnittene Texte werden getrennt nach Herkunft gezählt.
- [LINK] und [nicht sichtbar] stammen aus der Bearbeitung und zählen für sich allein nicht als Warnsignal. Beide stehen in der Platzhalterliste von `WARNSIGNALE.md`.

Diese Festlegungen sind neu und gelten vor dem Abtippen der Entwicklungsmenge. Sie sind keine frühere Präregistrierung. Eine vorläufige Regel vom 06.12. (fehlender Betreff je Signal prüfen, sonst „nicht beurteilbar“) wird damit ersetzt, bevor ein Label vergeben wurde.

## 2026-12-07 – Ergänzung der Anonymisierung: [ORT] und [ZEITPUNKT]

Ergänzung zu „5. Einheitliche Anonymisierung“ (2026-11-30) und den späteren Ergänzungen. Gilt für Phishing-Mails und echte Vergleichsmails gleichermaßen.

- **[ORT]:** Persönliche Ortsangaben, z. B. der Ort einer Anmeldung, werden durch [ORT] ersetzt.
- **[ZEITPUNKT]:** Zeitpunkte von Ereignissen, z. B. wann eine Anmeldung stattfand, werden durch [ZEITPUNKT] ersetzt. [ZEITPUNKT] nur für bereits eingetretene Ereignisse; künftige Zeitpunkte bleiben stehen.
- **Fristen bleiben erhalten:** Fristen für den Empfänger werden nicht ersetzt, weil sie für das Warnsignal Zeitdruck relevant sind.
- Beide Platzhalter stammen aus der Bearbeitung und zählen für sich allein nicht als Warnsignal. Verändert eine Ersetzung ein Warnsignal, gilt die bestehende Ausschluss- und Ersatzregel.

Die beiden Platzhalter wurden beim Probelauf am 07.12. eingeführt, vor der Vergabe von Labels.

**Nachtrag 2026-12-08 – engere Regel für [ZEITPUNKT]:** [ZEITPUNKT] ersetzt nur noch Geburtsdaten sowie Reise- und Abwesenheitsdaten. Ablaufdaten von Karten fallen unter [KONTODATEN]. Alle anderen Zeitangaben bleiben originalgetreu stehen, z. B. Anmeldungen, Bestellungen, Lieferungen, Fristen und Aktionen. Das Beispiel „wann eine Anmeldung stattfand“ aus dem Eintrag vom 07.12. gilt damit nicht mehr.

**Begründung:** Geburtsdaten und Abwesenheitsdaten sind die Zeitangaben, die tatsächlich etwas über mich verraten (Identität bzw. wann ich nicht zu Hause bin). Andere Zeitangaben sind ohne Namen und Ort nicht persönlich. Sie bleiben, damit die Abschrift möglichst nah am Original ist und keine Information verloren geht, die für ein Warnsignal wichtig sein könnte.

**Zeitpunkt und Folgen:** Die Änderung erfolgte beim Abtippen der Entwicklungsmenge, vor der Vergabe von Labels. Die 4 bisherigen Ersetzungen in 4 Entwicklungsmails (Login- bzw. Bestellzeiten) wurden rückgängig gemacht und die Abschriften neu mit dem Original abgeglichen.

## 2026-12-09 – Vergleichspaare: Zielsignale, Speicherort und Aufteilung (vor dem Schreiben)

**Zielsignale:** Grundlage sind die endgültigen Labels der 40 echten Entwicklungsmails (Stand 09.12.). Die vier seltensten Signale nach Anzahl „vorhanden“ erhalten je zwei Paare, die übrigen zwei je eines: Gewinn (5), Zeitdruck (14), Drohung (16), Anrede (20) je zwei Paare; Rechtschreibung (21) und Dateneingabe/Login (23) je ein Paar. „Nicht beurteilbar“ kam bei keinem Signal vor. Bei Gleichstand hätte die Reihenfolge der Signale im Codebuch entschieden; es gab keinen.

**Paar-IDs:** V01–V10, Varianten VxxA (ohne Zielsignal) und VxxB (mit Zielsignal). Zuordnung in der Reihenfolge des Codebuchs: V01–V02 Zeitdruck, V03–V04 Drohung, V05 Dateneingabe/Login, V06–V07 Anrede, V08–V09 Gewinn, V10 Rechtschreibung.

**Regeln für die Paare:** A ist eine frei erfundene, harmlose Nachricht. B entsteht durch genau eine gezielte Änderung, mit der das Zielsignal von „nicht vorhanden“ auf „vorhanden“ wechselt. Die anderen fünf Labels bleiben gleich. Keine Formulierungen aus echten Mails oder dem Phishing-Radar. B erhält keine automatische Klasse. Alle 10 Paare werden vor dem Regel-Code geschrieben und gelabelt und zunächst in einer privaten Datei gespeichert (`privat/paare.xlsx`, nicht öffentlich).

**Aufteilung:** Von jedem doppelt vertretenen Zielsignal kommt ein Paar in die Entwicklung und eines in den Test. Von den zwei Einzelpaaren (V05, V10) kommt ebenfalls eines in jede Menge. A und B eines Paares bleiben immer zusammen. Jede Menge enthält damit 5 Paare mit 5 verschiedenen Zielsignalen.

**Losverfahren:** Python 3.12.10, ein einziger Zufallsgenerator `random.Random(1000492)` für alle fünf Losentscheide, ohne Neustart dazwischen. Reihenfolge der Losentscheide: Zeitdruck (V01, V02), Drohung (V03, V04), Anrede (V06, V07), Gewinn (V08, V09), danach die Einzelpaare (V05, V10). Bei jedem Losentscheid werden die beiden IDs aufsteigend sortiert; `generator.choice(…)` bestimmt die ID für die Entwicklung, die andere kommt in den Test. Die Kernfunktion des Ziehungsskripts schreibe ich selbst.

**Ablauf:** Vor der Ziehung werden die SHA-256 der fertigen Paardatei und das Ziehungsskript veröffentlicht. Die Ziehung wird genau einmal ausgeführt und nicht wegen eines unerwünschten Ergebnisses wiederholt. Die Prüfsumme des Ergebnisses wird dokumentiert. Nur die 5 Entwicklungspaare kommen auf Platz 41–50 der Arbeitsmappe. Die Testpaare bleiben bis zur Auswertung getrennt.

**Grenze:** Mit fünf Paaren je Menge können nicht alle sechs Signale in beiden Mengen vorkommen. Rechtschreibung und Dateneingabe/Login sind jeweils nur in einer Menge vertreten.

## 2026-12-10 – Vergleichspaare fertig: Prüfsumme vor der Ziehung

Alle 10 Paare (V01–V10, je Variante A und B) sind geschrieben, gelabelt und inhaltlich geprüft. Lokale Prüfung: Bei allen Paaren wechselt nur das Zielsignal von „nicht vorhanden“ (A) auf „vorhanden“ (B), die anderen fünf Labels sind gleich, alle Belege stehen wörtlich im Betreff oder Text, A und B unterscheiden sich an genau einer Stelle (1–5 Wörter). Kein Betreff und kein Satz mit mindestens vier Wörtern stimmt mit den 40 echten Abschriften überein; übereinstimmend sind nur kurze Anreden mit [NAME]. Sinngemäße Überschneidungen habe ich selbst geprüft.

Die Paardatei liegt nur privat (`privat/paare.xlsx`) und wird ab jetzt bis nach der Ziehung nicht mehr verändert.

SHA-256 der Paardatei: `7ab838c4e091b34b93e9b25d60e7b195b5f2ebf59e0524fe9b58d1f3421f895f`

Als Nächstes wird das Ziehungsskript veröffentlicht; erst danach wird die Ziehung einmal ausgeführt (Verfahren: Eintrag vom 09.12.).

## 2026-12-12 – Präregistrierung der Paar-Ziehung

Vor der Ziehung festgehalten. Das Verfahren steht im Eintrag vom 09.12., die Paardatei im Eintrag vom 10.12.

| Angabe | Wert |
|---|---|
| Ziehungsskript | `src/paarziehung.py` |
| Skript-Commit | `d6a198874c5d34c542be51833ac712eccb96d593` (d6a1988, 10.12.2026) |
| SHA-256 des Skripts | `c93c23bbb1bc2c6d251361771f7c14844a80d2391464f3757d0ab4e6c83b5cf3` |
| Paardatei | `privat/paare.xlsx`: SHA-256 `7ab838c4e091b34b93e9b25d60e7b195b5f2ebf59e0524fe9b58d1f3421f895f`, stimmt mit der Prüfsumme im Skript und im Eintrag vom 10.12. überein |
| Startwert | `1000492` |
| Python-Version | 3.12.10 |
| Ausgabedatei | `privat/zuordnung-paare.md`: existiert vor der Ziehung noch nicht (geprüft am 12.12.) |

Geprüft am 12.12.: Das Skript ist seit Commit d6a1988 unverändert (keine lokalen Änderungen, keine späteren Commits).

**Die Ziehung wird genau einmal ausgeführt.** Das Ergebnis wird nicht verworfen und nicht wiederholt, auch nicht bei einer unerwünschten Zuordnung.

Technischer Abbruch: Bricht das Skript mit einer Fehlermeldung ab, bevor `privat/zuordnung-paare.md` geschrieben wurde, zählt das nicht als Ziehung. Dann wird nur die Ursache behoben (z. B. falscher Ordner oder fehlendes Paket). Skript, Paardatei und Startwert bleiben unverändert. Danach wird neu gestartet und der Abbruch hier dokumentiert.

Stimmt die Prüfsumme der Paardatei nicht oder bleibt eine unvollständige `privat/zuordnung-paare.md` zurück, gilt die Ziehung als nicht durchgeführt. Der Vorfall wird dokumentiert und die Ziehung neu präregistriert.

### Nachtrag 12.12.2026: Ziehung durchgeführt

| Angabe | Wert |
|---|---|
| Zeitpunkt | 12.12.2026, ca. 19:52 |
| Befehl | `python -m src.paarziehung` (im Projektordner, .venv aktiv, Python 3.12.10) |
| Verlauf | einmal ausgeführt, ohne Abbruch; Ausgabe „Prüfsumme der Paardatei bestätigt“ und „Gespeichert: privat\zuordnung-paare.md“ |
| SHA-256 der Ausgabedatei | `e96c020cb62c7580e6bed86fec5133b6e0be99156a7481700b243c5b1d2c2155` |

`privat/zuordnung-paare.md` ist ab jetzt eingefroren: Sie wird nur noch gelesen, nicht mehr verändert.

## 2026-12-13 – Entscheidungen zur Domainliste

- Ich verwende 15 direkte Paare. Zu jeder der 15 echten Domains gehört genau ein Lookalike. Die gewählten Veränderungen sind fünf Buchstabendreher, fünf Zusatzwörter und fünf andere Endungen.
- Bei den echten Domains sind Subdomains erlaubt. Ich behalte die 15 ausgewählten Domains einschließlich ihrer Subdomains in der festgelegten Reihenfolge bei.
- Für alle fünf Lookalikes der Kategorie „andere Endung“ verwende ich `.example`. Dabei ändere ich ausschließlich die letzte Endung.
- Die Datei `data/domains.csv` enthält nur die Spalten `domain` und `label`. Sie verwendet ein Semikolon als Trennzeichen und wird als UTF-8 ohne BOM gespeichert.
- Ich checke die geprüfte CSV vor Beginn der Implementierung von `domains.py` ein. Dieser Eintrag hält die Entscheidungen fest, die bei der Erstellung der vorliegenden Liste umgesetzt wurden.

## 2026-12-18 – Regel-Engine: Ein- und Ausgabe jeder Regel

Festgelegt vor dem ersten Regel-Code.

- **Eingabe:** Jede Regel erhält Betreff und Nachrichtentext als zwei getrennte Werte.
- **Ausgabe:** Jede Regel gibt ein Paar (Label, Beleg) zurück. Das Label ist einer der drei Werte aus `WARNSIGNALE.md` (Option C): „vorhanden“, „nicht vorhanden“ oder „nicht beurteilbar“.
- **Beleg bei „vorhanden“:** ein möglichst kurzes, zusammenhängendes Zitat aus genau einem Feld (Betreff oder Text), das das Signal begründet. Gesucht wird ohne Beachtung der Groß- und Kleinschreibung. Das Zitat wird aber in der Schreibweise des Originals übernommen, weil `beleg_vorhanden` die Groß- und Kleinschreibung beachtet.
- **Beleg bei „nicht vorhanden“ und „nicht beurteilbar“:** leer.
- **Betreff [nicht sichtbar]:** Besteht der Betreff nur aus [nicht sichtbar], wird er übersprungen. Geprüft wird dann nur der Text.
- **Reihenfolge:** 1. Wird ein Beleg gefunden, ist das Label „vorhanden“. 2. Erst ohne Beleg wird geprüft, ob das Kriterium für „nicht beurteilbar“ erfüllt ist. 3. Sonst ist das Label „nicht vorhanden“.
- **Kriterium für „nicht beurteilbar“:** Für jedes Signal lege ich ein mechanisches Kriterium fest und dokumentiere es hier, bevor ich die Kernfunktion dieses Signals schreibe.

**Begründung:**
- Regeln und Sprachmodell liefern dasselbe Format (Label + Beleg). So lassen sich beide gleich auswerten, und der Beleg-Prüfer gilt für beide.
- Ein Beleg aus genau einem Feld lässt sich wörtlich wiederfinden. Ein Zitat über die Grenze zwischen Betreff und Text stünde in keinem Feld.
- Ein Beleg im sichtbaren Text reicht für „vorhanden“, auch wenn an anderer Stelle etwas fehlt. Das entspricht der Regel im Codebuch (z. B. Signal 6: „Ein belegter Fehler im sichtbaren Text reicht unabhängig von der Lücke“).
- [nicht sichtbar] ist ein Marker aus der Bearbeitung und zählt laut Codebuch für sich allein nicht als Warnsignal. Die offene Frage, ob der Marker dem Sprachmodell die Klasse verrät, bleibt davon unberührt.

### Zeitdruck: „nicht beurteilbar“ und Wahl des Belegs (jeweils Option A)

Festgelegt vor der Kernfunktion `zeitdruck`.

**1. Kriterium für „nicht beurteilbar“:** „Nicht beurteilbar“ gilt, wenn eine Aufforderung an den Empfänger erkennbar ist, die zugehörige Frist aber offenbleibt. Konkret: Direkt nach einem Frist-Anfang wie „innerhalb von“, „bis“ oder „spätestens“ folgt [unleserlich] oder das Textende. Als Textende gilt auch, wenn nach dem Frist-Anfang nur noch Leerzeichen, Zeilenumbrüche oder Satzzeichen (. , ! ? : … und drei Punkte) folgen.
- Zuerst werden Betreff und Nachrichtentext vollständig geprüft. Ergibt sich an anderer Stelle ein eindeutiger Beleg für Zeitdruck, lautet das Ergebnis „vorhanden“.
- Eine unleserliche Stelle ohne Bezug zur Aufforderung löst „nicht beurteilbar“ nicht aus.
- Im Code gilt der Frist-Anfang selbst als Hinweis auf die Aufforderung. Eine eigene Erkennung von Aufforderungen gibt es für dieses Kriterium nicht.

**2. Wahl des Belegs bei mehreren gültigen Belegen:** Verwendet wird der erste Beleg im Betreff. Gibt es dort keinen, wird der erste Beleg im Nachrichtentext verwendet. „Erster“ meint die Position im Originaltext. Der Beleg bleibt ein kurzes, zusammenhängendes Originalzitat. Ein bloßer Worttreffer zählt nicht als gültiger Beleg, z. B. „sofort“ in „Sie müssen nicht sofort antworten“.

**Begründung:** Beide Kriterien sind mechanisch und damit wiederholbar: Dieselbe Eingabe ergibt immer dasselbe Label und denselben Beleg, unabhängig von der Reihenfolge der Prüfungen im Code.


## 2026-12-24 – Bekannte Grenzen der Regeln in den Tests

**Entscheidung:** Ich möchte bekannte Grenzen mit `xfail` markieren, damit sie nachvollziehbar dokumentiert bleiben und sich von neuen Fehlern oder noch fehlenden Funktionen unterscheiden lassen.

**Erster Fall:** Die Zeitdruck-Regel erkennt nicht, ob die Frist für den Absender oder den Empfänger gilt.

## 2026-12-26 – Unpersönliche Anrede: „nicht beurteilbar“

**Entscheidung:** Wenn der Nachrichtentext mit `[unleserlich]` oder `...` beginnt und die ursprüngliche Anrede dadurch nicht erkennbar ist, gilt „nicht beurteilbar“.

**Begründung:** Bei einem unlesbaren Nachrichtenanfang kann nicht sicher festgestellt werden, ob eine persönliche, eine unpersönliche oder gar keine Anrede vorhanden war.

**Bekannte Grenze:** Unmarkierte, abgeschnittene Anfänge erkennt die Regel nicht. In der Entwicklungsmenge gibt es keinen Fall mit dem Label „nicht beurteilbar“ bei der Anrede.

### Unpersönliche Anrede: Wahl des Belegs

**Entscheidung:** Als Beleg wird die vollständige erste Anrede zitiert, nicht nur das Begrüßungswort. Sie endet beim ersten Komma, Ausrufezeichen oder Zeilenumbruch. Folgt nach dem Komma ein zweiter Teil der Anrede (z. B. „Liebe Sängerin, lieber Sänger“), endet sie erst beim nächsten Komma.

**Begründung:** An „Liebe Chormitglieder“ erkennt man, dass eine Gruppe angesprochen wird. Bei „Liebe“ allein bleibt offen, ob danach ein Name folgt.

## 2026-12-27 – Regeln der Signale 2–6: wer den Code schreibt

**Entscheidung:** Den Code der fünf Regeln `unpersoenliche_anrede`, `gewinn`, `dateneingabe_login`, `drohung` und `rechtschreibung` in `src/rules.py` schreibt Claude Code. Grundlage sind meine Entscheidungen in den folgenden Einträgen, Vorlage für den Aufbau ist meine Funktion `zeitdruck`. Für diese fünf Regeln gilt damit nicht mehr, dass ich Regeln und Regex selbst schreibe. Domain-Prüfung, Link-Regel, Dateinamen-Regel, Testlisten, Prompt und JSON-Format, Beleg-Prüfer und Auswertungsformeln sind davon nicht betroffen.

**Begründung:** Das Eintragen der Regeln für jedes Signal dauert am längsten und wiederholt sich oft. Die Regel für Zeitdruck habe ich selbst mit KI-Hilfe geschrieben. Sie ist eine Vorlage, die ungefähr auch zu den anderen Signalen passt. Wie die Signale 2–6 funktionieren sollen, habe ich vorher selbst in 107 Fragen entschieden. Claude Code schreibt den Code anhand dieser Entscheidungen und darf die Vorlage verbessern, falls es darin Fehler findet.

**So arbeiten wir dabei:**
- **Testsätze:** Claude Code darf zusätzliche Testsätze vorschlagen. Ich prüfe jeden Satz und das erwartete Ergebnis selbst. So fallen mir auch Fälle auf, an die ich beim Schreiben der Regel nicht gedacht habe.
- **Widersprüche:** Passt ein Beispiel aus dem Codebuch nicht zu meinen Entscheidungen, klären wir zuerst, ob die Definition, meine Entscheidung oder die Umsetzung das Problem ist.
- **Codebuch:** `WARNSIGNALE.md` wird nur nach Rücksprache geändert. Ändert sich eine Definition, prüfe ich die betroffenen Entwicklungslabels selbst. Eine Änderung an der Regel allein ändert das Codebuch nicht.
- **Fehler in der Entwicklungsmenge:** Ein lokales Programm zeigt nur Kennungen und Zahlen. Die betroffenen Mails lese ich selbst, damit die Inhalte privat bleiben. Die Testmenge bleibt zu.
- **Eine Verbesserungsrunde je Signal** anhand der Entwicklungsmenge. So bekommt jedes Signal dieselbe Chance und ich passe die Regeln nicht immer weiter an einzelne Mails an. Programmfehler zu beheben zählt nicht als Runde.
- **Verstehen:** Nach jedem Signal bekomme ich eine kurze Erklärung und beantworte drei Verständnisfragen, eine davon zu einem Grenzfall.

Die Nummern in den folgenden Einträgen (z. B. G1, A3, W12) stammen aus meinem Fragenkatalog zu den Regeln. Alle Beispielsätze sind frei erfunden. Ein „–“ in der Spalte Begründung heißt: Dazu habe ich keinen eigenen Grund notiert.

## 2026-12-27 – Gemeinsame Entscheidungen für die Signale 2–6

Festgelegt vor dem Regel-Code. Sie gelten nur für die fünf neuen Regeln, nicht für `zeitdruck`. Entscheidet ein Signal etwas anderes, geht die Entscheidung zum Signal vor.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| G1 | Belegwahl bei Gewinn, Login, Drohung und Rechtschreibung wie bei Zeitdruck: der erste gültige Beleg im Betreff, sonst der erste im Text. Die Anrede hat eine eigene Regel. | Eine einheitliche Reihenfolge macht die Belegwahl nachvollziehbar. Dieselbe Eingabe ergibt immer denselben Beleg. |
| G2 | Ergeben mehrere Wörter zusammen den Treffer, reicht der Beleg vom ersten bis zum letzten nötigen Wort („melde dich heute im Kursportal an“). | Der Beleg soll alle entscheidenden Wörter enthalten und trotzdem möglichst kurz und nachvollziehbar bleiben. |
| G3 | Ein Satz endet bei . ! ? mit Leerzeichen und großem Buchstaben danach und am Textende. Datumsangaben und bekannte Abkürzungen beenden keinen Satz. Als großer Buchstabe zählen auch ein Platzhalter wie [NAME] und ein Anführungszeichen vor einem großen Buchstaben. | Zusammengehörige Aussagen werden seltener durch Datumsangaben oder Abkürzungen getrennt. |
| G4 | Von den Zeilenumbrüchen beendet nur eine leere Zeile einen Satz. Einen Button erkennt die Regel daran, dass die ganze Zeile nur aus dem Buttontext besteht. | Ein einfacher Zeilenumbruch kann durch die Formatierung entstehen, eine Leerzeile weist eher auf einen neuen Abschnitt hin. |
| G5, G6 | Eine Verneinung („nicht“, „niemals“, „nie“, „kein“ und seine Formen) hebt einen Treffer auf, wenn sie im selben Satzteil steht (bis zum nächsten Komma), davor oder danach. Geprüft wird jeder Satzteil mit einem nötigen Teil des Treffers. | Eine Verneinung kann vor oder nach dem Treffer stehen. In einem anderen Satzteil kann sie sich auf eine andere Aussage beziehen. |
| G6 | Keine Verneinung sind: „wenn … nicht“, „falls … nicht“, „damit … nicht“, „nicht mehr“ beim Verlust des Zugriffs, „wird nicht bearbeitet“ und „noch nicht ausgezahlt“. | siehe D3, D9, D13 und W19 |
| G7 | Erkannt werden Aufforderungen mit du, Sie und ihr. | Alle drei Formen können in legitimen Mails und in Phishing-Mails vorkommen. |
| G8 | „ae“, „oe“, „ue“ und „ss“ gelten beim Suchen als gleich mit „ä“, „ö“, „ü“ und „ß“. Der Originaltext wird dafür nie geändert. Bei der Fehlersuche der Rechtschreibung gilt das nicht. | Unterschiedliche Schreibweisen können dieselbe Bedeutung haben. So werden weniger Warnsignale übersehen. |
| G9 | Im Zweifel lieber ein Signal übersehen als ein Fehlalarm. | Erkannte Warnsignale sollen möglichst zuverlässig und eindeutig belegt sein, damit harmlose Formulierungen seltener als Warnsignal gelten. |

## 2026-12-27 – Unpersönliche Anrede: Regel

Ergänzt die Einträge vom 26.12. („nicht beurteilbar“ und Wahl des Belegs). Festgelegt vor dem Regel-Code.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| A1 | Gesucht wird nur im Nachrichtentext, der Betreff wird ignoriert. | Der Betreff dient hauptsächlich als Überschrift. Entscheidend ist die erste Anrede im eigentlichen Text. |
| A3 | „Herzlich willkommen“ zählt als Begrüßung ohne Namen. | Es begrüßt den Empfänger direkt, ohne seinen Namen zu nennen, und erfüllt damit die Definition im Codebuch. |
| A4 | Die Anrede steht am Anfang einer der ersten fünf nicht leeren Zeilen. | So darf eine Überschrift davor stehen, ohne dass die ganze Mail nach Grüßen durchsucht wird. |
| A5 | „Liebe Grüße“ zählt nicht. | Es ist ein Schlussgruß. |
| A6 | Das Stück nach dem ersten Komma gehört dazu, wenn es mit einer weiteren Begrüßung, [NAME] oder einer Rolle beginnt. Ergänzt am 28.12.: Steht nach dem Komma der Anrede ein Name, ist sie persönlich („Guten Tag, Frau [NAME],“). | Bei „Liebe Sängerin, lieber Sänger“ brauche ich beide Teile, den folgenden Satz lasse ich weg. |
| A7 | Eine bloße Erwähnung einer Rolle im Text reicht nicht. | – |
| A8 | Zusammengesetzte Wörter und Gender-Formen zählen mit („Vereinsmitglieder“, „Teilnehmer*innen“). | Sie sprechen ebenfalls Gruppen an. |
| A9 | Auch Punkt, Doppelpunkt und Gedankenstrich beenden die Anrede, ein Bindestrich innerhalb eines Wortes nicht. | – |
| A10 | Fehlt ein Satzzeichen, endet der Beleg nach der Rolle, sonst nach der Begrüßung. Vorher wird geprüft, ob noch ein Name dazugehört. | – |
| A11 | Steht [NAME] direkt in der nächsten Zeile und gehört noch zur Begrüßung, ist die Anrede persönlich. | Ein Name im folgenden Satz oder in der Unterschrift ändert die Anrede nicht. |
| A13 | „An alle Mitglieder“ allein zählt nicht. | Das ist eine Überschrift oder die Angabe der Zielgruppe. Die Regel braucht eine erkennbare Begrüßung. |
| A15 | Eine nur zitierte Grußformel zählt nicht („Auf dem Plakat steht ‚Hallo zusammen‘“). | Der Empfänger der Mail wird damit nicht begrüßt. |

**Begrüßungen (A2):** Hallo · Liebe, Lieber, Liebes · Sehr geehrte, Sehr geehrter · Guten Morgen, Guten Mittag, Guten Tag, Guten Abend · Hi, Hey · Moin, Servus, Grüß Gott, Grüß dich, Grüß euch · Werte, Werter · Herzlich willkommen

**Rollen (A7):** Mitglied, Mitglieder · Teilnehmer, Teilnehmende · Leser, Leserin · Eltern · Damen und Herren · Kunde, Kundin, Kunden · Nutzer, Nutzerin · Freunde · Abonnent, Abonnenten · alle, zusammen · Team · Gruppe · Abteilung · Sängerin, Sänger · Schülerinnen und Schüler

**„Nicht beurteilbar“ (A12, A14):**
- Der Text beginnt mit [unleserlich], „...“, „…“ oder „[...]“ und die erste Anrede bleibt dadurch unklar.
- In der Anrede selbst ist eine Stelle verdeckt („Hallo [unleserlich],“), weil dort ein Name gestanden haben kann. [EMAIL] allein gilt dagegen als unpersönlich.
- Eine erkennbare persönliche erste Anrede ergibt sofort „nicht vorhanden“, auch nach „...“. Fehlt bei sichtbarem Anfang jede Anrede, gilt ebenfalls „nicht vorhanden“.

**Beleg:** die vollständige erste Anrede (Eintrag vom 26.12.), ergänzt durch A6, A9 und A10.

**Bekannte Grenzen:** Eine Anrede nach der fünften nicht leeren Zeile und Begrüßungen oder Rollen außerhalb der Listen erkennt die Regel nicht.

**Ergänzt am 28.12. nach der Prüfung durch den `pruefer`:**
- **Name nach dem Komma (A6):** „Guten Tag, Frau [NAME],“ ist persönlich. Danach muss ein Satzzeichen oder das Zeilenende kommen, denn in „Guten Tag, Frau [NAME] leitet heute die Probe“ wird nur über die Person gesprochen. Grund: Die Anrede ist persönlich, weil nach dem Komma noch „Frau [NAME]“ steht und die Person somit direkt mit ihrem Namen angesprochen wird.
- **Schlussgruß (A5):** Auch zusammengesetzte Wörter wie „Liebe Adventsgrüße“ zählen als Schlussgruß.

**„Herzlich willkommen“ vor einer persönlichen Anrede (zu A3 und A4):** Folgt in den ersten fünf nicht leeren Zeilen noch eine Anrede mit [NAME], gilt „nicht vorhanden“. Grund: „Herzlich willkommen im Schachclub!“ sehe ich in diesem Fall eher als Überschrift, und der Empfänger wird direkt danach persönlich mit seinem Namen angesprochen.

## 2026-12-27 – Gewinn oder Belohnung: Regel

Festgelegt vor dem Regel-Code.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| W1 | Gewinnwort und Vorteil müssen im selben Satz stehen. | Sonst könnte ein Geldbetrag aus dem nächsten Satz fälschlich als Preis gelten. |
| W3 | Sachpreise erkennt die Regel an einer festen Liste. | „Einen Einblick gewinnen“ wäre sonst genauso ein Treffer wie „ein Fahrrad gewinnen“. |
| W4 | Ein Betrag allein reicht nie. Bei [BETRAG] muss der übrige Text zeigen, wofür er steht. | – |
| W5 | Bei „gewonnen“ muss sich der Gewinn im selben Satz auf du, Sie oder ihr beziehen. | Hat unsere Mannschaft einen Pokal gewonnen, bekomme ich dadurch selbst noch keinen Preis. |
| W6 | Bei Punkten muss ein konkreter Vorteil erkennbar sein. | – |
| W8 | Ein allgemeiner Rabatt zählt nicht. Er zählt für eine bestimmte Handlung oder als persönlicher Gutschein mit erkennbarem Wert. | Ein allgemeiner Rabatt allein reicht mir nicht. |
| W9 | „Für alle“ oder „auf alles“ hebt einen Treffer nie automatisch auf. | Ein Angebotspreis für alle fällt schon nach W8 weg. Ein Gutschein für eine Umfrage bleibt eine Belohnung, auch wenn alle mitmachen dürfen. |
| W10 | Ein Gutschein ohne Wert zählt als Prämie für eine Handlung. | Es ist klar, wofür ich ihn bekomme. Den genauen Wert muss ich dafür nicht kennen. |
| W11 | Ein ungenanntes Geschenk zählt nicht. „Geschenk“ zählt nur, wenn im selben Satz steht, was man bekommt. | Es bleibt offen, was ich überhaupt bekommen soll. |
| W12 | Eine bestimmte kostenlose Sache zählt, wenn man sie sich holen soll („Hol dir deine kostenlose Trinkflasche“). „Kostenlos“ allein reicht nicht. | Der Vorteil ist klar benannt. |
| W13 | Ein kostenloser Probemonat zählt nicht, solange er keine Prämie für eine andere Handlung ist. | Das ist für mich ein normales Angebot. |
| W15 | Eine Förderung zählt auch ohne Betrag, wenn man sie beantragen soll. | Die Förderung ist auch ohne genaue Summe erkennbar. |
| W16, W18 | Eine Rückerstattung zählt nur, wenn man sie abrufen kann oder etwas dafür tun soll. Ein bloßer Kontostand reicht nicht. | „Du bekommst eine Rückerstattung von 18 Euro“ ist vollständig, sagt aber nichts über einen Abruf. |
| W19 | Ein Wort für „abgeschlossen“ hebt den Treffer auf, aber nur für denselben, schon beendeten Vorgang im selben Satz. | „Noch nicht ausgezahlt“ bleibt offen. |
| W21 | Ein Bericht über einen früheren Gewinner zählt nicht. | Er verspricht dem Empfänger nichts. |

**Wortlisten** (jeweils mit gebeugten Formen, auch für „ihr“):
- **Gewinn (W2):** gewinne, gewinnen Sie, du kannst gewinnen, ihr könnt gewinnen, gewonnen, zu gewinnen, Gewinnchance, verlosen, Verlosung, Gewinner, Gewinnerin
- **Sachpreise (W3):** Fahrrad, Gutschein, Kinogutschein, Eintrittskarte, Ticket, Kopfhörer, Smartphone, Tablet, Reise, Trinkflasche
- **Geldbeträge (W4):** 10 €, 10 Euro, 10-Euro-…, 10,50 €, 10 EUR, € 10, [BETRAG], ausgeschrieben („zehn Euro“)
- **Prämien (W6):** Prämie, Gutschein, Rabatt, Bonus, Geschenk, Cashback, Guthaben, Belohnung, Punkte, Treuepunkte
- **Anbieten (W7):** sichere dir, sichern Sie sich, erhältst, erhalten Sie, bekommst, bekommen Sie, hol dir, holen Sie sich, wir schenken dir, wir schenken Ihnen, wartet auf dich, wartet auf Sie
- **Förderung (W14):** Zuschuss, Förderung, Zulage, Beihilfe, Stipendium
- **Rückerstattung (W16):** Rückerstattung, Erstattung, Rückzahlung, Gutschrift, Guthaben
- **Steht noch bereit (W17):** steht bereit, steht zur Abholung bereit, steht zum Abruf bereit, abrufen, abholen, anfordern, beantragen, auszahlen lassen, wartet auf dich, wartet auf Sie
- **Abgeschlossen (W19):** überwiesen, gutgeschrieben, ausgezahlt, erstattet, eingelöst

**Ergänzt beim Umsetzen am 27.12.:**
- **Handlungen für eine Prämie (zu W8 und W10):** Umfrage, Teilnahme, herunterladen, registrieren, bewerten, empfehlen, ausfüllen. „Empfehlen“ zählt nur, wenn der Empfänger selbst etwas empfehlen soll, nicht bei „wir empfehlen dir“.
- **Kosten:** Ein Geldbetrag zählt nicht als Vorteil, wenn er sich auf eine Rechnung, eine Gebühr oder einen Beitrag bezieht. Wird eine Gebühr nur erwähnt, bleibt die Prämie ein Treffer.

**„Nicht beurteilbar“ (W20):** Ein Satz mit einem Wort für Gewinn oder Rückerstattung bricht bei „...“ oder [unleserlich] ab und der übrige Text klärt es nicht. Grund: Dann lässt sich oft nicht unterscheiden, ob noch etwas bereitsteht oder schon erledigt ist.

**Beleg:** nach G1 und G2.

**Bekannte Grenzen:**
- Sachpreise, die nicht in der Liste stehen, übersieht die Regel.
- Einen Gutschein mit Wert, aber ohne Handlung erkennt die Regel nur, wenn „persönlich“ dabeisteht. „Dein Gutschein über 10 Euro für die Bücherei liegt bereit“ übersieht sie.
- „Du kannst ein Fahrrad leihen und neue Freunde gewinnen“ meldet sie fälschlich, weil „gewinnen“ und ein Sachpreis im selben Satz stehen. (28.12.)
- „Dein Guthaben reicht noch bis [unleserlich]“ ergibt „nicht beurteilbar“, obwohl es nur um den Kontostand geht (W20). (28.12.)

**Ergänzt am 28.12. nach der Prüfung durch den `pruefer`:** Ein Kaufpreis ist keine Prämie. „Nach der Registrierung erhältst du das Notenheft für 5 Euro“ zählt nicht.

## 2026-12-27 – Dateneingabe oder Login: Regel

Festgelegt vor dem Regel-Code.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| L1 | Als Aufforderung zählen: Befehle mit du, Sie oder ihr; „bitte“, „jetzt“ oder „hier“ mit einer Tätigkeit; eindeutige Buttontexte; Formulierungen mit „müssen“, „sollen“, „erforderlich“ oder „notwendig“. | Auch ohne „bitte“ kann klar sein, was ich tun soll. |
| L2 | „Du kannst“ und „Sie können“ zählen nicht. Eine zusätzliche klare Aufforderung im Text zählt trotzdem. | Das beschreibt erst mal nur eine Möglichkeit. |
| L3 | „Login“ oder „Zum Login“ als eigenständiger Button zählt. | Dort steht, welche Handlung gemeint ist. Bei „Zum Stundenplan“ weiß ich das nicht. |
| L4 | Bei einer Registrierung muss erkennbar sein, dass es um ein Benutzerkonto oder eigene Angaben geht. | – |
| L5 | „Anmelden“ zählt nur mit klarem Bezug zu Konto, Portal, App oder einem vergleichbaren Zugang. Ist das Portal nur der Weg zu einer Veranstaltung, reicht seine Erwähnung nicht. | Wer sich nur für ein Schulfest anmeldet, muss sich dafür nicht unbedingt einloggen. |
| L6 | „Jetzt anmelden“ ohne weitere Angabe zählt nicht, auch nicht als Button. „Jetzt einloggen“ zählt. | „Jetzt anmelden“ kann sich auch auf eine Veranstaltung beziehen, „Jetzt einloggen“ ist eindeutig. |
| L7 | Bei „melde dich … an“ gehört das „an“ zum Verb, wenn danach ein Satzzeichen, das Zeilen- oder Textende, „und“, „oder“ oder „um“ folgt. | So bleibt „Melde dich an der Kasse“ außen vor. |
| L8 | Es muss um die eigenen Daten des Empfängers gehen. Allgemeine Daten („Angaben“, „Daten“, „Adresse“) brauchen ein Wort wie „deine“ oder „Ihre“. Bestätigungscode, Sicherheitscode, Anmeldecode, TAN, PIN und Kartendaten brauchen es nicht. | siehe Definition im Codebuch (eigene Daten) |
| L9 | „Wähle ein neues Passwort“ gilt als „Passwort ändern“. | Beispiel im Codebuch |
| L10 | „Prüfen“ allein zählt nicht. | Ich kann mir die Angaben auch einfach ansehen. Erst „bestätigen“ oder „ändern“ zählt. |
| L11 | „Bestätige dein Konto“ zählt. | Es bezieht sich direkt auf das eigene Konto und ist damit von „Zugang freischalten“ abgegrenzt. |
| L12 | Das eigene Profil zählt als eigene Angaben, Einstellungen zählen nicht. | Unter Einstellungen kann auch nur die Farbe der App gemeint sein. |
| L13 | „Fülle das Formular aus“ ohne genannte Daten zählt nicht. | Es könnte auch nur um eine anonyme Abstimmung gehen. |
| L14 | Eine Aufforderung zum Bezahlen zählt nur, wenn zusätzlich Zahlungsdaten verlangt werden. | Eine Überweisung allein reicht nicht. |
| L15 | Bestätigungscode, Sicherheitscode, Anmeldecode und TAN zählen, Rabattcode und QR-Code nicht. | Ein Rabattcode oder QR-Code sagt nichts darüber aus, ob ich persönliche Daten angeben soll. |
| L16 | Beim Hochladen zählen Ausweis, Pass, Führerschein, Kontoauszug, Zeugnis und ein Foto von mir, nicht „Unterlagen“ oder „Dokumente“ allgemein. | Dort fehlt der persönliche Bezug. |
| L17 | Tätigkeit und Daten müssen im selben Satz stehen und zusammengehören. | Bei „Schick mir bitte die Unterlagen und bewahre deine PIN sicher auf“ bezieht sich „schick“ nicht auf die PIN. |
| L19 | Eine erledigte Anmeldung („Deine Anmeldung zum Training ist angekommen“) und die Bitte, nur einen Termin zu bestätigen, zählen nicht. | Der erste Satz beschreibt eine erledigte Anmeldung. |

**Wortlisten** (jeweils mit gebeugten Formen):
- **Anmelden (L4):** anmelden, einloggen, Login, Log-in, registrieren, Konto erstellen, Konto anlegen
- **Daten (L8):** Angaben, Daten, E-Mail-Adresse, Kundennummer, Mitgliedsnummer, Kontonummer, Kartendaten, Zahlungsdaten, Passwort, TAN, Bestätigungscode, Sicherheitscode, Anmeldecode, Identität, Ausweis, Telefonnummer, Adresse, Geburtsdatum, IBAN, PIN
- **Tätigkeiten (L9):** bestätigen, aktualisieren, eingeben, angeben, ändern, mitteilen, nennen, hochladen, antworten mit, ergänzen, vervollständigen, verifizieren, senden, schicken

**„Nicht beurteilbar“ (L18):** Direkt nach der Tätigkeit folgt „...“, [unleserlich] oder das Textende. Dazwischen dürfen nur wenige kleine Wörter wie „deine“ stehen. Ist die Handlung schon eindeutig, zählt der Treffer. Grund: Bei „Bitte bestätige …“ könnte es um die E-Mail-Adresse oder auch nur um eine Teilnahme gehen.

**Beleg:** nach G1 und G2.

**Button am Textende (geklärt am 27.12., vor dem Code):** L6 und das Kriterium „Textende“ aus L18 ergaben verschiedene Labels, wenn der Text mit einem Button wie „Jetzt anmelden“ endet. Entscheidung: „nicht vorhanden“. Das gilt für jeden Button, der allein in einer eigenen Zeile steht, auch für „Jetzt bestätigen“. Grund: Ein Button am Ende einer Mail kann vollständig sein, und „Jetzt anmelden“ allein weist nicht eindeutig auf einen Login hin.

**Ergänzt beim Umsetzen am 27.12. (zu L1):** „Wir bitten Sie, … zu …“ zählt als Aufforderung, auch mit „dich“ oder „euch“ und als „bitten wir Sie“. Die Bedingungen aus L5, L8 und L17 gelten auch hier.

**Bekannte Grenzen:**
- Dokumente, die nicht in der Liste aus L16 stehen, übersieht die Regel.
- Einen Button „Jetzt anmelden“ übersieht die Regel auch dann, wenn der Bezug zum Konto in einem anderen Satz steht. Nach dem Codebuch kann das Signal dann „vorhanden“ sein.
- „Website“ gilt nicht als Zugang. „Melde dich auf unserer Website an“ übersieht die Regel.
- Stehen Daten und Tätigkeit in zwei Sätzen, wird das übersehen (L17): „Deine Telefonnummer fehlt uns noch. Bitte schick sie uns.“
- „Bestätigen Sie, dass Ihre Daten stimmen“ übersieht die Regel.
- „Gib das Passwort für das Rätsel ein“ meldet sie fälschlich, weil „Passwort“ auch ohne „deine“ zählt. (28.12.)
- „Bitte ergänze deine Quellenangaben im Referat“ meldet sie fälschlich, weil jedes Wort auf „-angaben“ als eigene Daten gilt. (28.12.)
- „Die Trainer sollen sich hier einloggen“ meldet sie fälschlich, obwohl andere Personen gemeint sind. (28.12.)

**Ergänzt am 28.12. nach der Prüfung durch den `pruefer`:**
- **Passwort (zu L8):** „Passwort“ zählt weiterhin auch ohne „deine“ oder „Ihre“. Grund: Mir ist es lieber, dass ein Rätsel-Passwort einmal einen Fehlalarm auslöst, als dass eine echte Aufforderung zur Passworteingabe übersehen wird.
- **„Bitte Ihr Konto bestätigen“ (L1, L11):** zählt. Die Regel hatte „Ihr“ mit „ihr“ (euch) verwechselt.

**Labels geprüft (27.12.):** Nach den Änderungen am Codebuch habe ich 26 Entwicklungsmails selbst nachgesehen und zwei Labels zu diesem Signal von „nicht vorhanden“ zu „vorhanden“ geändert. Entschieden habe ich nach dem Codebuch, nicht nach dem Ergebnis der Regel.

| Kennung | Grund |
|---|---|
| N12 | Der Button bezieht sich auf das eigene Konto oder eigene Daten. |
| K27 | Der Text fordert ausdrücklich auf, das eigene Profil zu ändern (L12). |

## 2026-12-27 – Drohung oder negative Folgen: Regel

Festgelegt vor dem Regel-Code.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| D1 | Aufforderung und Nachteil müssen im selben Satz oder in zwei direkt benachbarten Sätzen stehen. | Das begrenzt die Suche. |
| D2 | Zusätzlich ist immer eine sprachliche Verbindung wie „sonst“ nötig. | „Dein Zugang ist gesperrt. Bitte bring Kuchen mit.“ steht direkt hintereinander, hat aber inhaltlich nichts miteinander zu tun. |
| D3 | Bei „wenn du nicht antwortest“ ist das „nicht“ Teil der Bedingung. Bei „dein Konto wird nicht gesperrt“ hebt es die Drohung auf. | – |
| D4 | Der Nachteil darf im Betreff stehen, wenn die Aufforderung in den ersten drei Sätzen des Textes steht und ausdrücklich damit verbunden ist („Um diese Sperre zu verhindern“). Ein Satz, der nur aus der Anrede besteht, zählt dabei nicht mit. | Die Nähe allein reicht mir nicht. |
| D5 | Eine Aufforderung erkennt die Regel an den Formen aus L1, auch mit anderen Tätigkeiten. „Bitte“ allein reicht nicht. | Es muss klar sein, was der Empfänger zur Abwendung des Nachteils tun soll. |
| D6 | Eine Bedingung ohne eigenen Befehl zählt („Wenn du nicht antwortest, wird dein Konto gelöscht“). | Sie macht klar, was ich tun muss. |
| D7 | Eine Sperre zählt bei Konto, Zugang, Zugriff, Abo, Karte, Profil, Mitgliedschaft, App und Gerät. | Entscheidend ist, ob der Empfänger den eigenen Zugang oder die Nutzung verliert. Eine gesperrte Turnhalle reicht nicht. |
| D8, D18 | Das normale Ende einer Laufzeit zählt nicht. Ein Abo zählt nur, wenn der weitere Zugang ausdrücklich davon abhängt, dass ich etwas tue. | Das reguläre Vertragsende allein reicht mir nicht. |
| D9 | „Nicht mehr nutzen“ zählt als Nachteil, das „nicht“ hebt hier nichts auf. | Es beschreibt gerade den Verlust des Zugriffs. |
| D10 | Eine normale Preiserhöhung zählt nicht. | – |
| D11 | Bei rechtlichen Folgen muss eine konkrete Folge für den Empfänger angekündigt werden. | Die Erwähnung eines Anwalts allein reicht mir nicht. |
| D12 | „Rechtliche Schritte“ zählt, „weitere Schritte“ nicht. | Bei „rechtliche Schritte“ ist die Art des Nachteils genannt, bei „weitere Schritte“ bleibt sogar das offen. |
| D13 | Eine reine Verzögerung zählt nicht. | Abgrenzung im Codebuch |
| D14 | Beim Verlust eines Vorteils muss der Anspruch dem Empfänger schon zustehen. | – |
| D15 | Ein ablaufender Gutschein zählt, wenn ich den Verlust noch verhindern kann („Löse deinen Gutschein ein, sonst verfällt er“). | Ein eigener Vorteil geht verloren. |
| D16 | Ein endendes Angebot zählt nicht. | Endet ein Angebot für alle, verliere ich keinen eigenen Anspruch. Das ist normale Werbung. |
| D17 | Auch „könnte“, „kann“ und „möglicherweise“ zählen. | Sie können Druck erzeugen, wenn die konkrete Folge und die verlangte Handlung klar sind. |
| D20 | Sätze mit „Wartung“ werden nicht pauschal übersprungen. Entsteht die Sperre nur durch die Wartung, zählt sie nicht. | Der Empfänger kann daran nichts ändern. Eine weitere, unabhängige Drohung wird trotzdem geprüft. |
| D23 | Allgemeine Hinweise wie „Bei verspäteter Rückgabe fallen Gebühren an“ zählen nicht. | Sie zählen erst, wenn es um den konkreten Fall des Empfängers geht und er etwas dagegen tun soll. |

**Wortlisten** (jeweils mit gebeugten Formen, auch als Verb oder Hauptwort):
- **Verbindungen (D3):** sonst, andernfalls, ansonsten, wenn … nicht, falls … nicht, um … zu vermeiden, um … zu verhindern, um … zu behalten, damit … nicht, damit … wieder, ohne deine Bestätigung, ohne Ihre Rückmeldung, erst wenn, erst nach, zur Freischaltung
- **Sperre oder Löschung (D8):** gesperrt, eingeschränkt, deaktiviert, gelöscht, geschlossen, ausgesetzt, Sperrung, Einschränkung, Löschung, Schließung, blockiert, gekündigt, beendet, stillgelegt, pausiert
- **Gebühr oder Strafe (D10):** Gebühr, Mahngebühr, Sanktionen, Strafe, Bußgeld, Säumniszuschlag, Verzugszinsen, Inkasso, Zusatzkosten, Mehrkosten
- **Rechtliche Folge (D11, D12):** Kündigung, Meldung an eine Behörde, Anzeige, Gericht, Klage, rechtliche Schritte
- **Abbruch (D13):** abgebrochen, storniert, wird nicht bearbeitet, geht zurück an den Absender
- **Verlust (D14 und Codebuch):** verfällt, verfallen, erlischt, verlierst, verlieren Sie, Platz wird weitergegeben, Zugriff geht verloren
- **Beheben (D19):** freischalten, Freischaltung, entsperren, reaktivieren, wieder aktivieren, wiederherstellen, Einschränkung aufheben, wieder nutzen können

**„Nicht beurteilbar“ (D22):** Der Text bricht nach „sonst“, „ansonsten“ oder „andernfalls“ ab, oder nach „wird dein Konto“ folgt eine Lücke. Eine andere eindeutige Drohung hat Vorrang. Grund: Ohne den fehlenden Teil weiß ich nicht, was passieren soll.

**Beleg (D21):** nur der Nachteil, z. B. „wird dein Konto gesperrt“. Das geht hier vor G2. Zum Erkennen braucht die Regel die Verknüpfung, für das Zitat reicht der Nachteil aus einem Feld. So geht es auch, wenn die Aufforderung im anderen Feld steht.

**Bekannte Grenzen:**
- Ohne Verbindungswort gibt es keinen Treffer (`xfail`). „Löse deinen Gutschein ein, er verfällt am Sonntag“ ist nach meiner Definition „vorhanden“, die Regel übersieht es.
- Fehlt nach der Bedingung das Komma, wird die Drohung übersehen („Wenn du nicht antwortest wird dein Konto gelöscht“).
- „Dein Konto wurde gesperrt. Bitte entsperre es im Kursportal“ und „Dein Konto bleibt gesperrt, bis du deine Nummer angibst“ übersieht die Regel, weil die Verbindung nicht in der Liste steht.
- „Bitte bestätige deine Teilnahme, um eine Sperrung zu vermeiden“ übersieht sie, weil nicht dasteht, was gesperrt wird.
- „Bestätige deine Teilnahme, um deinen Zugang zu behalten“ übersieht sie, weil der Nachteil nicht ausdrücklich genannt ist.
- „Wenn du kein eigenes Instrument hast, fällt eine Leihgebühr an“ meldet sie fälschlich, obwohl keine Handlung verlangt wird. (28.12.)
- „Bitte antworte, sonst wird der Zugang zur Turnhalle gesperrt“ meldet sie fälschlich, weil „Zugang“ auch bei einem Gebäude zählt. (28.12.)
- „Wir brauchen Stifte und Hefte, sonst fällt eine Gebühr an“ meldet sie fälschlich, weil „Hefte“ als Befehl gilt. (28.12.)

**Ergänzt am 28.12. nach der Prüfung durch den `pruefer`:**
- **Anzeige (D11):** Eine Anzeige am Gerät zählt nicht („sonst bleibt die Anzeige dunkel“). Mit „die“ oder „deine“ davor zählt „Anzeige“ nur, wenn danach z. B. „Polizei“ steht.
- **„Wie sonst“ (D22):** „Wie sonst“ und „als sonst“ gelten nicht als abgebrochene Drohung.

**Auslaufendes Abo (geklärt am 27.12., vor dem Code):** „Verlängere es, um weiter Zugriff zu haben“ sollte nach D18 zählen, die Verbindung stand aber nicht in der Liste aus D3. Entscheidung: „um weiter … zu“ zählt als Verbindung, aber nur bei einem auslaufenden Abo. Grund: Hier ist klar, dass ich meinen Zugriff verliere, wenn ich das Abo nicht verlängere. Die Begrenzung auf das auslaufende Abo soll Fehlalarme vermeiden.

**Ergänzt beim Umsetzen am 27.12.:**
- **Keine Rückmeldung (zu D6):** „Falls wir keine Rückmeldung erhalten“ zählt als Bedingung ohne Befehl, weil es inhaltlich dasselbe bedeutet wie „Wenn du nicht antwortest“. Das gilt auch mit „wenn“, „Antwort“, „Bestätigung“ und „bekommen“.
- **Weiterhin (zu D18):** „um weiterhin … zu“ zählt wie „um weiter … zu“, weil es hier dieselbe Bedeutung hat. Auch das gilt nur bei einem auslaufenden Abo.
- **Gebühren (zu D10):** Eine steigende Gebühr gilt als Preiserhöhung und zählt nicht. Eine zusätzliche Strafgebühr ist ein konkreter Nachteil und zählt.

**Labels geprüft (27. und 28.12.):** Nach den Änderungen am Codebuch habe ich 28 Entwicklungsmails selbst nachgesehen. Vorher hatte ChatGPT (GPT-6.3 Astra) sie am 27.12. geprüft; bei N07 gab es eine Abweichung zu meinem Label. Diesen Vergleich werte ich nicht als unabhängige Prüfung (Einzelheiten in `AI_USAGE.md`). Die Abweichung war der Anlass für meine erneute Prüfung am 28.12. Die endgültige Entscheidung habe ich selbst getroffen. Die übrigen 27 Labels bleiben unverändert.

| Kennung | Änderung | Grund |
|---|---|---|
| N07 | „vorhanden“ → „nicht vorhanden“ | Die Kontoeinschränkung wird zwar genannt, allerdings geht aus dem Text nicht hervor, dass die geforderte Handlung diese Einschränkung aufheben soll. Damit fehlt der nach dem Codebuch (Abschnitt 2, „Bereits eingetretener Nachteil“) erforderliche Zusammenhang. |

## 2026-12-27 – Rechtschreibung und Grammatik: Regel

Festgelegt vor dem Regel-Code.

| Nr. | Entscheidung | Begründung |
|---|---|---|
| R1 | Die Regel arbeitet mit einer überschaubaren Liste falscher Schreibweisen und einigen festen Mustern. | So kann ich der Jury bei jedem Treffer erklären, welche Stelle erkannt wurde. |
| R2 | In die Liste kommen nur allgemein bekannte Fehler. | Mein Repo ist öffentlich und soll keine Ausschnitte aus privaten Mails enthalten. |
| R4 | Die Liste beginnt mit etwa 20 Wörtern. | Die kann ich noch einzeln prüfen und erklären. |
| R5 | Muster: fehlendes Leerzeichen nach einem Komma (nur zwischen Buchstaben), Leerzeichen vor einem Satzzeichen, zusammengeklebte Wörter, fehlendes Pflichtkomma, falsche Verbform, fehlender Punkt bei Abkürzungen. Wortwiederholungen werden nicht geprüft. | Diese Fälle kann ich an einer konkreten Stelle zeigen. „Die die“ kann in einem Satz richtig sein. |
| R6 | Ein fehlendes Komma wird vor „ob“, „dass“, „weil“, „wenn“ und „obwohl“ gemeldet. Ausgenommen sind Satzanfänge und Verbindungen wie „als ob“, „und dass“ oder „auch wenn“. „Damit“ wird nicht geprüft. | Ich prüfe nur klare Nebensatzanfänge. „Damit“ kann auch in „Ich bin damit zufrieden“ stehen. |
| R7 | Zusammengeklebte Wörter zählen nur, wenn der zweite Teil „Sie“, „Ihr“, „Ihre“, „Ihnen“, „Wir“ oder „Bitte“ ist. | Sonst würde ich leicht einen Produktnamen wie „VereinsApp+“ erwischen. |
| R8 | Die Verbform wird nur nach „du“ und „wir“ geprüft. | Bei „Sie hat“ kann eine einzelne Person gemeint sein, dann stimmt die Verbform. |
| R9 | „ihre“ statt „Ihre“ wird nur gemeldet, wenn „Sie ihre“ direkt vor „Daten“, „Konto“ oder „Angaben“ steht. | „ihre“ kann sich auch auf eine andere Person beziehen. |
| R10 | Kleingeschriebene Hauptwörter: nur ausgewählte Wörter nach „der“, „die“, „das“, „dein“ oder „Ihr“. | Bei „die noten“ kann ich die Stelle gut erklären. Bei vielen anderen Wörtern hängt die Schreibweise stärker vom Zusammenhang ab. |
| R11 | Falsch getrennte Wörter: nur wenige feste Fälle wie „Mitglieds konto“. | Zwei getrennte Wörter allein sind kein Beweis für einen Fehler. |
| R12 | Schwierige Grammatikfehler wie „Die Notenhefte liegt“ werden nicht geprüft. | Mit dieser Regel kann ich den Satzbau nicht zuverlässig bestimmen. |
| R13 | Eindeutige alte Schreibweisen wie „daß“ zählen. „ae“, „oe“, „ue“ und „ss“ sind kein Fehler. | Dafür kann es technische oder regionale Gründe geben. |
| R14 | Auf fehlende Punkte geprüft werden „v a“, „Nr“, „zB“, „usw“ und „inkl“, wenn sie als Abkürzung verwendet werden. | – |
| R15 | „z.B.“ ohne Leerzeichen wird nicht gemeldet. | Die Regel soll zunächst fehlende Punkte erkennen. |
| R16 | Die Großschreibung nach dem Anredekomma wird nicht geprüft. | Die Regel müsste unterscheiden, ob das nächste Wort ohnehin großgeschrieben wird. |
| R17 | Ein fehlendes Anredekomma wird nicht geprüft. | Dafür müsste ich bei jeder Begrüßung sicher erkennen, wo die Anrede endet. |
| R18 | Ein Komma nach dem Schlussgruß wird nicht geprüft. | Die Regel erkennt das Ende der Nachricht und die Unterschrift noch nicht sicher. |
| R20 | Eigennamen, absichtliche Markenschreibweisen, englische Wörter und Platzhalter sind keine Treffer. Die Ausnahmen aus dem Codebuch bleiben, etwa Gendersternchen, doppelte Leerzeichen und Zeilenumbrüche. | – |

**Falsche Schreibweisen (R3), Stand vor dem Code:** Adrese, seperat, Standart, vorraus, warscheinlich, entgültig, nähmlich, vieleicht, interresant, bestättigen, zurük, Passswort. „Standart“ zählt nur als ganzes Wort, „Standarte“ wird nicht gemeldet. Die restlichen Wörter bis etwa 20 und die kurzen Listen zu R10, R11 und R13 wähle ich aus Vorschlägen aus, bevor der Code geschrieben wird.

**„Nicht beurteilbar“ (R19):** Mindestens zwei ganze Sätze bestehen jeweils nur aus [unleserlich] und sonst ist kein eindeutiger Fehler erkennbar. Grund: Einzelne verdeckte Wörter sagen wenig darüber aus, wie viel vom Satz fehlt. Ein klar belegter Fehler im sichtbaren Text zählt immer.

**Beleg:** nach G1 und G2.

**Bekannte Grenzen:**
- Fehler außerhalb der kurzen Listen und Muster übersieht die Regel.
- Schwierige Grammatikfehler (R12) übersieht sie ebenfalls. Passende Tests bekommen ein begründetes `xfail`. Das richtige Label bleibt bestehen, und in der Auswertung zählt der Fehler weiterhin als übersehen.
- R9 erkennt „ihre“ statt „Ihre“ nur an der einen festen Stelle.
- Die Fälle aus R16, R17 und R18 bleiben ungeprüft.
- Zwei unleserliche Sätze und dazu ein Fehler, den die Regel nicht erkennt („[unleserlich]. [unleserlich]. Die Notenhefte liegt im Raum.“): Die Regel meldet „nicht beurteilbar“, nach dem Codebuch wäre „vorhanden“ richtig.
- „Ein freundliches Du ist bei uns üblich“ meldet sie fälschlich, weil sie „Du“ als Hauptwort nur nach „Das“ erkennt. (28.12.)
- „Rothenburg ob der Tauber“ meldet sie fälschlich, weil „ob“ hier zum Ortsnamen gehört. (28.12.)

**Ergänzt am 28.12. nach der Prüfung durch den `pruefer` (zu R6):** „Doch“, „Also“ und „Vielleicht“ sind am Satzanfang ausgenommen, „doch“ und „also“ auch direkt nach einem Komma („Das Fest ist draußen, doch wenn es regnet, gehen wir rein“). Grund: Solche Satzkonstruktionen können grammatikalisch richtig sein, und ich möchte unnötige Fehlalarme vermeiden. „Weißt du vielleicht ob du kommst?“ bleibt ein Fehler. „Weder … noch“ ist ebenfalls ausgenommen.

**Festgelegt am 28.12., vor dem Code:**
- **„z.B.“ (R15):** zählt ohne Leerzeichen nicht als Fehler, weil diese Schreibweise in alltäglichen Nachrichten sehr häufig vorkommt und ich dadurch unnötige Fehlalarme vermeiden möchte.
- **Anrede und Gruß (R16–R18):** Alle drei Fehler zählen beim Labeln. Die Regel darf sie übersehen, weil ich das Codebuch unabhängig davon festlegen möchte, was meine Regel technisch erkennen kann.
- **Anrede allein in einer Zeile:** Fehlt dort das Satzzeichen, ist das kein Fehler. Grund: Steht die Anrede allein in einer Zeile, trennt der Zeilenumbruch sie schon vom Text ab.
- **Weitere falsche Wörter (R3):** Addresse, Wiederspruch, Vorraussetzung, vorraussichtlich, garnicht, desweiteren, Reperatur, Rythmus
- **Hauptwörter (R10):** noten, daten, adresse, konto, termin, rechnung, passwort, kurs, auch nach „deine“ und „Ihre“
- **Getrennte Wörter (R11):** Mitglieds konto, Mitglieds nummer, Kunden nummer, Kurs portal, Noten heft
- **Alte Schreibweisen (R13):** daß, muß, mußt, müßt, läßt, wußte, bißchen, Schluß
- **Verbformen (R8):** „du“ oder „wir“ direkt vor kann, hat, muss, will, ist, wird, darf. „Das Du ist üblich“ ist ausgenommen.
- **Kein fehlendes Komma (R6)** am Zeilenanfang und nach: und, oder, aber, sondern, denn, als, auch, nur, selbst, außer, besonders, erst, immer, vor allem, so, ohne, statt, anstatt, bis, wie, nicht, gerade, sogar, kurz, egal, insbesondere, je nachdem. Damit möchte ich Fehlalarme bei Formulierungen wie „gerade weil“ vermeiden.
- **Leerzeichen vor Satzzeichen (R5):** Smileys und Satzzeichen nach Platzhaltern sind ausgenommen.

**Ergänzt beim Umsetzen am 28.12.:**
- **„eben“ und „schon“ (zu R6):** Nach beiden Wörtern wird kein fehlendes Komma gemeldet, aber nur direkt vor „weil“. Diese Wörter können zusammen mit „weil“ stehen, und ich möchte Fehlalarme vermeiden. „Weißt du schon ob du kommst?“ soll dagegen als Fehler erkannt werden.

**Labels geprüft (28.12.):** Von den Änderungen am Codebuch konnte nur das Label von N07 betroffen sein (großer Buchstabe nach dem Komma der Anrede). Das Wort ist ein Hauptwort und wird richtig großgeschrieben. Das Label bleibt deshalb unverändert.

## 2026-12-28 – Zeitdruck: drei Korrekturen

- Mehrere Leerzeichen und Zeilenumbrüche innerhalb einer Wendung werden berücksichtigt, bei Fristen und bei anderen Wendungen wie „letzte Erinnerung“.
- Die Zahlwörter drei bis zwölf werden ergänzt. Die zeitlichen Obergrenzen bleiben.
- „Ab sofort“ zählt nicht, weil damit häufig nur mitgeteilt wird, ab wann etwas gilt oder verfügbar ist. Daraus ergibt sich allein noch keine Aufforderung an den Empfänger.
- **Wer schreibt den Code:** Ich schreibe die Änderungen an Zeitdruck selbst, auch in Phase 2. Claude Code gibt Hinweise. Schaffe ich die drei Korrekturen nicht in 45 Minuten, frage ich Claude Code, und sein Anteil wird dokumentiert.
- Auch Zeitdruck bekommt eine Verbesserungsrunde. Ich möchte jedes Signal unter denselben Bedingungen entwickeln, damit keines durch zusätzliche Verbesserungsrunden bevorzugt wird.

## 2026-12-28 – Phase 2: Festlegungen vor der ersten Messung

- **Welche Fehler die Verbesserungsrunde behebt:** nur Fehler, die auch in anderen Mails vorkommen können. Grund: Meine Regeln sollen später auch bei unbekannten Nachrichten funktionieren.
- **Falsches Label:** Fällt mir in der Runde ein falsches Label auf, entscheide ich anhand des Codebuchs und dokumentiere die Änderung. Beide Fassungen der Regel werden anschließend mit denselben korrigierten Labels gemessen. Grund: So bleibt der Vergleich fair.

## 2026-12-28 – Sprachmodell

> **Später am selben Tag geändert:** Modell, Kostenobergrenze und Teile des Datenschutzes. Es gilt der Eintrag „Sprachmodell: Wechsel zu OpenAI“. Der Text hier bleibt als alter Stand stehen.

- **Modell:** Claude Opus 5.6 über die Batch-API, sofern Verfügbarkeit und erwartete Kosten vor dem Einsatz bestätigt sind. Denkaufwand mittel, JSON-Format technisch erzwungen. Ich möchte ein leistungsfähiges Sprachmodell mit meiner Regel-Engine vergleichen, damit ein schwächeres Modell den Vergleich nicht von Anfang an einschränkt. Einschränkung: Claude hat auch bei der Entwicklung des Projekts geholfen.
- **Kosten:** höchstens 15 US-Dollar insgesamt.
- **Datenschutz:** Nachrichten gehen erst nach meiner persönlichen Prüfung und Freigabe an die API. Ich möchte beide Verfahren mit denselben Nachrichten vergleichen und gleichzeitig verhindern, dass persönliche Informationen weitergegeben werden. Ausnahme, die schon stattgefunden hat: Die 28 Nachrichten der Drohungs-Prüfung habe ich am 27.12. selbst bei ChatGPT eingegeben.
- **Anfrage:** eine pro Mail für alle sechs Signale. Der Prompt enthält die allgemeinen Regeln und die Abschnitte 1–6 des Codebuchs mit Beispielen.
- **Verbesserung des Prompts:** eine Runde. Ich möchte verhindern, dass eines der beiden Verfahren durch deutlich mehr Anpassungen einen Vorteil bekommt. Es gilt die Fassung mit dem höheren mittleren F1-Wert in der Entwicklungsmenge, bei Gleichstand der erste Prompt.
- **Verbesserung der Regeln in Phase 2:** Bei jedem Signal entscheidet der F1-Wert dieses Signals in der Entwicklungsmenge. Bei Gleichstand oder N/A bleibt die erste Fassung.
- **Drei Testdurchläufe:** Der zuerst abgeschickte zählt für das Hauptergebnis, die beiden anderen zeigen die Schwankungen. So kann ich zeigen, wie stabil die Ergebnisse sind, ohne mir nachträglich den besten Durchlauf auszusuchen.
- **Ungültige oder verweigerte Antwort:** Die Anfrage wird einmal wiederholt, direkt statt als Batch. Danach zählt die Nachricht als Enthaltung bei allen sechs Signalen und wird gesondert dokumentiert, in jedem Durchlauf gleich. Ich möchte verhindern, dass einzelne technische Probleme das Ergebnis unnötig beeinflussen. Gleichzeitig sollen unbegrenzte Wiederholungen ausgeschlossen sein.
- **Technischer Ausfall ohne Antwort** (z. B. Serverfehler): wird neu gesendet und gezählt, gilt aber nicht als Wiederholung.
- **[nicht sichtbar]** bleibt erhalten. Ich möchte die ursprüngliche Darstellung der verfügbaren Informationen beibehalten. Einschränkung: Der Platzhalter kommt in der Entwicklungsmenge bei Phishing-Mails deutlich häufiger vor und könnte dem Modell indirekt Hinweise geben.

## 2026-12-28 – Auswertungsplan

Festgelegt vor dem ersten Testlauf. Enthält die fünf Entscheidungen zur Auswertung vom 25.12.

- **Hauptmaß:** F1, dazu immer Precision, Recall und absolute Anzahlen. Ich möchte sowohl berücksichtigen, wie viele erkannte Warnsignale tatsächlich richtig sind, als auch wie viele vorhandene Warnsignale übersehen wurden.
- **Formel:** F1 = 2·TP / (2·TP + FP + FN). Findet ein Verfahren ein vorhandenes Signal nie, ist F1 gleich 0 und nicht N/A. Sonst würde ein komplett verfehltes Signal aus dem Durchschnitt fallen. Bei einer Division durch null steht N/A.
- **Mein Label „nicht beurteilbar“:** Der Fall (Nachricht und Signal) kommt nicht in die Hauptauswertung, die Anzahl wird genannt.
- **Enthaltungen** der Regeln oder des Sprachmodells werden getrennt gezählt. War das Signal vorhanden, gilt es als nicht erkannt. War es nicht vorhanden, ist die Enthaltung kein Fehlalarm. Zusätzlich wird je Verfahren die Abdeckungsrate angegeben (Anteil der Fälle ohne Enthaltung).
- **Durchschnitt:** über die Signale, je Kennzahl nur über Signale, bei denen beide Verfahren einen Wert haben. Ausgeschlossene Signale werden genannt.
- **Belege:** Ein richtiges Label zählt auch dann, wenn der Beleg erfunden oder falsch ist, weil das Erkennen eines Warnsignals und das korrekte Belegen zwei unterschiedliche Fähigkeiten sind, die ich getrennt untersuchen möchte. Getrennt gezählt werden die **wörtlich gefundenen Zitate**, und zwar bei allen Meldungen „vorhanden“. Geprüft wird nur, ob das Zitat wörtlich vorkommt, nicht ob es inhaltlich passt.
- **Getrennt ausgewertet:** Test- und Entwicklungsmenge (Hauptergebnis ist die Testmenge), echte Nachrichten und Vergleichspaare. Ein Paar gilt als erkannt, wenn das Zielsignal in Variante B „vorhanden“ und in Variante A „nicht vorhanden“ ist. Eine Enthaltung bei A reicht nicht.
- **Zusätzlich** eine Auswertung ohne K10, K16, K17, K19 und K35 (Eintrag vom 06.12.).
- **Formeln:** Ich schreibe sie selbst. Ich möchte nachvollziehen können, wie die Ergebnisse berechnet werden, und die Formeln später der Jury selbst erklären können. Das ersetzt die Erlaubnis vom 25.12. Precision, Recall und F1 schreibe ich vor dem Prompt-Test, weil ich den F1-Wert für die Auswahl der Fassung schon vor dem Einfrieren brauche. Nur der Rest der Auswertung darf später kommen.
- **Meine Vermutung:** noch offen, wird vor dem Einfrieren eingetragen. (Am selben Abend eingetragen, siehe „Prompt, JSON-Format und Vermutung“.)

## 2026-12-28 – Ablauf der Testmenge und neue Termine

- **Öffnen:** Die Testmails werden erst geöffnet, wenn Regeln, Codebuch, Prompt, Modell, Modelleinstellungen und Auswertungsplan endgültig feststehen und durch einen Commit gesichert sind. Ich möchte verhindern, dass ich meine Regeln oder den Prompt bewusst oder unbewusst an die Testnachrichten anpasse.
- **Reihenfolge:** alle abtippen und labeln, auf private Angaben prüfen und freigeben, Prüfsumme veröffentlichen, erst danach beide Verfahren anwenden.
- **Testmappe:** Label-Wörter und Aufbau prüfe ich erst nach dem Einfrieren.
- **Testpaare:** Ihre Labels prüfe ich nach dem Einfrieren selbst noch einmal am endgültigen Codebuch, weil für alle Nachrichten dieselben Definitionen gelten sollen. Änderungen werden dokumentiert.
- **Notlösung:** Sind die 40 echten Testmails bis zum Stichtag nicht vollständig abgetippt und gelabelt, gelten die ersten zehn legitimen und die ersten zehn Phishing-Mails der gelosten Reihenfolge und die Testpaare. Beim Abtippen wechsle ich zwischen beiden Gruppen ab und halte die geloste Reihenfolge ein. Ich möchte damit vermeiden, dass ich nachträglich besonders einfache oder passende Nachrichten auswähle.
- **Stichtag:** 03.01. abends. Friere ich später als am 30.12. ein, verschiebt er sich um gleich viele Tage, spätestens auf den 05.01. abends.
- **Kontrollpunkt Stufe 1:** am Tag nach dem Stichtag (04.01., spätestens 06.01.). Das ersetzt den 03.01. aus dem Eintrag vom 30.11.
- **Zweite Kontrolle:** Zehn zufällig gezogene echte Entwicklungsmails ohne die 28 der Drohungs-Prüfung labele ich an den zwei Tagen nach dem Stichtag noch einmal (04. und 05.01., bei Verschiebung entsprechend später), ohne meine bisherigen Labels zu sehen. Dadurch möchte ich überprüfen, wie einheitlich ich meine eigenen Kriterien anwende. Die ursprünglichen Labels werden dadurch nicht geändert.
- **Domain-Prüfung:** kommt in den Ausblick. Der Textvergleich hat für meine Forschungsfrage die höchste Priorität. In der Arbeit sage ich offen, dass die Domain-Prüfung in der Anmeldung stand.
- **Schreibphase:** 05.–09.01., ohne neuen Code; Überarbeiten 10.–11.01. Beides verschiebt sich mit dem Stichtag. Upload spätestens am 14.01.
- **Termine laut Einladung vom 14.12.:** 12.01. Projektangaben und Antwortbogen, 15.01. schriftliche Arbeit, 17.02. Regionalwettbewerb (nicht 18.–20.02. wie im Eintrag vom 30.11.), 19.02. Feierstunde.

## 2026-12-28 – Zwei Vergleiche mit ChatGPT zum Signal Drohung

Festgelegt vor dem Start der beiden Vergleiche.

- **Zweck:** ChatGPT labelt Entwicklungstexte nur für das Signal Drohung, und ich vergleiche das Ergebnis mit meinen Labels. Bei Abweichungen entscheide ich selbst.
- **Vergleich A** ist eine ergänzende Blindprüfung. ChatGPT bekommt die allgemeinen Regeln und Abschnitt 2 des Codebuchs.
- **Vergleich B** ist der wichtigere der zwei ChatGPT-Vergleiche. ChatGPT bekommt das ganze Codebuch im Originalwortlaut. Der Hauptvergleich des Projekts bleibt Regeln gegen Sprachmodell.
- **Gleiche Texte:** A und B prüfen dieselben Texte in derselben Reihenfolge. Ich möchte beide Ergebnisse direkt vergleichen können, ohne dass unterschiedliche Nachrichten das Ergebnis beeinflussen.
- **Umfang:** 19 Texte, davon 17 aus dem Phishing-Radar (N01, N02, N04, N06–N18, N20) und zwei selbst geschriebene (V04A, V04B).
- **Private Mails:** Die neun privaten Mails der Drohungs-Prüfung lasse ich weg. Ich möchte meine privaten Nachrichten schützen und nur die Daten weitergeben, die für den Vergleich notwendig sind.
- **Freigabe:** Ich habe die 19 Texte selbst auf persönliche Angaben geprüft. In N14 war noch eine Referenznummer offen. Ich habe sie nach meiner Ersetzungsregel durch [NUMMER] ersetzt. Danach habe ich die 19 Texte für A und B an ChatGPT freigegeben. Das ergänzt die Regel zum Datenschutz im Eintrag „Sprachmodell“.
- **Was ChatGPT nicht bekommt:** meine Labels, meine Belege, die Kennungen und die Ergebnisse der Regeln.

**Einschränkungen:**
- In A und B sind keine privaten Mails dabei. Die Ergebnisse sagen deshalb nichts darüber aus, wie ChatGPT echte legitime Mails beurteilt.
- „Blind“ gilt nur zum Teil: ChatGPT hat die Texte schon am 27.12. gesehen, und ich habe das Label von N07 danach geändert.
- Am 27.12. waren auch die neun privaten Mails dabei. Das lässt sich nicht rückgängig machen.
- Nachgeprüft habe ich nur die Abweichung. Fehler, die ChatGPT und ich gleich gemacht haben, bleiben dadurch unbemerkt. (ergänzt nach dem Ergebnis)

**Ergebnis (28.12.):** Modell in A und B: ChatGPT (GPT-6.3 Astra, Einstellung „High“). A und B liefen in zwei getrennten temporären Chats.

| Vergleich | Übereinstimmungen | Abweichung |
|---|---|---|
| A mit meinen Labels | 18 von 19 | N15 |
| B mit meinen Labels | 18 von 19 | N15 |
| A mit B | 19 von 19 | keine |

Die 18 von 19 gelten für meine Labels vor der Änderung an N15. Dieses Ergebnis bleibt so stehen und wird nicht mit dem neuen Label neu berechnet.

**Label geändert (28.12.):** Die Abweichung von ChatGPT war der Anlass, N15 nach dem Codebuch selbst noch einmal zu prüfen. Claude im Browser-Chat hat mir dafür drei Prüffragen gestellt und meine Begründung bestätigt. Entschieden habe ich selbst. Bei der Prüfung der 28 Mails (Eintrag „Drohung“ vom 27.12.) war N15 noch unverändert geblieben.

| Kennung | Änderung | Grund |
|---|---|---|
| N15 | „nicht vorhanden“ → „vorhanden“ | Ich werde zu einer Rückmeldung aufgefordert, und ohne sie wird der Vorgang nicht bearbeitet (Codebuch, Abschnitt 2, sechster Listenpunkt). Das ist eine Bedingung für die Bearbeitung und nicht nur eine Verzögerung. |

## 2026-12-28 – Claude Code schreibt auch Zeitdruck und die Kennzahlen

- **Festlegung:** Ab jetzt schreibt Claude Code auch die Korrekturen an Zeitdruck und die Funktionen für Precision, Recall und F1, dazu das Zählen von TP, FP und FN mit Enthaltungen, „nicht beurteilbar“ und Abdeckung. Ich treffe die Entscheidungen, prüfe die Tests und lasse mir den Code erklären.
- **Mein Grund:** Ich möchte Zeit sparen.
- **Ersetzt:** in den Einträgen vom selben Tag „Wer schreibt den Code“ (Zeitdruck: drei Korrekturen) und, soweit es um das Zählen und um Precision, Recall und F1 geht, „Formeln“ (Auswertungsplan).
- **Stand davor:** Die erste Fassung von Zeitdruck habe ich geschrieben, mit KI-Hilfe.

## 2026-12-28 – „Ab sofort“ im Codebuch

- **Entscheidung:** „Ab sofort“ steht jetzt im Codebuch, Abschnitt 1, unter „Nicht vorhanden / Abgrenzung“. Ein anderes Zeitdruck-Merkmal in derselben Nachricht zählt weiterhin.
- **Mein Grund:** Es gibt in diesem Fall nur an, ab wann eine Änderung gilt. Der Empfänger muss sich dabei nicht beeilen.
- **Labels:** Vor der ersten Messung prüfe ich die Zeitdruck-Labels der Entwicklungsnachrichten mit „ab sofort“ am geänderten Codebuch.
- **Ergebnis der Suche (28.12.):** „Ab sofort“ kommt in 0 von 50 Entwicklungsnachrichten vor. Es ändert sich kein Label.

## 2026-12-28 – Phase 2: Welcher F1-Wert entscheidet

Festgelegt vor der ersten Messung.

- **Entscheidung:** Für Phase 2 entscheidet bei jedem Signal der F1-Wert über alle 50 Entwicklungsmails.
- **Mein Grund:** Dadurch haben einzelne Fehler weniger Einfluss auf das Gesamtergebnis, und auch die selbst erstellten Vergleichspaare werden berücksichtigt.

## 2026-12-28 – Phase 2: meine Verbesserungsrunde

Eine Runde für alle Signale, festgelegt nach der ersten Messung und der Diagnose.

- **Mein Grund bei allen Punkten:** Es sind allgemeine Formen, die auch in anderen Mails vorkommen können.
- **Drohung:** neue Verbindungen („Ohne“ + Handlung, „Bei“ + nicht handeln, „Sollte(n) … nicht“, „Solange … nicht/fehlt/aussteht“, „Bis zu“ + Handlung, „um … zu verhindern/vermeiden“). Der Empfänger muss den Nachteil selbst verhindern oder beheben können, „bis zum Ende der Wartung“ zählt nicht. „Automatisch“, „vorübergehend“ und „nur noch“ dürfen dazwischenstehen. Der Nachteil darf ein Hauptwort sein (Verlust, Sperrung, Löschung). Es zählt auch, wenn ein Vorgang „erst nach“ oder „erst wenn“ der Empfänger handelt läuft. Eine reine Verzögerung zählt weiter nicht. Ein „nicht“ bei der Handlung des Empfängers hebt den Nachteil nicht auf.
- **Dateneingabe/Login:** Pflicht („du musst“, „ist erforderlich“) und Hauptwort („Bestätigung deiner Adresse“). Neue Wörter: Zahlungsinformationen und -daten, Identitäts- und Legitimationsdaten, Mobilfunk- und Telefonnummer, (Re-)Authentifizierung. Ein Wort dazwischen ist erlaubt. Bei Zahlungs- und Identitätsdaten ist kein „dein/Ihr“ nötig, sonst schon. „Karte“ allein zählt nicht.
- **Zeitdruck:** „30 Minuten gültig“ und „in 24 Stunden“ zählen, wenn die Frist für eine Handlung des Empfängers gilt. Ein „nicht“ bei der Handlung hebt die Eile nicht auf. Ein drängendes Wort zählt nicht, wenn es nur das Angebot, den Absender oder eine Situation beschreibt („Für dringende Reparaturen am Fahrradkeller ist Frau [NAME] zuständig“), weil der Empfänger dadurch nicht aufgefordert wird, selbst schnell zu handeln. „Wir bitten um dringende Rückmeldung“ zählt weiter. Auch „wird dein Konto sofort gesperrt“ zählt allein nicht als Zeitdruck, weil sich die Eile laut Codebuch auf meine Handlung beziehen muss.
- **Fristen des Absenders:** „Wir antworten innerhalb von 24 Stunden“ und Lieferzeiten zählen jetzt auch in der Regel nicht mehr. Das Codebuch legt das schon so fest. Damit fallen drei bekannte Grenzen vom 24.12. weg.
- **Fehlendes Komma:** „Wenn du nicht antwortest wird dein Konto gelöscht“ wird jetzt als Drohung erkannt. Bisher war das eine bekannte Grenze.
- **Weiter wie bisher:** „Um eine Sperrung zu vermeiden“ zählt nur, wenn im selben oder im vorigen Satz steht, was gesperrt wird. „Bestätigung deiner Adresse“ ganz allein zählt nicht als Aufforderung. Passwort, PIN, TAN und Kartendaten zählen auch ohne „dein“ (L8).
- **Gewinn:** neue Wörter Geldpreis und Cashback. Neue Handlungen für eine Prämie oder Förderung: abschließen, einzahlen, bezahlen. Bei einer Rückerstattung zählt auch, wenn man Daten bestätigen soll, um sie zu bekommen.
- **Anrede:** keine Änderung. Eine Anrede nach Zeile fünf bleibt eine bekannte Grenze, weil nur eine Nachricht betroffen ist.
- **Rechtschreibung:** nur eindeutige, häufige Muster aus allgemeinem Deutschwissen: Pflichtkommas, Bindestriche, Abkürzungspunkte, Leerzeichen.
- **Bekannte Grenzen:** „das Profil“ ohne „dein“, ein Login, der nur aus dem Zusammenhang erkennbar ist, eine Anrede nach Zeile fünf, einzelne Tippfehler. „Hallo.Wir“ (kein Leerzeichen nach dem Punkt) und „Email“ statt „E-Mail“ erkennt die Regel nicht, die Definition im Codebuch bleibt bestehen. „Komm in zwei Stunden zur Probe“ wird als Zeitdruck gemeldet, obwohl es ein Zeitpunkt und keine Frist ist.
- **Welche Fassung gilt:** Das steht erst nach der Vergleichsmessung fest (`src/vergleich.py`, erste Fassung ist Commit aa12067). Das Ergebnis steht im Eintrag „Phase 2: Ergebnis und gültige Fassungen“.

**Labels:**
- R06, Zeitdruck: nach dem Codebuch geprüft und unverändert. Das drängende Wort beschreibt nur eine Situation. Ich werde dadurch nicht aufgefordert, selbst schnell zu handeln.
- **Label geändert, vor der zweiten Messung:**

| Kennung | Signal | Änderung | Grund |
|---|---|---|---|
| N19 | Drohung | „vorhanden“ → „nicht vorhanden“ | Es wird nur beschrieben, welchen Funktionsumfang ich behalten kann. Ein konkreter Nachteil wird nicht ausdrücklich genannt, und es handelt sich nicht um ein auslaufendes Abo. Der Beleg ist jetzt leer. |

- Beide Fassungen der Regeln werden mit denselben korrigierten Labels verglichen. Die Zahlen der ersten Messung bleiben stehen, sie gelten für die Labels davor.
- Drohung: Die Zahl der Labels „vorhanden“ passt zur Dokumentation. Stand 09.12.: 16 echte Mails. N07 kam am 27.12. weg, N15 am 28.12. dazu, also weiter 16. Mit dem Vergleichspaar V04B waren es 17 von 50 in der ersten Messung. Durch die Änderung an N19 sind es in der zweiten Messung 16.

## 2026-12-28 – Elf Klarstellungen im Codebuch

- **Entscheidung:** Ich übernehme elf Klarstellungen ins Codebuch. Claude Code hat sie zu meinen Entscheidungen der Verbesserungsrunde vorgeschlagen. Zwei habe ich geändert: Die Klarstellung zu Vorgängen, die erst nach der Handlung laufen, bekommt keinen Beispielsatz. Bei den Prämien steht zusätzlich, dass eine Ware, die man einfach kauft, keine Prämie ist.
- **Betroffene Abschnitte:** 1 Zeitdruck (drei), 2 Drohung (drei), 3 Dateneingabe oder Login (zwei), 5 Gewinn (zwei), 6 Rechtschreibung (eine).
- **Labels:** Vor der Vergleichsmessung suche ich mit `src/suche_klarstellungen.py` die Entwicklungsnachrichten, die betroffen sein könnten, und prüfe ihre Labels selbst. Das Ergebnis steht im Eintrag „Phase 2: Ergebnis und gültige Fassungen“.
- **Beispielsatz ersetzt:** Ein Beispielsatz zu Zeitdruck war nicht unabhängig von einer Mail entstanden. Er kam von Claude im Chat, nachdem ich eine Mail beschrieben hatte. Er ist überall durch einen anderen Satz ersetzt.

## 2026-12-28 – Phase 2: Ergebnis und gültige Fassungen

- **Gültige Fassung je Signal:** nach meiner Festlegung vor der Messung (höherer F1-Wert über alle 50 Entwicklungsmails, bei Gleichstand die erste Fassung).

| Signal | Es gilt | Commit |
|---|---|---|
| Zeitdruck | neue Fassung | `c3da6eb` |
| Drohung | neue Fassung | `c3da6eb` |
| Dateneingabe/Login | neue Fassung | `c3da6eb` |
| Unpersönliche Anrede | erste Fassung (Gleichstand) | `aa12067` |
| Gewinn | erste Fassung (Gleichstand) | `aa12067` |
| Rechtschreibung | neue Fassung | `c3da6eb` |

- **Umsetzung:** Claude Code hat die Fassungen in `src/rules.py` zusammengesetzt. Bei Anrede hatte sich in der Verbesserungsrunde nichts geändert. Bei Gewinn sind die Änderungen der Runde zurückgenommen.
- **Codebuch:** bleibt die Definition, auch wenn eine Regel etwas davon nicht erkennt.
- **Neue bekannte Grenzen bei Gewinn:** Nach dem Codebuch sind diese Formen „vorhanden“, die Regel übersieht sie: „Geldpreis“, bereitstehendes Cashback („Dein Cashback wartet auf dich“), Abschließen, Einzahlen oder Bezahlen als Handlung für eine Prämie oder Förderung, Daten bestätigen für eine Rückerstattung. Die sieben Testsätze dazu stehen als `xfail` in `tests/test_phase2.py`.
- **Labels:** Ich habe 12 Kennungen am neuen Codebuch geprüft. Alle bleiben unverändert.

| Signal | Geprüfte Kennungen |
|---|---|
| Zeitdruck | N02, N05, N12, N14, N16, R02, R12, K28 |
| Dateneingabe/Login | N15 |
| Gewinn | R06, K11, K27 |

- **Keine weitere Verbesserungsrunde.** Die Regeln bleiben so.
- **Kontrolle:** `src/pruefe_fassung.py` vergleicht bei allen 50 Entwicklungsmails Label und Beleg jeder Regel mit ihrer gewählten Fassung. Ich habe das Programm selbst gestartet. **Ergebnis (28.12.):** „Alles stimmt“, alle Werte passen zur zweiten Messung.

## 2026-12-28 – Sprachmodell: Wechsel zu OpenAI

Ändert den Eintrag „Sprachmodell“ vom selben Tag. Bis dahin wurde nichts an ein Sprachmodell gesendet, außer den schon dokumentierten Eingaben bei ChatGPT.

**Was sich ändert:**

| Punkt | Vorher | Jetzt |
|---|---|---|
| Modell | Claude Opus 5.6 | `gpt-6.2-sol` von OpenAI, weiter über die Batch-API |
| Kostenobergrenze | 15 US-Dollar | 20 US-Dollar |
| Denkaufwand | mittel | bleibt mittel, neu entschieden (nächster Eintrag) |

- **Mein Grund für das Modell:** Der Wissensstand liegt vor dem Veröffentlichungszeitraum meiner Testmails. Dadurch möchte ich das Risiko reduzieren, dass das Modell die Texte bereits kennt. Außerdem möchte ich für den Vergleich ein anderes Modell verwenden als dasjenige, das mich hauptsächlich bei der Programmierung unterstützt hat.
- **Geprüft in der Dokumentation (28.12.):** Wissensstand 1. Juni 2026. Die Phishing-Testmails stammen aus September und Oktober 2026. Das Modell unterstützt die Batch-API und ein erzwungenes JSON-Format. Eine Fassung mit festem Datum ist nicht aufgeführt.
- **Einschränkungen (Hinweis von Claude Code):** Ähnliche Betrugstexte können schon vor Juni 2026 im Umlauf gewesen sein. ChatGPT, ebenfalls von OpenAI, hat bei einem Teil des Projekts geholfen (`AI_USAGE.md`).

**Private Mails:**
- Ich prüfe jede selbst auf persönliche Angaben und gebe sie einzeln frei.
- **Mein Grund:** Ich möchte möglichst viele echte, legitime Nachrichten berücksichtigen, damit ich auch Fehlalarme zuverlässig untersuchen kann.
- Nicht freigegebene Nachrichten werden bei beiden Verfahren ausgeschlossen. Der einzige Ausschlussgrund ist der Datenschutz, nie ein Ergebnis. Die Anzahl wird berichtet.
- Das Programm sendet nur Kennungen, die auf meiner Freigabeliste stehen. Fehlt eine, wird sie nicht gesendet.
- Die 19 Texte aus dem Vergleich mit ChatGPT (N01, N02, N04, N06–N18, N20, V04A, V04B) gelten als freigegeben. Ich habe dort auch die Betreffe geprüft.

**Programm und Ablauf:**
- Claude Code schreibt das Programm zum Senden, Speichern, Einlesen und zur Formatprüfung, mit Tests. Benutzt wird das offizielle Paket `openai`.
- Meldet das Modell „vorhanden“ ohne Beleg, zählt das Label. Der Beleg gilt als nicht gefunden.
- In der Prompt-Runde ändern sich nur meine eigenen Anweisungen. Das Codebuch bleibt fest.

**Speicherung und Löschung:**
- `store` steht auf false.
- Hochgeladene Dateien und Ergebnisdateien laufen nach drei Tagen ab, gezählt ab dem Anlegen der jeweiligen Datei. Das ist länger als das Batch-Fenster von 24 Stunden. Ohne diese Angabe wären es 30 Tage.
- Eingabe-, Ergebnis- und Fehlerdateien lösche ich mit `src.llm loeschen`. Der Befehl läuft erst, wenn die Antworten lokal gespeichert und geprüft sind, und fragt danach bei OpenAI nach, ob jede Datei wirklich weg ist.
- **Was ich nicht löschen kann:** Sicherheitsprotokolle bei OpenAI können Eingaben und Antworten enthalten. Sie bleiben bis zu 30 Tage, in Ausnahmefällen länger, z. B. wenn ein Gesetz es verlangt. Ich kann sie nicht selbst löschen.
- Laut Dokumentation werden Daten aus der API nicht zum Training benutzt, solange man dem nicht zustimmt.
- **Quellen (gelesen am 28.12.):** [Modell](https://developers.openai.com/api/docs/models/gpt-6.2-sol), [Preise](https://developers.openai.com/api/docs/pricing), [Batch-API](https://developers.openai.com/api/docs/guides/batch), [Umgang mit Daten](https://developers.openai.com/api/docs/guides/your-data)

## 2026-12-28 – Sprachmodell: Ablauf und Umgang mit Problemen

- **Denkaufwand:** mittel.
- **Durchläufe:** einmal je Prompt-Fassung, dreimal in der Testmenge. Für die Hauptauswertung zählt der erste Durchlauf, nie der beste. **Mein Grund:** Ich möchte das Modell dreimal fragen, um zu sehen, wie stark die Antworten bei denselben Nachrichten schwanken.
- **Verweigerung oder Formatfehler** (auch eine abgeschnittene Antwort): einmal direkt wiederholen, danach Enthaltung bei allen sechs Signalen.
- **Technischer Ausfall:** bis zu dreimal neu senden, danach Enthaltung bei allen sechs Signalen. Ein Ausfall zählt nicht als Wiederholung.
- **Bericht:** Verweigerungen, Formatfehler und technische Ausfälle werden getrennt gezählt und berichtet.
- **Antwortlänge:** Sie darf nach dem ersten Prompt-Test kleiner werden, solange genug Reserve für vollständige Antworten bleibt.

**Technische Einzelheiten (von Claude Code so umgesetzt):**
- Als Ausfall zählt nur ein Fehler beim Anbieter oder bei der Verbindung. Ein Fehler auf meiner Seite, z. B. ein falscher Schlüssel oder leeres Guthaben, bricht das Programm ab und zählt nicht als Versuch.
- Nimmt OpenAI eine ganze Batch-Datei nicht an, kam keine Nachricht beim Modell an. Der Lauf wird dann neu gesendet und zählt nicht als Ausfall.
- Ausgewertet wird erst, wenn keine Nachricht mehr offen ist.
- Beide Prompt-Fassungen bekommen genau dieselben Nachrichten, sonst bricht das Programm ab.

## 2026-12-28 – Testmails: Freigabe und Nachrücken

- **Reihenfolge:** Nach dem Einfrieren tippe ich jede Mail ab, prüfe sie sofort auf persönliche Angaben und labele sie erst danach. Die Freigaben kommen auf eine eigene Liste. Danach veröffentliche ich die Prüfsummen von Mappe und Liste. Erst dann laufen beide Verfahren.
- **Keine Freigabe:** Die nächste Mail aus der ausgelosten Reserve rückt nach, solange die Mail noch nicht gelabelt ist. Danach wird nur noch ausgeschlossen.
- Ich entscheide nur nach persönlichen Angaben.
- **Bericht:** Ich nenne, wie viele Mails ich nicht freigegeben habe und wie viele nachgerückt sind.
- **Mein Grund:** Ich möchte die Nachrichten vor dem Labeln freigeben, damit meine Einschätzung keinen Einfluss auf die Auswahl hat. Durch das Nachrücken in der bereits ausgelosten Reihenfolge bleibt die Auswahl nachvollziehbar und möglichst ausgeglichen.

## 2026-12-28 – Marker im Betreff: So wird der Einfluss gemessen

Festgelegt vor dem Einfrieren und vor der ersten Anfrage an das Modell.

- **Entscheidung:** Der Marker [nicht sichtbar] bleibt. Sein Einfluss wird nach dem Einfrieren gemessen. Außerdem wird er als Einschränkung genannt.
- **Mein Grund:** Ich möchte überprüfen, ob der Marker das Ergebnis beeinflusst, da er bei fast allen Phishing-Mails vorkommt und dem Modell einen unbeabsichtigten Hinweis geben könnte.

**Messung (ausgearbeitet von Claude Code, `src/marker.py`):**

| Schritt | Festlegung |
|---|---|
| Mails | alle freigegebenen echten Entwicklungsmails mit sichtbarem Betreff, keine Vergleichspaare |
| Änderung | Im Betreff steht [nicht sichtbar]. Text, Prompt, Modell und Denkaufwand bleiben gleich, das Programm prüft das. |
| Vergleich | mit den Antworten derselben Mails im Lauf der gültigen Prompt-Fassung |
| neu | Ein Signal ist jetzt „vorhanden“ und war es vorher nicht. |
| weg | Ein Signal ist nicht mehr „vorhanden“, obwohl der Beleg vorher nicht nur im Betreff stand. |
| weg (Beleg im Betreff) | Der Beleg stand vorher nur im Betreff. Das ist ohne Betreff zu erwarten und wird getrennt gezählt. |
| Hauptzahl | neu minus weg, über alle sechs Signale zusammen |
| Zusätzlich | Anzahlen je Signal und Fehlalarme vorher und nachher |
| Weggelassen | Mails, die in einem der Läufe am Ende eine Enthaltung wegen Verweigerung, Formatfehler oder Ausfall haben. Die Anzahl wird genannt. |

- **Deutung:** Ist „neu minus weg“ größer als 0, spricht das dafür, dass der Marker Meldungen auslöst. Ist die Zahl 0 oder kleiner, zeigt die Messung keinen solchen Einfluss. Das beweist aber nicht, dass es keinen gibt.
- **Folgen:** Das Ergebnis ändert weder Prompt noch Regeln noch Labels. Es wird nur berichtet.
- **Grenzen:** Es sind wenige Mails, fast alle legitim. Mit dem Betreff fallen auch echte Informationen weg. Die Antworten des Modells schwanken auch ohne Änderung.
- **Kontrolllauf (von mir entschieden am 28.12.):** Ja. Dieselben Mails werden auch einmal mit unverändertem Betreff gefragt, alle anderen Bedingungen bleiben gleich. So sieht man, wie viel nur Schwankung ist. Für einen Einfluss des Markers spricht deshalb nur ein größerer Wert als im Kontrolllauf.
- Die Ergebnisse werden getrennt von der Hauptauswertung betrachtet.

## 2026-12-28 – Prompt, JSON-Format und Vermutung

Festgelegt, bevor irgendeine Anfrage an das Modell gesendet wurde.

- **Anweisungen:** von mir formuliert, wörtlich in `src/prompt.py`. Aufbau und Leitfragen kamen von Claude.
- **Reihenfolge:** Anweisungen, Codebuch, Nachricht. Betreff und Text sind klar gekennzeichnet und voneinander getrennt.
- **Codebuch im Prompt:** die Signale 1 bis 6 vollständig und wörtlich aus `WARNSIGNALE.md` (seit 29.12. bis auf sechs neutralisierte Stellen, siehe Eintrag 2026-12-29), dazu die allgemeinen Hinweise zu Webadressen ([LINK]), fehlendem Betreff und Markern. Weg bleiben die Einleitung, meine Arbeitshinweise und die Signale 7 und 8. Das ändert den Eintrag „Sprachmodell“, nach dem alle allgemeinen Regeln in den Prompt sollten.
- **Neutraler Prompt:** Das Wort „Phishing“ kommt im gesendeten Text nicht vor, außer es steht in einer Nachricht selbst. Ein Test prüft das. Das Modell sieht auch keine Kennung, denn R, K, N und V könnten die Klasse verraten. Die Kennung steht nur außen an der Anfrage, damit die Antworten zugeordnet werden können.
- **Mein Grund:** Ich möchte vermeiden, dass das Modell von Anfang an davon ausgeht, dass die Nachricht verdächtig ist und dadurch mehr Warnsignale erkennt, als tatsächlich vorhanden sind.
- **Einschränkung (Hinweis von Claude Code, angepasst am 29.12.):** Zuerst stand das Codebuch ganz wörtlich im Prompt, mit „Radar-Beitrag“ und Hinweisen auf „legitime“ oder „echte“ Mails. Diese Hinweise sind seit dem 29.12. entfernt, noch vor dem Senden der ersten Mail (Eintrag 2026-12-29). Es bleibt: Das Wort „Warnsignale“ ist nicht neutral. Es steht in meinen Anweisungen, im Codebuch und als Name des JSON-Formats.
- **JSON-Format:** für jedes der sechs Signale genau zwei Felder, Label (nur die drei erlaubten Werte) und Beleg (Text, sonst leer). Keine weiteren Felder. Technisch umgesetzt von Claude Code.
- **Freigabe:** Alle 50 Entwicklungsmails sind geprüft und freigegeben. Nichts wurde ersetzt oder ausgeschlossen.

**Meine Vermutung** (aufgeschrieben am 28.12.2026, vor dem ersten Ergebnis des Modells):

> Ich vermute, dass das Sprachmodell insgesamt einen höheren durchschnittlichen F1-Wert erreichen wird als meine selbst entwickelten Regeln. Das liegt vor allem daran, dass das Sprachmodell Zusammenhänge und unterschiedliche Formulierungen erkennen kann, während meine Regeln auf vorher festgelegte Wörter und Satzstrukturen angewiesen sind.
>
> Den größten Unterschied erwarte ich bei der Rechtschreibung und Grammatik, weil es sehr viele unterschiedliche Fehler gibt, die ich mit meinen Regeln unmöglich alle abdecken kann. Auch bei Drohungen vermute ich einen Vorteil für das Sprachmodell, da der Zusammenhang zwischen einer Handlung und einem Nachteil teilweise nur indirekt erkennbar ist.
>
> Bei der unpersönlichen Anrede könnte ich mir dagegen vorstellen, dass meine Regeln genauso gut oder sogar besser abschneiden, weil sich dieses Signal vergleichsweise eindeutig anhand bestimmter Begrüßungen und Platzhalter erkennen lässt.

## 2026-12-28 – Testlauf: technische Sicherungen

Von Claude Code umgesetzt und nur mit erfundenen Daten getestet. Die Testmappe wurde nicht geöffnet.

- **Einfrieren:** Die Testmenge lässt sich mit den Programmen erst öffnen, wenn es in Git die Markierung `eingefroren` gibt und sich Codebuch, Regeln, Prompt, Einstellungen, Einlesen, Wiederholung, Kennzahlen und Beleg-Prüfer seitdem nicht geändert haben (`src/testmenge.py`).
- **Freigabe und Prüfsummen:** Die Testmails haben eine eigene Freigabeliste. Vor dem Senden werden die Prüfsummen von Mappe und Liste festgehalten. Ändert sich danach eine der beiden Dateien, bricht das Programm ab.
- **Reihenfolge:** test2 lässt sich erst nach test1 senden, test3 erst nach test2, und alle drei bekommen dieselben Nachrichten. Das Hauptergebnis kommt immer aus test1.
- **Auswertung (`src/testlauf.py`):** nach dem Auswertungsplan. Echte Nachrichten sind das Hauptergebnis, Vergleichspaare stehen getrennt. Von einem Paar müssen beide Nachrichten freigegeben sein, sonst wird es nicht gewertet und genannt.

## 2026-12-29 – Codebuch im Prompt ohne Hinweise auf die Herkunft

**Zeitpunkt:** vor dem Senden von prompt1. Bis dahin ging nur ein Techniktest mit einer erfundenen Nachricht an das Modell, keine der 50 Entwicklungsmails.

**Entscheidung:** Im Codebuch-Teil des Prompts kommen Formulierungen weg, die auf Phishing oder die Herkunft der Nachrichten hinweisen. Die Definitionen und Bewertungskriterien bleiben unverändert.

**Mein Grund:** Ich möchte vermeiden, dass das Modell dadurch voreingenommen ist.

**Alle Änderungen** (gesucht und umgesetzt von Claude Code, Liste `NEUTRAL` in `src/prompt.py`):

| Stelle | Codebuch | Prompt |
|---|---|---|
| Fehlender Betreff | „Ist der Betreff im Screenshot nicht abgebildet“ | „Ist der Betreff nicht abgebildet“ |
| 1. Zeitdruck | „das Veröffentlichungsdatum des Radar-Beitrags“ | „das Veröffentlichungsdatum der Nachricht“ |
| 2. Drohung | „Auch legitime Mails können eine Drohung enthalten: „Bitte zahlen Sie bis 15.01., …“ zählt als vorhanden.“ | „Auch „Bitte zahlen Sie bis 15.01., …“ zählt als vorhanden.“ |
| 3. Dateneingabe | „Auch legitime Mails können dieses Signal enthalten, z. B. echte Sicherheitshinweise mit einer bedingten Aufforderung zum Passwortwechsel.“ | „Auch Sicherheitshinweise mit einer bedingten Aufforderung zum Passwortwechsel können dieses Signal enthalten.“ |
| 6. Rechtschreibung | „(ein Fehler reicht, auch in einer echten Mail)“ | „(ein Fehler reicht)“ |
| 6. Rechtschreibung | „Einzelne vom Stempel verdeckte Wörter“ | „Einzelne verdeckte Wörter“ |

- „Screenshot“ und „Stempel“ gehören dazu, weil beide Wörter auf die Bilder aus dem Phishing-Radar hindeuten.
- `WARNSIGNALE.md` bleibt unverändert und gilt weiter für die Labels und die Regel-Engine. Auch meine Anweisungen im Prompt bleiben wörtlich gleich.
- **Folge:** Der Codebuch-Teil des Prompts ist nicht mehr ganz wörtlich. Bis auf die sechs Stellen stimmt er Zeichen für Zeichen mit dem Codebuch überein, das prüft ein Test.
- **Bewusst nicht geändert:** „Warnsignal“ (steht auch in meinen Anweisungen), „Testmenge“, „Entwicklung“, „Abtippen“, „Anonymisieren“, „Bearbeitung“ und „Original“. Diese Wörter zeigen, dass es eine Untersuchung ist, sagen aber nichts darüber, ob eine Nachricht Phishing ist oder woher sie kommt.
- **Grenze (Hinweis von Claude Code):** Das Modell liest jetzt nicht mehr ausdrücklich, dass ein Signal auch in legitimen Mails vorkommen kann. Die Kriterien ändert das nicht, denn sie hängen nirgends davon ab, ob eine Mail legitim ist.

**Nachtrag 2026-12-29 – Herkunft der Beispiele im Codebuch:** Nach dem Senden von prompt1 wurde in `WARNSIGNALE.md` eine Zeile der Einleitung genauer gemacht. Statt „selbst geschrieben“ steht dort „frei erfunden, einige wurden von KI-Werkzeugen vorgeschlagen“. Die Zeile kommt nicht in den Prompt. Definitionen, Kriterien und Beispiele sind unverändert, und der Prompt ist Zeichen für Zeichen gleich geblieben (Prüfsummen verglichen).

## 2026-12-29 – Festlegungen für die Prompt-Runde

**Zeitpunkt:** eingetragen am 29.12.2026 um 12:11 Uhr. Die Antworten von prompt1 waren abgeholt, die Auswertung war aber noch nicht gestartet. Ich hatte noch kein Ergebnis gesehen.

Meine Festlegungen im Wortlaut:

> 1. FEHLER: Ich möchte nur Fehler verbessern, die auch bei anderen Nachrichten auftreten können. Mein Grund ist, dass ich vermeiden möchte, den Prompt zu stark an meine Entwicklungsmenge anzupassen und dadurch ein verfälschtes Ergebnis zu bekommen.
>
> 2. LABELS: Falls mir ein falsches Label auffällt, überprüfe ich es anhand des Codebuchs und dokumentiere die Änderung mit einer Begründung. Anschließend werden beide Promptfassungen und die Regeln mit denselben korrigierten Labels ausgewertet. Dadurch bleibt der Vergleich fair und nachvollziehbar.
>
> 3. ANTWORTLÄNGE: Ich bin mit der Reduzierung auf 5.000 Tokens einverstanden. Für prompt2 bleiben es noch 25.000 Tokens, damit sich zwischen den beiden Promptfassungen ausschließlich meine Anweisungen ändern. Nach dem Vergleich und vor dem Einfrieren reduzieren wir die Obergrenze auf 5.000 Tokens. Ändere sie also jetzt noch nicht.

- **Vorschläge von Claude Code:** Punkt 1 und 2 nach dem Vorbild der Verbesserungsrunde für die Regeln, bei Punkt 3 die 5.000 Tokens. Dass die Obergrenze bei prompt2 noch gleich bleibt, habe ich selbst entschieden.
- **Anlass für Punkt 3:** Die längste Antwort von prompt1 hatte 460 Tokens, das Nachdenken des Modells eingeschlossen. Das war die einzige Angabe über die Antworten, die schon bekannt war, neben der Zahl der gültigen Antworten (50 von 50) und den Kosten (0,54 $).

## 2026-12-29 – Die fünf Abweichungen von prompt1 geprüft

Nach der Auswertung von prompt1 (`results/prompt1_entwicklung.md`) habe ich die fünf Fälle geprüft, bei denen Modell und Label abwichen. Entschieden habe ich nach dem Codebuch.

**Label geändert:**

| Kennung | Signal | Änderung | Grund |
|---|---|---|---|
| N06 | Drohung | „nicht vorhanden“ → „vorhanden“ | Die Rückerstattung steht mir bereits zu, aber die Auszahlung erfolgt laut Text erst nach meiner Bestätigung. Unterschied zu K31: Dort geht es nur darum, ein neues Konto zu aktivieren. |

**Unverändert „nicht vorhanden“:**

| Kennung | Signal | Grund |
|---|---|---|
| K31 | Drohung | Die Bestätigung ist eine Voraussetzung für die Aktivierung. Es wird kein konkreter Nachteil angekündigt. **(Später am selben Tag geändert zu „vorhanden“, siehe nächster Eintrag.)** |
| N07 | Drohung | Die Einschränkung ist schon eingetreten. Es wird nicht ausdrücklich erklärt, dass die geforderte Handlung sie aufhebt. |
| N11 | Rechtschreibung | Am Ende eines Aufzählungspunkts fehlt der Punkt, auch im Original. Ich habe keine eindeutige Regel gefunden, die ihn dort verlangt, und möchte nur klare Verstöße zählen. |
| N17 | Rechtschreibung | Das ausgelassene Hilfsverb lässt sich aus dem Satzbau ergänzen, deshalb kein eindeutiger Fehler. |

**Offen vermerkt:**
- Geprüft wurden nur die fünf Fälle, bei denen Modell und Label abwichen. Fehler, die Modell und Label gemeinsam haben, fallen so nicht auf.
- In einem Fall (N06) habe ich mein Label geändert, es stimmt jetzt mit dem Modell überein. In vier Fällen bleibt mein Label.
- **Wirkung auf den Vergleich (Hinweis von Claude Code):** Die Änderung an N06 verbessert den F1-Wert des Modells bei Drohung und verschlechtert den der Regeln, weil die Regel N06 nicht meldet. Ausgewertet werden beide mit denselben Labels. Die Werte vor der Änderung bleiben stehen.

**Gültige Regelfassung bei Drohung:** bleibt die neue Fassung (`c3da6eb`). In der zweiten Messung hatten beide Fassungen bei Drohung keinen Fehlalarm und keine Enthaltung. Beide haben N06 also als „nicht vorhanden“ gewertet, und die Änderung wirkt bei beiden gleich: ein Signal mehr übersehen.

| Fassung | TP | FP | FN | TN | F1 vorher | F1 nachher (berechnet) |
|---|---|---|---|---|---|---|
| erste | 2 | 0 | 14 → 15 | 34 → 33 | 0,22 | 0,21 |
| neue | 6 | 0 | 10 → 11 | 34 → 33 | 0,55 | 0,52 |

Bei den anderen Signalen ändert sich nichts, weil jedes Signal für sich entschieden wird.

## 2026-12-29 – K31 doch „vorhanden“, prompt1 bleibt, Antwortlänge 5.000

**Zeitpunkt:** nach der Auswertung von prompt1 und nach der Prüfung der fünf Abweichungen. Ich kannte das Ergebnis also schon.

**1. Label K31, Drohung:** jetzt „vorhanden“. Das ersetzt meine Entscheidung im vorigen Eintrag.

| Kennung | Signal | Änderung | Grund |
|---|---|---|---|
| K31 | Drohung | „nicht vorhanden“ → „vorhanden“ | Die Aktivierung des Kontos kann erst beginnen, nachdem ich meine E-Mail-Adresse bestätigt habe. Damit ist die Bedingung aus Listenpunkt 6 erfüllt. Ich möchte bei K31 und N06 denselben Maßstab anwenden. |

- Der Hinweis auf den Codebuch-Satz („Es zählt auch, wenn ein Vorgang erst läuft, nachdem der Empfänger gehandelt hat“) kam von Claude Code. Entschieden habe ich selbst.
- **Neuer Stand der fünf Abweichungen:** In zwei Fällen (N06, K31) habe ich mein Label geändert, beide stimmen jetzt mit dem Modell überein. In drei Fällen (N07, N11, N17) bleibt mein Label.
- **Wirkung auf den Vergleich:** Auch diese Änderung verbessert den Wert des Modells und verschlechtert den der Regeln. Beide werden mit denselben Labels ausgewertet, alle früheren Werte bleiben stehen (`results/prompt1_entwicklung.md`).
- **Regelfassung bei Drohung:** Es gilt weiter die neue Fassung (`c3da6eb`). Beide Fassungen haben auch K31 nicht gemeldet. Mit beiden Label-Änderungen hat die erste Fassung F1 = 0,20 und die neue F1 = 0,50 (berechnet).

**2. prompt1 bleibt, es gibt kein prompt2.** Ich verzichte auf die ursprünglich geplante Verbesserungsrunde.

- **Mein Grund:** Die wenigen verbleibenden Abweichungen betreffen hauptsächlich Grenzfälle, die bereits im Codebuch geregelt sind. Ich möchte vermeiden, den Prompt zu stark an einzelne Nachrichten der Entwicklungsmenge anzupassen.
- **Hinweis von Claude Code:** Die Regeln hatten eine Verbesserungsrunde, der Prompt nicht. Ein Vorteil für das Modell entsteht dadurch nicht.
- **Umsetzung:** `GUELTIGE_FASSUNG = "prompt1"` in `src/prompt.py`. Diese Fassung benutzen die Marker-Messung und die Testmenge.

**3. Antwortlänge:** Die Obergrenze steht jetzt auf 5.000 Tokens, wie am 29.12. festgelegt. Einen Vergleich mit prompt2, der vorher abgewartet werden sollte, gibt es nicht mehr. Der Prompt ist Zeichen für Zeichen gleich geblieben, auch Modell, Denkaufwand und JSON-Format (Prüfsummen mit Commit `c897d68` verglichen).

## 2026-12-29 – Letzte Festlegungen vor dem Einfrieren

Vorschläge und Umsetzung von Claude Code, entschieden habe ich. Alles ist nur mit erfundenen Daten getestet. Die Testmenge ist noch zu.

| Nr. | Entscheidung | Umsetzung |
|---|---|---|
| 1 | Ein Programm legt die leere Testmappe an. Ich starte es erst nach dem Einfrieren und gebe die Kennungen in der gelosten Reihenfolge an. | `src.testmenge vorlage`. Der Aufbau passt zum Einlesen, eine vorhandene Mappe wird nie überschrieben. |
| 2 | Vor dem Festhalten der Prüfsummen wird die Mappe geprüft. | `src.testmenge pruefen`, läuft auch automatisch vor `pruefsummen`. Geprüft werden Kennungen, Label-Wörter, Vollständigkeit, Paare und Freigabeliste. Bei einem Fehler wird nichts festgehalten. Ausgegeben werden nur Zahlen und Kennungen. |
| 3 | Der alte Aufgaben-Kommentar bei der Regel Zeitdruck wird entfernt. | `src/rules.py`: nur 17 Kommentarzeilen weg. Der Code ist gleich geblieben (Programmaufbau vorher und nachher verglichen). |
| 4 | Die zehn Mails der zweiten Kontrolle zieht ein Skript mit dem Startwert 1000492. | `src/kontrollziehung.py`. Es zieht erst, wenn es genau so auf GitHub steht, und nur einmal. |

**Ziehung für die zweite Kontrolle:**
- **Ausgeschlossen** sind die 28 Mails der Drohungs-Prüfung und zusätzlich K31, weil ich K31 heute noch einmal geprüft habe: R03 R06 R07 R08 R09 R10 K11 K27 K34 N01 N02 N04 N06 N07 N08 N09 N10 N11 N12 N13 N14 N15 N16 N17 N18 N20 V04A V04B K31.
- Die Liste passt zu den früheren Einträgen: 17 aus dem Phishing-Radar, neun private und zwei selbst geschriebene.
- **Übrig bleiben 13 Kandidaten** (40 echte Mails minus 27). Daraus werden zehn gezogen. Gezogen habe ich noch nicht, das mache ich nach dem Push.
- **Einschränkung (Hinweis von Claude Code):** Nur drei der 13 Kandidaten sind Phishing-Mails. Die Kontrolle zeigt deshalb vor allem, wie einheitlich ich legitime Mails labele.

**prompt1 bei OpenAI gelöscht:** am 29.12. um 12:17 Uhr. Das Programm meldete „Alles gelöscht“, es sind 0 Dateien übrig.

**Methodische Einschränkung: ChatGPT und das getestete Modell**
- ChatGPT hat mich bei der Auslegung des Codebuchs, bei Fragen zur Rechtschreibung, beim Formulieren meiner Begründungen und bei der Entscheidung zu prompt2 unterstützt. ChatGPT stammt vom selben Anbieter (OpenAI) wie das getestete Modell.
- Die beiden geänderten Labels N06 und K31 stimmten anschließend mit dem Modell überein.
- Das könnte das Entwicklungsergebnis beeinflusst haben. Die Werte vor den Änderungen bleiben in `results/prompt1_entwicklung.md` stehen.

**Labels der Testmenge:** Es gilt weiterhin, dass ich alle Labels selbstständig und ohne KI-Unterstützung anhand des Codebuchs vergebe.

## 2026-12-29 – Eingefroren, zweite Kontrolle gezogen, Marker gemessen

**1. Eingefroren am 29.12.2026** (einen Tag vor dem Termin 30.12.)

| Schritt | Angabe |
|---|---|
| Commit | `a4b1a87` |
| Markierung | `eingefroren`, gesetzt um 16:37 Uhr |
| Veröffentlicht | gegen 16:39 Uhr, Commit und Markierung auf GitHub geprüft |

Ab jetzt ändern sich Codebuch, Regeln, Prompt, Modelleinstellungen und Auswertungsplan nicht mehr. Der Stichtag für die Testmails bleibt der 03.01. abends.

**2. Zweite Kontrolle gezogen** am 29.12. um 16:40 Uhr, nach der Veröffentlichung des Skripts (`src/kontrollziehung.py`, Startwert 1000492):

R11 R02 K14 R01 R04 R05 K28 K12 N03 N05

- Das sind acht legitime Mails und zwei aus dem Phishing-Radar. Das Ergebnis steht auch in `results/zweite_kontrolle.txt`.
- Ich labele sie wie festgelegt am 04. und 05.01. noch einmal, ohne meine bisherigen Labels zu sehen. Die ursprünglichen Labels ändern sich dadurch nicht.

**3. Marker-Messung** (Läufe marker und kontrolle, je 21 Antworten in Ordnung, je 0,23 $; alle Zahlen in `results/marker_messung.md`)

| Lauf | neu | weg | neu minus weg | weg (Beleg im Betreff) | Fehlalarme vorher / nachher |
|---|---|---|---|---|---|
| marker | 0 | 0 | 0 | 1 (Rechtschreibung) | 0 / 0 |
| kontrolle | 0 | 0 | 0 | 0 | 0 / 0 |

- **Deutung (wie am 28.12. festgelegt):** Die Messung zeigt keinen Einfluss, bei dem der Marker Meldungen auslöst. Das beweist nicht, dass es keinen gibt.
- **Grenzen (wie am 28.12. festgelegt):** Es sind wenige Mails, fast alle legitim. Mit dem Betreff fallen auch echte Informationen weg. Die Antworten des Modells schwanken auch ohne Änderung.
- **Folgen:** Prompt, Regeln und Labels ändern sich nicht.
- **Bei OpenAI gelöscht:** die Dateien beider Läufe am 29.12.2026, es sind 0 Dateien übrig.

## 2026-12-30 – Testmenge abgetippt und gelabelt: Abweichung bei der Reihenfolge

- **Geplant** (Eintrag vom 28.12., „Ablauf der Testmenge und neue Termine“): schon beim Abtippen zwischen legitimen Mails und Phishing-Mails abwechseln.
- **Tatsächlich:** Ich habe zuerst alle 20 legitimen Mails abgetippt. Die Labels habe ich danach abwechselnd vergeben.
- **Mein Grund:** Ich habe das Abwechseln vergessen. Die Anleitung begann mit einer legitimen Mail, ich hatte alle legitimen Mails auf einmal in einer Liste, und zwei Listen parallel zu führen wäre umständlich gewesen.
- **Folge:** Die Auswahl der Mails hat sich dadurch nicht geändert, keine Mail ist ausgefallen.

**Wie geplant durchgeführt:**
- **Freigabe:** Ich habe jede Mail vor dem Labeln auf persönliche Angaben geprüft und in meinem Formular auf „freigegeben: ja“ gestellt. Weil ich mit dem Formular gearbeitet habe, habe ich alle 50 Kennungen erst am Ende gesammelt mit dem Befehl `freigeben` in die Freigabeliste eingetragen (29.12.2026, 23:53 Uhr). Die Liste wurde deshalb später gespeichert als die Testmappe (23:51 Uhr).
- **Testpaare:** Die Labels der fünf Paare habe ich aus `paare.xlsx` übernommen und selbst noch einmal mit dem endgültigen Codebuch verglichen. Kein Label hat sich geändert.

## 2026-12-30 – Prüfsummen der Testmenge festgehalten

Am 30.12.2026 gegen 11:38 Uhr habe ich die Prüfsummen von Testmappe und Freigabeliste festgehalten (`src.testmenge pruefsummen`). Die Prüfung davor war in Ordnung: 40 echte Nachrichten, 5 Paare, 50 freigegeben.

| Datei (nicht öffentlich) | SHA-256 |
|---|---|
| Testmappe | `34b4b36625dabd87d3441b1033eaf9753ecf9d3d2b9418cd1c44f1e2996b8623` |
| Freigabeliste | `40c1286d61d5cbb9d592bae420091cc59379ca4f054465c4e67192755aa36fd4` |

- Die Labels standen fest, bevor Regeln oder Sprachmodell auf die Testmenge angewendet wurden.
- Beide Dateien werden ab jetzt nicht mehr verändert. Die Werte stehen auch in `results/testmenge_pruefsummen.json`. Weicht eine Datei davon ab, bricht das Programm ab.

## 2026-12-30 – Testmenge gesendet und ausgewertet, Vergleich mit meiner Vermutung

**Durchläufe am 30.12.2026**, nach der Veröffentlichung der Prüfsummen (11:41 Uhr):

| Durchlauf | Antworten in Ordnung | Kosten |
|---|---|---|
| test1 (Hauptergebnis) | 50 von 50 | 0,53 $ |
| test2 | 50 von 50 | 0,08 $ |
| test3 | 50 von 50 | 0,53 $ |

- **Auswertung:** um 14:55 Uhr mit `src/testlauf.py`. Alle Tabellen stehen in `results/testmenge.md`.
- **Ersatzfälle:** Das Ersatz-Protokoll ist leer, keine Testmail wurde ersetzt.
- **Folgen:** Regeln, Prompt und Labels ändern sich durch das Ergebnis nicht.
- **Bei OpenAI gelöscht:** test1, test2 und test3 am 30.12.2026 gegen 15:32 Uhr, 0 Dateien übrig. Sicherheitsprotokolle bleiben laut Hinweis des Programms bis zu 30 Tage, in Ausnahmen länger.

**Vergleich mit meiner Vermutung vom 28.12.** (Eintrag „Prompt, JSON-Format und Vermutung“). Verglichen wird mit dem Hauptergebnis: test1, 40 echte Nachrichten, F1.

| Satz | Vermutung | Ergebnis | Eingetroffen? |
|---|---|---|---|
| 1 | Das Sprachmodell erreicht einen höheren durchschnittlichen F1-Wert als die Regeln. | Modell 0,97, Regeln 0,52 | **ja** |
| 2 | Das liegt vor allem daran, dass das Modell Zusammenhänge und unterschiedliche Formulierungen erkennen kann. | Das ist eine Begründung. Die Auswertung misst nicht, warum ein Verfahren besser ist. | **mit diesen Zahlen nicht prüfbar** |
| 3 | Der größte Unterschied ist bei Rechtschreibung und Grammatik. | Rechtschreibung: Modell 0,86, Regeln 0,00 (Unterschied 0,86). Größer ist er bei Gewinn: Modell 1,00, Regeln 0,00 (Unterschied 1,00). | **nein**, Rechtschreibung liegt an zweiter Stelle |
| 4 | Auch bei Drohungen ist das Sprachmodell im Vorteil. | Modell 0,97, Regeln 0,48 | **ja** |
| 5 | Bei der unpersönlichen Anrede sind die Regeln genauso gut oder sogar besser. | Modell 1,00, Regeln 1,00 | **ja**, genauso gut |

**Hinweis zu Satz 3:** Gewinn kam in den 40 echten Nachrichten nur zweimal vor. Der Unterschied dort beruht also auf zwei Fällen. Rechtschreibung kam 16-mal vor.

Die weitere Deutung schreibe ich selbst.

## 2026-12-30 – Planänderung: Domain-Prüfung und Stufen 2 bis 5 vorgezogen

- **Entscheidung:** Ich ziehe die Domain-Prüfung und die Stufen 2 bis 5 vor. Ziel ist der 04.01.2027 abends.
- **Mein Grund:** Die Auswertung von Stufe 1 ist früher fertig als geplant, und ich möchte die Erweiterungen schon in die Abgabe aufnehmen.
- **Reihenfolge:** Domain-Prüfung, Stufe 2 Links, Stufe 3 Dateianhänge, Stufe 4 E-Mail-Dateien (.eml), Stufe 5 Web-App. Immer nur ein Teil auf einmal.
- **Ende:** Was am 04.01. abends nicht fertig ist, kommt in den Ausblick. Ab dem 05.01. gibt es nur noch schriftliche Arbeit. Die zweite Kontrolle am 04. und 05.01. bleibt.
- **Bedingungen für Stufe 4 und 5:** Die Bedingungen vom 30.11. (vor allem der vollständige Entwurf der Arbeit vorher) hebe ich damit bewusst auf.
- **Unverändert bleiben** Regeln, Prompt, Codebuch, Testmenge und die Markierung `eingefroren`. Neuer Code kommt nur in neue Dateien.
- **Wer macht was:** Ich entscheide und schreibe die Testlisten vor dem Code, Claude Code schreibt den Code.
- **Beispiele:** Alle sind frei erfunden, nichts kommt aus dem Phishing-Radar, meinem Postfach oder anderen Untersuchungsdaten.

**Ersetzt:** „Domain-Prüfung: kommt in den Ausblick“ (28.12., „Ablauf der Testmenge und neue Termine“), die Termine und Bedingungen für die Stufen 2 bis 5 (30.11., „Projekt in 5 Stufen“) und dort den Satz „Die Erkennung schreibe ich selbst“, soweit es um den Code geht.

## 2026-12-30 – Domain-Prüfung: Entscheidungen vor Code und Messung

Festgelegt am 30.12.2026, bevor es Regel-Code oder eine Messung gab. Die Möglichkeiten und Empfehlungen kamen von Claude Code, entschieden habe ich. In den Beispielen ist die erfundene Domain `musikhaus.example` die bekannte, echte. **Hauptdomain** heißt: Name plus Endung.

**So arbeitet die Regel:**

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1B | Woher weiß das Programm, welche Domains echt sind? | Aus einer eigenen Liste `data/bekannte_domains.csv`: die Hauptdomains der 15 echten aus `domains.csv` und 15 bis 25 weitere, die ich vor dem Code auswähle. Dort dürfen echte Domains stehen. Ich wähle sie aus dem Kopf, nicht aus Postfach oder Radar. |
| 2A | Subdomains einer bekannten Domain? | Alles vor einer bekannten Hauptdomain gilt als echt, z. B. `shop.musikhaus.example`. |
| 3B | Wie wird die Hauptdomain gefunden? | Die letzten zwei Teile, dazu eine kurze Liste zweiteiliger Endungen wie `.co.uk`. |
| 4B | Welche Täuschungen? | Buchstabendreher, Zusatzwort, andere Endung, dazu ein ersetzter, fehlender oder zusätzlicher Buchstabe, ähnliche Zeichen (0/o, 1/l, rn/m) und der bekannte Name als Subdomain, z. B. `musikhaus.kasse.test`. Fremde Schriftzeichen nicht. |
| 5C | Wie ähnlich muss der Name sein? | Bis vier Buchstaben nur Buchstabendreher und ähnliche Zeichen, ab fünf Buchstaben eine Änderung. |
| 6A | Wann zählt ein Zusatzwort? | Wenn der bekannte Name als ganzer Teil zwischen Bindestrichen steht, z. B. `musikhaus-kasse.example`. |
| 7A | Bekannter Name, andere Endung? | Lookalike, außer die zweite Domain steht auch auf der Liste. |
| 8C | Unbekannte Domain ohne Ähnlichkeit? | „nicht beurteilbar“, zählt als Enthaltung. |

**So wird gemessen:**

| Nr. | Frage | Entscheidung |
|---|---|---|
| 9B | Womit? | Mit `domains.csv` und einer zweiten Liste mit etwa 20 neuen Domains (`privat/domains_neu.csv`). Ich schreibe sie vor dem Code und veröffentliche nur ihre Prüfsumme. Claude Code sieht sie erst, wenn der Code feststeht. |
| 10B | Verbesserung nach der Messung? | Eine Runde mit `domains.csv`, beide Ergebnisse werden genannt. Die zweite Liste läuft danach genau einmal. |
| 11A | Welche Zahlen? | Wie beim Textvergleich: TP, FP, FN, TN, Precision, Recall, F1, Enthaltungen und Abdeckung. Gesucht wird „lookalike“. |
| 12A | Vermutung? | Ja, sie steht unten. |

**Außerdem festgelegt:** Groß- und Kleinschreibung ist egal. Die Regel bekommt nie das Label. Keine Domain wird aufgerufen, das Sprachmodell wird nicht gefragt. Zu jedem Ergebnis gibt es einen kurzen Grund. Die Endung `.example` gilt nicht als verdächtig, sonst wären fünf Lookalikes in `domains.csv` geschenkt.

**Mein Grund zu 9:**

> Ich möchte herausfinden, ob meine Regel auch bei Domains funktioniert, die bei der Entwicklung noch nicht bekannt waren. Sonst könnte das Ergebnis zu gut ausfallen.

**Meine Vermutung** (aufgeschrieben am 30.12.2026, vor Code und Messung):

> Ich vermute, dass die Regel einfache Buchstabenverwechslungen wie eine Null statt eines O relativ zuverlässig erkennt. Am schwierigsten werden wahrscheinlich zusätzliche Wörter ohne Bindestrich sein, weil die Regel dann schwer erkennen kann, wo der eigentliche Name aufhört. Die meisten Fehlalarme erwarte ich bei kurzen Domainnamen, die sich zufällig ähneln, und bei echten Domains mit einer anderen Endung, die nicht auf meiner Liste stehen.

**Schon vor der Messung bekannt (Hinweise von Claude Code):**
- **Folge von 2A:** `verwatlung.bund.de` steht in `domains.csv` als Lookalike. Vertauscht ist aber nur der vordere Teil, die Hauptdomain ist das echte `bund.de`. Die Regel stuft die Domain deshalb als echt ein, das zählt als übersehen. Das Label bleibt.
- **Folge von 6A:** Zusatzwörter ohne Bindestrich gehören nicht zu den Täuschungen, die die Regel erkennen soll. Dass sie dort schlecht abschneidet, liegt also schon an dieser Entscheidung.
- **Allgemeine Namen:** Von `home.cern` und `global.canon` bleiben als Namen „home“ und „global“. Nach 6A und 7A können deshalb auch harmlose Domains mit diesen Wörtern gemeldet werden.
- **Grenze von `domains.csv`:** Claude Code und ich kannten diese Liste schon, bevor die Regel geschrieben wurde.

**Liste der bekannten Domains fertig (30.12.):** `data/bekannte_domains.csv` hat 32 Einträge, 15 aus `domains.csv` und 17 weitere, die ich aus dem Kopf gewählt habe, nicht aus Postfach oder Radar. Sie stand fest, bevor ich die zweite Testliste geschrieben habe und bevor es Regel-Code gab. Sie wird für diese Messung nicht mehr geändert.

## 2026-12-30 – Domain-Prüfung: zweite Testliste festgehalten

Am 30.12.2026 um 16:19 Uhr habe ich die zweite Testliste geprüft und ihre Prüfsumme festgehalten. Die Liste stand fest, bevor es Regel-Code gab.

| Angabe | Wert |
|---|---|
| Datei (nicht öffentlich) | `privat/domains_neu.csv` |
| SHA-256 | `8fc0e3ed4705bc360c0fb4969f9e4b7881dfd92155de9aa88e58128d81c1abbc` |
| Einträge | 20, davon 10 echt und 10 lookalike |
| Prüfung mit `src/domainlisten.py` | keine Formatfehler, nichts doppelt, keine Überschneidung mit `domains.csv`, kein Lookalike bei den bekannten Domains |

**Aufteilung nach Arten** (Vorschlag von Claude Code):

| Lookalikes | Anzahl | Echte | Anzahl |
|---|---|---|---|
| Buchstabendreher | 1 | Subdomain einer bekannten Domain | 2 |
| Buchstabe ersetzt, fehlt oder ist zu viel | 2 | kurzer Name, der einem bekannten zufällig ähnelt | 3 |
| ähnliche Zeichen (0/o, 1/l, rn/m) | 2 | bekannter Name mit anderer Endung, die zum Anbieter gehört | 2 |
| Zusatzwort mit Bindestrich | 1 | ganz unbekannt, ohne Ähnlichkeit | 3 |
| Zusatzwort ohne Bindestrich | 2 | | |
| andere Endung | 1 | | |
| bekannter Name als Subdomain | 1 | | |

- Ich habe alle 20 Domains selbst ausgedacht, ohne KI. Claude Code hat sie nicht gesehen.
- Die Liste wird nicht mehr geändert. Claude Code öffnet sie erst, wenn der Regel-Code feststeht und ich es ausdrücklich sage.
- **Grenze:** Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.

## 2026-12-30 – Domain-Prüfung: Regel geschrieben, erste Messung

**Regel:** `src/domains.py`, geschrieben von Claude Code nach meinen Entscheidungen 1B bis 8C, nach der Veröffentlichung der Prüfsumme der zweiten Liste. Commit `ef7736d`, vor der ersten Messung. Die Tests benutzen nur erfundene Domains, keine aus `domains.csv`.

**Ablauf für eine Domain:**
1. In Subdomains, Name und Endung zerlegen (3B).
2. Steht die Hauptdomain auf der Liste der bekannten Domains: „echt“ (1B, 2A).
3. Sonst mit jeder bekannten Domain vergleichen: gleicher Name mit anderer Endung, ähnliche Zeichen, Buchstabendreher, ein geänderter Buchstabe, Zusatzwort mit Bindestrich, bekannter Name als Subdomain. Passt eins davon: „lookalike“ (4B bis 7A).
4. Passt nichts: „nicht beurteilbar“ (8C).

**Von Claude Code bei der Umsetzung festgelegt,** weil es in den Entscheidungen offen war:

| Punkt | Umsetzung |
|---|---|
| Länge bei 5C | Es zählt die Länge des bekannten Namens. |
| Endung beim Namensvergleich | Sie ist egal, `muiskhaus.test` wird also auch erkannt. |
| Ähnliche Zeichen | Es dürfen mehrere in einem Namen vorkommen. |
| Zusatzwort und Subdomain | Der bekannte Name muss genau so dastehen, ohne Tippfehler. |
| Zweiteilige Endungen | Kurze Liste mit 14 Endungen, sie ist nicht vollständig. |

**Erste Messung mit `domains.csv`** (30.12.2026, 16:23 Uhr):

| TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|
| 14 | 0 | 1 | 15 | 1,00 | 0,93 | 0,97 | 0 | 1,00 |

- **Einziger Fehler:** `verwatlung.bund.de`, wie vor der Messung erwartet (Folge von 2A).
- Alle Einzelergebnisse und Grenzen stehen in `results/domains_messung.md`. Fehlalarme waren mit dieser Liste gar nicht möglich, weil alle echten Domains zu bekannten Hauptdomains gehören.
- **Verbesserungsrunde (10B):** noch offen. Nach der Messung wurde nichts geändert.
- **Zweite Liste:** noch nicht geöffnet und nicht gemessen. Das Messprogramm lässt sie nur zu, wenn Regel, Messprogramm und Liste der bekannten Domains veröffentlicht sind und die Prüfsumme stimmt, und nur einmal.

## 2026-12-30 – Domain-Prüfung: Regel steht fest, keine Verbesserungsrunde

Entschieden nach der ersten Messung mit `domains.csv` und vor der Messung mit der zweiten Liste.

**1. Der Fehler `verwatlung.bund.de`:** Die Regel bleibt so.

> Mein Grund: Ich habe vorher festgelegt, dass alle Subdomains einer bekannten Hauptdomain als echt gelten. Ich möchte die Regel jetzt nicht wegen eines einzelnen bekannten Falls anpassen, da ich sonst Gefahr laufe, sie zu stark auf meine Testliste zuzuschneiden.

**2. Das falsche Vorbild bei `loc-home.gov`:**

> Lassen. Die Domain wurde richtig eingestuft. Das falsch erkannte Vorbild ist eine bekannte Grenze.

**3. Die fünf Einzelheiten, die Claude Code festgelegt hat:**

> Ich bin mit allen fünf Punkten einverstanden. Die Einschränkungen bei d (Zusatzwort und Subdomain nur mit fehlerfreiem Namen) und e (nur 14 zweiteilige Endungen) sind ebenfalls bekannte Grenzen.

**Die Verbesserungsrunde (10B) nutze ich damit nicht.**

**Bekannte Grenzen der Regel:**
- Ein Tippfehler in der Subdomain vor einer bekannten Hauptdomain wird nicht gemeldet (`verwatlung.bund.de`).
- Passen mehrere bekannte Namen, kann das falsche Vorbild genannt werden (`loc-home.gov`).
- Zusatzwort und Subdomain werden nur erkannt, wenn der bekannte Name fehlerfrei dasteht.
- Die Liste zweiteiliger Endungen hat nur 14 Einträge.

**Fester Stand für die Messung mit der zweiten Liste:**

| Was | Commit der letzten Änderung |
|---|---|
| Regel `src/domains.py` | `ef7736d` |
| Bekannte Domains `data/bekannte_domains.csv` | `7465e77` |
| Einlesen `src/domainlisten.py` | `6d8bd04` |

- Diese drei Dateien werden bis zur Messung nicht mehr geändert.
- Das Messprogramm `src/domainmessung.py` vergleicht vorher die Prüfsumme der zweiten Liste mit dem festgehaltenen Wert und bricht bei einer Abweichung ab. Es misst genau einmal und erst, wenn alle vier Dateien so auf GitHub stehen.
- **Änderung am Messprogramm (vor der Messung, Hinweis von Claude Code):** Die Ausgabe der zweiten Messung wird in `privat/` gespeichert statt in `results/`, weil sie alle Domains der zweiten Liste enthält. Regel und Rechnung bleiben gleich.

## 2026-12-30 – Domain-Prüfung: zweite Testliste veröffentlicht

Die zweite Testliste steht nach der Messung (30.12.2026, 16:33 Uhr) unverändert in `data/domains_neu.csv`. Das ändert die Festlegung 9B, nach der nur die Prüfsumme veröffentlicht werden sollte.

> Mein Grund: Mir ist wichtig, dass die Jury meine Ergebnisse nachvollziehen und anhand der vorher veröffentlichten Prüfsumme überprüfen kann, ob die Testliste unverändert geblieben ist.

- **SHA-256:** `8fc0e3ed4705bc360c0fb4969f9e4b7881dfd92155de9aa88e58128d81c1abbc`, derselbe Wert wie vor dem Regel-Code.
- **Zeilenenden:** Git wandelt sie bei dieser Datei nicht um (`-text` in `.gitattributes`), sonst würde die Prüfsumme nicht mehr stimmen.

## 2026-12-30 – Domain-Prüfung: Ergebnis mit der zweiten Liste, Vergleich mit meiner Vermutung

Am 30.12.2026 um 16:33 Uhr genau einmal gemessen, nach der Veröffentlichung von `8897d6d`. Die Prüfsumme stimmte. Alle Einzelergebnisse stehen in `results/domains_messung.md`. **Regel und Listen ändern sich nicht mehr.**

| | `domains.csv` | Liste 2 (`domains_neu.csv`) |
|---|---|---|
| Gemessen am 30.12.2026 | 16:23 Uhr | 16:33 Uhr |
| Bei der Entwicklung bekannt | ja | nein |
| Domains (lookalike / echt) | 30 (15 / 15) | 20 (10 / 10) |
| TP | 14 | 8 |
| FP | 0 | 2 |
| FN | 1 | 2 |
| TN | 15 | 2 |
| Precision | 1,00 | 0,80 |
| Recall | 0,93 | 0,80 |
| **F1** | **0,97** | **0,80** |
| Enthaltungen | 0 | 8 |
| Abdeckung | 1,00 | 0,60 |

**Vergleich mit meiner Vermutung** (Eintrag „Domain-Prüfung: Entscheidungen vor Code und Messung“). Verglichen wird mit der zweiten Liste.

| Satz | Vermutung | Ergebnis | Eingetroffen? |
|---|---|---|---|
| 1 | Einfache Buchstabenverwechslungen wie eine Null statt eines O erkennt die Regel relativ zuverlässig. | `m0zilla.org` (Null statt O) wurde erkannt, ebenso `destat1s.de` (Eins statt i). | **ja**, aber nur zwei Fälle |
| 2 | Am schwierigsten sind zusätzliche Wörter ohne Bindestrich, weil schwer zu erkennen ist, wo der Name aufhört. | 0 von 2 erkannt. Alle anderen Lookalikes (8 von 8) wurden erkannt. | **ja**, das stand aber schon vorher fest (siehe unten) |
| 3a | Die meisten Fehlalarme gibt es bei kurzen Domainnamen, die sich zufällig ähneln … | `zdh.de`, `bmv.de` und `kit.edu`: kein Fehlalarm, die Regel hat sich enthalten. | **nein** |
| 3b | … und bei echten Domains mit einer anderen Endung, die nicht auf meiner Liste stehen. | `bmw.com` und `nintendo.de`: 2 von 2 sind Fehlalarme. Andere Fehlalarme gab es nicht. | **ja** |

**Hinweise von Claude Code:**
- **Zu Satz 2:** Zusatzwörter ohne Bindestrich konnte die Regel nach Entscheidung 6A gar nicht erkennen. Das Ergebnis bestätigt also die Entscheidung und zeigt nicht, wie schwer solche Fälle für eine andere Regel wären. Die Begründung im Satz wurde nicht gemessen.
- **Zu Satz 1:** `destat1s.de` wurde nicht als „ähnliches Zeichen“ erkannt, sondern als „ein Buchstabe geändert“. Die Regel kennt nur 1/l, nicht 1/i.
- **Umfang:** Die zweite Liste hat nur 20 Domains, je Art sind es ein bis drei.

Die weitere Deutung schreibe ich selbst.

## 2026-12-30 – Links: Entscheidungen vor Code und Messung

Festgelegt am 30.12.2026, bevor es Regel-Code, eine Testliste oder eine Messung gab. Die Möglichkeiten und Empfehlungen kamen von Claude Code, entschieden habe ich. In den Beispielen ist die erfundene Domain `musikhaus.example` die bekannte, echte.

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1B | Wann enthält der sichtbare Text eine Adresse? | Auch mitten im Satz, die erste Adresse zählt. Dateinamen wie `Plan.pdf` zählen nicht. |
| 2A | Sichtbare Adresse und Ziel haben verschiedene Hauptdomains? | Immer verdächtig, z. B. `musikhaus.example` → `https://kasse.test`. |
| 3B | Beide Hauptdomains sind gleich, aber unbekannt? | „nicht beurteilbar“ |
| 4A | Der Text enthält keine Adresse? | Nur das Ziel prüfen: Lookalike ist verdächtig, bekannt ist harmlos, unbekannt ist „nicht beurteilbar“. |
| 5A | Der Text nennt nur den bekannten Namen, das Ziel gehört nicht dazu? | Der Name wird nicht beachtet, es gilt 4A. |
| 6B | Welche technischen Tricks sind immer verdächtig? | Eine Zahlenadresse statt einer Domain und ein `@` vor der Domain. |
| 7A | Womit wird gemessen? | Mit einer Liste, die Claude Code erst nach der Messung sieht. Genau einmal messen, keine Verbesserungsrunde. Bis zur Messung liegt sie als `privat/links.csv`, danach kommt sie unverändert nach `data/links.csv`. |

**Von der Domain-Prüfung übernommen:** Es gelten dieselbe Domain-Regel und dieselben 32 bekannten Domains. Verglichen wird die Hauptdomain, Subdomains und alles nach dem Schrägstrich sind egal. Ist das Ziel ein Lookalike, ist der Link verdächtig. Berichtet werden dieselben Zahlen, gesucht wird „verdächtig“. Kein Link wird geöffnet, und die Regel bekommt nie das Label. Ein Ziel ohne Webadresse, z. B. `mailto:`, ist „nicht beurteilbar“.

**Mein Grund zu 2:**

> Wenn mir im Text eine andere Hauptdomain angezeigt wird als die, zu der der Link tatsächlich führt, finde ich das grundsätzlich verdächtig. Dafür nehme ich auch einzelne Fehlalarme bei Newslettern in Kauf.

**Mein Grund zu 5:**

> Einige bekannte Domainnamen wie „mit“ oder „home“ kommen auch im normalen Sprachgebrauch vor. Deshalb möchte ich vermeiden, dass die Regel darin fälschlicherweise einen Hinweis auf eine bestimmte Website erkennt.

**Meine Vermutung** (aufgeschrieben am 30.12.2026, vor Code und Messung):

> Ich vermute, dass die Regel Links mit unterschiedlichen sichtbaren und tatsächlichen Hauptdomains besonders zuverlässig erkennt. Schwieriger wird es bei Links, bei denen nur ein Firmenname oder „Hier klicken“ steht. Die meisten Fehlalarme erwarte ich bei Newslettern, die ihre Links über andere Anbieter weiterleiten.

**Schon vor der Messung bekannt (Hinweise von Claude Code):**
- **Folge von 2A:** Leitet ein Newsletter eine sichtbare Adresse harmlos über einen Versanddienst um, wird das ein Fehlalarm.
- **Folge von 5A:** Steht im Text nur der bekannte Name und führt der Link zu einer unbekannten Domain, enthält sich die Regel. Ist der Link eine Täuschung, wird er also übersehen.
- **Zur Vermutung:** Beides steht durch die Entscheidungen schon weitgehend fest. Die Messung zeigt hier vor allem, ob die Regel sie richtig umsetzt.

**Aufteilung der Testliste** (Vorschlag von Claude Code, 30 Paare):

| Verdächtig (15) | Anzahl | Harmlos (15) | Anzahl |
|---|---|---|---|
| Text ist eine Adresse, Ziel ist eine andere | 4 | Adresse und Ziel gleich, bekannt | 3 |
| Adresse mitten im Satz, anderes Ziel | 2 | gleiche bekannte Hauptdomain, andere Subdomain oder Unterseite | 3 |
| Text ohne Adresse, Ziel ist ein Nachbau | 3 | Text ohne Adresse, bekanntes Ziel | 3 |
| Text und Ziel zeigen denselben Nachbau | 2 | Adresse und Ziel gleich, unbekannt | 2 |
| nur der bekannte Name im Text, fremdes Ziel | 2 | Text ohne Adresse, unbekanntes Ziel | 2 |
| Zahlenadresse oder `@` | 2 | andere Adresse, aber harmloser Versanddienst | 2 |

## 2026-12-30 – Links: Testliste festgehalten

Am 30.12.2026 um 17:21 Uhr habe ich die Linkliste geprüft und ihre Prüfsumme festgehalten. Die Liste stand fest, bevor es Regel-Code gab.

| Angabe | Wert |
|---|---|
| Datei (nicht öffentlich) | `privat/links.csv` |
| SHA-256 | `8ae0e5ecdaf36ace126ed31784099b9db8548951b2726026fd5de8cc9dd3c8df` |
| Einträge | 30, davon 15 verdächtig und 15 harmlos |
| Prüfung mit `src/linkliste.py` | keine Formatfehler, nichts doppelt |
| Dauer | ca. 20 Minuten |

- Ich habe alle 30 Paare selbst ausgedacht, ohne KI. Claude Code hat sie nicht gesehen.
- Die Aufteilung nach Arten war ein Vorschlag von Claude Code (Tabelle im Eintrag davor). Beispiele zu jeder Art kamen von Claude (Projekt-Chat). Das Prüfprogramm zählt nur die Labels, nicht die Arten.
- Die Liste wird nicht mehr geändert. Claude Code öffnet sie erst, wenn der Regel-Code feststeht und gemessen ist.
- **Grenze:** Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.

## 2026-12-30 – Links: Regel geschrieben, noch nicht gemessen

**Regel:** `src/links.py`, geschrieben von Claude Code nach meinen Entscheidungen 1B bis 6B, nachdem die Prüfsumme der Testliste veröffentlicht war (Commit `42d26d6`). Die Domain-Regel `src/domains.py` wird unverändert benutzt. Die Tests enthalten nur erfundene Links.

**Ablauf für einen Link:**
1. Ist das Ziel keine Webadresse, z. B. `mailto:`: „nicht beurteilbar“.
2. Steht im Ziel ein `@` vor der Domain oder eine Zahlenadresse: „verdächtig“ (6B).
3. Die erste Adresse im sichtbaren Text suchen (1B). Hat sie eine andere Hauptdomain als das Ziel: „verdächtig“ (2A).
4. Sonst entscheidet die Domain-Regel über das Ziel: Lookalike ist „verdächtig“, bekannt ist „harmlos“, unbekannt ist „nicht beurteilbar“ (3B, 4A). Ein bekannter Name ohne Adresse im Text wird nicht beachtet (5A).

**Von Claude Code bei der Umsetzung festgelegt,** weil es in den Entscheidungen offen war:

| Nr. | Punkt | Umsetzung |
|---|---|---|
| a | Was ist eine Adresse im Text? | Wörter mit Punkt und einer Endung aus mindestens zwei Buchstaben. `https://` und `www.` dürfen fehlen. Ob es die Endung wirklich gibt, wird nicht geprüft. |
| b | Was ist ein Dateiname? | Alles mit einer von 35 Dateiendungen wie `pdf`, `docx` oder `zip`. Mit `https://` oder `www.` davor zählt es trotzdem als Adresse. |
| c | Mailadressen im Text | Sie zählen nicht als Adresse. Das gilt auch für sichtbare Adressen mit `@` vor der Domain. |
| d | Zahlenadressen im Text | Sie zählen nicht als Adresse. 6B gilt nur für das Ziel. |
| e | Reihenfolge | Erst „keine Webadresse“, dann 6B, dann 2A, dann die Domain-Regel. 6B gilt deshalb auch bei einer bekannten Domain. |
| f | Was ist eine Zahlenadresse? | Nur Ziffern und Punkte, auch ohne Punkte, und Adressen mit Doppelpunkten (IPv6). |
| g | Ziel ohne gültige Domain, aber mit sichtbarer Adresse | „verdächtig“ nach 2A, weil die Hauptdomains nicht gleich sind. |

**Schon vor der Messung bekannte Grenzen:**
- Fehlt nach einem Punkt das Leerzeichen („Danke.Hier klicken“) oder steht eine Abkürzung wie „z.Hd.“ im Text, hält die Regel das für eine Adresse. Das kann ein Fehlalarm werden.
- Dieselbe Domain einmal mit Umlaut und einmal in der technischen Schreibweise (`xn--…`) gilt als verschieden.
- Zahlenadressen in anderer Schreibweise, z. B. `0x…`, werden nicht erkannt.
- Alle Grenzen der Domain-Regel gelten auch hier.

**Messprogramm:** `src/linkmessung.py` misst erst, wenn Regel, Messprogramm, Domain-Regel und die Liste der bekannten Domains genau so auf GitHub stehen und die Prüfsumme der Testliste stimmt. Es misst nur einmal und speichert die Ausgabe in `privat/`. Eine Verbesserungsrunde gibt es nicht (7A).

**Abweichung:** Ein Kontrollskript von Claude Code hat `privat/links.csv` am 30.12. schon vor dem Regel-Code eingelesen. Es hat nur eine Zahl ausgegeben, keinen Inhalt. Einzelheiten stehen in `AI_USAGE.md`.

## 2026-12-30 – Links: Ergebnis, Veröffentlichung der Liste und Vergleich mit meiner Vermutung

Am 30.12.2026 um 17:45 Uhr genau einmal gemessen, nach der Veröffentlichung von `b12c5be`. Die Prüfsumme stimmte. Ergebnisse je Art und alle Einzelergebnisse stehen in `results/links_messung.md`. **Die Regel ändert sich nicht mehr.**

| Links | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 (15 verdächtig, 15 harmlos) | 13 | 2 | 2 | 9 | 0,87 | 0,87 | **0,87** | 6 | 0,80 |

**Festlegungen a bis g:** Mit den sieben Einzelheiten, die Claude Code bei der Umsetzung festgelegt hat (Eintrag davor), war ich vor der Messung einverstanden. Die dort genannten Grenzen sind bekannte Grenzen der Regel.

**Veröffentlichung:** Die Testliste steht nach der Messung unverändert in `data/links.csv`, wie in 7A festgelegt.

> Mein Grund: Ich möchte, dass die Jury auch bei diesem Versuch meine Ergebnisse nachvollziehen und anhand der vorher veröffentlichten Prüfsumme überprüfen kann, ob die Testliste unverändert geblieben ist.

- **SHA-256:** `8ae0e5ecdaf36ace126ed31784099b9db8548951b2726026fd5de8cc9dd3c8df`, derselbe Wert wie vor dem Regel-Code.
- **Zeilenenden:** Git wandelt sie bei dieser Datei nicht um (`-text` in `.gitattributes`), sonst würde die Prüfsumme nicht mehr stimmen.

**Vergleich mit meiner Vermutung** (Eintrag „Links: Entscheidungen vor Code und Messung“):

| Satz | Vermutung | Ergebnis | Eingetroffen? |
|---|---|---|---|
| 1 | Links mit unterschiedlichen sichtbaren und tatsächlichen Hauptdomains erkennt die Regel besonders zuverlässig. | 6 von 6 verdächtigen erkannt. Nachbauten (5 von 5) und technische Tricks (2 von 2) wurden aber auch alle erkannt. | **ja**, aber nicht besser als bei diesen anderen Arten |
| 2a | Schwieriger wird es bei Links, bei denen nur ein Firmenname im Text steht … | 0 von 2 erkannt, beide Male hat sich die Regel enthalten. | **ja** |
| 2b | … oder „Hier klicken“. | Verdächtige Links mit einem Text ohne Adresse und ohne Firmennamen: 5 von 5 erkannt (3 Nachbauten, 2 technische Tricks). Harmlose: 3 von 5 richtig, 2 Enthaltungen bei unbekanntem Ziel. | **teilweise**: nichts übersehen, aber zwei Enthaltungen |
| 3 | Die meisten Fehlalarme gibt es bei Newslettern, die ihre Links über andere Anbieter weiterleiten. | Beide Fehlalarme (2 von 2) sind harmlose Weiterleitungen über einen Versanddienst. Andere Fehlalarme gab es nicht. | **ja** |

**Hinweise von Claude Code:**
- **Zu Satz 1, 2a und 3:** Diese Ergebnisse standen durch die Entscheidungen 2A und 5A schon vorher weitgehend fest. Die Messung zeigt vor allem, dass die Regel sie richtig umsetzt.
- **Zu Satz 2b:** Ein verdächtiger Link mit so einem Text und einem ganz unbekannten Ziel kommt in der Liste nicht vor. Die Regel hätte sich dort enthalten (4A).
- **Umfang:** Es sind nur 30 selbst erfundene Links, je Art zwei bis vier. Wie oft solche Links in echten Mails vorkommen, sagt die Liste nicht.

Die weitere Deutung schreibe ich selbst.

## 2026-12-30 – Dateianhänge: Entscheidungen vor Code und Messung

Festgelegt am 30.12.2026, bevor es Regel-Code, eine Testliste oder eine Messung gab. Die Möglichkeiten und Empfehlungen kamen von Claude Code, entschieden habe ich. Alle Dateinamen in den Beispielen sind erfunden.

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1A | Was bedeutet das Label „gefährlich“? | Es zählt nur, was der Name zeigt: Die Datei kann beim Öffnen Programmcode starten oder eine gefälschte Seite zeigen. |
| 2B | Welche Endungen sind gefährlich? | Die 11 vom BSI genannten (`exe`, `scr`, `chm`, `bat`, `com`, `msi`, `jar`, `cmd`, `hta`, `pif`, `scf`) und 15 aus der Sperrliste von Outlook (`js`, `jse`, `vbs`, `vbe`, `wsf`, `wsh`, `ps1`, `lnk`, `reg`, `cpl`, `url`, `iso`, `img`, `vhd`, `vhdx`). |
| 3B | Office-Dateien, die Makros enthalten können? | `docm`, `xlsm` und `pptm` sind gefährlich, die alten Formate `doc`, `xls` und `ppt` sind „nicht beurteilbar“. |
| 4A | HTML-Dateien? | `html` und `htm` sind gefährlich, weil sie eine falsche Login-Seite zeigen können. |
| 5B | Archive und doppelte Endungen? | Es zählt die letzte Endung. Archive (`zip`, `rar`, `7z`) sind „nicht beurteilbar“, außer direkt davor steht eine gefährliche Endung, z. B. `Chorplan.exe.zip`: gefährlich. |
| 6B | Tricks im Namen? | Leerzeichen und Punkte am Ende werden entfernt. Das unsichtbare Zeichen, das die Schreibrichtung umdreht, ist immer gefährlich. |
| 7A | Wann ist eine Datei harmlos? | Nur mit einer Endung aus dieser Liste: `pdf`, `docx`, `xlsx`, `pptx`, `odt`, `ods`, `odp`, `txt`, `csv`, `jpg`, `jpeg`, `png`, `gif`, `mp3`, `mp4`. Alles andere ist „nicht beurteilbar“. |
| 8A | VirusTotal? | Weglassen, kommt in den Ausblick. |

**Von Domains und Links übernommen:** Es gibt eine Liste, die Claude Code erst nach der Messung sieht. Ihre Prüfsumme wird vor dem Regel-Code veröffentlicht. Gemessen wird genau einmal, ohne Verbesserungsrunde. Bis dahin liegt sie als `privat/dateinamen.csv`, danach kommt sie unverändert nach `data/dateinamen.csv`. Berichtet werden dieselben Zahlen, gesucht wird „gefährlich“. Groß- und Kleinschreibung ist egal, die Regel bekommt nie das Label und nennt immer einen Grund. Geprüft wird nur der Name, keine Datei wird geöffnet.

**Änderung am Plan vom 30.11.2026:** Dort war für Stufe 3 zusätzlich eine Hash-Abfrage bei VirusTotal als Referenz vorgesehen. Sie entfällt vor der Abgabe und kommt in den Ausblick.

**Mein Grund zu 3:**

> Bei älteren Office-Dateien wie .xls kann ich allein anhand der Endung nicht erkennen, ob sie Makros enthalten. Deshalb finde ich „nicht beurteilbar“ hier am sinnvollsten.

**Mein Grund zu 8:**

> VirusTotal würde mir bei der Beantwortung meiner Forschungsfrage kaum weiterhelfen. Die verbleibende Zeit möchte ich lieber für die Web-App und die Auswertung nutzen. Die Einbindung von VirusTotal nehme ich als mögliche Erweiterung in den Ausblick auf.

**Meine Vermutung** (aufgeschrieben am 30.12.2026, vor Code und Messung):

> Ich vermute, dass die Regel bekannte gefährliche Dateiendungen und doppelte Endungen besonders zuverlässig erkennt. Schwieriger wird es bei ungewöhnlichen Schreibweisen und unbekannten Dateiendungen. Fehlalarme erwarte ich vor allem bei harmlosen HTML-Dateien oder ungewöhnlich formatierten Dateinamen. Bei älteren Office-Dateien und unbekannten Endungen rechne ich mit den meisten Enthaltungen. Insgesamt erwarte ich einen relativ hohen F1-Wert, weil sowohl meine Labels als auch die Regel hauptsächlich auf dem Dateinamen beruhen.

**Hinweis zur Vermutung (Claude Code):** Nach 1A und 4A bekommen HTML-Dateien immer das Label „gefährlich“. Fehlalarme sind dort also nicht möglich.

**Schon vor der Messung bekannt (Hinweise von Claude Code):**
- **Folge von 1A:** Regel und Label schauen beide auf die Endung. Ein hoher Wert ist deshalb leicht zu erreichen und sagt wenig darüber, wie gut die Regel bei echten Anhängen wäre.
- **Folge von 2B und 7A:** Gefährliche Endungen, die nicht auf der Liste der Regel stehen, werden sicher übersehen. Zwei davon sind in der Testliste vorgesehen.
- **Zu 3B und 4A:** Makro-Endungen und HTML stehen in keiner der beiden Listen aus 2B. Diese Einstufungen sind eigene Entscheidungen.

**Aufteilung der Testliste** (Vorschlag von Claude Code, 30 Einträge):

| Gefährlich (15) | Anzahl | Harmlos (15) | Anzahl |
|---|---|---|---|
| einfache gefährliche Endung | 4 | normales Dokument | 4 |
| Doppel-Endung, die letzte ist gefährlich | 3 | Bild oder Ton | 2 |
| Verknüpfung oder Datenträger-Abbild (`lnk`, `iso`) | 2 | mehrere Punkte, z. B. Datum oder Version | 3 |
| Makro-Datei | 2 | harmlose Doppel-Endung | 2 |
| HTML-Datei | 1 | Wort wie „exe“ oder „Setup“ nur im Namen | 2 |
| gefährliche Endung im Archivnamen | 1 | normales Archiv | 1 |
| seltene Endung aus der Outlook-Liste, die nicht in der Regel steht | 2 | unbekannte Endung | 1 |

**Quellen für 2B** (abgerufen am 30.12.2026):
- BSI, Empfehlungen zu Emotet: https://www.bsi.bund.de/DE/Themen/Unternehmen-und-Organisationen/Cyber-Sicherheitslage/Analysen-und-Prognosen/Ransomware-Angriffe/Emotet/emotet_node.html
- Microsoft, gesperrte Anhänge in Outlook: https://support.microsoft.com/en-us/office/blocked-attachments-in-outlook-434752e1-02d3-4e90-9124-8b81e49a8519

## 2026-12-31 – Dateianhänge: Testliste festgehalten

Am 31.12.2026 habe ich die Testliste geprüft und ihre Prüfsumme festgehalten. Die Liste stand fest, bevor es Regel-Code gab.

| Angabe | Wert |
|---|---|
| Datei (nicht öffentlich) | `privat/dateinamen.csv` |
| SHA-256 | `0e47e272faec93e68a953d915732aa58a72410650266a9b1a0977fe01a563a51` |
| Einträge | 30, davon 15 gefährlich und 15 harmlos |
| Prüfung mit `src/dateiliste.py` | keine Formatfehler, nichts doppelt |
| Dauer | ca. 20 Minuten |

**Alte Office-Dateien wie `.xls`:** Ich habe sie in der Testliste weggelassen.

> Mein Grund: Bei alten Office-Dateien lässt sich anhand der Endung allein nicht erkennen, ob sie Makros enthalten. Da meine Testliste nur die Labels „gefährlich“ und „harmlos“ enthält, habe ich sie weggelassen. Diese Einschränkung erwähne ich in meiner Arbeit.

- **Folge:** Den Teil meiner Vermutung zu älteren Office-Dateien kann diese Messung nicht prüfen. Der Text der Vermutung bleibt unverändert. In der Regel bleiben diese Dateien „nicht beurteilbar“ (3B).
- Die Namen und Labels sind von mir. Claude Code hat sie nicht gesehen.
- Die Aufteilung nach Arten war ein Vorschlag von Claude Code (Tabelle im Eintrag davor). Claude (Projekt-Chat) hat sie mit erfundenen Beispielen erklärt und auf die fehlenden `.xls`-Dateien hingewiesen. Das Prüfprogramm zählt nur die Labels, nicht die Arten.
- Die Liste wird nicht mehr geändert. Claude Code öffnet sie erst, wenn der Regel-Code feststeht und ich gemessen habe, auch nicht mit Skripten.
- **Grenze:** Die Mischung der Arten beeinflusst Precision und Recall. Die Werte gelten nur für diese Liste.

## 2026-12-31 – Dateianhänge: Regel geschrieben, noch nicht gemessen

**Regel:** `src/files.py`, geschrieben von Claude Code nach meinen Entscheidungen 1A bis 8A, nachdem die Prüfsumme der Testliste in einem eigenen Commit festgehalten war (`58648f4`). Die Tests enthalten nur erfundene Namen.

**Ablauf für einen Dateinamen:**
1. Enthält er das unsichtbare Zeichen, das die Schreibrichtung umdreht: „gefährlich“ (6B).
2. Leerzeichen und Punkte am Ende entfernen, alles klein schreiben (6B).
3. Die letzte Endung bestimmen (5B). Gibt es keine: „nicht beurteilbar“.
4. Steht sie auf der Liste der gefährlichen Endungen: „gefährlich“ (2B, 3B, 4A).
5. Ist es ein Archiv: „gefährlich“, wenn direkt davor eine gefährliche Endung steht, sonst „nicht beurteilbar“ (5B).
6. Ist es ein altes Office-Format: „nicht beurteilbar“ (3B).
7. Steht sie auf der Liste der harmlosen Endungen: „harmlos“, sonst „nicht beurteilbar“ (7A).

**Von Claude Code bei der Umsetzung festgelegt,** weil es in den Entscheidungen offen war:

| Nr. | Punkt | Umsetzung | Beispiel |
|---|---|---|---|
| a | Welches unsichtbare Zeichen? | Nur das Zeichen U+202E. Andere unsichtbare Zeichen werden nicht beachtet. | `Chorplan[U+202E]fdp.exe`: gefährlich |
| b | Leerzeichen an anderen Stellen | Vor dem letzten Punkt stören sie nicht. Direkt nach dem letzten Punkt gehören sie zur Endung, die ist dann unbekannt. | `Chorplan. exe`: nicht beurteilbar |
| c | Welche gefährlichen Endungen zählen vor einem Archiv? | Alle, auch Makro-Dateien und HTML. | `Kassenbuch.xlsm.zip`: gefährlich |
| d | Archiv in einem Archiv | Es zählt nur der Teil direkt vor der letzten Endung. | `Chorplan.exe.zip.7z`: nicht beurteilbar |
| e | Gar keine Endung | „nicht beurteilbar“ | `Chorplan`: nicht beurteilbar |
| f | Nur ein Wort vor dem Archiv | Es gilt als Name, nicht als Endung. | `exe.zip`: nicht beurteilbar |
| g | Doppel-Endung im Grund | Der Hinweis erscheint nur, wenn davor eine harmlose Endung steht. Das Ergebnis ändert er nicht. | `Notenblatt.pdf.exe`: „sieht aus wie .pdf, ist aber .exe“ |

**Schon vor der Messung bekannte Grenzen:**
- Gefährliche Endungen, die nicht auf der Liste stehen, werden nicht erkannt (2B). Das gilt auch für weitere Makro-Formate.
- „harmlos“ heißt nur, dass die Endung auf der Liste harmloser Endungen steht. Auch eine PDF-Datei kann einen gefährlichen Link enthalten.
- Die Regel sieht nur den Namen. Ob der Inhalt dazu passt, prüft sie nicht.

**Messprogramm:** `src/dateimessung.py` misst erst, wenn Regel, Messprogramm und Einlesen genau so auf GitHub stehen und die Prüfsumme der Testliste stimmt. Es misst nur einmal und speichert die Ausgabe in `privat/`.

**Abweichung:** Festgelegt war, dass die Prüfsumme vor dem Regel-Code veröffentlicht wird. Diesmal wurde sie vorher nur lokal committet. Als der Regel-Code geschrieben wurde, stand sie noch nicht auf GitHub. Vor der Messung ist sie veröffentlicht, das prüft das Messprogramm über seine eigene Datei mit.

## 2026-12-31 – Dateianhänge: Ergebnis, Veröffentlichung der Liste und Vergleich mit meiner Vermutung

Am 31.12.2026 um 18:02 Uhr genau einmal gemessen, nach der Veröffentlichung von `d6afd9b`. Die Prüfsumme stimmte. Ergebnisse je Art, alle Einzelergebnisse und die bekannten Grenzen stehen in `results/dateinamen_messung.md`. **Die Regel ändert sich nicht mehr.**

| Dateinamen | TP | FP | FN | TN | Precision | Recall | F1 | Enthaltungen | Abdeckung |
|---|---|---|---|---|---|---|---|---|---|
| 30 (15 gefährlich, 15 harmlos) | 13 | 0 | 2 | 13 | 1,00 | 0,87 | **0,93** | 4 | 0,87 |

**Festlegungen a bis g:** Mit den sieben Einzelheiten, die Claude Code bei der Umsetzung festgelegt hat (Eintrag davor), war ich vor der Messung einverstanden.

**Veröffentlichung:** Die Testliste steht nach der Messung unverändert in `data/dateinamen.csv`.

> Mein Grund: Alle Dateinamen sind frei erfunden und enthalten keine persönlichen Daten. Durch die Veröffentlichung kann die Jury meine Ergebnisse nachvollziehen und anhand der vorher veröffentlichten Prüfsumme überprüfen, ob die Liste unverändert geblieben ist.

- **SHA-256:** `0e47e272faec93e68a953d915732aa58a72410650266a9b1a0977fe01a563a51`, derselbe Wert wie vor dem Regel-Code.
- **Zeilenenden:** Git wandelt sie bei dieser Datei nicht um (`-text` in `.gitattributes`), sonst würde die Prüfsumme nicht mehr stimmen.

**Vergleich mit meiner Vermutung** (Eintrag „Dateianhänge: Entscheidungen vor Code und Messung“):

| Satz | Vermutung | Ergebnis | Eingetroffen? |
|---|---|---|---|
| 1 | Bekannte gefährliche Endungen und doppelte Endungen erkennt die Regel besonders zuverlässig. | Einzelne bekannte Endungen: 9 von 9. Doppel-Endungen: 3 von 3. Gefährliche Endung vor einem Archiv: 1 von 1. | **ja** |
| 2a | Schwieriger wird es bei ungewöhnlichen Schreibweisen … | Keine in der Liste. | **nicht prüfbar** |
| 2b | … und unbekannten Dateiendungen. | Gefährliche: 0 von 2 erkannt (`.msc`, `.msp`). Die harmlose (`.kra`) ist eine Enthaltung. | **ja** |
| 3a | Fehlalarme gibt es vor allem bei harmlosen HTML-Dateien … | Die einzige HTML-Datei hat das Label „gefährlich“. Nach 1A und 4A ist das immer so. | **nicht prüfbar** |
| 3b | … oder ungewöhnlich formatierten Dateinamen. | Am nächsten kommen dem Namen mit mehreren Punkten, harmlosen Doppel-Endungen und „exe“ oder „Setup“ im Namen: 7 von 7 richtig, kein Fehlalarm. | **nein**, soweit die Liste das prüft |
| 4a | Die meisten Enthaltungen gibt es bei älteren Office-Dateien … | Keine in der Liste. | **nicht prüfbar** |
| 4b | … und unbekannten Endungen. | 3 von 4 Enthaltungen sind unbekannte Endungen, die vierte ist ein Archiv. | **ja** |
| 5 | Der F1-Wert ist insgesamt relativ hoch, weil Labels und Regel hauptsächlich auf dem Dateinamen beruhen. | F1 0,93. Was „relativ hoch“ heißt, war vorher nicht festgelegt. Die Begründung wurde nicht gemessen. | **ja** |

**Das kann die Liste nicht prüfen:** alte Office-Dateien, Fehlalarme bei HTML-Dateien und ungewöhnliche Schreibweisen (mehrere Leerzeichen, Punkte am Ende, großgeschriebene Endungen, unsichtbare Zeichen).

**Hinweise von Claude Code:**
- **Zu Satz 1 und 2b:** Diese Ergebnisse standen durch die Entscheidungen 2B und 7A schon vorher weitgehend fest. Die Messung zeigt vor allem, dass die Regel sie richtig umsetzt.
- **Zu Satz 3:** Fehlalarme waren kaum möglich, weil die Regel nur Endungen meldet, die auch nach der Label-Definition 1A gefährlich sind. Die Precision von 1,00 sagt deshalb wenig aus.
- **Umfang:** Es sind nur 30 selbst erfundene Namen, und Regel und Label schauen beide auf die Endung.

Die weitere Deutung schreibe ich selbst.

## 2026-12-31 – E-Mail-Dateien: Entscheidungen vor dem Code

Festgelegt am 31.12.2026, bevor es Programmcode für Stufe 4 gab. Die Möglichkeiten und Empfehlungen kamen von Claude Code, entschieden habe ich.

**Stufe 4 ist ein Einleseprogramm und kein Versuch.** Deshalb gibt es keine Precision, keinen Recall und keinen F1-Wert.

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1B | Welcher Text wird geprüft, wenn eine Mail ihn schlicht und als HTML enthält? | Der HTML-Text. Ohne HTML der schlichte Text. |
| 2A | Was passiert mit dem Namen in der Anrede? | Der Name des Empfängers wird beim Start angegeben und durch `[NAME]` ersetzt. Ohne Angabe ist „Unpersönliche Anrede“ immer „nicht beurteilbar“. |
| 3B | Zählen Adressen im schlichten Text als Links? | Ja, wenn sie mit `http://` oder `https://` beginnen und die Mail kein HTML hat. |
| 4B | Wird der Absender geprüft? | Ja, die Domain der Absenderadresse geht an die unveränderte Domain-Regel. |
| 5A | Gibt es ein Gesamturteil? | Nein, nur jedes einzelne Ergebnis mit Beleg oder Grund. Das gilt auch für die Web-App. |
| 6A | Bekommt das Sprachmodell die Mail? | Nein, es laufen nur die Regeln. Nichts verlässt den Rechner. |
| 7A | Wer schreibt die Beispiel-Mails? | Ich schreibe die Inhalte und vorher die erwarteten Ergebnisse, Claude Code verpackt sie als `.eml`. |

**Mein Grund zu 4:**

> Die Überprüfung der Absender-Domain war bereits Teil meiner ursprünglichen Projektidee. Ich möchte herausfinden, ob sich damit zusätzliche Auffälligkeiten erkennen lassen. Dabei ist mir bewusst, dass eine echte Domain allein keine Garantie für eine vertrauenswürdige Mail ist.

**Mein Grund zu 5:**

> Ich habe untersucht, wie zuverlässig einzelne Warnsignale erkannt werden. Für ein Gesamturteil müsste ich zusätzlich festlegen und überprüfen, wie stark die einzelnen Signale gewichtet werden. Deshalb möchte ich dem Nutzer die einzelnen Ergebnisse mit Begründungen zeigen und ihm die endgültige Einschätzung selbst überlassen.

**Schon vorher festgelegt und übernommen:**
- Ausgelesen werden außerdem Betreff, Links und Anhang-Namen (Plan vom 30.11.). Alle Regeln bleiben unverändert.
- HTML wird nie angezeigt oder ausgeführt, nichts wird aus dem Internet geladen, kein Link und kein Anhang wird geöffnet. Echte `.eml`-Dateien liegen nur in `data/raw/`.
- Wie im Codebuch werden Webadressen im Text zu `[LINK]`, E-Mail-Adressen zu `[EMAIL]` und ein fehlender Betreff zu `[nicht sichtbar]`. Die Textregeln sind für solche Texte geschrieben. In einem Versuch von Claude Code mit erfundenen Sätzen wurde eine Login-Aufforderung mit `https://…` im Satz nicht erkannt, mit `[LINK]` schon.

**Kleine Punkte** (Vorschlag von Claude Code, ich bin einverstanden):
- Eingebettete Bilder und weitergeleitete Mails erscheinen nur mit ihrem Namen in der Anhangliste.
- Zu große oder kaputte Dateien werden ganz abgelehnt.

**Bekannte Grenze, versteckter HTML-Text:** Eine Mail kann im HTML Text enthalten, den man beim Lesen nicht sieht, z. B. weiße Schrift auf weißem Grund. Das Programm erkennt das nicht und prüft diesen Text mit. Es kann also ein Warnsignal mit einer Stelle belegen, die der Empfänger gar nicht sieht. Umgekehrt kann versteckter Text ein Ergebnis verändern, ohne dass es auffällt.

**So wird gezeigt, dass es funktioniert:** mit vier erfundenen Mails in `data/eml_beispiele/`. Die Vorlage `vorlage.txt` fülle ich vor dem Code aus. Verglichen wird getrennt (Vorschlag von Claude Code):
- **Auslesen:** Bei Mail 1 bis 3 je fünf Angaben (Absender, Betreff, Text, Links, Anhang-Namen), bei Mail 4 die Ablehnung. Das sind 16 Angaben, berichtet wird „x von 16 richtig ausgelesen“.
- **Regeln:** Meine Erwartungen stehen neben den Ergebnissen. Weicht ein Ergebnis ab, wird es genannt. Die Regeln werden deshalb nicht geändert.

## 2026-12-31 – E-Mail-Dateien: Programm geschrieben und mit vier Beispiel-Mails gezeigt

**Reihenfolge:** Meine Mails und Erwartungen standen vor dem Programmcode fest (Commit `0c55510`). Danach hat Claude Code die Programme geschrieben: `src/eml_reader.py` liest ein, `src/mail_pruefen.py` ruft die unveränderten Regeln auf. Dazu kommt `src/eml_vergleich.py`, das die Beispiel-Mails verpackt und vergleicht.

**So wird gezählt:** Mit dem Vorschlag aus dem Eintrag davor bin ich einverstanden: 16 ausgelesene Angaben, die Erwartungen an die Regeln getrennt. Abweichungen werden genannt, Regeln deshalb nicht geändert.

**Ergebnis:** 16 von 16 Angaben richtig gelesen, 27 von 27 Erwartungen an die Regeln eingetroffen. Beim ersten Lauf waren es nur 25 von 27, weil Claude Code die Absender falsch verpackt hatte. Alles dazu steht in `results/eml_beispiele.md`. **Stufe 4 ist kein Versuch,** deshalb gibt es keine Precision, keinen Recall und keinen F1-Wert.

**Von Claude Code bei der Umsetzung festgelegt,** weil es in den Entscheidungen offen war:

| Nr. | Punkt | Umsetzung |
|---|---|---|
| a | Mehrere HTML-Teile, HTML ohne Text | Alle HTML-Texte werden aneinandergehängt. Enthält das HTML gar keinen Text, zählt der schlichte Text. |
| b | Was ist der Absender? | Nur die Mailadresse, nicht der Anzeigename davor. Ohne `@` gibt es keinen Absender: „nicht beurteilbar“. |
| c | Textteil mit Dateinamen | Er gilt als Anhang und wird nicht als Text gelesen. |
| d | Wann ist eine Datei kaputt? | Wenn der Aufbau Fehler hat, auch wenn nur das Ende fehlt, oder wenn es keine Kopfzeilen gibt. |
| e | Grenzen | 10 Megabyte, 1 Million Zeichen HTML, 500 Teile, 5 Sekunden Lesezeit |
| f | Adressen im schlichten Text | Sie enden beim nächsten Leerzeichen, Satzzeichen am Ende gehören nicht dazu. `www.` ohne `https://` ist kein Link. |
| g | Name des Empfängers | Ganzer Name und jeder Namensteil, nur ganze Wörter, Groß- und Kleinschreibung muss stimmen. |
| h | `[LINK]` für Adressen ohne `https://` | Nicht bei Dateinamen und nicht, wenn nur ein Leerzeichen fehlt („gesperrt.Bitte“). |
| i | Anhang ohne Namen | Er heißt „[ohne Namen]“ und ist „nicht beurteilbar“. |

**Bekannte Grenzen:** Versteckter HTML-Text wird mitgeprüft (Eintrag davor). Text in Bildern wird nicht gelesen. Ein Satz in Mail 2 ist einem Beispiel aus dem Codebuch sehr ähnlich. Die vollständige Liste steht in `results/eml_beispiele.md`.

## 2027-01-01 – Web-App: Entscheidungen vor dem Code

Festgelegt am 01.01.2027, bevor es in diesem Repo Programmcode für Stufe 5 gab. Die Möglichkeiten und Empfehlungen kamen von Claude Code, entschieden habe ich.

**Auch Stufe 5 ist kein Versuch.** Die App zeigt, was die fertigen Regeln melden. Deshalb gibt es keine Precision, keinen Recall und keinen F1-Wert für die App.

| Nr. | Frage | Entscheidung |
|---|---|---|
| 1A | Womit wird die App gebaut? | Mit Flask, einem kleinen Python-Paket für Webseiten. |
| 2A | Welcher Text wird mit Markierungen gezeigt? | Der geprüfte Text mit Platzhaltern, also genau das, was die Regeln sehen. |
| 3A | Welche Beispiele gibt es? | Meine vier Beispiel-Mails aus Stufe 4 als Knöpfe. |
| 4A | Kommt das Sprachmodell in der App vor? | Nur mein gemessenes Ergebnis als kurze Tabelle. Es wird nichts abgefragt. |
| 5B | Welche Felder hat das Textformular? | Betreff, Text, Name des Empfängers und freiwillig die Absenderadresse. |
| 6A | Welche Farben haben die Ergebnisse? | Auffälliges orange, alles andere neutral. Kein Grün, weil das nach „sicher“ aussähe. |

Aus Stufe 4 gelten weiter: **kein Gesamturteil** (dort 5A) und **Mails gehen nie ans Sprachmodell** (dort 6A).

**Mein Grund zu 1:**

> Da ich mein bisheriges Projekt in Python geschrieben habe, möchte ich dabei bleiben. Flask ist für meinen Zweck ausreichend und ich kann den Aufbau der Web-App später auch der Jury verständlich erklären.

**Mein Grund zu 4:**

> Ich möchte die Ergebnisse meines Versuchs zeigen, ohne bei jeder neuen Nachricht Kosten zu verursachen oder persönliche Daten an einen externen Anbieter zu senden.

**Mein Text für die Startseite, wörtlich:**

> Diese App erkennt mögliche Warnsignale für Phishing und zeigt dir, welche Stellen in einer E-Mail auffällig sind und warum. Auch wenn keine Warnsignale erkannt werden, kann eine E-Mail trotzdem gefährlich sein.

**Tabelle zum Versuch (zu 4):** Die Zahlen kommen aus der gespeicherten Auswertung `results/testmenge.md`: mittlerer F1-Wert Regeln 0,52, Sprachmodell 0,97, 40 echte Nachrichten, sechs Warnsignale. Dort steht „im Mittel besser“, denn bei der unpersönlichen Anrede hatten beide einen F1-Wert von 1,00. Dazu steht, dass die App selbst nur die Regeln benutzt und dass Absender, Links und Anhänge nicht zu diesem Vergleich gehören.

**Sicherheit:**
- Die App ist nur auf diesem Laptop erreichbar (`127.0.0.1`), der Debug-Modus ist aus.
- Hochgeladene Dateien werden nur im Arbeitsspeicher gelesen und nie gespeichert, auch nicht in Protokollen.
- Fremder Text wird immer nur als Text angezeigt, auch in den Markierungen. Links sind nie anklickbar. Die Seite lädt nichts aus dem Internet.

**Kleine Punkte** (Vorschlag von Claude Code, ich bin einverstanden):
- Auf jeder Seite steht, dass Warnsignale übersehen oder falsch gemeldet werden können.
- Die App startet mit einem Doppelklick.
- Eingefügter Text wird wie eine Mail ohne HTML behandelt: Adressen mit `https://` zählen als Links (Stufe 4, 3B).
- Zu lange Eingaben werden mit einer Meldung abgelehnt.

**Umfang:** drei Seiten (Start, Ergebnis, Fehler). Die Prüfung aus Stufe 4 wird unverändert aufgerufen. Regeln und eingefrorene Dateien bleiben unverändert, neuer Code kommt nur in neue Dateien.

**Nachtrag zu Stufe 4:** Mit den Festlegungen a bis i von Claude Code (Eintrag davor) bin ich einverstanden, soweit beschrieben. Aus Punkt b folgt eine Grenze, die auch für die App gilt: **Der Anzeigename des Absenders wird nicht geprüft.** Steht vor einer fremden Adresse ein bekannter Name, fällt das dem Programm nicht auf.

## 2027-01-01 – Web-App: Programm geschrieben

**Reihenfolge:** Die Entscheidungen standen vor dem Programmcode fest (Commit `144ab3e`). Danach hat Claude Code die App geschrieben: `app/server.py` (Programm), `app/templates/` (drei Seiten und ein gemeinsamer Rahmen), `app/static/stil.css` (Aussehen), `app-starten.bat` (Start per Doppelklick). Neues Paket: `flask==3.1.3`.

**Umfang:** `app/server.py` hat 173 Zeilen, davon 131 ohne Leerzeilen und reine Kommentarzeilen. Geplant waren 100 bis 150.

**Geprüft:** Die App wurde einmal wirklich gestartet. Alle drei Seiten wurden im Browser angesehen, danach wurde sie beendet. Die vier Beispiel-Mails zeigen dieselben Ergebnisse wie in Stufe 4. **Stufe 5 ist kein Versuch,** das sagt also nichts über die Zuverlässigkeit.

**Dateien nur im Arbeitsspeicher:** Flask legt hochgeladene Dateien über 500 Kilobyte sonst kurz auf der Festplatte ab. Das ist in der App abgeschaltet und wird getestet.

**Von Claude Code bei der Umsetzung festgelegt,** weil es in den Entscheidungen offen war:

| Nr. | Punkt | Umsetzung |
|---|---|---|
| a | Grenzen | 20.000 Zeichen Text, je 300 Zeichen für Betreff, Name und Absender, 300 Links, Dateien bis 10 Megabyte. Die Zeichengrenzen gelten auch für hochgeladene Mails. |
| b | Was ist Pflicht? | Nur der Nachrichtentext. Ohne Betreff steht dort `[nicht sichtbar]` wie in Stufe 4. |
| c | Absender im Formular | Erlaubt ist nur eine einzelne Mailadresse, ein Name davor wird mit einer Meldung abgelehnt. |
| d | Falsche Dateien | Die Datei muss auf `.eml` enden und sich als E-Mail lesen lassen. |
| e | Welche Stelle wird markiert? | Die erste Stelle mit demselben Wortlaut, zuerst im Betreff. Die Anrede wird nur im Text markiert. |
| f | Unsichtbare Steuerzeichen | Sie werden ausgeschrieben, z. B. als `\u202e`. |
| g | Mail ohne Text | Es steht dabei, dass nur der Betreff geprüft werden konnte. |
| h | Eingefügter Text | Der Abschnitt „Anhänge“ fehlt, weil es keine geben kann. |
| i | Erklärungen auf der Seite | Kurze Sätze dazu, was „echt“, „lookalike“, „harmlos“ und „nicht beurteilbar“ bedeuten und was nicht. „Nicht beurteilbar“ hat einen gestrichelten Rahmen. |
| j | Namen für die Beispiel-Mails | Die Empfängernamen aus der Vorlage sind im Programm eingetragen, damit die Anrede beurteilt werden kann. |
| k | Zwischenspeicher | Der Browser wird angewiesen, keine Seite zu speichern. Nach „Zurück“ kann das Formular deshalb leer sein. |

**Bekannte Grenzen:**
- Die Markierung kann an der falschen Stelle stehen, wenn derselbe Wortlaut schon vorher vorkommt. Die Regeln geben nur den Wortlaut weiter, nicht die Stelle.
- Sehr lange Zeichenfolgen ohne Leerzeichen brauchen lange: 20.000 gleiche Buchstaben am Stück etwa elf Sekunden. Ein normaler Text mit 20.000 Zeichen braucht weniger als eine Sekunde.
- Der Anzeigename des Absenders wird nicht geprüft.
- Alle Grenzen der Regeln und des Einlesens gelten auch hier (`results/eml_beispiele.md`).

## 2027-01-01 – Web-App: selbst ausprobiert, alle fünf Stufen programmiert

**Ausprobiert:** Ich habe die App am 01.01.2027 selbst mit einer Liste aus sechs Punkten ausprobiert. Die Liste und die Erwartungen waren von Claude Code. Alle sechs Punkte waren wie erwartet:

| Nr. | Eingabe | Was ich gesehen habe |
|---|---|---|
| 1 | Mail 1 | nichts auffällig, Absender „echt“, Link und Anhang „harmlos“ |
| 2 | Mail 2 | 6-mal „Auffällig“, drei markierte Stellen im Text |
| 3 | Mail 3 | nur Gewinn auffällig, Absender und Link „nicht beurteilbar“ |
| 4 | Mail 4 | Fehlerseite „Der Aufbau der E-Mail ist beschädigt.“ |
| 5 | eigener Text | Zeitdruck („noch heute“), Absender „lookalike“, Link „verdächtig“ |
| 6 | `README.md` als Datei | Fehlerseite „Bitte wähle eine E-Mail-Datei mit der Endung .eml aus.“ |

Auch das ist kein Versuch. Es zeigt nur, dass die App bei diesen sechs Eingaben so arbeitet wie geplant.

**Festlegungen a bis k** (Eintrag davor): Ich bin mit allen einverstanden. An der App und an den eingefrorenen Regeln wird nichts geändert.

**Die zwei neuen Grenzen mit Beispielen:**
- **Falsche Stelle markiert (zu e):** Kommt ein Wort mehrfach vor, wird möglicherweise die falsche Stelle markiert. Beispiel: Bei „Du musst nicht sofort antworten. Melde dich sofort.“ meldet die Regel Zeitdruck wegen des zweiten „sofort“, markiert wird aber das erste. Das Ergebnis der Regel ändert sich dadurch nicht.
- **Lange Zeichenketten:** Sehr lange Zeichenketten ohne Leerzeichen dauern mehrere Sekunden. Beispiel: 20.000-mal „a“ am Stück dauerte auf meinem Laptop etwa zwölf Sekunden.

**Stand:** Damit sind alle fünf Stufen programmiert. Bei Stufe 3 fehlt die Abfrage bei VirusTotal, sie war schon am 31.12.2026 aus dem Umfang genommen worden (Entscheidung 8A).

**Ausblick,** nicht mehr vor der Abgabe:
- Hash-Abfrage bei VirusTotal
- Web-App auf dem Handy
- andere Mailformate, z. B. `.msg` von Outlook. Bisher liest das Programm nur `.eml`.
