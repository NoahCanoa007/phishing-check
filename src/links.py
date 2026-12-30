"""Link-Prüfung: Passen der sichtbare Text eines Links und sein Ziel zusammen?

Regeln: ENTSCHEIDUNGEN.md, 2026-12-30, „Links: Entscheidungen vor Code und Messung“.
Die Nummern im Code (z. B. 2A) stehen dort in der Tabelle.
Kein Link wird geöffnet. Das Ziel wird nur als Text zerlegt.

Einen Link prüfen (sichtbarer Text, dann Ziel):
    .venv\\Scripts\\python.exe -m src.links "Hier klicken" "https://kasse.test/login"
"""
import re
import sys
from urllib.parse import urlsplit

from src.domainlisten import TEIL
from src.domains import ECHT, LOOKALIKE, bekannte_lesen, pruefe_domain, zerlegen
from src.linkliste import HARMLOS, VERDAECHTIG
from src.rules import NICHT_BEURTEILBAR

# 1B: So sieht eine Adresse im sichtbaren Text aus
ADRESSE = re.compile(
    r"(?<![\w@./-])"                    # davor steht kein Buchstabe, @, Punkt, / oder -
    r"(?P<anfang>https?://)?"           # https:// darf fehlen
    rf"(?P<domain>({TEIL}\.)+"          # ein oder mehrere Teile mit Punkt, z. B. „shop.musikhaus.“
    r"[a-zäöüß]{2,})"                   # Endung: mindestens zwei Buchstaben
    r"(?!\w|\.\w)"                      # die Domain ist hier wirklich zu Ende
    r"(?![\w.+-]*@)"                    # danach kommt kein @, sonst ist es eine Mailadresse
)
# 1B: „Plan.pdf“ ist ein Dateiname und keine Adresse. Die Liste ist kurz und nicht vollständig.
DATEIENDUNGEN = ("pdf", "doc", "docx", "odt", "rtf", "txt", "xls", "xlsx", "ods", "csv",
                 "ppt", "pptx", "odp", "jpg", "jpeg", "png", "gif", "bmp", "svg", "webp",
                 "mp3", "mp4", "wav", "avi", "mov", "zip", "rar", "htm", "html", "php",
                 "xml", "json", "ics", "eml", "exe")
# Die Domain-Regel sagt echt oder lookalike, die Link-Regel harmlos oder verdächtig
UEBERSETZT = {ECHT: HARMLOS, LOOKALIKE: VERDAECHTIG, NICHT_BEURTEILBAR: NICHT_BEURTEILBAR}


def sichtbare_domain(text):
    """Sucht die erste Adresse im sichtbaren Text. Ausgabe: ihre Domain oder None"""
    for treffer in ADRESSE.finditer(text.lower()):      # alle Treffer von links nach rechts
        domain = treffer["domain"]
        eindeutig = treffer["anfang"] or domain.startswith("www.")
        if eindeutig or domain.split(".")[-1] not in DATEIENDUNGEN:
            return domain
    return None


def ziel_lesen(ziel):
    """Zerlegt das Ziel, ohne es aufzurufen.

    Ausgabe: (Domain, True wenn ein @ vor der Domain steht)
             oder None, wenn das Ziel keine Webadresse ist (z. B. mailto:)
    """
    try:
        teile = urlsplit(ziel.strip())
        domain = (teile.hostname or "").rstrip(".")
    except ValueError:                                  # kaputte Adresse
        return None
    if teile.scheme not in ("http", "https") or domain == "":
        return None
    # netloc ist alles zwischen // und dem nächsten Schrägstrich
    return domain, "@" in teile.netloc


def ist_zahlenadresse(domain):
    """Steht statt einer Domain eine Zahlenadresse da, z. B. 192.0.2.7 oder 2001:db8::1?"""
    return re.fullmatch(r"[0-9.]+", domain) is not None or ":" in domain


def hauptdomain(domain):
    """„shop.musikhaus.example“ wird zu „musikhaus.example“."""
    if "." not in domain:
        return domain
    _, name, endung = zerlegen(domain)
    return f"{name}.{endung}"


def pruefe_link(sichtbar, ziel, bekannte):
    """Vergleicht sichtbaren Text und Ziel.

    Eingabe: sichtbar (Text), ziel (Text), bekannte (Liste von Hauptdomains)
    Ausgabe: (HARMLOS, VERDAECHTIG oder NICHT_BEURTEILBAR, kurzer Grund)
    """
    gelesen = ziel_lesen(ziel)
    if gelesen is None:
        return NICHT_BEURTEILBAR, "Ziel ist keine Webadresse"
    ziel_domain, mit_at = gelesen

    # 6B: technische Tricks sind immer verdächtig
    if mit_at:
        return VERDAECHTIG, "@ vor der Domain"
    if ist_zahlenadresse(ziel_domain):
        return VERDAECHTIG, "Zahlenadresse statt Domain"

    # 2A: Der Text zeigt eine andere Hauptdomain als das Ziel
    gezeigt = sichtbare_domain(sichtbar)
    if gezeigt is not None and hauptdomain(gezeigt) != hauptdomain(ziel_domain):
        return VERDAECHTIG, (f"Text zeigt {hauptdomain(gezeigt)}, "
                             f"Ziel ist {hauptdomain(ziel_domain)}")

    # 3B und 4A: Jetzt entscheidet nur noch das Ziel.
    # 5A: Ein bekannter Name ohne Adresse im Text wird nicht beachtet.
    ergebnis, grund = pruefe_domain(ziel_domain, bekannte)
    return UEBERSETZT[ergebnis], f"Ziel: {grund}"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Bitte genau zwei Angaben: sichtbarer Text und Ziel, jeweils in Anführungszeichen.")
    urteil, warum = pruefe_link(sys.argv[1], sys.argv[2], bekannte_lesen())
    print(f"{urteil}: {warum}")
