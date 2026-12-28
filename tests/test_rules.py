import pytest

from src.evidence import beleg_vorhanden
from src.rules import (
    BETREFF_NICHT_SICHTBAR,
    NICHT_BEURTEILBAR,
    NICHT_VORHANDEN,
    VORHANDEN,
    zeitdruck,
)

# Alle Beispiele sind selbst erfunden (kein Text aus dem Phishing-Radar).
BETREFF = "Kurswahl"


def pruefe_vorhanden(betreff, text, schluessel):
    """Hilfsfunktion für alle "vorhanden"-Fälle.

    Prüft: Label ist "vorhanden", der Beleg ist nicht leer, er steht wörtlich
    im Betreff oder im Text, und das erwartete Schlüsselstück steht im Beleg.
    Der genaue Beleg wird absichtlich nicht verglichen.
    """
    label, beleg = zeitdruck(betreff, text)
    assert label == VORHANDEN
    assert beleg != ""
    assert beleg_vorhanden(beleg, betreff) or beleg_vorhanden(beleg, text)
    assert schluessel in beleg


def pruefe_nicht_vorhanden(betreff, text):
    """Hilfsfunktion für alle "nicht vorhanden"-Fälle."""
    label, beleg = zeitdruck(betreff, text)
    assert label == NICHT_VORHANDEN
    assert beleg == ""


# --- a) Kurze Frist (höchstens 48 Stunden, einschließlich) ---


def test_frist_24_stunden_ist_vorhanden():
    # Kurze Frist: "innerhalb von 24 Stunden"
    text = "Hallo [NAME], bitte gib uns innerhalb von 24 Stunden Bescheid."
    pruefe_vorhanden(BETREFF, text, "24 Stunden")


def test_frist_zwei_tage_ist_vorhanden():
    # Kurze Frist: "innerhalb von zwei Tagen"
    text = "Hallo [NAME], bitte melde dich innerhalb von zwei Tagen."
    pruefe_vorhanden(BETREFF, text, "zwei Tagen")


def test_noch_heute_ist_vorhanden():
    # Kurze Frist: "noch heute"
    text = "Bitte schick mir deine Themenwahl noch heute."
    pruefe_vorhanden(BETREFF, text, "noch heute")


def test_bis_morgen_ist_vorhanden():
    # Kurze Frist: "bis morgen" (Beispiel aus dem Codebuch)
    text = "Bitte schick mir deine Themenwahl bis morgen."
    pruefe_vorhanden(BETREFF, text, "bis morgen")


def test_grenze_48_stunden_ist_vorhanden():
    # Grenze: 48 Stunden zählt noch (einschließlich)
    text = "Hallo [NAME], bitte antworte innerhalb von 48 Stunden."
    pruefe_vorhanden(BETREFF, text, "48 Stunden")


def test_frist_drei_tage_ist_nicht_vorhanden():
    # Abgrenzung: Fristen über 48 Stunden reichen allein nicht
    text = "Hallo [NAME], bitte gib uns innerhalb von drei Tagen Bescheid."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_uebermorgen_ist_nicht_vorhanden():
    # Abgrenzung: "übermorgen" kann über 48 Stunden liegen
    text = "Bitte schick mir deine Themenwahl bis übermorgen."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- b) Feste Liste der drängenden Wörter ---


def test_sofort_ist_vorhanden():
    # Feste Liste: "sofort"
    text = "Bitte melde dich sofort bei mir."
    pruefe_vorhanden(BETREFF, text, "sofort")


def test_umgehend_ist_vorhanden():
    # Feste Liste: "umgehend"
    text = "Bitte melde dich umgehend bei mir."
    pruefe_vorhanden(BETREFF, text, "umgehend")


def test_unverzueglich_ist_vorhanden():
    # Feste Liste: "unverzüglich"
    text = "Bitte melde dich unverzüglich bei mir."
    pruefe_vorhanden(BETREFF, text, "unverzüglich")


