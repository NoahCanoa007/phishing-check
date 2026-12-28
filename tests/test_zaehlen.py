import pytest

from src.evaluate import NICHT_BERECHENBAR, abdeckung, f1, faelle_sortieren, precision, recall
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

# Alle Kennungen und Labels sind erfunden.


def test_vier_grundfaelle():
    labels = {"X1": VORHANDEN, "X2": NICHT_VORHANDEN, "X3": VORHANDEN, "X4": NICHT_VORHANDEN}
    ergebnisse = {"X1": VORHANDEN, "X2": VORHANDEN, "X3": NICHT_VORHANDEN, "X4": NICHT_VORHANDEN}
    faelle = faelle_sortieren(labels, ergebnisse)
    assert faelle["tp"] == ["X1"]
    assert faelle["fp"] == ["X2"]
    assert faelle["fn"] == ["X3"]
    assert faelle["tn"] == ["X4"]
    assert faelle["enthaltung"] == []
    assert abdeckung(faelle) == 1


def test_enthaltung_bei_vorhandenem_signal_gilt_als_nicht_erkannt():
    faelle = faelle_sortieren({"X1": VORHANDEN}, {"X1": NICHT_BEURTEILBAR})
    assert faelle["fn"] == ["X1"]
    assert faelle["enthaltung"] == ["X1"]


def test_enthaltung_ohne_signal_ist_kein_fehlalarm():
    faelle = faelle_sortieren({"X1": NICHT_VORHANDEN}, {"X1": NICHT_BEURTEILBAR})
    assert faelle["fp"] == []
    assert faelle["tn"] == []
    assert faelle["enthaltung"] == ["X1"]


@pytest.mark.parametrize("ergebnis", [VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR])
def test_mein_label_nicht_beurteilbar_wird_nur_gezaehlt(ergebnis):
    # Egal, was das Verfahren sagt: Der Fall kommt nicht in die Hauptauswertung
    faelle = faelle_sortieren({"X1": NICHT_BEURTEILBAR}, {"X1": ergebnis})
    assert faelle["nicht_beurteilbar"] == ["X1"]
    for art in ("gewertet", "tp", "fp", "fn", "tn", "enthaltung"):
        assert faelle[art] == []
    assert abdeckung(faelle) == NICHT_BERECHENBAR


def test_ganzes_beispiel():
    # Von Hand gezählt: 3 richtig, 1 Fehlalarm, 2 übersehen (davon 1 Enthaltung),
    # 2 richtig nicht gemeldet, 1 Enthaltung ohne Signal, 1 nicht beurteilbar
    paare = [
        (VORHANDEN, VORHANDEN), (VORHANDEN, VORHANDEN), (VORHANDEN, VORHANDEN),
        (NICHT_VORHANDEN, VORHANDEN),
        (VORHANDEN, NICHT_VORHANDEN), (VORHANDEN, NICHT_BEURTEILBAR),
        (NICHT_VORHANDEN, NICHT_VORHANDEN), (NICHT_VORHANDEN, NICHT_VORHANDEN),
        (NICHT_VORHANDEN, NICHT_BEURTEILBAR),
        (NICHT_BEURTEILBAR, VORHANDEN),
    ]
    labels = {f"X{nr}": mein_label for nr, (mein_label, _) in enumerate(paare)}
    ergebnisse = {f"X{nr}": ergebnis for nr, (_, ergebnis) in enumerate(paare)}
    faelle = faelle_sortieren(labels, ergebnisse)
    tp, fp, fn = len(faelle["tp"]), len(faelle["fp"]), len(faelle["fn"])
    assert (tp, fp, fn, len(faelle["tn"])) == (3, 1, 2, 2)
    assert len(faelle["enthaltung"]) == 2
    assert len(faelle["gewertet"]) == 9
    assert len(faelle["nicht_beurteilbar"]) == 1
    assert precision(tp, fp) == pytest.approx(3 / 4)
    assert recall(tp, fn) == pytest.approx(3 / 5)
    assert f1(tp, fp, fn) == pytest.approx(6 / 9)
    assert abdeckung(faelle) == pytest.approx(7 / 9)


def test_fehlende_nachricht_bricht_ab():
    with pytest.raises(ValueError):
        faelle_sortieren({"X1": VORHANDEN, "X2": VORHANDEN}, {"X1": VORHANDEN})


def test_falsch_geschriebenes_label_bricht_ab():
    # Sonst würde ein Tippfehler unbemerkt falsch gezählt
    with pytest.raises(ValueError):
        faelle_sortieren({"X1": "Vorhanden "}, {"X1": VORHANDEN})
