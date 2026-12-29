"""Zugang zur Testmenge. Er öffnet sich erst nach dem Einfrieren.

Eingefroren heißt: Es gibt in Git die Markierung „eingefroren“, und alles, was das
Ergebnis beeinflusst, ist seitdem unverändert. Vorher bricht jeder Befehl ab, ohne die
Testmappe zu öffnen.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.testmenge vorlage T01 T02       leere Testmappe mit diesen Kennungen anlegen
    src.testmenge freigeben T01 T02     geprüfte Testmails eintragen, vor dem Labeln
    src.testmenge pruefen               fertige Mappe prüfen, ändert nichts
    src.testmenge pruefsummen           Mappe prüfen, dann Prüfsummen festhalten
Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

from src.freigabe import LISTE as LISTE_ENTWICKLUNG
from src.freigabe import freigabe_lesen, freigeben
from src.messung import ERLAUBTE_LABELS, KENNUNG, REGELN, mappe_lesen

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


def kennungen_pruefen(kennungen, entwicklung=LISTE_ENTWICKLUNG):
    """Bricht ab bei falscher Form, doppelten Kennungen, halben Paaren oder Entwicklungsmails."""
    if not all(KENNUNG.fullmatch(k) for k in kennungen):
        sys.exit("Abbruch: Mindestens eine Kennung ist falsch geschrieben.")
    bekannt = freigabe_lesen(entwicklung, None)
    if not bekannt:
        sys.exit("Abbruch: Die Freigabeliste der Entwicklungsmenge fehlt.")
    for grund, schlecht in (
        ("doppelt", [k for k in kennungen if kennungen.count(k) > 1]),
        ("schon in der Entwicklungsmenge", [k for k in kennungen if k in bekannt]),
        # Nur Vergleichspaare haben am Ende A oder B
        ("falsche Form", [k for k in kennungen if k.startswith("V") != (k[-1] in "AB")]),
        ("halbes Paar", [k for k in kennungen if k[-1] in "AB"
                         and k[:-1] + ("B" if k[-1] == "A" else "A") not in kennungen]),
    ):
        if schlecht:
            sys.exit(f"Abbruch: {grund}: {' '.join(sorted(set(schlecht)))}")


def vorlage_anlegen(kennungen, mappe=MAPPE, entwicklung=LISTE_ENTWICKLUNG):
    """Legt eine leere Testmappe an, so aufgebaut, wie mappe_lesen es erwartet."""
    if mappe.exists():
        sys.exit("Abbruch: Die Testmappe gibt es schon. Sie wird nicht überschrieben.")
    kennungen_pruefen(kennungen, entwicklung)
    buch = Workbook()
    nachrichten, labels = buch.active, buch.create_sheet("Labels")
    nachrichten.title = "Nachrichten"
    nachrichten["E1"] = "Testmenge: eine Zeile je Nachricht. Kennungen und Überschriften nicht verschieben."
    labels["C1"] = "Testmenge: sechs Zeilen je Nachricht. Rückt eine Mail nach, die Kennung in beiden Blättern ändern."
    for blatt, erste_spalte, namen in (
            (nachrichten, 5, ("Kennung", "Betreff", "Nachrichtentext")),
            (labels, 3, ("Kennung", "Warnsignal", "Label", "Beleg"))):
        for spalte, name in enumerate(namen, start=erste_spalte):
            blatt.cell(7, spalte, name).font = Font(bold=True)
        blatt.freeze_panes = "A8"                   # die Überschriften bleiben beim Scrollen stehen
    for blatt, spalte, breite in ((nachrichten, "F", 40), (nachrichten, "G", 100),
                                  (labels, "D", 22), (labels, "E", 20), (labels, "F", 60)):
        blatt.column_dimensions[spalte].width = breite

    zeile = 8
    for nr, kennung in enumerate(kennungen, start=8):
        nachrichten.cell(nr, 5, kennung)
        for spalte in (6, 7):
            nachrichten.cell(nr, spalte).number_format = "@"    # „@“ heißt Text, nichts wird umgerechnet
            nachrichten.cell(nr, spalte).alignment = Alignment(wrap_text=True, vertical="top")
        for signal in REGELN:
            labels.cell(zeile, 3, kennung)
            labels.cell(zeile, 4, signal)
            labels.cell(zeile, 6).number_format = "@"
            zeile += 1
    # Auswahlliste, damit kein Label falsch geschrieben wird
    auswahl = DataValidation(type="list", formula1='"' + ",".join(ERLAUBTE_LABELS) + '"',
                             showErrorMessage=True)
    labels.add_data_validation(auswahl)
    auswahl.add(f"E8:E{zeile - 1}")
    buch.save(mappe)
    print(f"Angelegt: {mappe.name} mit {len(kennungen)} Kennungen, alles andere ist leer.")


def mappe_pruefen(mappe=MAPPE, liste=LISTE, entwicklung=LISTE_ENTWICKLUNG):
    """Prüft die fertige Testmappe und bricht beim ersten Fehler ab. Ändert nichts."""
    from src.testlauf import zielsignal     # erst hier, weil testlauf selbst diese Datei braucht

    # Prüft Aufbau, Label-Wörter und ob jede Nachricht alle sechs Labels hat
    nachrichten, labels = mappe_lesen(mappe, None)
    if not nachrichten:
        sys.exit("Abbruch: Die Mappe enthält keine Nachricht.")
    kennungen_pruefen(list(nachrichten), entwicklung)
    leer = [k for k, felder in nachrichten.items() if not all(feld.strip() for feld in felder)]
    if leer:
        sys.exit(f"Abbruch: Betreff oder Text ist leer: {' '.join(leer)}")
    paare = sorted({k[:-1] for k in nachrichten if k.startswith("V")})
    for nummer in paare:
        zielsignal(nummer, labels)          # Abbruch, wenn sich nicht genau ein Label ändert
    freigegeben = freigabe_lesen(liste, nachrichten)
    if not freigegeben:
        sys.exit("Abbruch: Keine Nachricht ist freigegeben.")
    offen = [k for k in nachrichten if k not in freigegeben]
    print(f"Die Mappe ist in Ordnung: {len(nachrichten) - 2 * len(paare)} echte Nachrichten, "
          f"{len(paare)} Paare")
    print(f"Freigegeben: {len(freigegeben)}, nicht freigegeben: {' '.join(offen) or 'keine'}")


def summen_berechnen(mappe, liste):
    return {name: hashlib.sha256(pfad.read_bytes()).hexdigest()
            for name, pfad in (("mappe", mappe), ("freigabeliste", liste))}


def summen_festhalten(mappe=MAPPE, liste=LISTE, ziel=PRUEFSUMMEN, entwicklung=LISTE_ENTWICKLUNG):
    """Schreibt die Prüfsummen einmal auf. Danach dürfen sich beide Dateien nicht mehr ändern."""
    if ziel.exists():
        sys.exit("Abbruch: Die Prüfsummen wurden schon festgehalten.")
    mappe_pruefen(mappe, liste, entwicklung)        # bei einem Fehler wird nichts festgehalten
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
    if len(sys.argv) > 2 and sys.argv[1] == "vorlage":
        vorlage_anlegen(sys.argv[2:])
    elif len(sys.argv) > 2 and sys.argv[1] == "freigeben":
        freigeben(sys.argv[2:], LISTE, None)
        print("Freigegeben:", len(freigabe_lesen(LISTE, None)))
    elif sys.argv[1:] == ["pruefen"]:
        mappe_pruefen()
    elif sys.argv[1:] == ["pruefsummen"]:
        summen_festhalten()
    else:
        sys.exit("Befehle: vorlage und freigeben (mit Kennungen), pruefen, pruefsummen")
