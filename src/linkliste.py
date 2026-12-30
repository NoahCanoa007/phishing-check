"""Prüft die Testliste der Links auf Tippfehler. Beurteilt keinen Link und ändert keine Datei.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, „Links: Entscheidungen“.
Die Liste privat/links.csv hat die Spalten sichtbar;ziel;label. Ausgegeben werden nur
Anzahlen und Zeilennummern, nie ein Text oder eine Adresse. Kein Link wird geöffnet.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.linkliste
    src.linkliste pruefsumme     zusätzlich die Prüfsumme, nur ohne Fehler
"""
import hashlib
import sys
from pathlib import Path
from urllib.parse import urlsplit

LISTE = Path("privat") / "links.csv"
KOPF = "sichtbar;ziel;label"
HARMLOS = "harmlos"
VERDAECHTIG = "verdächtig"


def ist_webadresse(ziel):
    """Beginnt das Ziel mit http:// oder https:// und steht danach eine Domain mit Punkt?"""
    if " " in ziel:
        return False
    try:
        # urlsplit zerlegt eine Adresse in ihre Teile, ohne sie aufzurufen
        teile = urlsplit(ziel)
        return teile.scheme in ("http", "https") and "." in (teile.hostname or "")
    except ValueError:                                  # kaputte Adresse
        return False


def fehler_finden(felder):
    """Ausgabe: der Grund, wenn mit der Zeile etwas nicht stimmt, sonst None"""
    if len(felder) != 3:
        return "Es müssen genau 3 Spalten sein (kein Semikolon im Text)"
    if any(feld != feld.strip() for feld in felder):
        return "Leerzeichen am Anfang oder Ende einer Spalte"
    sichtbar, ziel, label = felder
    if sichtbar == "":
        return "sichtbar ist leer"
    if not ist_webadresse(ziel):
        return "ziel ist keine vollständige Adresse mit https:// oder http://"
    if label not in (HARMLOS, VERDAECHTIG):
        return "Label muss harmlos oder verdächtig sein"
    return None


def liste_lesen(pfad=LISTE):
    """Liest die Liste und sammelt Tippfehler, statt beim ersten abzubrechen.

    Ausgabe: (Einträge, Fehler)
        Einträge: Liste von (Zeilennummer, sichtbar, ziel, label)
        Fehler:   Liste von (Zeilennummer, Grund), ohne den Inhalt der Zeile
    """
    if not pfad.exists():
        sys.exit(f"Abbruch: {pfad} gibt es nicht.")
    try:
        # utf-8-sig liest auch Dateien richtig, die mit „UTF-8 mit BOM“ gespeichert sind
        zeilen = pfad.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        sys.exit("Abbruch: Bitte im Editor über „Speichern unter“ die Codierung UTF-8 wählen.")
    if not zeilen or zeilen[0] != KOPF:
        sys.exit(f"Abbruch: Die erste Zeile muss genau so lauten: {KOPF}")

    eintraege, fehler = [], []
    for nr, zeile in enumerate(zeilen[1:], start=2):
        if zeile.strip(" ;") == "":
            continue                                    # leere Zeile
        felder = zeile.split(";")
        grund = fehler_finden(felder)
        if grund is None:
            eintraege.append((nr, *felder))
        else:
            fehler.append((nr, grund))
    return eintraege, fehler


def doppelte(eintraege):
    """Gleicher Text und gleiches Ziel. Ausgabe: Liste von (Zeile, Zeile des ersten Vorkommens)"""
    erste, ergebnis = {}, []
    for nr, sichtbar, ziel, _label in eintraege:
        paar = (sichtbar.lower(), ziel.lower())
        if paar in erste:
            ergebnis.append((nr, erste[paar]))
        else:
            erste[paar] = nr
    return ergebnis


def liste_pruefen(pfad=LISTE):
    """Zeigt Anzahlen und Zeilennummern. Ausgabe: True, wenn alles stimmt."""
    eintraege, fehler = liste_lesen(pfad)
    print(f"Gültige Einträge: {len(eintraege)}")
    for label in (VERDAECHTIG, HARMLOS):
        print(f"  {label}: {sum(e[3] == label for e in eintraege)}")
    print(f"Fehler: {len(fehler)}")
    for nr, grund in fehler:
        print(f"  Zeile {nr}: {grund}")
    doppelt = doppelte(eintraege)
    print(f"Doppelt: {len(doppelt)}")
    for nr, erste in doppelt:
        print(f"  Zeile {nr} ist gleich wie Zeile {erste}")
    return bool(eintraege) and not fehler and not doppelt


def main(argumente, pfad=LISTE):
    """Ausgabe: True, wenn die Liste in Ordnung ist."""
    if argumente not in ([], ["pruefsumme"]):
        sys.exit("Befehl: ohne Zusatz oder mit pruefsumme")
    in_ordnung = liste_pruefen(pfad)
    print("Ergebnis: " + ("in Ordnung" if in_ordnung else "bitte noch einmal ansehen"))
    if argumente and in_ordnung:
        print("SHA-256:", hashlib.sha256(pfad.read_bytes()).hexdigest())
    elif argumente:
        print("Keine Prüfsumme, solange etwas nicht stimmt.")
    return in_ordnung


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
