"""Compare la baisse des temps au fil de la course entre deux saisons, circuit par circuit.

    python scripts/comparer_tendance_saisons.py [--avant 2025] [--apres 2026] [--sans "Las Vegas"] [--sortie DOSSIER]

La tendance par tour est celle du modèle B du moteur de stratégie, estimée sur les temps sans correction de
carburant : elle mélange l'allègement de la voiture et l'évolution de la piste. Multipliée par la distance, elle
donne la variation du temps au tour entre le départ et l'arrivée. Une voiture partie plus légère gagne moins.
Seuls comptent les circuits identifiables et sans aucun tour en pneus pluie les deux années : sur une piste qui
sèche, la tendance mesure le séchage. Les chiffres affichés, avec et sans Las Vegas, sont ceux que cite le README.
"""
import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from paddock.socle.config import ROOT, FuelModel, fuel_model
from paddock.socle.db import get_engine, read_sql
from paddock.strategie.degradation import fit_race, load_clean_laps
from paddock.tableau.analysis import identifiable

MOUILLEES = """
SELECT DISTINCT s.year, s.circuit FROM stints t JOIN sessions s USING (session_key)
WHERE t.compound IN ('INTERMEDIATE', 'WET')"""


def tendances(tours: pd.DataFrame, mouillees: set, avant: int, apres: int) -> pd.DataFrame:
    """Variation du temps au tour sur la course (s), par circuit commun aux deux saisons, et son écart."""
    lignes = []
    for (annee, circuit), course in tours[tours["year"].isin([avant, apres])].groupby(["year", "circuit"]):
        if (annee, circuit) in mouillees:
            continue
        try:
            with warnings.catch_warnings():   # le rang est vérifié juste après
                warnings.simplefilter("ignore")
                fit = fit_race(course, estimate_trend=True)
        except ValueError:   # pas assez de tours propres
            continue
        if identifiable(fit):
            lignes.append({"circuit": circuit, "annee": annee,
                           "variation_s": fit.result.params["lap_number"] * fit.total_laps})
    t = pd.DataFrame(lignes).pivot(index="circuit", columns="annee", values="variation_s").dropna()
    t["ecart_s"] = t[apres] - t[avant]
    return t.rename(columns={a: f"variation_{a}_s" for a in (avant, apres)}).rename_axis(columns=None).reset_index()


def moyenne(t: pd.DataFrame) -> tuple[float, float, float]:
    """Écart moyen et intervalle à 90 %, par bootstrap des circuits."""
    d = t["ecart_s"].to_numpy()
    lo, hi = np.percentile(np.random.default_rng(2025).choice(d, (20_000, len(d))).mean(axis=1), [5, 95])
    return d.mean(), lo, hi


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--avant", type=int, default=2025)
    p.add_argument("--apres", type=int, default=2026)
    p.add_argument("--sans", nargs="+", default=[], help="circuits à retirer du second calcul, affiché seulement")
    p.add_argument("--sortie", type=Path, default=ROOT / "docs" / "tendances")
    args = p.parse_args()
    engine = get_engine()
    mouillees = set(read_sql(engine, MOUILLEES).itertuples(index=False, name=None))
    t = tendances(load_clean_laps(engine, FuelModel(sec_per_kg=0.0)), mouillees, args.avant, args.apres)
    args.sortie.mkdir(parents=True, exist_ok=True)
    t.round(3).to_csv(args.sortie / f"tendance_{args.avant}_{args.apres}.csv", index=False)
    m, lo, hi = moyenne(t)
    a, b = fuel_model(args.avant), fuel_model(args.apres)
    print(t.round(2).to_string(index=False))
    print(f"\n{len(t)} circuits. En {args.apres}, les temps baissent en moyenne de {m:.2f} s de moins au fil de la "
          f"course (intervalle à 90 % de {lo:+.2f} à {hi:+.2f} s, bootstrap des circuits). "
          f"Carburant supposé : {a.start_kg - b.start_kg:.0f} kg de moins, soit {a.start_kg * a.sec_per_kg - b.start_kg * b.sec_per_kg:.2f} s.")
    if args.sans:
        m, lo, hi = moyenne(t[~t["circuit"].isin(args.sans)])
        print(f"Sans {', '.join(args.sans)} : {m:.2f} s (de {lo:+.2f} à {hi:+.2f} s).")


if __name__ == "__main__":
    main()
