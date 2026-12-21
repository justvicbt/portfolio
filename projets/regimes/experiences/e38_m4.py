"""E38 — Une fuite publiée dans le corpus de l'outil : la constante d'échelle de Moreira et Muir (cas M4, NP-40, H75).
Protocole : docs/protocoles/E38_m4.md (lancement REFUSÉ tant que la ligne de statut porte « en attente de la
validation »). Données simulées (20 graines), puis entraînement du S&P 500 (1990–2007, descriptif). Aucune donnée de test.

M4 (Moreira et Muir 2017, relevé par Liu, Tang et Zhou 2019) : exposition du mois m = c* / RV(m − 1), RV = variance
réalisée des rendements quotidiens du mois précédent ; c* choisi pour que le portefeuille géré ait la même volatilité
que l'original SUR TOUT L'ÉCHANTILLON (fuite). Cas propre : même règle, c fixé avec les seules données passées.

    python -m experiences.e38_m4
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e08_harnais import marche_simule
from experiences.e09_replication import charger_marche
from outils.anticipation import gravite_par_metrique, verifier_anticipation, verifier_minimal
from outils.risque import cdar

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E38_m4.md"
N_GRAINES, N_JOURS, CHAUFFE = 20, 2520, 504
SEUIL_SHARPE, SEUIL_DD_PT, SEUIL_ALPHA = 0.05, 2.0, 0.005     # « nul » / « non nul », fixés dans le protocole


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def rv_mensuelle(ret: pd.Series) -> pd.Series:
    """Variance réalisée de chaque mois, appliquée au mois suivant (index : jours)."""
    m = ret.index.to_period("M")
    rv = ret.groupby(m).var()
    rv.index = rv.index + 1
    return pd.Series(rv.reindex(m).to_numpy(), index=ret.index)


def m4_fuyant(d: pd.DataFrame) -> pd.Series:
    """c* calé sur tout l'échantillon : même volatilité que l'original (fuite)."""
    w = 1 / rv_mensuelle(d["ret"])
    geree = (w * d["ret"]).dropna()
    return w * d["ret"].loc[geree.index].std() / geree.std()


def m4_propre(d: pd.DataFrame) -> pd.Series:
    """Même règle, c recalé au début de chaque mois sur le passé seulement (fenêtre qui s'agrandit), puis gardé
    tout le mois : exposition constante dans le mois, comme la version de Moreira et Muir."""
    w = 1 / rv_mensuelle(d["ret"])
    geree = w * d["ret"]
    c_jour = (d["ret"].expanding(60).std() / geree.expanding(60).std()).shift(1)
    mois = d.index.to_period("M")
    c_mois = c_jour.groupby(mois).transform("first")
    return w * c_mois


def sharpe(x, _):
    return float(x.mean() / x.std() * np.sqrt(252))


def drawdown_max_pt(x, _):
    v = np.cumprod(1 + x.to_numpy())
    return float(100 * (v / np.maximum.accumulate(v) - 1).min())


def cdar_pt(x, _):
    return float(100 * cdar(x.to_numpy(), 0.95))


def alpha_annuel(x, r):
    y, z = x.to_numpy(), r.loc[x.index].to_numpy()
    b = np.cov(y, z)[0, 1] / np.var(z, ddof=1)
    return float(252 * (y.mean() - b * z.mean()))


METRIQUES = {"Sharpe": sharpe, "drawdown maximal (pt)": drawdown_max_pt, "CDaR 95 % (pt)": cdar_pt, "alpha annuel": alpha_annuel}


def debuts_de_mois(index: pd.DatetimeIndex, apres: int) -> pd.DatetimeIndex:
    idx = index[apres:]
    return idx[idx.to_period("M") != pd.Index(idx.to_period("M")).to_series().shift(1).to_numpy()]


def decider(t: pd.DataFrame) -> str:
    m4 = t[t.cas == "M4"]
    vu, fausses = int(m4.fuite_vue.sum()), int(t[t.cas == "propre"].fuite_vue.sum())
    nul = (m4["Sharpe_ecart"].abs() < SEUIL_SHARPE).mean()
    dd = (m4["drawdown maximal (pt)_ecart"].abs() > SEUIL_DD_PT).mean()
    al = (m4["alpha annuel_ecart"].abs() > SEUIL_ALPHA).mean()
    ok = vu == len(m4) and fausses == 0 and min(nul, dd, al) >= 0.9
    return (f"H75 {'démontrée' if ok else 'non démontrée'} : M4 vue {vu}/{len(m4)}, fausses alertes {fausses}/"
            f"{len(t[t.cas == 'propre'])} ; Sharpe « nul » dans {nul:.0%} des graines, drawdown « non nul » dans "
            f"{dd:.0%}, alpha « non nul » dans {al:.0%}")


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E38 non validé : lancement refusé (voir docs/protocoles/E38_m4.md).")
    lignes = []
    for g in range(N_GRAINES):
        d = marche_simule(g, n=N_JOURS)[["ret", "close"]]
        dates = debuts_de_mois(d.index, CHAUFFE)
        for cas, calc in (("M4", m4_fuyant), ("propre", m4_propre)):
            dur = verifier_anticipation(calc, d, chauffe=CHAUFFE, max_dates=60, graine=g, arret_premiere_fuite=True)
            mini = verifier_minimal(calc, d, chauffe=CHAUFFE, graine=g, arret_premiere_fuite=True)
            grav = gravite_par_metrique(calc, d, dates, METRIQUES)
            lignes.append({"graine": g, "cas": cas, "fuite_vue": dur.fuite, "fuite_vue_minimale": mini.fuite,
                           **{f"{k}_ecart": v[2] for k, v in grav.items()}})
        print(f"  graine {g + 1}/{N_GRAINES}", flush=True)
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e38_corpus.csv", index=False)
    print(t.groupby("cas").agg(["mean", "min", "max"]).round(4).T.to_string())
    ret = charger_marche("SPX")["ret"].loc[:FIN_TRAIN].loc[DEBUT_TRAIN:]
    d = pd.DataFrame({"ret": ret, "close": (1 + ret).cumprod()})
    grav = gravite_par_metrique(m4_fuyant, d, debuts_de_mois(d.index, CHAUFFE), METRIQUES)
    print("S&P 500 1990–2007 (descriptif), complet / temps réel / écart :",
          {k: tuple(round(x, 4) for x in v) for k, v in grav.items()})
    pd.DataFrame({k: v for k, v in grav.items()}, index=["complet", "temps_reel", "ecart"]).to_csv(SORTIE / "e38_spx_entrainement.csv")
    print(decider(t))


if __name__ == "__main__":
    main()
