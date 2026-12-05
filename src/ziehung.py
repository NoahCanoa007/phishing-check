"""Zufällige Aufteilung der Kandidaten in Entwicklung und Test.

Verfahren und Startwert: siehe ENTSCHEIDUNGEN.md (Eintrag 2026-12-05).
Das Skript enthält keine Mail-Arten oder Marken. Es liest die Kandidaten
aus privat/ und schreibt die Zuordnung nach privat/ (beides gitignored).

Aufruf (im Projektordner, .venv aktiv):
    python -m src.ziehung arten   # Schritt 1: Arten/Gruppen und Phishing-Einträge ziehen
    python -m src.ziehung mails   # Schritt 2: pro gezogener Art/Gruppe eine Mail ziehen
"""

import csv
import random
import re
import sys
from pathlib import Path

STARTWERT = 1000492

PRIVAT = Path("privat")
LEGITIM_DATEI = PRIVAT / "kandidatenliste.md"
PHISHING_DATEI = PRIVAT / "radar-kandidaten-test.md"
MAILS_DATEI = PRIVAT / "mails-pro-art.csv"
ERGEBNIS_ARTEN = PRIVAT / "zuordnung-arten.md"
ERGEBNIS_MAILS = PRIVAT / "zuordnung-mails.md"

ANZAHL_LEGITIM_ENTWICKLUNG = 8
ANZAHL_LEGITIM_TEST = 20
ANZAHL_PHISHING_TEST = 20


def zufaellige_reihenfolge(kennungen, startwert):
    """Gibt die Kennungen in einer zufälligen, wiederholbaren Reihenfolge zurück.

    Gleiche Liste + gleicher Startwert -> immer dieselbe Reihenfolge.
    Die übergebene Liste darf dabei nicht verändert werden.
    """
    generator = random.Random(startwert)
    kopie = kennungen.copy()
    generator.shuffle(kopie)
    return kopie


def kennungen_lesen(datei, praefix):
    """Liest alle Tabellenzeilen wie '| K07 | ...' und gibt die Kennungen sortiert zurück.

    Zeilen mit dem Wort 'ausgeschlossen' werden übersprungen.
    """
    muster = re.compile(r"^\|\s*(" + praefix + r"\d+)\s*\|")
    kennungen = []
    for zeile in datei.read_text(encoding="utf-8").splitlines():
        treffer = muster.match(zeile)
        if treffer and "ausgeschlossen" not in zeile:
            kennungen.append(treffer.group(1))
    return sorted(kennungen)


def nicht_ueberschreiben(datei):
    """Bricht ab, wenn das Ergebnis schon existiert (jede Ziehung nur einmal)."""
    if datei.exists():
        sys.exit(f"{datei} existiert schon. Die Ziehung wird nicht wiederholt.")


def schritt_arten():
    nicht_ueberschreiben(ERGEBNIS_ARTEN)
    legitim = kennungen_lesen(LEGITIM_DATEI, "K")
    phishing = kennungen_lesen(PHISHING_DATEI, "P")
    print(f"Eingelesen: {len(legitim)} legitime Kandidaten, {len(phishing)} Phishing-Kandidaten")

    legitim_reihe = zufaellige_reihenfolge(legitim, STARTWERT)
    phishing_reihe = zufaellige_reihenfolge(phishing, STARTWERT)

    ende_entw = ANZAHL_LEGITIM_ENTWICKLUNG
    ende_test = ende_entw + ANZAHL_LEGITIM_TEST
    zeilen = [
        f"# Zuordnung Schritt 1 (Startwert {STARTWERT})",
        "",
        f"Eingabe legitim ({len(legitim)}): {', '.join(legitim)}",
        f"Eingabe Phishing ({len(phishing)}): {', '.join(phishing)}",
        "",
        "## Legitim",
        f"- Entwicklung: {', '.join(legitim_reihe[:ende_entw])}",
        f"- Test: {', '.join(legitim_reihe[ende_entw:ende_test])}",
        f"- Reserve (in dieser Reihenfolge): {', '.join(legitim_reihe[ende_test:])}",
        "",
        "## Phishing",
        f"- Test: {', '.join(phishing_reihe[:ANZAHL_PHISHING_TEST])}",
        f"- Reserve (in dieser Reihenfolge): {', '.join(phishing_reihe[ANZAHL_PHISHING_TEST:])}",
    ]
    ERGEBNIS_ARTEN.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    print(f"Gespeichert: {ERGEBNIS_ARTEN}")


def schritt_mails():
    """Liest privat/mails-pro-art.csv (Spalten: kennung;zeitpunkt;absender;betreff)
    und zieht pro Kennung eine Mail. Zeitpunkt im Format JJJJ-MM-TT HH:MM."""
    nicht_ueberschreiben(ERGEBNIS_MAILS)
    gruppen = {}
    with MAILS_DATEI.open(encoding="utf-8", newline="") as f:
        for zeile in csv.DictReader(f, delimiter=";"):
            gruppen.setdefault(zeile["kennung"], []).append(zeile)

    zeilen = [f"# Zuordnung Schritt 2 (Startwert {STARTWERT})", ""]
    for kennung in sorted(gruppen):
        mails = sorted(gruppen[kennung], key=lambda m: m["zeitpunkt"])
        zeitpunkte = [m["zeitpunkt"] for m in mails]
        gezogen = zufaellige_reihenfolge(zeitpunkte, STARTWERT)[0]
        zeilen.append(f"- {kennung}: {gezogen} (aus {len(mails)} Mails)")
    ERGEBNIS_MAILS.write_text("\n".join(zeilen) + "\n", encoding="utf-8")
    print(f"Gespeichert: {ERGEBNIS_MAILS}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("arten", "mails"):
        sys.exit("Aufruf: python -m src.ziehung arten   oder   python -m src.ziehung mails")
    if sys.argv[1] == "arten":
        schritt_arten()
    else:
        schritt_mails()
