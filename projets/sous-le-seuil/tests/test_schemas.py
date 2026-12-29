import itertools
import random
import re
from datetime import datetime, timedelta

import pytest
from conftest import bloc

from seuil import schemas
from seuil.reseaux import relier


def ligne(date, de, vers, montant=100, devise="US Dollar", recu=None, devise_recue=None, blanchi=1):
    return (f"{date},{de},{vers},{recu or montant},{devise_recue or devise},"
            f"{montant},{devise},ACH,{blanchi}")


CHANGE = [
    ligne("2022/09/01 08:00", "1,X", "2,Y", 100, "Euro", 120, "US Dollar", blanchi=0),
    ligne("2022/09/04 23:59", "2,Y", "1,X", 360, "US Dollar", 300, "Euro", blanchi=0),
]


@pytest.fixture
def preparer(ouvrir):
    def _preparer(lignes, patterns):
        con = ouvrir(lignes, patterns)
        schemas.preparer(con)
        return con
    return _preparer


def test_taux_figes_sur_les_jours_1_a_4(preparer):
    tentative = ligne("2022/09/02 10:00", "1,A", "2,B")
    plus_tard = ligne("2022/09/05 00:00", "1,X", "2,Y", 100, "Euro", 999, "US Dollar", blanchi=0)
    for lignes in (CHANGE, [*CHANGE, plus_tard]):
        con = preparer([*lignes, tentative], bloc("CYCLE", tentative))
        assert con.execute("SELECT * FROM taux ORDER BY devise").fetchall() == [
            ("Euro", pytest.approx(1.2), 2), ("US Dollar", 1.0, None)]


def test_mesures_sur_la_tentative_entiere(preparer):
    a = ligne("2022/09/08 12:00", "1,A", "1,B", 100, "Euro")
    b = ligne("2022/09/08 18:00", "01,B", "2,A", 50)
    c = ligne("2022/09/12 12:01", "2,A", "1,A", 30)
    con = preparer([*CHANGE, a, b, c], bloc("CYCLE", a, b, c))
    assert con.execute("SELECT * EXCLUDE (tentative, jours, part_fenetre) FROM mesures").fetchall() == [
        ("CYCLE", 3, 3, pytest.approx(200), 5, 1)]
    jours, fenetre = con.execute("SELECT jours, part_fenetre FROM mesures").fetchone()
    assert jours == pytest.approx(4 + 1 / 1440)
    assert fenetre == pytest.approx(2 / 3)


@pytest.mark.parametrize("sens", [("vers", "de"), ("de", "vers")])
def test_contreparties_comme_un_calcul_direct(preparer, sens):
    alea = random.Random(7)
    debut = datetime(2022, 9, 1)
    lignes, brutes = [], []
    for _ in range(3000):
        date = debut + timedelta(minutes=alea.randrange(12 * 1440))
        de, vers = f"1,C{int(alea.triangular(0, 90, 0))}", f"1,C{int(alea.triangular(0, 90, 90))}"
        blanchi = int(alea.random() < 0.002)
        lignes.append(ligne(f"{date:%Y/%m/%d %H:%M}", de, vers, blanchi=blanchi))
        brutes.append((date, de, vers, blanchi))
    listee = next(l for l in lignes if l.endswith(",1"))
    con = preparer(lignes, bloc("CYCLE", listee))

    fin = datetime(2022, 9, 11)
    blanchisseurs = {c for _, de, vers, b in brutes if b for c in (de, vers)}
    actifs = {c for d, de, vers, _ in brutes if d < fin for c in (de, vers)}
    vus = set()
    for compte in actifs:
        flux = [(d, de if sens[0] == "vers" else vers) for d, de, vers, _ in brutes
                if d < fin and de != vers and (vers if sens[0] == "vers" else de) == compte]
        if any(len({x for e, x in flux if d - timedelta(hours=96) <= e <= d}) >= 8 for d, _ in flux):
            vus.add(compte)
    ordinaires = actifs - blanchisseurs
    attendu = (len(vus & ordinaires), len(ordinaires), len(vus & blanchisseurs), len(actifs & blanchisseurs))
    assert 0 < attendu[0] < attendu[1]
    assert schemas.contreparties(con, *sens) == attendu


def test_huit_exactement_en_96_heures(preparer):
    tentative = ligne("2022/09/01 00:00", "9,Z", "9,W")
    def recu(minutes_en_plus):
        dates = [datetime(2022, 9, 2)] * 7 + [datetime(2022, 9, 6) + timedelta(minutes=minutes_en_plus)]
        flux = [ligne(f"{d:%Y/%m/%d %H:%M}", f"1,E{i}", "2,R", blanchi=0) for i, d in enumerate(dates)]
        return schemas.contreparties(preparer([tentative, *flux], bloc("CYCLE", tentative)), "vers", "de")[0]
    assert (recu(0), recu(1)) == (1, 0)


