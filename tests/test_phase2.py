import pytest

from src.messung import REGELN
from src.rules import NICHT_VORHANDEN, VORHANDEN

# Verbesserungsrunde Phase 2 (28.12.). Alle Sätze sind frei erfunden.
# Jede neue Form hat mindestens eine harmlose Gegenprobe.
LOGIN = "Dateneingabe/Login"

# (Signal, Text, erwarteter Beleg)
ERKANNT = [
    # Drohung: neue Verbindungen
    ("Drohung", "Ohne Bestätigung wird dein Vereinskonto gesperrt.", "wird dein Vereinskonto gesperrt"),
    ("Drohung", "Bei ausbleibender Rückmeldung wird dein Büchereizugang gesperrt.", "wird dein Büchereizugang gesperrt"),
    ("Drohung", "Sollten Sie nicht antworten, wird Ihr Vereinskonto gelöscht.", "wird Ihr Vereinskonto gelöscht"),
    ("Drohung", "Solange deine Rückmeldung fehlt, bleibt dein Vereinskonto gesperrt.", "bleibt dein Vereinskonto gesperrt"),
    ("Drohung", "Bis zur Bestätigung deiner Teilnahme bleibt dein Kurszugang gesperrt.", "bleibt dein Kurszugang gesperrt"),
    # Drohung: "um ... zu verhindern" und der Nachteil als Hauptwort
    ("Drohung", "Um eine Sperrung zu vermeiden, bestätige bitte dein Vereinskonto.", "Sperrung"),
    ("Drohung", "Bitte antworte uns, um Einschränkungen deines Kurszugangs zu vermeiden.", "Einschränkungen deines Kurszugangs"),
    ("Drohung", "Um den Verlust deines Kurszugangs zu verhindern, melde dich bitte im Sekretariat.", "Verlust deines Kurszugangs"),
    # Drohung: Wörter dazwischen
    ("Drohung", "Wenn du nicht antwortest, sperren wir automatisch dein Vereinskonto.", "sperren wir automatisch dein Vereinskonto"),
    ("Drohung", "Wenn du nicht antwortest, kannst du deine Vereins-App nur noch eingeschränkt nutzen.",
     "kannst du deine Vereins-App nur noch eingeschränkt nutzen"),
    # Drohung: Der Vorgang läuft erst, wenn der Empfänger handelt
    ("Drohung", "Deine Anmeldung wird erst nach deiner Rückmeldung bearbeitet.",
     "Deine Anmeldung wird erst nach deiner Rückmeldung bearbeitet"),
    ("Drohung", "Dein Antrag wird erst bearbeitet, wenn du antwortest.", "Dein Antrag wird erst bearbeitet"),
    # Drohung: "nicht" gehört zur Handlung
    ("Drohung", "Wenn du nicht antwortest wird dein Vereinskonto gesperrt.", "wird dein Vereinskonto gesperrt"),
    ("Drohung", "Bei nicht erfolgter Rückmeldung wird dein Vereinskonto gesperrt.", "wird dein Vereinskonto gesperrt"),

    # Login: Pflicht und Hauptwort
    (LOGIN, "Es ist erforderlich, dass du deine Adresse bestätigst.", "erforderlich, dass du deine Adresse bestätigst"),
    (LOGIN, "Die Bestätigung deiner Adresse muss bis Montag erfolgen.", "Bestätigung deiner Adresse muss bis Montag erfolgen"),
    (LOGIN, "Wir bitten um Bestätigung deiner Adresse.", "bitten um Bestätigung deiner Adresse"),
    (LOGIN, "Zur Bestätigung deiner Adresse klicke hier.", "Zur Bestätigung deiner Adresse klicke"),
    # Login: Wortliste
    (LOGIN, "Bitte aktualisiere die Zahlungsinformationen.", "aktualisiere die Zahlungsinformationen"),
    (LOGIN, "Bitte ergänze die Identitätsdaten im Vereinsportal.", "ergänze die Identitätsdaten"),
    (LOGIN, "Bitte bestätige die Legitimationsdaten.", "bestätige die Legitimationsdaten"),
    (LOGIN, "Bestätige deine Mobilfunknummer.", "Bestätige deine Mobilfunknummer"),
    (LOGIN, "Eine erneute Authentifizierung ist erforderlich.", "Authentifizierung ist erforderlich"),
    (LOGIN, "Bitte reauthentifizieren Sie sich im Kursportal.", "reauthentifizieren Sie sich"),
    (LOGIN, "Bestätige deine aktuell hinterlegte Adresse.", "Bestätige deine aktuell hinterlegte Adresse"),

    # Zeitdruck: neue Fristen
    ("Zeitdruck", "Bitte bestätige deine Teilnahme, der Link ist 30 Minuten gültig.", "30 Minuten gültig"),
    ("Zeitdruck", "Bitte antworte uns in 24 Stunden.", "in 24 Stunden"),
    # Zeitdruck: "nicht" gehört zur Handlung
    ("Zeitdruck", "Wenn du nicht umgehend antwortest, planen wir ohne dich.", "umgehend"),
    # Zeitdruck: Gegenproben zur neuen Ausnahme
    ("Zeitdruck", "Wir bitten um dringende Rückmeldung.", "dringende"),
    ("Zeitdruck", "Wir benötigen umgehend deine Rückmeldung.", "umgehend"),
    ("Zeitdruck", "Deine Rückmeldung wird dringend benötigt.", "dringend"),
    ("Zeitdruck", "Bitte bestätige sofort deine Teilnahme, die Karten sind verfügbar.", "sofort"),
    ("Zeitdruck", "Du kannst nur sofort noch absagen.", "sofort"),
    # Zeitdruck: Diese Fristen gelten für den Empfänger, auch wenn "wir" oder "wird" dasteht
    ("Zeitdruck", "Wir brauchen deine Antwort innerhalb von 24 Stunden.", "innerhalb von 24 Stunden"),
    ("Zeitdruck", "Falls wir innerhalb von zwei Tagen keine Rückmeldung erhalten, planen wir ohne dich.", "innerhalb von zwei Tagen"),
    ("Zeitdruck", "Bitte sag Bescheid, wir reservieren deinen Platz bis morgen.", "bis morgen"),
    ("Zeitdruck", "Bitte antworte noch heute und wir melden uns morgen.", "noch heute"),

    # Rechtschreibung: Pflichtkommas
    ("Rechtschreibung", "Sag uns Bescheid falls du später kommst.", "Bescheid falls"),
    ("Rechtschreibung", "Ruf uns bitte an bevor du losfährst.", "an bevor"),
    ("Rechtschreibung", "Komm vorbei um deine Noten abzuholen.", "vorbei um deine Noten abzuholen"),
    ("Rechtschreibung", "Wir treffen uns nicht im Saal sondern im Garten.", "Saal sondern"),
    ("Rechtschreibung", "Wenn du Fragen hast ist das Sekretariat für dich da.", "Wenn du Fragen hast ist"),
    # Rechtschreibung: Bindestriche
    ("Rechtschreibung", "Schick uns deine E-Mail Adresse.", "E-Mail Adresse"),
    ("Rechtschreibung", "Die PDF Datei hängt an.", "PDF Datei"),
    ("Rechtschreibung", "Du bekommst einen 10 Euro Gutschein.", "einen 10 Euro Gutschein"),
    ("Rechtschreibung", "Öffne dein Online Konto.", "Online Konto"),
    ("Rechtschreibung", "Die Zwei Faktor Authentifizierung ist neu.", "Zwei Faktor Authentifizierung"),
    # Rechtschreibung: Punkte bei Abkürzungen
    ("Rechtschreibung", "Der Kurs dauert ca 30 Minuten.", "ca"),
    ("Rechtschreibung", "Bring Stifte bzw Kreide mit.", "bzw"),
    ("Rechtschreibung", "Bring etwas mit, z.B einen Stift.", "z.B"),
    # Rechtschreibung: Leerzeichen
    ("Rechtschreibung", "Die Sicherheits Hinweise hängen im Flur.", "Sicherheits Hinweise"),
    ("Rechtschreibung", "Die Probe beginnt um 18Uhr.", "18Uhr"),
    ("Rechtschreibung", "Bring Noten ( auch alte) mit.", "( auch"),
]

