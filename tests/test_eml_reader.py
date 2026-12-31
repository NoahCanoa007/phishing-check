"""Alle Mails sind frei erfunden."""
import socket

import pytest

from src import eml_reader
from src.eml_reader import Abgelehnt, eml_lesen, eml_sicher_lesen, html_zerlegen

KOPF = "From: Chor <chor@musikhaus.example>\nSubject: Probe\nMIME-Version: 1.0\n"


def mail(rest, kopf=KOPF):
    return (kopf + rest).encode("utf-8")


def schlicht(text):
    return mail(f'Content-Type: text/plain; charset="utf-8"\n\n{text}')


def html(text):
    return mail(f'Content-Type: text/html; charset="utf-8"\n\n{text}')


def huelle(*teile, art="mixed"):
    """Baut eine Mail aus mehreren Teilen."""
    mitte = "".join(f"--x\n{teil}\n" for teil in teile)
    return mail(f'Content-Type: multipart/{art}; boundary="x"\n\n{mitte}--x--\n')


SCHLICHT = "Content-Type: text/plain; charset=utf-8\n\nSchlichter Text"
HTML = 'Content-Type: text/html; charset=utf-8\n\n<p>HTML-Text <a href="https://kasse.test">Kasse</a></p>'


def anhang(name, inhalt="Das ist ein Test"):
    return f'Content-Type: application/pdf\nContent-Disposition: attachment; filename="{name}"\n\n{inhalt}'


def test_schlichte_mail():
    assert eml_lesen(schlicht("Hallo Chor,\n\nbis Montag.")) == {
        "absender": "chor@musikhaus.example", "betreff": "Probe",
        "text": "Hallo Chor,\n\nbis Montag.", "textart": "schlicht", "links": [], "anhaenge": []}


def test_umlaute_in_betreff_und_text():
    kopf = "From: a@chor.test\nSubject: =?utf-8?q?Fr=C3=BChlingsfest?=\n"
    text = 'Content-Type: text/plain; charset="iso-8859-1"\nContent-Transfer-Encoding: quoted-printable\n\nGr=FC=DFe'
    gelesen = eml_lesen(mail(text, kopf))
    assert (gelesen["betreff"], gelesen["text"]) == ("Frühlingsfest", "Grüße")


@pytest.mark.parametrize("teile", [(SCHLICHT, HTML), (HTML, SCHLICHT)])
def test_html_hat_vorrang(teile):                               # 1B
    gelesen = eml_lesen(huelle(*teile, art="alternative"))
    assert (gelesen["text"], gelesen["textart"]) == ("HTML-Text Kasse", "HTML")
    assert gelesen["links"] == [("Kasse", "https://kasse.test")]


def test_html_ohne_text_nimmt_den_schlichten():
    leer = 'Content-Type: text/html\n\n<img src="https://kasse.test/a.png">'
    gelesen = eml_lesen(huelle(SCHLICHT, leer, art="alternative"))
    assert (gelesen["text"], gelesen["textart"]) == ("Schlichter Text", "schlicht")


def test_adressen_im_schlichten_text():                         # 3B
    gelesen = eml_lesen(schlicht("Siehe https://kasse.test/a, (HTTP://chor.test) und www.chor.test."))
    assert gelesen["links"] == [("https://kasse.test/a", "https://kasse.test/a"),
                                ("HTTP://chor.test", "HTTP://chor.test")]


def test_adressen_im_html_text_sind_keine_links():              # 3B gilt nur ohne HTML
    assert eml_lesen(html("<p>Siehe https://kasse.test</p>"))["links"] == []


@pytest.mark.parametrize("quelle, text", [
    ("<p>Hallo,</p><p>bis<br>Montag.</p>", "Hallo,\n\nbis\nMontag."),
    ("<div>Eins</div>\n<div>Zwei</div>", "Eins\nZwei"),
    ("<div>Eins</div><div><br></div><div>Zwei</div>", "Eins\n\nZwei"),
    ("<p>Eins</p>\n\n<p>Zwei</p>", "Eins\n\nZwei"),
    ("<table><tr><td>A</td><td>B</td></tr></table>", "A B"),
    ("Chor\n   und&nbsp;Orchester &amp; mehr", "Chor und Orchester & mehr"),
    ("<title>Titel</title><style>p {}</style><script>alert('x')</script>Text", "Text"),
    ("<!-- Kommentar --><![CDATA[x]]>Text", "Text"),
    ("<p>offen <b>fett", "offen fett"),
])
def test_text_aus_html(quelle, text):
    assert html_zerlegen(quelle)[0] == text


@pytest.mark.parametrize("quelle, links", [
    ('<a href=" https://kasse.test ">Zur <b>Kasse</b></a>', [("Zur Kasse", "https://kasse.test")]),
    ('<a href="https://kasse.test"><img src="https://chor.test/a.png"></a>', [("", "https://kasse.test")]),
    ('<a name="oben">oben</a><a href="">leer</a>', []),
    ('<a href="https://a.test">A<a href="https://b.test">B', [("A", "https://a.test"), ("B", "https://b.test")]),
    ('<a href="mailto:chor@chor.test">Mail</a>', [("Mail", "mailto:chor@chor.test")]),
])
def test_links_aus_html(quelle, links):
    assert html_zerlegen(quelle)[1] == links


