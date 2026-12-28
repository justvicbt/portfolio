import numpy as np
import pandas as pd
import pytest

from paddock.socle.cleaning import (
    assign_track_status,
    attach_tyres,
    fuel_corrected,
    fusionner_relais_fantomes,
    gap_ahead,
    mark_clean,
    neutralisation_windows,
    tours_aux_pneus_inconnus,
    vrai_depart,
)
from paddock.socle.config import CleaningRules, FuelModel

T0 = pd.Timestamp("2025-04-13T15:00:00Z")


def at(seconds: float) -> pd.Timestamp:
    return T0 + pd.to_timedelta(seconds, unit="s")


def rc(rows):
    df = pd.DataFrame(rows, columns=["date", "category", "flag", "scope", "sector", "message"])
    df["date"] = df["date"].map(at)
    return df


def laps_every_100s(n_laps: int, driver: int = 1) -> pd.DataFrame:
    return pd.DataFrame({
        "driver_number": driver,
        "lap_number": np.arange(1, n_laps + 1),
        "date_start": [at(100 * i) for i in range(n_laps)],
        "lap_time_s": 100.0,
    })


def test_safety_car_window_runs_until_track_clear_plus_buffer():
    w = neutralisation_windows(rc([
        (1000, "SafetyCar", None, None, None, "SAFETY CAR DEPLOYED"),
        (1300, "SafetyCar", None, None, None, "SAFETY CAR IN THIS LAP"),
        (1400, "Flag", "CLEAR", "Track", None, "TRACK CLEAR"),
    ]), CleaningRules(sc_buffer_s=30))
    assert len(w) == 1
    row = w.iloc[0]
    assert row["status"] == "SC"
    assert row["start"] == at(1000) and row["end"] == at(1430)


@pytest.mark.parametrize("prefix", ["VIRTUAL SAFETY CAR", "VSC"])   # libellé jusqu'en 2025, puis en 2026
def test_virtual_safety_car_is_not_mistaken_for_safety_car(prefix):
    w = neutralisation_windows(rc([
        (500, "SafetyCar", None, None, None, f"{prefix} DEPLOYED"),
        (600, "SafetyCar", None, None, None, f"{prefix} ENDING"),
    ]))
    assert w["status"].tolist() == ["VSC"]


@pytest.mark.parametrize("ouverture, fermeture", [
    (("Flag", "RED", "Track", None, "RED FLAG"),                          # libellés de 2025
     ("Flag", "GREEN", None, None, "GREEN LIGHT - PIT EXIT OPEN")),
    (("Other", None, None, None, "RED FLAG - RACE SUSPENDED"),            # libellés de 2026
     ("SessionStatus", None, None, None, "SESSION STARTED")),
])
def test_drapeau_rouge_reconnu_quel_que_soit_le_libelle(ouverture, fermeture):
    w = neutralisation_windows(rc([
        (0, "SessionStatus", None, None, None, "SESSION STARTED"),
        (150, *ouverture),
        (250, "Flag", "CLEAR", "Track", None, "TRACK CLEAR"),
        (350, *fermeture),
    ]))
    assert w.to_dict("records") == [{"start": at(150), "end": at(350), "status": "RED"}]
    assert assign_track_status(laps_every_100s(5), w).tolist() == ["GREEN", "RED", "RED", "RED", "GREEN"]


def test_drapeau_rouge_met_fin_a_la_safety_car():
    # Mexico 2026 : reprise arrêtée, sans « IN THIS LAP » ; la safety car suivante est un autre événement.
    w = neutralisation_windows(rc([
        (100, "SafetyCar", None, None, None, "SAFETY CAR DEPLOYED"),
        (200, "Other", None, None, None, "RED FLAG - RACE SUSPENDED"),
        (300, "Flag", "CLEAR", "Track", None, "TRACK CLEAR"),
        (500, "SessionStatus", None, None, None, "SESSION STARTED"),
        (900, "SafetyCar", None, None, None, "SAFETY CAR DEPLOYED"),
        (1000, "SafetyCar", None, None, None, "SAFETY CAR IN THIS LAP"),
        (1100, "Flag", "CLEAR", "Track", None, "TRACK CLEAR"),
    ]), CleaningRules(sc_buffer_s=30))
    assert list(w.itertuples(index=False, name=None)) == [
        (at(100), at(200), "SC"), (at(200), at(500), "RED"), (at(900), at(1130), "SC")]


