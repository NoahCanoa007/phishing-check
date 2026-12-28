"""Schickt freigegebene Nachrichten an das Sprachmodell und speichert die Antworten.

Benutzt wird die Batch-API von OpenAI: Alle Anfragen gehen in einer Datei hin, die
Antworten kommen später in einer Datei zurück. Das kostet halb so viel.

Ein „Lauf“ fragt jede freigegebene Nachricht einmal, z. B. prompt1. Alles zu einem
Lauf liegt in data/raw/ki/<lauf>/ und kommt nie in Git.

Befehle (davor immer .venv\\Scripts\\python.exe -m):
    src.llm vorschau prompt1    zeigt Anzahl und Kosten, sendet nichts
    src.llm probe               eine erfundene Nachricht direkt, prüft die Technik
    src.llm senden prompt1      sendet nach einer Rückfrage
    src.llm abholen prompt1     zeigt den Stand, speichert und prüft die Antworten
    src.wiederholung prompt1    fragt nach Verweigerung, Formatfehler oder Ausfall noch einmal
    src.llm loeschen prompt1    löscht die Dateien bei OpenAI und prüft das nach

Weitere Läufe: prompt2 (verbesserter Prompt), marker und kontrolle (src/marker.py),
test1 bis test3 (Testmenge, erst nach dem Einfrieren, src/testmenge.py).

Ausgegeben werden nur Zahlen und Kennungen, nie Mailtext.
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path

import openai

from src import prompt
from src.freigabe import LISTE, freigabe_lesen
from src.ki_antwort import AUSFALL, OK, antwort_einordnen, kurzer_grund, zeile_lesen
from src.messung import ANZAHL_NACHRICHTEN, MAPPE, mappe_lesen
from src.rules import BETREFF_NICHT_SICHTBAR
from src.testmenge import einfrieren_pruefen, testmenge_lesen

# --- Einstellungen (ENTSCHEIDUNGEN.md, 2026-12-28) ---

# Modell, Denkaufwand, Prompt und JSON-Format stehen in src/prompt.py

LAEUFE = ("prompt1", "prompt2", "marker", "kontrolle")      # Entwicklungsmenge
TESTLAEUFE = ("test1", "test2", "test3")                    # Testmenge
# Diese Läufe brauchen dieselben Nachrichten wie ein früherer Lauf
VORHER = {"prompt2": "prompt1", "test2": "test1", "test3": "test2"}
KOSTENGRENZE = 20.0         # US-Dollar für das ganze Projekt

# Nach drei Tagen löscht OpenAI die Dateien von selbst. Ein Batch dauert höchstens
# 24 Stunden, es bleibt also genug Zeit. Gezählt wird ab dem Anlegen der Datei.
ABLAUF = {"anchor": "created_at", "seconds": 3 * 24 * 60 * 60}

# Preise der Batch-API in US-Dollar je 1 Mio. Tokens (Stand 28.12.2026)
PREIS_EINGABE = 1.00
PREIS_ZWISCHENSPEICHER_LESEN = 0.05     # gleicher Textanfang wie bei einer früheren Anfrage
PREIS_ZWISCHENSPEICHER_ANLEGEN = 1.25
PREIS_AUSGABE = 5.00
DIREKT_FAKTOR = 2                       # direkte Anfragen kosten doppelt so viel

ORDNER = Path("data/raw/ki")
FERTIG = ("completed", "expired", "cancelled", "failed")


# --- Kleine Helfer ---


def json_schreiben(pfad, daten):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")


def json_lesen(pfad):
    return json.loads(pfad.read_text(encoding="utf-8"))


def pruefsumme(pfad):
    """SHA-256 einer Datei. Ändert sich die Datei, ändert sich auch die Prüfsumme."""
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def schluessel_lesen(pfad=Path(".env")):
    """Liest OPENAI_API_KEY aus der Datei .env. Der Schlüssel wird nie ausgegeben."""
    if pfad.exists():
        for zeile in pfad.read_text(encoding="utf-8-sig").splitlines():
            name, _, wert = zeile.partition("=")
            wert = wert.strip().strip("\"'")
            if name.strip() == "OPENAI_API_KEY" and wert and wert.isascii():
                return wert
    sys.exit("Abbruch: In der Datei .env fehlt OPENAI_API_KEY oder der Wert ist ungültig.")


def verbindung():
    # Keine automatischen Wiederholungen: Sonst könnte ein Batch doppelt entstehen
    return openai.OpenAI(api_key=schluessel_lesen(), max_retries=0, timeout=600)


# --- Kosten ---


def kosten(verbrauch):
    """Batch-Kosten einer Antwort in US-Dollar, berechnet aus den gezählten Tokens."""
    if not verbrauch:
        return 0.0
    details = verbrauch.get("input_tokens_details") or {}
    gelesen = details.get("cached_tokens") or 0
    angelegt = details.get("cache_write_tokens") or 0
    normal = verbrauch["input_tokens"] - gelesen - angelegt
    summe = (normal * PREIS_EINGABE + gelesen * PREIS_ZWISCHENSPEICHER_LESEN
             + angelegt * PREIS_ZWISCHENSPEICHER_ANLEGEN
             + verbrauch["output_tokens"] * PREIS_AUSGABE)
    return summe / 1_000_000


def hoechstkosten(anfragen):
    """Obergrenze: 1 Token je 2 Zeichen Eingabe, und jede Antwort wird so lang wie erlaubt."""
    zeichen = sum(len(json.dumps(a["body"], ensure_ascii=False)) for a in anfragen)
    return (zeichen / 2 * PREIS_ZWISCHENSPEICHER_ANLEGEN
            + len(anfragen) * prompt.MAX_AUSGABE * PREIS_AUSGABE) / 1_000_000


def kostenliste(ordner):
    """{Name des Laufs: Betrag}. Bis zum Abholen steht dort die Obergrenze."""
    pfad = ordner / "kosten.json"
    return json_lesen(pfad) if pfad.exists() else {}


def kosten_merken(ordner, name, betrag):
    json_schreiben(ordner / "kosten.json", {**kostenliste(ordner), name: betrag})


def kosten_reichen(ordner, neu):
    return sum(kostenliste(ordner).values()) + neu <= KOSTENGRENZE


def kosten_pruefen(ordner, neu):
    """Bricht ab, wenn die Grenze im schlimmsten Fall überschritten würde."""
    bisher = sum(kostenliste(ordner).values())
    print(f"Kosten bisher: {bisher:.2f} $, diesmal höchstens: {neu:.2f} $, "
          f"Grenze: {KOSTENGRENZE:.2f} $")
    if not kosten_reichen(ordner, neu):
        sys.exit("Abbruch: Die Kostengrenze könnte überschritten werden. Nichts wurde gesendet.")


# --- Anfragen bauen ---


def fassung_waehlen(lauf):
    """prompt1 und prompt2 benutzen ihre eigene Fassung, alle anderen Läufe die gültige."""
    if lauf in ("prompt1", "prompt2"):
        return lauf
    if prompt.GUELTIGE_FASSUNG is None:
        sys.exit("Abbruch: Die gültige Prompt-Fassung steht noch nicht fest (src/prompt.py).")
    return prompt.GUELTIGE_FASSUNG


def nachrichten_auswaehlen(lauf, nachrichten):
    """Welche Nachrichten gehören zu einem Lauf?

    prompt1, prompt2: alle. marker, kontrolle: nur echte Mails mit sichtbarem Betreff.
    Beim Lauf „marker“ steht statt des Betreffs [nicht sichtbar].
    """
    if lauf not in ("marker", "kontrolle"):
        return nachrichten
    auswahl = {}
    for kennung, (betreff, text) in nachrichten.items():
        if kennung.startswith("V") or betreff.strip() == BETREFF_NICHT_SICHTBAR:
            continue                            # selbst geschrieben oder schon mit Marker
        auswahl[kennung] = (BETREFF_NICHT_SICHTBAR if lauf == "marker" else betreff, text)
    return auswahl


def anfragen_bauen(nachrichten, freigegeben, fassung):
    """Eine Anfrage je freigegebener Nachricht. Alle anderen kommen nicht hinein."""
    return [
        {"custom_id": kennung, "method": "POST", "url": "/v1/responses",
         "body": prompt.koerper_bauen(*nachrichten[kennung], fassung)}
        for kennung in nachrichten if kennung in freigegeben
    ]


def uebersicht(nachrichten, anfragen, ordner):
    gesendet = {a["custom_id"] for a in anfragen}
    offen = [k for k in nachrichten if k not in gesendet]
    print(f"Freigegeben: {len(anfragen)} von {len(nachrichten)} Nachrichten")
    print("Nicht freigegeben, wird nicht gesendet:", " ".join(offen) or "keine")
    if not anfragen:
        sys.exit("Abbruch: Keine Nachricht ist freigegeben.")
    kosten_pruefen(ordner, hoechstkosten(anfragen))


# --- Die Befehle ---


def senden(lauf, client, nachrichten, freigegeben, ordner=ORDNER, frage=input):
    """Lädt die Anfragen hoch und startet den Batch, aber erst nach einer Rückfrage."""
    ziel = ordner / lauf
    if (ziel / "stand.json").exists():
        alt = json_lesen(ziel / "stand.json")
        if not (alt.get("abgelehnt") and alt.get("geloescht")):
            sys.exit(f"Abbruch: Der Lauf {lauf} wurde schon gestartet. "
                     "So wird nichts doppelt bezahlt.")
        # OpenAI hatte die Datei nicht angenommen, keine Nachricht kam beim Modell an
        ziel.rename(ordner / f"{lauf}-abgelehnt-{alt['geloescht'].replace(':', '-')}")
    nachrichten = nachrichten_auswaehlen(lauf, nachrichten)
    anfragen = anfragen_bauen(nachrichten, freigegeben, fassung_waehlen(lauf))
    if lauf in VORHER:
        if not (ordner / VORHER[lauf] / "stand.json").exists():
            sys.exit(f"Abbruch: Zuerst muss {VORHER[lauf]} gesendet werden.")
        if set(stand_lesen(ordner / VORHER[lauf])["kennungen"]) != {a["custom_id"] for a in anfragen}:
            sys.exit(f"Abbruch: {lauf} muss dieselben Nachrichten bekommen wie {VORHER[lauf]}. "
                     "Die Freigabeliste hat sich geändert. Nichts wurde gesendet.")
    uebersicht(nachrichten, anfragen, ordner)
    if frage(f"Diese {len(anfragen)} Nachrichten an OpenAI senden? Tippe senden: ") != "senden":
        sys.exit("Abgebrochen. Nichts wurde gesendet.")

    ziel.mkdir(parents=True, exist_ok=True)
    datei = ziel / "anfragen.jsonl"             # eine Anfrage je Zeile
    datei.write_text("".join(json.dumps(a) + "\n" for a in anfragen),
                     encoding="utf-8", newline="\n")
    with open(datei, "rb") as inhalt:
        hochgeladen = client.files.create(file=inhalt, purpose="batch", expires_after=ABLAUF)

    # Sofort merken: Auch wenn danach etwas schiefgeht, kann die Datei gelöscht werden
    stand = {"batch": None, "eingabe": hochgeladen.id, "ergebnis": None, "fehler": None,
             "kennungen": [a["custom_id"] for a in anfragen], "geprueft": False,
             "gesendet": datetime.datetime.now().isoformat(timespec="seconds")}
    json_schreiben(ziel / "stand.json", stand)
    kosten_merken(ordner, lauf, hoechstkosten(anfragen))

    batch = client.batches.create(input_file_id=hochgeladen.id, endpoint="/v1/responses",
                                  completion_window="24h", output_expires_after=ABLAUF)
    stand["batch"] = batch.id
    json_schreiben(ziel / "stand.json", stand)
    print(f"Gesendet. Stand ansehen und abholen: src.llm abholen {lauf}")


def stand_lesen(ziel):
    if not (ziel / "stand.json").exists():
        sys.exit("Abbruch: Dieser Lauf wurde noch nicht gesendet.")
    return json_lesen(ziel / "stand.json")


def batch_suchen(client, stand):
    """Findet den Batch zur Datei, falls beim Senden die Verbindung abgebrochen ist."""
    for batch in client.batches.list(limit=100):
        if batch.input_file_id == stand["eingabe"]:
            return batch.id
    return None


def abholen(lauf, client, ordner=ORDNER):
    """Speichert die Antworten und prüft, ob sie vollständig sind. Ausgabe: True, wenn ja."""
    ziel = ordner / lauf
    stand = stand_lesen(ziel)
    if stand["batch"] is None:
        stand["batch"] = batch_suchen(client, stand)
        if stand["batch"] is None:
            sys.exit("Abbruch: Die Datei ist hochgeladen, aber es gibt keinen Batch dazu. "
                     "Mit loeschen kannst du sie entfernen.")
    batch = client.batches.retrieve(stand["batch"])
    print(f"Stand bei OpenAI: {batch.status}")
    if batch.status not in FERTIG:
        print("Noch nicht fertig. Es kann bis zu 24 Stunden dauern.")
        json_schreiben(ziel / "stand.json", stand)
        return False

    # Erst alles speichern, dann lesen
    stand["ergebnis"], stand["fehler"] = batch.output_file_id, batch.error_file_id
    json_schreiben(ziel / "stand.json", stand)
    zeilen, summen = [], {}
    for name in ("ergebnis", "fehler"):
        if stand[name] is None:                 # z. B. keine Fehlerdatei, weil alles klappte
            continue
        inhalt = client.files.content(stand[name]).read()
        datei = ziel / f"{name}.jsonl"
        datei.write_bytes(inhalt)
        if datei.read_bytes() != inhalt:
            sys.exit("Abbruch: Eine Datei wurde nicht richtig gespeichert.")
        summen[datei.name] = pruefsumme(datei)
        zeilen += [z for z in inhalt.decode("utf-8").split("\n") if z.strip()]

    antworten = {}
    for zeile in zeilen:
        kennung, eintrag = zeile_lesen(zeile)
        if kennung not in stand["kennungen"] or kennung in antworten:
            sys.exit("Abbruch: Eine Antwort ist doppelt oder gehört zu keiner gesendeten Nachricht.")
        antworten[kennung] = eintrag
    fehlend = [k for k in stand["kennungen"] if k not in antworten]
    if fehlend and batch.status in ("completed", "expired"):
        sys.exit("Abbruch: Antworten fehlen bei " + " ".join(fehlend) + ". Bitte nicht löschen.")
    if batch.status == "failed":                # OpenAI hat die Datei nicht angenommen
        gruende = {kurzer_grund(f.code) for f in (batch.errors.data if batch.errors else None) or []}
        print("Der Batch wurde abgelehnt:", " ".join(sorted(gruende)) or "unbekannt")
        print("Nach dem Beheben: erst loeschen, dann noch einmal senden.")
        stand["abgelehnt"] = True
    for kennung in fehlend:                     # abgebrochener oder abgelehnter Batch
        antworten[kennung] = {"art": AUSFALL, "grund": batch.status, "signale": None,
                              "modell": None, "verbrauch": None}

    json_schreiben(ziel / "antworten.json", antworten)
    summen["antworten.json"] = pruefsumme(ziel / "antworten.json")
    stand["pruefsummen"], stand["geprueft"] = summen, True
    json_schreiben(ziel / "stand.json", stand)
    betrag = sum(kosten(a["verbrauch"]) for a in antworten.values())
    kosten_merken(ordner, lauf, betrag)

    print(f"Gespeichert und geprüft: {len(antworten)} Antworten, Kosten {betrag:.2f} $")
    modelle = sorted({a["modell"] for a in antworten.values() if a["modell"]})
    print("Modell laut Antwort:", " ".join(modelle) or "keins")
    laengen = [a["verbrauch"]["output_tokens"] for a in antworten.values() if a["verbrauch"]]
    print(f"Längste Antwort: {max(laengen, default=0)} von {prompt.MAX_AUSGABE} erlaubten Tokens")
    print("In Ordnung:", sum(a["art"] == OK for a in antworten.values()))
    for kennung, a in antworten.items():
        if a["art"] != OK:
            print(f"  {kennung}: {a['art']} ({a['grund']})")
    return True


def lokal_vollstaendig(ziel, stand):
    """Sind alle gespeicherten Dateien noch da und unverändert?"""
    return bool(stand["geprueft"]) and all(
        (ziel / name).exists() and pruefsumme(ziel / name) == summe
        for name, summe in stand["pruefsummen"].items())


def noch_da(client, datei_id):
    """Fragt bei OpenAI nach, ob es eine Datei noch gibt."""
    try:
        client.files.retrieve(datei_id)
    except openai.NotFoundError:
        return False
    return True


def loeschen(lauf, client, ordner=ORDNER):
    """Löscht Eingabe-, Ergebnis- und Fehlerdatei bei OpenAI. Ausgabe: True, wenn alles weg ist.

    Voraussetzung: Die Antworten sind lokal gespeichert und geprüft. Ausnahme: Es gibt
    keinen Batch, dann kann es auch keine Antworten geben.
    """
    ziel = ordner / lauf
    stand = stand_lesen(ziel)
    ohne_batch = stand["batch"] is None and batch_suchen(client, stand) is None
    if not ohne_batch and not lokal_vollstaendig(ziel, stand):
        sys.exit("Abbruch: Die Antworten sind noch nicht vollständig gespeichert und geprüft. "
                 "Starte zuerst abholen. Nichts wurde gelöscht.")

    alles_weg = True
    for name in ("eingabe", "ergebnis", "fehler"):
        if stand[name] is None:
            print(f"{name.capitalize()}datei: gab es nicht")
            continue
        try:
            client.files.delete(stand[name])
        except openai.NotFoundError:
            pass                                # schon gelöscht oder abgelaufen
        # Nicht auf die Antwort verlassen, sondern nachfragen
        if noch_da(client, stand[name]):
            alles_weg = False
            print(f"{name.capitalize()}datei: NOCH DA")
        else:
            print(f"{name.capitalize()}datei: gelöscht")

    uebrig = len(list(client.files.list()))
    print(f"Dateien insgesamt noch bei OpenAI (auch von anderen Läufen): {uebrig}")
    print("Alles gelöscht." if alles_weg else "Nicht alles gelöscht. Bitte noch einmal starten.")
    print("Hinweis: Sicherheitsprotokolle bei OpenAI bleiben bis zu 30 Tage, in Ausnahmen länger.")
    if alles_weg:
        stand["geloescht"] = datetime.datetime.now().isoformat(timespec="seconds")
        json_schreiben(ziel / "stand.json", stand)
    return alles_weg


def direkt_fragen(client, koerper, ordner, name):
    """Stellt eine einzelne Anfrage ohne Batch. Ausgabe: wie bei zeile_lesen.

    Nur ein Server- oder Verbindungsfehler gilt als Ausfall. Bei Fehlern auf unserer
    Seite (z. B. falscher Schlüssel, Guthaben leer) bricht das Programm ab.
    """
    obergrenze = hoechstkosten([{"body": koerper}]) * DIREKT_FAKTOR
    if not kosten_reichen(ordner, obergrenze):
        sys.exit("Abbruch: Die Kostengrenze könnte überschritten werden.")
    kosten_merken(ordner, name, obergrenze)
    try:
        antwort = client.responses.create(**koerper).model_dump()
    except (openai.APIConnectionError, openai.InternalServerError):
        # Ob der Versuch etwas gekostet hat, ist unbekannt. Die Obergrenze bleibt stehen.
        return {"art": AUSFALL, "grund": "keine_antwort", "signale": None,
                "modell": None, "verbrauch": None}
    except openai.APIStatusError:
        kosten_merken(ordner, name, 0)
        raise
    kosten_merken(ordner, name, kosten(antwort.get("usage")) * DIREKT_FAKTOR)
    art, grund, signale = antwort_einordnen(antwort)
    return {"art": art, "grund": grund, "signale": signale,
            "modell": antwort.get("model"), "verbrauch": antwort.get("usage")}


def probe(client, ordner=ORDNER):
    """Fragt das Modell einmal direkt mit einer erfundenen Nachricht. Prüft nur die Technik."""
    koerper = prompt.koerper_bauen("Chorprobe am Freitag",
                                   "Hallo Mia, die Probe beginnt um 17 Uhr in der Aula.",
                                   prompt.GUELTIGE_FASSUNG or "prompt1")
    name = "probe " + datetime.datetime.now().isoformat(timespec="seconds")
    antwort = direkt_fragen(client, koerper, ordner, name)
    print(f"Ergebnis: {antwort['art']} {antwort['grund']}".rstrip()
          + f", Kosten {kostenliste(ordner)[name]:.3f} $")
    for signal, (label, _beleg) in (antwort["signale"] or {}).items():
        print(f"  {signal}: {label}")
    return antwort["art"] == OK


def sicher_starten(funktion, *angaben):
    """Startet einen Befehl und zeigt bei Fehlern nur Art und Nummer, nie die ganze Meldung."""
    try:
        return funktion(*angaben)
    except openai.APIStatusError as fehler:
        sys.exit(f"Abbruch: OpenAI meldet {type(fehler).__name__} (Nummer {fehler.status_code}).")
    except openai.OpenAIError as fehler:
        sys.exit(f"Abbruch: Verbindung zu OpenAI gescheitert ({type(fehler).__name__}).")


def daten_lesen(lauf):
    """Ausgabe: (Nachrichten, freigegebene Kennungen) der passenden Menge"""
    if lauf in TESTLAEUFE:
        einfrieren_pruefen()                    # sonst Abbruch, die Testmappe bleibt zu
        nachrichten, _labels, freigegeben = testmenge_lesen()
        return nachrichten, freigegeben
    nachrichten, _labels = mappe_lesen(MAPPE, ANZAHL_NACHRICHTEN)
    return nachrichten, freigabe_lesen(LISTE, nachrichten)


def main(angaben):
    if angaben == ["probe"]:
        probe(verbindung())
        return
    if len(angaben) != 2 or angaben[0] not in ("vorschau", "senden", "abholen", "loeschen"):
        sys.exit("Befehle: probe, oder vorschau, senden, abholen, loeschen mit einem Lauf")
    befehl, lauf = angaben
    if lauf not in LAEUFE + TESTLAEUFE:
        sys.exit("Abbruch: Diesen Lauf gibt es nicht. Möglich: " + " ".join(LAEUFE + TESTLAEUFE))
    if befehl == "vorschau":
        nachrichten, freigegeben = daten_lesen(lauf)
        nachrichten = nachrichten_auswaehlen(lauf, nachrichten)
        uebersicht(nachrichten, anfragen_bauen(nachrichten, freigegeben, fassung_waehlen(lauf)), ORDNER)
        print("Nichts wurde gesendet.")
    elif befehl == "senden":
        nachrichten, freigegeben = daten_lesen(lauf)
        senden(lauf, verbindung(), nachrichten, freigegeben)
    elif befehl == "abholen":
        abholen(lauf, verbindung())
    elif not loeschen(lauf, verbindung()):
        sys.exit(1)


if __name__ == "__main__":
    sicher_starten(main, sys.argv[1:])
