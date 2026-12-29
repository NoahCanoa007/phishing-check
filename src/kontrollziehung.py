"""Zieht zehn Entwicklungsmails, die ich für die zweite Kontrolle noch einmal labele.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-28 (Zweite Kontrolle) und 2026-12-29.
Das Skript muss vor der Ziehung auf GitHub stehen und zieht genau einmal. Es liest nur
die Kennungen aus der Freigabeliste, keine Mails und keine Labels.

Start: .venv\\Scripts\\python.exe -m src.kontrollziehung
"""
import random
import subprocess
import sys
from pathlib import Path

from src.freigabe import LISTE, freigabe_lesen

STARTWERT = 1000492
ANZAHL = 10
# Die 28 Mails der Drohungs-Prüfung und K31 habe ich gerade erst noch einmal geprüft
AUSGESCHLOSSEN = (
    "R03", "R06", "R07", "R08", "R09", "R10", "K11", "K27", "K34", "N01", "N02", "N04",
    "N06", "N07", "N08", "N09", "N10", "N11", "N12", "N13", "N14", "N15", "N16", "N17",
    "N18", "N20", "V04A", "V04B",
    "K31",
)
ANZAHL_KANDIDATEN = 13      # 40 echte Mails, davon 27 ausgeschlossen (V04A und V04B sind erfunden)
ERGEBNIS = Path("results") / "zweite_kontrolle.txt"


def ziehen(kennungen):
    """Ausgabe: zehn zufällige Kennungen. Gleicher Startwert, gleiches Ergebnis."""
    # Sortiert, damit die Reihenfolge in der Freigabeliste keine Rolle spielt
    kandidaten = sorted(k for k in kennungen
                        if not k.startswith("V") and k not in AUSGESCHLOSSEN)
    if len(kandidaten) != ANZAHL_KANDIDATEN:
        sys.exit(f"Abbruch: {len(kandidaten)} Kandidaten, erwartet sind {ANZAHL_KANDIDATEN}.")
    return random.Random(STARTWERT).sample(kandidaten, ANZAHL)


def veroeffentlicht_pruefen(projekt=Path(".")):
    """Bricht ab, wenn dieses Skript nicht genau so auf GitHub steht."""
    befehl = ["git", "diff", "--quiet", "origin/main", "--", "src/kontrollziehung.py"]
    bekannt = ["git", "cat-file", "-e", "origin/main:src/kontrollziehung.py"]
    for schritt in (bekannt, befehl):
        if subprocess.run(schritt, cwd=projekt, capture_output=True).returncode != 0:
            sys.exit("Abbruch: Das Skript ist noch nicht veröffentlicht. Zuerst pushen.")


def einmal_ziehen(liste=LISTE, ziel=ERGEBNIS):
    if ziel.exists():
        sys.exit("Abbruch: Es wurde schon gezogen. Das Ergebnis bleibt.")
    gezogen = ziehen(freigabe_lesen(liste, None))
    ziel.write_text("\n".join(gezogen) + "\n", encoding="utf-8")
    print("Gezogen:", " ".join(gezogen))


if __name__ == "__main__":
    veroeffentlicht_pruefen()
    einmal_ziehen()
