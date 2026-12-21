"""E33 — Combien de Sharpe illusoire crée l'alignement par date entre fuseaux horaires ? (DEC-06, H70)

Protocole : docs/protocoles/E33_fuseaux_sharpe.md. Le lancement est REFUSÉ tant que la ligne de statut du protocole
porte « en attente de la validation ». ENTRAÎNEMENT 1990–2007 seulement (décision de Victor du 21/12/2026) : 0 essai.

Cinq stratégies multi-marchés fixées d'avance, sur les 8 marchés et un calendrier commun (union des jours ; jour
fermé : rendement nul). Chacune est calculée deux fois :
  - « dates » : à la clôture de t, chaque marché lit les indicateurs de TOUS les marchés datés t (l'erreur courante) ;
  - « horodaté » : chaque marché ne lit, à sa clôture de t, que les marchés déjà clôturés à cet instant (UTC, heure
    d'été comprise) ; sinon leur valeur de t − 1.
Position décidée à la clôture de t, appliquée au rendement de t + 1 (convention des backtests publiés ; t + 2, celle
du projet, en secondaire). 10 pb par unité de changement de position.

    python -m experiences.e33_fuseaux_sharpe
"""
import sys
from pathlib import Path
from statistics import median

import numpy as np
import pandas as pd

from experiences.e00_anticipation import COUT, DEBUT_TRAIN, FIN_TRAIN, SORTIE
from experiences.e12_placebo_vol import MARCHES, donnees_marche
from outils.anticipation import instants_cloture
from outils.puissance import indices_bootstrap

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E33_fuseaux_sharpe.md"
FERMETURES = {"NDX": ("America/New_York", "16:00"), "SPX": ("America/New_York", "16:00"),
              "TSX": ("America/Toronto", "16:00"), "DAX": ("Europe/Berlin", "17:30"),
              "FTSE": ("Europe/London", "16:30"), "SMI": ("Europe/Zurich", "17:30"),
              "N225": ("Asia/Tokyo", "15:00"), "HSI": ("Asia/Hong_Kong", "16:00")}
SUIVEURS = ("N225", "HSI", "DAX", "FTSE", "SMI")       # S2 : marchés hors Amériques, menés par le S&P 500
STRATEGIES = ("S1 volatilité globale (0/1)", "S2 meneur-suiveur", "S3 momentum croisé",
              "S4 ciblage par la volatilité mondiale", "S5 panier inverse de la volatilité")
SEUIL_SHARPE, BLOC, N_BOOT, GRAINE = 0.10, 20, 2000, 20261222
MIN_HISTORIQUE = 250                                    # jours avant le premier seuil (S1, S4)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def panneau() -> pd.DataFrame:
    """Rendements (jours × marchés) sur l'union des jours de l'entraînement ; jour fermé : 0."""
    r = {m: donnees_marche(m)[0]["ret"].loc[:FIN_TRAIN].loc[DEBUT_TRAIN:] for m in MARCHES}
    return pd.concat(r, axis=1, sort=True).fillna(0.0)


def disponibles(index: pd.Index) -> dict[str, pd.DataFrame]:
    """Pour chaque marché de décision m : booléens (jours × marchés sources), vrai si la source a clôturé au plus
    tard à la clôture de m le même jour (même règle que `verifier_horodate`)."""
    h = {m: instants_cloture(index, *FERMETURES[m]) for m in MARCHES}
    return {m: pd.DataFrame({s: h[s] <= h[m] for s in MARCHES}, index=index) for m in MARCHES}


def vue(ind: pd.DataFrame, dispo: pd.DataFrame | None) -> pd.DataFrame:
    """Indicateurs tels que vus à la clôture du marché de décision : valeur du jour si la source a clôturé, sinon
    celle de la veille. `dispo=None` : alignement par date (tout est lu le jour même)."""
    return ind if dispo is None else ind.where(dispo, ind.shift(1))


