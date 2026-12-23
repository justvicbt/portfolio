"""Tests du code du test final (E15), sur de fausses réserves seulement : les chemins des vraies sont remplacés avant chaque test."""
import hashlib
import subprocess
import zipfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pytest

from experiences import e15_test_final as e15

VALIDE = "- **Statut : validé par Victor le 01/03/2027.**\n- **Code : commit `abc1234`.**\n- **Dépôt OSF : https://osf.io/ab3de, le 02/03/2027, commit `abc1234`.**\n"
RETENUS = {"H86 US": ("student", 1.0), "H86 CAC": ("percentile", 1.75), "H84": ("fisher", 1.0), "H49 US 1885–1925": ("percentile", 1.25), "H49 US 1926–1984": ("aucun", np.nan)}


@pytest.fixture(autouse=True)
def jamais_la_vraie_reserve(monkeypatch, tmp_path):
    monkeypatch.setattr(e15, "ZIPS", {k: (tmp_path / f"{i}.zip", "") for i, k in enumerate(e15.ZIPS)})
    monkeypatch.setattr(e15, "CAC", (tmp_path / "CAC.csv", ""))
    monkeypatch.setattr(e15, "PROTOCOLE", tmp_path / "E15.md")
    monkeypatch.setattr(e15, "LECTURE", tmp_path / "e15_lecture.txt")
    monkeypatch.setattr(e15, "SORTIE", tmp_path)
    monkeypatch.setattr(e15.sys, "argv", ["e15"])


def git(monkeypatch, statut="", ecart=0):
    """`statut` : fichiers non commités ; `ecart` : 1 si le code diffère du commit cité."""
    monkeypatch.setattr(e15, "git", lambda *a: subprocess.CompletedProcess(a, ecart if a[0] == "diff" else 0, stdout=statut if a[0] == "status" else "", stderr=""))


def test_verrou_chaque_condition_est_exigee(monkeypatch):
    monkeypatch.setattr(e15, "octets", lambda *a: pytest.fail("réserve ouverte"))
    git(monkeypatch)
    assert len(e15.refus()) == 3                                                     # pas de protocole : ni statut, ni dépôt, ni commit
    statut, code, depot = VALIDE.splitlines(True)
    for texte, raison in ((statut + code, "OSF absent"), (code + depot, "non validé"), (statut + depot, "commit du code absent"), (VALIDE.replace("- **", "« - **"), "non validé"),
                          (VALIDE.replace("osf.io/ab3de", "osf.io/"), "OSF absent"), (statut + code + depot.replace("abc1234", "abc9999"), "deux commits différents")):
        e15.PROTOCOLE.write_text(texte)
        assert any(raison in r for r in e15.refus()), raison
        with pytest.raises(SystemExit, match="aucune réserve lue"):
            e15.main()
    e15.PROTOCOLE.write_text(VALIDE)
    assert e15.refus() == [] and e15.refus(reprise=True) == ["aucune lecture à reprendre"]
    git(monkeypatch, " M veille/http.py\n")
    assert e15.refus() == ["code ou protocole non commité"]
    git(monkeypatch, ecart=1)
    assert e15.refus() == ["le code lancé n'est pas celui du commit cité"]


def test_reprise_seulement_a_l_identique_et_si_le_test_n_est_pas_termine(monkeypatch):
    git(monkeypatch); e15.PROTOCOLE.write_text(VALIDE)
    debut = "\n".join(["Test final E15 : une seule lecture de la réserve.", *e15.identite()]) + "\n01/03/2027 — réserve lue\n"
    e15.LECTURE.write_text(debut)
    assert "déjà été lue" in e15.refus()[0] and e15.refus(reprise=True) == []
    e15.LECTURE.write_text(debut + "01/03/2027 — terminé avec erreurs : CAC 40\n")
    assert e15.refus(reprise=True) == []
    e15.LECTURE.write_text(debut + "01/03/2027 — terminé sans erreur\n")
    assert "terminé" in e15.refus(reprise=True)[0]
    e15.LECTURE.write_text(debut)
    for nom, valeur in (("GRAINE", 1), ("N_SIMULATIONS", 9), ("LOT", 7), ("CAC", (e15.CAC[0], "autre empreinte"))):
        with monkeypatch.context() as m:
            m.setattr(e15, nom, valeur)
            assert "avenant" in e15.refus(reprise=True)[0]
    e15.PROTOCOLE.write_text(VALIDE.replace("abc1234", "def5678"))
    assert "avenant" in e15.refus(reprise=True)[0]


