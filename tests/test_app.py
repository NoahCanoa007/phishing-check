"""Tests für die Web-App. Alle Mails, Namen und Adressen sind frei erfunden."""
import html
import io
import re
from pathlib import Path

import pytest

from app import server
from src import mail_pruefen
from src.eml_reader import MAX_BYTES

ORDNER = Path("data/eml_beispiele")


@pytest.fixture
def browser():
    """Ein nachgemachter Browser von Flask, ganz ohne Netzwerk"""
    return server.app.test_client()


def text_schicken(browser, **felder):
    return browser.post("/text", data=felder, base_url="http://127.0.0.1:5000")


def datei_schicken(browser, inhalt, dateiname="mail.eml", **felder):
    return browser.post("/datei", data={"datei": (io.BytesIO(inhalt), dateiname), **felder},
                        base_url="http://127.0.0.1:5000")


def holen(browser, pfad):
    return browser.get(pfad, base_url="http://127.0.0.1:5000")


def zeilen(antwort):
    """Ausgabe: alle Tabellenzeilen als Listen, z. B. ["Zeitdruck", "Auffällig: vorhanden", "sofort"]"""
    gefunden = []
    for zeile in re.findall(r"<tr>(.*?)</tr>", antwort.text, re.DOTALL):
        felder = re.findall(r"<td>(.*?)</td>", zeile, re.DOTALL)
        gefunden.append([html.unescape(re.sub(r"<[^>]+>", "", feld)) for feld in felder])
    return gefunden


def markierungen(antwort):
    return [html.unescape(stueck) for stueck in re.findall(r"<mark>(.*?)</mark>", antwort.text, re.DOTALL)]


# --- Startseite ---

def test_startseite(browser):
    seite = holen(browser, "/")
    assert seite.status_code == 200
    # Mein Text, wörtlich
    assert ("Diese App erkennt mögliche Warnsignale für Phishing und zeigt dir, welche Stellen in "
            "einer E-Mail auffällig sind und warum. Auch wenn keine Warnsignale erkannt werden, kann "
            "eine E-Mail trotzdem gefährlich sein.") in seite.text
    assert [f"/beispiel/{nummer}" in seite.text for nummer in (1, 2, 3, 4)] == [True] * 4
    assert "im Mittel besser" in seite.text
    assert "Diese App benutzt nur die Regeln" in seite.text


def test_tabelle_passt_zur_gespeicherten_auswertung(browser):
    """Die erste Zeile mit dem mittleren F1-Wert gehört zu den 40 echten Nachrichten."""
    auswertung = Path("results/testmenge.md").read_text(encoding="utf-8")
    regeln, modell = re.search(r"\| \*\*F1\*\* \| \*\*(.+?)\*\* \| \*\*(.+?)\*\*", auswertung).groups()
    tabelle = zeilen(holen(browser, "/"))
    assert ["Regeln", regeln] in tabelle
    assert ["Sprachmodell", modell] in tabelle


# --- Beispiel-Mails, die Erwartungen stehen in data/eml_beispiele/vorlage.txt ---

ERWARTET = {
    1: ["nicht vorhanden"] * 6 + ["echt", "harmlos", "harmlos"],
    2: ["Auffällig: vorhanden", "Auffällig: vorhanden", "nicht vorhanden", "Auffällig: vorhanden",
        "nicht vorhanden", "nicht vorhanden", "Auffällig: lookalike", "Auffällig: verdächtig",
        "harmlos", "Auffällig: gefährlich"],
    3: ["nicht vorhanden"] * 4 + ["Auffällig: vorhanden", "nicht vorhanden", "nicht beurteilbar",
                                  "nicht beurteilbar"],
}
MARKIERT = {1: [], 2: ["Guten Tag", "noch heute", "verfällt dein Kursplatz"],
            3: ["kannst du ein Fahrrad gewinnen"]}


