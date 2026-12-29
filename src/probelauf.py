"""Kompletter Probelauf mit erfundenen Nachrichten. Es wird nichts gesendet.

OpenAI wird durch eine Attrappe ersetzt. Weder die Mappe noch .env werden geöffnet, alle
Dateien liegen in einem Ordner, der am Ende wieder verschwindet. Geprüft wird der ganze
Weg: freigeben, senden, abholen, wiederholen, auswerten, Prompt wählen, Marker messen,
Testläufe auswerten, löschen. Benutzt wird der echte Prompt aus src/prompt.py. Ob das
echte Modell brauchbar antwortet, zeigt der Probelauf nicht.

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
from src.testlauf import testlauf_auswerten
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

# Erfundene Testmenge: vier „echte“ Nachrichten und ein Vergleichspaar. X14 wird nicht freigegeben.
TESTMENGE = {
    "X11": ("Schachclub", "Hallo Mia, bitte gib uns umgehend Bescheid."),
    "X12": ("Musikschule", "Hallo Ben, der Unterricht beginnt um zehn Uhr."),
    "K10": ("Theater", "Hallo Ida, die Karten liegen an der Kasse."),
    "X14": ("Privat", "Hallo Jan, diese Nachricht ist nicht freigegeben."),
    "V01A": ("Turnverein", "Hallo Tom, bitte bring die Matten mit."),
    "V01B": ("Turnverein", "Hallo Tom, bitte bring die Matten noch heute mit."),
}
TEST_FREIGEGEBEN = ["X11", "X12", "K10", "V01A", "V01B"]
TEST_ZEITDRUCK = ("X11", "V01B")


def pruefe(name, stimmt):
    print(f"  {'OK    ' if stimmt else 'FEHLER'} {name}")
    if not stimmt:
        sys.exit("Der Probelauf ist gescheitert.")


def labels_bauen(nachrichten, mit_zeitdruck):
    labels = {s: {k: NICHT_VORHANDEN for k in nachrichten} for s in REGELN}
    for kennung in mit_zeitdruck:
        labels["Zeitdruck"][kennung] = VORHANDEN
    return labels


def batch(lauf, client, ordner, gut, fehler=(), nachrichten=NACHRICHTEN, liste="freigabe.txt"):
    """Ein Lauf von senden bis abholen. gut = {Kennung: Antwort}"""
    print(f"\n=== Lauf {lauf} ===")
    freigegeben = freigabe_lesen(ordner / liste, nachrichten)
    llm.senden(lauf, client, nachrichten, freigegeben, ordner, frage=lambda _: "senden")
    client.fertig([zeile(k, a) for k, a in gut.items()], [fehlerzeile(k) for k in fehler])
    pruefe("Antworten vollständig gespeichert", llm.abholen(lauf, client, ordner))


def probelauf(ordner):
    labels = labels_bauen(NACHRICHTEN, ZEITDRUCK)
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

    # Testmenge: Das Modell übersieht X11 im ersten Durchlauf und findet es in den anderen
    freigeben(TEST_FREIGEGEBEN, ordner / "freigabe_test.txt", TESTMENGE)
    richtig = {"X11": koerper(zeitdruck="umgehend"), "X12": koerper(), "K10": koerper(),
               "V01A": koerper(), "V01B": koerper(zeitdruck="noch heute")}
    for lauf, antworten in (("test1", {**richtig, "X11": koerper()}), ("test2", richtig),
                            ("test3", richtig)):
        batch(lauf, client, ordner, antworten, (), TESTMENGE, "freigabe_test.txt")
        pruefe("Bei OpenAI gelöscht", llm.loeschen(lauf, client, ordner))
    ergebnis = testlauf_auswerten(TESTMENGE, labels_bauen(TESTMENGE, TEST_ZEITDRUCK), ordner)
    pruefe("Der erste Durchlauf zählt, nicht der beste",
           ergebnis["F1"]["Regeln"]["Zeitdruck"] == 1 and ergebnis["F1"]["Modell"]["Zeitdruck"] == 0)
    pruefe("Beide Verfahren erkennen das Paar", ergebnis["Paare"] == {"Regeln": 1, "Modell": 1})
    pruefe("Schwankung gezählt", ergebnis["gleich"]["Zeitdruck"] == 2)
    pruefe("Keine Datei übrig", client.dateien == {})


def main():
    # prompt2 gibt es nur hier, damit auch der Vergleich zweier Fassungen geprüft wird.
    # Für den Probelauf wird es kurz eingesetzt und danach zurückgestellt.
    alt = prompt.ANWEISUNGEN["prompt2"], prompt.GUELTIGE_FASSUNG
    if prompt.ANWEISUNGEN["prompt2"] is None:
        prompt.ANWEISUNGEN["prompt2"] = prompt.ANWEISUNGEN["prompt1"] + "\n(nur für den Probelauf)"
    prompt.GUELTIGE_FASSUNG = "prompt2"
    try:
        with tempfile.TemporaryDirectory() as ordner:
            probelauf(Path(ordner))
    finally:
        prompt.ANWEISUNGEN["prompt2"], prompt.GUELTIGE_FASSUNG = alt
    print("\nProbelauf mit deinem Prompt bestanden, nichts wurde gesendet.")


if __name__ == "__main__":
    main()
