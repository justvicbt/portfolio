"""Tests anti-anticipation (principe non négociable du plan, section 8).

Méthode : on recalcule avec les données coupées à la date T et on vérifie qu'on retrouve la valeur
du calcul complet en T. Si le calcul complet donne autre chose, c'est qu'il a utilisé l'après-T.

Le dernier test vérifie que la méthode détecte bien une anticipation quand il y en a une
(décodage de Viterbi sur toute la série) : un test qui ne peut pas échouer ne prouve rien.
"""
import numpy as np
import pandas as pd
import pytest
from hmmlearn.hmm import GaussianHMM
from jumpmodels.jump import JumpModel

from experiences.e00_anticipation import backtest, hmm_filtre, standardiser, variables


@pytest.fixture(scope="module")
def rendements() -> pd.Series:
    """Deux régimes simulés : calme haussier et agité baissier, persistants."""
    rng = np.random.default_rng(1)
    n, etat, r = 1500, 0, []
    for _ in range(n):
        if rng.random() < 0.01:
            etat = 1 - etat
        r.append(rng.normal(0.0005, 0.008) if etat == 0 else rng.normal(-0.001, 0.025))
    return pd.Series(r, index=pd.bdate_range("2000-01-03", periods=n))


@pytest.fixture(scope="module")
def X(rendements) -> pd.DataFrame:
    Xb = variables(rendements)
    return standardiser(Xb, Xb.iloc[:600])


@pytest.fixture(scope="module")
def hmm(X) -> GaussianHMM:
    m = GaussianHMM(n_components=2, covariance_type="diag", n_iter=100, random_state=0)
    return m.fit(X.iloc[:600].values)


DATES = [700, 900, 1100, 1300]


def test_variables_sans_anticipation(rendements):
    complet = variables(rendements)
    for t in DATES:
        tronque = variables(rendements.iloc[: t + 1])
        pd.testing.assert_series_equal(tronque.iloc[-1], complet.loc[tronque.index[-1]], check_names=False)


def test_filtre_hmm_sans_anticipation(X, hmm):
    complet = hmm_filtre(hmm, X)
    for t in DATES:
        np.testing.assert_allclose(hmm_filtre(hmm, X.iloc[: t + 1])[-1], complet[t], atol=1e-10)


def test_jump_model_en_ligne_sans_anticipation(X, rendements):
    jm = JumpModel(n_components=2, jump_penalty=50.0, cont=False, random_state=0)
    jm.fit(X.iloc[:600], rendements.loc[X.index[:600]], sort_by="cumret")
    complet = np.asarray(jm.predict_online(X))
    for t in DATES:
        assert np.asarray(jm.predict_online(X.iloc[: t + 1]))[-1] == complet[t]


def test_backtest_decale_la_position():
    """Un signal connu à la clôture t ne doit toucher que le rendement de t+1."""
    idx = pd.bdate_range("2020-01-01", periods=5)
    ret = pd.Series([0.01, 0.02, -0.03, 0.04, 0.05], index=idx)
    signal = pd.Series([False, True, False, False, False], index=idx)
    r = backtest(signal, ret)
    assert r.iloc[1] == 0.0                       # signal du jour 1 pas encore actif le jour 1
    assert r.iloc[2] == pytest.approx(-0.03 - 0.001)   # actif le jour 2, coût d'entrée
    assert r.iloc[3] == pytest.approx(-0.001)          # sortie le jour 3, coût de sortie


def test_la_methode_detecte_une_anticipation(X, hmm):
    """Le Viterbi sur toute la série DOIT différer du Viterbi tronqué à au moins une date."""
    complet = hmm.predict(X.values)
    differences = sum(hmm.predict(X.iloc[: t + 1].values)[-1] != complet[t] for t in range(650, 1500, 7))
    assert differences > 0, "Le test de troncature n'a rien vu : il ne prouverait rien sur le reste."
