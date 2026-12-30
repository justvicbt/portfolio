import hashlib
from itertools import combinations
from math import comb

import duckdb
import pytest
from conftest import alertes_directes, fabriquer

from seuil import lire, sous_le_seuil as z, tester
from seuil.scenarios import CRANS, FENETRE_1, FENETRE_2, REGLAGE


def test_la_page_de_resultats_du_test_final_ne_change_jamais():
    assert hashlib.sha256((tester.DOSSIER / "README.md").read_bytes()).hexdigest() == (
        "f71752fb0d63282fdd9a62e3349d056140c22218455228de406418b59fe62044")


@pytest.mark.parametrize("fenetre", [FENETRE_1, FENETRE_2])
def test_releves_comme_un_calcul_direct(tmp_path, fenetre):
    paiements, _, base = fabriquer(5, tmp_path)
    with duckdb.connect(base, read_only=True) as con:
        blanchis = {i - 1 for i, in con.execute("SELECT id FROM blanchiment").fetchall()}
        obtenus = {ligne[:2]: ligne[2:] for ligne in z.relever(con, fenetre)}
    alertes = alertes_directes(paiements, fenetre)

    def comptes(scenario, seuil, utiles=False):
        return {c for s, c, v, causes in alertes if s == scenario and v >= seuil and (not utiles or causes & blanchis)}

    for s, crans in CRANS.items():
        for dessous, seuil in zip([None, *crans], crans):
            ouverts = comptes(s, seuil)
            zone = comptes(s, dessous) - ouverts if dessous else set()
            assert obtenus[s, seuil] == (
                len(ouverts), len(comptes(s, seuil, True)), len(zone),
                len(zone & comptes(s, dessous, True)) if dessous else 0)
    actifs = [(s, x) for s, x in REGLAGE.items() if x is not None]
    assert obtenus["Réglage retenu", ""][:2] == tuple(
        len(set().union(*(comptes(s, x, u) for s, x in actifs))) for u in (False, True))
    assert obtenus["Réglage retenu", ""][1] > 0


@pytest.mark.parametrize("n, dossiers, utiles, zone, utiles_zone", [
    (4, 10, 5, 9, 3), (3, 30, 7, 8, 2), (5, 10, 8, 10, 4), (20, 10, 5, 9, 3), (4, 10, 5, 9, 0)])
def test_probabilites_exactes_contre_enumeration(n, dossiers, utiles, zone, utiles_zone):
    tirages = list(combinations([1] * utiles_zone + [0] * (zone - utiles_zone), min(n, zone)))
    conclut = sum(sum(t) / len(t) > utiles / dossiers / 2 + 1e-12 for t in tirages) / len(tirages)
    assert z.p_baisser(n, dossiers, utiles, zone, utiles_zone) == pytest.approx(conclut)
    assert z.p_au_moins_un(n, zone, utiles_zone) == pytest.approx(sum(any(t) for t in tirages) / len(tirages))
    assert sum(z.tirage(n, zone, utiles_zone)) == pytest.approx(1)


def test_grande_zone_sans_perte_de_precision():
    assert z.p_au_moins_un(400, 13_565, 363) == pytest.approx(1 - comb(13_202, 400) / comb(13_565, 400))


def test_la_regle_demande_plus_de_la_moitie():
    # Part ouverte 20 % : la limite est 10 %. À 10 % pile, on garde.
    assert not z.baisser(10, 100, 50, 10)
    assert z.baisser(11, 100, 50, 10)


def test_pages_coherentes_avec_les_releves():
    releves = z.lire_releves()
    assert releves["HI-Small", 1]["Réglage retenu", None][:2] == (5546, 511)
    assert (z.DOSSIER / "README.md").read_text() == z.rediger(releves)
    # Aucun cas au-delà du dernier cran : Dispersion n'en a qu'un plus strict que le sien.
    assert [d for s, d, *_ in z.cas(releves["HI-Small", 1]) if s == "Dispersion"] == [0, 1]


def test_lecture_reprend_les_resultats_publies():
    resultats = lire.lire_resultats(lire.RESULTATS.read_text())
    assert [resultats[c][2] for c in lire.PREDICTIONS] == ["**remplie**"] * 4
    assert resultats["FAN-IN"][1::2] == ["178", "92,0"]
    page = lire.PAGE.read_text()
    assert "Écrite après le test" in page and "sans verdict" in page
    assert "511 sur 5 546" in page
