"""Tests d'E48 (effet moyen du timing), sur données simulées : mesures, test du test, réconciliation, décision, verrou."""
import numpy as np
import pandas as pd
import pytest

import experiences.e48_timing_moyen as e48
from experiences import e30_vitesse_secteurs as ev
from experiences import e46_timing_vitesse as e46
from experiences.e00_anticipation import COUT
from experiences.e21_choc_protection import simuler

PAR = {"mu": 0.0002, "omega": 2e-6, "alpha": 0.08, "beta": 0.90, "gamma": 0.0}


def monde_simule(noms, graine=5, fin="2007-12-31"):
    j, rng = pd.bdate_range("1990-01-02", fin), np.random.default_rng(graine)
    return {m: (pd.Series(simuler(PAR, len(j), 1, rng, rng.standard_normal((1, len(j))))[0], index=j), 0.12) for m in noms}


def episodes(monde):
    return e48.completer(pd.concat([e46.episodes(r, c, m) for m, (r, c) in monde.items()], ignore_index=True), monde)


def test_sans_frais_et_effet_entre_recalcules_a_la_main():
    monde = monde_simule(("a", "b"))
    ep = episodes(monde)
    assert len(ep) >= 3
    for e in ep.itertuples():
        r, cible = monde[e.marche]
        pos = (cible / np.sqrt(r.pow(2).ewm(span=20).mean() * 252)).clip(upper=1).shift(2).fillna(0)
        f = (r.index > e.pic) & (r.index <= e.creux)
        s = lambda w: 1 - ((1 + e.perte_bh) ** w - 1) / e.perte_bh
        reel = 1 - (np.prod(1 + pos[f] * r[f]) - 1) / e.perte_bh
        assert e.effet_sans_frais == pytest.approx(reel - s(pos[f].mean()))
        assert e.effet_entre == pytest.approx(s(pos[f].mean()) - s(pos.iloc[2:].mean()))
        assert e.effet_timing + e.effet_entre == pytest.approx(e.part_evitee - s(pos.iloc[2:].mean()))
        frais = (pos.diff().abs() * COUT)[f].sum()                     # au premier ordre, l'écart entre les deux effets
        assert 0 < e.effet_sans_frais - e.effet_timing < 1.5 * frais / abs(e.perte_bh)


def marche_a_rebonds(rebonds: bool, graine: int):
    """Baisses datées où chaque choc de −5 % est suivi de six hausses de 0,8 % (volatilité encore haute), ou des mêmes jours
    dans un ordre tiré au hasard. Seul l'ordre des jours change."""
    rng, blocs = np.random.default_rng(graine), []
    for _ in range(6):
        blocs.append(rng.normal(0.0008, 0.006, 500))
        baisse = []
        for _ in range(8):
            b = np.concatenate([rng.normal(-0.0002, 0.005, 24), [-0.05], np.full(6, 0.008)])
            baisse.append(b if rebonds else rng.permutation(b))
        blocs.append(np.concatenate(baisse))
    x = np.concatenate(blocs)
    return pd.Series(x, index=pd.bdate_range("1990-01-02", periods=len(x)))


def test_du_test_rebonds_apres_choc_donnent_un_effet_negatif():
    for g in range(3):
        a, b = (e48.mesures(episodes({"m": (marche_a_rebonds(x, g), 0.12)})) for x in (True, False))
        assert a["episodes"] >= 3 and b["episodes"] >= 3
        assert a["moyenne_sans_frais"] < -0.05 and a["moyenne_sans_frais"] < b["moyenne_sans_frais"] - 0.05


def test_placebo_interne_recalcule_a_la_main():
    pos, r = np.array([1.0, 0.5, 0.2]), np.array([-0.10, 0.05, -0.08])
    perte = np.prod(1 + r) - 1
    s = lambda p: 1 - (np.prod(1 + np.array(p) * r) - 1) / perte
    np.testing.assert_allclose(sorted(e48.effets_decales(pos, r, 0.4, perte)), sorted(s(p) - 0.4 for p in ([1, 0.5, 0.2], [0.5, 0.2, 1], [0.2, 1, 0.5])))
    assert e48.effets_decales(pos, r, 0.4, perte)[0] == pytest.approx(s(pos) - 0.4)          # le premier : sans décalage
    monde = monde_simule(("a", "b"))
    ep = episodes(monde)
    x = e48.placebo_interne(ep, monde, 2000)
    assert x["observe"] == pytest.approx(ep.effet_sans_frais.mean()) and x["episodes"] == len(ep)
    exact = np.mean([e48.effets_decales(p, q, e.s_exposition, e.perte_bh)[1:].mean() for e, _, p, q in e48.fenetres(ep, monde)])
    assert x["placebo_moyenne"] == pytest.approx(exact, abs=0.005)                           # tirages uniformes, sans le vrai calendrier


