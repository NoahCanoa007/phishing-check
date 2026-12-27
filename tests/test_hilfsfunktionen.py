import re

from src.rules import umlaute_erlauben

# Tests für die kleinen Hilfsfunktionen, die mehrere Signale benutzen.


def test_umlaut_und_ersatzschreibweise_werden_gefunden():
    # G8: "Grüß" und "Gruess" gelten als gleich
    muster = umlaute_erlauben("Grüß Gott")
    assert re.fullmatch(muster, "Grüß Gott")
    assert re.fullmatch(muster, "Gruess Gott")


def test_wort_ohne_umlaut_bleibt_gleich():
    assert umlaute_erlauben("Hallo") == "Hallo"


def test_anderes_wort_wird_nicht_gefunden():
    # "Gruß" ist ein anderes Wort als "Grüß"
    assert re.fullmatch(umlaute_erlauben("Grüß"), "Gruß") is None
