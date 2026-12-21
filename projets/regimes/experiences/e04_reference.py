"""Expérience 4 — Le détecteur bat-il une règle simple et un ciblage de volatilité ? (H9, H17, P31)

    python -m experiences.e04_reference

Protocole préenregistré : docs/protocoles/E04_reference.md (commit 2df18a3).

Sept variantes, toutes décidées à la clôture de t avec des données ≤ t et appliquées avec un jour de
délai (rendement de t+2), coût 10 pb × |variation du poids| :
  1. règle 200 jours ; 2. règle 200 jours + volatilité ; 3. ciblage de volatilité ;
  4. JM D+1 ; 5. HMM D+1 ; 6. HMM progressif (probabilité filtrée) ; 7. JM × ciblage de volatilité.
Métrique principale : écart apparié de drawdown maximal (JM − concurrent), IC à 95 % par bootstrap
par blocs de 250 jours. Décision portée par le JM D+1 seul (H9 contre 3, H17 contre 2).
"""
import io
import time

import numpy as np
import pandas as pd

from experiences.e00_anticipation import (COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE,
                                          URL_DONNEES, ic_ecart_sharpe)
from experiences.e03_placebo import metriques, rendements, signaux_honnetes, verifier_contre_e00
from veille.http import obtenir

DELAI = 1                      # D+1 : décision en t, rendement de t+2
FENETRE_MM, FENETRE_VOL, FENETRE_MEDIANE = 200, 20, 756
BLOC_DD, BLOCS_SHARPE = 250, (20, 60, 120)
N_BOOT, GRAINE = 2000, 20261218
MULTIPLES_COUT = (1, 2, 3)


# ---------- Données ----------

def charger_prix() -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(obtenir(URL_DONNEES, json_attendu=False)), parse_dates=["date"],
                     index_col="date")
    return df[["close", "ret"]].dropna()


# ---------- Poids des concurrents (tous causaux : fenêtres passées seulement) ----------

def regle_200(close: pd.Series) -> pd.Series:
    """1 si le prix est au-dessus de sa moyenne mobile 200 jours, sinon 0 (0 tant qu'elle n'existe pas)."""
    return (close > close.rolling(FENETRE_MM).mean()).astype(float)


def volatilite_20(ret: pd.Series) -> pd.Series:
    return ret.rolling(FENETRE_VOL).std()


def regle_200_vol(close: pd.Series, ret: pd.Series) -> pd.Series:
    """Règle 200 jours ET volatilité 20 j sous sa médiane glissante sur 3 ans."""
    vol = volatilite_20(ret)
    calme = vol < vol.rolling(FENETRE_MEDIANE).median()
    return regle_200(close) * calme.astype(float)


def volatilite_ewm(ret: pd.Series) -> pd.Series:
    """Volatilité annualisée par moyenne exponentielle des rendements au carré (span 20)."""
    return np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)


def poids_vol(ret: pd.Series, cible: float) -> pd.Series:
    """Ciblage de volatilité sans levier : min(1, cible / volatilité estimée)."""
    return (cible / volatilite_ewm(ret)).clip(upper=1.0)


def cible_entrainement(ret: pd.Series) -> float:
    """σ* = médiane de la volatilité estimée sur l'entraînement 1990–2007 (fixée avant le test)."""
    return float(volatilite_ewm(ret).loc[DEBUT_TRAIN:FIN_TRAIN].median())


# ---------- Backtest et statistiques ----------

def appliquer(poids: pd.Series, ret: pd.Series) -> np.ndarray:
    """Poids décidé à la clôture t, appliqué au rendement de t+1+DELAI ; coût sur |Δpoids|."""
    pos = poids.shift(1 + DELAI).reindex(ret.index).fillna(0.0)
    return pos.values


def drawdown_max(r: np.ndarray) -> np.ndarray:
    """Drawdown maximal de chaque ligne de r (n, T) ; négatif."""
    cumul = np.cumprod(1 + np.atleast_2d(r), axis=1)
    return (cumul / np.maximum.accumulate(cumul, axis=1) - 1).min(axis=1)