@pytest.mark.parametrize("nummer", [1, 2, 3])
def test_beispiel_mail(browser, nummer):
    seite = holen(browser, f"/beispiel/{nummer}")
    assert seite.status_code == 200
    assert [zeile[1] for zeile in zeilen(seite) if zeile] == ERWARTET[nummer]
    assert markierungen(seite) == MARKIERT[nummer]


@pytest.mark.parametrize("nummer", [1, 2, 3])
def test_hochladen_zeigt_dasselbe_wie_der_knopf(browser, nummer):
    inhalt = (ORDNER / f"mail{nummer}.eml").read_bytes()
    hochgeladen = datei_schicken(browser, inhalt, name=server.BEISPIELE[nummer][1])
    assert hochgeladen.text == holen(browser, f"/beispiel/{nummer}").text


def test_mail_4_fuehrt_zur_fehlerseite(browser):
    for seite in (holen(browser, "/beispiel/4"),
                  datei_schicken(browser, (ORDNER / "mail4.eml").read_bytes())):
        assert seite.status_code == 400
        assert "Der Aufbau der E-Mail ist beschädigt." in seite.text
        assert "Das sagt nichts darüber aus, ob die Nachricht harmlos ist." in seite.text


# --- Formular ---

def test_formular_mit_absender(browser):
    seite = text_schicken(browser, betreff="Probe", name="Mira", absender="chor@blender.test",
                          text="Hallo Mira,\r\n\r\nschau auf https://blender.test/plan.")
    assert ["chor@blender.test", "Auffällig: lookalike",
            "gleicher Name, andere Endung, Vorbild blender.org"] in zeilen(seite)
    assert "Hallo [NAME],\n\nschau auf [LINK]." in seite.text
    assert "https://blender.test/plan → https://blender.test/plan" in [z[0] for z in zeilen(seite) if z]
    assert "<h2>Anhänge" not in seite.text


def test_formular_ohne_absender_und_name(browser):
    seite = text_schicken(browser, text="Hallo Mira, die Probe ist am Montag.")
    assert seite.status_code == 200
    assert ["[ohne Adresse]", "nicht beurteilbar", "keine Absenderadresse"] in zeilen(seite)
    assert ["Unpersönliche Anrede", "nicht beurteilbar",
            "kein Name des Empfängers angegeben"] in zeilen(seite)
    assert "[nicht sichtbar]" in seite.text                 # kein Betreff angegeben


def test_nicht_beurteilbar_sieht_anders_aus_als_harmlos(browser):
    assert server.art("nicht beurteilbar") == "offen"
    assert {server.art(urteil) for urteil in ("harmlos", "echt", "nicht vorhanden")} == {"neutral"}
    seite = text_schicken(browser, text="Hallo Mira, die Probe ist am Montag.")
    assert '<span class="offen">nicht beurteilbar</span>' in seite.text


@pytest.mark.parametrize("felder, meldung", [
    ({}, "Bitte füge einen Nachrichtentext ein."),
    ({"text": " \r\n\t "}, "Bitte füge einen Nachrichtentext ein."),
    ({"text": "Probe", "absender": "Chor <chor@musikhaus.example>"}, "eine einzelne Mailadresse"),
    ({"text": "Probe", "absender": "musikhaus.example"}, "eine einzelne Mailadresse"),
    ({"text": "Noten " * 3334}, "Die Eingabe ist zu lang."),                # 20.004 Zeichen
    ({"text": "Probe", "betreff": "a" * 301}, "Die Eingabe ist zu lang."),
    ({"text": "Probe", "name": "a" * 301}, "Die Eingabe ist zu lang."),
    ({"text": "https://a.test " * 301}, "Die Eingabe ist zu lang."),        # 301 Links
])
def test_falsche_eingabe(browser, felder, meldung):
    seite = text_schicken(browser, **felder)
    assert seite.status_code == 400
    assert meldung in seite.text


