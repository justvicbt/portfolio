"""E49 — H86 sur huit indices jamais utilisés : pendant les baisses datées d'au moins 10 %, l'effet moyen du timing du ciblage est-il
négatif, et sous le 5e centile de nuls GARCH et GJR, avec et sans frais ? 1 essai, 1 test.
Protocole : docs/protocoles/E49_replication_indices.md (lancement et après-2007 refusés sans la ligne de statut validée par Victor).
Univers : docs/e49_univers.md, règle commitée avant tout téléchargement.

Chaque monde simulé contient les huit indices ET les sept d'E46, avec des chocs tirés aux mêmes dates sur un calendrier commun : les
baisses simultanées le restent, et le tri « à plus de 90 jours d'un creux d'E46 » subit la même règle que l'observé.

    python -m experiences.e49_replication_indices puissance   # mondes simulés, paramètres d'avant 2008 ; aucun épisode observé
    python -m experiences.e49_replication_indices             # lancement (après validation)
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences import e40_decomposition as e40
from experiences import e46_timing_vitesse as e46
from experiences import e48_timing_moyen as e48
from experiences import e49_univers as u
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e04_reference import cible_entrainement

N_SIMULATIONS, LOT, PROCESSUS, GRAINE, GRAINE_PUISSANCE = 5000, 250, 6, 20270601, 20270701
JOURS_LOIN = 90
TRANCHES = {"10-20": (0.10, 0.20), "20-35": (0.20, 0.35), "35+": (0.35, 1.01)}
EFFETS, DISPERSIONS = (-0.075, -0.05), (1.0, 1.5)
SEPT = tuple(m for m in e21.MARCHES if m != e46.DOUBLON)


# ---------- Données ----------

def retenus() -> pd.DataFrame:
    t = pd.read_csv(u.RAPPORT.with_suffix(".csv"), parse_dates=["debut_retenu"])
    return t[t.statut == "retenu"].set_index("code")


def avant_2008(code: str) -> pd.Series:
    return pd.read_csv(u.DOSSIER / f"{code}_avant_2008.csv", index_col="date", parse_dates=True)["close"]


def controler_apres(p: pd.Series) -> str:
    """Raison du retrait d'un indice après 2007 (vide s'il est gardé). Mêmes seuils que docs/e49_univers.md."""
    doublons = int(p.index.duplicated().sum())
    q = p[~p.index.duplicated()].dropna()
    _, defauts = u.dernier_defaut(q)                   # l'avant-2008 n'en a aucun après `debut_retenu`
    an, nulles = q.groupby(q.index.year).size().reindex(range(2008, 2026), fill_value=0), float((q.loc["2008":].pct_change() == 0).mean())
    return " ; ".join([f"{k} : {n}" for k, n in defauts.items() if n] + [t for t, e in (
        (f"moins de {u.SEANCES} séances en {an.idxmin()} ({an.min()})", an.min() < u.SEANCES), (f"{nulles:.1%} de variations nulles", nulles > u.NULLES),
        (f"{doublons} dates en double", doublons > u.DOUBLONS)) if e])


def series(fin: str) -> tuple[dict[str, tuple[pd.Series, float]], dict[str, str]]:
    """({indice: (rendements, σ* d'avant 2008)}, {indice retiré: raison}). L'après-2007 est refusé par e49_univers sans validation."""
    out, retires = {}, {}
    for code, debut in retenus().debut_retenu.items():
        p = avant_2008(code)
        if u.verifier_fin(fin) > u.FIN:
            complet = u.telecharger(code, fin).loc[debut:]
            communs = complet[~complet.index.duplicated()].dropna().loc[:u.FIN]
            if not (communs.index.equals(p.index) and np.allclose(communs, p, rtol=1e-6, atol=0)):
                raise RuntimeError(f"Garde-fou : {code}, l'avant-2008 a changé entre les deux téléchargements. Arrêt, avenant écrit requis.")
            if raison := controler_apres(complet):
                retires[code] = raison
                continue
            p = complet[~complet.index.duplicated()].dropna()
        ret = p.pct_change().dropna()
        out[code] = (ret, cible_entrainement(ret.loc[:FIN_TRAIN]))
    if len(out) < u.MINIMUM:
        raise SystemExit(f"{len(out)} indices, moins de {u.MINIMUM} : arrêt, décision de Victor requise. Retirés : {retires}")
    return out, retires


def sept(fin: str) -> dict[str, tuple[pd.Series, float]]:
    return {m: s for m, s in e21.donnees(fin).items() if m in SEPT}


# ---------- Mesures ----------

def episodes(monde: dict[str, tuple[pd.Series, float]]) -> pd.DataFrame:
    """Épisodes des indices nouveaux ; `loin` : creux à plus de 90 jours de tout creux des sept indices d'E46 du même monde."""
    reunir = lambda noms: pd.concat([e46.episodes(*monde[m], m) for m in noms], ignore_index=True)
    ref, ep = reunir(SEPT), e48.completer(reunir([m for m in monde if m not in SEPT]), monde)
    if ep.empty:
        return ep.assign(loin=False)
    creux = ref.creux.to_numpy() if len(ref) else np.array([], dtype="datetime64[ns]")
    ecart = np.abs(ep.creux.to_numpy()[:, None] - creux[None, :]) / np.timedelta64(1, "D")
    return ep.assign(loin=ecart.min(axis=1, initial=np.inf) > JOURS_LOIN)


def mesures(ep: pd.DataFrame, indices: tuple) -> dict:
    total, loin = ep.effet_timing + ep.effet_entre, ep[ep.loin]
    tranche = {k: (ep.perte >= a) & (ep.perte < b) for k, (a, b) in TRANCHES.items()}
    return {**e48.mesures(ep, indices), "moyenne_loin": loin.effet_timing.mean(), "moyenne_loin_sans_frais": loin.effet_sans_frais.mean(), "episodes_loin": len(loin),
            **{f"timing_perte_{k}": ep.effet_timing[f].mean() for k, f in tranche.items()}, **{f"total_perte_{k}": total[f].mean() for k, f in tranche.items()},
            **{f"episodes_perte_{k}": int(f.sum()) for k, f in tranche.items()}}


# ---------- Nuls ----------

def lot(tous: dict, gjr: bool, n: int, graine: int, calendrier: pd.DatetimeIndex, ic: bool = False) -> list[dict]:
    """Chaque marché est simulé sur le calendrier commun, puis coupé à sa vraie première date : les chocs restent simultanés. Résidus
    recentrés : sur les jours communs aux quinze indices (1997–2007), leur moyenne est négative et relèverait les seuils."""
    sims, nouveaux = e21.mondes(tous, gjr, n, graine, calendrier, reduire=True), tuple(m for m in tous if m not in SEPT)
    debuts = {m: calendrier.searchsorted(r.index[0]) for m, (r, _) in tous.items()}
    out = []
    for k in range(n):
        ep = episodes({m: (pd.Series(x[k, debuts[m]:], index=i[debuts[m]:]), c) for m, (x, i, c) in sims.items()})
        out.append(mesures(ep, nouveaux) | ({"ic_haut": e40.ic_grappes(ep, "effet_timing")[1]} if ic else {}))      # borne haute : puissance de la lecture
    return out


def nuls(tous: dict, n: int, graine: int, calendrier: pd.DatetimeIndex, ic: bool = False) -> dict[str, pd.DataFrame]:
    lots, t0 = [(graine + 2 * i, min(LOT, n - LOT * i)) for i in range(-(-n // LOT))], time.time()
    with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:
        f = {k: [ex.submit(lot, tous, gjr, m, g, calendrier, ic) for g, m in lots] for k, gjr in (("garch", False), ("gjr", True))}
        attente = [x for v in f.values() for x in v]
        for i, x in enumerate(as_completed(attente), 1):
            x.result()                                 # une erreur dans un lot arrête tout de suite
            print(f"  nuls : lot {i}/{len(attente)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(attente) - i):.0f} s)", flush=True)
        return {k: pd.DataFrame([h for x in v for h in x.result()]) for k, v in f.items()}


def decision(obs: dict, sims: dict[str, pd.DataFrame]) -> str:
    """Règle d'E48 (moyenne ET moyenne sans frais sous le 5e centile des DEUX nuls), et les deux moyennes négatives."""
    d, positifs = e48.decision(obs, sims), [x for x in ("moyenne", "moyenne_sans_frais") if not obs[x] < 0]
    if d.startswith("H86 portée") and not positifs:
        return "H86 répliquée sur des indices jamais utilisés (pas « démontrée »)"
    raisons = ([] if d.startswith("H86 portée") else [d.split(", ", 1)[1]]) + (["pas négatif : " + ", ".join(positifs)] if positifs else [])
    return "H86 non répliquée, elle n'est pas le résultat principal de P2 ; " + " ; ".join(raisons)


def lecture(passe: bool, ic_haut: float) -> str:
    """Phrase fixée d'avance, écrite à côté du verdict ; elle ne change jamais la décision."""
    if not passe:
        return ""
    return ("le timing coûte pendant les baisses, sur ces indices" if ic_haut < 0
            else "le timing protège moins que ne le prévoient GARCH et GJR ; un coût n'est pas établi")


# ---------- Puissance (simulé seulement) ----------

def puissance_regle(sim: pd.DataFrame, seuils: dict[str, float], effet: float, dispersion: float) -> tuple[float, float]:
    """Part des histoires qui passent la règle entière, puis part de celles qui donnent aussi la lecture « coûte », quand l'effet moyen (avec
    frais) vaut `effet`. L'écart dû aux frais reste celui du monde ; la borne haute de l'IC se déplace et s'étire comme la moyenne."""
    centre = {"moyenne": effet, "moyenne_sans_frais": effet + sim.moyenne_sans_frais.mean() - sim.moyenne.mean()}
    passe = np.logical_and.reduce([centre[x] + dispersion * (sim[x] - sim[x].mean()) < s for x, s in seuils.items()])
    return float(passe.mean()), float((passe & (effet + dispersion * (sim.ic_haut - sim.moyenne.mean()) < 0)).mean())


def puissance(n: int = 1000) -> pd.DataFrame:
    s7 = sept(FIN_TRAIN)
    sims = nuls({**s7, **series(FIN_TRAIN)[0]}, n, GRAINE_PUISSANCE, e21.donnees(e46.FIN)["SPX"][0].index, ic=True)       # calendrier : dates seulement
    seuils = {x: min(0.0, *(s[x].quantile(e48.NIVEAU) for s in sims.values())) for x in ("moyenne", "moyenne_sans_frais")}
    t = pd.DataFrame([{"monde": k, "histoires": len(s), "episodes_median": s.episodes.median(), "episodes_loin_median": s.episodes_loin.median(),
                       "nul_moyenne": s.moyenne.mean(), "nul_ecart_type": s.moyenne.std(), "seuil": seuils["moyenne"], "seuil_sans_frais": seuils["moyenne_sans_frais"],
                       "effet": e, "dispersion": d, **dict(zip(("puissance", "puissance_lecture"), puissance_regle(s, seuils, e, d)))} for k, s in sims.items() for e in EFFETS for d in DISPERSIONS])
    t.to_csv(SORTIE / "e49_puissance.csv", index=False)
    print(t.round(4).to_string(index=False))
    return t


# ---------- Lancement ----------

def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        puissance()
        return
    if not u.statut_valide():
        sys.exit("Protocole E49 non validé : lancement refusé (voir docs/protocoles/E49_replication_indices.md).")
    s7 = sept(e46.FIN)
    pub = pd.read_csv(SORTIE / "e46_episodes.csv", parse_dates=["creux"])
    ref = pd.concat([e46.episodes(r, c, m) for m, (r, c) in s7.items()], ignore_index=True)
    if sorted(zip(ref.marche, ref.creux)) != sorted(zip(pub.marche, pub.creux)):
        raise RuntimeError("Garde-fou : les creux des sept indices ne redonnent pas E46. Arrêt, avenant écrit requis.")
    e48.verifier("effet moyen des sept indices (E46)", ref.effet_timing.mean(), pub.effet_timing.mean())
    nouveaux, retires = series(e46.FIN)
    tous, noms = {**s7, **nouveaux}, tuple(nouveaux)
    ep = episodes(tous)
    obs, interne = mesures(ep, noms), e48.placebo_interne(ep, tous)
    e48.verifier("effet sans frais du placebo interne", interne["observe"], obs["moyenne_sans_frais"])

    sims = nuls(tous, N_SIMULATIONS, GRAINE, s7["SPX"][0].index)
    t = pd.DataFrame([{"mesure": x, "observe": v, **{f"{k}_moyenne": s[x].mean() for k, s in sims.items()}, **{f"{k}_q05": s[x].quantile(e48.NIVEAU) for k, s in sims.items()},
                       **{f"{k}_p_negatif": e48.p_negatif(v, s[x]) for k, s in sims.items()}} for x, v in obs.items()])
    lo, hi = e40.ic_grappes(ep, "effet_timing")
    verdict = {"moyenne": obs["moyenne"], "ic_bas": lo, "ic_haut": hi, "moyenne_sans_frais": obs["moyenne_sans_frais"], "episodes": len(ep), "grappes": len(np.unique(e21.clusters(ep))),
               "indices": " ".join(noms), "retires": " ; ".join(f"{k} ({v})" for k, v in retires.items()), "decision": decision(obs, sims)}
    verdict["lecture"] = lecture(verdict["decision"].startswith("H86 répliquée"), hi)
    ep.to_csv(SORTIE / "e49_episodes.csv", index=False)
    t.to_csv(SORTIE / "e49_nuls.csv", index=False)
    pd.DataFrame([interne]).to_csv(SORTIE / "e49_placebo_interne.csv", index=False)
    pd.DataFrame([verdict]).to_csv(SORTIE / "e49_verdict.csv", index=False)
    print(t.round(4).to_string(index=False)); print(pd.Series(interne).round(4).to_string())
    print("\n".join(f"{k} : {v}" for k, v in verdict.items()))


if __name__ == "__main__":
    main()
