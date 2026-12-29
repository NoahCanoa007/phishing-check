"""Die echte Testmappe kommt hier nie vor. Alle Mappen, Texte und Kennungen sind erfunden."""
import subprocess

import pytest
from openpyxl import load_workbook

from src import testlauf, testmenge
from src.messung import mappe_lesen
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
    entwicklung = tmp_path / "entwicklung.txt"
    entwicklung.write_text("X90\n", encoding="utf-8")
    liste.write_text("X01\n", encoding="utf-8")
    with pytest.raises(SystemExit):                         # noch nicht festgehalten
        testmenge.testmenge_lesen(mappe, liste, ziel)
    testmenge.summen_festhalten(mappe, liste, ziel, entwicklung)
    nachrichten, _labels, freigegeben = testmenge.testmenge_lesen(mappe, liste, ziel)
    assert list(nachrichten) == ["X01", "X02"]
    assert freigegeben == ["X01"]
    with pytest.raises(SystemExit):                         # nur einmal
        testmenge.summen_festhalten(mappe, liste, ziel, entwicklung)
    liste.write_text("X01\nX02\n", encoding="utf-8")
    with pytest.raises(SystemExit):                         # nachträglich geändert
        testmenge.testmenge_lesen(mappe, liste, ziel)


# --- Vorlage und Prüfung der Testmappe ---

KENNUNGEN = ["X01", "X02", "V01A", "V01B"]


@pytest.fixture
def fertig(tmp_path):
    """Eine Vorlage, ausgefüllt mit erfundenen Texten. Ausgabe: (Mappe, Liste, Entwicklungsliste)"""
    mappe, liste = tmp_path / "test.xlsx", tmp_path / "liste.txt"
    entwicklung = tmp_path / "entwicklung.txt"
    entwicklung.write_text("X90\nV09A\nV09B\n", encoding="utf-8")
    testmenge.vorlage_anlegen(KENNUNGEN, mappe, entwicklung)
    liste.write_text("\n".join(KENNUNGEN) + "\n", encoding="utf-8")
    buch = load_workbook(mappe)
    for zeile in range(8, 12):
        buch["Nachrichten"].cell(zeile, 6, "Kursliste")
        buch["Nachrichten"].cell(zeile, 7, "=Die Liste hängt in der Aula.")     # „=“ ist keine Formel
        buch["Nachrichten"].cell(zeile, 7).data_type = "s"
    for zeile in range(8, 32):
        buch["Labels"].cell(zeile, 5, NICHT_VORHANDEN)
    buch["Labels"].cell(27, 5, VORHANDEN)                   # V01B, Drohung
    buch.save(mappe)
    return mappe, liste, entwicklung


def aendern(mappe, blatt, zelle, wert):
    buch = load_workbook(mappe)
    buch[blatt][zelle] = wert
    buch.save(mappe)


def test_vorlage_passt_zum_einlesen(fertig, capsys):
    nachrichten, labels = mappe_lesen(fertig[0], None)
    assert list(nachrichten) == KENNUNGEN                   # Reihenfolge wie angegeben
    assert nachrichten["X01"] == ("Kursliste", "=Die Liste hängt in der Aula.")
    assert labels["Drohung"] == {"X01": NICHT_VORHANDEN, "X02": NICHT_VORHANDEN,
                                 "V01A": NICHT_VORHANDEN, "V01B": VORHANDEN}
    testmenge.mappe_pruefen(*fertig)
    ausgabe = capsys.readouterr().out
    assert "2 echte Nachrichten, 1 Paare" in ausgabe
    assert "Freigegeben: 4, nicht freigegeben: keine" in ausgabe
    assert "Aula" not in ausgabe and "Kursliste" not in ausgabe


def test_vorlage_ueberschreibt_nichts(fertig):
    vorher = fertig[0].read_bytes()
    with pytest.raises(SystemExit, match="gibt es schon"):
        testmenge.vorlage_anlegen(KENNUNGEN, fertig[0], fertig[2])
    assert fertig[0].read_bytes() == vorher


def test_leere_vorlage_ist_nicht_fertig(tmp_path, fertig):
    testmenge.vorlage_anlegen(["X01"], tmp_path / "leer.xlsx", fertig[2])
    with pytest.raises(SystemExit):
        testmenge.mappe_pruefen(tmp_path / "leer.xlsx", fertig[1], fertig[2])


@pytest.mark.parametrize("kennungen, grund", [
    (["X01", "X01"], "doppelt: X01"),
    (["X01", "X90"], "schon in der Entwicklungsmenge: X90"),
    (["X01", "V01A"], "halbes Paar: V01A"),
    (["X01", "V01"], "falsche Form: V01"),
    (["X01A", "X01B"], "falsche Form: X01A X01B"),
    (["Aula"], "falsch geschrieben"),
])
def test_falsche_kennungen(tmp_path, fertig, kennungen, grund):
    with pytest.raises(SystemExit, match=grund):
        testmenge.vorlage_anlegen(kennungen, tmp_path / "neu.xlsx", fertig[2])
    assert not (tmp_path / "neu.xlsx").exists()


@pytest.mark.parametrize("blatt, zelle, wert", [
    ("Labels", "E8", "vorhnden"),                           # Tippfehler
    ("Labels", "E8", None),                                 # Label fehlt
    ("Labels", "C8", "X03"),                                # Kennung passt nicht zu den Nachrichten
    ("Labels", "E27", NICHT_VORHANDEN),                     # Paar ohne Zielsignal
    ("Labels", "E26", VORHANDEN),                           # Paar mit zwei verschiedenen Signalen
    ("Nachrichten", "G8", None),
    ("Nachrichten", "G8", "   "),
    ("Nachrichten", "E8", "X90"),                           # Entwicklungsmail
])
def test_fehler_in_der_mappe_verhindert_die_pruefsumme(tmp_path, fertig, blatt, zelle, wert):
    mappe, liste, entwicklung = fertig
    aendern(mappe, blatt, zelle, wert)
    ziel = tmp_path / "summen.json"
    with pytest.raises(SystemExit) as abbruch:
        testmenge.summen_festhalten(mappe, liste, ziel, entwicklung)
    assert "Aula" not in str(abbruch.value)
    assert not ziel.exists()                                # nach dem Beheben geht es noch einmal


def test_nicht_freigegebene_werden_genannt(fertig, capsys):
    fertig[1].write_text("X01\nV01A\nV01B\n", encoding="utf-8")
    testmenge.mappe_pruefen(*fertig)
    assert "nicht freigegeben: X02" in capsys.readouterr().out
    fertig[1].write_text("", encoding="utf-8")
    with pytest.raises(SystemExit, match="Keine Nachricht"):
        testmenge.mappe_pruefen(*fertig)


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
