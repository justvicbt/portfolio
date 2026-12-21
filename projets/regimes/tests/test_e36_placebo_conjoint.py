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


# ---------- Anticipation : calendrier commun (audit du 21/12/2026) ----------

def marches_a_trous(monkeypatch, bruit_apres=None):
    """3 marchés simulés aux calendriers différents (jours fermés), branchés à la place de charger_marche."""
    import experiences.e36_placebo_conjoint as e36
    donnees = {}
    for k, m in enumerate("ABC"):
        d = marche_simule(graine=10 + k, n=5300)
        d = d.drop(d.index[np.random.default_rng(k).random(len(d)) < 0.04])          # ~4 % de jours fermés
        if bruit_apres is not None:
            apres = d.index > bruit_apres
            d.loc[apres, "ret"] = np.random.default_rng(99 + k).normal(0, 0.05, apres.sum())
        donnees[m] = d
    monkeypatch.setattr(e36, "charger_marche", lambda m: donnees[m])
    return e36


T_COUPE = "2009-06-30"


def test_panneau_troncature_et_bruit_apres_T(monkeypatch):
    e36 = marches_a_trous(monkeypatch)
    P, R, d = e36.panneau("2008-01-01", "2010-04-30", marches="ABC")
    Pc, Rc, dc = e36.panneau("2008-01-01", T_COUPE, marches="ABC")
    n = len(dc)
    assert (d[:n] == dc).all()
    np.testing.assert_array_equal(P[:n], Pc)                                  # coupé en T : même passé
    e36b = marches_a_trous(monkeypatch, bruit_apres=T_COUPE)
    Pb, _, db = e36b.panneau("2008-01-01", "2010-04-30", marches="ABC")
    np.testing.assert_array_equal(Pb[:n], P[:n])                              # futur remplacé par du bruit


def test_du_test_panneau_fautif_detecte(monkeypatch):
    e36 = marches_a_trous(monkeypatch)
    P, _, d = e36.panneau("2008-01-01", "2010-04-30", marches="ABC")
    e36b = marches_a_trous(monkeypatch, bruit_apres=T_COUPE)
    Pb, _, _ = e36b.panneau("2008-01-01", "2010-04-30", marches="ABC")
    n = int((d <= T_COUPE).sum())
    fautif = lambda X: np.roll(X, -5, axis=0)                                 # positions lues 5 jours trop tôt
    assert not np.array_equal(fautif(Pb)[:n], fautif(P)[:n])
