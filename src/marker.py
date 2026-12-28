"""Messung: Beeinflusst der Marker [nicht sichtbar] im Betreff das Sprachmodell?

Festlegung: ENTSCHEIDUNGEN.md, 2026-12-28, „Marker im Betreff“.
Echte Entwicklungsmails mit sichtbarem Betreff werden noch einmal gefragt, diesmal mit
[nicht sichtbar] als Betreff (Lauf „marker“). Text, Prompt und Einstellungen bleiben
gleich. Verglichen wird mit dem Lauf der gültigen Prompt-Fassung.
Der Lauf „kontrolle“ fragt dieselben Mails mit unverändertem Betreff noch einmal. Er
zeigt, wie stark die Antworten auch ohne Änderung schwanken.

Start (mit der gültigen Prompt-Fassung):
    .venv\\Scripts\\python.exe -m src.marker prompt1
"""
import json
import sys

from src.evidence import beleg_vorhanden
from src.llm import ORDNER, koerper_bauen, nachrichten_auswaehlen
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen
from src.rules import NICHT_VORHANDEN, VORHANDEN
from src.wiederholung import ENTHALTUNG, endergebnis


def gleiche_anfrage_pruefen(lauf, nachrichten, kennungen, ordner):
    """Der Lauf muss mit dem heutigen Prompt und den heutigen Texten gemacht sein."""
    zeilen = (ordner / lauf / "anfragen.jsonl").read_text(encoding="utf-8").splitlines()
    gesendet = {a["custom_id"]: a["body"] for a in map(json.loads, zeilen)}
    for kennung in kennungen:
        soll = koerper_bauen(*nachrichten[kennung])
        # Die erlaubte Antwortlänge darf sich nach dem Prompt-Test ändern
        for feld in ("model", "input", "reasoning", "text"):
            if gesendet[kennung][feld] != soll[feld]:
                sys.exit(f"Abbruch: {lauf} und der heutige Stand unterscheiden sich "
                         f"bei {kennung} ({feld}).")


def vergleichen(vorher, nachher, nachrichten, kennungen):
    """Sortiert je Signal, was sich geändert hat.

    neu      jetzt „vorhanden“, vorher nicht
    betreff  Meldung weg, ihr Beleg stand nur im Betreff (ohne Betreff zu erwarten)
    weg      Meldung weg, obwohl der Beleg nicht nur im Betreff stand
    """
    aenderungen = {}
    for signal in REGELN:
        gruppen = {"neu": [], "weg": [], "betreff": []}
        for kennung in kennungen:
            label_vorher, beleg = vorher[kennung][signal]
            label_nachher = nachher[kennung][signal][0]
            if label_vorher != VORHANDEN and label_nachher == VORHANDEN:
                gruppen["neu"].append(kennung)
            elif label_vorher == VORHANDEN and label_nachher != VORHANDEN:
                betreff, text = nachrichten[kennung]
                nur_betreff = beleg_vorhanden(beleg, betreff) and not beleg_vorhanden(beleg, text)
                gruppen["betreff" if nur_betreff else "weg"].append(kennung)
        aenderungen[signal] = gruppen
    return aenderungen


def fehlalarme(antworten, labels, kennungen):
    return sum(antworten[k][s][0] == VORHANDEN and labels[s][k] == NICHT_VORHANDEN
               for k in kennungen for s in REGELN)


def marker_auswerten(basis, nachrichten, labels, ordner=ORDNER):
    """Ausgabe: {Lauf: neu minus weg}, über alle Signale zusammen"""
    vorher = endergebnis(basis, ordner)
    laeufe = [l for l in ("marker", "kontrolle") if (ordner / l / "stand.json").exists()]
    if "marker" not in laeufe:
        sys.exit("Abbruch: Der Lauf marker fehlt noch.")
    antworten = {lauf: endergebnis(lauf, ordner) for lauf in laeufe}

    # Nur Mails, die in allen Läufen eine brauchbare Antwort haben
    gefragt = [k for k in antworten["marker"] if k in vorher]
    if any(set(a) != set(gefragt) for a in antworten.values()):
        sys.exit("Abbruch: Die Läufe enthalten nicht dieselben Mails.")
    kennungen = [k for k in gefragt
                 if not any(a[k] is ENTHALTUNG for a in [vorher, *antworten.values()])]
    for lauf in [basis] + laeufe:
        gleiche_anfrage_pruefen(lauf, nachrichten_auswaehlen(lauf, nachrichten), kennungen, ordner)

    print(f"Verglichen mit {basis}: {len(kennungen)} Mails, "
          f"{len(gefragt) - len(kennungen)} ohne brauchbare Antwort weggelassen")
    ergebnis = {}
    for lauf in laeufe:
        aenderungen = vergleichen(vorher, antworten[lauf], nachrichten, kennungen)
        print(f"\nLauf {lauf}")
        print(f"{'Warnsignal':<20}{'neu':>5}{'weg':>5}{'weg (Beleg im Betreff)':>25}")
        for signal, g in aenderungen.items():
            print(f"{signal:<20}{len(g['neu']):>5}{len(g['weg']):>5}{len(g['betreff']):>25}"
                  f"  neu: {' '.join(g['neu']) or 'keine'}")
        neu = sum(len(g["neu"]) for g in aenderungen.values())
        weg = sum(len(g["weg"]) for g in aenderungen.values())
        ergebnis[lauf] = neu - weg
        print(f"Zusammen: {neu} neu, {weg} weg, Unterschied {neu - weg:+d}")
        print(f"Fehlalarme: vorher {fehlalarme(vorher, labels, kennungen)}, "
              f"jetzt {fehlalarme(antworten[lauf], labels, kennungen)}")
    return ergebnis


if __name__ == "__main__":
    if sys.argv[1:] not in (["prompt1"], ["prompt2"]):
        sys.exit("Abbruch: Bitte die gültige Prompt-Fassung angeben: prompt1 oder prompt2")
    marker_auswerten(sys.argv[1], *mappe_lesen(MAPPE, ANZAHL_NACHRICHTEN))
