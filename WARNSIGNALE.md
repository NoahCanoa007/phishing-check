# Warnsignale – Definitionen für das Labeln

Grundlage: Warnsignal-Listen der Verbraucherzentrale. Diese Definitionen gelten für **meine Labels**, für die **Regel-Engine** und für den **Prompt des Sprachmodells** gleichermaßen.

## Allgemeine Regeln

- Beurteilt wird nur **Betreff und Nachrichtentext**, keine Absenderangaben, keine Domains.
- Jedes Warnsignal bekommt pro Nachricht genau einen Wert: **vorhanden**, **nicht vorhanden** oder **nicht beurteilbar**.
- **Buttons:** Button-Beschriftungen werden beim Abtippen als normaler Text übernommen, an der Stelle, an der sie stehen, ohne Markierung und ohne Link-Adresse. Die Definitionen unterscheiden nicht zwischen Button und Fließtext. Diese Regel gilt für alle Nachrichten gleich.
- **Abtippen:** Beim Abtippen übernehme ich den Wortlaut einschließlich sichtbarer Fehler unverändert, setze die vorgesehenen Platzhalter ein und vergleiche jede Abschrift vor dem Labeln noch einmal mit dem Original.
- **Webadressen:** Sichtbare Webadressen in Betreff und Nachrichtentext werden durch [LINK] ersetzt, mit oder ohne Protokoll (z. B. „https://…“, „www.beispiel.de“, „beispiel.de/hilfe“). Satzzeichen außerhalb der Adresse bleiben erhalten. Bei verlinkten Wörtern und Buttons wird nur die sichtbare Beschriftung übernommen.
- **Fehlender Betreff:** Ist der Betreff im Screenshot nicht abgebildet, steht im Betrefffeld [nicht sichtbar]. Die Labels beschreiben die sichtbare Eingabe, die auch Regeln und Sprachmodell erhalten. Ist im sichtbaren Text kein Signal erkennbar, ist „nicht vorhanden“ zulässig; der fehlende Betreff allein führt nicht zu „nicht beurteilbar“. Die Sonderregeln der einzelnen Signale (z. B. abgeschnittener Anfang bei der Anrede, Sprachfehler) gelten weiter.
- **Marker aus der Bearbeitung:** [LINK] und [nicht sichtbar] zählen für sich allein nicht als Warnsignal.
- Beispiele in dieser Datei sind **frei erfunden**, einige wurden von KI-Werkzeugen vorgeschlagen (keine Texte aus dem Phishing-Radar).

## Warnsignale im Textvergleich (Regeln vs. Sprachmodell)

### 1. Zeitdruck

- **Definition:** Zeitdruck liegt vor, wenn aus Betreff oder Nachrichtentext hervorgeht, was der Empfänger tun soll und dass er es schnell tun soll. Dafür reicht entweder eine kurze Frist oder eine drängende Formulierung. Beides muss sich auf die geforderte Handlung beziehen.
- **Vorhanden, wenn:** Der Empfänger wird zu einer Handlung aufgefordert und mindestens eines der folgenden Merkmale trifft zu:
  - **Kurze Frist:** Aus dem Text geht hervor, dass für die Handlung höchstens 48 Stunden bleiben (einschließlich), z. B. „innerhalb von 24 Stunden“, „innerhalb von zwei Tagen“, „noch heute“, „bis morgen“, „bis heute Abend“, „spätestens heute“, „spätestens morgen“, „im Laufe des heutigen Tages“, „im Laufe des morgigen Tages“. Auch „30 Minuten gültig“ oder „in 24 Stunden“ zählt, wenn dem Empfänger für die Handlung höchstens diese Zeit bleibt. Ein Zeitpunkt („Komm in zwei Stunden zur Probe“) ist keine Frist.
  - **Drängende Wortwahl (feste Liste):** „sofort“, „umgehend“, „unverzüglich“, „dringend“, „letzte Chance“, „letzte Erinnerung“. Gezählt werden ganze Wörter oder Wortgruppen, auch gebeugte Formen („dringende Bestätigung“, „umgehende Rückmeldung“). Bei „sofort“ zählen zusätzlich „sofortige“ und die weiteren Beugungsformen („sofortige Zahlung“, „sofortiger Handlungsbedarf“). Die Groß- und Kleinschreibung spielt dabei keine Rolle. Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
  - „Letzte Erinnerung“ zählt, wenn damit an eine offene Handlung erinnert wird. Die Formulierung darf im Betreff stehen und die Handlung erst im Nachrichtentext.
- **Nicht vorhanden / Abgrenzung:**
  - „Jetzt“ allein zählt nicht, weil „Jetzt bestätigen“ einfach die Beschriftung einer Schaltfläche sein kann. Bei „Jetzt sofort bestätigen“ zählt „sofort“, bei „Jetzt bestätigen, spätestens bis morgen“ zählt „bis morgen“.
  - Ein festes Datum („zahlbar bis 15.01.“) oder ein Wochentag („bis Freitag“) reicht allein nicht aus, weil sich ohne Bezugsdatum keine kurze Frist ableiten lässt. Das Versanddatum oder das Veröffentlichungsdatum des Radar-Beitrags wird nicht herangezogen.
  - Fristen über 48 Stunden („innerhalb von drei Tagen“) und „übermorgen“ reichen als alleiniger Hinweis nicht aus. „Übermorgen“ kann je nach Uhrzeit über 48 Stunden liegen (Montag 10 Uhr bis Mittwoch 12 Uhr = 50 Stunden).
  - Die Frist muss für den Empfänger gelten. Bei „Wir antworten Ihnen innerhalb von 24 Stunden“ muss der Empfänger nichts tun.
  - Eine Zeitangabe zu einer Wartung oder Lieferung erzeugt für sich genommen keinen Handlungsdruck.
  - „Zeitnah“ allein ist zu unbestimmt.
  - „Dringend empfehlen“ zählt nicht: „Wir empfehlen dringend, Ihr Passwort regelmäßig zu ändern“ beschreibt die Stärke der Empfehlung, keine Eile. Erst ein Zusatz wie „noch heute“ setzt den Empfänger unter Zeitdruck.
  - Eine Verneinung hebt die Eile auf: „Sie müssen nicht sofort antworten“ zählt nicht. Gehört das „nicht“ zur Handlung, bleibt die Eile bestehen („Wenn du nicht umgehend antwortest, planen wir ohne dich“).
  - Ein drängendes Wort zählt nicht, wenn es nur das Angebot, den Absender oder eine Situation beschreibt („Die Notenhefte sind sofort lieferbar“, „Wir melden uns umgehend bei dir“).
  - „Ab sofort“ zählt nicht: „Ab sofort beginnt die Chorprobe um 17 Uhr“ gibt nur an, ab wann eine Änderung gilt. Der Empfänger muss sich dabei nicht beeilen. Ein anderes Zeitdruck-Merkmal in derselben Nachricht, z. B. „bis morgen“, zählt weiterhin.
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
  - Konto, Zugang, Zugriff, Abo, Karte, Profil, Mitgliedschaft, App oder Gerät wird gesperrt, blockiert, eingeschränkt, deaktiviert, stillgelegt, ausgesetzt oder pausiert. Entscheidend ist, dass der Empfänger den eigenen Zugang oder die Nutzung verliert. „Die Turnhalle wird gesperrt“ reicht nicht.
  - Konto, Profil, Mitgliedschaft oder ein anderer Zugang aus dem Punkt darüber wird gelöscht, geschlossen, gekündigt oder beendet
  - Zugriff geht verloren, auch als „nicht mehr nutzen“ („Sonst kannst du das Kursportal nicht mehr nutzen“)
  - Gebühren, Strafen oder Sanktionen, z. B. Mahngebühr, Bußgeld, Säumniszuschlag, Verzugszinsen, Inkasso oder Mehrkosten. Eine normale Preiserhöhung zählt nicht.
  - rechtliche Folgen, z. B. Kündigung, Meldung an eine Behörde, Anzeige, Klage oder „rechtliche Schritte“. Die Folge muss dem Empfänger angekündigt werden. Die Erwähnung eines Anwalts allein reicht nicht.
  - ein Vorgang wird abgebrochen, storniert, nicht bearbeitet oder geht zurück an den Absender, wenn das als Folge angekündigt wird. Es zählt auch, wenn ein Vorgang erst läuft, nachdem der Empfänger gehandelt hat. Eine reine Verzögerung zählt weiter nicht.
  - ein Abo endet oder wird ausgesetzt, wenn der weitere Zugang von der geforderten Handlung abhängt
  - Verlust eines Anspruchs, Guthabens oder Vorteils, der dem Empfänger schon zusteht. Dazu gehört ein eigener Gutschein, den er noch einlösen kann („Löse deinen Gutschein ein, er verfällt am Sonntag“).

  Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
  - **Bereits eingetretener Nachteil:** zählt, wenn die Nachricht zu einer Handlung auffordert und diese als Weg darstellt, den Nachteil zu beheben („Dein Zugang ist gesperrt. Zur Freischaltung gib bitte deine Mitgliedsnummer ein.“). Eine beliebige Aufforderung in derselben Mail reicht dafür nicht.
  - **Bedingung ohne Befehl:** Die Aufforderung kann auch in einer Bedingung stecken („Wenn du nicht antwortest, wird dein Konto gelöscht“), weil klar ist, was der Empfänger tun muss. Die Bedingung kann auch mit „ohne“, „bei fehlender“, „sollte“, „solange“ oder „bis zur“ beginnen („Ohne Bestätigung wird dein Vereinskonto gesperrt“).
  - **Möglicher Nachteil:** Auch „könnte“, „kann“ oder „möglicherweise“ zählt, wenn die konkrete Folge und die verlangte Handlung klar sind („Bitte bestätige deine Teilnahme, sonst könnte dein Konto gesperrt werden“).
- **Nicht vorhanden / Abgrenzung:**
  - Reine Statusmeldungen ohne Handlung zur Behebung („Dein Passwort für das Kursportal wurde geändert“, „Deine Buchung wurde storniert“).
  - Allgemeine Regeln, die keinen Nachteil für den konkreten Fall ankündigen („Bei Zahlungsverzug fallen Mahngebühren an“).
  - Hinweise, was ohne Handlung gilt, wenn die Handlung nicht eingefordert wird und kein Nachteil aus der Liste genannt ist („Wenn du nicht widersprichst, gilt ab dem nächsten Halbjahr die neue Hausordnung“).
  - Einschränkungen, die der Empfänger durch sein Verhalten weder verhindern noch aufheben kann, z. B. Wartung („Am Wochenende ist die Bibliotheks-App wegen Wartung nicht erreichbar“).
  - Eine Verzögerung allein ist zu schwach („Die Bearbeitung deines Antrags dauert etwas länger“), weil der Vorgang weiterläuft. Kündigt der Text zusätzlich an, dass ein Anspruch verfällt, zählt der Verlust des Anspruchs.
  - Das reguläre Vertragsende eines Abos allein zählt nicht („Dein Abo läuft am 31.12. aus“). Es zählt, wenn der weitere Zugang ausdrücklich davon abhängt, dass der Empfänger etwas tut („Verlängere es, um weiter Zugriff zu haben“).
  - Beschreibt der Text nur, was der Empfänger behalten kann, ohne einen Nachteil zu nennen, zählt das nicht. Das auslaufende Abo (Punkt darüber) bleibt die Ausnahme.
  - Ein Angebot, das für alle endet, zählt nicht („Bestell jetzt, das Angebot endet am Sonntag“), weil der Empfänger keinen eigenen Anspruch verliert.
  - Eine Verneinung hebt die Drohung auf („Ihr Konto wird nicht gesperrt“).
  - Eine unbestimmte Folge zählt nicht, weil offen bleibt, welcher Nachteil droht („andernfalls müssen wir weitere Maßnahmen ergreifen“, „Konsequenzen“, „weitere Schritte“).
  - Ein genanntes Risiko durch Dritte ist kein Nachteil aus der Liste („um Ihr Konto vor Missbrauch zu schützen“). Auch „Entdeckst du in deinem Kurskonto eine Anmeldung, die du nicht kennst, wähle bitte ein neues Passwort“ beschreibt nur, wann der Empfänger handeln soll, nicht welcher Nachteil ihm sonst droht.
  - Eine Frist allein ist keine Drohung; das ist das Warnsignal Zeitdruck. Beide können gleichzeitig vorliegen.
  - Auch legitime Mails können eine Drohung enthalten: „Bitte zahlen Sie bis 15.01., sonst berechnen wir Ihnen eine Mahngebühr von 5 €“ zählt als vorhanden.
- **Nicht beurteilbar:** wenn eine entscheidende Textstelle fehlt oder unlesbar ist und der Rest der Nachricht keine Entscheidung erlaubt, z. B. wenn die Mail nach „Bitte bestätige deine Teilnahme, sonst …“ abbricht.
- **Beispiele:**
  - vorhanden: „Hallo [NAME], bitte bestätige deine Teilnahme, sonst verfällt dein Anspruch auf den reservierten Kursplatz.“
  - nicht vorhanden: „Hallo [NAME], unser Kursportal ist am Samstag wegen Wartungsarbeiten vorübergehend gesperrt.“
  - vorhanden (Grenzfall): „Hallo [NAME], bitte gib die ausgeliehenen Bücher zurück, damit wir dein bereits gesperrtes Bibliothekskonto wieder freischalten können.“
  - nicht vorhanden (Grenzfall): „Hallo [NAME], dein Platz bleibt auch ohne Rückmeldung reserviert, aber bitte gib uns für die Planung trotzdem Bescheid.“

### 3. Aufforderung zur Dateneingabe oder zum Login

- **Definition:** Die Aufforderung liegt vor, wenn der sichtbare Text den Empfänger auffordert, sich anzumelden oder eigene Daten anzugeben, zu bestätigen, zu ändern oder mitzuteilen. Entscheidend ist, wozu der sichtbare Text auffordert. Button-Beschriftungen zählen wie normaler Text.
- **Vorhanden, wenn:** Der Text fordert zu mindestens einer dieser Handlungen auf:
  - eigene Angaben bestätigen oder aktualisieren, auch wenn die einzelnen Datenfelder nicht genannt werden; dazu gehören das Bestätigen der eigenen E-Mail-Adresse, auch wenn man sie nicht erneut eintippen muss, das Bestätigen des eigenen Kontos („Bestätige dein Konto“) und das Aktualisieren des eigenen Profils („Aktualisiere dein Profil im Vereinsportal“)
  - sich bei einem Konto, einem Portal, einer App oder einem ähnlichen Zugang anmelden, unabhängig vom genannten Weg („Bitte melde dich über die Vereins-App an“). „Einloggen“ und „Login“ sind auch ohne diese Angabe eindeutig, auch „Login“ oder „Zum Login“ als eigener Button.
  - ein Benutzerkonto erstellen oder sich mit eigenen Angaben registrieren („Erstelle ein Konto im Vereinsportal“)
  - die eigene Identität bestätigen, auch wenn offenbleibt, wie die Prüfung abläuft
  - Kartendaten oder andere Zahlungsdaten angeben, auch „Zahlungsinformationen“
  - Identitäts- oder Legitimationsdaten oder die eigene Mobilfunknummer angeben, bestätigen oder ändern
  - sich authentifizieren oder erneut authentifizieren; das zählt wie ein Login
  - persönliche Dokumente hochladen, z. B. Ausweis, Pass, Führerschein, Kontoauszug, Zeugnis oder ein Foto von sich. „Unterlagen“ oder „Dokumente“ allgemein reichen nicht, weil der persönliche Bezug fehlt.
  - einen Bestätigungscode, Sicherheitscode, Anmeldecode, eine TAN oder eine PIN eingeben; der Code muss keine dauerhafte persönliche Angabe sein. Ein Rabattcode oder QR-Code zählt nicht („Gib den Code SOMMER im Vereinsshop ein“).
  - ein eigenes Zugangsdatum ändern, auch als bedingte Aufforderung („Entdeckst du in deinem Kurskonto eine Anmeldung, die du nicht kennst, wähle bitte ein neues Passwort“)
  - Daten per Antwort-Mail oder Telefon mitteilen („Antworten Sie mit Ihrer Kundennummer“, „Nennen Sie uns Ihre Kontonummer“); der Weg spielt keine Rolle

  Eine kurze Aufforderung reicht allein, wenn sie die Handlung eindeutig nennt („Jetzt einloggen“). Die Handlung darf auch ein Hauptwort sein, wenn eine Pflicht, eine Bitte oder ein Befehl dabeisteht („Wir bitten um Bestätigung deiner Adresse“). Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
- **Nicht vorhanden / Abgrenzung:**
  - Eine Aufforderung, die nur ein Ziel nennt, reicht allein nicht („Mitgliedszugang freischalten“, „Zum Stundenplan“), weil aus dem Text nicht hervorgeht, ob ein Login oder eine Dateneingabe nötig ist. „Bestätige dein Konto“ zählt dagegen, weil es sich direkt auf das eigene Konto bezieht.
  - Die Anmeldung zu einer Veranstaltung („Melde dich zum Sommerfest an“), auch wenn ein Portal nur der Weg dorthin ist („Melde dich im Kursportal zum Sommerfest an“).
  - Kurze Aufforderungen, bei denen offenbleibt, worum es geht („Jetzt anmelden“, „Jetzt bestätigen“), auch als Button. Zählt nur, wenn die Nachricht den Bezug zu einem Zugang oder zu eigenen Daten klar nennt.
  - Eine bloße Möglichkeit („Du kannst dich im Kursportal anmelden“). Eine zusätzliche klare Aufforderung zählt trotzdem.
  - Angaben nur prüfen („Bitte prüfe deine Angaben“), weil man sie sich auch einfach ansehen kann.
  - Ein Formular ohne genannte Daten („Fülle das Formular aus“) und Einstellungen („Ändere deine Einstellungen“), weil offenbleibt, ob es um persönliche Daten geht.
  - Eine Aufforderung zum Bezahlen ohne Zahlungsdaten („Bitte überweise den Kursbeitrag von 5 Euro“).
  - Reine Mitteilungen ohne Aufforderung („Dein Zugangscode für die Musikschule lautet …“, „Neue Anmeldung in deinem Vereinskonto“ ohne weitere Aufforderung).
  - Eine Verneinung hebt die Aufforderung auf („Wir werden Sie niemals auffordern, Ihr Passwort per E-Mail einzugeben“).
  - Das Bestätigen eines Wunsches oder eines Termins ohne Login oder Bestätigung eigener Angaben („Bestätige, dass du den Vereins-Newsletter erhalten möchtest“, „Bitte bestätige deinen Termin am Montag“).
  - Die Einladung zu einer Umfrage, in der nur eine Meinung gefragt ist („Wie hat dir der Kurs gefallen? Hier geht es zur Umfrage“). Fordert der Text zusätzlich persönliche Daten an („Bitte geben Sie Ihre E-Mail-Adresse an“), ist das Signal vorhanden.
  - Auch legitime Mails können dieses Signal enthalten, z. B. echte Sicherheitshinweise mit einer bedingten Aufforderung zum Passwortwechsel.
- **Nicht beurteilbar:** wenn eine entscheidende Textstelle fehlt oder unlesbar ist und der übrige Text keine Entscheidung erlaubt, z. B. wenn die Mail nach „Bitte bestätige …“ abbricht und offenbleibt, ob die E-Mail-Adresse oder nur die Teilnahme am Kurs bestätigt werden soll. Ein Button, der allein in einer eigenen Zeile steht, gilt als vollständig und führt nicht zu „nicht beurteilbar“, auch nicht am Ende der Mail („Jetzt bestätigen“).
- **Beispiele:**
  - vorhanden: „Hallo [NAME], bitte melde dich im Kursportal an, um deinen Stundenplan anzusehen.“
  - nicht vorhanden: „Hallo [NAME], dein neuer Stundenplan ist ab Montag im Kursportal verfügbar.“
  - vorhanden (Grenzfall): „Hallo [NAME], bitte gib den Bestätigungscode im Kursportal ein, um deine Anmeldung abzuschließen.“
  - nicht vorhanden (Grenzfall): „Hallo [NAME], über „Zum Stundenplan“ kannst du deine Kursübersicht öffnen.“

### 4. Unpersönliche Anrede

- **Definition:** Eine unpersönliche Anrede liegt vor, wenn die Nachricht eine erkennbare Begrüßung oder Anrede enthält, die keinen Namen des Empfängers enthält. Entscheidend ist die erste Anrede im einleitenden Teil des Nachrichtentextes; sie darf nach einer Überschrift stehen. Der Betreff zählt nicht.
- **Vorhanden, wenn:**
  - die Person nur über eine Rolle oder Gruppe angesprochen wird („Liebe Mitglieder“, „Hallo, Teilnehmer“, „Liebe Leserin, lieber Leser“, „Sehr geehrte Eltern“)
  - sich die Anrede allgemein an die Empfänger richtet („Sehr geehrte Damen und Herren“)
  - es eine Begrüßung ohne Namen gibt („Guten Morgen“, „Herzlich willkommen im Schachclub!“). Folgt auf „Herzlich willkommen“ im einleitenden Teil noch eine Anrede mit Namen („Hallo [NAME],“), gilt es als Überschrift und die Anrede ist persönlich.
  - nur eine E-Mail-Adresse als Anrede steht („Hallo [EMAIL]“). E-Mail-Adressen werden beim Anonymisieren vollständig durch [EMAIL] ersetzt, auch wenn sie einen Namen enthalten.
- **Nicht vorhanden / Abgrenzung:**
  - Eine Anrede mit Namen ist persönlich („Hallo [NAME]“). [NAME] steht für den ursprünglichen Namen.
  - Eine Anrede, die zusätzlich zur Rolle einen Namen enthält, ist persönlich („Liebes Mitglied [NAME]“).
  - Fehlt die Anrede bei sichtbarem Mailanfang ganz, ist das Signal nicht vorhanden. Dieses Signal erfasst nur Anreden, die wörtlich belegt werden können.
  - Eine Angabe der Zielgruppe ohne Begrüßung zählt nicht („An alle Mitglieder: Der Kurs beginnt am Montag.“).
- **Nicht beurteilbar:** wenn der Anfang der Nachricht abgeschnitten oder unleserlich ist und die Anrede deshalb unklar bleibt, oder wenn in der Anrede selbst eine Stelle verdeckt ist, an der ein Name gestanden haben kann („Hallo [unleserlich], …“).
- **Beispiele:**
  - vorhanden: „Liebe Kursteilnehmende, der Kurs beginnt am Montag.“
  - nicht vorhanden: „Hallo [NAME], der Kurs beginnt am Montag.“
  - vorhanden (Grenzfall): „Hallo [EMAIL], der Kurs beginnt am Montag.“
  - nicht vorhanden (Grenzfall): „Der Kurs beginnt am Montag.“ (Anfang vollständig sichtbar, keine Anrede)

### 5. Gewinn- oder Belohnungsversprechen

- **Definition:** Ein Gewinn- oder Belohnungsversprechen liegt vor, wenn die Nachricht dem Empfänger einen konkreten Vorteil als Gewinnchance, als Prämie oder zum Abruf in Aussicht stellt. Ein garantierter Gewinn ist dafür nicht nötig.
- **Vorhanden, wenn** einer dieser Fälle vorliegt:
  - ein konkreter Preis, den man gewinnen kann („Gewinne 300 Euro beim Vereinsquiz“); ein Eurobetrag ist nicht nötig, ein benannter Sachpreis reicht („Gewinne einen Kinogutschein“)
  - ein bestimmter Sachgewinn wird zugesprochen („Du hast ein Fahrrad gewonnen“)
  - eine Prämie für eine Handlung („Lade die Vereins-App herunter und sichere dir 5 Euro“), auch als Gutschein oder Rabatt für eine Handlung („Für die Teilnahme an unserer Umfrage erhalten Sie einen 10-Euro-Gutschein“). Als Handlung zählen auch Abschließen, Einzahlen und Bezahlen. Cashback zählt als Prämie. Eine Ware, die man einfach kauft, ist keine Prämie.
  - ein persönlicher Gutschein mit konkretem Wert, auch ohne vorherige Gegenleistung („Ihr persönlicher Gutschein: 10 € auf Ihren nächsten Einkauf“)
  - eine bestimmte kostenlose Sache, die man sich holen soll („Hol dir deine kostenlose Trinkflasche“)
  - eine Förderung, die der Empfänger beanspruchen soll („Beantrage bis zu 200 Euro Zuschuss für deinen Musikkurs“); „bis zu“ reicht
  - eine Rückerstattung oder ein Betrag, der noch bereitsteht und abgerufen werden kann („Deine Rückerstattung von 18 Euro steht zur Abholung bereit“). Rückerstattungen werden als eigener Fall festgehalten, weil Geld zurückzubekommen im Alltag keine Belohnung ist, für dieses Signal aber als in Aussicht gestellter Vorteil zählt. Es zählt auch, wenn man Daten bestätigen soll, um die Rückerstattung zu bekommen.

  Ergänzungen der Liste nur während der Entwicklung; vor der Arbeit mit der Testmenge steht die Liste fest.
- **Nicht vorhanden / Abgrenzung:**
  - Allgemeine Angebotspreise, die für alle Käufer gelten („20 % auf alles“, „diese Woche gibt es für alle Kunden 20 % Rabatt“). Auch ein Rabatt ohne diese Angabe zählt nicht, wenn man nichts Bestimmtes dafür tun soll und er kein persönlicher Gutschein ist („Sichere dir 20 % Rabatt auf Notenhefte“). Eine Prämie für eine Handlung zählt dagegen auch, wenn alle mitmachen dürfen („Alle Mitglieder erhalten für die Umfrage einen 5-Euro-Gutschein“).
  - Ein bereits abgeschlossener Vorgang („Wir haben dir die 18 Euro bereits überwiesen“).
  - Eine Rückerstattung, bei der nicht steht, dass man sie abrufen kann oder etwas dafür tun soll („Du bekommst eine Rückerstattung von 18 Euro“).
  - Ein Gewinnspiel ohne genannten Preis („Nimm jetzt an unserem Gewinnspiel teil!“).
  - Ein Geschenk, das nicht genannt wird („Wir haben ein Geschenk für dich“), weil offenbleibt, was man bekommt.
  - „Kostenlos“ allein, z. B. als allgemeine Aktion oder Kondition („Kostenloser Versand für alle Bestellungen bis Sonntag“, „Deine Mitgliedschaft ist beitragsfrei“).
  - Ein kostenloser Probemonat („Teste die Vereinszeitung einen Monat kostenlos“), solange er keine Prämie für eine andere Handlung ist.
- **Nicht beurteilbar:** wenn eine entscheidende Textstelle fehlt oder unlesbar ist, z. B. wenn die Mail bei „Hallo [NAME], deine Rückerstattung von 18 Euro …“ abbricht und offenbleibt, ob das Geld noch bereitsteht oder schon überwiesen wurde.
- **Beispiele:**
  - vorhanden: „Hallo [NAME], für deine Teilnahme an unserer Umfrage erhältst du einen Kinogutschein.“
  - nicht vorhanden: „Hallo [NAME], diese Woche gibt es für alle Kunden 20 % Rabatt auf Bücher.“
  - vorhanden (Grenzfall): „Hallo [NAME], deine Rückerstattung von 18 Euro steht zur Abholung bereit.“
  - nicht vorhanden (Grenzfall): „Hallo [NAME], wir haben dir die 18 Euro bereits überwiesen.“

### 6. Rechtschreib- oder Grammatikfehler

- **Definition:** Ein Rechtschreib- oder Grammatikfehler liegt vor, wenn sich in Betreff oder Nachrichtentext eine konkrete Stelle zeigen lässt, die gegen eine eindeutige Sprachregel verstößt. Maßstab ist für Rechtschreibung und Zeichensetzung das Amtliche Regelwerk der deutschen Rechtschreibung, für Grammatik die Regeln der deutschen Standardsprache, wie sie etwa die Duden-Grammatik beschreibt.
- **Vorhanden, wenn** mindestens ein eindeutiger Fehler dieser Arten belegt werden kann (ein Fehler reicht, auch in einer echten Mail):
  - **Rechtschreibung:** falsche Schreibweise eines Wortes („Adrese“ statt „Adresse“), auch eine eindeutig alte Schreibweise („daß“ statt „dass“), einschließlich eindeutiger Fehler bei der Groß- und Kleinschreibung („noten“ statt „Noten“; „ihre Daten“ statt „Ihre Daten“, wenn die Daten der angesprochenen Person gemeint sind). Versalien zur Betonung bleiben ausgenommen. Auch ein fehlender Pflichtbindestrich zählt („E-Mail Adresse“ statt „E-Mail-Adresse“).
  - **Grammatik:** z. B. falscher Fall, falsches Geschlecht oder fehlende Übereinstimmung von Subjekt und Verb in Person oder Numerus („Du kann dein Ticket morgen abholen“ statt „Du kannst …“)
  - **Zeichensetzung:** ein fehlendes oder falsches **Pflichtzeichen**, z. B. das Komma vor einem Nebensatz mit „ob“. Fehlt bei einer Abkürzung ein vorgeschriebener Punkt, zählt das als Fehler. Dazu gehören auch ein fehlendes Komma nach der Anrede („Hallo [NAME] die Probe beginnt …“), ein falscher Großbuchstabe danach („Hallo [NAME], Die Probe …“) und ein Komma nach dem Schlussgruß („Viele Grüße,“). Steht die Anrede ohne Satzzeichen allein in einer Zeile, zählt das nicht.
  - **Falsche oder fehlende Leerzeichen innerhalb eines Satzes**, wenn sie so im Original stehen („Mitglieds konto“, „prüfenSie“, „Hallo,wir“, „Hallo !“)
- **Nicht vorhanden / Abgrenzung:**
  - Freiwillige Kommas zählen nicht.
  - Doppelte Leerzeichen zwischen Wörtern und Zeilenumbrüche zählen nicht, weil der Beleg-Prüfer Leerraum vereinheitlicht und den Unterschied nicht zuverlässig bestätigen kann.
  - Ein Wechsel zwischen „du“ und „Sie“ zählt für sich allein nicht, weil beide Anredeformen grammatisch korrekt sind; der Wechsel ist eine Frage des Stils.
  - Großbuchstaben zur Betonung zählen für sich allein nicht („BITTE JETZT PRÜFEN“).
  - Gendersternchen und ähnliche Schreibweisen („Teilnehmer*innen“) sind für dieses Projekt ausdrücklich ausgenommen.
  - Englische Wörter sind erlaubt („Account“, „ready“). Ein eindeutiger Grammatikfehler im deutschen Satz zählt weiterhin.
  - Übliche Abkürzungen sind zulässig („Nr.“, „v. a.“), auch ohne Leerzeichen („z.B.“).
  - „ae“, „oe“, „ue“ und „ss“ statt „ä“, „ö“, „ü“ und „ß“ zählen nicht („fuer“, „Strasse“), weil es dafür technische oder regionale Gründe geben kann.
  - Platzhalter ([NAME], [EMAIL], [NUMMER], [PRODUKT], [BETRAG], [HÄNDLER], [ADRESSE], [KONTODATEN], [LINK], [ORT], [ZEITPUNKT], [unleserlich], [nicht sichtbar]) stammen aus der Bearbeitung; gewertet werden nur Fehler, die am Original erkennbar sind.
  - Eigennamen und absichtliche Eigenschreibweisen von Marken- und Produktnamen werden unverändert übernommen („VereinsApp+“); eine ungewohnte Schreibweise allein ist kein Fehlerbeleg.
  - Fehler, die erst beim Abtippen entstehen, zählen nicht.
  - „Nicht vorhanden“ bedeutet: Im lesbaren Text ist kein eindeutiger Fehler erkennbar. Einzelne vom Stempel verdeckte Wörter ([unleserlich]) werden dabei ignoriert.
- **Nicht beurteilbar:** wenn mindestens zwei ganze Sätze unleserlich sind und im lesbaren Text kein eindeutiger Fehler steht. Ein belegter Fehler im sichtbaren Text reicht unabhängig von der Lücke für „vorhanden“.
- **Beispiele:**
  - vorhanden: „Hallo [NAME], die Notenhefte liegt im Probenraum.“ (zum Plural „die Notenhefte“ gehört „liegen“)
  - nicht vorhanden: „Hallo [NAME], die Notenhefte liegen im Probenraum.“
  - vorhanden (Grenzfall): „Hallo [NAME], sag mir bitte ob du zur Probe kommst.“ (vor dem Nebensatz mit „ob“ fehlt das Pflichtkomma)
  - nicht vorhanden (Grenzfall): „Hallo [NAME], die Playlist für die Probe ist fertig.“ (der Anglizismus „Playlist“ ist für sich genommen kein Fehler)

## Getrennte Prüfpunkte (nicht im Textvergleich)

Im reinen Textvergleich immer **nicht beurteilbar**, nicht in den Kennzahlen. Geprüft in den Erweiterungen.

### 7. Verdächtiger Link/Domain
Geprüft mit `domains.py` / `links.py` und den Testlisten `domains.csv` / `links.csv`.

### 8. Ungewöhnlicher Absender
Keine Absenderangaben in der Eingabe des Textprüfers.