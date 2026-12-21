"""Tests d'E39 (scénarios transplantés), sur données simulées uniquement."""
import numpy as np
import pandas as pd
import pytest

import experiences.e39_scenarios as e39
from experiences.e11_forward import SEUIL_ARRET, poids_forward, portefeuille


def clotures(n=400, graine=0):
    r = np.random.default_rng(graine).normal(0.0004, 0.01, n)
    return pd.Series(100 * np.cumprod(1 + r), index=pd.bdate_range("2025-06-02", periods=n))


def test_transplanter_echelle_et_dates():
    close = clotures()
    scen = pd.Series([-0.02, 0.01, -0.03], index=pd.bdate_range("2008-01-02", periods=3))
    ext = e39.transplanter(close, scen, 0.5)
    assert len(ext) == len(close) + 3 and ext.index.is_monotonic_increasing and ext.index[-3] > close.index[-1]
    np.testing.assert_allclose(ext.iloc[-3:].pct_change().iloc[1:].to_numpy(), [0.005, -0.015])


def test_un_krach_transplante_declenche_l_arret():
    close = clotures()
    krach = pd.Series(np.r_[np.full(10, -0.04), np.zeros(30)], index=pd.bdate_range("2008-10-01", periods=40))
    ext = e39.transplanter(close, krach, 1.0)
    debut = close.index[-5]
    pf = portefeuille(poids_forward(ext), ext, debut)
    m = e39.mesures(pf, ext.index[len(close)], ext.loc[close.index[-1]:])
    assert m["perte_max_buy_and_hold"] < -0.3 and m["perte_max_strategie"] > m["perte_max_buy_and_hold"]
    assert m["seance_arret"] is not None and m["pire_semaine"] < -0.05


def test_du_test_un_scenario_calme_ne_declenche_rien():
    close = clotures()
    calme = pd.Series(np.full(40, 0.0005), index=pd.bdate_range("2017-01-02", periods=40))
    ext = e39.transplanter(close, calme, 1.0)
    pf = portefeuille(poids_forward(ext), ext, close.index[-5])
    m = e39.mesures(pf, ext.index[len(close)], ext.loc[close.index[-1]:])
    assert m["seance_arret"] is None and m["perte_max_buy_and_hold"] == pytest.approx(0.0, abs=1e-12)


def test_verrou_et_plages():
    assert not e39.protocole_valide("**Statut : en attente de la validation finale de Victor.")
    for m, d, f in e39.SCENARIOS.values():
        assert m in ("N225", "SPX", "FTSE", "HSI") and d < f


def test_avenant_verrouille_separement():
    assert e39.AVENANT.name == "E39b_scenarios_cible.md" and e39.AVENANT != e39.PROTOCOLE
