"""Tests d'E03 (placebo), sur données simulées uniquement : jamais sur la période de test.

E03 ne crée aucun nouveau signal à partir des données de marché : les positions du détecteur sont
celles d'E00 (déjà couvertes par test_anticipation.py), et les placebos sont tirés au hasard. On
vérifie donc ici : (1) que les placebos préservent ce que le protocole dit qu'ils préservent,
(2) que le backtest vectorisé est identique à celui d'E00, (3) le « test du test » : la méthode
reconnaît un timing parfait, et ne trouve rien dans un timing aléatoire.
"""
import numpy as np
import pandas as pd
import pytest

from experiences.e00_anticipation import backtest
from experiences.e03_placebo import (episodes, metriques, part_battue, placebo_a, placebo_b,
                                     reconstruire, rendements)


def positions_aleatoires(rng, n=4000, duree_hors=30, duree_in=300) -> np.ndarray:
    """Alternance d'épisodes aux durées géométriques, état de départ aléatoire."""
    etat, morceaux, total = int(rng.random() < 0.5), [], 0
    while total < n:
        d = int(rng.geometric(1 / (duree_in if etat else duree_hors)))
        morceaux.append(np.full(d, float(etat)))
        total += d
        etat = 1 - etat
    return np.concatenate(morceaux)[:n]


def test_episodes_reconstruire_aller_retour():
    rng = np.random.default_rng(0)
    for _ in range(50):
        p = positions_aleatoires(rng)
        assert np.array_equal(reconstruire(*episodes(p)), p)


def test_placebo_a_preserve_durees_part_et_bascules():
    rng = np.random.default_rng(1)
    p = positions_aleatoires(rng)
    depart, d1, d0 = episodes(p)
    for _ in range(100):
        q = placebo_a(p, rng)
        dq, q1, q0 = episodes(q)
        assert len(q) == len(p) and dq == depart
        assert np.array_equal(np.sort(q1), np.sort(d1)) and np.array_equal(np.sort(q0), np.sort(d0))
        assert q.mean() == p.mean()
        assert np.abs(np.diff(q)).sum() == np.abs(np.diff(p)).sum()


def test_placebo_a_change_vraiment_l_ordre():
    rng = np.random.default_rng(2)
    p = positions_aleatoires(rng)
    assert sum(not np.array_equal(placebo_a(p, rng), p) for _ in range(20)) >= 19


def test_placebo_b_longueur_et_part_moyenne():
    rng = np.random.default_rng(3)
    p = positions_aleatoires(rng)
    parts = [placebo_b(p, rng) for _ in range(500)]
    assert all(len(q) == len(p) for q in parts)
    assert abs(np.mean([q.mean() for q in parts]) - p.mean()) < 0.03


def test_rendements_identiques_au_backtest_e00():
    rng = np.random.default_rng(4)
    idx = pd.bdate_range("2008-01-01", periods=1500)
    ret = pd.Series(rng.normal(0.0003, 0.01, len(idx)), index=idx)
    sig = pd.Series(positions_aleatoires(rng, n=len(idx)) > 0.5, index=idx)
    attendu = backtest(sig, ret, delai=1)
    pos = sig.astype(float).shift(2).fillna(0.0)
    assert np.allclose(rendements(pos.values, ret.values)[0], attendu.values, atol=1e-15)


def test_part_battue_extremes_et_egalites():
    pl = np.array([-0.5, -0.4, -0.3])
    assert part_battue(-0.1, pl) == 1.0
    assert part_battue(-0.9, pl) == 0.0
    assert part_battue(-0.4, pl) == pytest.approx(1 / 3)   # l'égalité ne compte pas comme battue


def marche_avec_krach(rng, n=4000, debut=2000, duree=20):
    """Hausse calme, puis un krach connu de `duree` jours à −3 % par jour."""
    ret = rng.normal(0.0004, 0.005, n)
    ret[debut:debut + duree] = -0.03
    return ret, pd.bdate_range("2000-01-03", periods=n)


def test_du_test_oracle_battu_par_moins_de_1_pourcent():
    """Un signal qui sort exactement pendant le krach (plus 4 sorties sans intérêt) doit battre ≥ 99 %.

    Constaté le 18/12/2026, avant tout lancement sur le test :
    - avec 5 sorties de 20 jours, ~5 % des permutations retombaient exactement sur le krach (égalités) ;
    - avec des sorties plus longues que le krach (35 et 45 j), ~1,5 % des placebos le recouvraient en
      entier et l'évitaient aussi bien que l'oracle : c'est la vraie loi nulle, pas une erreur.
    Pour tester la mécanique, les autres sorties sont donc plus courtes que le krach.
    """
    rng = np.random.default_rng(5)
    ret, dates = marche_avec_krach(rng)
    oracle = np.ones(len(ret))
    for debut, duree in ((2000, 20), (400, 6), (1100, 9), (2900, 12), (3500, 15)):  # 2000 = le krach
        oracle[debut:debut + duree] = 0.0
    dd_oracle = metriques(rendements(oracle, ret), dates)["drawdown_max"][0]
    placebos = np.stack([placebo_a(oracle, rng) for _ in range(2000)])
    dd_pl = metriques(rendements(placebos, ret), dates)["drawdown_max"]
    assert part_battue(dd_oracle, dd_pl) >= 0.99


def test_du_test_timing_aleatoire_rang_moyen_neutre():
    """Un signal tiré au hasard n'a pas de timing : son rang moyen doit être proche de 50 %."""
    rng = np.random.default_rng(6)
    ret, dates = marche_avec_krach(rng)
    rangs = []
    for _ in range(200):
        sig = positions_aleatoires(rng, n=len(ret))
        dd = metriques(rendements(sig, ret), dates)["drawdown_max"][0]
        pl = np.stack([placebo_a(sig, rng) for _ in range(200)])
        rangs.append(part_battue(dd, metriques(rendements(pl, ret), dates)["drawdown_max"]))
    assert 0.40 <= np.mean(rangs) <= 0.60
