"""Tests d'E35 (recalcul des IC), sur données simulées uniquement."""
import numpy as np
import pytest

from experiences.e35_recalcul import PROTOCOLE, ic_circulaire, ligne, protocole_valide, sharpe, statut
from experiences.e00_anticipation import ic_ecart_sharpe
import pandas as pd


def test_sharpe_comme_e00():
    rng = np.random.default_rng(0)
    x = rng.normal(0.0005, 0.01, (3, 500))
    attendu = x.mean(axis=1) / x.std(axis=1) * np.sqrt(252)
    np.testing.assert_allclose(sharpe(x), attendu)
    point, _, _ = ic_ecart_sharpe(pd.Series(x[0]), pd.Series(x[1]))
    assert point == pytest.approx(sharpe(x[0][None, :])[0] - sharpe(x[1][None, :])[0])


def test_ic_circulaire_et_basique():
    rng = np.random.default_rng(1)
    r1, r2 = rng.normal(0.0006, 0.01, 1500), rng.normal(0.0002, 0.01, 1500)
    d = ic_circulaire(r1, r2, sharpe, 20, 400, 7)
    assert d["bas"] < d["point"] < d["haut"]
    assert d["basique_bas"] == pytest.approx(2 * d["point"] - d["haut"])
    assert d["basique_haut"] == pytest.approx(2 * d["point"] - d["bas"])
    assert ic_circulaire(r1, r1.copy(), sharpe, 20, 50, 7)["haut"] == 0      # mêmes séries : écart nul


def test_statuts_et_garde_fou():
    assert statut(0.1, 0.3) == "> 0" and statut(-0.3, -0.1) == "< 0" and statut(-0.1, 0.1) == "contient 0"
    nouveau = {"point": 0.05, "bas": 0.01, "haut": 0.09, "moyenne_boot": 0.05, "mediane_boot": 0.05,
               "basique_bas": 0.01, "basique_haut": 0.09}
    l = ligne("EXX", "M", "a − b", "Sharpe", 20, (-0.02, 0.10), (-0.02, 0.10), nouveau)
    assert l["statut_avant"] == "contient 0" and l["statut_apres"] == "> 0" and l["change"]
    with pytest.raises(AssertionError):                                        # l'ancien schéma doit redonner le publié
        ligne("EXX", "M", "a − b", "Sharpe", 20, (-0.02, 0.10), (-0.03, 0.10), nouveau)


def test_verrou():
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("**Statut : validé par Victor le 22/12/2026.")