# (Signal, harmloser Text)
HARMLOS = [
    ("Drohung", "Dein Vereinskonto wird auch ohne Rückmeldung gelöscht."),        # nicht zu verhindern
    ("Drohung", "Ohne Anmeldung fallen am Eingang Gebühren an."),                 # allgemeine Regel (D23)
    ("Drohung", "Bei fehlender Rückmeldung fallen Mahngebühren an."),             # allgemeine Regel (D23)
    ("Drohung", "Sollte es regnen, wird dein Kurszugang zum Freibad gesperrt."),  # keine Handlung verlangt
    ("Drohung", "Solange wir deine Angaben nicht geprüft haben, bleibt dein Vereinskonto gesperrt."),
    ("Drohung", "Bis zum Ende der Wartung bleibt dein Kurszugang gesperrt."),
    ("Drohung", "Bis zur Bestätigung durch unser Team bleibt dein Kurszugang gesperrt."),
    ("Drohung", "Um eine Sperrung zu vermeiden, räume bitte die Turnhalle auf."),
    ("Drohung", "Um den Verlust deiner Jacke zu verhindern, nimm sie bitte mit."),
    ("Drohung", "Dein Vereinskonto wird automatisch gesichert, wenn du nichts änderst."),
    ("Drohung", "Deine Anmeldung wird erst nach den Ferien bearbeitet."),         # reine Verzögerung (D13)
    ("Drohung", "Deine Anmeldung wird erst nach der Bestätigung durch unser Team bearbeitet."),
    ("Drohung", "Dein Antrag wird erst bearbeitet, wenn wir ihn geprüft haben."),
    ("Drohung", "Wenn du nicht antwortest wird dein Vereinskonto nicht gesperrt."),

    (LOGIN, "Die Bestätigung deiner Adresse ist angekommen."),                    # reine Mitteilung
    (LOGIN, "Zur Bestätigung deiner Adresse bekommst du einen Brief."),
    (LOGIN, "Wir bitten um Bestätigung deines Termins."),
    (LOGIN, "Es ist erforderlich, dass du dein Instrument mitbringst."),
    (LOGIN, "Bitte bestätige die Mobilfunknummer der Trainerin."),                # nicht die eigene
    (LOGIN, "Bitte bestätige deine Karte."),                                      # "Karte" allein zählt nicht
    (LOGIN, "Du findest die Zahlungsinformationen am Schwarzen Brett."),
    (LOGIN, "Im Kurs geht es um Authentifizierung."),

    ("Zeitdruck", "Der Parkschein ist 60 Minuten gültig."),
    ("Zeitdruck", "Bitte beachte, dass der Parkschein 60 Minuten gültig ist."),
    ("Zeitdruck", "Bitte bestätige deine Teilnahme, der Link ist 72 Stunden gültig."),
    ("Zeitdruck", "Das Turnier beginnt in 2 Stunden."),
    ("Zeitdruck", "Bring bitte Schuhe mit, in 2 Stunden beginnt das Turnier."),
    ("Zeitdruck", "Du musst nicht umgehend antworten."),
    ("Zeitdruck", "Wenn du nicht sofort antworten kannst, ist das kein Problem."),
    ("Zeitdruck", "Die Notenhefte sind sofort lieferbar."),                       # beschreibt das Angebot
    ("Zeitdruck", "Du kannst sofort loslegen."),
    ("Zeitdruck", "Wir melden uns umgehend bei dir."),                            # beschreibt den Absender
    ("Zeitdruck", "Deine Anfrage wird umgehend bearbeitet."),
    ("Zeitdruck", "Wir melden uns innerhalb von zwei Tagen bei dir."),            # Frist des Absenders
    ("Zeitdruck", "Deine Anfrage wird spätestens morgen beantwortet."),
    ("Zeitdruck", "Bitte schick uns das Formular, wir antworten noch heute."),
    ("Zeitdruck", "Der Versand erfolgt innerhalb von 24 Stunden."),
    ("Zeitdruck", "Für dringende Reparaturen am Fahrradkeller ist Frau [NAME] zuständig."),  # beschreibt eine Situation

    ("Gewinn", "Bezahle 5 Euro und du erhältst das Notenheft."),
    ("Gewinn", "Bitte schließe die Tür ab, wenn du den Raum verlässt."),
    ("Gewinn", "Zahle den Kursbeitrag bis Montag ein."),
    ("Gewinn", "Der Geldpreis wurde gestern übergeben."),
    ("Gewinn", "Cashback gibt es bei uns nicht."),
    ("Gewinn", "Bezahle den Kurs und erhalte einen Platz in der Förderung."),
    ("Gewinn", "Bestätige deine Daten, damit wir die Kursliste drucken können."),
    ("Gewinn", "Bestätige deine Daten, damit wir deine Rückerstattung prüfen können."),

    ("Rechtschreibung", "Ruf uns an, falls du später kommst, auch kurz bevor es losgeht."),
    ("Rechtschreibung", "Zwei Tage nachdem der Kurs begann, kam das Notenheft."),
    ("Rechtschreibung", "Wir sind rund um die Uhr zu erreichen und bitten, um 8 Uhr zu erscheinen."),
    ("Rechtschreibung", "Komm vorbei, um deine Noten abzuholen, und nicht um dein Fahrrad zu holen."),
    ("Rechtschreibung", "Nicht am Montag, sondern am Dienstag ist Probe."),
    ("Rechtschreibung", "Wenn du Fragen hast, ist das Sekretariat für dich da."),
    ("Rechtschreibung", "Schick uns deine E-Mail-Adresse und gib uns per SMS Bescheid."),
    ("Rechtschreibung", "Ich habe für 10 Euro Gutscheine gekauft, die 10-Euro-Gutscheine sind schön."),
    ("Rechtschreibung", "Du kannst online Termine buchen. Online Termine buchen geht schnell."),
    ("Rechtschreibung", "Der Kurs dauert ca. 30 Minuten, z.B. am Montag bzw. am Freitag usw."),
    ("Rechtschreibung", "Max kommt heute zur Probe."),                            # Name, nicht "max."
    ("Rechtschreibung", "Die Jungs kennen die Geschichte des Ursprungs der Musik."),
    ("Rechtschreibung", "Die Sicherheits- und Öffnungshinweise hängen im Flur."),
    ("Rechtschreibung", "Die Probe beginnt um 18 Uhr (auch am Freitag)."),
]


