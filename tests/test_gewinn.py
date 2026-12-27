from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    gewinn,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Neuigkeiten"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Den genauen Beleg vergleicht pruefe_beleg
    (Abschnitt c).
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


# --- c) Neue Tests vom 27.12. mit genauem Beleg ---
# Die Nummern (z. B. W12) stehen in ENTSCHEIDUNGEN.md, 2026-12-27.
# Alle Sätze sind frei erfunden.


def pruefe_beleg(betreff, text, erwarteter_beleg):
    """Prüft: Label ist "vorhanden" und der Beleg stimmt genau."""
    assert gewinn(betreff, text) == (VORHANDEN, erwarteter_beleg)
    assert erwarteter_beleg in betreff or erwarteter_beleg in text


def test_kostenlose_trinkflasche_holen_ist_vorhanden():
    # W12: Eine bestimmte kostenlose Sache, die man sich holen soll
    text = "Hol dir deine kostenlose Trinkflasche im Vereinsheim."
    pruefe_beleg(BETREFF, text, "Hol dir deine kostenlose Trinkflasche")


def test_gutschein_ohne_wert_fuer_umfrage_ist_vorhanden():
    # W10: Prämie für eine Handlung, der Wert ist nicht nötig
    text = "Für deine Teilnahme an der Umfrage erhältst du einen Gutschein."
    pruefe_beleg(BETREFF, text, "Teilnahme an der Umfrage erhältst du einen Gutschein")


def test_praemie_fuer_alle_mitglieder_ist_vorhanden():
    # W9: Auch wenn alle mitmachen dürfen, bleibt es eine Prämie
    text = "Alle Mitglieder erhalten für die Umfrage einen 5-Euro-Gutschein."
    pruefe_beleg(BETREFF, text, "erhalten für die Umfrage einen 5-Euro-Gutschein")


def test_rueckerstattung_noch_nicht_ausgezahlt_ist_vorhanden():
    # W4, W17, W19: ausgeschriebener Betrag, "noch nicht ausgezahlt" bleibt offen (Anrede mit Sie)
    text = "Ihre Rückerstattung von zehn Euro steht bereit und wurde noch nicht ausgezahlt."
    pruefe_beleg(BETREFF, text, "Rückerstattung von zehn Euro steht bereit")


def test_gewinn_im_betreff_ist_vorhanden():
    # G1, W2: Gewinn in beiden Feldern, der Betreff hat Vorrang (Anrede mit ihr)
    text = "Hallo [NAME], gewinne ein Fahrrad beim Sommerfest."
    pruefe_beleg("Ihr könnt ein Tablet gewinnen", text, "Ihr könnt ein Tablet gewinnen")


def test_rabatt_ohne_handlung_ist_nicht_vorhanden():
    # W8: Rabatt ohne Handlung und ohne persönlichen Gutschein
    text = "Sichere dir 20 % Rabatt auf Notenhefte."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_einblick_gewinnen_ist_nicht_vorhanden():
    # W3: "Einblick" steht nicht in der Liste der Preise
    text = "Gewinne einen Einblick in den Verein."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betrag_im_naechsten_satz_ist_nicht_vorhanden():
    # W1: Der Betrag steht in einem anderen Satz
    text = "Mach mit und gewinne! Der Eintritt kostet 5 Euro."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_ungenanntes_geschenk_ist_nicht_vorhanden():
    # W11: Es bleibt offen, was man bekommt
    text = "Wir haben ein Geschenk für dich."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_kostenloser_probemonat_ist_nicht_vorhanden():
    # W13: Ein Probemonat ist ein normales Angebot
    text = "Teste die Vereinszeitung einen Monat kostenlos."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_rueckerstattung_ohne_abruf_ist_nicht_vorhanden():
    # W18: Es steht nicht da, dass man das Geld abrufen kann
    text = "Du bekommst eine Rückerstattung von 18 Euro."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_eingeloester_gutschein_ist_nicht_vorhanden():
    # W19: Der Vorgang ist schon abgeschlossen
    text = "Dein persönlicher Gutschein über 10 Euro wurde bereits eingelöst."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verneinter_gewinn_ist_nicht_vorhanden():
    # G5, G6: Die Verneinung hebt den Treffer auf
    text = "Du hast leider kein Fahrrad gewonnen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_frueherer_gewinner_ist_nicht_vorhanden():
    # W5, W21: Der Empfänger bekommt nichts
    text = "Letztes Jahr hat unsere Jugendgruppe die Reise gewonnen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_abgebrochene_rueckerstattung_ist_nicht_beurteilbar():
    # W20: Es bleibt offen, ob das Geld noch bereitsteht
    text = "Hallo [NAME], deine Rückerstattung von 18 Euro ..."
    assert gewinn(BETREFF, text) == (NICHT_BEURTEILBAR, "")


def test_abbruch_und_spaeter_ueberwiesen_ist_nicht_vorhanden():
    # W19, W20: Der erste Satz bricht ab, aber der zweite klärt es
    text = "Deine Rückerstattung von 18 Euro ... Der Betrag wurde dir bereits überwiesen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_rechnung_nach_registrierung_ist_nicht_vorhanden():
    # Der Betrag gehört zur Rechnung, er ist keine Prämie
    text = "Nach der Registrierung erhalten Sie eine Rechnung über 10 Euro."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_praemie_trotz_erwaehnter_gebuehr_ist_vorhanden():
    # Die Gebühr wird nur erwähnt, der Betrag ist die Prämie
    text = "Für die Umfrage erhältst du 5 Euro, eine Gebühr fällt nicht an."
    pruefe_beleg(BETREFF, text, "Umfrage erhältst du 5 Euro")
