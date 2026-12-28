"""Vergleich in Phase 2: erste Fassung der Regeln gegen die neue Fassung.

Beide Fassungen werden mit denselben Nachrichten und denselben Labels gemessen.
Die erste Fassung holt das Programm aus Git (Commit aa12067), sie steht nicht
noch einmal im Projekt. Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-28 (Phase 2).

Start: .venv\\Scripts\\python.exe -m src.vergleich
"""
import subprocess
import sys
import types

from src.evaluate import NICHT_BERECHENBAR, f1, faelle_sortieren
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen, regeln_anwenden, zahl

ERSTE_FASSUNG = "aa12067"       # Commit mit der ersten Fassung der Regeln


def fassung_laden(commit):
    """Lädt die Regeln aus einem alten Commit. Ausgabe: wie REGELN in messung.py"""
    # "git show" gibt den alten Inhalt der Datei aus, ohne etwas im Projekt zu ändern
    ausgabe = subprocess.run(["git", "show", commit + ":src/rules.py"], capture_output=True)
    if ausgabe.returncode != 0:
        sys.exit(f"Abbruch: Der Commit {commit} wurde in Git nicht gefunden.")
    modul = types.ModuleType("alte_regeln")                     # ein leeres Modul ...
    exec(ausgabe.stdout.decode("utf-8"), modul.__dict__)        # ... in dem der alte Code läuft
    # Die Funktionen heißen in beiden Fassungen gleich
    return {signal: getattr(modul, regel.__name__) for signal, regel in REGELN.items()}


def fassung_waehlen(f1_erste, f1_neue):
    """Entscheidet nach dem F1-Wert. Bei Gleichstand oder N/A bleibt die erste Fassung."""
    if NICHT_BERECHENBAR in (f1_erste, f1_neue) or f1_neue <= f1_erste:
        return "erste Fassung"
    return "neue Fassung"


def unterschied(liste, andere):
    """Nennt die Kennungen, die nur in der ersten Liste stehen."""
    return " ".join(kennung for kennung in liste if kennung not in andere) or "keine"


def vergleichen(pfad, anzahl):
    """Misst beide Fassungen und gibt für jedes Warnsignal den Vergleich aus."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)
    ergebnisse_erste = regeln_anwenden(nachrichten, fassung_laden(ERSTE_FASSUNG))
    ergebnisse_neue = regeln_anwenden(nachrichten)

    print(f"Vergleich über {len(nachrichten)} Nachrichten, beide Fassungen mit denselben Labels")
    for signal in REGELN:
        erste = faelle_sortieren(labels[signal], ergebnisse_erste[signal])
        neue = faelle_sortieren(labels[signal], ergebnisse_neue[signal])
        werte = []
        print(f"\n{signal}")
        print(f"  {'':<15}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'Enth.':>7}{'F1':>7}")
        for name, faelle in (("erste Fassung", erste), ("neue Fassung", neue)):
            tp, fp, fn = len(faelle["tp"]), len(faelle["fp"]), len(faelle["fn"])
            werte.append(f1(tp, fp, fn))
            print(f"  {name:<15}{tp:>4}{fp:>4}{fn:>4}{len(faelle['tn']):>4}"
                  f"{len(faelle['enthaltung']):>7}{zahl(werte[-1]):>7}")
        print("  Es gilt:", fassung_waehlen(*werte))
        print("  Neu erkannt:           ", unterschied(neue["tp"], erste["tp"]))
        print("  Nicht mehr erkannt:    ", unterschied(erste["tp"], neue["tp"]))
        print("  Neue Fehlalarme:       ", unterschied(neue["fp"], erste["fp"]))
        print("  Weggefallene Fehlalarme:", unterschied(erste["fp"], neue["fp"]))


if __name__ == "__main__":
    vergleichen(MAPPE, ANZAHL_NACHRICHTEN)
