"""Tests de l'e-processus de calibration (outils/surveillance.py, NP-20), sur données simulées."""
import numpy as np
import pytest

from outils.surveillance import M0, MISES, e_processus, premiere_alerte, z_carre


def test_une_seule_mise_egale_le_produit():
    z2 = np.array([0.5, 2.0, 1.0, 3.0])
    e = e_processus(z2, m0=1.0, mises=(0.3,))
    np.testing.assert_allclose(e, np.cumprod(1 + 0.3 * (z2 - 1.0)))


def test_mises_valides_et_nan_neutre():
    assert all(0 < l < 1 / M0 for l in MISES)
    e = e_processus(np.array([np.nan, np.nan]))
    np.testing.assert_allclose(e, [1.0, 1.0])


def test_borne_de_ville_a_la_frontiere():
    rng = np.random.default_rng(0)
    alertes = [premiere_alerte(e_processus(M0 * rng.standard_normal(1500) ** 2)) for _ in range(1500)]
    assert np.mean([a is not None for a in alertes]) <= 0.06


def test_du_test_une_sous_estimation_nette_est_detectee():
    rng = np.random.default_rng(1)
    alertes = [premiere_alerte(e_processus(2.0 * rng.standard_normal(1500) ** 2)) for _ in range(200)]
    assert np.mean([a is not None for a in alertes]) > 0.95


def test_z_carre():
    assert z_carre([0.5], [0.01], 0.1268)[0] == pytest.approx((0.5 * 0.01 / (0.1268 / np.sqrt(252))) ** 2)
