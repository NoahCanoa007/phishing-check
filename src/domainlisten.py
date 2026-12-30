"""Prüft die Domainlisten auf Tippfehler. Beurteilt keine Domain und ändert keine Datei.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-30, „Domain-Prüfung: Entscheidungen“.
    bekannte   data/bekannte_domains.csv, Hauptdomains echter Anbieter (Spalte domain)
    neu        privat/domains_neu.csv, zweite Testliste (Spalten domain;label)
Bei der Liste „neu“ erscheinen nur Anzahlen und Zeilennummern, nie eine Domain.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.domainlisten bekannte
    src.domainlisten neu
    src.domainlisten neu pruefsumme     zusätzlich die Prüfsumme, nur ohne Fehler
"""
import hashlib
import re
import sys
from pathlib import Path

ALT = Path("data") / "domains.csv"
BEKANNTE = Path("data") / "bekannte_domains.csv"
NEU = Path("privat") / "domains_neu.csv"
LABELS = ("echt", "lookalike")

# Ein Teil zwischen zwei Punkten: Buchstaben, Ziffern, Bindestrich (nicht am Rand)
TEIL = r"[a-z0-9äöüß]([a-z0-9äöüß-]*[a-z0-9äöüß])?"
# Eine Domain: mindestens zwei Teile, mit Punkten verbunden
DOMAIN = re.compile(rf"{TEIL}(\.{TEIL})+")


def liste_lesen(pfad, kopf):
    """Liest eine Liste und sammelt Tippfehler, statt beim ersten abzubrechen.

    kopf     Spaltennamen, z. B. ["domain", "label"]
    Ausgabe: (Einträge, Fehler)
        Einträge: Liste von (Zeilennummer, Domain klein geschrieben, Label oder None)
        Fehler:   Liste von (Zeilennummer, Grund), ohne den Inhalt der Zeile
    """
    if not pfad.exists():
        sys.exit(f"Abbruch: {pfad} gibt es nicht.")
    try:
        # utf-8-sig liest auch Dateien richtig, die Excel als „CSV UTF-8“ speichert
        zeilen = pfad.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        sys.exit("Abbruch: Bitte speichere die Datei als „CSV UTF-8“.")
    if not zeilen or zeilen[0].split(";") != kopf:
        sys.exit(f"Abbruch: Die erste Zeile muss genau so lauten: {';'.join(kopf)}")

    eintraege, fehler = [], []
    for nr, zeile in enumerate(zeilen[1:], start=2):
        if zeile.strip(" ;") == "":
            continue                                    # leere Zeile
        felder = zeile.split(";")
        domain = felder[0].lower()                      # Großschreibung ist egal
        if len(felder) != len(kopf):
            fehler.append((nr, f"Es müssen genau {len(kopf)} Spalten sein"))
        elif zeile != zeile.strip() or " " in zeile:
            fehler.append((nr, "Leerzeichen"))
        elif not DOMAIN.fullmatch(domain):
            fehler.append((nr, "keine gültige Domain (ohne https://, Schrägstrich und @)"))
        elif len(kopf) == 2 and felder[1] not in LABELS:
            fehler.append((nr, "Label muss echt oder lookalike sein"))
        else:
            eintraege.append((nr, domain, felder[1] if len(kopf) == 2 else None))
    return eintraege, fehler


def doppelte(eintraege):
    """Ausgabe: Liste von (Zeilennummer, Zeilennummer des ersten Vorkommens)"""
    erste, ergebnis = {}, []
    for nr, domain, _label in eintraege:
        if domain in erste:
            ergebnis.append((nr, erste[domain]))
        else:
            erste[domain] = nr
    return ergebnis


def gehoert_zu(domain, hauptdomain):
    """Ist die Domain die Hauptdomain selbst oder eine Subdomain davon?"""
    return domain == hauptdomain or domain.endswith("." + hauptdomain)


def nummern(zeilen):
    return ", ".join(str(nr) for nr in zeilen) or "keine"


