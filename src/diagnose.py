"""Diagnose: An welchem Schritt scheitert eine Regel?

Liest nur die Entwicklungsmappe und ändert sie nicht. Für jeden falschen Fall
nennt das Programm nur Signal, Kennung und Schritt, nie Mailtext. Alle
Ausgabetexte stehen fest in dieser Datei.

Die Diagnose benutzt die Bausteine aus rules.py. Sie ändert keine Regel und
kein Ergebnis, sie schaut nur nach, welche Bausteine gefunden wurden.

Start: .venv\\Scripts\\python.exe -m src.diagnose
"""
import re
import sys
from collections import Counter
from typing import NamedTuple

from openpyxl import load_workbook

from src import rules
from src.evaluate import faelle_sortieren
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, REGELN, mappe_lesen, regeln_anwenden


class Ort(NamedTuple):
    """Ein Satz und was die Diagnose über seine Umgebung wissen muss."""
    satz: str
    davor: str       # der Satz davor
    umfeld: list     # der Satz und seine Nachbarn
    feld: str        # der ganze Text, beim Betreff ""


# Jeder Schritt ist ein Paar (Rang, Text). Je höher der Rang, desto weiter ist
# die Regel gekommen. Bei mehreren Sätzen zählt der Satz mit dem höchsten Rang.


# --- Die Sätze finden, um die es geht ---

def beleg_suchen(feld, beleg):
    """Gibt (start, ende) meines Belegs im Feld zurück oder None.

    Leerzeichen und Zeilenumbrüche dürfen sich unterscheiden.
    """
    if not beleg.strip():
        return None
    fund = re.search(r"\s+".join(re.escape(wort) for wort in beleg.split()), feld)
    return fund.span() if fund else None


def orte_finden(betreff, text, beleg):
    """Teilt die Mail in Sätze: (Orte mit meinem Beleg, alle anderen Orte)."""
    mit_beleg, andere = [], []
    # Zum Betreff gehören die ersten drei Sätze des Textes, wie bei Drohung (D4)
    erste_saetze = [s for s in rules.saetze_finden(text) if not rules.ist_nur_anrede(s)][:3]
    for feld in (betreff, text):
        if feld == rules.BETREFF_NICHT_SICHTBAR:
            continue
        stelle = beleg_suchen(feld, beleg)
        saetze = rules.saetze_finden(feld)
        position = 0
        for nummer, satz in enumerate(saetze):
            start = feld.find(satz, position)
            position = start + len(satz)
            if feld is text:
                umfeld = saetze[max(0, nummer - 1):nummer + 2]
            else:
                umfeld = saetze + erste_saetze
            davor = saetze[nummer - 1] if nummer > 0 else ""
            ort = Ort(satz, davor, umfeld, feld if feld is text else "")
            if stelle and start < stelle[1] and position > stelle[0]:
                mit_beleg.append(ort)
            else:
                andere.append(ort)
    return mit_beleg, andere


# --- 1 Zeitdruck ---

# Ausnahmen der Regel. Probe: Meldet die Regel "vorhanden", sobald das Wort fehlt?
ZEITDRUCK_AUSNAHMEN = [
    ("verneint mit „nicht“", re.compile(r"\bnicht\b", re.IGNORECASE)),
    ("„ab sofort“", re.compile(r"\bab\b", re.IGNORECASE)),
    ("„dringend empfehlen“", re.compile(r"\b(?:zu\s+)?(?:empfehle|empfehlen|empfiehlt|empfohlen)\b", re.IGNORECASE)),
    ("früherer Versand", re.compile(r"\b(?:verschickt|gesendet|versendet|abgeschickt)\b", re.IGNORECASE)),
]
FRISTZAHL = r"(?:\d+|" + "|".join(rules.ZAHLWOERTER) + r")"
DRAENGENDES_WORT = re.compile(r"\b(?:sofort|umgehend|unverzüglich|dringend)\w*", re.IGNORECASE)
ZEITDRUCK_ARTEN = [
    ("Frist mit Zahl in unbekannter Form",
     rules.suchmuster(r"(?<!\w)" + FRISTZAHL + r"[\s-]*(?:h|Std|Stunden?|Tag(?:e|en)?|Minuten?|Werktag(?:e|en)?)(?!\w)")),
    ("Wort aus der Liste in unbekannter Form",
     rules.suchmuster(r"(?:sofort|umgehend|unverzüglich|dringend|dringlich|letzte[mnrs]?(?!\w))")),
    ("Wendung mit „heute“, „morgen“ oder Tageszeit fehlt in der Liste",
     rules.suchmuster(r"(?<!\w)(?:heut\w*|morg\w*|Abend\w*|Mitternacht|Nacht)(?!\w)")),
    ("Wochentag oder Datum als Frist",
     rules.suchmuster(r"(?<!\w)(?:Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag|\d{1,2}\.\s?(?:\d{1,2}\.|"
                      + rules.MONAT.pattern + "))")),
]


