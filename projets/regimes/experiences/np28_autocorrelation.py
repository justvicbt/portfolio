"""NP-28 — Pré-test d'autocorrélation (condition de Kaminski et Lo 2014), sur l'ENTRAÎNEMENT 1990–2007 seulement.

Exploratoire, 0 essai : aucune donnée de test n'est lue (chaque série est coupée à FIN_TRAIN dès le chargement).
Sert à écrire d'avance les prédictions d'E17 (frein, H52), E20 (tendance, H55 v2) et E22 (H58 v2, H59 v2).

Kaminski et Lo (version SSRN 2007, texte intégral lu le 20/12 et relu le 21/12/2026), proposition 2 (éq. 16 à 18) :
pour des rendements AR(1) de coefficient ρ, une règle d'arrêt simple a un « stopping ratio » Δμ/p_o ≥ −π + ρσ.
  - ρ ≤ 0 : la règle coûte du rendement espéré au premier ordre (comme sous marche aléatoire : Δμ = −p_o·π) ;
  - ρ ≥ π/σ = Sharpe, mesuré à la MÊME fréquence que ρ : condition SUFFISANTE pour un gain (pas nécessaire) ;
  - entre les deux : signe non déterminé par la proposition.

Mesures par marché, aux horizons h = 20, 60, 120, 250 jours :
  1. ratio de variance de Lo et MacKinlay (1988), estimateur à rendements chevauchants et statistique z*
     robuste à l'hétéroscédasticité (formule non relue dans le texte d'origine en session : contrôlée par simulation,
     tests/test_np28_autocorrelation.py) ;
  2. autocorrélation d'ordre 1 des rendements NON chevauchants sur h jours, IC ±1,96/√n, et Sharpe à la même fréquence ;
  3. pour E20 : part du temps où la règle de tendance de H55 v2 (sous la moyenne exponentielle de 200 jours) réduit
     l'exposition, et coût prédit sous marche aléatoire (proposition 1 : Δμ ≈ −p_o·(1 − 0,3)·π).

    python -m experiences.np28_autocorrelation
"""
import numpy as np
import pandas as pd

from experiences.e00_anticipation import DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e12_placebo_vol import MARCHES, donnees_marche
from experiences.puissance_finale import TENDANCE_BAS

HORIZONS = (20, 60, 120, 250)
RAPPORT = SORTIE / "np28_autocorrelation.csv"


def ratio_variance(r: np.ndarray, q: int) -> tuple[float, float]:
    """(VR(q), z*) de Lo-MacKinlay : rendements log chevauchants, corrections de biais, z* hétéroscédastique."""
    r = np.asarray(r, dtype=float)
    T = len(r)
    e = r - r.mean()
    var_a = (e ** 2).sum() / (T - 1)
    somme_q = np.convolve(e, np.ones(q), mode="valid")               # sommes glissantes de q rendements centrés
    m = q * (T - q + 1) * (1 - q / T)
    vr = float((somme_q ** 2).sum() / m / var_a)
    denom = (e ** 2).sum() ** 2
    delta = np.array([(e[j:] ** 2 * e[:-j] ** 2).sum() / denom for j in range(1, q)])
    poids = (2 * (q - np.arange(1, q)) / q) ** 2
    return vr, float((vr - 1) / np.sqrt((poids * delta).sum()))


def autocorrelation_horizon(r: np.ndarray, h: int) -> dict:
    """ρ d'ordre 1 des rendements simples non chevauchants sur h jours, son IC, et le Sharpe à la même fréquence."""
    n = len(r) // h
    R = np.prod(1 + np.asarray(r[:n * h], dtype=float).reshape(n, h), axis=1) - 1
    c = R - R.mean()
    rho = float((c[1:] * c[:-1]).sum() / (c ** 2).sum())
    et = 1 / np.sqrt(n)
    return {"n": n, "rho": rho, "rho_bas": rho - 1.96 * et, "rho_haut": rho + 1.96 * et,
            "sharpe_h": float(R.mean() / R.std(ddof=1))}


def lecture_kaminski_lo(rho: float, sharpe_h: float) -> str:
    if sharpe_h <= 0:                      # prime négative : la proposition 1 donne Δμ = −p_o·π > 0, artefact de l'échantillon
        return "prime ≤ 0 sur l'entraînement : sans portée"
    if rho <= 0:
        return "ρ ≤ 0 : coût prédit (1er ordre)"
    if rho >= sharpe_h:
        return "ρ ≥ Sharpe : gain possible (condition suffisante)"
    return "0 < ρ < Sharpe : signe non déterminé"


def part_sous_tendance(r: np.ndarray) -> float:
    """Part des jours où le prix est sous sa moyenne exponentielle de 200 jours (règle de H55 v2)."""
    prix = pd.Series(np.cumprod(1 + np.asarray(r, dtype=float)))
    return float((prix <= prix.ewm(span=200).mean()).iloc[200:].mean())


def main() -> None:
    lignes, tendance = [], []
    for k, m in enumerate(MARCHES, 1):
        r = donnees_marche(m)[0]["ret"].loc[:FIN_TRAIN].loc[DEBUT_TRAIN:].dropna().values
        for h in HORIZONS:
            vr, z = ratio_variance(np.log1p(r), h)
            a = autocorrelation_horizon(r, h)
            lignes.append({"marche": m, "horizon": h, "vr": vr, "z_vr": z, **a,
                           "condition_exclue": bool(a["sharpe_h"] > 0 and a["rho_haut"] < a["sharpe_h"]),
                           "lecture": lecture_kaminski_lo(a["rho"], a["sharpe_h"])})
        p_o = part_sous_tendance(r)
        pi_an = float(r.mean() * 252)
        tendance.append({"marche": m, "part_sous_tendance": p_o, "prime_annuelle": pi_an,
                         "cout_marche_aleatoire_an": -p_o * (1 - TENDANCE_BAS) * pi_an})
        print(f"  {k}/{len(MARCHES)} {m} : {len(r)} jours", flush=True)
    t, tt = pd.DataFrame(lignes), pd.DataFrame(tendance)
    t.to_csv(RAPPORT, index=False)
    tt.to_csv(SORTIE / "np28_tendance.csv", index=False)
    pd.set_option("display.width", 200)
    print(t.round(3).to_string(index=False))
    print(tt.round(4).to_string(index=False))
    moy = t.groupby("horizon").agg(vr=("vr", "mean"), rho=("rho", "mean"), sharpe_h=("sharpe_h", "mean"),
                                   vr_significatifs=("z_vr", lambda z: int((z.abs() > 1.96).sum())),
                                   rho_significatifs=("rho_bas", lambda b: int((b > 0).sum())),
                                   condition_exclue=("condition_exclue", "sum")).round(3)
    print("Moyennes sur les 8 marchés (non indépendants) :\n", moy.to_string())


if __name__ == "__main__":
    main()
