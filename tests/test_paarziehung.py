from src.paarziehung import paare_auslosen

# Erfundene IDs, keine echten Paare
LOSE = [
    ("Signal A", ["X01", "X02"]),
    ("Signal B", ["X03", "X04"]),
    ("Signal C", ["X05", "X06"]),
    ("Signal D", ["X07", "X08"]),
    ("Einzelpaare", ["X09", "X10"]),
]


def test_gleicher_startwert_gleiches_ergebnis():
    assert paare_auslosen(LOSE, 42) == paare_auslosen(LOSE, 42)


def test_fuenf_zu_fuenf():
    entwicklung, test = paare_auslosen(LOSE, 42)
    assert len(entwicklung) == 5
    assert len(test) == 5


def test_keine_ueberschneidung_und_nichts_fehlt():
    entwicklung, test = paare_auslosen(LOSE, 42)
    alle = [pid for _, ids in LOSE for pid in ids]
    assert set(entwicklung).isdisjoint(test)
    assert sorted(entwicklung + test) == sorted(alle)


def test_aus_jedem_losentscheid_genau_eine_id_pro_menge():
    entwicklung, test = paare_auslosen(LOSE, 42)
    for _, ids in LOSE:
        assert sum(pid in entwicklung for pid in ids) == 1
        assert sum(pid in test for pid in ids) == 1


def test_reihenfolge_der_ids_im_los_egal():
    # Die IDs werden vor jedem Losentscheid sortiert,
    # deshalb darf die Eingabereihenfolge das Ergebnis nicht ändern.
    umgedreht = [(name, list(reversed(ids))) for name, ids in LOSE]
    assert paare_auslosen(umgedreht, 42) == paare_auslosen(LOSE, 42)


def test_eingabe_bleibt_unveraendert():
    kopie = [(name, list(ids)) for name, ids in LOSE]
    paare_auslosen(kopie, 42)
    assert kopie == LOSE
