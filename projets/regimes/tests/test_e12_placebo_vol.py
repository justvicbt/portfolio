"""Tests d'E12 (placebo du ciblage de volatilité), sur données simulées uniquement."""
import numpy as np
import pandas as pd
import pytest

from experiences.audit_signaux import marche_simule
from experiences.e04_reference import cible_entrainement, poids_vol
from experiences.e12_placebo_vol import (PROTOCOLE, part_battue, placebos, position_vol, protocole_valide,
                                         rendements_nets, soutient, verdict)
from experiences.e03_placebo import rendements
from outils.risque import cdar


def test_placebos_gardent_les_memes_poids():
    pos = np.arange(250, dtype=float)
    p = placebos(pos, 20, 60, np.random.default_rng(0))
    assert p.shape == (20, 250)
    for ligne in p:
        np.testing.assert_array_equal(np.sort(ligne), pos)       # mêmes valeurs, donc même exposition moyenne
    assert not all((ligne == pos).all() for ligne in p)           # l'ordre change
    ligne = p[0]                                                   # à l'intérieur d'un bloc, la suite est conservée
    assert sum(np.diff(ligne) == 1) >= 250 - 5 - 1


def test_rendements_nets_comme_e03():
    rng = np.random.default_rng(1)
    pos, ret = rng.random(100), rng.normal(0, 0.01, 100)
    np.testing.assert_allclose(rendements_nets(pos, ret)[0], rendements(pos, ret)[0])


def test_du_test_le_timing_gagne_quand_la_vol_annonce_les_pertes():
    # marché à deux régimes : calme haussier, agité baissier (persistant). Cibler la vol doit battre ses placebos.
    d = marche_simule(graine=2, n=5300)
    pos, r = position_vol(d, "1990-01-01", "2010-04-30")
    vrai = cdar(rendements_nets(pos, r.values)[0])
    dist = cdar(rendements_nets(placebos(pos, 300, 60, np.random.default_rng(0)), r.values))
    assert part_battue(vrai, dist) >= 0.95


def test_du_test_un_timing_aleatoire_ne_bat_pas_ses_placebos():
    d = marche_simule(graine=2, n=5300)
    _, r = position_vol(d, "1990-01-01", "2010-04-30")
    pos = np.random.default_rng(4).uniform(0.3, 1.0, len(r))      # poids sans lien avec le marché
    vrai = cdar(rendements_nets(pos, r.values)[0])
    dist = cdar(rendements_nets(placebos(pos, 300, 60, np.random.default_rng(0)), r.values))
    assert 0.05 < part_battue(vrai, dist) < 0.95


def test_position_vol_comme_e04():
    d = marche_simule(graine=3, n=3000)
    pos, r = position_vol(d, "1995-01-01", "2001-06-29")
    w = poids_vol(d["ret"].loc[:"2001-06-29"], cible_entrainement(d["ret"]))
    np.testing.assert_allclose(pos, w.shift(2).reindex(r.index).fillna(0.0).values)


def test_regle_de_decision():
    assert soutient(0.95) and not soutient(0.949)
    assert verdict([True] * 6 + [False] * 2) == "non réfutée"
    assert verdict([True] * 2 + [False] * 6) == "réfutée"
    assert verdict([True] * 5 + [False] * 3) == "non concluant"
    assert part_battue(-0.3, np.array([-0.4, -0.3, -0.2, -0.5])) == 0.5   # égalité : pas battu


def test_verrou_de_validation():
    assert not protocole_valide("**Statut : en attente de la validation finale de Victor.")
    assert protocole_valide("**Statut : validé par Victor le 20/12/2026.")
