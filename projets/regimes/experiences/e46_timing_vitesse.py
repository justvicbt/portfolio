"""E46 (génératif) — Le coût du timing du ciblage suit-il la vitesse de la baisse, au-delà de nuls GARCH et GJR ?
NP-57, H84 (revue n°5). Protocole : docs/protocoles/E46_timing_vitesse.md (lancement REFUSÉ tant que la ligne de
statut porte « en attente de la validation »).

Par épisode baissier daté (Pagan-Sossounov) où le buy & hold perd au moins 10 % :
  effet du timing = part évitée réelle − part évitée à exposition constante égale (E40, signe inversé) ;
  quatre descripteurs : vitesse (|perte| par mois de 21 séances), durée, choc, perte.
La revue n°5 a essayé les quatre et présenté le meilleur : le seuil porte donc sur le MAXIMUM des quatre
corrélations de rang standardisées sous chaque nul (Westfall et Young), pas sur la vitesse seule.
Nuls : GARCH et GJR d'E21 (e21.mondes), mêmes marchés que l'observé, même datation, même stratégie.

    python -m experiences.e46_timing_vitesse puissance   # mondes simulés seulement
    python -m experiences.e46_timing_vitesse             # lancement (après validation)
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e40_decomposition import PERTE_MIN, decomposer

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E46_timing_vitesse.md"
FIN, N_SIMULATIONS, N_BOOT, GRAINE, SEUIL = "2026-12-16", 5000, 2000, 20261230, 0.05
LOT = 500                                              # histoires simulées à la fois par processus (mémoire)
DOUBLON = "NDX"                                        # Nasdaq-100 : doublon du S&P 500 (FAI-33), secondaire
DESCRIPTEURS = ("vitesse", "duree", "choc", "perte")
MOYENNES = ("effet_timing", "part_hausses_exposition_basse", "part_baisses_exposition_basse")


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def episodes(ret: pd.Series, cible: float, marche: str) -> pd.DataFrame:
    """Épisodes retenus d'un marché, avec l'effet du timing et les quatre descripteurs."""
    ep = e21.episodes(ret, cible)
    ep = ep[ep.perte_bh <= PERTE_MIN] if len(ep) else ep
    if ep.empty:
        return pd.DataFrame()
    d = decomposer(ep.assign(marche=marche, predite=np.nan), {marche: (ret, cible)})
    return d.assign(effet_timing=-d.erreur_timing, perte=d.perte_bh.abs(), duree=d.jours,
                    vitesse=d.perte_bh.abs() / (d.jours / 21))


def resume(ep: pd.DataFrame) -> dict:
    """Les quatre corrélations de rang avec l'effet du timing, et les moyennes déclarées."""
    return {**{x: float(spearmanr(ep[x], ep.effet_timing).statistic) for x in DESCRIPTEURS},
            **{f"moyenne_{c}": float(ep[c].mean()) for c in MOYENNES}, "episodes": len(ep)}


def nul(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex | None = None) -> pd.DataFrame:
    sims = e21.mondes(series, gjr, n, graine, index)
    return pd.DataFrame([resume(pd.concat([episodes(pd.Series(s[k], index=idx), c, m) for m, (s, idx, c) in sims.items()],
                                          ignore_index=True)) for k in range(n)])


