"""Die Kandidaten sind erfunden. Die echte Ziehung läuft hier nie."""
import subprocess

import pytest

from src import kontrollziehung as kz

ERFUNDEN = [f"X{nr:02}" for nr in range(1, kz.ANZAHL_KANDIDATEN + 1)]


def test_ausschlussliste():
    assert len(kz.AUSGESCHLOSSEN) == len(set(kz.AUSGESCHLOSSEN)) == 29
    echte = [k for k in kz.AUSGESCHLOSSEN if not k.startswith("V")]
    assert kz.ANZAHL_KANDIDATEN == 40 - len(echte)


def test_ziehung_ist_wiederholbar_und_laesst_ausgeschlossene_weg():
    alle = ERFUNDEN + list(kz.AUSGESCHLOSSEN) + ["V01A", "V01B"]
    gezogen = kz.ziehen(alle)
    assert len(set(gezogen)) == kz.ANZAHL
    assert set(gezogen) <= set(ERFUNDEN)
    assert kz.ziehen(alle[::-1]) == gezogen                 # Reihenfolge der Liste ist egal


@pytest.mark.parametrize("kennungen", [ERFUNDEN[1:], ERFUNDEN + ["X99"], []])
def test_falsche_anzahl_faellt_auf(kennungen):
    with pytest.raises(SystemExit):
        kz.ziehen(kennungen)


def test_nur_einmal(tmp_path, capsys):
    liste, ziel = tmp_path / "liste.txt", tmp_path / "ergebnis.txt"
    liste.write_text("\n".join(ERFUNDEN), encoding="utf-8")
    kz.einmal_ziehen(liste, ziel)
    vorher = ziel.read_text(encoding="utf-8")
    assert len(vorher.split()) == kz.ANZAHL
    with pytest.raises(SystemExit):
        kz.einmal_ziehen(liste, ziel)
    assert ziel.read_text(encoding="utf-8") == vorher


def test_erst_nach_dem_veroeffentlichen(tmp_path):
    def git(*befehl, ordner=tmp_path / "projekt"):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test", *befehl],
                       cwd=ordner, check=True, capture_output=True)

    git("init", "--bare", "github", ordner=tmp_path)        # spielt GitHub
    git("init", "-b", "main", "projekt", ordner=tmp_path)
    datei = tmp_path / "projekt" / "src" / "kontrollziehung.py"
    datei.parent.mkdir()
    datei.write_text("alt\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Skript")
    git("remote", "add", "origin", str(tmp_path / "github"))
    with pytest.raises(SystemExit):                         # nur lokal
        kz.veroeffentlicht_pruefen(tmp_path / "projekt")
    git("push", "origin", "main")
    kz.veroeffentlicht_pruefen(tmp_path / "projekt")        # jetzt ohne Abbruch
    datei.write_text("neu\n", encoding="utf-8")
    with pytest.raises(SystemExit):                         # nach dem Push geändert
        kz.veroeffentlicht_pruefen(tmp_path / "projekt")