@pytest.mark.parametrize("message", [
    "RED FLAG INFRINGEMENT", "INCIDENT INVOLVING CAR 6 (HAD) NOTED - RED FLAG INFRINGEMENT", "CHEQUERED FLAG"])
def test_infraction_et_damier_ne_sont_pas_des_drapeaux_rouges(message):
    w = neutralisation_windows(rc([(100, "Other", None, None, None, message),
                                   (200, "SessionStatus", None, None, None, "SESSION STARTED")]))
    assert w.empty


def test_sector_yellow_closed_by_matching_sector_clear_or_fallback():
    w = neutralisation_windows(rc([
        (100, "Flag", "YELLOW", "Sector", 7, "YELLOW IN TRACK SECTOR 7"),
        (130, "Flag", "CLEAR", "Sector", 7, "CLEAR IN TRACK SECTOR 7"),
        (500, "Flag", "DOUBLE YELLOW", "Sector", 3, "DOUBLE YELLOW IN TRACK SECTOR 3"),
    ]), CleaningRules(yellow_fallback_s=60))
    w = w.sort_values("start").reset_index(drop=True)
    assert (w["status"] == "YELLOW").all()
    assert w.loc[0, "end"] == at(130)          # refermé par le CLEAR du même secteur
    assert w.loc[1, "end"] == at(560)          # jamais refermé : durée par défaut


def test_track_status_uses_overlap_and_most_severe_flag():
    laps = laps_every_100s(6)
    windows = pd.DataFrame([
        (at(150), at(160), "YELLOW"),
        (at(120), at(250), "SC"),
    ], columns=["start", "end", "status"])
    status = assign_track_status(laps, windows)
    # tour 2 = [100, 200) : jaune ET SC -> SC ; tour 3 = [200, 300) : SC ; tour 4 : vert
    assert status.tolist() == ["GREEN", "SC", "SC", "GREEN", "GREEN", "GREEN"]


def test_attach_tyres_counts_age_from_used_tyres():
    laps = laps_every_100s(6)
    stints = pd.DataFrame({
        "driver_number": [1, 1], "stint_number": [1, 2], "compound": ["SOFT", "HARD"],
        "lap_start": [1, 4], "lap_end": [3, 6], "tyre_age_at_start": [3, 0],
    })
    out = attach_tyres(laps, stints)
    assert out["compound"].tolist() == ["SOFT"] * 3 + ["HARD"] * 3
    assert out["tyre_age"].tolist() == [3, 4, 5, 0, 1, 2]
    assert out["stint_number"].tolist() == [1, 1, 1, 2, 2, 2]


def _relais(*lignes):
    return pd.DataFrame([(1, i, *r) for i, r in enumerate(lignes, 1)], columns=[
        "driver_number", "stint_number", "compound", "lap_start", "lap_end", "tyre_age_at_start"])


def _fusion(relais, passages=()):
    pits = pd.DataFrame({"driver_number": 1, "lap_number": list(passages)})
    out = fusionner_relais_fantomes(relais, pits)
    return list(out.drop(columns="driver_number").itertuples(index=False, name=None))


def test_relais_fantomes_reunis_quand_l_age_se_suit():
    # Montréal 2025, Verstappen : la safety car fait passer tout le monde par la voie des stands à chaque tour.
    relais = _relais(("MEDIUM", 1, 11, 3), ("HARD", 12, 36, 0), ("HARD", 37, 66, 0), ("HARD", 67, 67, 30),
                     ("HARD", 68, 68, 31), ("HARD", 69, 70, 32))
    assert _fusion(relais, [12, 37, 67, 68, 69]) == [
        (1, "MEDIUM", 1, 11, 3), (2, "HARD", 12, 36, 0), (3, "HARD", 37, 70, 0)]


def test_morceaux_de_plusieurs_tours_reunis_quand_l_age_se_suit():
    # Bakou 2026, Sainz : le peloton passe par la voie des stands au tour 36, sans changer de pneus.
    relais = _relais(("MEDIUM", 1, 30, 0), ("SOFT", 31, 36, 4), ("SOFT", 37, 51, 10))
    assert _fusion(relais, [30, 36]) == [(1, "MEDIUM", 1, 30, 0), (2, "SOFT", 31, 51, 4)]


