import openai
import pytest

from src import llm, prompt
from src.attrappe import KAPUTT, VERWEIGERT, Attrappe, fehlerzeile, koerper, netzfehler, zeile
from src.wiederholung import (ENTHALTUNG, endergebnis, noch_offen, probleme_ausgeben,
                              versuche_lesen, wiederholen)

# Alles erfunden, OpenAI wird durch eine Attrappe ersetzt.
NACHRICHTEN = {"X01": ("Turnier", "Hallo [NAME], das Turnier beginnt um zehn Uhr.")}
AUSFALL = netzfehler(openai.InternalServerError, 500)


@pytest.mark.parametrize("arten, offen", [
    ("ok", False),
    ("formatfehler", True),
    ("verweigerung", True),
    ("formatfehler ok", False),
    ("formatfehler formatfehler", False),
    ("verweigerung formatfehler", False),                   # zusammen nur eine Wiederholung
    ("ausfall", True),
    ("ausfall ausfall ausfall", True),
    ("ausfall ausfall ausfall ausfall", False),             # dreimal neu gesendet
    ("ausfall verweigerung", True),                         # Ausfall zählt nicht als Wiederholung
    ("verweigerung ausfall", True),
    ("verweigerung ausfall verweigerung", False),
])
def test_wann_noch_einmal_gefragt_wird(arten, offen):
    assert noch_offen([{"art": art} for art in arten.split()]) is offen


@pytest.fixture
def lauf(tmp_path, monkeypatch):
    """Gibt eine Funktion zurück, die einen Lauf mit einer Batch-Antwort anlegt."""
    monkeypatch.setattr(prompt, "JSON_FORMAT", {"type": "object"})
    monkeypatch.setattr(prompt, "prompt_bauen", lambda betreff, text: f"{betreff} | {text}")

    def anlegen(gut=(), fehler=(), direkt=()):
        client = Attrappe()
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
        client.fertig(list(gut), list(fehler))
        llm.abholen("prompt1", client, tmp_path)
        client.direkt = list(direkt)
        return client, tmp_path
    return anlegen


def noch_einmal(client, ordner):
    wiederholen("prompt1", client, ordner, frage=lambda _: "senden")


def test_formatfehler_wird_einmal_wiederholt(lauf):
    client, ordner = lauf([zeile("X01", KAPUTT)], direkt=[koerper(gewinn="Turnier")])
    with pytest.raises(SystemExit):                         # vorher keine Auswertung
        endergebnis("prompt1", ordner)
    im_batch = client.dateien["datei-ein"]
    noch_einmal(client, ordner)
    assert endergebnis("prompt1", ordner)["X01"]["Gewinn"] == ["vorhanden", "Turnier"]
    # Die Wiederholung ist genau dieselbe Anfrage wie im Batch
    assert client.aufrufe[-1][1] == llm.json.loads(im_batch)["body"]


def test_zweite_verweigerung_ist_eine_enthaltung(lauf, capsys):
    client, ordner = lauf([zeile("X01", VERWEIGERT)], direkt=[VERWEIGERT, koerper()])
    noch_einmal(client, ordner)
    noch_einmal(client, ordner)                             # darf nichts mehr senden
    assert len(client.direkt) == 1
    assert endergebnis("prompt1", ordner)["X01"] is ENTHALTUNG
    capsys.readouterr()
    probleme_ausgeben("prompt1", ordner)
    zeilen = {z.split()[0]: z.split()[1:] for z in capsys.readouterr().out.splitlines() if z}
    assert zeilen["verweigerung"] == ["1", "2", "1", "X01"]     # zuerst, alle, am Ende
    assert zeilen["formatfehler"] == ["0", "0", "0"]
    assert zeilen["ausfall"] == ["0", "0", "0"]


def test_ausfall_wird_hoechstens_dreimal_neu_gesendet(lauf):
    client, ordner = lauf(fehler=[fehlerzeile("X01")], direkt=[AUSFALL] * 5)
    for _ in range(5):
        noch_einmal(client, ordner)
    assert len(client.direkt) == 2                          # drei von fünf wurden benutzt
    assert endergebnis("prompt1", ordner)["X01"] is ENTHALTUNG


def test_ohne_bestaetigung_keine_wiederholung(lauf):
    client, ordner = lauf([zeile("X01", KAPUTT)], direkt=[koerper()])
    with pytest.raises(SystemExit):
        wiederholen("prompt1", client, ordner, frage=lambda _: "nein")
    assert len(client.direkt) == 1


def test_abbruch_geht_ohne_verlust_weiter(lauf):
    """Guthaben leer: Das zählt nicht als Versuch, danach geht es normal weiter."""
    client, ordner = lauf([zeile("X01", KAPUTT)],
                          direkt=[netzfehler(openai.RateLimitError, 429), koerper()])
    with pytest.raises(openai.RateLimitError):
        noch_einmal(client, ordner)
    assert len(versuche_lesen("prompt1", ordner)["X01"]) == 1
    noch_einmal(client, ordner)
    assert endergebnis("prompt1", ordner)["X01"]["Gewinn"][0] == "nicht vorhanden"
