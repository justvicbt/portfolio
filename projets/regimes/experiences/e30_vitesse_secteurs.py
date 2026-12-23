"""E30 — H84 sur les 49 secteurs de K. French : le coût du timing suit-il la vitesse de la baisse, hors des krachs datés du
S&P 500 et au-delà de nuls GARCH et GJR ? (NP-56). Deux étapes, un statut chacune.
Protocole : docs/protocoles/E30_vitesse_secteurs.md.

  Étape A, 1990–2007 (0 essai) : refusée tant que Victor n'a pas validé A.
  Étape B, creux après 2007 (1 essai) : refusée tant que A n'est pas passée ET que Victor n'a pas validé B à part
  (le verrou est dans le chargeur : e30_secteurs.apres_2007_autorise).
Statistique unique : Spearman(vitesse, effet du timing), définitions d'E46, sur les épisodes « propres » : creux à plus de
90 jours de tout creux daté du S&P 500. Chaque monde simulé contient un S&P 500 simulé et subit le même tri.

    python -m experiences.e30_vitesse_secteurs puissance   # mondes simulés seulement
    python -m experiences.e30_vitesse_secteurs A
    python -m experiences.e30_vitesse_secteurs B
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm, rankdata, spearmanr

from experiences import e21_choc_protection as e21
from experiences import e30_secteurs as e30
from experiences import e46_timing_vitesse as e46
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e04_reference import cible_entrainement
from experiences.e47_etat_rebond import p_brut

SPX, JOURS_PROPRE, PERTE_COMMUNE = "SPX", 90, -0.10
N_SIMULATIONS, LOT, PROCESSUS = 5000, 100, 6            # lots de 100 : 50 séries par histoire (mémoire)
GRAINES = {"A": 20270210, "B": 20280210}               # écart > 2 × nombre de lots : aucun monde commun aux deux étapes
ECHANTILLONS = ("propres", "tous", "stricts")


def series(fin: str) -> dict[str, tuple[pd.Series, float]]:
    """S&P 500 et secteurs, avec leur σ* d'entraînement. Le chargeur refuse l'après-2007 non autorisé."""
    r = e30.charger(fin=pd.Timestamp(fin))
    noms = e30.univers(r)
    if r[noms].isna().any().any():
        raise RuntimeError("Garde-fou : valeur manquante après 2007 dans un secteur retenu. Arrêt, avenant écrit requis.")
    return {SPX: e21.donnees(fin)[SPX], **{c: (r[c], cible_entrainement(r[c])) for c in noms}}


def episodes(monde: dict[str, tuple[pd.Series, float]], etape: str) -> pd.DataFrame:
    """Épisodes sectoriels d'E46 dont le creux tombe dans l'étape, avec le tri « propres » et « stricts »."""
    spx, cible = monde[SPX]
    ref = e46.episodes(spx, cible, SPX)
    creux_spx = ref.creux.to_numpy() if len(ref) else np.array([], dtype="datetime64[ns]")
    ep = pd.concat([e46.episodes(r, c, m) for m, (r, c) in monde.items() if m != SPX], ignore_index=True)
    if ep.empty:
        return ep
    ep = ep[ep.creux > FIN_TRAIN].reset_index(drop=True) if etape == "B" else ep
    ecarts = np.abs(ep.creux.to_numpy()[:, None] - creux_spx[None, :]) / np.timedelta64(1, "D")
    prix = (1 + spx).cumprod()
    perte = prix.asof(pd.DatetimeIndex(ep.creux)).to_numpy() / prix.asof(pd.DatetimeIndex(ep.pic)).to_numpy() - 1
    propre = ecarts.min(axis=1, initial=np.inf) > JOURS_PROPRE
    return ep.assign(perte_spx=perte, propres=propre, stricts=propre & (perte > PERTE_COMMUNE), tous=True)


def rho(ep: pd.DataFrame) -> float:
    return float(spearmanr(ep.vitesse, ep.effet_timing).statistic) if len(ep) >= 3 else float("nan")


def grappes(ep: pd.DataFrame) -> np.ndarray:
    """Numéro de grappe d'E21 (creux chaînés à 90 jours au plus) de chaque épisode."""
    return e21.clusters(ep.reset_index(drop=True)) if len(ep) else np.array([], dtype=int)


def sans_grappe(ep: pd.DataFrame) -> dict:
    """Secondaire descriptif : ρ sans la grappe la plus nombreuse (la plus ancienne si égalité), puis le plus petit ρ quand
    on retire chaque grappe à son tour."""
    g = grappes(ep)
    r = [rho(ep[g != k]) for k in np.unique(g)]
    if np.isnan(r).all():                              # aucune grappe, ou une seule
        return {"rho_sans_plus_grosse_grappe": np.nan, "rho_min_sans_une_grappe": np.nan}
    return {"rho_sans_plus_grosse_grappe": r[np.bincount(g).argmax()], "rho_min_sans_une_grappe": float(np.nanmin(r))}


