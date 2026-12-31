"""Prüft eine E-Mail-Datei mit allen Regeln. Es gibt kein Gesamturteil (5A).

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-31, „E-Mail-Dateien“. Die Nummern stehen dort.
Die Regeln werden nur aufgerufen und nicht verändert. Nichts verlässt den Rechner (6A).

Befehl (der Name des Empfängers ist freiwillig, ohne Frau, Herr oder Titel):
    .venv\\Scripts\\python.exe -m src.mail_pruefen pfad\\zur\\mail.eml "Vorname Nachname"
"""
import re
import sys
from pathlib import Path

from src import rules
from src.domains import bekannte_lesen, pruefe_domain
from src.eml_reader import MAX_BYTES, SATZZEICHEN, WEBADRESSE, Abgelehnt, eml_sicher_lesen
from src.files import pruefe_dateiname
from src.links import ADRESSE, DATEIENDUNGEN, pruefe_link
from src.rules import BETREFF_NICHT_SICHTBAR, NICHT_BEURTEILBAR

# Name in der Ausgabe und die Regel dazu
TEXTREGELN = {
    "Zeitdruck": rules.zeitdruck,
    "Drohung": rules.drohung,
    "Dateneingabe oder Login": rules.dateneingabe_login,
    "Unpersönliche Anrede": rules.unpersoenliche_anrede,
    "Gewinn": rules.gewinn,
    "Rechtschreibfehler": rules.rechtschreibung,
}
MAILADRESSE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Adresse ohne https://, z. B. „musikhaus.example/noten“: Muster der Link-Regel, dazu der Rest
KURZE_ADRESSE = re.compile(ADRESSE.pattern + r"(?:[/?#][^\s<>\"]*)?", re.IGNORECASE)


def webadresse_ersetzen(treffer):
    """„https://musikhaus.example/noten.“ wird zu „[LINK].“, der Punkt am Satzende bleibt."""
    adresse = treffer[0]
    return "[LINK]" + adresse[len(adresse.rstrip(SATZZEICHEN)):]


def kurze_adresse_ersetzen(treffer):
    endung = treffer["domain"].split(".")[-1]
    # „Plan.pdf“ ist ein Dateiname. Eine große Endung wie in „gesperrt.Bitte“ ist nur ein
    # vergessenes Leerzeichen
    if endung in DATEIENDUNGEN or endung != endung.lower():
        return treffer[0]
    return webadresse_ersetzen(treffer)


def platzhalter_einsetzen(text, name=""):
    """Setzt dieselben Platzhalter ein wie beim Abtippen: [LINK], [EMAIL] und [NAME] (2A)."""
    text = WEBADRESSE.sub(webadresse_ersetzen, text)
    text = MAILADRESSE.sub("[EMAIL]", text)
    text = KURZE_ADRESSE.sub(kurze_adresse_ersetzen, text)
    # Zuerst der ganze Name, danach jeder Teil einzeln („Hallo Mira“, „Hallo Frau Beispiel“)
    for stueck in [" ".join(name.split()), *name.split()]:
        if stueck:
            text = re.sub(rf"(?<!\w){re.escape(stueck)}(?!\w)", "[NAME]", text)
    return text


def pruefe_mail(mail, bekannte, name=""):
    """Ruft alle Regeln auf.

    Eingabe: mail (von eml_reader), bekannte (Liste von Hauptdomains), Name des Empfängers
    Ausgabe: Wörterbuch mit
        text       {Warnsignal: (Ergebnis, Beleg)}
        absender   (Ergebnis, Grund)
        links      Liste von (Ergebnis, Grund), Reihenfolge wie in mail["links"]
        anhaenge   Liste von (Ergebnis, Grund), Reihenfolge wie in mail["anhaenge"]
    """
    betreff = platzhalter_einsetzen(mail["betreff"], name) or BETREFF_NICHT_SICHTBAR
    text = platzhalter_einsetzen(mail["text"], name)
    signale = {signal: regel(betreff, text) for signal, regel in TEXTREGELN.items()}
    if not name.strip():                                        # 2A
        signale["Unpersönliche Anrede"] = (NICHT_BEURTEILBAR, "kein Name des Empfängers angegeben")

    if mail["absender"]:                                        # 4B
        # rpartition teilt beim letzten @, dahinter steht die Domain
        absender = pruefe_domain(mail["absender"].rpartition("@")[2], bekannte)
    else:
        absender = (NICHT_BEURTEILBAR, "keine Absenderadresse")
    return {
        "text": signale,
        "absender": absender,
        "links": [pruefe_link(sichtbar, ziel, bekannte) for sichtbar, ziel in mail["links"]],
        "anhaenge": [pruefe_dateiname(anhang) for anhang in mail["anhaenge"]],
    }


def sicher(text):
    """Schreibt unsichtbare Steuerzeichen aus, z. B. als \\x1b, damit sie nichts verstellen."""
    return "".join(zeichen if zeichen.isprintable() else repr(zeichen)[1:-1] for zeichen in text)


def bericht(mail, ergebnis):
    """Ausgabe: alle Ergebnisse als Text, jedes mit Beleg oder Grund"""
    def zeile(was, paar):
        urteil, grund = paar
        return f"  {sicher(was)}: {urteil}" + (f" ({sicher(grund)})" if grund else "")

    zeilen = [f"Betreff: {sicher(mail['betreff']) or BETREFF_NICHT_SICHTBAR}",
              f"Geprüfter Text: {mail['textart']}", "", "Warnsignale im Text:"]
    zeilen += [zeile(signal, paar) for signal, paar in ergebnis["text"].items()]
    zeilen += ["", "Absender:", zeile(mail["absender"] or "[ohne Adresse]", ergebnis["absender"])]
    zeilen += ["", f"Links ({len(mail['links'])}):"]
    zeilen += [zeile(f"{sichtbar or '[ohne Text]'} -> {ziel}", paar)
               for (sichtbar, ziel), paar in zip(mail["links"], ergebnis["links"])]
    zeilen += ["", f"Anhänge, nur der Name ({len(mail['anhaenge'])}):"]
    zeilen += [zeile(name, paar) for name, paar in zip(mail["anhaenge"], ergebnis["anhaenge"])]
    zeilen += ["", "Kein Gesamturteil. Die Einschätzung triffst du selbst."]
    return "\n".join(zeilen)


def main(argumente):
    if len(argumente) not in (1, 2):
        sys.exit("Bitte angeben: Pfad der .eml-Datei und, wenn du willst, den Namen des "
                 "Empfängers in Anführungszeichen.")
    pfad, name = argumente[0], "".join(argumente[1:])
    try:
        with Path(pfad).open("rb") as datei:
            rohdaten = datei.read(MAX_BYTES + 1)        # ein Byte mehr: zu große Dateien fallen auf
        mail = eml_sicher_lesen(rohdaten)
    except OSError:
        sys.exit("Abbruch: Die Datei kann nicht geöffnet werden. Stimmt der Pfad?")
    except Abgelehnt as grund:
        sys.exit(f"Abgelehnt: {grund}")
    print(bericht(mail, pruefe_mail(mail, bekannte_lesen(), name)))


if __name__ == "__main__":
    main(sys.argv[1:])
