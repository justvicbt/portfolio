"""DEC-01 — Vérification de la loi de protection SUR DONNÉES SIMULÉES SEULEMENT, avant de la figer (FAI-34).

Aucun épisode observé n'est lu. Trois contrôles :
  1. exactitude : épisodes artificiels à saut de volatilité σ0 → σ1 ; la stratégie du projet (EWM pandas, position à
     t + 2, coûts de 10 pb) doit retrouver la formule en moyenne ;
  2. forme : S en fonction de la durée T et du choc σ1/σ0 ;
  3. pouvoir explicatif dans un monde réaliste : épisodes datés (Pagan-Sossounov) dans des histoires simulées par les
     nuls GARCH et GJR d'E21 (paramètres d'entraînement, calendrier synthétique) ; R² de la formule et R² hors
     échantillon face à une constante fixée sur la moitié « entraînement » des épisodes simulés.

    python -m experiences.dec01_simulation
"""
import time

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import COUT, FIN_TRAIN
from experiences.e04_reference import FENETRE_VOL
from outils.protection import TAU, part_evitee_predite
from veille.config import RACINE

RAPPORT = RACINE / "resultats" / "dec01_formule.md"
GRAINE = 20261224


def strategie(ret: pd.Series, cible: float) -> pd.Series:
    """Rendements nets du ciblage du projet (comme E12 et E21)."""
    vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    pos = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0)
    return pos * ret - pos.diff().abs().fillna(pos.abs()) * COUT


def episode_artificiel(sigma0, sigma1, T, perte, rng, avant=400):
    """`avant` jours à σ0 sans dérive, puis T jours à σ1 avec une dérive qui fait perdre `perte` en moyenne."""
    mu = np.log(1 + perte) / T
    r = np.r_[rng.normal(0, sigma0 / np.sqrt(252), avant), mu + rng.normal(0, sigma1 / np.sqrt(252), T)]
    return pd.Series(np.expm1(r), index=pd.bdate_range("2000-01-03", periods=len(r))), avant


def part_realisee(ret, net, debut, T):
    f = slice(debut, debut + T)
    return 1 - (np.prod(1 + net.iloc[f]) - 1) / (np.prod(1 + ret.iloc[f]) - 1)


def controle_exactitude(n=300):
    rng = np.random.default_rng(GRAINE)
    lignes = []
    for s0, s1, T, perte in [(0.12, 0.12, 120, -0.2), (0.12, 0.40, 40, -0.3), (0.12, 0.40, 200, -0.4),
                             (0.20, 0.60, 15, -0.25), (0.10, 0.25, 300, -0.35)]:
        reals = []
        for _ in range(n):
            ret, debut = episode_artificiel(s0, s1, T, perte, rng)
            reals.append(part_realisee(ret, strategie(ret, 0.15), debut, T))
        lignes.append({"sigma0": s0, "sigma1": s1, "T": T, "perte": perte, "formule": part_evitee_predite(s0, s1, T, 0.15),
                       "formule_composee": part_evitee_predite(s0, s1, T, 0.15, perte),
                       "realisee_mediane": float(np.median(reals)), "realisee_moyenne": float(np.mean(reals))})
    return pd.DataFrame(lignes)


def forme():
    T = [5, 10, 20, 40, 80, 160, 320]
    return pd.DataFrame({f"σ1/σ0 = {c}": [part_evitee_predite(0.15, 0.15 * c, t, 0.15) for t in T] for c in (1, 1.5, 2, 3, 5)},
                        index=pd.Index(T, name="T (jours)"))


def monde_simule(gjr: bool, n: int = 100) -> pd.DataFrame:
    """Épisodes datés dans des histoires simulées (nul d'E21) : part réalisée et prédite."""
    series = e21.donnees(FIN_TRAIN)
    rng = np.random.default_rng(GRAINE + int(gjr))
    idx = pd.bdate_range("1990-01-02", "2026-12-16")
    pars = {m: e21.ajuster(r.to_numpy(), gjr) for m, (r, _) in series.items()}
    residus = pd.concat({m: pd.Series(pars[m]["residus"], index=r.index) for m, (r, _) in series.items()},
                        axis=1, sort=True).dropna()
    tirage = rng.integers(0, len(residus), size=(n, len(idx)))
    lignes, t0 = [], time.time()
    sims = {m: e21.simuler(pars[m], len(idx), n, rng, residus[m].to_numpy()[tirage]) for m in series}
    for k in range(n):
        for m, (_, cible) in series.items():
            ret = pd.Series(sims[m][k], index=idx)
            vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
            for _, e in e21.episodes(ret, cible).iterrows():
                f = (ret.index > e.pic) & (ret.index <= e.creux)
                s0, s1 = float(vol.loc[:e.pic].iloc[-1]), float(np.sqrt(252 * np.mean(ret[f] ** 2)))
                lignes.append({"histoire": k, "marche": m, "pic": e.pic, "creux": e.creux, "perte_bh": e.perte_bh,
                               "T": int(f.sum()), "sigma0": s0, "sigma1": s1,
                               "realisee": e.part_evitee, "predite_lineaire": part_evitee_predite(s0, s1, int(f.sum()), cible),
                               "predite": part_evitee_predite(s0, s1, int(f.sum()), cible, e.perte_bh)})
        if (k + 1) % 25 == 0:
            print(f"  {'GJR' if gjr else 'GARCH'} : {k + 1}/{n} histoires ({time.time() - t0:.0f} s, reste ~"
                  f"{(time.time() - t0) / (k + 1) * (n - k - 1):.0f} s)", flush=True)
    return pd.DataFrame(lignes)


