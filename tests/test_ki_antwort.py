import json

import pytest

from src.ki_antwort import SCHLUESSEL, antwort_einordnen, zeile_lesen
from src.messung import REGELN
from src.rules import NICHT_VORHANDEN, VORHANDEN

# Alle Antworten sind erfunden. Es wird nichts gesendet.


def signale(**anders):
    """Eine gültige Antwort: überall „nicht vorhanden“, außer wo es anders angegeben ist."""
    daten = {name: {"label": NICHT_VORHANDEN, "beleg": ""} for name in SCHLUESSEL.values()}
    return {**daten, **anders}


def koerper(text, art="output_text", status="completed", **mehr):
    feld = "refusal" if art == "refusal" else "text"
    return {"status": status, "model": "test-modell", "output": [
        {"type": "reasoning", "summary": []},
        {"type": "message", "content": [{"type": art, feld: text}]},
    ], **mehr}


def test_gleiche_signale_wie_die_regeln():
    assert list(SCHLUESSEL) == list(REGELN)


def test_gueltige_antwort():
    text = json.dumps(signale(zeitdruck={"label": VORHANDEN, "beleg": "bis heute Abend"}))
    art, grund, ergebnis = antwort_einordnen(koerper(text))
    assert (art, grund) == ("ok", "")
    assert ergebnis["Zeitdruck"] == [VORHANDEN, "bis heute Abend"]
    assert ergebnis["Dateneingabe/Login"] == [NICHT_VORHANDEN, ""]


def test_vorhanden_ohne_beleg_ist_gueltig():
    # Entscheidung vom 28.12.: Das Label zählt, der Beleg gilt als nicht gefunden
    text = json.dumps(signale(gewinn={"label": VORHANDEN, "beleg": ""}))
    art, _, ergebnis = antwort_einordnen(koerper(text))
    assert art == "ok"
    assert ergebnis["Gewinn"] == [VORHANDEN, ""]


ohne_gewinn = signale()
del ohne_gewinn["gewinn"]


@pytest.mark.parametrize("text", [
    "",
    "Die Nachricht ist harmlos.",
    "[]",
    json.dumps(ohne_gewinn),
    json.dumps(signale(wetter={"label": VORHANDEN, "beleg": ""})),
    json.dumps(signale(gewinn={"label": "vielleicht", "beleg": ""})),
    json.dumps(signale(gewinn={"label": ["vorhanden"], "beleg": ""})),
    json.dumps(signale(gewinn={"label": VORHANDEN})),
    json.dumps(signale(gewinn={"label": VORHANDEN, "beleg": None})),
    json.dumps(signale(gewinn=VORHANDEN)),
])
def test_falscher_aufbau_ist_ein_formatfehler(text):
    assert antwort_einordnen(koerper(text)) == ("formatfehler", "aufbau", None)


@pytest.mark.parametrize("antwort, art, grund", [
    (koerper("Das geht nicht.", "refusal"), "verweigerung", "refusal"),
    (koerper("{", status="incomplete", incomplete_details={"reason": "content_filter"}),
     "verweigerung", "content_filter"),
    (koerper("{", status="incomplete", incomplete_details={"reason": "max_output_tokens"}),
     "formatfehler", "max_output_tokens"),
    (koerper("", status="failed", error={"code": "server_error"}), "ausfall", "server_error"),
    ({}, "ausfall", "unbekannt"),
])
def test_keine_brauchbare_antwort(antwort, art, grund):
    assert antwort_einordnen(antwort) == (art, grund, None)


@pytest.mark.parametrize("daten, grund", [
    ({"response": None, "error": {"code": "batch_expired", "message": "zu spät"}}, "batch_expired"),
    ({"response": {"status_code": 500, "body": {"error": {"code": "server_error"}}}, "error": None},
     "server_error"),
    # Ein ganzer Satz statt eines Codes könnte Text der Nachricht enthalten
    ({"response": None, "error": {"code": "Fehler bei: Hallo Mia"}}, "unbekannt"),
])
def test_fehlerzeile_ist_ein_ausfall(daten, grund):
    kennung, eintrag = zeile_lesen(json.dumps({"custom_id": "X01", **daten}))
    assert kennung == "X01"
    assert (eintrag["art"], eintrag["grund"], eintrag["signale"]) == ("ausfall", grund, None)
