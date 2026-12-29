import pytest

from src import probelauf
from src.evaluate import NICHT_BERECHENBAR, durchschnitt
from src.marker import vergleichen
from src.messung import REGELN
from src import prompttest
from src.prompttest import abweichungen, belege_sortieren, belege_zaehlen, prompt_waehlen
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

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
    assert belege_sortieren(antworten, nachrichten) == {
        "gefunden": [("Drohung", "X01"), ("Gewinn", "X01")],
        "nicht gefunden": [("Anrede", "X01")], "ohne Beleg": [("Zeitdruck", "X01")]}
    # Ein Zitat über Betreff und Text hinweg gilt nicht
    antworten = {"X01": {"Drohung": [VORHANDEN, "Kursliste Die Liste"]}}
    assert belege_zaehlen(antworten, nachrichten) == (1, 0, 0)


# --- Abweichungen vom Label ---


def test_abweichungen_nennt_jede_art():
    # Alle neun Kombinationen: drei stimmen überein, sechs weichen ab
    werte = (VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR)
    labels = {f"X{i}{j}": werte[i] for i in range(3) for j in range(3)}
    modell = {f"X{i}{j}": werte[j] for i in range(3) for j in range(3)}
    assert abweichungen(labels, modell) == {
        "übersehen": ["X01"],
        "Enthaltung, mein Label „vorhanden“": ["X02"],
        "Fehlalarm": ["X10"],
        "Enthaltung, mein Label „nicht vorhanden“": ["X12"],
        "mein Label „nicht beurteilbar“, Modell „vorhanden“": ["X20"],
        "mein Label „nicht beurteilbar“, Modell „nicht vorhanden“": ["X21"],
    }


def test_keine_abweichung():
    assert abweichungen({"X01": VORHANDEN}, {"X01": VORHANDEN}) == {}


def test_ausgabe_eines_laufs(monkeypatch, capsys):
    """Zahlen für beide Verfahren, Kennungen und Belege, aber kein Text und kein Zitat."""
    nachrichten = {"X01": ("Kursliste", "Bitte antworte sofort wegen der Kuchenliste."),
                   "X02": ("Turnier", "Das Turnier beginnt in der Sporthalle."),
                   "X03": ("Theater", "Die Karten liegen an der Kasse.")}
    labels = {s: {k: NICHT_VORHANDEN for k in nachrichten} for s in REGELN}
    labels["Zeitdruck"]["X01"] = VORHANDEN
    labels["Drohung"]["X03"] = NICHT_BEURTEILBAR
    antworten = {k: {s: NEIN for s in REGELN} for k in nachrichten}
    antworten["X02"]["Gewinn"] = [VORHANDEN, "erfundenes Zitat"]
    monkeypatch.setattr(prompttest, "endergebnis", lambda lauf, ordner: antworten)
    monkeypatch.setattr(prompttest, "probleme_ausgeben", lambda lauf, ordner: None)

    werte, kennungen = prompttest.lauf_auswerten("prompt1", nachrichten, labels, None)
    ausgabe = capsys.readouterr().out
    zeilen = [" ".join(zeile.split()) for zeile in ausgabe.splitlines()]
    assert kennungen == set(nachrichten)
    assert werte["Zeitdruck"] == werte["Gewinn"] == 0
    # Reihenfolge: TP FP FN TN Enthaltungen, nicht beurteilbar, F1
    assert "Zeitdruck Modell 0 0 1 2 0 0 0,00" in zeilen
    assert "Regeln 1 0 0 2 0 0 1,00" in zeilen
    assert "Drohung Modell 0 0 0 2 0 1 N/A" in zeilen
    assert "Mittlerer F1-Wert: Modell 0,00, Regeln 1,00" in zeilen
    stelle = zeilen.index("Zeitdruck: 1")
    assert zeilen[stelle + 1] == "übersehen: X01"
    assert zeilen[zeilen.index("Gewinn: 1") + 1] == "Fehlalarm: X02"
    assert "Belege des Modells: 0 von 1 wörtlich gefunden" in zeilen
    assert zeilen[zeilen.index("nicht gefunden: 1") + 1] == "Gewinn: X02"
    for geheim in ("Kuchenliste", "Sporthalle", "Kasse", "Kursliste", "erfundenes Zitat"):
        assert geheim not in ausgabe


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
