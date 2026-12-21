"""E36 — Placebo conjoint du ciblage de volatilité (revue n°4, NP-31, H72).

Protocole : docs/protocoles/E36_placebo_conjoint.md. Le lancement est REFUSÉ tant que la ligne de statut du
protocole porte « en attente de la validation ».

E12 comptait les marchés (« 3 sur 8 », « 6 sur 8 »). Ici, un seul test : les MÊMES permutations de blocs de 60 jours
sont appliquées à tous les marchés sur un calendrier commun, et l'on compare la moyenne (poids égaux) de
CDaR(ciblage) − CDaR(placebo). 7 marchés (Nasdaq-100 retiré, doublon du S&P 500 : FAI-33, FAI-31).

    python -m experiences.e36_placebo_conjoint puissance   # sur l'entraînement 1990–2007 (avant lancement)
    python -m experiences.e36_placebo_conjoint             # lancement (après validation)
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e09_replication import FIN_E09, charger_marche
from experiences.e12_placebo_vol import position_vol
from outils.puissance import facteur_mde
from outils.risque import cdar

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E36_placebo_conjoint.md"
MARCHES = ("SPX", "DAX", "N225", "FTSE", "HSI", "TSX", "SMI")
ALPHA, BLOC, N_PLACEBOS, GRAINE, PAQUET = 0.95, 60, 1000, 20261221, 100
SEUIL_P = 0.05
BLOCS_SECONDAIRES = (20, 120)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def panneau(debut: str, fin: str, marches=MARCHES) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    """Positions (T, M) et rendements (T, M) sur l'union des jours de cotation : un jour fermé, rendement nul et
    position inchangée (donc aucun coût)."""
    pos, ret = {}, {}
    for m in marches:
        p, r = position_vol(charger_marche(m), debut, fin)
        pos[m], ret[m] = pd.Series(p, index=r.index), r
    union = sorted(set().union(*(s.index for s in ret.values())))
    P = pd.concat(pos, axis=1, sort=True).reindex(union).ffill().fillna(0.0)
    R = pd.concat(ret, axis=1, sort=True).reindex(union).fillna(0.0)
    return P.values, R.values, pd.DatetimeIndex(union)


def nets(P: np.ndarray, R: np.ndarray, cout: float = COUT) -> np.ndarray:
    """Rendements nets (…, T, M) : position × rendement − |Δposition| × coût, le long de l'axe du temps."""
    change = np.abs(np.diff(P, axis=-2, prepend=0.0))
    return P * R - change * cout


def permutations(T: int, n: int, bloc: int, rng: np.random.Generator) -> np.ndarray:
    """(n, T) : ordre des jours après permutation des blocs consécutifs ; le même pour tous les marchés."""
    blocs = [np.arange(i, min(i + bloc, T)) for i in range(0, T, bloc)]
    return np.stack([np.concatenate([blocs[j] for j in rng.permutation(len(blocs))]) for _ in range(n)])


def cdar_par_marche(x: np.ndarray) -> np.ndarray:
    """x : (T, M) ou (n, T, M) → CDaR par marché (M,) ou (n, M)."""
    if x.ndim == 2:
        return np.array([cdar(x[:, k], ALPHA) for k in range(x.shape[1])])
    return np.stack([cdar(x[:, :, k], ALPHA) for k in range(x.shape[2])], axis=1)


def placebo_conjoint(P: np.ndarray, R: np.ndarray, n: int = N_PLACEBOS, graine: int = GRAINE, bloc: int = BLOC, bavard: bool = False) -> dict:
    t0 = time.time()
    vrai = cdar_par_marche(nets(P, R))
    rng = np.random.default_rng(graine)
    ecarts = np.empty((n, P.shape[1]))
    for a in range(0, n, PAQUET):
        idx = permutations(len(P), min(PAQUET, n - a), bloc, rng)
        plac = cdar_par_marche(nets(P[idx], R[None, :, :]))
        ecarts[a:a + len(idx)] = vrai[None, :] - plac
        if bavard:
            print(f"  blocs de {bloc} j : {a + len(idx)}/{n} placebos ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) * (n - a - len(idx)) / (a + len(idx)):.0f} s)", flush=True)
    moyenne = ecarts.mean(axis=1)
    return {"vrai": vrai, "ecarts": ecarts, "ecart_moyen_median": float(np.median(moyenne)),
            "p": float((moyenne <= 0).mean()), "ecart_type_moyenne": float(np.std(moyenne, ddof=1)),
            "borne_95": float(np.quantile(moyenne, 0.95))}


def verdict(p: float, borne: float = float("nan")) -> str:
    if p < SEUIL_P:
        return "démontrée"
    if p > 1 - SEUIL_P:
        return "contredite"
    return f"non démontrée, effet inférieur à {100 * borne:.1f} pt"


def sans_chaque_marche(ecarts: np.ndarray) -> dict[str, float]:
    return {m: float((np.delete(ecarts, k, axis=1).mean(axis=1) <= 0).mean()) for k, m in enumerate(MARCHES)}


def puissance_entrainement() -> dict:
    P, R, _ = panneau(DEBUT_TRAIN, FIN_TRAIN)
    t = placebo_conjoint(P, R, n=500)
    effet = t["ecart_moyen_median"]
    mde = facteur_mde(niveau=0.90) * t["ecart_type_moyenne"]       # test unilatéral à 5 % : z(0,95) + z(0,80)
    return {"jours": len(P), "ecart_moyen_median_pt": 100 * effet, "ecart_type_pt": 100 * t["ecart_type_moyenne"],
            "mde_pt": 100 * mde, "p_entrainement": t["p"], "sans_chaque_marche": sans_chaque_marche(t["ecarts"])}


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        print(puissance_entrainement())
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E36 non validé : lancement refusé (voir docs/protocoles/E36_placebo_conjoint.md).")
    P, R, dates = panneau(DEBUT_TEST, FIN_E09)
    t = placebo_conjoint(P, R, bavard=True)
    v = verdict(t["p"], t["borne_95"])
    secondaires = {b: placebo_conjoint(P, R, bloc=b, bavard=True)["p"] for b in BLOCS_SECONDAIRES}
    par_marche = pd.DataFrame({"marche": MARCHES, "cdar_vrai": t["vrai"], "ecart_median_placebo": np.median(t["ecarts"], axis=0)})
    par_marche.to_csv(SORTIE / "e36_par_marche.csv", index=False)
    pd.DataFrame([{"jours": len(P), "ecart_moyen_median": t["ecart_moyen_median"], "p": t["p"], "verdict": v,
                   **{f"p_blocs_{b}": x for b, x in secondaires.items()},
                   **{f"p_sans_{m}": x for m, x in sans_chaque_marche(t["ecarts"]).items()}}]).to_csv(
        SORTIE / "e36_verdict.csv", index=False)
    print(par_marche.round(4).to_string(index=False))
    print(f"PRINCIPAL H72 : écart moyen médian {100 * t['ecart_moyen_median']:+.2f} pt, p = {t['p']:.3f} → {v}")


if __name__ == "__main__":
    main()