def zeitdruck_schritt(ort, beleg):
    """Warum hat die Regel in diesem Satz keinen Zeitdruck gefunden?"""
    def meldet(satz):
        return rules.zeitdruck("", satz)[0] == rules.VORHANDEN

    for name, muster in ZEITDRUCK_AUSNAHMEN:
        if muster.search(ort.satz) and meldet(muster.sub(" ", ort.satz)):
            return 3, "durch Ausnahme verworfen: " + name
    for fund in DRAENGENDES_WORT.finditer(ort.satz):
        if rules.beschreibt_nur(ort.satz, fund.start(), fund.end()):
            return 3, "durch Ausnahme verworfen: Wort beschreibt nur Angebot, Absender oder Situation"
    for muster in rules.FRIST_GUELTIG + [rules.FRIST_IN]:
        fund = muster.search(ort.satz)
        if fund and rules.frist_ist_kurz(fund.group("zahl"), fund.group("einheit")):
            return 2, "Frist gefunden, aber keine Handlung des Empfängers dazu erkannt"
    if meldet(re.sub(r"\b" + FRISTZAHL + r"\b", "1", ort.satz, flags=re.IGNORECASE)):
        return 2, "Frist gefunden, aber länger als 48 Stunden"
    for name, muster in ZEITDRUCK_ARTEN:
        if muster.search(beleg or ort.satz):
            return 1, "nicht gefunden: " + name
    return 0, "nicht gefunden: kein Wort aus der Liste"


# --- 2 Drohung ---

DROHUNG_WORT = rules.suchmuster(
    r"(?<!\w)(?:" + rules.GESPERRT + "|" + rules.SPERREN + r"|[\w-]*" + rules.SPERRUNG
    + r"|verfall\w*|verfäll\w*|erlischt|erlöschen|verlier\w*|verloren|Verlust|abgebrochen|storniert"
    r"|nicht bearbeitet|nicht mehr|rechtlich\w*|kündigen)")
VERBINDUNGEN = [
    rules.SONST, rules.UM_VERHINDERN, rules.UM_DAS_VERHINDERN, rules.UM_ZU_BEHALTEN, rules.ZUM_BEHEBEN,
    rules.ERST_WENN, rules.OHNE_DEINE, rules.KEINE_RUECKMELDUNG, *rules.UM_DIESE_VERHINDERN.values(),
    *rules.OHNE_ZU_HANDELN,
]


def hat_verbindung(satz):
    """Steht im Satz eine Verbindung wie "sonst" oder "wenn du nicht ..."?"""
    if any(muster.search(satz) for muster in VERBINDUNGEN):
        return True
    if any(rules.verlangt_durch_bedingung(teil) for teil in satz.split(",")):
        return True
    return bool(re.search(r"\b(?:wenn|falls|damit)\b", satz, re.IGNORECASE) and rules.VERNEINUNG.search(satz))


