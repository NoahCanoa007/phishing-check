# Warnsignale – Definitionen für das Labeln

Grundlage: Warnsignal-Listen der Verbraucherzentrale. Diese Definitionen gelten für **meine Labels**, für die **Regel-Engine** und für den **Prompt des Sprachmodells** gleichermaßen.

## Allgemeine Regeln

- Beurteilt wird nur **Betreff und Nachrichtentext**, keine Absenderangaben, keine Domains.
- Jedes Warnsignal bekommt pro Nachricht genau einen Wert: **vorhanden**, **nicht vorhanden** oder **nicht beurteilbar**.
- Beispiele in dieser Datei sind **selbst geschrieben** (keine Texte aus dem Phishing-Radar).

## Warnsignale im Textvergleich (Regeln vs. Sprachmodell)

<!-- TODO(human): Für die Warnsignale 2–6 die Felder ausfüllen. -->

### 1. Zeitdruck

- **Definition:** Zeitdruck liegt vor, wenn aus Betreff oder Nachrichtentext hervorgeht, was der Empfänger tun soll und dass er es schnell tun soll. Dafür reicht entweder eine kurze Frist oder eine drängende Formulierung. Beides muss sich auf die geforderte Handlung beziehen.
- **Vorhanden, wenn:** Der Empfänger wird zu einer Handlung aufgefordert und mindestens eines der folgenden Merkmale trifft zu:
  - **Kurze Frist:** Aus dem Text geht hervor, dass für die Handlung höchstens 48 Stunden bleiben (einschließlich), z. B. „innerhalb von 24 Stunden“, „innerhalb von zwei Tagen“, „noch heute“, „bis morgen“.
  - **Drängende Wortwahl (feste Liste):** „sofort“, „umgehend“, „unverzüglich“, „dringend“, „letzte Chance“, „letzte Erinnerung“. Gezählt werden ganze Wörter oder Wortgruppen, auch gebeugte Formen („dringende Bestätigung“, „umgehende Rückmeldung“), unabhängig von Groß- und Kleinschreibung. Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
  - „Letzte Erinnerung“ zählt, wenn damit an eine offene Handlung erinnert wird. Die Formulierung darf im Betreff stehen und die Handlung erst im Nachrichtentext.
- **Nicht vorhanden / Abgrenzung:**
  - „Jetzt“ allein zählt nicht, weil „Jetzt bestätigen“ einfach die Beschriftung einer Schaltfläche sein kann. Bei „Jetzt sofort bestätigen“ zählt „sofort“, bei „Jetzt bestätigen, spätestens bis morgen“ zählt „bis morgen“.
  - Ein festes Datum („zahlbar bis 15.01.“) oder ein Wochentag („bis Freitag“) reicht allein nicht aus, weil sich ohne Bezugsdatum keine kurze Frist ableiten lässt. Das Versanddatum oder das Veröffentlichungsdatum des Radar-Beitrags wird nicht herangezogen.
  - Fristen über 48 Stunden („innerhalb von drei Tagen“) und „übermorgen“ reichen als alleiniger Hinweis nicht aus. „Übermorgen“ kann je nach Uhrzeit über 48 Stunden liegen (Montag 10 Uhr bis Mittwoch 12 Uhr = 50 Stunden).
  - Die Frist muss für den Empfänger gelten. Bei „Wir antworten Ihnen innerhalb von 24 Stunden“ muss der Empfänger nichts tun.
  - Eine Zeitangabe zu einer Wartung oder Lieferung erzeugt für sich genommen keinen Handlungsdruck.
  - „Zeitnah“ allein ist zu unbestimmt.
  - „Dringend empfehlen“ zählt nicht: „Wir empfehlen dringend, Ihr Passwort regelmäßig zu ändern“ beschreibt die Stärke der Empfehlung, keine Eile. Erst ein Zusatz wie „noch heute“ setzt den Empfänger unter Zeitdruck.
  - Eine Verneinung hebt die Eile auf: „Sie müssen nicht sofort antworten“ zählt nicht.
  - „Letzte Erinnerung“ zählt nicht, wenn nur ein früherer Versand beschrieben wird („Unsere letzte Erinnerung haben wir am Montag verschickt“).
  - Eine Drohung ist für Zeitdruck nicht erforderlich. Fordert eine Nachricht zum schnellen Handeln auf und droht eine negative Folge an, können beide Warnsignale vorliegen.
