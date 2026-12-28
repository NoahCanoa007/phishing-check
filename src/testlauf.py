"""Auswertung der Testmenge: Regeln und Sprachmodell gegen meine Labels.

Nach dem Auswertungsplan (ENTSCHEIDUNGEN.md, 2026-12-28):
- Hauptergebnis: echte Nachrichten, erster Durchlauf (test1)
- Vergleichspaare getrennt, dazu eine Auswertung ohne fünf Mails (Eintrag vom 06.12.)
- wörtlich gefundene Zitate bei allen Meldungen „vorhanden“
- test2 und test3 zeigen nur, wie stark die Antworten schwanken
Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.

Start: .venv\\Scripts\\python.exe -m src.testlauf
"""
import sys

from src.evaluate import abdeckung, durchschnitt, f1, faelle_sortieren, precision, recall
from src.ki_antwort import SCHLUESSEL
from src.llm import ORDNER
from src.messung import REGELN, zahl
from src.prompttest import belege_zaehlen
from src.rules import NICHT_VORHANDEN, VORHANDEN
from src.testmenge import einfrieren_pruefen, testmenge_lesen
from src.wiederholung import endergebnis, probleme_ausgeben

OHNE = ("K10", "K16", "K17", "K19", "K35")      # Zusatzauswertung


def regeln_antworten(nachrichten):
    """Wendet die Regeln an. Gleicher Aufbau wie beim Modell: {Kennung: {Signal: (Label, Beleg)}}"""
    return {kennung: {signal: regel(betreff, text) for signal, regel in REGELN.items()}
            for kennung, (betreff, text) in nachrichten.items()}


def kennzahlen(antworten, labels, kennungen):
    """Ausgabe: je Signal die sortierten Fälle und Precision, Recall und F1"""
    faelle, werte = {}, {"Prec.": {}, "Recall": {}, "F1": {}}
    for signal in SCHLUESSEL:
        f = faelle_sortieren({k: labels[signal][k] for k in kennungen},
                             {k: antworten[k][signal][0] for k in kennungen})
        tp, fp, fn = len(f["tp"]), len(f["fp"]), len(f["fn"])
        faelle[signal] = f
        werte["Prec."][signal] = precision(tp, fp)
        werte["Recall"][signal] = recall(tp, fn)
        werte["F1"][signal] = f1(tp, fp, fn)
    return faelle, werte


def tabellen_ausgeben(titel, verfahren, labels, kennungen):
    """Eine Tabelle je Verfahren und die Mittelwerte. Ausgabe: {Verfahren: F1-Werte}"""
    print(f"\n=== {titel} ({len(kennungen)} Nachrichten) ===")
    alle_werte = {}
    for name, antworten in verfahren.items():
        faelle, werte = kennzahlen(antworten, labels, kennungen)
        alle_werte[name] = werte
        print(f"\n{name:<20}{'TP':>4}{'FP':>4}{'FN':>4}{'TN':>4}{'Enth.':>7}{'n. b.':>7}"
              f"{'Prec.':>8}{'Recall':>8}{'F1':>7}{'Abd.':>7}")
        for signal, f in faelle.items():
            anzahlen = "".join(f"{len(f[g]):>4}" for g in ("tp", "fp", "fn", "tn"))
            print(f"{signal:<20}{anzahlen}{len(f['enthaltung']):>7}{len(f['nicht_beurteilbar']):>7}"
                  f"{zahl(werte['Prec.'][signal]):>8}{zahl(werte['Recall'][signal]):>8}"
                  f"{zahl(werte['F1'][signal]):>7}{zahl(abdeckung(f)):>7}")
    regeln, modell = alle_werte.values()
    print("\nMittelwert über die Signale")
    for kennzahl in ("Prec.", "Recall", "F1"):
        mittel_regeln, mittel_modell, ausgelassen = durchschnitt(regeln[kennzahl], modell[kennzahl])
        print(f"  {kennzahl:<7} Regeln {zahl(mittel_regeln)}, Modell {zahl(mittel_modell)}, "
              f"nicht dabei: {', '.join(ausgelassen) or 'keins'}")
    return {name: werte["F1"] for name, werte in alle_werte.items()}


def zielsignal(nummer, labels):
    """Das einzige Signal, bei dem A „nicht vorhanden“ und B „vorhanden“ ist."""
    anders = [s for s in SCHLUESSEL if labels[s][nummer + "A"] != labels[s][nummer + "B"]]
    if (len(anders) != 1 or labels[anders[0]][nummer + "A"] != NICHT_VORHANDEN
            or labels[anders[0]][nummer + "B"] != VORHANDEN):
        sys.exit(f"Abbruch: Beim Paar {nummer} passen die Labels nicht zu einem Zielsignal.")
    return anders[0]


