"""Version 2 : file avec tours de retard, gommes ramenées vers les autres courses, intervalles réglés. Tout est fictif."""
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sqlalchemy import text

from paddock.rejeu.calibration_v2 import estimer_apriori, largeur_pour_couvrir
from paddock.rejeu.course import _liberations, _passages_longs
from paddock.rejeu.modele import Modele
from paddock.rejeu.moteur import Pilote, central, rejouer, tirer
from paddock.rejeu.moteur_v2 import (ALLURE_LIBEREE, PARAMETRES, Apriori, ParametresV2, attendre, central_v2, ramener,
                                     rejouer_v2, tirer_v2)
from paddock.rejeu.validation import Version2, prevoir
from paddock.rejeu.validation_v2 import choix, comparer, lignes_figees, valider_v2, vue
from paddock.socle.db import create_schema, get_engine

from .fabrique import AIR, N, PILOTES, course, modele, parametres
from .test_validation import LOIN, TRANS, _cas, bruiter, prete

VERT = 80.0


def par_v2(**k) -> ParametresV2:
    return ParametresV2(**vars(parametres()), **({"sigma_file": 3.0} | k))


def attendu(rivaux, entree, etat="SC", liberations=(), pertes=None, tours=3) -> np.ndarray:
    """Heures attendues dans une fenêtre ouverte au tour 11 ; rivaux : heures aux tours 10, 11... de chaque voiture."""
    TT = np.full((40, len(rivaux)), np.nan)
    for j, h in enumerate(rivaux):
        TT[10:10 + len(h), j] = h
    p = SimpleNamespace(course=SimpleNamespace(n_tours=39, liberations=liberations), TT=TT, etat=np.array([etat] * 40, object),
                        changements=np.zeros_like(TT, bool), fin=39, tour_vert=VERT)
    par = SimpleNamespace(sigma_file=0.0, pertes=np.array([20.0]), part_entree=0.2, autres=TRANS)
    return attendre(p, par, SimpleNamespace(file=np.zeros((1, 1))), 0, 11, 10 + tours, np.array([entree]), pertes or {})[0]


# Deux voitures dans le tour de tête, puis deux retardataires, déjà passés par la tête (880 s) quand la safety car sort.
TETE, DEUXIEME = [800, 880, 1000, 1120, 1240, 1360], [810, 889, 1001, 1121, 1241, 1361]
RETARD_A, RETARD_B = [890, 1005, 1124, 1243, 1363], [900, 1010, 1125, 1244, 1364]


def test_dans_le_meme_tour_la_place_suit_les_ecarts_d_entree():
    t = attendu([TETE, [840, 916, 1010, 1123, 1243]], 820.0)       # à mi-chemin des deux à l'entrée
    np.testing.assert_allclose(t, [898, 1005, 1121.5])


def test_jamais_calee_sur_une_voiture_d_un_autre_tour():
    """Entrée avec un tour de retard, juste devant les retardataires : la version 1 la collait à la deuxième, un tour plus loin."""
    t = attendu([TETE, DEUXIEME, RETARD_A, RETARD_B], 889.5)
    assert all(0 < r - x <= 1 for r, x in zip(RETARD_A[1:], t))
    dans_le_tour = attendu([TETE, DEUXIEME, RETARD_A, RETARD_B], 830.0)
    assert (dans_le_tour - np.array(DEUXIEME[1:4]) < 20).all()


def test_seule_dans_son_tour_puis_autorisee_a_le_reprendre():
    longs = [TETE + [1480, 1600, 1720], DEUXIEME + [1481, 1601, 1721]]
    garde = attendu(longs, 890.0, tours=5)
    np.testing.assert_allclose(np.diff(garde), 120)                 # elle suit la tête, avec son tour de retard
    libre = attendu(longs, 890.0, liberations=(1050.0,), tours=5)
    assert libre[0] == garde[0] and np.diff(libre)[2] == pytest.approx(ALLURE_LIBEREE * VERT)
    assert (libre >= np.array(DEUXIEME[1:6])).all()                 # sans jamais dépasser la file qu'elle rejoint