def test_verrou_avec_un_vrai_depot_git(monkeypatch, tmp_path):
    """Le commit cité doit contenir exactement le code lancé, même si l'écart a été commité depuis."""
    depot = tmp_path / "depot"
    for d in ("experiences", "outils", "veille", "resultats/experiences", "docs/protocoles"):
        (depot / d).mkdir(parents=True); (depot / d / "a.py").write_text("1\n")
    (depot / "resultats/experiences/e45c_cac_choix.csv").write_text("x\n")
    vrai = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=depot, capture_output=True, text=True, check=True)
    vrai("init", "-q"); vrai("add", "."); vrai("commit", "-qm", "code")
    commit = vrai("rev-parse", "HEAD").stdout.strip()
    monkeypatch.setattr(e15, "RACINE", depot); monkeypatch.setattr(e15, "PROTOCOLE", depot / "docs/protocoles/E15_test_final.md")
    e15.PROTOCOLE.write_text(VALIDE.replace("abc1234", commit)); vrai("add", "."); vrai("commit", "-qm", "validation")
    assert e15.refus() == []                                                         # le protocole change après le commit cité, pas le code
    for f in ("veille/a.py", "resultats/experiences/e45c_cac_choix.csv"):
        (depot / f).write_text("2\n")
        assert set(e15.refus()) == {"code ou protocole non commité", "le code lancé n'est pas celui du commit cité"}
        vrai("add", "."); vrai("commit", "-qm", "changement")
        assert e15.refus() == ["le code lancé n'est pas celui du commit cité"]
        vrai("revert", "--no-edit", "HEAD")
    (depot / "outils/nouveau.py").write_text("3\n")
    assert e15.refus() == ["code ou protocole non commité"]


def test_lecture_des_formats_sans_convertir_les_jours_hors_reserve():
    s = e15.lire_schwert("18850217 0.0012345-0.0010000 0.0002345\n".replace("5-0", "5 -0") + "19251231 -0.0100000 -0.0100000 0.0000000\n19260102 illisible illisible illisible\n")
    assert list(s) == [0.0012345, -0.01] and s.index[-1] == pd.Timestamp("1925-12-31")
    f = e15.lire_french("entête\n,Mkt-RF,SMB,HML,RF\n19260701,    0.10,   -0.25,   -0.27,    0.01\n19841231,   -1.00,    0.10,    0.20,    0.03\n19850102,   x,    x,    x,    x\n")
    np.testing.assert_allclose(f, [0.0011, -0.0097])


def test_controle_de_structure_et_d_unite(monkeypatch):
    j = pd.bdate_range("1885-02-17", periods=300)
    monkeypatch.setitem(e15.STRUCTURE, "US 1885–1925", (300, "1885-02-17", str(j[-1].date())))
    r = pd.Series(np.random.default_rng(0).normal(0, 0.01, 300), index=j)
    assert e15.controler("US 1885–1925", r) is r
    for faux, motif in ((r.iloc[1:], "structure"), (r * 100, "unité"), (r / 100, "unité"), (r.where(r.index != j[5]), "structure")):
        with pytest.raises(RuntimeError, match=motif):
            e15.controler("US 1885–1925", faux)


def test_controle_de_format_sur_le_texte_brut(monkeypatch):
    monkeypatch.setattr(e15, "STRUCTURE", {"US 1885–1925": (2, "", ""), "US 1926–1984": (2, "", "")})
    bon = {"US 1885–1925": "titre\n18850217  0.0012345 -0.0010000 -.0002345\n19251231 -0.0100000 -0.0100000 0.0000000\n19260102 12.5 x\n",
           "US 1926–1984": "texte\n\n,Mkt-RF,SMB,HML,RF\n19260701,    0.10,   -0.25,  -10.27,    0.01\n19841231,   -1.00,    0.10,    0.20,    0.03\n19850102,x,x,x,x\n",
           e15.FENETRE_CAC: "date,close\n1990-03-01,1836.0\n1990-03-02,\n1990-03-05,1840.25\n"}
    assert all(e15.controler_format(bon).values()) and all(isinstance(x, bool) for x in e15.controler_format(bon).values())
    for cle, a, b, attendu in (("US 1885–1925", "0.0012345", "1.2345000", "partie entière"), ("US 1885–1925", " -.0002345", "", "4 champs"), ("US 1885–1925", "18850217  0.0012345 -0.0010000 -.0002345\n", "", "Schwert, nombre"),
                               ("US 1926–1984", "SMB,HML", "HML,SMB", "en-tête Mkt"), ("US 1926–1984", "-1.00", "-1.0e2", "pourcentages"), ("US 1926–1984", "0.01\n19841231", "0.01, 3.0\n19841231", "5 champs"),
                               (e15.FENETRE_CAC, "date,close", "date,ret", "en-tête date"), (e15.FENETRE_CAC, "1840.25", "-1840.25", "clôture")):
        assert bon[cle].count(a) == 1
        assert [k for k, ok in e15.controler_format(bon | {cle: bon[cle].replace(a, b)}).items() if not ok][0].find(attendu) >= 0, attendu


