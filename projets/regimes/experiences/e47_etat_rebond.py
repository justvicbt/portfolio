"""E47, étape 1 (génératif) — Pendant les baisses datées, le timing coûte-t-il plus par jour en état de REBOND que dans
les autres états, au-delà de nuls GARCH et GJR ? (NP-58, H85 v2). 0 essai, 1 test.
Protocole : docs/protocoles/E47_etat_rebond.md (lancement REFUSÉ tant que la ligne de statut porte « en attente de la
validation »).

État d'un jour = signes du momentum de 12 mois et d'un mois à la fin du mois PRÉCÉDENT (connu en temps réel) :
  hausse (+, +), correction (+, −), baisse (−, −), rebond (−, +).
Coût d'un jour = (exposition moyenne de l'épisode − exposition du jour) × rendement / |perte de l'épisode| ; la somme sur
l'épisode redonne à peu près l'erreur de timing d'E46 (aux frais et à la composition près : tolérance du protocole).
Statistique : coût moyen par jour en rebond − coût moyen par jour hors rebond, tous épisodes réunis.
Nuls : mondes GARCH et GJR d'E46 (mêmes lots, mêmes graines).

    python -m experiences.e47_etat_rebond puissance   # mondes simulés seulement
    python -m experiences.e47_etat_rebond             # lancement (après validation)
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from experiences import e21_choc_protection as e21
from experiences import e46_timing_vitesse as e46
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL
from outils.datation import prix_mensuels

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E47_etat_rebond.md"
GRAINE, N_BOOT = 20261231, 2000
ETATS = ("hausse", "correction", "baisse", "rebond")
TOL_MOYENNE, TOL_RANG = 0.07, 0.90                     # somme des coûts contre erreur de timing d'E46 (protocole)


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def etats(ret: pd.Series) -> np.ndarray:
    """Indice de l'état dans ETATS pour chaque jour ; −1 tant que 12 mois de prix manquent. Rien du mois en cours."""
    p = prix_mensuels((1 + ret).cumprod())
    m12, m1 = p.pct_change(12), p.pct_change(1)
    e = pd.Series(np.select([m12.isna(), (m12 >= 0) & (m1 > 0), m12 >= 0, m1 <= 0], [-1, 0, 1, 2], default=3),
                  index=p.index.to_period("M") + 1)     # l'état de fin de mois sert au mois suivant
    return e.reindex(ret.index.to_period("M"), fill_value=-1).to_numpy()


def episodes(ret: pd.Series, cible: float, marche: str) -> pd.DataFrame:
    """Épisodes d'E46, avec le coût total et le nombre de jours par état."""
    ep = e46.episodes(ret, cible, marche)
    if ep.empty:
        return ep
    vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    pos, r, etat = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0).to_numpy(), ret.to_numpy(), etats(ret)
    lignes = []
    for e in ep.itertuples():
        a, b = ret.index.searchsorted([e.pic, e.creux], side="right")      # jours > pic et ≤ creux, comme E21
        cout = (pos[a:b].mean() - pos[a:b]) * r[a:b] / abs(e.perte_bh)
        lignes.append({"cout_total": cout.sum(), **{f"cout_{x}": cout[etat[a:b] == k].sum() for k, x in enumerate(ETATS)},
                       **{f"jours_{x}": int((etat[a:b] == k).sum()) for k, x in enumerate(ETATS)}})
    return pd.concat([ep, pd.DataFrame(lignes, index=ep.index)], axis=1)


def ecart(ep: pd.DataFrame) -> float:
    """Statistique : coût moyen par jour en rebond − coût moyen par jour dans les trois autres états."""
    autres = [x for x in ETATS if x != "rebond"]
    jr, ja = ep.jours_rebond.sum(), ep[[f"jours_{x}" for x in autres]].to_numpy().sum()
    if jr == 0 or ja == 0:
        return float("nan")
    return float(ep.cout_rebond.sum() / jr - ep[[f"cout_{x}" for x in autres]].to_numpy().sum() / ja)


