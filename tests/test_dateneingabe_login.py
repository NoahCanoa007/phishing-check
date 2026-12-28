import pytest

from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    dateneingabe_login,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursportal"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Den genauen Beleg vergleicht pruefe_beleg
    (Abschnitt c).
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


# --- c) Vorhanden mit genauem Beleg (ENTSCHEIDUNGEN.md, 2026-12-27) ---


def pruefe_beleg(betreff, text, erwarteter_beleg):
    """Prüft das Label "vorhanden" und vergleicht den genauen Beleg."""
    assert dateneingabe_login(betreff, text) == (VORHANDEN, erwarteter_beleg)


def test_login_als_button_ist_vorhanden():
    # L3: Der Button steht allein in einer Zeile
    text = "Hallo [NAME], dein Stundenplan ist da.\nZum Login"
    pruefe_beleg(BETREFF, text, "Zum Login")


def test_konto_bestaetigen_ist_vorhanden():
    # L11: wie eigene Angaben bestätigen
    text = "Hallo [NAME], bestätige dein Konto bis Freitag."
    pruefe_beleg(BETREFF, text, "bestätige dein Konto")


def test_profil_aktualisieren_mit_sie_ist_vorhanden():
    # L12, G7: das eigene Profil, Anrede mit Sie
    text = "Guten Tag [NAME], bitte aktualisieren Sie Ihr Profil im Vereinsportal."
    pruefe_beleg(BETREFF, text, "aktualisieren Sie Ihr Profil")


def test_beleg_aus_dem_betreff_hat_vorrang():
    # G1, G7: Betreff und Text enthalten einen Treffer, der Betreff zählt zuerst
    betreff = "Bestätigt eure E-Mail-Adresse"
    text = "Hallo [NAME], gebt bitte eure Telefonnummer im Kursportal an."
    pruefe_beleg(betreff, text, "Bestätigt eure E-Mail-Adresse")


def test_anmelden_muessen_ist_vorhanden():
    # L1, L5, G2: "müssen" mit Bezug zum Kursportal
    text = "Du musst dich heute im Kursportal anmelden, um den Stundenplan zu sehen."
    pruefe_beleg(BETREFF, text, "Du musst dich heute im Kursportal anmelden")


def test_anmeldung_erforderlich_ist_vorhanden():
    # L1, L5: "erforderlich" mit Bezug zum Kursportal
    text = "Für die Kursliste ist eine Anmeldung im Kursportal erforderlich."
    pruefe_beleg(BETREFF, text, "Anmeldung im Kursportal erforderlich")


def test_registrieren_mit_eigenen_angaben_ist_vorhanden():
    # L4: Es geht um eigene Angaben
    text = "Bitte registrieren Sie sich mit Ihrer E-Mail-Adresse."
    pruefe_beleg(BETREFF, text, "registrieren Sie sich mit Ihrer E-Mail-Adresse")


def test_wir_bitten_sie_ist_vorhanden():
    # L1, ergänzt am 27.12.: "Wir bitten Sie, ... zu ..." ist auch eine Aufforderung
    text = "Guten Tag [NAME], wir bitten Sie, Ihre Daten zu bestätigen."
    pruefe_beleg(BETREFF, text, "wir bitten Sie, Ihre Daten zu bestätigen")


# --- d) Nicht vorhanden: Ausnahmen aus den Entscheidungen ---


def test_nicht_erforderlich_ist_nicht_vorhanden():
    # G5, G6: Die Verneinung steht beim Auslöser "erforderlich"
    text = "Es ist nicht erforderlich, dein Passwort einzugeben."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_moeglichkeit_und_kasse_ist_nicht_vorhanden():
    # L2: "du kannst" ist nur eine Möglichkeit. L7: "an der Kasse" gehört nicht zum Verb.
    text = "Du kannst dich im Kursportal anmelden. Melde dich an der Kasse, wenn du Fragen zur App hast."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_portal_als_weg_zur_veranstaltung_ist_nicht_vorhanden():
    # L5: Das Kursportal ist nur der Weg zum Sommerfest
    text = "Melde dich im Kursportal zum Sommerfest an."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_pruefen_formular_ueberweisung_ist_nicht_vorhanden():
    # L10, L13, L14
    text = "Bitte prüfe deine Angaben. Fülle das Formular aus und überweise den Kursbeitrag von 5 Euro."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_pin_gehoert_nicht_zu_schick_und_rabattcode_ist_nicht_vorhanden():
    # L17: "schick" bezieht sich nicht auf die PIN. L15: Ein Rabattcode zählt nicht.
    text = (
        "Schick mir bitte die Unterlagen und bewahre deine PIN sicher auf. "
        "Gib den Code SOMMER im Vereinsshop ein."
    )
    pruefe_nicht_vorhanden(BETREFF, text)


