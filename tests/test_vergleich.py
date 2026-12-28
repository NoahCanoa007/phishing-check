import pytest
from openpyxl import Workbook

from src.evaluate import NICHT_BERECHENBAR
from src.messung import REGELN
from src.rules import NICHT_VORHANDEN, VORHANDEN
from src.vergleich import ERSTE_FASSUNG, fassung_laden, fassung_waehlen, vergleichen

# Alle Sätze, Kennungen und Labels sind erfunden. Die echte Mappe wird nie geöffnet.
NACHRICHTEN = {
    "X01": ("Kursliste", "Hallo [NAME], ohne Bestätigung wird dein Vereinskonto gesperrt."),
    "X02": ("Chorprobe", "Hallo [NAME], die Notenhefte sind sofort lieferbar."),
}
VORHANDENE = {("X01", "Drohung")}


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


@pytest.mark.parametrize("erste, neue, fassung", [
    (0.5, 0.6, "neue Fassung"),
    (0.6, 0.5, "erste Fassung"),
    (0.5, 0.5, "erste Fassung"),                    # Gleichstand
    (NICHT_BERECHENBAR, 0.5, "erste Fassung"),
    (0.5, NICHT_BERECHENBAR, "erste Fassung"),
])
def test_der_hoehere_f1_wert_entscheidet(erste, neue, fassung):
    assert fassung_waehlen(erste, neue) == fassung


def test_erste_fassung_ist_wirklich_die_alte():
    text = NACHRICHTEN["X01"][1]
    erste = fassung_laden(ERSTE_FASSUNG)
    assert set(erste) == set(REGELN)
    assert erste["Drohung"]("Probe", text)[0] == NICHT_VORHANDEN
    assert REGELN["Drohung"]("Probe", text)[0] == VORHANDEN


def test_ausgabe_zeigt_nur_zahlen_und_kennungen(tmp_path, capsys):
    vergleichen(mappe_bauen(tmp_path), 2)
    ausgabe = capsys.readouterr().out
    bloecke = {block.splitlines()[0]: block for block in ausgabe.split("\n\n")}
    assert "Es gilt: neue Fassung" in bloecke["Drohung"]
    assert "Neu erkannt:            X01" in bloecke["Drohung"]
    assert "Weggefallene Fehlalarme: X02" in bloecke["Zeitdruck"]
    # Ohne das Signal ist F1 bei der neuen Fassung N/A, dann bleibt die erste
    assert "Es gilt: erste Fassung" in bloecke["Zeitdruck"]
    assert "Es gilt: erste Fassung" in bloecke["Gewinn"]
    for wort in ("Kursliste", "Vereinskonto", "gesperrt", "Chorprobe", "Notenhefte", "lieferbar"):
        assert wort not in ausgabe
