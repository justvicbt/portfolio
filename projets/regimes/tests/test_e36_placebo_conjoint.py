"""Tests d'E36 (placebo conjoint), sur données simulées uniquement."""
import numpy as np

from experiences.audit_signaux import marche_simule
from experiences.e12_placebo_vol import position_vol
from experiences.e36_placebo_conjoint import (PROTOCOLE, nets, permutations, placebo_conjoint, protocole_valide,
                                              verdict)


def test_permutations_memes_jours_et_blocs_conserves():
    p = permutations(250, 5, 60, np.random.default_rng(0))
    for ligne in p:
        assert sorted(ligne) == list(range(250))
        assert sum(np.diff(ligne) == 1) >= 250 - 5 - 1        # ordre conservé à l'intérieur des blocs


def test_nets_comme_e12_par_marche():
    rng = np.random.default_rng(1)
    P, R = rng.random((50, 3)), rng.normal(0, 0.01, (50, 3))
    attendu = P * R - np.abs(np.diff(P, axis=0, prepend=0.0)) * 0.001
    np.testing.assert_allclose(nets(P, R), attendu)


def panneau_simule(graines=(2, 3, 4)):
    cols_p, cols_r = [], []
    for g in graines:
        d = marche_simule(graine=g, n=5300)
        pos, r = position_vol(d, "1990-01-01", "2010-04-30")
        cols_p.append(pos)
        cols_r.append(r.values)
    return np.column_stack(cols_p), np.column_stack(cols_r)


def test_du_test_le_timing_utile_est_demontre():
    P, R = panneau_simule()
    t = placebo_conjoint(P, R, n=200)
    assert t["p"] < 0.05 and verdict(t["p"], t["borne_95"]) == "démontrée"


def test_du_test_des_positions_aleatoires_ne_le_sont_pas():
    P, R = panneau_simule()
    Pa = np.random.default_rng(5).uniform(0.3, 1.0, P.shape)
    t = placebo_conjoint(Pa, R, n=200)
    assert t["p"] > 0.05 and verdict(t["p"], t["borne_95"]).startswith(("non démontrée", "contredite"))


def test_verdicts_et_verrou():
    assert verdict(0.01) == "démontrée" and verdict(0.99) == "contredite"
    assert verdict(0.3, 0.021) == "non démontrée, effet inférieur à 2.1 pt"
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert PROTOCOLE.exists()