- **Nicht beurteilbar:** wenn eine entscheidende Stelle fehlt oder unlesbar ist, z. B. wenn die Nachricht bei „Bitte antworte innerhalb von …“ abbricht und keinen weiteren Hinweis enthält.
- **Beispiele:**
  - vorhanden: „Bitte schick mir deine Themenwahl bis morgen.“
  - nicht vorhanden: „Die Liste mit den verfügbaren Themen hängt ab morgen im Klassenraum.“
  - nicht vorhanden (Grenzfall): „Bitte schick mir deine Themenwahl zeitnah.“
  - vorhanden (Grenzfall): Betreff „Letzte Erinnerung an die Kurswahl“, Text „Hallo [NAME], bitte gib uns innerhalb von drei Tagen Bescheid, welchen Kurs du belegen möchtest.“ Beleg ist „Letzte Erinnerung“ im Betreff; ohne diesen Betreff wäre das Label „nicht vorhanden“, weil nur die dreitägige Frist übrig bliebe.

### 2. Drohung oder negative Konsequenzen

- **Definition:** Eine Drohung liegt vor, wenn die Nachricht zu einer konkreten Handlung auffordert und aus dem Text hervorgeht, welchen Nachteil der Empfänger in seinem Fall durch diese Handlung verhindern oder rückgängig machen soll. Der Ton darf dabei sachlich sein.
- **Vorhanden, wenn:** Die Nachricht fordert zu einer Handlung auf und stellt sie als Weg dar, einen Nachteil aus der folgenden festen Liste zu verhindern oder zu beheben:
  - Konto wird gesperrt, eingeschränkt oder deaktiviert
  - Konto wird gelöscht oder geschlossen
  - Zugriff geht verloren
  - Gebühren oder Sanktionen
  - rechtliche Folgen, z. B. eine Behördenmeldung oder Kündigung
  - ein Vorgang wird abgebrochen, wenn der Abbruch als Folge angekündigt wird
  - ein Abo endet oder wird ausgesetzt, wenn der weitere Zugang von der geforderten Handlung abhängt
  - Verlust eines Anspruchs, Guthabens oder Vorteils

  Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
  - **Bereits eingetretener Nachteil:** zählt, wenn die Nachricht zu einer Handlung auffordert und diese als Weg darstellt, den Nachteil zu beheben („Ihr Zugang ist gesperrt. Zur Freischaltung bestätigen Sie bitte Ihre Angaben.“). Eine beliebige Aufforderung in derselben Mail reicht dafür nicht.
