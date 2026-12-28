import pytest

from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    rechtschreibung,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Probe"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Den genauen Beleg vergleicht pruefe_beleg
    (Abschnitt c).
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


@pytest.mark.xfail(reason="Schwierige Grammatik prüft die Regel nicht (R12).")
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


@pytest.mark.xfail(reason="Schwierige Grammatik prüft die Regel nicht (R12).")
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
    text = "Die Band probt am Freitag, und ich bringe meine Gitarre mit."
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


# --- c) Genauer Beleg (G1, G2) ---


def pruefe_beleg(betreff, text, erwarteter_beleg):
    """Prüft das Label "vorhanden" und den genauen Beleg."""
    assert rechtschreibung(betreff, text) == (VORHANDEN, erwarteter_beleg)


def test_fehlendes_leerzeichen_nach_komma_ist_vorhanden():
    # R5
    pruefe_beleg(BETREFF, "Hallo,wir proben am Montag.", "Hallo,wir")


def test_leerzeichen_vor_satzzeichen_ist_vorhanden():
    # R5
    pruefe_beleg(BETREFF, "Hallo ! Die Probe beginnt um 17 Uhr.", "Hallo !")


def test_betreff_nicht_sichtbar_adrese_im_text_ist_vorhanden():
    # Der Betreff wird übersprungen, der Beleg kommt aus dem Text
    text = "Hallo [NAME], bitte schick mir deine Adrese."
    pruefe_beleg(BETREFF_NICHT_SICHTBAR, text, "Adrese")


def test_fehler_in_beiden_feldern_beleg_aus_betreff():
    # G1: Der Betreff kommt zuerst
    pruefe_beleg("Deine Adrese", "Bitte bring die noten mit.", "Adrese")


def test_sie_ihre_angaben_ist_vorhanden():
    # R9
    pruefe_beleg(BETREFF, "Bitte prüfen Sie ihre Angaben im Vereinsheft.", "Sie ihre Angaben")


def test_komma_vor_weil_fehlt_ist_vorhanden():
    # R6
    pruefe_beleg(BETREFF, "Die Probe fällt aus weil der Raum belegt ist.", "aus weil")


def test_komma_vor_ob_nach_schon_fehlt_ist_vorhanden():
    # R6: "schon" ist nur direkt vor "weil" eine Ausnahme
    pruefe_beleg(BETREFF, "Weißt du schon ob du kommst?", "schon ob")


def test_du_hat_ist_vorhanden():
    # R8
    pruefe_beleg(BETREFF, "Du hat noch zwei Hefte aus der Bücherei.", "Du hat")


def test_nr_ohne_punkt_ist_vorhanden():
    # R14
    pruefe_beleg(BETREFF, "Wir proben in Raum Nr 4.", "Nr")


def test_alte_schreibweise_ist_vorhanden():
    # R13
    pruefe_beleg(BETREFF, "Ich denke, daß die Probe ausfällt.", "daß")


# --- d) Ausnahmen der Regel ---


def test_betrag_und_smiley_ist_nicht_vorhanden():
    # R5: Das Komma in "10,50" und der Smiley sind keine Fehler
    pruefe_nicht_vorhanden(BETREFF, "Das Heft kostet 10,50 Euro. Bis Montag :)")


def test_als_ob_und_auch_wenn_ist_nicht_vorhanden():
    # R6
    text = "Er spielt, als ob er lange geübt hätte, und er kommt, auch wenn es regnet."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_eben_weil_ist_nicht_vorhanden():
    # R6: "eben weil" gehört zusammen, das Komma steht schon vor "eben"
    pruefe_nicht_vorhanden(BETREFF, "Das Konzert war schön, eben weil alle geübt haben.")


def test_schon_weil_ist_nicht_vorhanden():
    # R6: wie "eben weil"
    pruefe_nicht_vorhanden(BETREFF, "Wir proben drinnen, schon weil es draußen kalt ist.")


def test_standarte_und_fuer_ist_nicht_vorhanden():
    # R3 und R13: "Standarte" ist ein richtiges Wort, "fuer" zählt nicht
    pruefe_nicht_vorhanden(BETREFF, "Die Standarte fuer den Umzug liegt im Vereinsheim.")


def test_das_du_ist_ueblich_ist_nicht_vorhanden():
    # R8: "Das Du" ist hier ein Hauptwort
    pruefe_nicht_vorhanden(BETREFF, "Das Du ist bei uns im Verein üblich.")


