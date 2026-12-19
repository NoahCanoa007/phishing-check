from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    rechtschreibung,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Probe"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Der genaue Beleg wird noch nicht verglichen,
    weil die Belegwahl für dieses Signal noch nicht festgelegt ist.
    """
    label, beleg = rechtschreibung(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = rechtschreibung(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Vorhanden: eindeutige Fehler ---
# Hinweis: Welche dieser Fehlerarten die Regel erkennen kann, entscheidest du.
# Tests für Fehlerarten, die deine Regel nicht abdeckt, kannst du löschen
# oder als bekannte Grenze markieren.


def test_rechtschreibung_adrese_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (falsche Schreibweise)
    text = "Hallo [NAME], bitte schick mir deine Adrese."
    pruefe_vorhanden(BETREFF, text)


def test_kleinschreibung_noten_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur das Wort "noten" steht im Codebuch
    text = "Hallo [NAME], bitte bring die noten zur Probe mit."
    pruefe_vorhanden(BETREFF, text)


def test_kleinschreibung_ihre_daten_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur der Ausdruck steht im Codebuch
    text = "Sehr geehrte Frau [NAME], bitte prüfen Sie ihre Daten im Mitgliedskonto."
    pruefe_vorhanden(BETREFF, text)


def test_grammatik_du_kann_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Subjekt und Verb)
    text = "Du kann dein Ticket morgen abholen."
    pruefe_vorhanden(BETREFF, text)


def test_grammatik_notenhefte_liegt_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Beispiele, vorhanden)
    text = "Hallo [NAME], die Notenhefte liegt im Probenraum."
    pruefe_vorhanden(BETREFF, text)


def test_komma_vor_ob_fehlt_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Beispiele, Grenzfall vorhanden)
    text = "Hallo [NAME], sag mir bitte ob du zur Probe kommst."
    pruefe_vorhanden(BETREFF, text)


def test_abkuerzung_ohne_punkt_ist_vorhanden():
    # Abgrenzung: Fehlt bei einer Abkürzung ein vorgeschriebener Punkt, zählt das
    # selbst erfunden (nicht aus WARNSIGNALE.md); "v. a." ohne Punkt als Fehler
    text = "Hallo [NAME], bring v a die Noten zur Probe mit."
    pruefe_vorhanden(BETREFF, text)


def test_leerzeichen_im_wort_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur "Mitglieds konto" steht im Codebuch
    text = "Hallo [NAME], bitte melde dich in deinem Mitglieds konto an."
    pruefe_vorhanden(BETREFF, text)


def test_fehlendes_leerzeichen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur "prüfenSie" steht im Codebuch
    text = "Bitte prüfenSie Ihre Angaben."
    pruefe_vorhanden(BETREFF, text)


def test_fehler_im_betreff_ist_vorhanden():
    # Der Fehler steht im Betreff, nicht im Text
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    betreff = "Deine Adrese"
    text = "Hallo [NAME], die Probe beginnt um 17 Uhr."
    pruefe_vorhanden(betreff, text)


def test_betreff_nicht_sichtbar_fehler_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Beispiele, vorhanden)
    text = "Hallo [NAME], die Notenhefte liegt im Probenraum."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text)
    _, beleg = rechtschreibung(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# --- b) Nicht vorhanden: Abgrenzungen ---


def test_korrekter_satz_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Beispiele, nicht vorhanden)
    text = "Hallo [NAME], die Notenhefte liegen im Probenraum."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_freiwilliges_komma_ist_nicht_vorhanden():
    # Abgrenzung: Freiwillige Kommas zählen nicht
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], ich freue mich auf die Probe und, wenn du magst, auf ein Gespräch danach."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_doppeltes_leerzeichen_ist_nicht_vorhanden():
    # Abgrenzung: Doppelte Leerzeichen zählen nicht
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME],  die Probe beginnt  um 17 Uhr."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_zeilenumbruch_ist_nicht_vorhanden():
    # Abgrenzung: Zeilenumbrüche zählen nicht
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME],\ndie Probe beginnt\num 17 Uhr."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wechsel_du_sie_ist_nicht_vorhanden():
    # Abgrenzung: Wechsel zwischen "du" und "Sie" allein zählt nicht
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bring deine Noten mit. Können Sie auch das Heft mitbringen?"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_grossbuchstaben_zur_betonung_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Betonung durch Großbuchstaben)
    text = "BITTE JETZT PRÜFEN"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_gendersternchen_ist_nicht_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur "Teilnehmer*innen" steht im Codebuch
    text = "Liebe Teilnehmer*innen, die Probe beginnt um 17 Uhr."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_englisches_wort_account_ist_nicht_vorhanden():
    # Abgrenzung: Englische Wörter sind erlaubt ("Account")
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], dein Account für die Musikschule ist ready."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_anglizismus_playlist_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 6 (Beispiele, Grenzfall nicht vorhanden)
    text = "Hallo [NAME], die Playlist für die Probe ist fertig."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_uebliche_abkuerzung_ist_nicht_vorhanden():
    # Abgrenzung: Übliche Abkürzungen sind zulässig ("Nr.", "v. a.")
    # selbst erfunden (nicht aus WARNSIGNALE.md); Abkürzungen aus dem Codebuch
    text = "Hallo [NAME], bring v. a. die Noten mit, Raum Nr. 4."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_platzhalter_ist_nicht_vorhanden():
    # Abgrenzung: Platzhalter stammen aus der Bearbeitung und sind keine Fehler
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], deine Mitgliedsnummer ist [NUMMER], wir sehen uns in [ORT]."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_markenschreibweise_ist_nicht_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); nur "VereinsApp+" steht im Codebuch
    text = "Hallo [NAME], die VereinsApp+ ist jetzt für alle Mitglieder da."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_harmloser_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.
