"""Tests de NP-35 (puissance du test final) : transcription des dates publiées, outils de puissance, simulateur.
Aucune donnée de la réserve n'est lue."""
import inspect

import numpy as np
import pytest

import experiences.puissance_finale as pf

PUBLIE = {"Bry-Boschan (Pagan-Sossounov)": (66, 117.0), "Lunde-Timmermann (20 %)": (66, 166.7)}  # semaines


def durees(creux, pics):
    b, h = pf.phases(creux, pics)
    sem = lambda l: sum(pf.mois(a, z) for a, z in l) / len(l) * 52 / 12
    return sem(b), sem(h)


def test_transcription_alternance_et_durees_publiees():
    for nom, (c, p) in pf.DATATIONS.items():
        baisse, hausse = durees(c, p)
        assert baisse == pytest.approx(PUBLIE[nom][0], rel=0.06) and hausse == pytest.approx(PUBLIE[nom][1], rel=0.06)


def faits_du_texte(bb_c, bb_p, lt_c, lt_p) -> bool:
    """Phrases du texte : après le creux 1987-12, la hausse finit en 1990-06 (LT) et en 2000-03 (BB)."""
    lt, bb = pf.sequence(lt_c, lt_p), pf.sequence(bb_c, bb_p)
    suivant = lambda s: s[s.index(("1987-12", "C")) + 1]
    return suivant(lt) == ("1990-06", "P") and suivant(bb) == ("2000-03", "P")


def test_faits_cites_dans_le_texte():
    assert faits_du_texte(pf.BB_CREUX, pf.BB_PICS, pf.LT_CREUX, pf.LT_PICS)


def test_du_test_une_colonne_mal_lue_est_detectee():
    # Erreur que la mise en page suggère : 1990-06 / 1990-10 lus comme tournants de Bry-Boschan. Les durées moyennes
    # ne la voient PAS (115,6 semaines, toujours proche de 117) ; la phrase du texte, si.
    assert not faits_du_texte(pf.BB_CREUX + ["1990-10"], pf.BB_PICS + ["1990-06"], pf.LT_CREUX, pf.LT_PICS)
    # Une erreur grossière (colonnes BB et LT inversées) est vue par les durées.
    b, h = durees(pf.LT_CREUX, pf.LT_PICS)
    assert h != pytest.approx(PUBLIE["Bry-Boschan (Pagan-Sossounov)"][1], rel=0.06)
    with pytest.raises(ValueError):                                        # deux pics de suite
        pf.sequence(pf.LT_CREUX, pf.LT_PICS + ["1931-01"])


def test_baisses_dans_une_fenetre():
    assert pf.baisses_dans(["2000-01", "2003-01"], ["2001-06", "2004-06"], "2000-01", "2003-12") == [("2001-06", "2003-01")]


def test_puissance_spearman_taille_et_puissance():
    assert pf.puissance_spearman(15, 0.0, reps=4000) == pytest.approx(0.05, abs=0.015)
    assert pf.puissance_spearman(40, 0.9, reps=500) > 0.99
    assert pf.mde_correlation(30, pf.puissance_spearman) < pf.mde_correlation(10, pf.puissance_spearman)


def test_puissance_r2_oos_taille():
    assert pf.puissance_r2_oos(20, 0.0, reps=300, boot=300) < 0.10
    assert pf.puissance_r2_oos(40, 0.9, reps=100, boot=200) > 0.95


def test_simulateur_drawdown_brownien_magdon_ismail():
    rng = np.random.default_rng(0)
    mu, sigma, T = 0.0003, 0.011, 5000
    sim = pf.mdd_log(mu + sigma * rng.standard_normal((3000, T))).mean()
    assert sim == pytest.approx(pf.mdd_brownien(mu, sigma, T), rel=0.05)
    # test du test : sans dérive, le drawdown simulé ne suit plus la formule à dérive positive
    assert pf.mdd_log(sigma * rng.standard_normal((1000, T))).mean() > 1.2 * pf.mdd_brownien(mu, sigma, T)


def test_positions_decalees_et_sans_levier():
    r = np.random.default_rng(1).normal(0, 0.01, (3, 400))
    pos = pf.positions(r, 0.15)
    for p in pos.values():
        assert (p[:, :2] == 0).all() and (p <= 1).all() and (p >= 0).all()
    assert (pos["ciblage_tendance"] <= pos["ciblage"] + 1e-12).all()
    assert not fuit(pf.positions)


def fuit(fonction) -> bool:
    """Vrai si changer les rendements à partir du jour 300 change une position appliquée jusqu'au jour 301."""
    r = np.random.default_rng(1).normal(0, 0.01, (3, 400))
    r2 = r.copy(); r2[:, 300:] = np.random.default_rng(2).normal(0, 0.05, (3, 100))
    a, b = fonction(r, 0.15), fonction(r2, 0.15)
    return any(not np.array_equal(a[k][:, :302], b[k][:, :302]) for k in a)


def test_du_test_positions_fautives_detectees():
    fautive = lambda r, c: {k: np.roll(v, -3, axis=1) for k, v in pf.positions(r, c).items()}   # lues 3 jours trop tôt
    assert fuit(fautive)


def test_aucune_lecture_de_la_reserve():
    import re
    src = inspect.getsource(pf)
    assert set(re.findall(r'charger_marche\("(\w+)"\)', src)) == {"SPX"}            # seul marché chargé
    assert "import reserve_us" not in src and "from experiences.reserve_us" not in src and "data/reserve" not in src
    assert '.loc[:FIN_TRAIN]' in src                                                     # coupé à l'entraînement


def test_mdd_brownien_continu_aux_bords_du_tableau():
    sigma, T = 0.01, 1000
    for x in (pf.QP_X[0], pf.QP_X[-1]):
        mu = sigma * np.sqrt(2 * x / T)
        bas, haut = pf.mdd_brownien(mu * 0.999, sigma, T), pf.mdd_brownien(mu * 1.001, sigma, T)
        assert bas == pytest.approx(haut, rel=0.02)


def test_simuler_rend_exactement_n_histoires():
    r = np.random.default_rng(3).normal(0.0003, 0.01, 2000)
    assert len(pf.simuler(r, 0.15, T=600, n=120)) == 120
