"""Prompt-Test: Wie gut ist eine Prompt-Fassung in der Entwicklungsmenge?

Mit zwei Läufen wird entschieden, welche Fassung gilt: die mit dem höheren mittleren
F1-Wert, bei Gleichstand der erste Prompt (ENTSCHEIDUNGEN.md, 2026-12-28).
Es zählen nur die gesendeten, also freigegebenen Nachrichten, auch bei den Regeln.
Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.prompttest prompt1
       .venv\\Scripts\\python.exe -m src.prompttest prompt1 prompt2
"""
import sys

from src.evaluate import NICHT_BERECHENBAR, durchschnitt, f1, faelle_sortieren
from src.evidence import beleg_vorhanden
from src.llm import ORDNER
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen, regeln_anwenden, zahl
from src.rules import VORHANDEN
from src.wiederholung import endergebnis, probleme_ausgeben


def f1_werte(labels, ergebnisse):
    """Ausgabe: ({Warnsignal: F1}, {Warnsignal: sortierte Fälle})"""
    werte, alle_faelle = {}, {}
    for signal in REGELN:
        faelle = faelle_sortieren({k: labels[signal][k] for k in ergebnisse[signal]},
                                  ergebnisse[signal])
        werte[signal] = f1(len(faelle["tp"]), len(faelle["fp"]), len(faelle["fn"]))
        alle_faelle[signal] = faelle
    return werte, alle_faelle


def belege_zaehlen(antworten, nachrichten):
    """Wie viele Meldungen „vorhanden“ haben ein Zitat, das wörtlich in der Nachricht steht?"""
    meldungen = gefunden = leer = 0
    for kennung, signale in antworten.items():
        for label, beleg in signale.values():
            if label != VORHANDEN:
                continue
            meldungen += 1
            leer += beleg.strip() == ""
            # Betreff und Text einzeln prüfen: Ein Zitat stammt aus genau einem Feld
            gefunden += any(beleg_vorhanden(beleg, feld) for feld in nachrichten[kennung])
    return meldungen, gefunden, leer


def lauf_auswerten(lauf, nachrichten, labels, ordner):
    """Gibt die Tabelle für einen Lauf aus. Ausgabe: (F1-Werte, Kennungen)"""
    antworten = endergebnis(lauf, ordner)
    ki = {s: {k: signale[s][0] for k, signale in antworten.items()} for s in REGELN}
    werte, faelle = f1_werte(labels, ki)
    regeln, _ = f1_werte(labels, regeln_anwenden({k: nachrichten[k] for k in antworten}))

    print(f"\nLauf {lauf} ({len(antworten)} Nachrichten)")
    print(f"{'Warnsignal':<20}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'Enth.':>7}"
          f"{'F1 KI':>8}{'F1 Regeln':>11}")
    for signal, f in faelle.items():
        anzahlen = "".join(f"{len(f[g]):>4}" for g in ("tp", "fp", "fn", "tn"))
        print(f"{signal:<20}{anzahlen}{len(f['enthaltung']):>7}"
              f"{zahl(werte[signal]):>8}{zahl(regeln[signal]):>11}")
    mittel_ki, mittel_regeln, ausgelassen = durchschnitt(werte, regeln)
    print(f"{'Mittlerer F1-Wert':<43}{zahl(mittel_ki):>8}{zahl(mittel_regeln):>11}")
    print("Nicht im Mittelwert:", ", ".join(ausgelassen) or "keins")

    print("\nKennungen zum Nachlesen")
    for signal, f in faelle.items():
        print(f"  {signal}: Fehlalarme {' '.join(f['fp']) or 'keine'}, "
              f"übersehen {' '.join(f['fn']) or 'keine'}")
    meldungen, gefunden, leer = belege_zaehlen(antworten, nachrichten)
    print(f"Belege: {gefunden} von {meldungen} Zitaten wörtlich gefunden, {leer} ohne Beleg")
    probleme_ausgeben(lauf, ordner)
    return werte, set(antworten)


def prompt_waehlen(mittel1, mittel2):
    """Der höhere mittlere F1-Wert gewinnt, bei Gleichstand oder N/A bleibt der erste Prompt."""
    if NICHT_BERECHENBAR in (mittel1, mittel2):
        return "prompt1"
    # Runden, weil der Computer bei Kommazahlen winzige Rechenfehler macht
    return "prompt2" if round(mittel2, 9) > round(mittel1, 9) else "prompt1"


def prompttest(laeufe, nachrichten, labels, ordner=ORDNER):
    ergebnisse = [lauf_auswerten(lauf, nachrichten, labels, ordner) for lauf in laeufe]
    if len(ergebnisse) == 1:
        return None
    (werte1, kennungen1), (werte2, kennungen2) = ergebnisse
    if kennungen1 != kennungen2:
        sys.exit("Abbruch: Die beiden Läufe enthalten nicht dieselben Nachrichten.")
    mittel1, mittel2, ausgelassen = durchschnitt(werte1, werte2)
    fassung = prompt_waehlen(mittel1, mittel2)
    print(f"\nMittlerer F1-Wert: prompt1 {zahl(mittel1)}, prompt2 {zahl(mittel2)}")
    print("Nicht im Mittelwert:", ", ".join(ausgelassen) or "keins")
    print("Es gilt:", fassung)
    return fassung


if __name__ == "__main__":
    if sys.argv[1:] not in (["prompt1"], ["prompt1", "prompt2"]):
        sys.exit("Abbruch: Bitte prompt1 oder prompt1 prompt2 angeben.")
    prompttest(sys.argv[1:], *mappe_lesen(MAPPE, ANZAHL_NACHRICHTEN))
