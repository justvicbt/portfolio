"""Fichiers du site : leur format, leur contenu, et le moteur nourri par eux seuls, comparé au moteur nourri par la base."""
import json
import shutil

import numpy as np
import pandas as pd
import pytest
from jsonschema import Draft202012Validator

from paddock.rejeu.calibration import RESULTATS, preparer
from paddock.rejeu.calibration_v2 import parametrer
from paddock.rejeu.classement import classer
from paddock.rejeu.export import PUBLICATION, SANS_USURE, SITE, expliquer, exporter, fiabilite, lire, nom_de_fichier, publiable, publiees
from paddock.rejeu.moteur import Pilote, places, refus
from paddock.rejeu.moteur_v2 import arriver_v2, central_v2, tirer_v2
from paddock.socle.db import chemin_base, get_engine

FICHIERS = sorted(p for p in (SITE / "donnees").glob("*.json") if p.name != "index.json")
CHOIX = json.loads(PUBLICATION.read_text())
TOUTES = CHOIX["courses"] == "toutes" and not CHOIX.get("sauf")
PARAMETRES = pd.read_csv(RESULTATS / "parametres.csv")
PARAMETRES["fichier"] = [nom_de_fichier(*x) for x in zip(PARAMETRES["annee"], PARAMETRES["circuit"])]
PARAMETRES = PARAMETRES[[publiable(n, CHOIX) for n in PARAMETRES["fichier"]]]
OCTETS_MAX = 60_000
ECART_MAX_S = 1e-3


def test_chaque_fichier_suit_le_schema_et_reste_leger():
    schema = json.loads((SITE.parent / "schemas" / "course.json").read_text())
    Draft202012Validator.check_schema(schema)
    assert {p.stem for p in FICHIERS} >= set(PARAMETRES["fichier"]) and all(publiable(p.stem, CHOIX) for p in FICHIERS)
    for chemin in FICHIERS:
        assert chemin.stat().st_size < OCTETS_MAX, chemin.name
        f = json.loads(chemin.read_text())
        Draft202012Validator(schema).validate(f)
        for p in f["pilotes"]:
            assert len(p["passages"]) == len(p["etat_piste"]) == len(p["stands"]) == len(p["propres"]), (chemin.name, p["code"])
            assert p["modifiable"] == (f["modele"] is not None and p["raison"] is None)
        assert (f["modele"] is None) == (f["confiance"]["niveau"] == "indisponible")
        assert f["modele"] or (f["confiance"]["raison"] and not any(p["modifiable"] for p in f["pilotes"]))


def test_index_et_fichiers_se_correspondent():
    index = json.loads((SITE / "donnees" / "index.json").read_text())["courses"]
    assert sorted(c["fichier"] for c in index) == [p.stem for p in FICHIERS]
    for c in index:
        f = json.loads((SITE / "donnees" / f"{c['fichier']}.json").read_text())
        assert (c["niveau"], c["raison"]) == (f["confiance"]["niveau"], f["confiance"]["raison"])
        assert c["modifiables"] == sum(p["modifiable"] for p in f["pilotes"])
        assert (c["explication"] is not None) == (c["niveau"] != "indisponible" and c["modifiables"] <= 3)


def test_courses_publiees():
    noms = ["2025-suzuka", "2025-monza", "2026-austin"]
    assert publiees(noms, {"courses": "toutes"}) == noms
    assert publiees(noms, {"courses": ["2026-austin", "2025-suzuka"]}) == ["2025-suzuka", "2026-austin"]
    assert publiees(noms, {"courses": "toutes", "sauf": ["2025-suzuka"]}) == ["2025-monza", "2026-austin"]
    for faute in ({"courses": ["2025-suzka"]}, {"courses": "toutes", "sauf": ["2025-suzka"]}):
        with pytest.raises(ValueError, match="2025-suzka"):
            publiees(noms, faute)


def test_peu_de_pilotes_modifiables_s_explique():
    def fichier(raisons, gommes=("S", "H")):
        return {"modele": {"gommes": list(gommes)}, "pilotes": [
            {"raison": r, "modifiable": r is None, "plan": [[1, "M", 0], [20, "H", 0]]} for r in raisons]}
    assert expliquer(fichier([None] * 4 + ["abandon"] * 10)) is None and expliquer({"modele": None, "pilotes": []}) is None
    assert expliquer(fichier([None] + [SANS_USURE] * 5 + ["abandon"])) == "5 pilotes ont roulé en médium, une gomme dont l'usure n'a pas pu être mesurée"
    assert expliquer(fichier(["pneus inconnus"] * 6 + ["abandon"])) == "6 pilotes : pneus inconnus"


