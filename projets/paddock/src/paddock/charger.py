"""Charge des courses dans la base Paddock : python -m paddock charger --saison 2025 [--courses Monza Spa-Francorchamps]

Chaque course est ajoutée, ou remplacée si elle y est déjà ; les autres courses de la base ne bougent pas.
Sans --courses : toute la saison. Les réponses d'OpenF1 restent dans le cache data/raw/ : un rechargement est
donc rapide, et seul ce qui manque est téléchargé (environ 2 s par requête, limite d'OpenF1).
Avec --rafraichir, tout est retéléchargé pour récupérer les corrections d'OpenF1, et le cache est mis à jour.
"""
import argparse
import time
from contextlib import nullcontext

from paddock.socle import ingest, openf1
from paddock.socle.db import create_schema, get_engine
from paddock.tableau.etl import transform_and_load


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
