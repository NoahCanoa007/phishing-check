"""Alle Texte und Adressen sind frei erfunden. privat/links.csv kommt hier nie vor."""
import hashlib

import pytest

from src import linkliste as ll

GUT = ("sichtbar;ziel;label\n"
       "musikhaus.example;https://kasse.test/login;verdächtig\n"
       "Zum Spielplan für Mädchen;https://shop.musikhaus.example/plan?tag=1&ort=2;harmlos\n")


@pytest.fixture
def liste(tmp_path):
    pfad = tmp_path / "links.csv"
    pfad.write_text(GUT, encoding="utf-8")
    return pfad


def test_liste_in_ordnung(liste, capsys):
    assert ll.liste_pruefen(liste) is True
    ausgabe = capsys.readouterr().out
    assert "Gültige Einträge: 2" in ausgabe
    assert "verdächtig: 1" in ausgabe and "harmlos: 1" in ausgabe
    assert ll.liste_lesen(liste)[0][1] == (
        3, "Zum Spielplan für Mädchen", "https://shop.musikhaus.example/plan?tag=1&ort=2", "harmlos")


@pytest.mark.parametrize("zeile, meldung", [
    ("Hier klicken;https://kasse.test", "Zeile 4: Es müssen genau 3 Spalten"),
    ("Hier; klicken;https://kasse.test;harmlos", "Zeile 4: Es müssen genau 3 Spalten"),
    ("Hier klicken ;https://kasse.test;harmlos", "Zeile 4: Leerzeichen"),
    (";https://kasse.test;harmlos", "Zeile 4: sichtbar ist leer"),
    ("Hier klicken;kasse.test;harmlos", "Zeile 4: ziel"),
    ("Hier klicken;https://kasse;harmlos", "Zeile 4: ziel"),
    ("Hier klicken;https://kasse .test;harmlos", "Zeile 4: ziel"),
    ("Hier klicken;mailto:info@kasse.test;harmlos", "Zeile 4: ziel"),
    ("Hier klicken;https://[kasse.test;harmlos", "Zeile 4: ziel"),
    ("Hier klicken;https://kasse.test;verdaechtig", "Zeile 4: Label"),
    ("Hier klicken;https://kasse.test;Harmlos", "Zeile 4: Label"),
    ("Musikhaus.example;https://KASSE.test/login;harmlos", "Zeile 4 ist gleich wie Zeile 2"),
])
def test_fehler_ohne_inhalt_zu_zeigen(liste, capsys, zeile, meldung):
    liste.write_text(GUT + zeile + "\n", encoding="utf-8")
    assert ll.liste_pruefen(liste) is False
    ausgabe = capsys.readouterr().out
    assert meldung in ausgabe
    for wort in ("kasse", "musikhaus", "spielplan", "klicken"):
        assert wort not in ausgabe.lower()


@pytest.mark.parametrize("ziel", ["http://192.0.2.7/konto", "https://musikhaus.example@kasse.test",
                                  "https://kasse.test:8080/a"])
def test_technische_tricks_sind_erlaubte_eintraege(liste, ziel):
    liste.write_text(GUT + f"Hier klicken;{ziel};verdächtig\n", encoding="utf-8")
    assert ll.liste_pruefen(liste) is True


@pytest.mark.parametrize("codierung", ["utf-8", "utf-8-sig"])
def test_windows_editor(liste, codierung):
    # Der Editor speichert als UTF-8, mit oder ohne BOM, mit \r\n am Zeilenende
    liste.write_bytes((GUT + "\n").replace("\n", "\r\n").encode(codierung))
    assert ll.liste_pruefen(liste) is True


@pytest.mark.parametrize("codierung", ["cp1252", "utf-16"])
def test_falsche_codierung(liste, codierung):
    liste.write_bytes(GUT.encode(codierung))
    with pytest.raises(SystemExit, match="UTF-8"):
        ll.liste_pruefen(liste)


@pytest.mark.parametrize("inhalt", ["", "sichtbar,ziel,label\n", "ziel;sichtbar;label\n"])
def test_falsche_kopfzeile(liste, inhalt):
    liste.write_text(inhalt, encoding="utf-8")
    with pytest.raises(SystemExit, match="erste Zeile"):
        ll.liste_pruefen(liste)


def test_leere_vorlage_ist_nicht_fertig(liste):
    liste.write_text("sichtbar;ziel;label\n", encoding="utf-8")
    assert ll.liste_pruefen(liste) is False


def test_pruefsumme_nur_ohne_fehler(liste, capsys):
    summe = hashlib.sha256(liste.read_bytes()).hexdigest()
    assert ll.main(["pruefsumme"], liste) is True
    assert summe in capsys.readouterr().out
    assert ll.main([], liste) is True
    assert "SHA-256" not in capsys.readouterr().out
    liste.write_text(GUT + "falsch\n", encoding="utf-8")
    assert ll.main(["pruefsumme"], liste) is False
    assert "SHA-256" not in capsys.readouterr().out
    with pytest.raises(SystemExit):
        ll.main(["alles"], liste)
