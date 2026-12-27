"""Code de validation, sur la course fictive et sur des cas inventés : rien ici ne lit la vraie base."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from paddock.rejeu.calibration import RESULTATS, Prete
from paddock.rejeu.modele import estimer
from paddock.rejeu.moteur import pertes_aux_stands
from paddock.rejeu.validation import (Bootstrap, cas_de_course, gains_des_autres, prevoir, resumer, resumer_undercuts,
                                      undercuts_de_course, verdict, vider)

from .fabrique import AIR, ENTREE, N, SORTIE, course, parametres

LOIN = 13.0
TRANS = parametres().autres


def prete(c) -> Prete:
    mod = estimer(c)
    return Prete(c, mod, *pertes_aux_stands(c, mod, AIR), "solide", None)


def bruiter(c, pilotes, coupe):
    """Remplace par du bruit tout ce que ces pilotes ont fait après la coupe, au milieu des autres voitures."""
    rng = np.random.default_rng(9)
    c = replace(c, propres=c.propres.copy(), **{k: getattr(c, k).copy() for k in (
        "T", "duree", "etat", "gomme", "age", "propre", "stands")})
    for d in pilotes:
        j = c.col(d)
        n = len(c.T) - coupe - 1
        c.T[coupe + 1:, j] = c.T[coupe + 1:, (j + 2) % 6] - rng.uniform(0.1, 1.0, n)
        c.duree[coupe + 1:, j] = rng.uniform(60, 200, n)
        c.age[coupe + 1:, j] = rng.integers(0, 40, n)
        c.etat[coupe + 1:, j] = rng.choice(["GREEN", "SC", "RED", "VSC"], n)
        c.gomme[coupe + 1:, j] = rng.choice(["MEDIUM", "HARD"], n)
        c.propre[coupe + 1:, j], c.stands[coupe + 1:, j] = rng.random(n) < 0.5, rng.random(n) < 0.5
        apres = (c.propres["driver"] == d) & (c.propres["lap_number"] > coupe)
        c.propres.loc[apres, ["lap_time_s", "fuel_corr_s"]] = rng.uniform(60, 200, (apres.sum(), 2))
    return c


@pytest.mark.parametrize("options", [{"ecart_grille": 2.0}, {"ecart_grille": 1.2, "neutre": {25: "SC", 26: "SC"}}])
def test_rien_de_ce_que_le_pilote_fait_apres_la_coupe_ne_change_une_prevision(options):
    c = course(bruit=0.3, **options)
    p, tour = prete(c), min(c.arrets("CCC"))
    brouille = bruiter(c, ["CCC"], tour - 1)
    a, b = prevoir(p, TRANS, "CCC", tour), prevoir(replace(p, course=brouille), TRANS, "CCC", tour)
    assert a == pytest.approx(b, abs=0, nan_ok=True)
    assert {"temps_moteur_3", "temps_repere1_10", "temps_repere2_10", "bas_10"} <= set(a)
    # Sans la copie vidée, la perte aux stands lirait encore les passages du pilote : le test voit bien la fuite.
    mod = estimer(c, sans=("CCC",))
    fuite = [pertes_aux_stands(x, mod, AIR, sans=("CCC",))[0] for x in (c, brouille)]
    ferme = [pertes_aux_stands(vider(x, {"CCC": tour - 1}), mod, AIR, sans=("CCC",))[0] for x in (c, brouille)]
    assert not np.array_equal(*fuite)
    np.testing.assert_array_equal(*ferme)


def test_undercut_aveugle_aux_deux_pilotes():
    c = course(ecart_grille=2.0, bruit=0.3, arrets=[18, 24, 20, 21, 22, 23])
    t = pd.DataFrame([{"attacker": "CCC", "rival": "DDD", "stop_lap": 20, "rival_stop_lap": 21, "neutralised": False,
                       "success": True, "p_sim": 0.4},
                      {"attacker": "CCC", "rival": "DDD", "stop_lap": 19, "rival_stop_lap": 21, "neutralised": False,
                       "success": True, "p_sim": 0.4}])
    p = replace(prete(c), pertes=np.full(6, ENTREE + SORTIE), raison="perte aux stands reprise de l'autre saison")
    a = undercuts_de_course(p, TRANS, t)
    b = undercuts_de_course(replace(p, course=bruiter(c, ["CCC", "DDD"], 19)), TRANS, t)
    assert a[0] == b[0] and 0 <= a[0]["p_moteur"] <= 1
    assert np.isnan(a[1]["p_moteur"]) and "aucun changement" in a[1]["motif"]


def test_reperes_calcules_a_la_main():
    c, d = course(ecart_grille=LOIN), "CCC"
    j, tour = c.col(d), min(c.arrets(d))
    r = prevoir(prete(c), TRANS, d, tour)
    rythme = c.duree[tour - 8:tour, j].mean()
    for h in (3, 10):
        attendu = c.T[tour - 1, j] + (h + 1) * rythme + ENTREE + SORTIE
        assert r[f"temps_repere1_{h}"] == pytest.approx(attendu, abs=0.05)
        # Gain des autres : tours +2 à +h de chacun, contre ses 8 derniers tours avant l'arrêt.
        gains = [c.duree[a + 2:a + h + 1, i].mean() - c.duree[a - 8:a, i].mean()
                 for i, a in ((c.col(x), min(c.arrets(x))) for x in c.pilotes if x != d)]
        assert r[f"autres_arrets_{h}"] == 5 and r[f"gain_autres_{h}"] == pytest.approx(np.median(gains))
        assert r[f"temps_repere2_{h}"] - r[f"temps_repere1_{h}"] == pytest.approx((h - 1) * np.median(gains), abs=1e-4)


def test_la_fenetre_du_gain_s_arrete_avant_l_arret_suivant():
    c = course(ecart_grille=LOIN)
    a = min(c.arrets("AAA"))
    c.plans["AAA"].append((a + 5, "MEDIUM", 0))            # deuxième arrêt au tour a + 4
    c.stands[a + 4:a + 6, 0] = True
    seul = gains_des_autres(replace(c, plans={d: c.plans[d] if d == "AAA" else [] for d in c.pilotes}), "FFF", 10)
    assert seul[0] == pytest.approx(c.duree[a + 2:a + 4, 0].mean() - c.duree[a - 8:a, 0].mean())


def test_le_moteur_exact_bat_les_reperes_sur_la_course_fictive():
    cas = pd.DataFrame(cas_de_course(prete(course(ecart_grille=LOIN, bruit=0.05)), TRANS))
    assert len(cas) == 6 and (cas["motif"] == "").all()
    erreur = {k: (cas[f"temps_{k}_10"] - cas["temps_reel_10"]).abs().mean() for k in ("moteur", "repere1", "repere2")}
    assert erreur["moteur"] < 0.5 < erreur["repere1"]
    assert erreur["moteur"] < erreur["repere2"] < erreur["repere1"]


def _cas(e_moteur, e_repere1, e_repere2, dedans=0.8, p_moteur=0.0, n_courses=20, par_course=10):
    """Cas inventés : erreurs en secondes données, temps réel fixé à 1000 s."""
    rng, n = np.random.default_rng(4), n_courses * par_course
    f = pd.DataFrame({"annee": 2025, "circuit": np.repeat([f"C{i}" for i in range(n_courses)], par_course),
                      "niveau": "solide", "motif": "", "age_retire": rng.integers(5, 40, n)})
    for h in (3, 10):
        f[f"temps_reel_{h}"], f[f"place_reelle_{h}"] = 1000.0, 5
        for nom, e in (("moteur", e_moteur), ("repere1", e_repere1), ("repere2", e_repere2)):
            f[f"temps_{nom}_{h}"] = 1000 + e * rng.choice([-1, 1], n) * rng.uniform(0.5, 1.5, n)
            f[f"place_{nom}_{h}"] = 5 + (p_moteur if nom == "moteur" else 0)
        juste = np.arange(n) % 100 < 100 * dedans
        f[f"bas_{h}"], f[f"haut_{h}"] = np.where(juste, 990.0, 1001.0), 1010.0
        for k in ("neutralisation", "autre_arret", "pneus_inconnus"):
            f[f"{k}_{h}"] = False
    return f


@pytest.mark.parametrize("arguments, attendu", [
    ((1, 5, 3), ["remplie", "remplie", "remplie", "apport démontré"]),
    ((5, 5, 5), ["non remplie", "remplie", "remplie", "apport non démontré"]),
    ((3, 5, 1), ["remplie", "remplie", "remplie", "aucun gain affiché"]),
    ((1, 5, 3, 0.7, 1.0), ["remplie", "non remplie", "non remplie", "apport démontré"])])
def test_verdict_selon_les_regles_du_protocole(arguments, attendu):
    assert verdict(_cas(*arguments))["resultat"].tolist() == attendu


def test_un_cas_sans_repere_2_reste_dans_les_autres_conditions():
    f = _cas(1, 5, 3)
    f.loc[:9, ["temps_repere2_10", "place_repere2_10"]] = np.nan
    assert verdict(f)["cas"].tolist() == [200, 200, 200, 190]


def test_dosage_retrouve_une_exageration():
    f, rng = _cas(1, 5, 3), np.random.default_rng(1)
    annonce = rng.uniform(0, 20, len(f))
    f["temps_repere1_10"], f["temps_moteur_10"] = 1100.0, 1100.0 - annonce
    f["temps_reel_10"] = 1100.0 - 0.6 * annonce - 1 + rng.normal(0, 0.5, len(f))
    t = resumer(f)["validation_dosage"].set_index("age_retire").loc["tous"]
    assert t["pente"] == pytest.approx(0.6, abs=0.03) and t["bas_95"] < 0.6 < t["haut_95"]


def test_bootstrap_par_course_plus_large_que_par_cas():
    """Dix courses où tous les cas se ressemblent : l'intervalle doit refléter dix observations, pas mille."""
    x = np.repeat(np.random.default_rng(0).normal(0, 1, 10), 100)
    m, bas, haut = Bootstrap(pd.Series(np.repeat(range(10), 100))).moyenne(x)
    assert m == pytest.approx(x.mean()) and haut - bas > 0.6
    seul = Bootstrap(pd.Series(range(1000)))
    assert np.diff(seul.moyenne(x)[1:])[0] < 0.2
    assert seul.mediane(x)[0] == pytest.approx(np.median(x))


