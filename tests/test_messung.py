import pytest
from openpyxl import Workbook

from src.messung import REGELN, messen
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN
from src.suche_ab_sofort import suchen

# Alle Nachrichten, Kennungen und Labels sind erfunden. Die echte Mappe wird nie geöffnet.
NACHRICHTEN = {
    "X01": ("Notenheft", "Hallo [NAME], bitte bring das Notenheft noch heute mit."),
    "X02": ("Chorprobe", "Hallo [NAME], ab sofort findet die Chorprobe im Musikraum statt."),
    "X03": ("Ausweis", "Hallo [NAME], ab\nsofort gibt es Ausweise. Bitte antworte umgehend."),
    "X04": ("Bücherei", "Hallo [NAME], bitte gib das Buch innerhalb von [unleserlich] zurück."),
    "X05": ("Turnier", "Hallo [NAME], bitte melde dich sofort zum Turnier an."),
    "V01A": ("Ab sofort neue Zeiten", "Hallo [NAME], die Bücherei öffnet um neun Uhr."),
}
ZEITDRUCK = {
    "X01": VORHANDEN, "X02": VORHANDEN, "X03": VORHANDEN,
    "X04": VORHANDEN, "X05": NICHT_VORHANDEN, "V01A": NICHT_VORHANDEN,
}


def mappe_bauen(ordner, zeitdruck=ZEITDRUCK, kennung_ersetzen=None):
    """Baut eine kleine Excel-Mappe mit demselben Aufbau wie die Entwicklungsmappe."""
    mappe = Workbook()
    blatt = mappe.active
    blatt.title = "Nachrichten"
    for spalte, name in ((5, "Kennung"), (6, "Betreff"), (7, "Nachrichtentext")):
        blatt.cell(7, spalte, name)
    for zeile, (kennung, (betreff, text)) in enumerate(NACHRICHTEN.items(), start=8):
        blatt.cell(zeile, 5, kennung_ersetzen or kennung)
        blatt.cell(zeile, 6, betreff)
        blatt.cell(zeile, 7, text)

    blatt = mappe.create_sheet("Labels")
    for spalte, name in ((3, "Kennung"), (4, "Warnsignal"), (5, "Label")):
        blatt.cell(7, spalte, name)
    zeile = 8
    for kennung in NACHRICHTEN:
        for signal in REGELN:
            blatt.cell(zeile, 3, kennung)
            blatt.cell(zeile, 4, signal)
            blatt.cell(zeile, 5, zeitdruck[kennung] if signal == "Zeitdruck" else NICHT_VORHANDEN)
            zeile += 1
    pfad = ordner / "erfunden.xlsx"
    mappe.save(pfad)
    return pfad


def pruefe_kein_mailtext(ausgabe):
    """Kein längeres Wort aus Betreff oder Text darf in der Ausgabe stehen."""
    for betreff, text in NACHRICHTEN.values():
        for wort in (betreff + " " + text).split():
            wort = wort.strip(".,[]")
            if len(wort) >= 5 and wort.lower() != "sofort":
                assert wort not in ausgabe


def test_messung_zaehlt_richtig(tmp_path, capsys):
    messen(mappe_bauen(tmp_path), 6)
    ausgabe = capsys.readouterr().out
    zeile = [z for z in ausgabe.splitlines() if z.startswith("Zeitdruck ")][0].split()
    # Richtig: X01, X03. Fehlalarm: X05. Übersehen: X02 und X04 (Enthaltung).
    assert zeile == ["Zeitdruck", "2", "1", "2", "1", "1", "0", "0,67", "0,50", "0,57", "0,83"]
    assert "Fehlalarme (FP):  X05" in ausgabe
    assert "Übersehen (FN):   X02 X04" in ausgabe
    assert "Enthaltungen:     X04" in ausgabe
    assert "Nur echte Nachrichten (5 Nachrichten)" in ausgabe
    assert "Nur Vergleichspaare (1 Nachrichten)" in ausgabe
    pruefe_kein_mailtext(ausgabe)


def test_messung_mit_label_nicht_beurteilbar(tmp_path, capsys):
    messen(mappe_bauen(tmp_path, {**ZEITDRUCK, "X04": NICHT_BEURTEILBAR}), 6)
    ausgabe = capsys.readouterr().out
    zeile = [z for z in ausgabe.splitlines() if z.startswith("Zeitdruck ")][0].split()
    assert zeile == ["Zeitdruck", "2", "1", "1", "1", "0", "1", "0,67", "0,67", "0,67", "1,00"]


def test_suche_ab_sofort(tmp_path, capsys):
    suchen(mappe_bauen(tmp_path), 6)
    ausgabe = capsys.readouterr().out
    # X05 enthält nur "sofort" und fehlt deshalb. V01A hat es im Betreff.
    assert "3 von 6" in ausgabe
    assert ausgabe.splitlines()[1].split(":")[1].split() == ["X02", "X03"]
    assert ausgabe.splitlines()[2].split(":")[1].split() == ["V01A"]
    pruefe_kein_mailtext(ausgabe)


def abbruch_meldung(pfad, anzahl):
    """Startet die Messung, erwartet einen Abbruch und gibt die Meldung zurück."""
    with pytest.raises(SystemExit) as abbruch:
        messen(pfad, anzahl)
    return str(abbruch.value)


def test_falsche_anzahl_bricht_ab(tmp_path):
    assert "erwartet sind 50" in abbruch_meldung(mappe_bauen(tmp_path), 50)


def test_mailtext_in_falscher_spalte_wird_nicht_gezeigt(tmp_path):
    # Steht statt der Kennung ein Text in der Zelle, nennt die Meldung nur die Zeile
    meldung = abbruch_meldung(mappe_bauen(tmp_path, kennung_ersetzen="Geheimer Satz"), 6)
    assert "Zeile 8" in meldung
    assert "Geheim" not in meldung


def test_falsches_label_nennt_nur_die_kennung(tmp_path):
    meldung = abbruch_meldung(mappe_bauen(tmp_path, {**ZEITDRUCK, "X02": "Geheimer Satz"}), 6)
    assert "X02" in meldung
    assert "Geheim" not in meldung


def test_absturz_einer_regel_zeigt_keinen_text(tmp_path, monkeypatch):
    def kaputte_regel(betreff, text):
        raise RuntimeError(text)

    monkeypatch.setitem(REGELN, "Gewinn", kaputte_regel)
    meldung = abbruch_meldung(mappe_bauen(tmp_path), 6)
    assert "Gewinn" in meldung and "X01" in meldung
    pruefe_kein_mailtext(meldung)
