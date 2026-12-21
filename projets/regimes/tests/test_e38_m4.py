"""Tests d'E38 (cas M4) et de la gravité par métrique, sur données simulées."""
import numpy as np
import pandas as pd
import pytest

import experiences.e38_m4 as e38
from experiences.e08_harnais import marche_simule
from outils.anticipation import gravite_par_metrique, verifier_anticipation, version_temps_reel


def donnees(g=0, n=1300):
    return marche_simule(g, n=n)[["ret", "close"]]


def test_m4_fuit_et_la_version_propre_non():
    d = donnees()
    assert verifier_anticipation(e38.m4_fuyant, d, chauffe=500, max_dates=30).fuite
    assert not verifier_anticipation(e38.m4_propre, d, chauffe=500, max_dates=30).fuite


def test_version_temps_reel_d_un_signal_propre_egale_le_complet():
    d = donnees()
    dates = e38.debuts_de_mois(d.index, 500)
    reel = version_temps_reel(e38.m4_propre, d, dates)
    complet = e38.m4_propre(d)
    np.testing.assert_allclose(reel.loc[dates].to_numpy(), complet.loc[dates].to_numpy())


def test_gravite_nulle_pour_un_signal_propre_et_sharpe_insensible_a_une_constante():
    d = donnees()
    dates = e38.debuts_de_mois(d.index, 500)
    g = gravite_par_metrique(e38.m4_propre, d, dates, e38.METRIQUES)
    assert all(abs(v[2]) < 1e-6 for v in g.values())
    x = d["ret"].iloc[500:]
    assert e38.sharpe(3 * x, None) == pytest.approx(e38.sharpe(x, None))


def test_decision_et_verrou():
    t = pd.DataFrame([{"cas": "M4", "fuite_vue": True, "Sharpe_ecart": 0.01, "drawdown maximal (pt)_ecart": -5.0,
                       "alpha annuel_ecart": 0.02}, {"cas": "propre", "fuite_vue": False, "Sharpe_ecart": 0.0,
                       "drawdown maximal (pt)_ecart": 0.0, "alpha annuel_ecart": 0.0}])
    assert e38.decider(t).startswith("H75 démontrée")
    assert not e38.protocole_valide("**Statut : en attente de la validation finale de Victor.")