def test_resume_des_undercuts():
    u = pd.DataFrame({"annee": 2025, "circuit": list("ABCDEFGH"), "neutralisee": [False] * 7 + [True],
                      "reussie": [True, False] * 4, "p_moteur": [0.9, 0.1] * 4, "p_simulateur": [0.6, 0.4] * 4})
    t = resumer_undercuts(u, {2025: 0.5}).set_index(["perimetre", "mesure"])["valeur"]
    assert t["sans neutralisation", "brier moteur"] == pytest.approx(0.01)
    assert t["sans neutralisation", "brier taux"] == pytest.approx(0.25)
    assert t["sans neutralisation", "aire sous la courbe, moteur"] == 1
    assert ("avec neutralisation", "brier moteur") in t.index


def test_le_verdict_se_recalcule_depuis_le_fichier_cas_par_cas(tmp_path):
    f = pd.DataFrame(cas_de_course(prete(course(ecart_grille=LOIN, bruit=0.3)), TRANS))
    f.to_csv(tmp_path / "cas.csv", index=False, float_format="%.10g")
    relu = pd.read_csv(tmp_path / "cas.csv")
    for nom, t in resumer(f).items():
        pd.testing.assert_frame_equal(resumer(relu)[nom], t, atol=1e-3, check_dtype=False)


def test_le_verdict_publie_vient_du_fichier_cas_par_cas_publie():
    """Sans relancer la validation : ses tableaux se recalculent depuis ses cas."""
    tables = resumer(pd.read_csv(RESULTATS / "validation_cas.csv"))
    for nom in ("validation_verdict", "validation_dosage"):
        publie = pd.read_csv(RESULTATS / f"{nom}.csv")
        pd.testing.assert_frame_equal(tables[nom], publie, rtol=2e-3, check_dtype=False)
