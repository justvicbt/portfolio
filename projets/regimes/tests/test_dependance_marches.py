"""Tests de la mesure de dépendance entre marchés (FAI-14), sur des marchés simulés."""
import numpy as np
import pandas as pd
import pytest

from experiences.dependance_marches import (correlation_long_terme, moyenne_hors_diagonale, n_effectif,
                                            rendements_hebdo, rendements_quotidiens)


def marches_decales(n=4000, graine=0):
    """B réagit avec un jour de retard au choc commun de A (comme l'Asie après New York)."""
    rng = np.random.default_rng(graine)
    choc = rng.normal(0, 0.01, n + 1)
    idx = pd.bdate_range("2000-01-03", periods=n)
    ra = choc[1:] + rng.normal(0, 0.003, n)
    rb = choc[:-1] + rng.normal(0, 0.003, n)        # choc de la veille
    c = lambda r: pd.Series(100 * np.cumprod(1 + r), index=idx)
    return {"A": c(ra), "B": c(rb)}


def test_du_test_le_meme_jour_ne_voit_pas_la_dependance_decalee():
    c = marches_decales()
    q = rendements_quotidiens(c, "2000", "2020")
    assert abs(q.corr().loc["A", "B"]) < 0.1                       # quotidienne : presque rien
    assert correlation_long_terme(q).loc["A", "B"] > 0.4            # corrigée : la dépendance réapparaît
    assert rendements_hebdo(c, "2000", "2020").corr().loc["A", "B"] > 0.6   # hebdomadaire : forte


def test_long_terme_egal_au_meme_jour_sans_retard():
    rng = np.random.default_rng(1)
    commun = rng.normal(0, 0.01, 5000)
    r = pd.DataFrame({"A": commun + rng.normal(0, 0.01, 5000), "B": commun + rng.normal(0, 0.01, 5000)})
    assert correlation_long_terme(r).loc["A", "B"] == pytest.approx(r.corr().loc["A", "B"], abs=0.05)


def test_n_effectif_et_moyenne():
    assert n_effectif(8, 0.0) == 8 and n_effectif(8, 1.0) == 1
    assert n_effectif(8, 0.5) == pytest.approx(8 / 4.5)
    m = pd.DataFrame([[1, 0.2, 0.4], [0.2, 1, 0.6], [0.4, 0.6, 1]])
    assert moyenne_hors_diagonale(m) == pytest.approx(0.4)
