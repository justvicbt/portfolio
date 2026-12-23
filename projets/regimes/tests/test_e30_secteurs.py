"""Tests d'E30 (préparation) : chargeur gardé sur un FAUX fichier, mesures et filtres sur données simulées."""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

import experiences.e30_secteurs as e30
from experiences.e21_choc_protection import simuler

FAUX = """This file was created using the 202610 CRSP database.

  Average Value Weighted Returns -- Daily
,Agric,Food ,Other
19260701,  ILLISIBLE,  0.10,  0.20
19891229,  ILLISIBLE,  0.10,  0.20
19900102,   1.50,  -0.25,   0.00
19900103, -99.99,   0.40,   0.10
20071231,   0.30,-999,      0.20
20080102,  ILLISIBLE,  0.10,  0.20

  Average Equal Weighted Returns -- Daily
,Agric,Food ,Other
19900102,  77.00,  77.00,  77.00

Copyright 2026 Eugene F. Fama and Kenneth R. French
"""


def test_reserve_et_apres_2007_jamais_convertis():
    """Les rendements hors fenêtre sont illisibles : s'ils étaient convertis, float() échouerait."""
    r = e30.lire(FAUX)
    assert list(r.index.strftime("%Y%m%d")) == ["19900102", "19900103", "20071231"]


def test_ponderation_capitalisation_manquants_et_pourcentages():
    r = e30.lire(FAUX)
    assert list(r.columns) == ["Agric", "Food", "Other"] and r.abs().max().max() == pytest.approx(0.015)
    assert r.loc["1990-01-02", "Agric"] == pytest.approx(0.015) and r.loc["1990-01-02", "Food"] == pytest.approx(-0.0025)
    assert np.isnan(r.loc["1990-01-03", "Agric"]) and np.isnan(r.loc["2007-12-31", "Food"])
    assert e30.univers(r) == ["Other"]


def test_refus_avant_1990_toujours_et_apres_2007_sans_protocole(monkeypatch):
    for valide in (False, True):
        monkeypatch.setattr(e30, "apres_2007_autorise", lambda v=valide: v)
        with pytest.raises(ValueError, match="réserve"):
            e30.lire(FAUX, debut="1989-12-31")
    monkeypatch.setattr(e30, "apres_2007_autorise", lambda: False)
    with pytest.raises(ValueError, match="étape A"):
        e30.lire(FAUX, fin="2008-01-02")
    monkeypatch.setattr(e30, "apres_2007_autorise", lambda: True)
    assert len(e30.lire(FAUX.replace("20080102,  ILLISIBLE", "20080102,  1.00"), fin="2008-01-02")) == 4


VALIDE = "- **Statut de l'étape {} : validé par Victor le 01/01/2027.**\n"


def test_verrou_il_faut_a_passee_et_b_validee(monkeypatch, tmp_path):
    monkeypatch.setattr(e30, "RACINE", tmp_path)
    protocole, verdict = tmp_path / "docs/protocoles/E30_vitesse_secteurs.md", tmp_path / "resultats/experiences/e30_a_verdict.csv"
    for p in (protocole, verdict):
        p.parent.mkdir(parents=True)

    def ouvert(texte, rho=None, episodes=100):
        protocole.write_text(texte)
        verdict.unlink(missing_ok=True)
        if rho is not None:
            pd.DataFrame([{"rho": rho, "garch_q95": 0.16, "gjr_q95": 0.25, "episodes": episodes}]).to_csv(verdict, index=False)
        return e30.apres_2007_autorise()

    a, b = VALIDE.format("A"), VALIDE.format("B")
    assert not e30.apres_2007_autorise()                               # aucun protocole
    assert ouvert(a + b, 0.40)                                         # seul cas ouvert
    assert not ouvert(a, 0.40)                                         # A passée, B non validée
    assert not ouvert(a + b)                                           # B validée, A jamais lancée
    assert not ouvert(a + b, 0.20) and not ouvert(a + b, 0.25)         # A sous un nul, ou juste au seuil
    assert not ouvert(a + b, float("nan")) and not ouvert(a + b, 0.40, episodes=29)
    assert not ouvert("- **Statut : validé par Victor le 01/01/2027.**\n", 0.40)              # ancien statut unique
    assert not ouvert(a + "Le verrou exige « Statut de l'étape B : validé par Victor le 01/01/2027. »\n", 0.40)
    assert not ouvert(a + "- **Statut de l'étape B : verrouillée.**\n", 0.40)


def test_statut_d_une_etape_ne_vaut_pas_pour_l_autre(monkeypatch, tmp_path):
    monkeypatch.setattr(e30, "RACINE", tmp_path)
    p = tmp_path / "docs/protocoles/E30_vitesse_secteurs.md"
    p.parent.mkdir(parents=True)
    p.write_text(VALIDE.format("A"))
    assert e30.statut_valide("A") and not e30.statut_valide("B")


def test_tableau_absent_ou_double_refuse():
    with pytest.raises(ValueError, match="un seul attendu"):
        e30.lire(FAUX.replace("Value Weighted", "Equal Weighted"))
    with pytest.raises(ValueError, match="un seul attendu"):
        e30.lire(FAUX.replace("Equal Weighted", "Value Weighted"))


def panneau(T=4500, S=12, graine=0):
    """Secteurs GJR de levier croissant (gamma), même volatilité de long terme."""
    rng, g = np.random.default_rng(graine), np.linspace(0, 0.18, S)
    r = np.column_stack([simuler({"mu": 0.0003, "omega": 1e-4 * 0.03, "alpha": 0.10 - x / 2, "beta": 0.87, "gamma": x}, T, 1, rng,
                                 rng.standard_normal((1, T)))[0] for x in g])
    return pd.DataFrame(r, index=pd.bdate_range("1990-01-01", periods=T)), g


def test_du_test_le_levier_construit_est_retrouve():
    r, g = panneau()
    l = e30.levier(r.to_numpy())
    assert spearmanr(l, g).statistic > 0.7 and l[-1] > 0.05


def test_levier_egale_le_calcul_direct():
    r = np.random.default_rng(1).normal(0, 0.01, (120, 2))
    y = [np.log((r[t + 1:t + 21, 0] ** 2).mean() / (r[t - 20:t, 0] ** 2).mean()) for t in range(20, 100)]
    assert e30.levier(r)[0] == pytest.approx(-np.corrcoef(r[20:100, 0], y)[0, 1])


def test_troncature_la_premiere_moitie_ignore_la_seconde(monkeypatch):
    """Changer 1999–2007 ne change ni L(1990–1998), ni l'exposition décidée avant."""
    monkeypatch.setattr(e30, "N_BOOT", 3)
    r, _ = panneau()
    s = r.copy()
    s.loc["1999-01-01":] *= 3
    a, b = e30.preliminaire(r)[0], e30.preliminaire(s)[0]
    np.testing.assert_array_equal(a.levier_1990_1998, b.levier_1990_1998)
    assert not np.allclose(a.valeur_timing_1999_2007, b.valeur_timing_1999_2007)


def test_valeur_du_timing_nulle_si_l_exposition_est_constante():
    r, _ = panneau(1500, 3)
    v = e30.valeur_timing(r, pd.Series(10.0, index=r.columns), r.index[100])      # cible énorme : exposition 1 partout
    np.testing.assert_allclose(v, 0, atol=1e-12)


def test_decision():
    assert e30.decision(0.6, 0.1).startswith("H67 v2 passe")
    assert "a)" in e30.decision(0.49, 0.2) and "b)" in e30.decision(0.7, -0.01) and "b)" in e30.decision(0.7, float("nan"))