def test_termin_und_button_am_textende_ist_nicht_vorhanden():
    # L19: Anmeldung erledigt, nur ein Termin. L6, L18: Der Button am Ende gilt als vollständig.
    text = (
        "Deine Anmeldung zum Training ist angekommen. Bitte bestätige deinen Termin am Montag.\n"
        "Jetzt bestätigen"
    )
    pruefe_nicht_vorhanden(BETREFF, text)


def test_termin_im_konto_bestaetigen_ist_nicht_vorhanden():
    # L19: Bestätigt wird nur der Termin, das Konto ist nur der Ort dafür
    text = "Bitte bestätige deinen Termin in deinem Konto."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- e) Bekannte Grenze ---


@pytest.mark.xfail(reason="Die Regel sucht den Bezug zum Konto nur im selben Satz, nicht im Satz davor.")
def test_button_anmelden_mit_konto_im_satz_davor_ist_vorhanden():
    # L6: Der Satz davor nennt das Konto, deshalb ist das Label "vorhanden"
    text = "Hallo [NAME], dein Konto im Kursportal ist eingerichtet.\nJetzt anmelden"
    pruefe_beleg(BETREFF, text, "Jetzt anmelden")


# --- f) Nicht beurteilbar ---


def test_abgebrochene_aufforderung_ist_nicht_beurteilbar():
    # L18: Es bleibt offen, was bestätigt werden soll
    text = "Hallo [NAME], bitte bestätige deine ..."
    assert dateneingabe_login(BETREFF, text) == (NICHT_BEURTEILBAR, "")


# --- Programmfehler vom 28.12., gefunden vom pruefer ---


def test_teil_und_schick_sind_kein_befehl():
    # L18: "Teil" ist hier ein Hauptwort und "schick" ein Eigenschaftswort
    pruefe_nicht_vorhanden("Danke für den ersten Teil", "Das neue Trikot ist schick")
    pruefe_nicht_vorhanden(BETREFF, "Das neue Trikot ist neu und schick ...")


def test_teil_als_hauptwort_im_satz_ist_nicht_vorhanden():
    # L1: "Im ersten Teil" ist keine Aufforderung, etwas mitzuteilen
    text = "Im ersten Teil bringst du deine Angaben mit."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_schick_und_teil_als_befehl_bleiben_vorhanden():
    # Gegenprobe zu L9: Hier sind beide Wörter wirklich Befehle
    pruefe_beleg(BETREFF, "Schick uns bitte deine Telefonnummer.", "Schick uns bitte deine Telefonnummer")
    pruefe_beleg(BETREFF, "Bitte teil uns deine Adresse mit.", "teil uns deine Adresse mit")


def test_abgebrochenes_schick_bleibt_nicht_beurteilbar():
    # Gegenprobe zu L18: Die Aufforderung bricht nach der Tätigkeit ab
    assert dateneingabe_login(BETREFF, "Bitte antworte uns und schick ...") == (NICHT_BEURTEILBAR, "")


def test_grossbuchstaben_sie_ist_vorhanden():
    # Eintrag vom 18.12.: Groß- und Kleinschreibung ist beim Suchen egal
    text = "BITTE BESTÄTIGEN SIE IHRE DATEN."
    pruefe_beleg(BETREFF, text, "BESTÄTIGEN SIE IHRE DATEN")


def test_kleines_sie_bleibt_nicht_vorhanden():
    # Gegenprobe: "sie" und "ihre" meinen hier andere Personen
    text = "Die Trainer sind da, heute bestätigen sie ihre Daten."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verneinung_vor_zahl_am_satzende_ist_vorhanden():
    # G3: Das "nicht" steht im Satz davor und hebt nichts auf
    text = "Das Training ist nicht in Raum 12. Bestätige deine Adresse."
    pruefe_beleg(BETREFF, text, "Bestätige deine Adresse")


# --- Entscheidungen vom 28.12. zu weiteren Fällen des pruefers ---


def test_bitte_ihr_konto_bestaetigen_ist_vorhanden():
    # L1, L11: "Ihr" gehört zum Konto und meint nicht "ihr" (euch)
    pruefe_beleg(BETREFF, "Bitte Ihr Konto bestätigen.", "Bitte Ihr Konto bestätigen")
    pruefe_beleg(BETREFF, "Bitte Ihr Passwort ändern.", "Bitte Ihr Passwort ändern")


def test_ihr_habt_bestaetigen_lassen_ist_nicht_vorhanden():
    # Gegenprobe zu L2: Hier ist "Ihr" eine Person, es wird nichts verlangt
    text = "Ihr habt hier eure Daten bestätigen lassen."
    pruefe_nicht_vorhanden(BETREFF, text)
