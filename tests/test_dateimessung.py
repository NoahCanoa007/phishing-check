"""Alle Dateinamen sind erfunden. privat/dateinamen.csv wird hier nie gelesen."""
import hashlib
import subprocess
from pathlib import Path

import pytest

from src import dateimessung as dm

EINTRAEGE = [
    (2, "Chorplan.exe", "gefährlich"),              # richtig: tp
    (3, "Chorplan.pdf", "harmlos"),                 # richtig: tn
    (4, "Spielplan.html", "harmlos"),               # Fehlalarm: fp
    (5, "Melodie.abc", "gefährlich"),               # Enthaltung, zählt als übersehen: fn
    (6, "Chorfotos.zip", "harmlos"),                # Enthaltung, kein Fehlalarm
    (7, "Notenblatt.exe.pdf", "gefährlich"),        # als harmlos eingestuft: fn
]


@pytest.fixture
def liste(tmp_path):
    pfad = tmp_path / "dateinamen.csv"
    pfad.write_text("dateiname;label\nNotenblatt.pdf   .exe;gefährlich\n", encoding="utf-8")
    return pfad


def pruefsumme(pfad):
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def test_zaehlen():
    faelle, _ = dm.messen(EINTRAEGE)
    assert (faelle["tp"], faelle["fp"], faelle["fn"], faelle["tn"]) == ([2], [4], [5, 7], [3])
    assert faelle["enthaltung"] == [5, 6]


def test_bericht():
    text = dm.bericht(EINTRAEGE)
    assert "TP 1, FP 1, FN 2, TN 1" in text
    assert "Precision 0,50, Recall 0,33, F1 0,40" in text       # 1/2, 1/3 und 2/5
    assert "Enthaltungen: 2, Abdeckung 0,67" in text            # 4 von 6
    assert "Label gefährlich, Regel nicht beurteilbar (unbekannte Endung .abc)" in text
    markiert = [zeile[:9] for zeile in text.splitlines() if zeile.startswith("! ")]
    assert markiert == ["! Zeile 4", "! Zeile 5", "! Zeile 6", "! Zeile 7"]


def test_nur_einmal(liste, tmp_path):
    ziel = tmp_path / "ausgabe.txt"
    text = dm.einmal_messen(liste, ziel, pruefsumme(liste))
    assert "[Notenblatt.pdf   .exe]" in text                    # Leerzeichen bleiben erhalten
    assert ziel.read_text(encoding="utf-8") == text + "\n"
    with pytest.raises(SystemExit, match="schon gemessen"):
        dm.einmal_messen(liste, ziel, pruefsumme(liste))


def test_geaenderte_liste_wird_nicht_gemessen(liste, tmp_path):
    ziel, vorher = tmp_path / "ausgabe.txt", pruefsumme(liste)
    liste.write_text(liste.read_text(encoding="utf-8").replace("gefährlich", "harmlos"),
                     encoding="utf-8")                          # nur ein Label
    with pytest.raises(SystemExit) as abbruch:
        dm.einmal_messen(liste, ziel, vorher)
    assert "andere Prüfsumme" in str(abbruch.value)
    assert "Notenblatt" not in str(abbruch.value)               # der Abbruch verrät keinen Namen
    assert not ziel.exists()


def test_formatfehler(liste, tmp_path):
    ziel = tmp_path / "ausgabe.txt"
    liste.write_text("dateiname;label\nChorplan.pdf;sicher\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="Formatfehler"):
        dm.einmal_messen(liste, ziel, pruefsumme(liste))
    assert not ziel.exists()


def test_festgehaltene_pruefsumme_und_privater_ort():
    # Dieselbe Prüfsumme muss auch in ENTSCHEIDUNGEN.md stehen
    text = Path("ENTSCHEIDUNGEN.md").read_text(encoding="utf-8")
    assert f"| SHA-256 | `{dm.PRUEFSUMME}` |" in text
    assert dm.ERGEBNIS.parts[0] == "privat"                     # die Ausgabe enthält Namen


def test_erst_nach_dem_veroeffentlichen(tmp_path):
    projekt = tmp_path / "projekt"

    def git(*befehl, ordner=projekt):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test", *befehl],
                       cwd=ordner, check=True, capture_output=True)

    git("init", "--bare", "github", ordner=tmp_path)            # spielt GitHub
    git("init", "-b", "main", "projekt", ordner=tmp_path)
    (projekt / "src").mkdir()
    for name in dm.FEST:
        (projekt / name).write_text("alt\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Regel")
    git("remote", "add", "origin", str(tmp_path / "github"))
    with pytest.raises(SystemExit):                             # nur lokal
        dm.veroeffentlicht_pruefen(projekt)
    git("push", "origin", "main")
    dm.veroeffentlicht_pruefen(projekt)                         # jetzt ohne Abbruch
    (projekt / "src/files.py").write_text("neu\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="src/files.py"):
        dm.veroeffentlicht_pruefen(projekt)