def lots(n: int) -> list[tuple[int, int]]:
    """(graine, taille) de chaque lot. Pas de 2 : `mondes` ajoute 1 à la graine pour le GJR."""
    return [(GRAINE + 2 * i, min(LOT, n - LOT * i)) for i in range(-(-n // LOT))]


def nuls(univers: list[dict], n: int, index: pd.DatetimeIndex | None = None) -> list[dict]:
    """Nuls GARCH et GJR de chaque univers de marchés, par lots parallèles (chaque lot a sa graine : même résultat
    qu'en série)."""
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        f = [{k: [ex.submit(nul, u, gjr, m, g, index) for g, m in lots(n)] for k, gjr in (("garch", False), ("gjr", True))}
             for u in univers]
        tous = [x for d in f for v in d.values() for x in v]
        for i, x in enumerate(as_completed(tous), 1):
            x.result()                                 # une erreur dans un lot arrête tout de suite
            print(f"  nuls : lot {i}/{len(tous)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(tous) - i):.0f} s)",
                  flush=True)
        return [{k: pd.concat([x.result() for x in v], ignore_index=True) for k, v in d.items()} for d in f]


def p_max(obs: dict, sim: pd.DataFrame, descripteur: str = "vitesse") -> tuple[float, float]:
    """(p ajusté, p brut). Ajusté : part des histoires dont le plus grand |z| des quatre descripteurs atteint le |z|
    observé (z = écart à la moyenne du nul / écart-type du nul). Brut : part des histoires où ρ ≥ ρ observé."""
    s = sim[list(DESCRIPTEURS)]
    zmax = ((s - s.mean()) / s.std()).abs().max(axis=1)
    z = abs(obs[descripteur] - s[descripteur].mean()) / s[descripteur].std()
    n = len(s)
    return float((1 + (zmax >= z).sum()) / (n + 1)), float((1 + (s[descripteur] >= obs[descripteur]).sum()) / (n + 1))


def rho_requis(sim: pd.DataFrame) -> float:
    """Corrélation (vitesse) à partir de laquelle le p ajusté passe sous le seuil."""
    s = sim[list(DESCRIPTEURS)]
    zmax = ((s - s.mean()) / s.std()).abs().max(axis=1)
    return float(s.vitesse.mean() + np.quantile(zmax, 1 - SEUIL) * s.vitesse.std())


def decision(ajustes: tuple[float, float], brut_gjr: float) -> str:
    if brut_gjr >= SEUIL:                              # d'abord : le |z| ajusté ignore le signe
        return "H84 abandonnée (sous le 95e centile du nul GJR)"
    if max(ajustes) < SEUIL:
        return "H84 à porter au test final (dépasse les deux nuls, choix parmi quatre compris)"
    return "H84 en réserve (dépasse le nul GJR prise seule, mais pas les deux nuls une fois le choix parmi quatre compté)"


def ic_grappes(ep: pd.DataFrame) -> tuple[float, float]:
    g, rng, vals = e21.clusters(ep), np.random.default_rng(GRAINE), []
    ids = np.unique(g)
    for _ in range(N_BOOT):
        sel = np.concatenate([np.flatnonzero(g == k) for k in rng.choice(ids, size=len(ids))])
        vals.append(spearmanr(ep.vitesse.iloc[sel], ep.effet_timing.iloc[sel]).statistic)
    return float(np.nanquantile(vals, 0.025)), float(np.nanquantile(vals, 0.975))


def crise_2008(ep: pd.DataFrame) -> pd.Series:
    """Épisodes à cheval : pic jusqu'à fin 2007, creux après (FAI-47)."""
    return (ep.pic <= FIN_TRAIN) & (ep.creux > FIN_TRAIN)


def reclassement(ep: pd.DataFrame) -> pd.DataFrame:
    """Recalcul déclaré (NP-53) sur les épisodes publiés d'E28 : la crise de 2008 séparée des deux périodes."""
    d = ep[ep.perte_bh <= PERTE_MIN]
    c, avant = crise_2008(d), d.creux <= FIN_TRAIN
    groupes = {"pic ≤ 2007 (publié : fixe δ)": d.pic <= FIN_TRAIN, "creux ≤ 2007": avant, "crise de 2008 (à cheval)": c,
               "pic ≥ 2008 (publié : évaluation)": d.pic > FIN_TRAIN, "creux ≥ 2008": ~avant}
    return pd.DataFrame([{"groupe": k, "episodes": int(g.sum()), "part_evitee": d[g].part_evitee.mean(),
                          "erreur_loi_v1": (d[g].predite - d[g].part_evitee).mean()} for k, g in groupes.items()])


def garde_fou(ep: pd.DataFrame) -> None:
    """L'effet du timing recalculé doit redonner l'erreur de timing publiée par E40 (tolérance 1e-9)."""
    pub = pd.read_csv(SORTIE / "e40_decomposition.csv", parse_dates=["pic", "creux"])
    j = ep.merge(pub, on=["marche", "pic", "creux"], suffixes=("", "_pub"))
    if len(j) != len(pub) or len(ep) != len(pub) or (j.effet_timing + j.erreur_timing_pub).abs().max() > 1e-9:
        raise RuntimeError("Garde-fou : les épisodes recalculés ne redonnent pas E40. Arrêt, avenant écrit requis.")


def puissance(n: int = 300) -> None:
    """Nuls sur calendrier synthétique, paramètres d'entraînement ; aucun épisode observé n'est lu."""
    series = {m: s for m, s in e21.donnees(FIN_TRAIN).items() if m != DOUBLON}
    idx = pd.bdate_range("1990-01-02", FIN)
    for nom, s in nuls([series], n, idx)[0].items():
        print(f"{nom.upper()} : {s.episodes.mean():.0f} épisodes ; vitesse : moyenne {s.vitesse.mean():+.3f}, écart-type "
              f"{s.vitesse.std():.3f}, 95e centile {s.vitesse.quantile(0.95):.3f}, corrélation requise {rho_requis(s):.3f}")
        print("   moyennes des autres mesures :", s.drop(columns=["vitesse", "episodes"]).mean().round(3).to_dict())


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        puissance()
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E46 non validé : lancement refusé (voir docs/protocoles/E46_timing_vitesse.md).")
    series = e21.donnees(FIN)
    tous = pd.concat([episodes(r, c, m) for m, (r, c) in series.items()], ignore_index=True)
    garde_fou(tous)
    sept = {m: s for m, s in series.items() if m != DOUBLON}
    ep = tous[tous.marche != DOUBLON].reset_index(drop=True)

    lignes, principal = [], None
    for (nom, d), sims in zip((("principal : 7 marchés", ep), ("secondaire : 8 marchés (avec le Nasdaq-100)", tous)),
                              nuls([sept, series], N_SIMULATIONS)):
        obs = resume(d)
        for x in DESCRIPTEURS:
            p = {k: p_max(obs, v, x) for k, v in sims.items()}
            lignes.append({"analyse": nom, "mesure": f"rho_{x}", "observe": obs[x],
                           **{f"{k}_moyenne": v[x].mean() for k, v in sims.items()},
                           **{f"{k}_q95": v[x].quantile(0.95) for k, v in sims.items()},
                           **{f"{k}_p_ajuste": p[k][0] for k in sims}, **{f"{k}_p_brut": p[k][1] for k in sims}})
        for c in MOYENNES:
            x = f"moyenne_{c}"
            lignes.append({"analyse": nom, "mesure": x, "observe": obs[x], **{f"{k}_moyenne": v[x].mean() for k, v in sims.items()},
                           **{f"{k}_q95": v[x].quantile(0.95) for k, v in sims.items()}})
        if principal is None:
            principal = (obs, {k: p_max(obs, v) for k, v in sims.items()})
    obs, p = principal
    v = decision((p["garch"][0], p["gjr"][0]), p["gjr"][1])
    lo, hi = ic_grappes(ep)

    sous = {"sans la crise de 2008": ep[~crise_2008(ep)], "sans l'épisode au timing le plus coûteux": ep.drop(ep.effet_timing.idxmin()),
            "creux jusqu'à fin 2007": ep[ep.creux <= FIN_TRAIN], "creux depuis 2008": ep[ep.creux > FIN_TRAIN],
            **{f"sans {m}": ep[ep.marche != m] for m in sept}}
    robustesse = pd.DataFrame([{"echantillon": k, "episodes": len(d), "rho_vitesse": resume(d)["vitesse"]} for k, d in sous.items()])
    recl = reclassement(pd.read_csv(SORTIE / "e28_episodes.csv", parse_dates=["pic", "creux"]))

    ep.to_csv(SORTIE / "e46_episodes.csv", index=False)
    pd.DataFrame(lignes).to_csv(SORTIE / "e46_nuls.csv", index=False)
    robustesse.to_csv(SORTIE / "e46_robustesse.csv", index=False)
    recl.to_csv(SORTIE / "e46_reclassement_2008.csv", index=False)
    pd.DataFrame([{"episodes": len(ep), "grappes": len(np.unique(e21.clusters(ep))), "rho_vitesse": obs["vitesse"], "ic_bas": lo,
                   "ic_haut": hi, "p_ajuste_garch": p["garch"][0], "p_ajuste_gjr": p["gjr"][0], "p_brut_garch": p["garch"][1],
                   "p_brut_gjr": p["gjr"][1], "decision": v}]).to_csv(SORTIE / "e46_verdict.csv", index=False)
    print(pd.DataFrame(lignes).round(3).to_string(index=False))
    print(robustesse.round(3).to_string(index=False)); print(recl.round(4).to_string(index=False))
    print(f"{len(ep)} épisodes : rho(vitesse, timing) {obs['vitesse']:.3f}, IC grappes [{lo:.3f} ; {hi:.3f}] ; p ajusté GARCH "
          f"{p['garch'][0]:.3f}, GJR {p['gjr'][0]:.3f} ; p brut GJR {p['gjr'][1]:.3f}\n{v}")


if __name__ == "__main__":
    main()