def test_positions():
    assert schemas.positions([("A", "B"), ("A", "C")]) == {"A": (-1, 0), "B": (1, 0.5), "C": (1, -0.5)}
    chaine = schemas.positions([("A", "B"), ("B", "C")])
    assert [x for x, _ in chaine.values()] == [-1, 0, 1]
    cercle = schemas.positions([("A", "B"), ("B", "C"), ("C", "A")])
    assert {round(x * x + y * y, 9) for x, y in cercle.values()} == {1}


def test_arrondi():
    assert [schemas.arrondi(x) for x in (0.4, 632, 16042, 999_999, 1_545_152, 73_784_460)] == [
        "0 $", "630 $", "16 000 $", "1 M$", "1,5 M$", "74 M$"]


def test_page_complete_et_anonyme(tmp_path, monkeypatch, ouvrir):
    tentatives = {s: [ligne("2022/09/02 10:00", f"12345,80{i}AAAA0", f"67890,80{i}BBBB0"),
                      ligne("2022/09/03 10:00", f"67890,80{i}BBBB0", f"67890,80{i}CCCC0")]
                  for i, s in enumerate(schemas.NOMS)}
    huit = [ligne("2022/09/02 10:00", *sens, blanchi=0) for i in range(8)
            for sens in ((f"1,E{i}", "2,R"), ("2,R", f"1,E{i}"))]
    ouvrir([*CHANGE, *huit, *(l for t in tentatives.values() for l in t)],
           "".join(bloc(s, *t) for s, t in tentatives.items()))
    monkeypatch.setattr(schemas, "BASE", tmp_path / "essai0.duckdb")
    monkeypatch.setattr(schemas, "RACINE", tmp_path)
    monkeypatch.setattr(schemas, "DOSSIER", tmp_path / "docs")
    (tmp_path / "sql").symlink_to(schemas.MODELE.parents[2] / "sql")
    assert schemas.main() == 0
    page = (tmp_path / "docs" / "README.md").read_text()
    assert "Les données sont simulées" in page
    assert not re.search(r"80\dAAAA0|12345|67890|[{}]", page)
    assert len(list((tmp_path / "docs").glob("*.png"))) == 8


def test_reseaux_et_formes(preparer):
    aller = ligne("2022/09/02 10:00", "1,A", "1,B")
    retour = ligne("2022/09/03 10:00", "01,B", "1,A")
    suite = ligne("2022/09/03 11:00", "1,B", "1,C")
    soi_meme = ligne("2022/09/12 12:00", "1,D", "1,D")
    lie = ligne("2022/09/12 13:00", "1,C", "1,D")
    seul = ligne("2022/09/04 13:00", "2,A", "2,B")
    con = preparer([*CHANGE, aller, retour, aller, retour, suite, lie, soi_meme, seul],
                   bloc("CYCLE", aller, retour) + bloc("FAN-OUT", aller, retour, suite)
                   + bloc("GATHER-SCATTER", lie, soi_meme) + bloc("RANDOM", seul))
    # B paie deux comptes dans la deuxième ; la troisième n'est reliée à la première que par la deuxième.
    assert schemas.sans_concentration(con) == 3
    v = schemas.valeurs_reseaux(con)
    assert {c: v[c] for c in ("reseaux", "reseaux_seuls", "gros_reseau", "gros_petites", "petites_reseaux",
                              "allers_retours", "paires", "paire_max", "comptes_frequents")} == {
        "reseaux": 2, "reseaux_seuls": 1, "gros_reseau": 3, "gros_petites": 2, "petites_reseaux": 2,
        "allers_retours": 1, "paires": 1, "paire_max": 1, "comptes_frequents": 0}


def test_relier_ne_depend_pas_de_l_ordre():
    couples = [(4, "a"), (2, "b"), (3, "a"), (3, "b"), (7, "c")]
    attendu = {2: 2, 3: 2, 4: 2, 7: 7}
    assert all(relier(p) == attendu for p in itertools.permutations(couples))


def test_comptes_renommes_dans_l_ordre(preparer):
    a = ligne("2022/09/02 10:00", "1,Z9", "1,Y8")
    b = ligne("2022/09/03 10:00", "1,Y8", "1,Z9")
    con = preparer([*CHANGE, b, a], bloc("CYCLE", a, b))
    assert [(de, vers) for _, de, vers, _ in schemas.mouvements_anonymes(con, 1)] == [("A", "B"), ("B", "A")]
