"""Moteur de rejeu sur une course fictive dont on connaît l'usure, la perte aux stands et l'air sale."""
import numpy as np
import pytest

from paddock.rejeu.moteur import (ECART_BLOQUE_S, Pilote, central, etat_pneu, pertes_aux_stands, places, refus, rejouer,
                                  tirer)
from paddock.rejeu.modele import estimer

from .fabrique import AIR, ENTREE, N, NIVEAU_H, PENTE_H, PENTE_M, PILOTES, SORTIE, TENDANCE, course, modele, parametres

TOUJOURS, JAMAIS = (50, 0, 0, 0), (-50, 0, 0, 0)
LOIN = 13.0                  # s sur la grille : jamais d'air sale, même après un arrêt de 20 s ou avec un tour de retard
DUEL = {"rythmes": [0, 0, -0.6, 0, 0, 0], "ecart_grille": 2.0, "arrets": [36] * 6}


def pilote(c, nom="CCC", rythmes=None, **k):
    return Pilote(c, nom, modele(rythmes), AIR, **k)


def joue(p, par, plan, **k):
    return rejouer(p, par, plan, central(par, len(p.rivaux), N), **k)[0]


@pytest.mark.parametrize("options", [{}, {"ecart_grille": 0.8}, {"neutre": {12: "VSC", 13: "VSC"}},
                                     {"neutre": {19: "SC", 20: "SC", 21: "SC"}},
                                     {"neutre": {25: "SC", 26: "RED", 27: "RED"}, "ecart_grille": 1.0}])
def test_le_plan_reel_recalcule_redonne_la_course(options):
    c, par = course(bruit=0.2, **options), parametres()
    for d in PILOTES:
        p = pilote(c, d)
        for tir in (central(par, 5, N), tirer(par, 5, N, 50, np.random.default_rng(0))):
            np.testing.assert_array_equal(rejouer(p, par, p.plan, tir, forcer=True)[:, 1:],
                                          np.tile(p.T[1:], (len(tir.m), 1)))


def test_le_controle_d_identite_recalcule_vraiment():
    p, par = pilote(course(ecart_grille=LOIN)), parametres()
    p.surcout[p.plan[1][0]] += 1.0
    assert joue(p, par, p.plan, forcer=True)[-1] == pytest.approx(p.T[-1] + 1.0, abs=1e-5)


def test_arret_deplace_seul_en_piste():
    """Loin de tous, l'effet d'un arrêt avancé se calcule à la main, à partir des pentes."""
    c, par = course(ecart_grille=LOIN), parametres()
    p = pilote(c)
    plan = [p.plan[0], (p.plan[1][0] - 5, "HARD", 0)]
    attendu = sum(np.dot(modele().ligne(*etat_pneu(plan, n), n) - modele().ligne(*etat_pneu(p.plan, n), n), modele().m)
                  for n in range(1, N + 1))
    assert joue(p, par, plan)[-1] - p.T[-1] == pytest.approx(attendu, abs=1e-4)


def test_pneu_neuf_perte_et_part_d_entree_retrouves():
    pertes, part = pertes_aux_stands(course(ecart_grille=LOIN), modele(), AIR)
    assert len(pertes) == 6
    np.testing.assert_allclose(pertes, ENTREE + SORTIE, atol=1e-4)
    assert part == pytest.approx(ENTREE / (ENTREE + SORTIE))
    assert len(pertes_aux_stands(course(ecart_grille=LOIN), modele(), AIR, sans=("AAA", "BBB"))[0]) == 4


def test_une_reparation_n_entre_pas_dans_les_pertes():
    c = course(ecart_grille=LOIN)
    j, sortie = c.col("BBB"), c.arrets("BBB")
    c.duree[max(sortie) + 1, j] += 600.0
    pertes, _ = pertes_aux_stands(c, modele(), AIR)
    assert len(pertes) == 5 and pertes.max() < 25


def test_estimer_retrouve_les_pentes_et_les_niveaux():
    c = course(ecart_grille=LOIN, rythmes=[0, 0.02, 0.04, 0.06, 0.08, 0.1], bruit=0.01,
               arrets=[10, 14, 18, 22, 26, 30])
    m = estimer(c, sans=("FFF",))
    assert m.gommes == ["MEDIUM", "HARD"]
    np.testing.assert_allclose(m.m, [0, NIVEAU_H, PENTE_M, PENTE_H, TENDANCE], atol=0.02)
    assert "FFF" not in m.niveaux and m.niveaux["CCC"] == pytest.approx(90.04, abs=0.05)


def test_un_rival_qu_on_ne_passe_pas_bloque():
    """CCC s'arrête au tour 2, ressort dernier, puis rattrape FFF."""
    rythmes, c = DUEL["rythmes"], course(**DUEL)
    p = pilote(c, rythmes=rythmes)
    plan = [p.plan[0], (3, "HARD", 0)]
    bloque = joue(p, parametres(rythmes, duel=JAMAIS), plan)
    libre = joue(p, parametres(rythmes, duel=TOUJOURS), plan)
    assert bloque[-1] > libre[-1] + 1
    derniere = p.TT[:, p.rivaux.index("FFF")]
    derriere = [n for n in range(5, 35) if 0 < bloque[n] - derniere[n] < 1]
    np.testing.assert_allclose(bloque[derriere[1:]] - derniere[derriere[1:]], ECART_BLOQUE_S, atol=1e-5)
    assert len(derriere) > 5
    assert places(p, bloque[[30]], 30)[0] > places(p, libre[[30]], 30)[0]