def test_cac_date_en_entier_et_creux_apres_2007_seulement():
    """La crise de 2008, dont le pic est en 2007, est gardée ; une baisse finie avant 2008 ne l'est pas. Même tri dans les nuls."""
    j = pd.bdate_range("1990-03-02", "2026-12-16")
    r = pd.Series(np.random.default_rng(1).normal(0.0004, 0.006, len(j)), index=j)
    r[(j > "2000-08-31") & (j <= "2003-03-31")] -= 0.0020; r[(j > "2007-06-30") & (j <= "2009-02-28")] -= 0.0025
    entier, apres = e15.episodes({"autre": (r, 0.12)}), e15.episodes({e15.FENETRE_CAC: (r, 0.12)})
    assert (entier.creux < "2008").any() and (apres.creux > "2007-12-31").all() and len(apres) == (entier.creux > "2007-12-31").sum()
    assert ((apres.pic < "2008") & (apres.creux < "2010")).sum() == 1
    seul = e15.episodes({e15.FENETRE_CAC: (r.loc["2008":], 0.12)})
    assert not (seul.pic < "2008").any()                                             # l'ancienne règle perdait cet épisode
    sims, par = e15.nuls({e15.FENETRE_CAC: (r, 0.12)}, {e15.FENETRE_CAC: r.to_numpy()}, 2, (1,), Immediat())
    assert set(par.nul) == {"garch", "gjr"} and all(len(x) == 2 for x in sims.values())


class Immediat:
    """Remplace le groupe de processus, pour les tests d'une seule histoire."""
    def submit(self, f, *a):
        r = f(*a)
        return type("R", (), {"result": lambda s: r})()


def test_ajustement_a_sa_borne_garde_et_signale(monkeypatch):
    p = {"mu": 0.0, "omega": 1e-6, "alpha": 0.05, "beta": 0.94, "gamma": 0.0, "residus": np.array([1.0, -1.0])}
    for change, gjr, attendu in (({}, False, ""), ({}, True, "gamma"), ({"beta": 0.99895, "alpha": 1e-6}, False, "alpha beta persistance"), ({"beta": 0.949}, False, "persistance")):
        monkeypatch.setattr(e15.final, "ajuster", lambda r, g: p | change)
        assert e15.ajuster(None, gjr)["a_la_borne"] == attendu
    monkeypatch.setattr(e15.final, "ajuster", lambda r, g: p | {"omega": np.nan})
    with pytest.raises(RuntimeError, match="solution finie"):
        e15.ajuster(None, False)


def serie_avec_fermeture(graine=1):
    j = pd.bdate_range("1905-01-02", "1925-12-31")
    j = j[(j <= "1914-07-30") | (j >= "1914-12-12")]
    rng = np.random.default_rng(graine)
    return pd.Series(rng.normal(0.0004, 0.01, len(j)) - 0.003 * ((j > "1913-10-31") & (j <= "1915-06-30")), index=j)


