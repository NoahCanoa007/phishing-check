from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    unpersoenliche_anrede,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursbeginn"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Der genaue Beleg wird noch nicht verglichen,
    weil die Belegwahl für dieses Signal noch nicht festgelegt ist.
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


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.
