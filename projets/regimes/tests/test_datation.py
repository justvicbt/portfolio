"""Tests de la datation de Pagan et Sossounov (outils/datation.py)."""
import numpy as np
import pandas as pd
import pytest

import outils.datation as dat


def serie(valeurs):
    return pd.Series(np.exp(np.asarray(valeurs, dtype=float)), index=pd.date_range("1990-01-31", periods=len(valeurs), freq="ME"))


def test_alternance_et_cycle_simple():
    # montée de 24 mois, baisse de 12, montée de 24 : un pic et un creux
    lp = np.r_[np.linspace(0, 0.6, 24), np.linspace(0.6, 0.2, 12)[1:], np.linspace(0.2, 0.9, 24)[1:]]
    t = dat.dater(serie(lp))
    assert [k for _, k in t] == ["P", "C"] and t[0][0] == serie(lp).index[23]
    assert all(a[1] != b[1] for a, b in zip(t, t[1:]))


def test_phase_courte_retiree_sauf_si_20_pour_cent():
    base = np.r_[np.linspace(0, 0.5, 30), np.linspace(0.5, 0.45, 3)[1:], np.linspace(0.45, 1.0, 30)[1:]]
    assert dat.dater(serie(base)) == []                                  # baisse de 2 mois et 5 % : pas une phase
    krach = np.r_[np.linspace(0, 0.5, 30), np.linspace(0.5, 0.2, 3)[1:], np.linspace(0.2, 1.0, 30)[1:]]
    assert [k for _, k in dat.dater(serie(krach))] == ["P", "C"]          # baisse de 26 % en 2 mois : gardée


def test_pas_de_tournant_pres_des_bords():
    lp = np.r_[np.linspace(0, -0.5, 4), np.linspace(-0.5, 1.0, 40)[1:]]   # creux au 4e mois
    assert dat.dater(serie(lp)) == []


def test_baisses():
    t = [(pd.Timestamp("2000-03-31"), "P"), (pd.Timestamp("2002-09-30"), "C"), (pd.Timestamp("2007-10-31"), "P")]
    assert dat.baisses(t) == [(pd.Timestamp("2000-03-31"), pd.Timestamp("2002-09-30"))]


def sp500_1985_1997():
    try:
        from experiences.e09_replication import charger_marche
        return dat.prix_mensuels(charger_marche("SPX")["close"].loc[:"1997-05-31"])
    except Exception:
        pytest.skip("données du S&P 500 absentes")


PUBLIE = ["1987/08 P", "1987/11 C", "1990/05 P", "1990/10 C", "1994/01 P", "1994/06 C"]   # tableau II


def test_retrouve_le_tableau_II_de_pagan_sossounov():
    t = dat.dater(sp500_1985_1997())
    assert [f"{d:%Y/%m} {k}" for d, k in t] == PUBLIE


def test_du_test_sans_l_exception_des_20_pour_cent_1987_disparait(monkeypatch):
    monkeypatch.setattr(dat, "HAUSSE", np.inf)
    monkeypatch.setattr(dat, "BAISSE", -np.inf)
    t = [f"{d:%Y/%m} {k}" for d, k in dat.dater(sp500_1985_1997())]
    assert "1987/08 P" not in t and t != PUBLIE
