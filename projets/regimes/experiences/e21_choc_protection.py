"""E21 — La protection du ciblage croît-elle avec le choc de volatilité, au-delà d'un nul GARCH ? (génératif)
NP-26, NP-41 ; H57 v2 et H57 v3. Protocole : docs/protocoles/E21_choc_protection.md (lancement REFUSÉ tant que la
ligne de statut porte « en attente de la validation »).

Épisodes : marchés baissiers datés par Pagan et Sossounov (outils/datation.py) sur les prix mensuels.
Par épisode (fenêtre quotidienne du dernier jour du mois du pic au dernier jour du mois du creux) :
  - choc = volatilité EWM (span 20) maximale dans la fenêtre / volatilité EWM au pic ;
  - part évitée = 1 − perte du ciblage (net de 10 pb, position à t + 2) / perte du buy & hold sur la fenêtre.
Statistique : Spearman(choc, part évitée) sur les épisodes des 8 marchés.
Nuls : GARCH(1,1) et GJR-GARCH(1,1) ajustés sur l'entraînement 1990–2007 de chaque marché (maximum de
vraisemblance gaussien), simulés par rééchantillonnage de leurs résidus standardisés, passés par la MÊME datation et
la même stratégie ; 1 000 histoires par nul.

    python -m experiences.e21_choc_protection puissance   # entraînement 1990–2007 seulement
    python -m experiences.e21_choc_protection             # lancement (après validation)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.stats import spearmanr

from experiences.e00_anticipation import COUT, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL, cible_entrainement
from experiences.e12_placebo_vol import MARCHES, donnees_marche
from outils.datation import baisses, dater, prix_mensuels

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E21_choc_protection.md"
N_SIMULATIONS, GRAINE, DEBUT = 1000, 20261223, "1990-01-01"


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


# ---------- GARCH et GJR ----------

def variances(r: np.ndarray, mu: float, omega: float, alpha: float, gamma: float, beta: float) -> np.ndarray:
    """σ²_t = ω + (α + γ·1[e_{t−1} < 0]) e²_{t−1} + β σ²_{t−1}, σ²_0 = variance empirique. L'indicateur ne dépend
    que des données : la récurrence est un filtre linéaire (lfilter), sans boucle Python."""
    e = r - mu
    s2 = np.empty(len(r))
    s2[0] = e.var()
    x = omega + (alpha + gamma * (e[:-1] < 0)) * e[:-1] ** 2
    s2[1:] = lfilter([1.0], [1.0, -beta], x, zi=[beta * s2[0]])[0]
    return s2


def ajuster(r: np.ndarray, gjr: bool) -> dict:
    """Maximum de vraisemblance gaussien ; GARCH symétrique si gjr=False (gamma = 0)."""
    def nll(p):
        mu, lw, a, b = p[0], p[1], p[2], p[3]
        g = p[4] if gjr else 0.0
        if a + b + g / 2 >= 0.999:
            return 1e10
        s2 = variances(r, mu, np.exp(lw), a, g, b)
        return 0.5 * np.sum(np.log(s2) + (r - mu) ** 2 / s2)
    bornes = [(None, None), (None, None), (1e-6, 0.5), (0.3, 0.999)] + ([(0.0, 0.5)] if gjr else [])
    departs = [(0.08, 0.88), (0.05, 0.92), (0.03, 0.95), (0.12, 0.80)]   # plusieurs départs : L-BFGS-B s'arrête parfois tôt
    essais = []
    for a0, b0 in departs:
        lw0 = np.log(r.var() * max(1e-3, 1 - a0 - b0 - (0.025 if gjr else 0)))
        x0 = [r.mean(), lw0, a0, b0] + ([0.05] if gjr else [])
        essais.append(minimize(nll, x0, method="L-BFGS-B", bounds=bornes))
    p = min(essais, key=lambda s: s.fun).x
    par = {"mu": p[0], "omega": float(np.exp(p[1])), "alpha": p[2], "beta": p[3], "gamma": p[4] if gjr else 0.0}
    s2 = variances(r, par["mu"], par["omega"], par["alpha"], par["gamma"], par["beta"])
    par["residus"] = (r - par["mu"]) / np.sqrt(s2)
    return par


def simuler(par: dict, T: int, n: int, rng, z: np.ndarray | None = None) -> np.ndarray:
    """(n, T) rendements simulés ; innovations `z` données (tirage commun à plusieurs marchés) ou tirées dans les
    résidus standardisés de l'ajustement."""
    z = rng.choice(par["residus"], size=(n, T)) if z is None else z
    r = np.empty((n, T))
    s2 = np.full(n, par["omega"] / max(1e-12, 1 - par["alpha"] - par["beta"] - par["gamma"] / 2))
    e_prec = np.zeros(n)
    for t in range(T):
        s2 = par["omega"] + (par["alpha"] + par["gamma"] * (e_prec < 0)) * e_prec ** 2 + par["beta"] * s2 if t else s2
        e_prec = np.sqrt(s2) * z[:, t]
        r[:, t] = par["mu"] + e_prec
    return r