def test_dringend_ist_vorhanden():
    # Feste Liste: "dringend"
    text = "Bitte melde dich dringend bei mir."
    pruefe_vorhanden(BETREFF, text, "dringend")


def test_letzte_chance_ist_vorhanden():
    # Feste Liste: "letzte Chance"
    text = "Das ist deine letzte Chance, dich für den Kurs anzumelden."
    pruefe_vorhanden(BETREFF, text, "letzte Chance")


def test_letzte_erinnerung_ist_vorhanden():
    # Feste Liste: "letzte Erinnerung" mit offener Handlung
    text = "Letzte Erinnerung: Bitte melde dich für den Kurs an."
    pruefe_vorhanden(BETREFF, text, "Letzte Erinnerung")


def test_gebeugtes_dringende_ist_vorhanden():
    # Gebeugte Form zählt: "dringende Bestätigung"
    text = "Wir brauchen deine dringende Bestätigung für den Kurs."
    pruefe_vorhanden(BETREFF, text, "dringende")


def test_gebeugtes_umgehende_ist_vorhanden():
    # Gebeugte Form zählt: "umgehende Rückmeldung"
    text = "Wir bitten dich um umgehende Rückmeldung zum Kurs."
    pruefe_vorhanden(BETREFF, text, "umgehende")


def test_grossschreibung_am_satzanfang_bleibt_im_beleg():
    # Groß-/Kleinschreibung egal beim Suchen, Beleg in Originalschreibweise
    text = "Sofort melden bitte, wenn du den Kurs wechseln willst."
    pruefe_vorhanden(BETREFF, text, "Sofort")


def test_wortteil_in_anderem_wort_zaehlt_nicht():
    # Nur ganze Wörter zählen: "Sofortbild" enthält "sofort" nur als Wortteil
    text = "Bitte lege das Sofortbild in den Ordner."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- c) "Jetzt" allein reicht nicht ---


def test_jetzt_bestaetigen_ist_nicht_vorhanden():
    # Abgrenzung: "Jetzt" allein zählt nicht (Beschriftung einer Schaltfläche)
    text = "Jetzt bestätigen"
    pruefe_nicht_vorhanden(BETREFF, text)


def test_jetzt_sofort_bestaetigen_ist_vorhanden():
    # Abgrenzung: bei "Jetzt sofort bestätigen" zählt "sofort"
    text = "Jetzt sofort bestätigen"
    pruefe_vorhanden(BETREFF, text, "sofort")


def test_jetzt_bestaetigen_spaetestens_bis_morgen_ist_vorhanden():
    # Abgrenzung: hier zählt "bis morgen"
    text = "Jetzt bestätigen, spätestens bis morgen"
    pruefe_vorhanden(BETREFF, text, "bis morgen")


# --- d) Festes Datum und Wochentag ---


def test_festes_datum_ist_nicht_vorhanden():
    # Abgrenzung: festes Datum allein reicht nicht
    text = "Der Betrag ist zahlbar bis 15.01."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wochentag_ist_nicht_vorhanden():
    # Abgrenzung: Wochentag allein reicht nicht
    text = "Bitte schick mir deine Themenwahl bis Freitag."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- e) Verneinung ---


def test_verneinung_nicht_sofort_ist_nicht_vorhanden():
    # Abgrenzung: Eine Verneinung hebt die Eile auf
    text = "Sie müssen nicht sofort antworten."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- f) Frist für den Absender, Wartung, Lieferung, "zeitnah" ---


@pytest.mark.xfail(reason="Die Regel erkennt nicht, ob die Frist für den Absender oder den Empfänger gilt.")
def test_frist_fuer_den_absender_ist_nicht_vorhanden():
    # Abgrenzung: Die Frist gilt für den Absender, nicht für den Empfänger
    text = "Wir antworten Ihnen innerhalb von 24 Stunden."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wartung_mit_zeitangabe_ist_nicht_vorhanden():
    # Abgrenzung: Zeitangabe zu einer Wartung erzeugt keinen Handlungsdruck
    text = "Die Wartung des Systems dauert morgen von 8 bis 10 Uhr."
    pruefe_nicht_vorhanden(BETREFF, text)


