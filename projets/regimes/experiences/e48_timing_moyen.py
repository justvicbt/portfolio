"""E48 (génératif) — Pendant les baisses datées d'au moins 10 %, l'effet moyen du timing du ciblage est-il négatif, sous le
5e centile de nuls GARCH et GJR, et le reste-t-il sans frais ? (H86, née après coup d'E46 et d'E30). 0 essai.
Protocole : docs/protocoles/E48_timing_moyen.md (lancement refusé sans la ligne de statut validée par Victor).

Effet du timing (E46) = part évitée réelle − part évitée à exposition constante, à la moyenne tenue pendant l'épisode.
Effet entre = part évitée à cette exposition − part évitée à l'exposition moyenne de toute la période.
Leur somme = part évitée réelle − part évitée à l'exposition moyenne de toute la période (réconciliation avec E36).
Épisodes et nuls d'E46 (mêmes graines), et secteurs 1990–2007 d'E30 à part ; l'après-2007 des secteurs reste verrouillé.
Placebo interne (secondaire, sans effet sur la décision) : positions décalées en cercle dans chaque épisode, sans frais.

    python -m experiences.e48_timing_moyen puissance         # mondes simulés aux longueurs des réserves, aucune réserve lue
    python -m experiences.e48_timing_moyen fausses_alertes   # placebo interne sur mondes GARCH et GJR, aucun épisode observé lu
    python -m experiences.e48_timing_moyen                   # lancement (après validation)
"""
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences import e30_vitesse_secteurs as ev
from experiences import e36_placebo_conjoint as e36
from experiences import e40_decomposition as e40
from experiences import e45_intervalle_final as e45
from experiences import e46_timing_vitesse as e46
from experiences.e00_anticipation import DEBUT_TEST, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL
from experiences.e09_replication import FIN_E09

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E48_timing_moyen.md"
N_SIMULATIONS, GRAINE_PUISSANCE, NIVEAU, TOL = 5000, 20270301, 0.05, 1e-9
N_PLACEBO, GRAINE_PLACEBO, GRAINE_ALERTES = 5000, 20270315, 20270401
SEUILS_PERTE = (0.15, 0.20)
EFFETS, DISPERSIONS = (-0.10, -0.075, -0.05), (1.0, 1.5)
RESERVES = {"US 1926–1984": ("SPX", "1926-07-01", "1984-12-31", e45.JOURS_1926_1984),
            "US 1885–1925": ("SPX", "1885-02-17", "1925-12-31", e45.JOURS_1885_1925),
            "CAC 2008–2026": ("DAX", "2008-01-01", "2026-12-16", e45.JOURS_CAC)}      # modèles d'entraînement d'E45


def protocole_valide(texte: str) -> bool:
    return bool(re.search(r"\*\*Statut : validé par Victor le \d\d/\d\d/\d{4}\.\*\*", texte))


# ---------- Épisodes et mesures ----------

def fenetres(ep: pd.DataFrame, monde: dict[str, tuple[pd.Series, float]]):
    """(épisode, exposition moyenne de toute la période, positions et rendements des jours de l'épisode)."""
    for m, g in ep.groupby("marche"):
        ret, cible = monde[m]
        vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
        pos, r = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0).to_numpy(), ret.to_numpy()
        for e in g.itertuples():
            a, b = ret.index.searchsorted([e.pic, e.creux], side="right")      # jours > pic et ≤ creux, comme E21
            yield e, float(pos[2:].mean()), pos[a:b], r[a:b]


def completer(ep: pd.DataFrame, monde: dict[str, tuple[pd.Series, float]]) -> pd.DataFrame:
    """Ajoute à chaque épisode l'effet du timing sans frais et l'effet « entre »."""
    if ep.empty:
        return ep.assign(effet_timing=0.0, effet_sans_frais=0.0, effet_entre=0.0, perte=0.0)
    out = pd.DataFrame(index=ep.index, columns=["effet_sans_frais", "effet_entre"], dtype=float)
    for e, moyenne, pos, r in fenetres(ep, monde):
        sans_frais = 1 - (np.prod(1 + pos * r) - 1) / e.perte_bh
        out.loc[e.Index] = sans_frais - e.s_exposition, e.s_exposition - e40.part_exposition(moyenne, e.perte_bh)
    return ep.join(out)