def r2_hors_echantillon(d: pd.DataFrame, col: str = "predite") -> dict:
    """Par histoire : constante = moyenne réalisée des épisodes dont le pic est ≤ 2007, évaluation sur les pics ≥ 2008."""
    out = []
    for _, h in d.groupby("histoire"):
        a, b = h[h.pic <= FIN_TRAIN], h[h.pic > FIN_TRAIN]
        if len(a) < 3 or len(b) < 3:
            continue
        sse_f = ((b.realisee - b[col]) ** 2).sum()
        sse_c = ((b.realisee - a.realisee.mean()) ** 2).sum()
        out.append({"r2_oos": 1 - sse_f / sse_c, "mae_f": (b.realisee - b[col]).abs().mean(),
                    "mae_c": (b.realisee - a.realisee.mean()).abs().mean(), "n_eval": len(b)})
    return pd.DataFrame(out).agg(["mean", "median", "std"]).to_dict()


def main() -> None:
    ex = controle_exactitude()
    fo = forme()
    print(ex.round(3).to_string(index=False)); print(fo.round(3).to_string())
    resultats = {}
    for gjr in (False, True):
        d = monde_simule(gjr)
        r = r2_hors_echantillon(d)
        rl = r2_hors_echantillon(d, "predite_lineaire")
        print(f"  version linéaire du dossier : R² hors échantillon médian {rl['r2_oos']['median']:.3f}")
        rho = float(np.corrcoef(d.realisee, d.predite)[0, 1])
        resultats["GJR" if gjr else "GARCH"] = (len(d) / d.histoire.nunique(), rho, r)
        print(f"{'GJR' if gjr else 'GARCH'} : {len(d) / d.histoire.nunique():.0f} épisodes par histoire ; corrélation "
              f"prédite-réalisée {rho:.3f} ; R² hors échantillon médian {r['r2_oos']['median']:.3f} "
              f"(moyenne {r['r2_oos']['mean']:.3f}, écart-type {r['r2_oos']['std']:.3f})")
    lignes = "\n".join(f"| {k} | {v[0]:.0f} | {v[1]:.2f} | {v[2]['r2_oos']['median']:.2f} | {v[2]['r2_oos']['std']:.2f} | "
                       f"{v[2]['mae_f']['median']:.3f} | {v[2]['mae_c']['median']:.3f} |" for k, v in resultats.items())
    RAPPORT.write_text(f"""# DEC-01 — Loi de la protection du ciblage, vérifiée sur données simulées (avant toute lecture des épisodes)

*`python -m experiences.dec01_simulation` · formule : `outils/protection.py` (figée par ce commit) · **aucun épisode
observé n'est lu** ; les mondes simulés utilisent les paramètres GARCH et GJR d'entraînement et un calendrier synthétique.*

## La formule
Au début d'un épisode de T jours, la volatilité passe de σ0 à σ1. L'estimateur EWM (span 20, constante de temps
τ = {TAU:.2f} jours) suit avec retard ; l'exposition min(1, σ*/σ_est) est appliquée deux jours plus tard. Part de perte
évitée : S = 1 − exposition moyenne sur l'épisode. Entrées : σ0 (vol EWM au pic), σ1 (vol réalisée de l'épisode),
T (jours), σ* (cible d'entraînement). Aucun paramètre ajusté.

## 1. Exactitude (300 épisodes artificiels par ligne, stratégie réelle du projet, coûts compris)
{ex.round(3).to_string(index=False)}

## 2. Forme (σ0 = σ* = 15 %)
{fo.round(3).to_string()}

Pour σ0 et σ1 donnés, S croît avec T : la formule seule ne fait pas culminer la protection à vitesse intermédiaire.
Le « pic à vitesse intermédiaire » du dossier ne peut venir que du lien entre T et σ1 dans les vrais épisodes (krachs
rapides à fort choc, baisses lentes à faible choc).

## 3. Pouvoir explicatif dans des mondes simulés (100 histoires de 1990–2026 par nul, 8 marchés)
R² hors échantillon : constante = part réalisée moyenne des épisodes dont le pic est en 1990–2007 ; évaluation sur les
épisodes dont le pic est en 2008–2026 (même découpage que prévu pour E28).

| Monde | Épisodes par histoire | Corrélation prédite-réalisée | R² hors échantillon (médiane) | Écart-type | Erreur absolue, formule | Erreur absolue, constante |
|---|---|---|---|---|---|---|
{lignes}
""", encoding="utf-8")


if __name__ == "__main__":
    main()
