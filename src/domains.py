"""Domain-Prüfung: Ist eine Domain ein Nachbau (Lookalike) einer bekannten Domain?

Regeln: ENTSCHEIDUNGEN.md, 2026-12-30, „Domain-Prüfung: Entscheidungen vor Code und
Messung“. Die Nummern im Code (z. B. 5C) stehen dort in der Tabelle.
Es wird keine Domain aufgerufen und nichts im Internet nachgeschlagen.

Eine Domain prüfen: .venv\\Scripts\\python.exe -m src.domains muiskhaus.example
"""
import sys

from src.domainlisten import BEKANNTE, DOMAIN, liste_lesen
from src.rules import NICHT_BEURTEILBAR

ECHT = "echt"
LOOKALIKE = "lookalike"

# 3B: Endungen aus zwei Teilen. Die Liste ist kurz und nicht vollständig.
ZWEITEILIGE_ENDUNGEN = ("co.uk", "org.uk", "gov.uk", "ac.uk", "co.at", "or.at", "com.au",
                        "co.nz", "co.jp", "com.br", "com.tr", "co.za", "com.pl", "co.in")
# 4B: Zeichen, die sich ähnlich sehen
AEHNLICHE_ZEICHEN = (("0", "o"), ("1", "l"), ("rn", "m"))
KURZ = 4        # 5C: bis zu dieser Länge gilt ein Name als kurz


def zerlegen(domain):
    """Teilt eine Domain in (Subdomains, Name, Endung).

    „shop.musikhaus.example“ wird zu (["shop"], "musikhaus", "example").
    """
    teile = domain.split(".")
    endung = ".".join(teile[-2:])               # die letzten zwei Teile
    if len(teile) < 3 or endung not in ZWEITEILIGE_ENDUNGEN:
        endung = teile[-1]                      # normale Endung aus einem Teil
    vorne = teile[:-1 - endung.count(".")]      # alles vor der Endung
    return vorne[:-1], vorne[-1], endung


def vereinheitlichen(name):
    """Ersetzt ähnliche Zeichen, damit „m0tor“ und „motor“ gleich aussehen."""
    for zeichen, ersatz in AEHNLICHE_ZEICHEN:
        name = name.replace(zeichen, ersatz)
    return name


def ist_buchstabendreher(name, original):
    """Sind genau zwei Buchstaben vertauscht, die nebeneinander stehen?"""
    if name == original:
        return False
    for i in range(len(original) - 1):
        vertauscht = original[:i] + original[i + 1] + original[i] + original[i + 2:]
        if name == vertauscht:
            return True
    return False


def ist_eine_aenderung(name, original):
    """Ist genau ein Buchstabe ersetzt, zu viel oder zu wenig?"""
    if len(name) == len(original):
        # zip geht beide Namen gleichzeitig Buchstabe für Buchstabe durch
        return sum(a != b for a, b in zip(name, original)) == 1
    kurz, lang = sorted((name, original), key=len)
    if len(lang) - len(kurz) != 1:
        return False
    # Lässt sich der lange Name durch Weglassen eines Buchstabens zum kurzen machen?
    return any(lang[:i] + lang[i + 1:] == kurz for i in range(len(lang)))


def taeuschung_finden(domain, bekannte_domain):
    """Vergleicht mit einer bekannten Domain. Ausgabe: Art der Täuschung oder None."""
    subdomains, name, _endung = zerlegen(domain)
    _, original, _ = zerlegen(bekannte_domain)

    # 7A: Die Hauptdomain selbst ist hier nicht bekannt, sonst wäre schon „echt“ herausgekommen
    if name == original:
        return "gleicher Name, andere Endung"
    if vereinheitlichen(name) == vereinheitlichen(original):
        return "ähnliche Zeichen"
    if ist_buchstabendreher(name, original):
        return "Buchstabendreher"
    # 5C: Bei kurzen Namen wäre eine Änderung oft einfach ein anderes Wort
    if len(original) > KURZ and ist_eine_aenderung(name, original):
        return "ein Buchstabe geändert"
    # 6A: Mit Bindestrichen außen herum zählt nur der ganze Teil, nicht ein Stück davon
    if f"-{original}-" in f"-{name}-":
        return "Zusatzwort mit Bindestrich"
    if original in subdomains:
        return "bekannter Name als Subdomain"
    return None


def pruefe_domain(domain, bekannte):
    """Vergleicht eine Domain mit allen bekannten.

    Eingabe: domain (Text), bekannte (Liste von Hauptdomains)
    Ausgabe: (ECHT, LOOKALIKE oder NICHT_BEURTEILBAR, kurzer Grund)
    """
    domain = domain.strip().lower()
    if not DOMAIN.fullmatch(domain):
        return NICHT_BEURTEILBAR, "keine gültige Domain"

    # 1B und 2A: bekannte Hauptdomain, egal was davor steht
    _, name, endung = zerlegen(domain)
    hauptdomain = f"{name}.{endung}"
    if hauptdomain in bekannte:
        return ECHT, f"gehört zu {hauptdomain}"

    for bekannte_domain in bekannte:
        art = taeuschung_finden(domain, bekannte_domain)
        if art is not None:
            return LOOKALIKE, f"{art}, Vorbild {bekannte_domain}"
    return NICHT_BEURTEILBAR, "unbekannt und keiner bekannten Domain ähnlich"      # 8C


def bekannte_lesen(pfad=BEKANNTE):
    """Liest die Liste der bekannten Domains."""
    eintraege, fehler = liste_lesen(pfad, ["domain"])
    if fehler or not eintraege:
        sys.exit("Abbruch: Bitte prüfe zuerst die Liste mit src.domainlisten bekannte.")
    return [domain for _nr, domain, _label in eintraege]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Bitte genau eine Domain angeben.")
    ergebnis, grund = pruefe_domain(sys.argv[1], bekannte_lesen())
    print(f"{ergebnis}: {grund}")
