from src.messung import REGELN
from src.pruefe_fassung import GEWAEHLT, pruefen
from src.rules import NICHT_VORHANDEN
from src.vergleich import ERSTE_FASSUNG, fassung_laden
from tests.test_vergleich import NACHRICHTEN, mappe_bauen

# Die Mappe mit zwei erfundenen Nachrichten kommt aus test_vergleich.py.


def pruefe_kein_mailtext(ausgabe):
    for betreff, text in NACHRICHTEN.values():
        for wort in (betreff + " " + text).split():
            wort = wort.strip(".,[]")
            if len(wort) >= 6:
                assert wort not in ausgabe


def test_zusammengesetzte_fassung_stimmt(tmp_path, capsys):
    assert set(GEWAEHLT) == set(REGELN)
    assert pruefen(mappe_bauen(tmp_path), 2)
    ausgabe = capsys.readouterr().out
    assert "Alles stimmt" in ausgabe
    pruefe_kein_mailtext(ausgabe)


def test_falsche_fassung_faellt_auf(tmp_path, capsys):
    # Bei Drohung und Zeitdruck wird absichtlich die alte Regel eingesetzt
    alt = fassung_laden(ERSTE_FASSUNG)
    falsch = {**REGELN, "Drohung": alt["Drohung"], "Zeitdruck": alt["Zeitdruck"]}
    assert not pruefen(mappe_bauen(tmp_path), 2, falsch)
    ausgabe = capsys.readouterr().out
    assert ausgabe.count("Abweichung bei:") == 2
    assert "Abweichung bei: X01" in ausgabe
    assert "nicht einfrieren" in ausgabe
    pruefe_kein_mailtext(ausgabe)


def test_anderer_beleg_faellt_auf(tmp_path, capsys):
    falsch = {**REGELN, "Gewinn": lambda betreff, text: (NICHT_VORHANDEN, "anderer Beleg")}
    assert not pruefen(mappe_bauen(tmp_path), 2, falsch)
    assert "Abweichung bei: X01 X02" in capsys.readouterr().out
