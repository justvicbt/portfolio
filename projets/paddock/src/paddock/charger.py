"""Charge des courses dans la base Paddock : python -m paddock charger --saison 2025 [--courses Monza Spa-Francorchamps]

Chaque course est ajoutée, ou remplacée si elle y est déjà ; les autres courses de la base ne bougent pas.
Sans --courses : toute la saison. Les réponses d'OpenF1 restent dans le cache data/raw/ : un rechargement est
donc rapide, et seul ce qui manque est téléchargé (environ 2 s par requête, limite d'OpenF1).
Avec --rafraichir, tout est retéléchargé pour récupérer les corrections d'OpenF1, et le cache est mis à jour.
Chaque course reçoit aussi le tracé du circuit (tour le plus rapide), même avec --sans-telemetrie : 2 requêtes.
"""
import argparse
import time
from contextlib import nullcontext

import pandas as pd
from sqlalchemy import text

from paddock.carte.tour import aligner, colonnes, iso, parse_date
from paddock.socle import ingest, openf1
from paddock.socle.db import create_schema, get_engine, read_sql
from paddock.tableau.etl import transform_and_load

POSITIONS_MIN = 0.8  # part de positions différentes ; Hongrie 2026 : 47 sur 293, la voiture reste figée dans les données
MARGE_S = 1.0  # demandée de chaque côté du tour, pour interpoler sans extrapoler (comme la carte de vitesse)


def charger_trace(engine, sk: int) -> dict:
    """Tracé du circuit (positions x, y et vitesse) le long du tour le plus rapide de la course : 2 requêtes."""
    tour = read_sql(engine, """
        SELECT driver_number, date_start, lap_time_s FROM laps
        WHERE session_key = :sk AND lap_time_s IS NOT NULL AND date_start IS NOT NULL
          AND (exclusion IS NULL OR exclusion IN ('traffic', 'age_unknown'))
        ORDER BY lap_time_s LIMIT 1""", sk=sk)
    if tour.empty:
        raise ValueError("aucun tour exploitable")
    num, t0, duree = int(tour["driver_number"].iloc[0]), parse_date(tour["date_start"].iloc[0]), float(tour["lap_time_s"].iloc[0])
    fenetre = {"session_key": sk, "driver_number": num, "date>": iso(t0 - MARGE_S), "date<": iso(t0 + duree + MARGE_S)}
    car = colonnes(openf1.get("car_data", **fenetre), t0, "speed", "throttle", "brake")
    loc = colonnes(openf1.get("location", **fenetre), t0, "x", "y")
    if len(car["t"]) < 10 or len(loc["t"]) < 10:
        raise ValueError("vitesse ou positions absentes dans OpenF1")
    t = aligner(car, loc, duree)
    if len(set(zip(t.x, t.y))) < POSITIONS_MIN * len(t.x):
        raise ValueError("positions figées dans OpenF1")
    trace = pd.DataFrame({"session_key": sk, "sample_idx": range(len(t.x)), "x": t.x, "y": t.y, "speed_kmh": t.vitesse})
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM circuit_trace WHERE session_key = :sk"), {"sk": sk})
        trace.to_sql("circuit_trace", conn, if_exists="append", index=False)
    return {"trace_points": len(trace)}


def reprendre_trace(engine, sk: int) -> int | None:
    """Tracé du même circuit dans la saison la plus proche ; renvoie cette saison, ou None s'il n'y en a pas."""
    with engine.begin() as conn:
        source = conn.execute(text("""
            SELECT s.session_key, s.year FROM sessions s JOIN sessions c ON c.circuit = s.circuit
            WHERE c.session_key = :sk AND s.session_key <> :sk AND EXISTS (
                SELECT 1 FROM circuit_trace t WHERE t.session_key = s.session_key AND t.repris_de IS NULL)
            ORDER BY ABS(s.year - c.year), s.year DESC LIMIT 1"""), {"sk": sk}).first()
        if source is None:
            return None
        conn.execute(text("""
            INSERT INTO circuit_trace (session_key, sample_idx, x, y, speed_kmh, repris_de)
            SELECT :sk, sample_idx, x, y, speed_kmh, :annee FROM circuit_trace WHERE session_key = :source"""),
                     {"sk": sk, "annee": source.year, "source": source.session_key})
    return source.year


