import pytest

from src.evaluate import NICHT_BERECHENBAR, f1, precision, recall

# Alle Zahlen sind erfunden.
# tp = richtig gemeldet, fp = Fehlalarm, fn = übersehen


def test_beispiel_mit_treffern_fehlalarmen_und_uebersehenen():
    assert precision(tp=8, fp=2) == pytest.approx(0.8)  # 8 von 10 Meldungen
    assert recall(tp=8, fn=4) == pytest.approx(8 / 12)  # 8 von 12 vorhandenen
    assert f1(tp=8, fp=2, fn=4) == pytest.approx(16 / 22)


def test_alles_richtig_ergibt_eins():
    assert precision(tp=5, fp=0) == 1
    assert recall(tp=5, fn=0) == 1
    assert f1(tp=5, fp=0, fn=0) == 1


def test_vorhandenes_signal_nie_gemeldet():
    # Festlegung: F1 ist hier 0 und nicht N/A
    assert precision(tp=0, fp=0) == NICHT_BERECHENBAR
    assert recall(tp=0, fn=6) == 0
    assert f1(tp=0, fp=0, fn=6) == 0


def test_nur_fehlalarme():
    # Das Signal kommt nie vor, wird aber dreimal gemeldet
    assert precision(tp=0, fp=3) == 0
    assert recall(tp=0, fn=0) == NICHT_BERECHENBAR
    assert f1(tp=0, fp=3, fn=0) == 0


def test_signal_kommt_nie_vor_und_wird_nie_gemeldet():
    # Überall Division durch null
    assert precision(tp=0, fp=0) == NICHT_BERECHENBAR
    assert recall(tp=0, fn=0) == NICHT_BERECHENBAR
    assert f1(tp=0, fp=0, fn=0) == NICHT_BERECHENBAR


def test_fehlalarme_und_uebersehene_werden_nicht_vertauscht():
    # Viele Fehlalarme, wenig übersehen: Precision niedrig, Recall hoch
    assert precision(tp=3, fp=9) == pytest.approx(0.25)
    assert recall(tp=3, fn=1) == pytest.approx(0.75)
    assert f1(tp=3, fp=9, fn=1) == pytest.approx(0.375)
