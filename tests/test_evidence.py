from src.evidence import beleg_vorhanden

# Selbst geschriebene Beispielnachricht (kein Text aus dem Phishing-Radar)
NACHRICHT = "Ihr Konto wird in 24 Stunden gesperrt. Bitte bestätigen Sie Ihre Daten."


def test_woertliches_zitat_wird_gefunden():
    assert beleg_vorhanden("in 24 Stunden gesperrt", NACHRICHT) == True


def test_erfundenes_zitat_wird_nicht_gefunden():
    assert beleg_vorhanden("Ihr Konto wurde gehackt", NACHRICHT) == False


def test_andere_grossschreibung_wird_nicht_gefunden():
    assert beleg_vorhanden("In 24 Stunden gesperrt", NACHRICHT) == False


def test_leeres_zitat_nicht_gefunden():
    assert beleg_vorhanden("", NACHRICHT) == False


def test_zitat_nur_aus_leerzeichen_nicht_gefunden():
    # Entscheidung Option A: nur Leerzeichen = wie leeres Zitat
    # Die Nachricht enthält absichtlich drei Leerzeichen, damit der Test wirklich etwas prüft
    assert beleg_vorhanden("   ", "Ihr Konto   wird gesperrt.") == False


def test_zeilenumbruch_in_nachricht_wird_gefunden():
    # In der Nachricht steht ein Zeilenumbruch, im Zitat ein Leerzeichen
    nachricht = "Ihr Konto wird in 24\nStunden gesperrt."
    assert beleg_vorhanden("in 24 Stunden gesperrt", nachricht) == True


def test_doppelte_leerzeichen_im_zitat_werden_gefunden():
    assert beleg_vorhanden("in 24  Stunden gesperrt", NACHRICHT) == True
