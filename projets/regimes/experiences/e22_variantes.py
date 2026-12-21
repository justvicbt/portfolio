"""E22 — Variantes publiées du ciblage : volatilité baissière (Wang et Yan 2021, H58 v2) et ciblage conditionnel
aux extrêmes (Bongaerts, Kang et van Dijk 2020, H59 v2), contre le ciblage standard du projet (E12). NP-27.
Protocole : docs/protocoles/E22_variantes.md (lancement REFUSÉ tant que la ligne de statut porte « en attente de la
validation »).

Règles des articles (textes intégraux lus le 20/12/2026, relus le 21/12/2026), rééquilibrage MENSUEL, sans levier
(exposition ≤ 1, adaptation du projet), dernier jour du mois exclu des calculs (comme Bongaerts : position connue
deux jours avant son application, convention du projet) :
  - Wang-Yan (éq. 3 et 5) : σ_baisse(m) = √(Σ r_j² 1[r_j < 0]) sur les jours du mois m (mois m − 1 ajouté si moins
    de 3 jours négatifs) ; exposition du mois suivant = min(1, c / σ_baisse), c = médiane d'entraînement (1990–2007)
    de σ_baisse (l'article fixe c* après coup ; pas de version en temps réel publiée).
  - Bongaerts (éq. 3) : σ̂(m) = écart-type des rendements quotidiens du mois m ; état « haut » si σ̂(m) est dans le
    quintile supérieur de tous les mois jusqu'à m ; exposition du mois suivant = min(1, σ_cible / σ̂(m)) dans l'état
    haut, 1 sinon (sans levier, l'état bas ne change rien) ; σ_cible = écart-type de tous les rendements quotidiens
    jusqu'à m (au moins 10 ans, sinon exposition 1).

    python -m experiences.e22_variantes puissance   # entraînement seulement
    python -m experiences.e22_variantes             # lancement (après validation)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e12_placebo_vol import donnees_marche, position_vol
from outils.puissance import facteur_mde, indices_bootstrap
from outils.risque import cdar, duree_sous_eau

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E22_variantes.md"
MARCHES = ("SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")      # Nasdaq-100 retiré (doublon du S&P 500, FAI-33)
FIN, ALPHA, BLOC, N_BOOT, GRAINE = "2026-12-16", 0.95, 60, 2000, 20261228
ANS_MIN_BONGAERTS = 10
VARIANTES = ("Wang-Yan (volatilité baissière)", "Bongaerts (conditionnel aux extrêmes)")


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def mois_sans_dernier_jour(ret: pd.Series) -> pd.core.groupby.SeriesGroupBy:
    """Rendements de chaque mois, dernier jour de cotation du mois exclu."""
    cle = ret.index.to_period("M")
    dernier = ret.groupby(cle).transform(lambda s: s.index == s.index[-1]).astype(bool)
    return ret[~dernier].groupby(cle[~dernier.to_numpy()])


def sigma_baisse(ret: pd.Series) -> pd.Series:
    """σ_baisse mensuelle de Wang-Yan (éq. 3), avec la règle des 3 jours négatifs."""
    g = mois_sans_dernier_jour(ret)
    carres = g.apply(lambda s: float((s[s < 0] ** 2).sum()))
    nb = g.apply(lambda s: int((s < 0).sum()))
    deux = carres + carres.shift(1).fillna(0.0)
    return np.sqrt(carres.where(nb >= 3, deux))


def expositions_mensuelles(ret: pd.Series, regle: str, c_baisse: float | None = None) -> pd.Series:
    """Exposition décidée sur le mois m (sans son dernier jour), appliquée à tout le mois m + 1 ; index = Period."""
    if regle == "wang":
        w = (c_baisse / sigma_baisse(ret)).clip(upper=1.0)
    else:
        g = mois_sans_dernier_jour(ret)
        sig = g.std()
        quintile_haut = sig.expanding().quantile(0.8)
        jours = ret.groupby(ret.index.to_period("M")).size().cumsum()
        cible = pd.Series([ret.loc[:p.end_time].std() for p in sig.index], index=sig.index)
        assez = (jours.reindex(sig.index) >= ANS_MIN_BONGAERTS * 252)
        w = pd.Series(1.0, index=sig.index).where(~((sig >= quintile_haut) & assez), (cible / sig).clip(upper=1.0))
    w.index = w.index + 1                                  # décidée sur m, appliquée en m + 1
    return w


def positions_quotidiennes(ret: pd.Series, w_mens: pd.Series) -> np.ndarray:
    return w_mens.reindex(ret.index.to_period("M")).fillna(1.0).to_numpy()


def nets(pos: np.ndarray, r: np.ndarray) -> np.ndarray:
    return pos * r - np.abs(np.diff(pos, prepend=0.0)) * COUT


def series_marche(m: str, debut: str, fin: str) -> dict[str, pd.Series]:
    prix, _ = donnees_marche(m)
    ret = prix["ret"].dropna().loc[:fin]
    r = ret.loc[debut:fin]
    c_baisse = float(sigma_baisse(ret.loc[DEBUT_TRAIN:FIN_TRAIN]).median())
    pos_std, _ = position_vol(prix, debut, fin)
    out = {"standard": pd.Series(nets(pos_std, r.to_numpy()), index=r.index)}
    for nom, regle in zip(VARIANTES, ("wang", "bongaerts")):
        w = expositions_mensuelles(ret, regle, c_baisse)
        out[nom] = pd.Series(nets(positions_quotidiennes(r, w), r.to_numpy()), index=r.index)
        pos = positions_quotidiennes(r, w)
        out[nom + " | rotation"] = pd.Series(np.abs(np.diff(pos, prepend=0.0)), index=r.index)
        out[nom + " | exposition"] = pd.Series(pos, index=r.index)
    out["standard | rotation"] = pd.Series(np.abs(np.diff(pos_std, prepend=0.0)), index=r.index)
    out["standard | exposition"] = pd.Series(pos_std, index=r.index)
    return out


def panneau(debut: str, fin: str) -> dict[str, pd.DataFrame]:
    """Par stratégie : rendements nets (jours × 7 marchés) sur l'union des jours ; jour fermé : 0."""
    par = {m: series_marche(m, debut, fin) for m in MARCHES}
    cles = par[MARCHES[0]].keys()
    return {k: pd.concat({m: par[m][k] for m in MARCHES}, axis=1, sort=True).fillna(0.0) for k in cles}


