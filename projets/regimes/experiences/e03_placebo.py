"""Expérience 3 — Test placebo : le timing du détecteur a-t-il de la valeur ? (H8, piste P28)

    python -m experiences.e03_placebo

Protocole préenregistré : docs/protocoles/E03_placebo.md (commit 1b4b1e8). Rien ici ne doit s'en écarter
sans être noté dans « Écarts au protocole ».

On reprend les signaux honnêtes d'E00 (HMM filtré, JM `predict_online`) avec un jour de délai
d'exécution (D+1). On découpe les positions en épisodes « investi » et « hors marché », puis on
compare le détecteur à des placebos qui ont les mêmes épisodes placés au hasard :
  A. (principal) permutation des durées : mêmes durées, même part investie, mêmes coûts ;
  B. (secondaire) durées tirées avec remise : part investie préservée en moyenne seulement.
Métrique principale : part des placebos A dont le drawdown maximal est plus profond que celui du
détecteur. Décision : ≥ 95 % pour les deux modèles → H8 non réfutée ; < 80 % pour les deux → réfutée.
"""
import time

import numpy as np
import pandas as pd

from experiences.e00_anticipation import (COUT, DEBUT_TEST, DEBUT_TRAIN, FIN_TEST, FIN_TRAIN, SORTIE,
                                          charger, hmm_ajuste, hmm_filtre, jm_ajuste, standardiser,
                                          variables)

DELAI = 1                       # référence honnête D+1 (décision du 18/12/2026)
N_PLACEBOS = 10_000
GRAINE = 20261218
LOT = 1_000                     # placebos traités par lot (mémoire : LOT × ~4 200 jours)
MULTIPLES_COUT = (1, 2, 3)      # 10, 20 et 30 pb : stress des coûts, sans effet sur la décision
SEUIL_NON_REFUTEE, SEUIL_REFUTEE = 0.95, 0.80


# ---------- Épisodes et placebos ----------

def episodes(pos: np.ndarray) -> tuple[int, np.ndarray, np.ndarray]:
    """État de départ, durées des épisodes investis (1) et hors marché (0), dans l'ordre."""
    ruptures = np.flatnonzero(np.diff(pos)) + 1
    bornes = np.concatenate([[0], ruptures, [len(pos)]])
    durees = np.diff(bornes)
    etats = pos[bornes[:-1]]
    return int(pos[0]), durees[etats == 1], durees[etats == 0]


def reconstruire(depart: int, d1: np.ndarray, d0: np.ndarray) -> np.ndarray:
    """Série 0/1 qui alterne les épisodes, en commençant par l'état `depart`."""
    premiers, seconds = (d1, d0) if depart == 1 else (d0, d1)
    etats, durees = [], []
    for i in range(max(len(premiers), len(seconds))):
        if i < len(premiers):
            etats.append(depart); durees.append(premiers[i])
        if i < len(seconds):
            etats.append(1 - depart); durees.append(seconds[i])
    return np.repeat(np.array(etats, dtype=float), durees)