def test_grenze_versteckter_text_wird_mitgelesen():
    # Bekannte Grenze: Das Programm erkennt nicht, dass man diesen Text nicht sieht
    assert "unsichtbar" in html_zerlegen('<p style="color:white">unsichtbar</p>')[0]


def test_nur_die_namen_der_anhaenge(monkeypatch):
    gelesen_wurde = []
    echt = eml_reader.teil_lesen
    monkeypatch.setattr(eml_reader, "teil_lesen", lambda teil: gelesen_wurde.append(teil) or echt(teil))
    bild = 'Content-Type: image/png; name="Logo.png"\nContent-Disposition: inline\n\nx'
    weitergeleitet = "Content-Type: message/rfc822\n\nSubject: Innen\n\nInnerer Text"
    textdatei = 'Content-Type: text/plain\nContent-Disposition: attachment; filename="Notiz.txt"\n\ngeheim'
    gelesen = eml_lesen(huelle(SCHLICHT, anhang("Plan.pdf   .exe"), bild, weitergeleitet, textdatei))
    assert gelesen["anhaenge"] == ["Plan.pdf   .exe", "Logo.png", "[ohne Namen]", "Notiz.txt"]
    assert gelesen["text"] == "Schlichter Text"
    assert len(gelesen_wurde) == 1                              # nur der Nachrichtentext


@pytest.mark.parametrize("von, erwartet", [
    ('"service@berlin.de" <chor@kasse.test>', "chor@kasse.test"),   # der Anzeigename zählt nicht
    ("Chor ohne Adresse", ""),
    ("berlin.de", ""),
    (None, ""),
])
def test_absender(von, erwartet):
    kopf = "Subject: Probe\n" + (f"From: {von}\n" if von else "")
    assert eml_lesen(mail("\nText", kopf))["absender"] == erwartet


def test_nichts_aus_dem_internet(monkeypatch):
    def gesperrt(*_args, **_kwargs):
        raise AssertionError("Verbindung ins Internet versucht")
    monkeypatch.setattr(socket, "socket", gesperrt)
    monkeypatch.setattr(socket, "getaddrinfo", gesperrt)
    eml_lesen(html('<img src="https://chor.test/a.png"><link href="https://chor.test/a.css">'
                   '<script src="https://chor.test/a.js"></script><a href="https://kasse.test">x</a>'))


@pytest.mark.parametrize("rohdaten, meldung", [
    (b"", "keine E-Mail"),
    (b"\x89PNG\r\n\x1a\n\x00\x00", "keine E-Mail"),
    (mail('Content-Type: multipart/mixed; boundary="x"\n\nohne Teile'), "beschädigt"),
    (mail(f'Content-Type: multipart/mixed; boundary="x"\n\n--x\n{SCHLICHT}'), "beschädigt"),
    (mail("Content-Type: multipart/mixed\n\n--x\nText"), "beschädigt"),
])
def test_kaputte_dateien(rohdaten, meldung):
    with pytest.raises(Abgelehnt, match=meldung) as grund:
        eml_lesen(rohdaten)
    assert "Schlichter" not in str(grund.value)                 # kein Mailtext in der Meldung


def test_grenzen(monkeypatch):
    monkeypatch.setattr(eml_reader, "MAX_TEILE", 2)
    with pytest.raises(Abgelehnt, match="zu viele Teile"):
        eml_lesen(huelle(SCHLICHT, SCHLICHT))
    monkeypatch.setattr(eml_reader, "MAX_HTML", 5)
    with pytest.raises(Abgelehnt, match="HTML-Teil"):
        eml_lesen(html("<p>zu lang</p>"))
    monkeypatch.setattr(eml_reader, "MAX_BYTES", 5)
    for lesen in (eml_lesen, eml_sicher_lesen):
        with pytest.raises(Abgelehnt, match="zu groß"):
            lesen(schlicht("Text"))


def test_unerwarteter_fehler_verraet_nichts(monkeypatch):
    def absturz(_rohdaten):
        raise RuntimeError("geheimer Mailtext")
    monkeypatch.setattr(eml_reader, "mail_zerlegen", absturz)
    with pytest.raises(Abgelehnt) as grund:
        eml_lesen(b"x")
    assert "geheim" not in str(grund.value)


def test_eigener_prozess():
    rohdaten = huelle(SCHLICHT, HTML, anhang("Übung.pdf"))
    assert eml_sicher_lesen(rohdaten) == eml_lesen(rohdaten)
    with pytest.raises(Abgelehnt, match="keine E-Mail"):
        eml_sicher_lesen(b"")
    with pytest.raises(Abgelehnt, match="zu lange"):
        eml_sicher_lesen(rohdaten, zeitlimit=0.001)
