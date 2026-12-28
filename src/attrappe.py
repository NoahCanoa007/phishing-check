"""Attrappe: spielt OpenAI für Tests und Probelauf. Es gibt keine Verbindung ins Internet."""
import json
from types import SimpleNamespace

import httpx2                       # wird mit dem Paket openai installiert
import openai

from src.ki_antwort import SCHLUESSEL
from src.rules import NICHT_VORHANDEN, VORHANDEN


def koerper(**belege):
    """Eine brauchbare Antwort. Angegebene Signale sind „vorhanden“, der Rest nicht.

    Beispiel: koerper(zeitdruck="bis heute Abend")
    """
    signale = {name: {"label": NICHT_VORHANDEN, "beleg": ""} for name in SCHLUESSEL.values()}
    for name, beleg in belege.items():
        signale[name] = {"label": VORHANDEN, "beleg": beleg}
    return koerper_mit_text(json.dumps(signale))


def koerper_mit_text(text, art="output_text"):
    feld = "refusal" if art == "refusal" else "text"
    return {"status": "completed", "model": "gpt-6.2-sol",
            "output": [{"type": "message", "content": [{"type": art, feld: text}]}],
            "usage": {"input_tokens": 10_000, "output_tokens": 1_000,
                      "input_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 0}}}


VERWEIGERT = koerper_mit_text("Das geht nicht.", "refusal")
KAPUTT = koerper_mit_text("{ kein JSON")


def zeile(kennung, antwort):
    """Eine Zeile der Ergebnisdatei."""
    return {"custom_id": kennung, "error": None,
            "response": {"status_code": 200, "body": antwort}}


def fehlerzeile(kennung, code="batch_expired"):
    """Eine Zeile der Fehlerdatei."""
    return {"custom_id": kennung, "response": None, "error": {"code": code}}


def netzfehler(klasse, nummer):
    """Baut einen Fehler, wie ihn das Paket openai auslöst, z. B. Nummer 500."""
    antwort = httpx2.Response(nummer, request=httpx2.Request("GET", "https://beispiel.invalid"))
    return klasse("erfunden", response=antwort, body=None)


class Attrappe:
    """Merkt sich Dateien und den letzten Batch."""

    def __init__(self):
        self.dateien = {}               # {Datei-ID: Inhalt}
        self.batch = None
        self.loeschen_klappt = True
        self.aufrufe = []
        self.direkt = []                # vorbereitete Antworten für einzelne Anfragen
        self.files = SimpleNamespace(create=self.hochladen, content=self.herunterladen,
                                     delete=self.entfernen, retrieve=self.nachsehen,
                                     list=lambda: list(self.dateien))
        self.batches = SimpleNamespace(create=self.starten, retrieve=lambda batch_id: self.batch,
                                       list=lambda limit: [self.batch] if self.batch else [])
        self.responses = SimpleNamespace(create=self.antworten)

    def hochladen(self, file, purpose, expires_after):
        self.aufrufe.append(("hochladen", purpose, expires_after))
        self.dateien["datei-ein"] = file.read()
        return SimpleNamespace(id="datei-ein")

    def starten(self, **angaben):
        self.aufrufe.append(("starten", angaben))
        self.batch = SimpleNamespace(id="batch-1", status="in_progress", errors=None,
                                     input_file_id=angaben["input_file_id"],
                                     output_file_id=None, error_file_id=None)
        return self.batch

    def fertig(self, gut, fehler=(), status="completed"):
        """Legt fest, was der Batch zurückgibt."""
        self.batch.status = status
        for name, zeilen in (("aus", gut), ("fehler", fehler)):
            if zeilen:
                self.dateien["datei-" + name] = "\n".join(map(json.dumps, zeilen)).encode()
        self.batch.output_file_id = "datei-aus" if gut else None
        self.batch.error_file_id = "datei-fehler" if fehler else None

    def antworten(self, **anfrage):
        """Eine einzelne Anfrage: gibt die nächste vorbereitete Antwort oder den Fehler zurück."""
        self.aufrufe.append(("direkt", anfrage))
        antwort = self.direkt.pop(0)
        if isinstance(antwort, Exception):
            raise antwort
        return SimpleNamespace(model_dump=lambda: antwort)

    def herunterladen(self, datei_id):
        return SimpleNamespace(read=lambda: self.dateien[datei_id])

    def nachsehen(self, datei_id):
        if datei_id not in self.dateien:
            raise netzfehler(openai.NotFoundError, 404)

    def entfernen(self, datei_id):
        self.nachsehen(datei_id)
        if self.loeschen_klappt:
            del self.dateien[datei_id]
