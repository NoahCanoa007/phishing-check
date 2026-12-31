"""Prüft die vier Beispiel-Mails gegen die Vorlage, die vor dem Code ausgefüllt wurde."""
import re

import pytest

from src import eml_vergleich as ev


@pytest.fixture(scope="module")
def mails():
    return ev.vorlage_lesen()


def test_vorlage_wird_richtig_gelesen(mails):
    # Beim ersten Lauf stand hier die Erwartung („echt“) statt der Mailadresse
    assert len(mails) == 3
    assert all(re.fullmatch(r"\S+@\S+\.\S+", felder["Absender"]) for felder in mails)
    assert [len(ev.soll_regeln(nr)) for nr in (1, 2, 3)] == [9, 10, 8]


def test_dateien_passen_zur_vorlage(mails):
    for nr, felder in enumerate(mails, start=1):
        datei = (ev.ORDNER / f"mail{nr}.eml").read_bytes()
        assert datei == ev.mail_bauen(nr, felder)
        assert f"From: {felder['Absender']}\r\n".encode() in datei      # ohne eml_reader geprüft


def test_technische_teile():
    mail3 = (ev.ORDNER / "mail3.eml").read_bytes()
    assert b"<script>" in mail3 and b"<img src=" in mail3
    assert not (ev.ORDNER / "mail4.eml").read_bytes().rstrip().endswith(b"--teil--")


def test_vergleich():
    auslesen, regeln = ev.vergleichen()
    assert len(auslesen) == 16 and all(richtig for *_, richtig in auslesen)
    assert len(regeln) == 27
    assert [zeile for zeile in regeln if zeile[2] != zeile[3]] == []
