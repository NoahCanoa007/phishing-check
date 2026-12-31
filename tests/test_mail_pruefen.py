"""Alle Mails, Namen und Adressen sind frei erfunden."""
import pytest

from src import mail_pruefen as mp
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

BEKANNTE = ["musikhaus.example"]
MAIL = {"absender": "chor@muiskhaus.example", "betreff": "Probe", "textart": "HTML",
        "text": "Hallo Mira,\n\ndie Probe ist am Montag.",
        "links": [("musikhaus.example", "https://kasse.test"), ("", "https://musikhaus.example/a")],
        "anhaenge": ["Plan.pdf.exe", "Plan.pdf"]}


@pytest.mark.parametrize("text, name, erwartet", [
    ("Siehe https://kasse.test/a?b=1.", "", "Siehe [LINK]."),
    ("Siehe www.kasse.test/plan, bitte", "", "Siehe [LINK], bitte"),
    ("Auf musikhaus.example steht mehr", "", "Auf [LINK] steht mehr"),
    ("Schreib an chor.leitung@musikhaus.example!", "", "Schreib an [EMAIL]!"),
    ("Siehe Plan.pdf", "", "Siehe Plan.pdf"),                       # Dateiname
    ("Konto gesperrt.Bitte warten", "", "Konto gesperrt.Bitte warten"),     # vergessenes Leerzeichen
    ("Hallo Mira,", "Mira", "Hallo [NAME],"),                       # 2A
    ("Hallo Mira Beispiel,", "Mira Beispiel", "Hallo [NAME],"),
    ("Hallo Frau Beispiel,", "Mira Beispiel", "Hallo Frau [NAME],"),
    ("Hallo Miranda,", "Mira", "Hallo Miranda,"),                   # nur ganze Wörter
    ("Hallo Mira,", "", "Hallo Mira,"),
    ("Hallo A.B,", "A.B", "Hallo [NAME],"),                         # Punkt ist kein Suchzeichen
])
def test_platzhalter(text, name, erwartet):
    assert mp.platzhalter_einsetzen(text, name) == erwartet


def test_alle_regeln_bekommen_ihre_teile():
    ergebnis = mp.pruefe_mail(MAIL, BEKANNTE, "Mira")
    assert list(ergebnis["text"]) == list(mp.TEXTREGELN)
    assert ergebnis["text"]["Unpersönliche Anrede"][0] == NICHT_VORHANDEN
    assert ergebnis["absender"][0] == "lookalike"                   # 4B
    assert [paar[0] for paar in ergebnis["links"]] == ["verdächtig", "harmlos"]
    assert [paar[0] for paar in ergebnis["anhaenge"]] == ["gefährlich", "harmlos"]


def test_ohne_namen_ist_die_anrede_nicht_beurteilbar():             # 2A
    anrede = mp.pruefe_mail(MAIL, BEKANNTE)["text"]["Unpersönliche Anrede"]
    assert anrede == (NICHT_BEURTEILBAR, "kein Name des Empfängers angegeben")


def test_anderer_name_gilt_als_unpersoenlich():
    # Bekannte Grenze: Steht ein anderer Name in der Mail als angegeben, meldet die Regel ihn
    assert mp.pruefe_mail(MAIL, BEKANNTE, "Juri")["text"]["Unpersönliche Anrede"][0] == VORHANDEN


def test_fehlender_betreff_und_absender(monkeypatch):
    bekommen = []
    monkeypatch.setitem(mp.TEXTREGELN, "Zeitdruck", lambda b, t: bekommen.append(b) or (NICHT_VORHANDEN, ""))
    ergebnis = mp.pruefe_mail({**MAIL, "betreff": "", "absender": ""}, BEKANNTE)
    assert bekommen == ["[nicht sichtbar]"]
    assert ergebnis["absender"] == (NICHT_BEURTEILBAR, "keine Absenderadresse")


def test_bericht_ohne_gesamturteil_und_ohne_steuerzeichen():
    boese = {**MAIL, "betreff": "Probe\x1b[2J", "anhaenge": ["Plan\u202efdp.exe", "Plan.pdf"]}
    text = mp.bericht(boese, mp.pruefe_mail(boese, BEKANNTE, "Mira"))
    assert "\x1b" not in text and "\u202e" not in text
    assert "\\x1b" in text and "\\u202e" in text
    assert "Kein Gesamturteil" in text                              # 5A
    assert "[ohne Text] -> https://musikhaus.example/a: harmlos" in text


def test_befehl(tmp_path, capsys):
    pfad = tmp_path / "probe.eml"
    pfad.write_bytes(b"From: chor@musikhaus.example\nSubject: Probe\n\nHallo Mira,\n\nbis Montag.")
    mp.main([str(pfad), "Mira"])
    assert "Unpersönliche Anrede: nicht vorhanden" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="nicht geöffnet"):
        mp.main([str(tmp_path / "fehlt.eml")])
    with pytest.raises(SystemExit, match="Bitte angeben"):
        mp.main([])
    pfad.write_bytes(b"")
    with pytest.raises(SystemExit, match="Abgelehnt"):
        mp.main([str(pfad)])
