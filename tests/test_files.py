"""Alle Dateinamen sind frei erfunden. Aus privat/dateinamen.csv kommt hier nichts vor."""
import pytest

from src import files
from src.dateiliste import GEFAEHRLICH, HARMLOS
from src.files import pruefe_dateiname
from src.rules import NICHT_BEURTEILBAR


@pytest.mark.parametrize("endung", files.GEFAEHRLICHE_ENDUNGEN)
def test_gefaehrliche_endungen(endung):                         # 2B, 3B, 4A
    assert pruefe_dateiname(f"Chorplan.{endung}") == (GEFAEHRLICH, f"gefährliche Endung .{endung}")


@pytest.mark.parametrize("endung", files.HARMLOSE_ENDUNGEN)
def test_harmlose_endungen(endung):                             # 7A
    assert pruefe_dateiname(f"Chorplan.{endung}") == (HARMLOS, f"harmlose Endung .{endung}")


def test_listen_wie_entschieden():
    assert (len(files.BSI), len(files.OUTLOOK), len(files.HARMLOSE_ENDUNGEN)) == (11, 15, 15)
    alle = (files.GEFAEHRLICHE_ENDUNGEN + files.ALTES_OFFICE + files.ARCHIVE
            + files.HARMLOSE_ENDUNGEN)
    assert len(alle) == len(set(alle))                          # keine Endung in zwei Listen


@pytest.mark.parametrize("name, erwartet, grund", [
    # 5B: Die letzte Endung zählt
    ("Notenblatt.pdf.exe", GEFAEHRLICH, "sieht aus wie .pdf, ist aber .exe"),
    ("Chorfoto.jpg.scr", GEFAEHRLICH, "sieht aus wie .jpg"),
    ("Protokoll.3.12.exe", GEFAEHRLICH, "gefährliche Endung .exe"),
    ("Chorplan.exe.pdf", HARMLOS, ".pdf"),
    ("Chorfoto.jpg.pdf", HARMLOS, ".pdf"),
    ("Protokoll.3.12.v2.pdf", HARMLOS, ".pdf"),
    ("Anleitung-exe.pdf", HARMLOS, ".pdf"),
    # 5B: Archive
    ("Chorfotos.zip", NICHT_BEURTEILBAR, "Archiv .zip"),
    ("Chorfotos.jpg.7z", NICHT_BEURTEILBAR, "Archiv .7z"),
    ("Chorplan.exe.zip", GEFAEHRLICH, ".exe im Archiv .zip"),
    ("Kassenbuch.xlsm.rar", GEFAEHRLICH, ".xlsm im Archiv .rar"),
    ("Chorplan.exe   .zip", GEFAEHRLICH, ".exe im Archiv .zip"),
    ("exe.zip", NICHT_BEURTEILBAR, "Archiv"),                   # „exe“ ist hier der Name
    ("Chorplan.exe.Noten.zip", NICHT_BEURTEILBAR, "Archiv"),    # nicht direkt davor
    ("Chorplan.exe.zip.7z", NICHT_BEURTEILBAR, "Archiv"),
    # 3B: alte Office-Formate
    ("Kassenbuch.xls", NICHT_BEURTEILBAR, "altes Office-Format .xls"),
    ("Chorplan.doc", NICHT_BEURTEILBAR, "altes Office-Format .doc"),
    ("Vortrag.ppt", NICHT_BEURTEILBAR, "altes Office-Format .ppt"),
    # 6B: Tricks und Schreibweise
    ("Notenblatt.pdf          .exe", GEFAEHRLICH, "sieht aus wie .pdf"),
    ("Chorplan.EXE", GEFAEHRLICH, ".exe"),
    ("Chorplan.exe.", GEFAEHRLICH, ".exe"),
    ("Chorplan.exe . . ", GEFAEHRLICH, ".exe"),
    ("Chorplan.pdf ", HARMLOS, ".pdf"),
    ("Chorplan\u202efdp.exe", GEFAEHRLICH, "Schreibrichtung"),
    ("Chorplan\u202e.pdf", GEFAEHRLICH, "Schreibrichtung"),     # auch bei harmloser Endung
    # 7A: alles andere
    ("Melodie.abc", NICHT_BEURTEILBAR, "unbekannte Endung .abc"),
    ("Chorplan.exe.abc", NICHT_BEURTEILBAR, "unbekannte Endung .abc"),
    ("Chorplan. exe", NICHT_BEURTEILBAR, "unbekannte Endung"),  # Leerzeichen nach dem Punkt
    ("Chorplan", NICHT_BEURTEILBAR, "keine Endung"),
    ("exe", NICHT_BEURTEILBAR, "keine Endung"),
    ("", NICHT_BEURTEILBAR, "keine Endung"),
    (" . ", NICHT_BEURTEILBAR, "keine Endung"),
    (".exe", GEFAEHRLICH, ".exe"),
])
def test_pruefe_dateiname(name, erwartet, grund):
    ergebnis, warum = pruefe_dateiname(name)
    assert ergebnis == erwartet
    assert grund in warum