def ecart_intra(ep: pd.DataFrame) -> float:
    """Secondaire : même écart, mais face aux autres jours du MÊME épisode, pondéré par les jours de rebond. Un coût lié à
    la seule vitesse de l'épisode s'y annule. Épisodes sans rebond, ou tout en rebond : exclus."""
    autres = [x for x in ETATS if x != "rebond"]
    ja = ep[[f"jours_{x}" for x in autres]].sum(axis=1)
    f = (ep.jours_rebond > 0) & (ja > 0)
    if not f.any():
        return float("nan")
    d = ep.cout_rebond[f] / ep.jours_rebond[f] - ep[[f"cout_{x}" for x in autres]].sum(axis=1)[f] / ja[f]
    return float(np.average(d, weights=ep.jours_rebond[f]))


def mesures(ep: pd.DataFrame) -> dict:
    j = {x: ep[f"jours_{x}"].sum() for x in ETATS}
    s = ep.cout_total - ep.erreur_timing
    return {"ecart": ecart(ep), "ecart_intra": ecart_intra(ep), **{f"cout_jour_{x}": ep[f"cout_{x}"].sum() / j[x] if j[x] else np.nan for x in ETATS},
            **{f"part_jours_{x}": j[x] / ep.jours.sum() for x in ETATS},
            "rho_vitesse": float(spearmanr(ep.vitesse, -ep.cout_total).statistic),
            "rho_vitesse_sans_rebond": float(spearmanr(ep.vitesse, ep.cout_rebond - ep.cout_total).statistic),
            **{f"ecart_sans_{m}": ecart(ep[ep.marche != m]) for m in sorted(ep.marche.unique())},
            "episodes": len(ep), "somme_ecart_absolu_moyen": s.abs().mean(),
            "somme_rang": float(spearmanr(ep.cout_total, ep.erreur_timing).statistic)}


def nul(series: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex | None = None) -> pd.DataFrame:
    sims = e21.mondes(series, gjr, n, graine, index)
    return pd.DataFrame([mesures(pd.concat([episodes(pd.Series(s[k], index=i), c, m) for m, (s, i, c) in sims.items()],
                                           ignore_index=True)) for k in range(n)])


def nuls(series: dict, n: int, index: pd.DatetimeIndex | None = None) -> dict[str, pd.DataFrame]:
    """Lots et graines d'E46 : les mêmes mondes simulés."""
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        f = {k: [ex.submit(nul, series, gjr, m, g, index) for g, m in e46.lots(n)] for k, gjr in (("garch", False), ("gjr", True))}
        tous = [x for v in f.values() for x in v]
        for i, x in enumerate(as_completed(tous), 1):
            x.result()
            print(f"  nuls : lot {i}/{len(tous)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(tous) - i):.0f} s)", flush=True)
        return {k: pd.concat([x.result() for x in v], ignore_index=True) for k, v in f.items()}


def p_brut(obs: float, sim: pd.Series) -> float:
    s = sim.dropna()
    return float((1 + (s >= obs).sum()) / (len(s) + 1))


def decision(obs: float, sims: dict[str, pd.DataFrame]) -> str:
    q = {k: v.ecart.quantile(0.95) for k, v in sims.items()}
    if all(obs > x for x in q.values()):
        return "H85 v2 retenue (dépasse le 95e centile des deux nuls) : l'étape 2 peut être préparée"
    return "H85 v2 abandonnée (ne dépasse pas le 95e centile de : " + ", ".join(k.upper() for k, x in q.items() if not obs > x) + ") : pas d'étape 2"


def ic_grappes(ep: pd.DataFrame) -> tuple[float, float]:
    g, rng = e21.clusters(ep), np.random.default_rng(GRAINE)
    ids = np.unique(g)
    vals = [ecart(ep.iloc[np.concatenate([np.flatnonzero(g == k) for k in rng.choice(ids, size=len(ids))])]) for _ in range(N_BOOT)]
    return float(np.nanquantile(vals, 0.025)), float(np.nanquantile(vals, 0.975))