def drohung_schritt(ort, beleg):
    """Fehlt der Nachteil, die Verbindung oder die Aufforderung?"""
    nachteile = rules.nachteile_finden(rules.kommas_ergaenzen(ort.satz), ort.davor)
    if not nachteile:
        for gruppe, muster in rules.NACHTEILE:
            if gruppe == "erst wenn":       # ohne "erst" ist das nur ein normaler Vorgang
                continue
            fund = muster.search(ort.satz)
            if fund:
                anfang, schluss = rules.satzteil_grenzen(ort.satz, fund.start(), fund.end())
                satzteil = ort.satz[anfang:schluss]
                if rules.WARTUNG.search(satzteil):
                    return 2, "durch Ausnahme verworfen: Wartung"
                if gruppe == "gebühr" and rules.KEINE_STRAFE.search(satzteil):
                    return 2, "durch Ausnahme verworfen: Preiserhöhung oder Gebühr, die wegfällt"
                return 2, "durch Ausnahme verworfen: „wenn“, „falls“ oder „sollte“ vor dem Nachteil"
        if any(muster.search(ort.satz) for _, muster, _ in rules.NACHTEILE_MIT_ER):
            return 2, "Nachteil mit „es“ gefunden, aber unklar, worum es geht"
        if DROHUNG_WORT.search(ort.satz):
            return 1, "kein Nachteil gefunden: bekanntes Wort in unbekannter Satzform"
        return 0, "kein Nachteil gefunden: kein bekanntes Wort"

    offene = [nachteil for nachteil in nachteile if not nachteil[3]]
    if not offene:
        return 3, "durch Ausnahme verworfen: Nachteil ist verneint"
    gefunden = f"Nachteil gefunden (Gruppe {offene[0][2]}), "
    verbindung = any(hat_verbindung(satz) for satz in ort.umfeld)
    aufforderung = any(rules.hat_aufforderung(satz) for satz in ort.umfeld)
    if verbindung and aufforderung:
        return 5, gefunden + "Verbindung und Aufforderung da, aber sie passen nach der Regel nicht zusammen"
    if verbindung:
        return 4, gefunden + "aber keine Aufforderung"
    if aufforderung:
        return 4, gefunden + "aber keine Verbindung"
    return 4, gefunden + "aber keine Verbindung und keine Aufforderung"


# --- 3 Dateneingabe oder Login ---

ALLE_TAETIGKEITEN = (rules.TAETIGKEITEN + rules.ANTWORTEN + rules.WAEHLEN + rules.ANMELDEN + rules.EINLOGGEN
                     + rules.REGISTRIEREN + rules.AUTHENTIFIZIEREN + rules.KONTO_ERSTELLEN)
# Aus jeder Tätigkeit: Befehl, Grundform, Form mit "zu", Partizip und Hauptwort
TAETIGKEIT_WORT = rules.suchmuster(
    "|".join(t[0] for t in ALLE_TAETIGKEITEN)
    + r"|(?<!\w)(?:" + "|".join("|".join(t[2:]) for t in ALLE_TAETIGKEITEN) + r")(?!\w)")
EIGENES = rules.suchmuster(rules.EIGENE_DATEN + "|" + rules.EIGENES_KONTO + "|" + rules.ZUGANG
                           + "|" + rules.MEINER + " " + rules.ADJEKTIV + rules.DATEN)
IRGENDWELCHE_DATEN = rules.suchmuster(rules.DATEN + "|" + rules.DOKUMENT)


def warum_keine_aufforderung(satz, start, ende, art):
    """Nennt die Ausnahme, wegen der ein Fund nicht als Aufforderung zählt."""
    davor = satz[satz.rfind(",", 0, start) + 1:start]
    if rules.BEDINGUNG.search(davor):
        return "„wenn“ oder „falls“ davor"
    if art == "befehl" and rules.FESTSTELLUNG.match(davor):
        return "Feststellung („mit dem Klick …“)"
    if art == "kurz" and rules.KEINE_KURZFORM.search(davor + satz[start:ende]):
        return "Person oder „können“ im Satz"
    if art == "passiv" and rules.DURCH_UNS.search(satz[start:ende]):
        return "„durch uns“"
    return "verneint"


