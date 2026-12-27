"""Regel-Engine: Warnsignale im Text mit festen Regeln erkennen.

Pro Warnsignal gibt es eine Funktion. Jede Funktion bekommt Betreff und
Nachrichtentext als zwei getrennte Werte und gibt ein Paar (label, beleg)
zurück.

- label: einer der drei Werte unten (VORHANDEN, NICHT_VORHANDEN, NICHT_BEURTEILBAR)
- beleg: ein kurzes Zitat aus genau einem Feld (Betreff oder Text), sonst ""

Die Definitionen stehen in WARNSIGNALE.md, die Festlegung von Eingabe,
Ausgabe und Reihenfolge in ENTSCHEIDUNGEN.md (2026-12-18).
"""
import re

# Die drei möglichen Labels (genau so geschrieben wie im Codebuch)
VORHANDEN = "vorhanden"
NICHT_VORHANDEN = "nicht vorhanden"
NICHT_BEURTEILBAR = "nicht beurteilbar"

# So steht ein fehlender Betreff in den Daten (siehe WARNSIGNALE.md)
BETREFF_NICHT_SICHTBAR = "[nicht sichtbar]"


# --- Hilfen für mehrere Signale ---

# Ersatzschreibweisen für Umlaute und ß (G8)
UMLAUTE = {"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}


def umlaute_erlauben(wort):
    """Macht aus einem Wort ein Suchmuster, das auch ae, oe, ue und ss findet.

    Beispiel: "Grüß" wird zu "Gr(?:ü|ue)(?:ß|ss)".
    """
    for umlaut, ersatz in UMLAUTE.items():
        wort = wort.replace(umlaut, f"(?:{umlaut}|{ersatz})")
    return wort


def suchmuster(muster):
    """Macht aus einem lesbaren Muster ein fertiges Suchmuster.

    Umlaute dürfen auch als ae, oe, ue geschrieben sein (G8), und zwischen zwei
    Wörtern darf auch ein Zeilenumbruch stehen. Groß- und Kleinschreibung ist egal.
    """
    muster = umlaute_erlauben(muster).replace(" ", r"\s+")
    return re.compile(muster, re.IGNORECASE | re.DOTALL)


# "Sie" als Anrede ist immer großgeschrieben. (?-i:...) schaltet für dieses eine
# Wort die Groß- und Kleinschreibung wieder ein, damit "sie" nicht zählt.
SIE = r"(?-i:Sie)"

# G3: Nach diesen Abkürzungen und nach einem Datum endet kein Satz
KEIN_SATZENDE = re.compile(r"(?:\b(?:Nr|Dr|Prof|Tel|Str|ca|bzw|inkl|z\.\s?B|v\.\s?a|d\.\s?h)|\d)\.$", re.IGNORECASE)

# G3: Satzzeichen, Leerzeichen, dann ein großer Buchstabe oder [ (Platzhalter),
# davor darf ein Anführungszeichen stehen. G4: Oder eine leere Zeile.
SATZGRENZE = re.compile(r"(?P<zeichen>[.!?…]+[“”\"»)]*)\s+(?=[„“\"»«‚]?[A-ZÄÖÜ\[])|\n\s*\n")


def saetze_finden(feld):
    """Teilt ein Feld in Sätze. Jeder Satz bleibt wörtlich wie im Original."""
    saetze = []
    anfang = 0
    for grenze in SATZGRENZE.finditer(feld):
        bis_hier = feld[anfang:grenze.start()] + (grenze.group("zeichen") or "")
        if grenze.group("zeichen") and KEIN_SATZENDE.search(bis_hier):
            continue
        saetze.append(bis_hier.strip())
        anfang = grenze.end()
    saetze.append(feld[anfang:].strip())
    return [satz for satz in saetze if satz != ""]


# G5: Diese Wörter verneinen eine Aussage
VERNEINUNG = re.compile(r"\b(?:nicht|niemals|nie|kein(?:e|en|em|er|es)?)\b", re.IGNORECASE)


def ist_verneint(satz, stellen):
    """Prüft, ob in einem Satzteil mit einer der Stellen eine Verneinung steht (G6).

    stellen ist eine Liste von Paaren (start, ende). Satzteile werden durch
    Kommas getrennt. Das Komma in "10,50" zählt nicht.
    """
    grenzen = [0] + [komma.end() for komma in re.finditer(r",(?!\d)", satz)] + [len(satz)]
    for teil_start, teil_ende in zip(grenzen, grenzen[1:]):
        for start, ende in stellen:
            beruehrt = start < teil_ende and ende > teil_start
            if beruehrt and VERNEINUNG.search(satz[teil_start:teil_ende]):
                return True
    return False


def kleinster_ausschnitt(satz, muster_liste):
    """Sucht das kürzeste Stück, in dem jedes Muster einmal vorkommt (G2).

    Gibt die Fundstellen als Liste von Paaren (start, ende) zurück. Fehlt ein
    Muster im Satz, ist die Liste leer.
    """
    fundstellen = [[fund.span() for fund in muster.finditer(satz)] for muster in muster_liste]
    beste = []
    beste_laenge = len(satz) + 1
    # Jede Fundstelle darf einmal der Anfang des Ausschnitts sein
    for anfang in sorted({start for liste in fundstellen for start, _ in liste}):
        stellen = []
        for liste in fundstellen:
            danach = [stelle for stelle in liste if stelle[0] >= anfang]
            if danach:
                stellen.append(danach[0])       # die nächste Fundstelle dieses Musters
        if len(stellen) < len(muster_liste):
            break                               # ab hier fehlt ein Muster
        laenge = max(ende for _, ende in stellen) - anfang
        if laenge < beste_laenge:
            beste, beste_laenge = stellen, laenge
    return beste


# --- Wortlisten und Muster für Signal 4 (Unpersönliche Anrede) ---

NAME = "[NAME]"
UNLESERLICH = "[unleserlich]"

# A2 und A3: Wörter, mit denen eine Anrede beginnt
BEGRUESSUNGEN = [
    "Hallo", "Hi", "Hey", "Moin", "Servus",
    "Guten Morgen", "Guten Mittag", "Guten Tag", "Guten Abend",
    "Grüß Gott", "Grüß dich", "Grüß euch",
    "Herzlich willkommen",
    "Liebe", "Lieber", "Liebes",
    "Sehr geehrte", "Sehr geehrter",
    "Werte", "Werter",
]

# Diese Begrüßungen brauchen danach noch eine Person oder Gruppe ("Liebe ...")
BRAUCHT_PERSON = ("liebe", "sehr geehrte", "werte")

# A7: Rollen und Gruppen. Davor darf ein Wortteil stehen ("Vereinsmitglieder").
ROLLEN = [
    "Mitglied", "Mitglieder", "Teilnehmer", "Teilnehmende", "Leser", "Eltern",
    "Damen und Herren", "Kunde", "Kundin", "Kunden", "Nutzer", "Freunde",
    "Abonnent", "Abonnenten", "Team", "Gruppe", "Abteilung",
    "Sänger", "Schülerinnen und Schüler",
]
# Diese zwei Wörter zählen nur allein, nicht als Ende eines anderen Wortes
GRUPPENWOERTER = ["alle", "zusammen"]

# A8: Endungen wie in "Leserin", "Teilnehmer*innen" oder "Teilnehmer:innen"
GENDER_ENDUNG = r"(?:[*:_/]?-?in(?:nen)?)?"

# Aus den Listen werden Suchmuster: Das Zeichen | bedeutet "oder".
# (?!\w) heißt: Danach darf kein Buchstabe folgen, also nur ganze Wörter.
# "/r" und "(r)" erlauben Schreibweisen wie "Sehr geehrte/r".
BEGRUESSUNG = r"(?:" + umlaute_erlauben("|".join(BEGRUESSUNGEN)) + r")(?:/r|\(r\))?(?!\w)"
ROLLE = (
    r"(?:\w*(?:" + umlaute_erlauben("|".join(ROLLEN)) + r")" + GENDER_ENDUNG
    + r"|" + "|".join(GRUPPENWOERTER) + r")(?!\w)"
)

# Der sichere Teil einer Anrede: eine oder zwei Begrüßungen ("Hallo liebe"),
# dann der Angesprochene: eine Rolle, [EMAIL], [NAME] oder [unleserlich]
ANREDE_KERN = re.compile(
    r"(?P<begruessung>" + BEGRUESSUNG + r"(?:\s+" + BEGRUESSUNG + r")?)"
    r"(?P<person>(?:\s+(?:" + ROLLE + r"|\[EMAIL\]))?(?:\s+\[(?:NAME|unleserlich)\])?)",
    re.IGNORECASE,
)
ROLLE_ALLEIN = re.compile(ROLLE, re.IGNORECASE)

# A5: Schlussgruß, sieht am Anfang aus wie eine Anrede
SCHLUSSGRUSS = re.compile(umlaute_erlauben(r"Lieber? Gr(?:ü|u)ße?(?!\w)"), re.IGNORECASE)

# A9: Diese Zeichen beenden die Anrede. Ein Doppelpunkt mitten im Wort
# ("Teilnehmer:innen") und ein Bindestrich im Wort zählen nicht.
ANREDE_ENDE = re.compile(r"[,!]|:(?!\w)|–|—|\s-\s")

# A14: So kann ein abgeschnittener oder unleserlicher Anfang aussehen
ANFANG_FEHLT = re.compile(r"\s*(?:\[unleserlich\]|\[\.\.\.\]|\[…\]|\.{3,}|…)\s*")

ANREDE_MAX_ZEILEN = 5    # A4: So viele nicht leere Zeilen werden geprüft
ANREDE_MAX_WOERTER = 6   # A10: Bei mehr Wörtern fehlt wohl das Satzzeichen


# --- Wortlisten und Muster für Signal 5 (Gewinn oder Belohnung) ---
# In allen Mustern heißt .*? "möglichst wenig dazwischen" und [^,]*? dasselbe,
# aber ohne Komma, also im selben Satzteil. (?!\w) heißt: Das Wort ist zu Ende.

# W4: Geldbeträge: "10 €", "10,50 Euro", "10-Euro-Gutschein", "€ 10", "zehn Euro"
ZAHL = r"\d+(?:[.,]\d+)*"
ZAHLWORT = r"\w*(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|zig|ßig|hundert|tausend)"
GELD = (
    r"(?:€\s?" + ZAHL + r"|(?<!\w)(?:" + ZAHL + "|" + ZAHLWORT + r")[\s-]?(?:€|(?:Euro|EUR)(?!\w))(?:-\w+)*"
    r"|\[BETRAG\])"
)

# W3: Sachpreise. "Preise" darf nicht als "Reise" zählen, deshalb (?<!\w) davor.
SACHPREIS = r"(?:Fahrr(?:a|ä)d(?:er|ern|s)?|Kopfhörern?|Smartphones?|Tablets?|Reisen?|Trinkflaschen?)"
GUTSCHEIN = r"(?:[\w-]*Gutschein(?:e|en|s)?)"
EINTRITT = r"(?:Eintrittskarten?|Tickets?)"
PREIS = r"(?:" + GELD + r"|(?<!\w)(?:" + SACHPREIS + "|" + GUTSCHEIN + "|" + EINTRITT + r")(?!\w))"

# W6: Prämien. "Geschenk" und "Punkte" fehlen hier, weil sie allein nicht
# zeigen, was man bekommt (W6, W11). Tickets fehlen, weil man sie auch ohne
# Belohnung bekommt ("Nach der Registrierung erhältst du dein Ticket").
PRAEMIE = suchmuster(
    r"(?:" + GELD + r"|(?<!\w)(?:" + SACHPREIS + "|" + GUTSCHEIN
    + r"|Prämien?|Rabatte?|Bonus|Cashback|Guthaben|Belohnung(?:en)?)(?!\w))"
)

# W7: Sich etwas holen oder sichern
HOLEN = (
    r"(?:(?<!\w)(?:hole?|holt|sichere?|sichert) (?:dir|euch)|(?<!\w)(?:holen|sichern) " + SIE + r" sich)(?!\w)"
)
# W7: Etwas bekommen. "erhalten" am Ende ("wir haben 5 Euro erhalten") zählt nicht.
ANGEBOT = suchmuster(
    r"(?:" + HOLEN
    + r"|(?<!\w)(?:erhältst|erhaltet|bekommst|ihr bekommt|bekommt ihr)(?!\w)"
    + r"|(?<!\w)(?<!ich\s)(?:erhalte|bekomme)(?!\w)"
    + r"|(?<!\w)(?<!zu\s)(?:erhalten|bekommen)(?!\w)(?!\s*(?:[.,!?:;]|$))"
    + r"|wir schenken (?:dir|Ihnen|euch)|schenken wir (?:dir|Ihnen|euch)"
    + r"|(?<!\w)warte(?:t|n)(?!\w)[^,]*?auf (?:dich|euch|" + SIE + r")(?!\w))"
)

# W8, W10: Handlungen, für die man eine Prämie bekommt. Bei "empfehlen" muss der
# Empfänger selbst empfehlen: "wir empfehlen dir" zählt nicht.
HANDLUNG = suchmuster(
    r"(?<!\w)(?:Teilnahme(?: an \w+ \w*Umfrage)?|(?:nimm|nehmt|nehmen " + SIE + r")(?!\w)[^,]*?teil"
    r"|teilnehmen|teilnimmst|teilnehmt|\w*Umfrage"
    r"|(?:lade|ladet|laden " + SIE + r")(?!\w)[^,]*?herunter|herunterladen|herunterlädst|herunterladet"
    r"|registriere|registrierst|registriert euch|registrieren|Registrierung"
    r"|bewerte|bewertest|bewertet|bewerten|Bewertung"
    r"|empfiehl|empfiehlst|weiterempfiehlst|empfehlt|weiterempfehlt|(?<!wir\s)empfehlen " + SIE
    + r"|(?:deine|Ihre|eure) (?:Weiter)?empfehlung"
    r"|(?:fülle?|füllt|füllen " + SIE + r")(?!\w)[^,]*?aus|ausfüllen|ausfüllst|ausfüllt)(?!\w)"
)

# Fall 1: Etwas gewinnen (W1, W2, W3, W5). Jede Zeile ist ein eigenes Muster.
GEWINN_MUSTER = [suchmuster(muster) for muster in [
    # "Gewinne ein Fahrrad", aber nicht "die Gewinne" oder "ich gewinne"
    r"(?<!\w)(?<!ich\s)(?<!die\s)(?<!der\s)(?<!ihre\s)(?<!unsere\s)gewinne(?!\w).*?" + PREIS,
    r"(?<!\w)gewinnen " + SIE + r"(?!\w).*?" + PREIS,
    r"(?:^|macht mit und )gewinnt(?!\w).*?" + PREIS,
    # "Ihr könnt ein Tablet gewinnen"
    r"(?<!\w)(?:du kannst|kannst du|" + SIE + " können|können " + SIE + r"|ihr könnt|könnt ihr)(?!\w).*?"
    + PREIS + r".*?gewinnen(?!\w)",
    # "Es gibt ein Fahrrad zu gewinnen", "Zu gewinnen gibt es ein Fahrrad"
    PREIS + r"[^,]*? zu gewinnen(?!\w)",
    r"(?<!\w)zu gewinnen (?:gibt es|ist|sind)(?!\w).*?" + PREIS,
    # "Wir verlosen ein Fahrrad", "Deine Gewinnchance auf ein Fahrrad"
    r"(?<!\w)(?:Gewinnchancen?|\w*Verlosung|verlosen)(?!\w).*?" + PREIS,
    # "Du hast ein Fahrrad gewonnen", "Du hast gewonnen: ein Fahrrad"
    r"(?<!\w)(?:du hast|hast du|" + SIE + " haben|haben " + SIE + r"|ihr habt|habt ihr)(?!\w)[^,]*?"
    + PREIS + r"[^,]*? gewonnen(?!\w)",
    r"(?<!\w)(?:du hast|hast du|" + SIE + " haben|haben " + SIE + r"|ihr habt|habt ihr)(?!\w)[^,]*?gewonnen(?!\w).*?" + PREIS,
    # "... dass du ein Fahrrad gewonnen hast"
    r"(?<!\w)(?:du|" + SIE + r"|ihr)(?!\w)[^,]*?" + PREIS + r"[^,]*? gewonnen (?:hast|haben|habt)(?!\w)",
    r"(?<!\w)(?:du bist|" + SIE + r" sind|ihr seid)(?!\w)[^,]*?Gewinner(?:in|innen)?(?!\w).*?" + PREIS,
]]

# Fall 3 und 4: persönlicher Gutschein mit Wert (W8), kostenlose Sache (W12)
NUR_GELD = suchmuster(GELD)
NUR_GUTSCHEIN = suchmuster(r"(?<!\w)" + GUTSCHEIN + r"(?!\w)")
PERSOENLICH = suchmuster(r"(?<!\w)persönliche[rnsm]?(?!\w)")
NUR_HOLEN = suchmuster(HOLEN)
KOSTENLOS = suchmuster(r"(?<!\w)kostenlose?[rnsm]?(?!\w)")
SACHE = suchmuster(r"(?<!\w)(?:" + SACHPREIS + "|" + GUTSCHEIN + "|" + EINTRITT + r")(?!\w)")

# Fall 5: Geschenk, wenn dabeisteht, was man bekommt (W11)
GESCHENK = suchmuster(r"(?<!\w)(?:\w*Geschenke?|wir schenken|schenken wir)(?!\w)")
WAS_MAN_BEKOMMT = suchmuster(PREIS)
FUER_DICH = suchmuster(r"(?:für (?:dich|euch|" + SIE + r")(?!\w)|" + ANGEBOT.pattern + r")")

# Fall 6: Förderung, die man beantragen soll (W14, W15)
FOERDERUNG = suchmuster(r"(?<!\w)\w*(?:Zusch(?:uss|uß|üsse)|Förderung(?:en)?|Zulagen?|Beihilfen?|Stipendi(?:um|en))(?!\w)")
BEANTRAGEN = suchmuster(
    r"(?:(?<!\w)(?<!ich\s)beantrage(?!\w)|(?<!\w)beantragen " + SIE + r"(?!\w)|^beantragt(?!\w)"
    r"|(?<!\w)(?:jetzt|bitte|hier)(?!\w)[^,]*?beantragen(?!\w)|" + HOLEN + r")"
)

# Fall 7: Rückerstattung, die noch bereitsteht (W16, W17, W18)
RUECKERSTATTUNG = suchmuster(r"(?<!\w)\w*(?:Rückerstattung|Erstattung|Rückzahlung|Gutschrift|Guthaben)(?:en|s)?(?!\w)")
# "ab" und "an" gehören nur zum Verb, wenn danach der Satzteil endet
VERB_ENDE = r"(?=\s*(?:[.,!?:;]|$|und(?!\w)|oder(?!\w)|um(?!\w)))"
STEHT_BEREIT = suchmuster(
    r"(?<!\w)(?:steh(?:t|en)(?!\w)[^,]*?bereit|bereitsteh(?:t|en)|abrufen|abzurufen|abgerufen werden"
    r"|abholen|abzuholen|abgeholt werden|anfordern|anzufordern|beantragen|auszahlen lassen"
    r"|(?:rufe?|ruft|rufen " + SIE + r"|hole?|holt|holen " + SIE + r")(?!\w)[^,]*?ab" + VERB_ENDE
    + r"|(?:fordere|fordert|fordern " + SIE + r")(?!\w)[^,]*?an" + VERB_ENDE
    + r"|beantrage|warte(?:t|n)(?!\w)[^,]*?auf (?:dich|euch|" + SIE + r"))(?!\w)"
)
# "18 Euro stehen zur Abholung bereit" und "um deine Rückerstattung zu erhalten"
# (nicht "Kuchen für 5 Euro steht zur Abholung bereit"; f.r steht für "für")
BETRAG_BEREIT = suchmuster(r"(?<!f.r\s)(?<!fuer\s)" + GELD + r" steh(?:t|en) (?:zur Abholung|zum Abruf) bereit(?!\w)")
UM_ZU_ERHALTEN = suchmuster(r"(?<!\w)um [^,]*?" + RUECKERSTATTUNG.pattern + r"[^,]*? zu (?:erhalten|bekommen)(?!\w)")

# W19: Diese Wörter zeigen, dass alles schon erledigt ist
ABGESCHLOSSEN = suchmuster(r"(?<!\w)(?:überwiesen|gutgeschrieben|ausgezahlt|erstattet|eingelöst)(?!\w)")
NOCH_NICHT = suchmuster(r"(?<!\w)noch nicht (?:\w+ )?" + ABGESCHLOSSEN.pattern)
WIRD = re.compile(r"\b(?:wird|werden)\b", re.IGNORECASE)

# Ein Betrag, der zu Kosten gehört, ist kein Vorteil: "Rechnung über 10 Euro",
# "Gebühr von 5 Euro", "5 Euro Beitrag". Kosten und Betrag müssen direkt
# zusammenstehen. (?P<geld>...) gibt dem Betrag einen Namen für später.
KOSTEN = r"\w*(?:Rechnung(?:en)?|Gebühr(?:en)?|Beitr(?:a|ä)g(?:e|en|s)?)(?!\w)"
KOSTEN_VOR_BETRAG = suchmuster(KOSTEN + r"(?::| über| von| in Höhe von| beträgt)?\s+(?P<geld>" + GELD + r")")
KOSTEN_NACH_BETRAG = suchmuster(r"(?P<geld>" + GELD + r")\s+" + KOSTEN)

# W20: Der Satz bricht ab, obwohl es um Gewinn oder Rückerstattung geht
GEWINN_HINWEIS = suchmuster(
    r"(?:" + RUECKERSTATTUNG.pattern + r"|(?<!\w)(?:gewinne|gewinnen|Gewinnchancen?|\w*Verlosung|verlosen)(?!\w)"
    r"|(?<!\w)(?:du hast|hast du|" + SIE + " haben|haben " + SIE + r"|ihr habt|habt ihr)(?!\w)[^,]*?gewonnen(?!\w))"
)
BRICHT_AB = re.compile(r"\[unleserlich\]|(?:\.{3,}|…|\[\.\.\.\]|\[…\])$", re.IGNORECASE)


ZAHLWOERTER = {"einer": 1, "einem": 1, "zwei": 2}


def frist_ist_kurz(zahl, einheit):
    """Prüft, ob die Frist höchstens 48 Stunden beträgt."""
    if zahl.isdecimal():
        anzahl = int(zahl)
    else:
        anzahl = ZAHLWOERTER.get(zahl.lower(), 0)

    einheit = einheit.lower()
    if einheit in ("stunde", "stunden"):
        return 1 <= anzahl <= 48
    if einheit in ("tag", "tage", "tagen"):
        return 1 <= anzahl <= 2
    if einheit in ("minute", "minuten"):
        return 1 <= anzahl <= 2880
    return False


def zeitdruck(betreff, text):
    """Prüft das Warnsignal 1 (Zeitdruck).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "bis morgen")
    """
    # TODO(human): Schreibe die Regel für Zeitdruck. Hinweise, keine Lösung:
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg suchen ->
    #   "vorhanden". 2. Erst ohne Beleg prüfen, ob "nicht beurteilbar" gilt
    #   (das Kriterium legst du vorher fest und dokumentierst es in
    #   ENTSCHEIDUNGEN.md). 3. Sonst "nicht vorhanden" mit leerem Beleg.
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn.
    # - Der Beleg kommt aus genau einem Feld (Betreff ODER Text), ist kurz und
    #   steht in der Originalschreibweise (beleg_vorhanden beachtet Groß- und
    #   Kleinschreibung).
    # - Werkzeuge (nur benannt): Modul `re`, `re.search`, Flag
    #   `re.IGNORECASE`; `treffer.group()` liefert den Originaltext.
    # - Denkfragen: Wie erkennst du ganze Wörter, erlaubst aber gebeugte
    #   Endungen ("dringende")? Wie unterscheidest du "bis morgen" von
    #   "bis Freitag"? Wie erkennst du "dringend empfehlen" und Verneinungen
    #   ("nicht sofort")? Wie schließt du Fristen für den Absender aus
    #   ("Wir antworten ...")? Schreibe zuerst die Testfälle durch, die
    #   in tests/test_rules.py stehen.
    felder = []
    if betreff != BETREFF_NICHT_SICHTBAR:
        felder.append(betreff)
    felder.append(text)

    for feld in felder:
        for treffer in re.finditer(r"\b(sofort(ig(e|en|er|es|em))?|umgehend(e|en|er|es|em)?|unverzüglich(e|en|er|es|em)?|dringend(e|en|er|es|em)?|letzte Chance|letzte Erinnerung|noch heute|bis morgen|bis heute Abend|spätestens heute|spätestens morgen|im Laufe des heutigen Tages|im Laufe des morgigen Tages|(innerhalb von|innerhalb der nächsten|binnen) (?P<zahl>\d+|einer|einem|zwei) (?P<einheit>Stunde|Stunden|Tag|Tage|Tagen|Minute|Minuten))\b", feld, re.IGNORECASE):
            davor = feld[:treffer.start()]
            davor = " ".join(davor.split())
            if davor.lower().endswith("nicht"):
                continue
            if treffer.group().lower() == "dringend" and re.search(r"\b(empfehle|empfehlen|empfiehlt)( (ihnen|dir|euch|wir|ich)){0,2}$", davor.lower()):
                continue
            danach = feld[treffer.end():]
            danach = " ".join(danach.split())
            if treffer.group().lower() == "dringend" and danach.lower().startswith(("empfehlen", "empfohlen", "zu empfehlen")):
                continue
            if treffer.group().lower() == "letzte erinnerung" and davor.lower().endswith(("unsere", "meine")) and re.search(r"^[^.!?:]*\b(verschickt|gesendet|versendet|abgeschickt)\b", danach.lower()):
                continue
            if treffer.group("zahl") and not frist_ist_kurz(treffer.group("zahl"), treffer.group("einheit")):
                continue
            return VORHANDEN, treffer.group()

    for feld in felder:
        if re.search(r"\b(innerhalb von|innerhalb der nächsten|binnen|bis|spätestens)\b\s*(\[unleserlich\]|[\s.,!?:…]*$)", feld, re.IGNORECASE):
            return NICHT_BEURTEILBAR, ""
    
    return NICHT_VORHANDEN, ""


def drohung(betreff, text):
    """Prüft das Warnsignal 2 (Drohung oder negative Konsequenzen).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "sonst verfällt dein Anspruch")
    """
    # TODO(human): Schreibe die Regel für Drohung. Hinweise, keine Lösung:
    # - Definition und feste Nachteil-Liste: WARNSIGNALE.md, Abschnitt 2.
    # - "vorhanden" braucht beides: eine Aufforderung zu einer Handlung UND
    #   ein Nachteil aus der Liste, den diese Handlung verhindern oder beheben
    #   soll (auch ein schon eingetretener Nachteil, wenn die Handlung ihn behebt).
    # - Abgrenzungen, die die Regel beachten muss: reine Statusmeldungen ohne
    #   Handlung, allgemeine Regeln ohne Bezug zum Fall, Wartung, bloße
    #   Verzögerung, Verneinung ("nicht gesperrt"), unbestimmte Folgen
    #   ("weitere Schritte"), Risiko durch Dritte. Eine Frist allein ist Zeitdruck.
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg -> "vorhanden",
    #   2. sonst "nicht beurteilbar"-Kriterium prüfen, 3. sonst "nicht vorhanden".
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn. Der Beleg
    #   kommt aus genau einem Feld, in der Originalschreibweise.
    # - Vorher in ENTSCHEIDUNGEN.md festlegen: das Kriterium für "nicht
    #   beurteilbar" und die Wahl des Belegs bei mehreren Treffern.
    # - Denkfrage: Wie prüfst du, dass Handlung und Nachteil zusammengehören?
    raise NotImplementedError


def dateneingabe_login(betreff, text):
    """Prüft das Warnsignal 3 (Aufforderung zur Dateneingabe oder zum Login).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "melde dich im Kursportal an")
    """
    # TODO(human): Schreibe die Regel für Dateneingabe/Login. Hinweise, keine Lösung:
    # - Definition und Liste der Handlungen: WARNSIGNALE.md, Abschnitt 3.
    # - "vorhanden" löst eine Aufforderung zu mindestens einer Handlung aus der
    #   Liste aus (anmelden, Identität bestätigen, Zahlungsdaten, Dokumente,
    #   Code/TAN, Zugangsdatum ändern, Daten mitteilen ...). Button-Beschriftungen
    #   zählen wie normaler Text.
    # - Abgrenzungen: eine Aufforderung, die nur ein Ziel nennt ("Zum
    #   Stundenplan"), reine Mitteilungen ohne Aufforderung, Verneinung ("niemals
    #   auffordern"), Bestätigen eines Wunsches, Umfrage nur mit Meinung.
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg -> "vorhanden",
    #   2. sonst "nicht beurteilbar"-Kriterium prüfen, 3. sonst "nicht vorhanden".
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn. Der Beleg
    #   kommt aus genau einem Feld, in der Originalschreibweise.
    # - Vorher in ENTSCHEIDUNGEN.md festlegen: das Kriterium für "nicht
    #   beurteilbar" und die Wahl des Belegs bei mehreren Treffern.
    # - Denkfrage: Wie unterscheidest du eine Aufforderung ("bitte melde dich
    #   an") von einer bloßen Mitteilung ("neue Anmeldung in deinem Konto")?
    raise NotImplementedError


def anrede_am_anfang(zeile):
    """Liest die Anrede am Anfang einer Zeile, ohne das Satzzeichen danach.

    Gibt "" zurück, wenn die Zeile nicht mit einer Anrede beginnt.
    """
    treffer = ANREDE_KERN.match(zeile)
    if not treffer or SCHLUSSGRUSS.match(zeile):
        return ""
    kern = treffer.group()
    person = treffer.group("person")
    danach = zeile[treffer.end():].lstrip()

    # "Liebe geht durch den Magen": Nach "Liebe" muss jemand angesprochen werden
    if person == "" and kern.lower().startswith(BRAUCHT_PERSON):
        if not (danach[:1].isupper() or danach.startswith("[")):
            return ""

    # Ein Punkt beendet die Anrede nur direkt nach dem Kern ("Guten Tag.")
    if danach.startswith("."):
        return kern

    # Alles bis zum ersten Satzzeichen, z. B. "Herzlich willkommen im Schachclub"
    stueck = ANREDE_ENDE.split(zeile)[0].rstrip()
    woerter = stueck.split()
    if len(woerter) <= ANREDE_MAX_WOERTER and "." not in stueck:
        return stueck

    # A10: Das Satzzeichen fehlt wohl. Vorher prüfen, ob noch ein Name dazugehört
    # ("Sehr geehrte Frau Dr. [NAME]").
    if person == "":
        anfang = " ".join(woerter[:ANREDE_MAX_WOERTER])
        if NAME in anfang or UNLESERLICH in anfang:
            return anfang
    return kern


def anrede_mit_zweitem_teil(zeile):
    """Liest die Anrede und nimmt nach dem Komma einen zweiten Teil dazu (A6)."""
    anrede = anrede_am_anfang(zeile)
    rest = zeile[len(anrede):].lstrip()
    if anrede == "" or not rest.startswith(","):
        return anrede

    danach = rest[1:].lstrip()
    zweiter = anrede_am_anfang(danach)               # "lieber Sänger"
    if danach.startswith(NAME):
        zweiter = NAME
    if zweiter == "":
        # Eine Rolle zählt nur, wenn direkt danach Schluss ist: "Hallo, Teilnehmer,"
        # gehört dazu, "Hallo, alle Unterlagen sind da" nicht.
        rolle = ROLLE_ALLEIN.match(danach)
        if rolle:
            zweiter = rolle.group()
        elif danach.startswith(UNLESERLICH):
            zweiter = UNLESERLICH
        nach_dem_wort = danach[len(zweiter):]
        if nach_dem_wort != "" and not re.match(r"\s*[,.!:]", nach_dem_wort):
            zweiter = ""
    if zweiter == "":
        return anrede

    ende = len(zeile) - len(danach) + len(zweiter)
    return zeile[:ende]


def anreden_finden(text):
    """Sammelt alle Anreden am Anfang der ersten fünf nicht leeren Zeilen (A4)."""
    zeilen = [zeile.strip() for zeile in text.splitlines()]
    anreden = []
    gezaehlt = 0
    for nummer, zeile in enumerate(zeilen):
        if zeile == "":
            continue
        gezaehlt += 1
        if gezaehlt > ANREDE_MAX_ZEILEN:
            break

        # "... Hallo [NAME]": Das Zeichen für den fehlenden Anfang weglassen
        fehlt = ANFANG_FEHLT.match(zeile)
        if fehlt:
            zeile = zeile[fehlt.end():]

        # Nach "Herzlich willkommen ...!" kann in derselben Zeile noch
        # "Hallo [NAME]" stehen. Deshalb wird diese Zeile in Sätze geteilt.
        saetze = [zeile]
        if zeile.lower().startswith("herzlich willkommen"):
            saetze = re.split(r"(?<=[.!])\s+", zeile)

        for satz in saetze:
            anrede = anrede_mit_zweitem_teil(satz)
            if anrede == "":
                continue
            # A11: Steht der Name allein in der nächsten Zeile, gehört er dazu
            rest = satz[len(anrede):].strip(" ,")
            naechste = zeilen[nummer + 1] if nummer + 1 < len(zeilen) else ""
            if rest == "" and re.match(r"\[NAME\]\s*([,.!:]|$)", naechste):
                anrede = anrede + " " + NAME
            anreden.append(anrede)
    return anreden


def unpersoenliche_anrede(betreff, text):
    """Prüft das Warnsignal 4 (Unpersönliche Anrede).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "Liebe Mitglieder")

    Der Betreff wird nicht benutzt (A1). Er steht nur in der Klammer, damit
    alle Regeln gleich aufgerufen werden.
    """
    beleg = ""
    for anrede in anreden_finden(text):
        if NAME in anrede:
            return NICHT_VORHANDEN, ""
        if UNLESERLICH in anrede:
            return NICHT_BEURTEILBAR, ""
        if beleg == "":
            beleg = anrede
        # Entscheidend ist die erste Anrede. Nur nach "Herzlich willkommen"
        # wird weitergesucht, weil es eine Überschrift sein kann.
        if not anrede.lower().startswith("herzlich willkommen"):
            break

    if beleg != "":
        return VORHANDEN, beleg

    if ANFANG_FEHLT.match(text):
        return NICHT_BEURTEILBAR, ""

    return NICHT_VORHANDEN, ""


def ausblenden(satz, start, ende):
    """Ersetzt ein Stück durch gleich viele Leerzeichen.

    So wird es nicht mehr gefunden, aber alle anderen Positionen bleiben gleich.
    """
    return satz[:start] + " " * (ende - start) + satz[ende:]


def gewinn_pruefsatz(satz):
    """Blendet Stellen aus, die beim Prüfen auf Gewinn stören würden.

    Der Beleg kommt später trotzdem aus dem Originalsatz.
    """
    pruefsatz = satz
    # "noch nicht ausgezahlt" ist weder erledigt noch verneint (W19)
    for fund in NOCH_NICHT.finditer(satz):
        pruefsatz = ausblenden(pruefsatz, fund.start(), fund.end())
    # Beträge, die zu Kosten gehören, sind kein Vorteil
    for muster in (KOSTEN_VOR_BETRAG, KOSTEN_NACH_BETRAG):
        for fund in muster.finditer(satz):
            pruefsatz = ausblenden(pruefsatz, fund.start("geld"), fund.end("geld"))
    return pruefsatz


def ist_abgeschlossen(satz):
    """Prüft, ob der Vorgang im Satz schon erledigt ist (W19).

    "wurde ausgezahlt" ist erledigt, "wird ausgezahlt" noch nicht.
    """
    for treffer in ABGESCHLOSSEN.finditer(satz):
        satzteil = satz[satz.rfind(",", 0, treffer.start()) + 1:].split(",")[0]
        if not WIRD.search(satzteil):
            return True
    return False


def gewinn_stellen(satz):
    """Sammelt alle möglichen Treffer in einem Satz.

    Jeder Treffer ist eine Liste von Fundstellen (start, ende) der Wörter, die
    zusammen den Treffer ergeben.
    """
    treffer = []
    # Fall 1: etwas gewinnen
    for muster in GEWINN_MUSTER:
        for fund in muster.finditer(satz):
            treffer.append([fund.span()])
    # Fall 2 bis 7: Mehrere Wörter müssen zusammen im Satz stehen (W1)
    for muster_liste in [
        [HANDLUNG, ANGEBOT, PRAEMIE],                  # Prämie für eine Handlung
        [PERSOENLICH, NUR_GUTSCHEIN, NUR_GELD],        # persönlicher Gutschein mit Wert
        [NUR_HOLEN, KOSTENLOS, SACHE],                 # kostenlose Sache zum Abholen
        [GESCHENK, FUER_DICH, WAS_MAN_BEKOMMT],        # genanntes Geschenk
        [FOERDERUNG, BEANTRAGEN],                      # Förderung zum Beantragen
        [RUECKERSTATTUNG, STEHT_BEREIT],               # Rückerstattung zum Abrufen
        [BETRAG_BEREIT],
        [UM_ZU_ERHALTEN],
    ]:
        stellen = kleinster_ausschnitt(satz, muster_liste)
        if stellen:
            treffer.append(stellen)
    return treffer


def gewinn(betreff, text):
    """Prüft das Warnsignal 5 (Gewinn- oder Belohnungsversprechen).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B.
    (VORHANDEN, "Teilnahme an unserer Umfrage erhältst du einen Kinogutschein")
    """
    felder = []
    if betreff != BETREFF_NICHT_SICHTBAR:
        felder.append(betreff)
    felder.append(text)

    # 1. Beleg suchen: zuerst im Betreff, dann im Text (G1)
    abgebrochen = False
    abgeschlossen = False
    for feld in felder:
        for satz in saetze_finden(feld):
            pruefsatz = gewinn_pruefsatz(satz)
            if ist_abgeschlossen(pruefsatz):
                abgeschlossen = True
                continue

            gueltig = []
            for stellen in gewinn_stellen(pruefsatz):
                if ist_verneint(pruefsatz, stellen):
                    continue
                start = min(anfang for anfang, _ in stellen)
                ende = max(schluss for _, schluss in stellen)
                gueltig.append((start, ende))
            if gueltig:
                start, ende = min(gueltig)      # der erste Treffer im Satz
                return VORHANDEN, satz[start:ende]

            hinweis = GEWINN_HINWEIS.search(pruefsatz)
            if hinweis and BRICHT_AB.search(pruefsatz) and not ist_verneint(pruefsatz, [hinweis.span()]):
                abgebrochen = True

    # 2. Ohne Beleg: Bricht ein entscheidender Satz ab, ohne dass ein anderer
    #    Satz zeigt, dass alles erledigt ist? (W20)
    if abgebrochen and not abgeschlossen:
        return NICHT_BEURTEILBAR, ""

    # 3. Sonst
    return NICHT_VORHANDEN, ""


def rechtschreibung(betreff, text):
    """Prüft das Warnsignal 6 (Rechtschreib- oder Grammatikfehler).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "die Notenhefte liegt")
    """
    # TODO(human): Schreibe die Regel für Rechtschreibung/Grammatik. Hinweise, keine Lösung:
    # - Definition und Arten von Fehlern: WARNSIGNALE.md, Abschnitt 6.
    # - Ehrlich: Eine Regel kann hier nur einen TEIL der Fehler erkennen. Du
    #   entscheidest, welchen. Mögliche Optionen (keine Empfehlung):
    #   (a) nur Rechtschreibung mit einer eigenen Liste bekannter Fehlschreibungen,
    #   (b) nur Leerzeichen-Fehler im Wort und Zeichensetzung mit festen Mustern,
    #   (c) mit einer Wörterbuch-Bibliothek (dann Nutzen und Grenzen erklären),
    #   (d) Grammatik gar nicht abdecken und das offen als Grenze der Regeln
    #   nennen. Was die Regel nicht erkennt, wird in der Auswertung ein Fehler
    #   (verpasst); das gehört in die Arbeit.
    # - Abgrenzungen: freiwillige Kommas, doppelte Leerzeichen, du/Sie-Wechsel,
    #   Großbuchstaben zur Betonung, Anglizismen, Platzhalter wie [NAME].
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg -> "vorhanden",
    #   2. sonst "nicht beurteilbar"-Kriterium prüfen, 3. sonst "nicht vorhanden".
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn. Der Beleg
    #   kommt aus genau einem Feld, in der Originalschreibweise.
    # - Vorher in ENTSCHEIDUNGEN.md festlegen: welche Fehlerarten die Regel
    #   erkennt, das Kriterium für "nicht beurteilbar" und die Belegwahl.
    raise NotImplementedError