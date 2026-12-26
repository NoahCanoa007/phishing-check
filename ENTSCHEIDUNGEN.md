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