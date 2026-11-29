---
name: ki-protokoll
description: Trägt am Ende einer Arbeitssession ein, wofür KI genutzt wurde und was ich selbst gemacht habe, in AI_USAGE.md. Für die Offenlegungspflicht bei Jugend forscht. Benutzen bei /ki-protokoll oder am Ende einer Session.
---

# KI-Protokoll für Jugend forscht

Jugend forscht verlangt, dass ich offenlege, **welches KI-Tool ich wofür genutzt habe**, und dass meine **Eigenleistung** erkennbar bleibt. Dieses Protokoll ist die Grundlage für das KI-Kapitel meiner schriftlichen Arbeit.

## Ablauf

1. Sieh dir an, was in dieser Session passiert ist: den Gesprächsverlauf und die geänderten Dateien (`git diff --stat` und `git status`).
2. Schreib mir einen **Entwurf** für einen neuen Eintrag im Format unten. Sei ehrlich und genau: Was hat die KI geschrieben oder vorgeschlagen, was habe ich selbst geschrieben oder entschieden?
3. **Frag mich, ob der Entwurf stimmt.** Ich korrigiere ihn, besonders bei „Meine Eigenleistung".
4. Erst nach meiner Bestätigung hängst du den Eintrag **unten** an `AI_USAGE.md` an. Existiert die Datei nicht, lege sie mit der Überschrift `# Protokoll der KI-Nutzung` an.
5. Ändere niemals ältere Einträge.

## Format

```markdown
## JJJJ-MM-TT – <Thema der Session>

**Tool:** Claude Code (<Modell, falls bekannt>), Output-Stil: <Learning/Default>
**Dauer:** ca. <x> h

**Was die KI gemacht hat:**
- <z. B. Projektstruktur und pytest-Gerüst angelegt>
- <z. B. Regex-Syntax für Wortgrenzen erklärt>

**Meine Eigenleistung:**
- <z. B. Regeln für „Zeitdruck" selbst geschrieben und getestet>
- <z. B. entschieden, Lookalikes über Levenshtein-Abstand zu erkennen>

**Geprüft / korrigiert:**
- <Wo habe ich KI-Vorschläge geprüft, verworfen oder verbessert?>

**Dateien:** `<geänderte Dateien>`
```

## Hinweise

- Kurz halten: 3–8 Stichpunkte insgesamt reichen.
- Keine Geheimnisse (API-Keys) und keine persönlichen Daten ins Protokoll, denn das Repo ist öffentlich.
