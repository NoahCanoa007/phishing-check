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
