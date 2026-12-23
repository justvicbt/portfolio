"""Tests d'E30 (vitesse et timing sur les secteurs), sur données simulées : tri des épisodes, étapes, lien injecté, verrou."""
import numpy as np
import pandas as pd
import pytest

import experiences.e30_secteurs as e30
import experiences.e30_vitesse_secteurs as ev
from experiences.e21_choc_protection import simuler


def faux_monde(monkeypatch, creux_spx, secteurs):
    """Remplace la datation d'E46 par des épisodes écrits à la main. Le S&P 500 perd 20 % en août 1998, rien d'autre."""
    j = pd.bdate_range("1990-01-02", "2012-12-31")
    spx = pd.Series(0.0, index=j)
    spx.loc["1998-08-14"] = -0.20

    def fausse_datation(ret, cible, marche):
        d = [("1990-01-31", c) for c in creux_spx] if marche == "SPX" else secteurs
        return pd.DataFrame([{"pic": pd.Timestamp(p), "creux": pd.Timestamp(c), "vitesse": 0.02, "effet_timing": -0.1, "marche": marche} for p, c in d])
    monkeypatch.setattr(ev.e46, "episodes", fausse_datation)
    return {"SPX": (spx, 0.1), "Agric": (spx, 0.1)}


def test_tri_propres_et_stricts(monkeypatch):
    m = faux_monde(monkeypatch, ["2002-09-30"], [("2001-12-31", "2002-12-29"), ("2001-12-31", "2002-12-30"), ("2002-01-31", "2002-07-01"),
                                                 ("1998-03-31", "1998-08-31"), ("1995-01-31", "1996-01-31")])
    ep = ev.episodes(m, "A")
    assert list(ep.propres) == [False, True, True, True, True]         # 90, 91 et 91 jours : « plus de 90 »
    assert list(ep.stricts) == [False, True, True, False, True]        # 1998 : propre au sens du protocole, pas au sens strict
    assert ep.tous.all()


def test_sans_creux_du_sp500_tout_est_propre(monkeypatch):
    m = faux_monde(monkeypatch, [], [("1995-01-31", "1996-01-31")])
    assert ev.episodes(m, "A").propres.all()


def test_etape_b_retenue_par_le_creux_pas_par_le_pic(monkeypatch):
    m = faux_monde(monkeypatch, ["2002-09-30"], [("2006-10-31", "2007-12-31"), ("2007-10-31", "2009-02-28")])
    assert list(ev.episodes(m, "B").creux.dt.year) == [2009]


def test_nuls_un_sp500_simule_trie_chaque_histoire():
    j, rng = pd.bdate_range("1990-01-02", "2007-12-31"), np.random.default_rng(3)
    par = {"mu": 0.0002, "omega": 2e-6, "alpha": 0.08, "beta": 0.90, "gamma": 0.0}
    commun = rng.standard_normal((1, len(j)))
    s = {m: (pd.Series(simuler(par, len(j), 1, rng, 0.8 * commun + 0.6 * rng.standard_normal((1, len(j))))[0], index=j), 0.12) for m in ("SPX", "a", "b", "c")}
    un, deux = (ev.lot(s, True, 4, 7, j, "A", False) for _ in range(2))
    pd.testing.assert_frame_equal(un, deux)                            # même graine, même résultat
    assert (un.episodes_stricts <= un.episodes_propres).all() and (un.episodes_propres <= un.episodes_tous).all()
    assert (un.episodes_propres < un.episodes_tous).any()              # des creux communs sont bien retirés


def test_du_test_le_lien_injecte_est_retrouve():
    rng = np.random.default_rng(0)
    ep = pd.DataFrame({"vitesse": rng.lognormal(size=6000), "effet_timing": rng.standard_t(4, 6000), "histoire": np.repeat(np.arange(60), 100)})
    for lien in (0.0, 0.35, 0.50):
        assert ev.rhos_avec_lien(ep, lien).mean() == pytest.approx(lien, abs=0.005)


def test_decision_exige_les_deux_nuls_et_assez_d_episodes():
    v = {"rho": 0.4, "garch_q95": 0.16, "gjr_q95": 0.25, "episodes": 30}
    assert ev.decision("A", v).startswith("Étape A passée") and "répliquée sur des secteurs" in ev.decision("B", v)
    for k, x in (("rho", 0.2), ("rho", 0.25), ("rho", float("nan")), ("episodes", 29), ("garch_q95", 0.5)):
        assert "non passée" in ev.decision("A", {**v, k: x}) and "non répliquée" in ev.decision("B", {**v, k: x})


def grappe(creux, n, sens):
    """n épisodes de même creux ; ρ interne de signe `sens`."""
    return pd.DataFrame({"creux": pd.Timestamp(creux), "vitesse": np.arange(n) / 100, "effet_timing": sens * np.arange(n) / 100})


def test_sans_grappe_calcule_a_la_main():
    g = [grappe("1998-08-31", 6, 1), grappe("2001-09-30", 4, -1), grappe("2005-04-30", 5, 1)]
    ep = pd.concat(g).sample(frac=1, random_state=0)                   # ordre et index quelconques
    r = ev.sans_grappe(ep)
    assert r["rho_sans_plus_grosse_grappe"] == pytest.approx(ev.rho(pd.concat(g[1:])))
    assert r["rho_min_sans_une_grappe"] == pytest.approx(min(ev.rho(pd.concat([x for j, x in enumerate(g) if j != i])) for i in range(3)))
    assert np.isnan(list(ev.sans_grappe(g[0]).values())).all() and np.isnan(list(ev.sans_grappe(g[0][:0]).values())).all()