def test_placebo_interne_sans_effet_si_l_exposition_ne_bouge_pas():
    monde = {m: (r, 100.0) for m, (r, _) in monde_simule(("a", "b")).items()}                # cible énorme : exposition 1 partout
    assert e48.placebo_interne(episodes(monde), monde, 500)["p_negatif"] == 1.0


def p_interne(serie: pd.Series) -> float:
    monde = {"m": (serie, 0.12)}
    ep = episodes(monde)
    return e48.placebo_interne(ep, monde, 1000)["p_negatif"] if len(ep) else np.nan


def test_du_test_le_placebo_interne_voit_les_rebonds_apres_choc():
    assert max(p_interne(marche_a_rebonds(True, g)) for g in range(3)) < 0.05


def test_limite_connue_du_placebo_interne_sauts_sans_volatilite_groupee():
    """Limite écrite au protocole : avec des chocs rares et indépendants, sans rebond ni volatilité groupée, le placebo crie au
    loup bien plus de 5 % du temps. Un choc ne tombe jamais dans son propre sillage ; décalé, il peut y tomber."""
    def tire(g):                                                        # 200 graines : 54 sur 197 (27 %)
        s, rng = marche_a_rebonds(True, g), np.random.default_rng(g + 1000)
        x = s.to_numpy().copy()
        for i in range(6):                                              # chaque baisse (248 jours) : jours retirés au hasard, avec remise
            a = i * 748 + 500
            x[a:a + 248] = rng.choice(x[a:a + 248], 248)
        return pd.Series(x, index=s.index)
    p = pd.Series([p_interne(tire(g)) for g in range(200)]).dropna()
    print("sauts isolés :", (p < 0.05).sum(), "sur", len(p))
    assert (p < 0.05).mean() > 0.15


@pytest.mark.parametrize("gamma", (0.0, 0.10), ids=("GARCH", "GJR"))
def test_placebo_interne_fausses_alertes(gamma):
    """Marchés indépendants : au plus 5 % de p sous 5 % (tolérance : trois écarts-types d'échantillonnage)."""
    par, n, j = PAR | {"gamma": gamma, "alpha": 0.08 - gamma / 2}, 200, pd.bdate_range("1990-01-02", "2007-12-31")
    rng = np.random.default_rng(11)
    r = [simuler(par, len(j), n, rng, rng.standard_normal((n, len(j)))) for _ in range(3)]
    p = []
    for k in range(n):
        monde = {str(m): (pd.Series(x[k], index=j), 0.12) for m, x in enumerate(r)}
        ep = episodes(monde)
        p += [e48.placebo_interne(ep, monde, 1000, k)["p_negatif"]] if len(ep) else []
    assert len(p) > 150 and np.mean(np.array(p) < 0.05) <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / len(p))


def test_mesures_a_la_main():
    ep = pd.DataFrame({"effet_timing": [-0.4, -0.1, 0.1, 0.2], "effet_sans_frais": [-0.3, 0.0, 0.1, 0.2], "effet_entre": 0.05,
                       "perte": [0.10, 0.15, 0.19, 0.30], "marche": ["a", "a", "b", "b"]})
    m = e48.mesures(ep, ("a", "b", "c"))
    assert m["moyenne"] == pytest.approx(-0.05) and m["mediane"] == pytest.approx(0.0) and m["moyenne_sans_frais"] == pytest.approx(0.0)
    assert m["moyenne_perte_15%"] == pytest.approx(0.2 / 3) and m["moyenne_perte_20%"] == pytest.approx(0.2)
    assert m["moyenne_sans_le_plus_couteux"] == pytest.approx(0.2 / 3)
    assert m["moyenne_a"] == pytest.approx(-0.25) and np.isnan(m["moyenne_c"]) and m["effet_total"] == pytest.approx(0.0)


def test_p_negatif_et_decision():
    s = pd.Series(np.arange(100) / 100)
    assert e48.p_negatif(-1, s) == pytest.approx(1 / 101) and e48.p_negatif(0.0, s) == pytest.approx(2 / 101) and e48.p_negatif(9, s) == 1
    sims = {k: pd.DataFrame({"moyenne": s - 0.5 + d, "moyenne_sans_frais": s - 0.5 + d}) for k, d in (("garch", 0.0), ("gjr", -0.1))}
    assert "portée" in e48.decision({"moyenne": -0.6, "moyenne_sans_frais": -0.6}, sims)
    assert "abandonnée" in e48.decision({"moyenne": -0.5, "moyenne_sans_frais": -0.6}, sims)            # un seul nul passé
    d = e48.decision({"moyenne": -0.6, "moyenne_sans_frais": -0.5}, sims)                              # échec sans frais
    assert "abandonnée" in d and "sans_frais (GJR)" in d and "GARCH" not in d
    assert "abandonnée" in e48.decision({"moyenne": np.nan, "moyenne_sans_frais": -0.6}, sims)