- **Nicht vorhanden / Abgrenzung:**
  - Reine Statusmeldungen ohne Handlung zur Behebung („Ihre Online-Banking-PIN wurde geändert“, „Ihre Überweisung wurde storniert“).
  - Allgemeine Regeln, die keinen Nachteil für den konkreten Fall ankündigen („Bei Zahlungsverzug fallen Mahngebühren an“).
  - Hinweise, was ohne Handlung gilt, wenn die Handlung nicht eingefordert wird und kein Nachteil aus der Liste genannt ist („Wenn Sie nicht widersprechen, gelten die neuen AGB ab 1. März“).
  - Einschränkungen, die der Empfänger durch sein Verhalten weder verhindern noch aufheben kann, z. B. Wartung („Vom 15. bis 17. Mai ist das Online-Banking eingeschränkt“).
  - Eine Verzögerung allein ist zu schwach („Verzögerungen bei der Bearbeitung“), weil der Vorgang weiterläuft. Kündigt der Text zusätzlich an, dass ein Anspruch verfällt, zählt der Verlust des Anspruchs.
  - Das reguläre Vertragsende eines Abos zählt nicht.
  - Eine Verneinung hebt die Drohung auf („Ihr Konto wird nicht gesperrt“).
  - Eine unbestimmte Folge zählt nicht, weil offen bleibt, welcher Nachteil droht („andernfalls müssen wir weitere Maßnahmen ergreifen“, „Konsequenzen“, „weitere Schritte“).
  - Ein genanntes Risiko durch Dritte ist kein Nachteil aus der Liste („um Ihr Konto vor Missbrauch zu schützen“). Auch „Falls Sie das nicht waren, ändern Sie Ihr Passwort“ beschreibt nur, wann der Empfänger handeln soll, nicht welcher Nachteil ihm sonst droht.
  - Eine Frist allein ist keine Drohung; das ist das Warnsignal Zeitdruck. Beide können gleichzeitig vorliegen.
  - Auch legitime Mails können eine Drohung enthalten: „Bitte zahlen Sie bis 15.01., sonst berechnen wir Ihnen eine Mahngebühr von 5 €“ zählt als vorhanden.
- **Nicht beurteilbar:** wenn eine entscheidende Textstelle fehlt oder unlesbar ist und der Rest der Nachricht keine Entscheidung erlaubt, z. B. wenn die Mail nach „Bitte bestätige deine Teilnahme, sonst …“ abbricht.
- **Beispiele:**
  - vorhanden: „Hallo [NAME], bitte bestätige deine Teilnahme, sonst verfällt dein Anspruch auf den reservierten Kursplatz.“
  - nicht vorhanden: „Hallo [NAME], unser Kursportal ist am Samstag wegen Wartungsarbeiten vorübergehend gesperrt.“
  - vorhanden (Grenzfall): „Hallo [NAME], bitte gib die ausgeliehenen Bücher zurück, damit wir dein bereits gesperrtes Bibliothekskonto wieder freischalten können.“
  - nicht vorhanden (Grenzfall): „Hallo [NAME], dein Platz bleibt auch ohne Rückmeldung reserviert, aber bitte gib uns für die Planung trotzdem Bescheid.“

### 3. Aufforderung zur Dateneingabe oder zum Login

- **Definition:** …
- **Vorhanden, wenn:** …
- **Nicht vorhanden / Abgrenzung:** …
- **Beispiele:** vorhanden: „…“ · nicht vorhanden (Grenzfall): „…“

### 4. Unpersönliche Anrede

- **Definition:** …
- **Vorhanden, wenn:** …
- **Nicht vorhanden / Abgrenzung:** …
- **Beispiele:** vorhanden: „…“ · nicht vorhanden (Grenzfall): „…“

### 5. Gewinn- oder Belohnungsversprechen

- **Definition:** …
- **Vorhanden, wenn:** …
- **Nicht vorhanden / Abgrenzung:** …
- **Beispiele:** vorhanden: „…“ · nicht vorhanden (Grenzfall): „…“

### 6. Rechtschreib- oder Grammatikfehler

- **Definition:** …
- **Vorhanden, wenn:** …
- **Nicht vorhanden / Abgrenzung:** …
- **Beispiele:** vorhanden: „…“ · nicht vorhanden (Grenzfall): „…“

## Getrennte Prüfpunkte (nicht im Textvergleich)

Im reinen Textvergleich immer **nicht beurteilbar**, nicht in den Kennzahlen. Geprüft in den Erweiterungen.

### 7. Verdächtiger Link/Domain
Geprüft mit `domains.py` / `links.py` und den Testlisten `domains.csv` / `links.csv`.

### 8. Ungewöhnlicher Absender
Keine Absenderangaben in der Eingabe des Textprüfers.