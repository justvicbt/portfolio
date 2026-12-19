"""Tests du harnais anti-anticipation (outils/anticipation.py), exigés par le protocole E08."""
import numpy as np
import pandas as pd
import pytest

from outils.anticipation import (PERTURBATIONS, choisir_dates, perturber, verifier_anticipation,
                                 verifier_minimal)


@pytest.fixture
def donnees() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    ret = pd.Series(rng.normal(0.0003, 0.01, 400), index=pd.bdate_range("2020-01-01", periods=400))
    return pd.DataFrame({"ret": ret, "close": 100 * (1 + ret).cumprod()})


@pytest.mark.parametrize("mode", PERTURBATIONS)
def test_perturbation_ne_touche_que_le_futur(donnees, mode):
    T = donnees.index[200]
    p = perturber(donnees, T, mode, np.random.default_rng(1))
    pd.testing.assert_frame_equal(p.loc[:T], donnees.loc[:T])
    assert not np.allclose(p.loc[donnees.index > T, "close"], donnees.loc[donnees.index > T, "close"])


def test_du_test_shift_moins_un_signale_shift_plus_un_passe(donnees):
    assert verifier_anticipation(lambda d: d["ret"].shift(-1), donnees).fuite
    assert not verifier_anticipation(lambda d: d["ret"].shift(1), donnees).fuite


def test_dates_deterministes(donnees):
    a = choisir_dates(donnees.index, 50)
    assert a.equals(choisir_dates(donnees.index, 50)) and len(a) == 50
    assert choisir_dates(donnees.index[:30], 50).equals(donnees.index[:30])    # peu de dates : toutes
    r1 = verifier_minimal(lambda d: d["ret"].shift(-1), donnees, graine=3)
    r2 = verifier_minimal(lambda d: d["ret"].shift(-1), donnees, graine=3)
    assert r1.dates_fautives == r2.dates_fautives


def test_nan_a_la_meme_place_n_est_pas_une_fuite(donnees):
    assert not verifier_anticipation(lambda d: d["ret"].rolling(50).mean(), donnees, chauffe=0).fuite


def test_rapport_lisible(donnees):
    r = verifier_anticipation(lambda d: d["ret"].shift(1), donnees)
    assert "PAS une preuve" in str(r)


def test_calcul_qui_plante_sur_le_futur_perturbe_est_note_pas_une_fuite(donnees):
    def fragile(d):   # plante si les rendements de fin de série sont tous nuls (prix_constant)
        if (d["ret"].iloc[-20:] == 0).all():
            raise ValueError("variance nulle")
        return d["ret"].shift(1)
    r = verifier_anticipation(fragile, donnees)
    assert not r.fuite and r.erreurs and {m for _, m, _ in r.erreurs} == {"prix_constant"}
    assert "en erreur" in str(r)


def test_colonne_fautive_nommee(donnees):
    r = verifier_anticipation(lambda d: pd.DataFrame({"propre": d["ret"].shift(1),
                                                      "fautive": d["ret"].shift(-1)}), donnees)
    assert r.fuite and r.colonnes_fautives == {"fautive"} and "fautive" in str(r)
