"""Tests d'E14 (test conjoint multi-marchés), sur données simulées uniquement."""
import numpy as np
import pandas as pd

from experiences.e09_replication import VOL
from experiences.e10_jm_vol import JMVOL
from experiences.e14_conjoint import (PROTOCOLE, bootstrap_conjoint, ecart_moyen, panneau, protocole_valide,
                                      verdict)
from outils.risque import cdar


def test_panneau_calendrier_commun_et_feries_a_zero():
    a = pd.DataFrame({VOL: [0.01, 0.02], JMVOL: [0.0, 0.01]}, index=pd.to_datetime(["2020-01-02", "2020-01-03"]))
    b = pd.DataFrame({VOL: [0.03], JMVOL: [0.02]}, index=pd.to_datetime(["2020-01-03"]))
    p = panneau({"A": a, "B": b})
    assert list(p[VOL].index) == list(pd.to_datetime(["2020-01-02", "2020-01-03"]))
    assert p[VOL].loc["2020-01-02", "B"] == 0.0 and p[JMVOL].loc["2020-01-03", "B"] == 0.02


def test_ecart_moyen_comme_marche_par_marche():
    rng = np.random.default_rng(0)
    vol, jv = rng.normal(0, 0.01, (800, 3)), rng.normal(0, 0.008, (800, 3))
    attendu = np.mean([cdar(jv[:, k]) - cdar(vol[:, k]) for k in range(3)])
    assert ecart_moyen(vol, jv) == attendu


def test_du_test_ic_exclut_zero_quand_une_strategie_perd_bien_moins():
    rng = np.random.default_rng(1)
    commun = rng.normal(0.0002, 0.012, (2500, 1))
    vol = commun + rng.normal(0, 0.004, (2500, 4))       # 4 marchés liés
    jv = 0.4 * vol                                         # même chose, beaucoup moins exposée
    d = bootstrap_conjoint(vol, jv, bloc=60, n=300)
    assert np.quantile(d, 0.025) > 0 and verdict(np.quantile(d, 0.025), np.quantile(d, 0.975)) == "non réfutée"
    assert np.allclose(bootstrap_conjoint(vol, vol.copy(), bloc=60, n=50), 0)   # stratégies identiques : écart nul


def test_bootstrap_memes_dates_pour_tous_les_marches():
    vol = np.tile(np.arange(300, dtype=float)[:, None], (1, 3)) * 1e-5   # colonnes identiques
    jv = vol * 0.5
    d = bootstrap_conjoint(vol, jv, bloc=20, n=40)
    seul = bootstrap_conjoint(vol[:, :1], jv[:, :1], bloc=20, n=40)
    np.testing.assert_allclose(d, seul)                   # mêmes dates : la moyenne vaut chaque marché


def test_regle_et_verrou():
    assert verdict(0.001, 0.2) == "non réfutée" and verdict(-0.01, 0.2) == "réfutée" and verdict(-0.2, -0.01) == "réfutée"
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("**Statut : validé par Victor le 21/12/2026.")
    assert PROTOCOLE.exists()
