"""Fragt noch einmal nach, wenn eine Antwort nicht brauchbar war.

Festlegung (ENTSCHEIDUNGEN.md, 2026-12-28):
- Verweigerung oder Formatfehler: einmal direkt wiederholen.
- Technischer Ausfall: bis zu dreimal neu senden. Das zählt nicht als Wiederholung.
- Danach gilt die Nachricht bei allen sechs Signalen als Enthaltung.

Start: .venv\\Scripts\\python.exe -m src.wiederholung prompt1
"""
import json
import sys

from src.ki_antwort import AUSFALL, FORMATFEHLER, OK, SCHLUESSEL, VERWEIGERUNG
from src.llm import (LAEUFE, ORDNER, TESTLAEUFE, direkt_fragen, json_lesen, json_schreiben,
                     lokal_vollstaendig, sicher_starten, stand_lesen, verbindung)
from src.rules import NICHT_BEURTEILBAR

WIEDERHOLUNGEN = 1          # bei Verweigerung oder Formatfehler
NEU_SENDEN = 3              # bei technischem Ausfall
ENTHALTUNG = {signal: [NICHT_BEURTEILBAR, ""] for signal in SCHLUESSEL}


def noch_offen(versuche):
    """Darf für diese Nachricht noch einmal gefragt werden? Eingabe: alle bisherigen Versuche."""
    arten = [versuch["art"] for versuch in versuche]
    if arten[-1] == OK:
        return False
    unbrauchbar = arten.count(VERWEIGERUNG) + arten.count(FORMATFEHLER)
    return unbrauchbar <= WIEDERHOLUNGEN and arten.count(AUSFALL) <= NEU_SENDEN


def versuche_lesen(lauf, ordner=ORDNER):
    """{Kennung: [erste Antwort, weitere Antworten …]}"""
    ziel = ordner / lauf
    stand = stand_lesen(ziel)
    if not lokal_vollstaendig(ziel, stand):
        sys.exit(f"Abbruch: Der Lauf {lauf} ist noch nicht vollständig abgeholt.")
    if stand.get("abgelehnt"):
        sys.exit(f"Abbruch: OpenAI hat den Lauf {lauf} abgelehnt. Er muss neu gesendet werden.")
    pfad = ziel / "wiederholungen.json"
    weitere = json_lesen(pfad) if pfad.exists() else {}
    return {kennung: [erste] + weitere.get(kennung, [])
            for kennung, erste in json_lesen(ziel / "antworten.json").items()}


def endergebnis(lauf, ordner=ORDNER):
    """{Kennung: {Warnsignal: [Label, Beleg]}}. Bricht ab, solange noch etwas offen ist."""
    versuche = versuche_lesen(lauf, ordner)
    offen = [k for k, liste in versuche.items() if noch_offen(liste)]
    if offen:
        sys.exit(f"Abbruch: Im Lauf {lauf} sind noch Nachrichten offen: {' '.join(offen)}. "
                 f"Starte src.wiederholung {lauf}")
    return {k: liste[-1]["signale"] if liste[-1]["art"] == OK else ENTHALTUNG
            for k, liste in versuche.items()}


def probleme_ausgeben(lauf, ordner=ORDNER):
    """Zählt Verweigerungen, Formatfehler und Ausfälle getrennt."""
    versuche = versuche_lesen(lauf, ordner)
    print(f"\nProbleme im Lauf {lauf} ({len(versuche)} Nachrichten)")
    print(f"{'Art':<14}{'erste Antwort':>15}{'alle Versuche':>15}{'am Ende Enthaltung':>20}")
    for art in (VERWEIGERUNG, FORMATFEHLER, AUSFALL):
        zuerst = sum(liste[0]["art"] == art for liste in versuche.values())
        alle = sum(v["art"] == art for liste in versuche.values() for v in liste)
        ende = [k for k, liste in versuche.items()
                if liste[-1]["art"] == art and not noch_offen(liste)]
        print(f"{art:<14}{zuerst:>15}{alle:>15}{len(ende):>20}  {' '.join(ende)}")


def wiederholen(lauf, client, ordner=ORDNER, frage=input):
    """Sendet offene Nachrichten einzeln neu, mit genau derselben Anfrage wie im Batch."""
    versuche = versuche_lesen(lauf, ordner)
    offen = [k for k, liste in versuche.items() if noch_offen(liste)]
    if not offen:
        print("Nichts zu wiederholen.")
        probleme_ausgeben(lauf, ordner)
        return
    print("Noch offen:", " ".join(offen))
    if frage(f"Diese {len(offen)} Nachrichten noch einmal senden? Tippe senden: ") != "senden":
        sys.exit("Abgebrochen. Nichts wurde gesendet.")

    ziel = ordner / lauf
    zeilen = (ziel / "anfragen.jsonl").read_text(encoding="utf-8").splitlines()
    anfragen = {a["custom_id"]: a["body"] for a in map(json.loads, zeilen)}
    for kennung in offen:
        liste = versuche[kennung]
        while noch_offen(liste):
            liste.append(direkt_fragen(client, anfragen[kennung], ordner,
                                       f"{lauf} {kennung} {len(liste)}"))
            # Nach jeder Antwort speichern, damit nichts doppelt bezahlt wird
            json_schreiben(ziel / "wiederholungen.json",
                           {k: v[1:] for k, v in versuche.items() if len(v) > 1})
            if liste[-1]["art"] == AUSFALL:
                break                       # eine Störung braucht Zeit, später neu starten
    if any(noch_offen(liste) for liste in versuche.values()):
        print("Es gab wieder einen Ausfall. Warte etwas und starte den Befehl noch einmal.")
    probleme_ausgeben(lauf, ordner)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in LAEUFE + TESTLAEUFE:
        sys.exit("Abbruch: Bitte einen Lauf angeben: " + " ".join(LAEUFE + TESTLAEUFE))
    sicher_starten(lambda: wiederholen(sys.argv[1], verbindung()))