def test_reconciliation_additive_et_nulle_si_l_exposition_ne_bouge_pas_dans_l_episode():
    j, rng = pd.bdate_range("2008-01-01", periods=600), np.random.default_rng(0)
    R = rng.normal(0, 0.01, (600, 2))
    P = np.column_stack([np.where(np.arange(600) < 300, 1.0, 0.4), rng.uniform(0.3, 1.0, 600)])
    ep = pd.DataFrame({"marche": ["a", "b"], "pic": [j[299], j[99]], "creux": [j[499], j[399]]})
    t = e48.reconciliation(P, R, j, ep, ("a", "b"))
    np.testing.assert_allclose(t.interieur + t.niveau_et_dehors, t.total)
    assert t.interieur[0] == pytest.approx(0) and abs(t.interieur[1]) > 1e-4


def test_puissance_aux_extremes():
    x = np.random.default_rng(0).normal(0, 0.03, 20000)
    seuil = np.quantile(x, 0.05)
    assert e48.puissance_cellule(x, seuil, x.mean(), 1.0) == pytest.approx(0.05, abs=0.002)
    assert e48.puissance_cellule(x, seuil, -1.0, 1.5) == 1.0
    assert e48.puissance_cellule(x, seuil, seuil, 1.5) == pytest.approx(0.5, abs=0.01)


def test_verrou():
    assert e48.protocole_valide("- **Statut : validé par Victor le 01/01/2027.**")
    for t in ("**Statut : en attente de la validation de Victor.**", "Statut : validé par Victor", "**Statut : validé par Victor le (date).**"):
        assert not e48.protocole_valide(t)


def test_repetition_generale_sur_series_simulees(monkeypatch, tmp_path):
    """Lancement complet sans donnée observée : garde-fous alimentés par un premier passage, puis arrêt si un chiffre publié diffère."""
    indices, secteurs = monde_simule(e48.e36.MARCHES, 1), monde_simule(("SPX", "s1", "s2", "s3"), 2)
    j, rng = pd.bdate_range("2008-01-01", periods=700), np.random.default_rng(3)
    P, R = rng.uniform(0.3, 1, (700, 7)), rng.normal(0, 0.01, (700, 7))
    monkeypatch.setattr(e48, "SORTIE", tmp_path)
    monkeypatch.setattr(e48, "N_SIMULATIONS", 4)
    monkeypatch.setattr(ev, "PROCESSUS", 2)
    monkeypatch.setattr(e48, "protocole_valide", lambda t: True)
    monkeypatch.setattr(e48.sys, "argv", ["e48"])
    monkeypatch.setattr(e48.e21, "donnees", lambda fin: indices)
    monkeypatch.setattr(ev, "series", lambda fin: secteurs if fin == e48.FIN_TRAIN else pytest.fail("secteurs demandés après 2007"))
    monkeypatch.setattr(e48.e36, "panneau", lambda a, b: (P, R, j))
    s1, s2 = e48.nuls(indices, 4, False)["indices"], e48.nuls(secteurs, 4, True)["secteurs, propres"]
    o1, o2 = e48.ensembles(indices, False)["indices"], e48.ensembles(secteurs, True)["secteurs, propres"]
    ligne = lambda o, s: {"observe": o["moyenne"], **{f"{k}_moyenne": s[k].moyenne.mean() for k in s}}
    pd.DataFrame([{"analyse": "principal : 7 marchés", "mesure": "moyenne_effet_timing", **ligne(o1, s1)}]).to_csv(tmp_path / "e46_nuls.csv", index=False)
    pd.DataFrame([{"mesure": "effet_moyen_propres", **ligne(o2, s2)}]).to_csv(tmp_path / "e30_a_nuls.csv", index=False)
    pub36 = pd.DataFrame({"marche": e48.e36.MARCHES, "cdar_vrai": e48.e36.cdar_par_marche(e48.e36.nets(P, R)), "ecart_median_placebo": 0.05})
    pub36.to_csv(tmp_path / "e36_par_marche.csv", index=False)
    e48.main()
    assert pd.read_csv(tmp_path / "e48_verdict.csv").decision[0].startswith("H86")
    interne = pd.read_csv(tmp_path / "e48_placebo_interne.csv")
    assert set(interne.analyse) == {"indices", "secteurs, tous", "secteurs, propres"} and interne.p_negatif.between(0, 1).all()
    t = pd.read_csv(tmp_path / "e48_nuls.csv")
    assert set(t.analyse) == {"indices", "secteurs, tous", "secteurs, propres"} and t.garch_p_negatif.between(0, 1).all()
    pub36.assign(cdar_vrai=pub36.cdar_vrai + 1e-6).to_csv(tmp_path / "e36_par_marche.csv", index=False)
    with pytest.raises(RuntimeError, match="Garde-fou"):
        e48.main()
