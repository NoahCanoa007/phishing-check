"""Misst die Dateinamen-Regel an privat/dateinamen.csv, genau einmal. Gesucht wird „gefährlich“.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, „Dateianhänge“.
Gerechnet wird mit den eingefrorenen Formeln aus src/evaluate.py. Keine Datei wird geöffnet
außer der Testliste.

Befehl: .venv\\Scripts\\python.exe -m src.dateimessung messen
"""
import hashlib
import subprocess
import sys
from pathlib import Path

from src.dateiliste import GEFAEHRLICH, HARMLOS, LISTE, liste_lesen
from src.evaluate import abdeckung, f1, faelle_sortieren, precision, recall
from src.files import pruefe_dateiname
from src.messung import zahl
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

# Prüfsumme der Liste, festgehalten vor dem Regel-Code
PRUEFSUMME = "0e47e272faec93e68a953d915732aa58a72410650266a9b1a0977fe01a563a51"
# In privat/, weil die Ausgabe alle Namen der Liste enthält
ERGEBNIS = Path("privat") / "dateinamen_ausgabe.txt"
# Diese Dateien müssen vor der Messung genau so auf GitHub stehen
FEST = ("src/files.py", "src/dateimessung.py", "src/dateiliste.py")
# Die Formeln kennen nur „vorhanden“ und „nicht vorhanden“
UEBERSETZT = {GEFAEHRLICH: VORHANDEN, HARMLOS: NICHT_VORHANDEN,
              NICHT_BEURTEILBAR: NICHT_BEURTEILBAR}


def messen(eintraege):
    """Prüft jeden Namen und zählt. Die Regel bekommt nie das Label.

    Eingabe: Liste von (Zeilennummer, Dateiname, Label)
    Ausgabe: (sortierte Fälle, {Zeilennummer: (Ergebnis, Grund)})
    """
    ergebnisse = {nr: pruefe_dateiname(dateiname) for nr, dateiname, _label in eintraege}
    faelle = faelle_sortieren(
        {nr: UEBERSETZT[label] for nr, _dateiname, label in eintraege},
        {nr: UEBERSETZT[ergebnis] for nr, (ergebnis, _grund) in ergebnisse.items()})
    return faelle, ergebnisse


def bericht(eintraege):
    """Ausgabe: alle Zahlen und danach jeder Name mit Label, Ergebnis und Grund, als Text"""
    faelle, ergebnisse = messen(eintraege)
    tp, fp, fn, tn = (len(faelle[gruppe]) for gruppe in ("tp", "fp", "fn", "tn"))
    zeilen = [
        f"Dateinamen: {len(eintraege)}",
        f"TP {tp}, FP {fp}, FN {fn}, TN {tn}",
        f"Precision {zahl(precision(tp, fp))}, Recall {zahl(recall(tp, fn))}, "
        f"F1 {zahl(f1(tp, fp, fn))}",
        f"Enthaltungen: {len(faelle['enthaltung'])}, Abdeckung {zahl(abdeckung(faelle))}",
        "",
    ]
    for nr, dateiname, label in eintraege:
        ergebnis, grund = ergebnisse[nr]
        zeichen = "  " if ergebnis == label else "! "       # „!“ heißt: nicht wie das Label
        # Die Klammern zeigen auch Leerzeichen am Rand des Namens
        zeilen.append(f"{zeichen}Zeile {nr}: [{dateiname}]")
        zeilen.append(f"      Label {label}, Regel {ergebnis} ({grund})")
    return "\n".join(zeilen)


def veroeffentlicht_pruefen(projekt=Path(".")):
    """Bricht ab, wenn Regel, Messprogramm und Einlesen nicht genau so auf GitHub stehen."""
    for datei in FEST:
        for befehl in (["cat-file", "-e", f"origin/main:{datei}"],
                       ["diff", "--quiet", "origin/main", "--", datei]):
            if subprocess.run(["git", *befehl], cwd=projekt, capture_output=True).returncode != 0:
                sys.exit(f"Abbruch: {datei} ist nicht genau so veröffentlicht. Zuerst pushen.")


def einmal_messen(pfad=LISTE, ziel=ERGEBNIS, pruefsumme=PRUEFSUMME):
    """Misst die Liste genau einmal und speichert die Ausgabe."""
    if ziel.exists():
        sys.exit("Abbruch: Die Liste wurde schon gemessen. Das Ergebnis bleibt.")
    if hashlib.sha256(pfad.read_bytes()).hexdigest() != pruefsumme:
        sys.exit("Abbruch: Die Liste hat eine andere Prüfsumme als festgehalten.")
    eintraege, fehler = liste_lesen(pfad)
    if fehler:
        sys.exit("Abbruch: Die Liste enthält Formatfehler. Bitte zuerst src.dateiliste starten.")
    text = bericht(eintraege)
    ziel.write_text(text + "\n", encoding="utf-8")
    return text


if __name__ == "__main__":
    if sys.argv[1:] != ["messen"]:
        sys.exit("Befehl: messen")
    veroeffentlicht_pruefen()
    print(einmal_messen())
