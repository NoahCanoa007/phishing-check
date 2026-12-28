import pytest

from src import probelauf
from src.evaluate import NICHT_BERECHENBAR, durchschnitt
from src.marker import vergleichen
from src.messung import REGELN
from src.prompttest import belege_zaehlen, prompt_waehlen
from src.rules import NICHT_VORHANDEN, VORHANDEN

NEIN = [NICHT_VORHANDEN, ""]


# --- Mittlerer F1-Wert ---


def test_durchschnitt():
    assert durchschnitt({"A": 0.5, "B": 1.0}, {"A": 0.0, "B": 0.5}) == (0.75, 0.25, [])


def test_nur_signale_mit_zwei_werten_zaehlen():
    # B fehlt bei der ersten Fassung und wird deshalb bei beiden weggelassen
    werte = durchschnitt({"A": 0.5, "B": NICHT_BERECHENBAR}, {"A": 0.4, "B": 1.0})
    assert werte == (0.5, 0.4, ["B"])


def test_null_ist_ein_wert():
    assert durchschnitt({"A": 0.0, "B": 1.0}, {"A": 1.0, "B": 1.0}) == (0.5, 1.0, [])


def test_kein_gemeinsamer_wert():
    ohne = {"A": NICHT_BERECHENBAR}
    assert durchschnitt(ohne, {"A": 1.0}) == (NICHT_BERECHENBAR, NICHT_BERECHENBAR, ["A"])


def test_verschiedene_signale_sind_ein_fehler():
    with pytest.raises(ValueError):
        durchschnitt({"A": 1.0}, {"B": 1.0})


@pytest.mark.parametrize("mittel1, mittel2, fassung", [
    (0.5, 0.6, "prompt2"),
    (0.6, 0.5, "prompt1"),
    (0.5, 0.5, "prompt1"),
    (0.3, 0.1 + 0.2, "prompt1"),                    # Rechenfehler des Computers, gleich viel
    (NICHT_BERECHENBAR, NICHT_BERECHENBAR, "prompt1"),
])
def test_welcher_prompt_gilt(mittel1, mittel2, fassung):
    assert prompt_waehlen(mittel1, mittel2) == fassung


def test_belege_zaehlen():
    nachrichten = {"X01": ("Kursliste", "Die Liste hängt in der Aula.")}
    antworten = {"X01": {"Drohung": [VORHANDEN, "Kursliste"], "Gewinn": [VORHANDEN, "in der  Aula"],
                         "Anrede": [VORHANDEN, "erfunden"], "Zeitdruck": [VORHANDEN, ""],
                         "Rechtschreibung": [NICHT_VORHANDEN, "Aula"]}}
    assert belege_zaehlen(antworten, nachrichten) == (4, 2, 1)
    # Ein Zitat über Betreff und Text hinweg gilt nicht
    antworten = {"X01": {"Drohung": [VORHANDEN, "Kursliste Die Liste"]}}
    assert belege_zaehlen(antworten, nachrichten) == (1, 0, 0)


# --- Marker ---


@pytest.mark.parametrize("vorher, nachher, gruppe", [
    (NEIN, [VORHANDEN, "Aula"], "neu"),
    ([VORHANDEN, "Aula"], NEIN, "weg"),
    ([VORHANDEN, "Kursliste"], NEIN, "betreff"),
    ([VORHANDEN, "erfunden"], NEIN, "weg"),
    ([VORHANDEN, "Liste"], NEIN, "weg"),            # steht auch im Text
    ([VORHANDEN, "Aula"], [VORHANDEN, "Liste"], None),
    (NEIN, NEIN, None),
])
def test_marker_vergleich(vorher, nachher, gruppe):
    nachrichten = {"X01": ("Kursliste", "Die Liste hängt in der Aula.")}
    alt = {"X01": {**{s: NEIN for s in REGELN}, "Drohung": vorher}}
    neu = {"X01": {**{s: NEIN for s in REGELN}, "Drohung": nachher}}
    ergebnis = vergleichen(alt, neu, nachrichten, ["X01"])["Drohung"]
    assert {name for name, liste in ergebnis.items() if liste} == ({gruppe} if gruppe else set())


# --- Der ganze Ablauf ---


def test_probelauf_ohne_verbindung(monkeypatch, capsys):
    def verboten(*angaben, **mehr):
        raise AssertionError("Der Probelauf darf keine Verbindung öffnen.")

    monkeypatch.setattr("socket.socket.connect", verboten)
    monkeypatch.setattr("src.llm.verbindung", verboten)
    monkeypatch.setattr("src.llm.schluessel_lesen", verboten)
    probelauf.main()
    ausgabe = capsys.readouterr().out
    assert "Probelauf mit deinem Prompt bestanden, nichts wurde gesendet." in ausgabe
    assert "FEHLER" not in ausgabe
    for _betreff, text in [*probelauf.NACHRICHTEN.values(), *probelauf.TESTMENGE.values()]:
        assert text not in ausgabe
        for wort in ("Kuchenliste", "Notenhefte", "Vereinsfest", "Aula", "Halle"):
            assert wort not in ausgabe


def test_probelauf_bemerkt_fehler(monkeypatch):
    monkeypatch.setattr(probelauf, "marker_auswerten", lambda *angaben: {"marker": 0})
    with pytest.raises(SystemExit):
        probelauf.main()
