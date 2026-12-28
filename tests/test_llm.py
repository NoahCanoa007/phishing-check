"""Tests ohne Internet: Statt OpenAI antwortet eine Attrappe. Alle Texte sind erfunden."""
import json
from types import SimpleNamespace

import httpx2
import openai
import pytest

from src import llm, prompt
from src.ki_antwort import SCHLUESSEL
from src.rules import NICHT_VORHANDEN

NACHRICHTEN = {
    "X01": ("Kursliste", "Hallo [NAME], die Kursliste hängt in der Bücherei."),
    "X02": ("Chorprobe", "Hallo [NAME], die Notenhefte liegen in der Aula."),
    "X03": ("Turnier", "Hallo [NAME], das Turnier beginnt um zehn Uhr."),
}


def gute_zeile(kennung):
    text = json.dumps({n: {"label": NICHT_VORHANDEN, "beleg": ""} for n in SCHLUESSEL.values()})
    return {"custom_id": kennung, "error": None, "response": {"status_code": 200, "body": {
        "status": "completed", "model": "gpt-6.2-sol",
        "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}],
        "usage": {"input_tokens": 10_000, "output_tokens": 1_000,
                  "input_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 0}}}}}


FEHLERZEILE = {"custom_id": "X02", "response": None, "error": {"code": "batch_expired"}}


class Attrappe:
    """Spielt OpenAI: merkt sich Dateien und den Batch, sendet nichts."""

    def __init__(self):
        self.dateien = {}               # {Datei-ID: Inhalt}
        self.batch = None
        self.loeschen_klappt = True
        self.aufrufe = []
        self.files = SimpleNamespace(create=self.hochladen, content=self.herunterladen,
                                     delete=self.entfernen, retrieve=self.nachsehen,
                                     list=lambda: list(self.dateien))
        self.batches = SimpleNamespace(create=self.starten, retrieve=lambda batch_id: self.batch,
                                       list=lambda limit: [self.batch] if self.batch else [])

    def hochladen(self, file, purpose, expires_after):
        self.aufrufe.append(("hochladen", purpose, expires_after))
        self.dateien["datei-ein"] = file.read()
        return SimpleNamespace(id="datei-ein")

    def starten(self, **angaben):
        self.aufrufe.append(("starten", angaben))
        self.batch = SimpleNamespace(id="batch-1", status="in_progress", errors=None,
                                     input_file_id=angaben["input_file_id"],
                                     output_file_id=None, error_file_id=None)
        return self.batch

    def fertig(self, gut, fehler=(), status="completed"):
        self.batch.status = status
        for name, zeilen in (("aus", gut), ("fehler", fehler)):
            if zeilen:
                self.dateien["datei-" + name] = "\n".join(map(json.dumps, zeilen)).encode()
        self.batch.output_file_id = "datei-aus" if gut else None
        self.batch.error_file_id = "datei-fehler" if fehler else None

    def herunterladen(self, datei_id):
        return SimpleNamespace(read=lambda: self.dateien[datei_id])

    def nachsehen(self, datei_id):
        if datei_id not in self.dateien:
            anfrage = httpx2.Request("GET", "https://beispiel.invalid")
            raise openai.NotFoundError("weg", response=httpx2.Response(404, request=anfrage), body=None)

    def entfernen(self, datei_id):
        self.nachsehen(datei_id)
        if self.loeschen_klappt:
            del self.dateien[datei_id]


@pytest.fixture(autouse=True)
def erfundene_einstellungen(monkeypatch):
    monkeypatch.setattr(llm, "DENKAUFWAND", "medium")
    monkeypatch.setattr(prompt, "JSON_FORMAT", {"type": "object"})
    monkeypatch.setattr(prompt, "prompt_bauen", lambda betreff, text: f"{betreff} | {text}")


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
    koerper = json.loads(client.dateien["datei-ein"].decode().splitlines()[0])["body"]
    assert koerper["model"] == "gpt-6.2-sol"
    assert koerper["store"] is False
    assert koerper["text"]["format"]["strict"] is True
    assert "X01" not in json.dumps(koerper)             # das Modell sieht die Kennung nicht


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
    llm.kosten_merken(tmp_path, "frueher", 19.95)
    client = Attrappe()
    with pytest.raises(SystemExit):
        llm.senden("prompt1", client, NACHRICHTEN, ["X01"], tmp_path, frage=lambda _: "senden")
    assert client.aufrufe == []


@pytest.mark.parametrize("wo, name, wert", [
    (llm, "DENKAUFWAND", None),
    (prompt, "JSON_FORMAT", None),
])
def test_fehlende_entscheidung_stoppt(monkeypatch, wo, name, wert):
    monkeypatch.setattr(wo, name, wert)
    with pytest.raises(SystemExit):
        llm.koerper_bauen("Probe", "Hallo Mia")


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


def test_codebuch_enthaelt_nur_die_sechs_signale():
    codebuch = prompt.codebuch_lesen()
    assert codebuch.startswith("## Allgemeine Regeln")
    assert "### 1. Zeitdruck" in codebuch
    assert "### 6. Rechtschreib" in codebuch
    assert "### 7." not in codebuch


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