@pytest.mark.parametrize("signal, text, beleg", ERKANNT)
def test_neue_form_wird_erkannt(signal, text, beleg):
    assert REGELN[signal]("Probe", text) == (VORHANDEN, beleg)


@pytest.mark.parametrize("signal, text", HARMLOS)
def test_harmlose_gegenprobe(signal, text):
    assert REGELN[signal]("Probe", text) == (NICHT_VORHANDEN, "")


# --- Bekannte Grenzen (Entscheidung vom 28.12.) ---


# Gewinn: Hier gilt die erste Fassung (Gleichstand bei F1, Entscheidung vom 28.12.). Nach dem
# Codebuch sind diese Sätze "vorhanden", die Regel übersieht sie. (Text, richtiger Beleg)
GEWINN_GRENZEN = [
    ("Gewinne einen Geldpreis beim Vereinsquiz.", "Gewinne einen Geldpreis"),
    ("Dein Cashback wartet auf dich.", "Cashback wartet auf dich"),
    ("Schließe ein Abo der Vereinszeitung ab und erhalte 20 Euro Bonus.",
     "Schließe ein Abo der Vereinszeitung ab und erhalte 20 Euro"),
    ("Zahle 50 Euro ein und sichere dir einen Bonus.", "Zahle 50 Euro ein und sichere dir einen Bonus"),
    ("Bezahle mit der Vereinskarte und du erhältst 5 Euro Cashback.",
     "Bezahle mit der Vereinskarte und du erhältst 5 Euro"),
    ("Schließe den Musikkurs ab und erhalte einen Zuschuss.", "Schließe den Musikkurs ab und erhalte einen Zuschuss"),
    ("Bestätige deine Daten, damit wir deine Rückerstattung auszahlen können.",
     "Bestätige deine Daten, damit wir deine Rückerstattung auszahlen"),
]


