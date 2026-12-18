"""Audit de la chaîne de signaux du projet avec l'outil d'E08 (version durcie, TOUTES les dates).

Chaîne auditée : `e09_replication.poids`, celle qui a produit E09 (les 7 poids d'E04 et les 2 variantes B
d'E00), puis le rendement net de chaque variante (`appliquer` + `rendements`, 10 pb), soit tout le chemin
des prix au rendement du jour.

Données : marché SIMULÉ à deux régimes, du 1990-01-01 au 2010-04-23 (entraînement 1990–2007 comme le
projet, « test » simulé de 2008 à 2010, 604 dates). Aucune donnée réelle, aucune performance interprétée :
0 essai au journal, pas de protocole (règle : le protocole concerne les données de test).

Prédiction écrite le 18/12/2026, avant le lancement : seules les 2 variantes B (Viterbi du HMM, `predict()`
du JM) et leurs 2 rendements nets fuient. Les 7 poids honnêtes et leurs rendements ne fuient pas.

    python -m experiences.audit_signaux     # ~1 h 30, reprend là où il s'est arrêté
"""
import time
import warnings

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST
from experiences.e03_placebo import rendements
from experiences.e04_reference import appliquer
from experiences.e09_replication import poids
from outils.anticipation import verifier_anticipation

SORTIE = __import__("pathlib").Path(__file__).resolve().parents[1] / "resultats" / "audit"
FIN = "2010-04-30"
PAQUET = 20   # dates par appel de l'outil : progression et reprise


def marche_simule(graine: int = 1, n: int = 5300) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    etat, r = 0, []
    for _ in range(n):
        if rng.random() < 0.01:
            etat = 1 - etat
        r.append(rng.normal(0.0005, 0.008) if etat == 0 else rng.normal(-0.001, 0.025))
    ret = pd.Series(r, index=pd.bdate_range("1990-01-01", periods=n))
    return pd.DataFrame({"ret": ret, "close": 100 * (1 + ret).cumprod()})


def chaine(d: pd.DataFrame) -> pd.DataFrame:
    """Poids des 9 variantes, puis leur rendement net, sur la période de test."""
    w = poids(d, FIN)
    r = d["ret"].loc[DEBUT_TEST:]
    sortie = {f"poids · {k}": v for k, v in w.items()}
    sortie |= {f"rendement · {k}": pd.Series(rendements(appliquer(v, r), r.values, COUT)[0], index=r.index)
               for k, v in w.items()}
    return pd.DataFrame(sortie)


def main() -> None:
    warnings.filterwarnings("ignore")
    SORTIE.mkdir(parents=True, exist_ok=True)
    fichier = SORTIE / "audit_signaux.csv"
    d = marche_simule()
    dates = d.index[d.index >= DEBUT_TEST]
    paquets = [dates[i:i + PAQUET] for i in range(0, len(dates), PAQUET)]
    faits = pd.read_csv(fichier) if fichier.exists() else pd.DataFrame(columns=["debut"])
    lignes = faits.to_dict("records")
    deja = set(faits["debut"].astype(str))
    debut = time.time()
    a_faire = [p for p in paquets if str(p[0].date()) not in deja]
    for k, p in enumerate(a_faire, 1):
        t0 = time.time()
        r = verifier_anticipation(chaine, d, dates=p, max_dates=len(p))
        lignes.append({"debut": str(p[0].date()), "fin": str(p[-1].date()), "dates": len(p),
                       "dates_fautives": len(r.dates_fautives), "colonnes_fautives": " | ".join(sorted(r.colonnes_fautives)),
                       "modes": ",".join(sorted(set(r.modes))), "erreurs": len(r.erreurs),
                       "secondes": round(time.time() - t0, 1)})
        pd.DataFrame(lignes).to_csv(fichier, index=False)
        eta = (time.time() - debut) / k * (len(a_faire) - k)
        print(f"  paquet {k}/{len(a_faire)} ({p[0].date()}) : {len(r.dates_fautives)} date(s) fautive(s), "
              f"reste ~{eta / 60:.0f} min", flush=True)
    resumer(pd.DataFrame(lignes), chaine(d).columns)


def resumer(res: pd.DataFrame, toutes: pd.Index) -> None:
    fautives = set(" | ".join(res["colonnes_fautives"].fillna("").astype(str)).split(" | ")) - {""}
    attendues = {c for c in toutes if " · B · " in c}
    print(f"\n{int(res.dates.sum())} dates testées, {int(res.dates_fautives.sum())} fautives, "
          f"{int(res.erreurs.sum())} essais en erreur")
    print("Colonnes fautives :", sorted(fautives) or "aucune")
    print("Prédiction", "CONFIRMÉE" if fautives == attendues else f"FAUSSE (attendu {sorted(attendues)})")


if __name__ == "__main__":
    main()
