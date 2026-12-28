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
# "SIE" zählt auch, denn manche Texte bestehen nur aus Großbuchstaben.
SIE = r"(?-i:Sie|SIE)"

# G3: Nach diesen Abkürzungen endet kein Satz
ABKUERZUNG_AM_ENDE = re.compile(r"\b(?:Nr|Dr|Prof|Tel|Str|ca|bzw|inkl|z\.\s?B|v\.\s?a|d\.\s?h)\.$", re.IGNORECASE)
# G3: Nach einem Datum auch nicht. Entweder folgt ein Monat ("3. Mai") ...
MONAT = re.compile(
    r"(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
    r"|Jan|Feb|Mrz|Apr|Jun|Jul|Aug|Sept?|Okt|Nov|Dez)(?!\w)", re.IGNORECASE)
# ... oder Tag und Monat stehen als Zahlen da ("12.05.") ...
DATUM_AM_ENDE = re.compile(r"(?<![\d.])(?:0?[1-9]|[12]\d|3[01])\.\s?(?:0?[1-9]|1[0-2])\.$")
# ... oder das Wort davor zeigt eine Reihenfolge oder einen Tag an ("der 3. Platz",
# "am 3. Advent"). Das gilt auch am Anfang einer Aufzählung ("1. Heft holen").
ORDNUNGSZAHL_AM_ENDE = re.compile(
    r"(?:^|\n|:\s|\d\.\s+(?:und|oder|bis)\s"
    r"|\b(?:am|im|in|der|die|das|den|dem|des|zum|zur|vom|beim|bis|ab|seit"
    r"|(?:dein|ihr|unser|mein|sein|ein|kein|eur|jed|dies)(?:e[mnrs]?)?|euer"
    r"|Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag),?\s)\s*\d{1,3}\.$", re.IGNORECASE)

# G3: Satzzeichen, Leerzeichen, dann ein großer Buchstabe oder [ (Platzhalter),
# davor darf ein Anführungszeichen stehen. G4: Oder eine leere Zeile.
SATZGRENZE = re.compile(r"(?P<zeichen>[.!?…]+[“”\"»)]*)\s+(?=[„“\"»«‚]?[A-ZÄÖÜ\[])|\n\s*\n")


def punkt_gehoert_zum_wort(bis_hier, danach):
    """Prüft, ob der Punkt zu einer Abkürzung oder einem Datum gehört (G3).

    Dann ist der Satz noch nicht zu Ende. "Raum 12." ist dagegen ein Satzende.
    """
    if ABKUERZUNG_AM_ENDE.search(bis_hier) or DATUM_AM_ENDE.search(bis_hier):
        return True
    if re.search(r"\b\d{1,2}\.$", bis_hier) and MONAT.match(danach):
        return True
    return ORDNUNGSZAHL_AM_ENDE.search(bis_hier) is not None


def saetze_finden(feld):
    """Teilt ein Feld in Sätze. Jeder Satz bleibt wörtlich wie im Original."""
    saetze = []
    anfang = 0
    for grenze in SATZGRENZE.finditer(feld):
        bis_hier = feld[anfang:grenze.start()] + (grenze.group("zeichen") or "")
        if grenze.group("zeichen") and punkt_gehoert_zum_wort(bis_hier, feld[grenze.end():]):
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

# A5: Schlussgruß, sieht am Anfang aus wie eine Anrede. Auch "Liebe Adventsgrüße"
SCHLUSSGRUSS = re.compile(umlaute_erlauben(r"Lieber? \w*gr(?:ü|u)ße?(?!\w)"), re.IGNORECASE)
# A6: Name nach dem Komma: "Guten Tag, Frau [NAME],". Danach muss die Anrede zu Ende
# sein, denn in "Guten Tag, Frau [NAME] leitet ..." wird nur über die Person gesprochen.
NAME_NACH_KOMMA = re.compile(
    r"(?:Frau|Herrn?|Familie)(?:\s+(?:Dr\.|Prof\.))*\s+\[NAME\](?=\s*(?:[,.!:]|$))", re.IGNORECASE)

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
SACHPREIS = r"(?:Fahrr(?:a|ä)d(?:er|ern|s)?|Kopfhörern?|Smartphones?|Tablets?|Reisen?|Trinkflaschen?|Geldpreis(?:e|en|es)?)"
GUTSCHEIN = r"(?:[\w-]*Gutschein(?:e|en|s)?)"
EINTRITT = r"(?:Eintrittskarten?|Tickets?)"
PREIS = r"(?:" + GELD + r"|(?<!\w)(?:" + SACHPREIS + "|" + GUTSCHEIN + "|" + EINTRITT + r")(?!\w))"