def login_schritt(ort, beleg):
    """Fehlt die Tätigkeit, fehlen die Daten, oder griff eine Ausnahme?"""
    satz = ort.satz
    schritte = []
    # Buttons mit offenem Bezug blendet die Regel aus (L6)
    if ort.feld:
        for start, ende in rules.button_zeilen(ort.satz, ort.feld):
            if rules.BUTTON_UNKLAR.fullmatch(ort.satz[start:ende]):
                satz = rules.ausblenden(satz, start, ende)
                schritte.append((3, "Button gefunden, aber offen, worum es geht"))

    for art, muster in rules.LOGIN_AUFFORDERUNGEN:
        for fund in muster.finditer(satz):
            grund = warum_keine_aufforderung(satz, fund.start(), fund.end(), art)
            schritte.append((5, "durch Ausnahme verworfen: " + grund))
    for liste, bezug in rules.LOGIN_MIT_BEZUG:
        for art, muster in liste:
            for fund in muster.finditer(satz):
                start, ende = fund.span()
                if rules.bezug_ergaenzen(satz, start, ende, bezug):
                    grund = warum_keine_aufforderung(satz, start, ende, art)
                    schritte.append((5, "durch Ausnahme verworfen: " + grund))
                elif (rules.VERANSTALTUNG.search(satz) or rules.TEILNEHMEN.search(satz)
                      or rules.ZWECK.search(satz[start:ende])):
                    schritte.append((4, "„anmelden“ gefunden, aber als Veranstaltung gewertet"))
                else:
                    schritte.append((4, "„anmelden“ oder „registrieren“ gefunden, aber kein Bezug zu Konto oder Portal"))
    if schritte:
        return max(schritte)

    taetigkeit = TAETIGKEIT_WORT.search(satz)
    if taetigkeit and EIGENES.search(satz):
        return 2, "Tätigkeit und eigene Daten da, aber Satzform unbekannt"
    if taetigkeit and IRGENDWELCHE_DATEN.search(satz):
        return 2, "Tätigkeit und Daten da, aber ohne „deine“ oder „Ihre“"
    if taetigkeit:
        return 1, "Tätigkeit da, aber keine bekannten Daten und kein Zugang"
    if EIGENES.search(satz) or IRGENDWELCHE_DATEN.search(satz):
        return 1, "Daten oder Zugang da, aber keine bekannte Tätigkeit"
    return 0, "keine bekannte Tätigkeit und keine bekannten Daten"


# --- 4 Unpersönliche Anrede ---

def anrede_diagnose(text, beleg):
    """Wurde die Anrede nicht gefunden oder als persönlich gewertet?"""
    if rules.anreden_finden(text):
        return "Anrede gefunden, aber wegen eines Namens als persönlich gewertet"
    stelle = beleg_suchen(text, beleg)
    if stelle is None:
        return "keine Anrede gefunden, Beleg nicht im Text gefunden"
    davor = text[:stelle[0]]
    volle_zeilen = [zeile for zeile in davor.splitlines()[:-1] if zeile.strip()]
    if davor.endswith("\n"):
        volle_zeilen = [zeile for zeile in davor.splitlines() if zeile.strip()]
    if len(volle_zeilen) >= rules.ANREDE_MAX_ZEILEN:
        return "keine Anrede gefunden: Sie steht nach der fünften Zeile"
    if davor and not davor.endswith("\n"):
        return "keine Anrede gefunden: Sie steht nicht am Zeilenanfang"
    return "keine Anrede gefunden: Begrüßung in unbekannter Form"


# --- 5 Gewinn oder Belohnung ---

VORTEIL = rules.suchmuster(rules.PREIS + "|" + rules.PRAEMIE.pattern)
GEWINN_WORT = rules.suchmuster(r"(?<!\w)\w*(?:gewinn|gewonnen|verlos)\w*")


def gewinn_schritt(ort, beleg):
    """Fehlt der Vorteil, die Handlung, oder griff eine Ausnahme?"""
    pruefsatz = rules.gewinn_pruefsatz(ort.satz)
    treffer = rules.gewinn_stellen(pruefsatz)
    if treffer:
        if all(rules.ist_verneint(pruefsatz, stellen) for stellen in treffer):
            return 4, "durch Ausnahme verworfen: verneint"
        return 4, "durch Ausnahme verworfen: Vorgang gilt als erledigt"
    if rules.gewinn_stellen(ort.satz):
        return 4, "durch Ausnahme verworfen: Betrag gilt als Kosten"

    if rules.RUECKERSTATTUNG.search(pruefsatz):
        return 3, "Rückerstattung oder Guthaben da, aber nicht als abrufbereit erkannt"
    if rules.FOERDERUNG.search(pruefsatz):
        return 3, "Förderung da, aber keine Aufforderung zum Beantragen erkannt"
    ausloeser = [GEWINN_WORT, rules.HANDLUNG, rules.ANGEBOT]
    if VORTEIL.search(pruefsatz):
        if any(muster.search(pruefsatz) for muster in ausloeser):
            return 3, "Vorteil da, aber Handlung oder Satzform passt nicht"
        if any(muster.search(satz) for satz in ort.umfeld for muster in ausloeser):
            return 3, "Vorteil und Handlung stehen in verschiedenen Sätzen"
        return 2, "Vorteil da, aber kein Gewinnwort und keine Handlung"
    if any(muster.search(pruefsatz) for muster in ausloeser):
        return 1, "Gewinnwort oder Handlung da, aber kein bekannter Vorteil"
    return 0, "kein bekannter Vorteil und kein Gewinnwort"


