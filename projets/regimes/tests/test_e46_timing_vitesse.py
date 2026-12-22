"""Tests d'E46 (timing et vitesse), sur données simulées : mesures, seuil du maximum, décision, verrou."""
import numpy as np
import pandas as pd
import pytest

import experiences.e46_timing_vitesse as e46


def hausse(rng, n=520):
    return rng.normal(0.0012, 0.006, n)


def krach_rapide(rng, duree, pente):
    """Chute continue, volatilité haute et stable : le ciblage n'a pas de rebond à manquer."""
    return rng.normal(pente, 0.015, duree)


def baisse_lente(rng, cycles):
    """Chocs répétés suivis d'un rebond quand l'exposition vient d'être réduite, puis accalmie qui la fait remonter."""
    cycle = np.r_[np.full(3, -0.045), np.full(8, 0.011), np.zeros(35)]
    return np.concatenate([cycle + rng.normal(0, 0.002, len(cycle)) for _ in range(cycles)])


def monde(graine, lent):
    rng, blocs = np.random.default_rng(graine), []
    for i in range(12):
        lente = i % 2 == 0
        blocs += [hausse(rng), lent(rng, 5 + i // 2) if lente else krach_rapide(rng, 70 + 2 * i, -0.006)]
    r = np.concatenate(blocs + [hausse(rng)])
    return pd.Series(r, index=pd.bdate_range("1960-01-04", periods=len(r)))


def test_mesures_coherentes():
    ep = e46.episodes(monde(0, baisse_lente), 0.10, "X")
    assert len(ep) >= 8 and (ep.perte_bh <= -0.10).all()
    np.testing.assert_allclose(ep.effet_timing, ep.part_evitee - ep.s_exposition)
    np.testing.assert_allclose(ep.vitesse, ep.perte / ep.duree * 21)


def test_du_test_un_timing_couteux_dans_les_baisses_lentes_est_vu():
    """Monde construit pour que le timing coûte plus dans les baisses lentes : corrélation nettement positive."""
    assert e46.resume(e46.episodes(monde(1, baisse_lente), 0.10, "X"))["vitesse"] > 0.5


def test_vitesse_seule_ne_suffit_pas():
    """Contrôle : baisses lentes sans choc ni rebond (volatilité constante), le timing n'y coûte presque rien."""
    lisse = lambda rng, cycles: rng.normal(-0.0012, 0.004, 46 * cycles)
    ep = e46.episodes(monde(1, lisse), 0.10, "X")
    lent = ep[ep.duree > ep.duree.median()]
    assert abs(lent.effet_timing.mean()) < 0.05


def test_seuil_du_maximum_tient_compte_du_choix_parmi_quatre():
    """Sous le nul, choisir après coup le meilleur des quatre descripteurs : 5 % de faux positifs avec le p ajusté,
    bien plus avec un p non ajusté."""
    rng = np.random.default_rng(3)
    tirer = lambda n: pd.DataFrame(rng.normal([0.1, -0.1, 0.3, 0.0], 0.15, (n, 4)), columns=list(e46.DESCRIPTEURS))
    sim, obs = tirer(2000), tirer(1000)
    z = ((sim - sim.mean()) / sim.std())
    ajuste = brut = 0
    for _, o in obs.iterrows():
        zo = ((o - sim.mean()) / sim.std()).abs()
        x = zo.idxmax()
        ajuste += e46.p_max(o.to_dict(), sim, x)[0] < 0.05
        brut += (z[x].abs() >= zo[x]).mean() < 0.05
    assert ajuste / 1000 == pytest.approx(0.05, abs=0.02) and brut / 1000 > 0.12


def test_correlation_requise_correspond_au_seuil():
    rng = np.random.default_rng(4)
    sim = pd.DataFrame(rng.normal(0.1, 0.12, (2000, 4)), columns=list(e46.DESCRIPTEURS))
    r = e46.rho_requis(sim)
    assert e46.p_max({"vitesse": r + 0.01}, sim)[0] < 0.05 < e46.p_max({"vitesse": r - 0.02}, sim)[0]


def test_lots_couvrent_n_sans_partager_de_graine():
    l = e46.lots(5000)
    assert sum(m for _, m in l) == 5000 and sum(m for _, m in e46.lots(750)) == 750
    graines = [g + gjr for g, _ in l for gjr in (0, 1)]
    assert len(set(graines)) == len(graines) == 20


def test_decisions():
    assert e46.decision((0.01, 0.04), 0.01).startswith("H84 à porter")
    assert e46.decision((0.01, 0.08), 0.02).startswith("H84 en réserve")
    assert e46.decision((0.04, 0.40), 0.15).startswith("H84 abandonnée")
    assert e46.decision((0.001, 0.001), 0.999).startswith("H84 abandonnée")      # effet du mauvais signe


def test_reclassement_isole_la_crise_de_2008():
    ep = pd.DataFrame({"pic": pd.to_datetime(["2000-03-31", "2007-10-31", "2020-01-31", "2015-04-30"]),
                       "creux": pd.to_datetime(["2002-09-30", "2009-02-28", "2020-03-31", "2015-09-30"]),
                       "perte_bh": [-0.4, -0.5, -0.3, -0.05], "part_evitee": [0.1, 0.4, 0.2, 0.9], "predite": [0.2, 0.5, 0.2, 0.0]})
    t = e46.reclassement(ep).set_index("groupe")
    assert t.loc["crise de 2008 (à cheval)", "episodes"] == 1 and t.loc["pic ≤ 2007 (publié : fixe δ)", "episodes"] == 2
    assert t.loc["creux ≥ 2008", "part_evitee"] == pytest.approx(0.3)      # épisode sous 10 % de perte écarté


def test_verrou():
    assert not e46.protocole_valide("**Statut : en attente de la validation finale de Victor.")
