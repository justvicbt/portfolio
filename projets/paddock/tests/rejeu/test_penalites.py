"""Pénalités en temps : purgées au premier changement de pneus qui suit la sanction, sinon ajoutées au temps final."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from paddock.rejeu.course import _penalites, _purgees_sans_arret
from paddock.rejeu.moteur import Pilote, places
from paddock.rejeu.moteur_v2 import arriver_v2, central_v2, tirer_v2

from .fabrique import AIR, N, PILOTES, course
from .test_moteur_v2 import par_v2

LOIN = 40.0                  # s d'écart sur la grille : ni trafic ni duel, chaque seconde se retrouve à l'arrivée


def penalisee(tour=15, secondes=5.0, pilote="CCC", neutre=None, ecart_grille=LOIN, **options):
    """CCC s'arrête au tour 20. La sanction tombe 10 s après son passage au tour donné ; s'il s'arrête ensuite, son vrai tour
    d'entrée dure plus longtemps, comme dans les données."""
    c = course(ecart_grille=ecart_grille, neutre=neutre, **options)
    j = c.col(pilote)
    c = replace(c, penalites={pilote: ((float(c.T[tour, j]) + 10, secondes),)})
    e = c.purges(pilote)[0]
    if e is not None and not neutre:
        T = c.T.copy()
        T[e:, j] += secondes * 0.15
        T[e + 1:, j] += secondes * 0.85
        duree = np.full_like(T, np.nan)
        duree[2:] = np.diff(T[1:], axis=0)
        c = replace(c, T=T, duree=duree)
    return c


def finir(c, plan, pilote="CCC", tir=None, forcer=False):
    par = par_v2(sigma_file=0.0)
    p = Pilote(c, pilote, par.modele, AIR, penalites=True)
    T, reste = arriver_v2(p, par, plan, tir or central_v2(par, 5, N), forcer)
    return p, T, reste


def un_arret(tour):
    return [(1, "MEDIUM", 0), (tour + 1, "HARD", 0)]


def test_messages_de_penalite():
    m = pd.DataFrame({"date": [f"2025-01-01T12:0{i}:00Z" for i in range(6)], "message": [
        "FIA STEWARDS: 5 SECOND TIME PENALTY FOR CAR 18 (STR) - TRACK LIMITS (5TH OFFENCE)",
        "FIA STEWARDS: 10 SECOND TIME PENALTY FOR CAR 23 (ALB) -LEAVING THE TRACK AND GAINING AN ADVANTAGE ",
        "FIA STEWARDS: DRIVE THROUGH PENALTY FOR CAR 18 (STR) - SPEEDING IN THE PIT LANE",
        "FIA STEWARDS: 10 SECOND STOP/GO PENALTY FOR CAR 87 (BEA) - UNSAFE CONDITION",
        "FIA STEWARDS: PENALTY SERVED - 5 SECOND TIME PENALTY FOR CAR 18 (STR) - TRACK LIMITS (5TH OFFENCE)", None]})
    annoncees, purgees = _penalites(m, pd.Timestamp("2025-01-01T12:00:00Z"))
    assert annoncees == {"STR": ((0.0, 5.0),), "ALB": ((60.0, 10.0),)} and purgees == {"STR": ((240.0, 5.0),)}


def test_on_compare_les_heures_et_un_changement_sous_drapeau_rouge_ne_purge_rien():
    c = course()
    j = c.col("CCC")
    pendant = replace(c, penalites={"CCC": ((c.T[20, j] - 1, 5.0), (c.T[20, j] + 1, 10.0))})
    assert pendant.purges("CCC") == [20, None] and pendant.reste("CCC") == 10.0
    rouge = course(neutre={20: "RED"})
    assert replace(rouge, penalites={"CCC": ((0.0, 5.0),)}).purges("CCC") == [None]


def test_purgee_sans_changement_de_pneus():
    """Hülkenberg, Mexico 2026 : purge annoncée, aucun changement de pneus après la sanction."""
    c = replace(course(), penalites={"CCC": ((3000.0, 10.0),), "DDD": ((3000.0, 10.0),), "AAA": ((0.0, 5.0),)})
    assert _purgees_sans_arret(c, {"CCC": ((3300.0, 10.0),), "AAA": ((2000.0, 5.0),)}) == {"CCC": ()}


@pytest.mark.parametrize("c", [
    penalisee(), penalisee(tour=30), penalisee(ecart_grille=1.0),
    penalisee(tour=17, neutre={19: "SC", 20: "SC", 21: "SC"}, ecart_grille=1.0), penalisee(tour=17, neutre={20: "VSC", 21: "VSC"}),
    penalisee(tour=17, neutre={21: "SC", 22: "SC"}), penalisee(tour=17, neutre={18: "SC", 19: "SC", 20: "RED"})])
def test_le_plan_reel_redonne_la_course_penalites_comprises(c):
    par = par_v2()
    for tir in (None, tirer_v2(par, 5, N, 40, np.random.default_rng(0))):
        p, T, reste = finir(c, un_arret(20), tir=tir, forcer=True)
        np.testing.assert_allclose(T[:, 1:], np.tile(p.T[1:], (len(T), 1)), rtol=0, atol=1e-9)
        assert (reste == p.reste).all()