def garde_fou(ep: pd.DataFrame) -> None:
    """Mêmes 56 épisodes et même erreur de timing qu'E46 (1e-9) ; somme des coûts proche d'elle (tolérances du protocole)."""
    pub = pd.read_csv(SORTIE / "e46_episodes.csv", parse_dates=["pic", "creux"])
    j = ep.merge(pub, on=["marche", "pic", "creux"], suffixes=("", "_pub"))
    if len(j) != len(pub) or len(ep) != len(pub) or (j.erreur_timing - j.erreur_timing_pub).abs().max() > 1e-9:
        raise RuntimeError("Garde-fou : les épisodes recalculés ne redonnent pas E46. Arrêt, avenant écrit requis.")
    m = mesures(ep)
    if m["somme_ecart_absolu_moyen"] > TOL_MOYENNE or m["somme_rang"] < TOL_RANG:
        raise RuntimeError(f"Garde-fou : la somme des coûts s'écarte de l'erreur de timing (écart absolu moyen "
                           f"{m['somme_ecart_absolu_moyen']:.4f}, rang {m['somme_rang']:.3f}). Arrêt, avenant écrit requis.")


def puissance(n: int = 300) -> None:
    """Calendrier synthétique, paramètres d'entraînement ; aucun épisode observé n'est lu."""
    series = {m: s for m, s in e21.donnees(FIN_TRAIN).items() if m != e46.DOUBLON}
    for nom, s in nuls(series, n, pd.bdate_range("1990-01-02", e46.FIN)).items():
        print(f"{nom.upper()} : écart moyen {s.ecart.mean():+.6f}, écart-type {s.ecart.std():.6f}, 95e centile {s.ecart.quantile(0.95):+.6f}, "
              f"histoires sans jour de rebond {int(s.ecart.isna().sum())}/{n}")
        print(f"   intra-épisode : moyenne {s.ecart_intra.mean():+.6f}, écart-type {s.ecart_intra.std():.6f}, 95e centile {s.ecart_intra.quantile(0.95):+.6f}")
        print("  ", s.filter(regex="cout_jour|part_jours|rho|episodes").mean().round(6).to_dict())
        print("   somme contre erreur de timing :", s[["somme_ecart_absolu_moyen", "somme_rang"]].quantile([0.05, 0.5, 0.95, 0.99]).round(4).to_dict("list"))


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        puissance()
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E47 non validé : lancement refusé (voir docs/protocoles/E47_etat_rebond.md).")
    series = {m: s for m, s in e21.donnees(e46.FIN).items() if m != e46.DOUBLON}
    ep = pd.concat([episodes(r, c, m) for m, (r, c) in series.items()], ignore_index=True)
    garde_fou(ep)
    obs, sims = mesures(ep), nuls(series, e46.N_SIMULATIONS)
    lignes = [{"mesure": x, "observe": v, **{f"{k}_moyenne": s[x].mean() for k, s in sims.items()},
               **{f"{k}_q95": s[x].quantile(0.95) for k, s in sims.items()}, **{f"{k}_p_brut": p_brut(v, s[x]) for k, s in sims.items()}}
              for x, v in obs.items()]
    lignes.append({"mesure": "ecart_sans_crise_2008", "observe": ecart(ep[~e46.crise_2008(ep)])})
    lo, hi = ic_grappes(ep)
    verdict = {"ecart": obs["ecart"], "ic_bas": lo, "ic_haut": hi, **{f"{k}_q95": s.ecart.quantile(0.95) for k, s in sims.items()},
               "episodes": len(ep), "jours_rebond": int(ep.jours_rebond.sum()), "episodes_avec_rebond": int((ep.jours_rebond > 0).sum()),
               "decision": decision(obs["ecart"], sims)}
    ep.to_csv(SORTIE / "e47_episodes.csv", index=False)
    pd.DataFrame(lignes).to_csv(SORTIE / "e47_nuls.csv", index=False)
    pd.DataFrame([verdict]).to_csv(SORTIE / "e47_verdict.csv", index=False)
    print(pd.DataFrame(lignes).round(6).to_string(index=False))
    print("\n".join(f"{k} : {v}" for k, v in verdict.items()))


if __name__ == "__main__":
    main()