def test_relais_fantome_reuni_quand_aucun_arret_ne_le_justifie():
    # Las Vegas 2025, Russell : l'âge repart de zéro au tour 19 sans passage aux stands.
    relais = _relais(("MEDIUM", 1, 17, 0), ("HARD", 18, 18, 0), ("HARD", 19, 50, 0))
    assert _fusion(relais, [17]) == [(1, "MEDIUM", 1, 17, 0), (2, "HARD", 18, 50, 0)]


def test_relais_fantome_reuni_malgre_un_numero_manquant():
    # Melbourne 2025, Bortoleto : relais 3 incohérent, retiré avant la fusion.
    relais = _relais(("INTERMEDIATE", 2, 2, 2), ("INTERMEDIATE", 3, 3, 3), ("MEDIUM", 4, 43, 0))
    relais["stint_number"] = [2, 4, 6]
    assert _fusion(relais, [2, 3]) == [(2, "INTERMEDIATE", 2, 3, 2), (5, "MEDIUM", 4, 43, 0)]


@pytest.mark.parametrize("relais, passages", [      # Melbourne 2026 : vrais changements sans passage enregistré
    ([("MEDIUM", 1, 17, 0), ("HARD", 18, 32, 0), ("HARD", 33, 57, 0)], [18]),                       # Bortoleto
    ([("HARD", 11, 25, 0), ("SOFT", 26, 33, 0), ("SOFT", 34, 38, 0), ("SOFT", 39, 43, 0)], [11, 18]),  # Stroll
    ([("HARD", 1, 8, 0), ("HARD", 9, 45, 9), ("SOFT", 46, 56, 0)], [46]),                           # Colapinto
])
def test_vrais_changements_sans_passage_enregistre_gardes(relais, passages):
    assert _fusion(_relais(*relais), passages) == [(i, *r) for i, r in enumerate(relais, 1)]


@pytest.mark.parametrize("relais, passages", [
    ([("MEDIUM", 18, 44, 0), ("SOFT", 45, 45, 3), ("SOFT", 46, 71, 3)], [44, 45]),   # Mexico 2026, Gasly : drapeau rouge
    ([("SOFT", 3, 57, 0), ("SOFT", 58, 58, 0), ("HARD", 59, 78, 0)], [58, 59]),      # arrêt compté au tour de sortie
    ([("MEDIUM", 1, 13, 0), ("HARD", 14, 14, 13), ("MEDIUM", 15, 50, 14)], []),      # gommes différentes
])
def test_vrais_relais_d_un_tour_gardes(relais, passages):
    assert _fusion(_relais(*relais), passages) == [(i, *r) for i, r in enumerate(relais, 1)]


def _inconnus(relais, passages, tours, etats=None, sorties=(), autres_passages=()):
    """Tours du pilote 1 aux pneus inconnus ; passages (tour, durée). Les pilotes 2 à 4 roulent sans relais."""
    laps = pd.DataFrame([(d, n) for d in (1, 2, 3, 4) for n in range(1, tours + 1)], columns=["driver_number", "lap_number"])
    laps["track_status"] = laps["lap_number"].map(etats or {}).fillna("GREEN")
    laps["sortie_brute"] = [(d == 1) & (n in sorties) for d, n in zip(laps["driver_number"], laps["lap_number"])]
    pits = pd.DataFrame([(1, *p) for p in passages] + [tuple(p) for p in autres_passages],
                        columns=["driver_number", "lap_number", "stop_duration"]).astype({"stop_duration": float})
    bruts = _relais(*relais)
    masque = tours_aux_pneus_inconnus(laps, bruts, fusionner_relais_fantomes(bruts, pits), pits)
    assert not masque[laps["driver_number"] != 1].any()
    return laps.loc[masque, "lap_number"].tolist()


@pytest.mark.parametrize("duree", [2.3, None])   # en 2026, la durée d'immobilisation manque parfois
def test_pneus_inconnus_apres_un_arret_absent_des_relais(duree):
    # Kuala Lumpur 2026, Leclerc : arrêt au tour 28, au milieu d'un relais ; le relais du tour 44 suit un arrêt.
    relais = [("SOFT", 10, 43, 3), ("SOFT", 44, 55, 3)]
    assert _inconnus(relais, [(9, 3.0), (28, duree), (43, 2.7)], 55) == list(range(29, 44))


