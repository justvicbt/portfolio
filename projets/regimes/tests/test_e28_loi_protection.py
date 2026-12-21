"""Tests d'E28 sur données simulées : évaluation hors échantillon, grappes, verdicts, verrou."""
import numpy as np
import pandas as pd

import experiences.e28_loi_protection as e28


def faux_episodes(bruit, n=40, graine=0):
    rng = np.random.default_rng(graine)
    pic = pd.date_range("1991-01-31", periods=n, freq="9ME")
    predite = rng.uniform(0, 0.6, n)
    return pd.DataFrame({"pic": pic, "creux": pic + pd.offsets.MonthEnd(4), "perte_bh": rng.uniform(-0.5, -0.05, n),
                         "predite": predite, "part_evitee": predite + rng.normal(0, bruit, n)})


def test_r2_oos_constante_sur_avant_2008_et_filtre_des_10_pour_cent():
    ep = faux_episodes(0.02)
    r = e28.evaluer(ep)
    assert (r["_b"].pic > "2007-12-31").all() and (r["_b"].perte_bh <= -0.10).all()
    assert r["r2_oos"] > 0.8 and r["mae_formule"] < r["mae_constante"]
    assert e28.evaluer(ep, None)["n_evaluation"] >= r["n_evaluation"]


def test_du_test_une_formule_sans_information_n_est_pas_demontree():
    ep = faux_episodes(0.02)
    ep["predite"] = np.random.default_rng(9).permutation(ep["predite"].to_numpy())
    r = e28.evaluer(ep)
    bas, haut = e28.ic_grappes(r["_b"], r["constante"], n=300)
    assert e28.verdict(r, bas, haut) != "H65 démontrée"
    r2 = e28.evaluer(faux_episodes(0.02))
    assert e28.verdict(r2, *e28.ic_grappes(r2["_b"], r2["constante"], n=300)) == "H65 démontrée"


def test_verdicts_et_verrou():
    r = {"r2_oos": -0.5, "mae_formule": 0.2, "mae_constante": 0.1}
    assert e28.verdict(r, -0.9, -0.1).startswith("H65 contredite")
    assert e28.verdict(r, -0.9, 0.3).startswith("H65 non démontrée")
    assert not e28.protocole_valide("**Statut : en attente de la validation finale de Victor.")
