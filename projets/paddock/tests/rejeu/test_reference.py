"""Sur la vraie base : le plan réel redonne chaque course, et Suzuka 2025 redonne les résultats versionnés."""
import numpy as np
import pandas as pd
import pytest

from paddock.rejeu.__main__ import reference
from paddock.rejeu.calibration import RESULTATS, preparer, transversaux
from paddock.rejeu.course import charger, fin_relance
from paddock.rejeu.modele import rythme_attendu
from paddock.rejeu.moteur import Parametres, Pilote, central, rejouer
from paddock.socle.db import chemin_base, copie, get_engine, read_sql
from paddock.tableau.data import race_laps

pytestmark = pytest.mark.skipif(not chemin_base().exists(), reason="base Paddock absente (python -m paddock charger)")


def test_le_plan_reel_redonne_la_course_de_chaque_pilote_modifiable():
    t, n = pd.read_csv(RESULTATS / "parametres.csv"), 0
    for r in t[t["niveau"] != "indisponible"].to_dict("records"):
        p = preparer(get_engine(), r["session_key"], r["air"])
        assert p.niveau == r["niveau"]
        par = Parametres(p.modele, p.pertes, p.part_entree, transversaux(pd.Series(r)))
        attendu = rythme_attendu(p.course, p.modele)
        for d in set(p.course.pilotes) - set(p.course.raisons):
            if any(x[1] not in p.modele.gommes for x in p.course.plans[d]):
                continue
            pilote = Pilote(p.course, d, p.modele, r["air"], attendu=attendu)
            T = rejouer(pilote, par, pilote.plan, central(par, len(pilote.rivaux), p.course.n_tours), forcer=True)[0]
            assert np.abs(T[1:] - pilote.T[1:pilote.fin + 1]).max() < 1e-3, (p.course.nom, d)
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


def test_suzuka_redonne_les_resultats_versionnes():
    versionne = pd.read_csv(RESULTATS / "suzuka_2025_NOR.csv")
    pd.testing.assert_frame_equal(reference().astype({"arrets": int}), versionne, atol=2e-3, rtol=2e-3)
