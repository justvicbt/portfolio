"""Arrêts ratés : leur surcoût suit l'arrêt déplacé, disparaît avec lui, ou se retire à la demande."""
from dataclasses import replace

import numpy as np
import pytest

from paddock.rejeu.moteur import Pilote, apparier, arrets_rates, suivre_rates
from paddock.rejeu.moteur_v2 import arriver_v2, central_v2, tirer_v2

from .fabrique import AIR, ENTREE, N, SORTIE, course
from .test_moteur_v2 import par_v2

LOIN, RATE = 25.0, 12.0     # jamais à moins de 1,5 s d'une voiture, arrêt raté compris : chaque seconde se retrouve


def ratee(neutre=None, arret=20, **options):
    """CCC perd 12 s de trop à son arrêt du tour 20, au tour de sortie, seul en piste."""
    c = course(ecart_grille=LOIN, neutre=neutre, **options)
    T, j = c.T.copy(), c.col("CCC")
    T[arret + 1:, j] += RATE
    duree = np.full_like(T, np.nan)
    duree[2:] = np.diff(T[1:], axis=0)
    return replace(c, T=T, duree=duree)


def finir(c, plan, normal=False, tir=None, forcer=False):
    par = par_v2(sigma_file=0.0)
    p = Pilote(c, "CCC", par.modele, AIR, penalites=True)
    rates = suivre_rates(p, par, plan, normal)
    T, reste = arriver_v2(p, par, plan, tir or central_v2(par, 5, N), forcer, rates)
    return p, T, reste, rates


def plan(*tours):
    gommes = ["MEDIUM", "HARD", "MEDIUM", "HARD"]
    return [(1, "MEDIUM", 0), *((n + 1, g, 0) for n, g in zip(tours, gommes[1:]))]


def test_seuil_et_penalite():
    par = par_v2()
    def rates(c):
        return arrets_rates(Pilote(c, "CCC", par.modele, AIR, penalites=True), par)
    assert rates(ratee()) == {20: pytest.approx(RATE, abs=1e-5)}
    assert rates(course(ecart_grille=LOIN)) == {}
    c = ratee()
    penalisee = replace(c, penalites={"CCC": ((float(c.T[15, 2]), 10.0),)})       # 12 s dont 10 de pénalité : 2 s, normal
    assert penalisee.purges("CCC") == [20] and rates(penalisee) == {}


@pytest.mark.parametrize("vrais, choisis, paires", [
    ([20], [15], {20: 15}), ([10, 30], [30, 38], {10: 30, 30: 38}),              # même nombre : même rang
    ([10, 30], [30], {30: 30}), ([10, 30], [28], {30: 28}), ([10, 30], [12], {10: 12}),
    ([20], [5, 20], {20: 20}), ([20], [5, 22], {20: 22}), ([20], [18, 22], {20: 18}), ([10, 30], [], {})])
def test_apparier(vrais, choisis, paires):
    assert apparier(vrais, choisis) == paires


@pytest.mark.parametrize("tour", [14, 26])
def test_le_surcout_suit_l_arret_deplace_ou_se_retire(tour):
    """Même course sans arrêt raté : la différence est tout le surcoût, réparti comme la perte aux stands, ou rien."""
    _, sans, _, _ = finir(course(ecart_grille=LOIN), plan(tour))
    _, suivi, _, _ = finir(ratee(), plan(tour))
    _, retire, _, _ = finir(ratee(), plan(tour), normal=True)
    part = ENTREE / (ENTREE + SORTIE)
    np.testing.assert_allclose((suivi - sans)[0, [tour - 1, tour, tour + 1, N]], [0, part * RATE, RATE, RATE], atol=1e-4)
    np.testing.assert_allclose((retire - sans)[0, 1:], 0, atol=1e-4)


def test_refaire_l_arret_a_son_tour():
    c = ratee()
    par = par_v2(sigma_file=0.0)
    tir = tirer_v2(par, 5, N, 200, np.random.default_rng(0))
    p, T, _, rates = finir(c, plan(20), tir=tir)
    assert not rates.refaits and not rates.ajouts and (T[:, 1:] == p.T[1:]).all()          # le vrai plan reste la vraie course
    p, T, _, rates = finir(c, plan(20), normal=True, tir=tir)
    assert rates.refaits == {20} and (T[:, 1:20] == p.T[1:20]).all()
    np.testing.assert_allclose(p.T[N] - np.median(T[:, N]), RATE, atol=0.3)
    np.testing.assert_allclose(finir(c, plan(20), forcer=True)[1][0, 1:], p.T[1:], atol=1e-5)


def test_un_arret_supprime_emporte_son_surcout():
    c = replace(ratee(), plans={**course().plans, "CCC": plan(20, 30)})
    _, T, _, rates = finir(c, plan(30))
    assert list(rates.disparus) == [20] and not rates.ajouts
    _, T0, _, _ = finir(replace(course(ecart_grille=LOIN), plans=c.plans), plan(30))
    np.testing.assert_allclose(T[0, 21:], T0[0, 21:], atol=1e-4)


def test_un_arret_rate_deplace_sur_le_tour_d_un_autre_vrai_arret():
    c = replace(ratee(), plans={**course().plans, "CCC": plan(20, 30)})
    p, _, _, rates = finir(c, plan(30, 36))
    assert rates.ajouts == {30: pytest.approx(RATE, abs=1e-4)} and not rates.refaits and p.entrees == {20, 30}


@pytest.mark.parametrize("etat, tours, attendu", [("SC", (28, 29, 30), RATE), ("VSC", (28, 29), RATE), ("RED", (28, 29), 0.0)])
def test_arret_rate_deplace_sous_neutralisation(etat, tours, attendu):
    """Des secondes perdues à l'arrêt se paient entières, même au ralenti ; sous drapeau rouge, la voiture est déjà arrêtée."""
    neutre = dict.fromkeys(tours, etat)
    c = ratee(neutre)
    _, suivi, _, rates = finir(c, plan(28))
    _, retire, _, _ = finir(c, plan(28), normal=True)
    assert rates.ajouts == ({28: pytest.approx(RATE, abs=1e-4)} if attendu else {})
    if etat == "VSC":
        np.testing.assert_allclose((suivi - retire)[0, [27, 29]], [0, attendu], atol=1e-4)
    else:                                     # dans la file, les écarts se resserrent : seul le sens est sûr
        assert (suivi[0, 30] > retire[0, 30]) == bool(attendu)


def test_penalite_et_arret_rate_ensemble():
    """Vrai arrêt : 12 s de trop et 5 s de pénalité. Refait à la perte normale, il purge encore ses 5 s, une seule fois."""
    c = ratee()
    j = c.col("CCC")
    T = c.T.copy()
    T[21:, j] += 5
    duree = np.full_like(T, np.nan)
    duree[2:] = np.diff(T[1:], axis=0)
    c = replace(c, T=T, duree=duree, penalites={"CCC": ((float(T[15, j]), 5.0),)})
    p, T, reste, rates = finir(c, plan(20), normal=True)
    assert rates.refaits == {20} and reste[0] == 0
    np.testing.assert_allclose(p.T[N] - T[0, N], RATE, atol=1e-4)
    p, T, reste, rates = finir(c, plan(24))
    np.testing.assert_allclose(T[0, N] - finir(course(ecart_grille=LOIN), plan(24))[1][0, N], RATE + 5, atol=1e-4)
