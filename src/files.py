"""Dateinamen-Prüfung: Kann ein Anhang gefährlich sein? Angesehen wird nur sein Name.

Regeln: ENTSCHEIDUNGEN.md, 2026-12-30, „Dateianhänge: Entscheidungen vor Code und Messung“.
Die Nummern im Code (z. B. 5B) stehen dort in der Tabelle.
Keine Datei wird geöffnet. „harmlos“ ist keine Garantie, dass eine Datei sicher ist.

Einen Namen prüfen: .venv\\Scripts\\python.exe -m src.files "Chorplan.pdf.exe"
"""
import sys

from src.dateiliste import GEFAEHRLICH, HARMLOS
from src.rules import NICHT_BEURTEILBAR

# 2B: vom BSI genannt (Empfehlungen zu Emotet)
BSI = ("exe", "scr", "chm", "bat", "com", "msi", "jar", "cmd", "hta", "pif", "scf")
# 2B: Auswahl aus der Sperrliste von Outlook: Skripte, Verknüpfungen, Datenträger-Abbilder
OUTLOOK = ("js", "jse", "vbs", "vbe", "wsf", "wsh", "ps1", "lnk", "reg", "cpl", "url",
           "iso", "img", "vhd", "vhdx")
MAKRO = ("docm", "xlsm", "pptm")                    # 3B: Office-Dateien mit Makros
HTML = ("html", "htm")                              # 4A: kann eine falsche Login-Seite zeigen
GEFAEHRLICHE_ENDUNGEN = BSI + OUTLOOK + MAKRO + HTML

ALTES_OFFICE = ("doc", "xls", "ppt")                # 3B: Makros sind möglich, aber nicht erkennbar
ARCHIVE = ("zip", "rar", "7z")                      # 5B: Der Inhalt ist am Namen nicht erkennbar
HARMLOSE_ENDUNGEN = ("pdf", "docx", "xlsx", "pptx", "odt", "ods", "odp", "txt", "csv",
                     "jpg", "jpeg", "png", "gif", "mp3", "mp4")            # 7A

# 6B: unsichtbares Zeichen, danach wird der Name von rechts nach links angezeigt
UMDREHEN = "\u202e"


def pruefe_dateiname(dateiname):
    """Beurteilt eine Datei nur nach ihrem Namen.

    Eingabe: dateiname (Text)
    Ausgabe: (GEFAEHRLICH, HARMLOS oder NICHT_BEURTEILBAR, kurzer Grund)
    """
    # 6B: Dieses Zeichen hat in einem normalen Dateinamen nichts zu suchen
    if UMDREHEN in dateiname:
        return GEFAEHRLICH, "unsichtbares Zeichen dreht die Schreibrichtung um"

    # 6B: Leerzeichen und Punkte am Ende weg, Großschreibung ist egal
    name = dateiname.lower().rstrip(" .")
    teile = name.split(".")                         # „chorplan.pdf.exe“ wird zu 3 Teilen
    if len(teile) < 2:
        return NICHT_BEURTEILBAR, "keine Endung"
    endung = teile[-1]                              # 5B: Die letzte Endung zählt
    # Der Teil davor ist nur dann auch eine Endung, wenn vor ihm noch ein Name steht
    davor = teile[-2].rstrip() if len(teile) > 2 else ""

    if endung in GEFAEHRLICHE_ENDUNGEN:
        if davor in HARMLOSE_ENDUNGEN:
            return GEFAEHRLICH, f"Doppel-Endung: sieht aus wie .{davor}, ist aber .{endung}"
        return GEFAEHRLICH, f"gefährliche Endung .{endung}"
    if endung in ARCHIVE:
        if davor in GEFAEHRLICHE_ENDUNGEN:
            return GEFAEHRLICH, f"gefährliche Endung .{davor} im Archiv .{endung}"
        return NICHT_BEURTEILBAR, f"Archiv .{endung}, Inhalt nicht erkennbar"
    if endung in ALTES_OFFICE:
        return NICHT_BEURTEILBAR, f"altes Office-Format .{endung}, Makros nicht erkennbar"
    if endung in HARMLOSE_ENDUNGEN:
        return HARMLOS, f"harmlose Endung .{endung}"
    return NICHT_BEURTEILBAR, f"unbekannte Endung .{endung}"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Bitte genau einen Dateinamen in Anführungszeichen angeben.")
    ergebnis, grund = pruefe_dateiname(sys.argv[1])
    print(f"{ergebnis}: {grund}")
