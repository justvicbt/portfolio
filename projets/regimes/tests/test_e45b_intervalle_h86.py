"""Tests d'E45b : intervalle de Student, « test du test » de la couverture, histoires sans assez d'épisodes."""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import ttest_1samp

from experiences import e45_intervalle_final as e45
from experiences import e45b_intervalle_h86 as e45b


def test_student_egale_scipy():
    x, rng = np.array([-0.3, -0.1, 0.05, -0.2, 0.1]), np.random.default_rng(0)
    lo, hi = e45.intervalle(pd.DataFrame([e45b.ligne(x, "m", "f", rng)]), "student", 1.0)
    assert (lo[0], hi[0]) == pytest.approx(tuple(ttest_1samp(x, 0).confidence_interval(0.95)))


def test_du_test_student_couvre_95_pct_et_le_percentile_trop_peu_avec_4_episodes():
    rng = np.random.default_rng(1)
    d = pd.DataFrame([e45b.ligne(rng.normal(-0.1, 0.1, 4), "m", "f", rng) for _ in range(2000)])
    t = e45.couvertures(d, e45b.FAMILLES).query("facteur == 1").set_index("famille").couverture_choix
    assert t["student"] == pytest.approx(0.95, abs=0.02) and t["percentile"] < 0.88


def test_moins_de_trois_episodes_pas_d_intervalle(monkeypatch):
    faux = pd.DataFrame({"effet_timing": [0.1, 0.2, 0.1, 0.2, 0.3], "fenetre": ["CAC 2008–2026"] * 5, "histoire": ["a", "a", "b", "b", "b"]})
    monkeypatch.setattr(e45b, "lot_reserve", lambda *a: faux)
    l = e45b.lot("GJR", 2, (1, 2, 3))
    assert [(x["n"], x["fenetre"]) for x in l] == [(3, "CAC 2008–2026")]