def test_fermeture_de_1914_position_fixee_avant_et_un_seul_rendement():
    r = serie_avec_fermeture()
    i = r.index.searchsorted(pd.Timestamp("1914-12-12"))
    assert r.index[i - 1] == pd.Timestamp("1914-07-30") and (r.index[i] - r.index[i - 1]).days == 137
    pos = lambda x: (0.12 / np.sqrt(x.pow(2).ewm(span=20).mean() * 252)).clip(upper=1).shift(2).fillna(0)
    change = r.copy(); change.iloc[i:] = 0.2                                         # tout ce qui suit la réouverture, elle comprise
    np.testing.assert_array_equal(pos(r).iloc[:i + 2], pos(change).iloc[:i + 2])     # positions de la réouverture et du lendemain : décidées avant la fermeture
    ep = e15.episodes({"US": (r, 0.12)})
    e = ep[(ep.pic <= e15.FERMETURE[0]) & (ep.creux >= e15.FERMETURE[1])]
    assert len(e) == 1 and e.jours.iloc[0] == ((r.index > e.pic.iloc[0]) & (r.index <= e.creux.iloc[0])).sum()      # aucune séance ajoutée
    m = e15.mesures(ep, ("US", "autre"))
    assert m["robustesse_sans_fermeture_1914"] == pytest.approx(ep.effet_timing.drop(e.index).mean()) and "robustesse_sans_fermeture_1914" not in e15.mesures(ep, ("US",))


def test_frais_recalcules_a_la_main():
    r = serie_avec_fermeture(2)
    ep = e15.episodes({"US": (r, 0.12)})
    pos = (0.12 / np.sqrt(r.pow(2).ewm(span=20).mean() * 252)).clip(upper=1).shift(2).fillna(0)
    for e in ep.itertuples():
        f = (r.index > e.pic) & (r.index <= e.creux)
        effet = lambda k: 1 - (np.prod(1 + pos[f] * r[f] - k * 0.001 * pos.diff().abs()[f]) - 1) / e.perte_bh - e.s_exposition
        assert (effet(0), effet(1), effet(2), effet(3)) == pytest.approx((e.effet_sans_frais, e.effet_timing, e.effet_frais_x2, e.effet_frais_x3))


def test_mesures_filtres_et_tranches():
    ep = pd.DataFrame({"effet_timing": [-0.4, -0.1, 0.2], "effet_sans_frais": 0.0, "effet_entre": 0.1, "effet_frais_x2": 0.0, "effet_frais_x3": 0.0, "perte": [0.15, 0.30, 0.80], "vitesse": [1, 2, 3.0],
                       "marche": ["a", "a", "b"], "pic": pd.to_datetime(["1912-10-31", "1919-07-31", "1929-09-30"]), "creux": pd.to_datetime(["1914-12-31", "1921-06-30", "1932-06-30"])})
    m = e15.mesures(ep, ("a", "b"))
    assert m["rho"] == pytest.approx(1.0) and m["ecart_exposition_moyenne"] == pytest.approx(0.0) and m["ecart_perte_35+"] == pytest.approx(0.3) and m["timing_perte_10-20"] == pytest.approx(-0.4)
    assert m["robustesse_sans_fermeture_1914"] == pytest.approx(0.05) and m["robustesse_sans_1929_1932"] == pytest.approx(-0.25) and np.isnan(m["robustesse_a"])       # deux épisodes : pas rapportée seule
    assert e15.mesures(pd.concat([ep, ep]), ("a", "b"))["robustesse_a"] == pytest.approx(-0.25)
    assert np.isnan(m["robustesse_b"]) and e15.mesures(ep.iloc[:0], ("a",)) == {"episodes": 0}


def test_quatre_verdicts():
    s = pd.Series(np.random.default_rng(0).normal(0, 0.03, 20000))
    sims = {k: pd.DataFrame({"moyenne": s, "moyenne_sans_frais": s + 0.02, "rho": s * 10}) for k in ("garch", "gjr")}
    v = lambda m, sf, lo, hi: e15.verdict({"moyenne": m, "moyenne_sans_frais": sf}, sims, lo, hi)
    assert v(-0.10, -0.08, -0.15, -0.05) == "H86 soutenue par la réserve"
    assert v(-0.10, -0.08, -0.21, 0.01) == v(-0.10, -0.08, np.nan, np.nan) == "H86 en partie soutenue : un coût n'est pas établi"
    assert v(0.10, 0.12, 0.02, 0.18) == "H86 contredite par la réserve"
    for x in ((-0.04, -0.02, -0.08, -0.001), (-0.10, -0.01, -0.15, -0.05), (0.10, 0.12, -0.02, 0.22), (0.0, 0.02, -0.1, 0.1)):       # l'intervalle seul ne suffit jamais
        assert v(*x) == "H86 non soutenue : avec 27 % de puissance à −0,05, ce résultat ne réfute pas H86"
    assert e15.verdict_h84(0.6, sims) == "H84 au-dessus des deux nuls" and "pas au-dessus" in e15.verdict_h84(0.4, sims)


