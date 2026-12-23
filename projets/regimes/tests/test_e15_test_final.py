"""Tests du code du test final (E15), sur de fausses réserves seulement : les chemins des vraies sont remplacés avant chaque test."""
import hashlib
import subprocess
import zipfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import pytest

from experiences import e15_test_final as e15

VALIDE = "- **Statut : validé par Victor le 01/03/2027.**\n- **Dépôt OSF : https://osf.io/ab3de, le 02/03/2027.**\n"
RETENUS = {"H86 US": ("student", 1.0), "H86 CAC": ("percentile", 1.75), "H84": ("fisher", 1.0), "H49 US 1885–1925": ("percentile", 1.25), "H49 US 1926–1984": ("aucun", np.nan)}


@pytest.fixture(autouse=True)
def jamais_la_vraie_reserve(monkeypatch, tmp_path):
    monkeypatch.setattr(e15, "ZIPS", {k: (tmp_path / f"{i}.zip", "") for i, k in enumerate(e15.ZIPS)})
    monkeypatch.setattr(e15, "CAC", (tmp_path / "CAC.csv", ""))
    monkeypatch.setattr(e15, "PROTOCOLE", tmp_path / "E15.md")
    monkeypatch.setattr(e15, "LECTURE", tmp_path / "e15_lecture.txt")
    monkeypatch.setattr(e15, "SORTIE", tmp_path)
    monkeypatch.setattr(e15.sys, "argv", ["e15"])


def git(monkeypatch, sortie=""):
    monkeypatch.setattr(e15.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout=sortie, stderr=""))


def test_verrou_chaque_condition_est_exigee(monkeypatch):
    monkeypatch.setattr(e15, "octets", lambda *a: pytest.fail("réserve ouverte"))
    git(monkeypatch)
    assert len(e15.refus()) == 2                                                     # pas de protocole : ni statut ni dépôt
    statut, depot = VALIDE.splitlines(True)
    for texte, raison in ((statut, "OSF"), (depot, "non validé"), (VALIDE.replace("- **", "« - **"), "non validé"), (VALIDE.replace("osf.io/ab3de", "osf.io/"), "OSF")):
        e15.PROTOCOLE.write_text(texte)
        assert any(raison in r for r in e15.refus())
        with pytest.raises(SystemExit, match="aucune réserve lue"):
            e15.main()
    e15.PROTOCOLE.write_text(VALIDE)
    assert e15.refus() == []
    git(monkeypatch, " M experiences/e15_test_final.py\n")
    assert e15.refus() == ["code ou protocole non commité"]
    git(monkeypatch)
    e15.LECTURE.write_text("déjà lue")
    assert e15.refus() == ["la réserve a déjà été lue : avenant écrit requis"]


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
    assert m["robustesse_sans_fermeture_1914"] == pytest.approx(0.05) and m["robustesse_sans_1929_1932"] == pytest.approx(-0.25) and m["robustesse_a"] == pytest.approx(-0.25)
    assert e15.mesures(ep.iloc[:0], ("a",)) == {"episodes": 0}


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
    spx, cible, *_ = e15.e45.entrainement("SPX")                                      # entraînement 1990–2007, déjà vu
    with ProcessPoolExecutor(max_workers=2) as ex:
        v = {b: e15.analyser(*e15.fausse_reserve(b, (3, 1)), spx, cible, 40, ex, RETENUS, secondaires=False)["verdict"].iloc[0] for b in (0.015, -0.015)}
    assert v[0.015].H86 == "H86 soutenue par la réserve" and v[0.015].effet_moyen < -0.1
    assert v[-0.015].H86 == "H86 contredite par la réserve" and v[-0.015].effet_moyen > 0.1


def test_repetition_generale_du_lancement(monkeypatch, tmp_path):
    """De vrais fichiers au format des réserves, au contenu inventé : lancement complet, une seule fois, puis refus."""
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
    (100 * (1 + cac).cumprod()).to_frame("close").to_csv(e15.CAC[0], index_label="date")
    empreinte = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    git(monkeypatch, ""); e15.PROTOCOLE.write_text(VALIDE)
    pd.read_csv(e15.RACINE / "resultats" / "experiences" / "e48_verdict.csv").to_csv(tmp_path / "e48_verdict.csv", index=False)
    with pytest.raises(RuntimeError, match="empreinte"):
        e15.main()
    assert not e15.LECTURE.exists()                                                  # un fichier changé ne consomme pas la lecture
    monkeypatch.setattr(e15, "ZIPS", {k: (p, empreinte(p)) for k, (p, _) in e15.ZIPS.items()}); monkeypatch.setattr(e15, "CAC", (e15.CAC[0], empreinte(e15.CAC[0])))
    e15.main()
    v, t, h = (pd.read_csv(tmp_path / f"e15_{x}.csv") for x in ("verdict", "nuls", "h49"))
    assert v.H86[0].startswith("H86") and v.H84[0].startswith("H84") and v.ic_bas[0] < v.effet_moyen[0] < v.ic_haut[0]
    assert v.effet_moyen[0] == pytest.approx(e15.episodes({f: (r, e15.e45.entrainement("SPX")[1]) for f, r in us.items()}).effet_timing.mean(), abs=1e-3)   # formats relus sans perte
    assert set(t.analyse) >= {"US, nuls ajustés sur la réserve", "US, paramètres 1990–2007"} and {"rho", "ecart_perte_35+", "robustesse_frais_x3", "robustesse_sans_1929_1932"} <= set(t.mesure)
    assert h.ic_bas.notna().tolist() == [True, False] and np.allclose(h.ecart, h.cdar_ciblage - h.cdar_buy_hold)
    assert e15.LECTURE.read_text().startswith("Réserve lue le")
    with pytest.raises(SystemExit, match="déjà été lue"):
        e15.main()