def test_une_voiture_qui_abandonne_ne_sert_pas_de_repere():
    en_panne = [812, 960]                                           # dernier tour très lent, puis plus rien
    avec, sans = attendu([TETE, DEUXIEME, en_panne], 815.0), attendu([TETE, DEUXIEME], 815.0)
    np.testing.assert_allclose(avec, sans)


def test_un_arret_dans_la_fenetre_fait_reculer():
    voitures = [TETE, DEUXIEME, [815, 893, 1003, 1122], [820, 897, 1004, 1123]]
    assert (attendu(voitures, 812.0, pertes={11: 20.0})[1:] > attendu(voitures, 812.0)[1:]).all()
    np.testing.assert_allclose(attendu(voitures, 812.0, "RED", pertes={11: 20.0}), attendu(voitures, 812.0, "RED"))


@pytest.mark.parametrize("options", [{}, {"neutre": {19: "SC", 20: "SC", 21: "SC"}, "ecart_grille": 1.0},
                                     {"neutre": {25: "SC", 26: "RED", 27: "RED"}, "rythmes": [0, 0, 0, 0, 0, 4.0]}])
def test_le_plan_reel_redonne_la_course_en_version_2(options):
    c, par = course(bruit=0.2, **options), par_v2(largeur=1.5)
    c = replace(c, liberations=(float(np.nanmin(c.T[20])),))
    for d in PILOTES:
        p = Pilote(c, d, par.modele, AIR)
        for tir in (central_v2(par, 5, N), tirer_v2(par, 5, N, 50, np.random.default_rng(0))):
            np.testing.assert_array_equal(rejouer_v2(p, par, p.plan, tir, forcer=True)[:, 1:], np.tile(p.T[1:], (len(tir.m), 1)))


def test_sans_neutralisation_la_file_ne_change_rien():
    c, par = course(ecart_grille=2.0, bruit=0.2), parametres()
    p = Pilote(c, "CCC", par.modele, AIR)
    plan = [p.plan[0], (12, "HARD", 0)]
    v1 = rejouer(p, par, plan, tirer(par, 5, N, 50, np.random.default_rng(0)))
    np.testing.assert_allclose(rejouer_v2(p, par_v2(), plan, tirer_v2(par_v2(), 5, N, 50, np.random.default_rng(0))), v1, atol=1e-5)
    assert not np.array_equal(v1[0], rejouer(p, par, plan, central(par, 5, N))[0])


def test_une_course_fragile_a_des_tirages_plus_ecartes():
    etroit, large = (tirer_v2(par_v2(largeur=f), 5, N, 5000, np.random.default_rng(0)) for f in (1.0, 1.5))
    np.testing.assert_allclose(large.aleas, 1.5 * etroit.aleas)
    np.testing.assert_allclose(large.m.std(axis=0), 1.5 * etroit.m.std(axis=0))
    np.testing.assert_allclose(large.m.mean(axis=0), etroit.m.mean(axis=0), atol=2e-3)


@pytest.mark.parametrize("options", [{"ecart_grille": 2.0}, {"ecart_grille": 1.2, "neutre": {25: "SC", 26: "SC"}}])
def test_la_version_2_non_plus_ne_lit_rien_apres_la_coupe(options):
    c, v2 = course(bruit=0.3, **options), Version2(Apriori(np.array([-.1, .3, .07, .06, .05]), np.array([.2, .1, .03, .03, .03])), 0.3, 4.0, 1.3)
    p, tour = prete(c), min(c.arrets("CCC"))
    a = prevoir(p, TRANS, "CCC", tour, v2)
    b = prevoir(replace(p, course=bruiter(c, ["CCC"], tour - 1)), TRANS, "CCC", tour, v2)
    assert "temps_v2_10" in a and a == pytest.approx(b, abs=0, nan_ok=True)
    seule = prevoir(p, TRANS, "CCC", tour)
    assert seule == pytest.approx({k: a[k] for k in seule}, abs=0, nan_ok=True)      # la version 1 ne bouge pas


