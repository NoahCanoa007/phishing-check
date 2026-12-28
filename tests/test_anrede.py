from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    unpersoenliche_anrede,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursbeginn"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Den genauen Beleg vergleicht pruefe_beleg
    (Abschnitt c).
    """
    label, beleg = unpersoenliche_anrede(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = unpersoenliche_anrede(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Vorhanden ---


def test_rolle_mitglieder_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Rolle oder Gruppe)
    text = "Liebe Mitglieder, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_hallo_teilnehmer_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Rolle oder Gruppe)
    text = "Hallo, Teilnehmer, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_leserin_leser_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Rolle oder Gruppe)
    text = "Liebe Leserin, lieber Leser, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_sehr_geehrte_eltern_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Rolle oder Gruppe)
    text = "Sehr geehrte Eltern, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_sehr_geehrte_damen_und_herren_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; allgemeine Anrede)
    text = "Sehr geehrte Damen und Herren, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_guten_morgen_ohne_namen_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Begrüßung ohne Namen)
    text = "Guten Morgen, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_anrede_nur_email_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Beispiele, Grenzfall vorhanden)
    text = "Hallo [EMAIL], der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_kursteilnehmende_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Beispiele, vorhanden)
    text = "Liebe Kursteilnehmende, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_anrede_nach_ueberschrift_ist_vorhanden():
    # Die Anrede darf nach einer Überschrift stehen
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Neuigkeiten aus dem Verein\n\nLiebe Mitglieder, der Kurs beginnt am Montag."
    pruefe_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_anrede_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Liebe Mitglieder, die Probe beginnt um 17 Uhr."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text)
    _, beleg = unpersoenliche_anrede(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# --- b) Nicht vorhanden: Abgrenzungen ---


def test_anrede_mit_name_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Beispiele, nicht vorhanden)
    text = "Hallo [NAME], der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_rolle_mit_name_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Rolle plus Name ist persönlich)
    text = "Liebes Mitglied [NAME], der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_ohne_anrede_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 4 (Satz nach der Anrede wie in den Beispielen; Beispiele, Grenzfall nicht vorhanden)
    text = "Der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_harmloser_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


# --- c) Neue Tests vom 27.12. mit genauem Beleg ---
# Die Nummern (z. B. A3) stehen in ENTSCHEIDUNGEN.md, 2026-12-27.
# Alle Sätze sind frei erfunden.


def pruefe_beleg(text, erwarteter_beleg):
    """Prüft: Label ist "vorhanden" und der Beleg stimmt genau."""
    assert unpersoenliche_anrede(BETREFF, text) == (VORHANDEN, erwarteter_beleg)
    assert erwarteter_beleg in text


def pruefe_nicht_beurteilbar(betreff, text):
    """Hilfsfunktion für alle "nicht beurteilbar"-Fälle."""
    label, beleg = unpersoenliche_anrede(betreff, text)
    assert label == NICHT_BEURTEILBAR
    assert beleg == ""


def test_herzlich_willkommen_ist_vorhanden():
    # A3: Begrüßung ohne Namen
    text = "Herzlich willkommen im Schachclub! Dein erstes Training ist am Montag."
    pruefe_beleg(text, "Herzlich willkommen im Schachclub")


def test_satz_nach_dem_komma_gehoert_nicht_zum_beleg():
    # A6: Nach dem Komma beginnt schon der Satz
    text = "Hallo, der Kurs beginnt am Montag."
    pruefe_beleg(text, "Hallo")


def test_zweiter_teil_der_anrede_gehoert_zum_beleg():
    # A6: Nach dem Komma folgt eine zweite Begrüßung
    text = "Liebe Sängerin, lieber Sänger, die Probe beginnt um 17 Uhr."
    pruefe_beleg(text, "Liebe Sängerin, lieber Sänger")


def test_genderform_ist_vorhanden():
    # A8: Gender-Formen zählen mit (Anrede mit ihr)
    text = "Liebe Teilnehmer*innen, bitte bringt eure Schachbretter mit."
    pruefe_beleg(text, "Liebe Teilnehmer*innen")


def test_punkt_beendet_die_anrede():
    # A9: Auch ein Punkt beendet die Anrede (Anrede mit Sie)
    text = "Guten Tag. Ihre Kursunterlagen liegen in der Bücherei bereit."
    pruefe_beleg(text, "Guten Tag")


def test_ohne_satzzeichen_endet_der_beleg_nach_der_rolle():
    # A10: Kein Satzzeichen nach der Anrede
    text = "Hallo Mitglieder der Kurs beginnt am Montag."
    pruefe_beleg(text, "Hallo Mitglieder")


def test_herzlich_willkommen_vor_name_ist_nicht_vorhanden():
    # A3, A4: Danach folgt eine Anrede mit Namen, also ist es eine Überschrift
    text = "Herzlich willkommen im Schachclub!\n\nHallo [NAME],\ndein erstes Training ist am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_name_in_der_naechsten_zeile_ist_nicht_vorhanden():
    # A11: Der Name steht direkt in der nächsten Zeile
    text = "Guten Tag\n[NAME],\nder Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_persoenliche_anrede_nach_punkten_ist_nicht_vorhanden():
    # A14: Der Anfang fehlt, aber die persönliche Anrede ist erkennbar
    text = "... Hallo [NAME], der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_zielgruppe_ohne_begruessung_ist_nicht_vorhanden():
    # A13: Nur eine Angabe der Zielgruppe
    text = "An alle Mitglieder: Der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_schlussgruss_ist_nicht_vorhanden():
    # A5: "Liebe Grüße" ist ein Schlussgruß
    text = "Der Kurs beginnt am Montag.\n\nLiebe Grüße\nDein Schachverein"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_anrede_nur_im_betreff_ist_nicht_vorhanden():
    # A1: Der Betreff wird ignoriert
    text = "Der Kurs beginnt am Montag."
    pruefe_nicht_vorhanden("Liebe Mitglieder", text)


def test_zitierte_begruessung_ist_nicht_vorhanden():
    # A15: Die Grußformel wird nur zitiert, auch am Zeilenanfang
    text = "„Hallo zusammen“ steht auf dem Plakat. Bitte häng es im Vereinsheim auf."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verdeckte_stelle_in_der_anrede_ist_nicht_beurteilbar():
    # A12: An der verdeckten Stelle kann ein Name gestanden haben
    text = "Hallo [unleserlich], der Kurs beginnt am Montag."
    pruefe_nicht_beurteilbar(BETREFF, text)


def test_abgeschnittener_anfang_ist_nicht_beurteilbar():
    # A14: Der Anfang fehlt und es ist keine Anrede erkennbar
    text = "[...] beginnt am Montag. Bitte bring dein Schachbrett mit."
    pruefe_nicht_beurteilbar(BETREFF, text)


def test_herzlich_willkommen_vor_verdecktem_namen_ist_nicht_beurteilbar():
    # A3, A12: Unter [unleserlich] kann ein Name oder eine Rolle stehen
    text = "Herzlich willkommen im Schachclub!\n\nHallo [unleserlich],\ndein erstes Training ist am Montag."
    pruefe_nicht_beurteilbar(BETREFF, text)


# --- Entscheidungen vom 28.12. zu weiteren Fällen des pruefers ---


def test_name_mit_frau_nach_dem_komma_ist_nicht_vorhanden():
    # A6: Nach dem Komma steht ein Name, die Anrede ist persönlich
    pruefe_nicht_vorhanden(BETREFF, "Guten Tag, Frau [NAME],\ndie Probe beginnt um acht.")
    pruefe_nicht_vorhanden(BETREFF, "Guten Tag, Herr Dr. [NAME]!\nDie Probe beginnt um acht.")


def test_frau_name_als_teil_des_satzes_ist_vorhanden():
    # Gegenprobe zu A6: Über Frau [NAME] wird nur gesprochen
    pruefe_beleg("Guten Tag, Frau [NAME] leitet heute die Probe.", "Guten Tag")


def test_zusammengesetzter_schlussgruss_ist_nicht_vorhanden():
    # A5: Auch "Adventsgrüße" ist ein Schlussgruß
    pruefe_nicht_vorhanden(BETREFF, "Wir singen heute um acht.\nLiebe Adventsgrüße, der Chor")


def test_liebe_adventsgruppe_ist_vorhanden():
    # Gegenprobe zu A5: Hier wird eine Gruppe angesprochen
    pruefe_beleg("Liebe Adventsgruppe, wir singen heute um acht.", "Liebe Adventsgruppe")
