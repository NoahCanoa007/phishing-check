"""Die echte Testmappe kommt hier nie vor. Alle Mappen, Texte und Kennungen sind erfunden."""
import subprocess

import pytest

from src import testlauf, testmenge
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN
from tests.test_vergleich import mappe_bauen


@pytest.fixture
def projekt(tmp_path):
    """Ein kleines Git-Projekt mit allen eingefrorenen Dateien."""
    def git(*befehl):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test", *befehl],
                       cwd=tmp_path, check=True, capture_output=True)

    git("init")
    for name in testmenge.EINGEFROREN:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("alt\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "Stand")
    return tmp_path, git


def test_vor_dem_einfrieren_bleibt_die_testmenge_zu(projekt):
    ordner, git = projekt
    with pytest.raises(SystemExit) as abbruch:
        testmenge.einfrieren_pruefen(ordner)
    assert "noch nicht eingefroren" in str(abbruch.value)
    git("tag", "eingefroren")
    testmenge.einfrieren_pruefen(ordner)                    # jetzt ohne Abbruch


@pytest.mark.parametrize("name", testmenge.EINGEFROREN)
def test_aenderung_nach_dem_einfrieren_faellt_auf(projekt, name):
    ordner, git = projekt
    git("tag", "eingefroren")
    (ordner / name).write_text("neu\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        testmenge.einfrieren_pruefen(ordner)
    git("commit", "-am", "auch nach einem Commit")
    with pytest.raises(SystemExit):
        testmenge.einfrieren_pruefen(ordner)


def test_pruefsummen(tmp_path, capsys):
    mappe, liste, ziel = mappe_bauen(tmp_path), tmp_path / "liste.txt", tmp_path / "summen.json"
    liste.write_text("X01\n", encoding="utf-8")
    with pytest.raises(SystemExit):                         # noch nicht festgehalten
        testmenge.testmenge_lesen(mappe, liste, ziel)
    testmenge.summen_festhalten(mappe, liste, ziel)
    nachrichten, _labels, freigegeben = testmenge.testmenge_lesen(mappe, liste, ziel)
    assert list(nachrichten) == ["X01", "X02"]
    assert freigegeben == ["X01"]
    with pytest.raises(SystemExit):                         # nur einmal
        testmenge.summen_festhalten(mappe, liste, ziel)
    liste.write_text("X01\nX02\n", encoding="utf-8")
    with pytest.raises(SystemExit):                         # nachträglich geändert
        testmenge.testmenge_lesen(mappe, liste, ziel)


# --- Auswertung ---

SIGNALE = list(testlauf.SCHLUESSEL)


def antwort(**anders):
    return {s: (anders.get(s, NICHT_VORHANDEN), "") for s in SIGNALE}


def paar_labels(a, b):
    labels = {s: {"V01A": NICHT_VORHANDEN, "V01B": NICHT_VORHANDEN} for s in SIGNALE}
    labels["Drohung"] = {"V01A": a, "V01B": b}
    return labels


@pytest.mark.parametrize("a, b, erkannt", [
    (NICHT_VORHANDEN, VORHANDEN, True),
    (VORHANDEN, VORHANDEN, False),
    (NICHT_VORHANDEN, NICHT_VORHANDEN, False),
    (NICHT_BEURTEILBAR, VORHANDEN, False),                  # Enthaltung bei A reicht nicht
])
def test_wann_ein_paar_erkannt_ist(a, b, erkannt):
    antworten = {"V01A": antwort(Drohung=a), "V01B": antwort(Drohung=b)}
    assert testlauf.zielsignal("V01", paar_labels(NICHT_VORHANDEN, VORHANDEN)) == "Drohung"
    assert testlauf.paar_erkannt("V01", "Drohung", antworten) is erkannt


@pytest.mark.parametrize("a, b", [(NICHT_VORHANDEN, NICHT_VORHANDEN), (VORHANDEN, NICHT_VORHANDEN)])
def test_unpassende_paar_labels(a, b):
    with pytest.raises(SystemExit):
        testlauf.zielsignal("V01", paar_labels(a, b))


def test_halbes_paar_wird_nicht_gewertet(capsys):
    antworten = {"V01B": antwort(Drohung=VORHANDEN)}
    ergebnis = testlauf.paare_ausgeben({"Modell": antworten},
                                       paar_labels(NICHT_VORHANDEN, VORHANDEN), {"V01B"})
    assert ergebnis == {"Modell": 0}
    assert "nicht gewertet: V01" in capsys.readouterr().out


def test_schwankung():
    labels = {s: {"X01": NICHT_VORHANDEN, "X02": NICHT_VORHANDEN} for s in SIGNALE}
    gleich, anders = antwort(), antwort(Gewinn=VORHANDEN)
    laeufe = {"test1": {"X01": gleich, "X02": gleich}, "test2": {"X01": gleich, "X02": anders}}
    ergebnis = testlauf.schwankung_ausgeben(laeufe, labels, ["X01", "X02"])
    assert ergebnis["Gewinn"] == 1
    assert ergebnis["Drohung"] == 2
