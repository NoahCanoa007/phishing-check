"""Freigabeliste: Nur Nachrichten, deren Kennung hier steht, dürfen gesendet werden.

Ich prüfe jede Nachricht selbst auf persönliche Angaben und trage sie danach ein.
Die Liste liegt in privat/ und enthält nur Kennungen, eine pro Zeile.

Stand ansehen:   .venv\\Scripts\\python.exe -m src.freigabe
Eintragen:       .venv\\Scripts\\python.exe -m src.freigabe N01 N02
"""
import sys
from pathlib import Path

from src.messung import ANZAHL_NACHRICHTEN, KENNUNG, MAPPE, mappe_lesen

LISTE = Path("privat") / "freigabe_entwicklung.txt"


def gibt_es(kennung, bekannte):
    """Mit bekannte=None wird nur geprüft, ob das wie eine Kennung aussieht."""
    return bool(KENNUNG.fullmatch(kennung)) and (bekannte is None or kennung in bekannte)


def freigabe_lesen(pfad, bekannte):
    """Gibt die freigegebenen Kennungen zurück. Ohne Datei ist nichts freigegeben."""
    if not pfad.exists():
        return []
    freigegeben = []
    # utf-8-sig liest auch Dateien richtig, die der Windows-Editor gespeichert hat
    for nr, zeile in enumerate(pfad.read_text(encoding="utf-8-sig").splitlines(), start=1):
        kennung = zeile.strip()
        if kennung == "":
            continue
        if not gibt_es(kennung, bekannte):
            sys.exit(f"Abbruch: Freigabeliste, Zeile {nr}: Diese Kennung gibt es nicht.")
        if kennung not in freigegeben:
            freigegeben.append(kennung)
    return freigegeben


def freigeben(neue, pfad, bekannte):
    """Trägt Kennungen in die Liste ein. Ist eine falsch, wird nichts eingetragen."""
    for kennung in neue:
        if not gibt_es(kennung, bekannte):
            sys.exit("Abbruch: Mindestens eine Kennung gibt es nicht. Nichts wurde eingetragen.")
    liste = freigabe_lesen(pfad, bekannte)
    for kennung in neue:
        if kennung not in liste:
            liste.append(kennung)
    pfad.write_text("\n".join(liste) + "\n", encoding="utf-8")


def stand_zeigen(pfad, bekannte):
    freigegeben = freigabe_lesen(pfad, bekannte)
    offen = [k for k in bekannte if k not in freigegeben]
    print(f"Freigegeben: {len(freigegeben)} von {len(bekannte)}")
    print("Nicht freigegeben:", " ".join(offen) or "keine")


if __name__ == "__main__":
    nachrichten, _labels = mappe_lesen(MAPPE, ANZAHL_NACHRICHTEN)
    if len(sys.argv) > 1:                   # hinter dem Befehl stehen Kennungen
        freigeben(sys.argv[1:], LISTE, nachrichten)
    stand_zeigen(LISTE, nachrichten)
