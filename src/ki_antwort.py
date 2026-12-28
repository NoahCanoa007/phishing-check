"""Liest die Antworten des Sprachmodells und prüft ihr Format.

Jede Antwort bekommt genau eine Art:
- ok            sechs Signale mit Label und Beleg
- verweigerung  das Modell oder der Filter des Anbieters lehnt ab
- formatfehler  die Antwort ist abgeschnitten oder anders aufgebaut als verlangt
- ausfall       technischer Fehler, es gibt keine Antwort des Modells

Meldungen nennen nie den Inhalt einer Nachricht oder Antwort.
"""
import json
import re

from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

OK, VERWEIGERUNG, FORMATFEHLER, AUSFALL = "ok", "verweigerung", "formatfehler", "ausfall"
LABELS = (VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR)

# Name des Warnsignals in den Tabellen -> Name im JSON
SCHLUESSEL = {
    "Zeitdruck": "zeitdruck",
    "Drohung": "drohung",
    "Dateneingabe/Login": "dateneingabe_login",
    "Anrede": "unpersoenliche_anrede",
    "Gewinn": "gewinn",
    "Rechtschreibung": "rechtschreibung",
}


def signale_lesen(text):
    """Macht aus dem JSON-Text {Warnsignal: [Label, Beleg]}. Bei falschem Aufbau: None.

    „vorhanden“ ohne Beleg ist erlaubt: Das Label zählt, der Beleg gilt als nicht gefunden.
    """
    try:
        daten = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(daten, dict) or set(daten) != set(SCHLUESSEL.values()):
        return None
    signale = {}
    for signal, name in SCHLUESSEL.items():
        eintrag = daten[name]
        if not isinstance(eintrag, dict) or set(eintrag) != {"label", "beleg"}:
            return None
        if eintrag["label"] not in LABELS or not isinstance(eintrag["beleg"], str):
            return None
        signale[signal] = [eintrag["label"], eintrag["beleg"]]
    return signale


def kurzer_grund(wert):
    """Gibt nur einfache Fehlercodes weiter, z. B. „batch_expired“, nie ganze Sätze."""
    if isinstance(wert, str) and re.fullmatch(r"[a-z0-9_]{1,50}", wert):
        return wert
    return "unbekannt"


def antwort_einordnen(koerper):
    """Ordnet eine Antwort des Modells ein. Ausgabe: (Art, Grund, Signale)"""
    status = koerper.get("status")
    if status == "incomplete":
        grund = kurzer_grund((koerper.get("incomplete_details") or {}).get("reason"))
        return (VERWEIGERUNG if grund == "content_filter" else FORMATFEHLER), grund, None
    if status != "completed":
        return AUSFALL, kurzer_grund((koerper.get("error") or {}).get("code")), None

    # Die Antwort besteht aus Teilen. Wichtig sind nur Text und Ablehnung.
    text = ""
    for eintrag in koerper.get("output") or []:
        if eintrag.get("type") != "message":        # z. B. das „Nachdenken“ des Modells
            continue
        for teil in eintrag.get("content") or []:
            if teil.get("type") == "refusal":
                return VERWEIGERUNG, "refusal", None
            if teil.get("type") == "output_text":
                text += teil.get("text") or ""
    signale = signale_lesen(text)
    if signale is None:
        return FORMATFEHLER, "aufbau", None
    return OK, "", signale


def zeile_lesen(zeile):
    """Liest eine Zeile der Ergebnis- oder Fehlerdatei. Ausgabe: (Kennung, Eintrag)"""
    daten = json.loads(zeile)
    antwort = daten.get("response") or {}
    koerper = antwort.get("body") or {}
    if daten.get("error") or antwort.get("status_code") != 200:
        fehler = daten.get("error") or koerper.get("error") or {}
        art, grund, signale = AUSFALL, kurzer_grund(fehler.get("code")), None
    else:
        art, grund, signale = antwort_einordnen(koerper)
    return daten.get("custom_id"), {
        "art": art,
        "grund": grund,
        "signale": signale,
        "modell": koerper.get("model"),
        "verbrauch": koerper.get("usage"),          # Anzahl der Tokens
    }