def test_laengster_erlaubter_text(browser):
    assert text_schicken(browser, text=("Noten " * 3334)[:19_999] + "x").status_code == 200


def test_riesiger_text(browser):
    seite = text_schicken(browser, text="Noten " * 2_000_000)     # 12 MB, Flask bricht vorher ab
    assert seite.status_code == 413
    assert "zu groß" in seite.text


# --- Falsche Dateien ---

@pytest.mark.parametrize("inhalt, dateiname, meldung", [
    (b"Hallo: Welt\n\nProbe", "notizen.txt", "mit der Endung .eml"),
    (b"", "", "mit der Endung .eml"),                                   # nichts ausgewählt
    (b"", "leer.eml", "Das ist keine E-Mail-Datei."),
    (b"\x89PNG\r\n\x1a\n\x00\x00", "bild.eml", "Das ist keine E-Mail-Datei."),
    (b"From: a@musikhaus.example\n\n" + b"Noten " * 4000, "lang.eml", "Die Eingabe ist zu lang."),
])
def test_falsche_datei(browser, inhalt, dateiname, meldung):
    seite = datei_schicken(browser, inhalt, dateiname)
    assert seite.status_code == 400
    assert meldung in seite.text


def test_zu_grosse_datei(browser):
    assert datei_schicken(browser, b"a" * (MAX_BYTES + 20_000)).status_code == 413


def test_mail_ohne_text_sieht_nicht_harmlos_aus(browser):
    seite = datei_schicken(browser, b"From: a@musikhaus.example\nSubject: Plan\n\n")
    assert "In dieser E-Mail wurde kein Text gefunden." in seite.text


# --- Fremder Text bleibt Text ---

BOESE = '<script>alert(1)</script><img src="https://kasse.test/x.png" onerror=alert(2)>'


def test_html_im_formular_erscheint_nur_als_text(browser):
    seite = text_schicken(browser, betreff=BOESE, text=BOESE + " https://kasse.test/<b>", name="<i>")
    assert seite.status_code == 200
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in seite.text
    for verboten in ("<script", "<img", "<b>", "<i>"):
        assert verboten not in seite.text


def test_html_in_einer_markierung_erscheint_nur_als_text(browser, monkeypatch):
    """Der Beleg selbst enthält hier HTML. Die Regel dafür ist nur für diesen Test ausgetauscht."""
    def regel_mit_html(betreff, text):
        return "vorhanden", "<b>sofort</b>"
    monkeypatch.setitem(mail_pruefen.TEXTREGELN, "Zeitdruck", regel_mit_html)
    seite = text_schicken(browser, text="Bitte <b>sofort</b> kommen")
    assert "Bitte <mark>&lt;b&gt;sofort&lt;/b&gt;</mark> kommen" in seite.text
    assert "<b>" not in seite.text


def test_html_in_linktext_ziel_und_dateiname(browser):
    mail = (b'From: a@musikhaus.example\nSubject: =?utf-8?q?=3Cscript=3E?=\n'
            b'Content-Type: multipart/mixed; boundary="x"\n\n'
            b'--x\nContent-Type: text/html\n\n<a href="javascript:alert(1)">&lt;script&gt;</a>\n'
            b'--x\nContent-Type: image/png\n'
            b'Content-Disposition: attachment; filename="<script>.png"\n\n\n--x--\n')
    seite = datei_schicken(browser, mail)
    assert seite.status_code == 200
    assert "<script" not in seite.text
    assert seite.text.count("&lt;script&gt;") == 4          # Betreff, Text, Link und Dateiname


def test_links_sind_nie_anklickbar(browser):
    """Auf allen Seiten gibt es nur die eigenen Links der App, und nichts wird von außen geladen."""
    for pfad in ("/", "/beispiel/1", "/beispiel/2", "/beispiel/3", "/beispiel/4"):
        text = holen(browser, pfad).text
        for ziel in re.findall(r'(?:href|src|action)="([^"]*)"', text):
            assert re.fullmatch(r"/(beispiel/[1-4]|text|datei|static/stil\.css)?", ziel)
    assert "url(" not in Path("app/static/stil.css").read_text(encoding="utf-8")


