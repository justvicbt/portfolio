"""Tests d'E44 (comparaison à exposition égale), sur données simulées."""
import numpy as np
import pandas as pd
import pytest

import experiences.e44_exposition_egale as e44
from experiences.e20_deux_vitesses import nets


def panneau_simule(regle, graine=0, T=1500, M=7):
    """`regle(pos, ret)` donne la position de la variante à partir de celle du ciblage."""
    rng = np.random.default_rng(graine)
    idx = pd.bdate_range("2008-01-01", periods=T)
    out = {k: {} for k in ("var", "std", "expo_var", "expo_std")}
    for m in range(M):
        ret = pd.Series(rng.normal(0.0002, 0.012, T), index=idx)
        pos = pd.Series(np.clip(0.8 + 0.2 * np.sin(np.arange(T) / 40 + m), 0, 1), index=idx)
        v = regle(pos, ret)
        for k, x in (("var", nets(v, ret)), ("std", nets(pos, ret)), ("expo_var", v), ("expo_std", pos)):
            out[k][m] = x
    return {k: pd.DataFrame(x) for k, x in out.items()}


def test_variante_qui_ne_fait_que_reduire_a_un_ecart_nul():
    """Test du test : « ciblage × 0,7 » gagne en CDaR brute mais rien à exposition égale."""
    r = e44.comparer(panneau_simule(lambda p, _: 0.7 * p), n=50)
    assert r["ecart_cdar_brut"] > 0.01 and r["gain_prudence_seule"] == pytest.approx(r["ecart_cdar_brut"])
    assert r["ecart_cdar"] == pytest.approx(0.0, abs=1e-12) and r["k_min"] == pytest.approx(0.7) == r["k_max"]


def test_un_vrai_timing_est_vu_a_exposition_egale():
    """Une variante qui évite (en trichant) la moitié des jours de forte baisse gagne aussi à exposition égale."""
    r = e44.comparer(panneau_simule(lambda p, ret: p.where(ret > -0.012, 0.3 * p)), n=200)
    assert r["ecart_cdar"] > 0 and r["ic_bas"] > 0


def test_expositions_egalisees_par_marche():
    p = panneau_simule(lambda pos, ret: pos.where(np.arange(len(pos)) % 5 > 0, 0.2))
    np.testing.assert_allclose((p["expo_std"] * e44.facteurs(p)).mean(), p["expo_var"].mean())


def test_verdicts_et_verrou():
    assert e44.verdict(0.01, 0.05) == "démontrée" and e44.verdict(-0.05, -0.01) == "contredite"
    assert e44.verdict(-0.02, 0.034) == "non démontrée, effet inférieur à 3.4 pt"
    assert not e44.protocole_valide("**Statut : en attente de la validation finale de Victor.")
