from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    drohung,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursportal"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Der genaue Beleg wird noch nicht verglichen,
    weil die Belegwahl für dieses Signal noch nicht festgelegt ist.
    """
    label, beleg = drohung(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = drohung(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Vorhanden: Handlung + Nachteil aus der festen Liste ---


def test_konto_wird_gesperrt_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst wird dein Konto gesperrt."
    pruefe_vorhanden(BETREFF, text)


def test_konto_wird_geloescht_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte melde dich bis Montag im Verein, sonst wird dein Konto gelöscht."
    pruefe_vorhanden(BETREFF, text)


def test_zugriff_geht_verloren_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst geht dein Zugriff auf das Kursportal verloren."
    pruefe_vorhanden(BETREFF, text)


def test_mahngebuehr_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Abgrenzung: auch legitime Mails)
    text = "Bitte zahlen Sie bis 15.01., sonst berechnen wir Ihnen eine Mahngebühr von 5 €."
    pruefe_vorhanden(BETREFF, text)


def test_rechtliche_folge_kuendigung_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte gib den Mitgliedsantrag zurück, sonst kündigen wir deine Mitgliedschaft."
    pruefe_vorhanden(BETREFF, text)


def test_vorgang_wird_abgebrochen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte reiche die Unterlagen ein, sonst wird deine Anmeldung abgebrochen."
    pruefe_vorhanden(BETREFF, text)


def test_abo_wird_ausgesetzt_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst wird dein Abo ausgesetzt."
    pruefe_vorhanden(BETREFF, text)


def test_anspruch_verfaellt_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Beispiele, vorhanden)
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst verfällt dein Anspruch auf den reservierten Kursplatz."
    pruefe_vorhanden(BETREFF, text)


def test_bereits_gesperrt_zur_freischaltung_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (bereits eingetretener Nachteil)
    text = "Dein Zugang ist gesperrt. Zur Freischaltung gib bitte deine Mitgliedsnummer ein."
    pruefe_vorhanden(BETREFF, text)


def test_gesperrtes_bibliothekskonto_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Beispiele, Grenzfall vorhanden)
    text = "Hallo [NAME], bitte gib die ausgeliehenen Bücher zurück, damit wir dein bereits gesperrtes Bibliothekskonto wieder freischalten können."
    pruefe_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_drohung_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst wird dein Konto gesperrt."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text)
    _, beleg = drohung(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# --- b) Nicht vorhanden: Abgrenzungen ---


def test_statusmeldung_passwort_geaendert_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (reine Statusmeldung)
    text = "Dein Passwort für das Kursportal wurde geändert."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_statusmeldung_buchung_storniert_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (reine Statusmeldung)
    text = "Deine Buchung wurde storniert."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_allgemeine_regel_mahngebuehren_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (allgemeine Regel)
    text = "Bei Zahlungsverzug fallen Mahngebühren an."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_hinweis_ohne_handlung_hausordnung_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Hinweis ohne eingeforderte Handlung)
    text = "Wenn du nicht widersprichst, gilt ab dem nächsten Halbjahr die neue Hausordnung."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wartung_app_nicht_erreichbar_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Wartung)
    text = "Am Wochenende ist die Bibliotheks-App wegen Wartung nicht erreichbar."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verzoegerung_allein_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Verzögerung allein)
    text = "Die Bearbeitung deines Antrags dauert etwas länger."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_regulaeres_vertragsende_ist_nicht_vorhanden():
    # Abgrenzung: Das reguläre Vertragsende eines Abos zählt nicht
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], dein Abo der Vereinszeitung läuft am 31.12. regulär aus."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verneinung_konto_nicht_gesperrt_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Verneinung)
    text = "Ihr Konto wird nicht gesperrt."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_unbestimmte_folge_ist_nicht_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); Wortlaut "weitere Maßnahmen" aus dem Codebuch
    text = "Bitte melde dich bei uns, andernfalls müssen wir weitere Maßnahmen ergreifen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_risiko_durch_dritte_ist_nicht_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md); Teilsatz "vor Missbrauch zu schützen" aus dem Codebuch
    text = "Bitte wähle ein neues Passwort, um Ihr Konto vor Missbrauch zu schützen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_unbekannte_anmeldung_passwort_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (nur Anlass zum Handeln)
    text = "Entdeckst du in deinem Kurskonto eine Anmeldung, die du nicht kennst, wähle bitte ein neues Passwort."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_frist_allein_ist_nicht_vorhanden():
    # Abgrenzung: Eine Frist allein ist keine Drohung (das ist Zeitdruck)
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte schick mir deine Themenwahl bis morgen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_platz_bleibt_reserviert_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Beispiele, Grenzfall nicht vorhanden)
    text = "Hallo [NAME], dein Platz bleibt auch ohne Rückmeldung reserviert, aber bitte gib uns für die Planung trotzdem Bescheid."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_kursportal_wartung_gesperrt_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 2 (Beispiele, nicht vorhanden)
    text = "Hallo [NAME], unser Kursportal ist am Samstag wegen Wartungsarbeiten vorübergehend gesperrt."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_harmloser_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.