# --- 6 Rechtschreibung ---

# Woran man die Fehlerart im Beleg erkennen kann. Das ist nur eine Vermutung.
FEHLERARTEN = [
    ("Leerzeichen vor einem Satzzeichen", re.compile(r"\w\s+[.,;:!?](?!\.)")),
    ("fehlendes Leerzeichen nach einem Satzzeichen", re.compile(r"[^\W\d_][,;!?][^\W\d_]|[a-zäöüß]{2}[.:][A-ZÄÖÜ]")),
    ("mehrere Satzzeichen hintereinander", re.compile(r"[!?]{2,}|,,|(?<!\.)\.\.(?!\.)")),
    ("zusammengeklebte Wörter", re.compile(r"[a-zäöüß]{2}[A-ZÄÖÜ][a-zäöüß]")),
    ("fehlendes Komma vor einem Nebensatz", re.compile(
        r"[^\W\d_]\s+(?:dass|weil|wenn|ob|obwohl|damit|falls|sobald|bevor|nachdem|sodass)\b")),
    ("fehlendes Komma vor „sondern“ oder „um … zu“", re.compile(r"[^\W\d_]\s+(?:sondern\b|um\s.*\bzu)")),
    ("fehlender Bindestrich", re.compile(
        r"\b(?:E-Mail|PDF|QR|SMS|PIN|TAN|SEPA|USB|ID|WLAN|SIM|EC|IBAN|Online|Euro|Faktor)\s+[A-ZÄÖÜ]|\bE Mail")),
    ("Punkt bei einer Abkürzung fehlt", re.compile(r"\b(?:bzw|ca|evtl|ggf|etc|zzgl|usw|Nr|inkl|Std|max|z\.\s?B|d\.\s?h|u\.\s?a|v\.\s?a)(?![\w.])")),
    ("„sie“ oder „ihr“ klein geschrieben, falls als Anrede gemeint", re.compile(r"\b(?:sie|ihnen|ihre?[nmrs]?)\b")),
    ("Hauptwort klein geschrieben", re.compile(
        r"\b(?:[Dd]er|[Dd]ie|[Dd]as|[Dd]en|[Dd]em|[Dd]eine?[nmrs]?|Ihre?[nmrs]?|[Ee]ine?[nmrs]?)\s+[a-zäöü]\w+[.,!?]?$")),
]


def fehlerart(beleg):
    """Leitet die Fehlerart aus dem Beleg ab, wenn das möglich ist."""
    arten = [name for name, muster in FEHLERARTEN if muster.search(beleg)]
    if arten:
        return "Fehlerart vermutlich: " + " oder ".join(arten)
    if len(beleg.split()) == 1:
        return "Fehlerart vermutlich: ein einzelnes Wort falsch geschrieben"
    return "Fehlerart nicht ableitbar"


# --- Alles zusammen ---

SCHRITTE = {
    "Zeitdruck": zeitdruck_schritt,
    "Drohung": drohung_schritt,
    "Dateneingabe/Login": login_schritt,
    "Gewinn": gewinn_schritt,
}


def uebersehen_erklaeren(signal, betreff, text, beleg):
    """Nennt den Schritt, an dem die Regel ein vorhandenes Signal übersieht.

    Ausgabe: (Schritt, Zusatz). Der Zusatz ist oft leer.
    """
    if signal == "Rechtschreibung":
        return fehlerart(beleg), ""
    if signal == "Anrede":
        return anrede_diagnose(text, beleg), ""

    mit_beleg, andere = orte_finden(betreff, text, beleg)
    schritt = SCHRITTE[signal]
    if not mit_beleg:
        # Ohne Fundstelle hilft der Beleg nicht weiter: ganze Mail prüfen
        rang, erklaerung = max((schritt(ort, "") for ort in andere), default=(0, "Mail ist leer"))
        return erklaerung, "ganze Mail geprüft, Beleg nicht gefunden"
    rang, erklaerung = max(schritt(ort, beleg) for ort in mit_beleg)
    rang_andere, erklaerung_andere = max((schritt(ort, "") for ort in andere), default=(0, ""))
    if rang_andere > rang:
        return erklaerung, "an anderer Stelle: " + erklaerung_andere
    return erklaerung, ""


