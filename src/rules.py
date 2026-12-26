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


def unpersoenliche_anrede(betreff, text):
    """Prüft das Warnsignal 4 (Unpersönliche Anrede).

    Eingabe: betreff (Text), text (Nachrichtentext)
    Ausgabe: Paar (label, beleg), z. B. (VORHANDEN, "Liebe Mitglieder")
    """
    # TODO(human): Schreibe die Regel für unpersönliche Anrede. Hinweise, keine Lösung:
    # - Definition: WARNSIGNALE.md, Abschnitt 4. Entscheidend ist die ERSTE
    #   Anrede im einleitenden Teil; sie darf nach einer Überschrift stehen.
    # - "vorhanden": Anrede nur über Rolle oder Gruppe, allgemeine Anrede,
    #   Begrüßung ohne Namen, oder nur [EMAIL] als Anrede.
    # - Abgrenzungen: Anrede mit [NAME] ist persönlich, auch "Rolle + Name"
    #   ("Liebes Mitglied [NAME]"). Fehlt die Anrede bei sichtbarem Anfang ganz,
    #   ist das Signal "nicht vorhanden".
    # - Reihenfolge (ENTSCHEIDUNGEN.md, 2026-12-18): 1. Beleg -> "vorhanden",
    #   2. sonst "nicht beurteilbar"-Kriterium prüfen, 3. sonst "nicht vorhanden".
    # - Ist der Betreff nur BETREFF_NICHT_SICHTBAR, überspringst du ihn. Der Beleg
    #   kommt aus genau einem Feld, in der Originalschreibweise. Überlege, ob
    #   der Betreff hier überhaupt als Ort für eine Anrede infrage kommt.
    # - Vorher in ENTSCHEIDUNGEN.md festlegen: das Kriterium für "nicht
    #   beurteilbar" (abgeschnittener Anfang) und die Wahl des Belegs.
    # - Denkfrage: Woran erkennst du den Anfang der Nachricht und eine
    #   Begrüßung, ohne jedes Wort am Satzanfang für eine Anrede zu halten?
    raise NotImplementedError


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