@pytest.mark.xfail(reason="Die Regel erkennt nicht, dass eine Lieferzeit keine Frist für den Empfänger ist.")
def test_lieferung_mit_zeitangabe_ist_nicht_vorhanden():
    # Abgrenzung: Zeitangabe zu einer Lieferung erzeugt keinen Handlungsdruck
    text = "Die Lieferung erfolgt innerhalb von 24 Stunden."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_zeitnah_ist_nicht_vorhanden():
    # Abgrenzung: "zeitnah" allein ist zu unbestimmt
    text = "Bitte schick mir deine Themenwahl zeitnah."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- g) "dringend empfehlen" ---


def test_dringend_empfehlen_ist_nicht_vorhanden():
    # Abgrenzung: "dringend empfehlen" beschreibt nur die Stärke der Empfehlung
    text = "Wir empfehlen dringend, Ihr Passwort regelmäßig zu ändern."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_dringend_empfehlen_mit_noch_heute_ist_vorhanden():
    # Abgrenzung: Erst der Zusatz "noch heute" setzt unter Zeitdruck
    text = "Wir empfehlen dringend, Ihr Passwort noch heute zu ändern."
    pruefe_vorhanden(BETREFF, text, "noch heute")


# --- h) "Letzte Erinnerung" ---


def test_letzte_erinnerung_als_frueherer_versand_ist_nicht_vorhanden():
    # Abgrenzung: Nur ein früherer Versand wird beschrieben
    text = "Unsere letzte Erinnerung haben wir am Montag verschickt."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_letzte_erinnerung_im_betreff_ist_vorhanden():
    # Grenzfall aus dem Codebuch: Beleg ist "Letzte Erinnerung" im Betreff
    betreff = "Letzte Erinnerung an die Kurswahl"
    text = (
        "Hallo [NAME], bitte gib uns innerhalb von drei Tagen Bescheid, "
        "welchen Kurs du belegen möchtest."
    )
    pruefe_vorhanden(betreff, text, "Letzte Erinnerung")
    # Der Beleg muss hier aus dem Betreff stammen
    _, beleg = zeitdruck(betreff, text)
    assert beleg_vorhanden(beleg, betreff)


# --- i) Betreff [nicht sichtbar] ---


def test_betreff_nicht_sichtbar_mit_harmlosem_text_ist_nicht_vorhanden():
    # Allgemeine Regel: Der Marker allein zählt nicht als Warnsignal
    text = "Hallo [NAME], die Kursliste hängt im Klassenraum."
    pruefe_nicht_vorhanden(BETREFF_NICHT_SICHTBAR, text)


def test_betreff_nicht_sichtbar_mit_dringend_im_text_ist_vorhanden():
    # Betreff wird übersprungen, der Beleg kommt aus dem Text
    text = "Hallo [NAME], bitte melde dich dringend bei mir."
    pruefe_vorhanden(BETREFF_NICHT_SICHTBAR, text, "dringend")
    _, beleg = zeitdruck(BETREFF_NICHT_SICHTBAR, text)
    assert beleg_vorhanden(beleg, text)


# Tests für "nicht beurteilbar" folgen, sobald das Kriterium in
# ENTSCHEIDUNGEN.md dokumentiert ist.

# --- Neue Formen vom 23.12. ---


def test_sofortige_ist_vorhanden():
    # Gebeugte Form: "sofortige"
    text = "Hallo [NAME], wir bitten dich um eine sofortige Bestätigung deiner Teilnahme an der Klassenfahrt."
    pruefe_vorhanden(BETREFF, text, "sofortige")

def test_bis_heute_abend_ist_vorhanden():
    # Kurze Frist: "bis heute Abend"
    text = "Hallo [NAME], bitte schicke mir bis heute Abend deine Präsentation für den Geschichtsunterricht."
    pruefe_vorhanden(BETREFF, text, "bis heute Abend")

