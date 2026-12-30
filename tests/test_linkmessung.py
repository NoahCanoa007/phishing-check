"""Alle Links sind erfunden. privat/links.csv wird hier nie gelesen."""
import hashlib
import subprocess
from pathlib import Path

import pytest

from src import linkmessung as lm

BEKANNTE = ["musikhaus.example"]
EINTRAEGE = [
    (2, "musikhaus.example", "https://kasse.test", "verdächtig"),           # richtig: tp
    (3, "Hier klicken", "https://shop.musikhaus.example", "harmlos"),       # richtig: tn
    (4, "musikhaus.example", "https://versand.test", "harmlos"),            # Fehlalarm: fp
    (5, "Zum Musikhaus", "https://kasse.test", "verdächtig"),   # Enthaltung, zählt als übersehen: fn
    (6, "Hier klicken", "https://chorprobe.test", "harmlos"),   # Enthaltung, kein Fehlalarm
    (7, "Hier klicken", "https://musikhaus.example/a", "verdächtig"),       # als harmlos: fn
]


@pytest.fixture
def liste(tmp_path):
    pfad = tmp_path / "links.csv"
    pfad.write_text("sichtbar;ziel;label\nmusikhaus.example;https://kasse.test;verdächtig\n",
                    encoding="utf-8")
    return pfad


def pruefsumme(pfad):
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def test_zaehlen():
    faelle, _ = lm.messen(EINTRAEGE, BEKANNTE)
    assert (faelle["tp"], faelle["fp"], faelle["fn"], faelle["tn"]) == ([2], [4], [5, 7], [3])
    assert faelle["enthaltung"] == [5, 6]


def test_bericht():
    text = lm.bericht(EINTRAEGE, BEKANNTE)
    assert "TP 1, FP 1, FN 2, TN 1" in text
    assert "Precision 0,50, Recall 0,33, F1 0,40" in text       # 1/2, 1/3 und 2/5
    assert "Enthaltungen: 2, Abdeckung 0,67" in text            # 4 von 6
    markiert = [zeile[:9] for zeile in text.splitlines() if zeile.startswith("! ")]
    assert markiert == ["! Zeile 4", "! Zeile 5", "! Zeile 6", "! Zeile 7"]


def test_nur_einmal(liste, tmp_path):
    ziel = tmp_path / "ausgabe.txt"
    text = lm.einmal_messen(BEKANNTE, liste, ziel, pruefsumme(liste))
    assert ziel.read_text(encoding="utf-8") == text + "\n"
    with pytest.raises(SystemExit, match="schon gemessen"):
        lm.einmal_messen(BEKANNTE, liste, ziel, pruefsumme(liste))


def test_geaenderte_liste_wird_nicht_gemessen(liste, tmp_path):
    ziel, vorher = tmp_path / "ausgabe.txt", pruefsumme(liste)
    liste.write_text(liste.read_text(encoding="utf-8").replace("verdächtig", "harmlos"),
                     encoding="utf-8")                          # nur ein Label
    with pytest.raises(SystemExit) as abbruch:
        lm.einmal_messen(BEKANNTE, liste, ziel, vorher)
    assert "andere Prüfsumme" in str(abbruch.value)
    assert "musikhaus" not in str(abbruch.value)                # der Abbruch verrät keinen Link
    assert not ziel.exists()


def test_formatfehler(liste, tmp_path):
    ziel = tmp_path / "ausgabe.txt"
    liste.write_text("sichtbar;ziel;label\nHier klicken;kasse.test;harmlos\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="Formatfehler"):
        lm.einmal_messen(BEKANNTE, liste, ziel, pruefsumme(liste))
    assert not ziel.exists()


def test_festgehaltene_pruefsumme_und_privater_ort():
    # Dieselbe Prüfsumme muss auch in ENTSCHEIDUNGEN.md stehen
    text = Path("ENTSCHEIDUNGEN.md").read_text(encoding="utf-8")
    assert f"| SHA-256 | `{lm.PRUEFSUMME}` |" in text
    assert lm.ERGEBNIS.parts[0] == "privat"                     # die Ausgabe enthält Links


def test_erst_nach_dem_veroeffentlichen(tmp_path):
    projekt = tmp_path / "projekt"

    def git(*befehl, ordner=projekt):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test", *befehl],
                       cwd=ordner, check=True, capture_output=True)

    git("init", "--bare", "github", ordner=tmp_path)            # spielt GitHub
    git("init", "-b", "main", "projekt", ordner=tmp_path)
    for name in lm.FEST:
        (projekt / name).parent.mkdir(exist_ok=True)
        (projekt / name).write_text("alt\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Regel")
    git("remote", "add", "origin", str(tmp_path / "github"))
    with pytest.raises(SystemExit):                             # nur lokal
        lm.veroeffentlicht_pruefen(projekt)
    git("push", "origin", "main")
    lm.veroeffentlicht_pruefen(projekt)                         # jetzt ohne Abbruch
    (projekt / "src/links.py").write_text("neu\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="src/links.py"):
        lm.veroeffentlicht_pruefen(projekt)