def positions(R: pd.DataFrame, dispo: dict | None) -> dict[str, pd.DataFrame]:
    """Positions (jours × marchés) des 5 stratégies, décidées à la clôture de t."""
    vol20 = R.rolling(20).std()
    vol_ewm = np.sqrt(R.pow(2).ewm(span=20).mean() * 252)
    mom = (1 + R).rolling(20).apply(np.prod, raw=True) - 1
    out = {k: pd.DataFrame(0.0, index=R.index, columns=R.columns) for k in STRATEGIES}
    for m in MARCHES:
        d = None if dispo is None else dispo[m]
        v20, ve, mo = vue(vol20, d), vue(vol_ewm, d), vue(mom, d)
        g, sigma = v20.mean(axis=1), ve.mean(axis=1)
        # seuils en médiane CUMULÉE de ce que voit le marché (une médiane sur toute la période lirait le futur)
        out[STRATEGIES[0]][m] = (g < g.expanding(MIN_HISTORIQUE).median()).astype(float)
        if m in SUIVEURS:
            out[STRATEGIES[1]][m] = (vue(R[["SPX"]], None if d is None else d[["SPX"]])["SPX"] > 0).astype(float)
        out[STRATEGIES[2]][m] = (mo[m] >= mo.median(axis=1)).astype(float)
        out[STRATEGIES[3]][m] = (sigma.expanding(MIN_HISTORIQUE).median() / sigma).clip(upper=1.0)
        inv = 1 / ve
        out[STRATEGIES[4]][m] = inv[m] / inv.sum(axis=1) * len(MARCHES)
    return {k: v.fillna(0.0) for k, v in out.items()}


def rendements_portefeuille(pos: pd.DataFrame, R: pd.DataFrame, k: str, delai: int = 1) -> np.ndarray:
    """Rendement net du portefeuille à poids égaux des marchés actifs (S2 : les 5 suiveurs) ; S5 : panier."""
    marches = list(SUIVEURS) if k == STRATEGIES[1] else list(R.columns)
    p = pos[marches].shift(delai).fillna(0.0)
    nets = p * R[marches] - p.diff().abs().fillna(p.abs()) * COUT
    return nets.mean(axis=1).to_numpy()


def sharpe(x: np.ndarray) -> np.ndarray:
    return x.mean(axis=-1) / x.std(axis=-1) * np.sqrt(252)


def ecarts(R: pd.DataFrame, delai: int = 1) -> tuple[pd.DataFrame, np.ndarray]:
    """Écart de Sharpe dates − horodaté par stratégie, et répliques bootstrap appariées (blocs circulaires de 20 j,
    mêmes jours pour les 5 stratégies) de ces écarts, (N_BOOT, 5)."""
    pd_, ph = positions(R, None), positions(R, disponibles(R.index))
    rd = np.stack([rendements_portefeuille(pd_[k], R, k, delai) for k in STRATEGIES])
    rh = np.stack([rendements_portefeuille(ph[k], R, k, delai) for k in STRATEGIES])
    idx = indices_bootstrap(rd.shape[1], BLOC, N_BOOT, np.random.default_rng(GRAINE))
    rep = sharpe(rd[:, idx]) - sharpe(rh[:, idx])                  # (5, N_BOOT)
    t = pd.DataFrame({"strategie": STRATEGIES, "sharpe_dates": sharpe(rd), "sharpe_horodate": sharpe(rh),
                      "ecart": sharpe(rd) - sharpe(rh), "ic_bas": np.quantile(rep, 0.025, axis=1),
                      "ic_haut": np.quantile(rep, 0.975, axis=1)})
    return t, rep.T


def verdict(med: float, bas: float, haut: float) -> str:
    if bas > SEUIL_SHARPE:
        return "H70 démontrée"
    if haut < SEUIL_SHARPE:
        return f"H70 contredite : écart médian inférieur à {SEUIL_SHARPE} (IC [{bas:.3f} ; {haut:.3f}])"
    return f"H70 non démontrée : écart médian {med:.3f}, IC [{bas:.3f} ; {haut:.3f}]"


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E33 non validé : lancement refusé (voir docs/protocoles/E33_fuseaux_sharpe.md).")
    R = panneau()
    sorties = []
    for k, delai in enumerate((1, 2), 1):
        t, rep = ecarts(R, delai)
        med_rep = np.median(rep, axis=1)
        med, bas, haut = median(t.ecart), *np.quantile(med_rep, [0.025, 0.975])
        sorties.append(t.assign(delai=delai, ecart_median=med, median_ic_bas=bas, median_ic_haut=haut))
        print(f"  {k}/2 délai t + {delai} : écart médian {med:.3f}, IC [{bas:.3f} ; {haut:.3f}]", flush=True)
        print(t.round(3).to_string(index=False))
        if delai == 1:
            v = verdict(med, bas, haut)
    pd.concat(sorties).to_csv(SORTIE / "e33_fuseaux_sharpe.csv", index=False)
    print(f"{len(R)} jours, 1990–2007. PRINCIPAL (t + 1) : {v}")


if __name__ == "__main__":
    main()
