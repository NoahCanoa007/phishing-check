"""Kompletter Probelauf mit erfundenen Nachrichten. Es wird nichts gesendet.

OpenAI wird durch eine Attrappe ersetzt. Weder die Mappe noch .env werden geöffnet, alle
Dateien liegen in einem Ordner, der am Ende wieder verschwindet. Geprüft wird der ganze
Weg: freigeben, senden, abholen, wiederholen, auswerten, Prompt wählen, Marker messen,
löschen. Ob das echte Modell brauchbar antwortet, zeigt der Probelauf nicht.

Start: .venv\\Scripts\\python.exe -m src.probelauf
"""
import sys
import tempfile
from pathlib import Path

import openai

from src import llm, prompt
from src.attrappe import KAPUTT, VERWEIGERT, Attrappe, fehlerzeile, koerper, netzfehler, zeile
from src.freigabe import freigabe_lesen, freigeben
from src.marker import marker_auswerten
from src.messung import REGELN
from src.prompttest import prompttest
from src.rules import NICHT_VORHANDEN, VORHANDEN
from src.wiederholung import endergebnis, versuche_lesen, wiederholen

NACHRICHTEN = {
    "X01": ("Vereinsfest", "Hallo Mia, bitte antworte sofort wegen der Kuchenliste."),
    "X02": ("Letzte Erinnerung", "Hallo Ben, die Leihfrist für die Notenhefte endet am Freitag."),
    "X03": ("Chorprobe", "Hallo Ida, die Probe beginnt um 17 Uhr in der Aula."),
    "X04": ("Bücherei", "Hallo Tom, dein Buch liegt zur Abholung bereit."),
    "X05": ("[nicht sichtbar]", "Hallo Eva, das Turnier findet in der Halle statt."),
    "X06": ("Privat", "Hallo Jan, diese Nachricht ist nicht freigegeben."),
}
FREIGEGEBEN = ["X01", "X02", "X03", "X04", "X05"]
ZEITDRUCK = ("X01", "X02")          # bei diesen Nachrichten ist Zeitdruck „vorhanden“


def pruefe(name, stimmt):
    print(f"  {'OK    ' if stimmt else 'FEHLER'} {name}")
    if not stimmt:
        sys.exit("Der Probelauf ist gescheitert.")


def batch(lauf, client, ordner, gut, fehler=()):
    """Ein Lauf von senden bis abholen. gut = {Kennung: Antwort}"""
    print(f"\n=== Lauf {lauf} ===")
    freigegeben = freigabe_lesen(ordner / "freigabe.txt", NACHRICHTEN)
    llm.senden(lauf, client, NACHRICHTEN, freigegeben, ordner, frage=lambda _: "senden")
    client.fertig([zeile(k, a) for k, a in gut.items()], [fehlerzeile(k) for k in fehler])
    pruefe("Antworten vollständig gespeichert", llm.abholen(lauf, client, ordner))


def probelauf(ordner):
    labels = {s: {k: NICHT_VORHANDEN for k in NACHRICHTEN} for s in REGELN}
    for kennung in ZEITDRUCK:
        labels["Zeitdruck"][kennung] = VORHANDEN
    freigeben(FREIGEGEBEN, ordner / "freigabe.txt", NACHRICHTEN)
    client = Attrappe()
    sofort, erinnerung = koerper(zeitdruck="sofort"), koerper(zeitdruck="Letzte Erinnerung")

    # Lauf 1: X01 wird übersehen, X02 ist kaputt, X03 wird verweigert, X04 fällt aus
    batch("prompt1", client, ordner, {"X01": koerper(), "X02": KAPUTT, "X03": VERWEIGERT,
                                      "X05": koerper(drohung="steht nicht im Text")}, ["X04"])
    pruefe("X06 ist nicht dabei", b"X06" not in client.dateien["datei-ein"])
    # X02 klappt beim zweiten Mal, X03 wird wieder verweigert, X04 fällt noch einmal aus
    client.direkt = [erinnerung, VERWEIGERT, netzfehler(openai.InternalServerError, 500)]
    wiederholen("prompt1", client, ordner, frage=lambda _: "senden")
    client.direkt = [koerper()]
    wiederholen("prompt1", client, ordner, frage=lambda _: "senden")
    versuche = versuche_lesen("prompt1", ordner)
    pruefe("Anzahl der Versuche", [len(versuche[k]) for k in FREIGEGEBEN] == [1, 2, 2, 3, 1])
    pruefe("X03 ist eine Enthaltung",
           endergebnis("prompt1", ordner)["X03"]["Drohung"] == ["nicht beurteilbar", ""])
    pruefe("Bei OpenAI gelöscht", llm.loeschen("prompt1", client, ordner))

    # Lauf 2: alles richtig, also muss die zweite Fassung gewinnen
    alles_richtig = {"X01": sofort, "X02": erinnerung, "X03": koerper(), "X04": koerper(),
                     "X05": koerper()}
    batch("prompt2", client, ordner, alles_richtig)
    pruefe("Bei OpenAI gelöscht", llm.loeschen("prompt2", client, ordner))
    pruefe("Es gilt prompt2",
           prompttest(["prompt1", "prompt2"], NACHRICHTEN, labels, ordner) == "prompt2")

    # Marker: X02 verliert den Beleg im Betreff, X03 bekommt eine neue Meldung
    ohne_x05 = {k: a for k, a in alles_richtig.items() if k != "X05"}
    batch("marker", client, ordner, {**ohne_x05, "X02": koerper(), "X03": koerper(drohung="17 Uhr")})
    pruefe("Betreff ersetzt", b"Vereinsfest" not in client.dateien["datei-ein"])
    pruefe("Bei OpenAI gelöscht", llm.loeschen("marker", client, ordner))
    batch("kontrolle", client, ordner, ohne_x05)
    pruefe("Bei OpenAI gelöscht", llm.loeschen("kontrolle", client, ordner))
    pruefe("Marker-Messung stimmt", marker_auswerten("prompt2", NACHRICHTEN, labels, ordner)
           == {"marker": 1, "kontrolle": 0})
    pruefe("Keine Datei übrig", client.dateien == {})


def main():
    eigener = prompt.JSON_FORMAT is not None
    if eigener:
        try:
            prompt.prompt_bauen("Probe", "Hallo Mia")
        except NotImplementedError:
            eigener = False
    alt = prompt.JSON_FORMAT, prompt.prompt_bauen
    if not eigener:                     # Platzhalter, solange dein Prompt noch fehlt
        prompt.JSON_FORMAT = {"type": "object"}
        prompt.prompt_bauen = lambda betreff, text: f"PLATZHALTER | {betreff} | {text}"
    try:
        with tempfile.TemporaryDirectory() as ordner:
            probelauf(Path(ordner))
    finally:
        prompt.JSON_FORMAT, prompt.prompt_bauen = alt
    print("\nProbelauf bestanden, nichts wurde gesendet. Benutzt wurde",
          "dein Prompt." if eigener else "ein Platzhalter, weil dein Prompt noch fehlt.")


if __name__ == "__main__":
    main()
