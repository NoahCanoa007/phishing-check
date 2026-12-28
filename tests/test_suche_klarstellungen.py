import pytest
from openpyxl import Workbook

from src.messung import REGELN
from src.rules import NICHT_VORHANDEN, VORHANDEN
from src.suche_klarstellungen import KLARSTELLUNGEN, stuecke, suchen

# Alle Sätze, Kennungen und Labels sind erfunden. Die echte Mappe wird nie geöffnet.


def gefunden(nummer, text):
    """Prüft, ob die Klarstellung mit dieser Nummer in einem Text eine Stelle findet."""
    for _, nr, _, pruefung, mit_nachbarn, _ in KLARSTELLUNGEN:
        if nr == nummer:
            return any(pruefung(stueck) for stueck in stuecke("Probe", text, mit_nachbarn))


@pytest.mark.parametrize("nummer, text", [
    (1, "Der Link ist 30 Minuten lang gültig."),
    (1, "Komm in zwei Stunden zur Probe."),
    (2, "Die Notenhefte sind sofort lieferbar."),
    (3, "Wenn du nicht umgehend antwortest, planen wir ohne dich."),
    (4, "Wir können deinen Antrag erst bearbeiten, wenn du antwortest."),
    (4, "Sobald du antwortest, wird dein Antrag bearbeitet."),
    (4, "Nach Eingang der Zahlung wird das Heft verschickt."),
    (5, "Ohne Bestätigung wird dein Vereinskonto gesperrt."),
    (5, "Solange die Zahlung fehlt, bleibt dein Kurszugang gesperrt."),
    (6, "Du kannst deinen Stammplatz im Chor behalten."),
    (7, "Eine erneute Authentifizierung steht an."),
    (7, "Es fehlt noch deine Mobilfunknummer."),
    (8, "Wir bitten um Bestätigung deiner Adresse."),
    (9, "Dein Cashback ist da."),
    (9, "Bezahle den Kurs online. Dafür gibt es einen Gutschein."),
    (10, "Deine Rückerstattung ist bereit. Bitte bestätige deine Adresse."),
    (11, "Schick uns deine E-Mail Adresse."),
])
def test_moegliche_stelle_wird_gefunden(nummer, text):
    assert gefunden(nummer, text)


@pytest.mark.parametrize("nummer", range(1, 12))
def test_unbeteiligter_text_wird_nicht_gefunden(nummer):
    assert not gefunden(nummer, "Die Chorprobe beginnt am Montag um neun Uhr. Bring bitte dein Notenheft mit.")


def test_klare_aufforderung_mit_draengendem_wort_wird_nicht_gefunden():
    assert not gefunden(2, "Bitte antworte sofort.")


NACHRICHTEN = {
    "X01": ("Kursliste", "Hallo [NAME], ohne Bestätigung wird dein Vereinskonto gesperrt."),
    "X02": ("Chorprobe", "Hallo [NAME], die Notenhefte sind sofort lieferbar."),
    "X03": ("Turnier", "Hallo [NAME], das Turnier beginnt am Montag."),
}
VORHANDENE = {("X02", "Zeitdruck")}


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
    for spalte, name in enumerate(("Kennung", "Warnsignal", "Label"), start=3):
        blatt.cell(7, spalte, name)
    zeile = 8
    for kennung in NACHRICHTEN:
        for signal in REGELN:
            label = VORHANDEN if (kennung, signal) in VORHANDENE else NICHT_VORHANDEN
            for spalte, wert in enumerate((kennung, signal, label), start=3):
                blatt.cell(zeile, spalte, wert)
            zeile += 1
    pfad = ordner / "erfunden.xlsx"
    mappe.save(pfad)
    return pfad


def test_ausgabe_trennt_nach_signal_und_label(tmp_path, capsys):
    pfad = mappe_bauen(tmp_path)
    vorher = pfad.read_bytes()
    suchen(pfad, 3)
    assert pfad.read_bytes() == vorher              # die Mappe bleibt unverändert
    ausgabe = capsys.readouterr().out
    assert "   -> vorhanden:           X02" in ausgabe          # Nr. 2
    assert "   -> nicht vorhanden:     X01" in ausgabe          # Nr. 5
    ende = ausgabe.split("Bitte nachsehen")[1]
    assert "Zeitdruck:           X02" in ende
    assert "Drohung:             X01" in ende
    assert "Gewinn:              keine" in ende
    assert "X03" not in ausgabe


def test_ausgabe_zeigt_keinen_mailtext(tmp_path, capsys):
    suchen(mappe_bauen(tmp_path), 3)
    ausgabe = capsys.readouterr().out
    for wort in ("Kursliste", "Vereinskonto", "gesperrt", "Chorprobe", "Notenhefte", "lieferbar", "Turnier", "Montag"):
        assert wort not in ausgabe
