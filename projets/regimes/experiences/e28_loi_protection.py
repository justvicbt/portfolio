"""E28 (génératif) — La loi de protection figée (DEC-01) prédit-elle la part évitée par épisode mieux qu'une constante ?
H65. Protocole : docs/protocoles/E28_loi_protection.md (lancement REFUSÉ tant que la ligne de statut porte « en attente
de la validation »). Formule : outils/protection.py, figée en a2f46f5 sur données simulées seulement.

Épisodes : ceux d'E21 (Pagan-Sossounov, 8 marchés, 1990–2026). Par épisode : σ0 (vol EWM au pic), σ1 (vol réalisée),
T (jours), perte du buy & hold → part évitée prédite ; part évitée réalisée par la stratégie d'E12.
Constante = part réalisée moyenne des épisodes dont le pic est en 1990–2007 ; évaluation sur les pics de 2008–2026.
Principal : épisodes où le buy & hold perd au moins 10 % ; secondaire : tous.

    python -m experiences.e28_loi_protection puissance   # mondes simulés GARCH et GJR seulement
    python -m experiences.e28_loi_protection             # lancement (après validation)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL
from outils.protection import part_evitee_predite

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E28_loi_protection.md"
PERTE_MIN, N_BOOT, GRAINE = -0.10, 2000, 20261225


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def episodes_predits(ret: pd.Series, cible: float) -> pd.DataFrame:
    """Épisodes d'E21 complétés des entrées de la formule et de la part prédite."""
    ep = e21.episodes(ret, cible)
    if ep.empty:
        return ep
    vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
    lignes = []
    for _, e in ep.iterrows():
        f = (ret.index > e.pic) & (ret.index <= e.creux)
        s0, s1 = float(vol.loc[:e.pic].iloc[-1]), float(np.sqrt(252 * np.mean(ret[f] ** 2)))
        lignes.append({"sigma0": s0, "sigma1": s1, "predite": part_evitee_predite(s0, s1, int(f.sum()), cible, e.perte_bh)})
    return pd.concat([ep, pd.DataFrame(lignes)], axis=1)


def evaluer(ep: pd.DataFrame, perte_min: float | None = PERTE_MIN) -> dict:
    """R² hors échantillon et erreurs absolues ; constante fixée sur les épisodes dont le pic est ≤ 2007."""
    d = ep if perte_min is None else ep[ep.perte_bh <= perte_min]
    a, b = d[d.pic <= FIN_TRAIN], d[d.pic > FIN_TRAIN].reset_index(drop=True)
    const = float(a.part_evitee.mean())
    sse_f, sse_c = ((b.part_evitee - b.predite) ** 2).sum(), ((b.part_evitee - const) ** 2).sum()
    return {"n_constante": len(a), "n_evaluation": len(b), "constante": const, "r2_oos": float(1 - sse_f / sse_c),
            "mae_formule": float((b.part_evitee - b.predite).abs().mean()),
            "mae_constante": float((b.part_evitee - const).abs().mean()), "_b": b}


def ic_grappes(b: pd.DataFrame, const: float, n: int = N_BOOT, graine: int = GRAINE) -> tuple[float, float]:
    """IC à 95 % du R² hors échantillon par bootstrap sur grappes d'épisodes d'évaluation (constante fixe)."""
    g = e21.clusters(b)
    ids, rng, vals = np.unique(g), np.random.default_rng(graine), []
    for _ in range(n):
        sel = np.concatenate([np.flatnonzero(g == k) for k in rng.choice(ids, size=len(ids))])
        x = b.iloc[sel]
        vals.append(1 - ((x.part_evitee - x.predite) ** 2).sum() / ((x.part_evitee - const) ** 2).sum())
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def verdict(r: dict, bas: float, haut: float) -> str:
    if bas > 0 and r["mae_formule"] < r["mae_constante"]:
        return "H65 démontrée"
    if haut < 0:
        return "H65 contredite : la formule fait pire que la constante"
    return f"H65 non démontrée : R² hors échantillon {r['r2_oos']:.2f}, IC [{bas:.2f} ; {haut:.2f}]"


def puissance(n: int = 100) -> None:
    """Part des histoires simulées (GARCH, GJR) où H65 serait démontrée ; aucune donnée observée."""
    from experiences.dec01_simulation import monde_simule
    for gjr in (False, True):
        d = monde_simule(gjr, n).rename(columns={"realisee": "part_evitee"})
        res = []
        for _, h in d.groupby("histoire"):
            r = evaluer(h.reset_index(drop=True), PERTE_MIN)
            if r["n_evaluation"] < 5:
                continue
            bas, haut = ic_grappes(r["_b"], r["constante"], n=300)
            res.append({"r2": r["r2_oos"], "demontree": verdict(r, bas, haut) == "H65 démontrée", "n": r["n_evaluation"]})
        res = pd.DataFrame(res)
        print(f"{'GJR' if gjr else 'GARCH'} : {len(res)} histoires ; R² hors échantillon médian {res.r2.median():.2f} ; "
              f"épisodes évalués {res.n.median():.0f} ; H65 démontrée dans {res.demontree.mean():.0%} des histoires")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "puissance":
        puissance()
        return
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E28 non validé : lancement refusé (voir docs/protocoles/E28_loi_protection.md).")
    series = e21.donnees("2026-12-16")
    ep = pd.concat([episodes_predits(r, c).assign(marche=m) for m, (r, c) in series.items()], ignore_index=True)
    ep.to_csv(SORTIE / "e28_episodes.csv", index=False)
    lignes = []
    for nom, pm in (("principal (perte ≥ 10 %)", PERTE_MIN), ("secondaire (tous)", None)):
        r = evaluer(ep, pm)
        bas, haut = ic_grappes(r["_b"], r["constante"])
        v = verdict(r, bas, haut)
        lignes.append({"analyse": nom, **{k: x for k, x in r.items() if k != "_b"}, "ic_bas": bas, "ic_haut": haut, "verdict": v})
        print(f"{nom} : {r['n_evaluation']} épisodes évalués (constante sur {r['n_constante']}) ; R² hors échantillon "
              f"{r['r2_oos']:.3f}, IC [{bas:.3f} ; {haut:.3f}] ; erreur absolue formule {r['mae_formule']:.3f}, "
              f"constante {r['mae_constante']:.3f} → {v}")
    pd.DataFrame(lignes).to_csv(SORTIE / "e28_verdict.csv", index=False)


if __name__ == "__main__":
    main()
