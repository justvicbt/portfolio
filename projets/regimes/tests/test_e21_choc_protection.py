"""Tests d'E21 sur données simulées : GARCH et GJR, épisodes, grappes, verdicts."""
import numpy as np
import pandas as pd
import pytest

import experiences.e21_choc_protection as e21


def boucle(r, mu, omega, alpha, gamma, beta):
    e = r - mu
    s2 = np.empty(len(r)); s2[0] = e.var()
    for t in range(1, len(r)):
        s2[t] = omega + (alpha + gamma * (e[t - 1] < 0)) * e[t - 1] ** 2 + beta * s2[t - 1]
    return s2


def test_variances_filtre_egale_boucle():
    r = np.random.default_rng(0).normal(0, 0.01, 500)
    np.testing.assert_allclose(e21.variances(r, 0.0002, 2e-6, 0.05, 0.1, 0.88), boucle(r, 0.0002, 2e-6, 0.05, 0.1, 0.88))


def nll(r, p):
    s2 = e21.variances(r, p["mu"], p["omega"], p["alpha"], p["gamma"], p["beta"])
    return 0.5 * np.sum(np.log(s2) + (r - p["mu"]) ** 2 / s2)


@pytest.mark.parametrize("graine", [2, 7, 11])
def test_gjr_atteint_le_maximum_de_vraisemblance(graine):
    vrai = {"mu": 0.0004, "omega": 2e-6, "alpha": 0.03, "gamma": 0.12, "beta": 0.88,
            "residus": np.random.default_rng(1).standard_normal(20000)}
    r = e21.simuler(vrai, 8000, 1, np.random.default_rng(graine))[0]
    est = e21.ajuster(r, gjr=True)
    assert nll(r, est) <= nll(r, vrai) + 0.5                  # l'estimateur fait au moins aussi bien que la vérité
    assert est["gamma"] == pytest.approx(0.12, abs=0.06) and est["beta"] == pytest.approx(0.88, abs=0.05)
    assert e21.ajuster(r, gjr=False)["gamma"] == 0.0


def test_du_test_garch_symetrique_donne_gamma_faible():
    vrai = {"mu": 0.0004, "omega": 2e-6, "alpha": 0.08, "gamma": 0.0, "beta": 0.88,
            "residus": np.random.default_rng(3).standard_normal(20000)}
    r = e21.simuler(vrai, 8000, 1, np.random.default_rng(4))[0]
    assert e21.ajuster(r, gjr=True)["gamma"] < 0.05


def test_episodes_sur_un_krach_simule():
    rng = np.random.default_rng(5)
    r = np.r_[rng.normal(0.0008, 0.008, 700), rng.normal(-0.006, 0.03, 60), rng.normal(0.0008, 0.008, 700)]
    ret = pd.Series(r, index=pd.bdate_range("2000-01-03", periods=len(r)))
    ep = e21.episodes(ret, cible=0.15)
    assert len(ep) >= 1
    krach = ep.loc[ep.perte_bh.idxmin()]
    assert krach.choc > 1.5 and krach.perte_bh < -0.1 and 0 < krach.part_evitee < 1


def test_grappes_par_creux_proches():
    ep = pd.DataFrame({"creux": pd.to_datetime(["2008-11-30", "2009-01-31", "2011-09-30", "2020-03-31"])})
    g = e21.clusters(ep)
    assert g[0] == g[1] and len(set(g)) == 3


def test_verdicts_et_verrou():
    assert e21.verdicts(0.5, 0.3, 0.6) == ("H57 v2 démontrée", "H57 v3 démontrée : le nul GJR (effet de levier) suffit")
    assert e21.verdicts(0.7, 0.3, 0.6)[1].startswith("H57 v3 contredite")
    assert e21.verdicts(0.2, 0.3, 0.6) == ("H57 v2 non démontrée", "H57 v3 sans objet (le nul GARCH suffit)")
    assert not e21.protocole_valide("**Statut : en attente de la validation finale de Victor.")


def test_nul_garde_les_chocs_communs():
    """Les innovations des marchés sont tirées aux mêmes dates : les rendements simulés restent corrélés."""
    rng = np.random.default_rng(8)
    idx = pd.bdate_range("1995-01-02", periods=1500)
    commun = rng.standard_normal(1500)
    series = {m: (pd.Series(0.0003 + 0.01 * (0.8 * commun + 0.6 * rng.standard_normal(1500)), index=idx), 0.15)
              for m in ("A", "B")}
    pars = {m: e21.ajuster(r.to_numpy(), False) for m, (r, _) in series.items()}
    tir = rng.integers(0, 1500, size=(1, 1500))
    za, zb = pars["A"]["residus"][tir], pars["B"]["residus"][tir]
    ra, rb = e21.simuler(pars["A"], 1500, 1, rng, za)[0], e21.simuler(pars["B"], 1500, 1, rng, zb)[0]
    assert np.corrcoef(ra, rb)[0, 1] > 0.5