def placebo_a(pos: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Mêmes épisodes, ordre mélangé (séparément pour les investis et les hors marché)."""
    depart, d1, d0 = episodes(pos)
    return reconstruire(depart, rng.permutation(d1), rng.permutation(d0))


def placebo_b(pos: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Durées tirées avec remise dans les distributions empiriques, alternées, coupées à la longueur."""
    _, d1, d0 = episodes(pos)
    etat = int(rng.random() < pos.mean())
    morceaux, total = [], 0
    while total < len(pos):
        d = int(rng.choice(d1 if etat == 1 else d0))
        morceaux.append(np.full(d, float(etat)))
        total += d
        etat = 1 - etat
    return np.concatenate(morceaux)[:len(pos)]


# ---------- Backtest vectorisé (même règle de coûts que e00.backtest) ----------

def rendements(pos: np.ndarray, ret: np.ndarray, cout: float = COUT) -> np.ndarray:
    """pos : (T,) ou (n, T) déjà décalées. Coût à chaque changement, y compris l'entrée du 1er jour."""
    pos = np.atleast_2d(pos)
    changements = np.abs(np.diff(pos, axis=1, prepend=0.0))
    return pos * ret - changements * cout


def metriques(r: np.ndarray, dates: pd.DatetimeIndex) -> dict[str, np.ndarray]:
    """Métriques par ligne de r (n, T). Le drawdown est négatif : plus grand = meilleur."""
    an = 252
    cumul = np.cumprod(1 + r, axis=1)
    dd = (cumul / np.maximum.accumulate(cumul, axis=1) - 1).min(axis=1)
    rend_an = cumul[:, -1] ** (an / r.shape[1]) - 1
    sortie = {"drawdown_max": dd,
              "sharpe": r.mean(axis=1) / r.std(axis=1, ddof=1) * np.sqrt(an),
              "calmar": rend_an / np.abs(dd)}
    for annee in (2008, 2022):
        masque = np.asarray(dates.year == annee)
        sortie[f"rendement_{annee}"] = np.prod(1 + r[:, masque], axis=1) - 1
    return sortie


def part_battue(valeur: float, placebos: np.ndarray) -> float:
    """Part des placebos strictement moins bons (plus grand = meilleur). Égalités : non battus."""
    return float(np.mean(placebos < valeur))


# ---------- Signaux honnêtes d'E00 (même code, mêmes graines) ----------

def signaux_honnetes(ret: pd.Series, fin_test: str = FIN_TEST, avec_bloc: bool = False) -> tuple:
    """Probabilité haussière filtrée du HMM et signal haussier du JM, connus à la clôture de t (test).

    `avec_bloc=True` ajoute les variantes B d'E00 (mêmes modèles, test décodé d'un bloc : Viterbi pour
    le HMM, `predict()` pour le JM). Elles ANTICIPENT : elles ne servent qu'à mesurer le biais (E09).
    """
    X_brut = variables(ret)
    X_train_brut = X_brut.loc[DEBUT_TRAIN:FIN_TRAIN]
    X_train = standardiser(X_train_brut, X_train_brut)
    X_test = standardiser(X_brut.loc[DEBUT_TEST:fin_test], X_train_brut)
    X_chaine = pd.concat([X_train, X_test])
    m, h = hmm_ajuste(X_train, ret)
    p_hmm = pd.Series(hmm_filtre(m, X_chaine)[:, h], index=X_chaine.index).loc[DEBUT_TEST:]
    jm = jm_ajuste(X_train, ret)
    jm_sig = pd.Series(np.asarray(jm.predict_online(X_chaine)) == 0, index=X_chaine.index).loc[DEBUT_TEST:]
    if not avec_bloc:
        return p_hmm, jm_sig
    hmm_b = pd.Series(m.predict(X_test.values) == h, index=X_test.index)
    jm_b = pd.Series(np.asarray(jm.predict(X_test)) == 0, index=X_test.index)
    return p_hmm, jm_sig, hmm_b, jm_b


def positions_detecteurs() -> tuple[dict[str, pd.Series], pd.Series]:
    ret = charger()
    r_test = ret.loc[DEBUT_TEST:FIN_TEST]
    p_hmm, jm_sig = signaux_honnetes(ret)
    hmm = p_hmm > 0.5
    # Identique à e00 : position décidée à la clôture t, appliquée en t+1+DELAI.
    pos = {nom: s.astype(float).shift(1 + DELAI).reindex(r_test.index).fillna(0.0)
           for nom, s in (("HMM", hmm), ("JM", jm_sig))}
    return pos, r_test


def verifier_contre_e00(pos: dict[str, pd.Series], r_test: pd.Series) -> None:
    """Garde-fou : le Sharpe du détecteur doit être celui publié par E00 pour D+1."""
    e00 = pd.read_csv(SORTIE / "e00_anticipation.csv")
    for nom, p in pos.items():
        publie = e00[(e00.variante == f"{nom} D · en ligne + {DELAI} j de délai")].sharpe.iloc[0]
        calcule = metriques(rendements(p.values, r_test.values), r_test.index)["sharpe"][0]
        assert abs(publie - calcule) < 1e-9, f"{nom} : {calcule} ≠ {publie} (E00)"


# ---------- Expérience ----------

def distribution(pos: np.ndarray, ret: np.ndarray, dates: pd.DatetimeIndex, generateur,
                 rng: np.random.Generator, etiquette: str) -> dict[tuple[int, str], np.ndarray]:
    """Métriques des N_PLACEBOS placebos, pour chaque multiple de coût."""
    res: dict[tuple[int, str], list] = {}
    bascules = []
    debut = time.time()
    for k in range(0, N_PLACEBOS, LOT):
        lot = np.stack([generateur(pos, rng) for _ in range(min(LOT, N_PLACEBOS - k))])
        bascules.append(np.abs(np.diff(lot, axis=1)).sum(axis=1))
        for m in MULTIPLES_COUT:
            for cle, v in metriques(rendements(lot, ret, COUT * m), dates).items():
                res.setdefault((m, cle), []).append(v)
        fait = k + len(lot)
        eta = (time.time() - debut) / fait * (N_PLACEBOS - fait)
        print(f"  {etiquette} : {fait}/{N_PLACEBOS} placebos, reste ~{eta:.0f} s", flush=True)
    sortie = {c: np.concatenate(v) for c, v in res.items()}
    sortie[(1, "bascules")] = np.concatenate(bascules)
    return sortie


def main() -> None:
    pos, r_test = positions_detecteurs()
    verifier_contre_e00(pos, r_test)
    ret, dates = r_test.values, r_test.index
    rng = np.random.default_rng(GRAINE)

    lignes = []
    for nom, p in pos.items():
        p = p.values
        depart, d1, d0 = episodes(p)
        print(f"{nom} : {len(d1)} épisodes investis, {len(d0)} hors marché, part investie {p.mean():.1%}")
        for placebo, gen in (("A", placebo_a), ("B", placebo_b)):
            dist = distribution(p, ret, dates, gen, rng, f"{nom} placebo {placebo}")
            for m in MULTIPLES_COUT:
                det = metriques(rendements(p, ret, COUT * m), dates)
                for cle, v in det.items():
                    pl = dist[(m, cle)]
                    lignes.append({"modele": nom, "placebo": placebo, "cout_pb": round(COUT * m * 1e4),
                                   "metrique": cle, "detecteur": v[0], "part_battue": part_battue(v[0], pl),
                                   "placebo_q05": np.quantile(pl, 0.05), "placebo_mediane": np.median(pl),
                                   "placebo_q95": np.quantile(pl, 0.95)})
            pl = dist[(1, "bascules")]
            lignes.append({"modele": nom, "placebo": placebo, "cout_pb": 10, "metrique": "bascules",
                           "detecteur": np.abs(np.diff(p)).sum(), "part_battue": np.nan,
                           "placebo_q05": np.quantile(pl, 0.05), "placebo_mediane": np.median(pl),
                           "placebo_q95": np.quantile(pl, 0.95)})
            # Déciles de la distribution du drawdown (tient lieu d'histogramme, sans matplotlib).
            if placebo == "A":
                q = np.quantile(dist[(1, "drawdown_max")], np.linspace(0, 1, 11))
                print(f"  déciles du drawdown des placebos A : {np.round(q, 3)}")

    df = pd.DataFrame(lignes)
    df.to_csv(SORTIE / "e03_placebo.csv", index=False)

    # Décision préenregistrée : drawdown, placebo A, 10 pb, les deux modèles.
    princ = df[(df.placebo == "A") & (df.cout_pb == 10) & (df.metrique == "drawdown_max")]
    parts = dict(zip(princ.modele, princ.part_battue))
    if all(v >= SEUIL_NON_REFUTEE for v in parts.values()):
        verdict = "H8 NON RÉFUTÉE (≥ 95 % pour les deux modèles)"
    elif all(v < SEUIL_REFUTEE for v in parts.values()):
        verdict = "H8 RÉFUTÉE (< 80 % pour les deux modèles)"
    else:
        verdict = "NON CONCLUANT"
    with pd.option_context("display.width", 220):
        print(df.round(4).to_string(index=False))
    print(f"\nMétrique principale (part des placebos A battus sur le drawdown) : "
          + ", ".join(f"{k} {v:.1%}" for k, v in parts.items()))
    print(f"Verdict : {verdict}")


if __name__ == "__main__":
    main()
