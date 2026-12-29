"""Prompt-Test: Wie gut ist eine Prompt-Fassung in der Entwicklungsmenge?

Mit zwei Läufen wird entschieden, welche Fassung gilt: die mit dem höheren mittleren
F1-Wert, bei Gleichstand der erste Prompt (ENTSCHEIDUNGEN.md, 2026-12-28).
Es zählen nur die gesendeten, also freigegebenen Nachrichten, auch bei den Regeln.
Gezeigt werden je Signal die Zahlen für Modell und Regeln, die Kennungen, bei denen das
Modell anders entscheidet als mein Label, und die Belege, die nicht wörtlich vorkommen.
Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.prompttest prompt1
       .venv\\Scripts\\python.exe -m src.prompttest prompt1 prompt2
"""
import sys

from src.evaluate import NICHT_BERECHENBAR, durchschnitt, f1, faelle_sortieren
from src.evidence import beleg_vorhanden
from src.llm import ORDNER
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen, regeln_anwenden, zahl
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN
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


def belege_sortieren(antworten, nachrichten):
    """Sortiert alle Meldungen „vorhanden“ danach, ob ihr Zitat wörtlich vorkommt.

    Ausgabe: {Gruppe: [(Warnsignal, Kennung)]}, das Zitat selbst kommt nicht hinein
    """
    gruppen = {"gefunden": [], "nicht gefunden": [], "ohne Beleg": []}
    for kennung, signale in antworten.items():
        for signal, (label, beleg) in signale.items():
            if label != VORHANDEN:
                continue
            if beleg.strip() == "":
                gruppe = "ohne Beleg"
            # Betreff und Text einzeln prüfen: Ein Zitat stammt aus genau einem Feld
            elif any(beleg_vorhanden(beleg, feld) for feld in nachrichten[kennung]):
                gruppe = "gefunden"
            else:
                gruppe = "nicht gefunden"
            gruppen[gruppe].append((signal, kennung))
    return gruppen


def belege_zaehlen(antworten, nachrichten):
    """Ausgabe: (alle Meldungen „vorhanden“, davon wörtlich gefunden, davon ohne Beleg)"""
    gruppen = belege_sortieren(antworten, nachrichten)
    return (sum(len(liste) for liste in gruppen.values()),
            len(gruppen["gefunden"]), len(gruppen["ohne Beleg"]))


def abweichungen(labels, ergebnisse):
    """Wo entscheidet das Modell anders als mein Label? Für ein Warnsignal.

    Eingabe: zwei Wörterbücher {Kennung: Label}
    Ausgabe: {Art der Abweichung: [Kennungen]}, nur Arten, die vorkommen
    """
    namen = {
        (NICHT_VORHANDEN, VORHANDEN): "Fehlalarm",
        (VORHANDEN, NICHT_VORHANDEN): "übersehen",
        (VORHANDEN, NICHT_BEURTEILBAR): "Enthaltung, mein Label „vorhanden“",
        (NICHT_VORHANDEN, NICHT_BEURTEILBAR): "Enthaltung, mein Label „nicht vorhanden“",
        (NICHT_BEURTEILBAR, VORHANDEN): "mein Label „nicht beurteilbar“, Modell „vorhanden“",
        (NICHT_BEURTEILBAR, NICHT_VORHANDEN):
            "mein Label „nicht beurteilbar“, Modell „nicht vorhanden“",
    }
    gruppen = {}
    for kennung, ergebnis in ergebnisse.items():
        if labels[kennung] != ergebnis:
            gruppen.setdefault(namen[labels[kennung], ergebnis], []).append(kennung)
    return gruppen


def lauf_auswerten(lauf, nachrichten, labels, ordner):
    """Gibt die Tabelle für einen Lauf aus. Ausgabe: (F1-Werte, Kennungen)"""
    antworten = endergebnis(lauf, ordner)
    ki = {s: {k: signale[s][0] for k, signale in antworten.items()} for s in REGELN}
    werte, faelle_ki = f1_werte(labels, ki)
    regeln, faelle_regeln = f1_werte(
        labels, regeln_anwenden({k: nachrichten[k] for k in antworten}))

    print(f"\nLauf {lauf} ({len(antworten)} Nachrichten)")
    print(f"{'Warnsignal':<20}{'':<8}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'Enth.':>7}{'n. b.':>7}"
          f"{'F1':>7}")
    for signal in REGELN:
        for name, faelle, f1_zahlen in (("Modell", faelle_ki, werte),
                                        ("Regeln", faelle_regeln, regeln)):
            f = faelle[signal]
            anzahlen = "".join(f"{len(f[g]):>4}" for g in ("tp", "fp", "fn", "tn"))
            print(f"{signal if name == 'Modell' else '':<20}{name:<8}{anzahlen}"
                  f"{len(f['enthaltung']):>7}{len(f['nicht_beurteilbar']):>7}"
                  f"{zahl(f1_zahlen[signal]):>7}")
    mittel_ki, mittel_regeln, ausgelassen = durchschnitt(werte, regeln)
    print(f"Mittlerer F1-Wert: Modell {zahl(mittel_ki)}, Regeln {zahl(mittel_regeln)}")
    print("Nicht im Mittelwert:", ", ".join(ausgelassen) or "keins")
    print("Enth. = Enthaltungen, n. b. = mein Label ist „nicht beurteilbar“ (zählt nicht mit)")

    print("\nModell entscheidet anders als mein Label")
    for signal in REGELN:
        gruppen = abweichungen(labels[signal], ki[signal])
        print(f"  {signal}: {sum(len(liste) for liste in gruppen.values())}")
        for art, kennungen in gruppen.items():
            print(f"    {art}: {' '.join(kennungen)}")

    belege = belege_sortieren(antworten, nachrichten)
    print(f"\nBelege des Modells: {len(belege['gefunden'])} von "
          f"{sum(len(liste) for liste in belege.values())} wörtlich gefunden")
    for gruppe in ("nicht gefunden", "ohne Beleg"):
        print(f"  {gruppe}: {len(belege[gruppe])}")
        for signal, kennung in belege[gruppe]:
            print(f"    {signal}: {kennung}")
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