@pytest.mark.parametrize("arret, purgee", [(18, True), (22, True), (12, False)])
def test_la_penalite_suit_le_premier_arret_apres_la_sanction(arret, purgee):
    """Sanction au tour 15, purgée au tour 20. L'arrêt déplacé la prend, ou la laisse au temps final s'il tombe avant."""
    avec, sans = penalisee(), course(ecart_grille=LOIN)
    _, T, reste = finir(avec, un_arret(arret))
    _, T0, _ = finir(sans, un_arret(arret))
    assert reste[0] == (0 if purgee else 5)
    np.testing.assert_allclose(T[0, -1] + reste[0], T0[0, -1] + 5, atol=1e-5)
    np.testing.assert_allclose(T[0, arret - 1], T0[0, arret - 1], atol=1e-5)
    np.testing.assert_allclose(T[0, arret] - T0[0, arret], 0.75 if purgee else 0, atol=1e-5)       # 15 % au tour d'entrée


def test_un_arret_ajoute_avant_prend_la_penalite_de_l_arret_garde():
    plan = [(1, "MEDIUM", 0), (18, "HARD", 0), (21, "HARD", 0)]
    _, T, reste = finir(penalisee(), plan)
    _, T0, _ = finir(course(ecart_grille=LOIN), plan)
    assert reste[0] == 0
    np.testing.assert_allclose(T[0, [16, 18, 20, 21]] - T0[0, [16, 18, 20, 21]], [0, 5, 5, 5], atol=1e-5)


def test_un_arret_ajoute_purge_une_penalite_qui_attendait_l_arrivee():
    c = penalisee(tour=25)
    _, T, reste = finir(c, un_arret(20) + [(31, "MEDIUM", 0)])
    _, T0, _ = finir(course(ecart_grille=LOIN), un_arret(20) + [(31, "MEDIUM", 0)])
    assert c.reste("CCC") == 5 and reste[0] == 0
    np.testing.assert_allclose(T[0, -1], T0[0, -1] + 5, atol=1e-5)


def test_chaque_tirage_a_sa_propre_purge():
    """L'arrêt se termine avant ou après la sanction selon le tirage : 5 s partout, purgées ou ajoutées."""
    c, par = penalisee(tour=18), par_v2(sigma_file=0.0)
    p = Pilote(c, "CCC", par.modele, AIR, penalites=True)
    tir = tirer_v2(par, 5, N, 200, np.random.default_rng(0))
    c2 = replace(c, penalites={"CCC": ((float(np.median(arriver_v2(p, par, un_arret(26), tir)[0][:, 26])), 5.0),)})
    _, T, reste = finir(c2, un_arret(26), tir=tir)
    _, T0, _ = finir(replace(c2, penalites={}), un_arret(26), tir=tir)
    assert 50 < (reste == 5).sum() < 150 and set(reste) == {0, 5}
    np.testing.assert_allclose(T[:, 27] + reste, T0[:, 27] + 5, atol=1e-5)


@pytest.mark.parametrize("etat", ["SC", "VSC"])
def test_deplacer_une_purge_sous_neutralisation_rend_toute_sa_duree(etat):
    """L'arrêt quitte la fenêtre : sans pénalité ou avec elle, seules ses secondes changent de place."""
    c = penalisee(tour=17, neutre={20: etat, 21: etat}, ecart_grille=LOIN if etat == "VSC" else 1.0)
    j = c.col("CCC")
    assert c.purges("CCC") == [20]
    _, T, reste = finir(c, un_arret(30))
    _, T0, _ = finir(replace(c, penalites={}), un_arret(30))
    ecart = T[0] - T0[0]
    assert reste[0] == 0 and (ecart[1:20] == 0).all() and ecart[21] < 0       # il ne perd plus 5 s dans la fenêtre
    assert ecart[31] - ecart[29] == pytest.approx(5, abs=0.5)                  # il les perd à son nouvel arrêt
    if etat == "VSC":
        assert ecart[21] == pytest.approx(-5) and c.T[21, j] > 0


def test_places_avec_les_penalites_des_autres():
    c = course(ecart_grille=4.0)
    c = replace(c, penalites={"BBB": ((1e9, 5.0),)})
    par = par_v2()
    p = Pilote(c, "CCC", par.modele, AIR, penalites=True)
    t = p.T[[p.fin]]
    assert places(p, t)[0] == 2 and places(p, t, reste=2.0)[0] == 3
    assert places(Pilote(c, "CCC", par.modele, AIR), t)[0] == 3               # sans les demander, rien ne change


def test_un_tour_de_plus_l_emporte_sur_une_penalite():
    c = course(ecart_grille=4.0)
    T = c.T.copy()
    T[N, c.col("CCC"):] = np.nan                                               # CCC et la suite ont un tour de retard
    c = replace(c, T=T, penalites={"BBB": ((1e9, 30.0),)})
    p = Pilote(c, "CCC", par_v2().modele, AIR, penalites=True)
    assert p.fin == N - 1 and places(p, p.T[[p.fin]])[0] == 3
