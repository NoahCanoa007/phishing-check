"""Alle Domains sind frei erfunden. Es kommt keine aus data/domains.csv oder der zweiten Liste vor."""
import pytest

from src.domains import (ECHT, LOOKALIKE, bekannte_lesen, ist_buchstabendreher,
                         ist_eine_aenderung, pruefe_domain, zerlegen)
from src.rules import NICHT_BEURTEILBAR

BEKANNTE = ["musikhaus.example", "oper.example", "gartenmarkt.example", "flohmarkt.co.uk"]


@pytest.mark.parametrize("domain, erwartet", [
    ("musikhaus.example", ([], "musikhaus", "example")),
    ("shop.musikhaus.example", (["shop"], "musikhaus", "example")),
    ("a.b.musikhaus.example", (["a", "b"], "musikhaus", "example")),
    ("flohmarkt.co.uk", ([], "flohmarkt", "co.uk")),            # 3B
    ("shop.flohmarkt.co.uk", (["shop"], "flohmarkt", "co.uk")),
    ("co.uk", ([], "co", "uk")),
])
def test_zerlegen(domain, erwartet):
    assert zerlegen(domain) == erwartet


@pytest.mark.parametrize("domain", [
    "musikhaus.example", "MusikHaus.Example", "shop.musikhaus.example",
    "neu.shop.musikhaus.example", "shop.flohmarkt.co.uk",
    "muiskhaus.musikhaus.example",                              # 2A: davor darf alles stehen
])
def test_bekannte_sind_echt(domain):
    assert pruefe_domain(domain, BEKANNTE)[0] == ECHT


@pytest.mark.parametrize("domain, art", [
    ("musikhaus.test", "andere Endung"),                        # 7A
    ("oper.test", "andere Endung"),
    ("flohmarkt.uk", "andere Endung"),
    ("muiskhaus.example", "Buchstabendreher"),
    ("oepr.example", "Buchstabendreher"),                       # 5C: auch bei kurzen Namen
    ("0per.example", "ähnliche Zeichen"),
    ("gartenrnarkt.example", "ähnliche Zeichen"),
    ("f1ohmarkt.co.uk", "ähnliche Zeichen"),
    ("musikhau5.example", "ein Buchstabe geändert"),
    ("musikhau.example", "ein Buchstabe geändert"),
    ("musikhauss.example", "ein Buchstabe geändert"),
    ("musikhaus-kasse.example", "Zusatzwort"),                  # 6A
    ("mein-musikhaus-kasse.test", "Zusatzwort"),
    ("shop.musikhaus-kasse.test", "Zusatzwort"),
    ("musikhaus.kasse.test", "als Subdomain"),
    ("musikhaus.example.kasse.test", "als Subdomain"),
    ("muiskhaus.test", "Buchstabendreher"),                     # Name und Endung verändert
])
def test_nachbauten(domain, art):
    ergebnis, grund = pruefe_domain(domain, BEKANNTE)
    assert ergebnis == LOOKALIKE
    assert art in grund


@pytest.mark.parametrize("domain", [
    "chorprobe.test",                                           # 8C: ganz unbekannt
    "opel.example", "ober.example", "opern.example",            # 5C: kurzer Name, eine Änderung
    "musikhauskasse.example",                                   # 6A: ohne Bindestrich
    "operette-kasse.example",                                   # „oper“ ist nur ein Stück
    "musikhauskasse.kasse.test",
    "musikahs.example",                                         # zwei Änderungen
])
def test_ohne_aehnlichkeit_enthaelt_sich_die_regel(domain):
    assert pruefe_domain(domain, BEKANNTE)[0] == NICHT_BEURTEILBAR


@pytest.mark.parametrize("text", ["", "musikhaus", "https://musikhaus.example", "a b.example"])
def test_keine_domain(text):
    assert pruefe_domain(text, BEKANNTE) == (NICHT_BEURTEILBAR, "keine gültige Domain")


def test_bekannte_zweite_endung_ist_echt():
    assert pruefe_domain("musikhaus.test", BEKANNTE + ["musikhaus.test"])[0] == ECHT


def test_bekannte_domain_geht_vor():
    # „opre“ wäre ein Buchstabendreher von „oper“, steht aber selbst auf der Liste
    assert pruefe_domain("opre.example", BEKANNTE + ["opre.example"])[0] == ECHT


def test_example_ist_nicht_verdaechtig():
    assert pruefe_domain("chorprobe.example", BEKANNTE)[0] == NICHT_BEURTEILBAR


@pytest.mark.parametrize("name, dreher, aenderung", [
    ("motor", False, False),
    ("omtor", True, False),
    ("motro", True, False),
    ("rotom", False, False),                                    # nicht nebeneinander
    ("moto", False, True),
    ("mottor", False, True),
    ("moter", False, True),
    ("mo", False, False),
])
def test_vergleich_mit_motor(name, dreher, aenderung):
    assert ist_buchstabendreher(name, "motor") is dreher
    assert ist_eine_aenderung(name, "motor") is aenderung


def test_liste_mit_fehler_wird_nicht_benutzt(tmp_path):
    liste = tmp_path / "liste.csv"
    liste.write_text("domain\nmusikhaus.example\n", encoding="utf-8")
    assert bekannte_lesen(liste) == ["musikhaus.example"]
    for text in ("domain\nmusikhaus\n", "domain\n"):
        liste.write_text(text, encoding="utf-8")
        with pytest.raises(SystemExit):
            bekannte_lesen(liste)