# ---------- Épisodes ----------

def episodes(ret: pd.Series, cible: float) -> pd.DataFrame:
    """Choc et part évitée de chaque marché baissier daté (Pagan-Sossounov) sur la série `ret`."""
    vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    pos = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0)
    net = pos * ret - pos.diff().abs().fillna(pos.abs()) * COUT
    prix = (1 + ret).cumprod()
    lignes = []
    for pic, creux in baisses(dater(prix_mensuels(prix))):
        f = (ret.index > pic) & (ret.index <= creux)
        if f.sum() < 5:
            continue
        perte_bh = float(np.prod(1 + ret[f]) - 1)
        perte_vol = float(np.prod(1 + net[f]) - 1)
        lignes.append({"pic": pic, "creux": creux, "jours": int(f.sum()),
                       "choc": float(vol[f].max() / vol.loc[:pic].iloc[-1]),
                       "perte_bh": perte_bh, "perte_vol": perte_vol, "part_evitee": 1 - perte_vol / perte_bh})
    return pd.DataFrame(lignes)


def spearman(ep: pd.DataFrame) -> float:
    return float(spearmanr(ep["choc"], ep["part_evitee"]).statistic) if len(ep) >= 3 else float("nan")


def clusters(ep: pd.DataFrame, jours: int = 90) -> np.ndarray:
    """Épisodes dont les creux sont à moins de `jours` jours (marchés différents) : même grappe (chaînage)."""
    ordre = ep["creux"].sort_values()
    g, num, prec = np.empty(len(ep), dtype=int), 0, None
    for i, d in ordre.items():
        if prec is not None and (d - prec).days > jours:
            num += 1
        g[ep.index.get_loc(i)] = num
        prec = d
    return g


def ic_grappes(ep: pd.DataFrame, n: int = 2000, graine: int = GRAINE) -> tuple[float, float]:
    g = clusters(ep)
    ids = np.unique(g)
    rng = np.random.default_rng(graine)
    vals = []
    for _ in range(n):
        tir = rng.choice(ids, size=len(ids))
        sel = np.concatenate([np.flatnonzero(g == k) for k in tir])
        vals.append(spearman(ep.iloc[sel]))
    return float(np.nanquantile(vals, 0.025)), float(np.nanquantile(vals, 0.975))


# ---------- Expérience ----------

def donnees(fin: str) -> dict[str, tuple[pd.Series, float]]:
    out = {}
    for m in MARCHES:
        prix, fin_m = donnees_marche(m)
        ret = prix["ret"].loc[:min(pd.Timestamp(fin), pd.Timestamp(fin_m))].loc[DEBUT:].dropna()
        out[m] = (ret, cible_entrainement(prix["ret"].loc[:FIN_TRAIN]))
    return out


def mondes(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex | None = None, reduire: bool = False) -> dict:
    """{marché: (rendements simulés (n, T), calendrier, cible)}. Les innovations des marchés sont tirées aux MÊMES
    dates de l'entraînement (résidus alignés sur leurs jours communs) : les chocs communs, donc les grappes
    d'épisodes, sont conservés. `index` : calendrier simulé commun (par défaut, celui de chaque marché). `reduire` : résidus
    ramenés à une moyenne nulle et une variance de 1 sur les jours communs, utile si ces jours sont une sous-période (E49)."""
    rng = np.random.default_rng(graine + int(gjr))
    pars = {m: ajuster(r.loc[:FIN_TRAIN].to_numpy(), gjr) for m, (r, _) in series.items()}
    residus = pd.concat({m: pd.Series(pars[m]["residus"], index=r.loc[:FIN_TRAIN].index)
                         for m, (r, _) in series.items()}, axis=1, sort=True).dropna()
    residus = (residus - residus.mean()) / residus.std() if reduire else residus
    sims = {}
    longueur = {m: len(index) if index is not None else len(r) for m, (r, _) in series.items()}
    tirage = rng.integers(0, len(residus), size=(n, max(longueur.values())))
    for m, (ret, cible) in series.items():
        z = residus[m].to_numpy()[tirage[:, :longueur[m]]]
        sims[m] = (simuler(pars[m], longueur[m], n, rng, z), index if index is not None else ret.index, cible)
    return sims