def fehlalarm_erklaeren(signal, betreff, text):
    """Nennt, was die Regel bei einem Fehlalarm ausgelöst hat."""
    beleg = REGELN[signal](betreff, text)[1]
    mit_beleg, _ = orte_finden(betreff, text, beleg)
    if signal == "Rechtschreibung":
        return "ausgelöst durch ein Fehlermuster", fehlerart(beleg)
    if signal == "Drohung":
        gruppen = [n[2] for ort in mit_beleg for n in rules.nachteile_finden(rules.kommas_ergaenzen(ort.satz), ort.davor)]
        return "ausgelöst durch einen Nachteil", "Gruppe " + gruppen[0] if gruppen else ""
    if signal != "Zeitdruck":
        return "ausgelöst durch einen Treffer im Text oder Betreff", ""

    if re.search(r"(?:Stunden?|Tag(?:e|en)?|Minuten?|gültig)$", beleg, re.IGNORECASE):
        art = "Frist mit Zahl"
    elif beleg.lower().startswith("letzte"):
        art = "„letzte Chance“ oder „letzte Erinnerung“"
    elif re.search(r"heut|morg", beleg, re.IGNORECASE):
        art = "feste Wendung mit „heute“ oder „morgen“"
    else:
        art = "drängendes Wort"
    # Bei den meisten Wendungen prüft die Regel nicht, ob der Empfänger etwas tun soll.
    # Das zeigt der Zusatz.
    if any(rules.hat_aufforderung(ort.satz) for ort in mit_beleg):
        return "ausgelöst durch: " + art, "im selben Satz steht eine Aufforderung"
    return "ausgelöst durch: " + art, "im selben Satz keine Aufforderung erkannt"


def belege_lesen(pfad):
    """Liest meine Belege. Ausgabe: {(Warnsignal, Kennung): Beleg}"""
    mappe = load_workbook(pfad, read_only=True, data_only=True)
    # Blatt "Labels": C = Kennung, D = Warnsignal, E = Label, F = Beleg
    zeilen = mappe["Labels"].iter_rows(min_row=7, min_col=3, max_col=6, values_only=True)
    if next(zeilen, None) != ("Kennung", "Warnsignal", "Label", "Wörtlicher Beleg"):
        sys.exit("Abbruch: Das Blatt Labels ist anders aufgebaut als erwartet.")
    belege = {(signal, kennung): str(beleg or "") for kennung, signal, _, beleg in zeilen}
    mappe.close()
    return belege


def diagnose(pfad, anzahl):
    """Gibt für jeden falschen Fall Signal, Kennung und Schritt aus."""
    nachrichten, labels = mappe_lesen(pfad, anzahl)      # prüft auch den Aufbau der Mappe
    belege = belege_lesen(pfad)
    ergebnisse = regeln_anwenden(nachrichten)

    for signal in REGELN:
        faelle = faelle_sortieren(labels[signal], ergebnisse[signal])
        print(f"\n{signal}: {len(faelle['fn'])} übersehen, {len(faelle['fp'])} Fehlalarme")
        anzahl_je_schritt = Counter()
        for art in ("fn", "fp"):
            for kennung in faelle[art]:
                betreff, text = nachrichten[kennung]
                try:
                    if art == "fn":
                        schritt, zusatz = uebersehen_erklaeren(signal, betreff, text, belege[signal, kennung])
                    else:
                        schritt, zusatz = fehlalarm_erklaeren(signal, betreff, text)
                except Exception as fehler:
                    schritt, zusatz = f"Diagnose abgestürzt ({type(fehler).__name__})", ""
                if kennung in faelle["enthaltung"]:
                    zusatz = "Regel hat sich enthalten" + ("; " + zusatz if zusatz else "")
                name = "übersehen" if art == "fn" else "Fehlalarm"
                print(f"  {kennung:<5} {name}: {schritt}" + (f" [{zusatz}]" if zusatz else ""))
                anzahl_je_schritt[f"{name}: {schritt}"] += 1
        if anzahl_je_schritt:
            print("  Zusammengefasst:")
            for schritt, haeufigkeit in anzahl_je_schritt.most_common():
                print(f"    {haeufigkeit}x {schritt}")


if __name__ == "__main__":
    diagnose(MAPPE, ANZAHL_NACHRICHTEN)