def test_tout_ecart_avec_la_place_officielle_est_signale():
    """Le classement des heures du fichier, refait pour chaque pilote classé, et la place du moteur pour les modifiables."""
    ecarts = 0
    for chemin in FICHIERS:
        f = json.loads(chemin.read_text())
        course, par = lire(f)
        calculee = classer(course).set_index("pilote")["calculee"]
        for p in f["pilotes"]:
            if p["place"] is None or p["code"] not in calculee:
                assert p["ecart_classement"] is None
                continue
            place, signale = int(calculee[p["code"]]), p["ecart_classement"]
            assert (signale is not None) == (place != p["place"]), (chemin.name, p["code"], place, p["place"])
            assert signale is None or signale["calculee"] == place and signale["cause"], (chemin.name, p["code"])
            ecarts += signale is not None
            if p["modifiable"]:
                q = Pilote(course, p["code"], par.modele, par.autres.air, penalites=True)
                assert places(q, q.T[[q.fin]], reste=q.reste)[0] == place, (chemin.name, p["code"])
    assert ecarts > 40 or not TOUTES


def test_la_page_fiabilite_vient_des_csv():
    assert json.loads((SITE / "fiabilite.json").read_text()) == json.loads(json.dumps(fiabilite()))
    a = fiabilite()["affichage"]
    assert a == {"moteur": 2, "gain_en_secondes": True, "place": True, "intervalle": 0.8, "couverture_mesuree": 0.7712,
                 "apport_du_modele": "apport démontré", "gains_exageres": False}


def test_les_dix_pires_cas_ont_tous_une_cause():
    cas = fiabilite()["validation"]["pires_cas"]
    assert len(cas) == 10 and all(c["cause"] and c["nom"] and c["type"] and c["course"] for c in cas)


def deplacer(course, plan, gommes):
    """Premier arrêt déplacé de 3 tours, d'un côté ou de l'autre, puis d'un seul s'il le faut ; None si rien n'est permis."""
    for pas in (-3, 3, -1, 1):
        for i in range(1, len(plan)):
            choisi = [(d + pas * (k == i), g, a) for k, (d, g, a) in enumerate(plan)]
            if refus(course, choisi, gommes) is None:
                return choisi


@pytest.mark.skipif(not chemin_base().exists(), reason="base Paddock absente (python -m paddock charger)")
@pytest.mark.parametrize("saison", [2025, 2026])
def test_le_fichier_seul_redonne_les_resultats_de_la_base(saison):
    """Tous les pilotes modifiables, vrai plan recalculé et arrêt déplacé, scénario central et 20 tirages."""
    pire, n, deplaces = 0.0, 0, 0
    for r in PARAMETRES[(PARAMETRES["annee"] == saison) & (PARAMETRES["niveau"] != "indisponible")].itertuples():
        p = preparer(get_engine(), r.session_key, r.air)
        par = parametrer(p)
        f = json.loads((SITE / "donnees" / f"{r.fichier}.json").read_text())
        course, lu = lire(f)
        for d in (x["code"] for x in f["pilotes"] if x["modifiable"]):
            base = Pilote(p.course, d, par.modele, par.autres.air, penalites=True)
            seul = Pilote(course, d, lu.modele, lu.autres.air, penalites=True)
            choisi = deplacer(p.course, base.plan, par.modele.gommes)
            for plan, forcer in ((base.plan, True), (choisi, False)):
                if plan is None:
                    continue
                deplaces += not forcer
                for tir in (central_v2, lambda *a: tirer_v2(*a, 20, np.random.default_rng(7))):
                    (T, reste), (U, autre) = (arriver_v2(q, x, plan, tir(x, len(q.rivaux), q.course.n_tours), forcer)
                                              for q, x in ((base, par), (seul, lu)))
                    pire = max(pire, np.abs(T[:, 1:] - U[:, 1:]).max(), np.abs(reste - autre).max())
                    assert pire < ECART_MAX_S, (p.course.nom, d, plan)
                    assert (places(base, T[:, -1], reste=reste) == places(seul, U[:, -1], reste=autre)).all(), (p.course.nom, d)
            assert refus(course, base.plan, lu.modele.gommes) == refus(p.course, base.plan, par.modele.gommes)
            n += 1
    print(f"{saison} : {n} pilotes, {deplaces} arrêts déplacés, écart maximal {pire:.1e} s")
    assert (n > 200 or not TOUTES) and deplaces >= 0.9 * n


@pytest.mark.skipif(not chemin_base().exists(), reason="base Paddock absente (python -m paddock charger)")
def test_un_export_local_garde_les_courses_ajoutees_par_l_automatisation(tmp_path):
    """La base locale ne connaît pas la course : son fichier et sa ligne d'index restent, et les autres sont refaits à l'identique."""
    shutil.copytree(SITE, tmp_path, dirs_exist_ok=True)
    index = tmp_path / "donnees" / "index.json"
    lu = json.loads(index.read_text())
    ajoutee = lu["courses"][-1] | {"fichier": "2031-essai", "saison": 2031, "date": "2031-03-02"}
    index.write_text(json.dumps(lu | {"courses": [*lu["courses"], ajoutee]}))
    (tmp_path / "donnees" / "2031-essai.json").write_text("{}")
    exporter(tmp_path)
    assert json.loads(index.read_text())["courses"] == [*lu["courses"], ajoutee]
    assert (tmp_path / "donnees" / "2031-essai.json").read_text() == "{}"
    for chemin in FICHIERS:
        assert (tmp_path / "donnees" / chemin.name).read_bytes() == chemin.read_bytes(), chemin.name
