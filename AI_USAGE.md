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
