"""Compare le nettoyage des tours du socle et celui de l'usure des pneus, sur toutes les courses de la base.

    python scripts/comparer_nettoyages.py [DOSSIER]     (défaut : docs/nettoyages)

Lit la base Paddock et le cache OpenF1 (aucune requête si les courses ont été chargées). Écrit :
- accord.csv : par course, tours gardés par chaque nettoyage, par les deux, par un seul ;
- desaccords.csv : motif du socle croisé avec le motif de pneus, par course ;
- pentes.csv : pente de dégradation par course et gomme, même modèle (modèle A du moteur de stratégie)
  sur les tours gardés par chaque nettoyage ; seule la sélection des tours change.
Le résumé affiché est celui que cite le README de Paddock.
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from paddock.pneus.config import Seuils
from paddock.pneus.donnees import ENDPOINTS, preparer, tours_de_base
from paddock.socle import openf1
from paddock.socle.cleaning import fuel_corrected
from paddock.socle.config import DRY_COMPOUNDS, ROOT, fuel_model
from paddock.socle.db import get_engine, read_sql
from paddock.strategie.degradation import fit_race, summarize

ALL_LAPS = """
SELECT s.circuit, s.year, s.total_laps, d.acronym AS driver, l.driver_number, l.lap_number,
       l.stint_number, l.compound, l.tyre_age, l.lap_time_s, l.is_clean, l.exclusion
FROM laps l JOIN sessions s USING (session_key)
JOIN drivers d ON d.session_key = l.session_key AND d.driver_number = l.driver_number
WHERE s.session_key = :sk"""


def motifs_pneus(sk: int) -> pd.DataFrame:
    """Motif de retrait de pneus par tour ; vide = gardé pour sa régression de référence (air libre)."""
    brut = {"session": {"session_key": sk}} | {ep: openf1.get(ep, session_key=sk) for ep in ENDPOINTS}
    df = preparer(brut, tours_de_base(brut), Seuils())
    df["motif_pneus"] = df["retrait"].where(df["retrait"] != "", np.where(df["trafic"], "trafic", ""))
    return df[["numero", "tour", "motif_pneus"]].rename(columns={"numero": "driver_number", "tour": "lap_number"})


def pentes(laps: pd.DataFrame, garde: pd.Series, selection: str) -> pd.DataFrame:
    race = laps[garde & laps["compound"].isin(DRY_COMPOUNDS)].copy()
    race["fuel_corr_s"] = fuel_corrected(race["lap_time_s"], race["lap_number"], race["total_laps"],
                                         fuel_model(int(race["year"].iloc[0])))
    race["stint_id"] = race["driver"] + "-" + race["stint_number"].astype(str)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out = summarize(fit_race(race), race)
    except ValueError as exc:   # pas assez de tours propres pour aucune gomme
        return pd.DataFrame([{"selection": selection, "erreur": str(exc)}])
    return out.assign(selection=selection)


def resume(accord: pd.DataFrame, p: pd.DataFrame) -> None:
    t = accord.sum(numeric_only=True)
    print(f"\n{len(accord)} courses, {int(t.tours)} tours. Gardés : socle {int(t.socle)} ({t.socle / t.tours:.0%}), "
          f"pneus {int(t.pneus)} ({t.pneus / t.tours:.0%}), les deux {int(t.les_deux)}, "
          f"socle seul {int(t.socle_seul)}, pneus seul {int(t.pneus_seul)} ; "
          f"accord {t.les_deux / (t.les_deux + t.socle_seul + t.pneus_seul):.0%}")
    p = p[p["slope_s_per_lap"].notna()]
    w = p.pivot_table(index=["year", "circuit", "compound"], columns="selection",
                      values=["slope_s_per_lap", "slope_ci_low", "slope_ci_high"]).dropna()
    s, q = w["slope_s_per_lap"]["socle"], w["slope_s_per_lap"]["pneus"]
    se = (w["slope_ci_high"]["socle"] - w["slope_ci_low"]["socle"]) / (2 * 1.96)
    d = q - s
    print(f"{len(w)} pentes estimées des deux côtés. Écart pneus - socle : médiane absolue {d.abs().median():.4f} s/tour "
          f"(erreur standard médiane {se.median():.4f}) ; plus d'une erreur standard : {(d.abs() > se).sum()}, "
          f"plus de deux : {(d.abs() > 2 * se).sum()}")
    print("Écarts de plus de deux erreurs standard :")
    print(pd.DataFrame({"socle": s, "pneus": q, "ecart": d})[d.abs() > 2 * se].round(3).to_string())


def main(sortie: Path) -> None:
    sortie.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    sessions = read_sql(engine, "SELECT session_key, year, circuit FROM sessions ORDER BY year, date_start")
    accord, croises, rows = [], [], []
    t0, n = time.time(), len(sessions)
    for k, s in enumerate(sessions.itertuples(), 1):
        laps = read_sql(engine, ALL_LAPS, sk=s.session_key)
        m = laps.merge(motifs_pneus(s.session_key), on=["driver_number", "lap_number"], how="left")
        m["motif_pneus"] = m["motif_pneus"].fillna("absent de pneus")
        socle, pn = m["is_clean"] == 1, m["motif_pneus"] == ""
        accord.append({"year": s.year, "circuit": s.circuit, "tours": len(m), "socle": int(socle.sum()),
                       "pneus": int(pn.sum()), "les_deux": int((socle & pn).sum()),
                       "socle_seul": int((socle & ~pn).sum()), "pneus_seul": int((~socle & pn).sum())})
        croises.append(m.assign(exclusion=m["exclusion"].fillna("gardé"),
                                motif_pneus=m["motif_pneus"].replace("", "gardé"))
                       .groupby(["exclusion", "motif_pneus"]).size().rename("tours").reset_index()
                       .assign(year=s.year, circuit=s.circuit))
        for sel, garde in (("socle", socle), ("pneus", pn)):
            rows.append(pentes(m, garde, sel).assign(year=s.year, circuit=s.circuit))
        el = time.time() - t0
        print(f"[{k}/{n}] {s.circuit} {s.year} ({el:.0f} s, reste environ {el / k * (n - k):.0f} s)", flush=True)
    accord, p = pd.DataFrame(accord), pd.concat(rows)
    accord.to_csv(sortie / "accord.csv", index=False)
    pd.concat(croises).to_csv(sortie / "desaccords.csv", index=False)
    p.round(4).to_csv(sortie / "pentes.csv", index=False)
    resume(accord, p)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "nettoyages")
