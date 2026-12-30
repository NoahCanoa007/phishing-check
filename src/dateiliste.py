"""Prüft die Testliste der Dateinamen auf Tippfehler. Beurteilt keinen Namen, ändert keine Datei.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, „Dateianhänge: Entscheidungen“.
Die Liste privat/dateinamen.csv hat die Spalten dateiname;label. Ausgegeben werden nur
Anzahlen und Zeilennummern, nie ein Dateiname. Es sind nur Namen, keine echten Dateien.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.dateiliste
    src.dateiliste pruefsumme     zusätzlich die Prüfsumme, nur ohne Fehler
"""
import hashlib
import sys
from pathlib import Path

LISTE = Path("privat") / "dateinamen.csv"
KOPF = "dateiname;label"
HARMLOS = "harmlos"
GEFAEHRLICH = "gefährlich"
VERBOTEN = '\\/:*?"<>|\t'       # diese Zeichen erlaubt Windows in Dateinamen nicht


def fehler_finden(felder):
    """Ausgabe: der Grund, wenn mit der Zeile etwas nicht stimmt, sonst None"""
    if len(felder) != 2:
        return "Es müssen genau 2 Spalten sein (kein Semikolon im Namen)"
    dateiname, label = felder
    if dateiname.strip() == "":
        return "dateiname ist leer"
    if any(zeichen in dateiname for zeichen in VERBOTEN):
        return "Zeichen, das Windows in Dateinamen nicht erlaubt (z. B. / : ? oder Anführungszeichen)"
    if label not in (HARMLOS, GEFAEHRLICH):
        return "Label muss harmlos oder gefährlich sein, ohne Leerzeichen davor oder danach"
    return None


def liste_lesen(pfad=LISTE):
    """Liest die Liste und sammelt Tippfehler, statt beim ersten abzubrechen.

    Der Dateiname bleibt genau so, wie er dasteht, auch mit mehreren Leerzeichen.
    Ausgabe: (Einträge, Fehler)
        Einträge: Liste von (Zeilennummer, Dateiname, Label)
        Fehler:   Liste von (Zeilennummer, Grund), ohne den Inhalt der Zeile
    """
    if not pfad.exists():
        sys.exit(f"Abbruch: {pfad} gibt es nicht.")
    try:
        # utf-8-sig liest auch Dateien richtig, die mit „UTF-8 mit BOM“ gespeichert sind
        zeilen = pfad.read_text(encoding="utf-8-sig").split("\n")
    except UnicodeDecodeError:
        sys.exit("Abbruch: Bitte im Editor über „Speichern unter“ die Codierung UTF-8 wählen.")
    if zeilen[0] != KOPF:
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
    """Gleicher Name, Groß- und Kleinschreibung egal. Ausgabe: Liste von (Zeile, erste Zeile)"""
    erste, ergebnis = {}, []
    for nr, dateiname, _label in eintraege:
        name = dateiname.lower()
        if name in erste:
            ergebnis.append((nr, erste[name]))
        else:
            erste[name] = nr
    return ergebnis


def liste_pruefen(pfad=LISTE):
    """Zeigt Anzahlen und Zeilennummern. Ausgabe: True, wenn alles stimmt."""
    eintraege, fehler = liste_lesen(pfad)
    print(f"Gültige Einträge: {len(eintraege)}")
    for label in (GEFAEHRLICH, HARMLOS):
        print(f"  {label}: {sum(e[2] == label for e in eintraege)}")
    print(f"Fehler: {len(fehler)}")
    for nr, grund in fehler:
        print(f"  Zeile {nr}: {grund}")
    doppelt = doppelte(eintraege)
    print(f"Doppelt: {len(doppelt)}")
    for nr, erste in doppelt:
        print(f"  Zeile {nr} ist gleich wie Zeile {erste}")
    # Kein Fehler, denn das kann ein absichtlicher Trick sein (6B)
    for nr, dateiname, _label in eintraege:
        if dateiname != dateiname.strip():
            print(f"Hinweis: Zeile {nr} hat ein Leerzeichen am Rand des Namens. Absicht?")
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
