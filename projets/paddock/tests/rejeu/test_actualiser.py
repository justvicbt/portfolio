"""Ajout automatique : quelles courses, quels contrôles, et rien d'écrit quand l'un d'eux échoue."""
import json
import shutil
from dataclasses import replace
from types import SimpleNamespace

import pandas as pd
import pytest

from paddock.rejeu import actualiser as a
from paddock.rejeu import confirmation
from paddock.rejeu.export import SITE
from paddock.socle import openf1

from .fabrique import N, PILOTES, course
from .test_validation import prete

TOUTES = {"courses": "toutes"}
FIN = pd.Timestamp("2027-03-14T17:00Z")


def gp(circuit="Sakhir", nom="Race", **autres) -> dict:
    return {"session_key": 1, "session_name": nom, "circuit_short_name": circuit, "year": 2027, "date_start": "2027-03-14T15:00:00+00:00",
            "date_end": FIN.isoformat(), "is_cancelled": False} | autres


def choisis(age, courses=None, presentes=(), publication=TOUTES):
    return [s["fichier"] for s in a.a_traiter(FIN + pd.Timedelta(age), courses or [gp()], set(presentes), publication)]


def test_six_heures_apres_l_arrivee_et_pas_avant():
    assert choisis("5h59min") == [] and choisis("6h") == ["2027-sakhir"]
    assert choisis("30D") == ["2027-sakhir"] and choisis("31D") == []


def test_une_course_publiee_est_relue_sept_jours():
    assert choisis("6D", presentes=["2027-sakhir"]) == ["2027-sakhir"] and choisis("8D", presentes=["2027-sakhir"]) == []


def test_sprints_courses_annulees_et_courses_retirees_sont_ignores():
    assert choisis("1D", [gp(nom="Sprint"), gp("Jeddah", is_cancelled=True), gp("Istanbul")]) == ["2027-istanbul"]
    assert choisis("1D", publication=TOUTES | {"sauf": ["2027-sakhir"]}) == []


def messages(*textes):
    return pd.DataFrame([{"date": f"2027-03-14T15:{i:02d}:00Z", "category": c, "flag": None, "scope": None, "sector": None, "message": m}
                         for i, (c, m) in enumerate(textes)])


def test_neutralisations_comparees_aux_messages():
    vsc = [("SafetyCar", "VSC DEPLOYED"), ("SafetyCar", "VSC ENDING")]
    assert a.controler_neutralisations(messages(*vsc, ("SafetyCar", "SAFETY CAR THROUGH THE PIT LANE"))) == []
    assert a.controler_neutralisations(messages(("Other", "GREEN LIGHT - PIT EXIT OPEN"))) == []
    (refus,) = a.controler_neutralisations(messages(*vsc, ("SafetyCar", "SC PERIOD STARTED")))
    assert "SC PERIOD STARTED" in refus and "inconnu" in refus


def test_classement_tours_et_pilotes_compares_a_l_officiel():
    c = replace(course(), places={d: i for i, d in enumerate(PILOTES, 1)})
    p, numeros, rien = prete(c), {d: i for i, d in enumerate(PILOTES, 1)}, pd.DataFrame()
    officiel = [{"driver_number": i, "number_of_laps": N} for i in numeros.values()]
    ecart = pd.DataFrame([{"pilote": "BBB", "officielle": 2, "calculee": 3, "cause": ""}])
    assert a.controler_classement(p, numeros, officiel, rien) == []
    un_de_moins = [r | {"number_of_laps": N - (r["driver_number"] == 2)} for r in officiel]
    assert a.controler_classement(p, numeros, un_de_moins, rien) == [f"BBB : {N} tours dans les données, {N - 1} au classement"]
    assert a.controler_classement(p, numeros, un_de_moins, ecart.assign(cause="1 tour de moins au classement officiel")) == []
    assert a.controler_classement(p, numeros, officiel, ecart) == ["place de BBB inexpliquée : 2e au classement, 3e d'après les heures"]
    assert a.controler_classement(p, numeros, [*officiel, {"driver_number": 99, "number_of_laps": N}], rien) == ["pilotes classés mais inconnus : 99"]
    assert "aucun tour pour ZZZ" in a.controler_classement(p, numeros | {"ZZZ": 7}, [*officiel, {"driver_number": 7, "number_of_laps": 12}], rien)


def test_le_dernier_chiffre_d_une_regression_n_est_pas_une_correction():
    f = {"modele": {"moyenne": [0.0801234567, 1e-5]}, "pilotes": [{"place": 1, "nom": "A"}]}
    assert a.proche(f, {"modele": {"moyenne": [0.0801234567001, 1e-5 + 1e-15]}, "pilotes": [{"place": 1, "nom": "A"}]})
    for autre in ({"modele": {"moyenne": [0.0802, 1e-5]}, "pilotes": f["pilotes"]}, {**f, "pilotes": [{"place": 2, "nom": "A"}]},
                  {**f, "pilotes": []}, {**f, "modele": None}):
        assert not a.proche(f, autre)


