import pytest

from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    drohung,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kursportal"


def pruefe_vorhanden(betreff, text):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer und steht wörtlich
    im Betreff oder im Text. Den genauen Beleg vergleicht pruefe_beleg
    (Abschnitt c).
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


# --- c) Vorhanden mit genauem Beleg (ENTSCHEIDUNGEN.md, 2026-12-27) ---


def pruefe_beleg(betreff, text, erwarteter_beleg):
    """Prüft das Label "vorhanden" und vergleicht den genauen Beleg."""
    assert drohung(betreff, text) == (VORHANDEN, erwarteter_beleg)


def test_nachteil_im_betreff_ist_vorhanden():
    # D4, G1: Der Text bezieht sich ausdrücklich auf die Löschung im Betreff
    text = "Hallo [NAME], um diese Löschung zu verhindern, melde dich bitte beim Verein."
    pruefe_beleg("Dein Zugang wird gelöscht", text, "Dein Zugang wird gelöscht")


def test_bedingung_ohne_befehl_ist_vorhanden():
    # D6, G7: Die verlangte Handlung steckt in der Bedingung
    text = "Wenn Sie bis Freitag nicht antworten, wird Ihr Profil gelöscht."
    pruefe_beleg(BETREFF, text, "wird Ihr Profil gelöscht")


def test_nicht_mehr_nutzen_ist_vorhanden():
    # D9, G7: "nicht mehr" hebt hier nichts auf
    text = "Bestätigt bitte eure Teilnahme, sonst könnt ihr das Kursportal nicht mehr nutzen."
    pruefe_beleg(BETREFF, text, "könnt ihr das Kursportal nicht mehr nutzen")


def test_moeglicher_nachteil_ist_vorhanden():
    # D17: "könnte" reicht
    text = "Bitte bestätige deine Teilnahme, sonst könnte dein Konto gesperrt werden."
    pruefe_beleg(BETREFF, text, "könnte dein Konto gesperrt werden")


def test_abo_verlaengern_um_weiter_zugriff_zu_haben_ist_vorhanden():
    # D18: Der weitere Zugang hängt von der Verlängerung ab
    text = "Dein Abo läuft am 31.12. aus. Verlängere es, um weiter Zugriff zu haben."
    pruefe_beleg(BETREFF, text, "Dein Abo läuft am 31.12. aus")


def test_rechtliche_schritte_ist_vorhanden():
    # D12: Die Art des Nachteils ist genannt
    text = "Bitte geben Sie die ausgeliehenen Noten zurück, andernfalls leiten wir rechtliche Schritte ein."
    pruefe_beleg(BETREFF, text, "rechtliche Schritte")


def test_zurueck_an_den_absender_ist_vorhanden():
    # D13: Abbruch eines Vorgangs
    text = "Holen Sie das Paket mit den Notenheften bis Freitag ab, ansonsten geht es zurück an den Absender."
    pruefe_beleg(BETREFF, text, "geht es zurück an den Absender")


def test_app_wieder_nutzen_ist_vorhanden():
    # D1, D19: Der Nachteil steht im Satz davor und soll behoben werden
    text = "Deine Vereins-App ist gesperrt. Gib deine Mitgliedsnummer ein, damit du sie wieder nutzen kannst."
    pruefe_beleg(BETREFF, text, "Deine Vereins-App ist gesperrt")


def test_wartung_und_unabhaengige_drohung_ist_vorhanden():
    # D20: Die Sperre durch die Wartung zählt nicht, die zweite Drohung schon. D14
    text = (
        "Dein Konto ist am Samstag wegen Wartung gesperrt. "
        "Bitte bestätige deine Teilnahme, sonst verfällt dein Kursplatz."
    )
    pruefe_beleg(BETREFF, text, "verfällt dein Kursplatz")


def test_keine_rueckmeldung_erhalten_ist_vorhanden():
    # D6, ergänzt am 27.12.: bedeutet dasselbe wie "wenn du nicht antwortest"
    text = "Falls wir bis Freitag keine Rückmeldung erhalten, wird dein Konto gelöscht."
    pruefe_beleg(BETREFF, text, "wird dein Konto gelöscht")


def test_um_weiterhin_zugriff_zu_haben_ist_vorhanden():
    # D18, ergänzt am 27.12.: "weiterhin" bedeutet hier dasselbe wie "weiter"
    text = "Dein Abo läuft bald aus. Verlängere es, um weiterhin Zugriff zu haben."
    pruefe_beleg(BETREFF, text, "Dein Abo läuft bald aus")


# --- d) Nicht vorhanden: Ausnahmen aus den Entscheidungen ---


def test_nachteil_ohne_verbindung_ist_nicht_vorhanden():
    # D2, D4: Die Nähe allein reicht nicht, weder im Text noch zum Betreff
    text = "Dein Zugang ist gesperrt. Bitte bring Kuchen mit."
    pruefe_nicht_vorhanden("Dein Zugang wird gelöscht", text)


def test_verneinter_nachteil_und_turnhalle_ist_nicht_vorhanden():
    # D3: "wird nicht gesperrt" hebt die Drohung auf. D7: Die Turnhalle zählt nicht.
    text = (
        "Wenn du nicht kommst, wird dein Konto nicht gesperrt. "
        "Räum bitte die Bälle weg, sonst wird die Turnhalle gesperrt."
    )
    pruefe_nicht_vorhanden(BETREFF, text)


