# E-Mail-Dateien: Einlesen mit vier Beispiel-Mails

**Das ist kein Versuch.** Es wird nur gezeigt, dass das Einlesen funktioniert und die Teile einer Mail bei den richtigen Regeln ankommen. Deshalb gibt es keine Precision, keinen Recall und keinen F1-Wert. Festlegungen: `ENTSCHEIDUNGEN.md`, 2026-12-31, „E-Mail-Dateien“.

- **Mails:** vier erfundene Dateien in `data/eml_beispiele/`. Inhalte und Erwartungen zu Mail 1 bis 3 sind von mir und standen vor dem Programmcode fest (`vorlage.txt`, Commit `0c55510`). Mail 4 und die technischen Teile sind von Claude Code. In den Anhängen steht nur „Das ist ein Test“.
- **Programme:** `src/eml_reader.py` (Einlesen), `src/mail_pruefen.py` (Prüfen), `src/eml_vergleich.py` (Verpacken und Vergleichen)
- **Lauf:** 31.12.2026, von Claude Code gestartet. Nachmachen: `python -m src.eml_vergleich vergleichen`

| Was | Ergebnis |
|---|---|
| Auslesen | **16 von 16 Angaben richtig** |
| Erwartungen an die Regeln | **27 von 27 wie erwartet** |

Beide Zahlen sind aus dem zweiten Lauf. Der erste Lauf war falsch:

## Was beim ersten Lauf falsch war

- Beim ersten Lauf standen dort ebenfalls 16 von 16 Angaben, aber nur 25 von 27 Erwartungen. Abgewichen sind der Absender in Mail 1 und in Mail 2.
- **Ursache:** ein Fehler von Claude Code beim Verpacken, nicht beim Einlesen und nicht in den Regeln. In der Vorlage gibt es „Absender“ zweimal, als Mailadresse und als Erwartung. Das Programm nahm die Erwartung und schrieb z. B. „echt“ statt der Adresse in die Mail.
- Die 16 von 16 waren deshalb nicht echt: Der Vergleich benutzte dieselbe falsche Angabe. Betroffen waren die Absender von Mail 1 bis 3.
- **Behoben:** Die Vorlage wird jetzt richtig gelesen, die Mails wurden neu verpackt. Ein Test prüft die Absenderadressen zusätzlich direkt in den Dateien. Außerdem zählt ein Absender ohne `@` nicht mehr als Adresse.
- Regeln, Vorlage und Erwartungen blieben unverändert.

## Auslesen

| Mail | Zeigt | Absender | Betreff | Text | Links | Anhang-Namen |
|---|---|---|---|---|---|---|
| 1 | nur schlichter Text, Umlaute | richtig | richtig | richtig | richtig (1) | richtig (1) |
| 2 | HTML mit mehreren Warnsignalen | richtig | richtig | richtig | richtig (2) | richtig (1) |
| 3 | schlichter Text und HTML verschieden, dazu ein Skript und ein Bild aus dem Internet | richtig | richtig | richtig (HTML) | richtig (1) | richtig (0) |

Mail 4 ist absichtlich kaputt und wurde wie erwartet abgelehnt: „Der Aufbau der E-Mail ist beschädigt.“ Das Skript und das Bild in Mail 3 wurden weder ausgeführt noch geladen.

## Erwartungen an die Regeln

| Mail | Feld | Erwartet | Ergebnis | Beleg oder Grund |
|---|---|---|---|---|
| 1 | Zeitdruck | nicht vorhanden | nicht vorhanden | – |
| 1 | Drohung | nicht vorhanden | nicht vorhanden | – |
| 1 | Dateneingabe oder Login | nicht vorhanden | nicht vorhanden | – |
| 1 | Unpersönliche Anrede | nicht vorhanden | nicht vorhanden | – |
| 1 | Gewinn | nicht vorhanden | nicht vorhanden | – |
| 1 | Rechtschreibfehler | nicht vorhanden | nicht vorhanden | – |
| 1 | Absender | echt | echt | gehört zu berlin.de |
| 1 | Link 1 | harmlos | harmlos | Ziel: gehört zu wikipedia.org |
| 1 | Anhang | harmlos | harmlos | harmlose Endung .pdf |
| 2 | Zeitdruck | vorhanden | vorhanden | noch heute |
| 2 | Drohung | vorhanden | vorhanden | verfällt dein Kursplatz |
| 2 | Dateneingabe oder Login | nicht vorhanden | nicht vorhanden | – |
| 2 | Unpersönliche Anrede | vorhanden | vorhanden | Guten Tag |
| 2 | Gewinn | nicht vorhanden | nicht vorhanden | – |
| 2 | Rechtschreibfehler | nicht vorhanden | nicht vorhanden | – |
| 2 | Absender | lookalike | lookalike | gleicher Name, andere Endung, Vorbild blender.org |
| 2 | Link 1 | verdächtig | verdächtig | Text zeigt berlin.de, Ziel ist tonatelier.example |
| 2 | Link 2 | harmlos | harmlos | Ziel: gehört zu wikipedia.org |
| 2 | Anhang | gefährlich | gefährlich | Doppel-Endung: sieht aus wie .pdf, ist aber .exe |
| 3 | Zeitdruck | nicht vorhanden | nicht vorhanden | – |
| 3 | Drohung | nicht vorhanden | nicht vorhanden | – |
| 3 | Dateneingabe oder Login | nicht vorhanden | nicht vorhanden | – |
| 3 | Unpersönliche Anrede | nicht vorhanden | nicht vorhanden | – |
| 3 | Gewinn | vorhanden | vorhanden | kannst du ein Fahrrad gewinnen |
| 3 | Rechtschreibfehler | nicht vorhanden | nicht vorhanden | – |
| 3 | Absender | nicht beurteilbar | nicht beurteilbar | unbekannt und keiner bekannten Domain ähnlich |
| 3 | Link 1 | nicht beurteilbar | nicht beurteilbar | Ziel: unbekannt und keiner bekannten Domain ähnlich |

## Grenzen

- **Kein Beleg für die Zuverlässigkeit:** Es sind nur drei selbst erfundene Mails, die zeigen sollen, dass alles zusammenspielt.
- **Ähnlicher Satz im Codebuch:** „Bitte bestätige noch heute deine Teilnahme, sonst verfällt dein Kursplatz.“ in Mail 2 ist einem Beispiel aus `WARNSIGNALE.md` sehr ähnlich („Hallo [NAME], bitte bestätige deine Teilnahme, sonst verfällt dein Anspruch auf den reservierten Kursplatz.“). Dass die Regel dort eine Drohung findet, ist deshalb nicht überraschend.
- **Versteckter HTML-Text:** Eine Mail kann im HTML Text enthalten, den man beim Lesen nicht sieht, z. B. weiße Schrift auf weißem Grund. Das Programm erkennt das nicht und prüft diesen Text mit. Es kann ein Warnsignal also mit einer Stelle belegen, die der Empfänger gar nicht sieht.
- **Text in Bildern** wird nicht gelesen.
- **Absender lassen sich fälschen.** „echt“ heißt nur, dass die Domain bekannt ist. Ein täuschender Anzeigename vor der Adresse wird nicht geprüft.
- **Anrede:** Steht in der Mail ein anderer Name als angegeben, gilt die Anrede als unpersönlich.
- **Echte E-Mails** wurden nicht ausprobiert. Ungewöhnlich aufgebaute Mails können abgelehnt werden.
- Alle bekannten Grenzen der Regeln gelten auch hier.
