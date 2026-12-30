"""Alle Domains sind frei erfunden (.example und .test). privat/domains_neu.csv kommt nie vor."""
import hashlib

import pytest

from src import domainlisten as dl

ALT = "domain;label\nshop.musikhaus.example;echt\nmuiskhaus.example;lookalike\n"
BEKANNTE = "domain\nmusikhaus.example\ngartenverein.test\n"
NEU = "domain;label\nchorprobe.test;echt\nchorprobe-kasse.test;lookalike\n"


@pytest.fixture
def listen(tmp_path):
    """Schreibt drei erfundene Listen. Ausgabe: ihre Pfade."""
    pfade = {name: tmp_path / f"{name}.csv" for name in ("alt", "bekannte", "neu")}
    for name, text in (("alt", ALT), ("bekannte", BEKANNTE), ("neu", NEU)):
        pfade[name].write_text(text, encoding="utf-8")
    return pfade


def neu(listen):
    return dl.neu_pruefen(listen["neu"], listen["alt"], listen["bekannte"])


def bekannte(listen):
    return dl.bekannte_pruefen(listen["bekannte"], listen["alt"])


def test_beide_listen_in_ordnung(listen, capsys):
    assert neu(listen) is True
    ausgabe = capsys.readouterr().out
    assert "Gültige Einträge: 2" in ausgabe
    assert "echt: 1" in ausgabe and "lookalike: 1" in ausgabe
    assert bekannte(listen) is True
    assert "abgedeckt: 1 von 1" in capsys.readouterr().out


@pytest.mark.parametrize("zeile, meldung", [
    ("https://flohmarkt.test;echt", "Zeile 4: keine gültige Domain"),
    ("flohmarkt;echt", "Zeile 4: keine gültige Domain"),
    ("-flohmarkt.test;echt", "Zeile 4: keine gültige Domain"),
    ("info@flohmarkt.test;echt", "Zeile 4: keine gültige Domain"),
    ("flohmarkt.test ;echt", "Zeile 4: Leerzeichen"),
    ("flohmarkt.test;Echt", "Zeile 4: Label"),
    ("flohmarkt.test", "Zeile 4: Es müssen genau 2 Spalten"),
    ("flohmarkt.test,echt", "Zeile 4: Es müssen genau 2 Spalten"),
    ("CHORPROBE.test;echt", "Zeile 4 ist gleich wie Zeile 2"),
    ("muiskhaus.example;lookalike", "Schon in domains.csv: Zeile 4"),
    ("musikhaus.example;lookalike", "bekannten Domains: Zeile 4"),
])
def test_fehler_ohne_die_domain_zu_zeigen(listen, capsys, zeile, meldung):
    listen["neu"].write_text(NEU + zeile + "\n", encoding="utf-8")
    assert neu(listen) is False
    ausgabe = capsys.readouterr().out
    assert meldung in ausgabe
    for wort in ("flohmarkt", "chorprobe", "musikhaus", "muiskhaus"):
        assert wort not in ausgabe.lower()


def test_excel_datei_und_leere_zeilen(listen):
    # Excel schreibt ein unsichtbares Zeichen an den Anfang und \r\n ans Zeilenende
    listen["neu"].write_bytes(("\ufeff" + NEU + "\n;\n").replace("\n", "\r\n").encode("utf-8"))
    assert neu(listen) is True


def test_leere_vorlage_ist_nicht_fertig(listen):
    listen["neu"].write_text("domain;label\n", encoding="utf-8")
    assert neu(listen) is False


@pytest.mark.parametrize("inhalt", ["", "domain,label\n", "Domain;Label\n"])
def test_falsche_kopfzeile(listen, inhalt):
    listen["neu"].write_text(inhalt, encoding="utf-8")
    with pytest.raises(SystemExit, match="erste Zeile"):
        neu(listen)


@pytest.mark.parametrize("inhalt, meldung", [
    ("domain\ngartenverein.test\n", "abgedeckt: 0 von 1"),
    (BEKANNTE + "muiskhaus.example\n", "Lookalikes aus domains.csv: Zeile 4"),
    (BEKANNTE + "gartenverein.test\n", "Zeile 4 ist gleich wie Zeile 3"),
])
def test_fehler_bei_den_bekannten(listen, capsys, inhalt, meldung):
    listen["bekannte"].write_text(inhalt, encoding="utf-8")
    assert bekannte(listen) is False
    assert meldung in capsys.readouterr().out


def test_mehr_als_zwei_teile_ist_nur_ein_hinweis(listen, capsys):
    listen["bekannte"].write_text(BEKANNTE + "flohmarkt.co.test\n", encoding="utf-8")
    assert bekannte(listen) is True
    assert "richtig): Zeile 4" in capsys.readouterr().out


def test_aehnlicher_name_gilt_nicht_als_subdomain():
    assert dl.gehoert_zu("shop.musikhaus.example", "musikhaus.example")
    assert not dl.gehoert_zu("meinmusikhaus.example", "musikhaus.example")


def test_pruefsumme_nur_ohne_fehler(listen, monkeypatch, capsys):
    for name, pfad in (("NEU", "neu"), ("ALT", "alt"), ("BEKANNTE", "bekannte")):
        monkeypatch.setattr(dl, name, listen[pfad])
    # Hier geht es nur um die Prüfsumme, die Prüfung selbst wird ersetzt
    monkeypatch.setattr(dl, "neu_pruefen", lambda: True)
    summe = hashlib.sha256(listen["neu"].read_bytes()).hexdigest()
    assert dl.main(["neu", "pruefsumme"]) is True
    assert summe in capsys.readouterr().out
    assert dl.main(["neu"]) is True
    assert summe not in capsys.readouterr().out
    monkeypatch.setattr(dl, "neu_pruefen", lambda: False)
    assert dl.main(["neu", "pruefsumme"]) is False
    assert summe not in capsys.readouterr().out
    with pytest.raises(SystemExit):
        dl.main(["alles"])
