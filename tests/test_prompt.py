import json
import re
from pathlib import Path

import pytest

from src import prompt
from src.attrappe import koerper
from src.ki_antwort import SCHLUESSEL, signale_lesen

# Die Nachricht ist erfunden.
BETREFF, TEXT = "Kursliste", "Hallo [NAME], die Liste hängt in der Aula."


def test_das_wort_phishing_kommt_nicht_vor():
    """Auch nicht im JSON-Format. Geprüft wird die ganze Anfrage, für jede fertige Fassung."""
    for fassung, anweisungen in prompt.ANWEISUNGEN.items():
        if anweisungen is not None:
            anfrage = json.dumps(prompt.koerper_bauen(BETREFF, TEXT, fassung), ensure_ascii=False)
            assert "phishing" not in anfrage.lower()


def test_reihenfolge_und_trennung():
    ganz = prompt.prompt_bauen(BETREFF, TEXT, "prompt1")
    teile = ["ANWEISUNGEN\n\n1. Untersuche", "5. Falls die Nachricht", "CODEBUCH\n\n",
             "### 1. Zeitdruck", "### 6. Rechtschreib", "NACHRICHT\n\n",
             f"<betreff>\n{BETREFF}\n</betreff>", f"<nachrichtentext>\n{TEXT}\n</nachrichtentext>"]
    stellen = [ganz.index(teil) for teil in teile]
    assert stellen == sorted(stellen)
    assert ganz.endswith("</nachrichtentext>")


def test_signale_stehen_vollstaendig_und_woertlich_im_prompt():
    codebuch = Path("WARNSIGNALE.md").read_text(encoding="utf-8")
    abschnitt = codebuch.split("### 1. Zeitdruck")[1].split("## Getrennte Prüfpunkte")[0]
    assert abschnitt.strip() in prompt.codebuch_lesen()
    assert re.findall(r"^### (\d)", prompt.codebuch_lesen(), re.MULTILINE) == list("123456")


def test_nur_die_gewollten_allgemeinen_hinweise():
    hinweise = prompt.codebuch_lesen().split("### 1. Zeitdruck")[0]
    assert re.findall(r"^- \*\*(.+?):\*\*", hinweise, re.MULTILINE) == [
        "Webadressen", "Fehlender Betreff", "Marker aus der Bearbeitung"]
    for weg in ("Verbraucherzentrale", "Abtippen:", "selbst geschrieben"):
        assert weg not in hinweise


def test_fehlender_hinweis_im_codebuch_faellt_auf(tmp_path):
    datei = tmp_path / "codebuch.md"
    datei.write_text("### 1. Zeitdruck\n## Getrennte Prüfpunkte\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        prompt.codebuch_lesen(datei)


def test_fassung_die_es_nicht_gibt(monkeypatch):
    monkeypatch.setitem(prompt.ANWEISUNGEN, "prompt2", None)
    with pytest.raises(SystemExit):
        prompt.prompt_bauen(BETREFF, TEXT, "prompt2")


def test_json_format_passt_zum_einlesen():
    schema = prompt.JSON_FORMAT
    assert list(schema["properties"]) == schema["required"] == list(SCHLUESSEL.values())
    antwort = json.loads(koerper()["output"][0]["content"][0]["text"])
    assert signale_lesen(json.dumps(antwort)) is not None
    for name, felder in schema["properties"].items():
        assert set(felder["properties"]) == set(felder["required"]) == set(antwort[name])
        assert felder["properties"]["label"]["enum"] == [
            "vorhanden", "nicht vorhanden", "nicht beurteilbar"]
        assert felder["additionalProperties"] is schema["additionalProperties"] is False
