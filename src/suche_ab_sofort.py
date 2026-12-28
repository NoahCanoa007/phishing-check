"""Sucht Entwicklungsnachrichten mit "ab sofort" für die Prüfung der Labels.

Liest nur die Entwicklungsmappe und ändert sie nicht. Die Regeln werden dabei
nicht angewendet. Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.suche_ab_sofort
"""
import re

from src.messung import ANZAHL_NACHRICHTEN, MAPPE, mappe_lesen
from src.rules import NICHT_VORHANDEN

AB_SOFORT = re.compile(r"\bab\s+sofort\b", re.IGNORECASE)


def suchen(pfad, anzahl):
    """Teilt die Funde danach auf, ob ich das Label zu Zeitdruck prüfen muss."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)
    pruefen, nichts_zu_tun = [], []
    for kennung, (betreff, text) in nachrichten.items():
        if AB_SOFORT.search(betreff) or AB_SOFORT.search(text):
            # "Nicht vorhanden" bleibt mit der neuen Abgrenzung sicher richtig
            if labels["Zeitdruck"][kennung] == NICHT_VORHANDEN:
                nichts_zu_tun.append(kennung)
            else:
                pruefen.append(kennung)

    print(f"Nachrichten mit „ab sofort“: {len(pruefen) + len(nichts_zu_tun)} von {len(nachrichten)}")
    print("Label zu Zeitdruck prüfen:         ", " ".join(pruefen) or "keine")
    print("Schon „nicht vorhanden“, nichts tun:", " ".join(nichts_zu_tun) or "keine")


if __name__ == "__main__":
    suchen(MAPPE, ANZAHL_NACHRICHTEN)
