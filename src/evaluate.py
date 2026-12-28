"""Auswertung: Zählen, Precision, Recall, F1 und Abdeckung für ein Warnsignal.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-28, Auswertungsplan.

tp = Signal vorhanden und gemeldet (richtig erkannt)
fp = Signal nicht vorhanden, aber gemeldet (Fehlalarm)
fn = Signal vorhanden, aber nicht gemeldet (übersehen)
tn = Signal nicht vorhanden und nicht gemeldet
Enthaltung = das Verfahren antwortet "nicht beurteilbar"
"""
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

# Steht statt einer Zahl, wenn durch null geteilt würde
NICHT_BERECHENBAR = "N/A"


def precision(tp, fp):
    """Wie viele der gemeldeten Signale sind richtig?"""
    if tp + fp == 0:
        return NICHT_BERECHENBAR
    return tp / (tp + fp)


def recall(tp, fn):
    """Wie viele der vorhandenen Signale wurden erkannt?"""
    if tp + fn == 0:
        return NICHT_BERECHENBAR
    return tp / (tp + fn)


def f1(tp, fp, fn):
    """Fasst Precision und Recall zu einer Zahl zwischen 0 und 1 zusammen.

    Wird ein vorhandenes Signal nie erkannt, ist das Ergebnis 0 und nicht N/A.
    """
    if 2 * tp + fp + fn == 0:
        return NICHT_BERECHENBAR
    return 2 * tp / (2 * tp + fp + fn)


def faelle_sortieren(labels, ergebnisse):
    """Vergleicht meine Labels mit den Ergebnissen eines Verfahrens.

    Eingabe: zwei Wörterbücher {Kennung: Label} für dasselbe Warnsignal
    Ausgabe: Wörterbuch mit einer Liste von Kennungen je Gruppe.
    Die Anzahl bekommt man mit len(), z. B. len(faelle["tp"]).
    """
    if set(labels) != set(ergebnisse):
        raise ValueError("Labels und Ergebnisse gehören nicht zu denselben Nachrichten.")

    faelle = {
        "tp": [], "fp": [], "fn": [], "tn": [],
        "enthaltung": [], "gewertet": [], "nicht_beurteilbar": [],
    }
    erlaubt = (VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR)

    for kennung, mein_label in labels.items():
        ergebnis = ergebnisse[kennung]
        if mein_label not in erlaubt or ergebnis not in erlaubt:
            raise ValueError(f"Unbekanntes Label bei {kennung}.")

        # Mein Label ist unklar: nicht in die Hauptauswertung, nur zählen
        if mein_label == NICHT_BEURTEILBAR:
            faelle["nicht_beurteilbar"].append(kennung)
            continue
        faelle["gewertet"].append(kennung)

        if ergebnis == NICHT_BEURTEILBAR:
            faelle["enthaltung"].append(kennung)
            # Ein vorhandenes Signal gilt dann als nicht erkannt.
            # Ohne Signal ist die Enthaltung kein Fehlalarm.
            if mein_label == VORHANDEN:
                faelle["fn"].append(kennung)
        elif mein_label == VORHANDEN and ergebnis == VORHANDEN:
            faelle["tp"].append(kennung)
        elif mein_label == VORHANDEN:
            faelle["fn"].append(kennung)
        elif ergebnis == VORHANDEN:
            faelle["fp"].append(kennung)
        else:
            faelle["tn"].append(kennung)
    return faelle


def durchschnitt(werte1, werte2):
    """Mittelwert über die Signale für zwei Verfahren oder zwei Prompt-Fassungen.

    Eingabe: zwei Wörterbücher {Warnsignal: Wert} mit denselben Signalen
    Ausgabe: (Mittelwert 1, Mittelwert 2, ausgelassene Signale)
    Es zählen nur Signale, bei denen beide einen Wert haben. Sonst würden die
    Mittelwerte aus verschiedenen Signalen berechnet und wären nicht vergleichbar.
    """
    if set(werte1) != set(werte2):
        raise ValueError("Die Werte gehören nicht zu denselben Warnsignalen.")
    gemeinsam = [s for s in werte1 if NICHT_BERECHENBAR not in (werte1[s], werte2[s])]
    ausgelassen = [s for s in werte1 if s not in gemeinsam]
    if not gemeinsam:
        return NICHT_BERECHENBAR, NICHT_BERECHENBAR, ausgelassen
    return (sum(werte1[s] for s in gemeinsam) / len(gemeinsam),
            sum(werte2[s] for s in gemeinsam) / len(gemeinsam), ausgelassen)


def abdeckung(faelle):
    """Anteil der gewerteten Fälle, in denen sich das Verfahren nicht enthält."""
    gewertet = len(faelle["gewertet"])
    if gewertet == 0:
        return NICHT_BERECHENBAR
    return (gewertet - len(faelle["enthaltung"])) / gewertet
