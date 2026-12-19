"""Tests d'E04, sur données simulées uniquement : jamais sur la période de test.

Chaque nouveau calcul de poids (règle 200 j, règle 200 j + volatilité, ciblage de volatilité) a son
test de troncature : le poids en T calculé avec les données coupées à T doit être celui du calcul
complet. Le « test du test » vérifie que ce même test attrape une version fautive.
"""
import numpy as np
import pandas as pd
import pytest

from experiences.e03_placebo import rendements
from experiences.e04_reference import (DELAI, appliquer, drawdown_max, ic_ecart_drawdown, poids_vol,
                                       regle_200, regle_200_vol, volatilite_ewm)
from outils.anticipation import verifier_anticipation


@pytest.fixture(scope="module")
def prix() -> pd.DataFrame:
    """Marché simulé avec volatilité changeante (2 000 jours)."""
    rng = np.random.default_rng(7)
    n = 2000
    vol = np.where((np.arange(n) // 250) % 2 == 0, 0.008, 0.02)
    ret = pd.Series(rng.normal(0.0003, vol), index=pd.bdate_range("2000-01-03", periods=n))
    return pd.DataFrame({"ret": ret, "close": 100 * (1 + ret).cumprod()})


DATES_T = range(900, 2000, 7)     # ~160 dates : un signal 0/1 fautif finit par basculer quelque part


def ecart_troncature(calcul, prix: pd.DataFrame) -> float:
    """Plus grand écart entre calcul(données ≤ T) en T et calcul(toutes les données) en T."""
    complet = calcul(prix)
    return max(abs(calcul(prix.iloc[:t + 1]).iloc[-1] - complet.iloc[t]) for t in DATES_T)


CALCULS = {
    "règle 200": lambda p: regle_200(p["close"]),
    "règle 200 + vol": lambda p: regle_200_vol(p["close"], p["ret"]),
    "ciblage vol": lambda p: poids_vol(p["ret"], 0.15),
}


@pytest.mark.parametrize("nom", CALCULS)
def test_troncature_poids(prix, nom):
    assert ecart_troncature(CALCULS[nom], prix) < 1e-12


FAUTIFS = {
    # moyenne mobile centrée : utilise 100 jours de futur
    "règle 200 centrée": lambda p: (p["close"] > p["close"].rolling(200, center=True, min_periods=1).mean()).astype(float),
    # médiane de volatilité calculée sur TOUTE la série
    "médiane globale": lambda p: regle_200(p["close"]) * (p["ret"].rolling(20).std() < p["ret"].rolling(20).std().median()).astype(float),
}


@pytest.mark.parametrize("nom", FAUTIFS)
def test_du_test_version_fautive_detectee(prix, nom):
    assert ecart_troncature(FAUTIFS[nom], prix) > 0.5      # au moins une bascule 0/1 différente


def test_cible_vol_et_plafond(prix):
    w = poids_vol(prix["ret"], 0.15)
    assert w.max() <= 1.0 and w.min() > 0
    assert np.allclose(volatilite_ewm(prix["ret"]).dropna() > 0, True)


def test_delai_poids_t_porte_sur_t_plus_2(prix):
    """Un poids non nul le seul jour t ne doit être appliqué qu'au jour t+1+DELAI = t+2."""
    ret = prix["ret"]
    poids = pd.Series(0.0, index=ret.index)
    poids.iloc[100] = 1.0
    pos = appliquer(poids, ret)
    assert DELAI == 1 and pos[102] == 1.0 and pos.sum() == 1.0


def test_bootstrap_drawdown_series_identiques():
    rng = np.random.default_rng(8)
    r = rng.normal(0.0003, 0.01, 3000)
    assert ic_ecart_drawdown(r, r.copy(), n=200) == (0.0, 0.0, 0.0)


def test_bootstrap_drawdown_detecte_des_krachs_evites():
    """r1 = r2 sans ses krachs : r1 est moins profond, l'IC doit être entièrement > 0.

    Plusieurs krachs (et non un seul) : avec un seul, ~30 % des rééchantillons ne le contiennent pas
    et l'écart y vaut exactement 0, ce qui pose la borne basse à 0 (constaté avant le lancement).
    """
    rng = np.random.default_rng(9)
    r2 = rng.normal(0.0003, 0.008, 4000)
    r1 = r2.copy()
    for debut in range(200, 4000, 500):
        r2[debut:debut + 10] = -0.02
    point, bas, haut = ic_ecart_drawdown(r1, r2, n=500)
    assert point > 0 and bas > 0


def test_drawdown_max_simple():
    assert drawdown_max(np.array([0.1, -0.5, 0.2]))[0] == pytest.approx(-0.5)


# ---------- Outil durci d'E08 : des prix au rendement net, 500 dates régulières, 4 perturbations ----------

def chaine_rendements(calculs: dict):
    return lambda p: pd.DataFrame({k: rendements(appliquer(f(p), p["ret"]), p["ret"].values)[0]
                                   for k, f in calculs.items()}, index=p.index)


def test_outil_chaine_e04_jusqu_au_rendement_net(prix):
    r = verifier_anticipation(chaine_rendements(CALCULS), prix, chauffe=250)
    assert not r.fuite and not r.erreurs, str(r)


def test_du_test_outil_chaine_e04_fautifs(prix):
    r = verifier_anticipation(chaine_rendements(FAUTIFS), prix, chauffe=250)
    assert r.colonnes_fautives == set(FAUTIFS), str(r)
