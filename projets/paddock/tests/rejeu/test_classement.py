"""Classement recalculé, pénalités comprises, et cause de chaque place qui diffère de l'officielle."""
from dataclasses import replace

import pandas as pd

from paddock.rejeu.classement import causes, classer

from .fabrique import PILOTES, course


def test_causes_des_places_qui_different():
    """BBB prend 10 s après l'arrivée et recule de deux places ; DDD et EEE se suivent à 2 ms ; FFF, à un tour, est sous enquête."""
    t = pd.DataFrame({"pilote": PILOTES, "officielle": [1, 4, 2, 6, 5, 7], "tours": [40] * 5 + [39],
                      "temps": [3600.0, 3602.0, 3604.0, 3620.0, 3620.002, 3590.0], "calculee": [1, 2, 3, 4, 5, 6],
                      "rang_officiel": [1, 3, 2, 5, 4, 6]})
    gaps = [0, 12.05, 4.0, 20.15, 20.0, "+1 LAP"]
    c = causes(t, {d: {"gap_to_leader": g} for d, g in zip(PILOTES, gaps)}, pd.Series([], dtype=object))
    assert c["BBB"] == "10 s ajoutées après l'arrivée" and c["CCC"] == "décalé par BBB"
    assert c["DDD"] == c["EEE"] == "0,002 s entre EEE et DDD dans nos heures, 0,150 s à l'officiel"
    assert "AAA" not in c and "FFF" not in c


def test_le_classement_ajoute_les_penalites_non_purgees():
    c = replace(course(ecart_grille=4.0), penalites={"AAA": ((1e9, 5.0),)}, places=dict(zip("BBB AAA CCC".split(), (1, 2, 3))))
    assert list(classer(c)["calculee"]) == [1, 2, 3] and classer(replace(c, penalites={}))["calculee"].tolist() == [2, 1, 3]


def test_un_abandon_classe_devant_decale_la_place_officielle():
    """Bottas, Singapour 2026 : 18e des pilotes à l'arrivée, 19e officiel derrière Albon, qui a abandonné."""
    c = replace(course(ecart_grille=4.0), places=dict(zip("AAA BBB CCC".split(), (1, 2, 4))))
    t = classer(c)
    r = causes(t, {}, pd.Series([], dtype=object), {"DDD": 3, "EEE": 20})
    assert dict(r) == {"CCC": "DDD : abandon, mais classé devant"} and t["calculee"].tolist() == [1, 2, 3]
