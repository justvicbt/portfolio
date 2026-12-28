"""Sur la vraie base : le plan réel redonne chaque course, et Suzuka 2025 redonne les résultats versionnés."""
import numpy as np
import pandas as pd
import pytest

from paddock.rejeu.__main__ import reference
from paddock.rejeu.calibration import RESULTATS, preparer, transversaux
from paddock.rejeu.course import charger, fin_relance
from paddock.rejeu.calibration_v2 import lire_v2
from paddock.rejeu.modele import rythme_attendu
from paddock.rejeu.moteur import Parametres, Pilote, central, rejouer
from paddock.rejeu.moteur_v2 import arriver_v2, tirer_v2
from paddock.rejeu.validation import cas_de_course, parametres_v2
from paddock.rejeu.validation_v2 import comparer
from paddock.socle.db import chemin_base, copie, get_engine, read_sql
from paddock.tableau.data import race_laps

pytestmark = pytest.mark.skipif(not chemin_base().exists(), reason="base Paddock absente (python -m paddock charger)")


def test_le_plan_reel_redonne_la_course_de_chaque_pilote_modifiable():
    t, n = pd.read_csv(RESULTATS / "parametres.csv"), 0
    reglages = pd.read_csv(RESULTATS / "parametres_v2.csv").set_index("session_key")
    for r in t[t["niveau"] != "indisponible"].to_dict("records"):
        p = preparer(get_engine(), r["session_key"], r["air"])
        assert p.niveau == r["niveau"]
        par = Parametres(p.modele, p.pertes, p.part_entree, transversaux(pd.Series(r)))
        par2 = parametres_v2(par, lire_v2(reglages.loc[r["session_key"]], p.niveau), p.course, (), "reprise" in (p.raison or ""))
        attendu = rythme_attendu(p.course, p.modele)
        for d in set(p.course.pilotes) - set(p.course.raisons):
            if any(x[1] not in p.modele.gommes for x in p.course.plans[d]):
                continue
            pilote = Pilote(p.course, d, p.modele, r["air"], attendu=attendu)
            T = rejouer(pilote, par, pilote.plan, central(par, len(pilote.rivaux), p.course.n_tours), forcer=True)[0]
            assert np.abs(T[1:] - pilote.T[1:pilote.fin + 1]).max() < 1e-3, (p.course.nom, d)
            pilote2 = Pilote(p.course, d, par2.modele, r["air"], attendu=attendu, penalites=True)
            tir = tirer_v2(par2, len(pilote2.rivaux), p.course.n_tours, 5, np.random.default_rng(0))
            T, reste = arriver_v2(pilote2, par2, pilote2.plan, tir, forcer=True)
            assert (T[:, 1:] == pilote2.T[1:pilote2.fin + 1]).all() and (reste == pilote2.reste).all(), (p.course.nom, d)
            n += 1
    assert n > 500


@pytest.mark.parametrize("circuit, fin", [("Monte Carlo", 70), ("Zandvoort", 4), ("Monza", 6), ("Mexico City", 47)])
def test_nouveaux_departs_de_2026(circuit, fin):
    e = get_engine()
    sk = read_sql(e, "SELECT session_key FROM sessions WHERE year = 2026 AND circuit = :c", c=circuit)
    if sk.empty:
        pytest.skip(f"{circuit} 2026 n'est pas chargé")
    sk = int(sk.iloc[0, 0])
    assert fin_relance(race_laps(copie([sk]), sk)) == fin
    assert (charger(copie([sk]), sk).etat[fin] == "RED").any()


@pytest.mark.parametrize("version, fichier", [(1, "suzuka_2025_NOR"), (2, "suzuka_2025_NOR_v2")])
def test_suzuka_redonne_les_resultats_versionnes(version, fichier):
    versionne = pd.read_csv(RESULTATS / f"{fichier}.csv")
    pd.testing.assert_frame_equal(reference(version=version).astype({"arrets": int}), versionne, atol=2e-3, rtol=2e-3)


@pytest.mark.parametrize("circuit, annee", [("Monte Carlo", 2026), ("Catalunya", 2025), ("Baku", 2026)])
def test_la_version_1_donne_toujours_les_previsions_publiees(circuit, annee):
    """Trois courses à safety car : la version 2 vit à côté, elle ne change rien à la version 1."""
    t, publie = pd.read_csv(RESULTATS / "parametres.csv"), pd.read_csv(RESULTATS / "validation_cas.csv")
    r = t[(t["circuit"] == circuit) & (t["annee"] == annee)].iloc[0]
    p = preparer(get_engine(), int(r["session_key"]), r["air"])
    refait = pd.DataFrame(cas_de_course(p, transversaux(r)))
    publie = publie[(publie["circuit"] == circuit) & (publie["annee"] == annee)].reset_index(drop=True)
    colonnes = [c for c in refait if c.startswith(("temps", "place", "bas", "haut"))]
    assert len(refait) == len(publie)
    np.testing.assert_allclose(refait[colonnes].astype(float), publie[colonnes].astype(float), atol=1e-5)


def test_les_tableaux_du_reglage_viennent_du_fichier_cas_par_cas():
    tables = comparer(pd.read_csv(RESULTATS / "v2_reglage_cas.csv"))
    for nom in ("verdict", "choix", "situations"):
        pd.testing.assert_frame_equal(tables[nom], pd.read_csv(RESULTATS / f"v2_reglage_{nom}.csv", keep_default_na=nom != "choix"),
                                      rtol=2e-3, check_dtype=False)
