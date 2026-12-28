"""Messung der Regeln an der Entwicklungsmenge.

Liest nur die Entwicklungsmappe und ändert sie nicht. Der Dateiname steht fest
im Programm, eine andere Mappe kann es nicht öffnen.
Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.messung
"""
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

from src import rules
from src.evaluate import NICHT_BERECHENBAR, abdeckung, f1, faelle_sortieren, precision, recall

MAPPE = Path("privat") / "Entwicklung_Dezember.xlsx"
ANZAHL_NACHRICHTEN = 50
ERLAUBTE_LABELS = (rules.VORHANDEN, rules.NICHT_VORHANDEN, rules.NICHT_BEURTEILBAR)

# Name des Warnsignals im Blatt "Labels" und die passende Regel
REGELN = {
    "Zeitdruck": rules.zeitdruck,
    "Drohung": rules.drohung,
    "Dateneingabe/Login": rules.dateneingabe_login,
    "Anrede": rules.unpersoenliche_anrede,
    "Gewinn": rules.gewinn,
    "Rechtschreibung": rules.rechtschreibung,
}

# So sieht eine Kennung aus, z. B. "N07" oder "V04A". Alles andere wird nie ausgegeben.
KENNUNG = re.compile(r"[A-Z]\d{2}[AB]?")


def kennung_pruefen(wert, blatt, zeile):
    """Gibt die Kennung zurück oder bricht ab, ohne den Inhalt der Zelle zu zeigen."""
    if not isinstance(wert, str) or not KENNUNG.fullmatch(wert):
        sys.exit(f"Abbruch: Blatt {blatt}, Zeile {zeile}: Dort steht keine gültige Kennung.")
    return wert


def mappe_lesen(pfad, anzahl):
    """Liest Nachrichten und Labels. Mit anzahl=None wird die Anzahl nicht geprüft.

    Ausgabe: nachrichten = {Kennung: (Betreff, Text)}
             labels = {Warnsignal: {Kennung: Label}}
    """
    try:
        mappe = load_workbook(pfad, read_only=True, data_only=True)
    except FileNotFoundError:
        sys.exit("Abbruch: Die Entwicklungsmappe wurde nicht gefunden.")
    except PermissionError:
        sys.exit("Abbruch: Bitte schließe die Mappe in Excel und starte noch einmal.")

    # Die Überschriften stehen in Zeile 7, die Daten beginnen in Zeile 8.
    # Blatt "Nachrichten": E = Kennung, F = Betreff, G = Nachrichtentext
    nachrichten = {}
    zeilen = mappe["Nachrichten"].iter_rows(min_row=7, min_col=5, max_col=7, values_only=True)
    if next(zeilen, None) != ("Kennung", "Betreff", "Nachrichtentext"):
        sys.exit("Abbruch: Das Blatt Nachrichten ist anders aufgebaut als erwartet.")
    for nr, (kennung, betreff, text) in enumerate(zeilen, start=8):
        if kennung is None and betreff is None and text is None:
            continue
        kennung = kennung_pruefen(kennung, "Nachrichten", nr)
        if kennung in nachrichten or betreff is None or text is None:
            sys.exit(f"Abbruch: {kennung} ist doppelt oder Betreff oder Text fehlt.")
        nachrichten[kennung] = (str(betreff), str(text))

    # Blatt "Labels": C = Kennung, D = Warnsignal, E = Label
    labels = {signal: {} for signal in REGELN}
    zeilen = mappe["Labels"].iter_rows(min_row=7, min_col=3, max_col=5, values_only=True)
    if next(zeilen, None) != ("Kennung", "Warnsignal", "Label"):
        sys.exit("Abbruch: Das Blatt Labels ist anders aufgebaut als erwartet.")
    for nr, (kennung, signal, label) in enumerate(zeilen, start=8):
        if kennung is None and signal is None and label is None:
            continue
        kennung = kennung_pruefen(kennung, "Labels", nr)
        if signal not in labels or label not in ERLAUBTE_LABELS or kennung in labels[signal]:
            sys.exit(f"Abbruch: Blatt Labels, Zeile {nr} ({kennung}): Warnsignal oder Label "
                     "ist falsch geschrieben oder doppelt.")
        labels[signal][kennung] = label
    mappe.close()

    if anzahl is not None and len(nachrichten) != anzahl:
        sys.exit(f"Abbruch: {len(nachrichten)} Nachrichten gefunden, erwartet sind {anzahl}.")
    for signal in REGELN:
        if set(labels[signal]) != set(nachrichten):
            sys.exit(f"Abbruch: Bei {signal} passen Labels und Nachrichten nicht zusammen.")
    return nachrichten, labels