def mesures(ep: pd.DataFrame, marches: tuple = ()) -> dict:
    x = ep.effet_timing
    return {"moyenne": x.mean(), "moyenne_sans_frais": ep.effet_sans_frais.mean(), "mediane": x.median(),
            "mediane_sans_frais": ep.effet_sans_frais.median(), **{f"moyenne_perte_{s:.0%}": x[ep.perte >= s].mean() for s in SEUILS_PERTE},
            "moyenne_sans_le_plus_couteux": (x.sum() - x.min()) / (len(x) - 1) if len(x) > 1 else np.nan,
            "effet_entre": ep.effet_entre.mean(), "effet_total": (x + ep.effet_entre).mean(), "episodes": len(ep),
            **{f"moyenne_{m}": x[ep.marche == m].mean() for m in marches}}


def groupes(monde: dict, secteurs: bool) -> dict[str, pd.DataFrame]:
    """{analyse: épisodes} d'un monde, observé ou simulé."""
    if secteurs:
        ep = completer(ev.episodes(monde, "A"), monde)
        return {"secteurs, tous": ep, "secteurs, propres": ep[ep.propres] if len(ep) else ep}
    return {"indices": completer(pd.concat([e46.episodes(r, c, m) for m, (r, c) in monde.items()], ignore_index=True), monde)}


def ensembles(monde: dict, secteurs: bool) -> dict[str, dict]:
    """{analyse: mesures} d'un monde, observé ou simulé."""
    return {a: mesures(ep, () if secteurs else tuple(monde)) for a, ep in groupes(monde, secteurs).items()}


def lot(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex | None, secteurs: bool) -> list[dict]:
    sims = e21.mondes(series, gjr, n, graine, index)
    return [ensembles({m: (pd.Series(x[k], index=i), c) for m, (x, i, c) in sims.items()}, secteurs) for k in range(n)]