def _mesure(se_niveau, se_pente, niveau=0.6, pente=0.10) -> Modele:
    m = np.array([0, niveau, pente, 0.04, -0.05])
    V = np.zeros((5, 5))
    V[1:, 1:] = np.diag([se_niveau, se_pente, se_pente, 0.002]) ** 2
    V[2, 4] = V[4, 2] = -0.5 * se_pente * 0.002
    return Modele(["MEDIUM", "HARD"], m, V, [1, 2, 3, 4], 0.0, {d: 90.0 for d in PILOTES}, np.array([0.01, 0.01]))


def test_ramener_selon_l_incertitude():
    a = Apriori(np.array([-0.1, 0.1, 0.06, 0.06, 0.05]), np.array([0.2, 0.1, 0.03, 0.03, 0.03]))
    c = course(ecart_grille=LOIN)
    precis, flou = ramener(_mesure(1e-4, 1e-5), c, a), ramener(_mesure(10.0, 1.0), c, a)
    np.testing.assert_allclose(precis.m[1:4], [0.6, 0.10, 0.04], atol=1e-3)
    np.testing.assert_allclose(flou.m[1:4], [0.1, 0.06, 0.05], atol=2e-3)
    demi = ramener(_mesure(0.1, 1e-5), c, a)                        # aussi incertain que dispersé : à mi-chemin
    assert demi.m[1] == pytest.approx(0.35, abs=0.01)
    assert demi.covariance[1, 1] == pytest.approx(0.1 ** 2 / 2, rel=0.02)
    assert flou.m[4] != -0.05 and precis.m[0] == flou.m[0] == 0     # la tendance suit, la référence reste nulle
    np.linalg.cholesky(flou.covariance[1:, 1:])


def test_apriori_retrouve_moyenne_et_dispersion():
    rng, vrais = np.random.default_rng(2), dict(zip(PARAMETRES, zip([-0.2, 0.1, 0.07, 0.06, 0.05], [0.25, 0.1, 0.04, 0.03, 0.03])))
    modeles = []
    for i in range(300):
        gommes = [["SOFT", "MEDIUM"], ["MEDIUM", "HARD"], ["SOFT", "MEDIUM", "HARD"], ["SOFT", "HARD"]][i % 4]
        t = {n: rng.normal(*v) for n, v in vrais.items()} | {"niveau_MEDIUM": 0.0}
        k, ref = len(gommes), "MEDIUM" if "MEDIUM" in gommes else gommes[0]
        m = np.array([t[f"niveau_{g}"] - t[f"niveau_{ref}"] for g in gommes] + [t[f"pente_{g}"] for g in gommes] + [-0.05])
        se = np.array([0.0 if g == ref else 0.1 for g in gommes] + [0.01] * k + [0.002])
        modeles.append(Modele(gommes, m + rng.normal(0, 1, len(m)) * se, np.diag(se ** 2),
                              [j for j in range(2 * k + 1) if se[j] > 0], 0.3, {}, np.zeros(k)))
    a = estimer_apriori(modeles)
    np.testing.assert_allclose(a.moyenne, [v[0] for v in vrais.values()], atol=0.04)
    np.testing.assert_allclose(a.dispersion, [v[1] for v in vrais.values()], rtol=0.2)


def test_largeur_reglee_pour_couvrir_80_pour_cent():
    e = np.random.default_rng(0).normal(0, 2.0, 20_000)
    d = pd.DataFrame({"reel": e, "prevu": 0.0, "bas": -1.2816, "haut": 1.2816})
    assert largeur_pour_couvrir(d) == pytest.approx(2.0, abs=0.05)
    assert largeur_pour_couvrir(d.assign(reel=e / 10)) == 1.0       # on n'est jamais plus étroit que la course solide


