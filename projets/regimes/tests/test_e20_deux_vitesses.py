"""Tests d'E20 (défense à deux vitesses), sur données simulées."""
import numpy as np
import pandas as pd

import experiences.e20_deux_vitesses as e20
from experiences.audit_signaux import marche_simule
from outils.anticipation import verifier_anticipation


def test_deux_vitesses_jamais_au_dessus_du_ciblage_et_plancher_tendance():
    r = marche_simule(graine=2, n=1500)["ret"]
    p_vol, p_deux = e20.positions(r, 0.15)
    assert (p_deux <= p_vol + 1e-12).all() and ((p_deux < p_vol - 1e-9) | (p_deux >= 0)).all()
    assert p_deux.iloc[400:].min() >= 0 and (p_deux.iloc[400:] <= 1).all()


def test_positions_sans_anticipation():
    d = marche_simule(graine=3, n=1500)
    calcul = lambda x: pd.DataFrame(dict(zip(("vol", "deux"), e20.positions(x["ret"], 0.15))))
    assert not verifier_anticipation(calcul, d, chauffe=1200, max_dates=40).fuite


def test_du_test_une_tendance_lue_sans_decalage_fuit():
    d = marche_simule(graine=3, n=1500)
    def fautif(x):
        p_vol, p_deux = e20.positions(x["ret"], 0.15)
        return p_deux.shift(-3)
    assert verifier_anticipation(fautif, d, chauffe=1200, max_dates=40).fuite


def test_classes_et_verdicts():
    assert e20.classe(40, 3.0) == "rapide" and e20.classe(200, 1.2) == "lent" and e20.classe(100, 2.0) == "mixte"
    assert e20.verdict(0.02, 0.1, 0.2, 0.05) == "H55 v2 démontrée"
    assert e20.verdict(0.02, 0.1, 0.0, 0.05).startswith("H55 v2 non démontrée")
    assert e20.verdict(0.02, 0.1, 0.0, 0.0, testable=False).startswith("H55 v2 démontrée sur la CDaR")
    assert e20.verdict(-0.1, -0.01, 0.2, 0.0) == "H55 v2 contredite"
    assert not e20.protocole_valide("**Statut : en attente de la validation finale de Victor.")
