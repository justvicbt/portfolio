"""Tests de NP-28 sur données simulées : ratio de variance, autocorrélation à horizon, lecture de Kaminski-Lo."""
import inspect

import numpy as np
import pytest

import experiences.np28_autocorrelation as np28


def ar1(n, rho, rng, sigma=0.01):
    e = rng.normal(0, sigma, n)
    x = np.empty(n); x[0] = e[0]
    for t in range(1, n):
        x[t] = rho * x[t - 1] + e[t]
    return x


def test_ratio_variance_taille_sous_marche_aleatoire():
    rng = np.random.default_rng(0)
    z = np.array([np28.ratio_variance(rng.normal(0, 0.01, 4500), 20)[1] for _ in range(300)])
    assert 0.02 <= (np.abs(z) > 1.96).mean() <= 0.09


def test_ratio_variance_robuste_a_l_heteroscedasticite():
    rng = np.random.default_rng(1)
    vol = np.repeat(rng.choice([0.005, 0.02], size=90), 50)               # volatilité par paliers
    z = np.array([np28.ratio_variance(rng.normal(0, 1, 4500) * vol, 20)[1] for _ in range(300)])
    assert (np.abs(z) > 1.96).mean() <= 0.10


def test_du_test_le_ratio_voit_momentum_et_retour_a_la_moyenne():
    rng = np.random.default_rng(2)
    vr_p, z_p = np28.ratio_variance(ar1(4500, 0.2, rng), 20)
    vr_n, z_n = np28.ratio_variance(ar1(4500, -0.2, rng), 20)
    assert z_p > 1.96 and z_n < -1.96
    assert np28.ratio_variance(rng.normal(0, 0.01, 4500), 1)[0] == pytest.approx(1.0)


def test_ratio_variance_valeur_theorique_ar1():
    rng, rho, q = np.random.default_rng(5), 0.1, 20
    theorie = 1 + 2 * sum((1 - j / q) * rho ** j for j in range(1, q))
    vr = np.mean([np28.ratio_variance(ar1(4500, rho, rng), q)[0] for _ in range(60)])
    assert vr == pytest.approx(theorie, abs=0.03)


def test_autocorrelation_horizon_retrouve_un_ar1_par_blocs():
    rng = np.random.default_rng(3)
    R = ar1(400, 0.6, rng, sigma=0.05)
    r = np.repeat((1 + R) ** (1 / 20) - 1, 20)                            # chaque bloc de 20 j a le rendement R
    a = np28.autocorrelation_horizon(r, 20)
    assert a["n"] == 400 and a["rho_bas"] < 0.6 < a["rho_haut"]
    b = np28.autocorrelation_horizon(rng.normal(0.0003, 0.01, 8000), 20)
    assert b["rho_bas"] < 0 < b["rho_haut"]


def test_lecture_kaminski_lo():
    assert np28.lecture_kaminski_lo(-0.05, 0.1).startswith("ρ ≤ 0")
    assert np28.lecture_kaminski_lo(0.2, 0.1).startswith("ρ ≥ Sharpe")
    assert np28.lecture_kaminski_lo(0.05, 0.1).startswith("0 < ρ")
    assert np28.lecture_kaminski_lo(-0.2, -0.05).startswith("prime ≤ 0")         # Nikkei 1990–2007
    assert np28.lecture_kaminski_lo(0.3, -0.05).startswith("prime ≤ 0")


def test_part_sous_tendance():
    assert np28.part_sous_tendance(np.full(1000, 0.001)) == 0.0
    assert np28.part_sous_tendance(np.full(1000, -0.001)) == 1.0


def test_entrainement_seulement():
    src = inspect.getsource(np28.main)
    assert '.loc[:FIN_TRAIN]' in src and "FIN_TEST" not in src and "FIN_E09" not in src