def ic_ecart_drawdown(r1: np.ndarray, r2: np.ndarray, bloc: int = BLOC_DD, n: int = N_BOOT,
                      graine: int = GRAINE) -> tuple[float, float, float]:
    """Écart de drawdown r1 − r2 (positif = r1 moins profond) et IC à 95 % par blocs appariés.

    Même schéma de blocs que e00.ic_ecart_sharpe : les deux séries reprennent les MÊMES jours.
    Le drawdown dépend du chemin : ces IC sont indicatifs (voir le protocole).
    """
    T = len(r1)
    rng = np.random.default_rng(graine)
    debuts = rng.integers(0, T - bloc, size=(n, T // bloc + 1))   # non circulaire : bords sous-pondérés (FAI-24, E35)
    idx = (debuts[:, :, None] + np.arange(bloc)).reshape(n, -1)[:, :T]
    ecarts = drawdown_max(r1[idx]) - drawdown_max(r2[idx])
    point = float(drawdown_max(r1)[0] - drawdown_max(r2)[0])
    return point, float(np.quantile(ecarts, 0.025)), float(np.quantile(ecarts, 0.975))


# ---------- Expérience ----------

def poids_variantes(prix: pd.DataFrame) -> dict[str, pd.Series]:
    close, ret = prix["close"], prix["ret"]
    p_hmm, jm = signaux_honnetes(ret)
    w_vol = poids_vol(ret, cible_entrainement(ret))
    jm = jm.astype(float)
    return {
        "1 · Règle 200 jours": regle_200(close),
        "2 · Règle 200 jours + volatilité": regle_200_vol(close, ret),
        "3 · Ciblage de volatilité": w_vol,
        "4 · JM D+1": jm,
        "5 · HMM D+1": (p_hmm > 0.5).astype(float),
        "6 · HMM progressif": p_hmm,
        "7 · JM × ciblage de volatilité": jm * w_vol.reindex(jm.index),
    }


def main() -> None:
    prix = charger_prix()
    r_test = prix["ret"].loc[DEBUT_TEST:FIN_TEST]
    ret, dates = r_test.values, r_test.index
    ans = len(ret) / 252
    print(f"σ* (médiane d'entraînement de la volatilité estimée) : {cible_entrainement(prix['ret']):.3f}")

    positions = {nom: appliquer(w, r_test) for nom, w in poids_variantes(prix).items()}
    verifier_contre_e00({"JM": pd.Series(positions["4 · JM D+1"], index=dates),
                         "HMM": pd.Series(positions["5 · HMM D+1"], index=dates)}, r_test)
    positions = {"0 · Buy & hold": np.ones(len(ret)), **positions}

    lignes, series = [], {}
    for nom, pos in positions.items():
        for m in MULTIPLES_COUT:
            r = rendements(pos, ret, COUT * m)[0]
            series[(nom, m)] = r
            met = {k: float(v[0]) for k, v in metriques(r[None, :], dates).items()}
            lignes.append({"variante": nom, "cout_pb": round(COUT * m * 1e4), **met,
                           "turnover_annuel": np.abs(np.diff(pos, prepend=0.0)).sum() / ans,
                           "part_investie": pos.mean()})
    pd.DataFrame(lignes).to_csv(SORTIE / "e04_reference.csv", index=False)

    comparaisons = [(v, "0 · Buy & hold") for v in positions if not v.startswith("0")]
    comparaisons += [("4 · JM D+1", "3 · Ciblage de volatilité"), ("4 · JM D+1", "2 · Règle 200 jours + volatilité"),
                     ("5 · HMM D+1", "3 · Ciblage de volatilité"), ("5 · HMM D+1", "2 · Règle 200 jours + volatilité")]
    ecarts, debut, total = [], time.time(), len(comparaisons) * len(MULTIPLES_COUT)
    for k, (a_, b_, m) in enumerate([(a, b, m) for a, b in comparaisons for m in MULTIPLES_COUT]):
        r1, r2 = series[(a_, m)], series[(b_, m)]
        ligne = {"variante": a_, "reference": b_, "cout_pb": round(COUT * m * 1e4)}
        ligne["ecart_dd"], ligne["dd_ic_bas"], ligne["dd_ic_haut"] = ic_ecart_drawdown(r1, r2)
        for bloc in BLOCS_SHARPE:
            s = ic_ecart_sharpe(pd.Series(r1), pd.Series(r2), n=N_BOOT, bloc=bloc, graine=GRAINE)
            ligne["ecart_sharpe"] = s[0]
            ligne[f"sh_ic_bas_{bloc}"], ligne[f"sh_ic_haut_{bloc}"] = s[1], s[2]
        ecarts.append(ligne)
        eta = (time.time() - debut) / (k + 1) * (total - k - 1)
        print(f"  comparaisons : {k + 1}/{total}, reste ~{eta:.0f} s", flush=True)
    ec = pd.DataFrame(ecarts)
    ec.to_csv(SORTIE / "e04_ecarts.csv", index=False)

    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(pd.DataFrame(lignes).query("cout_pb == 10").round(3).to_string(index=False))
        print()
        print(ec.query("cout_pb == 10").round(3).to_string(index=False))

    # Décisions préenregistrées (JM D+1, 10 pb, Sharpe en blocs de 20 j).
    def ligne(ref):
        return ec[(ec.variante == "4 · JM D+1") & (ec.reference == ref) & (ec.cout_pb == 10)].iloc[0]
    v = ligne("3 · Ciblage de volatilité")
    if v.dd_ic_bas > 0:
        h9 = "NON RÉFUTÉE (IC de l'écart de drawdown entièrement > 0)"
    elif v.sh_ic_bas_20 > 0:
        h9 = "NON CONCLUANT (drawdown non significatif, Sharpe significativement en faveur du JM)"
    else:
        h9 = "RÉFUTÉE (ni le drawdown ni le Sharpe ne sont significativement en faveur du JM)"
    v = ligne("2 · Règle 200 jours + volatilité")
    h17 = ("RÉFUTÉE (le JM bat la règle significativement)" if v.dd_ic_bas > 0 or v.sh_ic_bas_20 > 0
           else "NON RÉFUTÉE (la règle simple fait aussi bien ou mieux)")
    print(f"\nH9  (JM D+1 − ciblage de volatilité) : {h9}")
    print(f"H17 (JM D+1 − règle 200 j + volatilité) : {h17}")


if __name__ == "__main__":
    main()
