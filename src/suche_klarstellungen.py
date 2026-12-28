"""Sucht Entwicklungsnachrichten, deren Labels die elf Klarstellungen im Codebuch
vom 28.12. betreffen könnten.

Liest nur die Entwicklungsmappe und ändert sie nicht. Ausgegeben werden nur
Kennungen, nie Mailtext. Die Suche ist absichtlich großzügig: Ein Fund heißt
"bitte nachsehen" und nicht "das Label ist falsch".

Start: .venv\\Scripts\\python.exe -m src.suche_klarstellungen
"""
from src import rules
from src.diagnose import DROHUNG_WORT, EIGENES, TAETIGKEIT_WORT
from src.messung import ANZAHL_NACHRICHTEN, ERLAUBTE_LABELS, MAPPE, mappe_lesen
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN, suchmuster

# --- Woran man eine mögliche Stelle erkennt ---

EINHEIT = r"(?:Stunden?|Minuten?|Tage?n?)(?!\w)"
FRIST = suchmuster(r"(?<!\w)in (?:den nächsten )?\w+ " + EINHEIT + "|" + EINHEIT + r"(?: \w+){0,2} gültig|gültig(?: \w+){0,4} " + EINHEIT)
DRAENGEND = suchmuster(r"(?<!\w)(?:sofort|umgehend|unverzüglich|dringend)\w*")
NICHT_DRAENGEND = suchmuster(r"(?<!\w)(?:nicht|kein\w*)(?: \w+){0,3} (?:sofort|umgehend|unverzüglich|dringend|innerhalb|binnen|bis|heute|spätestens)")

ERST = suchmuster(r"(?<!\w)(?:erst|sobald|nachdem|nach (?:\w+ )?(?:Eingang|Erhalt|Abschluss|" + rules.HANDLUNG_ALS_WORT + r"))(?!\w)")
VORGANG = suchmuster(r"(?<!\w)(?:\w*(?:arbeit|bearbeit)\w*|fortgesetzt|fortsetzen|abgeschlossen|abschließen|ausgeführt|ausführen"
                     r"|zugestellt|zustellen|geliefert|liefern|ausgeliefert|verschickt|versendet|versand\w*|freigegeben|veranlasst|möglich)(?!\w)")
BEDINGUNG = suchmuster(r"(?<!\w)(?:ohne|bei (?:\w+ )?(?:fehl|ausbleib|aussteh|unterlass|versäum|nicht)\w*|sollte\w*|solange|bis (?:zur|zum|zu))(?!\w)")
BEHALTEN = suchmuster(r"(?<!\w)(?:behalt\w*|behält\w*|beizubehalten|weiter|weiterhin|erhalten bleib\w*|bleib\w*|nutzbar|verfügbar)(?!\w)")

DATENWORT = suchmuster(r"Zahlungsinformation|Zahlungsdaten|Identitäts|Legitimation|Mobilfunk|authentifizier")
HAUPTWORT = suchmuster(r"(?<!\w)(?:" + "|".join(taetigkeit[5] for taetigkeit in rules.TAETIGKEITEN) + r")(?!\w)")

BEZAHLEN = suchmuster(r"(?:abschließ|abschluss|abgeschlossen|schließ\w* [^.!?]*? ab(?!\w)|zahl)")
PRAEMIE = suchmuster(rules.PRAEMIE.pattern + "|" + rules.FOERDERUNG.pattern + "|" + rules.SACHE.pattern)
CASHBACK = suchmuster(r"cash-?\s?back")

BINDESTRICH = suchmuster(r"(?<!\w)(?:E-?Mail|E Mail|PDF|QR|SMS|PIN|TAN|SEPA|USB|ID|WLAN|SIM|EC|IBAN|Online|Euro|€|Faktor) (?-i:[A-ZÄÖÜ])\w+")


def zusammen(*muster_liste):
    """Baut eine Prüfung: Kommen alle Muster in diesem Text vor?"""
    return lambda text: all(muster.search(text) for muster in muster_liste)


def draengendes_wort_unklar(text):
    """Nr. 2: Beschreibt das Wort nur etwas, oder wird im Satz gar nichts verlangt?"""
    for fund in DRAENGEND.finditer(text):
        if rules.beschreibt_nur(text, fund.start(), fund.end()) or not rules.hat_aufforderung(text):
            return True
    return False


