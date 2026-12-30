"""Alle Dateinamen sind frei erfunden. privat/dateinamen.csv kommt hier nie vor."""
import hashlib

import pytest

from src import dateiliste as dl

GUT = ("dateiname;label\n"
       "Chorplan   Frühling.pdf;harmlos\n"
       "Notenblatt.pdf          .exe;gefährlich\n")


@pytest.fixture
def liste(tmp_path):
    pfad = tmp_path / "dateinamen.csv"
    pfad.write_text(GUT, encoding="utf-8")
    return pfad


def test_liste_in_ordnung(liste, capsys):
    assert dl.main([], liste) is True
    ausgabe = capsys.readouterr().out
    assert "Gültige Einträge: 2" in ausgabe
    assert "gefährlich: 1" in ausgabe and "harmlos: 1" in ausgabe
    assert "Hinweis" not in ausgabe and "SHA-256" not in ausgabe


def test_leerzeichen_bleiben_erhalten(liste):
    eintraege, _ = dl.liste_lesen(liste)
    assert eintraege == [(2, "Chorplan   Frühling.pdf", "harmlos"),
                         (3, "Notenblatt.pdf          .exe", "gefährlich")]


@pytest.mark.parametrize("zeile, meldung", [
    ("Chorplan.pdf", "Zeile 4: Es müssen genau 2 Spalten"),
    ("Chor;plan.pdf;harmlos", "Zeile 4: Es müssen genau 2 Spalten"),
    (" ;harmlos", "Zeile 4: dateiname ist leer"),
    ("Ordner/Chorplan.pdf;harmlos", "Zeile 4: Zeichen"),
    ('"Chorplan.pdf";harmlos', "Zeile 4: Zeichen"),
    ("Chorplan.pdf;gefaehrlich", "Zeile 4: Label"),
    ("Chorplan.pdf;Harmlos", "Zeile 4: Label"),
    ("Chorplan.pdf; harmlos", "Zeile 4: Label"),
    ("chorplan   frühling.PDF;harmlos", "Zeile 4 ist gleich wie Zeile 2"),
])
def test_fehler_ohne_inhalt(liste, capsys, zeile, meldung):
    liste.write_text(GUT + zeile + "\n", encoding="utf-8")
    assert dl.main(["pruefsumme"], liste) is False
    ausgabe = capsys.readouterr().out
    assert meldung in ausgabe
    assert "chor" not in ausgabe.lower() and "notenblatt" not in ausgabe.lower()
    assert "SHA-256" not in ausgabe


def test_andere_anzahl_leerzeichen_ist_nicht_doppelt(liste):
    liste.write_text(GUT + "Chorplan Frühling.pdf;harmlos\n", encoding="utf-8")
    assert dl.liste_pruefen(liste) is True


@pytest.mark.parametrize("name", ["Chorplan.exe ", " Chorplan.exe"])
def test_leerzeichen_am_rand_ist_nur_ein_hinweis(liste, capsys, name):
    liste.write_text(GUT + name + ";gefährlich\n", encoding="utf-8")
    assert dl.liste_pruefen(liste) is True
    assert "Hinweis: Zeile 4" in capsys.readouterr().out
    assert dl.liste_lesen(liste)[0][-1][1] == name


@pytest.mark.parametrize("inhalt", [
    GUT.encode("utf-8-sig"),                                    # mit BOM
    GUT.replace("\n", "\r\n").encode("utf-8"),                  # Windows-Zeilenenden
    GUT.rstrip("\n").encode("utf-8") + b"\n\n;\n",              # leere Zeilen
])
def test_speicherung_im_windows_editor(liste, inhalt):
    liste.write_bytes(inhalt)
    assert dl.liste_lesen(liste)[0][0] == (2, "Chorplan   Frühling.pdf", "harmlos")
    assert dl.liste_pruefen(liste) is True


@pytest.mark.parametrize("inhalt, meldung", [
    (GUT.encode("cp1252"), "UTF-8"),
    (b"", "erste Zeile"),
    (b"name;label\n", "erste Zeile"),
])
def test_abbruch(liste, inhalt, meldung):
    liste.write_bytes(inhalt)
    with pytest.raises(SystemExit, match=meldung):
        dl.liste_lesen(liste)


def test_datei_fehlt(tmp_path):
    with pytest.raises(SystemExit, match="gibt es nicht"):
        dl.liste_lesen(tmp_path / "fehlt.csv")


def test_nur_kopfzeile_ist_nicht_in_ordnung(liste):
    liste.write_text("dateiname;label\n", encoding="utf-8")
    assert dl.main(["pruefsumme"], liste) is False


def test_pruefsumme(liste, capsys):
    vorher = liste.read_bytes()
    assert dl.main(["pruefsumme"], liste) is True
    assert hashlib.sha256(vorher).hexdigest() in capsys.readouterr().out
    assert liste.read_bytes() == vorher                         # nichts verändert


def test_falscher_befehl(liste):
    with pytest.raises(SystemExit, match="pruefsumme"):
        dl.main(["zeigen"], liste)
