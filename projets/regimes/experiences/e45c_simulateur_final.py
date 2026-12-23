"""E45c — Intervalles et puissance de H84 et H86 au test final, avec le simulateur corrigé, puis étude D19 : ajuster les nuls sur la réserve
elle-même ou sur 1990–2007 ? Données SIMULÉES : 0 essai, 0 test, aucune réserve lue.
Règles : docs/protocoles/E45c_simulateur_final.md (celles d'E45, d'E45b et d'E48).

    python -m experiences.e45c_simulateur_final calibrer   # intervalles et puissance
    python -m experiences.e45c_simulateur_final d19        # fausses réserves, nuls réajustés sur chacune (~20 min)
    python -m experiences.e45c_simulateur_final avenant    # P38 : un seul tirage de 4 000 histoires pour H86 (US)
    python -m experiences.e45c_simulateur_final h49        # intervalles de H49 sur les deux fenêtres américaines
    python -m experiences.e45c_simulateur_final cac        # CAC 40 daté depuis 1990, creux après 2007
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from experiences import e45_intervalle_final as e45
from experiences import e45b_intervalle_h86 as e45b
from experiences import e46_timing_vitesse as e46
from experiences import e48_timing_moyen as e48
from experiences import simulateur_final as final
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e30_vitesse_secteurs import rhos_avec_lien

GRAINE, GRAINE_D19, N, LOT, PROCESSUS = 20270801, 20270901, 1000, 50, 6
MONDES, CONTROLE = ("GARCH corrigé", "GJR corrigé"), "GJR agité corrigé"
FENETRES = {f: parts for f, (parts, _) in e45b.FENETRES.items()}
US = "US 1885–1984"
LIENS = (0.50, 0.35, 0.27)                             # 0,27 : la moitié d'E46
GRAINE_AVENANT, N_AVENANT, GRAINE_H49, GRAINE_CAC = 20271001, 4000, 20271101, 20271301
CAC, SEANCES_CAC = "CAC 2008–2026", pd.DatetimeIndex(pd.Timestamp("1990-03-02") + pd.to_timedelta(np.linspace(0, 13438, 9346).astype(int), unit="D"))   # structure publiée
N_RESERVES, N_NULS = 200, 200                          # D19 : fausses réserves par monde, histoires par nul


def paralleliser(taches: list[tuple], etiquette: str) -> list:
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:
        f = [ex.submit(g, *a) for g, *a in taches]
        for i, x in enumerate(as_completed(f), 1):
            x.result()                                 # une erreur arrête tout de suite
            if i % 10 == 0 or i == len(f):
                print(f"  {etiquette} : {i}/{len(f)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(f) - i):.0f} s)", flush=True)
        return [x.result() for x in f]


# ---------- Mesures par histoire ----------

def resumer(ep: pd.DataFrame, rng) -> pd.DataFrame:
    """Une ligne par histoire d'au moins 3 épisodes : moyennes et bornes brutes, au format d'e45.intervalle."""
    return pd.DataFrame([{**e45b.ligne(g.effet_timing, "", "", rng), "moyenne": g.effet_timing.mean(), "moyenne_sans_frais": g.effet_sans_frais.mean()}
                         for _, g in ep.groupby("histoire") if len(g) >= e45b.MIN_EPISODES])


def passe(d: pd.DataFrame, seuil, seuil_sans_frais, effet: float | None, dispersion: float = 1.0, haut=None) -> dict:
    """Parts des histoires : moyenne sous le seuil (règle d'E48 pour la puissance) ; règle d'E49 ; règle d'E49 et intervalle sous zéro.
    `effet` : moyenne voulue des histoires ; None : histoires telles quelles (fausses alertes). Les seuils peuvent varier d'une histoire à l'autre."""
    c = d.moyenne.mean()
    t = (lambda x: x) if effet is None else (lambda x: effet + dispersion * (x - x.mean()) + (x.mean() - c))
    x, y = t(d.moyenne), t(d.moyenne_sans_frais)
    h = haut if effet is None else effet + dispersion * (haut - c)
    regle = (x < np.minimum(seuil, 0)) & (y < np.minimum(seuil_sans_frais, 0))
    return {"moyenne_seule": float((x < seuil).mean()), "regle": float(regle.mean()), "regle_et_intervalle": float((regle & (h < 0)).mean())}


# ---------- Intervalles et puissance ----------

def puissance_h86(d: dict[str, pd.DataFrame], choix: pd.DataFrame, fenetres: dict = FENETRES) -> pd.DataFrame:
    lignes = []
    for f, parts in fenetres.items():
        c = choix[choix.fenetre == f].iloc[0]
        s = {m: resumer(x[x.fenetre.isin(parts)], np.random.default_rng((GRAINE, 9, k))) for k, (m, x) in enumerate(d.items())}
        seuil, sf = (min(x[v].quantile(e48.NIVEAU) for x in s.values()) for v in ("moyenne", "moyenne_sans_frais"))
        for m, x in s.items():
            haut = e45.intervalle(x, c.famille, c.facteur)[1]
            for e in e48.EFFETS:
                for k in e48.DISPERSIONS:
                    lignes.append({"hypothese": "H86", "fenetre": f, "monde": m, "histoires": len(x), "episodes_median": x.n.median(), "nul_moyenne": x.moyenne.mean(), "nul_ecart_type": x.moyenne.std(),
                                   "seuil": seuil, "seuil_sans_frais": sf, "effet": e, "dispersion": k, **passe(x, seuil, sf, e, k, haut)})
    return pd.DataFrame(lignes)


def puissance_h84(d: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Corrélation au-dessus du plus haut des deux 95es centiles, quand un lien est ajouté aux épisodes simulés (E30)."""
    us = {m: x[x.fenetre.isin(FENETRES[US])].reset_index(drop=True) for m, x in d.items()}
    rho = {m: np.array([g.vitesse.corr(g.effet_timing, method="spearman") for _, g in x.groupby("histoire") if len(g) >= 3]) for m, x in us.items()}
    seuil, lignes = max(np.quantile(x, 0.95) for x in rho.values()), []
    for m, x in us.items():
        for lien in LIENS:
            r = rhos_avec_lien(x, lien)
            lignes += [{"hypothese": "H84", "fenetre": US, "monde": m, "histoires": len(r), "nul_moyenne": rho[m].mean(), "nul_ecart_type": rho[m].std(), "seuil": seuil, "effet": lien,
                        "dispersion": k, "moyenne_seule": float((r.mean() + k * (r - r.mean()) > seuil).mean())} for k in e48.DISPERSIONS]
    return pd.DataFrame(lignes)


def histoires(mondes: tuple, n: int, graine: int) -> dict[str, pd.DataFrame]:
    t = [(e48.lot_reserve, m, LOT, (graine, 5, k, i)) for k, m in enumerate(mondes) for i in range(n // LOT)]
    r = paralleliser(t, "histoires")
    return {m: pd.concat([x for x, (_, w, *_) in zip(r, t) if w == m], ignore_index=True) for m in mondes}


def calibrer() -> None:
    couv, choix = e45b.calibrer((*MONDES, "bootstrap"), CONTROLE, GRAINE)
    lots = [(e45.lot_rho, m, LOT, (GRAINE, 7, k, i)) for k, m in enumerate((*MONDES, "bootstrap", "relation forte")) for i in range(N // LOT)]
    rho = e45.couvertures(pd.DataFrame([l for x in paralleliser(lots, "H84") for l in x]), e45.CORRELATION)
    choix = pd.concat([choix, e45.choix_par_mesure(rho)], ignore_index=True)
    d = histoires(MONDES, N, GRAINE)
    p = pd.concat([puissance_h86(d, choix), puissance_h84(d)], ignore_index=True)
    pd.concat([couv, rho.assign(role="choix")]).to_csv(SORTIE / "e45c_couverture.csv", index=False)
    choix.to_csv(SORTIE / "e45c_choix.csv", index=False)
    p.to_csv(SORTIE / "e45c_puissance.csv", index=False)
    print(choix.round(3).to_string(index=False)); print(p.round(3).to_string(index=False))


# ---------- Avenant P38, et H49 ----------

def retenir(choix: pd.Series) -> dict:
    """Règle de l'avenant : l'intervalle choisi s'il passe son contrôle, sinon Student ×1, sans autre tirage."""
    return {**choix, "avenant": "tirage de 4 000"} if choix["statut"] == "retenu" else {**choix, "famille": "student", "facteur": 1.0, "statut": "retenu", "avenant": "échec du contrôle : Student ×1",
                                                                                      "nom": "intervalle de Student ×1 (repli écrit d'avance)"}


def avenant() -> None:
    couv, choix = e45b.calibrer((*MONDES, "bootstrap"), CONTROLE, GRAINE_AVENANT, N_AVENANT)
    v = retenir(choix[choix.fenetre == US].iloc[0])
    couv[couv.fenetre == US].to_csv(SORTIE / "e45c_avenant_couverture.csv", index=False)
    pd.DataFrame([v]).to_csv(SORTIE / "e45c_avenant_choix.csv", index=False)
    p = puissance_h86(histoires(MONDES, N, GRAINE), pd.concat([pd.DataFrame([v]), pd.read_csv(SORTIE / "e45c_choix.csv").query("fenetre != @US")]))
    p.to_csv(SORTIE / "e45c_avenant_puissance.csv", index=False)
    print(pd.DataFrame([v]).T.to_string()); print(p[p.fenetre == US].round(3).to_string(index=False))


def h49() -> None:
    t = [(e45.lot_chemin, m, f, e45.LOT, (GRAINE_H49, j, k, i), ("H49",)) for j, f in enumerate(FENETRES[US]) for k, m in enumerate((*MONDES, "bootstrap")) for i in range(N // e45.LOT)]
    couv = e45.couvertures(pd.DataFrame([l for x in paralleliser(t, "H49") for l in x]), e45.CHEMIN)
    choix = e45.choix_par_mesure(couv)
    couv.to_csv(SORTIE / "e45c_h49_couverture.csv", index=False); choix.to_csv(SORTIE / "e45c_h49_choix.csv", index=False)
    print(choix.round(3).to_string(index=False))


def lot_cac(monde: str, n: int, graine: tuple) -> pd.DataFrame:
    """CAC 40 simulé depuis 1990 (modèles du DAX), daté en entier ; seuls les creux après 2007 sont gardés (E30, FAI-47)."""
    r, cible = e45.simuler(monde, "DAX", len(SEANCES_CAC), n, np.random.default_rng(graine))
    out = []
    for k in range(n):
        s = (pd.Series(r[k], index=SEANCES_CAC), cible)
        ep = e48.completer(e46.episodes(*s, CAC), {CAC: s})
        out.append(ep[ep.creux > FIN_TRAIN][["effet_timing", "effet_sans_frais", "vitesse"]].assign(fenetre=CAC, histoire=f"{graine}-{k}") if len(ep) else pd.DataFrame())
    return pd.concat(out, ignore_index=True)


def cac() -> None:
    mondes = (*MONDES, "bootstrap", CONTROLE)
    t = [(lot_cac, m, LOT, (GRAINE_CAC, k, i)) for k, m in enumerate(mondes) for i in range(N // LOT)]
    r = paralleliser(t, "CAC")
    d = {m: pd.concat([x for x, (_, w, *_) in zip(r, t) if w == m], ignore_index=True) for m in mondes}
    n = {m: x.groupby("histoire").size() for m, x in d.items()}
    print("épisodes (médiane ; histoires avec au moins 1, au moins 3) :", {m: (x.median(), len(x), int((x >= e45b.MIN_EPISODES).sum())) for m, x in n.items()})
    rng, effets = np.random.default_rng((GRAINE_CAC, 8)), pd.read_csv(SORTIE / "e48_episodes.csv").effet_timing.to_numpy()
    lignes = [e45b.ligne(g, m, CAC, rng) for m, x in d.items() for _, g in x.groupby("histoire").effet_timing if len(g) >= e45b.MIN_EPISODES]
    lignes += [e45b.ligne(rng.choice(effets, int(n[MONDES[1]].median())), e45b.OBSERVES, CAC, rng) for _ in range(N)]
    couv = e45.couvertures(pd.DataFrame(lignes), e45b.FAMILLES).assign(part_sans_intervalle=lambda x: 1 - x.histoires / N)
    choix = e45.choix_par_mesure(couv[couv.monde != CONTROLE])
    p = puissance_h86({m: d[m] for m in MONDES}, choix, {CAC: [CAC]})
    couv.to_csv(SORTIE / "e45c_cac_couverture.csv", index=False); choix.to_csv(SORTIE / "e45c_cac_choix.csv", index=False); p.to_csv(SORTIE / "e45c_cac_puissance.csv", index=False)
    print(choix.round(3).to_string(index=False)); print(p.round(3).to_string(index=False)); print(couv.merge(choix[["famille", "facteur"]])[["monde", "histoires", "couverture_choix", "couverture_controle", "largeur", "exclut_zero"]].round(3).to_string(index=False))


# ---------- D19 : nuls ajustés sur la réserve, ou sur 1990–2007 ----------

def episodes_de(r: np.ndarray, jours: pd.DatetimeIndex, cible: float, k: int) -> pd.DataFrame:
    s = (pd.Series(r, index=jours), cible)
    ep = e48.completer(e46.episodes(*s, "US"), {"US": s})
    return ep[["effet_timing", "effet_sans_frais"]].assign(histoire=k) if len(ep) else pd.DataFrame()


def fausse_reserve(monde: str, graine: tuple) -> dict:
    """Une fausse réserve : son effet moyen, son intervalle, et les seuils de nuls réajustés sur chacune de ses deux fenêtres."""
    rng, vrai, nuls = np.random.default_rng(graine), [], {False: [], True: []}
    for nom in FENETRES[US]:
        marche, debut, fin, T = e48.RESERVES[nom]
        a, b = pd.Timestamp(debut), pd.Timestamp(fin)
        jours = a + pd.to_timedelta(np.linspace(0, (b - a).days, T).astype(int), unit="D")
        x, cible = e45.simuler(monde, marche, T, 1, rng)
        vrai.append(episodes_de(x[0], jours, cible, 0))
        for gjr in nuls:
            nuls[gjr] += [episodes_de(y, jours, cible, k) for k, y in enumerate(final.simuler(final.ajuster(x[0], gjr), T, N_NULS, rng))]
    s = resumer(pd.concat(vrai), rng)
    if s.empty:
        return {}
    m = [pd.concat(v).groupby("histoire")[["effet_timing", "effet_sans_frais"]].mean().quantile(e48.NIVEAU) for v in nuls.values()]
    return {**s.iloc[0].to_dict(), "monde": monde, "seuil": min(x.effet_timing for x in m), "seuil_sans_frais": min(x.effet_sans_frais for x in m)}


def d19() -> None:
    p, c = pd.read_csv(SORTIE / "e45c_puissance.csv"), pd.read_csv(SORTIE / "e45c_choix.csv")
    p, c = p[(p.hypothese == "H86") & (p.fenetre == US)].iloc[0], c[(c.hypothese == "H86") & (c.fenetre == US)].iloc[0]
    t = [(fausse_reserve, m, (GRAINE_D19, k, i)) for k, m in enumerate((MONDES[1], CONTROLE)) for i in range(N_RESERVES)]
    d = pd.DataFrame([x for x in paralleliser(t, "fausses réserves") if x])
    lignes = []
    for m, x in d.groupby("monde", sort=False):
        haut = e45.intervalle(x, c.famille, c.facteur)[1]
        for option, seuil, sf in (("réserve", x.seuil, x.seuil_sans_frais), ("1990–2007", p.seuil, p.seuil_sans_frais)):
            for e, k in [(None, 1.0)] + [(e, k) for e in e48.EFFETS for k in e48.DISPERSIONS]:
                lignes.append({"monde": m, "nuls_ajustes_sur": option, "fausses_reserves": len(x), "episodes_median": x.n.median(), "moyenne_sans_effet": x.moyenne.mean(), "ecart_type": x.moyenne.std(),
                               "seuil_moyen": np.mean(seuil), "effet": "aucun ajouté" if e is None else e, "dispersion": k, **passe(x, seuil, sf, e, k, haut)})
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e45c_d19.csv", index=False)
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    {"calibrer": calibrer, "d19": d19, "avenant": avenant, "h49": h49, "cac": cac}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
