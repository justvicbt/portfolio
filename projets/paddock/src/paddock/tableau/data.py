"""Lectures de la base pour le tableau de bord, sans Streamlit (le cache est dans ui.py, pour les tests)."""
import numpy as np
import pandas as pd
from paddock.socle.cleaning import neutralisation_windows
from paddock.strategie.config import SQL_DIR as P1_SQL_DIR
from paddock.strategie.degradation import load_clean_laps
from paddock.socle.db import read_sql
from paddock.undercut.config import SQL_DIR as P2_SQL_DIR


def _dt(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, utc=True, format="ISO8601")


def sessions(engine) -> pd.DataFrame:
    return read_sql(engine, "SELECT session_key, year, circuit, country, date_start, total_laps FROM sessions "
                            "ORDER BY date_start")


def race_laps(engine, sk: int) -> pd.DataFrame:
    df = read_sql(engine, """
        SELECT d.acronym AS driver, d.team, l.driver_number, l.lap_number, l.date_start, l.lap_time_s,
               l.stint_number, l.compound, l.tyre_age, l.is_pit_in_lap, l.is_pit_out_lap, l.track_status,
               l.gap_ahead_s, l.is_clean, l.exclusion,
               c.lap_end, c.timing_repaired, c.position, c.gap_to_leader_s, c.air_temp_c, c.track_temp_c, c.humidity_pct,
               c.wind_speed_ms, c.rain, c.weather_status
        FROM laps l
        JOIN drivers d ON d.session_key = l.session_key AND d.driver_number = l.driver_number
        LEFT JOIN lap_conditions c ON c.session_key = l.session_key AND c.driver_number = l.driver_number
                                  AND c.lap_number = l.lap_number
        WHERE l.session_key = :sk
        ORDER BY l.lap_number, c.position""", sk=sk)
    df["date_start"], df["lap_end"] = _dt(df["date_start"]), _dt(df["lap_end"])
    return df


def team_colours(engine, sk: int) -> dict:
    d = read_sql(engine, "SELECT acronym, team_colour FROM drivers WHERE session_key = :sk", sk=sk)
    return dict(zip(d["acronym"], d["team_colour"]))


def circuit_trace(engine, sk: int) -> pd.DataFrame:
    """Tracé du tour le plus rapide (positions OpenF1 et vitesse), vide si la course n'en a pas."""
    return read_sql(engine, "SELECT x, y, speed_kmh, repris_de FROM circuit_trace WHERE session_key = :sk ORDER BY sample_idx",
                    sk=sk)


def weather(engine, sk: int) -> pd.DataFrame:
    df = read_sql(engine, "SELECT * FROM weather WHERE session_key = :sk ORDER BY date", sk=sk)
    df["date"] = _dt(df["date"])
    return df


def leader_lap_at(laps: pd.DataFrame, times: pd.Series) -> np.ndarray:
    """Tour du leader en cours à chaque instant (1 + tours déjà bouclés par le leader)."""
    ends = np.sort(laps.loc[laps["position"] == 1, "lap_end"].dropna().to_numpy())
    return np.searchsorted(ends, pd.to_datetime(times, utc=True).to_numpy()) + 1


def neutralisations(engine, sk: int, laps: pd.DataFrame) -> pd.DataFrame:
    """Fenêtres SC, VSC et drapeau rouge (code du moteur de stratégie) en tours du leader, sans les jaunes locaux."""
    rc = read_sql(engine, "SELECT * FROM race_control WHERE session_key = :sk ORDER BY msg_id", sk=sk)
    if rc.empty:
        return pd.DataFrame(columns=["start", "end", "status", "lap_from", "lap_to"])
    rc["date"] = _dt(rc["date"])
    w = neutralisation_windows(rc)
    w = w[w["status"].isin(["SC", "VSC", "RED"])].sort_values("start").reset_index(drop=True)
    w["start"], w["end"] = pd.to_datetime(w["start"], utc=True), pd.to_datetime(w["end"], utc=True)
    w["lap_from"] = leader_lap_at(laps, w["start"])
    w["lap_to"] = leader_lap_at(laps, w["end"])
    return w


def stints(engine, sk: int) -> pd.DataFrame:
    return read_sql(engine, """
        SELECT d.acronym AS driver, s.stint_number, s.compound, s.lap_start, s.lap_end, s.tyre_age_at_start
        FROM stints s JOIN drivers d ON d.session_key = s.session_key AND d.driver_number = s.driver_number
        WHERE s.session_key = :sk ORDER BY d.acronym, s.stint_number""", sk=sk)


