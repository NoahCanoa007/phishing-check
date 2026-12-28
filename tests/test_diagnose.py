import pytest
from openpyxl import Workbook

from src.diagnose import diagnose, fehlalarm_erklaeren, fehlerart, uebersehen_erklaeren
from src.messung import REGELN
from src.rules import NICHT_VORHANDEN, VORHANDEN

# Alle Sätze, Kennungen und Labels sind erfunden. Die echte Mappe wird nie geöffnet.
LOGIN = "Dateneingabe/Login"

# (Signal, Text, mein Beleg, erwarteter Schritt)
UEBERSEHEN = [
    ("Zeitdruck", "Du musst nicht sofort antworten.", "sofort", "verworfen: verneint"),
    ("Zeitdruck", "Ab sofort gelten neue Zeiten.", "Ab sofort", "verworfen: „ab sofort“"),
    ("Zeitdruck", "Bitte antworte innerhalb von drei Tagen.", "innerhalb von drei Tagen", "länger als 48 Stunden"),
    ("Zeitdruck", "Bitte antworte, du hast 24 Stunden Zeit.", "24 Stunden Zeit", "Frist mit Zahl in unbekannter Form"),
    ("Zeitdruck", "Die Parkkarte ist 2 Stunden gültig.", "2 Stunden gültig", "keine Handlung des Empfängers"),
    ("Zeitdruck", "Das Turnier beginnt in 2 Stunden.", "in 2 Stunden", "keine Handlung des Empfängers"),
    ("Zeitdruck", "Der Kurs ist sofort verfügbar.", "sofort verfügbar", "beschreibt nur Angebot, Absender oder Situation"),
    ("Zeitdruck", "Wir melden uns umgehend.", "umgehend", "beschreibt nur Angebot, Absender oder Situation"),
    ("Zeitdruck", "Für dringende Reparaturen am Fahrradkeller ist Frau [NAME] zuständig.", "dringende", "beschreibt nur Angebot, Absender oder Situation"),
    ("Zeitdruck", "Bitte antworte bis heute Mittag.", "bis heute Mittag", "fehlt in der Liste"),
    ("Zeitdruck", "Bitte antworte bis Freitag.", "bis Freitag", "Wochentag oder Datum"),
    ("Zeitdruck", "Bitte antworte schnell.", "schnell", "kein Wort aus der Liste"),
    ("Drohung", "Bitte komm zur Probe. Der Raum ist dann weg.", "Raum ist dann weg", "kein bekanntes Wort"),
    ("Drohung", "Bitte antworte, sonst sperren die Trainer den Spind.", "sperren die Trainer", "unbekannter Satzform"),
    ("Drohung", "Bitte antworte uns. Dein Konto wird gesperrt.", "wird gesperrt", "aber keine Verbindung"),
    ("Drohung", "Die Lage bleibt. Sonst wird dein Konto gesperrt.", "wird dein Konto gesperrt", "aber keine Aufforderung"),
    ("Drohung", "Dein Konto wird gesperrt.", "wird gesperrt", "keine Verbindung und keine Aufforderung"),
    ("Drohung", "Dein Konto wird nicht gesperrt.", "wird nicht gesperrt", "verworfen: Nachteil ist verneint"),
    ("Drohung", "Wegen Wartung wird dein Konto gesperrt.", "wird dein Konto gesperrt", "verworfen: Wartung"),
    ("Drohung", "Sollte dein Konto gesperrt werden, ruf uns an.", "dein Konto gesperrt", "„sollte“ vor dem Nachteil"),
    ("Drohung", "Deine Anmeldung wird erst nach den Ferien bearbeitet.", "erst nach den Ferien", "aber keine Aufforderung"),
    ("Drohung", "Bitte antworte. Dein Antrag wird bearbeitet.", "wird bearbeitet", "kein Nachteil gefunden"),
    (LOGIN, "Eine Authentifizierung ist nicht erforderlich.", "Authentifizierung", "verworfen: verneint"),
    (LOGIN, "Bitte melde dich an.", "melde dich an", "kein Bezug zu Konto oder Portal"),
    (LOGIN, "Bitte melde dich zum Schulfest an.", "melde dich", "als Veranstaltung gewertet"),
    (LOGIN, "Hallo\n\nJetzt bestätigen\n\nViele Grüße", "Jetzt bestätigen", "offen, worum es geht"),
    (LOGIN, "Wenn du dein Passwort ändern musst, ruf an.", "dein Passwort ändern", "„wenn“ oder „falls“ davor"),
    (LOGIN, "Trage deine Adresse in das Formular.", "Trage deine Adresse", "keine bekannte Tätigkeit"),
    (LOGIN, "Bitte bestätige den Termin.", "bestätige den Termin", "keine bekannten Daten"),
    (LOGIN, "Die Bestätigung deiner Adresse fehlt.", "Bestätigung deiner Adresse", "eigene Daten da, aber Satzform"),
    ("Anrede", "Hallo [NAME],\nliebe Grüße an alle", "alle", "als persönlich gewertet"),
    ("Anrede", "a\nb\nc\nd\ne\nHallo Mitglieder,", "Hallo Mitglieder", "nach der fünften Zeile"),
    ("Anrede", "Zur Liste: Hallo Mitglieder", "Hallo Mitglieder", "nicht am Zeilenanfang"),
    ("Anrede", "Einen schönen Tag, Sportfreunde!", "Einen schönen Tag", "Begrüßung in unbekannter Form"),
    ("Gewinn", "Du hast kein Fahrrad gewonnen.", "Fahrrad gewonnen", "verworfen: verneint"),
    ("Gewinn", "Fülle die Umfrage aus. Dein Gutschein liegt bereit.", "Gutschein", "in verschiedenen Sätzen"),
    ("Gewinn", "Deine Rückerstattung ist da.", "Rückerstattung", "nicht als abrufbereit"),
    ("Gewinn", "Du kannst eine Torte gewinnen.", "Torte gewinnen", "kein bekannter Vorteil"),
    ("Gewinn", "Bezahle 5 Euro und du erhältst das Notenheft.", "5 Euro", "Handlung oder Satzform passt nicht"),
    ("Gewinn", "Dein Gutschein liegt im Sekretariat.", "Gutschein", "kein Gewinnwort und keine Handlung"),
]


