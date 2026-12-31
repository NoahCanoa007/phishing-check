"""Liest eine E-Mail-Datei (.eml): Absender, Betreff, Text, Links und Anhang-Namen.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-31, „E-Mail-Dateien“. Hier wird nichts beurteilt.
Sicherheit: HTML wird nur als Text zerlegt, nie angezeigt oder ausgeführt. Es wird nichts
aus dem Internet geladen. Von Anhängen wird nur der Name gelesen, nie der Inhalt.

Für fremde Dateien immer eml_sicher_lesen benutzen, es hat ein Zeitlimit.
"""
import json
import re
import subprocess
import sys
from email import message_from_bytes, policy
from html.parser import HTMLParser
from pathlib import Path

MAX_BYTES = 10 * 1024 * 1024    # größte erlaubte Datei: 10 Megabyte
MAX_HTML = 1_000_000            # Zeichen HTML in einer Mail
MAX_TEILE = 500                 # Teile einer Mail (Texte, Anhänge, Hüllen)
ZEITLIMIT = 5                   # Sekunden
PROJEKTORDNER = Path(__file__).resolve().parent.parent

OHNE_NAME = "[ohne Namen]"      # Anhang, zu dem kein Name angegeben ist
# 3B: Adresse im schlichten Text, sie endet beim nächsten Leerzeichen
WEBADRESSE = re.compile(r"https?://[^\s<>\"]+", re.IGNORECASE)
SATZZEICHEN = ".,;:!?)“”»'"     # gehören am Ende nicht zur Adresse

UNSICHTBAR = ("script", "style", "title")               # Inhalt ist kein Nachrichtentext
ABSATZ = ("p", "h1", "h2", "h3", "h4", "h5", "h6")      # davor und danach eine leere Zeile
NEUE_ZEILE = ("div", "li", "tr", "table", "ul", "ol")     # beginnen eine neue Zeile


class Abgelehnt(ValueError):
    """Die Datei wird nicht gelesen. Die Meldung enthält nie Text aus der Mail."""


class HtmlZerleger(HTMLParser):
    """Sammelt aus HTML den Text und die Links.

    HTMLParser geht das HTML von vorne nach hinten durch und ruft bei jedem Anfang (<a>),
    jedem Ende (</a>) und jedem Textstück eine der Funktionen unten auf. Ausgeführt wird nichts.
    """

    def __init__(self):
        super().__init__()
        self.stuecke = []           # alle Textstücke
        self.links = []             # fertige Paare (sichtbarer Text, Ziel)
        self.versteckt_in = None    # z. B. "script", solange wir darin sind
        self.ziel = None            # Ziel des Links, der gerade offen ist
        self.linktext = []          # Textstücke in diesem Link

    def am_zeilenanfang(self):
        return not self.stuecke or self.stuecke[-1].endswith("\n")

    def umbruch(self, tag):
        if tag in ABSATZ:
            self.stuecke.append("\n\n")
        elif tag in NEUE_ZEILE and not self.am_zeilenanfang():
            self.stuecke.append("\n")
        elif tag in ("td", "th"):
            self.stuecke.append(" ")        # Tabellenfelder nicht zusammenkleben

    def handle_starttag(self, tag, attrs):
        if tag in UNSICHTBAR:
            self.versteckt_in = tag
        elif tag == "body":
            self.versteckt_in = None        # falls </title> vergessen wurde
        self.umbruch(tag)
        if tag == "br":
            self.stuecke.append("\n")
        if tag == "a":
            self.link_abschliessen()
            for name, wert in attrs:        # attrs ist z. B. [("href", "https://…")]
                if name == "href" and wert and wert.strip():
                    self.ziel = wert.strip()
                    break

    def handle_endtag(self, tag):
        if tag == self.versteckt_in:
            self.versteckt_in = None
        self.umbruch(tag)
        if tag == "a":
            self.link_abschliessen()

    def handle_data(self, data):
        if self.versteckt_in:
            return
        data = re.sub(r"\s+", " ", data)    # Umbrüche im HTML-Quelltext sind nur Leerzeichen
        if data != " " or not self.am_zeilenanfang():
            self.stuecke.append(data)
        if self.ziel is not None:
            self.linktext.append(data)

    def link_abschliessen(self):
        """Speichert den offenen Link, falls es einen gibt."""
        if self.ziel is not None:
            self.links.append((" ".join("".join(self.linktext).split()), self.ziel))
        self.ziel, self.linktext = None, []


def html_zerlegen(html):
    """Ausgabe: (Text, Liste der Links)"""
    zerleger = HtmlZerleger()
    # Python 3.12 bricht bei manchen „<![“ ab, mit Leerzeichen ist es nur ein Kommentar
    zerleger.feed(html.replace("<![", "<! ["))
    zerleger.close()
    zerleger.link_abschliessen()            # falls </a> gefehlt hat
    zeilen = [" ".join(zeile.split()) for zeile in "".join(zerleger.stuecke).split("\n")]
    # Mehrere leere Zeilen werden zu einer
    return re.sub(r"\n{3,}", "\n\n", "\n".join(zeilen)).strip(), zerleger.links


def adressen_im_text(text):
    """3B: Adressen mit http:// oder https://. Sichtbar ist dabei das Ziel selbst."""
    adressen = [treffer.rstrip(SATZZEICHEN) for treffer in WEBADRESSE.findall(text)]
    return [(adresse, adresse) for adresse in adressen]


