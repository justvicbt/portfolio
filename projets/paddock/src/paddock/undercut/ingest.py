"""Ingestion de la saison avec le code du moteur de stratégie : cache dans data/raw/, sans télémétrie."""
from contextlib import contextmanager

from paddock.strategie import ingest as p1_ingest
from paddock.strategie import openf1
from paddock.strategie.db import create_schema

from .config import RAW_DIR, SEASON, get_engine

dropped_stints: list[dict] = []


# Quelques relais finissent avant de commencer (Melbourne, Monaco) : le schéma rejetterait toute la course.
def valid_stint(stint: dict) -> bool:
    start, end = stint.get("lap_start"), stint.get("lap_end")
    return start is None or end is None or end >= start


@contextmanager
def project2_openf1():
    """Cache dans ce projet, pas de télémétrie, relais incohérents retirés."""
    original_get, original_dir = openf1.get, openf1.RAW_DIR

    def patched_get(endpoint, **params):
        if endpoint == "car_data":
            return []
        data = original_get(endpoint, **params)
        if endpoint == "stints":
            dropped_stints.extend(s for s in data if not valid_stint(s))
            data = [s for s in data if valid_stint(s)]
        return data

    openf1.RAW_DIR, openf1.get = RAW_DIR, patched_get
    try:
        yield
    finally:
        openf1.RAW_DIR, openf1.get = original_dir, original_get


def season_circuits(year: int = SEASON) -> list[str]:
    races = openf1.get("sessions", year=year, session_name="Race")
    return [r["circuit_short_name"] for r in sorted(races, key=lambda r: r["date_start"])]


def main() -> None:
    engine = get_engine()
    create_schema(engine)   # schéma du moteur de stratégie (la table telemetry reste vide)
    skipped = []
    with project2_openf1():
        circuits = season_circuits()
        print(f"{len(circuits)} courses en {SEASON}", flush=True)
        for circuit in circuits:
            print(f"Chargement {circuit}...", flush=True)
            n_dropped = len(dropped_stints)
            try:
                stats = p1_ingest.ingest_race(engine, SEASON, circuit)
                print("  " + ", ".join(f"{k}={v}" for k, v in stats.items()), flush=True)
            except Exception as exc:   # données incomplètes : on garde la trace et on continue
                skipped.append(circuit)
                print(f"  ignorée : {type(exc).__name__}: {str(exc).splitlines()[0]}", flush=True)
            if len(dropped_stints) > n_dropped:
                print(f"  {len(dropped_stints) - n_dropped} relais incohérents retirés", flush=True)
    if skipped:
        print("Courses ignorées :", ", ".join(skipped))
