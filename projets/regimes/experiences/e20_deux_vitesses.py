"""E20 — Défense à deux vitesses : min(ciblage, tendance 200 j) contre le ciblage seul (NP-16, H55 v2).
Protocole : docs/protocoles/E20_deux_vitesses.md (lancement REFUSÉ tant que la ligne de statut porte « en attente de
la validation »).

w = min(w_ciblage, w_tendance) ; w_tendance = 1 si le prix est au-dessus de sa moyenne exponentielle de 200 jours,
0,3 sinon (paramètres du dossier) ; position appliquée à t + 2, 10 pb. Référence : ciblage seul (E12).
Principal : écart moyen sur 7 marchés de CDaR 95 % (deux vitesses − ciblage), test conjoint (blocs circulaires de
60 jours). Mécanisme : gain par épisode (part évitée, deux vitesses − ciblage) plus grand sur les épisodes lents que
sur les rapides (classes de NP-15). Coûts : rendement annuel perdu, rendement perdu dans les 120 jours après les creux.

    python -m experiences.e20_deux_vitesses puissance   # entraînement seulement
    python -m experiences.e20_deux_vitesses             # lancement (après validation)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL
from experiences.e12_placebo_vol import donnees_marche
from experiences.e04_reference import cible_entrainement
from outils.puissance import facteur_mde, indices_bootstrap
from outils.risque import cdar

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E20_deux_vitesses.md"
MARCHES = ("SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")
FIN, ALPHA, BLOC, N_BOOT, GRAINE = "2026-12-16", 0.95, 60, 2000, 20261229
TENDANCE_BAS, SPAN_TENDANCE, APRES_CREUX = 0.3, 200, 120
RAPIDE = {"jours_max": 60, "choc_min": 2.0}
LENT = {"jours_min": 120, "choc_max": 1.5}
MIN_PAR_CLASSE = 3                                     # sinon le mécanisme est « non testable »


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def positions(ret: pd.Series, cible: float) -> tuple[pd.Series, pd.Series]:
    """(ciblage, deux vitesses), positions appliquées à t + 2."""
    vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    w_vol = (cible / vol).clip(upper=1.0)
    prix = (1 + ret).cumprod()
    w_tend = pd.Series(np.where(prix > prix.ewm(span=SPAN_TENDANCE).mean(), 1.0, TENDANCE_BAS), index=ret.index)
    decale = lambda w: w.shift(2).fillna(0.0)
    return decale(w_vol), decale(np.minimum(w_vol, w_tend))


def nets(pos: pd.Series, ret: pd.Series) -> pd.Series:
    return pos * ret - pos.diff().abs().fillna(pos.abs()) * COUT


def series(debut: str, fin: str) -> dict:
    out = {}
    for m in MARCHES:
        prix, _ = donnees_marche(m)
        ret = prix["ret"].dropna().loc[:fin]
        c = cible_entrainement(ret.loc[:FIN_TRAIN])
        p_vol, p_deux = positions(ret, c)
        out[m] = {"ret": ret.loc[debut:fin], "cible": c, "vol": nets(p_vol, ret).loc[debut:fin],
                  "deux": nets(p_deux, ret).loc[debut:fin]}
    return out


def ecart_conjoint(s: dict, n: int) -> tuple[float, np.ndarray]:
    deux = pd.concat({m: s[m]["deux"] for m in MARCHES}, axis=1, sort=True).fillna(0.0).to_numpy()
    vol = pd.concat({m: s[m]["vol"] for m in MARCHES}, axis=1, sort=True).fillna(0.0).to_numpy()
    point = float(np.mean([cdar(deux[:, k], ALPHA) - cdar(vol[:, k], ALPHA) for k in range(len(MARCHES))]))
    idx = indices_bootstrap(len(deux), BLOC, n, np.random.default_rng(GRAINE))
    rep = np.mean([cdar(deux[:, k][idx], ALPHA) - cdar(vol[:, k][idx], ALPHA) for k in range(len(MARCHES))], axis=0)
    return point, rep


def classe(jours: int, choc: float) -> str:
    if jours <= RAPIDE["jours_max"] and choc >= RAPIDE["choc_min"]:
        return "rapide"
    if jours >= LENT["jours_min"] and choc < LENT["choc_max"]:
        return "lent"
    return "mixte"


def episodes(s: dict, debut: str) -> pd.DataFrame:
    """Épisodes datés (Pagan-Sossounov, sur toute la série jusqu'à la fin) dont le pic est ≥ debut ; gain par épisode."""
    lignes = []
    for m in MARCHES:
        prix, _ = donnees_marche(m)
        ret_tout = prix["ret"].dropna().loc[:s[m]["ret"].index[-1]]
        ep = e21.episodes(ret_tout, s[m]["cible"])
        for _, e in ep[ep.pic >= pd.Timestamp(debut)].iterrows():
            f = (s[m]["ret"].index > e.pic) & (s[m]["ret"].index <= e.creux)
            if f.sum() < 5:
                continue
            perte = float(np.prod(1 + s[m]["ret"][f]) - 1)
            pv = 1 - (np.prod(1 + s[m]["vol"][f]) - 1) / perte
            pd_ = 1 - (np.prod(1 + s[m]["deux"][f]) - 1) / perte
            apres = (s[m]["ret"].index > e.creux)
            k = np.flatnonzero(apres)[:APRES_CREUX]
            manque = float(np.prod(1 + s[m]["deux"].iloc[k]) - np.prod(1 + s[m]["vol"].iloc[k])) if len(k) else np.nan
            lignes.append({"marche": m, "pic": e.pic, "creux": e.creux, "jours": int(f.sum()), "choc": e.choc,
                           "perte_bh": perte, "classe": classe(int(f.sum()), e.choc), "gain": pd_ - pv,
                           "rendement_120j_apres_creux": manque})
    return pd.DataFrame(lignes)


def verdict(bas: float, haut: float, gain_lent: float, gain_rapide: float, testable: bool = True) -> str:
    if haut < 0:
        return "H55 v2 contredite"
    if bas > 0 and not testable:
        return "H55 v2 démontrée sur la CDaR ; mécanisme (lent contre rapide) non testable, trop peu d'épisodes"
    if bas > 0 and gain_lent > gain_rapide:
        return "H55 v2 démontrée"
    return f"H55 v2 non démontrée (IC [{100 * bas:.1f} ; {100 * haut:.1f}] pt ; lent {gain_lent:+.2f}, rapide {gain_rapide:+.2f})"


def main() -> None:
    puissance = len(sys.argv) > 1 and sys.argv[1] == "puissance"
    if not puissance and not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E20 non validé : lancement refusé (voir docs/protocoles/E20_deux_vitesses.md).")
    debut, fin = (DEBUT_TRAIN, FIN_TRAIN) if puissance else (DEBUT_TEST, FIN)
    s = series(debut, fin)
    point, rep = ecart_conjoint(s, 500 if puissance else N_BOOT)
    lo, hi = np.quantile(rep, [0.025, 0.975])
    ep = episodes(s, debut)
    g = ep.groupby("classe").gain.agg(["mean", "count"])
    gl = float(g.loc["lent", "mean"]) if "lent" in g.index else float("nan")
    gr = float(g.loc["rapide", "mean"]) if "rapide" in g.index else float("nan")
    testable = all(c in g.index and g.loc[c, "count"] >= MIN_PAR_CLASSE for c in ("lent", "rapide"))
    b_lo, b_hi = 2 * point - hi, 2 * point - lo                      # IC « basique » (FAI-25), secondaire
    rend = {m: 252 * (s[m]["deux"].mean() - s[m]["vol"].mean()) for m in MARCHES}
    print(f"{'ENTRAÎNEMENT' if puissance else 'TEST'} : écart moyen de CDaR {100 * point:+.2f} pt, IC [{100 * lo:+.2f} ; "
          f"{100 * hi:+.2f}] (basique [{100 * b_lo:+.2f} ; {100 * b_hi:+.2f}]), écart-type {100 * rep.std():.2f}, "
          f"MDE {100 * facteur_mde() * rep.std():.2f} pt ; mécanisme testable : {testable}")
    print("épisodes par classe :", g.round(3).to_dict())
    print(f"rendement annuel (deux vitesses − ciblage), moyenne 7 marchés : {100 * np.mean(list(rend.values())):+.2f} %")
    print(f"rendement sur 120 jours après les creux, moyenne : {100 * ep.rendement_120j_apres_creux.mean():+.2f} %")
    if not puissance:
        v = verdict(lo, hi, gl, gr, testable)
        ep.to_csv(SORTIE / "e20_episodes.csv", index=False)
        pd.DataFrame([{"ecart_cdar": point, "ic_bas": lo, "ic_haut": hi, "ic_basique_bas": b_lo, "ic_basique_haut": b_hi,
                       "gain_lent": gl, "gain_rapide": gr, "mecanisme_testable": testable,
                       "rendement_annuel": float(np.mean(list(rend.values()))),
                       "rendement_120j_apres_creux": float(ep.rendement_120j_apres_creux.mean()), "verdict": v}]).to_csv(
            SORTIE / "e20_verdict.csv", index=False)
        print(v)


if __name__ == "__main__":
    main()