def nul(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex | None = None) -> np.ndarray:
    """Spearman des n histoires simulées (tous les marchés réunis par histoire)."""
    sims, out, t0 = mondes(series, gjr, n, graine, index), np.empty(n), time.time()
    for k in range(n):
        ep = pd.concat([episodes(pd.Series(s[k], index=idx), c) for s, idx, c in sims.values()], ignore_index=True)
        out[k] = spearman(ep)
        if (k + 1) % 100 == 0:
            print(f"  nul {'GJR' if gjr else 'GARCH'} : {k + 1}/{n} ({time.time() - t0:.0f} s, "
                  f"reste ~{(time.time() - t0) / (k + 1) * (n - k - 1):.0f} s)", flush=True)
    return out


def verdicts(rho: float, q_garch: float, q_gjr: float) -> tuple[str, str]:
    v2 = "H57 v2 démontrée" if rho > q_garch else "H57 v2 non démontrée"
    if rho <= q_garch:
        v3 = "H57 v3 sans objet (le nul GARCH suffit)"
    elif rho <= q_gjr:
        v3 = "H57 v3 démontrée : le nul GJR (effet de levier) suffit"
    else:
        v3 = "H57 v3 contredite : la relation dépasse aussi le nul GJR"
    return v2, v3


def main() -> None:
    puissance = len(sys.argv) > 1 and sys.argv[1] == "puissance"
    if not puissance and not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E21 non validé : lancement refusé (voir docs/protocoles/E21_choc_protection.md).")
    fin = FIN_TRAIN if puissance else "2026-12-16"
    series = donnees(fin)
    n = 200 if puissance else N_SIMULATIONS
    ng, nj = nul(series, False, n, GRAINE), nul(series, True, n, GRAINE)
    q_g, q_j = float(np.quantile(ng, 0.95)), float(np.quantile(nj, 0.95))
    if puissance:
        ep = pd.concat([episodes(r, c).assign(marche=m) for m, (r, c) in series.items()], ignore_index=True)
        print(f"ENTRAÎNEMENT : {len(ep)} épisodes, {len(np.unique(clusters(ep)))} grappes ; nul GARCH : moyenne "
              f"{ng.mean():.3f}, écart-type {ng.std():.3f}, 95e centile {q_g:.3f} ; nul GJR : moyenne {nj.mean():.3f}, "
              f"écart-type {nj.std():.3f}, 95e centile {q_j:.3f}")
        return
    ep = pd.concat([episodes(r, c).assign(marche=m) for m, (r, c) in series.items()], ignore_index=True)
    rho = spearman(ep)
    lo, hi = ic_grappes(ep)
    v2, v3 = verdicts(rho, q_g, q_j)
    ep.to_csv(SORTIE / "e21_episodes.csv", index=False)
    pd.DataFrame({"nul_garch": ng, "nul_gjr": nj}).to_csv(SORTIE / "e21_nuls.csv", index=False)
    pd.DataFrame([{"episodes": len(ep), "grappes": len(np.unique(clusters(ep))), "spearman": rho, "ic_bas": lo,
                   "ic_haut": hi, "q95_garch": q_g, "q95_gjr": q_j, "verdict_v2": v2, "verdict_v3": v3}]).to_csv(
        SORTIE / "e21_verdict.csv", index=False)
    print(f"{len(ep)} épisodes : Spearman {rho:.3f}, IC grappes [{lo:.3f} ; {hi:.3f}] ; 95e centile GARCH {q_g:.3f}, "
          f"GJR {q_j:.3f}\n{v2}\n{v3}")


if __name__ == "__main__":
    main()
