import json
import re
from collections import Counter

import duckdb
import numpy as np
import pytest
from conftest import fabriquer

from seuil import exporter, publies, regler, scenarios, sous_le_seuil
from seuil.dessin import places
from seuil.scenarios import CRANS, FENETRE_1, SCENARIOS
from seuil.schemas import NOMS


@pytest.fixture(scope="module")
def essai(tmp_path_factory):
    paiements, groupes, base = fabriquer(5, tmp_path_factory.mktemp("export"))
    with duckdb.connect(base, read_only=True) as con:
        contenu, parite = exporter.exporter(con)
        yield paiements, groupes, con, contenu, parite


def test_parite_comme_les_requetes_directes(essai):
    """Les valeurs attendues du site, contre le SQL de la phase 4 et la mesure de la phase 2."""
    *_, con, contenu, parite = essai
    mesures = regler.mesurer(con)
    assert parite["dossiers"] == mesures.dossiers.ravel().tolist()
    assert parite["reseaux"] == mesures.detectes(mesures.crans_reseaux).sum(axis=0).tolist()
    releves = {ligne[:2]: ligne[2:4] for ligne in sous_le_seuil.relever(con, scenarios.FENETRE_1)}
    for i, s in enumerate(SCENARIOS):
        for j, seuil in enumerate(CRANS[s]):
            k = regler.seul(i, j)
            assert (parite["dossiers"][k], parite["utiles"][k]) == releves[s, seuil]
    k = regler.indice(regler.retenu())
    assert (parite["dossiers"][k], parite["utiles"][k]) == releves["Réglage retenu", ""]
    assert max(parite["utiles"]) > 0


def test_les_effectifs_redonnent_la_parite(essai):
    *_, contenu, parite = essai
    axes = np.indices((13,) * 4).reshape(4, -1)
    for cle, attendu in (("comptes", "dossiers"), ("utiles", "utiles")):
        lignes = np.array(contenu[cle]).reshape(-1, 5)
        signales = np.any(lignes[:, :4, None] > axes[None], axis=1)
        assert (lignes[:, 4] @ signales).tolist() == parite[attendu]


def test_rien_d_autre_ne_sort_de_la_base(essai):
    paiements, _, _, contenu, _ = essai
    assert set(contenu) == {"source", "mention", "modification", "origine", "licence", "jours", "scenarios", "retenu",
                            "schemas", "comptes", "utiles", "reseaux"}
    for r in contenu["reseaux"]:
        assert set(r) == {"crans", "points", "liens", "paiements", "tentatives", "schemas", "montant", "suite",
                          "gros_avant"}
        assert type(r["suite"]) is type(r["gros_avant"]) is bool
        assert max(r["liens"]) < len(r["points"]) / 2 and all(8 <= x <= 92 for x in r["points"])
        assert len(str(r["montant"]).rstrip("0")) <= 2
    texte = json.dumps(contenu["reseaux"])
    assert not re.search(r"C\d|2022|[A-Za-z]{2,}\d", texte)


def test_reseaux_exportes(essai):
    paiements, groupes, con, contenu, _ = essai
    mesures = regler.mesurer(con)
    assert len(contenu["reseaux"]) == len(mesures.reseaux)
    assert sum(r["tentatives"] for r in contenu["reseaux"]) == len(mesures.tentatives)
    debut, fin = "2022-09-01", "2022-09-11"
    actives = {t for t, *_ in mesures.tentatives}
    attendus = sum(debut <= str(paiements[i][0])[:10] < fin for t in actives for i in groupes[t - 1])
    assert sum(r["paiements"] for r in contenu["reseaux"]) == attendus


def test_suite_et_gros_paiement(essai):
    """Les deux oui/non, contre un calcul direct sur les paiements."""
    paiements, groupes, con, contenu, _ = essai
    mesures = regler.mesurer(con)
    dollars = dict(con.execute("SELECT id, dollars FROM mouvements").fetchall())
    ids = {}
    for t, i in con.execute("SELECT tentative, id FROM mouvements ORDER BY id").fetchall():
        ids.setdefault(t, []).append(i)
    attendus = Counter()
    for r, crans in zip(mesures.reseaux, mesures.crans_reseaux):
        lignes = [i for t, reseau, *_ in mesures.tentatives if reseau == r for i in ids[t]]
        date = {i: str(paiements[i - 1][0])[:10] for i in lignes}
        gros = max((i for i in lignes if date[i] < FENETRE_1[2]), key=dollars.get)
        franchis = sum(dollars[gros] >= seuil for seuil in CRANS["Montant élevé"])
        attendus[any(d >= FENETRE_1[2] for d in date.values()), date[gros] < FENETRE_1[1] and franchis > crans[0]] += 1
    assert Counter((r["suite"], r["gros_avant"]) for r in contenu["reseaux"]) == attendus
    assert {bool(g) for _, g in attendus} == {True, False}


def test_dessin_stable_et_sans_superposition():
    etoile = [(0, i) for i in range(1, 9)] + [(9, 10), (11, 12), (13, 13)]
    p = places(etoile)
    assert p == places(etoile)
    assert len(set(p.values())) == 14


def test_fichiers_du_site_a_jour_des_seuils():
    contenu = json.loads((exporter.DONNEES / "reglages.json").read_text(encoding="utf-8"))
    assert {s["nom"]: s["crans"] for s in contenu["scenarios"]} == CRANS
    assert contenu["retenu"] == list(regler.retenu())
    assert "simulées" in contenu["mention"] and contenu["licence"] == "CDLA-Sharing-1.0"
    assert (exporter.DONNEES / exporter.LICENCE).read_bytes() == (exporter.SCHEMAS / exporter.LICENCE).read_bytes()
    assert "transformé" in contenu["modification"] and contenu["origine"] == exporter.KAGGLE
    assert len(contenu["reseaux"]) == 195


def test_pages_publiees_relues_sans_base():
    """Les chiffres de Fiabilité et de Méthode sont ceux des pages de docs/, dans leur état actuel."""
    mesures = json.loads((exporter.DONNEES / "mesures.json").read_text(encoding="utf-8"))
    assert mesures == publies.publies()
    assert publies.nombres("+21,0 points [−15,4 ; +26,3], 5 078 345 sur 8") == [21.0, -15.4, 26.3, 5078345, 8]
    assert list(mesures["conditions"]) == ["C1", "C2", "C3", "C4"]
    assert [s["schema"] for s in mesures["schemas"]] and {s["schema"] for s in mesures["schemas"]} == set(NOMS)
    for s in mesures["schemas"]:
        assert s["demontre"] == (s["de"] * s["a"] > 0) and s["de"] <= s["ecart"] <= s["a"]
    # Le total compte des réseaux, pas des tentatives : la page a une ligne « Ensemble » pour chacun.
    assert mesures["total"] == {"reseaux": 1866, "vus": 972, "passage": 917, "ecart": 2.9, "de": 1.3, "a": 4.6}
    assert mesures["completes"] == {"ecart": 0.6, "de": -1.4, "a": 2.4}
    with pytest.raises(ValueError, match="0 passage"):
        publies.trouver("protocole.md", "phrase absente")
