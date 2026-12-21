"""Tests d'E22 (variantes publiées du ciblage), sur données simulées."""
import numpy as np
import pandas as pd
import pytest

import experiences.e22_variantes as e22
from experiences.audit_signaux import marche_simule
from outils.anticipation import verifier_anticipation


def serie(valeurs, debut="2001-01-01"):
    return pd.Series(valeurs, index=pd.bdate_range(debut, periods=len(valeurs)))


def test_sigma_baisse_regle_des_trois_jours_et_dernier_jour_exclu():
    r = serie(np.r_[[-0.01, -0.02, -0.03, 0.01] + [0.0] * 18, [0.01] * 22])       # 2 mois
    s = e22.sigma_baisse(r)
    assert s.iloc[0] == pytest.approx(np.sqrt(0.01**2 + 0.02**2 + 0.03**2))
    assert s.iloc[1] == pytest.approx(s.iloc[0])          # 0 jour négatif : on ajoute le mois précédent


def test_exposition_appliquee_le_mois_suivant_et_plafonnee():
    r = serie(np.random.default_rng(0).normal(0, 0.02, 300))
    w = e22.expositions_mensuelles(r, "wang", c_baisse=0.01)
    assert (w <= 1).all() and w.index[0] == r.index.to_period("M")[0] + 1


def test_bongaerts_n_agit_que_dans_le_quintile_haut():
    rng = np.random.default_rng(1)
    vol = np.repeat(rng.choice([0.005, 0.03], size=200, p=[0.85, 0.15]), 21)
    r = serie(rng.normal(0, 1, len(vol)) * vol, "1985-01-01")
    w = e22.expositions_mensuelles(r, "bongaerts")
    assert (w < 1).sum() > 0 and (w < 1).mean() <= 0.25 and (w <= 1).all()


@pytest.mark.parametrize("regle", ["wang", "bongaerts"])
def test_positions_sans_anticipation(regle):
    d = marche_simule(graine=4, n=3200)
    calcul = lambda x: pd.Series(e22.positions_quotidiennes(x["ret"], e22.expositions_mensuelles(x["ret"], regle, 0.03)),
                                 index=x.index)
    assert not verifier_anticipation(calcul, d, chauffe=2700, max_dates=40).fuite


def test_du_test_une_exposition_appliquee_au_mois_meme_fuit():
    d = marche_simule(graine=4, n=3200)
    def fautif(x):
        w = e22.expositions_mensuelles(x["ret"], "wang", 0.03)
        w.index = w.index - 1                                  # appliquée au mois qui l'a produite
        return pd.Series(e22.positions_quotidiennes(x["ret"], w), index=x.index)
    assert verifier_anticipation(fautif, d, chauffe=2700, max_dates=40).fuite


def test_verdicts_et_verrou():
    assert e22.verdict("H58 v2", 0.01, 0.05) == "H58 v2 démontrée"
    assert e22.verdict("H58 v2", -0.05, -0.01) == "H58 v2 contredite"
    assert e22.verdict("H59 v2", -0.02, 0.03).startswith("H59 v2 non démontrée")
    assert not e22.protocole_valide("**Statut : en attente de la validation finale de Victor.")
