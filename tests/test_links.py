"""Alle Texte und Adressen sind frei erfunden. Aus privat/links.csv kommt hier nichts vor."""
import pytest

from src.linkliste import HARMLOS, VERDAECHTIG
from src.links import hauptdomain, pruefe_link, sichtbare_domain, ziel_lesen
from src.rules import NICHT_BEURTEILBAR

BEKANNTE = ["musikhaus.example", "gartenmarkt.example", "flohmarkt.co.uk"]


@pytest.mark.parametrize("text, erwartet", [
    ("musikhaus.example", "musikhaus.example"),
    ("https://Shop.Musikhaus.example/noten?tag=1", "shop.musikhaus.example"),
    ("Noten gibt es auf musikhaus.example.", "musikhaus.example"),      # 1B: mitten im Satz
    ("(siehe musikhaus.example, Seite 2)", "musikhaus.example"),
    ("musikhaus.example oder kasse.test", "musikhaus.example"),         # die erste zählt
    ("musikhaus.example-Konto öffnen", "musikhaus.example"),
    ("musikhaus-kasse.test", "musikhaus-kasse.test"),
    ("Plan.pdf auf musikhaus.example", "musikhaus.example"),            # Dateiname übersprungen
    ("musikhaus.example/Plan.pdf", "musikhaus.example"),
    ("www.chorplan.pdf", "www.chorplan.pdf"),                 # mit www. oder https:// immer Adresse
    ("https://chorplan.pdf", "chorplan.pdf"),
])
def test_adresse_im_text(text, erwartet):
    assert sichtbare_domain(text) == erwartet


@pytest.mark.parametrize("text", [
    "", "Hier klicken", "Zum Musikhaus", "Plan.pdf", "Chor.Plan.PDF",
    "z.B. am 3.4. um 18.30 Uhr", "Version 1.2.3", "10.000 Noten", "Ende.", "192.0.2.7",
    "info@musikhaus.example", "chor.leitung@musikhaus.example",         # Mailadressen
    "chor.leitung-nord+neu@musikhaus.example",
])
def test_keine_adresse_im_text(text):
    assert sichtbare_domain(text) is None


@pytest.mark.parametrize("ziel, erwartet", [
    ("https://musikhaus.example/noten", ("musikhaus.example", False)),
    ("HTTP://MUSIKHAUS.example.:8080", ("musikhaus.example", False)),
    ("https://musikhaus.example@kasse.test/a", ("kasse.test", True)),
    ("https://musikhaus.example/@chor", ("musikhaus.example", False)),  # @ erst nach der Domain
    ("mailto:info@musikhaus.example", None),
    ("tel:0", None), ("musikhaus.example", None), ("", None), ("https://", None),
    ("https://[kasse.test", None),
])
def test_ziel_lesen(ziel, erwartet):
    assert ziel_lesen(ziel) == erwartet


def test_hauptdomain():
    assert hauptdomain("neu.shop.musikhaus.example") == "musikhaus.example"
    assert hauptdomain("shop.flohmarkt.co.uk") == "flohmarkt.co.uk"
    assert hauptdomain("localhost") == "localhost"


@pytest.mark.parametrize("sichtbar, ziel, erwartet, grund", [
    # 2A: verschiedene Hauptdomains, auch wenn das Ziel bekannt ist
    ("musikhaus.example", "https://kasse.test", VERDAECHTIG, "Text zeigt musikhaus.example"),
    ("Mehr auf musikhaus.example lesen", "https://kasse.test/a", VERDAECHTIG, "Ziel ist kasse.test"),
    ("musikhaus.example", "https://gartenmarkt.example", VERDAECHTIG, "Text zeigt"),
    ("chorprobe.test", "https://kasse.test", VERDAECHTIG, "Text zeigt"),
    ("musikhaus.example", "https://localhost/a", VERDAECHTIG, "Ziel ist localhost"),
    # gleiche bekannte Hauptdomain, Subdomain und Unterseite sind egal
    ("musikhaus.example", "https://musikhaus.example", HARMLOS, "gehört zu"),
    ("www.musikhaus.example/noten", "https://shop.musikhaus.example/a?b=1", HARMLOS, "gehört zu"),
    # Text und Ziel zeigen denselben Nachbau
    ("muiskhaus.example", "https://muiskhaus.example", VERDAECHTIG, "Buchstabendreher"),
    # 3B: gleich, aber unbekannt
    ("chorprobe.test", "https://chorprobe.test/plan", NICHT_BEURTEILBAR, "unbekannt"),
    # 4A: Text ohne Adresse
    ("Hier klicken", "https://musikhaus-kasse.test", VERDAECHTIG, "Zusatzwort"),
    ("Hier klicken", "https://shop.musikhaus.example", HARMLOS, "gehört zu"),
    ("Hier klicken", "https://chorprobe.test", NICHT_BEURTEILBAR, "unbekannt"),
    ("Plan.pdf", "https://chorprobe.test/Plan.pdf", NICHT_BEURTEILBAR, "unbekannt"),
    # 5A: nur der bekannte Name im Text
    ("Zum Musikhaus", "https://chorprobe.test", NICHT_BEURTEILBAR, "unbekannt"),
    # 6B: technische Tricks, auch bei bekannter Domain oder Text ohne Adresse
    ("Hier klicken", "http://192.0.2.7/konto", VERDAECHTIG, "Zahlenadresse"),
    ("Hier klicken", "http://3221225991/", VERDAECHTIG, "Zahlenadresse"),
    ("Hier klicken", "http://[2001:db8::1]/", VERDAECHTIG, "Zahlenadresse"),
    ("musikhaus.example", "https://musikhaus.example@kasse.test", VERDAECHTIG, "@ vor"),
    ("musikhaus.example", "https://chor@musikhaus.example", VERDAECHTIG, "@ vor"),
    # Ziel ohne Webadresse
    ("musikhaus.example", "mailto:info@musikhaus.example", NICHT_BEURTEILBAR, "keine Webadresse"),
])
def test_pruefe_link(sichtbar, ziel, erwartet, grund):
    ergebnis, warum = pruefe_link(sichtbar, ziel, BEKANNTE)
    assert ergebnis == erwartet
    assert grund in warum


def test_bekannte_grenzen():
    # Fehlt nach dem Punkt das Leerzeichen, sieht der Text wie eine Adresse aus: Fehlalarm
    assert pruefe_link("Danke.Hier klicken", "https://musikhaus.example", BEKANNTE)[0] == VERDAECHTIG
    # Folge von 2A: harmlose Weiterleitung über einen Versanddienst wird gemeldet
    assert pruefe_link("musikhaus.example", "https://post.versand.test/r/1",
                       BEKANNTE)[0] == VERDAECHTIG