def mesures(ep: pd.DataFrame) -> dict:
    g = {x: ep[ep[x]] if len(ep) else ep for x in ECHANTILLONS}
    return {**{f"rho_{x}": rho(d) for x, d in g.items()}, **{f"episodes_{x}": len(d) for x, d in g.items()},
            "grappes_propres": len(np.unique(grappes(g["propres"]))),
            "effet_moyen_propres": g["propres"].effet_timing.mean() if len(g["propres"]) else np.nan}


def lot(s: dict, gjr: bool, n: int, graine: int, index: pd.DatetimeIndex, etape: str, detail: bool) -> pd.DataFrame:
    """n histoires : une ligne de mesures par histoire, ou les épisodes propres eux-mêmes (puissance)."""
    sims, out = e21.mondes(s, gjr, n, graine, index), []
    for k in range(n):
        ep = episodes({m: (pd.Series(x[k], index=i), c) for m, (x, i, c) in sims.items()}, etape)
        out.append(ep.loc[ep.propres, ["vitesse", "effet_timing", "creux"]].assign(histoire=f"{graine}-{k}") if detail and len(ep) else mesures(ep))
    return pd.concat(out, ignore_index=True) if detail else pd.DataFrame(out)


def nuls(s: dict, n: int, index: pd.DatetimeIndex, etape: str, detail: bool = False) -> dict[str, pd.DataFrame]:
    """Nuls GARCH et GJR ajustés par série sur 1990–2007, chocs tirés aux mêmes dates (e21.mondes)."""
    t0, lots = time.time(), [(GRAINES[etape] + 2 * i, min(LOT, n - LOT * i)) for i in range(-(-n // LOT))]
    with ProcessPoolExecutor(max_workers=PROCESSUS) as ex:
        f = {k: [ex.submit(lot, s, gjr, m, g, index, etape, detail) for g, m in lots] for k, gjr in (("garch", False), ("gjr", True))}
        tous = [x for v in f.values() for x in v]
        for i, x in enumerate(as_completed(tous), 1):
            x.result()                                 # une erreur dans un lot arrête tout de suite
            print(f"  étape {etape}, nuls : lot {i}/{len(tous)} ({time.time() - t0:.0f} s, reste ~{(time.time() - t0) / i * (len(tous) - i):.0f} s)", flush=True)
        return {k: pd.concat([x.result() for x in v], ignore_index=True) for k, v in f.items()}


# ---------- Puissance (simulé seulement) ----------

def score(x: pd.Series) -> np.ndarray:
    return norm.ppf((rankdata(x) - 0.5) / len(x))


def rhos_avec_lien(ep: pd.DataFrame, lien: float) -> np.ndarray:
    """ρ de chaque histoire quand un lien est ajouté aux épisodes simulés. Le bruit est l'effet du timing du monde simulé :
    la dépendance entre secteurs est gardée. Force réglée pour que la moyenne des ρ vaille `lien`."""
    v, e = score(ep.vitesse), score(ep.effet_timing)
    groupes = [i for i in ep.groupby("histoire").indices.values() if len(i) >= 3]

    def calcule(b: float) -> np.ndarray:
        return np.array([spearmanr(v[i], e[i] + b * v[i]).statistic for i in groupes])
    return calcule(brentq(lambda b: calcule(b).mean() - lien, -1, 5, xtol=1e-3))


def puissance(n: int = 500) -> None:
    """Paramètres d'entraînement, calendrier d'entraînement (A) ou synthétique (B) ; aucun épisode observé n'est lu."""
    s, lignes = series(FIN_TRAIN), []
    for etape, index in (("A", s[next(k for k in s if k != SPX)][0].index), ("B", pd.bdate_range("1990-01-02", e46.FIN))):
        d = nuls(s, n, index, etape, detail=True)
        nul = {k: np.array([rho(g) for _, g in ep.groupby("histoire")]) for k, ep in d.items()}
        seuil = max(np.nanquantile(x, 0.95) for x in nul.values())
        for k, ep in d.items():
            taille = ep.groupby("histoire").size()
            grappes = ep.groupby("histoire")[["creux"]].apply(lambda g: len(np.unique(e21.clusters(g.reset_index(drop=True)))))
            base = {"etape": etape, "monde": k, "histoires": n, "sans_episode": n - len(taille), "episodes_q05": taille.quantile(0.05), "episodes_median": taille.median(),
                    "grappes_median": grappes.median(), "nul_moyenne": np.nanmean(nul[k]), "nul_ecart_type": np.nanstd(nul[k]),
                    "nul_q95": np.nanquantile(nul[k], 0.95), "seuil": seuil}
            for lien in (0.50, 0.35):
                x = rhos_avec_lien(ep, lien)
                for f in (1.0, 1.5):
                    lignes.append({**base, "lien": lien, "dispersion": f, "ecart_type": x.std() * f,
                                   "puissance": float((x.mean() + f * (x - x.mean()) > seuil).mean())})
    t = pd.DataFrame(lignes)
    t.to_csv(SORTIE / "e30_puissance.csv", index=False)
    print(t.round(3).to_string(index=False))


# ---------- Lancement ----------

def garde_fou(spx: tuple[pd.Series, float], fin: str) -> None:
    """Les creux du S&P 500 doivent être exactement ceux d'E46 jusqu'à `fin`."""
    pub = pd.read_csv(SORTIE / "e46_episodes.csv", parse_dates=["creux"])
    pub = pub[(pub.marche == SPX) & (pub.creux <= fin)].creux
    ref = e46.episodes(*spx, SPX)
    if list(ref.creux if len(ref) else []) != list(pub):
        raise RuntimeError("Garde-fou : les creux du S&P 500 ne redonnent pas E46. Arrêt, avenant écrit requis.")


def decision(etape: str, v: dict) -> str:
    if etape == "A":
        return "Étape A passée : l'étape B peut être validée à part" if e30.passe(v) else "Étape A non passée : pas d'étape B, H84 n'est plus le résultat principal de P2"
    return ("H84 répliquée sur des secteurs américains (pas « démontrée »)" if e30.passe(v)
            else "H84 non répliquée sur les secteurs : elle n'est plus le résultat principal de P2")


def lectures(passee: bool, obs: dict, sims: dict[str, pd.DataFrame]) -> str:
    """Phrases fixées d'avance, écrites à côté du verdict ; elles ne changent jamais la décision."""
    out = []
    if any(obs["grappes_propres"] < d.grappes_propres.quantile(0.05) for d in sims.values()):
        out.append("nuls peu ressemblants : seuil sans doute trop bas")
    if passee and np.isnan(obs["rho_stricts"]):
        out.append("ρ strict non calculable")
    elif passee and obs["rho_stricts"] <= sims["gjr"].rho_stricts.mean():
        out.append("lien vu surtout pendant les krachs du marché")
    return " ; ".join(out)


def lancer(etape: str) -> None:
    if not e30.statut_valide(etape):
        sys.exit(f"Étape {etape} d'E30 non validée par Victor : lancement refusé (voir docs/protocoles/E30_vitesse_secteurs.md).")
    fin = FIN_TRAIN if etape == "A" else e46.FIN
    s = series(fin)                                    # étape B : le chargeur vérifie aussi que A est passée
    garde_fou(s[SPX], fin)
    ep = episodes(s, etape)
    p = ep[ep.propres].reset_index(drop=True)
    obs, sims = mesures(ep), nuls(s, N_SIMULATIONS, next(r for m, (r, _) in s.items() if m != SPX).index, etape)
    lo, hi = e46.ic_grappes(p)
    e46_creux = pd.read_csv(SORTIE / "e46_episodes.csv", parse_dates=["creux"]).creux.to_numpy()
    commun = (np.abs(p.creux.to_numpy()[:, None] - e46_creux[None, :]) / np.timedelta64(1, "D")).min(axis=1) <= JOURS_PROPRE
    v = {"etape": etape, "rho": obs["rho_propres"], "ic_bas": lo, "ic_haut": hi, "garch_q95": sims["garch"].rho_propres.quantile(0.95),
         "gjr_q95": sims["gjr"].rho_propres.quantile(0.95), "garch_p": p_brut(obs["rho_propres"], sims["garch"].rho_propres),
         "gjr_p": p_brut(obs["rho_propres"], sims["gjr"].rho_propres), "episodes": len(p), "grappes": obs["grappes_propres"],
         **{f"{k}_grappes_q05": d.grappes_propres.quantile(0.05) for k, d in sims.items()},
         **{f"{k}_grappes_position": (d.grappes_propres <= obs["grappes_propres"]).mean() for k, d in sims.items()}, **sans_grappe(p),
         "secteurs": p.marche.nunique(), "part_creux_proches_d_e46": commun.mean()}
    v["decision"], v["lectures"] = decision(etape, v), lectures(e30.passe(v), obs, sims)
    lignes = [{"mesure": x, "observe": o, **{f"{k}_moyenne": d[x].mean() for k, d in sims.items()}, **{f"{k}_q95": d[x].quantile(0.95) for k, d in sims.items()},
               **{f"{k}_p_brut": p_brut(o, d[x]) for k, d in sims.items()}} for x, o in obs.items()]
    ep.to_csv(e30.DOSSIER / f"e30_{etape.lower()}_episodes.csv", index=False)      # détail par secteur : hors du dépôt
    pd.DataFrame(lignes).to_csv(SORTIE / f"e30_{etape.lower()}_nuls.csv", index=False)
    pd.DataFrame([v]).to_csv(SORTIE / f"e30_{etape.lower()}_verdict.csv", index=False)
    print(pd.DataFrame(lignes).round(4).to_string(index=False))
    print("\n".join(f"{k} : {x}" for k, x in v.items()))


if __name__ == "__main__":
    commande = sys.argv[1] if len(sys.argv) > 1 else ""
    if commande == "puissance":
        puissance()
    elif commande in GRAINES:
        lancer(commande)
    else:
        sys.exit(__doc__)