def courtes(monkeypatch):
    """Fausses réserves plus courtes, pour des tests rapides."""
    monkeypatch.setattr(e15, "STRUCTURE", {"US 1885–1925": (6000, "1885-02-17", "1905-12-31"), "US 1926–1984": (6000, "1926-07-01", "1948-12-31")})
    monkeypatch.setattr(e15, "LOT", 20)


def test_du_test_le_code_trouve_un_cout_et_un_gain_fabriques(monkeypatch):
    courtes(monkeypatch)
    cible = e15.e45.entrainement("SPX")[1]                                            # entraînement 1990–2007, déjà vu
    with ProcessPoolExecutor(max_workers=2) as ex:
        v = {b: e15.principal(e15.fausse_reserve(b, (3, 1))[0], cible, 40, ex, RETENUS)["verdict"].iloc[0] for b in (0.015, -0.015)}
    assert v[0.015].H86 == "H86 soutenue par la réserve" and v[0.015].effet_moyen < -0.1
    assert v[-0.015].H86 == "H86 contredite par la réserve" and v[-0.015].effet_moyen > 0.1


@pytest.fixture
def faux_lancement(monkeypatch, tmp_path):
    """De vrais fichiers au format des réserves, au contenu inventé, et un dépôt en règle."""
    courtes(monkeypatch)
    monkeypatch.setattr(e15, "N_SIMULATIONS", 6); monkeypatch.setattr(e15, "PROCESSUS", 2); monkeypatch.setattr(e15, "N_BOOT", 500)
    monkeypatch.setattr(e15, "intervalles_retenus", lambda: RETENUS)
    us, cac = e15.fausse_reserve(0.004, (3, 1))
    monkeypatch.setattr(e15.reserve_schwert, "FIN_RESERVE", pd.Timestamp("1905-12-31")); monkeypatch.setattr(e15.reserve_us, "FIN_RESERVE", pd.Timestamp("1948-12-31"))
    a, b = us["US 1885–1925"], us["US 1926–1984"]
    textes = ("\n".join(f"{d:%Y%m%d} {x:10.7f} {x:10.7f} {0:10.7f}" for d, x in a.items()) + "\n19260104 non lu non\n",
              ",Mkt-RF,SMB,HML,RF\n" + "\n".join(f"{d:%Y%m%d},{100 * x - 0.01:12.6f},0.00,0.00,0.01" for d, x in b.items()) + "\n19850102,x,x,x,x\n")
    for (chemin, _), t in zip(e15.ZIPS.values(), textes):
        with zipfile.ZipFile(chemin, "w") as z:
            z.writestr("donnees.txt", t)
    prix = 1000 * (1 + cac).cumprod()
    (1000 + 3000 * (prix - prix.min()) / (prix.max() - prix.min())).to_frame("close").to_csv(e15.CAC[0], index_label="date")
    empreinte = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    git(monkeypatch); e15.PROTOCOLE.write_text(VALIDE)
    pd.read_csv(e15.RACINE / "resultats" / "experiences" / "e48_verdict.csv").to_csv(tmp_path / "e48_verdict.csv", index=False)
    monkeypatch.setattr(e15, "ZIPS", {k: (p, empreinte(p)) for k, (p, _) in e15.ZIPS.items()}); monkeypatch.setattr(e15, "CAC", (e15.CAC[0], empreinte(e15.CAC[0])))
    return us


PRINCIPAL = ("episodes", "nuls", "ajustements", "verdict")
SECONDAIRES = ("h49", "cac_episodes", "cac_nuls", "cac_resume", "nuls_1990_2007", "cac_nuls_1990_2007")


def lire(tmp_path, noms):
    return {x: (tmp_path / f"e15_{x}.csv").read_text() for x in noms}


