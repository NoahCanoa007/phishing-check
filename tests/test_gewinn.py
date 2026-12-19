from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    gewinn,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Neuigkeiten"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Der genaue Beleg wird noch nicht verglichen,
    weil die Belegwahl für dieses Signal noch nicht festgelegt ist.
    """
    label, beleg = gewinn(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = gewinn(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Vorhanden ---


def test_preis_mit_eurobetrag_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (konkreter Preis)
    text = "Gewinne 300 Euro beim Vereinsquiz."
    pruefe_vorhanden(BETREFF, text)


def test_sachpreis_kinogutschein_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (benannter Sachpreis)
    text = "Gewinne einen Kinogutschein."
    pruefe_vorhanden(BETREFF, text)


def test_sachgewinn_fahrrad_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Sachgewinn zugesprochen)
    text = "Du hast ein Fahrrad gewonnen."
    pruefe_vorhanden(BETREFF, text)


def test_praemie_fuer_handlung_app_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Prämie für eine Handlung)
    text = "Lade die Vereins-App herunter und sichere dir 5 Euro."
    pruefe_vorhanden(BETREFF, text)


def test_gutschein_fuer_umfrage_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Gutschein für eine Handlung)
    text = "Für die Teilnahme an unserer Umfrage erhalten Sie einen 10-Euro-Gutschein."
    pruefe_vorhanden(BETREFF, text)


def test_persoenlicher_gutschein_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (persönlicher Gutschein mit Wert)
    text = "Ihr persönlicher Gutschein: 10 € auf Ihren nächsten Einkauf."
    pruefe_vorhanden(BETREFF, text)


def test_foerderung_bis_zu_zuschuss_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Förderung, "bis zu" reicht)
    text = "Beantrage bis zu 200 Euro Zuschuss für deinen Musikkurs."
    pruefe_vorhanden(BETREFF, text)


def test_rueckerstattung_bereit_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Beispiele, Grenzfall vorhanden)
    text = "Hallo [NAME], deine Rückerstattung von 18 Euro steht zur Abholung bereit."
    pruefe_vorhanden(BETREFF, text)


def test_kinogutschein_fuer_umfrage_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Beispiele, vorhanden)
    text = "Hallo [NAME], für deine Teilnahme an unserer Umfrage erhältst du einen Kinogutschein."
    pruefe_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_gewinn_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Sachgewinn zugesprochen)
    text = "Hallo [NAME], du hast ein Fahrrad gewonnen."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text)
    _, beleg = gewinn(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# --- b) Nicht vorhanden: Abgrenzungen ---


def test_allgemeiner_rabatt_alles_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (allgemeiner Angebotspreis)
    text = "20 % auf alles."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_rabatt_fuer_alle_kunden_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Beispiele, nicht vorhanden)
    text = "Hallo [NAME], diese Woche gibt es für alle Kunden 20 % Rabatt auf Bücher."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_bereits_ueberwiesen_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Beispiele, Grenzfall nicht vorhanden)
    text = "Hallo [NAME], wir haben dir die 18 Euro bereits überwiesen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_gewinnspiel_ohne_preis_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 (Gewinnspiel ohne Preis)
    text = "Nimm jetzt an unserem Gewinnspiel teil!"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_kostenloser_versand_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 ("kostenlos" allein)
    text = "Kostenloser Versand für alle Bestellungen bis Sonntag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_mitgliedschaft_beitragsfrei_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 5 ("kostenlos" als Kondition)
    text = "Deine Mitgliedschaft ist beitragsfrei."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_harmloser_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.
