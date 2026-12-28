"""Tours courus et place à l'arrivée quand un tirage perd ou reprend un tour."""
from dataclasses import replace

import numpy as np

from paddock.rejeu.moteur import Pilote, arrivee, places

from .fabrique import AIR, N, course
from .test_moteur_v2 import par_v2


def pilote(c, d="CCC"):
    return Pilote(c, d, par_v2().modele, AIR, penalites=True)


def test_un_tour_perdu_se_compte_a_l_arrivee_du_premier():
    """CCC, 3e, puis si lent que le premier finit pendant son avant-dernier tour. FFF, vraiment à un tour, passe devant."""
    c = course(ecart_grille=6.0)
    T = c.T.copy()
    vainqueur = c.T[N, 0]
    T[N - 1:, 5] = vainqueur + 50, np.nan                               # FFF s'arrête à N - 1, 50 s après le premier
    p = pilote(replace(c, T=T))
    lent = p.T.copy()
    lent[30:] += vainqueur - p.T[N - 1] + 1                             # finit son tour N - 1 une seconde après le premier
    T2 = np.stack([p.T, lent, lent + 70])
    tours, rang = arrivee(p, T2, np.zeros(3))
    assert tours.tolist() == [N, N - 1, N - 1]
    assert rang.tolist() == [3, 5, 6]                                    # derrière les 4 qui ont un tour de plus, puis FFF selon le temps


def test_un_tour_repris():
    """CCC, à un tour en vrai, finit son dernier tour avant l'arrivée du premier : il en court un de plus."""
    c = course(ecart_grille=6.0)
    T = c.T.copy()
    retard = c.T[N, 0] + 20 - c.T[N - 1, 2]
    T[1:N, 2] += retard
    T[N, 2] = T[N, 5] = np.nan                                           # CCC et FFF à un tour, FFF devant
    p = pilote(replace(c, T=T))
    assert p.fin == N - 1
    vite = p.T.copy()
    vite[1:N] -= 21
    t = np.stack([p.T[:N], vite[:N]])
    tours, rang = arrivee(p, t, np.zeros(2))
    assert tours.tolist() == [N - 1, N]
    assert rang[0] == places(p, p.T[[N - 1]])[0] == 6 and rang[1] == 5   # devant FFF, qui garde son tour de retard
    assert arrivee(p, t[:1], np.zeros(1))[0][0] == N - 1


def test_une_penalite_ne_compte_qu_a_nombre_de_tours_egal():
    c = course(ecart_grille=6.0)
    T = c.T.copy()
    T[N - 1:, 5] = c.T[N, 0] + 50, np.nan
    p = pilote(replace(c, T=T, penalites={"FFF": ((1e9, 300.0),)}))
    lent = p.T.copy()
    lent[30:] += c.T[N, 0] - p.T[N - 1] + 70
    tours, rang = arrivee(p, lent[None], np.zeros(1))
    assert tours[0] == N - 1 and rang[0] == 5                             # FFF a fini avant lui, mais prend 300 s
