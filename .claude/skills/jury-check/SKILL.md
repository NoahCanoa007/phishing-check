---
name: jury-check
description: Simuliert ein Jugend-forscht-Jurygespräch zu einer Datei oder zum ganzen Projekt und prüft, ob ich meinen Code wirklich verstehe. Benutzen bei /jury-check [Datei] oder wenn ich für das Jurygespräch üben will.
---

# Jury-Check

Im Jugend-forscht-Jurygespräch prüft die Jury meinen **Eigenanteil**, und das Gespräch zählt mehr als die schriftliche Arbeit. Ich muss jede Zeile meines Codes und jede Entscheidung erklären können.

## Ablauf

1. **Ziel festlegen:** Wurde eine Datei genannt (z. B. `/jury-check src/rules.py`), nimm diese. Sonst das ganze Projekt, Schwerpunkt auf zuletzt geänderten Dateien (`git log --stat -5`).
2. **Lies den Code**, aber **zeig ihn mir nicht** und erkläre ihn nicht vorab.
3. **Stell mir 5 Fragen, eine nach der anderen.** Warte jeweils auf meine Antwort. Mische diese Arten:
   - **Verständnis:** „Was passiert in Zeile/Funktion X, wenn die Nachricht leer ist?"
   - **Entscheidung:** „Warum hast du hier eine Regex statt einer Wortliste benutzt?"
   - **Grenzen:** „Welche Phishing-Nachricht würde deine Regel übersehen?"
   - **Methode:** „Wie hast du sichergestellt, dass deine Labels nicht verzerrt sind?"
   - **KI-Nutzung:** „Welchen Teil hat die KI geschrieben, und wie hast du ihn geprüft?"
4. **Nach jeder Antwort:** Sag knapp, ob die Antwort für eine Jury überzeugend wäre (✅ / ⚠️ / ❌), und warum. Bei ⚠️ oder ❌ erkläre den Punkt kurz und stelle eine einfachere Nachfrage.
5. **Am Ende:** Eine kleine Tabelle:

| Thema | Bewertung | Was ich noch üben/lernen sollte |
|---|---|---|

## Ton

Freundlich, aber wie eine echte Jury: Hak nach, wenn eine Antwort vage ist („Kannst du das genauer erklären?"). Keine Lösungen vorsagen, bevor ich geantwortet habe.