def test_repetition_generale_du_lancement(monkeypatch, tmp_path, faux_lancement):
    e15.main()
    v, t, h = (pd.read_csv(tmp_path / f"e15_{x}.csv") for x in ("verdict", "nuls", "h49"))
    assert v.H86[0].startswith("H86") and v.H84[0].startswith("H84") and v.ic_bas[0] < v.effet_moyen[0] < v.ic_haut[0]
    cible = e15.e45.entrainement("SPX")[1]
    assert v.effet_moyen[0] == pytest.approx(e15.episodes({f: (r, cible) for f, r in faux_lancement.items()}).effet_timing.mean(), abs=1e-3)   # formats relus sans perte
    assert {"rho", "ecart_perte_35+", "robustesse_frais_x3", "robustesse_sans_1929_1932"} <= set(t.mesure) and h.ic_bas.notna().tolist() == [True, False]
    assert lire(tmp_path, SECONDAIRES) and (pd.read_csv(tmp_path / "e15_cac_episodes.csv").creux > "2007-12-31").all()
    journal = e15.LECTURE.read_text()
    assert journal.index("réserve lue") < journal.index("résultat principal enregistré") < journal.index("terminé sans erreur")
    for argv, motif in ((["e15"], "déjà été lue"), (["e15", "reprise"], "terminé")):
        monkeypatch.setattr(e15.sys, "argv", argv)
        with pytest.raises(SystemExit, match=motif):
            e15.main()


def test_fichier_change_ou_format_inattendu_ne_consomment_pas_la_lecture(monkeypatch, faux_lancement):
    bons = e15.ZIPS
    monkeypatch.setattr(e15, "ZIPS", {k: (p, "0") for k, (p, _) in bons.items()})
    with pytest.raises(RuntimeError, match="empreinte"):
        e15.main()
    monkeypatch.setattr(e15, "ZIPS", bons); monkeypatch.setattr(e15, "lire_reserve", lambda t: pytest.fail("rendements lus"))
    e15.CAC[0].write_text("date,ret\n"); monkeypatch.setattr(e15, "CAC", (e15.CAC[0], hashlib.sha256(e15.CAC[0].read_bytes()).hexdigest()))
    with pytest.raises(SystemExit, match="format inattendu.*CAC 40"):
        e15.main()
    assert not e15.LECTURE.exists()


def test_panne_dans_le_cac_puis_reprise(monkeypatch, tmp_path, faux_lancement):
    """Une erreur dans le CAC est signalée ; le principal et les autres secondaires sont enregistrés ; la reprise complète, à l'identique."""
    def panne(*a):
        raise MemoryError("panne provoquée")
    normal = e15.intervalle_moyenne
    monkeypatch.setattr(e15, "intervalle_moyenne", lambda x, famille, facteur: panne() if famille == RETENUS["H86 CAC"][0] else normal(x, famille, facteur))
    e15.main()
    avant = lire(tmp_path, (*PRINCIPAL, "h49", "nuls_1990_2007", "cac_nuls_1990_2007"))
    journal = e15.LECTURE.read_text()
    assert "ERREUR dans un secondaire, CAC 40 : MemoryError, panne provoquée" in journal and "terminé avec erreurs : CAC 40\n" in journal and not (tmp_path / "e15_cac_nuls.csv").exists()
    monkeypatch.setattr(e15, "intervalle_moyenne", normal); monkeypatch.setattr(e15.sys, "argv", ["e15", "reprise"])
    e15.main()
    assert avant == lire(tmp_path, avant) and lire(tmp_path, SECONDAIRES)
    journal = e15.LECTURE.read_text()
    assert journal.count("réserve lue") == 1 and journal.count("reprise après une panne technique") == 1 and journal.rstrip().endswith("terminé sans erreur")


def test_coupure_en_plein_secondaire_puis_reprise(monkeypatch, tmp_path, faux_lancement):
    """Coupure brutale (pas une erreur attrapée) : le principal est déjà sur le disque, et la reprise doit le retrouver, sinon elle s'arrête."""
    monkeypatch.setattr(e15, "h49", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        e15.main()
    assert lire(tmp_path, PRINCIPAL) and not (tmp_path / "e15_h49.csv").exists() and "terminé" not in e15.LECTURE.read_text()
    monkeypatch.setattr(e15.sys, "argv", ["e15", "reprise"])
    v = pd.read_csv(tmp_path / "e15_verdict.csv")
    v.assign(effet_moyen=v.effet_moyen + 1e-6).to_csv(tmp_path / "e15_verdict.csv", index=False)
    with pytest.raises(AssertionError, match="résultat principal, verdict"):
        e15.main()
