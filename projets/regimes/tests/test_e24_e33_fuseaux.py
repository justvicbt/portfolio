"""Tests d'E24 et d'E33 (fuseaux horaires), sur données simulées uniquement."""
import inspect

import numpy as np
import pandas as pd
import pytest

import experiences.e24_fuseaux_outil as e24
import experiences.e33_fuseaux_sharpe as e33
from outils.anticipation import verifier_horodate


# ---------- E24 ----------

def test_e24_simulateur_new_york_mene():
    d = e24.trois_marches(0)
    assert d["ret_jp"].corr(d["ret_us"].shift(1)) > 0.2 and abs(d["ret_jp"].corr(d["ret_us"])) < 0.1


def test_e24_decision():
    def tableau(vu_dates, vu_horo, fausses, n=20):
        lignes = []
        for outil, vus in (("dates", vu_dates), ("horodate", vu_horo)):
            lignes += [{"outil": outil, "fuite_attendue": True, "fuite_vue": i < vus} for i in range(n)]
            lignes += [{"outil": outil, "fuite_attendue": False, "fuite_vue": i < fausses} for i in range(n)]
        return pd.DataFrame(lignes)
    assert e24.decider(tableau(0, 20, 0)).startswith("H61 démontrée")
    assert e24.decider(tableau(12, 20, 0)).startswith("H61 contredite")
    assert e24.decider(tableau(0, 19, 0)).startswith("H61 non démontrée")
    assert e24.decider(tableau(0, 20, 1)).startswith("H61 non démontrée")


def test_verrous():
    for mod in (e24, e33):
        assert not mod.protocole_valide("**Statut : en attente de la validation finale de Victor.")
        assert mod.PROTOCOLE.name.startswith(("E24", "E33"))


# ---------- E33 ----------

def panneau_simule(meneur=0.0, n=420, graine=0):
    rng = np.random.default_rng(graine)
    us = rng.normal(0.0003, 0.01, n)
    veille = np.r_[0.0, us[:-1]]
    cols = {}
    for m in e33.MARCHES:
        if m in ("SPX", "NDX", "TSX"):
            cols[m] = us + rng.normal(0, 0.003, n)
        else:
            cols[m] = meneur * veille + rng.normal(0, 0.01, n)
    return pd.DataFrame(cols, index=pd.bdate_range("2001-01-02", periods=n))


def test_e33_disponibilite_par_heure_de_cloture():
    d = e33.disponibles(pd.bdate_range("2003-01-06", periods=3).append(pd.bdate_range("2003-07-07", periods=3)))
    assert not d["N225"]["SPX"].any() and d["SPX"]["N225"].all()           # Tokyo ne voit pas New York du jour
    assert not d["DAX"]["SPX"].any() and d["SPX"]["DAX"].all()
    assert d["DAX"]["FTSE"].all() and d["FTSE"]["DAX"].all()               # clôtures simultanées : connues
    assert d["N225"]["N225"].all()


@pytest.mark.parametrize("strategie", [0, 1, 2, 3, 4])
def test_e33_horodate_sans_fuite_et_dates_avec_fuite(strategie):
    """L'outil horodaté (E24) juge les deux versions : l'horodatée est propre, celle par dates fuit pour Tokyo."""
    R = panneau_simule(meneur=0.3, n=320)
    k = e33.STRATEGIES[strategie]
    horo = lambda d: e33.positions(d, e33.disponibles(d.index))[k]["N225"]
    date = lambda d: e33.positions(d, None)[k]["N225"]
    kw = dict(fermetures=e33.FERMETURES, decision=e33.FERMETURES["N225"], chauffe=260, max_dates=12)
    assert not verifier_horodate(horo, R, **kw).fuite
    assert verifier_horodate(date, R, **kw).fuite


def test_e33_du_test_le_meneur_cree_un_ecart_que_le_bruit_ne_cree_pas():
    t_meneur, _ = e33.ecarts(panneau_simule(meneur=0.4, n=1500))
    t_bruit, _ = e33.ecarts(panneau_simule(meneur=0.0, n=1500))
    s2 = e33.STRATEGIES[1]
    assert t_meneur.set_index("strategie").loc[s2, "ecart"] > 1.0
    assert abs(t_bruit.set_index("strategie").loc[s2, "ecart"]) < 0.5


def test_e33_couts_et_decalage():
    R = pd.DataFrame({m: [0.01, 0.02, -0.01, 0.0] for m in e33.MARCHES}, index=pd.bdate_range("2002-01-02", periods=4))
    pos = pd.DataFrame({m: [1.0, 1.0, 0.0, 0.0] for m in e33.MARCHES}, index=R.index)
    r = e33.rendements_portefeuille(pos, R, e33.STRATEGIES[0], delai=1)
    np.testing.assert_allclose(r, [0.0, 0.02 - 0.001, -0.01, 0.0 - 0.001])


def test_e33_verdicts_et_entrainement_seulement():
    assert e33.verdict(0.3, 0.15, 0.5) == "H70 démontrée"
    assert e33.verdict(0.02, -0.01, 0.05).startswith("H70 contredite")
    assert e33.verdict(0.1, 0.0, 0.3).startswith("H70 non démontrée")
    src = inspect.getsource(e33.panneau)
    assert ".loc[:FIN_TRAIN]" in src


def test_e33_du_test_un_seuil_sur_toute_la_periode_est_vu():
    """La première version d'E33 (médiane sur toute la période) fuyait : l'outil horodaté doit la voir."""
    R = panneau_simule(meneur=0.3, n=320)
    def ancienne(d):                                        # ancienne S4 : cible = médiane sur toute la période
        ve = np.sqrt(d.pow(2).ewm(span=20).mean() * 252)
        s = e33.vue(ve, e33.disponibles(d.index)["N225"]).mean(axis=1)
        return (s.median() / s).clip(upper=1.0)
    assert verifier_horodate(ancienne, R, fermetures=e33.FERMETURES, decision=e33.FERMETURES["N225"],
                             chauffe=260, max_dates=12).fuite