def test_mesures_comptent_les_grappes_propres_seulement(monkeypatch):
    m = faux_monde(monkeypatch, ["2002-09-30"], [("2001-12-31", "2002-09-30"), ("1995-01-31", "1996-01-31"), ("1995-01-31", "1996-03-31"),
                                                 ("1998-03-31", "1998-08-31")])
    assert ev.mesures(ev.episodes(m, "A"))["grappes_propres"] == 2     # creux de janvier et mars 1996 : 60 jours, même grappe


def test_lectures_fixees_d_avance():
    nul = pd.DataFrame({"grappes_propres": np.arange(1, 101), "rho_stricts": 0.125})
    sims = {"garch": nul.assign(rho_stricts=-0.5), "gjr": nul}
    ok = {"grappes_propres": 50, "rho_stricts": 0.13}
    peu, krach = "nuls peu ressemblants : seuil sans doute trop bas", "lien vu surtout pendant les krachs du marché"
    assert ev.lectures(True, ok, sims) == ""
    assert ev.lectures(True, {**ok, "rho_stricts": 0.125}, sims) == krach                # « ne dépasse pas » : égalité comprise
    assert ev.lectures(False, {**ok, "rho_stricts": 0.0}, sims) == ""                    # seulement si l'étape est passée
    for passee in (True, False):
        assert ev.lectures(passee, {**ok, "grappes_propres": 5}, sims) == peu            # 5e centile : 5,95
    assert ev.lectures(True, ok, {**sims, "garch": sims["garch"].assign(grappes_propres=80)}) == peu      # un seul nul suffit
    assert ev.lectures(True, {**ok, "rho_stricts": float("nan")}, sims) == "ρ strict non calculable"


def test_strict_un_krach_suivi_d_une_reprise_n_est_pas_exclu(monkeypatch):
    m = faux_monde(monkeypatch, ["2002-09-30"], [("1998-03-31", "1999-01-31")])
    assert not ev.episodes(m, "A").stricts[0]
    m["SPX"][0].loc["1998-11-02"] = 0.25                               # la perte de 20 % est effacée avant le creux du secteur
    assert ev.episodes(m, "A").stricts[0]


def test_graines_des_deux_etapes_disjointes():
    g = {e: {x + 2 * i + k for i in range(ev.N_SIMULATIONS // ev.LOT) for k in (0, 1)} for e, x in ev.GRAINES.items()}
    assert not g["A"] & g["B"]


@pytest.mark.parametrize("etape", ["A", "B"])
def test_lancement_refuse_avant_toute_lecture(monkeypatch, tmp_path, etape):
    monkeypatch.setattr(e30, "RACINE", tmp_path)                       # pas de protocole
    monkeypatch.setattr(ev, "series", lambda fin: pytest.fail("données lues avant la validation"))
    with pytest.raises(SystemExit, match="non validée"):
        ev.lancer(etape)


def test_b_validee_sans_a_passee_le_chargeur_refuse(monkeypatch, tmp_path):
    (tmp_path / "x.zip").write_bytes(b"")
    monkeypatch.setattr(e30, "DOSSIER", tmp_path)
    monkeypatch.setattr(e30, "texte_du_zip", lambda o: "")
    monkeypatch.setattr(e30, "statut_valide", lambda e: True)
    monkeypatch.setattr(e30, "passe", lambda v: False)
    with pytest.raises(ValueError, match="étape A"):
        ev.lancer("B")


def test_repetition_generale_du_lanceur_sur_series_simulees(monkeypatch, tmp_path):
    """Tout le lancement de A, de bout en bout, sans secteur réel : le verdict et ses lectures s'écrivent."""
    j, rng = pd.bdate_range("1990-01-02", "2007-12-31"), np.random.default_rng(5)
    par = {"mu": 0.0002, "omega": 2e-6, "alpha": 0.08, "beta": 0.90, "gamma": 0.0}
    s = {m: (pd.Series(simuler(par, len(j), 1, rng, rng.standard_normal((1, len(j))))[0], index=j), 0.12) for m in ("SPX", "a", "b", "c", "d")}
    (tmp_path / "e46_episodes.csv").write_text((ev.SORTIE / "e46_episodes.csv").read_text())
    monkeypatch.setattr(ev, "SORTIE", tmp_path)
    monkeypatch.setattr(e30, "DOSSIER", tmp_path)
    monkeypatch.setattr(e30, "statut_valide", lambda e: True)
    monkeypatch.setattr(ev, "series", lambda fin: s)
    monkeypatch.setattr(ev, "garde_fou", lambda spx, fin: None)
    monkeypatch.setattr(ev, "N_SIMULATIONS", 6)
    monkeypatch.setattr(ev, "PROCESSUS", 2)
    ev.lancer("A")
    v = pd.read_csv(tmp_path / "e30_a_verdict.csv").iloc[0]
    assert v.decision.startswith("Étape A") and "lectures" in v and v.grappes >= 1 and 0 <= v.gjr_grappes_position <= 1
    assert "nuls peu" in str(v.lectures) or v.grappes >= max(v.garch_grappes_q05, v.gjr_grappes_q05)
    assert "marche" not in pd.read_csv(tmp_path / "e30_a_nuls.csv").columns