def test_une_edition_annulee_est_passee_pour_la_perte_aux_stands(monkeypatch):
    """Bahreïn 2027 : 2026 a été annulée, la perte aux stands vient de 2025."""
    vues = {2026: [gp(year=2026, is_cancelled=True)], 2025: [gp(year=2025)]}
    monkeypatch.setattr(openf1, "get", lambda nom, year, **k: vues[year])
    assert [s["year"] for s in a._precedentes(2027, "Sakhir")] == [2025]


def test_openf1_repond_404_au_lieu_d_une_liste_vide(monkeypatch):
    def refuser(code):
        def get(nom, **k):
            raise openf1.requests.HTTPError(response=SimpleNamespace(status_code=code))
        return get
    monkeypatch.setattr(openf1, "get", refuser(404))
    with pytest.raises(a.Attente, match="pas encore le classement, les pilotes, les tours"):
        a.charger(None, 2027, "Sakhir", 1)
    monkeypatch.setattr(openf1, "get", refuser(500))
    with pytest.raises(openf1.requests.HTTPError):
        a.charger(None, 2027, "Sakhir", 1)


@pytest.fixture
def site(monkeypatch, tmp_path):
    """Une copie du site et de ses résultats, avec un calendrier d'une course et un chargement factice."""
    copie, resultats = tmp_path / "site/public", tmp_path / "results"
    shutil.copytree(SITE, copie)
    resultats.mkdir()
    monkeypatch.setattr(a, "SITE", copie)
    monkeypatch.setattr(a, "RESULTATS", resultats)
    monkeypatch.setattr(a, "PUBLICATION", tmp_path / "publication.json")
    (tmp_path / "publication.json").write_text(json.dumps(TOUTES))
    for nom in ("ajouter", "rendre_verdict", "resume"):
        fonction = getattr(confirmation, nom)
        monkeypatch.setattr(confirmation, nom, lambda *x, _f=fonction: _f(*x, resultats))
    monkeypatch.setattr(openf1, "get", lambda nom, **k: [gp()] if k.get("year") == 2027 else [])
    f = json.loads((SITE / "donnees/2025-sakhir.json").read_text())
    f["course"] |= {"saison": 2027, "date": "2027-03-14"}
    p = prete(course(ecart_grille=2.0, bruit=0.2, arrets=[18, 19, 20, 33, 36, 38]))
    p.course.annee, p.course.circuit = 2027, "Sakhir"
    etat = SimpleNamespace(dossier=copie, resultats=resultats, fichier=f, refus=[], parite=None)
    monkeypatch.setattr(a, "charger", lambda *x: None)
    monkeypatch.setattr(a, "completer", lambda *x: p)
    monkeypatch.setattr(a, "en_json", lambda *x: etat.fichier)
    monkeypatch.setattr(a, "controler", lambda *x: (etat.refus, "vérifiée"))

    def controler_site(f, nom):
        assert (copie / "donnees" / f"{nom}.json").exists()
        if etat.parite:
            raise a.Refus(etat.parite)
        return 12
    monkeypatch.setattr(a, "controler_site", controler_site)
    etat.lire = lambda: {str(x.relative_to(tmp_path)): x.read_bytes() for d in (copie, resultats) for x in d.rglob("*") if x.is_file()}
    return etat


def test_une_course_est_ajoutee_une_fois_puis_corrigee(site):
    b = a.actualiser(FIN + pd.Timedelta("8h"))
    assert b["message"].startswith("Paddock : Bahreïn 2027 ajouté\n") and b["tickets"] == []
    index = json.loads((site.dossier / "donnees/index.json").read_text())
    assert (index["courses"][-1]["fichier"], index["genere_le"]) == ("2027-sakhir", "2027-03-15")
    assert json.loads((site.dossier / "fiabilite.json").read_text())["confirmation"]["courses"] == 1
    avant = site.lire()
    assert a.actualiser(FIN + pd.Timedelta("20h"))["message"] is None and site.lire() == avant        # rien n'a changé, pas même la date
    site.fichier = json.loads(json.dumps(site.fichier))
    site.fichier["pilotes"][0]["place"], site.fichier["pilotes"][1]["place"] = 2, 1
    assert a.actualiser(FIN + pd.Timedelta("3D"))["message"].startswith("Paddock : Bahreïn 2027 corrigé\n") and site.lire() != avant
    assert len(json.loads((site.dossier / "donnees/index.json").read_text())["courses"]) == len(index["courses"])


