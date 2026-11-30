"""Ingestion de la saison avec le socle commun, sans télémétrie (cache partagé data/raw/)."""
from paddock.socle import ingest as p1_ingest
from paddock.socle import openf1
from paddock.socle.db import create_schema

from .config import SEASON, get_engine


def season_circuits(year: int = SEASON) -> list[str]:
    races = openf1.get("sessions", year=year, session_name="Race")
    return [r["circuit_short_name"] for r in sorted(races, key=lambda r: r["date_start"])]


def main() -> None:
    engine = get_engine()
    create_schema(engine)   # schéma commun (la table telemetry reste vide)
    skipped = []
    circuits = season_circuits()
    print(f"{len(circuits)} courses en {SEASON}", flush=True)
    for circuit in circuits:
        print(f"Chargement {circuit}...", flush=True)
        dropped: list[dict] = []
        try:
            stats = p1_ingest.ingest_race(engine, SEASON, circuit, telemetrie=False, rejets=dropped)
            print("  " + ", ".join(f"{k}={v}" for k, v in stats.items()), flush=True)
        except Exception as exc:   # données incomplètes : on garde la trace et on continue
            skipped.append(circuit)
            print(f"  ignorée : {type(exc).__name__}: {str(exc).splitlines()[0]}", flush=True)
        if dropped:
            print(f"  {len(dropped)} relais incohérents retirés", flush=True)
    if skipped:
        print("Courses ignorées :", ", ".join(skipped))
