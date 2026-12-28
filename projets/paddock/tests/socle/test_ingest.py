"""Chargement d'une course : garde-fous avant tout téléchargement, puis une course factice de bout en bout."""
import math

import pandas as pd
import pytest
from sqlalchemy import create_engine

from paddock import charger
from paddock.socle import ingest, openf1
from paddock.socle.db import create_schema, read_sql

T0 = pd.Timestamp("2026-05-03T13:00:00Z")
TOURS = 6


def test_future_race_is_refused_before_any_download(monkeypatch):
    monkeypatch.setattr(ingest, "find_race", lambda year, circuit: {"session_key": 1,
                                                                    "date_end": "2999-12-06T15:00:00+00:00"})
    monkeypatch.setattr(ingest.openf1, "get", lambda *a, **k: pytest.fail("aucun téléchargement attendu"))
    with pytest.raises(ValueError, match="pas encore terminée"):
        ingest.ingest_race(None, 2999, "Yas Marina Circuit")


def _date(s):
    return (T0 + pd.Timedelta(seconds=s)).isoformat()


@pytest.fixture
def reponses():
    """Réponses d'OpenF1 pour 2 pilotes et 6 tours de 90 s ; le vainqueur a un tour de rentrée sans chrono."""
    pilotes = {1: "AAA", 2: "BBB"}
    tours = [{"driver_number": d, "lap_number": n, "date_start": _date(90 * (n - 1) + d), "is_pit_out_lap": False,
              "lap_duration": 90.0 if n <= TOURS else None, "duration_sector_1": 30.0, "duration_sector_2": 30.0,
              "duration_sector_3": 30.0, "st_speed": 300}
             for d in pilotes for n in range(1, TOURS + (2 if d == 1 else 1))]
    return {
        "sessions": [{"session_key": 1, "meeting_key": 1, "year": 2026, "circuit_short_name": "Test",
                      "country_name": "Test", "date_start": _date(0), "date_end": _date(7200)}],
        "drivers": [{"driver_number": d, "name_acronym": a, "full_name": a, "team_name": "Test", "team_colour": "FFFFFF"}
                    for d, a in pilotes.items()],
        "laps": tours,
        "stints": [{"driver_number": d, "stint_number": 1, "compound": "HARD", "lap_start": 1, "lap_end": TOURS,
                    "tyre_age_at_start": 0} for d in pilotes],
        "pit": [],
        "race_control": [{"date": _date(0), "lap_number": 1, "category": "SessionStatus", "flag": None, "scope": None,
                          "sector": None, "message": "SESSION STARTED"}],
        "intervals": [{"date": _date(1), "driver_number": 1, "interval": 0}],
        "weather": [],
        "session_result": [{"driver_number": d, "position": d, "number_of_laps": TOURS, "points": 0.0, "dnf": False,
                            "dns": False, "dsq": False} for d in pilotes],
        "car_data": [], "location": [],
    }


def _charger(monkeypatch, reponses):
    monkeypatch.setattr(openf1, "get", lambda endpoint, **k: reponses[endpoint])
    engine = create_engine("sqlite://")
    create_schema(engine)
    charger.charger_course(engine, 2026, "Test", telemetrie=False)
    return engine


def test_tour_de_rentree_du_vainqueur_retire(monkeypatch, reponses):
    # Spa 2026, Antonelli : OpenF1 ajoute même un relais pour ce tour.
    reponses["stints"].append({"driver_number": 1, "stint_number": 2, "compound": "SOFT", "lap_start": TOURS + 1,
                               "lap_end": TOURS + 1, "tyre_age_at_start": 3})
    engine = _charger(monkeypatch, reponses)
    assert read_sql(engine, "SELECT MAX(lap_number) AS n FROM laps")["n"].item() == TOURS
    assert read_sql(engine, "SELECT MAX(lap_end) AS n FROM stints")["n"].item() == TOURS
    assert read_sql(engine, "SELECT total_laps FROM sessions")["total_laps"].item() == TOURS


def test_dernier_tour_inacheve_d_un_abandon_garde(monkeypatch, reponses):
    reponses["laps"] = [t for t in reponses["laps"] if t["driver_number"] == 1 or t["lap_number"] <= 4]
    reponses["laps"][-1]["lap_duration"] = None
    reponses["session_result"][1] |= {"number_of_laps": 3, "dnf": True, "position": None}
    engine = _charger(monkeypatch, reponses)
    assert read_sql(engine, "SELECT MAX(lap_number) AS n FROM laps WHERE driver_number = 2")["n"].item() == 4


def test_nombre_de_tours_des_donnees_sans_classement(monkeypatch, reponses):
    engine = _charger(monkeypatch, reponses | {"session_result": []})
    assert read_sql(engine, "SELECT total_laps FROM sessions")["total_laps"].item() == TOURS + 1


def test_relais_fantome_n_ajoute_ni_relais_ni_tour_de_sortie(monkeypatch, reponses):
    relais = {"driver_number": 1, "compound": "HARD", "tyre_age_at_start": 0}
    reponses["stints"] = [relais | {"stint_number": 1, "lap_start": 1, "lap_end": 1},
                          relais | {"stint_number": 2, "lap_start": 2, "lap_end": TOURS}, reponses["stints"][1]]
    engine = _charger(monkeypatch, reponses)
    tours = read_sql(engine, "SELECT stint_number, tyre_age, is_pit_out_lap FROM laps "
                             "WHERE driver_number = 1 AND lap_number <= :n ORDER BY lap_number", n=TOURS)
    assert tours["stint_number"].tolist() == [1] * TOURS
    assert tours["tyre_age"].tolist() == list(range(TOURS))
    assert tours["is_pit_out_lap"].sum() == 0


