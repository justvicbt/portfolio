"""Tests des mesures sur plusieurs épisodes et de la puissance (NP-04), sur séries construites à la main."""
import numpy as np
import pytest

from experiences.e04_reference import GRAINE, N_BOOT, drawdown_max, ic_ecart_drawdown
from outils.puissance import indices_bootstrap, indices_bootstrap_ancien, mde_bootstrap, mde_depuis_ic, puissance_prudente
from outils.risque import cdar, ced, cvar, drawdowns, duree_sous_eau, ulcer

R = np.array([0.10, -0.50, 1.00, -0.10, 0.05])     # valeurs 1,1 ; 0,55 ; 1,1 ; 0,99 ; 1,0395


def test_drawdowns_a_la_main():
    np.testing.assert_allclose(drawdowns(R), [0, -0.5, 0, -0.1, 1.0395 / 1.1 - 1])
    assert drawdowns([-0.2])[0] == pytest.approx(-0.2)          # le départ compte comme un plus haut


def test_cdar_bornes_et_valeur():
    assert cdar(R, 0.99) == pytest.approx(-0.5)                  # α → 1 : drawdown maximal
    assert cdar(R, 0.0) == pytest.approx(drawdowns(R).mean())    # α = 0 : drawdown moyen
    assert cdar(R, 0.6) == pytest.approx((-0.5 - 0.1) / 2)       # k = ⌈0,4 × 5⌉ = 2 pires


def test_ulcer_duree_cvar():
    dd = drawdowns(R)
    assert ulcer(R) == pytest.approx(np.sqrt(np.mean(dd ** 2)))
    assert duree_sous_eau(R) == 2                                # jours 4 et 5 sous le plus haut
    assert duree_sous_eau([0.01, 0.02]) == 0
    assert cvar(R, 0.6) == pytest.approx((-0.5 - 0.1) / 2)


def test_ced_fenetres():
    r = np.array([0.0, -0.5, 0.0, 0.0, -0.1, 0.0])
    # fenêtres de 3 jours : drawdowns maximaux −0,5, −0,5, −0,1, −0,1
    assert ced(r, alpha=0.75, horizon=3) == pytest.approx(-0.5)  # k = 1
    assert ced(r, alpha=0.0, horizon=3) == pytest.approx((-0.5 - 0.5 - 0.1 - 0.1) / 4)
    with pytest.raises(ValueError):
        ced(r, horizon=10)


def test_vectorise_comme_ligne_par_ligne():
    rng = np.random.default_rng(1)
    m = rng.normal(0, 0.01, (4, 300))
    np.testing.assert_allclose(cdar(m), [cdar(x) for x in m])
    np.testing.assert_allclose(ulcer(m), [ulcer(x) for x in m])
    np.testing.assert_allclose(drawdowns(m).min(axis=1), drawdown_max(m), atol=1e-12)   # comme E04


def test_mde_depuis_ic():
    assert mde_depuis_ic(3.92) == pytest.approx(1.96 + 0.8416, abs=1e-3)   # erreur type 1
    assert mde_depuis_ic(33) == pytest.approx(23.6, abs=0.1)              # E10, TSX


def test_ancienne_version_identique_a_e04():
    rng = np.random.default_rng(7)
    r1, r2 = rng.normal(0.0004, 0.01, 1200), rng.normal(0.0003, 0.012, 1200)
    idx = indices_bootstrap_ancien(len(r1), 250, N_BOOT, np.random.default_rng(GRAINE))
    ecarts = drawdown_max(r1[idx]) - drawdown_max(r2[idx])
    _, bas, haut = ic_ecart_drawdown(r1, r2)
    assert np.quantile(ecarts, 0.025) == bas and np.quantile(ecarts, 0.975) == haut


