"""Web-App für den Stand: zeigt, welche Warnsignale die Regeln in einer E-Mail finden.

Festlegungen: ENTSCHEIDUNGEN.md, 2027-01-01, „Web-App“. Kein Gesamturteil, kein Sprachmodell.
Geprüft wird mit src/mail_pruefen.py aus Stufe 4. Diese Datei nimmt nur Eingaben an und zeigt
Ergebnisse. Die Seiten stehen in app/templates, das Aussehen in app/static/stil.css.

Starten: Doppelklick auf app-starten.bat oder  .venv\\Scripts\\python.exe -m app.server
Beenden: das schwarze Fenster schließen oder darin Strg + C drücken
"""
import re
import webbrowser
from io import BytesIO
from threading import Timer

from flask import Flask, Request, render_template, request
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge

from src.domains import bekannte_lesen
from src.eml_reader import MAX_BYTES, PROJEKTORDNER, Abgelehnt, adressen_im_text, eml_sicher_lesen
from src.mail_pruefen import MAILADRESSE, platzhalter_einsetzen, pruefe_mail, sicher
from src.rules import BETREFF_NICHT_SICHTBAR, NICHT_BEURTEILBAR, VORHANDEN

ADRESSE, PORT = "127.0.0.1", 5000       # 127.0.0.1 heißt: nur dieser Laptop
MAX_TEXT = 20_000                       # Zeichen im Nachrichtentext
MAX_ZEILE = 300                         # Zeichen in Betreff, Name und Absender
MAX_LINKS = 300
AUFFAELLIG = (VORHANDEN, "lookalike", "verdächtig", "gefährlich")
BEKANNTE = bekannte_lesen()
# Nummer der Beispiel-Mail: (Aufschrift auf dem Knopf, Name des Empfängers)
BEISPIELE = {1: ("Malkurs", "Juna"), 2: ("Töpferkurs", "Levin"),
             3: ("Sommerfest", "Liora"), 4: ("beschädigte Datei", "")}


class NurArbeitsspeicher(Request):
    """Flask legt Dateien über 500 Kilobyte sonst kurz auf der Festplatte ab."""

    def _get_file_stream(self, *args, **kwargs):
        return BytesIO()                # BytesIO ist eine „Datei“ im Arbeitsspeicher


app = Flask(__name__)
app.request_class = NurArbeitsspeicher
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES + 10_000   # etwas Platz für den Rest des Formulars
app.config["TRUSTED_HOSTS"] = [ADRESSE]                 # andere Adressen werden abgelehnt


@app.template_filter("lesbar")
def lesbar(text):
    """Schreibt unsichtbare Steuerzeichen aus. Umbrüche und Leerzeichen bleiben."""
    return "".join(zeichen if zeichen in "\n\t\xa0" else sicher(zeichen) for zeichen in text)


@app.template_filter("art")
def art(urteil):
    """Sagt der Seite, wie ein Ergebnis aussehen soll (Namen aus stil.css)."""
    if urteil in AUFFAELLIG:
        return "auffaellig"
    return "offen" if urteil == NICHT_BEURTEILBAR else "neutral"


def stelle_finden(beleg, feld):
    """Sucht den Beleg als ganze Wörter. Ausgabe: erste Fundstelle oder None"""
    return re.search(rf"(?<!\w){re.escape(beleg)}(?!\w)", feld)


def markieren(feld, belege):
    """Zerlegt den Text für die Anzeige.

    Ausgabe: Liste aus [Textstück, markiert?], z. B. [["Antworte ", False], ["sofort", True]]
    """
    markiert = [False] * len(feld)              # für jedes Zeichen: markieren oder nicht?
    for beleg in belege:
        fund = stelle_finden(beleg, feld)
        if fund:
            markiert[fund.start():fund.end()] = [True] * len(fund[0])
    stuecke, start = [], 0
    for ende in range(1, len(feld) + 1):        # ein Stück endet, wo die Markierung wechselt
        if ende == len(feld) or markiert[ende] != markiert[start]:
            stuecke.append([feld[start:ende], markiert[start]])
            start = ende
    return stuecke


