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


def gewinn(betreff, text):
    """Prüft das Warnsignal 5 (Gewinn- oder Belohnungsversprechen).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "erhältst du einen Kinogutschein")
    """
    # TODO(human): Schreibe die Regel für Gewinn/Belohnung. Hinweise, keine Lösung:
    # - Definition und Fälle: WARNSIGNALE.md, Abschnitt 5.
    # - "vorhanden": konkreter Preis, zugesprochener Sachgewinn, Prämie für eine
    #   Handlung, persönlicher Gutschein mit Wert, Förderung zum Beantragen,
    #   Rückerstattung, die noch abgerufen werden kann.
    # - Abgrenzungen: allgemeine Angebotspreise für alle, bereits abgeschlossener
    #   Vorgang (schon überwiesen), Gewinnspiel ohne genannten Preis, "kostenlos"
    #   allein.
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg -> "vorhanden",
    #   2. sonst "nicht beurteilbar"-Kriterium prüfen, 3. sonst "nicht vorhanden".
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn. Der Beleg
    #   kommt aus genau einem Feld, in der Originalschreibweise.
    # - Vorher in ENTSCHEIDUNGEN.md festlegen: das Kriterium für "nicht
    #   beurteilbar" und die Wahl des Belegs bei mehreren Treffern.
    # - Denkfrage: Wie unterscheidest du "bereitsteht" von "bereits überwiesen",
    #   wenn beides einen Betrag nennt?
    raise NotImplementedError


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