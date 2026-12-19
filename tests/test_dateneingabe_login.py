from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    dateneingabe_login,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursportal"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Der genaue Beleg wird noch nicht verglichen,
    weil die Belegwahl für dieses Signal noch nicht festgelegt ist.
    """
    label, beleg = dateneingabe_login(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = dateneingabe_login(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Vorhanden: Aufforderung zu einer Handlung aus der Liste ---


def test_angaben_bestaetigen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Angaben im Vereinskonto."
    pruefe_vorhanden(BETREFF, text)


def test_email_adresse_bestaetigen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine E-Mail-Adresse."
    pruefe_vorhanden(BETREFF, text)


def test_anmelden_ueber_app_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Weg egal)
    text = "Bitte melde dich über die Vereins-App an."
    pruefe_vorhanden(BETREFF, text)


def test_jetzt_einloggen_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (kurze Aufforderung reicht)
    text = "Jetzt einloggen"
    pruefe_vorhanden(BETREFF, text)


def test_identitaet_bestaetigen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte bestätige deine Identität für die Kursanmeldung."
    pruefe_vorhanden(BETREFF, text)


def test_zahlungsdaten_angeben_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte gib deine Kartendaten für den Kursbeitrag an."
    pruefe_vorhanden(BETREFF, text)


def test_dokument_hochladen_ist_vorhanden():
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte lade eine Kopie deines Ausweises im Kursportal hoch."
    pruefe_vorhanden(BETREFF, text)


def test_bestaetigungscode_eingeben_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Beispiele, Grenzfall vorhanden)
    text = "Hallo [NAME], bitte gib den Bestätigungscode im Kursportal ein, um deine Anmeldung abzuschließen."
    pruefe_vorhanden(BETREFF, text)


def test_passwort_aendern_bedingt_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (bedingte Aufforderung)
    text = "Entdeckst du in deinem Kurskonto eine Anmeldung, die du nicht kennst, wähle bitte ein neues Passwort."
    pruefe_vorhanden(BETREFF, text)


def test_antworten_mit_kundennummer_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Daten per Antwort-Mail)
    text = "Antworten Sie mit Ihrer Kundennummer."
    pruefe_vorhanden(BETREFF, text)


def test_nennen_sie_kontonummer_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Daten per Telefon oder Mail)
    text = "Nennen Sie uns Ihre Kontonummer."
    pruefe_vorhanden(BETREFF, text)


def test_umfrage_mit_email_adresse_ist_vorhanden():
    # Abgrenzung: Fordert die Umfrage persönliche Daten an, ist das Signal vorhanden
    # selbst erfunden (nicht aus WARNSIGNALE.md); Teilsatz "Bitte geben Sie Ihre E-Mail-Adresse an" aus dem Codebuch
    text = "Wie hat dir der Kurs gefallen? Hier geht es zur Umfrage. Bitte geben Sie Ihre E-Mail-Adresse an."
    pruefe_vorhanden(BETREFF, text)


def test_anmelden_im_kursportal_ist_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Beispiele, vorhanden)
    text = "Hallo [NAME], bitte melde dich im Kursportal an, um deinen Stundenplan anzusehen."
    pruefe_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_aufforderung_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], bitte melde dich im Kursportal an."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text)
    _, beleg = dateneingabe_login(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# --- b) Nicht vorhanden: Abgrenzungen ---


def test_nur_ziel_mitgliedszugang_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (nur ein Ziel)
    text = "Mitgliedszugang freischalten"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_nur_ziel_zum_stundenplan_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (nur ein Ziel)
    text = "Zum Stundenplan"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_mitteilung_zugangscode_ist_nicht_vorhanden():
    # Abgrenzung: reine Mitteilung ohne Aufforderung
    # selbst erfunden (nicht aus WARNSIGNALE.md); Anfang "Dein Zugangscode für die Musikschule lautet" aus dem Codebuch
    text = "Dein Zugangscode für die Musikschule lautet [NUMMER]."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_mitteilung_neue_anmeldung_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Mitteilung ohne weitere Aufforderung)
    text = "Neue Anmeldung in deinem Vereinskonto."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verneinung_niemals_auffordern_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Verneinung)
    text = "Wir werden Sie niemals auffordern, Ihr Passwort per E-Mail einzugeben."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wunsch_bestaetigen_newsletter_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Wunsch bestätigen)
    text = "Bestätige, dass du den Vereins-Newsletter erhalten möchtest."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_umfrage_nur_meinung_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Umfrage nur mit Meinung)
    text = "Wie hat dir der Kurs gefallen? Hier geht es zur Umfrage."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_stundenplan_verfuegbar_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Beispiele, nicht vorhanden)
    text = "Hallo [NAME], dein neuer Stundenplan ist ab Montag im Kursportal verfügbar."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_zum_stundenplan_im_satz_ist_nicht_vorhanden():
    # Beispiel aus WARNSIGNALE.md, Abschnitt 3 (Beispiele, Grenzfall nicht vorhanden)
    text = "Hallo [NAME], über „Zum Stundenplan“ kannst du deine Kursübersicht öffnen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_betreff_nicht_sichtbar_harmloser_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    # selbst erfunden (nicht aus WARNSIGNALE.md)
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.