@pytest.mark.parametrize("signal, text, beleg, schritt", UEBERSEHEN)
def test_schritt_bei_uebersehenem_signal(signal, text, beleg, schritt):
    assert REGELN[signal]("Probe", text)[0] == NICHT_VORHANDEN      # die Regel übersieht es wirklich
    assert schritt in uebersehen_erklaeren(signal, "Probe", text, beleg)[0]


@pytest.mark.parametrize("beleg, art", [
    ("Hallo !", "Leerzeichen vor einem Satzzeichen"),
    ("Hallo,wir", "fehlendes Leerzeichen"),
    ("prüfenSie", "zusammengeklebte Wörter"),
    ("sag uns ob du", "fehlendes Komma"),
    ("die probe", "Hauptwort klein"),
    ("PDF Datei", "fehlender Bindestrich"),
    ("z.B", "Punkt bei einer Abkürzung"),
    ("Saal sondern", "fehlendes Komma vor „sondern“"),
    ("Turnir", "ein einzelnes Wort"),
    ("Wir hat gestern geübt", "nicht ableitbar"),
    ("", "nicht ableitbar"),
])
def test_fehlerart_aus_dem_beleg(beleg, art):
    assert art in fehlerart(beleg)


def test_beleg_nicht_im_text_prueft_die_ganze_mail():
    schritt, zusatz = uebersehen_erklaeren("Drohung", "Probe", "Dein Konto wird gesperrt.", "steht hier nicht")
    assert "Nachteil gefunden" in schritt
    assert "Beleg nicht gefunden" in zusatz


def test_weiterer_fund_an_anderer_stelle_wird_genannt():
    text = "Der Raum ist dann weg. Morgen ist Probe. Dein Konto wird gesperrt."
    schritt, zusatz = uebersehen_erklaeren("Drohung", "Probe", text, "Der Raum ist dann weg")
    assert "kein Nachteil gefunden" in schritt
    assert "an anderer Stelle: Nachteil gefunden" in zusatz


