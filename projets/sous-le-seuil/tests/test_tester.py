from datetime import datetime

import duckdb
import numpy as np
import pytest
from conftest import alertes_directes, fabriquer

from seuil import tester
from seuil.reseaux import relier
from seuil.scenarios import FENETRE_1, FENETRE_2, REGLAGE


def test_deux_fenetres_comme_un_calcul_direct(tmp_path):
    paiements, groupes, base = fabriquer(5, tmp_path)

    def reseaux(debut, fin):
        return relier((t, c) for t, g in enumerate(groupes) for i in g
                      if debut <= paiements[i][0] < fin for c in paiements[i][1:3])

    blocs = reseaux(datetime(2022, 9, 1), datetime(2022, 9, 17))
    with duckdb.connect(base, read_only=True) as con:
        tester.tester(con, "HI-Medium", "essai")  # crée mouvements et taux, et exerce la page
        for numero, fenetre in enumerate((FENETRE_1, FENETRE_2), 1):
            obtenus, tentatives, chiffres = tester.mesurer_fenetre(
                con, numero, fenetre, {t + 1: b + 1 for t, b in blocs.items()})
            chauffe, debut, fin = map(datetime.fromisoformat, fenetre)
            alertes = [a for a in alertes_directes(paiements, fenetre)
                       if REGLAGE[a[0]] is not None and a[2] >= REGLAGE[a[0]]]
            causes = set().union(*(a[3] for a in alertes))
            actives = [t for t, g in enumerate(groupes) if any(debut <= paiements[i][0] < fin for i in g)]
            vues = {t for t in actives if causes & set(groupes[t])}
            locaux = reseaux(chauffe, fin)
            assert chiffres["dossiers"] == len({a[1] for a in alertes}) > 0
            assert tentatives.reglage.tolist() == [t in vues for t in actives]
            assert tentatives.bloc.tolist() == [blocs[t] + 1 for t in actives]
            assert len(obtenus.bloc) == len({locaux[t] for t in actives})
            assert obtenus.reglage.sum() == len({locaux[t] for t in vues})


def test_tirage_par_bloc():
    valeurs = np.random.default_rng(0).integers(0, 2, 400).astype(float)
    blocs = np.arange(400)
    moyenne, bas, haut = tester.Tirages(blocs).moyenne(valeurs, blocs)
    assert moyenne == valeurs.mean()
    assert haut - bas == pytest.approx(2 * 1.96 * np.sqrt(moyenne * (1 - moyenne) / 400), rel=0.08)
    # Compter dix fois le même réseau n'apporte aucune précision.
    dix = np.repeat(blocs, 10)
    assert tester.Tirages(dix).moyenne(np.repeat(valeurs, 10), dix) == pytest.approx((moyenne, bas, haut))


def unites(reglage, passage, actifs, schema="FAN-IN"):
    n = len(reglage)
    return tester.Unites(np.ones(n, int), np.arange(n), np.array([schema] * n), np.zeros(n, bool),
                         *(np.array(x, float) for x in (reglage, passage, actifs)))


@pytest.mark.parametrize("volumes, c3", [((147, 147), True), ((147, 184), False), ((109, 147), False)])
def test_conditions(volumes, c3):
    fenetres = [{"volume": v} for v in volumes]

    def verdict(*colonnes):
        u = unites(*colonnes)
        return [ok for *_, ok in tester.conditions(u, u, fenetres, tester.Tirages(u.bloc))]

    un, zero = [1] * 50, [0] * 50
    assert verdict(un, zero, zero) == [True, True, c3, True]
    # Un écart exactement nul ne remplit pas la condition.
    assert verdict(un, un, un) == [True, False, c3, False]
    assert verdict(zero, un, un) == [False, False, c3, False]


def test_le_protocole_dit_ce_que_fait_le_code():
    protocole = tester.PROTOCOLE.read_text()
    bas, haut = (tester.VOLUME_HI_SMALL * x for x in (0.75, 1.25))
    for attendu in (tester.pourcent(tester.PLANCHER_C1), tester.virgule(bas), tester.virgule(haut),
                    f"{tester.TIRAGES:,}".replace(",", " ") + " tirages", f"graine {tester.GRAINE}",
                    "Dispersion à 16", "Collecte à 8", "Compte de passage à 5 000 $", "Montant élevé désactivé"):
        assert attendu in protocole, attendu
    # « 100 contreparties » vient du SQL
    assert "100 contreparties" in protocole and ">= 100" in (tester.RACINE / "sql" / "scenarios.sql").read_text()


def test_references_de_la_phase_2():
    assert tester.VOLUME_HI_SMALL == pytest.approx(146.67, abs=0.01)
    assert tester.PLANCHER_C1 == pytest.approx(0.536 - 0.10)


@pytest.mark.parametrize("statut, modifies, deja, refus", [
    ("proposé", "", False, "pas accepté"),
    ("accepté le 1er janvier", " M x.py", False, "non commités"),
    ("accepté le 1er janvier", "", True, "déjà été lancé"),
])
def test_verrou(tmp_path, monkeypatch, capsys, statut, modifies, deja, refus):
    (tmp_path / "protocole.md").write_text(f"**Statut : {statut}.**")
    if deja:
        (tmp_path / "README.md").write_text("résultat")
    monkeypatch.setattr(tester, "PROTOCOLE", tmp_path / "protocole.md")
    monkeypatch.setattr(tester, "DOSSIER", tmp_path)
    monkeypatch.setattr(tester, "git", lambda *_: modifies)
    monkeypatch.setattr(tester.charger, "charger", lambda *_: pytest.fail("fichier ouvert"))
    monkeypatch.setattr(tester.duckdb, "connect", lambda *_, **__: pytest.fail("base ouverte"))
    assert tester.main("HI-Medium") == 3
    assert refus in capsys.readouterr().err


def test_ecart_dans_les_donnees_arrete_avant_tout_resultat(tmp_path, monkeypatch, capsys):
    _, _, base = fabriquer(5, tmp_path)
    monkeypatch.setattr(tester, "BASE", base)
    base.rename(tmp_path / "hi-medium.duckdb")
    monkeypatch.setattr(tester, "DOSSIER", tmp_path / "test")
    monkeypatch.setattr(tester, "verrou", lambda: None)
    monkeypatch.setattr(tester.charger, "absents", lambda _: [])
    monkeypatch.setattr(tester.charger, "sources", lambda _: (tmp_path / "t.csv", tmp_path / "p.txt"))
    monkeypatch.setattr(tester.charger, "CONTROLE", tmp_path / "controle.md")
    monkeypatch.setattr(tester, "tester", lambda *_: pytest.fail("résultat calculé"))
    assert tester.main("HI-Medium") == 1
    assert "sans explication" in (tmp_path / "controle_hi_medium.md").read_text()
    assert not (tmp_path / "test").exists()
    assert "arrêté avant tout résultat" in capsys.readouterr().err