def cashback_oder_bezahlen(text):
    """Nr. 9: Cashback, oder etwas bezahlen und dafür eine Prämie bekommen."""
    return bool(CASHBACK.search(text)) or zusammen(BEZAHLEN, PRAEMIE)(text)


ALLE = (VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR)
# Klarstellungen, durch die mehr zählt: Nur diese Labels könnten jetzt falsch sein
ZAEHLT_JETZT = (NICHT_VORHANDEN, NICHT_BEURTEILBAR)
# Klarstellungen, durch die weniger zählt
ZAEHLT_NICHT = (VORHANDEN, NICHT_BEURTEILBAR)

# (Warnsignal, Nummer, Thema, Prüfung, mit Nachbarsätzen?, welche Labels nachsehen)
KLARSTELLUNGEN = [
    ("Zeitdruck", 1, "Frist oder Zeitpunkt", zusammen(FRIST), False, ALLE),
    ("Zeitdruck", 2, "drängendes Wort beschreibt nur etwas", draengendes_wort_unklar, False, ZAEHLT_NICHT),
    ("Zeitdruck", 3, "Verneinung gehört zur Handlung", zusammen(NICHT_DRAENGEND), False, ZAEHLT_JETZT),
    ("Drohung", 4, "Vorgang läuft erst nach der Handlung", zusammen(ERST, VORGANG), False, ZAEHLT_JETZT),
    ("Drohung", 5, "Bedingung mit anderen Wörtern", zusammen(BEDINGUNG, DROHUNG_WORT), False, ZAEHLT_JETZT),
    ("Drohung", 6, "nur beschrieben, was man behalten kann", zusammen(BEHALTEN), False, ZAEHLT_NICHT),
    ("Dateneingabe/Login", 7, "neue Datenwörter und Authentifizierung", zusammen(DATENWORT), False, ZAEHLT_JETZT),
    ("Dateneingabe/Login", 8, "Handlung als Hauptwort", zusammen(HAUPTWORT, EIGENES), False, ZAEHLT_JETZT),
    ("Gewinn", 9, "Prämie fürs Bezahlen, Cashback, Ware", cashback_oder_bezahlen, True, ALLE),
    ("Gewinn", 10, "Daten bestätigen für Rückerstattung", zusammen(rules.RUECKERSTATTUNG, TAETIGKEIT_WORT), True, ZAEHLT_JETZT),
    ("Rechtschreibung", 11, "fehlender Bindestrich", zusammen(BINDESTRICH), False, ZAEHLT_JETZT),
]


def stuecke(betreff, text, mit_nachbarn):
    """Teilt eine Nachricht in Sätze oder in Gruppen aus Satz und Nachbarsätzen."""
    ergebnis = []
    if betreff != rules.BETREFF_NICHT_SICHTBAR:
        ergebnis.append(betreff)
    saetze = rules.saetze_finden(text)
    for nummer, satz in enumerate(saetze):
        ergebnis.append(" ".join(saetze[max(0, nummer - 1):nummer + 2]) if mit_nachbarn else satz)
    return ergebnis


def suchen(pfad, anzahl):
    """Gibt je Signal und Klarstellung die Kennungen aus, getrennt nach meinem Label."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)
    nachsehen = {}          # {Warnsignal: Kennungen, bei denen sich das Label ändern könnte}
    signal_davor = ""
    for signal, nummer, thema, pruefung, mit_nachbarn, betroffene_labels in KLARSTELLUNGEN:
        if signal != signal_davor:
            print(f"\n{signal}")
            signal_davor = signal
        funde = [
            kennung for kennung, (betreff, text) in nachrichten.items()
            if any(pruefung(stueck) for stueck in stuecke(betreff, text, mit_nachbarn))
        ]
        print(f"  Nr. {nummer} {thema}")
        for label in ERLAUBTE_LABELS:
            kennungen = [kennung for kennung in funde if labels[signal][kennung] == label]
            pfeil = "->" if label in betroffene_labels else "  "
            print(f"   {pfeil} {label + ':':<20}", " ".join(kennungen) or "keine")
            if label in betroffene_labels:
                nachsehen.setdefault(signal, set()).update(kennungen)

    print("\nBitte nachsehen (alle Zeilen mit -> zusammen)")
    for signal, kennungen in nachsehen.items():
        print(f"  {signal + ':':<20}", " ".join(k for k in nachrichten if k in kennungen) or "keine")


if __name__ == "__main__":
    suchen(MAPPE, ANZAHL_NACHRICHTEN)
