"""Misst die Link-Regel an privat/links.csv, genau einmal. Gesucht wird „verdächtig“.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, „Links“, 7A.
Gerechnet wird mit den eingefrorenen Formeln aus src/evaluate.py. Kein Link wird geöffnet.

Befehl: .venv\\Scripts\\python.exe -m src.linkmessung messen
"""
import hashlib
import subprocess
import sys
from pathlib import Path

from src.domains import bekannte_lesen
from src.evaluate import abdeckung, f1, faelle_sortieren, precision, recall
from src.linkliste import HARMLOS, LISTE, VERDAECHTIG, liste_lesen
from src.links import pruefe_link
from src.messung import zahl
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

# Prüfsumme der Liste, festgehalten vor dem Regel-Code
PRUEFSUMME = "8ae0e5ecdaf36ace126ed31784099b9db8548951b2726026fd5de8cc9dd3c8df"
# In privat/, weil die Ausgabe alle Links der Liste enthält
ERGEBNIS = Path("privat") / "links_ausgabe.txt"
# Diese Dateien müssen vor der Messung genau so auf GitHub stehen
FEST = ("src/links.py", "src/linkmessung.py", "src/linkliste.py",
        "src/domains.py", "src/domainlisten.py", "data/bekannte_domains.csv")
# Die Formeln kennen nur „vorhanden“ und „nicht vorhanden“
UEBERSETZT = {VERDAECHTIG: VORHANDEN, HARMLOS: NICHT_VORHANDEN,
              NICHT_BEURTEILBAR: NICHT_BEURTEILBAR}


def messen(eintraege, bekannte):
    """Prüft jeden Link und zählt. Die Regel bekommt nie das Label.

    Eingabe: Liste von (Zeilennummer, sichtbar, Ziel, Label)
    Ausgabe: (sortierte Fälle, {Zeilennummer: (Ergebnis, Grund)})
    """
    ergebnisse = {nr: pruefe_link(sichtbar, ziel, bekannte)
                  for nr, sichtbar, ziel, _label in eintraege}
    faelle = faelle_sortieren(
        {nr: UEBERSETZT[label] for nr, _sichtbar, _ziel, label in eintraege},
        {nr: UEBERSETZT[ergebnis] for nr, (ergebnis, _grund) in ergebnisse.items()})
    return faelle, ergebnisse


def bericht(eintraege, bekannte):
    """Ausgabe: alle Zahlen und danach jeder Link mit Label, Ergebnis und Grund, als Text"""
    faelle, ergebnisse = messen(eintraege, bekannte)
    tp, fp, fn, tn = (len(faelle[gruppe]) for gruppe in ("tp", "fp", "fn", "tn"))
    zeilen = [
        f"Links: {len(eintraege)}",
        f"TP {tp}, FP {fp}, FN {fn}, TN {tn}",
        f"Precision {zahl(precision(tp, fp))}, Recall {zahl(recall(tp, fn))}, "
        f"F1 {zahl(f1(tp, fp, fn))}",
        f"Enthaltungen: {len(faelle['enthaltung'])}, Abdeckung {zahl(abdeckung(faelle))}",
        "",
    ]
    for nr, sichtbar, ziel, label in eintraege:
        ergebnis, grund = ergebnisse[nr]
        zeichen = "  " if ergebnis == label else "! "       # „!“ heißt: nicht wie das Label
        zeilen.append(f"{zeichen}Zeile {nr}: {sichtbar} -> {ziel}")
        zeilen.append(f"      Label {label}, Regel {ergebnis} ({grund})")
    return "\n".join(zeilen)


def veroeffentlicht_pruefen(projekt=Path(".")):
    """Bricht ab, wenn Regel, Messprogramm und Domainliste nicht genau so auf GitHub stehen."""
    for datei in FEST:
        for befehl in (["cat-file", "-e", f"origin/main:{datei}"],
                       ["diff", "--quiet", "origin/main", "--", datei]):
            if subprocess.run(["git", *befehl], cwd=projekt, capture_output=True).returncode != 0:
                sys.exit(f"Abbruch: {datei} ist nicht genau so veröffentlicht. Zuerst pushen.")


def einmal_messen(bekannte, pfad=LISTE, ziel=ERGEBNIS, pruefsumme=PRUEFSUMME):
    """Misst die Liste genau einmal und speichert die Ausgabe."""
    if ziel.exists():
        sys.exit("Abbruch: Die Liste wurde schon gemessen. Das Ergebnis bleibt.")
    if hashlib.sha256(pfad.read_bytes()).hexdigest() != pruefsumme:
        sys.exit("Abbruch: Die Liste hat eine andere Prüfsumme als festgehalten.")
    eintraege, fehler = liste_lesen(pfad)
    if fehler:
        sys.exit("Abbruch: Die Liste enthält Formatfehler. Bitte zuerst src.linkliste starten.")
    text = bericht(eintraege, bekannte)
    ziel.write_text(text + "\n", encoding="utf-8")
    return text


if __name__ == "__main__":
    if sys.argv[1:] != ["messen"]:
        sys.exit("Befehl: messen")
    veroeffentlicht_pruefen()
    print(einmal_messen(bekannte_lesen()))
