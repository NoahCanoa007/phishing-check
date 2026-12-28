"""Prüft die zusammengesetzte Fassung der Regeln nach Phase 2.

Jede aktuelle Regel muss bei jeder Nachricht dasselbe Label und denselben Beleg
liefern wie die Fassung, die für dieses Signal gewonnen hat. Dann sind auch alle
Zahlen der Vergleichsmessung gleich. Die alten Fassungen kommen aus Git.

Liest nur die Entwicklungsmappe und ändert sie nicht. Ausgegeben werden nur
Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.pruefe_fassung
"""
import sys

from src.evaluate import f1, faelle_sortieren
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen, zahl
from src.vergleich import ERSTE_FASSUNG, fassung_laden

NEUE_FASSUNG = "c3da6eb"        # Commit mit der Verbesserungsrunde

# Ergebnis der Vergleichsmessung (ENTSCHEIDUNGEN.md, 2026-12-28)
GEWAEHLT = {
    "Zeitdruck": NEUE_FASSUNG,
    "Drohung": NEUE_FASSUNG,
    "Dateneingabe/Login": NEUE_FASSUNG,
    "Anrede": ERSTE_FASSUNG,            # Gleichstand
    "Gewinn": ERSTE_FASSUNG,            # Gleichstand
    "Rechtschreibung": NEUE_FASSUNG,
}


def pruefen(pfad, anzahl, aktuelle_regeln=REGELN):
    """Vergleicht jede Regel mit ihrer gewählten Fassung. Ausgabe: True, wenn alles passt."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)
    fassungen = {commit: fassung_laden(commit) for commit in set(GEWAEHLT.values())}
    alles_gleich = True
    print(f"{'Warnsignal':<20}{'Fassung':>9}{'gleich':>8}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'F1':>7}")
    for signal, commit in GEWAEHLT.items():
        ergebnisse, abweichend = {}, []
        for kennung, (betreff, text) in nachrichten.items():
            try:
                ist = aktuelle_regeln[signal](betreff, text)            # Paar (label, beleg)
                soll = fassungen[commit][signal](betreff, text)
            except Exception as fehler:
                sys.exit(f"Abbruch: {signal} ist bei {kennung} abgestürzt ({type(fehler).__name__}).")
            ergebnisse[kennung] = ist[0]
            if ist != soll:
                abweichend.append(kennung)
        faelle = faelle_sortieren(labels[signal], ergebnisse)
        tp, fp, fn = len(faelle["tp"]), len(faelle["fp"]), len(faelle["fn"])
        print(f"{signal:<20}{commit:>9}{len(nachrichten) - len(abweichend):>8}"
              f"{tp:>4}{fp:>4}{fn:>4}{len(faelle['tn']):>4}{zahl(f1(tp, fp, fn)):>7}")
        if abweichend:
            alles_gleich = False
            print("  Abweichung bei:", " ".join(abweichend))
    if alles_gleich:
        print(f"\nAlles stimmt: Alle sechs Regeln liefern bei allen {len(nachrichten)} Nachrichten "
              "dasselbe wie ihre gewählte Fassung.")
    else:
        print("\nEs gibt Abweichungen. Bitte nicht einfrieren.")
    return alles_gleich


if __name__ == "__main__":
    if not pruefen(MAPPE, ANZAHL_NACHRICHTEN):
        sys.exit(1)
