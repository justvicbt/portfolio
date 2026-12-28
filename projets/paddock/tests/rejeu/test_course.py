"""Règles de chargement : nouveau départ après un drapeau rouge, tour d'entrée selon le circuit, pilotes modifiables."""
import pandas as pd
import pytest

from paddock.rejeu.course import _raison, _reparations, decalage, fin_relance


def _laps(temps, rouges):
    return pd.DataFrame([{"driver": d, "lap_number": n, "lap_time_s": t, "is_clean": int(t < 95),
                          "track_status": "RED" if n in rouges else "GREEN"}
                         for d in ("AAA", "BBB", "CCC") for n, t in enumerate(temps, 1)])


@pytest.mark.parametrize("temps, fin", [
    ([90, 90, 1200, 90, 90, 90, 90, 90, 90], 3),       # reprise lancée : la fenêtre s'arrête au drapeau rouge
    ([90, 90, 1200, 190, 90, 90, 90, 90, 90], 4),
    ([90, 90, 1200, 100, 160, 95, 90, 90, 90], 5),     # tour derrière la safety car, puis grille : Monaco 2026
    ([90, 90, 1200, 90, 90, 90, 90, 90, 200], 3)])     # trop loin pour être la relance
def test_fenetre_du_drapeau_rouge(temps, fin):
    assert fin_relance(_laps(temps, {3})) == fin


def test_sans_drapeau_rouge_pas_de_relance():
    assert fin_relance(_laps([90, 200, 90], set())) is None


def test_tour_d_entree_selon_le_circuit():
    laps = pd.DataFrame({"driver": ["AAA", "AAA", "BBB", "BBB"], "lap_number": [10, 11, 20, 21],
                         "is_pit_in_lap": [1, 0, 1, 0]})
    assert decalage(laps, {("AAA", 11), ("BBB", 21)}) == 0
    assert decalage(laps, {("AAA", 10), ("BBB", 20)}) == 1


def test_une_reparation_se_voit_a_la_duree_dans_la_voie_des_stands():
    p = pd.DataFrame({"driver": ["AAA", "BBB", "CCC", "DDD"], "duree": [23.0, 24.0, 777.0, 900.0],
                      "etat": ["GREEN", "GREEN", "GREEN", "RED"]})
    assert _reparations(p) == {"CCC"}


def _pilote(n=20, entrees=(10,), **colonnes):
    g = pd.DataFrame({"lap_number": range(1, n + 1), "lap_end": 1.0, "compound": "HARD", "stint_number": 1,
                      "track_status": "GREEN", "is_pit_in_lap": 0})
    g.loc[g["lap_number"].isin(entrees), "is_pit_in_lap"] = 1
    for c, (tour, v) in colonnes.items():
        g.loc[g["lap_number"] == tour, c] = v
    return g


PLAN = [(1, "MEDIUM", 0), (11, "HARD", 0)]


@pytest.mark.parametrize("g, plan, statut, raison", [
    (_pilote(), PLAN, "FINISHED", None),
    (_pilote(), PLAN, "DNF", "abandon"),
    (_pilote(), PLAN, "DSQ", "disqualifié"),
    (_pilote(compound=(5, None)), PLAN, "FINISHED", "pneus inconnus"),
    (_pilote(entrees=()), PLAN, "FINISHED", "sans passage aux stands"),
    (_pilote(entrees=(), track_status=(10, "RED")), PLAN, "FINISHED", None),
    (_pilote(entrees=(10, 15)), PLAN, "FINISHED", "sans changement de pneus"),
    (_pilote(entrees=(10, 15), track_status=(15, "SC")), PLAN, "FINISHED", None),   # peloton par la voie des stands
    (_pilote()[lambda x: x["lap_number"] != 7], PLAN, "FINISHED", "des tours manquent")])
def test_pilote_modifiable_ou_raison(g, plan, statut, raison):
    r = _raison(g, plan, 0, statut, 20)
    assert r is None if raison is None else raison in r
