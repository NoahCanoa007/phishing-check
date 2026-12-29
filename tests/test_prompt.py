import json
import re
from pathlib import Path

import pytest

from src import prompt
from src.attrappe import koerper
from src.ki_antwort import SCHLUESSEL, signale_lesen

# Die Nachricht ist erfunden.
BETREFF, TEXT = "Kursliste", "Hallo [NAME], die Liste hängt in der Aula."

# Die einzigen erlaubten Unterschiede zum Codebuch: (Text im Codebuch, Text im Prompt).
# Absichtlich noch einmal ausgeschrieben und nicht aus src/prompt.py übernommen. So fällt
# jede Änderung an der Liste dort auf.
ERLAUBT = [
    ("Ist der Betreff im Screenshot nicht abgebildet, steht",
     "Ist der Betreff nicht abgebildet, steht"),
    ("Veröffentlichungsdatum des Radar-Beitrags wird", "Veröffentlichungsdatum der Nachricht wird"),
    ("- Auch legitime Mails können eine Drohung enthalten: „Bitte zahlen Sie bis 15.01.",
     "- Auch „Bitte zahlen Sie bis 15.01."),
    ("- Auch legitime Mails können dieses Signal enthalten, z. B. echte Sicherheitshinweise mit "
     "einer bedingten Aufforderung zum Passwortwechsel.\n",
     "- Auch Sicherheitshinweise mit einer bedingten Aufforderung zum Passwortwechsel können "
     "dieses Signal enthalten.\n"),
    ("(ein Fehler reicht, auch in einer echten Mail):", "(ein Fehler reicht):"),
    ("Einzelne vom Stempel verdeckte Wörter (", "Einzelne verdeckte Wörter ("),
]
# \b steht für eine Wortgrenze: „echte“ fällt auf, „Rechtschreibung“ nicht. Bei „legitim“
# darf kein „ation“ folgen, denn „Legitimationsdaten“ gehört zur Definition von Signal 3.
HINWEISE = (r"phishing|radar|verbraucherzentrale|screenshot|stempel|betrug|betrüg|spam"
            r"|gefälscht|seriös|harmlos|\bechte?[nmrs]?\b|legitim(?!ation)")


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


def test_keine_hinweise_auf_phishing_oder_herkunft():
    """Geprüft wird die ganze Anfrage, also auch die Anweisungen und das JSON-Format."""
    for fassung, anweisungen in prompt.ANWEISUNGEN.items():
        if anweisungen is not None:
            anfrage = json.dumps(prompt.koerper_bauen(BETREFF, TEXT, fassung), ensure_ascii=False)
            assert re.findall(HINWEISE, anfrage, re.IGNORECASE) == []


def test_die_suche_findet_solche_hinweise():
    """Gegenprobe: Im unveränderten Codebuch schlägt dieselbe Suche an."""
    for vorher, nachher in ERLAUBT:
        assert re.search(HINWEISE, vorher, re.IGNORECASE)
        assert not re.search(HINWEISE, nachher, re.IGNORECASE)
    assert not re.search(HINWEISE, "Rechtschreibung, Legitimationsdaten", re.IGNORECASE)


def test_rest_steht_vollstaendig_und_woertlich_im_prompt():
    """Macht man die erlaubten Änderungen rückgängig, kommt genau das Codebuch heraus."""
    codebuch = Path("WARNSIGNALE.md").read_text(encoding="utf-8")
    hinweise = [zeile for zeile in codebuch.splitlines() if zeile.startswith(
        ("- **Webadressen:**", "- **Fehlender Betreff:**", "- **Marker aus der Bearbeitung:**"))]
    signale = "### 1. Zeitdruck" + codebuch.split("### 1. Zeitdruck")[1].split(
        "## Getrennte Prüfpunkte")[0]
    im_prompt = prompt.codebuch_lesen()
    for vorher, nachher in ERLAUBT:
        assert im_prompt.count(nachher) == 1
        im_prompt = im_prompt.replace(nachher, vorher)
    assert im_prompt == "\n".join(hinweise) + "\n\n" + signale.strip()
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


def test_geaenderte_stelle_im_codebuch_faellt_auf(tmp_path):
    """Steht eine Stelle aus der Liste nicht mehr im Codebuch, bricht das Programm ab."""
    codebuch = Path("WARNSIGNALE.md").read_text(encoding="utf-8")
    datei = tmp_path / "codebuch.md"
    datei.write_text(codebuch.replace("Radar-Beitrags", "Radar-Eintrags"), encoding="utf-8")
    with pytest.raises(SystemExit, match="Radar-Beitrags"):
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
