"""Tests d'E49, sur séries simulées : verrou, chocs simultanés malgré des débuts différents, tri, mesures, décision, puissance, répétition générale."""
import numpy as np
import pandas as pd
import pytest

from experiences import e49_replication_indices as e49
from experiences import e49_univers as u
from tests.test_e48_timing_moyen import monde_simule

NOUVEAUX = ("AEX", "IBEX", "ASX200", "KOSPI", "TAIEX", "IPC")


def mondes(fin="2007-12-31"):
    """Sept indices et six nouveaux, qui commencent plus tard."""
    m = monde_simule((*e49.SEPT, *NOUVEAUX), 4, fin)
    return {k: (r if k in e49.SEPT else r.loc["1996-06-03":], c) for k, (r, c) in m.items()}


def test_verrou_apres_2007(monkeypatch, tmp_path):
    monkeypatch.setattr(u, "PROTOCOLE", tmp_path / "p.md")
    monkeypatch.setattr(u, "obtenir", lambda *a, **k: pytest.fail("téléchargement demandé"))
    monkeypatch.setattr(e49, "retenus", lambda: pd.DataFrame({"debut_retenu": pd.to_datetime(["1990-01-02"])}, index=["AEX"]))
    monkeypatch.setattr(e49, "avant_2008", lambda code: pd.Series([1.0, 1.1], index=pd.to_datetime(["2007-12-27", "2007-12-28"])))
    monkeypatch.setattr(e49.sys, "argv", ["e49"])
    with pytest.raises(ValueError, match="Refus"):
        e49.series("2008-01-02")
    with pytest.raises(SystemExit, match="refusé"):
        e49.main()


def test_chocs_simultanes_malgre_des_debuts_differents(monkeypatch):
    """Deux marchés aux mêmes rendements réels, l'un coté six ans plus tard : simulés, ils restent identiques date par date."""
    r, c = monde_simule(("x",))["x"]
    vus = []
    monkeypatch.setattr(e49, "episodes", lambda monde: vus.append(monde))
    monkeypatch.setattr(e49, "mesures", lambda ep, noms: {"noms": noms})
    out = e49.lot({"SPX": (r, c), "AEX": (r.loc["1996-01-01":], c)}, False, 1, 9, r.index)
    a, b = vus[0]["SPX"][0], vus[0]["AEX"][0]
    assert out == [{"noms": ("AEX",)}] and b.index[0] == pd.Timestamp("1996-01-01") and len(a) == len(r)
    assert a.loc["2000-01-01":].corr(b.loc["2000-01-01":]) > 0.99


def test_residus_recentres_sur_les_jours_communs():
    """Un indice coté seulement pendant les mauvais jours de l'autre : sans recentrage, l'autre dérive vers le bas ; avec, il garde sa dérive."""
    r, c = monde_simule(("x",))["x"]
    jours = r.index[(r < r.quantile(0.6)).to_numpy()]
    series = {"SPX": (r, c), "AEX": (pd.Series(np.random.default_rng(1).normal(0, 0.01, len(jours)), index=jours), c)}
    m = {x: e49.e21.mondes(series, False, 20, 3, r.index, reduire=x)["SPX"][0].mean() for x in (False, True)}
    assert m[False] < -0.001 and m[True] == pytest.approx(e49.e21.ajuster(r.to_numpy(), False)["mu"], abs=1e-4)


def test_tri_loin_a_la_main(monkeypatch):
    creux = {"SPX": ["2000-01-01"], "AEX": ["2000-03-31", "2000-04-01"]}             # à 90 puis 91 jours
    monkeypatch.setattr(e49.e46, "episodes", lambda r, c, m: pd.DataFrame({"creux": pd.to_datetime(creux.get(m, [])), "marche": m}))
    monkeypatch.setattr(e49.e48, "completer", lambda ep, monde: ep)
    assert list(e49.episodes({m: (None, 0.1) for m in (*e49.SEPT, "AEX")}).loin) == [False, True]


def test_mesures_a_la_main():
    ep = pd.DataFrame({"effet_timing": [-0.4, -0.1, 0.1, 0.2], "effet_sans_frais": [-0.3, 0.0, 0.1, 0.2], "effet_entre": 0.05, "perte": [0.10, 0.20, 0.35, 0.30],
                       "marche": ["a", "a", "b", "b"], "loin": [True, False, False, True]})
    m = e49.mesures(ep, ("a", "b"))
    assert m["moyenne"] == pytest.approx(-0.05) and m["effet_total"] == pytest.approx(0.0) and m["moyenne_a"] == pytest.approx(-0.25)
    assert m["moyenne_loin"] == pytest.approx(-0.1) and m["moyenne_loin_sans_frais"] == pytest.approx(-0.05) and m["episodes_loin"] == 2
    assert [m[f"timing_perte_{k}"] for k in e49.TRANCHES] == pytest.approx([-0.4, 0.05, 0.1]) and m["total_perte_20-35"] == pytest.approx(0.1)
    assert [m[f"episodes_perte_{k}"] for k in e49.TRANCHES] == [1, 2, 1]


def nuls_inventes():
    s = pd.Series(np.random.default_rng(0).normal(0, 0.02, 20000))
    return {k: pd.DataFrame({"moyenne": s, "moyenne_sans_frais": s + 0.02}) for k in ("garch", "gjr")}