def test_messages_et_passages_longs():
    t0 = pd.Timestamp("2025-01-01T12:00:00Z")
    m = pd.DataFrame({"date": ["2025-01-01T13:00:00Z"] * 3 + ["2025-01-01T13:10:00.5Z"],
                      "message": ["SAFETY CAR DEPLOYED", "CAR 5 LAPPED", None, "LAPPED CARS MAY NOW OVERTAKE THE SAFETY CAR: 5, 31"]})
    assert _liberations(m, t0) == (4200.5,)
    passages = pd.DataFrame({"driver": list("ABCD"), "lap_number": [10, 11, 12, 13], "duree": [22.0, 23.0, 60.0, 900.0],
                             "etat": ["GREEN", "GREEN", "GREEN", "RED"]})
    laps = pd.DataFrame({"driver": list("ABE"), "lap_number": [5, 6, 34], "lap_time_s": [90.0, 91.0, 1168.0],
                         "track_status": "GREEN", "is_clean": [1, 1, 0]})
    assert _passages_longs(passages, laps) == {("C", 12), ("E", 34)}


def _deux_versions(e1, e2):
    f, g = _cas(e1, 5, 3), _cas(e2, 5, 3)
    for h in (3, 10):
        for a, b in (("temps_moteur", "temps_v2"), ("place_moteur", "place_v2"), ("bas", "bas_v2"), ("haut", "haut_v2")):
            f[f"{b}_{h}"] = g[f"{a}_{h}"]
        f[f"passage_long_{h}"], f[f"vsc_seule_{h}"] = np.arange(len(f)) < 5, np.arange(len(f)) < 30
    return f


@pytest.mark.parametrize("e1, e2, version", [(3, 2, "version 2"), (2, 2, "version 2"), (2, 3, "version 1")])
def test_choix_de_la_version(e1, e2, version):
    t = choix(_deux_versions(e1, e2)).set_index("horizon")
    assert t.loc[10, "version_du_site"] == version
    assert t.loc[10, "v2_moins_v1_s"] == pytest.approx(e2 - e1, abs=0.2)


def test_comparer_juge_chaque_version_sur_ses_propres_previsions():
    f = _deux_versions(6, 1)
    t = comparer(f)
    c1 = t["verdict"][t["verdict"]["condition"] == "C1"].set_index("version")["resultat"]
    assert c1[1] == "non remplie" and c1[2] == "remplie"
    d = t["dosage"].set_index(["version", "perimetre"])["cas"]
    assert d[1, "tous"] == 200 and d[2, "sans passage long"] == 195
    assert t["situations"].set_index(["version", "situation"]).loc[(2, "sans les VSC seules"), "cas"] == 170
    assert vue(f, 1) is f and vue(f, 2)["temps_moteur_10"].equals(f["temps_v2_10"])


def test_parametres_figes_par_circuit():
    communs = pd.DataFrame({"circuit": ["Monza", "inconnu"], "air": [0.36, 0.36], "duel_constante": [1.0, 0.2]})
    s = pd.DataFrame({"session_key": [7, 8], "circuit": ["Monza", "Ailleurs"], "year": [2023, 2024]})
    (monza, r), (ailleurs, _) = lignes_figees(s, communs, {"tau_solide": 0.3})
    assert (monza["duel_constante"], ailleurs["duel_constante"]) == (1.0, 0.2)
    assert ailleurs["circuit"] == "Ailleurs" and ailleurs["session_key"] == 8 and r == {"tau_solide": 0.3}


def test_la_validation_refuse_une_autre_base(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'autre.db'}")
    engine = get_engine()
    create_schema(engine)
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO sessions VALUES (1, 1, 2025, 'Monza', 'Italy', '2025-09-07', 53)"))
    with pytest.raises(ValueError, match="2023, 2024"):
        valider_v2(tmp_path)