def test_steuerzeichen_werden_sichtbar(browser):
    # \u202e dreht die Schreibrichtung um: „Plan\u202efdp.exe“ sähe aus wie „Planexe.pdf“
    seite = text_schicken(browser, text="Siehe Plan\u202efdp.exe")
    assert "\u202e" not in seite.text
    assert r"Plan\u202efdp.exe" in seite.text


# --- Markieren ---

@pytest.mark.parametrize("feld, belege, erwartet", [
    ("Antworte sofort", ["sofort"], [["Antworte ", False], ["sofort", True]]),
    ("sofortige Antwort sofort", ["sofort"], [["sofortige Antwort ", False], ["sofort", True]]),
    ("a b c d", ["a b c", "b c d"], [["a b c d", True]]),               # überschneiden sich
    ("Was (neu) ist?", ["(neu)"], [["Was ", False], ["(neu)", True], [" ist?", False]]),
    ("Probe", ["Chor"], [["Probe", False]]),
    ("", ["Chor"], []),
])
def test_markieren(feld, belege, erwartet):
    assert server.markieren(feld, belege) == erwartet


def test_markiert_wird_zuerst_der_betreff_aber_nie_die_anrede(browser):
    seite = text_schicken(browser, betreff="Guten Tag, antworte noch heute", name="Mira",
                          text="Guten Tag,\n\nbitte antworte noch heute.")
    assert markierungen(seite) == ["noch heute", "Guten Tag"]


# --- Sicherheit ---

def test_grosse_dateien_bleiben_im_arbeitsspeicher(browser, monkeypatch):
    """Flask würde hier SpooledTemporaryFile benutzen, das große Dateien auf die Festplatte schreibt."""
    def verboten(*args, **kwargs):
        raise AssertionError("Datei auf der Festplatte")
    monkeypatch.setattr("werkzeug.formparser.SpooledTemporaryFile", verboten)
    grosse_mail = (ORDNER / "mail1.eml").read_bytes() + b"\n" * 2_000_000
    assert datei_schicken(browser, grosse_mail).status_code == 200


def test_andere_adresse_wird_abgelehnt(browser):
    assert browser.get("/", base_url="http://musikhaus.example").status_code == 400


def test_anweisungen_an_den_browser(browser):
    for pfad in ("/", "/beispiel/2", "/gibt-es-nicht"):
        kopf = holen(browser, pfad).headers
        assert kopf["Content-Security-Policy"].startswith("default-src 'none'; style-src 'self';")
        assert kopf["Cache-Control"] == "no-store"


@pytest.mark.parametrize("pfad", ["/gibt-es-nicht", "/text", "/beispiel/5"])
def test_unbekannte_seite(browser, pfad):
    seite = holen(browser, pfad)
    assert seite.status_code in (400, 404, 405)
    assert "Das konnte nicht geprüft werden" in seite.text


def test_programmfehler_verraet_keinen_text(browser, monkeypatch, capsys, caplog):
    def kaputt(*args):
        raise RuntimeError("geheimer Mailtext")
    monkeypatch.setattr(server, "pruefe_mail", kaputt)
    seite = text_schicken(browser, text="Probe")
    assert seite.status_code == 500
    assert "ein Fehler im Programm" in seite.text
    ausgabe = capsys.readouterr()
    assert "geheimer" not in seite.text + ausgabe.out + ausgabe.err + caplog.text
    assert "RuntimeError" in ausgabe.out


def test_debug_ist_aus():
    assert server.app.debug is False
    quelltext = Path("app/server.py").read_text(encoding="utf-8")
    assert "app.run(host=ADRESSE, port=PORT, debug=False, load_dotenv=False)" in quelltext
    assert server.ADRESSE == "127.0.0.1"
