import itertools
import random
import re
from dataclasses import replace
from datetime import datetime, timedelta

import duckdb
import numpy as np
import pytest
from conftest import alertes_directes, bloc, fabriquer, ligne_libre as ligne

from seuil import regler, scenarios
from seuil.reseaux import relier
from seuil.scenarios import CRANS, FENETRE_1, FENETRE_2, SCENARIOS

@pytest.fixture(scope="module", params=[1, 2])
def essai(request, tmp_path_factory):
    paiements, groupes, base = fabriquer(request.param, tmp_path_factory.mktemp("essai"))
    with duckdb.connect(base, read_only=True) as con:
        yield paiements, groupes, con, regler.mesurer(con)


@pytest.mark.parametrize("fenetre", [FENETRE_2, FENETRE_1])
def test_reglages_au_hasard_comme_un_calcul_direct(essai, fenetre):
    paiements, groupes, con, mesures = essai
    if fenetre != FENETRE_1:
        with con.cursor() as autre:  # tables temporaires à part, pour ne pas gêner les autres tests
            mesures = regler.mesurer(autre, fenetre)
    chauffe, debut, fin = map(datetime.fromisoformat, fenetre)
    alertes = alertes_directes(paiements, fenetre)
    dates = [[paiements[i][0] for i in g] for g in groupes]
    actives = [t for t, d in enumerate(dates, 1) if any(debut <= x < fin for x in d)]
    assert [t for t, *_ in mesures.tentatives] == actives
    assert [t[3] for t in mesures.tentatives] == [any(not chauffe <= x < fin for x in dates[t - 1]) for t in actives]
    reseau = relier((t, c) for t, g in enumerate(groupes, 1) for i in g
                    if chauffe <= paiements[i][0] < fin for c in paiements[i][1:3])
    tentatives, reseaux = (mesures.detectes(c) for c in (mesures.crans_tentatives, mesures.crans_reseaux))

    alea = random.Random(3)
    vus = set()
    for _ in range(60):
        crans = tuple(alea.choice([alea.randrange(6), 12]) for _ in SCENARIOS)
        seuils = {s: CRANS[s][c] for s, c in zip(SCENARIOS, crans) if c < 12}
        declenchees = [a for a in alertes if a[0] in seuils and a[2] >= seuils[a[0]]]
        causes = set().union(*(a[3] for a in declenchees))
        attendues = {t for t in actives if causes & set(groupes[t - 1])}
        k = regler.indice(crans)
        assert mesures.dossiers[crans] == len({a[1] for a in declenchees})
        assert {t for t, vu in zip(actives, tentatives[:, k]) if vu} == attendues
        assert {r for r, vu in zip(mesures.reseaux, reseaux[:, k]) if vu} == {reseau[t] for t in attendues}
        vus.add(len(attendues))
    assert len(vus) > 3


def test_les_scenarios_ne_lisent_ni_etiquettes_ni_mode_de_paiement(essai, tmp_path):
    _, _, con, _ = essai
    copie = tmp_path / "transactions.parquet"
    con.execute(f"COPY (SELECT * EXCLUDE (mode) FROM transactions) TO '{copie}'")
    with duckdb.connect() as seule:
        seule.execute(f"CREATE TABLE transactions AS FROM '{copie}'")
        scenarios.calculer(seule)
        for table in ("alertes", "participations", "scores", "exclus"):
            requete = f"SELECT * FROM {table} ORDER BY ALL"
            assert seule.execute(requete).fetchall() == con.execute(requete).fetchall()


@pytest.mark.parametrize("coupure", ["2022-09-05 12:00", "2022-09-07 03:17", "2022-09-09 23:59"])
def test_aucune_alerte_ne_lit_le_futur(essai, tmp_path, coupure):
    _, _, con, _ = essai
    copie = tmp_path / "coupe.parquet"
    con.execute(f"COPY (FROM transactions WHERE horodatage <= TIMESTAMP '{coupure}') TO '{copie}'")
    requete = f"SELECT * FROM alertes WHERE horodatage <= TIMESTAMP '{coupure}' ORDER BY ALL"
    with duckdb.connect() as coupee:
        coupee.execute(f"CREATE TABLE transactions AS FROM '{copie}'")
        scenarios.calculer(coupee)
        obtenues = coupee.execute(requete).fetchall()
    assert obtenues and obtenues == con.execute(requete).fetchall()


def test_crans_croissants(essai):
    *_, mesures = essai
    for crans in CRANS.values():
        assert len(crans) == 12 and all(a < b for a, b in itertools.pairwise(crans))
    detectes = mesures.detectes(mesures.crans_reseaux).sum(axis=0).reshape((13,) * 4)
    for axe in range(4):
        assert (np.diff(mesures.dossiers, axis=axe) <= 0).all()
        assert (np.diff(detectes, axis=axe) <= 0).all()
    assert mesures.dossiers[12, 12, 12, 12] == 0


