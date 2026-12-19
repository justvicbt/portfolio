"""Tests d'E05, sur données simulées uniquement : jamais sur la période de test (protocole non validé)."""
import numpy as np
import pandas as pd
import pytest

from experiences.audit_signaux import marche_simule
from experiences.e00_anticipation import DEBUT_TEST, DEBUT_TRAIN, FIN_TRAIN
from experiences.e03_placebo import rendements
from experiences.e04_reference import volatilite_20
from experiences.e05_couts_crise import (PROTOCOLE, multiplicateur, protocole_valide, soutient, verdict)
from outils.anticipation import verifier_anticipation


@pytest.fixture(scope="module")
def marche() -> pd.DataFrame:
    return marche_simule(graine=5)   # 1990-01-01 → 2010-04-23, entraînement 1990–2007


def test_multiplicateur_sans_anticipation_toutes_les_dates(marche):
    dates = marche.index[marche.index >= DEBUT_TEST]
    r = verifier_anticipation(lambda d: multiplicateur(d["ret"]), marche, dates=dates, max_dates=len(dates))
    assert not r.fuite and not r.erreurs and r.dates_testees == len(dates), str(r)


def test_du_test_centiles_sur_toute_la_serie_signales(marche):
    def fautif(d):   # centiles calculés sur TOUTE la série, test compris
        vol = volatilite_20(d["ret"])
        s75, s95 = vol.quantile([0.75, 0.95])
        return pd.Series(np.select([vol > s95, vol > s75], [4.0, 2.0], 1.0), index=d.index).shift(1)
    dates = marche.index[marche.index >= DEBUT_TEST]
    assert verifier_anticipation(fautif, marche, dates=dates, max_dates=len(dates)).fuite


def test_proportions_du_bareme_sur_l_entrainement(marche):
    m = multiplicateur(marche["ret"]).loc[DEBUT_TRAIN:FIN_TRAIN].iloc[21:]   # après la première fenêtre
    parts = m.value_counts(normalize=True)
    assert parts[1.0] == pytest.approx(0.75, abs=0.01)
    assert parts[2.0] == pytest.approx(0.20, abs=0.01)
    assert parts[4.0] == pytest.approx(0.05, abs=0.01)


def test_multiplicateur_utilise_la_veille():
    idx = pd.bdate_range("2007-01-01", periods=300)         # entraînement = 2007, choc en 2008 (hors centiles)
    ret = pd.Series(0.001 * np.sin(np.arange(300)), index=idx)
    choc = 280
    assert idx[choc] > pd.Timestamp(FIN_TRAIN)
    ret.iloc[choc:] = 0.2 * (-1) ** np.arange(300 - choc)
    m = multiplicateur(ret)
    assert m.iloc[choc] == 1 and m.iloc[choc + 1] == 4    # le jour du choc, le coût ne le connaît pas encore


def test_rendements_avec_cout_du_jour():
    pos = np.array([0.0, 1.0, 1.0, 0.5, 0.5])
    ret = np.array([0.01, -0.02, 0.03, 0.01, -0.01])
    cout = np.array([0.001, 0.002, 0.004, 0.001, 0.003])
    attendu = pos * ret - np.abs(np.diff(pos, prepend=0.0)) * cout
    np.testing.assert_allclose(rendements(pos, ret, cout)[0], attendu)


def test_regle_de_decision_cas_limites():
    assert soutient(0.05, 0.10)                           # ratio exactement 0,5 : soutient
    assert not soutient(0.049, 0.10)
    assert not soutient(0.05, 0.0) and not soutient(0.05, -0.02)   # pas de gain à 10 pb : contredit
    assert verdict([True] * 4 + [False]) == "non réfutée"
    assert verdict([True] * 3 + [False] * 2) == "non concluant"
    assert verdict([True] + [False] * 4) == "réfutée"


def test_verrou_de_validation():
    assert not protocole_valide("Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("Statut : validé par Victor le 19/12/2026.")
    assert PROTOCOLE.exists()
