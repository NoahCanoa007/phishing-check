"""Misst die Domain-Prüfung an einer Testliste. Gesucht wird „lookalike“.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, 9B, 10B und 11A.
Gerechnet wird mit den eingefrorenen Formeln aus src/evaluate.py.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.domainmessung alt     data/domains.csv
    src.domainmessung neu     privat/domains_neu.csv, genau einmal, wenn die Regel feststeht
"""
import hashlib
import subprocess
import sys
from pathlib import Path

from src.domainlisten import ALT, NEU, liste_lesen
from src.domains import ECHT, LOOKALIKE, bekannte_lesen, pruefe_domain
from src.evaluate import abdeckung, f1, faelle_sortieren, precision, recall
from src.messung import zahl
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

# Prüfsumme der zweiten Liste, festgehalten vor dem Regel-Code
PRUEFSUMME_NEU = "8fc0e3ed4705bc360c0fb4969f9e4b7881dfd92155de9aa88e58128d81c1abbc"
# In privat/, weil die Ausgabe alle Domains der zweiten Liste enthält
ERGEBNIS_NEU = Path("privat") / "domains_neu_ausgabe.txt"
# Diese Dateien müssen vor der Messung mit „neu“ genau so auf GitHub stehen
FEST = ("src/domains.py", "src/domainlisten.py", "src/domainmessung.py",
        "data/bekannte_domains.csv")
# Die Formeln kennen nur „vorhanden“ und „nicht vorhanden“
UEBERSETZT = {LOOKALIKE: VORHANDEN, ECHT: NICHT_VORHANDEN, NICHT_BEURTEILBAR: NICHT_BEURTEILBAR}


def messen(eintraege, bekannte):
    """Prüft jede Domain und zählt. Die Regel bekommt nie das Label.

    Eingabe: Liste von (Zeilennummer, Domain, Label)
    Ausgabe: (sortierte Fälle, {Domain: (Ergebnis, Grund)})
    """
    ergebnisse = {domain: pruefe_domain(domain, bekannte) for _nr, domain, _label in eintraege}
    faelle = faelle_sortieren(
        {domain: UEBERSETZT[label] for _nr, domain, label in eintraege},
        {domain: UEBERSETZT[ergebnis] for domain, (ergebnis, _grund) in ergebnisse.items()})
    return faelle, ergebnisse


def bericht(eintraege, bekannte):
    """Ausgabe: alle Zahlen und danach jede Domain mit Label, Ergebnis und Grund, als Text"""
    faelle, ergebnisse = messen(eintraege, bekannte)
    tp, fp, fn, tn = (len(faelle[gruppe]) for gruppe in ("tp", "fp", "fn", "tn"))
    zeilen = [
        f"Domains: {len(eintraege)}",
        f"TP {tp}, FP {fp}, FN {fn}, TN {tn}",
        f"Precision {zahl(precision(tp, fp))}, Recall {zahl(recall(tp, fn))}, "
        f"F1 {zahl(f1(tp, fp, fn))}",
        f"Enthaltungen: {len(faelle['enthaltung'])}, Abdeckung {zahl(abdeckung(faelle))}",
        "",
    ]
    for _nr, domain, label in eintraege:
        ergebnis, grund = ergebnisse[domain]
        zeichen = "  " if ergebnis == label else "! "       # „!“ heißt: nicht wie das Label
        zeilen.append(f"{zeichen}{domain:<32}{label:<11}{ergebnis:<19}{grund}")
    return "\n".join(zeilen)


def liste_laden(pfad):
    eintraege, fehler = liste_lesen(pfad, ["domain", "label"])
    if fehler:
        sys.exit("Abbruch: Die Liste enthält Formatfehler. Bitte zuerst src.domainlisten starten.")
    return eintraege


def veroeffentlicht_pruefen(projekt=Path(".")):
    """Bricht ab, wenn Regel, Messprogramm und Listen nicht genau so auf GitHub stehen."""
    for datei in FEST:
        for befehl in (["cat-file", "-e", f"origin/main:{datei}"],
                       ["diff", "--quiet", "origin/main", "--", datei]):
            if subprocess.run(["git", *befehl], cwd=projekt, capture_output=True).returncode != 0:
                sys.exit(f"Abbruch: {datei} ist nicht genau so veröffentlicht. Zuerst pushen.")


def neu_messen(bekannte, pfad=NEU, ziel=ERGEBNIS_NEU, pruefsumme=PRUEFSUMME_NEU):
    """Misst die zweite Liste genau einmal und speichert die Ausgabe."""
    if ziel.exists():
        sys.exit("Abbruch: Die zweite Liste wurde schon gemessen. Das Ergebnis bleibt.")
    if hashlib.sha256(pfad.read_bytes()).hexdigest() != pruefsumme:
        sys.exit("Abbruch: Die zweite Liste hat eine andere Prüfsumme als festgehalten.")
    text = bericht(liste_laden(pfad), bekannte)
    ziel.write_text(text + "\n", encoding="utf-8")
    return text


if __name__ == "__main__":
    if sys.argv[1:] == ["alt"]:
        print(bericht(liste_laden(ALT), bekannte_lesen()))
    elif sys.argv[1:] == ["neu"]:
        veroeffentlicht_pruefen()
        print(neu_messen(bekannte_lesen()))
    else:
        sys.exit("Befehle: alt oder neu")