def ecart_moyen(var: np.ndarray, std: np.ndarray) -> float:
    return float(np.mean([cdar(var[:, k], ALPHA) - cdar(std[:, k], ALPHA) for k in range(var.shape[1])]))


def bootstrap(var: np.ndarray, std: np.ndarray, n: int = N_BOOT) -> np.ndarray:
    idx = indices_bootstrap(len(var), BLOC, n, np.random.default_rng(GRAINE))
    return np.mean([cdar(var[:, k][idx], ALPHA) - cdar(std[:, k][idx], ALPHA) for k in range(var.shape[1])], axis=0)


def verdict(h: str, bas: float, haut: float) -> str:
    if bas > 0:
        return f"{h} démontrée"
    if haut < 0:
        return f"{h} contredite"
    return f"{h} non démontrée, effet inférieur à {100 * haut:.1f} pt"


def main() -> None:
    puissance = len(sys.argv) > 1 and sys.argv[1] == "puissance"
    if not puissance and not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E22 non validé : lancement refusé (voir docs/protocoles/E22_variantes.md).")
    debut, fin = (DEBUT_TRAIN, FIN_TRAIN) if puissance else (DEBUT_TEST, FIN)
    p = panneau(debut, fin)
    std = p["standard"].to_numpy()
    lignes = []
    for k, (nom, h) in enumerate(zip(VARIANTES, ("H58 v2", "H59 v2")), 1):
        var = p[nom].to_numpy()
        rep = bootstrap(var, std, n=500 if puissance else N_BOOT)
        lo, hi = np.quantile(rep, [0.025, 0.975])
        rot_v = float(p[nom + " | rotation"].sum().mean() / (len(var) / 252))
        rot_s = float(p["standard | rotation"].sum().mean() / (len(std) / 252))
        sous_eau = float(np.mean([duree_sous_eau(var[:, j]) - duree_sous_eau(std[:, j]) for j in range(var.shape[1])]))
        lignes.append({"variante": nom, "hypothese": h, "ecart_cdar_moyen": ecart_moyen(var, std), "ic_bas": lo,
                       "ic_haut": hi, "ecart_type": float(rep.std()), "mde": facteur_mde() * float(rep.std()),
                       "rotation_variante": rot_v, "rotation_standard": rot_s, "ecart_duree_sous_eau_jours": sous_eau,
                       "exposition_variante": float(p[nom + " | exposition"].to_numpy().mean()),
                       "exposition_standard": float(p["standard | exposition"].to_numpy().mean()),
                       "verdict": verdict(h, lo, hi)})
        print(f"  {k}/2 {nom} : écart moyen de CDaR {100 * lignes[-1]['ecart_cdar_moyen']:+.2f} pt", flush=True)
    t = pd.DataFrame(lignes)
    if puissance:
        print("ENTRAÎNEMENT (1990–2007) :\n" + t[["variante", "ecart_cdar_moyen", "ecart_type", "mde", "rotation_variante",
                                                 "rotation_standard", "exposition_variante", "exposition_standard"]].round(4).to_string(index=False))
        return
    t.to_csv(SORTIE / "e22_variantes.csv", index=False)
    print(t.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
