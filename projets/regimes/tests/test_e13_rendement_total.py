"""Tests d'E13 (rendement total et cash rémunéré), sans données de test."""
import numpy as np
import pandas as pd

from experiences.e03_placebo import rendements
from experiences.e13_rendement_total import (PROTOCOLE, cash_aligne, comparer, lignes_rf, protocole_valide,
                                             rendements_avec_cash, statut_ic, verdict_h56)

FAUX = """,Mkt-RF,SMB,HML,RF
19841231,  ceci n'est pas lu , x, y, z
19850102,   -0.40,    0.10,    0.20,    0.034
19850103,   -0.10,    0.10,    0.20,    0.035
"""


def test_rf_ne_lit_rien_avant_1985():
    assert lignes_rf(FAUX) == [("19850102", "0.034"), ("19850103", "0.035")]


def test_rendements_avec_cash():
    pos, r, rf = np.array([0.0, 1.0, 0.5]), np.array([0.01, -0.02, 0.03]), np.array([0.001, 0.001, 0.002])
    attendu = pos * r + (1 - pos) * rf - np.abs(np.diff(pos, prepend=0.0)) * 0.001
    np.testing.assert_allclose(rendements_avec_cash(pos, r, rf)[0], attendu)
    np.testing.assert_allclose(rendements_avec_cash(pos, r, 0.0)[0], rendements(pos, r)[0])   # cash à 0 = E03


def test_cash_aligne_causal_et_compte_les_prolongations():
    rf = pd.Series([0.01, 0.02], index=pd.to_datetime(["2026-10-29", "2026-10-30"]))
    dates = pd.to_datetime(["2026-10-30", "2026-11-02", "2026-11-03"])
    c, n = cash_aligne(rf, dates)
    assert list(c) == [0.02, 0.02, 0.02] and n == 2


def test_statut_et_changements():
    assert statut_ic(0.01, 0.2) == "> 0" and statut_ic(-0.2, -0.01) == "< 0" and statut_ic(-0.1, 0.1) == "contient 0"
    ancien = pd.Series({"dd_ic_bas": -0.1, "dd_ic_haut": 0.2, "sh_ic_bas_20": -0.3, "sh_ic_haut_20": 0.1})
    pareil = {"dd_ic_bas": -0.05, "dd_ic_haut": 0.25, "sh_ic_bas_20": -0.2, "sh_ic_haut_20": 0.2}
    c = pd.DataFrame(comparer("SPX", "H9", "a", "b", pareil, ancien))
    assert len(c) == 3 and not c["change"].any() and verdict_h56(c) == "non réfutée"
    devient = dict(pareil, dd_ic_bas=0.01)                     # l'IC du drawdown exclut zéro : H9 change aussi
    c = pd.DataFrame(comparer("SPX", "H9", "a", "b", devient, ancien))
    assert c["change"].sum() == 2 and verdict_h56(c) == "réfutée"


def test_verrou_de_validation():
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("**Statut : validé par Victor le 20/12/2026.")
    assert PROTOCOLE.parent.exists()
