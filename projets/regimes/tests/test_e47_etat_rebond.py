"""Tests d'E47 (coût du timing par état), sur données simulées : états, troncature, coût, décision, verrou."""
import numpy as np
import pandas as pd
import pytest

import experiences.e47_etat_rebond as e47


def serie(r, debut="1990-01-01"):
    return pd.Series(r, index=pd.bdate_range(debut, periods=len(r)))


def monde(graine, cout_dans_le_rebond):
    """Alternance de 30 mois de hausse et de 30 mois de baisse. La baisse répète 5 mois : trois calmes ; un choc agité
    mais presque plat (le mois finit un peu positif, il n'y a rien à manquer) ; puis un mois qui commence en état de rebond, exposition basse. Ce dernier
    monte fort (timing coûteux) ou stagne (témoin)."""
    rng, idx = np.random.default_rng(graine), pd.bdate_range("1990-01-01", "2014-12-31")
    mois = (idx.year - 1990) * 12 + idx.month - 1
    r = np.empty(len(idx))
    for m in range(mois.max() + 1):
        f = np.flatnonzero(mois == m)
        n, phase = len(f), m % 60 - 30
        if phase < 0:
            r[f] = 0.0015
        elif phase % 5 < 3:
            r[f] = -0.0065
        elif phase % 5 == 3:
            r[f] = np.where(np.arange(n) % 2 == n % 2, -0.028, 0.032)
        else:
            r[f] = np.r_[np.full(8, 0.022), np.zeros(n - 8)] if cout_dans_le_rebond else 0.0
    return pd.Series(r + rng.normal(0, 0.003, len(r)), index=idx)


def test_du_test_un_timing_couteux_dans_les_rebonds_est_vu():
    for graine in (1, 2, 3):
        vu, temoin = (e47.episodes(monde(graine, x), 0.10, "X") for x in (True, False))
        assert vu.jours_rebond.sum() > 100 and temoin.jours_rebond.sum() > 100
        assert e47.ecart(vu) > 0.0003 and e47.ecart(temoin) < 0      # seuil des nuls simulés : 0,00025


def test_etats_par_calcul_direct():
    r = serie(np.random.default_rng(2).normal(0, 0.01, 1500))
    e, p = e47.etats(r), (1 + r).cumprod()
    fin = lambda m: p[p.index.to_period("M") == m].iloc[-1]
    for i in (400, 777, 1200, 1499):
        m = r.index[i].to_period("M") - 1
        m12, m1 = fin(m) / fin(m - 12) - 1, fin(m) / fin(m - 1) - 1
        assert e47.ETATS[e[i]] == {(True, True): "hausse", (True, False): "correction", (False, False): "baisse",
                                   (False, True): "rebond"}[m12 >= 0, m1 > 0]
    assert (e[r.index < "1991-02-01"] == -1).all() and (e[r.index >= "1991-02-01"] >= 0).all()


def test_troncature_l_etat_ne_lit_rien_du_mois_en_cours():
    r = serie(np.random.default_rng(3).normal(0, 0.01, 1500))
    complet = e47.etats(r)
    for i in (500, 760, 1033, 1400):
        np.testing.assert_array_equal(e47.etats(r.iloc[:i]), complet[:i])
        debut_mois = r.index[i].to_period("M").start_time
        s = r.copy()
        s.loc[debut_mois:] = -0.03                     # tout le mois en cours et la suite changent
        assert e47.etats(s)[i] == complet[i]


def test_du_test_de_troncature_un_etat_du_mois_en_cours_est_attrape(monkeypatch):
    """Version fautive (état lu dans le mois en cours) : le contrôle ci-dessus doit échouer."""
    vrai = e47.etats
    monkeypatch.setattr(e47, "etats", lambda r: np.r_[vrai(r)[22:], np.full(22, -1)])
    with pytest.raises(AssertionError):
        test_troncature_l_etat_ne_lit_rien_du_mois_en_cours()


def test_somme_des_couts_et_des_jours():
    ep = e47.episodes(monde(4, True), 0.10, "X")
    j, c = ep[[f"jours_{x}" for x in e47.ETATS]].sum(axis=1), ep[[f"cout_{x}" for x in e47.ETATS]].sum(axis=1)
    np.testing.assert_array_equal(j, ep.jours)         # après un an, chaque jour a un état
    np.testing.assert_allclose(c, ep.cout_total)
    e = ep.iloc[0]
    r = monde(4, True)
    vol = np.sqrt(r.pow(2).ewm(span=20).mean() * 252)
    w, f = (0.10 / vol).clip(upper=1).shift(2).fillna(0), (r.index > e.pic) & (r.index <= e.creux)
    assert e.cout_total == pytest.approx(((w[f].mean() - w[f]) * r[f]).sum() / -e.perte_bh)


def test_exposition_constante_ne_coute_rien():
    ep = e47.episodes(monde(5, True), 100.0, "X")      # cible énorme : exposition 1 tous les jours
    assert ep.cout_total.abs().max() < 1e-12


def test_ecart_a_la_main_et_sans_rebond():
    ep = pd.DataFrame({"jours_rebond": [10, 0], "cout_rebond": [0.2, 0.0], "jours_hausse": [0, 20], "cout_hausse": [0.0, 0.1],
                       "jours_correction": [10, 0], "cout_correction": [0.0, 0.0], "jours_baisse": [30, 40], "cout_baisse": [0.1, -0.1]})
    assert e47.ecart(ep) == pytest.approx(0.02 - 0.1 / 100)
    assert np.isnan(e47.ecart(ep.assign(jours_rebond=0)))


def test_ecart_intra_a_la_main_et_insensible_a_un_cout_propre_a_l_episode():
    """Épisode lent (rebonds, coût élevé tous les jours) et rapide (peu de rebonds, coût nul) : l'écart principal bouge,
    l'écart intra-épisode reste nul. Puis un vrai surcoût en rebond, pondéré par les jours de rebond."""
    ep = pd.DataFrame({"jours_rebond": [30, 10, 0, 5], "jours_baisse": [70, 90, 50, 0], "jours_hausse": 0, "jours_correction": 0,
                       "cout_hausse": 0.0, "cout_correction": 0.0})
    c = np.array([0.002, 0.0, 0.001, 0.0])
    ep["cout_rebond"], ep["cout_baisse"] = c * ep.jours_rebond, c * ep.jours_baisse
    assert e47.ecart_intra(ep) == pytest.approx(0, abs=1e-15) and abs(e47.ecart(ep)) > 1e-4
    ep["cout_rebond"] += np.array([0.004, 0.0, 0.0, 0.0]) * ep.jours_rebond
    assert e47.ecart_intra(ep) == pytest.approx(0.004 * 30 / 40)
    assert np.isnan(e47.ecart_intra(ep.iloc[2:]))


def test_decision_demande_les_deux_nuls():
    s = {"garch": pd.DataFrame({"ecart": np.linspace(-1, 1, 101)}), "gjr": pd.DataFrame({"ecart": np.linspace(-1, 2, 101)})}
    assert e47.decision(1.9, s).startswith("H85 v2 retenue")
    assert "GJR" in e47.decision(1.2, s) and "GARCH" not in e47.decision(1.2, s)
    assert e47.decision(float("nan"), s).startswith("H85 v2 abandonnée")


def test_verrou():
    assert not e47.protocole_valide("**Statut : en attente de la validation finale de Victor.")