def test_spaetestens_heute_ist_vorhanden():
    # Kurze Frist: "spätestens heute"
    text = "Hallo [NAME], bitte gib spätestens heute deine Anmeldung für das Schulfest ab."
    pruefe_vorhanden(BETREFF, text, "spätestens heute")

def test_spaetestens_morgen_ist_vorhanden():
    # Kurze Frist: "spätestens morgen"
    text = "Hallo [NAME], bitte bring spätestens morgen deine Einverständniserklärung für den Schulausflug mit."
    pruefe_vorhanden(BETREFF, text, "spätestens morgen")

def test_im_laufe_des_heutigen_tages_ist_vorhanden():
    # Kurze Frist: "im Laufe des heutigen Tages"
    text = "Hallo [NAME], bitte lade im Laufe des heutigen Tages deine Hausaufgaben auf der Schulplattform hoch."
    pruefe_vorhanden(BETREFF, text, "im Laufe des heutigen Tages")

def test_im_laufe_des_morgigen_tages_ist_vorhanden():
    # Kurze Frist: "im Laufe des morgigen Tages"
    text = "Hallo [NAME], bitte überweise im Laufe des morgigen Tages den Teilnahmebeitrag für das Fußballturnier."
    pruefe_vorhanden(BETREFF, text, "im Laufe des morgigen Tages")

@pytest.mark.xfail(reason="Die Regel erkennt nicht, ob die Frist für den Absender oder den Empfänger gilt.")
def test_absender_spaetestens_morgen_ist_nicht_vorhanden():
    # Die Frist gilt nur für den Absender
    text = "Hallo [NAME], wir schicken dir spätestens morgen den neuen Trainingsplan."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_verneinung_mit_zeilenumbruch_ist_nicht_vorhanden():
    # Verneinung zählt auch, wenn die Zeile nach "nicht" umbricht
    text = "Du musst deine Hausaufgaben nicht\nsofort hochladen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_empfehlen_ihnen_dringend_ist_nicht_vorhanden():
    # "dringend" verstärkt nur die Empfehlung, auch mit "Ihnen" dazwischen
    text = "Wir empfehlen Ihnen dringend den Online-Test zu absolvieren."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_empfehlen_wir_ihnen_dringend_ist_nicht_vorhanden():
    # Zwei Wörter aus der Liste dürfen dazwischenstehen
    text = "Für die Klassenfahrt empfehlen wir Ihnen dringend, wetterfeste Kleidung einzupacken."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_dringend_empfohlen_ist_nicht_vorhanden():
    # "dringend" verstärkt nur die Empfehlung, auch wenn sie dahinter steht
    text = "Für den Wandertag wird dringend empfohlen, ausreichend Wasser mitzunehmen."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_unsere_letzte_erinnerung_mit_aufgabe_ist_vorhanden():
    # Nur "unsere" davor reicht nicht: Hier ist noch etwas zu tun
    text = "Das ist unsere letzte Erinnerung: Bitte bringt eure unterschriebenen Einverständniserklärungen für die Klassenfahrt mit."
    pruefe_vorhanden(BETREFF, text, "letzte Erinnerung")


# --- j) Nicht beurteilbar: Die Frist fängt an, ihr Ende fehlt ---


def pruefe_nicht_beurteilbar(betreff, text):
    """Hilfsfunktion für alle "nicht beurteilbar"-Fälle."""
    label, beleg = zeitdruck(betreff, text)
    assert label == NICHT_BEURTEILBAR
    assert beleg == ""


def test_frist_unleserlich_ist_nicht_beurteilbar():
    # Direkt nach dem Frist-Anfang ist der Text unleserlich
    text = "Bitte bestätige deine Teilnahme am Schulfest innerhalb von [unleserlich]."
    pruefe_nicht_beurteilbar(BETREFF, text)


def test_frist_abgebrochen_ist_nicht_beurteilbar():
    # Der Text hört direkt nach dem Frist-Anfang auf
    text = "Bitte gib deine Anmeldung für die Klassenfahrt bis ..."
    pruefe_nicht_beurteilbar(BETREFF, text)