@pytest.mark.parametrize("text, art, aufforderung", [
    ("Bitte antworte umgehend.", "drängendes Wort", "steht eine Aufforderung"),
    ("Das Team antwortet innerhalb von 24 Stunden.", "Frist mit Zahl", "keine Aufforderung"),
    ("Bitte antworte uns, der Link ist 30 Minuten gültig.", "Frist mit Zahl", "steht eine Aufforderung"),
    ("Der Kuchen kommt noch heute.", "feste Wendung", "keine Aufforderung"),
])
def test_ausloeser_bei_fehlalarm_zeitdruck(text, art, aufforderung):
    ausloeser, zusatz = fehlalarm_erklaeren("Zeitdruck", "Probe", text)
    assert art in ausloeser
    assert aufforderung in zusatz


# --- Das ganze Programm mit einer erfundenen Mappe ---

NACHRICHTEN = {
    "X01": ("Kursliste", "Liebe Sportfreunde, dein Vereinskonto wird gesperrt."),
    "X02": ("Chorprobe", "Hallo [NAME], das Team antwortet innerhalb von 24 Stunden."),
}
LABELS = {("X01", "Drohung"): "Vereinskonto wird gesperrt", ("X01", "Anrede"): "Liebe Sportfreunde"}


def mappe_bauen(ordner):
    """Baut eine kleine Excel-Mappe mit demselben Aufbau wie die Entwicklungsmappe."""
    mappe = Workbook()
    blatt = mappe.active
    blatt.title = "Nachrichten"
    for spalte, name in enumerate(("Kennung", "Betreff", "Nachrichtentext"), start=5):
        blatt.cell(7, spalte, name)
    for zeile, (kennung, (betreff, text)) in enumerate(NACHRICHTEN.items(), start=8):
        for spalte, wert in enumerate((kennung, betreff, text), start=5):
            blatt.cell(zeile, spalte, wert)
    blatt = mappe.create_sheet("Labels")
    for spalte, name in enumerate(("Kennung", "Warnsignal", "Label", "Wörtlicher Beleg"), start=3):
        blatt.cell(7, spalte, name)
    zeile = 8
    for kennung in NACHRICHTEN:
        for signal in REGELN:
            beleg = LABELS.get((kennung, signal))
            label = VORHANDEN if beleg else NICHT_VORHANDEN
            for spalte, wert in enumerate((kennung, signal, label, beleg), start=3):
                blatt.cell(zeile, spalte, wert)
            zeile += 1
    pfad = ordner / "erfunden.xlsx"
    mappe.save(pfad)
    return pfad


def pruefe_kein_mailtext(ausgabe):
    for wort in ("Kursliste", "Sportfreunde", "Vereinskonto", "gesperrt", "Chorprobe", "antwortet", "24"):
        assert wort not in ausgabe


def test_ausgabe_nennt_nur_signal_kennung_und_schritt(tmp_path, capsys):
    diagnose(mappe_bauen(tmp_path), 2)
    ausgabe = capsys.readouterr().out
    assert "Drohung: 1 übersehen, 0 Fehlalarme" in ausgabe
    assert "X01   übersehen: Nachteil gefunden (Gruppe sperre), aber keine Verbindung" in ausgabe
    assert "X02   Fehlalarm: ausgelöst durch: Frist mit Zahl" in ausgabe
    assert "Anrede: 0 übersehen, 0 Fehlalarme" in ausgabe
    pruefe_kein_mailtext(ausgabe)


def test_absturz_der_diagnose_zeigt_keinen_text(tmp_path, capsys, monkeypatch):
    def kaputt(signal, betreff, text, beleg):
        raise RuntimeError(text)

    monkeypatch.setattr("src.diagnose.uebersehen_erklaeren", kaputt)
    diagnose(mappe_bauen(tmp_path), 2)
    ausgabe = capsys.readouterr().out
    assert "X01   übersehen: Diagnose abgestürzt (RuntimeError)" in ausgabe
    pruefe_kein_mailtext(ausgabe)