def test_trois_verdicts():
    sims, sous = nuls_inventes(), {"moyenne": -0.05, "moyenne_sans_frais": -0.03}
    assert e49.decision(sous, sims, -0.001) == "H86 répliquée sur des indices jamais utilisés (pas démontrée)"
    partie = "H86 en partie répliquée : le timing protège moins que ne le prévoient GARCH et GJR ; un coût n'est pas établi"
    assert e49.decision(sous, sims, 0.0) == e49.decision(sous, sims, 0.02) == partie                                # borne à zéro : pas « entièrement sous zéro »
    d = e49.decision({"moyenne": -0.05, "moyenne_sans_frais": -0.01}, sims, -0.001)                                 # l'IC ne rattrape pas un seuil manqué
    assert d.startswith("H86 non répliquée") and "sans_frais (GARCH)" in d and "portée" not in d
    hauts = {k: x.assign(moyenne_sans_frais=x.moyenne_sans_frais + 0.05) for k, x in sims.items()}                  # nuls très favorables : le seuil sans frais est positif
    d = e49.decision({"moyenne": -0.05, "moyenne_sans_frais": 0.01}, hauts, -0.001)
    assert d.startswith("H86 non répliquée") and d.endswith("pas négatif : moyenne_sans_frais") and "centile" not in d
    assert e49.decision({"moyenne": -0.05, "moyenne_sans_frais": -0.001}, hauts, -0.001).startswith("H86 répliquée")


def test_puissance_aux_extremes():
    sims = nuls_inventes()
    seuils, sim = {x: sims["gjr"][x].quantile(0.05) for x in ("moyenne", "moyenne_sans_frais")}, sims["gjr"].assign(ic_haut=sims["gjr"].moyenne + 0.04)
    assert e49.puissance_regle(sim, seuils, 0.0, 1.0) == pytest.approx((0.05, 0.0225), abs=0.004)                  # « répliquée » : s < −0,04, soit deux écarts-types
    assert e49.puissance_regle(sim, seuils, -1.0, 1.5) == (1.0, 1.0)
    assert e49.puissance_regle(sim, seuils | {"moyenne_sans_frais": -9.0}, -0.05, 1.0) == (0.0, 0.0)               # les deux conditions sont exigées


def test_controles_apres_2007():
    p = monde_simule(("x",), fin="2026-12-16")["x"][0].add(1).cumprod()
    assert e49.controler_apres(p) == ""
    q = p.copy(); q.loc["2015-06-01"] *= 1.4
    assert "sauts annulés : 1" in e49.controler_apres(q)
    assert "séances en 2012" in e49.controler_apres(p[~((p.index.year == 2012) & (p.index.dayofweek == 0))])


def test_repetition_generale_sur_series_simulees(monkeypatch, tmp_path):
    """Lancement complet sans donnée observée, avec un indice retiré après 2007 ; puis arrêt si l'avant-2008 a changé."""
    tous = mondes("2026-12-16")
    prix = {m: tous[m][0].add(1).cumprod() for m in NOUVEAUX} | {"STI": tous["AEX"][0].add(1).cumprod().copy()}
    prix["STI"].loc["2015-06-01"] *= 1.4
    monkeypatch.setattr(e49, "SORTIE", tmp_path)
    monkeypatch.setattr(e49, "N_SIMULATIONS", 4); monkeypatch.setattr(e49, "LOT", 2); monkeypatch.setattr(e49, "PROCESSUS", 2)
    monkeypatch.setattr(e49.sys, "argv", ["e49"])
    monkeypatch.setattr(u, "statut_valide", lambda: True)
    monkeypatch.setattr(u, "telecharger", lambda code, fin: prix[code])
    monkeypatch.setattr(e49, "avant_2008", lambda code: prix[code].loc[:"2007-12-31"])
    monkeypatch.setattr(e49, "retenus", lambda: pd.DataFrame({"debut_retenu": [p.index[0] for p in prix.values()]}, index=list(prix)))
    monkeypatch.setattr(e49, "sept", lambda fin: {m: tous[m] for m in e49.SEPT})
    pd.concat([e49.e46.episodes(*tous[m], m) for m in e49.SEPT]).to_csv(tmp_path / "e46_episodes.csv", index=False)
    e49.main()
    v, t = pd.read_csv(tmp_path / "e49_verdict.csv").iloc[0], pd.read_csv(tmp_path / "e49_nuls.csv").set_index("mesure")
    assert v.decision.startswith("H86") and v.indices.split() == list(NOUVEAUX) and v.retires == "STI (sauts annulés : 1)"
    assert {"moyenne", "moyenne_sans_frais", "moyenne_loin", "effet_total", "total_perte_35+", "moyenne_AEX"} <= set(t.index) and t.garch_p_negatif.between(0, 1).all()
    assert "non répliquée" in v.decision or ("en partie" in v.decision) == (v.ic_haut >= 0)
    assert len(pd.read_csv(tmp_path / "e49_episodes.csv")) == v.episodes == t.observe["episodes"]
    monkeypatch.setattr(e49, "avant_2008", lambda code: prix[code].loc[:"2007-12-31"] * 1.001)
    with pytest.raises(RuntimeError, match="a changé"):
        e49.main()
