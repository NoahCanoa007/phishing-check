import pytest

from src.freigabe import freigabe_lesen, freigeben, stand_zeigen

BEKANNTE = {"X01": ("", ""), "X02": ("", ""), "X03A": ("", "")}


def test_ohne_liste_ist_nichts_freigegeben(tmp_path):
    assert freigabe_lesen(tmp_path / "liste.txt", BEKANNTE) == []


def test_eintragen_und_lesen(tmp_path, capsys):
    pfad = tmp_path / "liste.txt"
    freigeben(["X02"], pfad, BEKANNTE)
    freigeben(["X02", "X03A"], pfad, BEKANNTE)          # doppelt eintragen schadet nicht
    assert freigabe_lesen(pfad, BEKANNTE) == ["X02", "X03A"]
    stand_zeigen(pfad, BEKANNTE)
    ausgabe = capsys.readouterr().out
    assert "Freigegeben: 2 von 3" in ausgabe
    assert "Nicht freigegeben: X01" in ausgabe


def test_datei_aus_dem_windows_editor(tmp_path):
    pfad = tmp_path / "liste.txt"
    pfad.write_bytes("X01\r\n\r\nX02\r\n".encode("utf-8-sig"))
    assert freigabe_lesen(pfad, BEKANNTE) == ["X01", "X02"]


def test_falsche_kennung_bricht_ab(tmp_path):
    pfad = tmp_path / "liste.txt"
    with pytest.raises(SystemExit):
        freigeben(["X01", "X99"], pfad, BEKANNTE)
    assert not pfad.exists()                            # auch X01 wurde nicht eingetragen
    pfad.write_text("X01\nHallo Mia\n", encoding="utf-8")
    with pytest.raises(SystemExit) as abbruch:
        freigabe_lesen(pfad, BEKANNTE)
    assert "Zeile 2" in str(abbruch.value)
    assert "Mia" not in str(abbruch.value)              # der Inhalt wird nie gezeigt