def allgemein_pruefen(eintraege, fehler):
    """Zeigt Anzahl, Formatfehler und doppelte Einträge. Ausgabe: True, wenn alles stimmt."""
    print(f"Gültige Einträge: {len(eintraege)}")
    print(f"Formatfehler: {len(fehler)}")
    for nr, grund in fehler:
        print(f"  Zeile {nr}: {grund}")
    doppelt = doppelte(eintraege)
    print(f"Doppelt: {len(doppelt)}")
    for nr, erste in doppelt:
        print(f"  Zeile {nr} ist gleich wie Zeile {erste}")
    return not fehler and not doppelt


def bekannte_pruefen(pfad=BEKANNTE, alt=ALT):
    """Ausgabe: True, wenn die Liste der bekannten Domains in Ordnung ist."""
    eintraege, fehler = liste_lesen(pfad, ["domain"])
    alte = liste_lesen(alt, ["domain", "label"])[0]
    in_ordnung = allgemein_pruefen(eintraege, fehler)

    lang = [nr for nr, domain, _ in eintraege if domain.count(".") > 1]
    print(f"Mehr als zwei Teile (nur bei Endungen wie .co.uk richtig): Zeile {nummern(lang)}")

    # Jede echte Domain aus domains.csv braucht ihre Hauptdomain, ein Lookalike darf nie hier stehen
    echte = [domain for _, domain, label in alte if label == "echt"]
    fehlt = [d for d in echte if not any(gehoert_zu(d, e[1]) for e in eintraege)]
    print(f"Echte aus domains.csv abgedeckt: {len(echte) - len(fehlt)} von {len(echte)}")
    nachbau = {domain for _, domain, label in alte if label == "lookalike"}
    falsch = [nr for nr, domain, _ in eintraege if domain in nachbau]
    print(f"Lookalikes aus domains.csv: Zeile {nummern(falsch)}")
    return in_ordnung and not fehlt and not falsch


def neu_pruefen(pfad=NEU, alt=ALT, bekannte=BEKANNTE):
    """Ausgabe: True, wenn die neue Testliste in Ordnung ist. Zeigt nie eine Domain."""
    eintraege, fehler = liste_lesen(pfad, ["domain", "label"])
    in_ordnung = allgemein_pruefen(eintraege, fehler)
    for label in LABELS:
        print(f"  {label}: {sum(e[2] == label for e in eintraege)}")

    alte = {domain for _, domain, _ in liste_lesen(alt, ["domain", "label"])[0]}
    ueberschneidung = [nr for nr, domain, _ in eintraege if domain in alte]
    print(f"Schon in domains.csv: Zeile {nummern(ueberschneidung)}")

    # Ein Lookalike kann nicht gleichzeitig eine bekannte echte Domain sein
    hauptdomains = {domain for _, domain, _ in liste_lesen(bekannte, ["domain"])[0]}
    falsch = [nr for nr, domain, label in eintraege
              if label == "lookalike" and domain in hauptdomains]
    print(f"Lookalike, steht aber bei den bekannten Domains: Zeile {nummern(falsch)}")
    return in_ordnung and bool(eintraege) and not ueberschneidung and not falsch


def main(argumente):
    """Ausgabe: True, wenn die Liste in Ordnung ist."""
    listen = {"bekannte": (bekannte_pruefen, BEKANNTE), "neu": (neu_pruefen, NEU)}
    if not argumente or argumente[0] not in listen or argumente[1:] not in ([], ["pruefsumme"]):
        sys.exit("Befehle: bekannte oder neu, auf Wunsch dahinter pruefsumme")
    pruefen, pfad = listen[argumente[0]]
    in_ordnung = pruefen()
    print("Ergebnis: " + ("in Ordnung" if in_ordnung else "bitte noch einmal ansehen"))
    if argumente[1:] and in_ordnung:
        print("SHA-256:", hashlib.sha256(pfad.read_bytes()).hexdigest())
    elif argumente[1:]:
        print("Keine Prüfsumme, solange etwas nicht stimmt.")
    return in_ordnung


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]) else 1)
