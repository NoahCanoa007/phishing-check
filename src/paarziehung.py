"""Zufällige Aufteilung der 10 Vergleichspaare in Entwicklung und Test.

Verfahren: siehe ENTSCHEIDUNGEN.md (Einträge 2026-12-09 und 2026-12-10).
Das Skript enthält keine Inhalte der Paare. Es prüft nur die Prüfsumme der
privaten Paardatei und schreibt die Zuordnung nach privat/ (gitignored).

Aufruf (im Projektordner, .venv aktiv):
    python -m src.paarziehung
"""

import hashlib
import random
import sys
from pathlib import Path


STARTWERT = 1000492

PAARE_DATEI = Path("privat") / "paare.xlsx"
ERGEBNIS = Path("privat") / "zuordnung-paare.md"

ERWARTETE_PRUEFSUMME = "7ab838c4e091b34b93e9b25d60e7b195b5f2ebf59e0524fe9b58d1f3421f895f"


# Feste Reihenfolge der fünf Losentscheide
LOSENTSCHEIDE = [
    ("Zeitdruck", ["V01", "V02"]),
    ("Drohung", ["V03", "V04"]),
    ("Anrede", ["V06", "V07"]),
    ("Gewinn", ["V08", "V09"]),
    ("Einzelpaare", ["V05", "V10"]),
]


def pruefsumme(datei):
    """Berechnet die SHA-256-Prüfsumme einer Datei."""
    return hashlib.sha256(datei.read_bytes()).hexdigest()


def paare_auslosen(losentscheide, startwert):
    """Lost für jeden Losentscheid aus, welche Paar-ID
    in die Entwicklung kommt.

    losentscheide: Liste von (Name, [ID, ID]) in fester Reihenfolge
    startwert: Startwert für den Zufallsgenerator

    Rückgabe: (entwicklung, test) – zwei Listen mit Paar-IDs,
    jeweils in der Reihenfolge der Losentscheide.
    """

    # 1. Zufallsgenerator erstellen
    generator = random.Random(startwert)

    # 2. Zwei leere Listen erstellen
    entwicklung = []
    test = []

    # 3. Alle fünf Losentscheide durchgehen
    for _name, ids in losentscheide:

        # 4. Die beiden IDs sortieren
        sortierte_ids = sorted(ids)

        # 5. Eine ID zufällig auswählen
        gezogen = generator.choice(sortierte_ids)

        # 6. Gezogene ID zur Entwicklungsliste hinzufügen
        entwicklung.append(gezogen)

        # 7. Überprüfen, ob die erste ID gezogen wurde
        if gezogen == sortierte_ids[0]:

            # 8. Falls ja, zweite ID zur Testliste hinzufügen
            test.append(sortierte_ids[1])

        else:

            # 9. Andernfalls erste ID zur Testliste hinzufügen
            test.append(sortierte_ids[0])

    # 10. Beide Listen zurückgeben
    return entwicklung, test


def main():

    if ERGEBNIS.exists():
        sys.exit(
            f"{ERGEBNIS} existiert schon. "
            "Die Ziehung wird nicht wiederholt."
        )

    ist = pruefsumme(PAARE_DATEI)

    if ist != ERWARTETE_PRUEFSUMME:
        sys.exit(
            "Die Paardatei wurde seit der Veröffentlichung "
            "der Prüfsumme verändert. Abbruch."
        )

    print(f"Prüfsumme der Paardatei bestätigt: {ist}")

    entwicklung, test = paare_auslosen(
        LOSENTSCHEIDE, STARTWERT
    )

    zeilen = [
        f"# Zuordnung der Vergleichspaare (Startwert {STARTWERT})",
        "",
        f"Eingabe: {PAARE_DATEI} (SHA-256 {ist})",
        "",
        f"- Entwicklung: {', '.join(entwicklung)}",
        f"- Test: {', '.join(test)}",
    ]

    ERGEBNIS.write_text(
        "\n".join(zeilen) + "\n",
        encoding="utf-8"
    )

    print(f"Gespeichert: {ERGEBNIS}")


if __name__ == "__main__":
    main()