def test_pneus_inconnus_jusqu_a_l_arrivee_sans_nouveau_relais():
    assert _inconnus([("HARD", 2, 44, 0)], [(28, 2.9)], 44) == list(range(29, 45))


@pytest.mark.parametrize("debut, sorties, attendu", [
    (33, (27,), range(27, 58)),       # Miami 2025, Verstappen : relais daté 7 tours trop tard, sans trace d'arrêt
    (33, (27, 34), range(27, 33)),    # même relais, avec un tour de sortie signalé par OpenF1 (cas de Melbourne 2026)
])
def test_relais_suivant_fiable_seulement_avec_une_trace_d_arret(debut, sorties, attendu):
    relais = [("MEDIUM", 1, debut - 1, 0), ("HARD", debut, 57, 0)]
    assert _inconnus(relais, [(26, 2.7)], 57, sorties=sorties) == list(attendu)


@pytest.mark.parametrize("relais, passage, tours, attendu", [
    # Spa 2025, Norris : dur annoncé dès le tour 2, alors qu'il roule en intermédiaires jusqu'à l'arrêt du tour 13.
    ([("INTERMEDIATE", 1, 1, 0), ("HARD", 2, 13, 0), ("HARD", 14, 44, 0)], (13, 3.5), 44, range(2, 14)),
    # Abou Dhabi 2026, Lawson : medium annoncé dès le tour 2, un seul arrêt au tour 22.
    ([("SOFT", 1, 1, 0), ("MEDIUM", 2, 58, 0)], (22, 2.2), 58, range(2, 59)),
])
def test_relais_sans_trace_d_arret_a_son_debut(relais, passage, tours, attendu):
    assert _inconnus(relais, [passage], tours) == list(attendu)


@pytest.mark.parametrize("passage, etats, autres", [
    ((1, None), {}, []),                                              # tour 1 sans durée
    ((20, None), {20: "RED"}, []),                                    # voie des stands sous drapeau rouge
    ((20, None), {20: "SC", 21: "SC"}, [(2, 20, None), (3, 21, None)]),   # peloton derrière la safety car
])
def test_passages_sans_changement_de_pneus(passage, etats, autres):
    assert _inconnus([("HARD", 1, 40, 0)], [passage], 40, etats, autres_passages=autres) == []


def test_pilote_seul_aux_stands_sous_safety_car_compte_comme_un_arret():
    assert _inconnus([("HARD", 1, 40, 0)], [(20, None)], 40, {20: "SC"}) == list(range(21, 41))


def test_pneus_connus_quand_openf1_dit_que_l_age_continue():
    # Silverstone 2026, Antonelli : 7,5 s d'arrêt, OpenF1 ouvre un relais avec les mêmes pneus.
    assert _inconnus([("MEDIUM", 36, 43, 0), ("MEDIUM", 44, 52, 8)], [(43, 7.5)], 52) == []


def test_gap_ahead_takes_last_value_before_lap_and_ignores_lapped_text():
    laps = laps_every_100s(3)
    intervals = pd.DataFrame({
        "date": [at(95), at(105), at(195)],
        "driver_number": [1, 1, 1],
        "interval": [0.8, 5.0, "+1 LAP"],
    })
    gaps = gap_ahead(laps, intervals, tolerance_s=20)
    assert np.isnan(gaps.iloc[0])               # aucune mesure avant le tour 1
    assert gaps.iloc[1] == pytest.approx(0.8)   # mesure à 95 s, pas celle à 105 s
    assert np.isnan(gaps.iloc[2])               # "+1 LAP" n'est pas un écart en secondes


def test_leader_gap_of_zero_is_free_air_not_traffic():
    # OpenF1 renvoie interval = 0 pour le leader : il n'a personne devant, ce n'est pas du trafic.
    laps = pd.concat([laps_every_100s(3, driver=4).iloc[1:], laps_every_100s(2, driver=81).iloc[1:]],
                     ignore_index=True)
    intervals = pd.DataFrame({
        "date": [at(95), at(195), at(96)],
        "driver_number": [4, 4, 81],
        "interval": [0, 0.8, 0.9],
    })
    laps["gap_ahead_s"] = gap_ahead(laps, intervals, tolerance_s=20)
    assert np.isnan(laps.loc[0, "gap_ahead_s"])                       # leader : air libre
    assert laps["gap_ahead_s"].iloc[1:].tolist() == pytest.approx([0.8, 0.9])
    laps = laps.assign(is_pit_in_lap=0, is_pit_out_lap=0, track_status="GREEN", compound="HARD")
    out = mark_clean(laps, CleaningRules(min_gap_ahead_s=1.5, outlier_ratio=1.07))
    assert out["exclusion"].astype(object).where(out["exclusion"].notna(), None).tolist() == [
        None, "traffic", "traffic"]