def regeln_anwenden(nachrichten, regeln=REGELN):
    """Wendet alle sechs Regeln an. Ausgabe: {Warnsignal: {Kennung: Label}}

    Ohne zweite Angabe sind es die aktuellen Regeln.
    """
    ergebnisse = {signal: {} for signal in regeln}
    for signal, regel in regeln.items():
        for kennung, (betreff, text) in nachrichten.items():
            try:
                label, _beleg = regel(betreff, text)  # der Beleg wird nie ausgegeben
            except Exception as fehler:
                sys.exit(f"Abbruch: Die Regel {signal} ist bei {kennung} abgestürzt "
                         f"({type(fehler).__name__}).")
            ergebnisse[signal][kennung] = label
    return ergebnisse


def zahl(wert):
    """Schreibt eine Kennzahl mit zwei Nachkommastellen und Komma."""
    if wert == NICHT_BERECHENBAR:
        return wert
    return f"{wert:.2f}".replace(".", ",")


def tabelle_ausgeben(titel, kennungen, labels, ergebnisse, mit_kennungen):
    """Gibt für eine Gruppe von Nachrichten alle Zahlen je Warnsignal aus."""
    print(f"\n{titel} ({len(kennungen)} Nachrichten)")
    print(f"{'Warnsignal':<20}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'Enth.':>7}{'n. b.':>7}"
          f"{'Prec.':>8}{'Recall':>8}{'F1':>7}{'Abd.':>7}")
    alle_faelle = {}
    for signal in REGELN:
        faelle = faelle_sortieren(
            {k: labels[signal][k] for k in kennungen},
            {k: ergebnisse[signal][k] for k in kennungen},
        )
        alle_faelle[signal] = faelle
        tp, fp, fn = len(faelle["tp"]), len(faelle["fp"]), len(faelle["fn"])
        print(f"{signal:<20}{tp:>4}{fp:>4}{fn:>4}{len(faelle['tn']):>4}"
              f"{len(faelle['enthaltung']):>7}{len(faelle['nicht_beurteilbar']):>7}"
              f"{zahl(precision(tp, fp)):>8}{zahl(recall(tp, fn)):>8}"
              f"{zahl(f1(tp, fp, fn)):>7}{zahl(abdeckung(faelle)):>7}")

    if mit_kennungen:
        print("\nKennungen zum Nachlesen")
        for signal, faelle in alle_faelle.items():
            print(signal)
            print("  Fehlalarme (FP): ", " ".join(faelle["fp"]) or "keine")
            print("  Übersehen (FN):  ", " ".join(faelle["fn"]) or "keine")
            print("  Enthaltungen:    ", " ".join(faelle["enthaltung"]) or "keine")


def messen(pfad, anzahl):
    """Liest die Mappe, wendet die Regeln an und gibt die Tabellen aus."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)
    ergebnisse = regeln_anwenden(nachrichten)

    # Selbst geschriebene Varianten haben eine Kennung mit V
    varianten = [k for k in nachrichten if k.startswith("V")]
    echte = [k for k in nachrichten if not k.startswith("V")]
    tabelle_ausgeben("Ganze Entwicklungsmenge", list(nachrichten), labels, ergebnisse, True)
    tabelle_ausgeben("Nur echte Nachrichten", echte, labels, ergebnisse, False)
    tabelle_ausgeben("Nur Vergleichspaare", varianten, labels, ergebnisse, False)
    print("\nEnth. = Enthaltungen der Regel, n. b. = mein Label ist „nicht beurteilbar“, "
          "Abd. = Abdeckung")


if __name__ == "__main__":
    messen(MAPPE, ANZAHL_NACHRICHTEN)