def ergebnisseite(mail, name):
    """Prüft eine Mail mit den Regeln aus Stufe 4 und baut die Ergebnisseite."""
    if (len(mail["text"]) > MAX_TEXT or len(mail["links"]) > MAX_LINKS
            or max(len(mail["betreff"]), len(mail["absender"]), len(name)) > MAX_ZEILE):
        raise Abgelehnt(f"Die Eingabe ist zu lang. Erlaubt sind {MAX_TEXT} Zeichen Text, {MAX_LINKS} "
                        f"Links und je {MAX_ZEILE} Zeichen für Betreff, Name und Absender.")
    ergebnis = pruefe_mail(mail, BEKANNTE, name)

    # Derselbe Text mit Platzhaltern, den auch die Regeln bekommen (2A)
    betreff = platzhalter_einsetzen(mail["betreff"], name) or BETREFF_NICHT_SICHTBAR
    text = platzhalter_einsetzen(mail["text"], name)
    im_betreff, im_text = [], []
    for signal, (urteil, beleg) in ergebnis["text"].items():
        if urteil == VORHANDEN:
            # Die Regeln suchen zuerst im Betreff, nur die Anrede suchen sie allein im Text
            zuerst = signal != "Unpersönliche Anrede" and stelle_finden(beleg, betreff)
            (im_betreff if zuerst else im_text).append(beleg)
    return render_template("ergebnis.html", mail=mail, ergebnis=ergebnis,
                           betreff=markieren(betreff, im_betreff), text=markieren(text, im_text),
                           zip=zip)     # zip geht zwei Listen gemeinsam durch


@app.get("/")
def startseite():
    return render_template("start.html", beispiele=BEISPIELE)


@app.get("/beispiel/<int:nummer>")
def beispiel_pruefen(nummer):
    if nummer not in BEISPIELE:
        raise Abgelehnt("Dieses Beispiel gibt es nicht.")
    pfad = PROJEKTORDNER / "data" / "eml_beispiele" / f"mail{nummer}.eml"
    return ergebnisseite(eml_sicher_lesen(pfad.read_bytes()), BEISPIELE[nummer][1])


@app.post("/text")
def text_pruefen():
    # Ein Browser schickt Zeilenumbrüche als \r\n. " ".join(… .split()) entfernt doppelte Leerzeichen
    text = request.form.get("text", "").replace("\r\n", "\n").strip()
    betreff, name, absender = (" ".join(request.form.get(feld, "").split())
                               for feld in ("betreff", "name", "absender"))
    if not text:
        raise Abgelehnt("Bitte füge einen Nachrichtentext ein.")
    if absender and not MAILADRESSE.fullmatch(absender):
        raise Abgelehnt("Der Absender muss eine einzelne Mailadresse sein, z. B. "
                        "chor@musikhaus.example. Das Feld darf auch leer bleiben.")
    mail = {"absender": absender, "betreff": betreff, "text": text, "textart": "eingefügt",
            "links": adressen_im_text(text), "anhaenge": []}
    return ergebnisseite(mail, name)


@app.post("/datei")
def datei_pruefen():
    datei = request.files.get("datei")
    if not datei or not datei.filename.lower().endswith(".eml"):
        raise Abgelehnt("Bitte wähle eine E-Mail-Datei mit der Endung .eml aus.")
    return ergebnisseite(eml_sicher_lesen(datei.read()), " ".join(request.form.get("name", "").split()))


@app.errorhandler(Exception)
def fehlerseite(fehler):
    """Jeder Fehler landet hier. Gezeigt und gedruckt wird nie Text aus der Mail."""
    if isinstance(fehler, Abgelehnt):
        meldung, nummer = str(fehler), 400
    elif isinstance(fehler, RequestEntityTooLarge):
        meldung, nummer = "Die Datei oder der Text ist zu groß.", 413
    elif isinstance(fehler, HTTPException):     # z. B. 404, wenn es die Adresse nicht gibt
        meldung, nummer = "Diese Seite gibt es nicht.", fehler.code
    else:
        print("Fehler im Programm:", type(fehler).__name__)
        meldung, nummer = "Bei der Prüfung ist ein Fehler im Programm aufgetreten.", 500
    return render_template("fehler.html", meldung=meldung), nummer


@app.after_request
def schutz(antwort):
    """Regeln für den Browser, sie gehen bei jeder Antwort mit."""
    # Nichts laden außer dem eigenen Aussehen, Formulare nur an diese App schicken
    antwort.headers["Content-Security-Policy"] = (
        "default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'")
    antwort.headers["Cache-Control"] = "no-store"       # der Browser soll die Seite nicht speichern
    return antwort


if __name__ == "__main__":
    adresse = f"http://{ADRESSE}:{PORT}"
    print(f"Die App läuft unter {adresse}. Zum Beenden dieses Fenster schließen.")
    Timer(1, webbrowser.open, [adresse]).start()        # nach 1 Sekunde den Browser öffnen
    # load_dotenv=False: Flask soll nicht nach der Datei mit dem API-Schlüssel (.env) suchen
    app.run(host=ADRESSE, port=PORT, debug=False, load_dotenv=False)
