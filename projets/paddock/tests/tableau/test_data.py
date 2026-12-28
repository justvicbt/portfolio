"""Arrêts et relais affichés : un arrêt est un changement de pneus, et des pneus inconnus se voient."""
import pandas as pd
from sqlalchemy import text

from paddock.socle.db import copie
from paddock.tableau.data import arrets, relais_affiches


def test_un_passage_sans_changement_de_pneus_n_est_pas_un_arret(synthetic_db):
    engine = copie([1], source=synthetic_db)
    with engine.begin() as conn:   # AAA passe par la voie des stands au tour 22, sans changer de pneus
        conn.execute(text("INSERT INTO pit_stops (session_key, driver_number, lap_number) VALUES (1, 1, 22)"))
    a = arrets(engine, 1)
    assert len(a) == 6 and a["driver"].is_unique
    assert (a["lap_number"] == 15).all()


def test_arret_absent_des_relais_compte_et_relais_mal_date_non(synthetic_db):
    engine = copie([1], source=synthetic_db)
    with engine.begin() as conn:
        # BBB : pneus inconnus dès le tour 16, après son passage du tour 15. CCC : même chose, sans passage.
        conn.execute(text("UPDATE laps SET compound = NULL, tyre_age = NULL WHERE driver_number IN (2, 3) AND lap_number > 15"))
        conn.execute(text("DELETE FROM pit_stops WHERE driver_number = 3"))
    assert set(arrets(engine, 1)["driver"]) == {"AAA", "BBB", "DDD", "EEE", "FFF"}


def _tours(gommes):
    return pd.DataFrame({"driver": "AAA", "lap_number": range(1, len(gommes) + 1), "compound": gommes, "lap_time_s": 90.0})


def test_les_tours_aux_pneus_inconnus_forment_un_morceau_a_part():
    stints = pd.DataFrame({"driver": "AAA", "stint_number": [1, 2], "compound": ["MEDIUM", "HARD"],
                           "lap_start": [1, 6], "lap_end": [5, 8], "tyre_age_at_start": [3, 0]})
    r = relais_affiches(stints, _tours(["MEDIUM"] * 3 + [None] * 2 + ["HARD"] * 3 + [None]))
    assert r[["compound", "lap_start", "lap_end"]].values.tolist() == [
        ["MEDIUM", 1, 3], ["UNKNOWN", 4, 5], ["HARD", 6, 8], ["UNKNOWN", 9, 9]]
    assert r["tyre_age_at_start"].fillna(-1).tolist() == [3, -1, 0, -1]


def test_sans_tour_inconnu_les_relais_restent_ceux_d_openf1():
    stints = pd.DataFrame({"driver": "AAA", "stint_number": [1, 2], "compound": ["HARD", "HARD"],
                           "lap_start": [1, 4], "lap_end": [3, 6], "tyre_age_at_start": [2, 0]})
    tours = _tours(["HARD"] * 6 + [None])   # tour 7 inachevé : abandon
    tours.loc[6, "lap_time_s"] = None
    r = relais_affiches(stints, tours)
    pd.testing.assert_frame_equal(r[stints.columns], stints, check_dtype=False)
