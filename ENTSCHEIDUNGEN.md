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