def test_preis_angebot_und_um_weiter_ohne_abo_ist_nicht_vorhanden():
    # D10: Preiserhöhung. D16: Angebot endet. D18: "um weiter" zählt nur bei einem Abo.
    text = (
        "Bestell die Noten jetzt, sonst steigt der Preis auf 20 Euro. "
        "Das Angebot endet am Sonntag. Komm zum Training, um weiter Fortschritte zu machen."
    )
    pruefe_nicht_vorhanden(BETREFF, text)


# --- e) Bekannte Grenze ---


@pytest.mark.xfail(reason="Die Regel braucht immer ein Verbindungswort wie \"sonst\" (D2, D15).")
def test_gutschein_ohne_verbindungswort_ist_vorhanden():
    # D15: Der Zusammenhang ist auch ohne "sonst" klar, die Regel übersieht ihn
    text = "Löse deinen Gutschein ein, er verfällt am Sonntag."
    pruefe_beleg(BETREFF, text, "er verfällt")


# --- f) Nicht beurteilbar ---


def test_abbruch_nach_sonst_ist_nicht_beurteilbar():
    # D22: Es bleibt offen, was sonst passiert
    text = "Hallo [NAME], bitte bestätige deine Teilnahme, sonst ..."
    assert drohung(BETREFF, text) == (NICHT_BEURTEILBAR, "")


def test_luecke_nach_wird_dein_konto_ist_nicht_beurteilbar():
    # D22: Der Nachteil selbst ist unleserlich
    text = "Bitte bestätige deine Teilnahme, sonst wird dein Konto [unleserlich]."
    assert drohung(BETREFF, text) == (NICHT_BEURTEILBAR, "")


# --- Programmfehler vom 28.12., gefunden vom pruefer ---


def test_teil_als_hauptwort_ist_keine_aufforderung():
    # D5: "Teil" ist hier ein Hauptwort, es wird nichts verlangt
    text = "Das Heft hat nur einen Teil, sonst fällt eine Gebühr an."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_schick_als_eigenschaft_ist_keine_aufforderung():
    # D5: "schick" ist hier ein Eigenschaftswort, es wird nichts verlangt
    text = "Das Trikot ist neu und schick, sonst fällt eine Gebühr an."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_grossbuchstaben_ihr_konto_ist_vorhanden():
    # Eintrag vom 18.12.: Groß- und Kleinschreibung ist beim Suchen egal
    text = "BITTE ANTWORTEN SIE, SONST WIRD IHR KONTO GESPERRT."
    pruefe_beleg(BETREFF, text, "WIRD IHR KONTO GESPERRT")


def test_kuendigen_als_verb_ist_vorhanden():
    # D11: Die Kündigung ist als Verb genannt
    pruefe_beleg(BETREFF, "Bitte antworte uns, sonst kündigen wir dir.", "kündigen wir dir")
    pruefe_beleg(BETREFF, "Bitte antworten Sie uns, sonst müssen wir Ihnen kündigen.", "müssen wir Ihnen kündigen")


def test_anzeigen_als_verb_ist_vorhanden():
    # D11: Die Anzeige ist als Verb genannt
    text = "Bitte gib das Notenheft zurück, sonst zeigen wir dich an."
    pruefe_beleg(BETREFF, text, "zeigen wir dich an")


def test_ankuendigen_und_anzeigen_im_portal_ist_nicht_vorhanden():
    # Gegenprobe zu D11: Hier geht es um Termine und um einen Bildschirm
    pruefe_nicht_vorhanden(BETREFF, "Bitte antworte uns, sonst kündigen wir dir den Termin noch einmal an.")
    pruefe_nicht_vorhanden(BETREFF, "Bitte lade die Seite neu, sonst wird dir der alte Plan angezeigt.")


def test_mehrzahl_konten_ist_vorhanden():
    # D7: Auch die Mehrzahl zählt
    text = "Bitte antworten Sie uns, sonst werden Ihre Konten gesperrt."
    pruefe_beleg(BETREFF, text, "werden Ihre Konten gesperrt")


def test_mehrzahl_turnhallen_ist_nicht_vorhanden():
    # Gegenprobe zu D7: Eine Turnhalle ist kein eigener Zugang
    text = "Bitte antworte uns, sonst werden die Turnhallen gesperrt."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- Entscheidungen vom 28.12. zu weiteren Fällen des pruefers ---


def test_anzeige_am_geraet_ist_nicht_vorhanden():
    # D11: Gemeint ist ein Bildschirm und keine Strafanzeige
    pruefe_nicht_vorhanden(BETREFF, "Bitte schalte das Stimmgerät ein, sonst bleibt die Anzeige dunkel.")
    pruefe_nicht_vorhanden(BETREFF, "Bitte lade das Stimmgerät auf, sonst blinkt eine Anzeige.")


def test_anzeige_als_rechtliche_folge_ist_vorhanden():
    # Gegenprobe zu D11: Hier droht wirklich eine Anzeige
    pruefe_beleg(BETREFF, "Bitte gib das Notenheft zurück, sonst erstatten wir Anzeige.", "Anzeige")
    pruefe_beleg(BETREFF, "Bitte gib das Notenheft zurück, sonst droht dir eine Anzeige.", "Anzeige")


def test_wie_sonst_ist_kein_abbruch():
    # D22: "wie sonst" ist vollständig, es fehlt kein Nachteil
    pruefe_nicht_vorhanden("Probe wie sonst", "Wir treffen uns am Montag.")


def test_abbruch_nach_sonst_ohne_punkte_bleibt_nicht_beurteilbar():
    # Gegenprobe zu D22: Hier fehlt der Nachteil
    assert drohung(BETREFF, "Bitte bestätige deine Teilnahme, sonst") == (NICHT_BEURTEILBAR, "")