@pytest.mark.parametrize("ou", ["refus", "parite"])
def test_un_controle_qui_echoue_ne_laisse_rien_et_ouvre_un_ticket_tout_de_suite(site, ou):
    avant, raison = site.lire(), "LEC : 56 tours dans les données, 57 au classement"
    setattr(site, ou, [raison] if ou == "refus" else raison)
    b = a.actualiser(FIN + pd.Timedelta("8h"))
    (t,) = b["tickets"]
    assert b["message"] is None and raison in b["compte_rendu"][0] and site.lire() == avant
    assert t["titre"] == "Paddock : Bahreïn 2027, course absente du site" and raison in t["corps"] and "13/04/2027" in t["corps"]


@pytest.mark.parametrize("panne", [a.Attente("OpenF1 ne donne pas encore les tours"), openf1.Indisponible("OpenF1 indisponible"),
                                   openf1.AccesRefuse("401"), openf1.requests.ConnectionError("coupure")])
def test_des_donnees_absentes_n_ouvrent_un_ticket_qu_apres_trois_jours(site, monkeypatch, panne):
    def tomber(*x):
        raise panne
    avant, charger = site.lire(), a.charger
    monkeypatch.setattr(a, "charger", tomber)
    assert a.actualiser(FIN + pd.Timedelta("2D"))["tickets"] == [] and len(a.actualiser(FIN + pd.Timedelta("3D"))["tickets"]) == 1
    assert site.lire() == avant
    monkeypatch.setattr(a, "charger", charger)
    a.actualiser(FIN + pd.Timedelta("8h"))
    monkeypatch.setattr(a, "charger", tomber)
    assert a.actualiser(FIN + pd.Timedelta("5D"))["tickets"] == []          # la course est déjà en ligne


def test_une_erreur_du_programme_n_attend_pas(site, monkeypatch):
    monkeypatch.setattr(a, "en_json", lambda *x: {}["colonne"])
    b = a.actualiser(FIN + pd.Timedelta("8h"))
    assert len(b["tickets"]) == 1 and "KeyError" in b["tickets"][0]["corps"]


def test_des_pneus_manquants_font_attendre_trois_jours_puis_la_course_est_publiee_telle_quelle(site):
    classes = [p for p in site.fichier["pilotes"] if p["classe"]]
    for p in classes[:4]:
        p |= {"raison": a.PNEUS_INCONNUS, "modifiable": False}
    avant = site.lire()
    b = a.actualiser(FIN + pd.Timedelta("2D"))
    assert b["message"] is None and b["tickets"] == [] and "4 pilotes classés ont des pneus inconnus" in b["compte_rendu"][0] and site.lire() == avant
    site.refus = ["message de safety car inconnu"]
    assert len(a.actualiser(FIN + pd.Timedelta("2D"))["tickets"]) == 1      # l'attente ne cache pas un contrôle qui échoue
    site.refus = []
    b = a.actualiser(FIN + pd.Timedelta("3D"))
    assert "Bahreïn 2027 ajouté" in b["message"] and "4 pilotes classés aux pneus inconnus après 3 jours" in b["message"] and b["tickets"] == []


def test_trois_pilotes_sans_pneus_ne_font_pas_attendre(site):
    for p in [p for p in site.fichier["pilotes"] if p["classe"]][:3]:
        p |= {"raison": a.PNEUS_INCONNUS, "modifiable": False}
    assert a.actualiser(FIN + pd.Timedelta("8h"))["message"]


def test_les_courses_de_2025_et_2026_qui_auraient_attendu():
    index = json.loads((SITE / "donnees/index.json").read_text())["courses"]
    fichiers = {c["fichier"]: json.loads((SITE / "donnees" / f"{c['fichier']}.json").read_text()) for c in index if c["saison"] < 2027}
    concernees = {"2025-spa-francorchamps", "2026-melbourne", "2026-kuala-lumpur"}
    assert {n for n, f in fichiers.items() if a.sans_pneus(f) > a.MAX_SANS_PNEUS} == concernees & fichiers.keys()


def test_un_circuit_sans_nom_francais_garde_le_sien_et_le_signale(site, monkeypatch):
    monkeypatch.setattr(openf1, "get", lambda nom, **k: [gp("Kyalami")] if k.get("year") == 2027 else [])
    site.fichier["course"] |= {"circuit": "Kyalami", "nom": "Kyalami"}
    b = a.actualiser(FIN + pd.Timedelta("8h"))
    assert b["message"].startswith("Paddock : Kyalami 2027 ajouté") and "à ajouter à NOMS dans export.py : Kyalami" in b["message"]
