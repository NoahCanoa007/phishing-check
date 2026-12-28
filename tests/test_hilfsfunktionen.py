import re

from src.rules import ist_verneint, saetze_finden, umlaute_erlauben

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


def test_punkt_beendet_einen_satz():
    # G3: Satzzeichen, Leerzeichen, großer Buchstabe oder Platzhalter
    text = "Der Kurs beginnt. Bring Stifte mit! [NAME] kommt auch."
    assert saetze_finden(text) == ["Der Kurs beginnt.", "Bring Stifte mit!", "[NAME] kommt auch."]


def test_datum_und_abkuerzung_beenden_keinen_satz():
    # G3: Der Punkt gehört zum Datum oder zur Abkürzung
    text = "Am 15.01. Treffen in Raum Nr. Vier."
    assert saetze_finden(text) == [text]


def test_nur_eine_leere_zeile_beendet_einen_satz():
    # G4: Ein einfacher Zeilenumbruch beendet keinen Satz
    assert saetze_finden("Der Kurs\nbeginnt heute\n\nBis bald") == ["Der Kurs\nbeginnt heute", "Bis bald"]


def test_verneinung_nur_im_selben_satzteil():
    # G6: Es zählt nur der Satzteil bis zum nächsten Komma
    satz = "Komm zum Kurs, wenn du nicht krank bist"
    assert ist_verneint(satz, [(0, 4)]) is False                    # "Komm"
    assert ist_verneint(satz, [(satz.index("krank"), len(satz))]) is True


def test_komma_in_einer_zahl_trennt_keinen_satzteil():
    satz = "Das kostet 10,50 Euro nicht"
    assert ist_verneint(satz, [(0, 3)]) is True


# --- Programmfehler vom 28.12., gefunden vom pruefer ---


def test_zahl_am_satzende_beendet_den_satz():
    # G3: "Raum 12." ist kein Datum, also ist der Satz zu Ende
    text = "Das Training ist in Raum 12. Bring Stifte mit."
    assert saetze_finden(text) == ["Das Training ist in Raum 12.", "Bring Stifte mit."]


def test_jahreszahl_am_satzende_beendet_den_satz():
    # G3: Der Punkt nach dem Jahr gehört nicht mehr zum Datum
    text = "Das Konzert ist am 3. Mai 2027. Bring Stifte mit."
    assert saetze_finden(text) == ["Das Konzert ist am 3. Mai 2027.", "Bring Stifte mit."]


def test_datum_und_ordnungszahl_beenden_keinen_satz():
    # Gegenprobe: Hier gehört der Punkt zur Zahl
    text = "Am 3. Mai bekommt die 2. Gruppe den 1. Preis."
    assert saetze_finden(text) == [text]
