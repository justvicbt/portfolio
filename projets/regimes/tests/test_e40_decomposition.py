"""Tests d'E40 (décomposition exposition / timing), sur données simulées."""
import numpy as np
import pandas as pd
import pytest

import experiences.e40_decomposition as e40


def test_part_exposition():
    assert e40.part_exposition(1.0, -0.3) == pytest.approx(0.0)
    assert e40.part_exposition(0.0, -0.3) == pytest.approx(1.0)
    assert e40.part_exposition(0.5, -0.36) == pytest.approx(1 - (0.8 - 1) / -0.36)


def test_decomposition_additive_et_timing_defavorable_detecte():
    idx = pd.bdate_range("2009-01-02", periods=400)
    rng = np.random.default_rng(0)
    r = pd.Series(rng.normal(-0.0015, 0.02, 400), index=idx)
    ep = pd.DataFrame({"marche": ["X"], "pic": [idx[99]], "creux": [idx[399]], "perte_bh": [float(np.prod(1 + r.iloc[100:]) - 1)],
                       "part_evitee": [0.1], "predite": [0.4]})
    d = e40.decomposer(ep, {"X": (r, 0.15)})
    ligne = d.iloc[0]
    assert ligne.erreur_niveau + ligne.erreur_timing == pytest.approx(ligne.predite - ligne.part_evitee)
    assert 0 <= ligne.w_moyen <= 1


def test_verrou():
    assert not e40.protocole_valide("**Statut : en attente de la validation finale de Victor.")