@pytest.mark.parametrize("circuit_2025, attendu", [("Test", [(1.0, 2.0, 300.0, 2025)]), ("Autre", [])])
def test_trace_absent_repris_du_meme_circuit_l_autre_saison(monkeypatch, reponses, circuit_2025, attendu):
    monkeypatch.setattr(openf1, "get", lambda endpoint, **k: reponses[endpoint])
    engine = create_engine("sqlite://")
    create_schema(engine)
    with engine.begin() as conn:
        conn.exec_driver_sql("INSERT INTO sessions VALUES (9, 9, 2025, ?, 'X', '2025-05-04', 50)", (circuit_2025,))
        conn.exec_driver_sql("INSERT INTO circuit_trace (session_key, sample_idx, x, y, speed_kmh) VALUES (9, 0, 1, 2, 300)")
    stats = charger.charger_course(engine, 2026, "Test", telemetrie=False)
    trace = read_sql(engine, "SELECT x, y, speed_kmh, repris_de FROM circuit_trace WHERE session_key = 1")
    assert list(trace.itertuples(index=False, name=None)) == attendu
    assert stats["trace"].startswith("reprise de 2025" if attendu else "impossible")


def _tour_en_rond(pas):
    """Le tour 2 du pilote 1, en rond, une position toutes les 0,3 s ; pas : chaque position est répétée ce nombre de fois."""
    angles = [2 * math.pi * (i // pas * pas) / 300 for i in range(-10, 311)]
    dates = [_date(91 + 0.3 * i) for i in range(-10, 311)]
    return {"location": [{"date": d, "x": 1000 * math.cos(a), "y": 1000 * math.sin(a)} for d, a in zip(dates, angles)],
            "car_data": [{"date": d, "speed": 200, "throttle": 100, "brake": 0} for d in dates]}


@pytest.mark.parametrize("pas, attendu", [(1, "propre"), (30, "reprise de 2025")])
def test_un_trace_aux_positions_figees_est_refuse(monkeypatch, reponses, pas, attendu):
    """Hongrie 2026 : la voiture la plus rapide reste figée dans les données, le tracé vient alors de 2025."""
    monkeypatch.setattr(openf1, "get", lambda endpoint, **k: (reponses | _tour_en_rond(pas))[endpoint])
    engine = create_engine("sqlite://")
    create_schema(engine)
    with engine.begin() as conn:
        conn.exec_driver_sql("INSERT INTO sessions VALUES (9, 9, 2025, 'Test', 'X', '2025-05-04', 50)")
        conn.exec_driver_sql("INSERT INTO circuit_trace (session_key, sample_idx, x, y, speed_kmh) VALUES (9, 0, 1, 2, 300)")
    stats = charger.charger_course(engine, 2026, "Test", telemetrie=False)
    trace = read_sql(engine, "SELECT x, y, repris_de FROM circuit_trace WHERE session_key = 1")
    if attendu == "propre":
        assert stats["trace_points"] == len(trace) > 200 and trace["repris_de"].isna().all()
    else:
        assert stats["trace"].startswith(attendu) and "positions figées" in stats["trace"] and trace["repris_de"].tolist() == [2025]


def test_tours_apres_un_arret_absent_des_relais_ecartes_sans_gomme_ni_age(monkeypatch, reponses):
    reponses["pit"] = [{"driver_number": 1, "lap_number": 3, "lane_duration": 22.0, "stop_duration": 2.4}]
    engine = _charger(monkeypatch, reponses)
    tours = read_sql(engine, "SELECT lap_number, compound, tyre_age, is_clean, exclusion FROM laps "
                             "WHERE driver_number = 1 AND lap_number BETWEEN 2 AND 6")
    assert tours["exclusion"].tolist() == [None, "pit_in", "age_unknown", "age_unknown", "age_unknown"]
    assert tours["is_clean"].tolist() == [1, 0, 0, 0, 0]
    assert tours["compound"].tolist() == ["HARD", "HARD", None, None, None]
    assert tours["tyre_age"].isna().tolist() == [False, False, True, True, True]


def test_duree_dans_la_voie_des_stands_lue_sous_son_ancien_nom(monkeypatch, reponses):
    """Avant de s'appeler lane_duration, le champ s'appelait pit_duration ; stop_duration n'existe pas avant Austin 2024."""
    reponses["pit"] = [{"driver_number": 1, "lap_number": 2, "pit_duration": 21.5},
                       {"driver_number": 2, "lap_number": 3, "pit_duration": 30.0, "lane_duration": 22.0}]
    engine = _charger(monkeypatch, reponses)
    lus = read_sql(engine, "SELECT driver_number, lane_duration_s, stop_duration_s FROM pit_stops ORDER BY driver_number")
    assert lus["lane_duration_s"].tolist() == [21.5, 22.0]
    assert lus["stop_duration_s"].isna().all()
