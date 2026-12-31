"""Verpackt die Beispiel-Mails aus der Vorlage als .eml und vergleicht mit den Erwartungen.

Festlegungen: ENTSCHEIDUNGEN.md, 2026-12-31, „E-Mail-Dateien“. Das ist kein Versuch, es gibt
keine Precision, keinen Recall und keinen F1-Wert. Inhalte und Erwartungen stehen nur in
data/eml_beispiele/vorlage.txt und werden hier nie verändert.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.eml_vergleich verpacken      schreibt mail1.eml bis mail4.eml
    src.eml_vergleich vergleichen    zeigt jede Angabe und jede Erwartung
"""
import html
import re
import sys
from email import policy
from email.message import EmailMessage
from pathlib import Path

from src.domains import bekannte_lesen
from src.eml_reader import Abgelehnt, eml_sicher_lesen
from src.mail_pruefen import TEXTREGELN, pruefe_mail
from src.rules import NICHT_BEURTEILBAR, NICHT_VORHANDEN, VORHANDEN

ORDNER = Path("data") / "eml_beispiele"
VORLAGE = ORDNER / "vorlage.txt"
KUERZEL = {"v": VORHANDEN, "n": NICHT_VORHANDEN, "?": NICHT_BEURTEILBAR}
ANHANG_INHALT = "Das ist ein Test"
# Mail 3: Das Skript und das Bild dürfen weder ausgeführt noch geladen werden
SKRIPT = "<script>document.title = 'Skript wurde ausgeführt';</script>"
BILD = '<img src="https://bilder.wiesenbogen.test/bild.png" alt="">'
# Mail 4: Die Datei bricht mitten im ersten Teil ab, das Ende der Hülle fehlt
KAPUTT = """From: info@lesekreis.test
To: empfang@postfach.test
Subject: Treffen im Lesekreis
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="teil"

--teil
Content-Type: text/plain; charset="utf-8"

Der Lesekreis trifft sich am Dien"""


def vorlage_lesen(pfad=VORLAGE):
    """Ausgabe: Liste mit einem Wörterbuch {Feldname: Inhalt} für Mail 1 bis 3"""
    mails = []
    for abschnitt in re.split(r"(?m)^MAIL \d:.*$", pfad.read_text(encoding="utf-8"))[1:4]:
        # Hinter „SOLL, von den Regeln“ gibt es das Feld „Absender“ noch einmal, als Erwartung
        abschnitt = abschnitt.split("SOLL, von den Regeln:")[0]
        felder = {}
        # Ein Feld geht von „>> Name:“ bis zur nächsten Zeile mit >>, --, == oder SOLL
        for name, inhalt in re.findall(r"(?ms)^>> (.*?):(?=\s)(.*?)(?=^>>|^--|^==|^SOLL|\Z)", abschnitt):
            felder[re.sub(r"\s*\(.*", "", name, flags=re.DOTALL)] = inhalt.strip()
        mails.append(felder)
    return mails


def links_aus_vorlage(felder):
    """Ausgabe: Liste von (sichtbarer Text, Ziel)"""
    if "Link 1, Ziel" not in felder:        # Mail 1: Die Adresse steht im Text
        return [(wort, wort) for wort in felder["Text"].split() if wort.startswith("https://")]
    return [(felder[f"Link {nr}, sichtbarer Text"], felder[f"Link {nr}, Ziel"])
            for nr in (1, 2) if f"Link {nr}, Ziel" in felder]


def html_bauen(text, links, zusatz=""):
    """Macht aus dem Text HTML: leere Zeile = neuer Absatz, {1} und {2} = Links"""
    absaetze = [html.escape(absatz).replace("\n", "<br>\n") for absatz in text.split("\n\n")]
    text = "</p>\n<p>".join(absaetze)
    for nr, (sichtbar, ziel) in enumerate(links, start=1):
        text = text.replace(f"{{{nr}}}", f'<a href="{html.escape(ziel)}">{html.escape(sichtbar)}</a>')
    return f"<html><head><title>Mail</title></head>\n<body>\n<p>{text}</p>\n{zusatz}\n</body></html>\n"


def mail_bauen(nr, felder):
    """Ausgabe: die fertige Mail als Bytes"""
    mail = EmailMessage(policy=policy.SMTP)
    mail["From"] = felder["Absender"]
    mail["To"] = "empfang@postfach.test"
    mail["Subject"] = felder["Betreff"]
    mail["Date"] = "Thu, 31 Dec 2026 12:00:00 +0100"
    links = links_aus_vorlage(felder)
    if nr == 1:
        mail.set_content(felder["Text"])
    elif nr == 2:
        mail.set_content(html_bauen(felder["Text"], links), subtype="html")
    else:
        mail.set_content(felder["Schlichter Text"])
        mail.add_alternative(html_bauen(felder["HTML-Text"], links, SKRIPT + "\n" + BILD),
                             subtype="html")
    if "Name des Anhangs" in felder:
        mail.add_attachment(ANHANG_INHALT.encode(), maintype="application",
                            subtype="octet-stream", filename=felder["Name des Anhangs"])
    if mail.is_multipart():
        mail.set_boundary(f"teil-mail{nr}")     # fester Name, damit die Datei immer gleich ist
    return mail.as_bytes()


