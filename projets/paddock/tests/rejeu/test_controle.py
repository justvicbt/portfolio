"""Contrôle des données : rôle de chaque libellé, passages sans relais, cas comptés sans rien prévoir."""
import pandas as pd
import pytest
from sqlalchemy import create_engine, text

from paddock.rejeu import controle, moteur, moteur_v2
from paddock.rejeu.controle import evaluables, relais_et_passages, role
from paddock.rejeu.moteur_v2 import Apriori
from paddock.rejeu.validation import Version2, cas_de_course
from paddock.socle import openf1
from paddock.socle.db import create_schema

from .fabrique import course
from .test_validation import TRANS, prete

V2 = Version2(Apriori(pd.array([-.1, .3, .07, .06, .05]).to_numpy(float), pd.array([.2, .1, .03, .03, .03]).to_numpy(float)), 0.3, 4.0, 1.0)


@pytest.mark.parametrize("categorie, drapeau, message, attendu", [
    ("SafetyCar", None, "SAFETY CAR DEPLOYED", "ouvre une safety car"),
    ("SafetyCar", None, "SAFETY CAR IN THIS LAP", "annonce la fin d'une safety car"),
    ("SafetyCar", None, "VSC DEPLOYED", "ouvre une VSC"),
    ("SafetyCar", None, "VIRTUAL SAFETY CAR ENDING", "ferme une VSC"),
    ("SafetyCar", None, "SAFETY CAR THROUGH THE PIT LANE", "ignoré"),
    ("Flag", "RED", "RED FLAG", "ouvre un drapeau rouge"),
    ("Other", None, "RED FLAG - RACE SUSPENDED", "ouvre un drapeau rouge"),
    ("Other", None, "RED FLAG INFRINGEMENT", "ignoré"),
    ("Flag", "GREEN", "GREEN LIGHT - PIT EXIT OPEN", "ferme un drapeau rouge"),
    ("Other", None, "LAPPED CARS MAY NOW OVERTAKE THE SAFETY CAR: 5, 31", "libère les retardataires"),
    ("Other", float("nan"), "SAFETY CAR LIGHTS ON", "ignoré")])
def test_role_d_un_message(categorie, drapeau, message, attendu):
    assert role(categorie, drapeau, message) == attendu


def test_passage_sans_relais_et_tours_propres_qui_suivent(monkeypatch):
    """Le pilote 1 passe aux stands au tour 4, sans relais en face, et ses tours suivants restent propres."""
    reponses = {"stints": [{"driver_number": d, "stint_number": 1, "compound": "HARD", "lap_start": 1, "lap_end": 10,
                            "tyre_age_at_start": 0} for d in (1, 2)] + [
                    {"driver_number": 2, "stint_number": 2, "compound": "SOFT", "lap_start": 6, "lap_end": 4, "tyre_age_at_start": 0}],
                "pit": [{"driver_number": 1, "lap_number": 4, "lane_duration": 22.0}]}
    monkeypatch.setattr(openf1, "get", lambda endpoint, **k: reponses[endpoint])
    engine = create_engine("sqlite://")
    create_schema(engine)
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO sessions VALUES (1, 1, 2024, 'Test', 'X', '2024-05-05', 10)"))
        for d in (1, 2):
            conn.execute(text(f"INSERT INTO drivers (session_key, driver_number, acronym) VALUES (1, {d}, 'P{d}')"))
            for n in range(1, 11):
                conn.execute(text(f"INSERT INTO laps (session_key, driver_number, lap_number, compound, is_clean) "
                                  f"VALUES (1, {d}, {n}, 'HARD', {int(n not in (1, 4, 5))})"))
    r = relais_et_passages(engine, 1)
    assert (r["passages"], r["sans_duree"], r["relais_incoherents"]) == (1, 1, 1)
    p = r["detail"].iloc[0]
    assert (p["tour"], p["tours_inconnus_apres"], p["tours_propres_apres"], p["voie_s"]) == (4, 0, 5, 22.0)


def test_les_cas_se_comptent_comme_en_validation_mais_sans_prevision(monkeypatch):
    p = prete(course(ecart_grille=2.0, bruit=0.2, arrets=[18, 19, 20, 33, 36, 38], neutre={27: "VSC", 30: "SC"}))
    prevus = pd.DataFrame(cas_de_course(p, TRANS, V2))

    def interdit(*a, **k):
        raise AssertionError("aucune prévision pendant le contrôle")
    for module in (moteur, moteur_v2, controle):
        for nom in ("rejouer", "rejouer_v2"):
            monkeypatch.setattr(module, nom, interdit, raising=False)
    comptes = pd.DataFrame(evaluables(p, TRANS, V2))
    assert comptes["motif"].tolist() == prevus["motif"].tolist()
    for h in (3, 10):
        assert comptes[f"cas_{h}"].tolist() == prevus[f"temps_reel_{h}"].notna().tolist()
        for nom in ("neutralisation", "vsc_seule", "passage_long"):
            assert comptes[f"{nom}_{h}"].tolist() == prevus[f"{nom}_{h}"].tolist()
    assert 0 < comptes["cas_10"].sum() < comptes["cas_3"].sum()