@pytest.mark.xfail(reason="Bei Gewinn gilt die erste Fassung. Sie kennt diese Formen aus dem Codebuch nicht.")
@pytest.mark.parametrize("text, beleg", GEWINN_GRENZEN)
def test_gewinn_form_aus_dem_codebuch(text, beleg):
    assert REGELN["Gewinn"]("Probe", text) == (VORHANDEN, beleg)


@pytest.mark.xfail(reason="„Das Profil“ zählt nur mit „dein“ oder „Ihr“ als eigene Daten.")
def test_profil_ohne_dein_ist_vorhanden():
    assert REGELN[LOGIN]("Probe", "Bitte aktualisiere das Profil im Vereinsportal.")[0] == VORHANDEN


@pytest.mark.xfail(reason="Eine Anrede nach der fünften Zeile sucht die Regel nicht (A4).")
def test_anrede_nach_der_fuenften_zeile_ist_vorhanden():
    text = "Musikschule\nKursplan\nRaum 1\nRaum 2\nRaum 3\nLiebe Mitglieder,\ndie Probe beginnt."
    assert REGELN["Anrede"]("Probe", text)[0] == VORHANDEN


@pytest.mark.xfail(reason="Die Regel unterscheidet nicht zwischen einer Frist und einem Zeitpunkt („in zwei Stunden“).")
def test_zeitpunkt_mit_in_ist_nicht_vorhanden():
    assert REGELN["Zeitdruck"]("Probe", "Komm in zwei Stunden zur Probe.")[0] == NICHT_VORHANDEN


@pytest.mark.xfail(reason="Ein fehlendes Leerzeichen nach einem Punkt sucht die Regel nicht.")
def test_kein_leerzeichen_nach_dem_punkt_ist_vorhanden():
    assert REGELN["Rechtschreibung"]("Probe", "Hallo.Wir beginnen am Montag.")[0] == VORHANDEN


@pytest.mark.xfail(reason="„Email“ statt „E-Mail“ steht nicht in der Liste.")
def test_email_ohne_bindestrich_ist_vorhanden():
    assert REGELN["Rechtschreibung"]("Probe", "Schreib uns eine Email.")[0] == VORHANDEN


@pytest.mark.xfail(reason="Einzelne Tippfehler außerhalb der Liste übersieht die Regel.")
def test_einzelner_tippfehler_ist_vorhanden():
    assert REGELN["Rechtschreibung"]("Probe", "Das Turnir beginnt am Montag.")[0] == VORHANDEN