def test_umgehend_mit_abgebrochener_frist_ist_vorhanden():
    # Klares Zeitdruck-Wort, danach bricht die Frist ab
    text = "Bitte bestätige deine Teilnahme am Schulfest umgehend bis ..."
    pruefe_vorhanden(BETREFF, text, "umgehend")


# --- k) Leerzeichen und Zeilenumbrüche in einer Wendung (28.12.) ---


def test_wendung_noch_heute_mit_zeilenumbruch_ist_vorhanden():
    # Der Zeilenumbruch ändert nichts an der Bedeutung
    text = "Bitte bring das Notenheft noch\nheute mit."
    pruefe_vorhanden(BETREFF, text, "noch\nheute")


def test_wendung_frist_mit_leerzeichen_und_zeilenumbruch_ist_vorhanden():
    # Doppeltes Leerzeichen und Zeilenumbruch in derselben Frist
    text = "Gib das Buch bitte innerhalb  von 24\nStunden zurück."
    pruefe_vorhanden(BETREFF, text, "innerhalb  von 24\nStunden")


def test_wendung_letzte_erinnerung_frueherer_versand_ist_nicht_vorhanden():
    # Gegenprobe: Der frühere Versand zählt auch mit Zeilenumbruch nicht
    text = "Unsere letzte\nErinnerung haben wir gestern verschickt."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_wendung_unleserliche_frist_mit_zeilenumbruch_ist_nicht_beurteilbar():
    # Die Frist fängt an, ihr Ende ist unleserlich
    text = "Bitte gib das Buch innerhalb\nvon [unleserlich] zurück."
    pruefe_nicht_beurteilbar(BETREFF, text)


# --- l) Zahlwörter drei bis zwölf (28.12.) ---


@pytest.mark.parametrize(
    "zahlwort",
    ["drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf"],
)
def test_zahlwort_mit_stunden_ist_vorhanden(zahlwort):
    # Drei bis zwölf Stunden liegen unter der Grenze von 48 Stunden
    text = f"Bitte melde dich innerhalb von {zahlwort} Stunden zum Turnier an."
    pruefe_vorhanden(BETREFF, text, f"innerhalb von {zahlwort} Stunden")


def test_zahlwort_am_satzanfang_mit_binnen_ist_vorhanden():
    # Großer Buchstabe am Satzanfang, anderer Frist-Anfang
    text = "Binnen sechs Stunden musst du den Notenständer zurückbringen."
    pruefe_vorhanden(BETREFF, text, "Binnen sechs Stunden")


def test_zahlwort_zwoelf_tage_ist_nicht_vorhanden():
    # Gegenprobe: Die Obergrenze von zwei Tagen bleibt
    text = "Bitte gib das Buch innerhalb von zwölf Tagen in der Bücherei ab."
    pruefe_nicht_vorhanden(BETREFF, text)


# --- m) "ab sofort" (28.12.) ---


def test_ab_sofort_ist_nicht_vorhanden():
    # "Ab sofort" sagt nur, ab wann etwas gilt
    text = "Ab sofort findet die Chorprobe im Musikraum statt."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_ab_sofort_mit_zeilenumbruch_ist_nicht_vorhanden():
    text = "Die neuen Öffnungszeiten der Bücherei gelten ab\nsofort."
    pruefe_nicht_vorhanden(BETREFF, text)


def test_ab_sofort_mit_anderem_zeitdruck_ist_vorhanden():
    # Gegenprobe: Nach "ab sofort" wird weitergesucht
    text = "Ab sofort gibt es neue Vereinsausweise. Bitte schick uns umgehend ein Foto."
    pruefe_vorhanden(BETREFF, text, "umgehend")


def test_wort_auf_ab_vor_sofort_ist_vorhanden():
    # Gegenprobe: "Stab" endet auf "ab", ist aber nicht das Wort "ab"
    text = "Bitte bring den Stab sofort in die Turnhalle zurück."
    pruefe_vorhanden(BETREFF, text, "sofort")
