"""Beleg-Prüfer: Steht ein Zitat des Sprachmodells wirklich in der Nachricht?

Das Sprachmodell soll zu jedem Warnsignal eine wörtliche Textstelle als Beleg
nennen. Diese Datei prüft, ob es diese Stelle wirklich gibt oder ob das Modell
sie erfunden hat (Halluzination).
"""


def beleg_vorhanden(zitat, nachricht):
    """Prüft, ob das Zitat bei vereinheitlichtem Leerraum vorkommt."""
    zitat = " ".join(zitat.split())
    nachricht = " ".join(nachricht.split())

    if zitat == "":
        return False

    return zitat in nachricht
