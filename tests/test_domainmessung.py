"""Alle Domains sind erfunden. Die echten Listen werden hier nie gemessen."""
import hashlib
import subprocess
from pathlib import Path

import pytest

from src import domainmessung as dm

BEKANNTE = ["musikhaus.example"]
EINTRAEGE = [
    (2, "shop.musikhaus.example", "echt"),              # richtig: tn
    (3, "muiskhaus.example", "lookalike"),              # richtig: tp
    (4, "musikhauskasse.example", "lookalike"),         # Enthaltung, zählt als übersehen: fn
    (5, "musikhaus.test", "echt"),                      # Fehlalarm: fp
    (6, "chorprobe.test", "echt"),                      # Enthaltung, kein Fehlalarm
    (7, "kasse.musikhaus.example", "lookalike"),        # als echt eingestuft: fn
]


def test_zaehlen():
    faelle, _ = dm.messen(EINTRAEGE, BEKANNTE)
    assert faelle["tp"] == ["muiskhaus.example"]
    assert faelle["fp"] == ["musikhaus.test"]
    assert faelle["fn"] == ["musikhauskasse.example", "kasse.musikhaus.example"]
    assert faelle["tn"] == ["shop.musikhaus.example"]
    assert faelle["enthaltung"] == ["musikhauskasse.example", "chorprobe.test"]


def test_bericht():
    text = dm.bericht(EINTRAEGE, BEKANNTE)
    assert "TP 1, FP 1, FN 2, TN 1" in text
    assert "Precision 0,50, Recall 0,33, F1 0,40" in text       # 1/2, 1/3 und 2/5
    assert "Enthaltungen: 2, Abdeckung 0,67" in text            # 4 von 6
    markiert = [zeile.split()[1] for zeile in text.splitlines() if zeile.startswith("! ")]
    assert markiert == ["musikhauskasse.example", "musikhaus.test", "chorprobe.test",
                        "kasse.musikhaus.example"]


def test_zweite_liste_nur_einmal_und_nur_unveraendert(tmp_path):
    liste, ziel = tmp_path / "neu.csv", tmp_path / "ausgabe.txt"
    liste.write_text("domain;label\nmuiskhaus.example;lookalike\n", encoding="utf-8")
    summe = hashlib.sha256(liste.read_bytes()).hexdigest()
    with pytest.raises(SystemExit, match="andere Prüfsumme"):
        dm.neu_messen(BEKANNTE, liste, ziel, "falsch")
    assert not ziel.exists()
    text = dm.neu_messen(BEKANNTE, liste, ziel, summe)
    assert ziel.read_text(encoding="utf-8") == text + "\n"
    with pytest.raises(SystemExit, match="schon gemessen"):
        dm.neu_messen(BEKANNTE, liste, ziel, summe)


def test_nachtraeglich_geaenderte_liste_wird_nicht_gemessen(tmp_path):
    liste, ziel = tmp_path / "neu.csv", tmp_path / "ausgabe.txt"
    liste.write_text("domain;label\nmuiskhaus.example;lookalike\n", encoding="utf-8")
    summe = hashlib.sha256(liste.read_bytes()).hexdigest()
    liste.write_text("domain;label\nmuiskhaus.example;echt\n", encoding="utf-8")    # nur ein Label
    with pytest.raises(SystemExit) as abbruch:
        dm.neu_messen(BEKANNTE, liste, ziel, summe)
    assert "andere Prüfsumme" in str(abbruch.value)
    assert "muiskhaus" not in str(abbruch.value)                # der Abbruch verrät keine Domain
    assert not ziel.exists()


def test_festgehaltene_pruefsumme_und_privater_ort():
    # Dieselbe Prüfsumme muss auch in ENTSCHEIDUNGEN.md stehen
    text = Path("ENTSCHEIDUNGEN.md").read_text(encoding="utf-8")
    assert f"| SHA-256 | `{dm.PRUEFSUMME_NEU}` |" in text
    assert dm.ERGEBNIS_NEU.parts[0] == "privat"                 # die Ausgabe enthält Domains


def test_zweite_liste_erst_nach_dem_veroeffentlichen(tmp_path):
    projekt = tmp_path / "projekt"

    def git(*befehl, ordner=projekt):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test", *befehl],
                       cwd=ordner, check=True, capture_output=True)

    git("init", "--bare", "github", ordner=tmp_path)            # spielt GitHub
    git("init", "-b", "main", "projekt", ordner=tmp_path)
    for name in dm.FEST:
        (projekt / name).parent.mkdir(exist_ok=True)
        (projekt / name).write_text("alt\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Regel")
    git("remote", "add", "origin", str(tmp_path / "github"))
    with pytest.raises(SystemExit):                             # nur lokal
        dm.veroeffentlicht_pruefen(projekt)
    git("push", "origin", "main")
    dm.veroeffentlicht_pruefen(projekt)                         # jetzt ohne Abbruch
    (projekt / "src/domains.py").write_text("neu\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="src/domains.py"):
        dm.veroeffentlicht_pruefen(projekt)
