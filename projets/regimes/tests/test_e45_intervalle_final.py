"""Tests d'E45 (couverture des intervalles), sur données simulées : mesures, couverture, choix, verrou."""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

import experiences.e45_intervalle_final as e45
from outils.risque import cdar

CELLULE = {"hypothese": "H", "monde": "M", "fenetre": "F"}


def histoires(n, biais_et=1.0, graine=0):
    """Estimations normales d'écart-type 1 ; le bootstrap annonce `biais_et` fois le bon écart-type."""
    p = np.random.default_rng(graine).normal(0.3, 1, n)
    e = np.full(n, biais_et)
    b = {f"{q}_{k}": v for q in ("blocs", "stationnaire") for k, v in (("bas", p - 1.96 * e), ("haut", p + 1.96 * e), ("et", e))}
    return pd.DataFrame({**CELLULE, "point": p, "n": 31, **b})


def test_cdar_rapide_egale_celle_du_projet():
    r = np.random.default_rng(1).normal(0.0002, 0.01, (6, 3001))
    np.testing.assert_allclose(e45.cdar(r), cdar(r), rtol=1e-13)


def test_h55_est_mesuree_a_exposition_egale():
    r = np.random.default_rng(2).normal(0.0002, 0.012, (3, 2500))
    p, s = e45.positions(r, 0.10), e45.series(r, 0.10)
    k = p["ciblage_tendance"].mean(1) / p["ciblage"].mean(1)
    assert (k < 1).all()
    np.testing.assert_allclose(s["H55 v2"][1], k[:, None] * s["H49"][0])


def test_du_test_couverture_annoncee_retrouvee_et_bootstrap_trop_etroit_vu():
    bon, etroit = (e45.couvertures(histoires(4000, b), ("percentile", "centre")) for b in (1.0, 1 / 1.5))
    c = lambda t, f, x: t[(t.famille == f) & (t.facteur == x)].couverture_choix.item()
    assert c(bon, "percentile", 1) == pytest.approx(0.95, abs=0.015)
    assert c(etroit, "percentile", 1) == pytest.approx(0.81, abs=0.03)
    assert c(etroit, "percentile", 1.5) == pytest.approx(0.95, abs=0.015)


def test_choix_prend_le_plus_court_qui_couvre_partout():
    """Une cellule bien calibrée, une où le bootstrap est deux fois trop étroit : la pire commande."""
    t = pd.concat([e45.couvertures(histoires(4000).assign(monde=m), e45.CHEMIN) if m == "A" else
                   e45.couvertures(histoires(4000, 0.5, 1).assign(monde=m), e45.CHEMIN) for m in "AB"])
    v = e45.choisir(t)
    assert v["facteur"] == 1.75 and v["statut"] == "retenu"
    assert e45.choisir(t[t.facteur <= 1.5])["famille"] == "aucune"


def test_deux_mesures_aux_besoins_differents_recoivent_deux_facteurs():
    """Même fenêtre, deux hypothèses : bootstrap juste pour A, deux fois trop étroit pour B."""
    t = pd.concat([e45.couvertures(histoires(4000, b, g).assign(hypothese=h, monde=m), e45.CHEMIN)
                   for h, b in (("A", 1.0), ("B", 0.5)) for g, m in enumerate(e45.MONDES)])
    v = e45.choix_par_mesure(t).set_index("hypothese")
    assert v.facteur.to_dict() == {"A": 1.0, "B": 1.75} and (v.statut == "retenu").all()
    assert v.nom["B"].startswith("intervalle à couverture simulée d'au moins 90 % (") and "×1,75" in v.nom["B"]


def test_echec_du_controle_est_signale():
    t = e45.couvertures(histoires(1000), e45.CHEMIN)
    assert e45.choisir(t.assign(couverture_controle=0.80))["statut"].startswith("échec")


def test_rho_bootstrap_avec_ex_aequo_et_fisher():
    rng = np.random.default_rng(3)
    x, y = rng.normal(size=20), rng.normal(size=20)
    rep = e45.rho_bootstrap(x, y, np.random.default_rng(5))
    idx = np.random.default_rng(5).integers(0, 20, size=(e45.N_BOOT, 20))
    assert rep[7] == pytest.approx(spearmanr(x[idx[7]], y[idx[7]]).statistic)
    lo, hi = e45.intervalle(pd.DataFrame({"point": [0.5], "n": [31]}), "fisher", 1.0)
    assert -1 < lo[0] < 0.5 < hi[0] < 1


def test_monde_a_relation_forte_a_le_bon_spearman():
    d = pd.DataFrame(e45.lot_rho("relation forte", 300, (1, 2, 3)))
    assert d.point.mean() == pytest.approx(e45.RHO_FORT, abs=0.03) and (d.n == 31).all()


def test_bootstrap_conjoint_ne_reprend_pas_les_tirages_du_monde(monkeypatch):
    """La suite aléatoire du bootstrap diffère de celle d'e21.mondes, pour GARCH et GJR."""
    vues = []
    monkeypatch.setattr(e45.e21, "donnees", lambda fin: {})
    monkeypatch.setattr(e45.e21, "mondes", lambda d, gjr, n, graine, index: vues.append(np.random.default_rng(graine + gjr).random(5)) or {})
    vrai = np.random.default_rng
    monkeypatch.setattr(e45.np.random, "default_rng", lambda g: vues.append(vrai(g).random(5)) or vrai(g))
    for gjr in (False, True):
        vues.clear()
        e45.lot_conjoint(gjr, 0, 20271101)
        assert len(vues) >= 2 and not np.allclose(vues[-1], vues[-2])


def test_graines_distinctes_et_verrou():
    t = e45.taches(e45.N)
    chemins = [a[-1] for f, a in t if f is not e45.lot_conjoint]
    conjoints = [a[-1] + a[0] for f, a in t if f is e45.lot_conjoint]      # mondes() ajoute 1 au GJR
    assert len(set(chemins)) == len(chemins) and len(set(conjoints)) == len(conjoints)
    mondes = set(conjoints)
    assert not mondes & {e45.graine_bootstrap(a[-1]) for f, a in t if f is e45.lot_conjoint}
    assert not e45.protocole_valide("**Statut : en attente de la validation de Victor.**")
