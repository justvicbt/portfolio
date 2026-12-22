"""E40 (génératif) — D'où vient le biais de la loi de protection ? Décomposition exposition / timing (NP-43).
Protocole : docs/protocoles/E40_decomposition.md (lancement REFUSÉ tant que la ligne de statut porte « en attente de la
validation »). Épisodes et prédictions d'E28 (resultats/experiences/e28_episodes.csv) ; positions d'E12.

Par épisode :
  S_reelle    = part évitée observée (E21, E28) ;
  S_exposition = 1 − ((1 + perte)^w̄ − 1)/perte, w̄ = exposition moyenne réellement tenue sur l'épisode ;
  S_formule   = prédiction de la loi figée (E28).
  erreur de niveau = S_formule − S_exposition ; erreur de timing = S_exposition − S_reelle.

    python -m experiences.e40_decomposition
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from experiences import e21_choc_protection as e21
from experiences.e00_anticipation import COUT, FIN_TRAIN, SORTIE
from experiences.e04_reference import FENETRE_VOL

PROTOCOLE = Path(__file__).resolve().parents[1] / "docs" / "protocoles" / "E40_decomposition.md"
PERTE_MIN, N_BOOT, GRAINE = -0.10, 2000, 20261227


def protocole_valide(texte: str) -> bool:
    return "Statut : en attente de la validation" not in texte


def part_exposition(w_moy: float, perte: float) -> float:
    return float(1 - ((1 + perte) ** w_moy - 1) / perte)


def decomposer(ep: pd.DataFrame, series: dict) -> pd.DataFrame:
    lignes = []
    for m, (ret, cible) in series.items():
        vol = np.sqrt(ret.pow(2).ewm(span=FENETRE_VOL).mean() * 252)
        pos = (cible / vol).clip(upper=1.0).shift(2).fillna(0.0)
        for _, e in ep[ep.marche == m].iterrows():
            f = (ret.index > e.pic) & (ret.index <= e.creux)
            w, r = pos[f], ret[f]
            s_exp = part_exposition(float(w.mean()), e.perte_bh)
            lignes.append({**e.to_dict(), "w_moyen": float(w.mean()), "s_exposition": s_exp,
                           "erreur_niveau": e.predite - s_exp, "erreur_timing": s_exp - e.part_evitee,
                           "corr_exposition_rendement": float(np.corrcoef(w, r)[0, 1]) if w.std() > 0 else np.nan,
                           "part_hausses_exposition_basse": float(r[(r > 0) & (w < w.median())].sum() / r[r > 0].sum()),
                           # ajoutée le 22/12/2026 pour E46 (FAI-50) ; absente du CSV publié d'E40
                           "part_baisses_exposition_basse": float(r[(r < 0) & (w < w.median())].sum() / r[r < 0].sum())})
    return pd.DataFrame(lignes)


def ic_grappes(d: pd.DataFrame, col: str, n: int = N_BOOT, graine: int = GRAINE) -> tuple[float, float]:
    g, rng = e21.clusters(d.reset_index(drop=True)), np.random.default_rng(graine)
    ids, vals = np.unique(g), []
    for _ in range(n):
        sel = np.concatenate([np.flatnonzero(g == k) for k in rng.choice(ids, size=len(ids))])
        vals.append(d[col].to_numpy()[sel].mean())
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def resume(d: pd.DataFrame, nom: str) -> dict:
    out = {"echantillon": nom, "episodes": len(d)}
    for col in ("erreur_niveau", "erreur_timing", "corr_exposition_rendement", "part_hausses_exposition_basse"):
        lo, hi = ic_grappes(d.dropna(subset=[col]), col)
        out.update({col: float(d[col].mean()), f"{col}_ic_bas": lo, f"{col}_ic_haut": hi})
    return out


def main() -> None:
    if not protocole_valide(PROTOCOLE.read_text()):
        sys.exit("Protocole E40 non validé : lancement refusé (voir docs/protocoles/E40_decomposition.md).")
    ep = pd.read_csv(SORTIE / "e28_episodes.csv", parse_dates=["pic", "creux"])
    d = decomposer(ep[ep.perte_bh <= PERTE_MIN], e21.donnees("2026-12-16"))
    d.to_csv(SORTIE / "e40_decomposition.csv", index=False)
    t = pd.DataFrame([resume(d[d.pic > FIN_TRAIN], "principal : pics 2008–2026 (évaluation d'E28)"),
                      resume(d, "secondaire : tous les pics 1990–2026")])
    t.to_csv(SORTIE / "e40_resume.csv", index=False)
    print(t.round(3).T.to_string())


if __name__ == "__main__":
    main()