def paar_erkannt(nummer, signal, antworten):
    """Eine Enthaltung bei A reicht nicht."""
    return (antworten[nummer + "A"][signal][0] == NICHT_VORHANDEN
            and antworten[nummer + "B"][signal][0] == VORHANDEN)


def paare_ausgeben(verfahren, labels, kennungen):
    """Ausgabe: {Verfahren: Anzahl erkannter Paare}"""
    nummern = sorted({k[:-1] for k in kennungen if k.startswith("V")})
    vollstaendig = [n for n in nummern if n + "A" in kennungen and n + "B" in kennungen]
    print(f"\n=== Vergleichspaare ({len(vollstaendig)}) ===")
    if len(vollstaendig) < len(nummern):
        print("Unvollständig, nicht gewertet:", " ".join(set(nummern) - set(vollstaendig)))
    erkannt = dict.fromkeys(verfahren, 0)
    for nummer in vollstaendig:
        signal = zielsignal(nummer, labels)
        texte = []
        for name, antworten in verfahren.items():
            ja = paar_erkannt(nummer, signal, antworten)
            erkannt[name] += ja
            texte.append(f"{name} {'erkannt' if ja else 'nicht erkannt'}")
        print(f"  {nummer} ({signal}): {', '.join(texte)}")
    print("Erkannt:", ", ".join(f"{name} {n}" for name, n in erkannt.items()))
    return erkannt


def schwankung_ausgeben(durchlaeufe, labels, kennungen):
    """Wie oft geben alle Durchläufe dasselbe Label? Ausgabe: {Signal: Anzahl gleicher Fälle}"""
    print(f"\n=== Schwankung über {len(durchlaeufe)} Durchläufe ({len(kennungen)} echte Nachrichten) ===")
    print(f"{'Warnsignal':<20}{'gleich':>8}" + "".join(f"{'F1 ' + l:>10}" for l in durchlaeufe))
    werte = {l: kennzahlen(a, labels, kennungen)[1]["F1"] for l, a in durchlaeufe.items()}
    gleich = {}
    for signal in SCHLUESSEL:
        gleich[signal] = sum(len({a[k][signal][0] for a in durchlaeufe.values()}) == 1
                             for k in kennungen)
        print(f"{signal:<20}{gleich[signal]:>8}"
              + "".join(f"{zahl(werte[l][signal]):>10}" for l in durchlaeufe))
    return gleich


def testlauf_auswerten(nachrichten, labels, ordner=ORDNER):
    """Gibt alle Tabellen aus. Es zählen nur gesendete, also freigegebene Nachrichten."""
    laeufe = [l for l in ("test1", "test2", "test3") if (ordner / l / "stand.json").exists()]
    if "test1" not in laeufe:
        sys.exit("Abbruch: Der erste Durchlauf test1 fehlt noch.")
    durchlaeufe = {lauf: endergebnis(lauf, ordner) for lauf in laeufe}
    modell = durchlaeufe["test1"]                       # immer der erste, nie der beste
    gesendet = {k: nachrichten[k] for k in modell}
    verfahren = {"Regeln": regeln_antworten(gesendet), "Modell": modell}
    print(f"Ausgewertet: {len(gesendet)} von {len(nachrichten)} Nachrichten, "
          f"{len(nachrichten) - len(gesendet)} nicht freigegeben")

    echte = [k for k in gesendet if not k.startswith("V")]
    ergebnis = {"F1": tabellen_ausgeben("Hauptergebnis: echte Nachrichten", verfahren, labels, echte)}
    ohne = [k for k in echte if k not in OHNE]
    if len(ohne) < len(echte):
        tabellen_ausgeben("Zusätzlich ohne " + " ".join(OHNE), verfahren, labels, ohne)
    ergebnis["Paare"] = paare_ausgeben(verfahren, labels, set(gesendet))

    print("\n=== Belege (alle Meldungen „vorhanden“) ===")
    for name, antworten in verfahren.items():
        meldungen, gefunden, leer = belege_zaehlen(antworten, nachrichten)
        print(f"  {name}: {gefunden} von {meldungen} Zitaten wörtlich gefunden, {leer} ohne Beleg")
    if len(durchlaeufe) > 1:
        ergebnis["gleich"] = schwankung_ausgeben(durchlaeufe, labels, echte)
    for lauf in laeufe:
        probleme_ausgeben(lauf, ordner)
    return ergebnis


if __name__ == "__main__":
    einfrieren_pruefen()
    testmenge, meine_labels, _freigegeben = testmenge_lesen()
    testlauf_auswerten(testmenge, meine_labels)