def test_zb_ohne_leerzeichen_ist_nicht_vorhanden():
    # R15
    pruefe_nicht_vorhanden(BETREFF, "Wir proben z.B. am Montag.")


# --- e) Nicht beurteilbar (R19) ---


def test_zwei_unleserliche_saetze_ist_nicht_beurteilbar():
    text = "[unleserlich]. [unleserlich]. Die Probe beginnt um 17 Uhr."
    assert rechtschreibung(BETREFF, text) == (NICHT_BEURTEILBAR, "")


def test_fehler_trotz_unleserlicher_saetze_ist_vorhanden():
    # Ein Fehler im sichtbaren Text zählt immer
    text = "[unleserlich]. [unleserlich]. Bitte schick mir deine Adrese."
    pruefe_beleg(BETREFF, text, "Adrese")


# --- Programmfehler vom 28.12., gefunden vom pruefer ---


def test_vor_allem_mit_zeilenumbruch_ist_nicht_vorhanden():
    # R6, R20: Zeilenumbruch und doppelte Leerzeichen ändern die Ausnahme nicht
    pruefe_nicht_vorhanden(BETREFF, "Wir proben draußen, vor\nallem weil es warm ist.")
    pruefe_nicht_vorhanden(BETREFF, "Wir proben draußen, vor  allem weil es warm ist.")
    pruefe_nicht_vorhanden(BETREFF, "Wir proben drinnen oder draußen, je  nachdem ob es regnet.")


def test_wie_du_mit_zeilenumbruch_ist_nicht_vorhanden():
    # R8, R20: Auch hier zählt der Zeilenumbruch nicht
    pruefe_nicht_vorhanden(BETREFF, "Jemand wie\ndu ist im Chor willkommen.")
    pruefe_nicht_vorhanden(BETREFF, "Jemand wie  du ist im Chor willkommen.")


def test_komma_nach_allem_fehlt_ist_vorhanden():
    # Gegenprobe zu R6: Ohne "vor" ist "allem" keine Ausnahme
    pruefe_beleg(BETREFF, "Er traut allem weil er nett ist.", "allem weil")


# --- Entscheidungen vom 28.12. zu weiteren Fällen des pruefers ---


def test_satzanfang_mit_doch_also_vielleicht_ist_nicht_vorhanden():
    # R6: Am Satzanfang fehlt vor dem Nebensatz kein Komma
    pruefe_nicht_vorhanden(BETREFF, "Doch wenn es regnet, bleiben wir drinnen.")
    pruefe_nicht_vorhanden(BETREFF, "Die Probe beginnt um acht. Also wenn du magst, komm vorbei.")
    pruefe_nicht_vorhanden(BETREFF, "Vielleicht weil es regnet, fehlen heute viele.")


def test_komma_nach_vielleicht_im_satz_fehlt_ist_vorhanden():
    # Gegenprobe: Mitten im Satz ist "vielleicht" keine Ausnahme
    pruefe_beleg(BETREFF, "Weißt du vielleicht ob du kommst?", "vielleicht ob")


def test_weder_noch_ob_ist_nicht_vorhanden():
    # R6: "weder ... noch" verbindet zwei Teile ohne Komma
    pruefe_nicht_vorhanden(BETREFF, "Wir wissen weder wann noch ob wir proben.")
    pruefe_nicht_vorhanden(BETREFF, "Wir wissen weder ob noch wann wir proben.")


def test_komma_nach_noch_fehlt_ist_vorhanden():
    # Gegenprobe: Ohne "weder" ist "noch" keine Ausnahme
    pruefe_beleg(BETREFF, "Weißt du noch ob wir heute proben?", "noch ob")


def test_doch_nach_komma_ist_nicht_vorhanden():
    # R6: Nach dem Komma leitet "doch" einen neuen Satzteil ein
    pruefe_nicht_vorhanden(BETREFF, "Das Fest ist draußen, doch wenn es regnet, gehen wir rein.")


def test_also_nach_komma_ist_nicht_vorhanden():
    # R6: Nach dem Anredekomma darf auch ein Zeilenumbruch stehen
    pruefe_nicht_vorhanden(BETREFF, "Hallo [NAME],\nalso wenn du magst, komm vorbei.")
