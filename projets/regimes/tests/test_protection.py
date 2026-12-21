"""Tests de la loi de protection (outils/protection.py, DEC-01), sur cas limites et données simulées."""
import numpy as np
import pytest

from outils.protection import TAU, expositions, part_evitee_predite


def test_constante_de_temps_ewm_span_20():
    assert TAU == pytest.approx(10.0, abs=0.05)


def test_limites():
    assert part_evitee_predite(0.15, 0.15, 100, 0.15) == pytest.approx(0.0)              # pas de choc, σ0 = σ*
    assert part_evitee_predite(0.30, 0.30, 100, 0.15) == pytest.approx(0.5)              # exposition 0,5 tout du long
    assert part_evitee_predite(0.15, 0.60, 5000, 0.15) == pytest.approx(1 - 0.25, abs=0.01)   # T ≫ τ : 1 − σ*/σ1
    assert part_evitee_predite(0.15, 0.60, 2, 0.15) == pytest.approx(0.0)                # délai de 2 jours : rien évité


def test_monotone_en_duree_et_en_choc():
    s = [part_evitee_predite(0.15, 0.45, T, 0.15) for T in (5, 20, 80, 320)]
    assert all(a < b for a, b in zip(s, s[1:]))
    c = [part_evitee_predite(0.15, 0.15 * k, 40, 0.15) for k in (1.5, 2, 3, 5)]
    assert all(a < b for a, b in zip(c, c[1:]))


def test_version_composee():
    w = expositions(0.12, 0.40, 40, 0.15).mean()
    assert part_evitee_predite(0.12, 0.40, 40, 0.15, -0.30) == pytest.approx(1 - (0.7 ** w - 1) / -0.30)
    assert part_evitee_predite(0.12, 0.40, 40, 0.15, -0.30) < part_evitee_predite(0.12, 0.40, 40, 0.15)
    assert part_evitee_predite(0.12, 0.40, 40, 0.15, -1e-6) == pytest.approx(part_evitee_predite(0.12, 0.40, 40, 0.15), abs=1e-4)


def test_la_strategie_du_projet_retrouve_la_formule_composee():
    """Épisodes artificiels à saut de volatilité : la stratégie réelle (EWM pandas, t + 2, coûts) retrouve la formule
    composée à 0,05 près en moyenne (biais connu : bruit de l'estimateur)."""
    from experiences.dec01_simulation import episode_artificiel, part_realisee, strategie
    rng = np.random.default_rng(0)
    reals = []
    for _ in range(150):
        ret, debut = episode_artificiel(0.12, 0.40, 40, -0.30, rng)
        reals.append(part_realisee(ret, strategie(ret, 0.15), debut, 40))
    assert np.mean(reals) == pytest.approx(part_evitee_predite(0.12, 0.40, 40, 0.15, -0.30), abs=0.05)
    # test du test : la formule linéaire du dossier est plus loin du réalisé
    assert abs(np.mean(reals) - part_evitee_predite(0.12, 0.40, 40, 0.15)) > abs(
        np.mean(reals) - part_evitee_predite(0.12, 0.40, 40, 0.15, -0.30))


def test_loi_v2_decalee_du_delta_d_entrainement():
    from outils.protection import DELTA_V2, part_evitee_predite_v2
    v1 = part_evitee_predite(0.12, 0.40, 40, 0.15, -0.30)
    assert part_evitee_predite_v2(0.12, 0.40, 40, 0.15, -0.30) == pytest.approx(v1 - DELTA_V2)
    assert DELTA_V2 == pytest.approx(0.1121)