def soll_angaben(felder):
    """Was das Programm bei einer Mail auslesen soll"""
    links = links_aus_vorlage(felder)
    text = felder.get("HTML-Text") or felder["Text"]        # 1B
    for nr, (sichtbar, _ziel) in enumerate(links, start=1):
        text = text.replace(f"{{{nr}}}", sichtbar)
    anhaenge = [felder["Name des Anhangs"]] if "Name des Anhangs" in felder else []
    # Die Anzahlen in der Vorlage müssen dazu passen
    assert (len(links), len(anhaenge)) == (int(felder["Anzahl Links"]), int(felder["Anzahl Anhänge"]))
    return {"absender": felder["Absender"], "betreff": felder["Betreff"], "text": text,
            "links": links, "anhaenge": anhaenge}


def ergebnis_flach(ergebnis):
    """Ausgabe: {Feldname wie in der Vorlage: (Ergebnis, Grund)}"""
    flach = {**ergebnis["text"], "Absender": ergebnis["absender"]}
    for nr, paar in enumerate(ergebnis["links"], start=1):
        flach[f"Link {nr}"] = paar
    if ergebnis["anhaenge"]:
        flach["Anhang"] = ergebnis["anhaenge"][0]
    return flach


def soll_regeln(nr, vorlage=VORLAGE):
    """Die Erwartungen aus „SOLL, von den Regeln“. Ausgabe: {Feldname: erwartetes Ergebnis}"""
    abschnitt = re.split(r"(?m)^MAIL \d:.*$", vorlage.read_text(encoding="utf-8"))[nr]
    paare = re.findall(r"(?m)^>> (.+?) \(.*\): *(\S.*?) *$", abschnitt.split("SOLL, von den Regeln:")[1])
    return {("Link 1" if name == "Link" else name): KUERZEL.get(wert, wert) for name, wert in paare}


def vergleichen(ordner=ORDNER, vorlage=VORLAGE):
    """Liest die vier Dateien und vergleicht.

    Ausgabe: (Auslesen, Regeln)
        Auslesen: Liste von (Mail, Angabe, richtig?)
        Regeln:   Liste von (Mail, Feld, erwartet, Ergebnis, Grund)
    """
    auslesen, regeln, bekannte = [], [], bekannte_lesen()
    for nr, felder in enumerate(vorlage_lesen(vorlage), start=1):
        mail = eml_sicher_lesen((ordner / f"mail{nr}.eml").read_bytes())
        for angabe, soll in soll_angaben(felder).items():
            auslesen.append((nr, angabe, mail[angabe] == soll))
        flach = ergebnis_flach(pruefe_mail(mail, bekannte, felder["Name des Empfängers"]))
        for feld, erwartet in soll_regeln(nr, vorlage).items():
            regeln.append((nr, feld, erwartet, *flach.get(feld, ("fehlt", ""))))
    try:
        eml_sicher_lesen((ordner / "mail4.eml").read_bytes())
        auslesen.append((4, "abgelehnt", False))
    except Abgelehnt:
        auslesen.append((4, "abgelehnt", True))
    return auslesen, regeln


def main(argumente):
    if argumente == ["verpacken"]:
        for nr, felder in enumerate(vorlage_lesen(), start=1):
            (ORDNER / f"mail{nr}.eml").write_bytes(mail_bauen(nr, felder))
        (ORDNER / "mail4.eml").write_bytes(KAPUTT.replace("\n", "\r\n").encode("utf-8"))
        print("mail1.eml bis mail4.eml geschrieben.")
    elif argumente == ["vergleichen"]:
        auslesen, regeln = vergleichen()
        print(f"{sum(ok for *_, ok in auslesen)} von {len(auslesen)} Angaben richtig gelesen")
        for nr, angabe, ok in auslesen:
            print(f"  {'ok     ' if ok else 'FALSCH '} Mail {nr}: {angabe}")
        gleich = sum(erwartet == ist for _, _, erwartet, ist, _ in regeln)
        print(f"\nRegeln: {gleich} von {len(regeln)} Ergebnissen wie erwartet")
        for nr, feld, erwartet, ist, grund in regeln:
            print(f"  {'wie erwartet' if erwartet == ist else 'ABWEICHUNG  '} Mail {nr}, {feld}: "
                  f"erwartet {erwartet}, Ergebnis {ist}" + (f" ({grund})" if grund else ""))
    else:
        sys.exit("Befehle: verpacken oder vergleichen")


if __name__ == "__main__":
    main(sys.argv[1:])
