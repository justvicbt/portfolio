"""Valide le simulateur d'undercut sur une saison avec des paramètres estimés sur une autre.

    python scripts/valider_undercut_saison.py [--parametres 2025] [--test 2026] [--sortie DOSSIER]

Sur les vraies tentatives d'undercut de la saison testée, trois estimations des paramètres :
- A, dans la saison : circuit estimé sur la course sans les deux pilotes, saison sans cette course
  (la validation publiée de l'undercut) ;
- B, saison précédente : circuit comme A, paramètres de saison (safety cars, VSC, air sale) de l'autre saison ;
- C, avant la course : circuit estimé sur la course de l'autre saison au même circuit, saison de l'autre saison.
Comparaison sur les tentatives évaluées par les trois, avec deux repères : pile ou face, et le taux de
réussite observé sur l'autre saison. CSV dans DOSSIER (défaut : docs/undercut/results).
"""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from paddock.undercut.config import DOCS_DIR, SEED
from paddock.undercut.config import get_engine
from paddock.undercut.params import circuit_params, load_season, season_params
from paddock.undercut.validation import calibration, find_attempts, predict

N_SIMS = 5_000   # comme la validation publiée


def ecart_brier(y: np.ndarray, prob: np.ndarray, base: float, seed: int) -> tuple[float, float, float]:
    """Brier du simulateur moins Brier d'une probabilité constante, avec intervalle à 90 % (bootstrap)."""
    d = (prob - y) ** 2 - (base - y) ** 2
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, len(d), (10_000, len(d)))].mean(axis=1)
    lo, hi = np.percentile(bs, [5, 95])
    return round(float(d.mean()), 3), round(float(lo), 3), round(float(hi), 3)


def auc(y: np.ndarray, prob: np.ndarray) -> float:
    """Probabilité qu'une réussite reçoive une prédiction plus haute qu'un échec (0,5 : pas mieux que le hasard)."""
    pos, neg = prob[y == 1][:, None], prob[y == 0][None, :]
    return round(float(((pos > neg) + 0.5 * (pos == neg)).mean()), 2)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--parametres", type=int, default=2025)
    p.add_argument("--test", type=int, default=2026)
    p.add_argument("--sortie", type=Path, default=DOCS_DIR / "results")
    args = p.parse_args()
    args.sortie.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    test, autre = load_season(get_engine(args.test)), load_season(get_engine(args.parametres))
    attempts = find_attempts(test)
    base_rate = float(find_attempts(autre)["success"].mean())
    sp_autre = season_params(autre)
    circuits_autre = set(autre.sessions["circuit"])
    print(f"{len(attempts)} tentatives en {args.test} ; taux de réussite en {args.parametres} : {base_rate:.0%}")

    def saison_precedente(att):
        return circuit_params(test, att.circuit, exclude_drivers=(att.attacker, att.rival)), sp_autre

    cache = {}

    def avant_la_course(att):
        if att.circuit not in circuits_autre:
            raise ValueError(f"circuit absent de {args.parametres}")
        if att.circuit not in cache:
            cache[att.circuit] = circuit_params(autre, att.circuit)
        return cache[att.circuit], sp_autre

    variantes = {"A_dans_la_saison": None, "B_saison_precedente": saison_precedente, "C_avant_la_course": avant_la_course}
    preds = {}
    for k, (nom, params) in enumerate(variantes.items(), 1):
        preds[nom] = predict(test, attempts, N_SIMS, SEED, params=params).assign(variante=nom)
        el = time.time() - t0
        print(f"[{k}/{len(variantes)}] {nom} ({el:.0f} s, reste environ {el / k * (len(variantes) - k):.0f} s)",
              flush=True)

    toutes = pd.concat(preds.values())
    commun = toutes.groupby(level=0)["p_sim"].apply(lambda x: x.notna().all())
    commun = commun[commun].index
    rows = []
    for nom, pred in preds.items():
        for perimetre, sel in (("évaluées par la variante", pred), ("communes aux trois", pred.loc[commun])):
            summary, _ = calibration(sel, seed=SEED)
            ev = sel.dropna(subset=["p_sim"])
            y, prob = ev["success"].astype(float).to_numpy(), ev["p_sim"].to_numpy()
            summary["brier_base_rate_other_season"] = round(float(np.mean((base_rate - y) ** 2)), 3)
            diff, lo, hi = ecart_brier(y, prob, base_rate, SEED)
            summary |= {"brier_diff_vs_base_rate": diff, "brier_diff_90pct_low": lo, "brier_diff_90pct_high": hi,
                        "auc": auc(y, prob)}
            rows.append({"variante": nom, "perimetre": perimetre, **summary})
    resume = pd.DataFrame(rows)
    prefixe = f"validation_{args.test}_parametres_{args.parametres}"
    toutes.to_csv(args.sortie / f"{prefixe}_tentatives.csv", index=False, float_format="%.4g")
    resume.to_csv(args.sortie / f"{prefixe}_resume.csv", index=False)
    pd.set_option("display.width", 200)
    print(resume.drop(columns=["brier_coin_flip", "n_attempts", "n_skipped"]).to_string(index=False))
    sautees = toutes.dropna(subset=["skipped"]).groupby(["variante", "skipped"]).size()
    if len(sautees):
        print("\nTentatives non évaluées :\n" + sautees.to_string())


if __name__ == "__main__":
    main()
