"""Prompt und JSON-Format für das Sprachmodell.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-28, „Sprachmodell“ und „Sprachmodell:
Wechsel zu OpenAI“. Das Codebuch wird direkt aus WARNSIGNALE.md gelesen. So steht
im Prompt genau die Fassung, die auch für die Labels gilt.
"""
from pathlib import Path

CODEBUCH = Path("WARNSIGNALE.md")


def codebuch_lesen(pfad=CODEBUCH):
    """Gibt die allgemeinen Regeln und die Abschnitte 1 bis 6 des Codebuchs zurück."""
    text = pfad.read_text(encoding="utf-8")
    anfang = text.index("## Allgemeine Regeln")
    ende = text.index("## Getrennte Prüfpunkte")            # Abschnitte 7 und 8 bleiben weg
    return text[anfang:ende].strip()


def prompt_bauen(betreff, text):
    """Baut aus Betreff und Nachrichtentext den vollständigen Prompt (ein Text)."""
    # TODO(human): Schreibe hier deinen Prompt. Hinweise, keine Lösung:
    # - Den Codebuch-Teil bekommst du mit codebuch_lesen().
    # - Was ist die Aufgabe? Was soll das Modell je Signal zurückgeben, und wie
    #   sieht ein guter Beleg aus (Codebuch, src/evidence.py)?
    # - Woran erkennt das Modell, wo deine Anweisung endet und die Nachricht
    #   beginnt? Eine Nachricht kann selbst Aufforderungen enthalten.
    # - Stell alles, was immer gleich ist, an den Anfang und die Nachricht ans
    #   Ende. Gleiche Anfänge rechnet der Anbieter günstiger ab.
    # - Sagst du dem Modell, dass es um Phishing geht? Überleg dir, was dafür und
    #   was dagegen spricht.
    # - Kein Beispiel aus deinen Mails verwenden.
    raise NotImplementedError("Der Prompt fehlt noch (src/prompt.py, prompt_bauen).")


# TODO(human): Lege hier das JSON-Format fest (ein „JSON Schema“ als Wörterbuch).
# Hinweise, keine Lösung:
# - Schon entschieden: Je Signal gibt es ein Label und einen Beleg, wie bei den Regeln.
# - Das Einlesen (src/ki_antwort.py) erwartet deshalb ein Objekt mit den sechs Namen
#   aus SCHLUESSEL. Hinter jedem Namen steht ein Objekt mit "label" und "beleg".
#   Möchtest du es anders aufbauen, sag Bescheid, dann passe ich das Einlesen an.
# - Bei „label“ sind nur drei Wörter erlaubt. Such in der Doku nach "enum".
# - OpenAI verlangt bei jedem Objekt "additionalProperties": False und alle Felder
#   in "required".
# - Doku: https://developers.openai.com/api/docs/guides/structured-outputs
JSON_FORMAT = None