def arrets(engine, sk: int) -> pd.DataFrame:
    """Changements de pneus, au dernier tour de l'ancien train : un passage dans la voie des stands n'en est pas un.

    Un relais qui commence en pneus inconnus ne compte pas (à Spa 2025, OpenF1 en invente un au tour 2). Un passage
    après lequel les pneus deviennent inconnus compte (arrêt absent des relais d'OpenF1, ou daté trop tard)."""
    return read_sql(engine, """
        SELECT d.acronym AS driver, a.lap_number FROM (
            SELECT s.session_key, s.driver_number, s.lap_start - 1 AS lap_number
            FROM stints s LEFT JOIN laps l ON l.session_key = s.session_key AND l.driver_number = s.driver_number
                                          AND l.lap_number = s.lap_start
            WHERE s.stint_number > 1 AND (l.compound IS NOT NULL OR l.lap_number IS NULL)
            UNION
            SELECT p.session_key, p.driver_number, p.lap_number
            FROM pit_stops p JOIN laps l ON l.session_key = p.session_key AND l.driver_number = p.driver_number
                                        AND l.lap_number = p.lap_number + 1
            WHERE l.compound IS NULL
        ) a JOIN drivers d ON d.session_key = a.session_key AND d.driver_number = a.driver_number
        WHERE a.session_key = :sk ORDER BY a.lap_number, d.acronym""", sk=sk)


def relais_affiches(stints: pd.DataFrame, laps: pd.DataFrame) -> pd.DataFrame:
    """Relais à dessiner : les tours dont les pneus sont inconnus forment des morceaux à part (UNKNOWN, sans âge)."""
    # Le dernier tour d'un abandon, inachevé, n'a pas de relais chez OpenF1 : ce n'est pas un pneu inconnu.
    dernier = laps["lap_number"] == laps.groupby("driver")["lap_number"].transform("max")
    laps = laps[~(dernier & laps["lap_time_s"].isna() & laps["compound"].isna())]
    s = stints.loc[stints.index.repeat(stints["lap_end"] - stints["lap_start"] + 1)]
    s = s.assign(lap_number=s["lap_start"] + s.groupby(["driver", "stint_number"]).cumcount())
    t = s.merge(laps[["driver", "lap_number", "compound"]].assign(couru=True), on=["driver", "lap_number"],
                how="outer", suffixes=("", "_tour")).sort_values(["driver", "lap_number"])
    t["compound"] = t["compound"].mask(t["couru"].notna() & t["compound_tour"].isna(), "UNKNOWN").fillna("UNKNOWN")
    t["age"] = (t["tyre_age_at_start"] + t["lap_number"] - t["lap_start"]).mask(t["compound"] == "UNKNOWN")
    cle = t["driver"] + t["stint_number"].mask(t["compound"] == "UNKNOWN").astype(str) + t["compound"]
    morceau = (cle != cle.shift()).cumsum()
    return t.groupby(morceau).agg(driver=("driver", "first"), stint_number=("stint_number", "first"),
                                  compound=("compound", "first"), lap_start=("lap_number", "min"),
                                  lap_end=("lap_number", "max"), tyre_age_at_start=("age", "first")).reset_index(drop=True)


def telemetry(engine, sk: int) -> pd.DataFrame:
    """Télémétrie du tour le plus rapide (drapeau vert) de chaque pilote."""
    return read_sql(engine, """
        SELECT d.acronym AS driver, t.lap_number, t.t_s, t.distance_m, t.speed_kmh, t.throttle_pct, t.brake_on,
               l.lap_time_s, l.compound, l.tyre_age
        FROM telemetry t
        JOIN drivers d ON d.session_key = t.session_key AND d.driver_number = t.driver_number
        JOIN laps l ON l.session_key = t.session_key AND l.driver_number = t.driver_number
                   AND l.lap_number = t.lap_number
        WHERE t.session_key = :sk ORDER BY d.acronym, t.sample_idx""", sk=sk)


def checks(engine, sk: int) -> pd.DataFrame:
    return read_sql(engine, "SELECT check_name, status, value, detail FROM etl_checks WHERE session_key = :sk",
                    sk=sk)


def results(engine, sk: int) -> pd.DataFrame:
    return read_sql(engine, """
        SELECT r.position, d.acronym AS driver, d.team, r.number_of_laps, r.status, r.points
        FROM results r JOIN drivers d ON d.session_key = r.session_key AND d.driver_number = r.driver_number
        WHERE r.session_key = :sk ORDER BY r.position IS NULL, r.position""", sk=sk)


def clean_laps(engine, sk: int) -> pd.DataFrame:
    """Tours propres corrigés du carburant (moteur de stratégie), avec la température de piste du tour."""
    clean = load_clean_laps(engine)
    clean = clean[clean["session_key"] == sk]
    cond = read_sql(engine, """
        SELECT d.acronym AS driver, c.lap_number, c.track_temp_c, c.air_temp_c, c.rain
        FROM lap_conditions c JOIN drivers d ON d.session_key = c.session_key AND d.driver_number = c.driver_number
        WHERE c.session_key = :sk""", sk=sk)
    return clean.reset_index().merge(cond, on=["driver", "lap_number"], how="left").set_index("index")


def pit_losses(engine, circuit: str) -> pd.DataFrame:
    """Perte de chaque arrêt sous drapeau vert (requête de Risque d'undercut F1, définition du moteur de stratégie)."""
    df = read_sql(engine, (P2_SQL_DIR / "queries" / "pit_losses.sql").read_text())
    return df[df["circuit"] == circuit]


def pit_loss_summary(engine, sk: int) -> pd.DataFrame:
    """Médiane par course (requête 04 du moteur de stratégie) ; engine ne contient que la course sk (ui.race_engine)."""
    return read_sql(engine, (P1_SQL_DIR / "queries" / "04_pit_loss.sql").read_text())