def test_mark_clean_gives_first_exclusion_reason():
    laps = pd.DataFrame({
        "driver_number": 1,
        "lap_number":     [1,       2,       3,       4,            5,         6,         7,         8],
        "lap_time_s":     [100.0,   90.0,    110.0,   90.0,         90.0,      90.0,      120.0,     90.2],
        "is_pit_in_lap":  [0,       0,       1,       0,            0,         0,         0,         0],
        "is_pit_out_lap": [0,       0,       0,       1,            0,         0,         0,         0],
        "track_status":   ["GREEN", "GREEN", "GREEN", "SC",         "SC",      "GREEN",   "GREEN",   "GREEN"],
        "compound":       ["SOFT",  "SOFT",  "SOFT",  "HARD",       "HARD",    "HARD",    "HARD",    "WET"],
        "gap_ahead_s":    [0.5,     3.0,     3.0,     3.0,          3.0,       0.9,       3.0,       3.0],
    })
    out = mark_clean(laps, CleaningRules(min_gap_ahead_s=1.5, outlier_ratio=1.07))
    assert out["exclusion"].astype(object).where(out["exclusion"].notna(), None).tolist() == [
        "lap1", None, "pit_in", "pit_out", "neutralised", "traffic", "outlier", "not_dry"]
    assert out["is_clean"].tolist() == [0, 1, 0, 0, 0, 0, 0, 0]


def test_fuel_correction_is_larger_early_in_the_race():
    fuel = FuelModel(start_kg=100, sec_per_kg=0.03)
    corr = fuel_corrected(np.array([90.0, 90.0]), np.array([1, 50]), 50, fuel)
    # tour 1 : 99 kg en moyenne -> -2,97 s ; dernier tour : 1 kg -> -0,03 s
    assert corr[0] == pytest.approx(90 - 2.97)
    assert corr[1] == pytest.approx(90 - 0.03)
    assert fuel_corrected(90.0, 10, 50, FuelModel(100, 0.0)) == pytest.approx(90.0)


@pytest.mark.parametrize("message", ["RED FLAG", "RED FLAG - RACE SUSPENDED"])
def test_tour_1_date_du_nouveau_depart_remis_au_vrai_depart(message):
    """Suzuka et Monaco 2024 : drapeau rouge au tour 1, et OpenF1 fait commencer ce tour à la reprise."""
    messages = rc([(0, "SessionStatus", None, None, None, "SESSION STARTED"),
                   (42, "Flag", "RED" if message == "RED FLAG" else None, None, None, message),
                   (1700, "SessionStatus", None, None, None, "SESSION STARTED")]).assign(lap_number=[1, 1, 2])
    tours = laps_every_100s(3).assign(date_start=[at(1700), at(130), at(1840)])
    corriges = tours.assign(date_start=vrai_depart(tours, messages))
    assert corriges["date_start"].tolist() == [at(0), at(130), at(1840)]
    fenetres = neutralisation_windows(messages)
    assert assign_track_status(tours, fenetres).tolist()[:2] == ["GREEN", "RED"]
    assert assign_track_status(corriges, fenetres).tolist() == ["RED", "RED", "GREEN"]


def test_tour_1_inchange_quand_le_drapeau_rouge_vient_plus_tard():
    messages = rc([(0, "SessionStatus", None, None, None, "SESSION STARTED"),
                   (150, "Flag", "RED", None, None, "RED FLAG"),
                   (1700, "SessionStatus", None, None, None, "SESSION STARTED")]).assign(lap_number=[1, 2, 3])
    tours = laps_every_100s(3)
    abandon = laps_every_100s(1).assign(date_start=at(1700))     # Verstappen, Zandvoort 2026
    pd.testing.assert_series_equal(vrai_depart(abandon, messages), abandon["date_start"])
    pd.testing.assert_series_equal(vrai_depart(tours, messages), tours["date_start"])
    pd.testing.assert_series_equal(vrai_depart(tours, messages.iloc[:1]), tours["date_start"])
