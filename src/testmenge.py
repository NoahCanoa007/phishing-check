"""Zugang zur Testmenge. Er öffnet sich erst nach dem Einfrieren.

Eingefroren heißt: Es gibt in Git die Markierung „eingefroren“, und alles, was das
Ergebnis beeinflusst, ist seitdem unverändert. Vorher bricht jeder Befehl ab, ohne die
Testmappe zu öffnen.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.testmenge freigeben T01 T02     geprüfte Testmails eintragen, vor dem Labeln
    src.testmenge pruefsummen           Prüfsummen von Mappe und Liste festhalten
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from src.freigabe import freigabe_lesen, freigeben
from src.messung import mappe_lesen

MAPPE = Path("privat") / "Testmenge.xlsx"
LISTE = Path("privat") / "freigabe_test.txt"
PRUEFSUMMEN = Path("results") / "testmenge_pruefsummen.json"        # öffentlich, nur Zahlen

MARKIERUNG = "eingefroren"
EINGEFROREN = ("WARNSIGNALE.md", "src/rules.py", "src/prompt.py", "src/ki_antwort.py",
               "src/wiederholung.py", "src/evaluate.py", "src/evidence.py")


def einfrieren_pruefen(projekt=Path(".")):
    """Bricht ab, wenn noch nicht eingefroren ist oder sich danach etwas geändert hat."""
    def git(*befehl):
        return subprocess.run(["git", *befehl], cwd=projekt, capture_output=True).returncode

    if git("rev-parse", "--verify", f"refs/tags/{MARKIERUNG}") != 0:
        sys.exit("Abbruch: Es ist noch nicht eingefroren. Die Testmenge bleibt zu.")
    if git("diff", "--quiet", MARKIERUNG, "--", *EINGEFROREN) != 0:
        sys.exit("Abbruch: Seit dem Einfrieren hat sich etwas geändert. Die Testmenge bleibt zu.")


def summen_berechnen(mappe, liste):
    return {name: hashlib.sha256(pfad.read_bytes()).hexdigest()
            for name, pfad in (("mappe", mappe), ("freigabeliste", liste))}


def summen_festhalten(mappe=MAPPE, liste=LISTE, ziel=PRUEFSUMMEN):
    """Schreibt die Prüfsummen einmal auf. Danach dürfen sich beide Dateien nicht mehr ändern."""
    if ziel.exists():
        sys.exit("Abbruch: Die Prüfsummen wurden schon festgehalten.")
    summen = summen_berechnen(mappe, liste)
    ziel.write_text(json.dumps(summen, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summen, indent=1))
    print("Jetzt committen und veröffentlichen, erst danach senden.")


def testmenge_lesen(mappe=MAPPE, liste=LISTE, ziel=PRUEFSUMMEN):
    """Ausgabe: (Nachrichten, Labels, freigegebene Kennungen)"""
    if not ziel.exists():
        sys.exit("Abbruch: Zuerst die Prüfsummen festhalten (src.testmenge pruefsummen).")
    if summen_berechnen(mappe, liste) != json.loads(ziel.read_text(encoding="utf-8")):
        sys.exit("Abbruch: Mappe oder Freigabeliste passen nicht zur festgehaltenen Prüfsumme.")
    nachrichten, labels = mappe_lesen(mappe, None)
    return nachrichten, labels, freigabe_lesen(liste, nachrichten)


if __name__ == "__main__":
    einfrieren_pruefen()
    if len(sys.argv) > 2 and sys.argv[1] == "freigeben":
        freigeben(sys.argv[2:], LISTE, None)
        print("Freigegeben:", len(freigabe_lesen(LISTE, None)))
    elif sys.argv[1:] == ["pruefsummen"]:
        summen_festhalten()
    else:
        sys.exit("Befehle: freigeben (mit Kennungen), pruefsummen")