def nuls(series: dict, n: int, secteurs: bool) -> dict[str, dict[str, pd.DataFrame]]:
    """{analyse: {nul: mesures par histoire}} ; lots, graines et calendriers d'E46 (indices) ou d'E30 (secteurs)."""
    lots = [(ev.GRAINES["A"] + 2 * i, min(ev.LOT, n - ev.LOT * i)) for i in range(-(-n // ev.LOT))] if secteurs else e46.lots(n)
    index = next(r for m, (r, _) in series.items() if m != ev.SPX).index if secteurs else None
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=ev.PROCESSUS if secteurs else 4) as ex:
        f = {k: [ex.submit(lot, series, gjr, m, g, index, secteurs) for g, m in lots] for k, gjr in (("garch", False), ("gjr", True))}
        tous = [x for v in f.values() for x in v]
        for i, x in enumerate(as_completed(tous), 1):
            x.result()                                 # une erreur dans un lot arrête tout de suite
            print(f"  nuls {'secteurs' if secteurs else 'indices'} : lot {i}/{len(tous)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(tous) - i):.0f} s)", flush=True)
        plat = {k: [h for x in v for h in x.result()] for k, v in f.items()}
    return {a: {k: pd.DataFrame([h[a] for h in v]) for k, v in plat.items()} for a in next(iter(plat.values()))[0]}


def p_negatif(obs: float, sim: pd.Series) -> float:
    s = sim.dropna()
    return float((1 + (s <= obs).sum()) / (len(s) + 1))


def decision(obs: dict, sims: dict[str, pd.DataFrame]) -> str:
    """Moyenne ET moyenne sans frais sous le 5e centile des DEUX nuls (indices d'E46 seulement)."""
    echecs = [f"{x} ({k.upper()})" for x in ("moyenne", "moyenne_sans_frais") for k, s in sims.items() if not obs[x] < s[x].quantile(NIVEAU)]
    return "H86 abandonnée, pas sous le 5e centile : " + ", ".join(echecs) if echecs else "H86 portée au test final (données déjà vues : pas une démonstration)"


# ---------- Placebo interne (secondaire, sans effet sur la décision) ----------

def effets_decales(pos: np.ndarray, r: np.ndarray, s_exposition: float, perte_bh: float) -> np.ndarray:
    """Effet du timing sans frais pour chaque décalage en cercle des positions ; le premier est le vrai calendrier."""
    decalees = np.lib.stride_tricks.sliding_window_view(np.tile(pos, 2), len(pos))[:len(pos)]
    return 1 - (np.prod(1 + decalees * r, axis=1) - 1) / perte_bh - s_exposition


def placebo_interne(ep: pd.DataFrame, monde: dict[str, tuple[pd.Series, float]], n: int = N_PLACEBO, graine: int = GRAINE_PLACEBO) -> dict:
    """Décalage tiré au hasard (1 à durée − 1) dans chaque épisode, séparément ; p = part des moyennes au niveau de l'observé
    ou en dessous. L'exposition moyenne et les rendements de l'épisode ne changent pas."""
    rng, observe, tirages = np.random.default_rng(graine), 0.0, np.zeros(n)
    for e, _, pos, r in fenetres(ep, monde):
        effets = effets_decales(pos, r, e.s_exposition, e.perte_bh)
        observe += effets[0]
        tirages += effets[rng.integers(1, len(effets), size=n)]
    s = pd.Series(tirages / len(ep))
    return {"observe": observe / len(ep), "placebo_moyenne": s.mean(), "placebo_q05": s.quantile(NIVEAU), "p_negatif": p_negatif(observe / len(ep), s), "episodes": len(ep)}


def lot_alertes(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex, secteurs: bool) -> list[dict]:
    """Placebo interne de n histoires simulées (chocs communs aux marchés, comme les nuls)."""
    sims, out = e21.mondes(series, gjr, n, graine, index), []
    for k in range(n):
        monde = {m: (pd.Series(x[k], index=i), c) for m, (x, i, c) in sims.items()}
        out += [{"analyse": a, "monde": "GJR" if gjr else "GARCH", **placebo_interne(ep, monde, graine=graine + k)}
                for a, ep in groupes(monde, secteurs).items() if len(ep)]
    return out


def fausses_alertes(n: int = 1000) -> None:
    """Part des histoires simulées où p < 5 %. Paramètres d'entraînement ; aucun épisode observé n'est lu."""
    s = {False: {m: x for m, x in e21.donnees(FIN_TRAIN).items() if m != e46.DOUBLON}, True: ev.series(FIN_TRAIN)}
    index = {False: pd.bdate_range("1990-01-02", e46.FIN), True: next(r for m, (r, _) in s[True].items() if m != ev.SPX).index}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=ev.PROCESSUS) as ex:
        f = [ex.submit(lot_alertes, s[x], gjr, ev.LOT, GRAINE_ALERTES + 1000 * i, index[x], x) for x in s for gjr in (False, True) for i in range(n // ev.LOT)]
        for i, x in enumerate(as_completed(f), 1):
            x.result()
            print(f"  fausses alertes : lot {i}/{len(f)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(f) - i):.0f} s)", flush=True)
        d = pd.DataFrame([h for x in f for h in x.result()])
    t = d.groupby(["analyse", "monde"]).agg(histoires=("p_negatif", "size"), episodes_median=("episodes", "median"), observe_moyenne=("observe", "mean"),
                                            placebo_moyenne=("placebo_moyenne", "mean"), fausses_alertes=("p_negatif", lambda p: (p < NIVEAU).mean())).reset_index()
    t.to_csv(SORTIE / "e48_fausses_alertes.csv", index=False)
    print(t.round(4).to_string(index=False))


# ---------- Réconciliation avec E36 (CDaR, 7 marchés, 2008–2026) ----------

def reconciliation(P: np.ndarray, R: np.ndarray, dates: pd.DatetimeIndex, ep: pd.DataFrame, marches=e36.MARCHES) -> pd.DataFrame:
    """CDaR du ciblage, du ciblage dont l'exposition est figée à sa moyenne dans chaque épisode, et de l'exposition constante.
    Réel − figé = mouvements à l'intérieur des baisses ; figé − constante = niveau pendant les baisses, et tout ce qui se
    passe en dehors. Contrefactuels tirés de dates connues après coup : aucune stratégie nouvelle."""
    fige = P.copy()
    for e in ep.itertuples():
        k = marches.index(e.marche)
        a, b = dates.searchsorted([e.pic, e.creux], side="right")
        if b > a:
            fige[a:b, k] = P[a:b, k].mean()
    constante = np.broadcast_to(P.mean(axis=0), P.shape)
    reel, f, c = (e36.cdar_par_marche(e36.nets(x, R)) for x in (P, fige, constante))
    return pd.DataFrame({"marche": marches, "cdar_reel": reel, "cdar_fige": f, "cdar_constante": c,
                         "interieur": reel - f, "niveau_et_dehors": f - c, "total": reel - c})


# ---------- Puissance au test final (simulé seulement) ----------

def lot_reserve(monde: str, n: int, graine: tuple) -> pd.DataFrame:
    """Effet du timing de chaque épisode simulé, aux longueurs des réserves. Aucune réserve n'est lue."""
    rng, out = np.random.default_rng(graine), []
    for nom, (marche, debut, fin, T) in RESERVES.items():
        a, b = pd.Timestamp(debut), pd.Timestamp(fin)
        jours = a + pd.to_timedelta(np.linspace(0, (b - a).days, T).astype(int), unit="D")
        r, cible = e45.simuler(monde, marche, T, n, rng)
        for k in range(n):
            serie = (pd.Series(r[k], index=jours), cible)
            ep = completer(e46.episodes(*serie, nom), {nom: serie})
            if len(ep):
                out.append(ep[["effet_timing", "effet_sans_frais", "vitesse"]].assign(fenetre=nom, histoire=f"{graine}-{k}"))
    return pd.concat(out, ignore_index=True)


def puissance_cellule(x: np.ndarray, seuil: float, effet: float, dispersion: float) -> float:
    """Part des histoires sous le seuil quand la moyenne des histoires vaut `effet`."""
    return float((effet + dispersion * (x - x.mean()) < seuil).mean())


def puissance(n: int = 1000, lots: int = 20) -> None:
    with ProcessPoolExecutor(max_workers=ev.PROCESSUS) as ex:
        f = {m: [ex.submit(lot_reserve, m, n // lots, (GRAINE_PUISSANCE, i, k)) for i in range(lots)] for k, m in enumerate(("GARCH", "GJR"))}
        d = {m: pd.concat([x.result() for x in v], ignore_index=True) for m, v in f.items()}
    lignes = []
    for nom, fen in {"US 1885–1984": ["US 1926–1984", "US 1885–1925"], **{x: [x] for x in RESERVES}, "les trois réserves": list(RESERVES)}.items():
        g = {m: x[x.fenetre.isin(fen)].groupby("histoire").effet_timing.agg(["mean", "size"]) for m, x in d.items()}
        seuil = min(x["mean"].quantile(NIVEAU) for x in g.values())
        for m, x in g.items():
            for effet in EFFETS:
                for k in DISPERSIONS:
                    lignes.append({"fenetre": nom, "monde": m, "episodes_median": x["size"].median(), "nul_moyenne": x["mean"].mean(), "nul_ecart_type": x["mean"].std(),
                                   "seuil": seuil, "effet": effet, "dispersion": k, "puissance": puissance_cellule(x["mean"].to_numpy(), seuil, effet, k)})
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e48_puissance.csv", index=False)
    print(t.round(4).to_string(index=False))


# ---------- Lancement ----------

def verifier(nom: str, calcule: float, publie: float) -> None:
    if not abs(calcule - publie) <= TOL:
        raise RuntimeError(f"Garde-fou : {nom} recalculé {calcule:.10f}, publié {publie:.10f}. Arrêt, avenant écrit requis.")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        puissance()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "fausses_alertes":
        fausses_alertes()
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E48 non validé : lancement refusé (voir docs/protocoles/E48_timing_moyen.md).")
    pub46 = pd.read_csv(SORTIE / "e46_nuls.csv").query("analyse == 'principal : 7 marchés' and mesure == 'moyenne_effet_timing'").iloc[0]
    pub30 = pd.read_csv(SORTIE / "e30_a_nuls.csv").query("mesure == 'effet_moyen_propres'").iloc[0]
    indices = {m: s for m, s in e21.donnees(e46.FIN).items() if m != e46.DOUBLON}
    secteurs = ev.series(FIN_TRAIN)
    P, R, dates = e36.panneau(DEBUT_TEST, FIN_E09)

    g = {**groupes(indices, False), **groupes(secteurs, True)}
    ep, obs = g["indices"], {a: mesures(d, tuple(indices) if a == "indices" else ()) for a, d in g.items()}
    verifier("effet moyen des indices (E46)", obs["indices"]["moyenne"], pub46.observe)
    verifier("effet moyen des secteurs propres (E30)", obs["secteurs, propres"]["moyenne"], pub30.observe)
    rec = reconciliation(P, R, dates, ep)
    pub36 = pd.read_csv(SORTIE / "e36_par_marche.csv")
    for m, a, b in zip(rec.marche, rec.cdar_reel, pub36.cdar_vrai):
        verifier(f"CDaR du ciblage, {m} (E36)", a, b)

    interne = {a: placebo_interne(d, indices if a == "indices" else secteurs) for a, d in g.items()}
    for a, x in interne.items():
        verifier(f"effet sans frais du placebo interne, {a}", x["observe"], obs[a]["moyenne_sans_frais"])

    sims = {**nuls(indices, N_SIMULATIONS, False), **nuls(secteurs, N_SIMULATIONS, True)}
    for k in ("garch", "gjr"):
        verifier(f"moyenne du nul {k} (E46)", sims["indices"][k].moyenne.mean(), pub46[f"{k}_moyenne"])
        verifier(f"moyenne du nul {k} (E30)", sims["secteurs, propres"][k].moyenne.mean(), pub30[f"{k}_moyenne"])
    lignes = [{"analyse": a, "mesure": x, "observe": v, **{f"{k}_moyenne": s[x].mean() for k, s in sims[a].items()},
               **{f"{k}_q05": s[x].quantile(NIVEAU) for k, s in sims[a].items()}, **{f"{k}_p_negatif": p_negatif(v, s[x]) for k, s in sims[a].items()}}
              for a, o in obs.items() for x, v in o.items()]
    lo, hi = e40.ic_grappes(ep, "effet_timing")
    verdict = {"moyenne": obs["indices"]["moyenne"], "ic_bas": lo, "ic_haut": hi, "moyenne_sans_frais": obs["indices"]["moyenne_sans_frais"],
               "episodes": len(ep), "grappes": len(np.unique(e21.clusters(ep))), "decision": decision(obs["indices"], sims["indices"])}
    rec = pd.concat([rec, pd.DataFrame([{"marche": "moyenne", **rec.drop(columns="marche").mean()}])], ignore_index=True)
    rec["e36_ecart_median_placebo"] = [*pub36.ecart_median_placebo, pub36.ecart_median_placebo.mean()]
    ep.to_csv(SORTIE / "e48_episodes.csv", index=False)
    pd.DataFrame(lignes).to_csv(SORTIE / "e48_nuls.csv", index=False)
    rec.to_csv(SORTIE / "e48_reconciliation.csv", index=False)
    interne = pd.DataFrame(interne).T.rename_axis("analyse").reset_index()
    interne.to_csv(SORTIE / "e48_placebo_interne.csv", index=False)
    pd.DataFrame([verdict]).to_csv(SORTIE / "e48_verdict.csv", index=False)
    print(pd.DataFrame(lignes).round(4).to_string(index=False)); print(rec.round(4).to_string(index=False)); print(interne.round(4).to_string(index=False))
    print("\n".join(f"{k} : {v}" for k, v in verdict.items()))


if __name__ == "__main__":
    main()
