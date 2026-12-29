"""Tests ohne Internet: Statt OpenAI antwortet eine Attrappe. Alle Texte sind erfunden."""
import json
from types import SimpleNamespace

import httpx2
import openai
import pytest

from src import llm, prompt
from src.attrappe import Attrappe, fehlerzeile, koerper, netzfehler, zeile

NACHRICHTEN = {
    "X01": ("Kursliste", "Hallo [NAME], die Kursliste hängt in der Bücherei."),
    "X02": ("Chorprobe", "Hallo [NAME], die Notenhefte liegen in der Aula."),
    "X03": ("Turnier", "Hallo [NAME], das Turnier beginnt um zehn Uhr."),
}


def gute_zeile(kennung):
    return zeile(kennung, koerper())


FEHLERZEILE = fehlerzeile("X02")


@pytest.fixture(autouse=True)
def erfundene_einstellungen(monkeypatch):
    monkeypatch.setitem(prompt.ANWEISUNGEN, "prompt2", "Erfundene zweite Fassung.")
    monkeypatch.setattr(prompt, "GUELTIGE_FASSUNG", "prompt1")


@pytest.fixture
def gesendet(tmp_path):
    """Ein Lauf mit X01 und X02. X03 ist nicht freigegeben."""
    client = Attrappe()
    llm.senden("prompt1", client, NACHRICHTEN, ["X01", "X02"], tmp_path, frage=lambda _: "senden")
    return client, tmp_path


def kein_mailtext(ausgabe):
    for wort in ("Kursliste", "Bücherei", "Chorprobe", "Notenhefte", "Turnier", "zehn"):
        assert wort not in ausgabe


# --- Senden ---


def test_nur_freigegebene_werden_gesendet(gesendet, capsys):
    client, _ = gesendet
    zeilen = [json.loads(z) for z in client.dateien["datei-ein"].decode().splitlines()]
    assert [z["custom_id"] for z in zeilen] == ["X01", "X02"]
    assert b"Turnier" not in client.dateien["datei-ein"]


def test_einstellungen_der_anfrage(gesendet):
    client, _ = gesendet
    anfrage = json.loads(client.dateien["datei-ein"].decode().splitlines()[0])["body"]
    assert anfrage["model"] == "gpt-6.2-sol"
    assert anfrage["store"] is False
    assert anfrage["text"]["format"]["strict"] is True
    assert "X01" not in json.dumps(anfrage)             # das Modell sieht die Kennung nicht


def test_ablaufzeit_laenger_als_der_batch(gesendet):
    client, _ = gesendet
    ablauf_eingabe = client.aufrufe[0][2]
    ablauf_ausgabe = client.aufrufe[1][1]["output_expires_after"]
    assert ablauf_eingabe == ablauf_ausgabe
    assert 24 * 3600 < ablauf_eingabe["seconds"] <= 30 * 24 * 3600


def test_ohne_bestaetigung_wird_nichts_gesendet(tmp_path, capsys):
    client = Attrappe()
    with pytest.raises(SystemExit):
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "ja")
    assert client.aufrufe == []
    ausgabe = capsys.readouterr().out
    assert "wird nicht gesendet: X02 X03" in ausgabe
    kein_mailtext(ausgabe)


def test_ohne_freigabe_wird_nichts_gesendet(tmp_path):
    client = Attrappe()
    with pytest.raises(SystemExit):
        llm.senden("prompt1", client, NACHRICHTEN, [], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe == []


def test_nicht_doppelt_senden(gesendet):
    client, ordner = gesendet
    with pytest.raises(SystemExit):
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], ordner, frage=lambda _: "senden")
    assert len(client.aufrufe) == 2                     # nur die zwei vom ersten Mal


def test_kostengrenze(tmp_path):
    """Knapp über der Grenze wird nichts gesendet, knapp darunter schon."""
    anfrage = llm.hoechstkosten(llm.anfragen_bauen(NACHRICHTEN, ["X01"], "prompt1"))
    frei = llm.KOSTENGRENZE - anfrage           # so viel darf vorher ausgegeben sein
    client = Attrappe()
    llm.kosten_merken(tmp_path, "frueher", frei + 0.001)
    with pytest.raises(SystemExit):
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe == []
    llm.kosten_merken(tmp_path, "frueher", frei - 0.001)
    llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe != []


def test_jeder_lauf_benutzt_die_richtige_fassung(monkeypatch):
    monkeypatch.setattr(prompt, "GUELTIGE_FASSUNG", "prompt2")
    assert llm.fassung_waehlen("prompt1") == "prompt1"
    for lauf in ("prompt2", "marker", "kontrolle", "test1"):
        assert llm.fassung_waehlen(lauf) == "prompt2"


