"""Confirmation sur 2027 : le cumul ne juge pas, le verdict tombe une fois, sur les courses closes."""
import pandas as pd
import pytest

from paddock.rejeu import confirmation
from paddock.rejeu.calibration import RESULTATS
from paddock.rejeu.confirmation import CAS, CUMUL, FINAL, ajouter, evaluer, rendre_verdict, resume

from .fabrique import course
from .test_validation import prete


@pytest.fixture(scope="module")
def saisons():
    """Les vrais cas de 2023 et 2024, comme si toutes ces courses avaient eu lieu en 2027."""
    cas = pd.read_csv(RESULTATS / "v2_validation_cas.csv")
    return cas.assign(circuit=cas["circuit"] + " " + cas["annee"].astype(str), annee=2027)


def test_le_cumul_ne_juge_pas_et_attend_cinq_courses(saisons, tmp_path):
    for i, (nom, g) in enumerate(list(saisons.groupby("circuit", sort=False))[:5], 1):
        ajouter(g, 2027, nom, tmp_path)
        assert (tmp_path / CUMUL).exists() == (i == 5)
    r = resume(tmp_path)
    assert r["courses"] == 5 and r["cas"] == r["cumul"][0]["cas"] and "resultat" not in r["cumul"][0] and r["verdict"] == []
    avant = (tmp_path / CAS).read_bytes()
    ajouter(g, 2027, nom, tmp_path)                       # la même course, sans changement
    assert (tmp_path / CAS).read_bytes() == avant
    ajouter(pd.DataFrame(), 2027, nom, tmp_path)          # corrigée, elle n'est plus rejouable
    assert resume(tmp_path)["courses"] == 4 and not (tmp_path / CUMUL).exists()


def test_le_verdict_est_celui_du_protocole_et_ne_tombe_qu_une_fois(saisons, tmp_path):
    saisons.to_csv(tmp_path / CAS, index=False, float_format="%.10g")
    toutes = set(zip(saisons["annee"], saisons["circuit"]))
    assert not rendre_verdict(set(list(sorted(toutes))[:10]), tmp_path)      # moins de 400 cas dans les courses closes
    assert rendre_verdict(toutes, tmp_path)
    publie = pd.read_csv(RESULTATS / "v2_validation_verdict.csv").query("version == 2").drop(columns="version").reset_index(drop=True)
    pd.testing.assert_frame_equal(pd.read_csv(tmp_path / FINAL).drop(columns="courses"), publie, rtol=2e-2, check_dtype=False)
    avant = (tmp_path / FINAL).read_bytes()
    assert not rendre_verdict(set(), tmp_path) and (tmp_path / FINAL).read_bytes() == avant


def test_une_course_non_rejouable_n_apporte_aucun_cas(monkeypatch):
    p = prete(course(ecart_grille=2.0, bruit=0.2, arrets=[18, 19, 20, 33, 36, 38]))
    vus = evaluer(p)
    assert len(vus) == 6 and vus["temps_v2_10"].notna().any()
    p.niveau = "indisponible"
    assert evaluer(p).empty


def test_aucun_cas_avant_la_premiere_course(tmp_path):
    assert resume(tmp_path) == {"saison": 2027, "cas_minimum": 400, "courses_minimum": 5, "cas": 0, "courses": 0, "cumul": [], "verdict": []}
    ajouter(pd.DataFrame(), 2027, "Sakhir", tmp_path)
    assert not list(tmp_path.iterdir()) and not rendre_verdict({(2027, "Sakhir")}, tmp_path) and confirmation.SAISON == 2027