def calculer(ouvrir, paiements):
    listee = ligne(datetime(2022, 9, 1), "Z1", "Z2", 1, blanchi=1)
    con = ouvrir([listee, *(ligne(*p) for p in paiements)], bloc("CYCLE", listee))
    scenarios.calculer(con)
    return con


@pytest.mark.parametrize("n, exclu", [(99, False), (100, True)])
def test_exclusion_des_comptes_tres_actifs(ouvrir, n, exclu):
    chauffe = [(datetime(2022, 9, 4, 23, 59), "GROS", f"X{i}", 10) for i in range(n - 1)]
    chauffe.append((datetime(2022, 9, 2), "Y", "GROS", 20_000))
    apres = [(datetime(2022, 9, 5, 1), "GROS", "Y", 20_000), (datetime(2022, 9, 5), "GROS", "TARD", 10)]
    con = calculer(ouvrir, chauffe + apres)
    vus = {s for s, in con.execute("SELECT DISTINCT scenario FROM scores WHERE compte = '1-GROS'").fetchall()}
    assert vus == ({"Montant élevé"} if exclu else {"Montant élevé", "Dispersion", "Compte de passage"})


@pytest.mark.parametrize("renvoye, minutes, vu", [
    (950, 0, True), (1050, 96 * 60, True), (949, 0, False), (1051, 0, False), (1000, 96 * 60 + 1, False),
    (1000, -1, False)])
def test_bornes_du_compte_de_passage(ouvrir, renvoye, minutes, vu):
    recu = datetime(2022, 9, 5, 12)
    con = calculer(ouvrir, [(recu, "A", "B", 1000), (recu + timedelta(minutes=minutes), "B", "C", renvoye)])
    attendu = [("1-B", 1000.0)] if vu else []
    assert con.execute("SELECT compte, valeur FROM scores WHERE scenario = 'Compte de passage'").fetchall() == attendu


def test_reglage_retenu():
    assert [CRANS[s][c] if c < 12 else None for s, c in zip(SCENARIOS, regler.retenu())] == [None, 16, 8, 5_000]


def test_volume_egal():
    scores, valeurs = np.array([9., 7, 7, 7, 7, 2]), np.array([9., 7, 3, 0])
    assert regler.a_volume_egal(scores, valeurs, 1).tolist() == [1, 0, 0, 0]
    assert regler.a_volume_egal(scores, valeurs, 2).tolist() == [1, 0.25, 0, 0]
    assert regler.a_volume_egal(scores, valeurs, 5).tolist() == [1, 1, 0, 0]
    assert regler.a_volume_egal(scores, valeurs, 6).tolist() == [1, 1, 1, 0]
    assert regler.a_volume_egal(scores, valeurs, 0).tolist() == [0, 0, 0, 0]


def test_meilleur_reglage_et_egalites():
    dossiers, detectes = np.array([0, 50, 30, 80, 30]), np.array([0, 4, 4, 9, 2])
    assert regler.meilleurs(dossiers, detectes, [10, 30, 79, 80]) == [0, 2, 2, 3]


def test_intervalle_de_wilson():
    assert regler.intervalle(8, 10) == (pytest.approx(0.4902, abs=1e-4), pytest.approx(0.9433, abs=1e-4))


def tentatives_comme_reseaux(mesures):
    """Ce petit jeu se relie en un ou deux réseaux : chaque tentative tient lieu de réseau."""
    n = len(mesures.tentatives)
    return replace(mesures, tentatives=[(t, i, *reste) for i, (t, _, *reste) in enumerate(mesures.tentatives)],
                   reseaux=list(range(n)), crans_reseaux=mesures.crans_tentatives,
                   valeurs_reseaux={s: np.arange(n, dtype=float) for s in mesures.scores})


def test_surapprentissage_reproductible(essai):
    *_, mesures = essai
    mesures = tentatives_comme_reseaux(mesures)
    a, b = (regler.surapprentissage(mesures, [10, 40]) for _ in range(2))
    assert a.shape == (2, regler.TIRAGES, 4) and (a == b).all()
    assert a[:, :, 0].mean() >= a[:, :, 1].mean()


def test_page_complete_et_anonyme(essai, tmp_path):
    *_, con, mesures = essai
    mesures = tentatives_comme_reseaux(mesures)
    valeurs, lignes = regler.valeurs(con, mesures)
    page = regler.MODELE.read_text().format_map(valeurs)
    assert "Les données sont simulées" in page
    assert not re.search(r"\b1-C\d|[{}]|nan", page)
    regler.dessiner(mesures, tmp_path / "courbe.png")
    regler.ecrire_csv(tmp_path / "courbe.csv", ["a"], lignes)
    detectes = [ligne[7] for ligne in lignes if ligne[0] == "combinaison"]
    assert detectes == sorted(set(detectes))
    assert len([ligne for ligne in lignes if ligne[0] != "combinaison"]) == 48