def test_ohne_gueltige_fassung_keine_testmenge(monkeypatch, tmp_path):
    monkeypatch.setattr(prompt, "GUELTIGE_FASSUNG", None)
    client = Attrappe()
    for lauf in ("test1", "marker"):
        with pytest.raises(SystemExit):
            llm.senden(lauf, client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe == []


def test_testlaeufe_nur_der_reihe_nach(tmp_path):
    """Der erste Durchlauf zählt, deshalb muss test1 auch wirklich zuerst gesendet werden."""
    client = Attrappe()
    with pytest.raises(SystemExit):
        llm.senden("test2", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe == []


def test_testmenge_bleibt_vor_dem_einfrieren_zu(monkeypatch):
    def noch_nicht():
        raise SystemExit("noch nicht eingefroren")

    def verboten():
        raise AssertionError("Die Testmappe darf nicht geöffnet werden.")

    monkeypatch.setattr(llm, "einfrieren_pruefen", noch_nicht)
    monkeypatch.setattr(llm, "testmenge_lesen", verboten)
    for befehl in ("vorschau", "senden"):
        with pytest.raises(SystemExit):
            llm.main([befehl, "test1"])


# --- Abholen ---


def test_noch_nicht_fertig(gesendet):
    client, ordner = gesendet
    assert not llm.abholen("prompt1", client, ordner)
    assert not (ordner / "prompt1" / "antworten.json").exists()


def test_abholen_speichert_und_rechnet(gesendet, capsys):
    client, ordner = gesendet
    client.fertig([gute_zeile("X01")], [FEHLERZEILE])
    assert llm.abholen("prompt1", client, ordner)
    antworten = llm.json_lesen(ordner / "prompt1" / "antworten.json")
    assert antworten["X01"]["art"] == "ok"
    assert antworten["X02"]["art"] == "ausfall"
    # 10.000 Tokens Eingabe (1 Cent) und 1.000 Tokens Ausgabe (0,5 Cent)
    assert llm.kostenliste(ordner)["prompt1"] == pytest.approx(0.015)
    ausgabe = capsys.readouterr().out
    assert "X02: ausfall (batch_expired)" in ausgabe
    kein_mailtext(ausgabe)


@pytest.mark.parametrize("zeilen", [
    [gute_zeile("X01")],                                            # X02 fehlt
    [gute_zeile("X01"), gute_zeile("X01"), gute_zeile("X02")],      # doppelt
    [gute_zeile("X01"), gute_zeile("X02"), gute_zeile("X03")],      # nie gesendet
])
def test_unvollstaendige_antworten_gelten_nicht_als_geprueft(gesendet, zeilen):
    client, ordner = gesendet
    client.fertig(zeilen)
    with pytest.raises(SystemExit):
        llm.abholen("prompt1", client, ordner)
    with pytest.raises(SystemExit):
        llm.loeschen("prompt1", client, ordner)
    assert "datei-aus" in client.dateien


def test_abgelehnter_batch(gesendet, capsys):
    client, ordner = gesendet
    client.fertig([], status="failed")
    client.batch.errors = SimpleNamespace(data=[SimpleNamespace(code="invalid_json_line")])
    assert llm.abholen("prompt1", client, ordner)
    assert "abgelehnt: invalid_json_line" in capsys.readouterr().out
    assert llm.kostenliste(ordner)["prompt1"] == 0
    assert llm.loeschen("prompt1", client, ordner)
    # Keine Nachricht kam beim Modell an, deshalb darf der Lauf neu gesendet werden
    llm.senden("prompt1", client, NACHRICHTEN, ["X01"], ordner, frage=lambda _: "senden")
    assert llm.stand_lesen(ordner / "prompt1")["kennungen"] == ["X01"]


# --- prompt2, marker und kontrolle ---


def test_prompt2_braucht_dieselben_nachrichten(gesendet):
    client, ordner = gesendet
    with pytest.raises(SystemExit):
        llm.senden("prompt2", client, NACHRICHTEN, ["X01"], ordner, frage=lambda _: "senden")
    llm.senden("prompt2", client, NACHRICHTEN, ["X01", "X02"], ordner, frage=lambda _: "senden")
    assert (ordner / "prompt2" / "stand.json").exists()


def test_auswahl_fuer_die_marker_messung():
    nachrichten = {"X01": ("Kursliste", "a"), "X02": ("[nicht sichtbar]", "b"),
                   "V01A": ("Turnier", "c")}
    assert llm.nachrichten_auswaehlen("prompt1", nachrichten) == nachrichten
    assert llm.nachrichten_auswaehlen("kontrolle", nachrichten) == {"X01": ("Kursliste", "a")}
    assert llm.nachrichten_auswaehlen("marker", nachrichten) == {"X01": ("[nicht sichtbar]", "a")}


# --- Einzelne Anfragen ---


def test_probe(tmp_path, capsys):
    client = Attrappe()
    client.direkt = [koerper()]
    assert llm.probe(client, tmp_path)
    assert client.aufrufe[0][1]["store"] is False
    # Direkte Anfragen kosten doppelt so viel wie im Batch
    assert sum(llm.kostenliste(tmp_path).values()) == pytest.approx(0.03)


def test_fehler_auf_unserer_seite_ist_kein_ausfall(tmp_path):
    client = Attrappe()
    client.direkt = [netzfehler(openai.AuthenticationError, 401)]
    with pytest.raises(openai.AuthenticationError):
        llm.probe(client, tmp_path)
    assert sum(llm.kostenliste(tmp_path).values()) == 0


def test_fehlermeldung_zeigt_keine_einzelheiten():
    def kaputt():
        raise netzfehler(openai.AuthenticationError, 401)

    with pytest.raises(SystemExit) as abbruch:
        llm.sicher_starten(kaputt)
    assert "401" in str(abbruch.value)
    assert "erfunden" not in str(abbruch.value)


# --- Löschen ---


def test_loeschen_erst_nach_dem_abholen(gesendet):
    client, ordner = gesendet
    client.fertig([gute_zeile("X01"), gute_zeile("X02")])
    with pytest.raises(SystemExit):
        llm.loeschen("prompt1", client, ordner)
    assert len(client.dateien) == 2


def test_loeschen_entfernt_alle_drei_dateien(gesendet, capsys):
    client, ordner = gesendet
    client.fertig([gute_zeile("X01")], [FEHLERZEILE])
    llm.abholen("prompt1", client, ordner)
    assert len(client.dateien) == 3
    assert llm.loeschen("prompt1", client, ordner)
    assert client.dateien == {}
    ausgabe = capsys.readouterr().out
    assert "Alles gelöscht." in ausgabe
    assert "(auch von anderen Läufen): 0" in ausgabe
    assert llm.loeschen("prompt1", client, ordner)      # ein zweites Mal schadet nicht


def test_nicht_geloeschte_datei_faellt_auf(gesendet, capsys):
    client, ordner = gesendet
    client.fertig([gute_zeile("X01"), gute_zeile("X02")])
    llm.abholen("prompt1", client, ordner)
    client.loeschen_klappt = False
    assert not llm.loeschen("prompt1", client, ordner)
    ausgabe = capsys.readouterr().out
    assert "NOCH DA" in ausgabe
    assert "Alles gelöscht." not in ausgabe


def test_kein_loeschen_wenn_lokal_etwas_veraendert_ist(gesendet):
    client, ordner = gesendet
    client.fertig([gute_zeile("X01"), gute_zeile("X02")])
    llm.abholen("prompt1", client, ordner)
    (ordner / "prompt1" / "ergebnis.jsonl").write_text("kaputt", encoding="utf-8")
    with pytest.raises(SystemExit):
        llm.loeschen("prompt1", client, ordner)
    assert "datei-aus" in client.dateien


def test_abbruch_beim_senden(tmp_path):
    """Hochladen klappt, Starten nicht: Die Datei lässt sich trotzdem löschen."""
    client = Attrappe()

    def kaputt(**angaben):
        raise ConnectionError

    client.batches.create = kaputt
    with pytest.raises(ConnectionError):
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    with pytest.raises(SystemExit):
        llm.abholen("prompt1", client, tmp_path)
    assert llm.loeschen("prompt1", client, tmp_path)
    assert client.dateien == {}


# --- Kosten, Schlüssel, Codebuch, echtes Paket ---


def test_kosten_mit_zwischenspeicher():
    verbrauch = {"input_tokens": 1_000_000, "output_tokens": 0,
                 "input_tokens_details": {"cached_tokens": 600_000, "cache_write_tokens": 400_000}}
    assert llm.kosten(verbrauch) == pytest.approx(0.6 * 0.05 + 0.4 * 1.25)
    assert llm.kosten(None) == 0


def test_schluessel_lesen(tmp_path):
    datei = tmp_path / "env.txt"
    datei.write_text("ANDERER=1\nOPENAI_API_KEY = 'erfunden-123'\n", encoding="utf-8")
    assert llm.schluessel_lesen(datei) == "erfunden-123"
    datei.write_text("OPENAI_API_KEY=\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        llm.schluessel_lesen(datei)
    with pytest.raises(SystemExit):
        llm.schluessel_lesen(tmp_path / "fehlt")


def test_echtes_paket_kennt_unsere_angaben(tmp_path):
    """Das Paket openai nimmt alle Angaben an und schickt sie so ab. Das Netz ist ersetzt."""
    anfragen = []

    def antworten(anfrage):
        anfragen.append(anfrage)
        if anfrage.url.path.endswith("/files"):
            return httpx2.Response(200, json={"id": "datei-ein", "object": "file", "bytes": 1,
                                              "created_at": 1, "filename": "a", "purpose": "batch",
                                              "status": "processed"})
        return httpx2.Response(200, json={"id": "batch-1", "object": "batch", "status": "validating",
                                          "endpoint": "/v1/responses", "input_file_id": "datei-ein",
                                          "completion_window": "24h", "created_at": 1})

    client = openai.OpenAI(api_key="erfunden", max_retries=0, http_client=httpx2.Client(
        transport=httpx2.MockTransport(antworten)))
    llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert [a.url.path for a in anfragen] == ["/v1/files", "/v1/batches"]
    assert b"expires_after[seconds]" in anfragen[0].read()
    assert json.loads(anfragen[1].read())["output_expires_after"]["seconds"] == 259_200
    assert llm.json_lesen(tmp_path / "prompt1" / "stand.json")["batch"] == "batch-1"
