"""Tests du simulateur du test final (E45c) : pertes impossibles, chocs recentrés, anciens mondes inchangés, règles de puissance, D19."""
import numpy as np
import pandas as pd
import pytest

from experiences import e21_choc_protection as e21
from experiences import e45_intervalle_final as e45
from experiences import e45c_simulateur_final as e45c
from experiences import simulateur_final as final

EXPLOSIF = {"mu": 0.0, "omega": 5e-6, "alpha": 0.12, "beta": 0.875, "gamma": 0.0}       # persistance de 0,995, comme le KOSPI


def test_du_test_aucune_perte_de_plus_de_100_pct():
    """Mêmes paramètres explosifs, mêmes tirages : l'ancien simulateur descend sous −100 %, le corrigé jamais."""
    z = np.random.default_rng(0).standard_t(4, 5000)
    par = EXPLOSIF | {"residus": (z - z.mean()) / z.std()}
    vieux, neuf = e21.simuler(par, 5000, 50, np.random.default_rng(1)), final.simuler(par, 5000, 50, np.random.default_rng(1))
    assert vieux.min() < -1 and neuf.min() > -1 and np.isfinite(np.log1p(neuf)).all()
    np.testing.assert_allclose(np.log1p(neuf), vieux, rtol=1e-6)


def test_ajustement_sur_les_rendements_logarithmiques_et_chocs_recentres():
    vrai = {"mu": -0.0003, "omega": 2e-6, "alpha": 0.05, "beta": 0.88, "gamma": 0.10}
    rng = np.random.default_rng(3)
    r = np.expm1(e21.simuler(vrai, 20000, 1, rng, rng.standard_normal((1, 20000))))[0]
    p = final.ajuster(r, True)
    assert p["residus"].mean() == pytest.approx(0, abs=1e-12) and p["residus"].std() == pytest.approx(1)
    assert p["beta"] == pytest.approx(0.88, abs=0.03) and p["gamma"] == pytest.approx(0.10, abs=0.03) and p["mu"] == pytest.approx(vrai["mu"], abs=2e-4)
    assert final.simuler(p, 400, 400, rng, echelle=1.5).std() == pytest.approx(1.5 * final.simuler(p, 400, 400, rng).std(), rel=0.15)


def test_anciens_mondes_inchanges(monkeypatch):
    r = np.random.default_rng(4).normal(0.0003, 0.01, 3000)
    monkeypatch.setattr(e45, "entrainement", lambda m: (r, 0.12, e21.ajuster(r, False), e21.ajuster(r, True)))
    e45.entrainement_corrige.cache_clear()
    a, b = e45.simuler("GJR", "x", 300, 2, np.random.default_rng(5))[0], e45.simuler("GJR corrigé", "x", 300, 2, np.random.default_rng(5))[0]
    np.testing.assert_array_equal(a, e21.simuler(e21.ajuster(r, True), 300, 2, np.random.default_rng(5)))
    assert not np.array_equal(a, b) and np.corrcoef(a[0], b[0])[0, 1] > 0.99
    e45.entrainement_corrige.cache_clear()


def test_passe_les_trois_regles_et_seuils_par_histoire():
    x = np.random.default_rng(6).normal(0.01, 0.03, 20000)
    d = pd.DataFrame({"moyenne": x, "moyenne_sans_frais": x + 0.02})
    s, sf, haut = d.moyenne.quantile(0.05), d.moyenne_sans_frais.quantile(0.05), d.moyenne + 0.05
    f = e45c.passe(d, s, sf, None, haut=haut)
    assert f["moyenne_seule"] == pytest.approx(0.05, abs=0.002) and f["regle"] <= f["moyenne_seule"] and f["regle_et_intervalle"] <= f["regle"]
    assert e45c.passe(d, s, sf, float(d.moyenne.mean()), 1.0, haut) == pytest.approx(f, abs=1e-4)           # viser la moyenne du monde ne change rien
    assert set(e45c.passe(d, s, sf, -1.0, 1.5, haut).values()) == {1.0}
    assert e45c.passe(d, 0.5, 0.5, 0.0, 1.0, haut)["moyenne_seule"] > 0.99 > e45c.passe(d, 0.5, 0.5, 0.0, 1.0, haut)["regle"]   # la règle exige un effet négatif
    moitie = pd.Series(np.where(np.arange(len(d)) % 2, 9.0, -9.0))
    assert e45c.passe(d, moitie, moitie, None, haut=haut)["moyenne_seule"] == pytest.approx(0.5)


def test_fausse_reserve_de_bout_en_bout(monkeypatch):
    monkeypatch.setattr(e45c, "N_NULS", 6)
    monkeypatch.setattr(e45c.e48, "RESERVES", {k: (*v[:3], 6000) for k, v in e45c.e48.RESERVES.items()})
    r = np.random.default_rng(7).normal(0.0002, 0.011, 4000)
    monkeypatch.setattr(e45, "entrainement", lambda m: (r, 0.12, None, None))
    e45.entrainement_corrige.cache_clear()
    d = next(x for i in range(5) if (x := e45c.fausse_reserve("GJR agité corrigé", (1, i))))
    e45.entrainement_corrige.cache_clear()
    assert d["n"] >= 3 and d["moyenne_sans_frais"] > d["moyenne"] and d["blocs_bas"] <= d["moyenne"] <= d["blocs_haut"] and np.isfinite([d["seuil"], d["seuil_sans_frais"]]).all()
