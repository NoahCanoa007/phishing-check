from src.ziehung import zufaellige_reihenfolge

# Erfundene Kennungen, keine echten Kandidaten
KENNUNGEN = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08"]


def test_gleicher_startwert_gleiche_reihenfolge():
    assert zufaellige_reihenfolge(KENNUNGEN, 42) == zufaellige_reihenfolge(KENNUNGEN, 42)


def test_alle_kennungen_genau_einmal():
    # ohne Zurücklegen: nichts fehlt, nichts doppelt
    ergebnis = zufaellige_reihenfolge(KENNUNGEN, 42)
    assert sorted(ergebnis) == sorted(KENNUNGEN)


def test_eingabe_bleibt_unveraendert():
    eingabe = list(KENNUNGEN)
    zufaellige_reihenfolge(eingabe, 42)
    assert eingabe == KENNUNGEN


def test_reihenfolge_ist_wirklich_gemischt():
    # bei 8 Elementen ist die Chance, zufällig unverändert zu bleiben, 1 zu 40.320
    assert zufaellige_reihenfolge(KENNUNGEN, 42) != KENNUNGEN


def test_anderer_startwert_andere_reihenfolge():
    assert zufaellige_reihenfolge(KENNUNGEN, 42) != zufaellige_reihenfolge(KENNUNGEN, 7)


def test_unabhaengig_vom_vorherigen_aufruf():
    # Zwei Ziehungen hintereinander dürfen sich nicht gegenseitig beeinflussen
    erste = zufaellige_reihenfolge(KENNUNGEN, 42)
    zufaellige_reihenfolge(["X1", "X2", "X3"], 42)
    assert zufaellige_reihenfolge(KENNUNGEN, 42) == erste