# W6: Prämien. "Geschenk" und "Punkte" fehlen hier, weil sie allein nicht
# zeigen, was man bekommt (W6, W11). Tickets fehlen, weil man sie auch ohne
# Belohnung bekommt ("Nach der Registrierung erhältst du dein Ticket").
PRAEMIE = suchmuster(
    r"(?:" + GELD + r"|(?<!\w)(?:" + SACHPREIS + "|" + GUTSCHEIN
    + r"|Prämien?|Rabatte?|Bonus|Cash-?back|Guthaben|Belohnung(?:en)?)(?!\w))"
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
# "ab" und "ein" gehören nur zum Verb, wenn danach der Satzteil endet
VERB_ENDE = r"(?=\s*(?:[.,!?:;]|$|und(?!\w)|oder(?!\w)|um(?!\w)))"
# Phase 2: etwas abschließen, Geld einzahlen oder bezahlen. "zum Abschluss" ist keine Handlung.
BEZAHLEN = (
    r"(?<!\w)(?:(?:schließe?|schließt|schließen " + SIE + r")(?!\w)[^,]*? ab" + VERB_ENDE
    + r"|abschließen|abschließt|(?<!zum\s)Abschluss"
    r"|(?:zahle?|zahlt|zahlen " + SIE + r")(?!\w)[^,]*? ein" + VERB_ENDE + r"|einzahlen|einzahlst|einzahlt|Einzahlung"
    r"|bezahle|bezahlst|bezahlen|Bezahlung|zahle|zahlst|zahlen " + SIE + r"|Zahlung)(?!\w)"
)
HANDLUNG = suchmuster(
    BEZAHLEN + r"|(?<!\w)(?:Teilnahme(?: an \w+ \w*Umfrage)?|(?:nimm|nehmt|nehmen " + SIE + r")(?!\w)[^,]*?teil"
    r"|teilnehmen|teilnimmst|teilnehmt|\w*Umfrage"
    r"|(?:lade|ladet|laden " + SIE + r")(?!\w)[^,]*?herunter|herunterladen|herunterlädst|herunterladet"
    r"|registriere|registrierst|registriert euch|registrieren|Registrierung"
    r"|bewerte|bewertest|bewertet|bewerten|Bewertung"
    r"|empfiehl|empfiehlst|weiterempfiehlst|empfehlt|weiterempfehlt|(?<!wir\s)empfehlen " + SIE
    + r"|(?:deine|Ihre|eure) (?:Weiter)?empfehlung"
    r"|(?:fülle?|füllt|füllen " + SIE + r")(?!\w)[^,]*?aus|ausfüllen|ausfüllst|ausfüllt)(?!\w)"
)

# Bei den gebeugten Formen ("gewinnst", "verlost") darf dazwischen kein neuer
# Satzteil anfangen, nur ein Einschub wie "unter allen, die kommen, ..."
IM_SATZTEIL = r"(?:[^,]|, die [^,]*,)*?"
# "auf der Reise" oder "mit deinem Tablet" ist kein Preis, sondern ein Ort oder ein Mittel
ECHTER_PREIS = r"(?<!der\s)(?<!dem\s)(?<!einer\s)(?<!einem\s)(?<!deiner\s)(?<!deinem\s)" + PREIS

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
    # W2, gebeugte Formen: "gewinnst du ein Fahrrad", "wenn du ein Fahrrad gewinnst"
    r"(?<!\w)(?:gewinnst|gewinnt ihr|ihr gewinnt|" + SIE + r" gewinnen)(?!\w)" + IM_SATZTEIL + ECHTER_PREIS,
    r"(?<!\w)du(?!\w)[^,]*?" + ECHTER_PREIS + r" gewinnst(?!\w)",
    # "du könntest ein Tablet gewinnen", "bei dem du ein Tablet gewinnen kannst"
    r"(?<!\w)(?:du könntest|könntest du|" + SIE + " könnten|könnten " + SIE + r"|ihr könntet|könntet ihr)(?!\w)[^,]*?"
    + ECHTER_PREIS + r" gewinnen(?!\w)",
    r"(?<!\w)(?:du|" + SIE + r"|ihr)(?!\w)[^,]*?" + ECHTER_PREIS
    + r" gewinnen (?:kannst|können|könnt|könntest|könnten|könntet)(?!\w)",
    # "Der Verein verlost ein Tablet". Endet der Satzteil mit "verlost", kann die
    # Verlosung schon vorbei sein ("hat ein Tablet verlost"), deshalb zählt dort nur "wird".
    r"(?<!\w)verlost(?!\w)(?!\s*(?:[.,!?:;]|$))(?! (?:und|oder|worden|wurden?|hat|haben)(?!\w))"
    + IM_SATZTEIL + ECHTER_PREIS,
    r"(?<!\w)(?:wird|werden)(?!\w)[^,]*?" + ECHTER_PREIS + r"[^,]*? verlost(?!\w)",
    ECHTER_PREIS + r"[^,]*? (?:wird|werden)(?!\w)[^,]*? verlost(?!\w)",
    ECHTER_PREIS + r"[^,]*? verlost (?:wird|werden)(?!\w)",
    # "Wir wollen ein Tablet verlosen"
    ECHTER_PREIS + r"[^,]*? verlosen(?!\w)",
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
RUECKERSTATTUNG = suchmuster(r"(?<!\w)\w*(?:Rückerstattung|Erstattung|Rückzahlung|Gutschrift|Guthaben|Cash-?back)(?:en|s)?(?!\w)")
STEHT_BEREIT = suchmuster(
    r"(?<!\w)(?:steh(?:t|en)(?!\w)[^,]*?bereit|bereitsteh(?:t|en)|abrufen|abzurufen|abgerufen werden"
    r"|abholen|abzuholen|abgeholt werden|anfordern|anzufordern|angefordert werden|beantragen|beantragt werden"
    r"|auszahlen lassen|auszahlen zu lassen|(?:lasse? dir|lasst euch|lassen " + SIE + r" sich)(?!\w)[^,]*? auszahlen"
    r"|(?:rufe?|ruft|rufen " + SIE + r"|hole?|holt|holen " + SIE + r")(?!\w)[^,]*?ab" + VERB_ENDE
    + r"|(?:fordere|fordert|fordern " + SIE + r")(?!\w)[^,]*?an" + VERB_ENDE
    + r"|beantrage|warte(?:t|n)(?!\w)[^,]*?auf (?:dich|euch|" + SIE + r"))(?!\w)"
)
# "18 Euro stehen zur Abholung bereit" und "um deine Rückerstattung zu erhalten"
# (nicht "Kuchen für 5 Euro steht zur Abholung bereit"; f.r steht für "für")
BETRAG_BEREIT = suchmuster(r"(?<!f.r\s)(?<!fuer\s)" + GELD + r" steh(?:t|en) (?:zur Abholung|zum Abruf) bereit(?!\w)")
UM_ZU_ERHALTEN = suchmuster(r"(?<!\w)um [^,]*?" + RUECKERSTATTUNG.pattern + r"[^,]*? zu (?:erhalten|bekommen)(?!\w)")

# Phase 2: Der Empfänger soll seine Daten angeben, um die Rückerstattung zu bekommen:
# "damit wir deine Rückerstattung auszahlen können", "für die Auszahlung deiner Rückerstattung"
DAMIT_AUSZAHLEN = suchmuster(
    r"(?<!\w)(?:damit [^,]*?" + RUECKERSTATTUNG.pattern + r"[^,]*? (?:auszahlen|überweisen|erstatten|gutschreiben|veranlassen"
    r"|ausgezahlt|überwiesen|gutgeschrieben|erhältst|erhalten|bekommst|bekommen)"
    r"|für (?:die|deine|(?-i:Ihre|IHRE)|eure) (?:(?:Auszahlung|Überweisung) (?:der|deiner|(?-i:Ihrer|IHRER)|eurer) )?"
    + RUECKERSTATTUNG.pattern + r")(?!\w)"
)

# W15, W16: Geholt oder beantragt werden soll das Geld selbst und nicht etwas anderes
# ("deine Noten", "einen Platz"). GEHOERT_DAZU sind Wörter, die noch zum Geld passen.
GEHOERT_DAZU = (
    r"(?:[\w-]*(?:Geld|Betrag|Beträge|Summe|Rest|Auszahlung|(?:Ü|Ue)berweisung|Antrag|Formular)(?!\w)|" + GELD
    + "|" + RUECKERSTATTUNG.pattern + "|" + FOERDERUNG.pattern
    + r"|(?:du|ihr|wir|ich|man|Sie|Ihnen|dir|euch)(?!\w))"
)
# Nach diesen Wörtern steht nur ein Ort oder ein Weg ("über das Portal"). (?<!...) braucht
# eine feste Länge, deshalb steht ber für "über" und f.r für "für".
KEIN_VERHAELTNISWORT = r"(?<!ber\s)" + "".join(
    r"(?<!\b" + wort + r"\s)" for wort in
    ["in", "an", "auf", "bei", "unter", "von", "aus", "f.r", "fuer", "zu", "mit", "vor", "ohne", "durch", "um", "bis", "gegen"]
)
ANDERE_SACHE = suchmuster(
    r"(?:" + KEIN_VERHAELTNISWORT + r"(?<!\w)(?:den|die|das|einen?|eine|deine?n?|(?-i:Ihre?n?|IHRE?N?)|euer|euren?|eure|unsere?n?)"
    r"|^\s*der) (?:(?-i:[^\WA-ZÄÖÜ])\w*e[nrsm]? ){0,2}(?!" + GEHOERT_DAZU + r")(?-i:[A-ZÄÖÜ])\w"
)
FUERWORT = re.compile(r"\b(?:es|ihn|(?-i:sie))\b", re.IGNORECASE)
UND_ODER = re.compile(r"\b(?:und|oder|aber|denn)\b", re.IGNORECASE)
# Steht vor "und" schon ein Verb, fängt danach eine neue Aussage an
HAT_VERB = re.compile(r"\b(?:beträgt|betraegt|liegt|ist|sind|hast|haben|habt|reicht|steht)\b", re.IGNORECASE)
# "und du kannst ...": Auch hier fängt eine neue Aussage an
NEUE_PERSON = suchmuster(r" (?:du|ihr|" + SIE + r")(?!\w)")
# "in der Leseförderung": Die Förderung ist hier nur der Ort oder das Thema
IN_DER_FOERDERUNG = suchmuster(
    r"(?<!\w)(?:in|an|bei|für|zu|von|mit|über|auf|nach|im|am|zum|zur|beim|vom) (?:\w+ ){0,2}?" + FOERDERUNG.pattern
)

# W19: Diese Wörter zeigen, dass alles schon erledigt ist
ABGESCHLOSSEN = suchmuster(r"(?<!\w)(?:überwiesen|gutgeschrieben|ausgezahlt|erstattet|eingelöst)(?!\w)")
NOCH_NICHT = suchmuster(r"(?<!\w)noch nicht (?:\w+ )?" + ABGESCHLOSSEN.pattern)
WIRD = re.compile(r"\b(?:wird|werden)\b", re.IGNORECASE)
GEWONNEN = re.compile(r"\bgewonnen\b", re.IGNORECASE)
AN_DICH = suchmuster(r"(?<!\w)(?:dir|euch|Ihnen)(?!\w)")

# Ein Betrag, der zu Kosten gehört, ist kein Vorteil: "Rechnung über 10 Euro",
# "Gebühr von 5 Euro", "5 Euro Beitrag". Kosten und Betrag müssen direkt
# zusammenstehen. (?P<geld>...) gibt dem Betrag einen Namen für später.
KOSTEN = r"\w*(?:Rechnung(?:en)?|Gebühr(?:en)?|Beitr(?:a|ä)g(?:e|en|s)?)(?!\w)"
NUR_KOSTEN = suchmuster(r"(?<!\w)" + KOSTEN)
KOSTEN_VOR_BETRAG = suchmuster(KOSTEN + r"(?::| über| von| in Höhe von| beträgt)?\s+(?P<geld>" + GELD + r")")
KOSTEN_NACH_BETRAG = suchmuster(r"(?P<geld>" + GELD + r")\s+" + KOSTEN)

# Auch ein Kaufpreis ist keine Prämie: "das Notenheft für 5 Euro"
KAUFPREIS = suchmuster(
    r"(?<!\w)(?:für|zum Preis von|kostet|kosten) (?:nur |einmalig |je |jeweils |zusammen )?(?P<geld>" + GELD + r")"
)

# Phase 2: Was der Empfänger selbst einzahlt oder bezahlt, ist auch keine Prämie
GEZAHLT = suchmuster(
    r"(?<!\w)(?:(?:be)?zahle?|(?:be)?zahlst|(?:be)?zahlt|(?:be)?zahlen " + SIE + r"|(?:Ein|Be)?zahlung (?:von|über)) (?:\w+ ){0,2}?(?P<geld>" + GELD + r")"
)
GEZAHLT_DANACH = suchmuster(r"(?P<geld>" + GELD + r") (?:einzahl|bezahl|zahl)\w*")
ZUM_BEZAHLEN = suchmuster(BEZAHLEN)

# W20: Der Satz bricht ab, obwohl es um Gewinn oder Rückerstattung geht
GEWINN_HINWEIS = suchmuster(
    r"(?:" + RUECKERSTATTUNG.pattern + r"|(?<!\w)(?:gewinne|gewinnst|gewinnen|gewinnt ihr|ihr gewinnt|Gewinnchancen?|\w*Verlosung|verlosen|verlost)(?!\w)"
    r"|(?<!\w)(?:du hast|hast du|" + SIE + " haben|haben " + SIE + r"|ihr habt|habt ihr)(?!\w)[^,]*?gewonnen(?!\w))"
)
BRICHT_AB = re.compile(r"\[unleserlich\]|(?:\.{3,}|…|\[\.\.\.\]|\[…\])$", re.IGNORECASE)


# --- Wortlisten und Muster für Signal 3 (Dateneingabe oder Login) ---

# LUECKE steht zwischen zwei Wörtern, die zusammengehören (L17). Sie endet an
# Komma, Strichpunkt und Doppelpunkt. Über "und" darf sie nur gehen, wenn danach eine
# Aufzählung weitergeht ("deinen Namen und deine Adresse"), nicht bei "und
# bewahre ...". Die Grenze von 120 Zeichen hält die Suche schnell.
AUFZAEHLUNG = r"(?:dein|Ihr|euer|eure|den |die |das |eine? )"
LUECKE = r"(?:(?!\b(?:und|oder) (?!" + AUFZAEHLUNG + r"))[^,;:]){0,120}?"
# Bei "gib ... ein" darf auch eine Aufzählung mit Komma dazwischenstehen
LUECKE_KOMMA = r"(?:(?!\b(?:und|oder) (?!" + AUFZAEHLUNG + r"))(?:[^,;:]|, (?=" + AUFZAEHLUNG + r"))){0,120}?"

# L7: "an", "ein", "hoch" und "mit" gehören zum Verb, wenn danach ein Satzzeichen,
# das Zeilen- oder Textende, "und", "oder" oder "um" folgt
VERBTEIL_ENDE = r"(?!\w)(?=[^\S\n]*(?:[.,!?:;…–)“\"\n]|$|(?:und|oder|um)(?!\w)))"

# L8: So sieht man, dass es um die eigenen Daten geht. MEIN sind die Formen auf
# die Frage "wen oder was?" ("bestätige deine Daten"), MEINER die übrigen
# ("mit deiner Kundennummer", "Bestätigung Ihrer Daten").
MEIN = r"(?<!\w)(?:dein(?:e|en)?|(?-i:Ihr(?:e|en)?|IHR(?:E|EN)?)|euer|eure|euren)(?!\w)"
MEINER = r"(?<!\w)(?:deine[mnrs]?|(?-i:Ihre[mnrs]?|IHRE[MNRS]?)|eure[mnrs]?|dein|(?-i:Ihr|IHR)|euer)(?!\w)"
# "in deinem Konto" nennt nur den Ort, dort wird nichts angegeben. Python erlaubt in
# (?<!...) nur Muster mit fester Länge, deshalb ber für "über" und f.r für "für".
KEIN_ORT = r"(?<!in\s)(?<!an\s)(?<!auf\s)(?<!bei\s)(?<!unter\s)(?<!ber\s)(?<!von\s)(?<!aus\s)(?<!f.r\s)(?<!fuer\s)(?<!zu\s)"
# Zwischen "deine" und den Daten dürfen bis zu zwei Eigenschaftswörter stehen ("deine
# neue Adresse"). Phase 2: oder ein anderes kleingeschriebenes Wort und höchstens ein
# Eigenschaftswort ("deine aktuell hinterlegte Adresse"), aber nicht "und" oder "oder".
ADJEKTIV = r"(?:(?:\w+e[nrsm]? ){0,2}|(?!(?:und|oder)(?!\w))(?-i:[^\WA-ZÄÖÜ])\w* (?:\w+e[nrsm]? )?)"

# L8, L12, L15: eigene Daten. "Unterlagen" und "Einstellungen" fehlen absichtlich.
DATEN_GENAU = (
    r"(?:E-?Mail-?Adressen?|Kundennummer|Mitgliedsnummer|Kontonummer|Telefonnummer|Mobilfunknummer|Geburtsdatum"
    r"|(?-i:IBAN)|Identität)"
)
DATEN = (
    r"(?:" + DATEN_GENAU + r"|[\w-]*(?:Daten|Zahlungsinformationen|Angaben?|Adressen?|Profils?|Ausweis(?:es)?)|Passw(?:o|ö)rt(?:er|s)?"
    r"|(?-i:PIN|TAN)|(?:Bestätigungs|Sicherheits|Anmelde)-?codes?)(?!\w)"
)
# Diese Daten brauchen kein "deine" oder "Ihre" davor
DATEN_OHNE_DEIN = (
    r"(?<![\w-])(?:\w*Kartendaten|Zahlungsdaten|Zahlungsinformationen|Identitätsdaten|Legitimationsdaten|Passwort|(?:\w+-)?(?-i:PIN|TAN)"
    r"|(?:Bestätigungs|Sicherheits|Anmelde)-?code)(?!\w)"
)
# Kurzform ohne Artikel: "Bitte E-Mail-Adresse bestätigen", "mit Kundennummer"
DATEN_KURZ = r"(?:^|(?<=bitte\s)|(?<=jetzt\s)|(?<=hier\s)|(?<=mit\s))" + DATEN_GENAU + r"(?!\w)"

MIT_DATEN = r"(?<!\w)mit (?:" + MEINER + " " + ADJEKTIV + DATEN + "|" + DATEN_OHNE_DEIN + "|" + DATEN_GENAU + r"(?!\w))"
EIGENE_DATEN = (
    r"(?:" + KEIN_ORT + MEIN + " " + ADJEKTIV + DATEN + "|" + DATEN_OHNE_DEIN + "|" + DATEN_KURZ + "|" + MIT_DATEN
    + r"|(?<!\w)Kopie (?:deines|(?-i:Ihres|IHRES)|eures) " + ADJEKTIV + DATEN + r")"
)
# L11: Das eigene Konto zählt nur bei "bestätigen" und "verifizieren"
EIGENES_KONTO = KEIN_ORT + MEIN + " " + ADJEKTIV + r"[\w-]*Konto(?!\w)"
# L16: Diese Dokumente zählen beim Hochladen auch ohne "deine"
DOKUMENT = (
    r"(?<!\w)(?:[\w-]*Ausweis(?:es|e|kopie)?|(?:Reise)?pass(?:es)?|Führerscheins?|Kontoausz(?:ug|ugs|üge)"
    r"|[\w-]*Zeugnis(?:ses|se)?|Fotos? von (?:dir|" + SIE + r"|Ihnen|euch|sich))(?!\w)"
)
NEUES_PASSWORT = r"(?<!\w)neues Passwort(?!\w)"

# L5: Darauf muss sich "anmelden" beziehen
ZUGANG = r"(?<!\w)(?:[\w-]*(?:Konto|Portals?|Zugang)|(?:[\w-]+-)?App)(?!\w)"
ZUGANG_ODER_DATEN = r"(?:" + ZUGANG + "|" + EIGENE_DATEN + r")"
# L5: Dann geht es um eine Veranstaltung und nicht um einen Login
VERANSTALTUNG = suchmuster(
    r"(?<!\w)(?:(?:zum|zur|für) (?:\w+ ){0,2}(?:\w*fest|Kurs|Training|Termin|Veranstaltung)|Teilnahme)(?!\w)"
)
TEILNEHMEN = re.compile(r"\bteil(?:zu)?nehmen\b", re.IGNORECASE)
ZWECK = suchmuster(r"(?<!\w)(?:zum|zur|für)(?!\w)(?! (?:\w+ )?" + ZUGANG + r")")


def befehl(du, ihr, sie):
    """Baut das Muster für die drei Befehlsformen eines Verbs (L1, G7).

    "ich bestätige" ist kein Befehl. Die Form mit "ihr" sieht oft aus wie eine
    Vergangenheit ("wurde bestätigt"), deshalb zählt sie nur am Satzanfang,
    nach einem Komma oder nach "bitte".
    """
    return (
        r"(?:(?<!\w)(?<!ich\s)" + du + r"(?!\w)(?! ich(?!\w))"
        r"|(?:^|(?<=,\s)|(?<=bitte\s))" + ihr + r"(?!\w)"
        r"|(?<!\w)" + sie + " " + SIE + r"(?!\w))"
    )


# "teil" und "schick" sind nicht immer Befehle: "der erste Teil", "nimm teil", "das
# Trikot ist schick". Sie zählen deshalb nur an einer Stelle, an der ein Befehl stehen
# kann, oder wenn danach noch etwas kommt ("schick uns ..."), aber nicht "und" oder "aus".
BEFEHL_STELLE = (
    r"(?:^|(?<=\n)|(?<=[,:;]\s)|(?<=bitte\s)|(?<=jetzt\s)|(?<=hier\s)|(?<=dann\s)|(?<=und\s)|(?<=oder\s))"
)
GEHT_WEITER = r"(?!\w)(?!\s*(?:[,;!?]|\.(?!\.)))"
NOCH_ETWAS = r"(?= (?!(?:und|oder|aus)(?!\w))\w)"
SCHICK = (
    r"(?<!das\s)(?<!die\s)(?<!der\s)(?<!eine\s)(?:" + BEFEHL_STELLE + r"schicke?" + GEHT_WEITER
    + r"|schicke?" + NOCH_ETWAS + r")"
)
# Das Hauptwort "Teil" ist großgeschrieben, der Befehl nur am Anfang ("Teil uns ... mit")
TEIL = (
    r"(?:" + BEFEHL_STELLE + r"(?-i:t)eile?" + GEHT_WEITER + r"|(?-i:t)eile?" + NOCH_ETWAS
    + r"|(?:^|(?<=\n)|(?<=[,:]\s)|(?<=bitte\s))teile?" + GEHT_WEITER + r")"
)

# L9: Jede Zeile ist eine Tätigkeit:
# (Befehl, Verbteil am Ende, Grundform, Form mit "zu", Partizip, Hauptwort)
BESTAETIGEN = [
    (befehl("bestätige", "bestätigt", "bestätigen"), "", "bestätigen", "zu bestätigen", "bestätigt", "Bestätigung"),
    (befehl("verifiziere", "verifiziert", "verifizieren"), "", "verifizieren", "zu verifizieren", "verifiziert", "Verifizierung"),
]
HOCHLADEN = [
    (befehl("lade?", "ladet", "laden"), "hoch", "hochladen", "hochzuladen", "hochgeladen", "Hochladen"),
]
TAETIGKEITEN = BESTAETIGEN + HOCHLADEN + [
    (befehl("aktualisiere", "aktualisiert", "aktualisieren"), "", "aktualisieren", "zu aktualisieren", "aktualisiert", "Aktualisierung"),
    (befehl("gib", "gebt", "geben"), "ein", "eingeben", "einzugeben", "eingegeben", "Eingabe"),
    (befehl("gib", "gebt", "geben"), "an", "angeben", "anzugeben", "angegeben", "Angabe"),
    (befehl("ändere", "ändert", "ändern"), "", "ändern", "zu ändern", "geändert", "Änderung"),
    (befehl(TEIL, "teilt", "teilen"), "mit", "mitteilen", "mitzuteilen", "mitgeteilt", "Mitteilung"),
    (befehl("nenne?", "nennt", "nennen"), "", "nennen", "zu nennen", "genannt", "Nennung"),
    (befehl("ergänze", "ergänzt", "ergänzen"), "", "ergänzen", "zu ergänzen", "ergänzt", "Ergänzung"),
    (befehl("vervollständige", "vervollständigt", "vervollständigen"), "", "vervollständigen", "zu vervollständigen", "vervollständigt", "Vervollständigung"),
    (befehl("sende?", "sendet", "senden"), "", "senden", "zu senden", "gesendet", "Sendung"),
    (befehl(SCHICK, "schickt", "schicken"), "", "schicken", "zu schicken", "geschickt", "Schicken"),
]
ANTWORTEN = [
    (befehl("antworte", "antwortet", "antworten"), "", "antworten", "zu antworten", "geantwortet", "Antwort"),
]
WAEHLEN = [   # "Wähle ein neues Passwort" gilt als "Passwort ändern"
    (befehl("wähle?", "wählt", "wählen"), "", "wählen", "zu wählen", "gewählt", "Wahl"),
]
# L4: Anmelden, einloggen, registrieren und Konto erstellen
ANMELDEN = [
    (befehl("melde? dich", "meldet euch", r"melden") + r"(?: sich)?", "an", "anmelden", "anzumelden", "angemeldet", "Anmeldung"),
]
EINLOGGEN = [
    (befehl("logge? dich", "loggt euch", "loggen") + r"(?: sich)?", "ein", "einloggen", "einzuloggen", "eingeloggt", "Log-?in"),
]
# Phase 2: "(Re-)Authentifizierung" zählt wie ein Login, "Zwei-Faktor-Authentifizierung" nicht
AUTHENTIFIZIEREN = [
    (befehl("(?:re-?)?authentifiziere dich", "(?:re-?)?authentifiziert euch", "(?:re-?)?authentifizieren") + r"(?: sich)?", "",
     "(?:re-?)?authentifizieren", "zu (?:re-?)?authentifizieren", "(?:re-?)?authentifiziert", r"(?<!-)(?:Re-?)?Authentifizierung"),
]
REGISTRIEREN = [
    (befehl("registriere dich", "registriert euch", "registrieren") + r"(?: sich)?", "", "registrieren", "zu registrieren", "registriert", "Registrierung"),
]
KONTO_ERSTELLEN = [
    (befehl("erstelle?", "erstellt", "erstellen"), "", "erstellen", "zu erstellen", "erstellt", "Erstellung"),
    (befehl("lege?", "legt", "legen"), "an", "anlegen", "anzulegen", "angelegt", "Anlegen"),
]
KONTO = r"(?<!\w)[\w-]*Konto(?!\w)"

# L1: Auslöser. "Solltest du ..." am Satzanfang bedeutet "falls", deshalb die
# Bedingung (?!^) (nicht am Anfang) und (?<!,\s) (nicht nach einem Komma).
MUSS = (
    r"(?<!\w)(?:du (?:musst|sollst|solltest)|" + SIE + r" (?:müssen|sollen|sollten)|ihr (?:müsst|sollt|solltet)"
    r"|musst du|sollst du|müssen " + SIE + r"|sollen " + SIE + r"|müsst ihr"
    r"|(?!^)(?<!,\s)(?:solltest du|sollten " + SIE + r"|solltet ihr))(?!\w)"
)
MUSS_AM_ENDE = r"(?:musst|sollst|solltest|müssen|sollen|sollten|müsst|sollt|solltet)(?!\w)"
KURZ = r"(?<!\w)(?:bitte|jetzt|hier)(?!\w)"
NOTWENDIG = r"(?<!\w)(?:erforderlich|notwendig)(?!\w)"
# "Wir bitten Sie, ...", auch "daher bitten wir Sie, ..." oder "wir bitten dich daher, ..."
WIR_BITTEN = r"(?<!\w)(?:wir bitten|bitten wir) (?:dich|euch|" + SIE + r")(?: \w+){0,2},?(?!\w)"


def aufforderungen(taetigkeiten, objekt=""):
    """Baut für jede Tätigkeit alle Formen der Aufforderung (L1).

    objekt ist das Muster für das, was man angeben soll. Ohne objekt reicht die
    Tätigkeit allein ("Jetzt einloggen"). Ergebnis: Liste von Paaren
    (art, suchmuster).
    """
    formen = []
    ziel = LUECKE + objekt if objekt else ""
    for form_befehl, verbteil, grundform, mit_zu, partizip, hauptwort in taetigkeiten:
        grundform = r"(?<!\w)" + grundform + r"(?!\w)"
        # "bestätige deine Daten", "gib deine Daten ein"
        if verbteil:
            ziel_im_verb = LUECKE_KOMMA + objekt if objekt else ""
            muster = form_befehl + ziel_im_verb + LUECKE_KOMMA + r"(?<!\w)" + verbteil + VERBTEIL_ENDE
        else:
            muster = form_befehl + ziel
        formen.append(("befehl", muster))
        # "du musst deine Daten bestätigen", "..., dass du deine Daten bestätigen musst"
        formen.append(("muss", MUSS + ziel + LUECKE + grundform))
        formen.append(("muss", r"(?<!\w)(?:du|" + SIE + r"|ihr)(?!\w)" + ziel + LUECKE + grundform + " " + MUSS_AM_ENDE))
        # "bitte deine Daten bestätigen", "jetzt einloggen", aber nicht "bitte bestätigen Sie"
        formen.append(("kurz", KURZ + ziel + LUECKE + grundform + "(?! " + SIE + ")"))
        # "Bestätigung deiner Daten erforderlich", "erforderlich, deine Daten zu bestätigen"
        ziel_danach = ziel
        if objekt == EIGENE_DATEN:
            ziel_danach = LUECKE + r"(?:" + MEINER + " " + ADJEKTIV + DATEN + "|" + DATEN_OHNE_DEIN + r")"
        elif objekt == EIGENES_KONTO:
            ziel_danach = LUECKE + MEINER + " " + ADJEKTIV + r"[\w-]*Kontos?(?!\w)"
        nomen = r"(?<!\w)" + hauptwort + r"(?!\w)"
        formen.append(("notwendig", nomen + ziel_danach + LUECKE + NOTWENDIG))
        formen.append(("notwendig", NOTWENDIG + LUECKE + nomen + ziel_danach))
        formen.append(("notwendig", NOTWENDIG + r",?" + ziel + LUECKE + r"(?<!\w)" + mit_zu + r"(?!\w)"))
        # "wir bitten Sie, Ihre Daten zu bestätigen"
        formen.append(("bitten", WIR_BITTEN + ziel + LUECKE + r"(?<!\w)" + mit_zu + r"(?!\w)"))
        # "deine Daten müssen bestätigt werden"
        if objekt:
            formen.append(("passiv", objekt + LUECKE + r"(?<!\w)(?:muss|müssen)(?!\w)" + LUECKE + partizip + r" werden(?!\w)"))
            formen.append(("passiv", r"(?<!\w)(?:muss|müssen)(?!\w)" + ziel + LUECKE + partizip + r" werden(?!\w)"))
    return [(art, suchmuster(muster)) for art, muster in formen]


# Phase 2: Diese Befehle führen zu einer Seite, auf der man etwas eingibt
KLICKEN = befehl("(?:klicke?|tippe|nutze|verwende|öffne|besuche|folge)", "(?:klickt|tippt|nutzt|verwendet|öffnet|besucht|folgt)",
                 "(?:klicken|tippen|nutzen|verwenden|öffnen|besuchen|folgen)")
# "dass du deine Adresse bestätigst": Tätigkeiten aus L9 am Ende eines Nebensatzes
VERB_AM_ENDE = (
    r"(?<!\w)(?:bestätigst|verifizierst|hochlädst|aktualisierst|eingibst|angibst|änderst|mitteilst|nennst|ergänzt"
    r"|vervollständigst|sendest|schickst|" + "|".join(taetigkeit[2] for taetigkeit in TAETIGKEITEN) + r")(?!\w)"
)


def hauptwort_formen(hauptwort, ziel):
    """Baut Aufforderungen, in denen die Tätigkeit ein Hauptwort ist (Phase 2).

    Ein Hauptwort allein ("Die Bestätigung deiner Adresse ist da") reicht nicht,
    es muss immer noch eine Pflicht, eine Bitte oder ein Befehl dabeistehen.
    """
    nomen = r"(?<!\w)" + hauptwort + " " + ziel
    muss = r"(?<!\w)(?:muss|müssen)(?!\w)"
    erfolgen = r"(?<!\w)(?:erfolgen|(?:durchgeführt|abgeschlossen|vorgenommen) werden)(?!\w)"
    zur = r"(?<!\w)(?:zur|für die) " + hauptwort + " " + ziel
    formen = [
        # "Die Bestätigung deiner Adresse muss bis Montag erfolgen"
        ("passiv", nomen + LUECKE + muss + LUECKE + erfolgen),
        # "Wir bitten um Bestätigung deiner Adresse"
        ("bitten", r"(?<!\w)bitten (?:\w+ ){0,2}um (?:\w+e[nr]? ){0,2}" + nomen),
        # "Zur Bestätigung deiner Adresse klicke hier", "Klicke hier zur Bestätigung deiner Adresse"
        ("befehl", zur + LUECKE + KLICKEN),
        ("befehl", KLICKEN + LUECKE + zur),
        # "Führe die Bestätigung deiner Adresse durch"
        ("befehl", befehl("führe?", "führt", "führen") + LUECKE + nomen + LUECKE + r"(?<!\w)durch" + VERBTEIL_ENDE),
    ]
    return [(art, suchmuster(muster)) for art, muster in formen]


# L18: So sieht es aus, wenn ein Satz abbricht
ABBRUCH = r"\s*(?:\.{3,}|…|\[\.\.\.\]|\[…\]|\[unleserlich\])"

# Diese Aufforderungen sind für sich allein eindeutig. "Logge dich ..." zählt auch
# ohne "ein", weil die Handlung schon klar ist (L18).
LOGIN_AUFFORDERUNGEN = (
    aufforderungen(TAETIGKEITEN, EIGENE_DATEN)
    + aufforderungen(BESTAETIGEN, EIGENES_KONTO)
    + aufforderungen(HOCHLADEN, DOKUMENT)
    + aufforderungen(ANTWORTEN, MIT_DATEN)
    + aufforderungen(WAEHLEN, NEUES_PASSWORT)
    + aufforderungen(EINLOGGEN)
    + aufforderungen(KONTO_ERSTELLEN, KONTO)
    + aufforderungen(AUTHENTIFIZIEREN)
    + hauptwort_formen(r"(?:" + "|".join(taetigkeit[5] for taetigkeit in TAETIGKEITEN) + ")",
                       r"(?:" + MEINER + " " + ADJEKTIV + DATEN + "|(?:der |dieser )?" + DATEN_OHNE_DEIN + ")")
    + hauptwort_formen("(?:Bestätigung|Verifizierung)", MEINER + " " + ADJEKTIV + r"[\w-]*Kontos?(?!\w)")
    # "Es ist erforderlich, dass du deine Adresse bestätigst"
    + [("notwendig", suchmuster(NOTWENDIG + r",? dass (?:du|" + SIE + r"|ihr)(?!\w)" + LUECKE + EIGENE_DATEN + LUECKE + VERB_AM_ENDE))]
    + [("befehl", suchmuster(EINLOGGEN[0][0] + r"(?=" + ABBRUCH + r")"))]
)
# Diese brauchen im selben Satz noch einen Bezug (L4, L5)
LOGIN_MIT_BEZUG = [
    (aufforderungen(ANMELDEN), suchmuster(ZUGANG)),
    (aufforderungen(REGISTRIEREN), suchmuster(ZUGANG_ODER_DATEN)),
]

# Keine Aufforderung: "Wenn du dein Passwort ändern musst ..."
BEDINGUNG = re.compile(r"\b(?:wenn|falls|sobald|ob)\b", re.IGNORECASE)
# Keine Aufforderung: "Mit dem Klick bestätigen Sie Ihre Angaben"
FESTSTELLUNG = re.compile(r"\s*(?:mit|durch|damit|hiermit|dadurch|somit|so|wie|wo)\b", re.IGNORECASE)
# L2: Eine echte Kurzform hat keine handelnde Person: "Bitte anmelden", aber
# nicht "Hier kannst du dich anmelden" oder "Jetzt werden wir ..."
# "Ihr" ist nur eine Person, wenn ein Verb folgt ("Ihr habt"), sonst gehört es zu
# einem Hauptwort ("Bitte Ihr Konto bestätigen").
KEINE_KURZFORM = re.compile(
    r"\b(?:ich|du|wir|(?-i:ihr|Ihr(?=\s+(?:[a-zäöü]\w*t|seid)\b))|sie|er|es|man|dass|weil|damit|bevor|nachdem|kannst|kann|k(?:ö|oe)nn(?:t|en|test|ten)"
    r"|wird|werden|m(?:ö|oe)chten?|wollen|will|d(?:ü|ue)rfen)\b",
    re.IGNORECASE,
)
DURCH_UNS = re.compile(r"\b(?:von|durch) uns\b", re.IGNORECASE)

# L3: Buttons, die allein in einer Zeile stehen und eindeutig sind
GRUNDFORMEN = "|".join(taetigkeit[2] for taetigkeit in TAETIGKEITEN)
BUTTON_EINDEUTIG = suchmuster(
    r"(?:(?:jetzt |hier )?(?:zum )?Log-?in|einloggen"
    r"|(?:" + DATEN_OHNE_DEIN + "|" + DATEN_GENAU + "|" + MEIN + " " + ADJEKTIV + DATEN + r") (?:" + GRUNDFORMEN + r")"
    r"|" + MEIN + " " + ADJEKTIV + r"[\w-]*Konto (?:bestätigen|verifizieren)"
    r"|" + DOKUMENT + r" hochladen"
    r"|(?:im|in|über) (?:\w+ )?" + ZUGANG + r" anmelden"
    r"|" + KONTO + r" (?:erstellen|anlegen))"
)
# L6, L18: Buttons, bei denen offenbleibt, worum es geht. Sie gelten als vollständig.
BEFEHLE = "|".join(taetigkeit[0] for taetigkeit in TAETIGKEITEN)
BUTTON_UNKLAR = suchmuster(
    r"(?:(?:jetzt|hier|bitte) )*(?:" + GRUNDFORMEN + "|anmelden|registrieren|" + BEFEHLE + r")(?: (?:jetzt|hier|bitte))*[.!]?"
)

# L18: Die Aufforderung bricht direkt nach der Tätigkeit ab
KLEINE_WOERTER = r"(?: (?:bitte|jetzt|hier|noch|kurz|uns|mir|den|die|das|deine?[mnrs]?|Ihre?[mnrs]?|eure?[mnrs]?|euer)(?!\w)){0,3}"
ANTWORTE_MIT = befehl("antworte", "antwortet", "antworten") + " mit"
LOGIN_ABBRUCH = suchmuster(
    r"(?:" + BEFEHLE + "|" + ANTWORTE_MIT + "|" + KURZ + KLEINE_WOERTER + r" (?:" + GRUNDFORMEN + "|anmelden|registrieren)" + r")"
    + KLEINE_WOERTER + ABBRUCH
)
# Am Textende ohne Punkt: "Bitte bestätige deine"
LOGIN_TEXTENDE = suchmuster(r"(?:" + BEFEHLE + "|" + ANTWORTE_MIT + r")" + KLEINE_WOERTER + r"\s*$")


# --- Wortlisten und Muster für Signal 2 (Drohung oder negative Folgen) ---

# Kleine Bausteine: ein kleingeschriebenes Wort (oder eins nur aus Großbuchstaben),
# ein Hauptwort, ein kurzes Stück im selben Satzteil (nicht über "und", "oder", "aber" hinweg)
KLEIN = r"(?:(?:(?-i:[^\WA-ZÄÖÜ])[\w-]*|(?-i:[A-ZÄÖÜ]{2,})(?!\w)) ){0,2}"
HAUPTWORT = r"(?-i:[A-ZÄÖÜ])[\w-]*(?!\w)"
MITTE = r"(?!\w)(?:(?!\b(?:und|oder|aber)\b)[^,;:]){0,60}?(?<!\w)"
DEIN_ODER_DER = r"(?:" + MEINER + r"|(?<!\w)(?:der|die|das|den|dem|des)(?!\w))"
MODAL = r"(?:kann|könnte|muss|müsste|können|könnten|müssen|müssten)"
HILFSVERB = r"(?<!\w)(?:wird|werden|würde|ist|sind|wurde|bleibt|" + MODAL + r")(?!\w)"
DU_KANNST = (
    r"(?<!\w)(?:(?:kannst|könntest) du|(?:können|könnten) " + SIE + r"|könn(?:t|tet) ihr"
    r"|du (?:kannst|könntest)|" + SIE + r" (?:können|könnten)|ihr könn(?:t|tet))(?!\w)"
)

# D7: Nur bei diesen Gegenständen zählt eine Sperre, eine Turnhalle zählt nicht
GEGENSTAND = (
    r"(?:[\w-]*(?:Konto|Zugang|Zugriff|Profil|Karte|Mitgliedschaft|Abonnement|Abo)s?"
    r"|[\w-]*(?:Konten|Zugänge|Zugängen|Zugriffen?|Profilen?|Karten|Mitgliedschaften)"
    r"|(?:[\w-]+-)?Apps?|Gerät(?:e?s|en?)?)(?!\w)"
)
DEIN_GEGENSTAND = DEIN_ODER_DER + " " + KLEIN + GEGENSTAND

# D8: Wörter für eine Sperre oder Löschung, als Partizip, Grundform und Hauptwort
GESPERRT = (
    r"(?:gesperrt|eingeschränkt|deaktiviert|gelöscht|geschlossen|ausgesetzt|blockiert|gekündigt"
    r"|beendet|stillgelegt|pausiert)"
)
SPERREN = r"(?:sperren|einschränken|deaktivieren|löschen|schließen|aussetzen|blockieren|kündigen|beenden|stilllegen|pausieren)"
SPERRUNG = (
    r"(?:Sperre|(?:Sperrung|Einschränkung|Deaktivierung|Löschung|Schließung|Aussetzung|Blockierung"
    r"|Kündigung|Beendigung|Stilllegung|Pausierung)(?:en)?)(?!\w)"
)

# D10: Gebühr oder Strafe. Hier reicht das Wort selbst als Beleg.
GEBUEHR = (
    r"(?<!\w)(?:[\w-]*Gebühr(?:en)?|[\w-]*Strafen?|Sanktion(?:en)?|Bußgeld(?:er)?|Säumniszuschl(?:ag|äge)"
    r"|Verzugszinsen|Inkasso[\w-]*|Zusatzkosten|Mehrkosten)(?!\w)"
)
# D10: Eine Preiserhöhung zählt nicht, eine Gebühr, die wegfällt, auch nicht
KEINE_STRAFE = suchmuster(r"(?<!\w)(?:steig(?:t|en)|erhöh(?:t|en)|entf(?:ä|a)ll(?:t|en)|gespart|sparst|sparen)(?!\w)")
# D11: "Anzeige" kann auch ein Bildschirm sein ("die Anzeige bleibt dunkel"). Mit "die",
# "deine" usw. zählt das Wort nur, wenn im Satzteil danach z. B. "Polizei" steht.
ANZEIGE = (
    r"(?:Strafanzeige|Anzeige(?=[^,;:]*?(?:Polizei|erstatt|gestellt|verhinder|vermeide))"
    r"|(?<!die\s)(?<!der\s)(?<!deine\s)(?<!deiner\s)(?<!Ihre\s)(?<!Ihrer\s)(?<!eure\s)(?<!unsere\s)(?<!unserer\s)"
    r"(?<!blinkt\seine\s)(?<!leuchtet\seine\s)(?<!erscheint\seine\s)Anzeige)"
)
# D11, D12: rechtliche Folge
RECHT = (
    r"(?<!\w)(?:rechtlichen? (?:Schritten?|Folgen)|Kündigung|" + ANZEIGE + r"|(?:vor|beim|ans) Gericht|Klage"
    r"|Meldung an (?:die |eine |das )?[\w-]*Behörden?)(?!\w)"
)

# "deine Anmeldung", aber nicht "ohne deine Bestätigung"
DEIN_ETWAS = r"(?<!ohne\s)" + MEINER + " " + KLEIN + HAUPTWORT

# D14: ein Vorteil, der dem Empfänger schon zusteht
DEIN_VORTEIL = (
    r"(?:" + DEIN_ETWAS
    + "|" + DEIN_ODER_DER + " " + KLEIN + r"[\w-]*(?:Anspruch|Guthaben|Gutschein|Vorteil|Platz)(?!\w))"
)
VERFAELLT = r"(?<!\w)(?:verfällt|verfallen|erlischt|erlöschen)(?!\w)"
DU_VERLIERST = r"(?<!\w)(?:verlierst du|verlieren " + SIE + r"|verliert ihr|du verlierst|" + SIE + r" verlieren|ihr verliert)(?!\w)"

# D13: Abbruch eines Vorgangs. "nicht bearbeitet" enthält sein eigenes "nicht".
DEIN_VORGANG = r"(?:" + DEIN_ETWAS + r"|(?<!\w)(?:der|den) Vorgang(?!\w))"
ABSENDER = r"(?:zurück an den Absender|an den Absender zurück)(?!\w)"
ES_ODER_DAS = r"(?:es|er|sie|" + DEIN_ODER_DER + " " + KLEIN + HAUPTWORT + r")"


def passiv_formen(gegenstand, partizip):
    """Baut "wird dein Konto gesperrt", "dein Konto wird gesperrt" und
    "(dass) dein Konto gesperrt wird"."""
    partizip = r"(?<!\w)" + partizip + r"(?!\w)"
    return [
        HILFSVERB + r"(?: \w+){0,3}? " + gegenstand + MITTE + partizip + r"(?: werden(?!\w))?",
        gegenstand + MITTE + HILFSVERB + MITTE + partizip + r"(?: werden(?!\w))?",
        gegenstand + MITTE + partizip + r" (?:werden " + MODAL + r"|wird|werden|ist)(?!\w)",
    ]


def wir_formen(gegenstand, grundform):
    """Baut "sperren wir dein Konto" und "müssen wir dein Konto sperren"."""
    return [
        r"(?<!\w)(?:" + grundform + " wir|wir " + grundform + r")(?: \w+){0,2}? " + gegenstand,
        r"(?<!\w)(?:(?:werden|" + MODAL + r") wir|wir (?:werden|" + MODAL + r")|wir) " + gegenstand
        + MITTE + grundform + r"(?!\w)",
    ]


# Alle Nachteile, geordnet nach Gruppen. Der Beleg ist genau das gefundene Stück (D21).
SPERRE_FORMEN = passiv_formen(DEIN_GEGENSTAND, GESPERRT) + wir_formen(DEIN_GEGENSTAND, SPERREN) + [
    r"(?<!\w)schränken wir " + DEIN_GEGENSTAND + MITTE + r"ein(?!\w)",
    r"(?<!\w)setzen wir " + DEIN_GEGENSTAND + MITTE + r"aus(?!\w)",
    r"(?<!\w)legen wir " + DEIN_GEGENSTAND + MITTE + r"still(?!\w)",
    # "dein bereits gesperrtes Bibliothekskonto"
    DEIN_ODER_DER + r" (?:\w+ )?" + GESPERRT + r"e[nrsm]? " + GEGENSTAND,
    # "Sperrung deines Kontos", "Kontosperrung"
    r"(?<!\w)" + SPERRUNG + " (?:von |für |bei )?" + DEIN_GEGENSTAND,
    r"(?<!\w)(?:Konto|Zugangs|Profil|Karten|Abo|App)-?" + SPERRUNG,
    # Phase 2: "kannst du deine App nur noch eingeschränkt nutzen", "steht dir dein Konto
    # nur eingeschränkt zur Verfügung"
    DU_KANNST + r"(?: \w+){0,2}? " + DEIN_GEGENSTAND + MITTE + r"eingeschränkt nutzen(?!\w)",
    r"(?<!\w)steht(?: \w+){0,2}? " + DEIN_GEGENSTAND + MITTE + r"eingeschränkt zur Verfügung(?!\w)",
    DEIN_GEGENSTAND + MITTE + r"steht" + MITTE + r"eingeschränkt zur Verfügung(?!\w)",
]
ABBRUCH_FORMEN = passiv_formen(DEIN_VORGANG, r"(?:abgebrochen|storniert)") + wir_formen(DEIN_VORGANG, "(?:abbrechen|stornieren)") + [
    r"(?<!\w)brechen wir " + DEIN_VORGANG + MITTE + r"ab(?!\w)",
    r"(?<!\w)(?:geht " + ES_ODER_DAS + "|" + ES_ODER_DAS + r" geht)" + MITTE + ABSENDER,
]
NICHT_BEARBEITET_FORMEN = passiv_formen(DEIN_VORGANG, "nicht bearbeitet") + wir_formen(DEIN_VORGANG, "nicht bearbeiten")
VERLUST_FORMEN = [
    VERFAELLT + r"(?: \w+){0,2}? " + DEIN_VORTEIL,
    DEIN_VORTEIL + MITTE + VERFAELLT,
    r"(?<!\w)" + MODAL + " " + DEIN_VORTEIL + MITTE + VERFAELLT,
    DU_VERLIERST + r"(?: \w+){0,2}? (?:" + DEIN_VORTEIL + "|" + DEIN_GEGENSTAND + ")",
    DU_KANNST + " (?:" + DEIN_VORTEIL + "|" + DEIN_GEGENSTAND + ")" + MITTE + r"verlieren(?!\w)",
    r"(?<!\w)wird " + MEINER + " " + KLEIN + r"[\w-]*Platz" + MITTE + r"weitergegeben(?!\w)",
    MEINER + " " + KLEIN + r"[\w-]*Platz" + MITTE + "wird" + MITTE + r"weitergegeben(?!\w)",
    r"(?<!\w)geben wir " + MEINER + " " + KLEIN + r"[\w-]*Platz" + MITTE + r"weiter(?!\w)",
    r"(?<!\w)(?:geht|gehen) " + DEIN_GEGENSTAND + MITTE + r"verloren(?!\w)",
    DEIN_GEGENSTAND + MITTE + "(?:geht|gehen)" + MITTE + r"verloren(?!\w)",
    DEIN_GEGENSTAND + MITTE + r"verloren (?:geht|gehen)(?!\w)",
    # Phase 2: der Nachteil als Hauptwort, "Verlust deines Kurszugangs"
    r"(?<!\w)(?:Verlust|Verfall) " + MEINER + " " + KLEIN
    + r"[\w-]*(?:Konto|Zugang|Zugriff|Profil|Mitgliedschaft|Abonnement|Abo|Anspruch|Guthaben|Gutschein|Vorteil|Platz|Punkt)(?:e?[sn])?(?!\w)",
]
# D9: "nicht mehr nutzen" enthält sein eigenes "nicht"
NICHT_MEHR_FORMEN = [
    DU_KANNST + MITTE + r"nicht mehr (?:\w+ )?nutzen(?!\w)",
    r"(?<!\w)(?:du|" + SIE + "|ihr)" + MITTE + r"nicht mehr (?:\w+ )?nutzen (?:kannst|können|könnt)(?!\w)",
]
# Phase 2: Was der Empfänger tun soll, als Hauptwort. "Bestätigung durch unser Team"
# macht nicht der Empfänger, "Prüfung" fehlt deshalb ganz.
HANDLUNG_ALS_WORT = (
    r"(?<!\w)(?:Bestätigung|Rückmeldung|Antwort|Bezahlung|Zahlung|Begleichung|Aktualisierung|Verifizierung"
    r"|(?:Re-?)?Authentifizierung|Registrierung|Anmeldung|Angaben?|Eingabe|Reaktion|Zustimmung|Rückgabe|Verlängerung"
    r"|Legitimation|Identifizierung)(?!\w)(?! (?:vom|seitens|unsere[rs]?)(?!\w))"
    r"(?! (?:durch|von) (?!(?:dich|dir|euch|Ihnen|" + SIE + r")(?!\w)))"
)
DEINE_HANDLUNG = r"(?:(?!(?:und|oder|unsere?[rnms]?)(?!\w))\w+ ){0,2}?" + HANDLUNG_ALS_WORT
# Phase 2: Der Vorgang läuft erst, wenn der Empfänger handelt
LAEUFT = r"(?:bearbeitet|weiterbearbeitet|fortgesetzt|abgeschlossen|ausgeführt|zugestellt|ausgeliefert|verschickt|versendet)(?!\w)(?: werden(?!\w))?"
WIRD_ODER_KANN = r"(?<!\w)(?:wird|werden|kann|können)(?!\w)"
ERST_NACH_FORMEN = [
    # "Deine Anmeldung wird erst nach deiner Rückmeldung bearbeitet"
    DEIN_VORGANG + MITTE + WIRD_ODER_KANN + MITTE + "erst nach " + DEINE_HANDLUNG + MITTE + LAEUFT,
    WIRD_ODER_KANN + " " + DEIN_VORGANG + MITTE + "erst nach " + DEINE_HANDLUNG + MITTE + LAEUFT,
    r"(?<!\w)erst nach " + DEINE_HANDLUNG + MITTE + WIRD_ODER_KANN + " " + DEIN_VORGANG + MITTE + LAEUFT,
]
ERST_WENN_FORMEN = [
    # "Dein Antrag wird erst bearbeitet, wenn du antwortest", "Erst wenn du ..., wird dein Antrag bearbeitet"
    DEIN_VORGANG + MITTE + WIRD_ODER_KANN + MITTE + LAEUFT,
    WIRD_ODER_KANN + " " + DEIN_VORGANG + MITTE + LAEUFT,
]
# D8, D18: Das Ende eines Abos zählt nur zusammen mit einer Verbindung
DEIN_ABO = DEIN_ODER_DER + " " + KLEIN + r"[\w-]*Abo(?:nnement)?(?!\w)"
ABO_FORMEN = [
    DEIN_ABO + MITTE + r"(?:läuft" + MITTE + r"aus|endet|ausläuft)(?!\w)",
    r"(?<!\w)läuft " + DEIN_ABO + MITTE + r"aus(?!\w)",
    r"(?<!\w)endet " + DEIN_ABO,
]
# D11: Die rechtliche Folge steht als Verb da
WERDEN_WIR = r"(?<!\w)(?:(?:werden|" + MODAL + r") wir|wir (?:werden|" + MODAL + r")|wir) "
DIR = r"(?:dir|euch|Ihnen)"
DICH = r"(?:dich|euch|" + SIE + r")"
BEI = r"(?: leider)?(?: bei (?:der |dem )?\w+)?"
BEHOERDE = r"[\w-]*Behörden?(?!\w)"
RECHT_VERB_FORMEN = [
    # "kündigen wir dir", aber nicht "kündigen wir dir den Termin an" (ankündigen)
    r"(?<!\w)(?:kündigen wir|wir kündigen) " + DIR + r"(?!\w)(?![^,;:.]*?(?<!\w)an" + VERBTEIL_ENDE + ")",
    WERDEN_WIR + DIR + MITTE + r"kündigen(?!\w)",
    HILFSVERB + " " + DIR + MITTE + r"gekündigt(?!\w)",
    # "zeigen wir dich (bei der Polizei) an". Zwischen "dich" und "an" darf sonst nichts
    # stehen, damit "zeigen wir euch die Termine an" nicht zählt.
    r"(?<!\w)zeigen wir " + DICH + BEI + " an" + VERBTEIL_ENDE,
    WERDEN_WIR + DICH + BEI + r" anzeigen(?!\w)",
    r"(?<!\w)verklagen wir " + DICH + r"(?!\w)",
    WERDEN_WIR + DICH + BEI + r" verklagen(?!\w)",
    r"(?<!\w)(?:wirst du|werden " + SIE + r"|werdet ihr)" + BEI + r" (?:angezeigt|verklagt)(?!\w)",
    r"(?<!\w)melden wir (?:" + DICH + "|das|es|dies)" + MITTE + BEHOERDE,
    WERDEN_WIR + "(?:" + DICH + "|das|es|dies)" + MITTE + BEHOERDE + r" melden(?!\w)",
]
NACHTEILE = [
    (gruppe, suchmuster(muster))
    for gruppe, formen in [
        ("sperre", SPERRE_FORMEN), ("abbruch", ABBRUCH_FORMEN), ("nicht bearbeitet", NICHT_BEARBEITET_FORMEN),
        ("verlust", VERLUST_FORMEN), ("nicht mehr", NICHT_MEHR_FORMEN), ("abo", ABO_FORMEN),
        ("erst nach", ERST_NACH_FORMEN), ("erst wenn", ERST_WENN_FORMEN),
        ("gebühr", [GEBUEHR]), ("recht", [RECHT] + RECHT_VERB_FORMEN),
    ]
    for muster in formen
]
# "sonst wird es gesperrt", "sonst verfällt er": Vorher muss stehen, worum es geht
NACHTEILE_MIT_ER = [
    ("sperre", suchmuster(HILFSVERB + " (?:es|er|sie)" + MITTE + GESPERRT + r"(?!\w)(?: werden(?!\w))?"),
     suchmuster(MEINER + " " + KLEIN + GEGENSTAND)),
    ("verlust", suchmuster(VERFAELLT + r" (?:es|er|sie)(?!\w)"), suchmuster(MEINER + " " + KLEIN + HAUPTWORT)),
]
WARTUNG = re.compile(r"wartung", re.IGNORECASE)      # D20

# D3: Verbindungen
SONST = suchmuster(r"(?<!\w)(?:sonst|ansonsten|andernfalls|(?:wenn|falls) nicht(?=,))(?!\w)")
# "Wenn du ... nicht": Es muss um den Empfänger gehen, sonst zählt auch schlechtes Wetter
EMPFAENGER = suchmuster(r"(?:(?<!\w)(?:du|dir|dich|" + SIE + r"|Ihnen|ihr|euch)(?!\w)|" + MEINER + ")")
WENN = re.compile(r"\s*(?:und |oder )?(?:wenn|falls)\b", re.IGNORECASE)
# Keine verlangte Handlung: "wenn du nicht kommen kannst", "wenn du kein Mitglied bist"
KEINE_HANDLUNG = suchmuster(r"(?<!\w)(?:bist|sind|seid|warst|waren|wart|kannst|können|könnt|möchtest|möchten|möchtet|willst|wollen|wollt)(?!\w)")
# "Falls wir keine Rückmeldung erhalten" bedeutet dasselbe wie "wenn du nicht antwortest"
KEINE_RUECKMELDUNG = suchmuster(
    r"(?<!\w)wir(?!\w)[^,;:]*?(?<!\w)keine (?:\w+ )?(?:Rückmeldung|Antwort|Bestätigung)(?!\w)[^,;:]*? (?:erhalten|bekommen)(?!\w)"
)
OHNE_DEINE = suchmuster(r"(?<!\w)ohne " + MEINER + r" (?:\w+ )?(?:Bestätigung|Rückmeldung)(?!\w)")
UM_VERHINDERN = suchmuster(r"(?<!\w)um [^,;:]*?zu (?:verhindern|vermeiden)(?!\w)")
# Phase 2: "um eine Sperrung zu vermeiden" zählt nur, wenn im selben oder im vorigen Satz
# steht, was gesperrt wird (D7)
NUR_SPERRUNG = suchmuster(r"(?<!\w)um (?:\w+ ){0,3}?(?P<nachteil>" + SPERRUNG + r") zu (?:verhindern|vermeiden)(?!\w)")
EIGENER_GEGENSTAND = suchmuster(MEINER + " " + KLEIN + GEGENSTAND)

# Phase 2: Neue Verbindungen im selben Satzteil. "auch ohne Rückmeldung" kann der
# Empfänger nicht verhindern.
OHNE_HANDLUNG = suchmuster(r"(?<!\w)(?<!auch\s)ohne " + DEINE_HANDLUNG)
BEI_NICHT = suchmuster(
    r"(?<!\w)bei (?:(?:\w+ )?(?:(?:fehlend|ausbleibend|ausstehend|unterlassen|versäumt)|nicht (?:\w+ )?(?:erfolgt|erhalten|eingegangen|abgegeben))e[nrsm]? "
    + DEINE_HANDLUNG + r"|(?:Nichtbeachtung|Nichtzahlung|Nichtbestätigung)(?!\w)"
    r"|(?:Ausbleiben|Fehlen) " + DEINE_HANDLUNG + ")"
)
BIS_ZU = suchmuster(r"(?<!\w)bis (?:zur|zu|zum (?:Eingang|Abschluss|Erhalt)) " + DEINE_HANDLUNG)
OHNE_ZU_HANDELN = (OHNE_HANDLUNG, BEI_NICHT, BIS_ZU)

# Phase 2: "Wenn/Falls/Sollte/Solange ... nicht" oder "... fehlt"
BEDINGUNG_AM_ANFANG = re.compile(r"\s*(?:und |oder )?(?:wenn|falls|sofern|sollte(?:n|st|t)?|solange)\b", re.IGNORECASE)
SOLLTE_SOLANGE = re.compile(r"\s*(?:und |oder )?(?:sofern|sollte(?:n|st|t)?|solange)\b", re.IGNORECASE)
FEHLT = suchmuster(r"(?<!\w)(?:fehlt|fehlen|ausbleibt|ausbleiben|aussteht|ausstehen|unterbleibt|unterbleiben|versäumst|versäumen|versäumt)(?!\w)")
DU_SELBST = suchmuster(r"(?<!\w)(?:du|" + SIE + r"|ihr)(?!\w)")
EINE_HANDLUNG = suchmuster(HANDLUNG_ALS_WORT)
DEINE_DATEN = suchmuster(MEINER + " " + ADJEKTIV + DATEN)
WIR = re.compile(r"\bwir\b", re.IGNORECASE)
WIR_ERHALTEN = re.compile(r"\b(?:erhalten|bekommen)\b", re.IGNORECASE)
# "Falls keine Anmeldung nötig ist" verlangt nichts
NICHT_NOETIG = suchmuster(r"(?<!\w)(?:nötig|notwendig|erforderlich|möglich)(?!\w)")
# "Solange deine Adresse nicht bestätigt ist": Das kann nur der Empfänger ändern
NICHT_BESTAETIGT = suchmuster(
    MEINER + " " + ADJEKTIV + "(?:" + DATEN + r"|[\w-]*Konto(?!\w))" + MITTE
    + r"nicht (?:\w+ )?(?:bestätigt|verifiziert|aktualisiert|ergänzt|vervollständigt|angegeben) (?:ist|sind|wurde|wurden|wird|werden)(?!\w)"
)

# Phase 2: Hier fehlt ein Komma ("Wenn du nicht antwortest wird ...", "... gesperrt wenn du ...").
# Die Gruppe "luecke" ist das Leerzeichen, an dem das Komma stehen müsste.
KOMMA_NACH_BEDINGUNG = suchmuster(
    r"(?:^|(?<=[,;:]\s))(?:wenn|falls|sofern|solange|sollte(?:n|st|t)?)(?!\w)[^,;:]*?"
    r"(?:(?<!\w)du(?!\w)[^,;:]*?(?-i:[^\WA-ZÄÖÜ])\w*st|" + SIE + r"(?!\w)[^,;:]*?(?-i:[^\WA-ZÄÖÜ])\w*n|fehlt|ausbleibt|aussteht|erfolgt)"
    r"(?P<luecke>\s)(?=(?:wird|werden|bleibt|verfällt|verfallen|erlischt|kannst|können|kann|müssen|verlierst|verlieren|\w+en wir)(?!\w))"
)
KOMMA_VOR_BEDINGUNG = suchmuster(r"(?<=\w)(?P<luecke>\s)(?=(?:wenn|falls|sofern|solange)(?!\w))")
DAMIT = re.compile(r"\s*damit\b", re.IGNORECASE)

# Verbindungen, die sich auf einen Nachteil in der Nähe beziehen (D1, D4)
UM_DAS_VERHINDERN = suchmuster(r"(?<!\w)um (?:das|dies) (?:\w+ )?zu (?:verhindern|vermeiden)(?!\w)")
UM_DIESE_VERHINDERN = {
    gruppe: suchmuster(r"(?<!\w)um (?:\w+ ){0,2}" + wort + r"[^,;:]*? zu (?:verhindern|vermeiden)(?!\w)")
    for gruppe, wort in [
        ("sperre", r"[\w-]*" + SPERRUNG), ("verlust", r"(?:Verlust|Verfall)"), ("nicht mehr", r"Verlust"),
        ("abbruch", r"(?:Abbruch|Stornierung)"), ("gebühr", GEBUEHR), ("recht", RECHT),
    ]
}
UM_ZU_BEHALTEN = suchmuster(r"(?<!\w)um (?:es|ihn|sie|" + DEIN_GEGENSTAND + "|" + DEIN_VORTEIL + r") (?:\w+ )?zu behalten(?!\w)")
# D18: "um weiter ... zu" oder "um weiterhin ... zu" zählt nur bei einem auslaufenden Abo
UM_WEITER = suchmuster(r"(?<!\w)um [^,;:]*?(?<!\w)weiter(?:hin)?(?!\w)[^,;:]*? \w*zu\w*(?!\w)")
# D19: Wörter, die zeigen, dass der Nachteil behoben werden soll
BEHEBEN = (
    r"(?:freischalten|freizuschalten|freigeschaltet|entsperr(?:en|t)|reaktivier(?:en|t)|wieder (?:\w+ )?aktivier(?:en|t)"
    r"|wiederherstellen|wiederherzustellen|wiederhergestellt|Einschränkung (?:\w+ )?(?:aufheben|aufzuheben|aufgehoben)"
    r"|wieder (?:\w+ ){0,2}(?:zu )?nutzen)(?!\w)"
)
ZUM_BEHEBEN = suchmuster(
    r"(?:(?<!\w)zur (?:Freischaltung|Entsperrung|Reaktivierung|Wiederherstellung)(?!\w)"
    r"|(?<!\w)(?:damit|um) [^,;:]*?(?<!\w)" + BEHEBEN + ")"
)
ERST = re.compile(r"\berst\b", re.IGNORECASE)
ERST_WENN = suchmuster(r"(?<!\w)erst(?!\w)[^,;:]*?,? ?(?<!\w)(?:wenn|nach)(?!\w)")
NUR_BEHEBEN = suchmuster(r"(?<!\w)" + BEHEBEN)

# D5: Aufforderungen wie in L1, aber mit beliebigen Tätigkeiten.
# Befehle mit "du" enden meist auf "e" ("bestätige"). Die häufigsten ohne "e"
# ("teil" und "schick" stehen schon in BEFEHLE):
BEFEHL_OHNE_E = (
    r"gib|nimm|lies|sieh|hilf|sprich|komm|bring|hol|sag|mach|meld|ruf|füll|zahl|lad|lös|räum|trag"
    r"|bestell|prüf|schau|lass|geh|bleib|schreib|such|kauf|buch|speicher|send|verlänger|erneuer"
)
# Diese Wörter enden auf "e", sind aber kein Befehl
KEIN_BEFEHL = (
    r"(?!(?:(?:ein|dein|ihr|eur|kein|sein|mein|unser|dies|jed|all|viel|einig|beid)e|die|sie|wie|bitte|heute|gerne"
    r"|danke|liebe|ohne|habe|hatte|hätte|werde|wurde|würde|wäre|könnte|konnte|möchte|sollte|wollte|müsste)(?!\w))"
)
# Danach geht es mit einem dieser Wörter weiter, oder der Satzteil ist zu Ende
NACH_BEFEHL = (
    r"(?=\s*(?:[,.!?:;]|$)| (?:bitte|dich|dir|uns|mir|es|ihn|sie|den|die|das|dem|der|einen?|eine[mr]?|dein\w*|jetzt|hier"
    r"|heute|einfach|noch|umgehend|sofort|im|in|am|an|auf|bei|beim|bis|zum|zur|mit|über|unter|alle|weitere?)(?!\w))"
)
SATZTEIL_ANFANG = r"(?:^|(?<=[,;:.!?]\s)|(?<=\n)|(?<=\bund\s)|(?<=bitte\s))"
AUFFORDERUNGEN = [(art, suchmuster(muster)) for art, muster in [
    ("befehl", SATZTEIL_ANFANG + KEIN_BEFEHL + r"(?:\w{2,}e|" + BEFEHL_OHNE_E + ")" + NACH_BEFEHL),
    ("befehl", BEFEHLE + "|" + ANTWORTEN[0][0] + "|" + ANMELDEN[0][0]),
    # "Holen Sie", aber nicht "können Sie" oder "wir informieren Sie"
    ("befehl", r"(?<!\w)(?<!wir\s)(?!(?:haben|hätten|können|könnten|werden|würden|dürfen|möchten|wollen|wenn|denn|dann"
               r"|wann|den|denen|in|an|von|erhalten|bekommen|finden|verlieren|sehen)(?!\w))\w+n " + SIE + r"(?!\w)"),
    ("befehl", SATZTEIL_ANFANG + r"(?!(?:ist|hat|habt|seid|wird|könnt|werdet)(?!\w))\w{2,}t (?:bitte|euch|euer|eure[nmrs]?)(?!\w)"),
    ("muss", MUSS + r"(?! nichts)[^,;:]*? \w+n(?!\w)"),
    ("kurz", KURZ + r"[^,;:]*? \w{2,}(?:en|ern|eln)(?=\s*(?:[,.!?:;]|$))"),
    ("bitten", WIR_BITTEN + r"[^,;:]*? (?:zu \w+n|\w+zu\w+n)(?!\w)"),
    ("notwendig", r"(?<!\w)(?:\w+ung|Antwort)(?!\w)[^,;:]*?" + NOTWENDIG),
    ("notwendig", NOTWENDIG + r",?[^,;:]*? (?:zu \w+n|\w+zu\w+n)(?!\w)"),
    ("passiv", r"(?<!\w)(?:muss|müssen)(?!\w)[^,;:]*? \w+ werden(?!\w)"),
]]

# D22: Der Text bricht nach "sonst" oder nach "wird dein Konto" ab. "Wie sonst" und
# "als sonst" sind vollständig, dort fehlt nichts.
DROHUNG_LUECKE = r"(?:(?<!\w)(?<!wie\s)(?<!als\s)(?:sonst|ansonsten|andernfalls)(?!\w)|(?<!\w)(?:wird|werden) " + DEIN_GEGENSTAND + ")"
DROHUNG_ABBRUCH = suchmuster(DROHUNG_LUECKE + ABBRUCH)
DROHUNG_TEXTENDE = suchmuster(DROHUNG_LUECKE + r"\s*$")


# --- Wortlisten und Muster für Signal 6 (Rechtschreib- oder Grammatikfehler) ---

# Hier wird suchmuster() nicht benutzt: "fuer" statt "für" ist kein Fehler (R13),
# und bei "noten" kommt es auf die Kleinschreibung an.
# (?<!\w) und (?!\w) bedeuten: Davor und danach steht kein Buchstabe.

# R3: Bekannte Fehlschreibungen. \w* erlaubt Endungen, z. B. "seperate".
FALSCHE_WOERTER = [
    "Adresen?", "Addressen?", r"seperat\w*", "Standart", "vorraus", r"warscheinlich\w*",
    r"entgültig\w*", "nähmlich", "vieleicht", r"interresant\w*", r"bestättig\w*",
    "zurük", "Passswort", "Passswörter", "Wiederspruchs?", "Wiedersprüche",
    r"Vorraussetzung\w*", r"vorraussichtlich\w*", "garnicht", "desweiteren",
    "Reperatur", "Reperaturen", "Rythmus",
]
# R13: eindeutig alte Schreibweisen
ALTE_WOERTER = ["daß", "muß", "mußt", "müßt", "läßt", "wußte", "bißchen", "Schluß"]
# R10: Diese Hauptwörter müssen großgeschrieben sein
HAUPTWOERTER = "noten|daten|adresse|konto|termin|rechnung|passwort|kurs"
# R11: falsch getrennte Wörter
GETRENNTE_WOERTER = (
    "Mitglieds +konto|Mitglieds +nummer|Kunden +nummer|Kurs +portal|Noten +heft"
    r"|Mitglieds +(?:Konto|Karte|Ausweis|Nummer(?! *\d))|(?:deine|Ihre|eure) +Kunden +Nummer"
)

# R6: Vor diesen Wörtern steht normalerweise ein Komma ...
NEBENSATZ_WOERTER = "ob|dass|weil|wenn|obwohl|falls|sobald|bevor|nachdem|sodass"
# ... außer direkt nach diesen Wörtern ("und dass", "auch wenn")
KEIN_KOMMA_NACH = re.compile(
    r"(?<!\w)(?:und|oder|aber|sondern|denn|als|auch|nur|selbst|außer|besonders|erst|immer"
    r"|vor\s+allem|so|ohne|statt|anstatt|bis|wie|nicht|gerade|sogar|kurz|egal"
    r"|insbesondere|je\s+nachdem)$", re.IGNORECASE)
# ... außer am Satzanfang ("Also wenn du magst, ..."). Dort sind diese Wörter
# großgeschrieben, oder davor steht eine leere Zeile (G4). "doch" und "also" dürfen
# auch direkt nach einem Komma stehen ("..., doch wenn es regnet, ...") ...
SATZANFANG_OHNE_KOMMA = re.compile(
    r"(?<!\w)(?:Doch|Also|Vielleicht)$|(?:^|\n\s*\n)\s*(?:doch|also|vielleicht)$|,\s*(?:doch|also)$"
)
# ... außer bei "weder ob noch wann" und "weder wann noch ob" ...
WEDER_NOCH = re.compile(r"(?<!\w)weder(?:\s[^.!?]*\snoch)?$", re.IGNORECASE)
# ... und außer bei "eben weil" und "schon weil"
AUSNAHME_VOR_WEIL = ["eben", "schon"]
# ... und bei "kurz bevor", "zwei Tage nachdem" oder "je nachdem"
AUSNAHME_VOR_BEVOR = re.compile(
    r"(?<!\w)(?:noch|schon|lange?|unmittelbar|direkt|gleich|bereits|je|später|früher"
    r"|Sekunden?|Minuten?|Stunden?|Tage?|Wochen?|Monate?|Jahre?)$", re.IGNORECASE)
# Kurze Einschübe wie "falls möglich" dürfen ohne Komma stehen
KURZER_EINSCHUB = re.compile(r"\s+(?:möglich|nötig|notwendig|erforderlich|gewünscht|vorhanden|als\s+möglich)(?!\w)")
# Findet ein Wort und danach, in derselben Zeile, "ob", "dass" usw. ohne Komma
KOMMA_FEHLT = re.compile(r"(?P<davor>\w+)[ \t]+(?P<wort>" + NEBENSATZ_WOERTER + r")(?!\w)")

# Alle anderen Fehler: Jeder Fund eines dieser Muster ist direkt ein Beleg
FEHLER_MUSTER = [
    # R3 und R13: falsche und alte Schreibweisen, groß oder klein geschrieben
    re.compile(r"(?<!\w)(?:" + "|".join(FALSCHE_WOERTER + ALTE_WOERTER) + r")(?!\w)", re.IGNORECASE),
    # R5: kein Leerzeichen nach dem Komma, nur zwischen Buchstaben ("Hallo,wir")
    re.compile(r"[^\W\d_]+,[^\W\d_]+"),
    # R5: Leerzeichen vor einem Satzzeichen ("Hallo !"). Danach muss ein Leerzeichen,
    # das Ende oder noch ein ! oder ? kommen, deshalb zählen ":)" und "..." nicht.
    re.compile(r"\w+[ \t]+[.,;:!?](?=[\s!?]|$)(?!\s*\.)"),
    # R7: zusammengeklebte Wörter ("prüfenSie")
    re.compile(r"(?<!\w)\w*[a-zäöüß](?:Sie|Ihre?|Ihnen|Wir|Bitte)(?!\w)"),
    # R8: falsche Verbform nach "du" oder "wir". Nicht nach "wie" oder "als"
    # ("jemand wie du ist ...") und nicht, wenn "Du" ein Hauptwort ist ("Das Du ist ...").
    # \s\s steht für ein doppeltes Leerzeichen, \s auch für einen Zeilenumbruch.
    re.compile(r"(?<!\w)(?<!wie\s)(?<!als\s)(?<![Dd]as\s)(?<!wie\s\s)(?<!als\s\s)(?<![Dd]as\s\s)(?:[Dd]u|[Ww]ir)\s+"
               r"(?:kann|hat|muss|will|ist|wird|darf)(?!\w)"),
    # R9: "ihre" statt "Ihre", nur an dieser einen Stelle
    re.compile(r"(?<!\w)Sie\s+ihre?\s+(?:Daten|Konto|Angaben)(?!\w)"),
    # R10: kleingeschriebene Hauptwörter ("die noten")
    re.compile(r"(?<!\w)(?:[Dd]er|[Dd]ie|[Dd]as|[Dd]eine?|Ihre?)\s+(?:" + HAUPTWOERTER + r")(?![\w-])"),
    # R11: falsch getrennte Wörter ("Mitglieds konto")
    re.compile(r"(?<!\w)(?:" + GETRENNTE_WOERTER + r")(?!\w)"),
    # Phase 2, Komma: "nicht im Saal sondern im Garten". "wir sondern" ist ein Verb.
    re.compile(r"(?<!\w)(?!(?:[Ss]ie|[Ww]ir)\s)\w+[ \t]+sondern(?!\w)"),
    # Phase 2, Komma: "Komm vorbei um deine Noten abzuholen". Nicht bei "rund um die Uhr",
    # "bitten um ..." oder "es geht um ...". Die Grundform mit "zu" steht am Ende.
    re.compile(r"(?<!\w)(?!(?:rund|und|oder|nicht|nur|auch|sowie|statt|als|es|sich|uns|geht|[Bb]itten?|sorgen|kümmern|bewerben)\s)\w+[ \t]+um[ \t]+"
               r"(?:deine?[nmrs]?|Ihre?[nmrs]?|eure?[nmrs]?|euer|den|die|das|eine?[nmrs]?)[ \t]+(?!(?:Uhr|Ecke|Welt|Wette)(?!\w)|\d)"
               r"[^.,;:!?\n]{1,80}?[ \t](?:zu[ \t]+[a-zäöüß]+n|(?:ab|an|auf|aus|ein|mit|vor|zurück|weiter|frei|hoch|herunter|teil|nach)zu[a-zäöüß]+n)"
               r"(?=\s*(?:[.,!?;:)]|$)|\s+(?:und|oder)\s)"),
    # Phase 2, Komma: "Wenn du Fragen hast ist ..." Nach "du ... hast" beginnt mit "ist" oder
    # "wird" ein neuer Satzteil
    re.compile(r"(?<!\w)(?:[Ww]enn|[Ff]alls|[Ss]obald|[Ss]olange)[ \t]+(?:du[ \t]+(?:[^,.;:!?\n]*?[ \t])?[a-zäöüß]+st"
               r"|Sie[ \t]+(?:[^,.;:!?\n]*?[ \t])?[a-zäöüß]+en)[ \t]+(?:ist|sind|wird)(?!\w)"),
    # Phase 2, Bindestrich: "E-Mail Adresse", "E Mail", "PDF Datei" (nicht "per SMS Codes schicken")
    re.compile(r"(?<!\w)E-Mail[ \t]+(?:Adressen?|Konto|Konten|Postfach|Programm|Anhang|Verteiler|Nachricht(?:en)?)(?!\w)|(?<!\w)E[ \t]Mails?(?!\w)"),
    re.compile(r"(?<![\w-])(?<![Pp]er\s)(?<!via\s)(?<!als\s)(?:PDF|QR|SMS|PIN|TAN|SEPA|USB|ID|WLAN|SIM|EC|IBAN)[ \t]+"
               r"(?:Datei(?:en)?|Dokumente?|Anhang|Codes?|Karten?|Nummern?|Nachricht(?:en)?|Sticks?|Kabel|Lastschrift(?:en)?|Mandat|Überweisung|Eingabe|Passwort)(?!\w)"),
    # Phase 2, Bindestrich: "einen 10 Euro Gutschein", "dein Online Konto", "Zwei Faktor Authentifizierung"
    re.compile(r"(?<!\w)(?:[Ee]inen?|[Ee]ine[mrs]?|[Dd]eine?[nmrs]?|Ihre?[nmrs]?|[Dd]er|[Dd]en|[Dd]em)[ \t]+\d+[ \t]*(?:Euro|€)[ \t]+(?:Gutschein|Rabatt|Bonus|Guthaben|Prämie)(?!\w)"),
    re.compile(r"(?<=[a-zäöüß][ \t])Online[ \t]+(?:Konto|Formular|Kurs|Shop|Banking|Portal|Zugang|Umfrage|Termin)(?!\w)"),
    re.compile(r"(?<!\w)(?:Zwei|2)(?:[ \t]+Faktor[ \t-]+|-Faktor[ \t]+)(?:Authentifizierung|Authentisierung)(?!\w)"),
    # Phase 2, Leerzeichen: "Sicherheits Hinweise" (nicht "Jungs"), "18Uhr", "( auch alte)"
    re.compile(r"(?<![\w-])(?!\w*(?:[Jj]ungs|[Ss]prungs|[Ss]chwungs)[ \t])\w{2,}(?:ungs|heits|keits|schafts|täts)[ \t]+[A-ZÄÖÜ][a-zäöüß]+(?!\w)"),
    re.compile(r"(?<![\w.,:])\d+(?:[.,:]\d+)?(?:Uhr|Euro)(?!\w)"),
    re.compile(r"\([ \t]+\w{2,}|\w{2,}[ \t]+\)"),
    # Phase 2, Punkt: "ca 30 Minuten", "z.B einen Stift"
    re.compile(r"(?<![\w./@-])(?:bzw|ca|evtl|ggf|etc|zzgl|Std|max)(?![\w./@-])"),
    re.compile(r"(?<![\w.])(?:z\.[ \t]?B|d\.[ \t]?h|u\.[ \t]?a|v\.[ \t]?a)(?![\w.])"),
    # R14: Abkürzungen ohne Punkt
    re.compile(r"(?<![\w.])(?:v a|zB)(?!\w)|(?<!\w)(?:Nr|usw|[Ii]nkl)(?![\w.])"),
]

# R19: Ein Satz, der nur aus [unleserlich] und Satzzeichen besteht
NUR_UNLESERLICH = re.compile(r"(?:\[unleserlich\][\s.,;:!?…]*)+")


ZAHLWOERTER = {
    "eine": 1, "einen": 1, "einer": 1, "einem": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6,
    "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12,
}


# --- Muster für Signal 1 (Zeitdruck), ergänzt in Phase 2 ---

FRIST_ZAHL = r"(?<![\w.,])(?P<zahl>\d+|" + "|".join(ZAHLWOERTER) + ")"
# "30 Minuten gültig", "gültig für 24 Stunden"
FRIST_GUELTIG = [
    suchmuster(FRIST_ZAHL + r" (?P<einheit>Stunden?|Tage?|Minuten?) (?:lang )?gültig(?!\w)"),
    suchmuster(r"(?<!\w)gültig (?:nur )?für (?:die nächsten )?" + FRIST_ZAHL + r" (?P<einheit>Stunden?|Tage?|Minuten?)(?!\w)"),
]
# "in 24 Stunden". "in zwei Tagen" ist meistens ein Termin und zählt nicht.
FRIST_IN = suchmuster(r"(?<!\w)in (?:den nächsten )?" + FRIST_ZAHL + r" (?P<einheit>Stunden?|Minuten?)(?!\w)")
# "Versuche es in 24 Stunden wieder" ist eine Wartezeit und keine Frist
WARTEZEIT = suchmuster(r"(?<!\w)(?:wieder|erneut|noch ?mal|noch einmal)(?!\w)")
# Was "30 Minuten gültig" ist, muss etwas sein, womit der Empfänger handelt
MITTEL = suchmuster(r"(?<!\w)[\w-]*(?:Links?|Codes?|Button|Schaltfläche|Formular|Einladung|Zugang|Passwort|Angebot|Gutschein|(?-i:PIN|TAN))(?!\w)")
BEACHTE = suchmuster(r"(?<!\w)beachten?(?!\w)(?: " + SIE + ")?")

# Nur diese Wörter können auch das Angebot, den Absender oder eine Situation beschreiben
DRAENGENDES_WORT = re.compile(r"(?:sofort|umgehend|unverz|dringend)", re.IGNORECASE)
# Das Angebot: "sofort lieferbar", "sofortige Lieferung", "Sofort-Hilfe"
ANGEBOT_DANACH = suchmuster(
    r"(?:-\w| (?:\w+ )?(?:lieferbar|verfügbar|erhältlich|abrufbar|nutzbar|einsatzbereit|einlösbar|gültig|wirksam)(?!\w)"
    r"| (?:Lieferung|Versand|Verfügbarkeit|Wirkung|Nutzung|Auszahlung)(?!\w))"
)
# "Du kannst sofort loslegen"
DU_DARFST = suchmuster(DU_KANNST)
NUR = re.compile(r"\bnur\b", re.IGNORECASE)
# Eine Situation: "für dringende Reparaturen"
SITUATION = r" (?:Fall|Fälle|Fällen|Fragen?|Anliegen|Notfall|Notfälle|Notfällen|Problem|Probleme|Problemen|Angelegenheit(?:en)?|Situation(?:en)?|Rückfragen?|Reparatur(?:en)?)(?!\w)"
SITUATION_DANACH = suchmuster(SITUATION)
IN_ODER_BEI = re.compile(r"\b(?:in|im|bei|für)(?:\s+(?:sehr|besonders|ganz))?\s*$", re.IGNORECASE)
# Der Absender: "Wir melden uns umgehend", "wird umgehend bearbeitet" ...
WIR_ODER_ICH = re.compile(r"\b(?:wir|ich)\b", re.IGNORECASE)
WIRD_GEMACHT = re.compile(r"\b(?:wird|werden(?!\s+(?-i:Sie|SIE)\b))\b", re.IGNORECASE)
# ... aber nicht, wenn er etwas vom Empfänger will: "Wir benötigen umgehend ..."
VERLANGT_ETWAS = suchmuster(
    r"(?<!\w)(?:bitten?|gebeten|brauchen?|gebraucht|benötigen?|benötigt|erwarten?|erwartet|fordern?|gefordert|auffordern"
    r"|aufgefordert|verlang(?:en|t)|empfehlen|raten|muss|müssen|musst|erforderlich|notwendig|nötig|Zeit)(?!\w)"
)
# Auch eine Lieferung ist Sache des Absenders: "Die Lieferung erfolgt innerhalb von 24 Stunden"
LIEFERUNG = suchmuster(r"(?<!\w)(?:Lieferung|Zustellung|Versand)(?!\w)[^,;:]*? erfolgt(?!\w)")
# Bei "wird innerhalb von 24 Stunden gesperrt" oder "wir reservieren deinen Platz bis morgen"
# bleibt dem Empfänger trotzdem nur diese Zeit
NUR_BIS_DAHIN = suchmuster(
    r"(?<!\w)(?:" + GESPERRT + "|" + SPERREN + r"|verfällt|verfallen|frei|freihalten|freigehalten|reservier\w*|offen|weitergegeben)(?!\w)"
)
LETZTE = re.compile(r"letzte", re.IGNORECASE)
# "Wenn du nicht sofort antwortest, ist das kein Problem" macht keinen Druck
KEIN_DRUCK = suchmuster(r"(?<!\w)(?:kein Problem|nicht schlimm|nichts|in Ordnung|okay)(?!\w)")


def satz_mit_stelle(feld, stelle):
    """Sucht den Satz, in dem eine Stelle des Feldes liegt.

    Gibt alle Sätze, die Nummer des Satzes und seinen Anfang im Feld zurück.
    """
    saetze = saetze_finden(feld)
    anfang = 0
    for nummer, satz in enumerate(saetze):
        anfang = feld.find(satz, anfang)
        if stelle < anfang + len(satz):
            break
        anfang += len(satz)
    return saetze, nummer, anfang


def nicht_gehoert_zur_handlung(feld, start, ende):
    """Prüft bei "nicht umgehend", ob ein Nichthandeln gemeint ist (Phase 2).

    "Wenn du nicht umgehend antwortest, ..." macht Druck, "Du musst nicht
    umgehend antworten" dagegen nicht.
    """
    saetze, nummer, anfang = satz_mit_stelle(feld, start)
    satz = saetze[nummer]
    teil_start, teil_ende = satzteil_grenzen(satz, start - anfang, ende - anfang)
    return verlangt_durch_bedingung(satz[teil_start:teil_ende]) and not KEIN_DRUCK.search(satz[teil_ende:])


def beschreibt_nur(feld, start, ende):
    """Prüft, ob ein drängendes Wort nur das Angebot, den Absender oder eine
    Situation beschreibt (Phase 2). Dann soll der Empfänger nichts schnell tun.

    Bei einer Frist ("innerhalb von 24 Stunden", "bis morgen") geht es nur um den Absender.
    """
    if LETZTE.match(feld[start:ende]):          # "letzte Chance" gilt immer dem Empfänger
        return False
    ist_frist = not DRAENGENDES_WORT.match(feld[start:ende])
    if not ist_frist and ANGEBOT_DANACH.match(feld[ende:]):
        return True

    saetze, nummer, anfang = satz_mit_stelle(feld, start)
    satz = saetze[nummer]
    start, ende = start - anfang, ende - anfang         # ab hier: Stellen im Satz
    teil_start, teil_ende = satzteil_grenzen(satz, start, ende)
    satzteil = satz[teil_start:teil_ende]

    if not ist_frist and SITUATION_DANACH.match(satz[ende:]):
        return bool(IN_ODER_BEI.search(satz[:start])) or not hat_aufforderung(satzteil)

    # "Du kannst sofort loslegen" ist ein Angebot, "du kannst nur sofort ..." nicht
    if not ist_frist and DU_DARFST.search(satzteil) and not NUR.search(satzteil) and not hat_aufforderung(satzteil):
        return True

    # "Falls wir ... keine Rückmeldung erhalten": Hier soll der Empfänger handeln
    if BEDINGUNG_AM_ANFANG.match(satzteil) or (ist_frist and NUR_BIS_DAHIN.search(satzteil)):
        return False

    # Nach "und" kann eine neue Aussage beginnen: "Bestätige ... und wir antworten umgehend"
    aussage_start = teil_start
    for und in UND_ODER.finditer(satz, teil_start, start):
        aussage_start = und.end()
    for stueck in (satzteil, satz[aussage_start:teil_ende]):
        absender = WIR_ODER_ICH.search(stueck) or WIRD_GEMACHT.search(stueck) or LIEFERUNG.search(stueck)
        if absender and not VERLANGT_ETWAS.search(stueck) and not hat_aufforderung(stueck):
            return True
    return False


def fristen_mit_handlung(feld):
    """Sammelt die Fristen aus Phase 2 als (start, beleg).

    Sie zählen nur, wenn der Empfänger in dieser Zeit etwas tun soll.
    """
    funde = []
    for muster in FRIST_GUELTIG + [FRIST_IN]:
        for fund in muster.finditer(feld):
            if not frist_ist_kurz(fund.group("zahl"), fund.group("einheit")):
                continue
            saetze, nummer, anfang = satz_mit_stelle(feld, fund.start())
            satz = saetze[nummer]
            if muster is FRIST_IN:
                # Die Aufforderung muss im selben Satzteil stehen: "Antworte in 24 Stunden"
                teil_start, teil_ende = satzteil_grenzen(satz, fund.start() - anfang, fund.end() - anfang)
                satzteil = satz[teil_start:teil_ende]
                zaehlt = hat_aufforderung(satzteil) and not WARTEZEIT.search(satzteil)
            else:
                # "Klicke auf den Link. Er ist 30 Minuten gültig." Der Satz davor oder danach reicht.
                umgebung = saetze[max(0, nummer - 1):nummer + 2]
                zaehlt = any(hat_aufforderung(BEACHTE.sub(" ", nachbar)) for nachbar in umgebung)
                zaehlt = zaehlt and MITTEL.search(" ".join(saetze[max(0, nummer - 1):nummer + 1]))
                zaehlt = zaehlt and not ist_verneint(satz, [(fund.start() - anfang, fund.end() - anfang)])
            if zaehlt:
                funde.append((fund.start(), fund.group()))
    return funde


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
        gueltig = fristen_mit_handlung(feld)        # Phase 2: Liste aus (start, beleg)
        for treffer in re.finditer(r"\b(sofort(ig(e|en|er|es|em))?|umgehend(e|en|er|es|em)?|unverzüglich(e|en|er|es|em)?|dringend(e|en|er|es|em)?|letzte\s+Chance|letzte\s+Erinnerung|noch\s+heute|bis\s+morgen|bis\s+heute\s+Abend|spätestens\s+heute|spätestens\s+morgen|im\s+Laufe\s+des\s+heutigen\s+Tages|im\s+Laufe\s+des\s+morgigen\s+Tages|(innerhalb\s+von|innerhalb\s+der\s+nächsten|binnen)\s+(?P<zahl>\d+|einer|einem|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf)\s+(?P<einheit>Stunde|Stunden|Tag|Tage|Tagen|Minute|Minuten))\b", feld, re.IGNORECASE):
            davor = feld[:treffer.start()]
            davor = " ".join(davor.split())
            if davor.lower().endswith("nicht") and not nicht_gehoert_zur_handlung(feld, treffer.start(), treffer.end()):
                continue
            # "ab sofort" sagt nur, ab wann etwas gilt
            if treffer.group().lower() == "sofort" and re.search(r"\bab$", davor.lower()):
                continue
            if treffer.group().lower() == "dringend" and re.search(r"\b(empfehle|empfehlen|empfiehlt)( (ihnen|dir|euch|wir|ich)){0,2}$", davor.lower()):
                continue
            danach = feld[treffer.end():]
            danach = " ".join(danach.split())
            if treffer.group().lower() == "dringend" and danach.lower().startswith(("empfehlen", "empfohlen", "zu empfehlen")):
                continue
            # Zeilenumbruch oder mehrere Leerzeichen im Treffer für den Vergleich vereinheitlichen
            wendung = " ".join(treffer.group().lower().split())
            if wendung == "letzte erinnerung" and davor.lower().endswith(("unsere", "meine")) and re.search(r"^[^.!?:]*\b(verschickt|gesendet|versendet|abgeschickt)\b", danach.lower()):
                continue
            if treffer.group("zahl") and not frist_ist_kurz(treffer.group("zahl"), treffer.group("einheit")):
                continue
            # Phase 2: "sofort lieferbar", "Wir melden uns umgehend", "für dringende Reparaturen"
            if beschreibt_nur(feld, treffer.start(), treffer.end()):
                continue
            gueltig.append((treffer.start(), treffer.group()))
        if gueltig:
            return VORHANDEN, min(gueltig)[1]       # der erste Treffer im Feld

    for feld in felder:
        if re.search(r"\b(innerhalb\s+von|innerhalb\s+der\s+nächsten|binnen|bis|spätestens)\b\s*(\[unleserlich\]|[\s.,!?:…]*$)", feld, re.IGNORECASE):
            return NICHT_BEURTEILBAR, ""
    
    return NICHT_VORHANDEN, ""


def kommas_ergaenzen(satz):
    """Setzt vor oder nach einer Bedingung ein vergessenes Komma (Phase 2).

    Das Komma ersetzt ein Leerzeichen. So bleiben alle Positionen gleich, und der
    Beleg kommt später trotzdem aus dem Originalsatz.
    """
    for muster in (KOMMA_NACH_BEDINGUNG, KOMMA_VOR_BEDINGUNG):
        for fund in muster.finditer(satz):
            stelle = fund.start("luecke")
            # "auch wenn" und "erst wenn" gehören zusammen
            if muster is KOMMA_VOR_BEDINGUNG and KEIN_KOMMA_NACH.search(satz[:stelle]):
                continue
            satz = satz[:stelle] + "," + satz[stelle + 1:]
    return satz


def verlangt_durch_bedingung(satzteil):
    """Prüft, ob ein Satzteil sagt: "wenn der Empfänger nicht handelt" (Phase 2).

    Beispiele: "Sollten Sie nicht antworten", "Solange deine Rückmeldung fehlt"
    """
    if not BEDINGUNG_AM_ANFANG.match(satzteil):
        return False
    if NICHT_BESTAETIGT.search(satzteil):
        return True
    if KEINE_HANDLUNG.search(satzteil) or NICHT_NOETIG.search(satzteil):
        return False
    if not VERNEINUNG.search(satzteil) and not FEHLT.search(satzteil):
        return False
    if WIR.search(satzteil):        # "Falls wir keine Rückmeldung von dir erhalten"
        return bool(EINE_HANDLUNG.search(satzteil) and WIR_ERHALTEN.search(satzteil))
    if EINE_HANDLUNG.search(satzteil) or (FEHLT.search(satzteil) and DEINE_DATEN.search(satzteil)):
        return True
    return bool(DU_SELBST.search(satzteil) and VERNEINUNG.search(satzteil))


def benachbarte_satzteile(satz, teil_start, teil_ende):
    """Gibt den Satzteil davor und den danach zurück ("" heißt: es gibt keinen)."""
    davor, danach = "", ""
    if teil_start > 0:
        anfang, schluss = satzteil_grenzen(satz, teil_start - 1, teil_start - 1)
        davor = satz[anfang:schluss]
    if teil_ende < len(satz):
        anfang, schluss = satzteil_grenzen(satz, teil_ende + 1, teil_ende + 1)
        danach = satz[anfang:schluss]
    return davor, danach


def handlung_ist_bedingung(satzteil):
    """Prüft bei "erst ..., wenn ...", ob der Empfänger handeln muss (Phase 2)."""
    if KEINE_HANDLUNG.search(satzteil) or WIR.search(satzteil):
        return False
    return bool(DU_SELBST.search(satzteil) or EINE_HANDLUNG.search(satzteil))


def satzteil_grenzen(satz, start, ende):
    """Gibt Anfang und Ende des Satzteils zurück, in dem eine Stelle steht.

    Satzteile werden durch Kommas getrennt. Das Komma in "10,50" zählt nicht.
    """
    anfang, schluss = 0, len(satz)
    for komma in re.finditer(r",(?!\d)", satz):
        if komma.end() <= start:
            anfang = komma.end()
        elif komma.start() >= ende:
            schluss = komma.start()
            break
    return anfang, schluss


def hat_aufforderung(stueck):
    """Prüft, ob der Empfänger in diesem Stück etwas tun soll (D5)."""
    for art, muster in AUFFORDERUNGEN:
        for fund in muster.finditer(stueck):
            if ist_aufforderung(stueck, fund.start(), fund.end(), art):
                return True
    return False


def nachteile_finden(satz, davor=""):
    """Sammelt alle Nachteile in einem Satz als (start, ende, gruppe, verneint).

    davor ist der Satz davor. Er wird nur für "sonst wird es gesperrt" gebraucht.
    """
    funde = [(fund, gruppe) for gruppe, muster in NACHTEILE for fund in muster.finditer(satz)]
    for gruppe, muster, worum in NACHTEILE_MIT_ER:
        for fund in muster.finditer(satz):
            if worum.search(davor + " " + satz[:fund.start()]):
                funde.append((fund, gruppe))

    # Phase 2: "um eine Sperrung zu vermeiden", wenn klar ist, was gesperrt wird
    stellen = [(fund.start(), fund.end(), gruppe) for fund, gruppe in funde]
    for fund in NUR_SPERRUNG.finditer(satz):
        if EIGENER_GEGENSTAND.search(davor + " " + satz):
            stellen.append((fund.start("nachteil"), fund.end("nachteil"), "sperre"))

    nachteile = []
    for start, ende, gruppe in stellen:
        teil_start, teil_ende = satzteil_grenzen(satz, start, ende)
        satzteil = satz[teil_start:teil_ende]
        if WARTUNG.search(satzteil):                                 # D20
            continue
        if gruppe == "gebühr" and KEINE_STRAFE.search(satzteil):     # D10
            continue
        if gruppe == "erst wenn" and not ERST.search(satz):          # "Dein Antrag wird bearbeitet" ist kein Nachteil
            continue
        if BEDINGUNG.search(satz[teil_start:start]) or SOLLTE_SOLANGE.match(satzteil):   # "Falls dein Konto gesperrt wird"
            continue
        pruefsatz = satz
        if gruppe in ("nicht mehr", "nicht bearbeitet"):             # D9: das eigene "nicht" zählt nicht
            pruefsatz = ausblenden(satz, start, ende)
        for phrase in BEI_NICHT.finditer(satz):                      # "Bei nicht erfolgter Rückmeldung wird ..."
            pruefsatz = ausblenden(pruefsatz, phrase.start(), phrase.end())
        nachteile.append((start, ende, gruppe, ist_verneint(pruefsatz, [(start, ende)])))
    # der erste Nachteil zuerst, bei gleichem Anfang der längere
    return sorted(nachteile, key=lambda nachteil: (nachteil[0], -nachteil[1]))


def bezieht_sich_auf(satz, gruppe):
    """Prüft, ob ein Satz einen Nachteil in der Nähe verhindern oder beheben will.

    Beispiele: "Um diese Löschung zu verhindern, melde dich", "Zur Freischaltung gib ..."
    """
    if gruppe in ("sperre", "verlust", "nicht mehr"):
        # "Erst wenn du ..., wird er wieder freigeschaltet" sagt schon, was zu tun ist
        if ERST_WENN.search(satz) and NUR_BEHEBEN.search(satz) and EMPFAENGER.search(satz):
            return True
        if (ZUM_BEHEBEN.search(satz) or UM_ZU_BEHALTEN.search(satz)) and hat_aufforderung(satz):
            return True
    if gruppe == "abo" and UM_WEITER.search(satz) and hat_aufforderung(satz):      # D18
        return True
    verhindern = UM_DAS_VERHINDERN.search(satz)
    if gruppe in UM_DIESE_VERHINDERN:
        verhindern = verhindern or UM_DIESE_VERHINDERN[gruppe].search(satz)
    return bool(verhindern) and hat_aufforderung(satz)


def ist_verknuepft(saetze, nummer, nachteil):
    """Prüft, ob Nachteil und verlangte Handlung zusammengehören (D1, D2, D3, D6)."""
    satz = saetze[nummer]
    start, ende, gruppe, verneint = nachteil
    teil_start, teil_ende = satzteil_grenzen(satz, start, ende)
    satzteil = satz[teil_start:teil_ende]

    # "damit dein Konto nicht gesperrt wird": Hier gehört das "nicht" dazu
    if verneint:
        return bool(DAMIT.match(satzteil)) and hat_aufforderung(ausblenden(satz, teil_start, teil_ende))

    davor, danach = benachbarte_satzteile(satz, teil_start, teil_ende)

    # Phase 2: Der Vorgang läuft erst, wenn der Empfänger handelt
    if gruppe == "erst nach":
        return True
    if gruppe == "erst wenn":
        if ERST.search(satzteil) and re.match(r"\s*(?:wenn|sobald|nachdem)\b", danach, re.IGNORECASE):
            return handlung_ist_bedingung(danach)
        return bool(re.match(r"\s*erst\s+(?:wenn|nachdem)\b", davor, re.IGNORECASE)) and handlung_ist_bedingung(davor)

    # "um eine Sperrung deines Kontos zu verhindern"
    for fund in UM_VERHINDERN.finditer(satz):
        if fund.start() <= start and ende <= fund.end():
            return hat_aufforderung(ausblenden(satz, fund.start(), fund.end()))

    # "Bitte ..., sonst wird dein Konto gesperrt". Die Aufforderung darf im Satz davor stehen.
    suche_ab = teil_start
    if re.match(r"\s*dass\b", satzteil) and teil_start > 0:      # "sonst kann es sein, dass ..."
        suche_ab = satzteil_grenzen(satz, teil_start - 1, teil_start - 1)[0]
    for fund in SONST.finditer(satz, suche_ab, start):
        if hat_aufforderung(satz[:fund.start()]) or (nummer > 0 and hat_aufforderung(saetze[nummer - 1])):
            return True

    # Bedingung ohne Befehl: "Wenn du nicht antwortest, ..." oder "Ohne deine Bestätigung ..."
    if not hat_aufforderung(satzteil):
        if OHNE_DEINE.search(satzteil):
            return True
        for nachbar in (davor, danach):
            if WENN.match(nachbar) and KEINE_RUECKMELDUNG.search(nachbar):
                return True
            if (WENN.match(nachbar) and EMPFAENGER.search(nachbar) and VERNEINUNG.search(nachbar)
                    and not KEINE_HANDLUNG.search(nachbar)):
                return True

    # Phase 2: "Ohne Bestätigung ...", "Bei fehlender ...", "Bis zur ...", "Sollten Sie nicht ..."
    neue_verbindung = any(muster.search(satzteil) for muster in OHNE_ZU_HANDELN)
    neue_verbindung = neue_verbindung or verlangt_durch_bedingung(davor) or verlangt_durch_bedingung(danach)
    # D23: "Ohne Anmeldung fallen Gebühren an" ist eine allgemeine Regel
    if neue_verbindung and (gruppe not in ("gebühr", "recht") or EMPFAENGER.search(satz)):
        return True

    # Bezug im selben Satz oder in einem direkt benachbarten Satz (D1)
    for nachbarsatz in saetze[max(0, nummer - 1):nummer + 2]:
        if bezieht_sich_auf(nachbarsatz, gruppe):
            return True
    return False


def ist_nur_anrede(satz):
    """Prüft, ob ein Satz nur aus der Anrede besteht ("Hallo [NAME],")."""
    anrede = anrede_mit_zweitem_teil(satz)
    return anrede != "" and satz[len(anrede):].strip(" ,.!:\n") == ""


def drohung(betreff, text):
    """Prüft das Warnsignal 2 (Drohung oder negative Konsequenzen).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "wird dein Konto gesperrt")
    """
    felder = []
    if betreff != BETREFF_NICHT_SICHTBAR:
        felder.append(betreff)
    felder.append(text)

    # D4: Auf einen Nachteil im Betreff darf sich einer der ersten drei Sätze beziehen
    erste_saetze = [satz for satz in saetze_finden(text) if not ist_nur_anrede(satz)][:3]

    # 1. Beleg suchen: zuerst im Betreff, dann im Text (G1)
    abgebrochen = False
    for feld in felder:
        saetze = saetze_finden(feld)
        mit_kommas = [kommas_ergaenzen(satz) for satz in saetze]     # Phase 2, nur zum Prüfen
        for nummer, satz in enumerate(saetze):
            davor = saetze[nummer - 1] if nummer > 0 else ""
            for nachteil in nachteile_finden(mit_kommas[nummer], davor):
                start, ende, gruppe, verneint = nachteil
                verknuepft = ist_verknuepft(mit_kommas, nummer, nachteil)
                if feld is not text and not verneint and not gruppe.startswith("erst"):
                    verknuepft = verknuepft or any(bezieht_sich_auf(erster, gruppe) for erster in erste_saetze)
                if verknuepft:
                    return VORHANDEN, satz[start:ende]      # D21: nur der Nachteil

            letzter = nummer == len(saetze) - 1
            if DROHUNG_ABBRUCH.search(satz) or (letzter and DROHUNG_TEXTENDE.search(satz)):
                abgebrochen = True

    # 2. Ohne Beleg: Fehlt der Nachteil, weil der Text abbricht? (D22)
    if abgebrochen:
        return NICHT_BEURTEILBAR, ""

    # 3. Sonst
    return NICHT_VORHANDEN, ""


def ist_aufforderung(satz, start, ende, art):
    """Prüft, ob ein Fund wirklich eine Aufforderung an den Empfänger ist."""
    satzteil_davor = satz[satz.rfind(",", 0, start) + 1:start]
    if BEDINGUNG.search(satzteil_davor):
        return False
    if art == "befehl" and FESTSTELLUNG.match(satzteil_davor):
        return False
    if art == "kurz" and KEINE_KURZFORM.search(satzteil_davor + satz[start:ende]):
        return False
    if art == "passiv" and DURCH_UNS.search(satz[start:ende]):
        return False
    return not ist_verneint(satz, [(start, ende)])


def bezug_ergaenzen(satz, start, ende, bezug):
    """Sucht zu "anmelden" den Bezug, z. B. "Kursportal" (L4, L5).

    Gibt den erweiterten Ausschnitt (start, ende) zurück oder None, wenn der
    Bezug fehlt oder es um eine Veranstaltung geht.
    """
    teil_start = satz.rfind(",", 0, start) + 1
    teil_ende = satz.find(",", ende)
    if teil_ende == -1:
        teil_ende = len(satz)

    # L5: Geht es um eine Veranstaltung?
    if VERANSTALTUNG.search(satz[teil_start:teil_ende]) or ZWECK.search(satz[start:ende]):
        return None
    if TEILNEHMEN.search(satz):
        return None

    # Der Bezug steht im selben Satzteil oder in einem "um ..." direkt danach
    if re.match(r",\s+um\b", satz[teil_ende:]):
        naechstes = satz.find(",", teil_ende + 1)
        teil_ende = naechstes if naechstes != -1 else len(satz)

    gefunden = None
    for fund in bezug.finditer(satz, teil_start, teil_ende):
        neu = (min(start, fund.start()), max(ende, fund.end()))
        if gefunden is None or neu[1] - neu[0] < gefunden[1] - gefunden[0]:
            gefunden = neu                      # der kürzeste Ausschnitt (G2)
    return gefunden


def login_stellen(satz):
    """Sammelt alle gültigen Aufforderungen in einem Satz als (start, ende)."""
    stellen = []
    for art, muster in LOGIN_AUFFORDERUNGEN:
        for fund in muster.finditer(satz):
            if ist_aufforderung(satz, fund.start(), fund.end(), art):
                stellen.append(fund.span())
    for aufforderungs_liste, bezug in LOGIN_MIT_BEZUG:
        for art, muster in aufforderungs_liste:
            for fund in muster.finditer(satz):
                ausschnitt = bezug_ergaenzen(satz, fund.start(), fund.end(), bezug)
                if ausschnitt and ist_aufforderung(satz, fund.start(), fund.end(), art):
                    stellen.append(ausschnitt)
    return stellen


def aufforderung_bricht_ab(satz, letzter):
    """Prüft, ob eine Aufforderung direkt nach der Tätigkeit abbricht (L18)."""
    muster_liste = [LOGIN_ABBRUCH]
    if letzter:
        muster_liste.append(LOGIN_TEXTENDE)
    for muster in muster_liste:
        for fund in muster.finditer(satz):
            davor = satz[:fund.start()]
            # "neu und schick ...": Nach "und" ist "schick" nur dann ein Befehl,
            # wenn davor auch schon etwas verlangt wird ("antworte und schick ...")
            nach_und = re.search(r"\b(?:und|oder)\s+$", davor, re.IGNORECASE)
            if nach_und and fund.group().lower().startswith("schick") and not hat_aufforderung(davor):
                continue
            return True
    return False


def button_zeilen(satz, feld):
    """Gibt (start, ende) jeder Zeile im Satz zurück, die im Feld allein steht."""
    zeilen_im_feld = {zeile.strip() for zeile in feld.splitlines()}
    stellen = []
    for fund in re.finditer(r"[^\n]*\S", satz):
        start = fund.start() + len(fund.group()) - len(fund.group().lstrip())
        if satz[start:fund.end()] in zeilen_im_feld:
            stellen.append((start, fund.end()))
    return stellen


def dateneingabe_login(betreff, text):
    """Prüft das Warnsignal 3 (Aufforderung zur Dateneingabe oder zum Login).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "melde dich im Kursportal an")
    """
    felder = []
    if betreff != BETREFF_NICHT_SICHTBAR:
        felder.append(betreff)
    felder.append(text)

    # 1. Beleg suchen: zuerst im Betreff, dann im Text (G1)
    abgebrochen = False
    for feld in felder:
        saetze = saetze_finden(feld)
        for nummer, satz in enumerate(saetze):
            pruefsatz = satz
            stellen = []
            # Buttons gibt es nur im Nachrichtentext, nicht im Betreff
            if feld is text:
                for start, ende in button_zeilen(satz, feld):
                    zeile = satz[start:ende]
                    if BUTTON_EINDEUTIG.fullmatch(zeile.rstrip(".!")):
                        stellen.append((start, start + len(zeile.rstrip(".!"))))
                    elif BUTTON_UNKLAR.fullmatch(zeile):
                        pruefsatz = ausblenden(pruefsatz, start, ende)     # L6, L18

            stellen = stellen + login_stellen(pruefsatz)
            if stellen:
                start, ende = min(stellen)      # der erste Treffer im Satz
                return VORHANDEN, satz[start:ende]

            letzter = nummer == len(saetze) - 1
            if aufforderung_bricht_ab(pruefsatz, letzter):
                abgebrochen = True

    # 2. Ohne Beleg: Bricht eine Aufforderung direkt nach der Tätigkeit ab? (L18)
    if abgebrochen:
        return NICHT_BEURTEILBAR, ""

    # 3. Sonst
    return NICHT_VORHANDEN, ""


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
    name = NAME_NACH_KOMMA.match(danach)             # "Frau [NAME]"
    if name:
        zweiter = name.group()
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


def vorgangsarten(stueck):
    """Nennt, um welche Art von Geld oder Vorteil es in einem Stück geht (W19)."""
    arten = set()
    if RUECKERSTATTUNG.search(stueck) or BETRAG_BEREIT.search(stueck):
        arten.add("rückerstattung")
    if FOERDERUNG.search(stueck):
        arten.add("förderung")
    if NUR_GUTSCHEIN.search(stueck):
        arten.add("gutschein")
    # Ein schon gewonnener Preis kann genau das Geld sein, das überwiesen wurde
    if GEWONNEN.search(stueck):
        arten.update(["rückerstattung", "gutschein"])
    return arten


def erledigte_vorgaenge(satz):
    """Sammelt alle erledigten Vorgänge in einem Satz als (ende, arten) (W19).

    ende ist das Ende des Satzteils. arten ist leer, wenn unklar bleibt, was
    erledigt ist. "wurde ausgezahlt" ist erledigt, "wird ausgezahlt" noch nicht.
    """
    vorgaenge = []
    for treffer in ABGESCHLOSSEN.finditer(satz):
        start, ende = satzteil_grenzen(satz, treffer.start(), treffer.end())
        satzteil = satz[start:ende]
        if WIRD.search(satzteil):
            continue
        arten = vorgangsarten(satzteil)
        # "Dein Kursbeitrag wurde überwiesen": Hier hat der Empfänger bezahlt
        bezahlt = treffer.group().lower().startswith(("überwiesen", "ueberwiesen"))
        if arten == set() and bezahlt and NUR_KOSTEN.search(satzteil) and not AN_DICH.search(satzteil):
            arten = {"kosten"}
        vorgaenge.append((ende, arten))
    return vorgaenge


def ist_anderer_vorgang(erledigte_arten, arten):
    """Prüft, ob sicher etwas anderes erledigt ist als das, worum es geht (W19)."""
    return erledigte_arten != set() and not (erledigte_arten & arten)


def ist_erledigt(satz, start, ende):
    """Prüft, ob ein erledigter Vorgang im selben Satz diese Stelle aufhebt (W19).

    Er hebt sie nur dann nicht auf, wenn er davor steht und sicher ein anderer
    ist: "Die alte Gutschrift ist überwiesen, gewinne jetzt ein Fahrrad!"
    """
    arten = vorgangsarten(satz[start:ende])
    for teil_ende, erledigte_arten in erledigte_vorgaenge(satz):
        if teil_ende > start or not ist_anderer_vorgang(erledigte_arten, arten):
            return True
    return False


def aussage_mit(satz, start, ende):
    """Gibt das Stück zwischen zwei Kommas zurück, in dem ein Verb steht.

    Eine neue Aussage nach "und" zählt extra: "... beträgt 5 Euro und du kannst ..."
    """
    anfang, schluss = satzteil_grenzen(satz, start, ende)
    for und in UND_ODER.finditer(satz, anfang, start):
        if HAT_VERB.search(satz[anfang:und.start()]) or NEUE_PERSON.match(satz[und.end():]):
            anfang = und.end()
    naechstes_und = UND_ODER.search(satz, ende, schluss)
    if naechstes_und:
        schluss = naechstes_und.start()
    return satz[anfang:schluss]


def andere_sachen_ausblenden(satz, verben, geld):
    """Blendet Verben aus, die sich auf etwas anderes als das Geld beziehen (W15, W16).

    "du kannst deine Noten abholen" hat nichts mit dem Guthaben zu tun.
    """
    ergebnis = satz
    for fund in verben.finditer(satz):
        aussage = aussage_mit(satz, fund.start(), fund.end())
        andere_sache = ANDERE_SACHE.search(aussage)
        nur_ort = IN_DER_FOERDERUNG.search(aussage)
        gehoert_zum_geld = geld.search(aussage) and not nur_ort
        # "Sichere dir Plätze in der Förderung": Bei "sichern" gibt es immer eine Sache
        if nur_ort and NUR_HOLEN.match(fund.group()) and not NUR_GELD.search(aussage):
            andere_sache = True
        if andere_sache and not gehoert_zum_geld and not FUERWORT.search(aussage):
            ergebnis = ausblenden(ergebnis, fund.start(), fund.end())
    return ergebnis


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
    # Fall 2: Prämie für eine Handlung. Ein Kaufpreis wird vorher ausgeblendet, ein
    # Gutschein ("für 10-Euro-Gutscheine") nicht.
    ohne_kaufpreis = satz
    for fund in KAUFPREIS.finditer(satz):
        if not NUR_GUTSCHEIN.search(fund.group("geld")):
            ohne_kaufpreis = ausblenden(ohne_kaufpreis, fund.start("geld"), fund.end("geld"))
    for muster in (GEZAHLT, GEZAHLT_DANACH):
        for fund in muster.finditer(satz):
            ohne_kaufpreis = ausblenden(ohne_kaufpreis, fund.start("geld"), fund.end("geld"))
    stellen = kleinster_ausschnitt(ohne_kaufpreis, [HANDLUNG, ANGEBOT, PRAEMIE])
    if stellen:
        treffer.append(stellen)
    # Phase 2: Förderung fürs Abschließen, Einzahlen oder Bezahlen. "ein Platz in der
    # Förderung" ist kein Geld, deshalb wird das vorher ausgeblendet.
    ohne_ort = satz
    for fund in IN_DER_FOERDERUNG.finditer(satz):
        ohne_ort = ausblenden(ohne_ort, fund.start(), fund.end())
    stellen = kleinster_ausschnitt(ohne_ort, [ZUM_BEZAHLEN, ANGEBOT, FOERDERUNG])
    if stellen:
        treffer.append(stellen)
    # Phase 2: Daten angeben, um eine Rückerstattung zu bekommen
    for fund in DAMIT_AUSZAHLEN.finditer(satz):
        for stelle in login_stellen(satz):
            treffer.append([stelle, fund.span()])
    # Fall 3 bis 7: Mehrere Wörter müssen zusammen im Satz stehen (W1)
    for muster_liste in [
        [PERSOENLICH, NUR_GUTSCHEIN, NUR_GELD],        # persönlicher Gutschein mit Wert
        [NUR_HOLEN, KOSTENLOS, SACHE],                 # kostenlose Sache zum Abholen
        [GESCHENK, FUER_DICH, WAS_MAN_BEKOMMT],        # genanntes Geschenk
        [BETRAG_BEREIT],
        [UM_ZU_ERHALTEN],
    ]:
        stellen = kleinster_ausschnitt(satz, muster_liste)
        if stellen:
            treffer.append(stellen)
    # Förderung zum Beantragen und Rückerstattung zum Abrufen: Hier muss sich das
    # Verb auf das Geld beziehen (W15, W16)
    for geld, verben in [(FOERDERUNG, BEANTRAGEN), (RUECKERSTATTUNG, STEHT_BEREIT)]:
        stellen = kleinster_ausschnitt(andere_sachen_ausblenden(satz, verben, geld), [geld, verben])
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
    abbrueche = []       # (Nummer des Satzes, arten) für jeden abgebrochenen Satz
    erledigt = []        # (Nummer des Satzes, arten) für jeden erledigten Vorgang
    nummer = 0
    for feld in felder:
        for satz in saetze_finden(feld):
            nummer += 1
            pruefsatz = gewinn_pruefsatz(satz)

            gueltig = []
            for stellen in gewinn_stellen(pruefsatz):
                start = min(anfang for anfang, _ in stellen)
                ende = max(schluss for _, schluss in stellen)
                if not ist_verneint(pruefsatz, stellen) and not ist_erledigt(pruefsatz, start, ende):
                    gueltig.append((start, ende))
            if gueltig:
                start, ende = min(gueltig)      # der erste Treffer im Satz
                return VORHANDEN, satz[start:ende]

            if BRICHT_AB.search(pruefsatz):
                for hinweis in GEWINN_HINWEIS.finditer(pruefsatz):
                    start, ende = hinweis.span()
                    if not ist_verneint(pruefsatz, [(start, ende)]) and not ist_erledigt(pruefsatz, start, ende):
                        abbrueche.append((nummer, vorgangsarten(hinweis.group())))
            for _, arten in erledigte_vorgaenge(pruefsatz):
                erledigt.append((nummer, arten))

    # 2. Ohne Beleg: Bricht ein entscheidender Satz ab, ohne dass ein anderer
    #    Satz zeigt, dass dieser Vorgang erledigt ist? (W19, W20)
    for abbruch_nummer, arten in abbrueche:
        geklaert = False
        for erledigt_nummer, erledigte_arten in erledigt:
            if erledigt_nummer > abbruch_nummer or not ist_anderer_vorgang(erledigte_arten, arten):
                geklaert = True
        if not geklaert:
            return NICHT_BEURTEILBAR, ""

    # 3. Sonst
    return NICHT_VORHANDEN, ""


def fehler_stellen(feld):
    """Sammelt alle gefundenen Fehler in einem Feld als (start, ende)."""
    stellen = []
    for muster in FEHLER_MUSTER:
        for fund in muster.finditer(feld):
            stellen.append(fund.span())
    # R6: Beim fehlenden Komma kommt es auf das Wort davor an
    for fund in KOMMA_FEHLT.finditer(feld):
        davor = feld[:fund.end("davor")]
        if KEIN_KOMMA_NACH.search(davor) or SATZANFANG_OHNE_KOMMA.search(davor) or WEDER_NOCH.search(davor):
            continue
        if fund.group("wort") == "weil" and fund.group("davor").lower() in AUSNAHME_VOR_WEIL:
            continue
        if fund.group("wort") in ("bevor", "nachdem") and AUSNAHME_VOR_BEVOR.search(davor):
            continue
        if fund.group("wort") in ("falls", "sobald") and KURZER_EINSCHUB.match(feld[fund.end():]):
            continue
        stellen.append(fund.span())
    return stellen


def rechtschreibung(betreff, text):
    """Prüft das Warnsignal 6 (Rechtschreib- oder Grammatikfehler).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "die noten")

    Die Regel findet nur einen Teil der Fehler: die Wörter aus den Listen und
    einige feste Muster. Schwierige Grammatikfehler übersieht sie (R12).
    """
    felder = []
    if betreff != BETREFF_NICHT_SICHTBAR:
        felder.append(betreff)
    felder.append(text)

    # 1. Beleg suchen: zuerst im Betreff, dann im Text (G1)
    unleserliche_saetze = 0
    for feld in felder:
        stellen = fehler_stellen(feld)
        if stellen:
            start, ende = min(stellen)          # der erste Fehler im Feld
            return VORHANDEN, feld[start:ende]
        for satz in saetze_finden(feld):
            if NUR_UNLESERLICH.fullmatch(satz):
                unleserliche_saetze += 1

    # 2. Ohne Beleg: Sind mindestens zwei ganze Sätze unleserlich? (R19)
    if unleserliche_saetze >= 2:
        return NICHT_BEURTEILBAR, ""

    # 3. Sonst
    return NICHT_VORHANDEN, ""