def test_la_chance_de_passer_s_use_avec_un_tirage_par_rival():
    """Part des tirages passés après k tours = 1 - (1 - p)^k quand la probabilité par tour est constante."""
    rythmes, c, q = DUEL["rythmes"], course(**DUEL), 0.2
    p = pilote(c, rythmes=rythmes)
    par = parametres(rythmes, duel=(np.log(q / (1 - q)), 0, 0, 0), tau=0)
    tir = tirer(par, 5, N, 4000, np.random.default_rng(3))
    tir.m[:], tir.duel[:] = par.modele.m, par.autres.duel
    T = rejouer(p, par, [p.plan[0], (3, "HARD", 0)], tir)
    j = p.rivaux.index("FFF")
    engage = next(n for n in range(4, N) if (T[:, n] - p.TT[n, j] < ECART_BLOQUE_S + 0.01).any())
    parts = [(T[:, engage + k] < p.TT[engage + k, j]).mean() for k in range(4)]
    reste = 1 - np.array(parts)
    np.testing.assert_allclose(reste[1:] / reste[:-1], 1 - q, atol=0.03)


def test_arret_sous_safety_car_coute_moins_et_les_ecarts_d_avant_s_effacent():
    c, par = course(neutre={24: "SC", 25: "SC", 26: "SC"}), parametres(duel=TOUJOURS)
    p = pilote(c)
    tot, sous_sc = joue(p, par, [p.plan[0], (11, "HARD", 0)]), joue(p, par, [p.plan[0], (26, "HARD", 0)])
    assert places(p, sous_sc[[26]], 26)[0] >= places(p, p.T[[26]], 26)[0]
    assert abs(tot[26] - p.T[26]) < 6          # tout le peloton tient en 5 s derrière la safety car
    rouge = pilote(course(neutre={24: "SC", 25: "RED", 26: "RED"}))
    gratuit = joue(rouge, par, [rouge.plan[0], (26, "HARD", 0)])
    assert places(rouge, gratuit[[26]], 26)[0] <= places(p, sous_sc[[26]], 26)[0]


def test_arret_sous_vsc_deplace_garde_la_vsc_du_pilote():
    """Le tour réel sous VSC est propre au pilote : 25 s de plus que le plateau ne sont pas le prix de son arrêt."""
    c, par = course(ecart_grille=LOIN, neutre={20: "VSC"}), parametres()
    j = c.col("CCC")
    c.T[20:, j] += 25.0
    c.duree[20, j] += 25.0
    p = pilote(c)
    assert 20 in p.entrees
    gain = p.T[-1] - joue(p, par, [p.plan[0], (22, "HARD", 0)])[-1]
    assert abs(gain) < 6


def test_la_prevision_ne_lit_rien_apres_la_coupe():
    c, par = course(bruit=0.2), parametres()
    j, k = c.col("CCC"), 19
    avant = rejouer(pilote(c, coupe=k), par, c.plans["CCC"], tirer(par, 5, N, 20, np.random.default_rng(0)))
    for t in (c.T, c.duree):
        t[k + 1:, j] += 1000.0
    c.etat[k + 1:, j], c.stands[k + 1:, j], c.propre[k + 1:, j] = "SC", True, False
    c.gomme[k + 1:, j], c.age[k + 1:, j] = None, np.nan
    apres = rejouer(pilote(c, coupe=k), par, c.plans["CCC"], tirer(par, 5, N, 20, np.random.default_rng(0)))
    np.testing.assert_array_equal(avant, apres)


def test_la_prevision_retrouve_une_course_sans_bruit():
    c, par = course(ecart_grille=LOIN), parametres()
    p = pilote(c, coupe=19, fin=31)
    vrai = c.T[:32, c.col("CCC")]
    np.testing.assert_allclose(joue(p, par, p.plan)[20:], vrai[20:], atol=1e-4)
    repere = parametres()
    repere.modele.m[:] = 0
    constant = rejouer(Pilote(c, "CCC", repere.modele, 0.0, coupe=19, fin=31), repere, p.plan,
                       central(repere, 5, N), duels=False)[0]
    assert np.diff(constant[22:]).std() < 1e-6     # le repère garde un rythme constant


def test_tirages_de_covariance_voulue():
    mod = modele()
    V = np.array([[0.04, 0.001, 0, 0], [0.001, 0.0004, 0, 0], [0, 0, 0.0001, 0], [0, 0, 0, 0.0001]])
    mod.covariance[1:, 1:] = V
    tir = mod.tirer(np.random.default_rng(0).standard_normal((200_000, 4)))
    assert (tir[:, 0] == 0).all()              # la gomme de référence n'est pas tirée
    np.testing.assert_allclose(np.cov(tir[:, 1:].T), V, atol=5e-4)


def test_plans_refuses():
    c, g = course(), ["MEDIUM", "HARD"]
    assert refus(c, [(1, "MEDIUM", 0), (20, "HARD", 0)], g) is None
    assert "trop long" in refus(c, [(1, "MEDIUM", 0), (35, "HARD", 0)], g)
    assert "deux gommes" in refus(c, [(1, "MEDIUM", 0), (20, "MEDIUM", 0)], g)
    assert "SOFT" in refus(c, [(1, "MEDIUM", 0), (20, "SOFT", 0)], g)
    assert "ne se suivent pas" in refus(c, [(1, "MEDIUM", 0), (20, "HARD", 0), (12, "MEDIUM", 0)], g)