def test_bootstrap_stationnaire_longueur_moyenne():
    idx = indices_bootstrap(5000, 50, 2, np.random.default_rng(3), stationnaire=True)
    ruptures = (np.diff(idx, axis=1) != 1).mean()
    assert ruptures == pytest.approx(1 / 50, rel=0.25)          # nouveau bloc ≈ 1 jour sur 50
    assert idx.min() >= 0 and idx.max() < 5000


def test_mde_bootstrap_detecte_un_gros_ecart_pas_un_nul():
    rng = np.random.default_rng(5)
    r = rng.normal(0.0003, 0.01, 2000)
    m = mde_bootstrap(r, r, cdar, bloc=60, n=200)
    assert m["ecart"] == 0 and m["erreur_type"] == 0            # même série : aucun écart possible
    m2 = mde_bootstrap(0.5 * r, r, cdar, bloc=60, n=200)
    assert m2["ecart"] > 0 and m2["mde"] > 0


def test_blocs_circulaires_frequence_uniforme_et_dernier_jour_tire():
    """FAI-24 : chaque jour doit être tiré aussi souvent, bords compris (blocs circulaires, Politis-Romano 1992)."""
    T, n = 1000, 4000
    for bloc in (60, 250):
        idx = indices_bootstrap(T, bloc, n, np.random.default_rng(1))
        assert idx.shape == (n, T) and idx.min() >= 0 and idx.max() < T
        f = np.bincount(idx.ravel(), minlength=T)
        assert f[-1] > 0 and f[0] > 0
        attendu = n                                  # n × T tirages répartis sur T jours
        assert np.abs(f / attendu - 1).max() < 0.15  # erreur d'échantillonnage seulement


def test_du_test_l_ancienne_version_sous_pondere_les_bords():
    T, n = 1000, 4000
    f = np.bincount(indices_bootstrap_ancien(T, 250, n, np.random.default_rng(1)).ravel(), minlength=T)
    assert f[-1] == 0 and f[0] < 0.05 * f[T // 2]


def test_longueur_dans_les_deux_modes():
    from outils.puissance import indices_bootstrap
    for stat in (False, True):
        idx = indices_bootstrap(100, 30, 4, np.random.default_rng(0), stationnaire=stat, longueur=250)
        assert idx.shape == (4, 250) and idx.min() >= 0 and idx.max() < 100
    # défaut inchangé : mêmes indices qu'avant l'option (même graine)
    a = indices_bootstrap(100, 30, 4, np.random.default_rng(1))
    b = indices_bootstrap(100, 30, 4, np.random.default_rng(1), longueur=100)
    np.testing.assert_array_equal(a, b)


def test_mde_bootstrap_ancien_reproduit_le_schema_publie():
    """E12 (mode « puissance ») doit redonner son MDE publié : même tirage que l'ancien schéma."""
    rng = np.random.default_rng(4)
    r1, r2 = rng.normal(0.0004, 0.01, 1500), rng.normal(0.0003, 0.012, 1500)
    m = mde_bootstrap(r1, r2, cdar, bloc=250, n=300, graine=7, ancien=True)
    idx = indices_bootstrap_ancien(1500, 250, 300, np.random.default_rng(7))
    assert m["erreur_type"] == float(np.std(cdar(r1[idx]) - cdar(r2[idx]), ddof=1))
    assert mde_bootstrap(r1, r2, cdar, bloc=250, n=300, graine=7)["erreur_type"] != m["erreur_type"]


def test_puissance_prudente():
    """Un effet égal au MDE a 80 % de puissance ; la règle 1,5 n'en garantissait que 46 % (FAI-38) ; E22 et E20."""
    from outils.puissance import facteur_mde
    assert puissance_prudente(facteur_mde(), 1.0, 1, 1) == pytest.approx(0.80)
    assert puissance_prudente(facteur_mde() / 1.5, 1.0, 1, 1) == pytest.approx(0.46, abs=0.005)
    assert puissance_prudente(4.8, 1.5) == pytest.approx(0.19, abs=0.005)
    assert puissance_prudente(-18.5, 3.8) == pytest.approx(0.37, abs=0.005)