def charger_course(engine, annee: int, circuit: str, telemetrie: bool = True) -> dict:
    """Course (socle) puis enrichissement (météo, classement, contrôles) ; sans enrichissement, la course reste."""
    rejets: list[dict] = []
    stats = ingest.ingest_race(engine, annee, circuit, telemetrie=telemetrie, rejets=rejets)
    sk = stats["session_key"]
    try:
        stats |= transform_and_load(engine, sk, openf1.get("weather", session_key=sk),
                                    openf1.get("session_result", session_key=sk))
    except Exception as exc:   # météo ou classement inexploitables : la course reste utilisable sans eux
        stats["enrichissement"] = f"impossible ({type(exc).__name__}: {str(exc).splitlines()[0]})"
    try:
        stats |= charger_trace(engine, sk)
    except Exception as exc:   # pas de positions : tracé d'une autre saison, sinon la course reste utilisable sans
        annee_source = reprendre_trace(engine, sk)
        stats["trace"] = (f"reprise de {annee_source}" if annee_source else "impossible") \
            + f" ({type(exc).__name__}: {str(exc).splitlines()[0]})"
    stats["relais_retires"] = len(rejets)
    return stats


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m paddock charger", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--saison", type=int, required=True)
    p.add_argument("--courses", nargs="+", metavar="CIRCUIT",
                   help="noms courts OpenF1 (circuit_short_name), ex. Monza Spa-Francorchamps ; défaut : toute la saison")
    p.add_argument("--sans-telemetrie", action="store_true",
                   help="ne télécharge pas la télémétrie (beaucoup plus rapide ; les vues de télémétrie restent vides)")
    p.add_argument("--rafraichir", action="store_true",
                   help="retélécharge tout au lieu de lire le cache, pour récupérer les corrections d'OpenF1 "
                        "(environ 2 s par requête)")
    args = p.parse_args(argv)

    engine = get_engine()
    create_schema(engine)
    with openf1.sans_cache() if args.rafraichir else nullcontext():
        circuits = args.courses or ingest.courses_saison(args.saison)
        n, debut, ignorees = len(circuits), time.monotonic(), []
        for k, circuit in enumerate(circuits, 1):
            print(f"[{k}/{n}] {circuit} {args.saison}...", flush=True)
            avant = len(openf1.modifiees)
            try:
                stats = charger_course(engine, args.saison, circuit, telemetrie=not args.sans_telemetrie)
                if args.rafraichir:
                    stats["reponses_modifiees"] = len(openf1.modifiees) - avant
                print("  " + ", ".join(f"{c}={v}" for c, v in stats.items()), flush=True)
            except Exception as exc:   # données incomplètes : on garde la trace et on continue
                ignorees.append(circuit)
                print(f"  ignorée : {type(exc).__name__}: {str(exc).splitlines()[0]}", flush=True)
            ecoule = time.monotonic() - debut
            if k < n:
                print(f"  {k}/{n} faites, {ecoule:.0f} s écoulées, reste environ {ecoule / k * (n - k):.0f} s", flush=True)
    print(f"Terminé en {time.monotonic() - debut:.0f} s : {n - len(ignorees)} course(s) chargée(s).")
    if args.rafraichir:
        print(f"Réponses d'OpenF1 modifiées depuis le dernier téléchargement : {len(openf1.modifiees)}",
              *openf1.modifiees, sep="\n  ")
    if ignorees:
        print("Courses ignorées :", ", ".join(ignorees))


if __name__ == "__main__":
    main()