def teil_lesen(teil):
    """Liest den Inhalt eines Textteils. Nie für Anhänge benutzen."""
    rohdaten = teil.get_payload(decode=True) or b""         # Verpackung (z. B. base64) entfernen
    try:
        text = rohdaten.decode(teil.get_content_charset() or "utf-8", errors="replace")
    except (LookupError, ValueError):                       # unbekannter Zeichensatz
        text = rohdaten.decode("utf-8", errors="replace")
    return text.replace("\r\n", "\n")


def teile_sammeln(nachricht):
    """Geht alle Teile der Mail durch. Ausgabe: (schlichte Texte, HTML-Texte, Anhang-Namen)"""
    schlicht, html, anhaenge = [], [], []
    offen, anzahl = [nachricht], 0          # offen: Teile, die noch angesehen werden müssen
    while offen:
        teil = offen.pop(0)
        anzahl += 1
        if anzahl > MAX_TEILE:
            raise Abgelehnt("Die E-Mail hat zu viele Teile.")
        typ = teil.get_content_type()
        # „beginnt mit“, weil in kaputten Kopfzeilen dahinter noch etwas stehen kann
        ist_anhang = (teil.get_content_disposition() or "").startswith("attachment")
        name = teil.get_filename()

        if typ.startswith("multipart/") and not ist_anhang:
            # Eine Hülle enthält weitere Teile. defects sind Fehler, die Python im Aufbau findet
            if not teil.is_multipart() or teil.defects:
                raise Abgelehnt("Der Aufbau der E-Mail ist beschädigt.")
            offen = teil.get_payload() + offen
        elif typ == "text/plain" and not ist_anhang and not name:
            schlicht.append(teil_lesen(teil))
        elif typ == "text/html" and not ist_anhang and not name:
            html.append(teil_lesen(teil))
        else:
            anhaenge.append(name or OHNE_NAME)      # Bilder und weitergeleitete Mails auch
    return schlicht, html, anhaenge


def mail_zerlegen(rohdaten):
    """Ausgabe: Wörterbuch mit absender, betreff, text, textart, links, anhaenge"""
    # policy.default entschlüsselt z. B. Umlaute im Betreff
    nachricht = message_from_bytes(rohdaten, policy=policy.default)
    if not nachricht.keys():
        raise Abgelehnt("Das ist keine E-Mail-Datei.")
    von = nachricht["from"]
    # Nur die Adresse zählt, nicht der Anzeigename davor
    absender = von.addresses[0].addr_spec if von and von.addresses else ""
    if "@" not in absender:
        absender = ""
    betreff = " ".join(str(nachricht["subject"] or "").split())

    schlicht, html, anhaenge = teile_sammeln(nachricht)
    if sum(len(stueck) for stueck in html) > MAX_HTML:
        raise Abgelehnt("Der HTML-Teil der E-Mail ist zu groß.")

    # 1B: zuerst das HTML
    text, textart, links = "", "HTML", []
    for stueck in html:
        neuer_text, neue_links = html_zerlegen(stueck)
        text = f"{text}\n\n{neuer_text}".strip()
        links += neue_links
    if text == "":                          # kein HTML oder HTML ohne Text
        text, textart = "\n\n".join(schlicht).strip(), "schlicht"
    if not html:
        links = adressen_im_text(text)      # 3B
    return {"absender": absender, "betreff": betreff, "text": text, "textart": textart,
            "links": links, "anhaenge": anhaenge}


def eml_lesen(rohdaten):
    """Liest eine Mail ohne Zeitlimit.

    Eingabe: Inhalt der Datei als Bytes
    Ausgabe: wie bei mail_zerlegen. Geht etwas schief: Abgelehnt mit neutraler Meldung
    """
    if len(rohdaten) > MAX_BYTES:
        raise Abgelehnt("Die Datei ist zu groß (mehr als 10 Megabyte).")
    try:
        return mail_zerlegen(rohdaten)
    except Abgelehnt:
        raise
    except Exception:       # jeder andere Fehler, seine Meldung könnte Mailtext enthalten
        raise Abgelehnt("Die E-Mail konnte nicht gelesen werden.") from None


def eml_sicher_lesen(rohdaten, zeitlimit=ZEITLIMIT):
    """Wie eml_lesen, aber in einem eigenen Prozess, der nach dem Zeitlimit beendet wird."""
    if len(rohdaten) > MAX_BYTES:
        raise Abgelehnt("Die Datei ist zu groß (mehr als 10 Megabyte).")
    try:
        ablauf = subprocess.run([sys.executable, "-m", "src.eml_reader"], input=rohdaten,
                                capture_output=True, timeout=zeitlimit, cwd=PROJEKTORDNER)
        mail = json.loads(ablauf.stdout)
    except subprocess.TimeoutExpired:
        raise Abgelehnt("Das Lesen dauert zu lange und wurde abgebrochen.") from None
    except ValueError:                      # der andere Prozess ist abgestürzt
        raise Abgelehnt("Die E-Mail konnte nicht gelesen werden.") from None
    if "abgelehnt" in mail:
        raise Abgelehnt(mail["abgelehnt"])
    mail["links"] = [tuple(link) for link in mail["links"]]     # JSON kennt nur Listen
    return mail


if __name__ == "__main__":      # so startet eml_sicher_lesen den eigenen Prozess
    try:
        antwort = eml_lesen(sys.stdin.buffer.read())
    except Abgelehnt as grund:
        antwort = {"abgelehnt": str(grund)}
    print(json.dumps(antwort))
